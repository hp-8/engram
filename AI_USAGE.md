# AI usage disclosure

engram was built with heavy use of AI coding tools, mainly Claude Code (Anthropic).

## What that means in practice

- **Direction is human.** The problem, the product decisions (typed memories, forgetting as
  demotion, the agent doing extraction, local only storage, choosing Graphiti as the optional
  engine) and every tradeoff were decided by the author, Harsh Patadia.
- **Most of the code and docs were AI written.** The Python package, tests, system design doc, README
  and website were largely written by Claude Code from the author's instructions, then reviewed,
  run and revised.
- **It was tested, not just generated.** The core flows (remember, recall, supersession, redaction,
  embedding fallback, the session hook) were run end to end during development. Some paths are not
  yet tested on real machines; those are listed as open risks in the
  [system design](docs/system-design.md#11-open-risks).

## Why say this

You should know how a tool that stores your project's memory was made before you trust it with
that. If you find something that looks generated and wrong, please open an issue.
