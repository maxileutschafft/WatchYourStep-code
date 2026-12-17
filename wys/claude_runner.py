"""claude -p, the one way both conditions call the model.

No API key: this uses the local Claude Code subscription CLI. Always
--output-format stream-json: the last line is the result object (session id,
usage, final text), every line before it one turn event. Each event is
appended to `transcript` as it arrives - {"time_utc", "event"} per line - so
a long session leaves a readable trail even if it is killed, and the live
report (construction/report.py) can show what the agent wrote between tool
calls.

Isolation (wys/isolation.py):
  the pinned CLI   [isolation] claude_bin, DISABLE_AUTOUPDATER=1
  --tools          only the built-in tools the request names ("" = none)
  --strict-mcp-config
                   only the MCP servers of mcp_config_path (none without one),
                   so the user's own connectors never reach a run
  --disable-slash-commands
                   no skills
  --setting-sources ""
                   none of the user's or a project's settings: no CLAUDE.md,
                   hooks, plugins, permissions, model or effort defaults
  CLAUDE_CODE_DISABLE_AUTO_MEMORY / CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS
                   no project memory, no git status or commit messages
  CLAUDE_CONFIG_DIR
                   config.toml [isolation] claude_config_dir when set: only its
                   login, settings stay off through --setting-sources
  api_log          every raw request scanned for leaked context, the first kept
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .config import account_env, claude_bin, section
from .isolation import RequestLog

ISOLATION_ENV = {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS": "1",
                 "DISABLE_AUTOUPDATER": "1"}

@dataclass
class RunRequest:
    # Plain text, or a list of content blocks (text + base64 images), which
    # is sent as one stream-json user message - how the naked condition sees
    # the figures without having a Read tool.
    prompt: str | list[dict]
    model: str
    effort: str
    timeout: int = 1800
    cwd: str | None = None
    session_id: str | None = None          # start a NEW session pinned to this id
    resume_session_id: str | None = None   # continue an existing session
    tools: list[str] = field(default_factory=list)          # built-in tools offered (--tools)
    allowed_tools: list[str] = field(default_factory=list)  # pre-approved (incl. mcp__*)
    disallowed_tools: list[str] = field(default_factory=list)
    mcp_config_path: str | None = None
    transcript: Path | None = None
    env: dict = field(default_factory=dict)                 # extra environment for claude -p
    api_log: Path | None = None            # folder for the raw requests (wys/isolation.py)


@dataclass
class RunResult:
    ok: bool
    text: str
    session_id: str | None = None
    usage: dict | None = None
    cost_usd: float | None = None
    num_turns: int | None = None
    returncode: int | None = None
    error: str | None = None
    tool_calls: list[dict] = field(default_factory=list)


def _argv(req: RunRequest) -> list[str]:
    cmd = [claude_bin(), "-p"]
    if req.session_id:
        cmd += ["--session-id", req.session_id]
    elif req.resume_session_id:
        cmd += ["--resume", req.resume_session_id]
    if req.model:
        cmd += ["--model", req.model]
    if req.effort:
        cmd += ["--effort", req.effort]
    cmd += ["--tools", ",".join(req.tools), "--strict-mcp-config", "--disable-slash-commands",
            "--setting-sources", ""]
    if req.mcp_config_path:
        cmd += ["--mcp-config", req.mcp_config_path]
    if req.allowed_tools:
        cmd += ["--allowedTools", *req.allowed_tools]
    if req.disallowed_tools:
        cmd += ["--disallowedTools", *req.disallowed_tools]
    if isinstance(req.prompt, list):
        cmd += ["--input-format", "stream-json"]
    cmd += ["--output-format", "stream-json", "--verbose"]
    return cmd


def _stdin(req: RunRequest) -> str:
    if isinstance(req.prompt, list):
        msg = {"type": "user", "message": {"role": "user", "content": req.prompt}}
        return json.dumps(msg) + "\n"
    return req.prompt


def run(req: RunRequest) -> RunResult:
    env = os.environ.copy()
    for key in ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_EFFORT"):
        env.pop(key, None)
    env.setdefault("ENABLE_TOOL_SEARCH", "false")    # keep the few MCP tools loaded up front
    env.pop("CLAUDE_CONFIG_DIR", None)           # only the account's own folder, never an inherited one
    env.update(account_env())                    # [isolation] claude_config_dir (default: the CLI's own login)
    env.update(ISOLATION_ENV)
    env.update(req.env)
    reqlog = None
    if req.api_log and section("isolation").get("log_api_requests", True):
        reqlog = RequestLog(req.api_log, Path(req.api_log).parent / "api_requests.json")
        env.update(reqlog.env())
        reqlog.start()

    proc = subprocess.Popen(_argv(req), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, cwd=req.cwd, env=env,
                            start_new_session=True)
    lines: list[str] = []
    stderr: list[str] = []
    sink = open(req.transcript, "a", encoding="utf-8") if req.transcript else None

    def drain_out():
        for line in proc.stdout:
            lines.append(line)
            if sink and line.strip().startswith("{"):
                try:
                    ev = json.loads(line)
                except Exception:
                    continue
                sink.write(json.dumps({"time_utc": datetime.now(timezone.utc).isoformat(),
                                       "event": ev}) + "\n")
                sink.flush()

    def drain_err():
        for line in proc.stderr:
            stderr.append(line)

    threads = [threading.Thread(target=drain_out, daemon=True),
               threading.Thread(target=drain_err, daemon=True)]
    for t in threads:
        t.start()
    try:
        proc.stdin.write(_stdin(req))
        proc.stdin.close()
    except (BrokenPipeError, OSError):
        pass
    timed_out = False
    try:
        proc.wait(timeout=req.timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(proc.pid, signal.SIGKILL)
        proc.wait()
    for t in threads:
        t.join(timeout=5)
    if sink:
        sink.close()
    if reqlog:
        reqlog.stop()
    return _parse(req, lines, "".join(stderr), proc.returncode, timed_out)


def _parse(req: RunRequest, lines: list[str], stderr: str, code: int | None,
           timed_out: bool) -> RunResult:
    events = []
    for line in lines:
        line = line.strip()
        if line.startswith("{"):
            try:
                events.append(json.loads(line))
            except Exception:
                pass
    tool_calls = [{"name": b.get("name"), "input": b.get("input")}
                  for ev in events if ev.get("type") == "assistant"
                  for b in (ev.get("message") or {}).get("content") or []
                  if b.get("type") == "tool_use"]
    result = next((ev for ev in reversed(events) if ev.get("type") == "result"), None)
    sid = (result or {}).get("session_id") or req.session_id or req.resume_session_id
    if timed_out:
        return RunResult(ok=False, text="", session_id=sid, returncode=code, tool_calls=tool_calls,
                         error=f"timed out after {req.timeout}s")
    if result is None:
        return RunResult(ok=False, text="", session_id=sid, returncode=code, tool_calls=tool_calls,
                         error=f"claude -p exit {code}, no result: {stderr.strip()[:800]}")
    text = (result.get("result") or "").strip()
    return RunResult(ok=not result.get("is_error") and code == 0, text=text, session_id=sid,
                     usage=result.get("usage"), cost_usd=result.get("total_cost_usd"),
                     num_turns=result.get("num_turns"), returncode=code, tool_calls=tool_calls,
                     error=(None if code == 0 and not result.get("is_error")
                            else f"claude -p exit {code}: {text[:300] or stderr.strip()[:500]}"))
