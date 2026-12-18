"""Default engine: the agent extracts, engram stores and ranks.

No LLM, no keys, no server. One SQLite file with full text search. The coding
agent already understood the session, so it sends clean typed records through MCP.
"""

import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from engram.embeddings import Embed, cosine, from_blob, get_embedder, to_blob
from engram.forgetting import salience, should_surface
from engram.secrets_filter import redact

GLOBAL_GROUP = "global"
KINDS = ("Decision", "Learning", "Preference")
RRF_K = 60
SEMANTIC_FLOOR = 0.3  # below this similarity a semantic hit is noise

_SCHEMA = """
CREATE TABLE IF NOT EXISTS records (
    id TEXT PRIMARY KEY, kind TEXT, project TEXT, fact TEXT, reason TEXT, rejected TEXT,
    created_at TEXT, superseded_by TEXT, uses INTEGER DEFAULT 0, last_used TEXT
);
CREATE VIRTUAL TABLE IF NOT EXISTS records_fts USING fts5(
    id UNINDEXED, fact, reason, rejected, project, tokenize='porter unicode61'
);
"""


@dataclass
class Memory:
    uuid: str
    kind: str
    fact: str
    project: str
    score: float
    superseded: bool
    reason: str = ""
    rejected: str = ""


def _fts_query(text: str) -> str:
    words = [w for w in "".join(c if c.isalnum() else " " for c in text).split() if len(w) > 1]
    return " OR ".join(f'"{w}"' for w in words)


class LocalStore:
    def __init__(self, home: Path, embed: Embed | None = None, use_embeddings: bool = True):
        self.conn = sqlite3.connect(home / "memory.db")
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(_SCHEMA)
        columns = {row[1] for row in self.conn.execute("PRAGMA table_info(records)")}
        if "embedding" not in columns:
            self.conn.execute("ALTER TABLE records ADD COLUMN embedding BLOB")
        self.embed = embed if embed is not None else (get_embedder(home) if use_embeddings else None)

    def _backfill(self) -> None:
        """Embed records saved before embeddings were available."""
        if self.embed is None:
            return
        rows = self.conn.execute("SELECT id, fact, reason FROM records WHERE embedding IS NULL LIMIT 500").fetchall()
        if not rows:
            return
        vectors = self.embed([f"{r['fact']} {r['reason'] or ''}".strip() for r in rows])
        with self.conn:
            for row, vector in zip(rows, vectors):
                self.conn.execute("UPDATE records SET embedding = ? WHERE id = ?", (to_blob(vector), row["id"]))

    async def setup(self) -> None:
        return None

    async def close(self) -> None:
        self.conn.close()

    async def remember_record(
        self,
        kind: str,
        fact: str,
        project: str = GLOBAL_GROUP,
        reason: str = "",
        rejected: str = "",
        supersedes: str | None = None,
    ) -> str:
        kind = kind.capitalize()
        if kind not in KINDS:
            raise ValueError(f"kind must be one of {KINDS}")
        record_id = uuid.uuid4().hex[:12]
        now = datetime.now(timezone.utc).isoformat()
        fact, reason, rejected = redact(fact), redact(reason), redact(rejected)
        with self.conn:
            self.conn.execute(
                "INSERT INTO records (id, kind, project, fact, reason, rejected, created_at, last_used) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (record_id, kind, project, fact, reason, rejected, now, now),
            )
            self.conn.execute(
                "INSERT INTO records_fts (id, fact, reason, rejected, project) VALUES (?, ?, ?, ?, ?)",
                (record_id, fact, reason, rejected, project),
            )
            if self.embed is not None:
                vector = self.embed([f"{fact} {reason}".strip()])[0]
                self.conn.execute("UPDATE records SET embedding = ? WHERE id = ?", (to_blob(vector), record_id))
            if supersedes:
                # Demote, never delete: the old record stays as history.
                self.conn.execute("UPDATE records SET superseded_by = ? WHERE id = ?", (record_id, supersedes))
        return record_id

    async def recall(
        self, query: str, projects: list[str], limit: int = 10, include_forgotten: bool = False
    ) -> list[Memory]:
        groups = sorted(set(projects) | {GLOBAL_GROUP})
        marks = ",".join("?" * len(groups))
        # Hybrid retrieval: keyword hits and semantic hits, fused by reciprocal rank.
        ranks: dict[str, list[int]] = {}
        match = _fts_query(query)
        if match:
            keyword_ids = self.conn.execute(
                f"SELECT r.id FROM records_fts JOIN records r ON r.id = records_fts.id "
                f"WHERE records_fts MATCH ? AND r.project IN ({marks}) ORDER BY bm25(records_fts) LIMIT ?",
                (match, *groups, limit * 3),
            ).fetchall()
            for position, row in enumerate(keyword_ids):
                ranks.setdefault(row[0], []).append(position)
        if self.embed is not None:
            self._backfill()
            query_vector = self.embed([query])[0]
            candidates = self.conn.execute(
                f"SELECT id, embedding FROM records WHERE embedding IS NOT NULL AND project IN ({marks})", groups
            ).fetchall()
            scored = sorted(
                ((cosine(query_vector, from_blob(c["embedding"])), c["id"]) for c in candidates), reverse=True
            )
            for position, (similarity, record_id) in enumerate(scored[: limit * 3]):
                if similarity >= SEMANTIC_FLOOR:
                    ranks.setdefault(record_id, []).append(position)
        fused = {rid: sum(1.0 / (RRF_K + p) for p in positions) for rid, positions in ranks.items()}
        ordered = sorted(fused, key=fused.get, reverse=True)
        rows = []
        if ordered:
            by_id = {
                r["id"]: r
                for r in self.conn.execute(
                    f"SELECT * FROM records WHERE id IN ({','.join('?' * len(ordered))})", ordered
                )
            }
            rows = [by_id[rid] for rid in ordered if rid in by_id]
        now = datetime.now(timezone.utc)
        memories: list[Memory] = []
        for position, row in enumerate(rows):
            superseded = row["superseded_by"] is not None
            score = salience(row["kind"], datetime.fromisoformat(row["last_used"]), row["uses"], superseded, now)
            if not (include_forgotten or should_surface(score)):
                continue
            relevance = 1.0 / (1 + position)  # keep retrieval relevance in the final order
            memories.append(
                Memory(row["id"], row["kind"], row["fact"], row["project"], score * (0.5 + relevance),
                       superseded, row["reason"] or "", row["rejected"] or "")
            )
        memories.sort(key=lambda m: m.score, reverse=True)
        memories = memories[:limit]
        with self.conn:
            for m in memories:
                if not m.superseded:
                    self.conn.execute(
                        "UPDATE records SET uses = uses + 1, last_used = ? WHERE id = ?", (now.isoformat(), m.uuid)
                    )
        return memories
