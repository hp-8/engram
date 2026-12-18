# engram system design

Status: v0.1, December 2026. Describes what is built, why, and where it is going.

## 1. Problem

Coding agents forget everything between sessions. The decisions behind a codebase, the
traps someone already fell into, and the owner's standing preferences live only in
people's heads or in chat logs nobody reads again. Existing memory tools mostly add
things forever, so retrieval gets worse over time, and most target chat personalization
rather than engineering knowledge.

engram is long term engineering memory that:

1. Captures **typed, durable knowledge** (decisions, learnings, preferences), not summaries.
2. Works with **any coding agent**.
3. **Forgets sensibly**: old, wrong or unused knowledge stops surfacing, but nothing is lost.
4. Is a **public tool with private data**, usable with **no API keys**.

## 2. Requirements

| Kind | Requirement |
|------|-------------|
| Functional | Record a decision, learning or preference with project scope |
| Functional | Recall by meaning, not just exact words, across a project plus global scope |
| Functional | Replace a record with a newer one while keeping history |
| Functional | Work from any MCP capable agent and from a terminal |
| Non functional | Zero keys, zero servers, zero GPU in the default setup |
| Non functional | Recall fast enough to run at the start of every session (well under 1 s) |
| Non functional | No user data in the repo, no secrets in storage, no telemetry by default |
| Non functional | Never block or break the agent, even when parts fail |

Out of scope for now: multi user sync, a hosted service, a UI.

## 3. Architecture

```mermaid
flowchart LR
    subgraph Agents["Any coding agent"]
        CC[Claude Code]
        CX[Codex]
        CU[Cursor / Windsurf / Devin / Muse Code ...]
    end
    T[Terminal]

    subgraph engram
        MCP["MCP server<br/>recall, remember<br/>+ standing instructions"]
        CLI["CLI<br/>log, recall"]
        ENG{"engine.py<br/>ENGRAM_ENGINE"}
        RED[secrets_filter]
        FG[forgetting policy]

        subgraph Agent["agent engine (default)"]
            LS[("SQLite<br/>records + FTS5<br/>+ embedding blobs")]
            EMB["CPU embeddings<br/>bge-small, optional"]
        end

        subgraph Graphiti["graphiti engine (optional)"]
            CAP["capture adapters<br/>jsonl, text, stdin"]
            HOOK[session end hook]
            GS["Graphiti<br/>LLM extraction"]
            GDB[("embedded FalkorDB<br/>or FalkorDB / Neo4j")]
            LEDGER[("usage ledger<br/>SQLite")]
        end
    end

    CC & CX & CU <--> MCP
    T --> CLI
    MCP & CLI --> ENG
    ENG --> RED --> LS
    ENG --> RED
    LS <--> EMB
    LS --> FG
    HOOK --> CAP --> GS --> GDB
    GS --> FG
    FG --> LEDGER
```

Everything runs on the user's machine. Data lives under `ENGRAM_HOME` (default `~/.engram`).

## 4. The two engines

The key design choice is **who does extraction**.

| | agent engine (default) | graphiti engine (optional) |
|---|---|---|
| Who extracts | The coding agent, live, through MCP | engram's own LLM, after the session |
| Needs | Nothing. Embeddings optional | An LLM key or a local model, plus embeddings |
| Storage | One SQLite file | Embedded FalkorDB file, or a server |
| Capture | Agent calls `remember` | Hook or `engram capture` over raw logs |
| Supersession | Agent passes `supersedes` id | Graphiti detects contradictions, sets `invalid_at` |
| Strength | Free, accurate (the agent was there), any agent | Works even when the agent doesn't cooperate |
| Weakness | Depends on the agent following instructions | Cost, setup, noisier extraction |

The agent engine is the default because the agent already understood the session, the
user already pays for it, and it removes every setup barrier. Graphiti stays for users who
want fully passive capture.

## 5. Data model (agent engine)

```
records
  id             text  primary key (12 hex chars)
  kind           text  Decision | Learning | Preference
  project        text  repo name, or "global"
  fact           text  one self contained sentence (redacted)
  reason         text  why (redacted)
  rejected       text  alternatives not chosen (redacted)
  created_at     text  ISO time
  superseded_by  text  id of the record that replaced this one, or null
  uses           int   times returned by recall (reinforcement)
  last_used      text  ISO time of last recall (decay clock)
  embedding      blob  float32 vector, null until embedded

records_fts  (FTS5, porter stemming): fact, reason, rejected, project
```

Project scoping: every recall searches the asked project plus `global`, so cross project
preferences always apply.

## 6. Key flows

### Remember

