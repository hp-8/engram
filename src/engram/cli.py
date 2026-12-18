"""engram CLI.

  engram init                          create graph indices
  engram log "text" -p project         record a decision or learning by hand
  engram capture <file|-> -p project -a codex
  engram recall "query" -p project [--all]
  engram hook [-a agent] [--transcript file --cwd dir]   session end hook, runs in background
"""

import argparse
import asyncio
import sys

from engram.capture import ADAPTERS, read_session
from engram.store import GLOBAL_GROUP, Store


async def _run(args: argparse.Namespace) -> None:
    store = Store()
    try:
        if args.command == "init":
            await store.setup()
            print("Indices ready.")
        elif args.command == "log":
            await store.remember(args.text, args.project, source="manual")
            print("Recorded.")
        elif args.command == "capture":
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
                print(f"[{m.kind} | {m.project} | {m.score:.2f}]{flag} {m.fact}")
    finally:
        await store.close()


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "hook":
        hook_parser = argparse.ArgumentParser(prog="engram hook")
        hook_parser.add_argument("-a", "--agent", default="claude-code")
        hook_parser.add_argument("--transcript")
        hook_parser.add_argument("--cwd")
        hook_args = hook_parser.parse_args(sys.argv[2:])
        from engram.hook import run

        run(hook_args.agent, hook_args.transcript, hook_args.cwd)
        return
    parser = argparse.ArgumentParser(prog="engram")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    log = sub.add_parser("log")
    log.add_argument("text")
    log.add_argument("-p", "--project", default=GLOBAL_GROUP)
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
