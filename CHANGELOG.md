# Changelog

## 0.1.0 (2026-12-18)

First public release.

- MCP server with `remember` and `recall`, for any MCP capable agent.
- Typed memories: Decision, Learning, Preference.
- Forgetting as demotion: decisions persist until replaced, learnings fade on a 90 day half life,
  preferences on 365 days, recall reinforces. Nothing is deleted.
- Local SQLite store at `~/.engram/memory.db` with hybrid keyword and CPU embedding recall.
- Secret redaction before every write. No telemetry.
- CLI: `engram log`, `engram recall`.
- Optional Graphiti engine with LLM extraction from session logs (Anthropic, OpenAI, Gemini or
  local), embedded graph storage, and a background session end hook.