1. Agent calls `remember(kind, fact, project, reason, rejected, supersedes)`.
2. Text fields pass through `secrets_filter.redact` (API keys, tokens, JWTs, private keys,
   `password=` style pairs).
3. Row and FTS entry are written in one transaction. If embeddings are available, the
   vector is stored too.
4. If `supersedes` is set, the old record gets `superseded_by`. Nothing is deleted.

### Recall

1. **Keyword retrieval**: FTS5 BM25 over the project and global scope.
2. **Semantic retrieval**: cosine similarity between the query vector and stored vectors,
   with a floor of 0.3 to drop noise. Records without vectors are backfilled first.
3. **Fusion**: reciprocal rank fusion (k = 60) of both lists.
4. **Forgetting**: each candidate gets a salience score (section 7). Below the surface
   threshold, or superseded, it is hidden unless `include_forgotten` is set.
5. **Final order**: salience weighted by retrieval position.
6. **Reinforcement**: returned records get `uses + 1` and a fresh `last_used`.

### Session end (graphiti engine)

The hook reads the agent's hook JSON (or flags), skips sessions under 2 KB, works out the
project from the git root, then starts capture in a **detached process** and returns
immediately. Errors go to `hook.log`. In agent mode the hook is a no-op.

## 7. Forgetting model

Forgetting means **demotion, never deletion**.

```
salience = base(kind) * decay * reinforcement      (0 if superseded)
decay         = 0.5 ^ (days since last use / half life)   (1 if no half life)
reinforcement = 1 + 0.25 * ln(1 + uses)
surface if salience >= 0.25
```

| Kind | Base | Half life | Reasoning |
|------|------|-----------|-----------|
| Decision | 1.0 | none | An old architectural decision can be the most valuable note you have. It leaves only when replaced |
| Learning | 0.9 | 90 days | Library quirks and version details go stale |
| Preference | 0.8 | 365 days | Taste changes slowly |

Decay runs from `last_used`, not `created_at`, so knowledge that keeps being useful stays
alive. Mechanisms from human memory research map directly: supersession is
reconsolidation, decay is the forgetting curve, reinforcement is retrieval practice.
Consolidation (merging near duplicates) is planned.

## 8. Privacy and safety

- **Public tool, private data**: the repo holds code only. All memory is under `ENGRAM_HOME`.
- **Redaction before every write**, in both engines.
- **No telemetry**: Graphiti's PostHog telemetry is switched off at import unless the user opts in.
- **Never break the agent**: hook errors are swallowed and logged. Failed embedding model
  loads fall back to keyword search and are cached for 24 hours, so recall stays fast
  (measured: 13 s on the first failed load, then under 0.1 s).
- **Known risk**: the MCP server exposes all memory to whichever agent connects. Fine on a
  personal machine. Shared or cloud agents would need a scope or a `shareable` filter.

## 9. Scale and performance

The semantic step is brute force cosine in Python over every embedded record in scope.

| Records | Expected recall cost | Action |
|---------|---------------------|--------|
| up to ~5k | tens of ms | fine as is |
| ~5k to 50k | noticeable | move vectors into numpy or sqlite-vec |
| beyond | slow | vector index (sqlite-vec, or the graphiti engine) |

One developer writing a few records a day stays in the first row for years.

## 10. Decisions and tradeoffs

| Decision | Chosen | Rejected | Why |
|----------|--------|----------|-----|
| Who extracts | The agent | A background LLM | No keys, better context, works for everyone |
| Default store | SQLite + FTS5 | Graph DB | Zero setup, one file, fast enough |
| Optional engine | Graphiti | Mem0, Letta, Basic Memory | Temporal supersession model, Apache 2.0 (Basic Memory is AGPL) |
| Embeddings | fastembed, bge-small on CPU | API embeddings, no embeddings | Free, local, small |
| Agent support | MCP plus generic jsonl and text | One parser per agent | Formats churn, MCP is the standard |
| Forgetting | Typed policies, demotion | Time based deletion | Old decisions are often the most valuable |
| Tests | Two safety guards plus core flows | Full suite | Lean build, guard what can silently hurt |

## 11. Open risks

1. **Agent compliance**: some agents will not call `remember` reliably. Mitigation:
   standing MCP instructions now, a session end nudge later, graphiti engine as fallback.
2. **Extraction quality** is unmeasured until real sessions run.
3. **Embedding model** is untested on a real machine (blocked in the build environment).
4. **Muse Code** MCP support is reported, not verified.

## 12. Roadmap

1. Real use on a few projects, then tune the MCP instructions from what gets saved.
2. Proactive recall at session start in a project.
3. Consolidation of near duplicate learnings.
4. Confirmation step for suggested supersessions (graphiti engine).
5. `shareable` flag and scoped access for teams or showcasing.
