"""Read access to the parts database for the geometry builders and the
catalogue lookups (queries with SQL; see catalog/README.md)."""
from __future__ import annotations

import os
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

from .build_db import DB, ensure


def connect(db: Path | None = None) -> sqlite3.Connection:
    path = db or ensure()
    if os.environ.get("FAB_PARTS_DB") and db is None:
        con = in_memory(path)
    else:
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def in_memory(path: Path) -> sqlite3.Connection:
    """The database file loaded into memory. In an agent's sandbox
    (FAB_PARTS_DB, agent_lib/fab) SQLite cannot open a file by its path: it
    checks every folder above it, and the sandbox closes those."""
    con = sqlite3.connect(":memory:")
    con.deserialize(Path(path).read_bytes())
    return con


def query(sql: str, params=(), db: Path | None = None) -> list[dict]:
    with connect(db) as con:
        return [dict(r) for r in con.execute(sql, params)]


@lru_cache(maxsize=1)
def types() -> list[dict]:
    """Bearing types in pattern order."""
    return query("SELECT * FROM bearing_type ORDER BY match_order")


def type_of(designation_or_name: str) -> dict | None:
    """The bearing type whose designation pattern matches, else None."""
    n = designation_or_name.upper()
    for t in types():
        if re.search(t["designation_pattern"], n):
            return t
    return None


def _norm(s: str) -> str:
    """Upper case, hyphens as spaces, a word of letters joined to the digits after it
    ("NU 2212-E" -> "NU2212 E"), so designations compare whatever the spacing. Only a
    word of letters alone is joined: in "6310-C-2HRS 50x110x27" the suffix 2HRS stays
    apart from the size after it (validate/data/part_functions.toml, user 2026-11-08)."""
    s = re.sub(r"[\s\-]+", " ", s.upper())
    return re.sub(r"\b([A-Z]+) (?=\d)", r"\1", s)


@lru_cache(maxsize=1)
def _index() -> list[dict]:
    return query("SELECT * FROM bearing_v")


def bearing(name: str) -> dict | None:
    """The catalogue row a body name or designation refers to: the longest
    designation contained in it, else the longest base designation (then the
    Schaeffler row first, then the open bearing: a bare "6210" is the open
    6210-C, not one of its sealed variants). None if the database has no such
    bearing."""
    return _bearing(_norm(name))


@lru_cache(maxsize=4096)
def _bearing(n: str) -> dict | None:
    for key in ("designation", "base"):
        hits = [(size, r["maker"] == "Schaeffler", not r.get("seal"), r)
                for pat, size, r in _patterns(key) if pat.search(n)]
        if hits:
            return max(hits, key=lambda h: h[:3])[3]
    return None


@lru_cache(maxsize=2)
def _patterns(key: str) -> list[tuple]:
    """Per catalogue row: its normalised designation (or base) as a pattern
    that does not match inside a longer number, its length, the row."""
    out = []
    for r in _index():
        k = _norm(r[key])
        out.append((re.compile(r"(?<![0-9])" + re.escape(k) + r"(?![0-9])"), len(k), r))
    return out


def clear_cache():
    types.cache_clear()
    _index.cache_clear()
    _patterns.cache_clear()
    _bearing.cache_clear()
