"""The assembly as the STEP file has it: named solids, how a caller names
them, and their meshes for the ray tests."""
from __future__ import annotations

import difflib
import re
from pathlib import Path

import numpy as np

from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

from .geom import GENERIC, MM_NAMES, Body, file_length_units, product_names

POS = re.compile(r"^\s*(\d+[A-Za-z]?)((?:\.\d+[a-z]?)?)(?=\s|$)")
REF_POS = re.compile(r"^\s*(\d+[A-Za-z]?)(\.\d+[a-z]?)?\s*$")
DELTA = 0.25          # mm: ray origins moved into their own body (sliding contacts do not count)


class QueryError(ValueError):
    """A question the file cannot answer as asked (unknown part, bad direction)."""


def load(path: str | Path) -> list[Body]:
    """Named solids of a STEP file. A solid's name is its own; a solid with a
    generic name ('Body1') takes its component's name, and a named solid in a
    named component is '<component> (<solid>)' unless its own name starts with
    a number. Equal names get ' [2]', ' [3]', ... in file order."""
    text = Path(path).read_text(errors="replace")
    r = STEPControl_Reader()
    r.SetSystemLengthUnit(1.0)
    if r.ReadFile(str(path)) != 1:
        raise QueryError(f"{Path(path).name}: the STEP file could not be read")
    units = file_length_units(r)           # the real unit the file declares
    if units and not all(u in MM_NAMES for u in units):
        raise QueryError(f"{Path(path).name}: the file is in {', '.join(units)}; "
                         "queries need a millimetre STEP file")
    r.TransferRoots()
    shape = r.OneShape()
    tr = r.WS().TransferReader()
    model = r.WS().Model()
    products = product_names(text)
    bodies, e = [], TopExp_Explorer(shape, TopAbs_SOLID)
    while e.More():
        s = TopoDS.Solid_s(e.Current())
        ent = tr.EntityFromShapeResult(s, 1)
        if ent is None:
            from OCP.TopLoc import TopLoc_Location
            ent = tr.EntityFromShapeResult(s.Located(TopLoc_Location()), 1)
        name, product = "", None
        if ent is not None:
            try:
                name = ent.Name().ToCString()
            except Exception:
                name = ""
            try:
                product = products.get(model.IdentLabel(ent))
            except Exception:
                product = None
        name = re.sub(r":\d+$", "", name or "").strip()
        product = re.sub(r":\d+$", "", product).strip() if product else None
        if GENERIC.match(name):
            name = product or f"body {len(bodies) + 1}"
        elif product and product != name and not name[:1].isdigit():
            name = f"{product} ({name})"
        bodies.append(Body(len(bodies), name, s))
        e.Next()
    seen: dict[str, int] = {}
    for b in bodies:
        seen[b.name] = seen.get(b.name, 0) + 1
        if seen[b.name] > 1:
            b.name = f"{b.name} [{seen[b.name]}]"
    return bodies


class Model:
    """One STEP file, loaded once; meshes are made on first use."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.bodies = load(path)
        self._mesh: dict[int, tuple] = {}

    # -- naming ----------------------------------------------------------------

    def resolve(self, refs, what: str = "part") -> list[Body]:
        """Bodies for a list of references: a full name (also selecting the
        '<name> (...)' solids of a component of that name), or a position
        number - '3' is every body whose name starts with 3 or 3.<n>, '3.1'
        only those starting with 3.1."""
        if isinstance(refs, str):
            refs = [refs]
        out: list[Body] = []
        for ref in refs or []:
            ref = str(ref).strip()
            if not ref:
                continue
            low = ref.lower()
            hit = [b for b in self.bodies if b.name.lower() == low or b.name.lower().startswith(low + " (")
                   or b.name.lower().startswith(low + " [")]
            if not hit:
                m = REF_POS.match(ref)
                if m:
                    want, inst = m.group(1).upper(), (m.group(2) or "")
                    for b in self.bodies:
                        bm = POS.match(b.name)
                        if bm and bm.group(1).upper() == want and (not inst or bm.group(2) == inst):
                            hit.append(b)
            if not hit:
                word = re.compile(r"(?<![a-z0-9])" + re.escape(low) + r"(?![a-z0-9])")
                part = [b for b in self.bodies if word.search(b.name.lower())]
                if len({b.name.split(" (")[0].split(" [")[0] for b in part}) == 1:
                    hit = part
                elif part:
                    raise QueryError(f"{what} {ref!r} is ambiguous: " + "; ".join(sorted({b.name for b in part})[:12]))
            if not hit:
                close = difflib.get_close_matches(ref, [b.name for b in self.bodies], n=5, cutoff=0.3)
                raise QueryError(f"no {what} {ref!r} in the model" + (f"; similar: {'; '.join(close)}" if close else
                                                                      f"; the parts are: {self.names(40)}"))
            out += [b for b in hit if b not in out]
        return out

    def names(self, limit: int = 60) -> str:
        n = [b.name for b in self.bodies]
        return "; ".join(n[:limit]) + (f"; ... ({len(n)} in all)" if len(n) > limit else "")

    # -- meshes ----------------------------------------------------------------

    def mesh(self, b: Body) -> tuple:
        """(V, F, N, O): vertices, triangles, outward vertex normals and the ray
        origins - the vertices moved DELTA into the body."""
        if b.idx not in self._mesh:
            from .rays import tessellate
            V, F, N = tessellate(b.shape)
            self._mesh[b.idx] = (V, F, N, V - DELTA * N)
        return self._mesh[b.idx]


def direction(d) -> np.ndarray:
    """A unit vector from '+x', '-z', 'y' or [dx, dy, dz]."""
    if isinstance(d, str):
        m = re.fullmatch(r"\s*([+-]?)\s*([xyz])\s*", d.lower())
        if not m:
            raise QueryError(f"direction {d!r}: give '+x', '-z', ... or [dx, dy, dz]")
        v = np.zeros(3)
        v["xyz".index(m.group(2))] = -1.0 if m.group(1) == "-" else 1.0
        return v
    try:
        v = np.array([float(c) for c in d], float)
    except (TypeError, ValueError):
        raise QueryError(f"direction {d!r}: give '+x', '-z', ... or [dx, dy, dz]") from None
    if v.shape != (3,) or np.linalg.norm(v) < 1e-9:
        raise QueryError(f"direction {d!r}: three numbers, not all zero")
    return v / np.linalg.norm(v)


def point(p, what: str = "point") -> np.ndarray:
    try:
        v = np.array([float(c) for c in p], float)
    except (TypeError, ValueError):
        raise QueryError(f"{what} {p!r}: give [x, y, z] in mm") from None
    if v.shape != (3,):
        raise QueryError(f"{what} {p!r}: give [x, y, z] in mm")
    return v


def fmt_dir(v) -> str:
    v = np.asarray(v, float)
    for i, a in enumerate("xyz"):
        if abs(abs(v[i]) - 1) < 1e-9:
            return ("+" if v[i] > 0 else "-") + a
    return "[" + ", ".join(f"{c:.3f}" for c in v) + "]"


def fmt_pt(p) -> str:
    return "(" + ", ".join(f"{c:.1f}" for c in p) + ")"
