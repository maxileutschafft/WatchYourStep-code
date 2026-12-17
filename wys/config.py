"""Repo paths and config.toml, read once."""
from __future__ import annotations

import json
import os
import tomllib
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "tasks"
PROMPTS = ROOT / "prompts"

CFG = tomllib.loads((ROOT / "config.toml").read_text())


def path_setting(p: str) -> Path:
    """A configured path: ~ expanded, relative paths taken from the repo root."""
    p = Path(os.path.expanduser(p))
    return (p if p.is_absolute() else ROOT / p).resolve()


# Run dirs live outside the repo (config [isolation] runs_root): claude -p
# would otherwise find a CLAUDE.md or git history from a run's working
# directory. $WYS_RUNS overrides the config.
RUNS = path_setting(os.environ.get("WYS_RUNS") or CFG.get("isolation", {}).get("runs_root", "~/wys/runs"))


def section(name: str) -> dict:
    return CFG.get(name, {})


def case_dir(case: str) -> Path:
    """The folder of a task, by its slug, id or folder name: tasks/<XX>_<slug>/
    with the two-letter group of its id (DA_..., SL_...)."""
    found = [d for d in sorted(CASES.iterdir()) if (d / "task.md").is_file()
             and case in (slug(d), d.name, task_id(d))]
    if len(found) != 1:
        known = ", ".join(sorted(slug(p.parent) for p in CASES.glob("*/task.md")))
        why = "no" if not found else "more than one"
        raise FileNotFoundError(f"unknown task {case!r} ({why} folder with a task.md); known: {known}")
    return found[0]


def slug(folder: Path) -> str:
    """The task name of a task folder (its folder name without the group prefix)."""
    try:
        return json.loads((folder / "case.json").read_text())["slug"]
    except (FileNotFoundError, KeyError, ValueError):
        return folder.name


def task_id(folder: Path) -> str | None:
    try:
        return json.loads((folder / "case.json").read_text()).get("id")
    except (FileNotFoundError, ValueError):
        return None


def claude_bin() -> str:
    """The claude CLI the runs use: [isolation] claude_bin (a pinned copy is
    recommended; a configured path that is missing is an error), else `claude`
    on PATH."""
    rel = section("isolation").get("claude_bin")
    if not rel:
        return "claude"
    p = path_setting(rel)
    if not p.is_file():
        raise FileNotFoundError(f"pinned claude CLI {p} is missing (config.toml [isolation] claude_bin)")
    return str(p)


def account_env() -> dict:
    """The environment that selects the Claude login: CLAUDE_CONFIG_DIR from
    [isolation] claude_config_dir when set ({} = the CLI's own login)."""
    d = section("isolation").get("claude_config_dir")
    if not d:
        return {}
    p = path_setting(d)
    if not p.is_dir():
        raise FileNotFoundError(f"Claude config folder {p} does not exist - log in once with "
                                f"CLAUDE_CONFIG_DIR={p} {claude_bin()}")
    return {"CLAUDE_CONFIG_DIR": str(p)}


def new_run_dir(parent: Path, tag: str) -> Path:
    """A fresh run folder <parent>/<YYYYmmdd_HHMMSS>_<tag>[-<n>]."""
    tag = tag.replace("/", "_")
    base = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{tag}"
    parent.mkdir(parents=True, exist_ok=True)
    for n in range(1, 1000):
        d = parent / (base if n == 1 else f"{base}-{n}")
        try:
            d.mkdir()
            return d
        except FileExistsError:
            continue
    raise RuntimeError(f"no free run folder name under {parent}")
