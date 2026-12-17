"""`run`: a shell command in the builder's workspace, inside a sandbox.

The builder writes scripts with `write_file` and runs them with `run` - any
shell command, e.g. `python beam_check.py`. Each command runs sandboxed, by
the sandbox of the OS:

  macOS   `sandbox-exec` (Seatbelt, built into macOS) with a profile written
          for its workspace (profile);
  Linux   bubblewrap (`bwrap`, e.g. apt install bubblewrap; Windows: WSL2) in
          new namespaces with only the folders below mounted (bwrap_args).

Both give the same guarantees:

  * no network at all;
  * writes only inside the workspace (and never into inputs/);
  * reads only in the system folders a shell and Python need, the
    workspace and the calculation environment: home, repo, other users,
    /tmp, /var (temp folders), /Applications, /Library, /opt, /usr/local and
    /Volumes cannot be read or listed (READ_CLOSED);
  * the calculation environment (the variant's env, envs/<name>; default cad-2026-11: build123d, numpy,
    scipy and pint) first on PATH, a clean environment (no tokens, no HOME of
    the user), a wall-clock timeout and a CPU-time limit.

Seatbelt applies the LAST matching rule, so each `allow` below re-opens a
part of what the `deny` above it closed: reading the repo, writing outside
the workspace and the network must all fail. bubblewrap starts from an empty
root, read-only, and mounts only the system folders (read-only, without
/usr/local, /home, /root, /opt, /mnt, /media, /srv, /tmp, /var), the environment
(read-only) and the workspace; a new network namespace has no interface but
loopback. Linux needs x86-64: the environment's lib3mf has no ARM wheels.

A calculation environment is built once from its lock file (README: Setup):

    python -m wys.variants build-env cad-2026-11
"""
from __future__ import annotations

import json
import os
import resource
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from .workspace import INPUTS

ROOT = Path(__file__).resolve().parents[1]          # the repo
REPO = ROOT
SANDBOX_EXEC = "/usr/bin/sandbox-exec"
BWRAP = "bwrap"
# Linux: the system folders mounted read-only (when they exist; a symlink, as
# /bin -> usr/bin on merged-/usr systems, is recreated as the same symlink)
LINUX_SYSTEM = ("/usr", "/bin", "/sbin", "/lib", "/lib32", "/lib64", "/libx32", "/etc")
LINUX_CLOSED = ("/usr/local",)          # inside LINUX_SYSTEM, covered by an empty tmpfs
MAX_OUTPUT_CHARS = 8000
MAX_FILE_BYTES = 200 * 1024 * 1024


# Everything outside the system folders is closed for reading: what stays
# readable is /usr (without /usr/local), /bin, /sbin, /System (without the data
# volume), /private/etc and /dev, plus SYSTEM_REOPEN. (A path-free
# `(deny file-read-data)` would be simpler but breaks getcwd in the shell.)
READ_CLOSED = ("/Users", "/Applications", "/Library", "/opt", "/Volumes", "/cores", "/usr/local",
               "/private/tmp", "/private/var", "/System/Volumes/Data")
SYSTEM_REOPEN = ("/private/var/db/dyld", "/private/var/db/timezone", "/private/var/select", "/Library/Fonts")


class SandboxUnavailable(RuntimeError):
    pass


def _q(path: Path | str) -> str:
    return json.dumps(str(path))                     # SBPL strings share JSON's quoting


def python_env(path: str | Path) -> tuple[Path, Path, list[Path]]:
    """(venv, its base interpreter's prefix, the symlinks between them) - all
    must stay readable: a venv's python is a link into the interpreter's
    install, often through a version alias that is itself a link (uv)."""
    venv = Path(path)
    if not venv.is_absolute():
        venv = ROOT / venv
    py = venv / "bin" / "python"
    if not py.exists():
        raise SandboxUnavailable(f"no calculation environment at {venv} - see wys/sandbox.py")
    out = subprocess.run([str(py), "-c", "import sys; print(sys.base_prefix)"],
                         capture_output=True, text=True, timeout=30)
    return venv.resolve(), Path(out.stdout.strip()).resolve(), _links(py)


