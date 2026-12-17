"""From a designation (or a body name that contains one) to the part family and
its parts-database row (used by insert_part, catalog.geometry).

    resolve("21 Retaining ring DIN 471 - 80x2.5")
    -> {"family": "retaining_ring", "designation": "DIN 471 - 80x2.5", "row": {...}, "size": {}}

Accepted spellings: spaces or hyphens around the standard, "x" or "×", decimal
comma or point, "DIN EN ISO" / "EN ISO" / "ISO". Rolling bearings are found by
catalog.db.bearing. None when the name designates no catalogue part (or a
size the catalogue does not hold).
"""
from __future__ import annotations

import re
from functools import lru_cache

from .db import bearing, query

NUM = r"(\d+(?:[.,]\d+)?)"
X = r"\s*[x×X]\s*"
ISO = r"(?:DIN\s*EN\s*ISO|EN\s*ISO|ISO)\s*-?\s*"

PATTERNS = [
    ("screw", re.compile(ISO + r"(4017|4014|4762)\b[^M]*?M\s*" + NUM + X + NUM + r"(?!\s*[x×X]\s*\d)", re.I)),
    ("nut", re.compile(ISO + r"(4032|4035)\b[^M]*?M\s*" + NUM + r"(?:" + X + NUM + r")?", re.I)),
    ("washer", re.compile(ISO + r"(7089|7090|7092|7093)(?:-1)?\b\D*?" + NUM, re.I)),
    ("pin", re.compile(ISO + r"(8734|2338)\b\D*?" + NUM + r"\s*(?:[mh]\d+)?" + X + NUM, re.I)),
    ("plug", re.compile(r"DIN\s*-?\s*(910|908)\b[^M]*?M\s*" + NUM + X + NUM, re.I)),
    ("grease_nipple", re.compile(r"DIN\s*-?\s*71412\b[^M]*?([ABC])?\s*-?\s*M\s*" + NUM + r"(?:" + X + NUM + r")?", re.I)),
    # (form B / C names resolve to no row: only form A is in the catalogue)
    ("sealing_ring", re.compile(r"DIN\s*-?\s*7603\b\D*?(?:\bA\s*)?" + NUM + X + NUM + r"(?:" + X + NUM + r")?", re.I)),
    ("retaining_ring", re.compile(r"DIN\s*-?\s*(471|472)\b\D*?" + NUM + r"(?:" + X + NUM + r")?", re.I)),
    ("shim", re.compile(r"DIN\s*-?\s*988\b\D*?(PS|S)?\s*" + NUM + X + NUM + r"(?:" + X + NUM + r")?", re.I)),
    ("key", re.compile(r"DIN\s*-?\s*6885(?:-1)?\b\s*(?:-\s*)?(?:form\s*)?([AB])?\b\D*?" + NUM + X + NUM + X + NUM, re.I)),
    ("shaft_seal", re.compile(r"DIN\s*-?\s*3760\b\s*-?\s*(?:form\s*)?(AS|A)?\s*" + NUM + X + NUM + X + NUM, re.I)),
    ("o_ring", re.compile(r"(?:ISO\s*-?\s*3601(?:-1)?|DIN\s*-?\s*3771)\b\D*?" + NUM + X + NUM, re.I)),
    ("shaft_nut", re.compile(r"\bKM\s*(\d+)\b", re.I)),
    ("lock_washer", re.compile(r"\bMB\s*(\d+)(\s*A\b)?", re.I)),
]


def _f(s: str | None) -> float | None:
    return float(s.replace(",", ".")) if s else None


def _g(v: float) -> str:
    return f"{v:g}"


def _one(sql, params) -> dict | None:
    try:
        rows = query(sql, params)
    except Exception:                                   # a table not built yet
        return None
    return rows[0] if rows else None


def _close(col: str) -> str:
    return f"abs({col} - ?) < 1e-6"


