"""Thin layer over Graphiti: typed extraction in, salience-ranked recall out."""

from dataclasses import dataclass
from datetime import datetime, timezone

from graphiti_core import Graphiti
from graphiti_core.driver.neo4j_driver import Neo4jDriver
from graphiti_core.nodes import EpisodeType

from engram.config import Config
from engram.forgetting import salience, should_surface
from engram.records import EDGE_TYPES, EXTRACTION_INSTRUCTIONS
from engram.secrets_filter import redact
from engram.usage import UsageLedger

GLOBAL_GROUP = "global"


@dataclass
class Memory:
    uuid: str
    kind: str
    fact: str
    project: str
    score: float
    superseded: bool


class Store:
    def __init__(self, config: Config | None = None):
        self.config = config or Config.load()
        driver = Neo4jDriver(self.config.neo4j_uri, self.config.neo4j_user, self.config.neo4j_password)
        self.graphiti = Graphiti(driver)
        self.ledger = UsageLedger(self.config.home / "usage.db")

    async def setup(self) -> None:
        await self.graphiti.build_indices_and_constraints()

    async def close(self) -> None:
        await self.graphiti.close()

    async def remember(self, text: str, project: str, source: str = "cli") -> None:
        await self.graphiti.add_episode(
            name=f"{project}:{source}:{datetime.now(timezone.utc).isoformat()}",
            episode_body=redact(text),
            source=EpisodeType.text,
            source_description=source,
            reference_time=datetime.now(timezone.utc),
            edge_types=EDGE_TYPES,
            edge_type_map={("Entity", "Entity"): list(EDGE_TYPES)},
            custom_extraction_instructions=EXTRACTION_INSTRUCTIONS,
            group_id=project,
        )

    async def recall(
        self,
        query: str,
        projects: list[str],
        limit: int = 10,
        include_forgotten: bool = False,
    ) -> list[Memory]:
        groups = sorted(set(projects) | {GLOBAL_GROUP})
        results = await self.graphiti.search(query, group_ids=groups, limit=limit * 3)
        now = datetime.now(timezone.utc)
        memories: list[Memory] = []
        for edge in results.edges:
            invalid = edge.invalid_at is not None or edge.expired_at is not None
            uses, last_used = self.ledger.get(edge.uuid, edge.created_at)
            score = salience(edge.name, last_used, uses, invalid, now)
            if include_forgotten or should_surface(score):
                memories.append(Memory(edge.uuid, edge.name, edge.fact, edge.group_id, score, invalid))
        memories.sort(key=lambda m: m.score, reverse=True)
        memories = memories[:limit]
        for memory in memories:
            if not memory.superseded:
                self.ledger.reinforce(memory.uuid)
        return memories
