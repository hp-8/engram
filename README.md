<p align="center">
  <a href="https://engram.harshpatadia.com"><img src="docs/assets/social-preview.jpg" alt="engram: your coding agent forgets everything" width="760"></a>
</p>

<p align="center">
  <b>Open source memory for any coding agent.</b><br>
  Your agent remembers why you made a call and what tripped you up last time.<br>
  Old stuff fades from recall but stays stored, so nothing is ever deleted.
</p>

<p align="center">
  <a href="https://engram.harshpatadia.com">Website</a> ·
  <a href="#quickstart">Quickstart</a> ·
  <a href="docs/system-design.md">System design</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-blue"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-blue">
  <img alt="MCP server" src="https://img.shields.io/badge/MCP-server-orange">
  <a href="https://github.com/hp-8/engram/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/hp-8/engram/actions/workflows/ci.yml/badge.svg"></a>
</p>

---

## Why

Every new session, your coding agent starts from zero. You explain again why the queue runs on
Postgres, that the staging database resets on Sundays, that you don't want emojis in commit
messages. engram is a small MCP server that gives the agent a long term memory of those things,
across sessions, projects and agents.

```
Session 1       you: Let's go Postgres, it's one less thing to run.
                agent → remember(Decision, "Use Postgres for the job queue", reason="one less thing to run", rejected="Redis")

Session 14      you: Add a background job for sending invoices.
                agent → recall("background jobs", project="my-app")
                      ← Decision: Use Postgres for the job queue. Because it's one less thing to run.
                agent: Adding it to the Postgres queue you set up, not a new service.
```

## Quickstart

```bash
pip install "agent-engram[embeddings] @ git+https://github.com/hp-8/engram"
```

Then connect your agent.

**Claude Code**

```bash
claude mcp add engram -- engram-mcp
```

**Cursor** (`~/.cursor/mcp.json`)

```json
{ "mcpServers": { "engram": { "command": "engram-mcp" } } }
```

**Codex** (`~/.codex/config.toml`)

```toml
[mcp_servers.engram]
command = "engram-mcp"
```

**Any other MCP agent**: add `engram-mcp` as a stdio server. Works with Windsurf, Devin, Cline and others.

That's it. The server tells the agent to recall when it starts on a project and to remember
decisions, learnings and preferences as they come up. No API keys, no model, no server to run.

From the terminal:

```bash
engram log "Use Postgres for the job queue" -k Decision -p my-app --reason "one less thing to run" --rejected "Redis"
engram recall "background jobs" -p my-app
engram recall "job queue" -p my-app --all     # include faded and replaced memories
```

## How memories age

<p align="center"><img src="docs/assets/demo.jpg" alt="Memories aging over time in a project" width="760"></p>

| Kind | Example | How it ages |
|------|---------|-------------|
| Decision | "Use Postgres for the job queue, not Redis" | Never fades. Steps aside only when a newer decision replaces it |
| Learning | "Supabase RLS returns empty rows instead of an error" | Fades over about 3 months. Every recall makes it stronger again |
| Preference | "No emojis in UI copy" | Fades slowly, over about a year |

Each memory has a strength. Below a threshold it stops coming up on its own, but it stays stored
and the agent can still find it by asking directly. Replaced decisions are kept as history.
Nothing is ever deleted. The exact formula is in [`src/engram/forgetting.py`](src/engram/forgetting.py).

Recall mixes keyword search with small embeddings that run on a normal CPU (bge-small, about
70 MB, downloaded once), so "background jobs" finds a memory about the job queue. Without the
`embeddings` extra it falls back to keyword search.

## Where your memories live

In one SQLite file on your machine: `~/.engram/memory.db` (change it with `ENGRAM_HOME`).
No cloud, no account, no telemetry. API keys, tokens, passwords and private keys are redacted
before anything is saved. This repo holds only code, never your memories.

## Optional: the Graphiti engine

If you have API keys or a local model, `ENGRAM_ENGINE=graphiti` switches to an engine built on
[Graphiti](https://github.com/getzep/graphiti). engram then runs its own LLM extraction over raw
session logs, without needing the agent to call `remember`:

```bash
pip install "agent-engram[anthropic,voyage] @ git+https://github.com/hp-8/engram"   # or [gemini], [graphiti]
export ENGRAM_ENGINE=graphiti ANTHROPIC_API_KEY=... VOYAGE_API_KEY=...
engram init
engram capture ~/.claude/projects/<project>/<session>.jsonl -p my-app -a claude-code
```

A session end hook for Claude Code (`~/.claude/settings.json`) captures in the background:

```json
{ "hooks": { "SessionEnd": [{ "hooks": [{ "type": "command", "command": "engram hook -a claude-code" }] }] } }
```

See [`.env.example`](.env.example) for models (Anthropic, OpenAI, Gemini or local via Ollama) and
storage (embedded graph by default, FalkorDB or Neo4j optional).

## Status

engram is an early release (0.1.0). The core works and is tested, but expect changes. See the
[changelog](CHANGELOG.md) and the [roadmap in the system design](docs/system-design.md#12-roadmap).

## Contributing

Issues and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md).
Security issues: see [SECURITY.md](SECURITY.md).

## How this was built

engram was built with heavy help from AI coding tools. See [AI_USAGE.md](AI_USAGE.md).

## License

[Apache 2.0](LICENSE). Made by [Harsh Patadia](https://harshpatadia.com).
