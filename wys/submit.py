"""Submit hand-ins to the WatchYourSTEP server and follow their validation.

    python -m wys.submit --name "my-model" --task hand_screw_press handin/assembly.step
    python -m wys.submit --name "my-model" runs.zip
    python -m wys.submit --name "my-model" my_runs/          # a folder is zipped first

A zip holds one STEP file per run. The task of each file is the first path
component or the file stem, matched against a task slug or id:
`<slug>/<any>.step`, `<slug>.step`, `DA-01_run3.step`. Several files of one
task are several runs. A single STEP file needs --task. In a folder, a harness run
(a folder with session.json) gives only its hand-in, final/assembly.step.

For a STEP file of a harness run (<run>/final/assembly.step), the client also sends what
the run's session.json records: harness, its CLI version, model, effort, variant and
repo commit. The server stores it with the file.

The server's base URL comes from --server, else $WYS_SERVER, else
DEFAULT_SERVER. Only the Python standard library is used.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
import zipfile
from pathlib import Path

DEFAULT_SERVER = "https://watchyourstep.mlsg.cit.tum.de"
STEP_SUFFIXES = (".step", ".stp")
# what a run's session.json tells about how the hand-in was made; sent along as submission metadata
META_KEYS = {"cli": "harness", "cli_version": "cli_version", "model": "model", "effort": "effort",
             "variant": "variant", "repo_commit": "repo_commit"}


def _run_meta(step: Path) -> dict | None:
    """Harness, CLI version, model, effort, variant and repo commit from the session.json of the run
    the STEP file comes from (<run>/final/assembly.step); None for a STEP made elsewhere."""
    for d in (step.parent, step.parent.parent):
        f = d / "session.json"
        if f.is_file():
            try:
                s = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return None
            m = {out: str(s[k]) for k, out in META_KEYS.items() if s.get(k) is not None}
            return m or None
    return None


def _q(v: str) -> str:
    """A form value inside a quoted header parameter (RFC 7578: quote and line breaks percent-encoded)."""
    return v.replace("\r", "%0D").replace("\n", "%0A").replace('"', "%22")


def _multipart(fields: dict[str, str], file_field: str, filename: str, data: bytes) -> tuple[bytes, str]:
    boundary = uuid.uuid4().hex
    out = io.BytesIO()
    for k, v in fields.items():
        out.write(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{_q(k)}\"\r\n\r\n{v}\r\n".encode())
    ctype = "application/zip" if filename.lower().endswith(".zip") else "application/octet-stream"
    out.write(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{file_field}\"; "
              f"filename=\"{_q(filename)}\"\r\nContent-Type: {ctype}\r\n\r\n".encode())
    out.write(data)
    out.write(f"\r\n--{boundary}--\r\n".encode())
    return out.getvalue(), f"multipart/form-data; boundary={boundary}"


def _request(url: str, data: bytes | None = None, ctype: str | None = None, timeout: float = 600) -> dict:
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET")
    if ctype:
        req.add_header("Content-Type", ctype)
    req.add_header("Accept", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        raise SystemExit(f"server answered {exc.code} for {url}: {body[:500]}") from None
    except urllib.error.URLError as exc:
        raise SystemExit(f"cannot reach {url}: {exc.reason}") from None


def _zip_folder(folder: Path) -> tuple[str, bytes, dict]:
    """The STEP files under `folder` into a zip, and the run metadata of each file from a harness
    run. A run folder (one with session.json) gives only its hand-in final/assembly.step, as
    <task>/<run>.step; every other STEP file keeps its path relative to the folder."""
    runs = sorted(f.parent for f in folder.rglob("session.json"))
    files = []   # (path, name in the zip)
    for r in runs:   # harness runs: only the hand-in, named <task>/<run>.step
        step = r / "final" / "assembly.step"
        if step.is_file():
            try:
                case = json.loads((r / "session.json").read_text(encoding="utf-8")).get("case")
            except (OSError, ValueError):
                case = None
            files.append((step, f"{case or r.parent.name}/{r.name}.step"))
    for p in sorted(folder.rglob("*")):   # every other STEP file, path relative to the folder
        if p.is_file() and p.suffix.lower() in STEP_SUFFIXES and not any(r in p.parents for r in runs):
            files.append((p, p.relative_to(folder).as_posix()))
    if not files:
        raise SystemExit(f"no .step/.stp files under {folder}")
    buf, meta = io.BytesIO(), {}
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p, name in files:
            z.write(p, name)
            if m := _run_meta(p):
                meta[name] = m
    print(f"zipped {len(files)} STEP file(s) from {folder}")
    return f"{folder.name or 'submission'}.zip", buf.getvalue(), meta


def _payload(path: Path, task: str | None) -> tuple[str, bytes, dict]:
    if path.is_dir():
        return _zip_folder(path)
    if not path.is_file():
        raise SystemExit(f"{path} does not exist")
    suffix = path.suffix.lower()
    if suffix in STEP_SUFFIXES:
        if not task:
            raise SystemExit("a single STEP file needs --task <slug or id>")
    elif suffix == ".zip":
        if task:
            raise SystemExit("--task applies to a single STEP file only; in a zip the paths name the tasks")
    else:
        raise SystemExit(f"{path}: expected a .step/.stp file, a .zip or a folder")
    m = _run_meta(path) if suffix in STEP_SUFFIXES else None
    return path.name, path.read_bytes(), ({path.name: m} if m else {})


def _line(sub: dict) -> str:
    p = sub.get("progress") or {}
    items = sub.get("items") or []
    errors = sum(1 for i in items if i.get("status") == "error")
    return (f"{sub.get('status', '?'):8} {p.get('done', 0)}/{p.get('total', len(items))} validated"
            + (f", {errors} error(s)" if errors else ""))


def _print_items(items: list[dict]) -> None:
    for i in items:
        s = i.get("score") or {}
        score = f"{s.get('passed')}/{s.get('applicable')} checks" if s else ""
        extra = i.get("error") or score
        print(f"  {i.get('n', ''):>3}  {i.get('task') or '-':40} {i.get('status', ''):8} {extra}  {i.get('file', '')}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m wys.submit", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split("\n\n", 1)[1])
    ap.add_argument("path", help="a .step/.stp file, a .zip of <task>/<run>.step, or a folder of STEP files")
    ap.add_argument("--name", required=True, help="the name shown on the leaderboard (model or team)")
    ap.add_argument("--task", default=None, help="task slug or id, required for a single STEP file")
    ap.add_argument("--server", default=os.environ.get("WYS_SERVER", DEFAULT_SERVER),
                    help="server base URL (default: $WYS_SERVER, else the public server)")
    ap.add_argument("--no-wait", action="store_true", help="upload only, do not follow the validation")
    ap.add_argument("--interval", type=float, default=10.0, help="seconds between progress checks (default 10)")
    a = ap.parse_args(argv)

    if not a.server:
        raise SystemExit("no server given: --server URL or $WYS_SERVER (the address is on the project page)")
    base = a.server.rstrip("/")
    filename, data, meta = _payload(Path(a.path).expanduser(), a.task)
    fields = {"name": a.name}
    if meta:   # {file name or path in the zip: {harness, cli_version, model, effort, variant, repo_commit}}
        fields["meta"] = json.dumps(meta)
    if a.task:
        fields["task"] = a.task
    body, ctype = _multipart(fields, "file", filename, data)
    print(f"uploading {filename} ({len(data) / 1e6:.1f} MB) to {base} ...", flush=True)
    sub = _request(f"{base}/api/submissions", body, ctype)
    sid, url = sub["id"], sub.get("url") or f"/s/{sub['id']}"
    page = url if url.startswith("http") else f"{base}{url}"
    print(f"submission {sid}: {page}", flush=True)
    if a.no_wait:
        return 0

    last = None
    while True:
        cur = _request(f"{base}/api/submissions/{sid}", timeout=60)
        line = _line(cur)
        if line != last:
            print(time.strftime("%H:%M:%S"), line, flush=True)
            last = line
        if cur.get("status") == "done":
            break
        time.sleep(a.interval)
    _print_items(cur.get("items") or [])
    if not cur.get("complete"):
        print("note: not every task has a validated run yet - a leaderboard listing needs one per task")
    print(f"results (private, open to anyone with the link): {page}")
    if cur.get("complete"):
        print("to appear on the leaderboard, request a listing on that page")
    return 0


if __name__ == "__main__":
    sys.exit(main())
