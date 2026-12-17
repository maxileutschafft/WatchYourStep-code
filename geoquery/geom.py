"""Geometry helpers shared by the query tools: named solids, face sampling,
distances, booleans. Facts of the geometry only.

All lengths in mm. Every query is computed from the exact B-rep (bounding
boxes from the geometry, points sampled on the exact curves and surfaces),
never from a triangulation a shape may carry.
"""
from __future__ import annotations

import bisect
import math
import re
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from OCP.BRep import BRep_Tool
from OCP.BRepGProp import BRepGProp_Face
from OCP.ShapeAnalysis import ShapeAnalysis_Surface
from OCP.gp import gp_Vec
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass import BRepClass_FaceClassifier
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.BRepTools import BRepTools
from OCP.Bnd import Bnd_Box
from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Torus
from OCP.GProp import GProp_GProps
from OCP.IntCurveSurface import IntCurveSurface_In, IntCurveSurface_Out
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_FACE, TopAbs_IN, TopAbs_ON, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.TopTools import TopTools_ListOfShape
from OCP.gp import gp_Dir, gp_Lin, gp_Pnt, gp_Pnt2d

# "<pos> <name>"; identical parts may carry an instance index ("7.1", "7.2": position 7), also
# nested for parts on repeated parts ("24.1.1", "24.2.8": position 24; user, 2026-11-08)
NAME = re.compile(r"^\s*(\d+[A-Za-z]?)(?:\.\d+[A-Za-z]?)*\s+(.+?)\s*$")


@dataclass
class Body:
    idx: int
    name: str
    shape: object                      # TopoDS_Solid
    extra: dict = field(default_factory=dict)

    @property
    def pos(self) -> str | None:
        m = NAME.match(self.name or "")
        return m.group(1).upper() if m else None

    @cached_property
    def volume(self) -> float:
        return _volume(self.shape)

    @cached_property
    def bbox(self) -> tuple:
        return shape_bbox(self.shape)       # xmin, ymin, zmin, xmax, ymax, zmax (exact)

    @cached_property
    def valid(self) -> bool:
        return BRepCheck_Analyzer(self.shape).IsValid()

    @cached_property
    def faces(self) -> list[dict]:
        return list(_faces(self.shape))

    def faces_of(self, kind: str) -> list[dict]:
        return [f for f in self.faces if f["type"] == kind]

    @cached_property
    def points(self) -> list[tuple]:
        """Points on the exact boundary (surface_points: every edge at 0.05 mm
        chordal deviation, the inside of every curved face on a parameter
        grid) - for extents measured in a frame other than the global axes."""
        return surface_points(self.shape)

    @cached_property
    def _point_array(self):
        import numpy as np
        return np.array(self.points, float).reshape(-1, 3)

    def extent_about(self, point, direction) -> dict:
        """Radial and axial extent of the body about an axis (the operations of
        sub, dot, mul and norm in their order, on all points at once)."""
        import numpy as np
        d = unit(direction)
        P = self._point_array
        if not len(P):
            raise ValueError("extent of a body without tessellation points")
        vx, vy, vz = P[:, 0] - point[0], P[:, 1] - point[1], P[:, 2] - point[2]
        t = vx * d[0] + vy * d[1] + vz * d[2]
        wx, wy, wz = vx - d[0] * t, vy - d[1] * t, vz - d[2] * t
        r = np.sqrt(wx * wx + wy * wy + wz * wz)
        return {"r_min": float(r.min()), "r_max": float(r.max()), "t_min": float(t.min()), "t_max": float(t.max())}

    @cached_property
    def main_axis(self) -> dict | None:
        """The axis that carries the most cylindrical (and conical) surface
        area: (point, unit direction). None if the body has no such faces."""
        groups: list[dict] = []
        for f in self.faces:
            if f["type"] not in ("cylinder", "cone"):
                continue
            for g in groups:
                if same_line(g["point"], g["dir"], f["axis_point"], f["axis_dir"], 0.01, 1e-4):
                    g["area"] += f["area"]
                    break
            else:
                groups.append({"point": f["axis_point"], "dir": f["axis_dir"], "area": f["area"]})
        return max(groups, key=lambda g: g["area"]) if groups else None


