"""The builder's workspace: the only files a construction agent can see.

Every harness session gets one folder, `<session>/workspace/`. The agent has
no file tools of its own (claude -p runs with --tools limited to the web
tools): it reads through the harness server's `read_file`, writes with
`write_file` and runs commands with `run` (sandbox.py). The harness opens
workspace files only here, one path part at a time without following
symlinks, so neither `..` nor a symlink the agent's processes plant (even
while a file is being opened) leads out of the workspace.

    workspace/
      inputs/     what the harness gave it: the task and the figures it
                  names (stage_case), the parts catalogue (stage_catalog)
                  and the Python helpers (stage_lib) - read-only
      handin/     assembly.step, the hand-in (written with fab.export)
      ...         whatever the agent writes itself (build scripts,
                  calculations)

The repo is the harness: nothing outside the workspace is readable through
these tools, and `run` cannot read it either (sandbox.py).
"""
from __future__ import annotations

import os
import shutil
import stat
from pathlib import Path

INPUTS = "inputs"
IMAGE_TYPES = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".gif": "gif", ".webp": "webp"}
MAX_TEXT_CHARS = 40000


class WorkspaceError(ValueError):
    """A path the agent may not use. The message is written for the agent."""


def create(root: Path) -> Path:
    root = Path(root).resolve()
    (root / INPUTS).mkdir(parents=True, exist_ok=True)
    return root


def _parts(root: Path, path: str) -> list[str]:
    """`path` (relative to the workspace, or absolute inside it) as its parts
    below the workspace, checked by name only: no `..`, nothing outside."""
    p = Path(path or ".")
    if p.is_absolute():
        try:
            p = p.relative_to(root)
        except ValueError:
            p = None
    if p is None or ".." in p.parts:
        raise WorkspaceError(f"{path!r} is outside your workspace - you can only use files in it "
                             "(paths relative to the workspace, e.g. inputs/case/task.md)")
    return [x for x in p.parts if x not in (".", "")]


def _open(root: Path, path: str, flags: int = os.O_RDONLY, *, make_dirs: bool = False) -> tuple[int, bool]:
    """(fd, inside inputs/) of `path` in the workspace, opened one part at a time
    from the workspace folder without following any symlink (O_NOFOLLOW), so the
    agent's processes cannot redirect it while it is opened. The caller closes fd."""
    root = Path(root).resolve()
    parts = _parts(root, path)
    inputs = os.stat(root / INPUTS) if (root / INPUTS).is_dir() else None
    same = lambda st: inputs is not None and (st.st_dev, st.st_ino) == (inputs.st_dev, inputs.st_ino)
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    in_inputs = False
    try:
        for i, name in enumerate(parts):
            last = i == len(parts) - 1 and not make_dirs      # make_dirs: every part is a folder
            try:
                if last:
                    nxt = os.open(name, flags | os.O_NOFOLLOW, 0o644, dir_fd=fd)
                else:
                    try:
                        nxt = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                    except FileNotFoundError:
                        if not make_dirs:
                            raise
                        os.mkdir(name, 0o755, dir_fd=fd)
                        nxt = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            except FileNotFoundError:
                raise WorkspaceError(f"{path!r} does not exist in your workspace") from None
            except IsADirectoryError:
                raise WorkspaceError(f"{path!r} is a folder") from None
            except OSError as exc:          # ELOOP / ENOTDIR: a symlink or a file on the way
                raise WorkspaceError(f"{path!r} cannot be used: it goes through a symbolic link or "
                                     f"a file ({exc.strerror}) - use plain files and folders") from None
            os.close(fd)
            fd = nxt
            try:
                in_inputs = in_inputs or same(os.fstat(fd))
            except OSError:                 # removed while being opened
                raise WorkspaceError(f"{path!r} changed while it was being opened") from None
        return fd, in_inputs
    except BaseException:
        os.close(fd)
        raise


def read_bytes(root: Path, path: str) -> bytes:
    """The bytes of a regular file in the workspace (no symlinks anywhere on its path)."""
    try:
        return _read_bytes(root, path)
    except OSError:
        raise WorkspaceError(f"{path!r} changed while it was being read") from None


def _read_bytes(root: Path, path: str) -> bytes:
    fd, _ = _open(root, path)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise WorkspaceError(f"{path!r} is not a file")
        with os.fdopen(fd, "rb", closefd=False) as f:
            return f.read()
    finally:
        os.close(fd)


def read(root: Path, path: str) -> dict:
    """{"kind": "image", "data", "format"} | {"kind": "text", "text"}. A
    directory is listed; a long text is cut with a note saying so."""
    try:
        return _read(root, path)
    except OSError:
        raise WorkspaceError(f"{path!r} changed while it was being read") from None


