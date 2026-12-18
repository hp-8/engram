# engram

Engineering memory for any AI coding agent. engram pulls the decisions, learnings and
preferences out of your agent sessions and keeps them across projects. It also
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

## Works with any agent

Two ways in, and neither is tied to one vendor:

- **MCP** (`engram-mcp`): any agent that speaks MCP can `recall` and `remember` live.
  That includes Claude Code, Codex, Cursor, Windsurf, Devin, Cline and most others.
  Meta's Muse Code is reported to take MCP servers through an `mcp_servers` block in its
  settings file (stdio is enough for engram). Not yet verified first hand.
- **Capture**: feed in a finished session from a file or stdin. JSONL chat logs (Claude Code,
  Codex and most OpenAI style logs) and plain text or markdown exports work out of the box.

```bash
engram capture ~/.claude/projects/<project>/<session>.jsonl -p myproject -a claude-code
engram capture ~/.codex/sessions/<session>.jsonl -p myproject -a codex
cat cursor-export.md | engram capture - -p myproject -a cursor
```

### Automatic capture on session end

`engram hook` captures in the background and never blocks or fails your agent. Claude Code,
in `~/.claude/settings.json`:

```json
{
  "hooks": {
    "SessionEnd": [{ "hooks": [{ "type": "command", "command": "engram hook -a claude-code" }] }]
  }
}
```

Any other agent that can run a command after a session:

```bash
engram hook -a codex --transcript path/to/session.jsonl --cwd path/to/project
```

The project name comes from the git repo you were working in. Small sessions are skipped,
and errors go to `~/.engram/hook.log`.

A new agent with an unusual format needs one small adapter in `src/engram/capture.py`.

## Layout

```
src/engram/
  records.py         record types and extraction instructions
  forgetting.py      decay, reinforcement and surfacing policy
  store.py           Graphiti wrapper (remember / recall)
  capture.py         session adapters (jsonl, text, stdin)
  hook.py            background capture on session end
  secrets_filter.py  redaction before writes
  usage.py           local reinforcement ledger (sqlite)
  cli.py, mcp_server.py
```

## Roadmap

- [x] Session end hook that captures automatically
- [ ] Consolidation: merge near duplicate learnings into one stronger record
- [ ] Ask the user to confirm suggested supersessions
- [ ] Proactive recall: surface relevant decisions when a session starts in a project
- [ ] Choose a lighter default backend (FalkorDB or embedded) so Docker isn't required
