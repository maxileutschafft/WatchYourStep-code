"""What a run's agent sees besides its task, and the proof of it.

claude -p adds context of its own to every request: CLAUDE.md files from the
working directory upwards and from ~/.claude, the project's auto memory, git
status and recent commits, the user's settings, hooks and plugins.
claude_runner cuts them off:

    --setting-sources ""                    no user/project/local settings:
                                            no CLAUDE.md, hooks, plugins, model or
                                            effort defaults of the user
    CLAUDE_CODE_DISABLE_AUTO_MEMORY=1       no auto memory
    CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1  no git status, no commits
    DISABLE_AUTOUPDATER=1 + a pinned CLI    the same Claude Code in every run
    run dirs outside the repo               ([isolation] runs_root)

and records the proof: with OTEL_LOG_RAW_API_BODIES Claude Code writes every
raw request to the run dir; RequestLog scans each one for the markers of the
sources above while the run goes on, keeps the first request (system prompt,
tools, the opening message) and deletes the rest (a long harness run sends
hundreds, each with every screenshot so far). api_requests.json holds the
counts; any marker found is a leak and is printed at once.

The agent's code runs only in the sandbox of `run` (wys/sandbox.py).
"""
from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path

from .config import ROOT

HOME = Path.home()


def markers() -> dict[str, re.Pattern]:
    """Name -> pattern of everything that must not reach a run. Taken from the
    sources themselves where they exist, so the list follows them."""
    out = {
        "claude_md_header": re.compile(r"Contents of \S*(CLAUDE|AGENTS)\.md"),
        "claude_md_context": re.compile(r"#\s*claudeMd"),
        "git_status": re.compile(r"#\s*gitStatus|Current branch:|Recent commits:"),
        "auto_memory": re.compile(r"persistent,? file-based memory|MEMORY\.md|# auto memory", re.I),
        "skills_listing": re.compile(r"skills are available for use with the Skill tool"),
        "tripwire": re.compile(r"WYS_ISOLATION_TRIPWIRE"),
        # Codex (wys/codex_runner.py): project docs, skills, the user's skill folder
        "agents_md_context": re.compile(r"AGENTS\.md instructions for"),
        "codex_skills": re.compile(r"<skills_instructions>|\.agents/skills"),
    }
    for name, path in (("repo_claude_md", ROOT / "CLAUDE.md"), ("global_claude_md", HOME / ".claude" / "CLAUDE.md"),
                       ("global_agents_md", HOME / ".codex" / "AGENTS.md")):
        line = _first_line(path)
        if line:
            out[name] = re.compile(re.escape(line))
    titles = []                    # the auto memory of this repo
    for mem in (HOME / ".claude" / "projects").glob("*/memory/MEMORY.md"):
        if mem.parent.parent.name.endswith("-" + ROOT.name):
            titles += re.findall(r"^- \[([^\]]{12,})\]", mem.read_text(encoding="utf-8"), re.M)
    if titles:
        out["project_memory"] = re.compile("|".join(re.escape(t) for t in titles))
    return out


def _first_line(path: Path) -> str | None:
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip().lstrip("#").strip()
            if len(line) >= 12:
                return line
    except OSError:
        return None
    return None


class RequestLog:
    """Sweeps a raw-request folder while claude -p runs (see module doc)."""

    def __init__(self, folder: Path, summary: Path, every: float = 15.0):
        self.dir, self.summary, self.every = Path(folder), Path(summary), every
        self.dir.mkdir(parents=True, exist_ok=True)
        self.patterns = markers()
        old = json.loads(self.summary.read_text()) if self.summary.exists() else {}
        self.requests = int(old.get("requests", 0))
        self.leaks: dict[str, int] = dict(old.get("leaks", {}))
        self.examples: dict[str, str] = dict(old.get("examples", {}))
        self.kept = old.get("kept")
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)

    def env(self) -> dict:
        return {"OTEL_LOG_RAW_API_BODIES": f"file:{self.dir}"}

    def start(self) -> "RequestLog":
        self._thread.start()
        return self

    def stop(self) -> dict:
        self._stop.set()
        if self._thread.is_alive():
            self._thread.join(timeout=30)
        self.sweep(final=True)
        return self.write()

    def _loop(self):
        while not self._stop.wait(self.every):
            try:
                self.sweep()
            except Exception:
                pass

    def sweep(self, final: bool = False) -> None:
        now = time.time()
        files = sorted((p for p in self.dir.glob("*.json") if p.name != "first_request.json"),
                       key=lambda p: p.stat().st_mtime)
        for p in files:
            if not final and now - p.stat().st_mtime < 3:      # may still be written
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            if p.name.endswith(".request.json"):
                self.requests += 1
                for name, pat in self.patterns.items():
                    hits = pat.findall(text)
                    if hits:
                        if not self.leaks.get(name):
                            m = pat.search(text)
                            self.examples[name] = text[max(0, m.start() - 120):m.end() + 120]
                            print(f"WARNING: isolation leak in a model request - {name}: "
                                  f"{self.examples[name][:200]!r}", flush=True)
                        self.leaks[name] = self.leaks.get(name, 0) + len(hits)
                if self.kept is None:
                    p.rename(self.dir / "first_request.json")
                    self.kept = "first_request.json"
                    continue
            p.unlink(missing_ok=True)

    def write(self) -> dict:
        out = {"requests": self.requests, "clean": not any(self.leaks.values()), "leaks": self.leaks,
               "examples": self.examples, "kept": self.kept, "markers": sorted(self.patterns)}
        self.summary.write_text(json.dumps(out, indent=1))
        return out


def outcome(run_dir: Path) -> dict:
    """For session.json: how the run was isolated and whether it held -
    leaks found in the requests."""
    from .config import RUNS, claude_bin
    run_dir = Path(run_dir)
    try:
        harness = json.loads((run_dir / "session.json").read_text()).get("cli")
    except (OSError, ValueError):
        harness = None
    from . import agent
    req = run_dir / "api_requests.json"
    summ = json.loads(req.read_text()) if req.exists() else None
    import subprocess
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout
    which = agent.cli(harness)
    try:                               # a record only: a CLI that cannot be found is noted, not raised
        if which == "codex":
            from .codex_runner import codex_bin
            cli = {"codex_bin": codex_bin()}
        elif which == "opencode":
            from .opencode_runner import opencode_bin
            cli = {"opencode_bin": opencode_bin()}
        else:
            cli = {"claude_bin": claude_bin()}
    except (FileNotFoundError, KeyError) as exc:
        cli = {f"{which}_bin": None, "cli_error": str(exc)}
    out = {"isolation": {**cli, "runs_root": str(RUNS),
                         "git_commit": git("rev-parse", "--short", "HEAD").strip(),
                         "git_dirty": sorted(l[3:] for l in git("status", "--porcelain").splitlines() if l.strip()),
                         "requests": summ and summ["requests"],
                         "requests_clean": summ and summ["clean"],
                         "leaks": summ and {k: v for k, v in summ["leaks"].items() if v}}}
    return out
