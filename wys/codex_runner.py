"""codex exec, the OpenAI counterpart of claude_runner: the same RunRequest in,
the same RunResult out, so both conditions call either CLI the same way.
wys.agent.run picks it for --harness codex (gpt-* models).

No API key: this uses the ChatGPT subscription the isolated Codex home is
logged in to (once: CODEX_HOME=<codex_home> <codex_bin> login). Every run
shares that one home, so a token refresh by one run reaches all of them -
concurrent runs need nothing else.

Isolation, the counterpart of claude_runner's:
  the pinned CLI     [isolation] codex_bin, check_for_update_on_startup=false
  CODEX_HOME         [isolation] codex_home: only the login; the user's
                     ~/.codex (AGENTS.md, memories, plugins, skills, config)
                     never reaches a run; --ignore-user-config skips even the
                     home's own config.toml, everything comes through -c
  HOME               an empty folder in the Codex home: no ~/.agents/skills
                     or any other per-user file
  --ignore-rules     no execpolicy rules
  features off       FEATURES_OFF: no shell, no apps/plugins/hooks/memories,
                     no browser/computer use, no image generation, no goals
  model catalog      [isolation] codex_catalog, a pinned copy of the CLI's
                     model list with multi_agent_version and
                     apply_patch_tool_type removed (no sub-agents, no patch
                     tool); also pins the model's own instructions
  sandbox read-only  nothing Codex itself runs may write; the agent writes
                     only through the harness MCP tools
  skills             skills.include_instructions=false, bundled skills off
What is left: Codex's `exec`/`wait` (GPT-6 calls every tool from a small
JavaScript cell without require, fetch or file access), the clock, the MCP
resource listing, web search when the request offers WebSearch, and the MCP
servers of mcp_config_path.

Proof: Codex has no raw-request log like claude's; its session file
(rollout) holds every model input instead - instructions, tool list, every
message and tool result. It is copied to <run>/codex_rollout.jsonl (images
cut out) and scanned with the same markers (isolation.markers) into
api_requests.json, the same summary claude runs write.

The transcript is written in claude's stream-json shape ({"type":
"assistant", "message": {"content": [...]}}, a final {"type": "result"}), each
line with the raw Codex event under "codex", so report, naked extraction and
publish read both the same way.
"""
from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path

from .claude_runner import RunRequest, RunResult
from .config import path_setting, section

FEATURES_OFF = ["shell_tool", "unified_exec", "shell_snapshot", "apps", "plugins", "remote_plugin",
                "multi_agent", "image_generation", "computer_use", "browser_use", "browser_use_external",
                "in_app_browser", "goals", "hooks", "memories", "skill_search", "tool_suggest", "sleep_tool",
                "view_image"]
CONFIG = ["skills.include_instructions=false", "skills.bundled.enabled=false",
          "tools.experimental_request_user_input.enabled=false", "include_permissions_instructions=false",
          "check_for_update_on_startup=false", 'approval_policy="never"', "project_doc_max_bytes=0"]
WEB_TOOLS = {"WebSearch", "WebFetch"}


def is_codex_model(model: str | None) -> bool:
    return bool(model) and model.startswith("gpt-")


def _path(key: str) -> Path:
    rel = section("isolation").get(key)
    if not rel:
        raise KeyError(f"config.toml [isolation] {key} is not set")
    return path_setting(rel)


def codex_bin() -> str:
    rel = section("isolation").get("codex_bin") or "codex"
    if "/" not in rel:
        import shutil
        found = shutil.which(rel)
        if not found:
            raise FileNotFoundError(f"codex CLI {rel!r} is not on PATH (config.toml [isolation] codex_bin)")
        return found
    p = _path("codex_bin")
    if not p.is_file():
        raise FileNotFoundError(f"pinned codex CLI {p} is missing (config.toml [isolation] codex_bin)")
    return str(p)


def codex_home() -> Path:
    h = _path("codex_home")
    if not (h / "auth.json").is_file():
        raise FileNotFoundError(f"{h} is not logged in - once: CODEX_HOME={h} {codex_bin()} login")
    return h


def catalog() -> Path:
    p = _path("codex_catalog")
    if not p.is_file():
        raise FileNotFoundError(f"pinned model catalog {p} is missing - python -m wys.codex_runner pin-catalog")
    return p


def _toml(v) -> str:
    return json.dumps(v)          # strings, lists and numbers: JSON is valid TOML here


