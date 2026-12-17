"""opencode run, the default harness CLI (wys/agent.py), next to claude_runner
and codex_runner: the same RunRequest in, the same RunResult out. The model is
given in OpenCode's provider/model form (anthropic/claude-opus-5-5,
openai/gpt-6-astra, ...); wys.agent adds the provider for claude-* and gpt-*.

Login: the isolated OpenCode home ([isolation] opencode_home) holds the
provider credentials, once per provider:
    python -m wys.opencode_runner login
Every run shares that home's login.

Isolation, the counterpart of the other runners':
  the CLI            [isolation] opencode_bin (pin a version), OPENCODE_DISABLE_AUTOUPDATE
  HOME, XDG_*        folders of the OpenCode home: none of the user's own
                     OpenCode config, AGENTS.md, skills, plugins or sessions
  config             OPENCODE_CONFIG_CONTENT only (OPENCODE_DISABLE_PROJECT_CONFIG):
                     no instructions, no sharing, no snapshots, no LSP/formatters
  CLAUDE.md, skills  OPENCODE_DISABLE_CLAUDE_CODE, OPENCODE_DISABLE_EXTERNAL_SKILLS
  model list         [isolation] opencode_models: a pinned copy of the models.dev
                     catalogue (python -m wys.opencode_runner pin-models, once),
                     no live fetch
  system prompt      the agent `fab` with prompts/opencode/system_default.txt
                     (OpenCode 1.19.5's own default.txt) for EVERY model, not
                     OpenCode's per-model prompts
  output limit       128 000 tokens per model request (OUTPUT_TOKEN_MAX), as Claude Code
  temperature        1.0 for every model that takes one (the API default the
                     Claude Code and Codex runs get)
  model options      [opencode_options] per model: top_p and request-body options
  tools              permission "*": deny, then allow only the harness MCP
                     tools and, with web access, websearch (Exa) and webfetch;
                     a denied tool is not sent to the model at all
  database           OPENCODE_DB=<run>/opencode.db: each run its own sessions

Proof: wys/opencode_observer.js (a plugin that only reads) appends every
system prompt, tool definition and message list OpenCode builds for a model
request to <run>/opencode_requests.jsonl; scan_requests checks it with the
isolation markers into api_requests.json and keeps the first request in
api/first_request.json. The full session is exported to
<run>/opencode_session.json after the call.

The transcript is written in claude's stream-json shape, each line with the
raw OpenCode event under "opencode", as codex_runner does.
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import threading
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from .claude_runner import RunRequest, RunResult
from .config import ROOT, path_setting, section

WEB_TOOLS = {"WebSearch", "WebFetch"}
AGENT = "fab"
TEMPERATURE = 1.0
OUTPUT_TOKEN_MAX = 128_000
SERVER_TOOL_SEP = "_"              # OpenCode names an MCP tool <server>_<tool>
OBSERVER = ROOT / "wys" / "opencode_observer.js"
MODELS_DEV = "https://models.dev/api.json"   # the list OpenCode itself fetches
SYSTEM_PROMPT = ROOT / "prompts" / "opencode" / "system_default.txt"
ENV_DROP = ("OPENAI_", "CODEX_", "ANTHROPIC_", "CLAUDE_", "OPENCODE_", "EXA_", "BASETEN_", "OPENROUTER_", "XDG_")


def _path(key: str, default: str | None = None) -> Path | None:
    rel = section("isolation").get(key, default)
    return path_setting(rel) if rel else None


def opencode_bin() -> str:
    rel = section("isolation").get("opencode_bin") or "opencode"
    if "/" not in rel:
        import shutil
        found = shutil.which(rel)
        if not found:
            raise FileNotFoundError(f"OpenCode CLI {rel!r} is not on PATH - npm i -g opencode-ai@1.19.5 "
                                    f"(config.toml [isolation] opencode_bin)")
        return found
    p = path_setting(rel)
    if not p.is_file():
        raise FileNotFoundError(f"OpenCode CLI {p} is missing (config.toml [isolation] opencode_bin)")
    return str(p)


def opencode_home() -> Path:
    return _path("opencode_home", "~/wys/opencode-home")


def home_env(home: Path | None = None) -> dict:
    """HOME and the XDG folders of the isolated OpenCode home."""
    h = home or opencode_home()
    return {"HOME": str(h / "home"), "XDG_CONFIG_HOME": str(h / "config"), "XDG_DATA_HOME": str(h / "data"),
            "XDG_CACHE_HOME": str(h / "cache"), "XDG_STATE_HOME": str(h / "state")}


def check_login(model: str) -> None:
    auth = opencode_home() / "data" / "opencode" / "auth.json"
    provider = model.split("/", 1)[0]
    have = json.loads(auth.read_text()) if auth.is_file() else {}
    if provider not in have:
        raise FileNotFoundError(f"the OpenCode home has no login for {provider!r} - once: "
                                f"python -m wys.opencode_runner login")


def models_file() -> Path | None:
    """The pinned models.dev list ([isolation] opencode_models). Only when the key is
    removed from config.toml does OpenCode fetch the current list itself."""
    p = _path("opencode_models")
    if p and not p.is_file():
        raise FileNotFoundError(f"pinned model list {p} is missing - python -m wys.opencode_runner pin-models")
    return p


def config(req: RunRequest) -> dict:
    """The whole OpenCode configuration of one call (OPENCODE_CONFIG_CONTENT)."""
    web = WEB_TOOLS & set(req.tools)
    permission = {"*": "deny"}
    mcp = {}
    if req.mcp_config_path:
        for name, s in json.loads(Path(req.mcp_config_path).read_text())["mcpServers"].items():
            mcp[name] = {"type": "local", "command": [s["command"], *s.get("args", [])],
                         "environment": dict(s.get("env") or {}), "enabled": True,
                         # connect and every tool call; OpenCode's 30 s default would cut a `run`
                         "timeout": int(req.timeout) * 1000}
            if s.get("cwd"):
                mcp[name]["cwd"] = s["cwd"]
            permission[f"{name}{SERVER_TOOL_SEP}*"] = "allow"
    if "WebSearch" in web:
        permission["websearch"] = "allow"
    if "WebFetch" in web:
        permission["webfetch"] = "allow"
    provider, model_id = req.model.split("/", 1)
    lim = section("opencode_limits").get(req.model)
    # per-model request options ([opencode_options]): top_p goes to the agent, the rest (e.g. OpenRouter's
    # `provider` routing) into the request body as the model's options
    opts = dict(section("opencode_options").get(req.model) or {})
    top_p = opts.pop("top_p", None)
    entry = {**({"limit": lim} if lim else {}), **({"options": opts} if opts else {})}
    providers = {provider: {"models": {model_id: entry}}} if entry else {}
    sampling = {"top_p": top_p} if top_p is not None else {}
    return {
        "$schema": "https://opencode.ai/config.json", "provider": providers,
        "autoupdate": False, "share": "disabled", "snapshot": False, "formatter": False, "lsp": False,
        "instructions": [], "plugin": [OBSERVER.as_uri()], "mcp": mcp,
        "permission": permission,
        "agent": {AGENT: {"mode": "primary", "prompt": SYSTEM_PROMPT.read_text(encoding="utf-8"),
                          # the effective sampling temperature of the Claude and GPT runs (both APIs' default,
                          # neither CLI sets one); OpenCode sends it only to models that take a temperature
                          "temperature": TEMPERATURE, **sampling,
                          "permission": permission}},
    }


def env(req: RunRequest, run_dir: Path) -> dict:
    e = {k: v for k, v in os.environ.items() if not k.startswith(ENV_DROP)}
    e.update(home_env())
    e.update(OPENCODE_CONFIG_CONTENT=json.dumps(config(req)), OPENCODE_DISABLE_AUTOUPDATE="1",
             OPENCODE_DISABLE_PROJECT_CONFIG="1", OPENCODE_DISABLE_CLAUDE_CODE="1",
             OPENCODE_DISABLE_EXTERNAL_SKILLS="1", OPENCODE_DB=str(run_dir / "opencode.db"),
             WYS_OPENCODE_LOG=str(run_dir / "opencode_requests.jsonl"),
             # output tokens per model request: Claude Code sends max_tokens 128 000, Codex none (GPT-6's own
             # 128k); OpenCode's default 32 000 cut a DeepSeek step mid-reasoning and ended the run
             OPENCODE_EXPERIMENTAL_OUTPUT_TOKEN_MAX=str(OUTPUT_TOKEN_MAX))
    models = models_file()
    if models:
        e.update(OPENCODE_MODELS_PATH=str(models), OPENCODE_DISABLE_MODELS_FETCH="1")
    if WEB_TOOLS & set(req.tools):
        e.update(OPENCODE_ENABLE_EXA="1", OPENCODE_WEBSEARCH_PROVIDER="exa")
    if req.cwd:
        e["PWD"] = str(req.cwd)            # OpenCode takes its directory from $PWD before the process cwd
    e.update(req.env)
    return e


def _argv(req: RunRequest) -> list[str]:
    cmd = [opencode_bin(), "run", "--format", "json", "--agent", AGENT, "-m", req.model]
    if req.cwd:
        cmd += ["--dir", str(req.cwd)]
    if req.effort:
        cmd += ["--variant", effort_level(req.model, req.effort)]
    if req.resume_session_id:
        cmd += ["--session", req.resume_session_id]
    else:
        cmd += ["--title", "run"]          # a fixed title: no extra model request to name the session
    return cmd


def effort_level(model: str, effort: str) -> str:
    """The model's own effort level for a study effort ([opencode_effort]); the effort itself otherwise."""
    return (section("opencode_effort").get(model) or {}).get(effort, effort)


