"""Builds catalog/parts.db from the CSV files in catalog/data and checks them.

    .venv/bin/python -m catalog.build_db            # build, print a summary
    .venv/bin/python -m catalog.build_db --check    # only check the CSVs
    .venv/bin/python -m catalog.build_db --check --only tapered_roller   # one file (any table)

Data layout: catalog/data/<table>/*.csv per table (bearings/ for `bearing`),
catalog/data/sources/*.csv, catalog/data/bearing_types.csv.

Checks: every column known, numbers are numbers, required fields present,
types and source ids exist, no duplicate keys, plausible dimensions (d < D,
widths > 0, tapered T >= B and T >= C, inner < outer for rings and washers).
A row that fails is reported with its file and line; the build stops on errors.
"""
from __future__ import annotations

import argparse
import os
import csv
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
# FAB_PARTS_DB: the read-only copy in an agent's workspace (agent_lib/fab)
DB = Path(os.environ["FAB_PARTS_DB"]) if os.environ.get("FAB_PARTS_DB") else HERE / "parts.db"

FAMILIES = [("rolling_bearing", "rolling bearings", "bearing, bearing_type, bearing_v"),
            ("screw", "hexagon head screws ISO 4017 / 4014, socket head cap screws ISO 4762", "screw_size, screw_v, thread_v"),
            ("nut", "hexagon nuts ISO 4032 / 4035", "nut"),
            ("washer", "plain washers ISO 7089 / 7090 / 7092 / 7093-1", "washer"),
            ("pin", "parallel pins ISO 8734 / ISO 2338", "pin_size, pin_v"),
            ("plug", "screw plugs DIN 910 / DIN 908", "plug"),
            ("grease_nipple", "grease nipples DIN 71412 (cone type, form A straight)", "grease_nipple"),
            ("sealing_ring", "sealing rings DIN 7603", "sealing_ring"),
            ("retaining_ring", "retaining rings DIN 471 / 472 with grooves", "retaining_ring"),
            ("shim", "shim and support rings DIN 988", "shim"),
            ("key", "parallel keys DIN 6885-1 with keyways", "key_size, key_v"),
            ("shaft_nut", "lock nuts KM (DIN 981)", "shaft_nut"),
            ("lock_washer", "lock washers MB (DIN 5406)", "lock_washer"),
            ("shaft_seal", "radial shaft seals DIN 3760", "shaft_seal"),
            ("o_ring", "O-rings ISO 3601-1 with gland dimensions", "o_ring, o_ring_groove"),
            ("tr_thread", "metric trapezoidal threads ISO 2902 / 2904 for power screws (thread data, not insertable)",
             "tr_thread, tr_thread_v")]
# table -> folder under catalog/data
TABLES = {"length_series": "length_series", "thread": "thread", "clearance_hole": "clearance_hole",
          "screw_size": "screw_size", "nut": "nut", "washer": "washer", "pin_size": "pin_size", "plug": "plug", "grease_nipple": "grease_nipple",
          "sealing_ring": "sealing_ring", "retaining_ring": "retaining_ring", "shim": "shim", "key_size": "key_size",
          "shaft_nut": "shaft_nut", "lock_washer": "lock_washer", "shaft_seal": "shaft_seal", "o_ring": "o_ring",
          "o_ring_groove": "o_ring_groove", "tr_thread": "tr_thread", "bearing": "bearings"}
# (smaller, larger) column pairs that must be ordered, per table
ORDERED = {"shim": [("d1_inner", "d2_outer")],
           "washer": [("d1_inner", "d2_outer")], "sealing_ring": [("d1_inner", "d2_outer")],
           "shaft_seal": [("d1_shaft", "d2_bore")], "shaft_nut": [("d_nominal", "d2_outside")],
           "lock_washer": [("d_bore", "d2_tabs")], "key_size": [("d_over", "d_upto"), ("t1_shaft", "h_height")],
           "screw_size": [("l_min", "l_max")], "pin_size": [("l_min", "l_max")],
           "clearance_hole": [("d_nominal", "fine"), ("fine", "medium"), ("medium", "coarse")],
           "plug": [("d_nominal", "d_collar")], "thread": [("P_pitch", "d_nominal")],
           "tr_thread": [("P_pitch", "d_nominal")]}
