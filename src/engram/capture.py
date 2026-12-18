"""Capture adapters: turn any coding agent's session into plain conversation text.

Agents differ only in how they store sessions. Each adapter reads one format and
returns "role: text" lines. Everything after that (redaction, typed extraction,
forgetting) is shared. Adding an agent means adding one small function here.
"""

import json
import sys
from collections.abc import Callable
from pathlib import Path

MAX_CHARS = 60_000

Adapter = Callable[[str], str]
ADAPTERS: dict[str, Adapter] = {}


def adapter(name: str) -> Callable[[Adapter], Adapter]:
    def register(fn: Adapter) -> Adapter:
        ADAPTERS[name] = fn
        return fn

    return register


def _content_text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") in ("text", "input_text", "output_text")
        )
    return ""


@adapter("jsonl")
def chat_jsonl(raw: str) -> str:
    """Any JSONL of chat messages. Covers Claude Code, Codex CLI and most OpenAI style logs."""
    parts: list[str] = []
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        message = event.get("message") or event.get("payload") or event
        if not isinstance(message, dict):
            continue
        role = message.get("role")
        if role not in ("user", "assistant"):
            continue
        text = _content_text(message.get("content")).strip()
        if text:
            parts.append(f"{role}: {text}")
    return "\n".join(parts)


@adapter("text")
def plain_text(raw: str) -> str:
    """Markdown or plain text: exported chats, Cursor/Devin exports, notes, PR descriptions."""
    return raw


def read_session(source: str, fmt: str = "auto") -> str:
    """source is a file path or '-' for stdin, so any agent can pipe into engram."""
    raw = sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
    if fmt == "auto":
        fmt = "jsonl" if raw.lstrip().startswith("{") else "text"
    return ADAPTERS[fmt](raw)[-MAX_CHARS:]
