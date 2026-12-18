"""Pick the graph backend, LLM and embedder from config. Imports stay lazy so
users only install what they use."""

from graphiti_core.cross_encoder.client import CrossEncoderClient
from graphiti_core.driver.driver import GraphDriver
from graphiti_core.embedder.client import EmbedderClient
from graphiti_core.llm_client import LLMConfig, LLMRuntime, LLMTransport

from engram.config import Config


class RRFOnly(CrossEncoderClient):
    """engram ranks with RRF plus its own salience, so no paid reranker is needed."""

    async def rank(self, query: str, passages: list[str]) -> list[tuple[str, float]]:
        return [(p, 0.0) for p in passages]


def graph_driver(config: Config) -> GraphDriver:
    if config.backend == "embedded":
        from graphiti_core.driver.falkordb_driver import FalkorDriver
        from redislite.async_falkordb_client import AsyncFalkorDB

        return FalkorDriver(falkor_db=AsyncFalkorDB(str(config.home / "graph.db")), database="engram")
    if config.backend == "falkordb":
        from graphiti_core.driver.falkordb_driver import FalkorDriver

        host, _, port = (config.db_uri or "localhost:6379").removeprefix("redis://").partition(":")
        return FalkorDriver(host=host, port=int(port or 6379), password=config.db_password or None, database="engram")
    if config.backend == "neo4j":
        from graphiti_core.driver.neo4j_driver import Neo4jDriver

        return Neo4jDriver(config.db_uri or "bolt://localhost:7687", config.db_user, config.db_password)
    raise ValueError(f"Unknown ENGRAM_BACKEND: {config.backend}")


def llm_runtime(config: Config) -> LLMRuntime:
    llm_config = LLMConfig(model=config.llm_model or None)
    if config.llm == "anthropic":
        from graphiti_core.llm_client.anthropic_client import AnthropicClient as Client
    elif config.llm == "gemini":
        from graphiti_core.llm_client.gemini_client import GeminiClient as Client
    elif config.llm == "openai":
        from graphiti_core.llm_client.openai_client import OpenAIClient as Client
    elif config.llm == "local":
        from graphiti_core.llm_client.openai_generic_client import OpenAIGenericClient as Client

        llm_config = LLMConfig(api_key="local", base_url=config.llm_base_url, model=config.llm_model or "qwen3:8b")
    else:
        raise ValueError(f"Unknown ENGRAM_LLM: {config.llm}")
    client = Client(llm_config)
    return LLMRuntime(model=LLMTransport(client).model(client.model))


def embedder(config: Config) -> EmbedderClient:
    if config.embedder == "voyage":
        from graphiti_core.embedder.voyage import VoyageAIEmbedder, VoyageAIEmbedderConfig

        return VoyageAIEmbedder(VoyageAIEmbedderConfig(**({"embedding_model": config.embed_model} if config.embed_model else {})))
    if config.embedder == "gemini":
        from graphiti_core.embedder.gemini import GeminiEmbedder, GeminiEmbedderConfig

        return GeminiEmbedder(GeminiEmbedderConfig(**({"embedding_model": config.embed_model} if config.embed_model else {})))
    from graphiti_core.embedder.openai import OpenAIEmbedder, OpenAIEmbedderConfig

    if config.embedder == "openai":
        return OpenAIEmbedder(OpenAIEmbedderConfig(**({"embedding_model": config.embed_model} if config.embed_model else {})))
    if config.embedder == "local":
        return OpenAIEmbedder(
            OpenAIEmbedderConfig(api_key="local", base_url=config.embed_base_url, embedding_model=config.embed_model or "nomic-embed-text")
        )
    raise ValueError(f"Unknown ENGRAM_EMBEDDER: {config.embedder}")
