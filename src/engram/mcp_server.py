"""MCP server so Claude can recall and record memories from any project."""

from mcp.server.mcpserver import MCPServer

from engram.store import Store

mcp = MCPServer("engram")
_store: Store | None = None


def _get_store() -> Store:
    global _store
    if _store is None:
        _store = Store()
    return _store


@mcp.tool()
async def recall(query: str, project: str = "global", include_forgotten: bool = False) -> str:
    """Recall past decisions, learnings and preferences relevant to a query."""
    memories = await _get_store().recall(query, [project], include_forgotten=include_forgotten)
    if not memories:
        return "No relevant memories."
    return "\n".join(
        f"[{m.kind}{', superseded' if m.superseded else ''}] {m.fact}" for m in memories
    )


@mcp.tool()
async def remember(text: str, project: str = "global") -> str:
    """Record a decision (with reason and rejected options), a learning, or a preference."""
    await _get_store().remember(text, project, source="mcp")
    return "Recorded."


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
