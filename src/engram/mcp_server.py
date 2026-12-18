"""MCP server: works with any agent that speaks MCP. The agent does the extraction."""

from mcp.server.mcpserver import MCPServer

from engram.engine import open_store

INSTRUCTIONS = """\
engram is long term engineering memory shared across sessions and agents.
At the start of work in a project, call recall with what you are about to do.
Call remember when a durable decision is made, something non obvious is learned,
or the user states a standing preference. Not for progress notes or fixed typos.
Before the session ends, record anything durable you have not recorded yet.
If a new decision replaces an old one, pass the old id as supersedes.
"""

mcp = MCPServer("engram", instructions=INSTRUCTIONS)
_store = None


def _get_store():
    global _store
    if _store is None:
        _store = open_store()
    return _store


@mcp.tool()
async def recall(query: str, project: str = "global", include_forgotten: bool = False) -> str:
    """Recall past decisions, learnings and preferences for a project (global ones are always included)."""
    memories = await _get_store().recall(query, [project], include_forgotten=include_forgotten)
    if not memories:
        return "No relevant memories."
    lines = []
    for m in memories:
        extra = (f" | reason: {m.reason}" if m.reason else "") + (f" | rejected: {m.rejected}" if m.rejected else "")
        lines.append(f"[{m.uuid}] {m.kind}{' (superseded)' if m.superseded else ''}: {m.fact}{extra}")
    return "\n".join(lines)


@mcp.tool()
async def remember(
    kind: str,
    fact: str,
    project: str = "global",
    reason: str = "",
    rejected: str = "",
    supersedes: str = "",
) -> str:
    """Record one durable item. kind is Decision, Learning or Preference.
    fact: one self contained sentence. For a Decision, give reason and rejected alternatives.
    project: the repo name, or global for things that apply everywhere.
    supersedes: id of an older record this replaces (it is demoted, not deleted)."""
    record_id = await _get_store().remember_record(kind, fact, project, reason, rejected, supersedes or None)
    return f"Recorded {kind} [{record_id}]."


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
