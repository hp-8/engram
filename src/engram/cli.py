"""engram CLI.

  engram log "fact" -k Decision -p project [--reason ..] [--rejected ..] [--supersedes id]
  engram recall "query" -p project [--all]
  engram capture <file|-> -p project -a codex      graphiti engine only
  engram hook [-a agent]                           graphiti engine only, runs in background
  engram init                                      graphiti engine only
"""

import argparse
import asyncio
import sys

from engram.engine import engine_name, open_store
from engram.local_store import GLOBAL_GROUP, KINDS

GRAPHITI_ONLY = "needs ENGRAM_ENGINE=graphiti. In agent mode your coding agent records through MCP."


async def _run(args: argparse.Namespace) -> None:
    if args.command in ("capture", "init") and engine_name() != "graphiti":
        print(f"engram {args.command} {GRAPHITI_ONLY}")
        return
    store = open_store()
    try:
        if args.command == "init":
            await store.setup()
            print("Indices ready.")
        elif args.command == "log":
            record_id = await store.remember_record(
                args.kind, args.text, args.project, args.reason, args.rejected, args.supersedes
            )
            print(f"Recorded {args.kind} [{record_id}].")
        elif args.command == "capture":
            from engram.capture import read_session

            text = read_session(args.source, args.format)
            if not text.strip():
                print("Nothing to capture.")
                return
            await store.remember(text, args.project, source=f"{args.agent}-session")
            print("Captured.")
        elif args.command == "recall":
            memories = await store.recall(args.query, [args.project], include_forgotten=args.all)
            if not memories:
                print("No memories found.")
            for m in memories:
                flag = " (superseded)" if m.superseded else ""
                print(f"[{m.uuid}] {m.kind} | {m.project} | {m.score:.2f}{flag}: {m.fact}")
    finally:
        await store.close()


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "hook":
        if engine_name() != "graphiti":
            return  # agent mode: the agent records through MCP, nothing to do here
        hook_parser = argparse.ArgumentParser(prog="engram hook")
        hook_parser.add_argument("-a", "--agent", default="claude-code")
        hook_parser.add_argument("--transcript")
        hook_parser.add_argument("--cwd")
        hook_args = hook_parser.parse_args(sys.argv[2:])
        from engram.hook import run

        run(hook_args.agent, hook_args.transcript, hook_args.cwd)
        return
    from engram.capture import ADAPTERS

    parser = argparse.ArgumentParser(prog="engram")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    log = sub.add_parser("log")
    log.add_argument("text")
    log.add_argument("-k", "--kind", default="Learning", choices=KINDS)
    log.add_argument("-p", "--project", default=GLOBAL_GROUP)
    log.add_argument("--reason", default="")
    log.add_argument("--rejected", default="")
    log.add_argument("--supersedes")
    cap = sub.add_parser("capture")
    cap.add_argument("source", help="session file, or - to read from stdin")
    cap.add_argument("-f", "--format", default="auto", choices=["auto", *ADAPTERS])
    cap.add_argument("-a", "--agent", default="agent", help="label only, e.g. claude-code, codex, cursor")
    cap.add_argument("-p", "--project", default=GLOBAL_GROUP)
    rec = sub.add_parser("recall")
    rec.add_argument("query")
    rec.add_argument("-p", "--project", default=GLOBAL_GROUP)
    rec.add_argument("--all", action="store_true", help="include demoted and superseded memories")
    asyncio.run(_run(parser.parse_args()))


if __name__ == "__main__":
    main()
