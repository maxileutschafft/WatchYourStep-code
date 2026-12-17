#!/usr/bin/env python3
"""Stdio MCP server: the harness agent's tools.

The agent builds the assembly in Python in its workspace (build123d plus the
fab helpers, through `run`) and hands in the STEP file fab.export writes to
handin/assembly.step. `view` renders a STEP file of the workspace (the hand-in
by default); the query tools a variant offers work on it too.

    python -m wys.construction.mcp_server \
        --session-id <id> --session-dir <dir> --workspace <dir> --shell-python <env>

Started by claude -p from the MCP config run_harness.py writes. None of the
tools refuses anything; when the claude -p call ends, run_harness.py takes
the hand-in as it stands.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from mcp.server.fastmcp import FastMCP, Image

from .. import prompts, variants
from .. import workspace as _ws
from .client import Session

SERVER = "harness"


def _description(tool: str) -> str:
    """What the model reads about a tool: prompts/harness/tools/<tool>.md. The
    parameter schema still comes from the function signature below."""
    return prompts.load(f"harness/tools/{tool}")


mcp = FastMCP(SERVER, instructions=prompts.load("harness/mcp_instructions"))

_SESSION: Session | None = None

# The agent's workspace (wys/workspace.py): the only files it can see.
_WORKSPACE: Path | None = None
_SHELL_PYTHON = str(variants.env_dir("cad-2026-11"))  # --shell-python: the variant's env
_SHELL_TIMEOUT = 1800.0
_QUERIES = None                       # wys.geo_tools.QueryTools, made on the first view or query
_IMAGE_SIZE = (1000, 750)


def _queries():
    global _QUERIES
    if _QUERIES is None:
        from ..geo_tools import QueryTools
        _QUERIES = QueryTools(_SESSION, _SESSION.dir)
    return _QUERIES


@mcp.tool(description=_description("view"))
def view(file: str | None = None, orientation: str | None = None, azimuth: float | None = None,
         elevation: float | None = None, zoom: float = 1.0, look_at: list[float] | None = None,
         parts: list[str] | None = None, ghost: list[str] | None = None, xray: bool = False,
         section: str | dict | None = None, labels: bool = False) -> list:
    args = {"orientation": orientation, "azimuth": azimuth, "elevation": elevation, "zoom": zoom,
            "look_at": look_at, "parts": parts, "ghost": ghost, "xray": xray or None, "section": section,
            "labels": labels or None}
    args = {k: v for k, v in args.items() if v is not None}
    args["width"], args["height"] = _IMAGE_SIZE
    text, image = _queries().ask("view", args, file)
    _SESSION.log_step("view", {**args, "file": file}, {"ok": image is not None, "message": (text.splitlines() or [""])[0][:200],
                                                      "stdout": text}, image=image)
    out = []
    if image is not None:
        out.append(Image(data=image.read_bytes(), format="png").to_image_content())
    out.append(text)
    return out


@mcp.tool(description=_description("read_file"))
def read_file(path: str = ".") -> list:
    try:
        got = _ws.read(_WORKSPACE, path)
    except _ws.WorkspaceError as exc:
        _SESSION.log_step("read_file", {"path": path}, {"ok": False, "error": str(exc)})
        return [f"read_file refused: {exc}"]
    if got["kind"] == "image":
        _SESSION.log_step("read_file", {"path": path}, {"ok": True, "message": "image"})
        return [Image(data=got["data"], format=got["format"]).to_image_content(), f"{path} (image)"]
    _SESSION.log_step("read_file", {"path": path}, {"ok": True, "message": f"{len(got['text'])} characters"})
    return [got["text"]]


def write_file(path: str, content: str) -> list:
    try:
        target = _ws.write(_WORKSPACE, path, content)
    except _ws.WorkspaceError as exc:
        _SESSION.log_step("write_file", {"path": path}, {"ok": False, "error": str(exc)})
        return [f"write_file refused: {exc}"]
    rel = target.relative_to(_WORKSPACE)
    _SESSION.log_step("write_file", {"path": str(rel), "content": content},
                      {"ok": True, "message": f"{len(content)} characters"})
    return [f"wrote {rel} ({len(content)} characters)"]


def run(command: str) -> list:
    from .. import sandbox
    try:
        res = sandbox.run(_WORKSPACE, command, python=_SHELL_PYTHON, timeout_seconds=_SHELL_TIMEOUT)
    except sandbox.SandboxUnavailable as exc:
        _SESSION.log_step("run", {"command": command}, {"ok": False, "error": str(exc)})
        return [f"run is not available: {exc}"]
    _SESSION.log_step("run", {"command": command},
                      {"ok": res["exit_code"] == 0 and not res["timed_out"], **res})
    head = (f"exit code {res['exit_code']}, {res['seconds']} s"
            + (f" - KILLED after the {_SHELL_TIMEOUT:g} s limit" if res["timed_out"] else ""))
    parts = [head]
    if res["stdout"]:
        parts.append("stdout:\n" + res["stdout"])
    if res["stderr"]:
        parts.append("stderr:\n" + res["stderr"])
    return ["\n".join(parts)]


# write_file and run always exist: the agent builds by writing scripts and running them.
mcp.add_tool(write_file, name="write_file", description=_description("write_file"))
mcp.add_tool(run, name="run", description=_description("run"))


# -- geometric queries on a STEP file of the workspace (variant tools, wys/geo_tools.py, geoquery/) --

def _query(tool: str, args: dict, file: str | None) -> list:
    args = {k: v for k, v in args.items() if v is not None}
    text, _ = _queries().ask(tool, args, file)
    _SESSION.log_step(tool, {**args, "file": file},
                      {"ok": True, "message": text.splitlines()[0][:200] if text else "", "stdout": text})
    return [text]


def contacts(part: str, max_gap: float = 0.5, file: str | None = None) -> list:
    return _query("contacts", {"part": part, "max_gap": max_gap}, file)


def move_test(parts: list[str], direction: str | list[float], distance: float | None = None,
              ignore: list[str] | None = None, file: str | None = None) -> list:
    return _query("move_test", {"parts": parts, "direction": direction, "distance": distance, "ignore": ignore},
                  file)


def removal_directions(parts: list[str], ignore: list[str] | None = None,
                       directions: list[str | list[float]] | None = None, file: str | None = None) -> list:
    return _query("removal_directions", {"parts": parts, "ignore": ignore, "directions": directions}, file)


def tool_access(point: list[float], direction: str | list[float], diameter: float, length: float,
                ignore: list[str] | None = None, file: str | None = None) -> list:
    return _query("tool_access", {"point": point, "direction": direction, "diameter": diameter, "length": length,
                                  "ignore": ignore}, file)


def interference(parts: list[str] | None = None, include_touching: bool = False, file: str | None = None) -> list:
    return _query("interference", {"parts": parts, "include_touching": include_touching or None}, file)


def measure(a: str | list[str], b: str | list[str], file: str | None = None) -> list:
    return _query("measure", {"a": a, "b": b}, file)


AGENT_TOOLS = {f.__name__: f for f in (contacts, move_test, removal_directions, tool_access, interference, measure)}


def tool_description(name: str) -> str:
    """A query tool's description (prompts/harness/queries/)."""
    return prompts.load(f"harness/queries/{name}")