def axis_by_orientation(body: Body) -> dict | None:
    """The axis of the body's cylindrical and conical faces that lies closest to
    the body's long direction (the principal axis of least inertia); the larger
    face area on a tie. For a shaft the spec marks `axis_by_orientation` (a load
    hook: its bow is a ring segment about a cross axis with more face area than
    the shank, while the hook as a whole is long in the direction of its shank)."""
    groups: list[dict] = []
    for f in body.faces:
        if f["type"] not in ("cylinder", "cone"):
            continue
        for g in groups:
            if same_line(g["point"], g["dir"], f["axis_point"], f["axis_dir"], 0.01, 1e-4):
                g["area"] += f["area"]
                break
        else:
            groups.append({"point": f["axis_point"], "dir": f["axis_dir"], "area": f["area"]})
    if not groups:
        return None
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(body.shape, p)
    pp = p.PrincipalProperties()
    moments = pp.Moments()
    axes = (pp.FirstAxisOfInertia(), pp.SecondAxisOfInertia(), pp.ThirdAxisOfInertia())
    v = axes[min(range(3), key=lambda i: moments[i])]
    long_dir = (v.X(), v.Y(), v.Z())
    return min(groups, key=lambda g: (round(angle_deg(g["dir"], long_dir), 1), -g["area"]))


GENERIC = re.compile(r"^\s*(body\s*\d*|solid\s*\d*|part|\(unsaved\)|)\s*$", re.I)
# the bodies of a catalogue part (catalog insert_part) named after their part
# of it - a bearing's rings and rolling elements, a threaded part's thread
# turns; the component carries the part's name
LIB_BODY = re.compile(r"^\s*(inner ring|outer ring|rolling elements?|cage|seals?|thread)(?:\s*\(\d+\))?\s*$", re.I)
THREAD_BODY = re.compile(r"^(.*?)\s*\(thread\)(?:\s*\(\d+\))?\s*$", re.I)


# the names OCCT gives the millimetre as a STEP length unit (lower case)
MM_NAMES = {"millimetre", "millimeter", "mm"}


def file_length_units(reader) -> list[str]:
    """The length units a read STEP file declares (lower-case names, e.g.
    "millimetre", "inch", "metre"), one per distinct unit, in file order."""
    from OCP.TColStd import TColStd_SequenceOfAsciiString
    L, A, S = TColStd_SequenceOfAsciiString(), TColStd_SequenceOfAsciiString(), TColStd_SequenceOfAsciiString()
    reader.FileUnits(L, A, S)
    out = []
    for i in range(1, L.Length() + 1):
        u = L.Value(i).ToCString().strip().lower()
        if u and u not in out:
            out.append(u)
    return out


def _thread_tubes(bodies):
    """Modelled thread turns of a catalogue part (`<name> (thread)`, standing
    on the part's pitch cylinder) are replaced by the tube they sweep: from
    their smallest to their largest radius about the part's axis, over their
    axial extent. Exact enough for every check (contact, engagement length,
    clearance) and keeps helical surfaces out of the booleans."""
    by_name = {}
    for b in bodies:
        by_name.setdefault(b.name, []).append(b)
    for b in bodies:
        m = THREAD_BODY.match(b.name or "")
        if not m:
            continue
        owners = [o for o in by_name.get(m.group(1), []) if o.main_axis]
        owner = min(owners, key=lambda o: bbox_gap(o, b)) if owners else None
        if owner is None:
            continue
        ax = owner.main_axis
        e = b.extent_about(ax["point"], ax["dir"])
        b.extra["thread"] = {"r_min": e["r_min"], "r_max": e["r_max"], "axis_point": ax["point"], "axis_dir": ax["dir"],
                             "t_min": e["t_min"], "t_max": e["t_max"], "owner": owner.idx}
        b.shape = tube(ax["point"], ax["dir"], e["r_min"], e["r_max"], e["t_min"], e["t_max"])
        for k in ("volume", "bbox", "valid", "faces", "points", "_point_array", "main_axis", "_exact_box", "_outer_box"):
            b.__dict__.pop(k, None)


