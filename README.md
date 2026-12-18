# engram

Engineering memory for AI coding sessions. engram pulls the decisions, learnings and
preferences out of your Claude sessions and keeps them across projects. It also
forgets in a sensible way, so old, wrong or unused knowledge stops getting in your way.

Built on [Graphiti](https://github.com/getzep/graphiti) (Apache 2.0).

## The idea

**Typed records, not summaries.** Extraction looks for three kinds of record:

| Type | Example | How it forgets |
|------|---------|----------------|
| Decision | "Chose Postgres over Redis for queues because we already run it" | Never decays. Goes away only when a newer decision replaces it |
| Learning | "Supabase RLS returns empty rows instead of erroring" | Fades with a 90 day half life unless it keeps proving useful |
| Preference | "No emojis in UI copy" | Fades slowly, with a 365 day half life |

A session with nothing durable in it should produce nothing.

**Forgetting is demotion, not deletion.** Every record stays in the graph. Salience only
decides whether it shows up on its own:

- *Supersession*: Graphiti marks a contradicted fact with `invalid_at`. It drops out of
  default recall but remains as history.
- *Decay*: each record type has its own half life (see `src/engram/forgetting.py`).
- *Reinforcement*: each time a memory comes back in recall its score goes up, so
  useful knowledge stays near the top.

`engram recall --all` shows everything, including demoted and superseded records.

**Public tool, private data.** This repo holds only code. Your memory lives in a local
graph database and in `ENGRAM_HOME` (default `~/.engram`), and secrets are redacted
before anything is written.

## Quickstart

```bash
cp .env.example .env            # add OPENAI_API_KEY (Graphiti's default LLM)
docker compose up -d            # local Neo4j
pip install -e ".[dev]"
engram init
engram log "Decided to use Graphiti over Mem0 because of temporal supersession" -p engram
engram recall "why graphiti" -p engram
```

Capture a Claude Code session:

```bash
engram capture ~/.claude/projects/<project>/<session>.jsonl -p myproject
```

Use from Claude Code as an MCP server:

```bash
claude mcp add engram -- engram-mcp
```

## Layout

```
src/engram/
  records.py         record types and extraction instructions
  forgetting.py      decay, reinforcement and surfacing policy
  store.py           Graphiti wrapper (remember / recall)
  capture.py         Claude Code transcript reader
  secrets_filter.py  redaction before writes
  usage.py           local reinforcement ledger (sqlite)
  cli.py, mcp_server.py
```

## Roadmap

- [ ] Session end hook that captures automatically
- [ ] Consolidation: merge near duplicate learnings into one stronger record
- [ ] Ask the user to confirm suggested supersessions
- [ ] Proactive recall: surface relevant decisions when a session starts in a project
- [ ] Choose a lighter default backend (FalkorDB or embedded) so Docker isn't required
