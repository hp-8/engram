"""Capture durable knowledge from Claude Code session transcripts.

Reads the JSONL transcript, keeps only the conversational text, redacts secrets,
and hands it to Graphiti with typed extraction. Not a summary: extraction may
legitimately produce nothing.
"""

import json
from pathlib import Path

MAX_CHARS = 60_000


def transcript_text(path: Path) -> str:
    parts: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        message = event.get("message") or {}
        role = message.get("role")
        if role not in ("user", "assistant"):
            continue
        content = message.get("content")
        if isinstance(content, str):
            parts.append(f"{role}: {content}")
        elif isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    parts.append(f"{role}: {block.get('text', '')}")
    text = "\n".join(parts)
    return text[-MAX_CHARS:]
