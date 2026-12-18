"""Default engine: the agent extracts, engram stores and ranks.

No LLM, no keys, no server. One SQLite file with full text search. The coding
agent already understood the session, so it sends clean typed records through MCP.
"""

import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from engram.forgetting import salience, should_surface
from engram.secrets_filter import redact

GLOBAL_GROUP = "global"
KINDS = ("Decision", "Learning", "Preference")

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
    def __init__(self, home: Path):
        self.conn = sqlite3.connect(home / "memory.db")
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(_SCHEMA)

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
            if supersedes:
                # Demote, never delete: the old record stays as history.
                self.conn.execute("UPDATE records SET superseded_by = ? WHERE id = ?", (record_id, supersedes))
        return record_id

    async def recall(
        self, query: str, projects: list[str], limit: int = 10, include_forgotten: bool = False
    ) -> list[Memory]:
        groups = sorted(set(projects) | {GLOBAL_GROUP})
        marks = ",".join("?" * len(groups))
        match = _fts_query(query)
        if match:
            rows = self.conn.execute(
                f"SELECT r.*, bm25(records_fts) AS rank FROM records_fts JOIN records r ON r.id = records_fts.id "
                f"WHERE records_fts MATCH ? AND r.project IN ({marks}) ORDER BY rank LIMIT ?",
                (match, *groups, limit * 3),
            ).fetchall()
        else:
            rows = []
        now = datetime.now(timezone.utc)
        memories: list[Memory] = []
        for position, row in enumerate(rows):
            superseded = row["superseded_by"] is not None
            score = salience(row["kind"], datetime.fromisoformat(row["last_used"]), row["uses"], superseded, now)
            if not (include_forgotten or should_surface(score)):
                continue
            relevance = 1.0 / (1 + position)  # keep text relevance in the final order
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