def tube(point, direction, r0, r1, t0, t1):
    """Solid tube r0..r1 about the axis (point, direction), from t0 to t1 along it."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon, BRepBuilderAPI_Transform
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
    from OCP.gp import gp_Ax1, gp_Ax3, gp_Dir, gp_Trsf
    poly = BRepBuilderAPI_MakePolygon()
    for r, z in ((r0, t0), (r1, t0), (r1, t1), (r0, t1)):
        poly.Add(gp_Pnt(r, 0, z))
    poly.Close()
    face = BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()
    solid = BRepPrimAPI_MakeRevol(face, gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), 2 * math.pi).Shape()
    tr = gp_Trsf()
    tr.SetTransformation(gp_Ax3(gp_Pnt(*point), gp_Dir(*direction)), gp_Ax3())
    shape = BRepBuilderAPI_Transform(solid, tr, True).Shape()
    e = TopExp_Explorer(shape, TopAbs_SOLID)
    return TopoDS.Solid_s(e.Current()) if e.More() else shape


_ENTITY = re.compile(r"#(\d+)\s*=\s*([A-Z_0-9]*)\s*\((.*)\)\s*$", re.S)
_REF = re.compile(r"#(\d+)")
_CHAIN = {"ADVANCED_BREP_SHAPE_REPRESENTATION", "SHAPE_REPRESENTATION", "MANIFOLD_SURFACE_SHAPE_REPRESENTATION",
          "SHAPE_REPRESENTATION_RELATIONSHIP", "SHAPE_DEFINITION_REPRESENTATION", "PRODUCT_DEFINITION_SHAPE",
          "PRODUCT_DEFINITION", "PRODUCT_DEFINITION_FORMATION", "PRODUCT_DEFINITION_FORMATION_WITH_SPECIFIED_SOURCE",
          "PRODUCT"}


def product_names(text: str) -> dict[int, str]:
    """solid entity id -> name of the product (component) that owns it, found
    by walking the STEP reference graph solid -> representation -> shape
    definition -> product definition -> product."""
    data = text.replace("\r\n", "\n").replace("\r", "\n").split("DATA;", 1)[-1]
    ents, refs = {}, {}
    for chunk in re.split(r";[ \t]*\n", data):
        m = _ENTITY.match(chunk.strip())
        if not m:
            continue
        i = int(m.group(1))
        ents[i] = (m.group(2), m.group(3))
        refs[i] = [int(x) for x in _REF.findall(m.group(3))]
    back = {}
    for i, rs in refs.items():
        for j in rs:
            back.setdefault(j, []).append(i)
    names = {}
    for i, (typ, args) in ents.items():
        if typ != "MANIFOLD_SOLID_BREP":
            continue
        seen, frontier = {i}, [i]
        found = None
        for _ in range(8):
            nxt = []
            for n in frontier:
                for m in back.get(n, []) + refs.get(n, []):
                    if m in seen or ents.get(m, ("", ""))[0] not in _CHAIN:
                        continue
                    seen.add(m)
                    nxt.append(m)
                    if ents[m][0] == "PRODUCT" and found is None:
                        found = ents[m][1]
            if found:
                break
            frontier = nxt
        if found:
            # PRODUCT(id, name, ...): the id may hold a part number and the
            # name the component name - the name wins (ISO 10303-41) (a part number can
            # be stale, e.g. that of an imported STEP)
            args = re.findall(r"'((?:[^']|'')*)'", found)[:2]
            for a in reversed(args):
                if a and not GENERIC.match(a):
                    names[i] = a.replace("''", "'")
                    break
    return names


# ---------------------------------------------------------------------------
# faces
# ---------------------------------------------------------------------------

def _area(face) -> float:
    p = GProp_GProps()
    BRepGProp.SurfaceProperties_s(face, p)
    return p.Mass()


def _faces(shape):
    e = TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        face = TopoDS.Face_s(e.Current())
        s = BRepAdaptor_Surface(face, True)
        t = s.GetType()
        rec = {"face": face, "area": _area(face), "reversed": face.Orientation() == TopAbs_REVERSED}
        if t == GeomAbs_Plane:
            pl = s.Plane()
            n, o = pl.Axis().Direction(), pl.Location()
            nv = (n.X(), n.Y(), n.Z())
            if rec["reversed"]:
                nv = tuple(-c for c in nv)
            rec.update(type="plane", normal=nv, point=(o.X(), o.Y(), o.Z()))
        elif t == GeomAbs_Cylinder:
            c = s.Cylinder()
            a, o = c.Axis().Direction(), c.Location()
            rec.update(type="cylinder", radius=c.Radius(), axis_dir=_canon((a.X(), a.Y(), a.Z())),
                       axis_point=(o.X(), o.Y(), o.Z()))
            rec["axial_range"] = _axial_range(face, rec["axis_point"], rec["axis_dir"])
        elif t == GeomAbs_Cone:
            c = s.Cone()
            a, ap = c.Axis().Direction(), c.Apex()
            rec.update(type="cone", axis_dir=_canon((a.X(), a.Y(), a.Z())), apex=(ap.X(), ap.Y(), ap.Z()),
                       half_angle=c.SemiAngle(), axis_point=(ap.X(), ap.Y(), ap.Z()))
            rec["axial_range"] = _axial_range(face, rec["axis_point"], rec["axis_dir"])
        elif t == GeomAbs_Torus:
            # kept as "other" for the contact model; the axis and radii are exact
            # (an O-ring's axis from its torus, not from tessellation points)
            tor = s.Torus()
            a, o = tor.Axis().Direction(), tor.Location()
            rec.update(type="other", torus_axis_dir=_canon((a.X(), a.Y(), a.Z())),
                       torus_axis_point=(o.X(), o.Y(), o.Z()),
                       torus_major=tor.MajorRadius(), torus_minor=tor.MinorRadius())
        else:
            rec.update(type="other")
        yield rec
        e.Next()


# exact boundary sampling (surface_points): the chordal deviation and angle of
# the 0.05 mm tessellation it replaces (validator choice)
SAMPLE_DEFLECTION, SAMPLE_ANGLE = 0.05, 0.2
SAMPLE_MAX = 200                     # grid lines per direction of one face at most


def edge_points(edge, deflection=SAMPLE_DEFLECTION, angle=SAMPLE_ANGLE) -> list[tuple]:
    """Points on an edge's exact 3D curve, end points included, spaced so
    that the chord deviates at most `deflection` mm and turns at most `angle`
    rad (GCPnts_TangentialDeflection, as BRepMesh discretises edges)."""
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GCPnts import GCPnts_TangentialDeflection
    if BRep_Tool.Degenerated_s(edge):
        return []
    c = BRepAdaptor_Curve(edge)
    d = GCPnts_TangentialDeflection(c, angle, deflection, 2)
    return [(lambda p: (p.X(), p.Y(), p.Z()))(d.Value(i)) for i in range(1, d.NbPoints() + 1)]


def edge_points_of_face(face) -> list[tuple]:
    """Points on all edges of a face (edge_points of each)."""
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.TopExp import TopExp_Explorer
    pts, ex = [], TopExp_Explorer(face, TopAbs_EDGE)
    while ex.More():
        pts += edge_points(TopoDS.Edge_s(ex.Current()))
        ex.Next()
    return pts


def _iso_count(surf, along_u, fixed, a0, a1, deflection, angle) -> int:
    """Segments a grid needs along one parameter of a surface (the other held
    at `fixed`): its tangent turns by at most `angle` and its chords deviate at
    most `deflection` from the curve, estimated from 32 points on the iso-line."""
    import numpy as np
    pts = [surf.Value(a0 + (a1 - a0) * k / 32, fixed) if along_u else surf.Value(fixed, a0 + (a1 - a0) * k / 32)
           for k in range(33)]
    P = np.array([(p.X(), p.Y(), p.Z()) for p in pts])
    seg = np.diff(P, axis=0)
    ln = np.linalg.norm(seg, axis=1)
    length = float(ln.sum())
    ok = (ln[:-1] > 1e-12) & (ln[1:] > 1e-12)
    cosang = (seg[:-1] * seg[1:]).sum(1) / np.where(ok, ln[:-1] * ln[1:], 1.0)
    turn = float(np.arccos(np.clip(cosang[ok], -1.0, 1.0)).sum())
    if turn < 1e-6 or length < 1e-9:
        return 1
    radius = length / turn                                  # mean radius of curvature
    step = angle if deflection >= radius else min(angle, 2 * math.acos(1 - deflection / radius))
    return max(1, min(SAMPLE_MAX, math.ceil(turn / step)))


def face_interior_points(face, deflection=SAMPLE_DEFLECTION, angle=SAMPLE_ANGLE) -> list[tuple]:
    """Points strictly inside a curved face on a grid in its (u, v)
    parameters, as fine as `deflection` / `angle` need along each parameter;
    none for a plane (its extremes lie on its edges) or a direction in which
    the surface is straight (a cylinder along its axis)."""
    from OCP.BRepTopAdaptor import BRepTopAdaptor_FClass2d
    s = BRepAdaptor_Surface(face, True)
    if s.GetType() == GeomAbs_Plane:
        return []
    u0, u1, v0, v1 = BRepTools.UVBounds_s(face)
    if not all(math.isfinite(x) for x in (u0, u1, v0, v1)) or u1 - u0 < 1e-12 or v1 - v0 < 1e-12:
        return []
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    nu = max(_iso_count(s, True, v, u0, u1, deflection, angle) for v in (v0, vm, v1))
    nv = max(_iso_count(s, False, u, v0, v1, deflection, angle) for u in (u0, um, u1))
    if nu <= 1 and nv <= 1:
        return []
    cls = BRepTopAdaptor_FClass2d(face, 1e-7)
    out = []
    for i in range(nu + 1):
        u = u0 + (u1 - u0) * i / nu
        for j in range(nv + 1):
            v = v0 + (v1 - v0) * j / nv
            if cls.Perform(gp_Pnt2d(u, v)) == TopAbs_IN:
                p = s.Value(u, v)
                out.append((p.X(), p.Y(), p.Z()))
    return out


def surface_points(shape, deflection=SAMPLE_DEFLECTION, angle=SAMPLE_ANGLE) -> list[tuple]:
    """Points on the exact boundary of a shape: every edge (edge_points, once
    per edge) and the inside of every curved face (face_interior_points) -
    what the nodes of a tessellation at that deviation were, but computed from
    the geometry alone, so the same whatever meshed the shape before."""
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.TopExp import TopExp
    from OCP.TopTools import TopTools_IndexedMapOfShape
    edges = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape, TopAbs_EDGE, edges)
    pts = []
    for k in range(1, edges.Extent() + 1):
        pts += edge_points(TopoDS.Edge_s(edges.FindKey(k)), deflection, angle)
    e = TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        pts += face_interior_points(TopoDS.Face_s(e.Current()), deflection, angle)
        e.Next()
    return pts


# extra frames of the case (spec `frames`): a frame fitted to a tilted shaft - the global frame
# turned about one axis until its X lies on that shaft's measured axis (the universal joint's
# output side). Set per hand-in by run.Context; each is (X', Y', Z') as unit vectors.
FRAMES: list = []


def set_frames(frames) -> None:
    FRAMES[:] = [tuple(tuple(float(c) for c in ax) for ax in f) for f in frames]


def _axial_range(face, point, direction) -> tuple:
    """Extent of a cylinder or cone face along its axis: the corners of its exact bounding box
    projected on the axis. The box is exact for an axis along X, Y or Z; a face whose axis lies
    along an axis of a fitted frame (FRAMES) is boxed in that frame instead, where it is exact too."""
    d = unit(direction)
    aligned = lambda axes: any(abs(abs(dot(d, ax)) - 1) < 1e-6 for ax in axes)
    if not aligned(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        for R in FRAMES:
            if aligned(R):
                from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
                from OCP.gp import gp_Trsf
                tr = gp_Trsf()           # world -> frame coordinates (the frame's axes become X, Y, Z)
                tr.SetValues(R[0][0], R[0][1], R[0][2], 0.0, R[1][0], R[1][1], R[1][2], 0.0,
                             R[2][0], R[2][1], R[2][2], 0.0)
                xs = exact_bbox(BRepBuilderAPI_Transform(face, tr, True).Shape())
                to_f = lambda v: tuple(dot(v, ax) for ax in R)
                pf, df = to_f(point), to_f(d)
                corners = [(x, y, z) for x in (xs[0], xs[3]) for y in (xs[1], xs[4]) for z in (xs[2], xs[5])]
                ts = [dot(sub(c, pf), df) for c in corners]
                return min(ts), max(ts)
    xs = exact_bbox(face)
    corners = [(x, y, z) for x in (xs[0], xs[3]) for y in (xs[1], xs[4]) for z in (xs[2], xs[5])]
    ts = [dot(sub(c, point), direction) for c in corners]
    return min(ts), max(ts)


# ---------------------------------------------------------------------------
# vectors and lines
# ---------------------------------------------------------------------------

def sub(a, b): return tuple(a[i] - b[i] for i in range(3))
def add(a, b): return tuple(a[i] + b[i] for i in range(3))
def mul(a, k): return tuple(c * k for c in a)
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    n = norm(a) or 1.0
    return mul(a, 1.0 / n)


def _canon(d):
    """A direction with a fixed sign, so an axis and its reverse compare equal."""
    d = unit(d)
    for c in d:
        if abs(c) > 1e-9:
            return d if c > 0 else mul(d, -1.0)
    return d


def point_line_distance(p, lp, ld) -> float:
    return norm(cross(sub(p, lp), unit(ld)))


def same_line(p1, d1, p2, d2, tol_dist, tol_ang) -> bool:
    return norm(cross(unit(d1), unit(d2))) < tol_ang and point_line_distance(p2, p1, d1) < tol_dist


def angle_deg(d1, d2) -> float:
    c = abs(dot(unit(d1), unit(d2)))
    return math.degrees(math.acos(min(1.0, c)))


# ---------------------------------------------------------------------------
# pairwise queries
# ---------------------------------------------------------------------------

def bbox_gap(a: Body, b: Body) -> float:
    x, y = a.bbox, b.bbox
    g = [max(x[i] - y[i + 3], y[i] - x[i + 3], 0.0) for i in range(3)]
    return math.sqrt(sum(v * v for v in g))


class MeasurementFailed(Exception):
    """A geometric measurement or a linear program returned no usable number
    (OCCT boolean or distance failed, LP solver status other than optimal).
    A caller that depends on it reports the failure, never a result.
    `str(exc)` names the computation and the bodies."""


def shared_volume(a: Body, b: Body, probe_empty: bool = False) -> float:
    """common_volume, but a failed boolean raises MeasurementFailed."""
    v = common_volume(a, b, probe_empty)
    if v != v:
        raise MeasurementFailed(f"shared volume of `{getattr(a, 'name', '?')}` / `{getattr(b, 'name', '?')}`: "
                                "the OCCT boolean failed both ways round")
    return v


def distance_between(a: Body, b: Body) -> float:
    """min_distance, but a failed computation raises MeasurementFailed."""
    d = min_distance(a, b)
    if d != d:
        raise MeasurementFailed(f"minimum distance of `{getattr(a, 'name', '?')}` / `{getattr(b, 'name', '?')}`: "
                                "BRepExtrema_DistShapeShape did not finish")
    return d


def common_volume(a: Body, b: Body, probe_empty: bool = False) -> float:
    """Shared volume of two bodies in mm³ (NaN if the boolean fails both
    ways round). Built through the argument/tool lists with a 1e-4 mm fuzzy
    value: the plain two-shape constructor returned a negative volume for
    touching bodies, and one order of arguments can fail where the other works.

    Only valid solids of the result count. Bodies that merely touch on
    coincident faces (a shaft in a bearing bore, a ring in its groove, a hub on
    its seat) come back as an invalid "solid" made of the shared face alone - an
    open tube without caps whose "volume" is meaningless: that is contact,
    0 mm³. Any other invalid solid is measured by point classification instead."""
    r = _common(a, b)
    if r is None:
        r = _common(b, a)
    if r is None:
        return float("nan")
    if probe_empty and not TopExp_Explorer(r, TopAbs_FACE).More():
        # OCCT returned an empty result although the bodies touch: right for an
        # edge or point contact, but it also happened for two overlapping bevel
        # tip cones. Asked only for gear bodies (cheap: few
        # pairs); a coarse probe first, the full sampling only when it hits.
        r2 = _common(b, a)
        if r2 is not None and TopExp_Explorer(r2, TopAbs_FACE).More():
            r = r2
        elif sampled_common_volume(a.shape, b.shape, 8) > 0:
            return sampled_common_volume(a.shape, b.shape)
        else:
            return 0.0
    total, e = 0.0, TopExp_Explorer(r, TopAbs_SOLID)
    while e.More():
        s = e.Current()
        v = _volume(s)
        if v > 0 and BRepCheck_Analyzer(s).IsValid():
            total += v
        elif not _contact_only(s, a.shape, b.shape):
            return sampled_common_volume(a.shape, b.shape)
        e.Next()
    return total


def _common(a, b):
    op = BRepAlgoAPI_Common()
    la, lb = TopTools_ListOfShape(), TopTools_ListOfShape()
    la.Append(a.shape)
    lb.Append(b.shape)
    op.SetArguments(la)
    op.SetTools(lb)
    op.SetFuzzyValue(1e-4)
    op.Build()
    return op.Shape() if op.IsDone() else None


def _volume(shape) -> float:
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, p)
    return p.Mass()


def _contact_only(solid, sa, sb, tol=1e-3) -> bool:
    """Does every face of this boolean result lie on the surface of both bodies
    (sampled inside each face)? Then it is a shared contact face, not volume."""
    ca, cb = BRepClass3d_SolidClassifier(sa), BRepClass3d_SolidClassifier(sb)
    e = TopExp_Explorer(solid, TopAbs_FACE)
    while e.More():
        face = TopoDS.Face_s(e.Current())
        e.Next()
        if _area(face) < 1e-6:
            continue                     # the boolean also returns a zero-area copy of the shared face
        pts = _face_points(face) or _face_points(face, 15)
        if not pts:
            return False
        for p in pts:
            for c in (ca, cb):
                c.Perform(p, tol)
                if c.State() != TopAbs_ON:
                    return False
    return True


def _face_points(face, n=5) -> list:
    """Up to n x n points on the face (a UV grid, kept where it lies inside the
    face's trimming)."""
    u0, u1, v0, v1 = BRepTools.UVBounds_s(face)
    s = BRepAdaptor_Surface(face, True)
    out = []
    for i in range(n):
        for j in range(n):
            uv = gp_Pnt2d(u0 + (u1 - u0) * (i + 0.5) / n, v0 + (v1 - v0) * (j + 0.5) / n)
            if BRepClass_FaceClassifier(face, uv, 1e-7).State() == TopAbs_IN:
                out.append(s.Value(uv.X(), uv.Y()))
    return out


def sampled_common_volume(sa, sb, n=20) -> float:
    """Shared volume by point classification: the centres of an n x n x n grid
    over the overlap of the two bounding boxes, counted where they lie inside
    both solids. Deterministic; resolution about 1/n of the overlap box."""
    xa, xb = shape_bbox(sa), shape_bbox(sb)
    lo = [max(xa[i], xb[i]) for i in range(3)]
    hi = [min(xa[i + 3], xb[i + 3]) for i in range(3)]
    if any(hi[i] <= lo[i] for i in range(3)):
        return 0.0
    step = [(hi[i] - lo[i]) / n for i in range(3)]
    ina = _grid_inside(sa, lo, step, n)
    inb = _grid_inside(sb, lo, step, n)
    hit = sum(a and b for a, b in zip(ina, inb))
    return hit * step[0] * step[1] * step[2]


def _grid_inside(shape, lo, step, n) -> list[bool]:
    """Is each centre of the n x n x n grid over lo + n * step inside the solid
    (the classifier's IN; index (i * n + j) * n + k)? The centres lie on n x n
    lines along x: each line is intersected with the solid once, and its
    points take their state from the crossings before them - what the
    classifier does by one ray per point. A line it cannot read cleanly (a
    hit on an edge, a tangent hit, crossings that do not alternate in and out,
    a point on the surface) is classified point by point."""
    bb = shape_bbox(shape)
    x0 = bb[0] - 1.0
    xs = [lo[0] + (i + 0.5) * step[0] for i in range(n)]
    out = [False] * (n * n * n)
    lines = IntCurvesFace_ShapeIntersector()
    lines.Load(shape, 1e-7)
    cls = None
    for j in range(n):
        y = lo[1] + (j + 0.5) * step[1]
        for k in range(n):
            z = lo[2] + (k + 0.5) * step[2]
            lines.Perform(gp_Lin(gp_Pnt(x0, y, z), gp_Dir(1, 0, 0)), 0.0, bb[3] + 1.0 - x0)
            xing = _crossings(lines, x0) if lines.IsDone() else None
            if xing is not None and not any(abs(x - c) < 1e-6 for x in xs for c in xing):
                for i, x in enumerate(xs):
                    out[(i * n + j) * n + k] = bisect.bisect_left(xing, x) % 2 == 1
                continue
            if cls is None:
                cls = BRepClass3d_SolidClassifier(shape)
            for i, x in enumerate(xs):
                cls.Perform(gp_Pnt(x, y, z), 1e-6)
                out[(i * n + j) * n + k] = cls.State() == TopAbs_IN
    return out


def _crossings(lines, x0) -> list[float] | None:
    """The x of every crossing of a line through the solid, sorted, when they
    alternate in and out and each lies inside a face; else None."""
    hits = []
    for h in range(1, lines.NbPnt() + 1):
        tr = lines.Transition(h)
        if lines.State(h) != TopAbs_IN or tr not in (IntCurveSurface_In, IntCurveSurface_Out):
            return None
        hits.append((x0 + lines.WParameter(h), tr == IntCurveSurface_In))
    hits.sort()
    inside = False
    for _, enter in hits:
        if enter == inside:
            return None
        inside = enter
    return None if inside else [x for x, _ in hits]


def shape_bbox(shape) -> tuple:
    """The bounding box of a shape (xmin, ymin, zmin, xmax, ymax, zmax), from
    the exact geometry (exact_bbox): the same whatever meshed the shape before."""
    return exact_bbox(shape)


def distance_lower_bound(a, b) -> float:
    """A lower bound of the distance between two bodies, cheap where the exact
    one is slow (a screw near a large freeform housing): the distance from
    the bounding box of the body with the smaller box (exact, from the
    geometry, 1e-3 mm larger) to the other body. 0 when the box meets or
    lies inside the other body."""
    small, other = (a, b) if _box_volume(a) <= _box_volume(b) else (b, a)
    box = getattr(small, "_outer_box", None)
    if box is None:
        from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
        x = small._exact_box
        m = 1e-3
        box = BRepPrimAPI_MakeBox(gp_Pnt(x[0] - m, x[1] - m, x[2] - m), gp_Pnt(x[3] + m, x[4] + m, x[5] + m)).Shape()
        small._outer_box = box
    d = BRepExtrema_DistShapeShape(box, other.shape)
    return d.Value() if d.IsDone() else 0.0


def _box_volume(body) -> float:
    x = getattr(body, "_exact_box", None)
    if x is None:
        x = body._exact_box = exact_bbox(body.shape)
    return (x[3] - x[0]) * (x[4] - x[1]) * (x[5] - x[2])


def exact_bbox(shape) -> tuple:
    """The bounding box from the geometry alone (not from a triangulation the
    shape may carry), without the shape tolerance."""
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, b, False, False)
    return b.Get()