def _lookup(fam: str, m: re.Match) -> dict | None:
    g = m.groups()
    if fam == "screw":
        std, d, l = f"ISO {g[0]}", _f(g[1]), _f(g[2])
        row = _one(f"SELECT * FROM screw_v WHERE standard = ? AND thread = ? AND {_close('l_length')}",
                   (std, f"M{_g(d)}", l))
        return row and {"designation": row["designation"], "row": row, "size": {"l": l}}
    if fam == "nut":
        std, d, p = f"ISO {g[0]}", _f(g[1]), _f(g[2])
        thread = f"M{_g(d)}" + (f"x{_g(p)}" if p else "")
        row = _one("SELECT * FROM nut WHERE standard = ? AND thread = ?", (std, thread))
        return row and {"designation": f"{std} - {thread}", "row": row}
    if fam == "washer":
        std = "ISO 7093-1" if g[0] == "7093" else f"ISO {g[0]}"
        row = _one(f"SELECT * FROM washer WHERE standard = ? AND {_close('size')}", (std, _f(g[1])))
        return row and {"designation": f"{std} - {_g(row['size'])}", "row": row}
    if fam == "pin":
        std, d, l = f"ISO {g[0]}", _f(g[1]), _f(g[2])
        row = _one(f"SELECT v.*, p.l_min, p.l_max FROM pin_v v JOIN pin_size p USING (standard, d_nominal) "
                   f"WHERE v.standard = ? AND {_close('v.d_nominal')} AND {_close('v.l_length')}", (std, d, l))
        return row and {"designation": row["designation"], "row": row, "size": {"l": l}}
    if fam == "grease_nipple":
        form, d, P = (g[0] or "A").upper(), _f(g[1]), _f(g[2])
        # no pitch written (AM6, AM10): the coarsest the table lists for d
        sql = f"SELECT * FROM grease_nipple WHERE form = ? AND {_close('d_nominal')}"
        row = (_one(sql + f" AND {_close('P_pitch')}", (form, d, P)) if P else
               _one(sql + " ORDER BY P_pitch DESC", (form, d)))
        thread = f"M{_g(d)}" + (f"x{_g(P)}" if P else "")
        return {"designation": row["designation"] if row else f"DIN 71412 - {form}{thread}", "row": row}
    if fam == "plug":
        std, thread = f"DIN {g[0]}", f"M{_g(_f(g[1]))}x{_g(_f(g[2]))}"
        row = _one("SELECT * FROM plug WHERE standard = ? AND thread = ?", (std, thread))
        return row and {"designation": f"{std} - {thread}", "row": row}
    if fam == "sealing_ring":
        d1, d2, s = _f(g[0]), _f(g[1]), _f(g[2])
        sql = f"SELECT * FROM sealing_ring WHERE {_close('d1_inner')} AND {_close('d2_outer')}"
        row = _one(sql + (f" AND {_close('s_thickness')}" if s else "") + " ORDER BY s_thickness",
                   (d1, d2) + ((s,) if s else ()))
        return row and {"designation": row["designation"], "row": row}
    if fam == "retaining_ring":
        std, d1, s = f"DIN {g[0]}", _f(g[1]), _f(g[2])
        row = _one(f"SELECT * FROM retaining_ring WHERE standard = ? AND {_close('d1_nominal')}"
                   + (f" AND {_close('s_thickness')}" if s else ""), (std, d1) + ((s,) if s else ()))
        return row and {"designation": row["designation"], "row": row}
    if fam == "shim":
        kind, d1, d2, s = (g[0] or "").upper() or None, _f(g[1]), _f(g[2]), _f(g[3])
        sql = f"SELECT * FROM shim WHERE {_close('d1_inner')} AND {_close('d2_outer')}"
        params = [d1, d2]
        if kind:
            sql += " AND kind = ?"
            params.append(kind)
        if s:
            sql += f" AND {_close('s_thickness')}"
            params.append(s)
        row = _one(sql + " ORDER BY kind DESC, s_thickness", tuple(params))
        return row and {"designation": row["designation"], "row": row}
    if fam == "key":
        form, b, h, l = (g[0] or "A").upper(), _f(g[1]), _f(g[2]), _f(g[3])
        row = _one(f"SELECT v.*, k.* FROM key_v v JOIN key_size k USING (b_width, h_height) WHERE v.form = ? AND "
                   f"{_close('v.b_width')} AND {_close('v.h_height')} AND {_close('v.l_length')}", (form, b, h, l))
        return row and {"designation": row["designation"], "row": row, "size": {"form": form, "l": l}}
    if fam == "shaft_seal":
        form, d1, d2, b = (g[0] or "A").upper(), _f(g[1]), _f(g[2]), _f(g[3])
        row = _one(f"SELECT * FROM shaft_seal WHERE form = ? AND {_close('d1_shaft')} AND {_close('d2_bore')} AND "
                   f"{_close('b_width')}", (form, d1, d2, b))
        return row and {"designation": row["designation"], "row": row}
    if fam == "o_ring":
        row = _one(f"SELECT * FROM o_ring WHERE {_close('d1_inner')} AND {_close('d2_section')}", (_f(g[0]), _f(g[1])))
        return row and {"designation": row["designation"], "row": row}
    if fam == "shaft_nut":
        row = _one("SELECT * FROM shaft_nut WHERE designation = ?", (f"KM {int(g[0])}",))
        return row and {"designation": row["designation"], "row": row}
    if fam == "lock_washer":
        des = f"MB {int(g[0])}" + (" A" if g[1] else "")
        row = _one("SELECT * FROM lock_washer WHERE designation = ?", (des,))
        return row and {"designation": row["designation"], "row": row}
    return None


@lru_cache(maxsize=4096)
def _resolve(name: str):
    for fam, pat in PATTERNS:
        m = pat.search(name)
        if m:
            hit = _lookup(fam, m)
            if hit:
                return {"family": fam, "size": {}, **hit}
            return {"family": fam, "designation": None, "row": None, "size": {}}
    b = bearing(name)
    if b:
        return {"family": "rolling_bearing", "designation": b["designation"], "row": b, "size": {}}
    return None


def resolve(name: str) -> dict | None:
    """The catalogue part a designation or body name refers to. A name with a
    recognised standard whose size the catalogue does not hold gives the family
    with row None (the caller reports "not in the catalogue")."""
    r = _resolve(name or "")
    return None if r is None else {**r, "size": dict(r["size"])}


def family_of(name: str) -> str | None:
    r = resolve(name)
    return r["family"] if r else None


def clear_cache():
    _resolve.cache_clear()
