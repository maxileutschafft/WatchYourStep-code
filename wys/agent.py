"""The one model call of the harness, through one of three agent CLIs:
  opencode (default)  -> opencode run (wys/opencode_runner.py), any provider
  claude              -> claude -p (wys/claude_runner.py)
  codex               -> codex exec (wys/codex_runner.py), gpt-* models
The CLI is the --harness of a run, else config.toml [harness] agent, else opencode."""
from __future__ import annotations

from . import claude_runner, codex_runner, opencode_runner
from .claude_runner import RunRequest, RunResult
from .config import claude_bin, section

RUNNERS = {"opencode": opencode_runner, "claude": claude_runner, "codex": codex_runner}
DEFAULT = "opencode"
PROVIDERS = {"claude-": "anthropic", "gpt-": "openai"}   # OpenCode provider of a bare model name


def cli(harness: str | None = None) -> str:
    h = harness or section("harness").get("agent") or DEFAULT
    if h not in RUNNERS:
        raise ValueError(f"unknown harness {h!r}; one of {', '.join(RUNNERS)}")
    return h


def model_for(harness: str, model: str) -> str:
    """The model name as the CLI takes it: provider/model for OpenCode (anthropic/
    and openai/ added to claude-* and gpt-*), the bare name for claude and codex."""
    if harness == "opencode":
        if "/" in model:
            return model
        for prefix, provider in PROVIDERS.items():
            if model.startswith(prefix):
                return f"{provider}/{model}"
        raise ValueError(f"OpenCode needs provider/model, got {model!r}")
    provider, _, rest = model.partition("/")
    bare = rest if rest and provider in PROVIDERS.values() else model
    family = {"claude": "claude-", "codex": "gpt-"}[harness]
    alias = harness == "claude" and bare in ("opus", "sonnet", "haiku", "fable")   # claude -p's own aliases
    if "/" in bare or not (bare.startswith(family) or alias):
        raise ValueError(f"--harness {harness} runs {family}* models only, got {model!r} "
                         f"(other models: --harness opencode with provider/model)")
    return bare


def cli_version(harness: str) -> str | None:
    """`<cli> --version` of the agent CLI the run uses (recorded in session.json and sent with
    a submission), or None when the CLI does not answer."""
    import subprocess
    try:
        b = {"opencode": opencode_runner.opencode_bin, "claude": claude_bin, "codex": codex_runner.codex_bin}[harness]()
        out = subprocess.run([b, "--version"], capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return out.splitlines()[0][:200] if out else None


def run(req: RunRequest, harness: str | None = None) -> RunResult:
    return RUNNERS[cli(harness)].run(req)