def _read(root: Path, path: str) -> dict:
    fd, _ = _open(root, path)
    try:
        mode = os.fstat(fd).st_mode
        if stat.S_ISDIR(mode):
            rel = "/".join(_parts(Path(root).resolve(), path))
            return {"kind": "text", "text": listing(fd, rel)}
        if not stat.S_ISREG(mode):
            raise WorkspaceError(f"{path!r} is not a file")
        with os.fdopen(fd, "rb", closefd=False) as f:
            raw = f.read()
    finally:
        os.close(fd)
    suffix = Path(path).suffix.lower()
    if suffix in IMAGE_TYPES:
        return {"kind": "image", "data": raw, "format": IMAGE_TYPES[suffix]}
    if b"\x00" in raw[:4096]:
        raise WorkspaceError(f"{path!r} is a binary file ({len(raw)} bytes) - read_file shows text "
                             "and images only")
    text = raw.decode("utf-8", errors="replace")
    if len(text) > MAX_TEXT_CHARS:
        text = (text[:MAX_TEXT_CHARS] + f"\n\n[cut: showing {MAX_TEXT_CHARS} of {len(text)} "
                "characters]")
    return {"kind": "text", "text": text}


def listing(dir_fd: int, rel: str) -> str:
    """The files below an open folder (os.fwalk on its fd: symlinks are not followed)."""
    rows = []
    for top, dirs, files, tfd in os.fwalk(".", dir_fd=dir_fd, follow_symlinks=False):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for name in sorted(files):
            try:
                st = os.stat(name, dir_fd=tfd, follow_symlinks=False)
            except OSError:                 # gone while listing
                continue
            if name.startswith(".") or not stat.S_ISREG(st.st_mode):
                continue
            sub = os.path.normpath(os.path.join(rel or ".", top, name))
            rows.append(f"{sub}  ({st.st_size} bytes)")
    rows.sort()
    return f"{rel or 'workspace'}/ - {len(rows)} file(s)\n" + "\n".join(rows)


def write(root: Path, path: str, content: str) -> Path:
    """Write a text file in the workspace (folders made as needed). Returns its
    workspace path. Never through a symlink, never into inputs/."""
    try:
        return _write(root, path, content)
    except OSError:
        raise WorkspaceError(f"{path!r} changed while it was being written") from None


def _write(root: Path, path: str, content: str) -> Path:
    root = Path(root).resolve()
    parts = _parts(root, path)
    if not parts:
        raise WorkspaceError(f"{path!r} is a folder")
    if parts[0].lower() == INPUTS:
        raise WorkspaceError(_READ_ONLY)
    parent = "/".join(parts[:-1])
    dfd, in_inputs = _open(root, parent or ".", os.O_RDONLY | os.O_DIRECTORY, make_dirs=True) if parent \
        else (os.open(root, os.O_RDONLY | os.O_DIRECTORY), False)
    try:
        if in_inputs:
            raise WorkspaceError(_READ_ONLY)
        try:
            fd = os.open(parts[-1], os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o644, dir_fd=dfd)
        except IsADirectoryError:
            raise WorkspaceError(f"{path!r} is a folder") from None
        except OSError as exc:
            raise WorkspaceError(f"{path!r} cannot be written ({exc.strerror}) - use a plain file") from None
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
    finally:
        os.close(dfd)
    return root.joinpath(*parts)


_READ_ONLY = "inputs/ holds what you were given and is read-only - write elsewhere in your workspace"


def add_input(root: Path, src: Path, under: str = "") -> str:
    """Copy one file into inputs/[under/]. Returns its workspace-relative path."""
    root = Path(root).resolve()
    dest_dir = root / INPUTS / under if under else root / INPUTS
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    shutil.copy2(src, dest)
    return str(dest.relative_to(root))


def case_files(case_dir: Path) -> list[Path]:
    """task.md and every file of the case folder it names (the figures).
    Nothing else: the folder also holds the source PDF and, later, the
    validator's spec, which the agent must not see."""
    task = Path(case_dir) / "task.md"
    text = task.read_text(encoding="utf-8")
    return [task] + [p for p in sorted(Path(case_dir).iterdir())
                     if p.is_file() and p != task and p.name in text]


def stage_case(root: Path, case_dir: Path) -> list[str]:
    """The case's files into inputs/case/."""
    return [add_input(root, p, under="case") for p in case_files(case_dir)]


def stage_catalog(root: Path) -> list[str]:
    """The parts catalogue into inputs/catalog/: its README (tables, how to
    insert a part), the schema with every column explained, and the SQLite
    database, built from catalog/data first if it is older than its CSV files.
    The validator's rules are not part of it."""
    from catalog.build_db import ensure
    here = Path(__file__).resolve().parent.parent / "catalog"
    return [add_input(root, here / "README.md", under="catalog"), add_input(root, here / "schema.sql", under="catalog"),
            add_input(root, ensure(), under="catalog")]


LIB = "lib"
CATALOG_CODE = ("__init__.py", "build_db.py", "db.py", "designation.py", "geometry.py", "parts_geometry.py")


def stage_lib(root: Path) -> list[str]:
    """The agent's Python helpers into inputs/lib/ (on the sandbox's
    PYTHONPATH): fab (agent_lib/fab: catalog_query, insert_part, export) and
    the catalogue's geometry code it builds parts with. Only code that builds
    parts - the validator's rules are not part of it."""
    here = Path(__file__).resolve().parent.parent
    out = [add_input(root, here / "agent_lib" / "fab" / "__init__.py", under=f"{LIB}/fab")]
    out += [add_input(root, here / "catalog" / n, under=f"{LIB}/catalog") for n in CATALOG_CODE]
    return out
