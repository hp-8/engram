"""Small CPU embeddings for semantic recall. Optional: pip install -e ".[embeddings]".

bge-small (about 70 MB, ONNX, no GPU) downloads once on first use. If fastembed is not
installed or the model can't load, engram falls back to keyword search alone.
"""

import os
import time
from array import array
from collections.abc import Callable
from math import sqrt
from pathlib import Path

RETRY_AFTER_SECONDS = 24 * 3600
MODEL = os.environ.get("ENGRAM_EMBED_LOCAL_MODEL", "BAAI/bge-small-en-v1.5")

Embed = Callable[[list[str]], list[list[float]]]
_embed: Embed | None = None
_tried = False


def get_embedder(home: Path | None = None) -> Embed | None:
    global _embed, _tried
    if _tried:
        return _embed
    _tried = True
    if os.environ.get("ENGRAM_EMBEDDINGS", "on").lower() in ("off", "false", "0"):
        return None
    marker = home / ".embeddings_unavailable" if home else None
    if marker and marker.exists() and time.time() - marker.stat().st_mtime < RETRY_AFTER_SECONDS:
        return None  # failed recently: stay fast, retry tomorrow
    try:
        from fastembed import TextEmbedding

        model = TextEmbedding(MODEL)
        _embed = lambda texts: [list(map(float, v)) for v in model.embed(texts)]  # noqa: E731
        if marker:
            marker.unlink(missing_ok=True)
    except Exception:
        _embed = None
        if marker:
            marker.touch()
    return _embed


def to_blob(vector: list[float]) -> bytes:
    return array("f", vector).tobytes()


def from_blob(blob: bytes) -> list[float]:
    return list(array("f", blob))


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm = sqrt(sum(x * x for x in a)) * sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0