def _tool_name(tool: str, servers: set[str]) -> str:
    for s in servers:
        if tool.startswith(s + SERVER_TOOL_SEP):
            return f"mcp__{s}__{tool[len(s) + 1:]}"
    return {"websearch": "WebSearch", "webfetch": "WebFetch"}.get(tool, tool)


def _claude_shape(ev: dict, servers: set[str]) -> dict | None:
    """An OpenCode event as the claude stream-json event the readers expect, or None."""
    t, part = ev.get("type"), ev.get("part") or {}
    if t == "step_start" and ev.get("sessionID"):
        return {"type": "system", "subtype": "init", "session_id": ev.get("sessionID")}
    if t == "text":
        return {"type": "assistant", "message": {"content": [{"type": "text", "text": part.get("text", "")}]}}
    if t == "tool_use":
        st = part.get("state") or {}
        return {"type": "assistant", "message": {"content": [{
            "type": "tool_use", "id": part.get("callID"), "name": _tool_name(part.get("tool", ""), servers),
            "input": st.get("input")}]}}
    return None


def _usage(parts: list[dict]) -> tuple[dict, list[dict]]:
    """(summed usage, per-request usages) from the step_finish parts, in the Codex
    usage keys codex_runner.cost reads (input_tokens includes cached ones)."""
    per = []
    for p in parts:
        tk = p.get("tokens") or {}
        cache = tk.get("cache") or {}
        per.append({"input_tokens": tk.get("input", 0) + cache.get("read", 0) + cache.get("write", 0),
                    "cached_input_tokens": cache.get("read", 0), "cache_write_input_tokens": cache.get("write", 0),
                    "output_tokens": tk.get("output", 0) + tk.get("reasoning", 0),
                    "reasoning_output_tokens": tk.get("reasoning", 0)})
    total: dict = {}
    for u in per:
        for k, v in u.items():
            total[k] = total.get(k, 0) + v
    return total, per