def _mcp_args(path: str | None, timeout: int) -> list[str]:
    """claude's --mcp-config JSON as codex -c overrides (mcp_servers.<name>.*)."""
    if not path:
        return []
    out = []
    for name, s in json.loads(Path(path).read_text())["mcpServers"].items():
        pre = f"mcp_servers.{name}"
        out += ["-c", f"{pre}.command={_toml(s['command'])}", "-c", f"{pre}.args={_toml(s.get('args', []))}"]
        if s.get("cwd"):
            out += ["-c", f"{pre}.cwd={_toml(s['cwd'])}"]
        for k, v in (s.get("env") or {}).items():
            out += ["-c", f"{pre}.env.{k}={_toml(v)}"]
        # the server's own limits apply (a `run` may take 30 min); codex's 60 s default would cut it
        out += ["-c", f"{pre}.tool_timeout_sec={timeout}", "-c", f"{pre}.startup_timeout_sec=120",
                "-c", f'{pre}.default_tools_approval_mode="approve"']
    return out


def _split_prompt(req: RunRequest, run_dir: Path) -> tuple[str, list[str]]:
    """(text, image files): content blocks become one text and the images
    attached with -i, in order (codex exec takes no content blocks)."""
    if isinstance(req.prompt, str):
        return req.prompt, []
    import base64
    texts, images, labels = [], [], []
    pending_label = None
    for b in req.prompt:
        if b.get("type") == "text":
            t = b["text"]
            if re.fullmatch(r"`[^`]+`:", t.strip()):       # the label run_naked puts before a figure
                pending_label = t.strip()[1:-2]
                continue
            texts.append(t)
        elif b.get("type") == "image":
            src = b["source"]
            ext = {"image/png": ".png", "image/jpeg": ".jpg"}.get(src.get("media_type"), ".png")
            name = pending_label or f"image{len(images) + 1}{ext}"
            f = run_dir / "codex_images" / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(base64.b64decode(src["data"]))
            images.append(str(f))
            labels.append(name)
            pending_label = None
    text = "\n\n".join(texts)
    if labels:
        text += "\n\nThe attached images, in order: " + ", ".join(f"`{n}`" for n in labels) + "."
    return text, images


def _argv(req: RunRequest, images: list[str]) -> list[str]:
    web = bool(WEB_TOOLS & set(req.tools))
    common = ["--json", "--skip-git-repo-check", "--ignore-rules", "--ignore-user-config",
              "-m", req.model, "-c", f"model_reasoning_effort={_toml(req.effort)}",
              "-c", f"model_catalog_json={_toml(str(catalog()))}",
              "-c", f"web_search={_toml('live' if web else 'disabled')}", "-c", 'sandbox_mode="read-only"']
    for f in FEATURES_OFF:
        common += ["--disable", f]
    for kv in CONFIG:
        common += ["-c", kv]
    common += _mcp_args(req.mcp_config_path, req.timeout)
    for img in images:
        common += ["-i", img]
    if req.resume_session_id:
        return [codex_bin(), "exec", "resume", *common, req.resume_session_id, "-"]
    return [codex_bin(), "exec", *common, "-C", str(req.cwd or os.getcwd()), "-"]


def _claude_shape(ev: dict) -> dict | None:
    """A Codex event as the claude stream-json event the readers expect, or None."""
    t = ev.get("type")
    if t == "thread.started":
        return {"type": "system", "subtype": "init", "session_id": ev.get("thread_id")}
    if t == "item.completed":
        it = ev.get("item") or {}
        k = it.get("type")
        if k == "agent_message":
            return {"type": "assistant", "message": {"content": [{"type": "text", "text": it.get("text", "")}]}}
        if k == "mcp_tool_call":
            return {"type": "assistant", "message": {"content": [{
                "type": "tool_use", "name": f"mcp__{it.get('server')}__{it.get('tool')}",
                "input": it.get("arguments")}]}}
        if k == "web_search":
            return {"type": "assistant", "message": {"content": [{
                "type": "tool_use", "name": "WebSearch", "input": {"query": it.get("query")}}]}}
    return None


def cost(model: str, usages: list[dict]) -> float | None:
    """API price (USD) of the model requests `usages` (Codex usage records: input_tokens includes
    cached_input_tokens, output_tokens includes reasoning) from config.toml [codex_prices.<model>];
    None without a price row. A request above `long_context` input tokens is billed at the long
    rates as a whole, so the price is taken per request."""
    p = section("codex_prices").get(model)
    if not p or not usages:
        return None
    total = 0.0
    for u in usages:
        inp, cached = u.get("input_tokens", 0), u.get("cached_input_tokens", 0)
        write, out = u.get("cache_write_input_tokens", 0), u.get("output_tokens", 0)
        long = inp > p.get("long_context", float("inf"))
        fi = p.get("long_input_factor", 1.0) if long else 1.0
        fo = p.get("long_output_factor", 1.0) if long else 1.0
        total += fi * ((inp - cached - write) * p["input"] + cached * p["cached_input"]
                       + write * p.get("cache_write", p["input"])) + fo * out * p["output"]
    return round(total / 1e6, 4)


