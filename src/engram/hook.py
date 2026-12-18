"""Session end hook. Any agent that can run a command when a session ends can use it.

Reads hook JSON on stdin (Claude Code format: transcript_path, cwd) or takes flags,
then captures in a detached background process so the agent never waits on the LLM.
It never fails the agent: every error is swallowed and logged to ENGRAM_HOME.
"""

import json
import subprocess
import sys
from pathlib import Path

from engram.config import Config

MIN_BYTES = 2_000  # sessions smaller than this rarely hold anything durable


def _project_for(cwd: str) -> str:
    try:
        top = subprocess.run(
            ["git", "-C", cwd, "rev-parse", "--show-toplevel"], capture_output=True, text=True, timeout=5
        ).stdout.strip()
        return Path(top or cwd).name or "global"
    except Exception:
        return Path(cwd).name or "global"


def run(agent: str, transcript: str | None, cwd: str | None) -> None:
    config = Config.load()
    log = config.home / "hook.log"
    try:
        if transcript is None and not sys.stdin.isatty():
            event = json.loads(sys.stdin.read() or "{}")
            transcript = event.get("transcript_path")
            cwd = cwd or event.get("cwd")
        if not transcript or not Path(transcript).is_file() or Path(transcript).stat().st_size < MIN_BYTES:
            return
        project = _project_for(cwd or str(Path.cwd()))
        with log.open("a") as out:
            subprocess.Popen(
                [sys.executable, "-m", "engram.cli", "capture", transcript, "-p", project, "-a", agent],
                stdout=out,
                stderr=out,
                stdin=subprocess.DEVNULL,
                start_new_session=True,
            )
    except Exception as exc:  # never break the agent's session
        with log.open("a") as out:
            out.write(f"hook error: {exc!r}\n")