def run(req: RunRequest) -> RunResult:
    run_dir = Path(req.transcript).parent if req.transcript else Path(req.cwd or ".")
    if not isinstance(req.prompt, str):
        raise NotImplementedError("opencode_runner: content-block prompts (images) are not wired up yet")
    check_login(req.model)
    servers = set(json.loads(Path(req.mcp_config_path).read_text())["mcpServers"]) if req.mcp_config_path else set()
    proc = subprocess.Popen(_argv(req), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, cwd=req.cwd, env=env(req, run_dir), start_new_session=True)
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
                sink.write(json.dumps({"time_utc": datetime.now(timezone.utc).isoformat(),
                                       "event": _claude_shape(ev, servers) or {}, "opencode": ev}) + "\n")
                sink.flush()

    def drain_err():
        for line in proc.stderr:
            stderr.append(line)

    threads = [threading.Thread(target=drain_out, daemon=True), threading.Thread(target=drain_err, daemon=True)]
    for t in threads:
        t.start()
    try:
        proc.stdin.write(req.prompt)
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
    res = _parse(req, events, "".join(stderr), proc.returncode, timed_out, servers)
    if sink:
        sink.write(json.dumps({"time_utc": datetime.now(timezone.utc).isoformat(), "event": {
            "type": "result", "subtype": "success" if res.ok else "error", "is_error": not res.ok,
            "session_id": res.session_id, "result": res.text if res.ok else (res.error or res.text), "usage": res.usage,
            "num_turns": res.num_turns, "total_cost_usd": res.cost_usd}}) + "\n")
        sink.close()
    if res.session_id:
        export(res.session_id, run_dir, req)
    if req.api_log and section("isolation").get("log_api_requests", True):
        agent_tools(req, run_dir)
        scan_requests(run_dir, res.session_id)
    return res


