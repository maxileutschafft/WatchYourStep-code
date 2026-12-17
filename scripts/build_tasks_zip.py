#!/usr/bin/env python3
"""Build dist/tasks.zip (the release asset) and tasks/index.json from tasks/.

    python scripts/build_tasks_zip.py [--out dist/tasks.zip]

The zip holds tasks/index.json and, per task, tasks/<XX>_<slug>/ with task.md,
figure1_schematic.png and case.json - exactly what an agent gets. Files are
written in a fixed order with a fixed timestamp, so the same tasks give the
same zip.
"""
from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
FIXED_TIME = (2026, 1, 1, 0, 0, 0)


def index() -> list[dict]:
    out = []
    for d in sorted(p for p in TASKS.iterdir() if (p / "task.md").is_file()):
        c = json.loads((d / "case.json").read_text())
        out.append({"id": c["id"], "slug": c["slug"], "title": c["title"], "group": c["group"],
                    "difficulty": c["difficulty"], "folder": d.name})
    return sorted(out, key=lambda r: r["id"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "dist" / "tasks.zip"))
    a = ap.parse_args()
    rows = index()
    (TASKS / "index.json").write_text(json.dumps(rows, indent=1) + "\n")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    files = [TASKS / "index.json"] + [f for r in rows for f in sorted((TASKS / r["folder"]).iterdir()) if f.is_file()]
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            info = zipfile.ZipInfo(f.relative_to(ROOT).as_posix(), FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, f.read_bytes())
    print(f"{out}: {len(rows)} tasks, {len(files)} files, {out.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