_TYPES: dict = {}
ZERO_OK: set = set()                # REAL columns where 0 is a value


def _columns(con, table):
    rows = list(con.execute(f"PRAGMA table_info({table})"))
    _TYPES[table] = {r[1]: r[2].upper() for r in rows}
    return [r[1] for r in rows]


def _value(col, raw, where, errors, table="bearing"):
    raw = (raw or "").strip()
    if raw == "":
        return None
    kind = _TYPES.get(table, {}).get(col, "TEXT")
    if kind == "REAL":
        try:
            return float(raw)
        except ValueError:
            errors.append(f"{where}: {col} = {raw!r} is not a number")
            return None
    if kind == "INTEGER":
        try:
            return int(float(raw))
        except ValueError:
            errors.append(f"{where}: {col} = {raw!r} is not an integer")
            return None
    return raw


def _load(con, table, path, errors):
    cols = _columns(con, table)
    n = 0
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        unknown = [c for c in reader.fieldnames or [] if c not in cols]
        if unknown:
            errors.append(f"{path.relative_to(HERE)}: unknown columns {unknown}")
            return 0
        for i, row in enumerate(reader, start=2):
            where = f"{path.relative_to(HERE)}:{i}"
            vals = {c: _value(c, row.get(c), where, errors, table) for c in reader.fieldnames}
            try:
                con.execute(f"INSERT INTO {table} ({','.join(vals)}) VALUES ({','.join('?' * len(vals))})",
                            list(vals.values()))
                n += 1
            except sqlite3.Error as e:
                errors.append(f"{where}: {e}")
    return n


def _plausible(con, errors, warnings):
    sources = {r[0] for r in con.execute("SELECT id FROM source")}
    for row in con.execute("SELECT maker, designation, type, d_bore, D_outside, B_width, T_width, C_width, sources, status, checked_against "
                           "FROM bearing"):
        mk, des, typ, d, D, B, T, C, src, status, chk = row
        tag = f"bearing {mk} {des}"
        if not (d and D and d < D):
            errors.append(f"{tag}: needs 0 < d_bore < D_outside")
        if typ == "tapered_roller":
            if not (B and C and T and T >= B - 1e-6 and T >= C - 1e-6):
                errors.append(f"{tag}: tapered roller needs B_width, C_width, T_width with T >= B, C")
        elif typ.endswith("thrust") or typ.startswith("thrust"):
            if not T:
                errors.append(f"{tag}: thrust bearing needs T_width (height)")
        elif not B:
            errors.append(f"{tag}: needs B_width")
        for s in [x.strip() for x in (src or "").split(";") if x.strip()]:
            if s not in sources:
                errors.append(f"{tag}: unknown source id {s}")
        if status == "verified" and not chk:
            errors.append(f"{tag}: status verified needs checked_against")
        if chk and chk not in sources:
            errors.append(f"{tag}: unknown checked_against id {chk}")
    for (typ, pat) in con.execute("SELECT type, designation_pattern FROM bearing_type"):
        try:
            re.compile(pat)
        except re.error as e:
            errors.append(f"bearing_type {typ}: bad pattern ({e})")
    for (des, base) in con.execute("SELECT designation, base FROM bearing"):
        if base.replace(" ", "") not in des.replace(" ", ""):
            warnings.append(f"bearing {des}: base {base} is not part of the designation")
    for table in TABLES:
        if table == "bearing":
            continue
        cols = _TYPES.get(table) or {r[1]: r[2].upper() for r in con.execute(f"PRAGMA table_info({table})")}
        con.row_factory = sqlite3.Row
        for i, row in enumerate(con.execute(f"SELECT rowid, * FROM {table}")):
            tag = f"{table} {row['designation'] if 'designation' in cols else dict(row)}"
            for c, kind in cols.items():
                if kind == "REAL" and row[c] is not None and row[c] <= 0 and c not in ZERO_OK:
                    errors.append(f"{tag}: {c} = {row[c]} must be > 0")
            pairs = list(ORDERED.get(table, []))
            if table == "retaining_ring":           # groove below the shaft (471), above the bore (472)
                pairs.append(("d2_groove", "d1_nominal") if row["standard"] == "DIN 471" else ("d1_nominal", "d2_groove"))
            for lo, hi in pairs:
                if row[lo] is not None and row[hi] is not None and not row[lo] < row[hi]:
                    errors.append(f"{tag}: needs {lo} < {hi} ({row[lo]} vs {row[hi]})")
            for s in [x.strip() for x in (row["sources"] or "").split(";") if x.strip()]:
                if s not in sources:
                    errors.append(f"{tag}: unknown source id {s}")
            if row["status"] == "verified" and not row["checked_against"]:
                errors.append(f"{tag}: status verified needs checked_against")
            if row["checked_against"] and row["checked_against"] not in sources:
                errors.append(f"{tag}: unknown checked_against id {row['checked_against']}")
        con.row_factory = None
    for (des,) in con.execute("SELECT designation FROM part_v GROUP BY designation HAVING count(*) > 1 "
                              "AND count(DISTINCT family) > 1"):
        errors.append(f"designation {des} is used by two part families")