def enable_agent_tools(names: list[str]) -> None:
    """Register the query tools a variant offers ([tools])."""
    for n in names:
        if not mcp._tool_manager.get_tool(n):
            mcp.add_tool(AGENT_TOOLS[n], name=n, description=tool_description(n))


def main() -> int:
    global _SESSION, _WORKSPACE, _SHELL_PYTHON, _SHELL_TIMEOUT, _IMAGE_SIZE
    ap = argparse.ArgumentParser()
    ap.add_argument("--session-id", required=True)
    ap.add_argument("--session-dir", required=True)
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--shell-python", default=_SHELL_PYTHON)
    ap.add_argument("--image-size", default="1000x750", help="view images, WxH px")
    ap.add_argument("--shell-timeout", type=float, default=1800.0)
    ap.add_argument("--agent-tools", default="", help="comma-separated query tools (variant [tools])")
    a = ap.parse_args()
    _WORKSPACE = Path(a.workspace).resolve()
    _SESSION = Session(a.session_id, a.session_dir, _WORKSPACE)
    _SHELL_PYTHON, _SHELL_TIMEOUT = a.shell_python, a.shell_timeout
    w, h = a.image_size.lower().split("x")
    _IMAGE_SIZE = (int(w), int(h))
    if a.agent_tools:
        enable_agent_tools([t for t in a.agent_tools.split(",") if t])
    mcp.run(transport="stdio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
