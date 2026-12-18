"""Local usage ledger for reinforcement. Lives in ENGRAM_HOME, never in the repo."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path


class UsageLedger:
    def __init__(self, path: Path):
        self.conn = sqlite3.connect(path)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS usage (uuid TEXT PRIMARY KEY, uses INTEGER, last_used TEXT)"
        )

    def get(self, uuid: str, default_time: datetime) -> tuple[int, datetime]:
        row = self.conn.execute("SELECT uses, last_used FROM usage WHERE uuid = ?", (uuid,)).fetchone()
        if row is None:
            return 0, default_time
        return row[0], datetime.fromisoformat(row[1])

    def reinforce(self, uuid: str) -> None:
        now = datetime.now(timezone.utc).isoformat()
        self.conn.execute(
            "INSERT INTO usage (uuid, uses, last_used) VALUES (?, 1, ?) "
            "ON CONFLICT(uuid) DO UPDATE SET uses = uses + 1, last_used = excluded.last_used",
            (uuid, now),
        )
        self.conn.commit()
