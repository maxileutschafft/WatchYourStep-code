"""The record of one harness session: every tool call in steps.jsonl (with its
image in steps/), the live report, and the hand-in.

The agent builds in its workspace with Python (build123d and fab, through
`run`); the hand-in is the STEP file fab.export writes to handin/assembly.step.
Nothing here builds or changes the model."""
from __future__ import annotations

import json
import shutil
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

from .. import workspace as _ws
from . import report

HANDIN = "handin/assembly.step"
_LOCK = threading.Lock()


class HandinMissing(FileNotFoundError):
    """No STEP file where the agent's tools look for one. The message is written for the agent."""


class Session:
    def __init__(self, session_id: str, session_dir: str | Path, workspace: str | Path | None = None):
        self.id = session_id
        self.dir = Path(session_dir)
        self.workspace = Path(workspace).resolve() if workspace else self.dir / "workspace"
        (self.dir / "steps").mkdir(parents=True, exist_ok=True)

    def _next_index(self) -> int:
        log = self.dir / "steps.jsonl"
        if not log.exists():
            return 1
        return sum(1 for line in log.read_text().splitlines() if line.strip()) + 1

    def log_step(self, name: str, args: dict, rec: dict, image: str | Path | None = None,
                 source: str = "agent") -> int:
        """Record one tool call (and its image) in steps.jsonl and rebuild the report."""
        with _LOCK:
            n = self._next_index()
            rel = None
            if image and Path(image).is_file():
                dest = self.dir / "steps" / f"{n:03d}_{name}{Path(image).suffix}"
                shutil.copy(image, dest)
                rel = f"steps/{dest.name}"
            entry = {"step": n, "op": name, "args": args, "source": source,
                     "time_utc": datetime.now(timezone.utc).isoformat(), "image": rel, **rec}
            with (self.dir / "steps.jsonl").open("a") as f:
                f.write(json.dumps(entry, default=str) + "\n")
            try:
                report.build(self.dir)
            except Exception as exc:  # the report must never break the session
                print(f"construction report failed: {exc}", file=sys.stderr)
            return n

    def step_file(self, file: str | None = None) -> tuple[bytes, str]:
        """(content, workspace path) of the STEP file a tool works on: `file` in the
        workspace, or the hand-in. Read without following symlinks (workspace.read_bytes):
        the tools work on this content, never on the agent's path."""
        rel = file or HANDIN
        if Path(rel).suffix.lower() not in (".step", ".stp"):
            raise HandinMissing(f"{rel!r} is not a STEP file")
        try:
            return _ws.read_bytes(self.workspace, rel), rel
        except _ws.WorkspaceError as exc:
            if not file and "does not exist" in str(exc):
                raise HandinMissing(f"there is no {HANDIN} yet - write it with fab.export(...)") from None
            raise HandinMissing(str(exc)) from None

    def collect_final(self) -> dict:
        """The hand-in into <session>/final/: assembly.step as the agent left it.
        Returns {"step": path} or {"error": why}."""
        final = self.dir / "final"
        final.mkdir(exist_ok=True)
        try:                       # never through a symlink: the hand-in is a plain file in the workspace
            data = _ws.read_bytes(self.workspace, HANDIN)
        except _ws.WorkspaceError as exc:
            return {"error": f"no usable {HANDIN} in the workspace: {exc}"}
        (final / "assembly.step").write_bytes(data)
        return {"step": str(final / "assembly.step")}
