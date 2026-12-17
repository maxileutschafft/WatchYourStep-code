"""Live HTML timeline of a construction session: every operation with its
screenshot, interleaved with what the agent wrote between them (read from the
claude stream claude_runner records in <session_dir>/transcript.jsonl).
Rewritten after every step; the page reloads itself while the session is
running.
"""
from __future__ import annotations

import html
import json
from datetime import datetime
from pathlib import Path


def _ts(s):
    try:
        return datetime.fromisoformat(s).timestamp()
    except Exception:
        return 0.0


def _agent_events(session_dir: Path) -> list[dict]:
    """The agent's own words between tool calls, and the end of each turn."""
    out = []
    f = session_dir / "transcript.jsonl"
    if not f.is_file():
        return out
    for line in f.read_text(errors="replace").splitlines():
        try:
            rec = json.loads(line)
        except Exception:
            continue
        ev, t = rec.get("event") or {}, _ts(rec.get("time_utc", ""))
        if ev.get("type") == "assistant":
            for block in (ev.get("message") or {}).get("content") or []:
                if block.get("type") == "text" and block.get("text", "").strip():
                    out.append({"t": t, "kind": "agent", "text": block["text"], "final": False})
        elif ev.get("type") == "result":
            out.append({"t": t, "kind": "call",
                        "text": "turn ended" + (f" ({ev.get('subtype')})" if ev.get("subtype") else "")})
    return out


CSS = """
:root{--bg:#fafaf8;--fg:#1d1d1b;--muted:#6b6b66;--card:#fff;--line:#e2e2dc;--ok:#1f7a3a;--bad:#b3261e;--agent:#eef3fb}
@media (prefers-color-scheme: dark){:root{--bg:#161615;--fg:#ececea;--muted:#9a9a94;--card:#1f1f1d;--line:#333330;--ok:#6fcf8a;--bad:#ff8a80;--agent:#1c2533}}
body{background:var(--bg);color:var(--fg);font:14px/1.45 -apple-system,system-ui,sans-serif;margin:0 auto;max-width:1100px;padding:16px}
h1{font-size:20px;margin:0 0 4px}.sub{color:var(--muted);margin-bottom:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px;margin:10px 0}
.agent{background:var(--agent)}.op{font-weight:600}.ok{color:var(--ok)}.bad{color:var(--bad)}
pre{white-space:pre-wrap;word-break:break-word;font:12px/1.4 ui-monospace,Menlo,monospace;margin:6px 0;max-height:360px;overflow:auto}
img{max-width:100%;border:1px solid var(--line);border-radius:4px;margin-top:6px}
.meta{color:var(--muted);font-size:12px}
"""


def build(session_dir) -> Path:
    d = Path(session_dir)
    steps = []
    log = d / "steps.jsonl"
    if log.exists():
        for line in log.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                r["t"] = _ts(r.get("time_utc", ""))
                r["kind"] = "step"
                steps.append(r)
    meta = {}
    if (d / "session.json").exists():
        meta = json.loads((d / "session.json").read_text())
    running = meta.get("status", "running") == "running"
    items = sorted(steps + _agent_events(d), key=lambda x: x["t"])

    n_run = sum(1 for s in steps if s["op"] == "run")
    n_ok = sum(1 for s in steps if s["op"] == "run" and s.get("ok"))
    n_view = sum(1 for s in steps if s["op"] in ("view", "pick"))
    parts = [f"<!doctype html><html><head><meta charset='utf-8'>"
             f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
             + ("<meta http-equiv='refresh' content='3'>" if running else "")
             + f"<title>Construction session</title><style>{CSS}</style></head><body>",
             f"<h1>Construction session: {html.escape(str(meta.get('case', '')))}</h1>",
             f"<div class='sub'>{html.escape(str(meta.get('model', '')))} / "
             f"{html.escape(str(meta.get('effort', '')))} &middot; status: "
             f"<b>{html.escape(str(meta.get('status', 'running')))}</b> &middot; "
             f"{len(steps)} operations: {n_ok}/{n_run} run commands without error, "
             f"{n_view} view/pick</div>"]
    for it in items:
        if it["kind"] == "agent":
            parts.append(f"<div class='card agent'><div class='meta'>agent{' (final)' if it['final'] else ''}"
                         f"</div><pre>{html.escape(it['text'])}</pre></div>")
            continue
        if it["kind"] == "call":
            parts.append(f"<div class='meta'>&mdash; {html.escape(it['text'])}</div>")
            continue
        status = ""
        if it.get("accepted") is True:
            status = "<span class='ok'>applied</span>"
        elif it.get("accepted") is False or it.get("error"):
            status = "<span class='bad'>not applied / error</span>"
        fin = it.get("finish")
        if fin:
            status = "<span class='ok'>exported</span>"
        args = dict(it.get("args") or {})
        code = args.pop("code", None)
        body = [f"<div class='op'>#{it['step']} {html.escape(it['op'])} {status}"
                f" <span class='meta'>{html.escape(json.dumps(args)) if args else ''} "
                f"&middot; {it.get('roundtrip_s', '')} s &middot; {html.escape(it.get('source', ''))}</span></div>"]
        if code:
            body.append(f"<pre>{html.escape(code)}</pre>")
        for key in ("error", "stdout", "message"):
            if it.get(key):
                body.append(f"<pre class='{'bad' if key == 'error' else ''}'>{html.escape(str(it[key]))}</pre>")
        if it.get("hit"):
            body.append(f"<pre>{html.escape(json.dumps(it['hit']))}</pre>")
        if fin:
            body.append(f"<pre>{html.escape(json.dumps(fin, indent=1))}</pre>")
        if it.get("state_text"):
            body.append(f"<pre class='meta'>{html.escape(it['state_text'])}\n{html.escape(it.get('camera_text') or '')}</pre>")
        if it.get("image"):
            body.append(f"<img loading='lazy' src='{html.escape(it['image'])}'>")
        parts.append("<div class='card'>" + "".join(body) + "</div>")
    parts.append("</body></html>")
    out = d / "report.html"
    tmp = d / "report.html.tmp"
    tmp.write_text("\n".join(parts))
    tmp.replace(out)
    return out
