"""engram CLI.

  engram init                          create graph indices
  engram log "text" -p project         record a decision or learning by hand
  engram capture transcript.jsonl -p project
  engram recall "query" -p project [--all]
"""

import argparse
import asyncio
from pathlib import Path

from engram.capture import transcript_text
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
            text = transcript_text(Path(args.transcript))
            if not text.strip():
                print("Nothing to capture.")
                return
            await store.remember(text, args.project, source="claude-session")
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
    parser = argparse.ArgumentParser(prog="engram")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    log = sub.add_parser("log")
    log.add_argument("text")
    log.add_argument("-p", "--project", default=GLOBAL_GROUP)
    cap = sub.add_parser("capture")
    cap.add_argument("transcript")
    cap.add_argument("-p", "--project", default=GLOBAL_GROUP)
    rec = sub.add_parser("recall")
    rec.add_argument("query")
    rec.add_argument("-p", "--project", default=GLOBAL_GROUP)
    rec.add_argument("--all", action="store_true", help="include demoted and superseded memories")
    asyncio.run(_run(parser.parse_args()))


if __name__ == "__main__":
    main()