def agent_tools(req: RunRequest, run_dir: Path) -> dict | None:
    """The built-in tools OpenCode resolves for the agent under this call's config
    (`opencode debug agent`), into <run>/api/agent_tools.json: true = sent to the
    model. The MCP tools are added on top (only the allowed servers are configured)."""
    try:
        out = subprocess.run([opencode_bin(), "debug", "agent", AGENT], capture_output=True, text=True, timeout=120,
                             cwd=req.cwd, env=env(req, run_dir))
        d = json.loads(out.stdout[out.stdout.find("{"):])
        tools = d.get("tools") or {}
        (run_dir / "api").mkdir(exist_ok=True)
        (run_dir / "api" / "agent_tools.json").write_text(json.dumps(tools, indent=1))
        return tools
    except Exception as e:
        print(f"WARNING: opencode debug agent failed: {e}", flush=True)
        return None


def _parse(req: RunRequest, events: list[dict], stderr: str, code: int | None, timed_out: bool,
           servers: set[str]) -> RunResult:
    sid = next((e.get("sessionID") for e in events if e.get("sessionID")), None) or req.resume_session_id
    tools = [e.get("part") or {} for e in events if e.get("type") == "tool_use"]
    tool_calls = [{"name": _tool_name(p.get("tool", ""), servers), "input": (p.get("state") or {}).get("input")}
                  for p in tools]
    texts = [(e.get("part") or {}).get("text", "") for e in events if e.get("type") == "text"]
    steps = [e.get("part") or {} for e in events if e.get("type") == "step_finish"]
    usage, per = _usage(steps)
    errors = [e.get("error") for e in events if e.get("type") == "error"]
    err_text = "; ".join(json.dumps(x)[:400] for x in errors)
    text = (texts[-1] if texts else "").strip()
    from .codex_runner import cost as api_cost
    listed = sum(float(p.get("cost") or 0) for p in steps)
    cost = round(listed, 4) if listed > 0 else api_cost(req.model.split("/", 1)[1], per)
    if timed_out:
        return RunResult(ok=False, text=text, session_id=sid, usage=usage or None, cost_usd=cost, num_turns=len(steps),
                         returncode=code, tool_calls=tool_calls, error=f"timed out after {req.timeout}s")
    ok = code == 0 and bool(steps) and not errors
    return RunResult(ok=ok, text=text, session_id=sid, usage=usage or None, cost_usd=cost, num_turns=len(steps),
                     returncode=code, tool_calls=tool_calls,
                     error=None if ok else f"opencode run exit {code}: {err_text or stderr.strip()[-800:]}")


def export(sid: str, run_dir: Path, req: RunRequest) -> None:
    """The whole session (messages, parts, tool results) into <run>/opencode_session.json."""
    try:
        out = subprocess.run([opencode_bin(), "export", sid], capture_output=True, text=True, timeout=120,
                             cwd=req.cwd, env=env(req, run_dir))
        txt = out.stdout[out.stdout.find("{"):] if "{" in out.stdout else ""
        if txt:
            (run_dir / "opencode_session.json").write_text(txt, encoding="utf-8")
        else:
            print(f"WARNING: opencode export {sid} gave nothing: {out.stderr[-300:]}", flush=True)
    except Exception as e:                 # the run itself is done; the export is a record only
        print(f"WARNING: opencode export {sid} failed: {e}", flush=True)


# --- isolation proof ----------------------------------------------------------

