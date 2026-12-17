#!/usr/bin/env python3
"""The harness: an agent CLI (OpenCode by default, or Claude Code / Codex) with a workspace,
a sandboxed shell with build123d and the fab helpers, a `view` tool and web
access. The agent builds the assembly in Python and writes it with fab.export
to handin/assembly.step. One agent call - when it ends, that file as it
stands is the hand-in. No rules, checks or nudges.

    python -m wys.run --task hand_screw_press
    python -m wys.run --task SL-02 --variant checklist_high --model claude-opus-5-5
    python -m wys.run --task SL-02 --harness claude

A variant (variants/<name>/variant.toml) changes prompt text, workspace
inputs, the shell environment, the extra tools or the effort without code.

Writes <runs_root>/<task>/<variant>/<timestamp>_<model>/:
    report.html          live timeline (tool calls, images, agent messages)
    steps.jsonl          every tool call and its result
    steps/*.png          the image of every view
    queries/             the model files the tools looked at, every question and answer
    transcript.jsonl     the agent stream, event by event
    workspace/           what the agent saw and wrote (inputs/, its scripts, handin/)
    final/               assembly.step (the hand-in) and views/ (seven standard views)
    session.json         model, status, cost, variant and its fingerprint
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from . import agent, isolation, prompts, sandbox, variants, workspace
from .claude_runner import RunRequest
from .config import ROOT, RUNS, case_dir, new_run_dir, section, slug
from .construction import report
from .construction.client import Session

SERVER = "harness"                 # the MCP server name (wys/construction/mcp_server.py)

BASE_TOOLS = ["read_file", "write_file", "run", "view"]
WEB = ["WebSearch", "WebFetch"]


def _prompt(case: str, web: bool, variant: variants.Variant | None = None) -> str:
    """The session's opening message: the variant's text before everything,
    how to work, the task, the variant's text after it, web access, and the
    kickoff. Fragments the variant replaces come from its folder
    (prompts.set_overrides, done by run_session)."""
    v = variant or variants.load(variants.DEFAULT)
    parts = [v.fragment(r) for r in v.prepend]
    parts += [prompts.load("harness/primer"),
              prompts.load("harness/task", case=case,
                           task=(case_dir(case) / "task.md").read_text(encoding="utf-8"))]
    parts += [v.fragment(r) for r in v.after_task]
    if web:
        parts.append(prompts.load("harness/web_access"))
    parts.append(prompts.load("harness/kickoff"))
    return "\n\n".join(parts)


def _texts(v: variants.Variant, web: bool) -> dict[str, str]:
    """Every fixed text the agent gets, by name, after the variant's
    replacements - what the variant's fingerprint is taken over (the case's
    task is not part of it)."""
    names = ["harness/primer", "harness/task", "harness/kickoff", "harness/mcp_instructions"]
    names += ["harness/web_access"] * web
    names += [f"harness/tools/{t}" for t in BASE_TOOLS]
    names += [f"harness/queries/{t}" for t in v.tools]
    out = {n: prompts.path(n).read_text(encoding="utf-8") for n in names}
    out.update({f"prepend:{r}": v.fragment(r) for r in v.prepend})
    out.update({f"after_task:{r}": v.fragment(r) for r in v.after_task})
    return out


def _write_meta(d: Path, **kw) -> None:
    p = d / "session.json"
    meta = json.loads(p.read_text()) if p.exists() else {}
    meta.update(kw)
    p.write_text(json.dumps(meta, indent=2))


def stage_inputs(ws: Path, v: variants.Variant) -> list[str]:
    """The variant's files into the workspace, at inputs/<path> (read-only for
    the agent, like the case and the catalogue)."""
    out = []
    for dest, src in v.inputs.items():
        target = Path(ws) / workspace.INPUTS / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(src.read_bytes())
        out.append(str(target.relative_to(ws)))
    return out


def prepare_workspace(ws: Path, case: str, v: variants.Variant) -> Path:
    ws = workspace.create(ws)
    workspace.stage_case(ws, case_dir(case))
    workspace.stage_catalog(ws)
    workspace.stage_lib(ws)
    stage_inputs(ws, v)
    return ws


def mcp_config(sdir: Path, sid: str, ws: Path, v: variants.Variant, env_path: Path, extra: list[str] = ()) -> Path:
    """The MCP config claude -p starts the harness server from."""
    hc = section("harness")
    py = ROOT / ".venv" / "bin" / "python"
    args = ["-m", "wys.construction.mcp_server", "--session-id", sid,
            "--session-dir", str(sdir), "--workspace", str(ws),
            "--shell-python", str(env_path),
            "--shell-timeout", str(v.shell_timeout or hc.get("shell_timeout_seconds", 60)),
            "--image-size", str(hc.get("image_size", "1000x750"))]
    if v.tools:
        args += ["--agent-tools", ",".join(v.tools)]
    args += list(extra)
    # claude -p starts MCP servers in ITS working directory (the workspace),
    # so the server finds this package through PYTHONPATH.
    servers = {SERVER: {"command": str(py if py.exists() else sys.executable), "args": args,
                        "cwd": str(ROOT), "env": {"PYTHONPATH": str(ROOT),
                                                  prompts.ENV: json.dumps(v.overrides())}}}
    cfg = sdir / "mcp_config.json"
    cfg.write_text(json.dumps({"mcpServers": servers}, indent=1))
    return cfg


def hand_in(sdir: Path, session: Session) -> tuple[str, str | None]:
    """(status, error): the hand-in into final/ with its seven standard views.
    "exported" when handin/assembly.step exists - nothing else is checked. A
    missing hand-in is printed at once."""
    got = session.collect_final()
    if got.get("error"):
        print(f"NO HAND-IN: {got['error']}", file=sys.stderr, flush=True)
        return "no_handin", got["error"]
    py = ROOT / ".venv" / "bin" / "python"
    p = subprocess.run([str(py if py.exists() else sys.executable), "-m", "geoquery.render", got["step"],
                        str(sdir / "final" / "views")], cwd=ROOT, capture_output=True, text=True, timeout=1800)
    if p.returncode != 0:
        msg = (p.stderr.strip().splitlines() or ["no output"])[-1]
        print(f"the hand-in could not be rendered: {msg}", file=sys.stderr, flush=True)
        return "exported", f"views: {msg}"
    return "exported", None


def run_session(case: str, sdir: Path, *, model: str, effort: str, variant: str | None = None,
                prompt: str | None = None, harness: str | None = None) -> dict:
    """`prompt` replaces the task's opening message (e.g. for an isolation probe).
    `harness`: opencode (default), claude or codex (wys/agent.py)."""
    hc = section("harness")
    v = variants.load(variant)
    model, effort = variants.resolve_model(v, model, effort)
    harness = agent.cli(harness)
    model = agent.model_for(harness, model)
    prompts.set_overrides(v.overrides())
    web = bool(hc.get("web_access", True))
    env_path = variants.check_env(v.env)
    sandbox.check()                    # fail before the agent call, not at its first `run`
    sdir = Path(sdir).resolve()
    sdir.mkdir(parents=True, exist_ok=True)
    sid = uuid.uuid4().hex[:12]
    opening = prompt or _prompt(case, web, v)
    _write_meta(sdir, case=case, condition="harness", variant=v.name,
                variant_fingerprint=v.fingerprint(_texts(v, web)),
                prompt_sha256=hashlib.sha256(opening.encode()).hexdigest(), env=v.env,
                model=model, effort=effort, cli=harness, cli_version=agent.cli_version(harness),
                **variants.repo_state(),
                session_id=sid, status="running", started=datetime.now(timezone.utc).isoformat())

    ws = prepare_workspace(sdir / "workspace", case, v)
    session = Session(sid, sdir, ws)
    cfg = mcp_config(sdir, sid, ws, v, env_path)
    tools = BASE_TOOLS + list(v.tools)
    allowed = [f"mcp__{SERVER}__{t}" for t in tools] + (WEB if web else [])
    result = agent.run(RunRequest(prompt=opening, session_id=str(uuid.uuid4()), allowed_tools=allowed,
                                          model=model, effort=effort, timeout=int(hc.get("timeout_seconds", 3600)),
                                          cwd=str(ws), tools=WEB if web else [], mcp_config_path=str(cfg),
                                          transcript=sdir / "transcript.jsonl", api_log=sdir / "api"), harness)
    turns = [_turn(result)]
    # The agent has stopped: the hand-in is the STEP file as it stands.
    return finish(sdir, session, turns)


def finish(sdir: Path, session: Session, turns: list[dict]) -> dict:
    status, error = hand_in(sdir, session)
    _write_meta(sdir, status=status, handin_error=error, turns=turns, ended=datetime.now(timezone.utc).isoformat(),
                **isolation.outcome(sdir), cost_usd=round(sum(t.get("cost_usd") or 0.0 for t in turns), 4))
    report.build(sdir)
    return {"status": status, "report": str(sdir / "report.html"),
            "step": str(sdir / "final" / "assembly.step") if status == "exported" else None}


def _turn(result) -> dict:
    return {"ok": result.ok, "error": result.error, "tools": len(result.tool_calls),
            "cost_usd": result.cost_usd, "num_turns": result.num_turns, "usage": result.usage,
            "text": result.text[-2000:]}


def main() -> int:
    ap = argparse.ArgumentParser(prog="python -m wys.run", description="Run the construction harness on one task.")
    ap.add_argument("--task", "--case", dest="case", required=True, metavar="TASK", help="task slug or id (e.g. hand_screw_press, SL-02)")
    ap.add_argument("--model", default=None, help="default: the variant's, else config.toml [model]")
    ap.add_argument("--effort", default=None, help="default: the variant's, else config.toml [model]")
    ap.add_argument("--variant", choices=variants.names(), default=variants.DEFAULT)
    ap.add_argument("--harness", choices=sorted(agent.RUNNERS), default=None,
                    help="agent CLI (default: config.toml [harness] agent, else opencode)")
    ap.add_argument("--runs-root", default=None, help="where run folders go (default: config.toml [isolation] runs_root)")
    a = ap.parse_args()
    case = slug(case_dir(a.case))           # fail early on an unknown task; ids resolve to slugs
    model, effort = variants.resolve_model(variants.load(a.variant), a.model, a.effort)
    harness = agent.cli(a.harness)
    try:
        bare = agent.model_for(harness, model).split("/")[-1]   # fail before any folder is made
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    tag = f"{bare.split('-')[1] if bare.startswith('claude-') else bare}_{harness}"
    root = Path(a.runs_root).expanduser().resolve() if a.runs_root else RUNS
    sdir = new_run_dir(root / case / a.variant, tag)
    print(f"session dir: {sdir}\nlive report: {sdir / 'report.html'}", flush=True)
    out = run_session(case, sdir, model=model, effort=effort, variant=a.variant, harness=harness)
    print(json.dumps(out, indent=1))
    return 0 if out["status"] == "exported" else 1


if __name__ == "__main__":
    raise SystemExit(main())
