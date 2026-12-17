"""Harness variants: what an experiment changes, as data instead of code
(see the README, "Variants").

A variant is a folder variants/<name>/ with a variant.toml. The prompt texts
it names live in prompts/ like every other prompt (user, 2026-10-22: all
prompts in one place); a file in the variant's folder works too. It can add prompt text before the primer or after the task, replace a
prompt or tool-description fragment, put files into the workspace's inputs/,
choose the Python environment of `run` and its timeout, and set the model or
the effort. Everything it does not name stays as config.toml and prompts/ have
it. The six variants of the study set (user, 2026-11-04) all prepend the
role and research line; DEFAULT is the one a run gets when none is named.

    v = variants.load("role_plain")
    v.fingerprint(...)       # hash of everything the variant puts in front of the agent

Rules that keep studies comparable: a variant with runs is never edited (a
change is a new name); an environment is never changed in place (a new
package set is a new env); a run records the variant's name and fingerprint.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .config import PROMPTS, ROOT, path_setting, section

VARIANTS = ROOT / "variants"
DEFAULT = "base_medium"                # the variant a run gets when none is named
ENVS = ROOT / "envs"                   # envs/<name>/requirements.lock (+ python-version) under version control
CONDITIONS = ("harness", "naked", "reference", "isolation_check")
_KEYS = {"description": str, "prompt": dict, "inputs": dict, "sandbox": dict, "model": dict, "tools": list}
_PROMPT_KEYS = {"prepend", "after_task", "replace"}
_SANDBOX_KEYS = {"env", "timeout_seconds"}
_MODEL_KEYS = {"name", "effort"}


class VariantError(ValueError):
    pass


@dataclass
class Variant:
    name: str
    folder: Path
    description: str = ""
    prepend: list[str] = field(default_factory=list)       # fragment refs, before the primer
    after_task: list[str] = field(default_factory=list)    # fragment refs, right after the task
    replace: dict[str, Path] = field(default_factory=dict)  # prompts name -> replacement file
    inputs: dict[str, Path] = field(default_factory=dict)  # path under inputs/ -> source file
    env: str = "cad-2026-11"
    shell_timeout: float | None = None
    model: str | None = None
    effort: str | None = None
    tools: list[str] = field(default_factory=list)       # extra MCP tools (geo_tools.QUERY_TOOLS)

    # -- prompt text -----------------------------------------------------------

    def fragment(self, ref: str) -> str:
        """A prompt text a variant names: `x.md` is a file in the variant's
        folder, anything else a name under prompts/ as prompts.load takes it.
        Both follow the conventions of prompts/README.md (comments stripped,
        no slots)."""
        from . import prompts
        if ref.endswith(".md"):
            return prompts.load_file(self.folder / ref)
        return prompts.load(ref)

    def overrides(self) -> dict[str, str]:
        """prompts name -> absolute replacement path, for prompts.set_overrides
        and the MCP server's environment."""
        return {k: str(p) for k, p in self.replace.items()}

    # -- environment -----------------------------------------------------------

    # -- identity --------------------------------------------------------------

    def fingerprint(self, texts: dict[str, str]) -> str:
        """sha256 over everything that makes the variant what the agent gets,
        independent of the case: `texts` are the resolved prompt fragments and
        tool descriptions (name -> text, after overrides), plus the input
        files, the environment's lock file, the timeout and model settings."""
        h = hashlib.sha256()
        doc = {"texts": texts,
               "inputs": {k: _sha(p) for k, p in sorted(self.inputs.items())},
               "env": self.env, "env_lock": _sha(env_lock(self.env)),
               "shell_timeout": self.shell_timeout, "model": self.model, "effort": self.effort}
        if self.tools:
            doc["tools"] = list(self.tools)
        h.update(json.dumps(doc, sort_keys=True, ensure_ascii=False).encode())
        return h.hexdigest()


def names() -> list[str]:
    return sorted(p.parent.name for p in VARIANTS.glob("*/variant.toml"))