def _strip_images(obj):
    if isinstance(obj, dict):
        return {k: ("<image cut>" if isinstance(v, str) and (v.startswith("data:image") or len(v) > 200_000)
                    else _strip_images(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_strip_images(x) for x in obj]
    return obj


def scan_requests(run_dir: Path, sid: str | None) -> dict | None:
    """The observer's log (<run>/opencode_requests.jsonl, images cut) scanned for the
    isolation markers into api_requests.json (claude runs' summary format);
    api/first_request.json = the system prompt, the tool definitions and the
    first message list."""
    from .isolation import markers
    src = run_dir / "opencode_requests.jsonl"
    if not src.exists():
        print("WARNING: no OpenCode request log - isolation not proven", flush=True)
        return None
    lines = [_strip_images(json.loads(l)) for l in src.read_text(encoding="utf-8").split("\n") if l.strip()]
    src.write_text("".join(json.dumps(l) + "\n" for l in lines), encoding="utf-8")
    text = "\n".join(json.dumps(l) for l in lines)
    pats = markers()
    leaks, examples = {}, {}
    for name, pat in pats.items():
        n = len(pat.findall(text))
        if n:
            m = pat.search(text)
            leaks[name], examples[name] = n, text[max(0, m.start() - 120):m.end() + 120]
            print(f"WARNING: isolation leak in a model request - {name}: {examples[name][:200]!r}", flush=True)
    first, seen = {"system": None, "tools": {}, "messages": None, "params": None}, False
    for l in lines:
        k = l.get("kind")
        if k == "system" and first["system"] is None:
            first["system"] = l.get("system")
        elif k == "tool":
            # every built-in tool's definition, BEFORE the permission filter (api/agent_tools.json says
            # which are sent); the MCP tools do not pass this hook
            first["tools"].setdefault(l.get("tool"), {"description": l.get("description"),
                                                      "parameters": l.get("parameters")})
        elif k == "messages" and first["messages"] is None:
            first["messages"] = l.get("messages")
        elif k == "params" and first["params"] is None:
            first["params"] = l.get("params")
    api = run_dir / "api"
    api.mkdir(exist_ok=True)
    (api / "first_request.json").write_text(json.dumps(first, indent=1), encoding="utf-8")
    summary = run_dir / "api_requests.json"
    old = json.loads(summary.read_text()) if summary.exists() else {}
    out = {"requests": sum(1 for l in lines if l.get("kind") == "system"), "clean": not leaks, "leaks": leaks,
           "examples": examples, "kept": "first_request.json", "markers": sorted(pats),
           "source": "opencode observer", "sessions": sorted(set(old.get("sessions", [])) | ({sid} if sid else set()))}
    if old.get("leaks"):
        for k, v in old["leaks"].items():
            out["leaks"][k] = max(v, out["leaks"].get(k, 0))
        out["clean"] = not any(out["leaks"].values())
    summary.write_text(json.dumps(out, indent=1))
    return out


def pin_models() -> Path:
    """Write [isolation] opencode_models: models.dev as the CLI fetched it into the OpenCode
    home's cache, or straight from models.dev when the CLI has not fetched it."""
    src = opencode_home() / "cache" / "opencode" / "models.json"
    if not src.is_file():
        subprocess.run([opencode_bin(), "models"], env={**{k: v for k, v in os.environ.items()
                                                           if not k.startswith(ENV_DROP)}, **home_env()},
                       capture_output=True, timeout=120)
    if src.is_file():
        text = src.read_text(encoding="utf-8")
    else:   # before any login the CLI fetches nothing: the same list straight from models.dev
        req = urllib.request.Request(MODELS_DEV, headers={"User-Agent": "wys-pin-models"})
        with urllib.request.urlopen(req, timeout=60) as r:
            text = r.read().decode("utf-8")
        json.loads(text)
    out = _path("opencode_models", "~/wys/opencode-models.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    return out


def login() -> int:
    """`opencode auth login` in the isolated home (interactive: pick the provider)."""
    h = opencode_home()
    for d in home_env(h).values():
        Path(d).mkdir(parents=True, exist_ok=True)
    e = {k: v for k, v in os.environ.items() if not k.startswith(ENV_DROP)}
    return subprocess.run([opencode_bin(), "auth", "login"], env={**e, **home_env(h)}).returncode


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["pin-models"]:
        print(pin_models())
    elif sys.argv[1:] == ["login"]:
        raise SystemExit(login())
    else:
        raise SystemExit("usage: python -m wys.opencode_runner login | pin-models")
