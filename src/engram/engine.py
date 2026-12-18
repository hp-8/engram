"""Choose the engine. agent (default): the coding agent extracts, no keys needed.
graphiti: engram runs its own LLM extraction over raw sessions (needs keys or a local model)."""

import os

from engram.config import Config


def engine_name() -> str:
    return os.environ.get("ENGRAM_ENGINE", "agent").strip()


def open_store(config: Config | None = None):
    config = config or Config.load()
    if engine_name() == "graphiti":
        from engram.graphiti_store import Store

        return Store(config)
    from engram.local_store import LocalStore

    return LocalStore(config.home)