def load(name: str | None) -> Variant:
    """The variant `name` (None means DEFAULT), checked: unknown keys, missing
    files and replacements of fragments that do not exist are errors, so a typo
    never runs silently as the default."""
    name = name or DEFAULT
    folder = VARIANTS / name
    f = folder / "variant.toml"
    if not f.is_file():
        raise VariantError(f"unknown variant {name!r}; known: {', '.join(names())}")
    if name in CONDITIONS:
        raise VariantError(f"variant name {name!r} is a condition name")
    data = tomllib.loads(f.read_text(encoding="utf-8"))
    _only(data, set(_KEYS), f)
    p, sb, m = data.get("prompt", {}), data.get("sandbox", {}), data.get("model", {})
    _only(p, _PROMPT_KEYS, f, "[prompt]")
    _only(sb, _SANDBOX_KEYS, f, "[sandbox]")
    _only(m, _MODEL_KEYS, f, "[model]")
    v = Variant(name=name, folder=folder, description=data.get("description", ""),
                prepend=_list(p.get("prepend")), after_task=_list(p.get("after_task")),
                env=sb.get("env", "cad-2026-11"), shell_timeout=sb.get("timeout_seconds"),
                model=m.get("name"), effort=m.get("effort"), tools=list(data.get("tools") or []))
    from .geo_tools import QUERY_TOOLS as TOOLS
    unknown = [t for t in v.tools if t not in TOOLS]
    if unknown:
        raise VariantError(f"{f}: unknown tools {unknown}; known: {', '.join(TOOLS)}")
    for key, src in (p.get("replace") or {}).items():
        if not (PROMPTS / "harness" / f"{key}.md").is_file():
            raise VariantError(f"{f}: replace {key!r}: there is no prompts/harness/{key}.md")
        v.replace[f"harness/{key}"] = _source(folder, src, f)
    for dest, src in (data.get("inputs") or {}).items():
        if Path(dest).is_absolute() or ".." in Path(dest).parts:
            raise VariantError(f"{f}: inputs {dest!r} must be a relative path under inputs/")
        v.inputs[dest] = _source(folder, src, f)
    for ref in v.prepend + v.after_task:
        if ref.endswith(".md"):
            _file(folder, ref, f)
        elif not (PROMPTS / f"{ref}.md").is_file():
            raise VariantError(f"{f}: no prompt fragment prompts/{ref}.md")
    if not env_lock(v.env).is_file():
        raise VariantError(f"{f}: no environment envs/{v.env}/requirements.lock")
    if v.effort and v.effort not in ("low", "medium", "high", "xhigh", "max"):
        raise VariantError(f"{f}: effort {v.effort!r}")
    return v


def resolve_model(v: Variant, cli_model: str | None, cli_effort: str | None) -> tuple[str, str]:
    """Model and effort of a run: the command line (or queue item), else the
    variant, else config.toml [model]. A command line that contradicts the
    variant is an error - the run would not be the variant it says."""
    m = section("model")
    for what, cli, var in (("model", cli_model, v.model), ("effort", cli_effort, v.effort)):
        if cli and var and cli != var:
            raise VariantError(f"variant {v.name} sets {what} {var!r}, the run asks for {cli!r}")
    return (cli_model or v.model or m.get("name"), cli_effort or v.effort or m.get("effort"))


# -- environments ---------------------------------------------------------------

def env_lock(env: str) -> Path:
    return ENVS / env / "requirements.lock"


def env_dir(env: str) -> Path:
    """Where an environment is built: [isolation] envs_root/<env>, outside the
    repo like the run dirs."""
    root = os.environ.get("WYS_ENVS") or section("isolation").get("envs_root", "~/wys/envs")
    return path_setting(root) / env


def build_env(env: str) -> Path:
    """Build envs/<env> with uv from its lock file and python-version. Refuses
    to touch an environment that exists: environments are never changed in
    place."""
    d = env_dir(env)
    if d.exists():
        raise VariantError(f"{d} exists - an environment is never rebuilt in place; make a new one")
    lock = env_lock(env)
    py = (ENVS / env / "python-version").read_text().strip()
    subprocess.run(["uv", "venv", "--python", py, str(d)], check=True)
    subprocess.run(["uv", "pip", "install", "--python", str(d / "bin" / "python"), "-r", str(lock)], check=True)
    (d / "requirements.lock.sha256").write_text(_sha(lock) + "\n")
    return d


def check_env(env: str) -> Path:
    """The environment's folder (what wys/sandbox.py takes), after checking
    it was built from the lock file as it is now."""
    d = env_dir(env)
    stamp = d / "requirements.lock.sha256"
    if not stamp.is_file():
        raise VariantError(f"environment {env} is not built: python -m wys.variants build-env {env}")
    if stamp.read_text().strip() != _sha(env_lock(env)):
        raise VariantError(f"environment {env} was built from another requirements.lock - make a new env")
    return d


# -- helpers --------------------------------------------------------------------

def repo_state() -> dict:
    """The commit the driver ran from, and whether the tree had changes."""
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                                    capture_output=True, text=True).stdout.strip())
    except OSError:
        return {}
    return {"repo_commit": head, "repo_dirty": dirty}


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _list(x) -> list[str]:
    return [] if x is None else [x] if isinstance(x, str) else list(x)


def _source(folder: Path, ref: str, f: Path) -> Path:
    """A file a variant names: `x.md` (or any name with a suffix) in the
    variant's folder, else a name under prompts/ (where prompt texts live)."""
    if Path(ref).suffix:
        return _file(folder, ref, f)
    p = PROMPTS / f"{ref}.md"
    if not p.is_file():
        raise VariantError(f"{f}: no prompt fragment prompts/{ref}.md")
    return p


def _file(folder: Path, rel: str, f: Path) -> Path:
    p = (folder / rel).resolve()
    if not p.is_file() or folder.resolve() not in p.parents:
        raise VariantError(f"{f}: {rel!r} is not a file in {folder}")
    return p


def _only(d: dict, allowed: set, f: Path, where: str = "") -> None:
    extra = set(d) - allowed
    if extra:
        raise VariantError(f"{f}: unknown key(s) {sorted(extra)} {where}".strip())


def main() -> int:
    import sys
    a = sys.argv[1:]
    if a[:1] == ["build-env"] and len(a) == 2:
        print(build_env(a[1]))
        return 0
    if a[:1] == ["list"]:
        for n in names():
            v = load(n)
            print(f"{n:24} {v.description}")
        return 0
    print("usage: python -m wys.variants list | build-env <env>")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