def _request_usages(home: Path, sid: str | None, since: datetime) -> list[dict]:
    """The usage of every model request of session `sid` made since `since` (this call; a
    resumed session's file also holds the earlier calls)."""
    f = _rollout(home, sid) if sid else None
    if f is None:
        return []
    out = []
    for l in f.read_text(encoding="utf-8").split("\n"):
        try:
            e = json.loads(l)
        except ValueError:
            continue
        if e.get("type") != "token_usage_record":
            continue
        try:
            t = datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            t = since
        if t >= since:
            out.append(e["payload"]["usage"])
    return out


def run(req: RunRequest) -> RunResult:
    run_dir = Path(req.transcript).parent if req.transcript else Path(req.cwd or ".")
    text, images = _split_prompt(req, run_dir)
    home = codex_home()
    fake_home = home / "home"
    fake_home.mkdir(exist_ok=True)
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("OPENAI_", "CODEX_", "ANTHROPIC_", "CLAUDE_"))}
    env.update(CODEX_HOME=str(home), HOME=str(fake_home))
    env.update(req.env)
    started = datetime.now(timezone.utc)
    proc = subprocess.Popen(_argv(req, images), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, cwd=req.cwd, env=env, start_new_session=True)
    events: list[dict] = []
    stderr: list[str] = []
    sink = open(req.transcript, "a", encoding="utf-8") if req.transcript else None

    def drain_out():
        for line in proc.stdout:
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                ev = json.loads(line)
            except Exception:
                continue
            events.append(ev)
            if sink:
                rec = {"time_utc": datetime.now(timezone.utc).isoformat(), "event": _claude_shape(ev) or {},
                       "codex": ev}
                sink.write(json.dumps(rec) + "\n")
                sink.flush()

    def drain_err():
        for line in proc.stderr:
            stderr.append(line)

    threads = [threading.Thread(target=drain_out, daemon=True), threading.Thread(target=drain_err, daemon=True)]
    for t in threads:
        t.start()
    try:
        proc.stdin.write(text)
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
    res = _parse(req, events, "".join(stderr), proc.returncode, timed_out)
    usages = _request_usages(home, res.session_id, started)
    # per request from the session file; the summed turn usage when it is missing (no long-context rule)
    res.cost_usd = cost(req.model, usages) if usages else cost(req.model, [res.usage] if res.usage else [])
    if sink:
        sink.write(json.dumps({"time_utc": datetime.now(timezone.utc).isoformat(), "event": {
            "type": "result", "subtype": "success" if res.ok else "error", "is_error": not res.ok,
            "session_id": res.session_id, "result": res.text if res.ok else (res.error or res.text), "usage": res.usage,
            "num_turns": res.num_turns, "total_cost_usd": res.cost_usd}}) + "\n")
        sink.close()
    if req.api_log and section("isolation").get("log_api_requests", True) and res.session_id:
        scan_rollout(home, res.session_id, run_dir)
    return res


def _parse(req: RunRequest, events: list[dict], stderr: str, code: int | None, timed_out: bool) -> RunResult:
    sid = next((e.get("thread_id") for e in events if e.get("type") == "thread.started"), None) \
        or req.resume_session_id
    items = [e.get("item") or {} for e in events if e.get("type") == "item.completed"]
    tool_calls = [{"name": f"mcp__{i.get('server')}__{i.get('tool')}", "input": i.get("arguments")}
                  for i in items if i.get("type") == "mcp_tool_call"]
    tool_calls += [{"name": "WebSearch", "input": {"query": i.get("query")}} for i in items if i.get("type") == "web_search"]
    texts = [i.get("text", "") for i in items if i.get("type") == "agent_message"]
    usage: dict = {}
    turns = 0
    for e in events:
        if e.get("type") == "turn.completed":
            turns += 1
            for k, v in (e.get("usage") or {}).items():
                if isinstance(v, (int, float)):
                    usage[k] = usage.get(k, 0) + v
    failed = [e for e in events if e.get("type") in ("turn.failed", "error")]
    err_text = "; ".join(str((e.get("error") or {}).get("message") if e.get("type") == "turn.failed"
                             else e.get("message")) for e in failed)[:800]
    text = (texts[-1] if texts else "").strip()
    if timed_out:
        return RunResult(ok=False, text=text, session_id=sid, usage=usage or None, num_turns=turns,
                         returncode=code, tool_calls=tool_calls, error=f"timed out after {req.timeout}s")
    ok = code == 0 and turns > 0 and not any(e.get("type") == "turn.failed" for e in failed)
    return RunResult(ok=ok, text=text, session_id=sid, usage=usage or None, cost_usd=None, num_turns=turns,
                     returncode=code, tool_calls=tool_calls,
                     error=None if ok else f"codex exec exit {code}: {err_text or stderr.strip()[-800:]}")