def _links(path: Path, depth: int = 0) -> list[Path]:
    """Every symlink the kernel reads while resolving `path`."""
    out, cur = [], Path(path.anchor)
    for part in path.parts[1:]:
        cur = cur / part
        if cur.is_symlink() and depth < 20:
            out.append(cur)
            target = Path(os.readlink(cur))
            cur = target if target.is_absolute() else cur.parent / target
            out += _links(cur, depth + 1)
            cur = cur.resolve()
    return out


def profile(workspace: Path, venv: Path, base: Path, links: list[Path] = ()) -> str:
    ws = Path(workspace).resolve()
    return "\n".join([
        "(version 1)",
        "(allow default)",
        "(deny network*)",
        # the clipboard (pbpaste / pbcopy) goes through the pasteboard server
        "(deny mach-lookup (global-name \"com.apple.pasteboard.1\"))",
        "(deny file-write*)",
        f"(allow file-write* (subpath {_q(ws)}) (literal \"/dev/null\") (literal \"/dev/zero\")"
        " (literal \"/dev/stdout\") (literal \"/dev/stderr\") (regex #\"^/dev/fd/\"))",
        f"(deny file-write* (subpath {_q(ws / INPUTS)}))",
        "(deny file-read*" + "".join(f" (subpath {_q(d)})" for d in READ_CLOSED)
        + f" (subpath {_q(Path.home().resolve())}) (subpath {_q(REPO.resolve())}))",
        "(allow file-read*" + "".join(f" (subpath {_q(d)})" for d in SYSTEM_REOPEN) + ")",
        f"(allow file-read* (subpath {_q(ws)}) (subpath {_q(venv)}) (subpath {_q(base)})"
        + "".join(f" (literal {_q(link)})" for link in links) + ")",
        "",
    ])


def bwrap_args(workspace: Path, venv: Path, base: Path, links: list[Path] = ()) -> list[str]:
    """The bubblewrap arguments (before the command) for one workspace on Linux."""
    ws = Path(workspace).resolve()
    args = ["--unshare-all", "--die-with-parent", "--new-session"]
    for d in LINUX_SYSTEM:
        p = Path(d)
        if p.is_symlink():
            args += ["--symlink", os.readlink(p), d]
        elif p.is_dir():
            args += ["--ro-bind", d, d]
    for d in LINUX_CLOSED:
        if Path(d).is_dir():
            args += ["--tmpfs", d]
    args += ["--proc", "/proc", "--dev", "/dev"]
    bound = [base, venv]
    for d in bound:                     # later mounts lie on top: the env may live under /usr/local
        args += ["--ro-bind", str(d), str(d)]
    for link in links:                  # symlinks on the way to the interpreter, outside what is mounted
        if not any(link == d or d in link.parents for d in bound):
            args += ["--symlink", os.readlink(link), str(link)]
    args += ["--bind", str(ws), str(ws)]
    if (ws / INPUTS).is_dir():
        args += ["--ro-bind", str(ws / INPUTS), str(ws / INPUTS)]
    # the root itself (an empty tmpfs) read-only: writes go only into the workspace (TMPDIR is in it)
    return args + ["--remount-ro", "/", "--chdir", str(ws)]


def _sandboxed(ws: Path, venv: Path, base: Path, links: list[Path], command: str) -> list[str]:
    """The argv that runs `command` with /bin/sh in the sandbox of this OS."""
    if sys.platform == "darwin":
        if not Path(SANDBOX_EXEC).exists():
            raise SandboxUnavailable("run needs macOS sandbox-exec; it is not available here")
        # the profile inline (-p), never as a file: a file in the workspace could be rewritten by the agent
        return [SANDBOX_EXEC, "-p", profile(ws, venv, base, links), "/bin/sh", "-c", command]
    if sys.platform.startswith("linux"):
        import shutil
        bwrap = shutil.which(BWRAP)
        if not bwrap:
            raise SandboxUnavailable("run needs bubblewrap on Linux (e.g. sudo apt install bubblewrap)")
        return [bwrap, *bwrap_args(ws, venv, base, links), "/bin/sh", "-c", command]
    raise SandboxUnavailable(f"run has no sandbox for {sys.platform}: use macOS or Linux (on Windows: WSL2)")


