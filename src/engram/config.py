import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    home: Path

    @classmethod
    def load(cls) -> "Config":
        home = Path(os.environ.get("ENGRAM_HOME", "~/.engram")).expanduser()
        home.mkdir(parents=True, exist_ok=True)
        return cls(
            neo4j_uri=os.environ.get("NEO4J_URI", "bolt://localhost:7687"),
            neo4j_user=os.environ.get("NEO4J_USER", "neo4j"),
            neo4j_password=os.environ.get("NEO4J_PASSWORD", "engram-local"),
            home=home,
        )
