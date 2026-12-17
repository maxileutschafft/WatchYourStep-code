"""fab - the agent's helpers for building an assembly with build123d.

    from fab import catalog_query, insert_part, export

- catalog_query(sql)             rows of the parts catalogue (SQLite, read-only), as dicts
- insert_part(designation, name, at, axis, ...)
                                 a catalogue part as a build123d Compound, placed and named
- export(parts, path)            writes the assembly as a STEP file in millimetres, one named
                                 solid per body, and prints what it wrote
- load(path)                     reads such a STEP file back: a Compound of solids labelled
                                 with their body names (build123d's import_step does not
                                 read the names export writes)

The hand-in is the STEP file at HANDIN (handin/assembly.step in the workspace)
as it stands when the agent stops.

Staged read-only into a run's workspace as inputs/lib/fab/ (bench/workspace.py
stage_lib), with the catalogue's geometry code as inputs/lib/catalog/ and the
database at inputs/catalog/parts.db; the sandbox puts inputs/lib on PYTHONPATH.
"""
from __future__ import annotations

import math
import os
from pathlib import Path

_INPUTS = Path(__file__).resolve().parents[2]            # <workspace>/inputs
os.environ.setdefault("FAB_PARTS_DB", str(_INPUTS / "catalog" / "parts.db"))

HANDIN = "handin/assembly.step"
MAX_ROWS = 500

__all__ = ["catalog_query", "insert_part", "export", "load", "HANDIN"]


# ---------------------------------------------------------------------------
# the catalogue
# ---------------------------------------------------------------------------

def catalog_query(sql: str, params=()) -> list[dict]:
    """Rows of a read-only SQL query on the parts database, as dicts (at most
    500; add LIMIT/WHERE for more specific answers)."""
    from catalog.db import connect
    con = connect()
    try:
        rows = [dict(r) for r in con.execute(sql, params).fetchmany(MAX_ROWS + 1)]
    finally:
        con.close()
    if len(rows) > MAX_ROWS:
        print(f"catalog_query: first {MAX_ROWS} rows only - narrow the query")
        rows = rows[:MAX_ROWS]
    return rows


def _frame(at, axis, spin, up):
    """build123d Location: local +Z along `axis`, origin at `at` (mm), turned
    `spin` degrees about Z - or, with `up`, local +Y along `up` (made square
    to the axis)."""
    from build123d import Location, Plane, Vector
    z = Vector(*axis)
    if z.length < 1e-9:
        raise ValueError("axis must not be zero")
    z = z.normalized()
    if up is not None:
        u = Vector(*up)
        y = u - z * u.dot(z)
        if y.length < 1e-9:
            raise ValueError("up must not be parallel to axis")
        y = y.normalized()
        x = y.cross(z)
    else:
        ref = Vector(1, 0, 0) if abs(z.X) < 0.9 else Vector(0, 1, 0)
        x0 = ref.cross(z).normalized()
        y0 = z.cross(x0).normalized()
        c, s = math.cos(math.radians(spin)), math.sin(math.radians(spin))
        x = x0 * c + y0 * s
    return Location(Plane(origin=Vector(*at), x_dir=x, z_dir=z))


def insert_part(designation: str, name: str, at=(0, 0, 0), axis=(0, 0, 1), spin: float = 0.0, up=None,
                rolling_elements: bool = True, threads: bool = True):
    """The catalogue part `designation` (any family: bearings, screws, nuts,
    retaining rings, keys, seals ...) built from its row, placed with its local
    +Z along `axis` and its origin at `at` (mm; frames per family in
    inputs/catalog/README.md), named `name`.

    Returns a build123d Compound labelled `name` whose solids are labelled
    "<name>" (the part), "<name> (thread)" (its modelled thread turns) and, for
    a rolling bearing, "<name> (inner ring)", "<name> (outer ring)",
    "<name> (rolling elements)", "<name> (seals)" - the names export() writes."""
    from build123d import Compound, Solid
    from catalog.designation import resolve
    res = resolve(designation)
    if res is None:
        raise ValueError(f"{designation!r} is not a catalogue designation - search the catalogue with "
                         "catalog_query (view part_v)")
    if res["row"] is None:
        raise ValueError(f"{designation!r}: this {res['family'].replace('_', ' ')} size is not in the catalogue - "
                         "search it with catalog_query (view part_v)")
    if res["family"] == "rolling_bearing":
        from catalog.geometry import build
        bodies = build(res["row"], rolling_elements)
    else:
        from catalog.parts_geometry import build_part
        bodies = build_part(res, threads)
    loc = _frame(at, axis, spin, up)
    kids = []
    for what, shape in bodies:
        s = Solid(shape).moved(loc)
        s.label = name if what == "part" else f"{name} ({what})"
        kids.append(s)
    return Compound(children=kids, label=name)


# ---------------------------------------------------------------------------
# the hand-in
# ---------------------------------------------------------------------------

def _named_solids(obj, name: str | None, out: list, unnamed: list) -> None:
    """(name, solid) for every solid below `obj`: a solid takes the label of
    the nearest labelled object above it (itself included)."""
    from build123d import Shape
    if isinstance(obj, dict):
        for k, v in obj.items():
            _named_solids(v, str(k), out, unnamed)
        return
    if isinstance(obj, (list, tuple)) and not isinstance(obj, Shape):
        if len(obj) == 2 and isinstance(obj[0], str) and not isinstance(obj[1], str):
            _named_solids(obj[1], obj[0], out, unnamed)
            return
        for v in obj:
            _named_solids(v, name, out, unnamed)
        return
    if not isinstance(obj, Shape):
        raise TypeError(f"export: {type(obj).__name__} is not a build123d shape")
    label = (getattr(obj, "label", "") or "").strip() or name
    kids = list(getattr(obj, "children", ()) or ())
    if kids:
        for k in kids:
            _named_solids(k, label, out, unnamed)
        return
    for s in obj.solids():
        if label:
            out.append((label, s))
        else:
            unnamed.append(s)


