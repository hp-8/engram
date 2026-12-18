import os
from dataclasses import dataclass
from pathlib import Path


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def _auto_llm() -> str:
    for key, provider in (("ANTHROPIC_API_KEY", "anthropic"), ("OPENAI_API_KEY", "openai"), ("GOOGLE_API_KEY", "gemini")):
        if _env(key):
            return provider
    return "local"


def _auto_embedder() -> str:
    for key, provider in (("VOYAGE_API_KEY", "voyage"), ("OPENAI_API_KEY", "openai"), ("GOOGLE_API_KEY", "gemini")):
        if _env(key):
            return provider
    return "local"


@dataclass(frozen=True)
class Config:
    home: Path
    backend: str  # embedded | falkordb | neo4j
    llm: str  # anthropic | openai | gemini | local
    llm_model: str
    llm_base_url: str
    embedder: str  # voyage | openai | gemini | local
    embed_model: str
    embed_base_url: str
    db_uri: str
    db_user: str
    db_password: str

    @classmethod
    def load(cls) -> "Config":
        home = Path(_env("ENGRAM_HOME", "~/.engram")).expanduser()
        home.mkdir(parents=True, exist_ok=True)
        return cls(
            home=home,
            backend=_env("ENGRAM_BACKEND", "embedded"),
            llm=_env("ENGRAM_LLM") or _auto_llm(),
            llm_model=_env("ENGRAM_LLM_MODEL"),
            llm_base_url=_env("ENGRAM_LLM_BASE_URL", "http://localhost:11434/v1"),
            embedder=_env("ENGRAM_EMBEDDER") or _auto_embedder(),
            embed_model=_env("ENGRAM_EMBED_MODEL"),
            embed_base_url=_env("ENGRAM_EMBED_BASE_URL", "http://localhost:11434/v1"),
            db_uri=_env("ENGRAM_DB_URI"),
            db_user=_env("ENGRAM_DB_USER", "neo4j"),
            db_password=_env("ENGRAM_DB_PASSWORD"),
        )
