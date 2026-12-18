# engram

Engineering memory for any AI coding agent. engram keeps the decisions, learnings and
preferences from your coding sessions across projects and agents. It also forgets in a
sensible way, so old, wrong or unused knowledge stops getting in your way.

No API keys, no model, no server. Your agent already understood the session, so it does
the extraction. engram stores, ranks and forgets.

## Quickstart

```bash
pip install -e ".[embeddings]"           # or just -e . for keyword search only
claude mcp add engram -- engram-mcp      # or add engram-mcp to any MCP client
```

That's it. The MCP server tells the agent when to `recall` and when to `remember`.
Memory is one SQLite file in `~/.engram`.

Recall is hybrid: keyword search plus small CPU embeddings (bge-small, about 70 MB, no GPU),
so "background tasks" finds a note about the job queue. The model downloads once on first
use. Without it, engram falls back to keyword search and only retries the download a day
later. Set `ENGRAM_EMBEDDINGS=off` to skip it entirely.

From the terminal:

```bash
engram log "Use Postgres for the job queue" -k Decision -p myapp --reason "one less service" --rejected "Redis"
engram recall "job queue" -p myapp
```

## The idea

**Typed records, not summaries.**

| Type | Example | How it forgets |
|------|---------|----------------|
| Decision | "Use Postgres for the job queue, not Redis, to run one less service" | Never decays. Goes away only when a newer decision replaces it |
| Learning | "Supabase RLS returns empty rows instead of erroring" | Fades with a 90 day half life unless it keeps proving useful |
| Preference | "No emojis in UI copy" | Fades slowly, with a 365 day half life |

**Forgetting is demotion, not deletion.** Every record stays. Salience only decides whether
it shows up on its own:

- *Supersession*: when a new record replaces an old one (`supersedes`), the old one drops
  out of default recall but stays as history.
- *Decay*: each type has its own half life (`src/engram/forgetting.py`).
- *Reinforcement*: each time a memory comes back in recall its score goes up.

`engram recall --all` shows everything, including demoted and superseded records.

**Public tool, private data.** This repo holds only code. Your memory lives in
`ENGRAM_HOME` (default `~/.engram`), and secrets are redacted before anything is written.

## Works with any agent

Anything that speaks MCP can use engram: Claude Code, Codex, Cursor, Windsurf, Devin,
Cline and most others. Meta's Muse Code is reported to take MCP servers through an
`mcp_servers` block in its settings file. Not yet verified first hand.

## Optional: the Graphiti engine

If you have API keys or a local model, `ENGRAM_ENGINE=graphiti` switches to an engine
built on [Graphiti](https://github.com/getzep/graphiti) (Apache 2.0). engram then runs its
own LLM extraction over raw session logs, without needing the agent to cooperate:

```bash
pip install -e ".[anthropic,voyage]"     # or [gemini], [graphiti] for OpenAI or local
export ENGRAM_ENGINE=graphiti ANTHROPIC_API_KEY=... VOYAGE_API_KEY=...
engram init
engram capture ~/.claude/projects/<project>/<session>.jsonl -p myapp -a claude-code
cat cursor-export.md | engram capture - -p myapp -a cursor
```

Session end hook for Claude Code (`~/.claude/settings.json`), runs in the background and
never blocks or fails the agent:

```json
{ "hooks": { "SessionEnd": [{ "hooks": [{ "type": "command", "command": "engram hook -a claude-code" }] }] } }
```

The extraction model comes from whichever key is set (Anthropic, OpenAI, Google), else a
local OpenAI compatible server like Ollama. Storage is an embedded graph file by default,
with FalkorDB or Neo4j (`docker compose up -d`) as options. See `.env.example`.
Graphiti's telemetry is off by default.

## Layout

```
src/engram/
  local_store.py     default engine: SQLite, hybrid keyword + semantic recall
  embeddings.py      optional CPU embeddings with graceful fallback
  graphiti_store.py  optional Graphiti engine
  engine.py          picks the engine
  records.py         record types and extraction instructions
  forgetting.py      decay, reinforcement and surfacing policy
  secrets_filter.py  redaction before writes
  capture.py, hook.py, providers.py   Graphiti engine only
  cli.py, mcp_server.py
```

## Roadmap

- [x] Agent does extraction, no keys needed
- [x] Optional Graphiti engine: any LLM provider or local, embedded graph, session end hook
- [x] Hybrid recall: keyword search plus small CPU embeddings
- [ ] Consolidation: merge near duplicate learnings into one stronger record
- [ ] Proactive recall when a session starts in a project