def _baked(solid):
    """The solid with its placement applied to the geometry (the STEP writer
    names an entity only for an un-located shape)."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    w = solid.wrapped
    loc = w.Location()
    if loc.IsIdentity():
        return w
    shape = BRepBuilderAPI_Transform(w.Located(TopLoc_Location()), loc.Transformation(), True).Shape()
    return TopoDS.Solid_s(shape) if shape.ShapeType().name == "TopAbs_SOLID" else shape


def export(parts, path: str = HANDIN, *, quiet: bool = False) -> Path:
    """Write the assembly as one STEP file (millimetres): every solid is one
    body, named after the nearest labelled object above it.

    `parts`: a build123d shape (an assembly Compound whose children carry
    labels), a list of labelled shapes, a dict {name: shape} or a list of
    (name, shape) pairs. A solid without a name is an error. Prints the bodies
    written with their volume and bounding box (mm), unless quiet."""
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.BRep import BRep_Builder
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.Interface import Interface_Static
    from OCP.STEPConstruct import STEPConstruct
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
    from OCP.TCollection import TCollection_HAsciiString
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS_Compound

    _quiet_occ()
    named, unnamed = [], []
    _named_solids(parts, None, named, unnamed)
    if unnamed:
        raise ValueError(f"export: {len(unnamed)} solid(s) have no name - give every part a label "
                         "(part.label = '...') or pass {name: shape}")
    if not named:
        raise ValueError("export: no solids to write")
    bodies = [(n, _baked(s)) for n, s in named]
    comp, bb = TopoDS_Compound(), BRep_Builder()
    bb.MakeCompound(comp)
    for _, s in bodies:
        bb.Add(comp, s)
    w = STEPControl_Writer()
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    Interface_Static.SetIVal_s("write.step.assembly", 0)
    Interface_Static.SetCVal_s("write.step.product.name", "assembly")
    if w.Transfer(comp, STEPControl_AsIs) != IFSelect_RetDone:
        raise RuntimeError("export: the shapes could not be transferred to STEP")
    fp = w.WS().TransferWriter().FinderProcess()
    for n, s in bodies:
        item = STEPConstruct.FindEntity_s(fp, s, TopLoc_Location())
        if item is not None and hasattr(item, "SetName"):
            item.SetName(TCollection_HAsciiString(n))
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    if w.Write(str(tmp)) != IFSelect_RetDone:
        raise RuntimeError(f"export: could not write {out}")
    os.replace(tmp, out)
    if not quiet:
        _summary(out, named, BRepCheck_Analyzer)
    return out


def load(path: str = HANDIN):
    """The bodies of a STEP file as a build123d Compound whose children are
    the solids, each labelled with its body name as written by export (or by
    another CAD program: the solid's own name, else its component's)."""
    import re
    from build123d import Compound, Solid
    from OCP.STEPControl import STEPControl_Reader
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    _quiet_occ()
    r = STEPControl_Reader()
    if r.ReadFile(str(path)) != 1:
        raise ValueError(f"load: {path} could not be read as STEP")
    r.TransferRoots()
    tr = r.WS().TransferReader()
    kids, e = [], TopExp_Explorer(r.OneShape(), TopAbs_SOLID)
    while e.More():
        s = TopoDS.Solid_s(e.Current())
        ent = tr.EntityFromShapeResult(s, 1) or tr.EntityFromShapeResult(s.Located(TopLoc_Location()), 1)
        name = ""
        if ent is not None:
            try:
                name = ent.Name().ToCString()
            except Exception:
                name = ""
        solid = Solid(s)
        solid.label = re.sub(r":\d+$", "", name or "").strip()
        kids.append(solid)
        e.Next()
    return Compound(children=kids, label=str(path))


def _quiet_occ() -> None:
    """No OpenCascade transfer statistics on stdout (only its failures)."""
    from OCP.Message import Message, Message_Gravity
    for p in Message.DefaultMessenger_s().Printers():
        p.SetTraceLevel(Message_Gravity.Message_Fail)


def _summary(out: Path, named: list, analyzer) -> None:
    counts: dict[str, int] = {}
    for n, _ in named:
        counts[n] = counts.get(n, 0) + 1
    print(f"wrote {out}: {len(named)} bodies, {len(counts)} names")
    for n, s in named[:200]:
        bb = s.bounding_box()
        flag = "" if analyzer(s.wrapped).IsValid() else "  [not a valid solid]"
        print(f"  {n}: {s.volume:.0f} mm^3, box ({bb.min.X:.1f}, {bb.min.Y:.1f}, {bb.min.Z:.1f}) .. "
              f"({bb.max.X:.1f}, {bb.max.Y:.1f}, {bb.max.Z:.1f}){flag}")
    if len(named) > 200:
        print(f"  ... {len(named) - 200} more")
    dup = sorted(n for n, c in counts.items() if c > 1)
    if dup:
        print("names on more than one body: " + "; ".join(f"{n} ({counts[n]})" for n in dup[:30]))