# --- isolation proof ----------------------------------------------------------

def _rollout(home: Path, sid: str) -> Path | None:
    hits = sorted(home.glob(f"sessions/**/rollout-*{sid}.jsonl"))
    return hits[-1] if hits else None


def _strip_images(obj):
    if isinstance(obj, dict):
        return {k: ("<image cut>" if isinstance(v, str) and v.startswith("data:image") else _strip_images(v))
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [_strip_images(x) for x in obj]
    return obj


def scan_rollout(home: Path, sid: str, run_dir: Path) -> dict | None:
    """The session file into <run>/codex_rollout.jsonl (images cut), scanned for
    the isolation markers into api_requests.json (claude runs' summary format;
    "requests" = model requests, first_request.json = everything the model got
    before the opening message: instructions, tools, environment)."""
    from .isolation import markers
    src = _rollout(home, sid)
    if src is None:
        print(f"WARNING: no Codex session file for {sid} - isolation not proven", flush=True)
        return None
    lines = [_strip_images(json.loads(l)) for l in src.read_text(encoding="utf-8").split("\n") if l.strip()]
    (run_dir / "codex_rollout.jsonl").write_text("".join(json.dumps(l) + "\n" for l in lines), encoding="utf-8")
    # the model's inputs only: what Codex reports back about the run (token counts, ids) is not sent to it
    inputs = [l for l in lines if l.get("type") in ("response_item", "session_meta", "world_state", "turn_context")]
    text = "\n".join(json.dumps(l) for l in inputs)
    pats = markers()
    leaks, examples = {}, {}
    for name, pat in pats.items():
        n = len(pat.findall(text))
        if n:
            m = pat.search(text)
            leaks[name], examples[name] = n, text[max(0, m.start() - 120):m.end() + 120]
            print(f"WARNING: isolation leak in a model request - {name}: {examples[name][:200]!r}", flush=True)
    first = []
    for l in lines:
        p = l.get("payload") or {}
        if l.get("type") == "response_item" and p.get("type") == "message" and p.get("role") == "user" \
                and "<environment_context>" not in json.dumps(p):
            break
        first.append(l)
    api = run_dir / "api"
    api.mkdir(exist_ok=True)
    (api / "first_request.json").write_text(json.dumps(first, indent=1), encoding="utf-8")
    summary = run_dir / "api_requests.json"
    old = json.loads(summary.read_text()) if summary.exists() else {}
    n_req = sum(1 for l in lines if l.get("type") == "token_usage_record")
    out = {"requests": n_req, "clean": not leaks, "leaks": leaks, "examples": examples,
           "kept": "first_request.json", "markers": sorted(pats), "source": "codex rollout",
           "sessions": sorted(set(old.get("sessions", [])) | {sid})}
    if old.get("leaks"):
        for k, v in old["leaks"].items():
            out["leaks"][k] = max(v, out["leaks"].get(k, 0))
        out["clean"] = not any(out["leaks"].values())
    summary.write_text(json.dumps(out, indent=1))
    return out


def pin_catalog() -> Path:
    """Write [isolation] codex_catalog from the CLI's current model list (the
    isolated home's models_cache.json), without sub-agents and the patch tool."""
    home = codex_home()
    d = json.loads((home / "models_cache.json").read_text())
    for m in d["models"]:
        m["multi_agent_version"] = None
        m["apply_patch_tool_type"] = None
    out = _path("codex_catalog")
    out.write_text(json.dumps({"models": d["models"], "pinned_from": {
        "client_version": d.get("client_version"), "fetched_at": d.get("fetched_at")}}, indent=1))
    return out


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["pin-catalog"]:
        print(pin_catalog())
    else:
        raise SystemExit("usage: python -m wys.codex_runner pin-catalog")