def min_distance(a: Body, b: Body) -> float:
    d = BRepExtrema_DistShapeShape(a.shape, b.shape)
    return d.Value() if d.IsDone() else float("nan")


def perp(u):
    """Two unit vectors that make an orthonormal frame with the unit vector u."""
    a = (1.0, 0.0, 0.0) if abs(u[0]) < 0.9 else (0.0, 1.0, 0.0)
    e1 = unit(cross(u, a))
    return e1, unit(cross(u, e1))


def merge_intervals(iv, gap=0.0) -> list[tuple]:
    """Sorted intervals (a, b) with every pair closer than `gap` joined."""
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1] + gap:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def rotation(point, direction, angle_rad):
    """The rotation by angle_rad about the axis through point along direction."""
    from OCP.gp import gp_Ax1, gp_Trsf
    tr = gp_Trsf()
    tr.SetRotation(gp_Ax1(gp_Pnt(*point), gp_Dir(*direction)), angle_rad)
    return tr


def translation(vec):
    """The translation by vec."""
    from OCP.gp import gp_Trsf, gp_Vec
    tr = gp_Trsf()
    tr.SetTranslation(gp_Vec(*vec))
    return tr


def transformed(shape, trsf):
    """A copy of the shape moved by the transformation."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    return BRepBuilderAPI_Transform(shape, trsf, True).Shape()


def direction_word(d) -> str:
    """"+X" for a direction along a global axis, the components otherwise."""
    import numpy as np
    d = np.asarray(d, float)
    k = int(np.argmax(np.abs(d)))
    if abs(d[k]) > 0.9999:
        return ("+" if d[k] > 0 else "-") + "XYZ"[k]
    return "(" + ", ".join(f"{c:.2f}" for c in d) + ")"


def axis_letters(d, threshold) -> str:
    """The signed global axes a direction has a component above threshold
    along, e.g. "+X-Z"."""
    return "".join(f"{'+' if c > 0 else '-'}{a}" for a, c in zip("XYZ", d) if abs(c) > threshold)


def face_normal(face, p) -> tuple:
    """Outward normal of a solid's face at point p (orientation respected)."""
    surf = BRep_Tool.Surface_s(face)
    uv = ShapeAnalysis_Surface(surf).ValueOfUV(gp_Pnt(*p), 1e-6)
    prop = BRepGProp_Face(face)
    pnt, vec = gp_Pnt(), gp_Vec()
    prop.Normal(uv.X(), uv.Y(), pnt, vec)
    return unit((vec.X(), vec.Y(), vec.Z()))
