"""`view` and the geometric query tools (geoquery/) in a
harness session: view, contacts, move_test, removal_directions, tool_access,
interference, measure.

Each works on a STEP file in the agent's workspace - the hand-in
handin/assembly.step unless the call names another. A file whose content
changed since the last call is copied to <session>/queries/model_NN.step
first, so every answer can be traced to the model it was about; the queries
run in one long-lived process (geoquery.worker) that keeps the last model
loaded. Every call is kept under <session>/queries/NN/ (question, answer,
which model file, seconds; a view's image)."""
from __future__ import annotations

import hashlib
import json
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

from .config import ROOT

QUERY_TOOLS = ["contacts", "move_test", "removal_directions", "tool_access", "interference", "measure"]
TIMEOUT = 900.0          # s per query


class QueryTools:
    def __init__(self, session, sdir: Path):
        self.session, self.base = session, Path(sdir) / "queries"
        self.snapshots: dict[str, Path] = {}      # content hash -> copy under queries/
        self.proc: subprocess.Popen | None = None
        self.lines: queue.Queue | None = None

    # -- the model file ----------------------------------------------------------

    def _step(self, file: str | None) -> tuple[Path | None, str]:
        from .construction.client import HandinMissing
        try:
            data, rel = self.session.step_file(file)
        except HandinMissing as exc:
            return None, str(exc)
        digest = hashlib.sha1(data).hexdigest()
        if digest in self.snapshots and self.snapshots[digest].is_file():
            return self.snapshots[digest], "unchanged file"
        self.base.mkdir(parents=True, exist_ok=True)
        n = 1 + len(list(self.base.glob("model_*.step")))
        dst = self.base / f"model_{n:02d}.step"
        dst.write_bytes(data)
        self.snapshots[digest] = dst
        return dst, f"new model file ({rel})"

    # -- the worker ------------------------------------------------------------

    def _start(self) -> None:
        py = ROOT / ".venv" / "bin" / "python"
        self.proc = subprocess.Popen([str(py if py.exists() else sys.executable), "-m", "geoquery.worker"],
                                     cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.lines = queue.Queue()
        out = self.proc.stdout

        def pump():
            for line in out:
                self.lines.put(line)
            self.lines.put(None)
        threading.Thread(target=pump, daemon=True).start()

    def _stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.kill()
        self.proc = None

    def _ask_worker(self, req: dict) -> dict:
        if self.proc is None or self.proc.poll() is not None:
            self._start()
        self.proc.stdin.write(json.dumps(req) + "\n")
        self.proc.stdin.flush()
        try:
            line = self.lines.get(timeout=TIMEOUT)
        except queue.Empty:
            self._stop()
            return {"ok": False, "text": f"the query did not finish within {TIMEOUT:g} s"}
        if line is None:
            self._stop()
            return {"ok": False, "text": "the query program stopped unexpectedly"}
        return json.loads(line)

    # -- one call --------------------------------------------------------------

    def ask(self, tool: str, args: dict, file: str | None = None) -> tuple[str, Path | None]:
        """(answer text, image path or None)."""
        t0 = time.time()
        self.base.mkdir(parents=True, exist_ok=True)
        n = 1 + max((int(p.name) for p in self.base.iterdir() if p.is_dir() and p.name.isdigit()), default=0)
        qdir = self.base / f"{n:02d}"
        qdir.mkdir()
        step, how = self._step(file)
        rec = {"tool": tool, "args": args, "file": file, "model": step.name if step else None, "how": how}
        image = None
        if step is None:
            text = f"{tool}: {how}"
            ans = {"ok": False}
        else:
            req_args = dict(args)
            if tool == "view":
                req_args["out"] = str(qdir / "view.png")
            ans = self._ask_worker({"step": str(step), "tool": tool, "args": req_args})
            text = ans.get("text", "")
            if not ans.get("ok"):
                text = f"{tool}: the query program itself failed (a problem of the program, not of your model): {text}"
            if ans.get("image") and Path(ans["image"]).is_file():
                image = Path(ans["image"])
        text = text.replace(str(ROOT) + "/", "").replace(str(ROOT), "")
        text = text.replace(str(self.session.workspace) + "/", "")
        rec.update(ok=bool(ans.get("ok")), seconds=round(time.time() - t0, 1), query_seconds=ans.get("seconds"))
        (qdir / "query.json").write_text(json.dumps(rec, indent=1))
        (qdir / "reply.txt").write_text(text)
        if ans.get("trace"):
            (qdir / "trace.txt").write_text(ans["trace"])
        return text, image

    def close(self) -> None:
        self._stop()