def build(db: Path = DB, check_only: bool = False, only: str | None = None) -> dict:
    """Build the database (in memory with check_only; `only` = one data file
    name without .csv, e.g. "tapered_roller" or "din471", for checking it
    alone). Raises SystemExit on errors."""
    target = ":memory:" if check_only else str(db) + ".tmp"
    if not check_only and Path(target).exists():
        Path(target).unlink()
    con = sqlite3.connect(target)
    con.executescript((HERE / "schema.sql").read_text())
    con.executemany("INSERT INTO part_family VALUES (?,?,?)", FAMILIES)
    for t in TABLES:
        _columns(con, t)
    errors, warnings, counts = [], [], {}
    counts["source"] = sum(_load(con, "source", p, errors) for p in sorted((DATA / "sources").glob("*.csv")))
    counts["bearing_type"] = _load(con, "bearing_type", DATA / "bearing_types.csv", errors)
    found = False
    for table, folder in TABLES.items():
        files = sorted((DATA / folder).glob(f"{only or '*'}.csv"))
        found |= bool(files)
        n = sum(_load(con, table, p, errors) for p in files)
        if n:
            counts[table] = n
    if only and not found:
        raise SystemExit(f"no data file {only}.csv under catalog/data/<table>/")
    # the designation of parts whose rows are keyed by standard and size
    # (every table or view of insertable parts has one; insert_part takes it)
    con.executescript("""
        UPDATE nut SET designation = standard || ' - ' || thread;
        UPDATE washer SET designation = standard || ' - ' || printf('%g', size);
        UPDATE plug SET designation = standard || ' - ' || thread;
        UPDATE grease_nipple SET designation = standard || ' - ' || form || thread;
        UPDATE clearance_hole SET designation = 'M' || printf('%g', d_nominal);""")
    _plausible(con, errors, warnings)
    for w in warnings:
        print("warning:", w, file=sys.stderr)
    if errors:
        con.close()
        if not check_only:
            Path(target).unlink(missing_ok=True)
        raise SystemExit("catalog has errors:\n  " + "\n  ".join(errors[:200])
                         + (f"\n  ... {len(errors) - 200} more" if len(errors) > 200 else ""))
    counts["by_status"] = dict(con.execute("SELECT status, count(*) FROM bearing GROUP BY status").fetchall())
    con.commit()
    con.close()
    if not check_only:
        Path(target).replace(db)
    return counts


def ensure(db: Path = DB) -> Path:
    """The database, rebuilt when a CSV or the schema is newer than it. If the
    CSVs have errors (a file in the middle of being filled), the last good
    database is kept and the errors are printed."""
    if not DATA.is_dir():                       # a copy without its CSV files (an agent's workspace)
        return db
    inputs = [HERE / "schema.sql", HERE / "build_db.py", *DATA.rglob("*.csv")]
    if not db.exists() or max(p.stat().st_mtime for p in inputs) > db.stat().st_mtime:
        try:
            build(db)
        except SystemExit as e:
            if not db.exists():
                raise
            print(f"warning: {e}\nusing the last good {db.name}", file=sys.stderr)
    return db


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="check the CSVs without writing parts.db")
    ap.add_argument("--only", help="with --check: only this bearings file (name without .csv)")
    a = ap.parse_args()
    counts = build(check_only=a.check or bool(a.only), only=a.only)
    print(("checked: " if a.check else f"built {DB.relative_to(HERE.parent)}: ") + str(counts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
