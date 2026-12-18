# Contributing to engram

Thanks for wanting to help. engram is small on purpose, so the bar is: does it make an agent's
memory more useful, more private, or easier to set up?

## Good first contributions

- Try engram with an agent we haven't tested and report how it went (Windsurf, Devin, Cline, Zed, Muse Code).
- A config snippet for another MCP client in the README.
- A capture adapter for an agent's session format in `src/engram/capture.py`.
- Better secret patterns in `src/engram/secrets_filter.py`.
- Bug reports with steps to reproduce.

For anything bigger (a new engine, changes to the forgetting model, new MCP tools), open an issue
first so we can agree on the shape before you write code.

## Setup

```bash
git clone https://github.com/hp-8/engram && cd engram
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Add `[embeddings]` to try semantic recall locally. The landing page lives in `site/` (Next.js):
`cd site && npm install && npm run dev`.

## Guidelines

- Keep it lean. Prefer a small change that solves the real problem over a framework.
- Never weaken privacy: memories stay local, secrets get redacted, no telemetry.
- Tests guard what can silently hurt users (forgetting policy, redaction, data loss). Add one when you touch those.
- Plain, direct writing in docs and messages.
- One logical change per pull request, with a short description of why.

## Using AI tools

AI assisted contributions are welcome. You are responsible for every line you submit: read it,
run it, and make sure you can explain it. Say in the PR description if a large part was AI written.
See [AI_USAGE.md](AI_USAGE.md) for how the project itself uses AI.

## Conduct

Be kind and assume good intent. Harassment or personal attacks get you removed from the project.