def check() -> None:
    """Raises SandboxUnavailable when this machine cannot start the sandbox (e.g.
    a Linux kernel that refuses unprivileged namespaces to bubblewrap)."""
    if sys.platform == "darwin":
        if not Path(SANDBOX_EXEC).exists():
            raise SandboxUnavailable("run needs macOS sandbox-exec; it is not available here")
        return
    if not sys.platform.startswith("linux"):
        raise SandboxUnavailable(f"run has no sandbox for {sys.platform}: use macOS or Linux (on Windows: WSL2)")
    import shutil
    bwrap = shutil.which(BWRAP)
    if not bwrap:
        raise SandboxUnavailable("run needs bubblewrap on Linux (e.g. sudo apt install bubblewrap)")
    p = subprocess.run([bwrap, "--unshare-all", "--ro-bind", "/", "/", "true"], capture_output=True, text=True)
    if p.returncode != 0:
        raise SandboxUnavailable(f"bubblewrap cannot start a sandbox here: {p.stderr.strip()} "
                                 "(Ubuntu: install bubblewrap with apt, which allows it unprivileged namespaces)")


def run(workspace: Path, command: str, *, python: str | Path, timeout_seconds: float = 60.0) -> dict:
    """Run `command` with /bin/sh in the workspace, sandboxed. Never raises for
    a command that fails: the exit code and output come back as they are."""
    ws = Path(workspace).resolve()
    venv, base, links = python_env(python)
    tmp = ws / ".tmp"
    tmp.mkdir(exist_ok=True)
    argv = _sandboxed(ws, venv, base, links, command)
    env = {"PATH": f"{venv / 'bin'}:/usr/bin:/bin", "HOME": str(ws), "TMPDIR": str(tmp),
           "XDG_CACHE_HOME": str(ws / ".cache"), "LANG": "en_US.UTF-8", "LC_ALL": "en_US.UTF-8",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1", "VIRTUAL_ENV": str(venv)}
    if (ws / INPUTS / "lib").is_dir():          # the agent's helpers (workspace.stage_lib)
        env["PYTHONPATH"] = str(ws / INPUTS / "lib")
    # CPU time counts every thread: numpy, OpenCascade and the like run several,
    # so the CPU limit allows the wall-clock time on every core
    cpu = int(timeout_seconds) * (os.cpu_count() or 1) + 5

    def limits() -> None:
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
        resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_FILE_BYTES, MAX_FILE_BYTES))

    started = time.monotonic()
    # output into unlinked host-side temp files, not pipes: a process the command leaves
    # behind (even in a session of its own) can hold them open without blocking the harness
    with tempfile.TemporaryFile() as fo, tempfile.TemporaryFile() as fe:
        proc = subprocess.Popen(argv, cwd=ws, env=env, stdin=subprocess.DEVNULL, stdout=fo, stderr=fe,
                                start_new_session=True, preexec_fn=limits)
        timed_out = False
        try:
            proc.wait(timeout=timeout_seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            _kill(proc.pid)
            proc.wait()
        _kill(proc.pid)              # nothing the command started in the background outlives it
        out, err = _head_tail(fo), _head_tail(fe)
    return {"exit_code": proc.returncode, "timed_out": timed_out,
            "seconds": round(time.monotonic() - started, 2),
            "stdout": _cut(out.decode("utf-8", errors="replace")),
            "stderr": _cut(err.decode("utf-8", errors="replace"))}


def _head_tail(f, keep: int = 4 * MAX_OUTPUT_CHARS) -> bytes:
    """The start and the end of an output file (_cut shortens it further)."""
    size = f.seek(0, os.SEEK_END)
    f.seek(0)
    if size <= 2 * keep:
        return f.read()
    head = f.read(keep)
    f.seek(size - keep)
    return head + b"\n[...]\n" + f.read(keep)


def _kill(pgid: int) -> None:
    try:
        os.killpg(pgid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def _cut(text: str) -> str:
    if len(text) <= MAX_OUTPUT_CHARS:
        return text
    half = MAX_OUTPUT_CHARS // 2
    return (text[:half] + f"\n[... {len(text) - MAX_OUTPUT_CHARS} characters cut ...]\n"
            + text[-half:])
