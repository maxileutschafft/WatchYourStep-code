"""STEP models of standard parts, built on the fly from a parts-database row:
rolling bearings here, every other family in catalog/parts_geometry.py.

    .venv/bin/python -m catalog.geometry 32308-B out.step              # rings + rolling elements
    .venv/bin/python -m catalog.geometry 6216 out.step --no-rolling-elements
    .venv/bin/python -m catalog.geometry "ISO 4017 - M10x30" out.step  # with modelled thread
    .venv/bin/python -m catalog.geometry "DIN 471 - 40x1.75" out.step --json   # prints what it built

Bodies: `inner ring`, `outer ring` (thrust bearings: shaft washer and housing
washer under these names) and, unless switched off, `rolling elements`: all
balls or rollers joined by a thin cage ring on the pitch circle into ONE
solid (clear of both rings), so a bearing is three bodies, not one per ball.
A bearing closed on both sides (row `seal`: 2Z, 2RZ, 2RS) gets two more
bodies, both named `seals`: a thin annulus near each side face between the
ring lands (2Z / 2RZ with a small gap to the inner ring, 2RS touching it),
clear of the balls.

Frame (catalog/README.md): bearing axis = +Z, origin on the axis.
- symmetric bearings: z = 0 at one side face, the bearing extends to +z;
- tapered roller and single row angular contact bearings, NJ/NF: z = 0 at the
  back face of the inner ring (the side it lifts off towards; the bearing
  carries an axial load that pushes the inner ring in +z);
- thrust bearings: z = 0 at the shaft washer's back face.

Exact: bore, outside diameter, widths (B, T, C), side faces, chamfers r_s,
and the rib/shoulder diameters d1/D1 where the row gives them. Raceways and
rolling elements are derived from the boundary dimensions (count and size
from the row when it has them) - good enough to see and to measure the
abutment faces, not for contact stresses.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon, BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import (BRepPrimAPI_MakeCone, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeRevol,
                             BRepPrimAPI_MakeSphere, BRepPrimAPI_MakeTorus)
from OCP.gp import gp_Ax1, gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

GENERATOR_VERSION = "3"
Z = gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1))


# ---------------------------------------------------------------------------
# primitives
# ---------------------------------------------------------------------------

def _solid(shape):
    e = TopExp_Explorer(shape, TopAbs_SOLID)
    return TopoDS.Solid_s(e.Current()) if e.More() else shape


def revolve(profile):
    """Solid of revolution about Z from a closed half profile [(r, z), ...]
    (drawn in the XZ plane, r >= 0, counter-clockwise or clockwise)."""
    poly = BRepBuilderAPI_MakePolygon()
    for r, z in profile:
        poly.Add(gp_Pnt(r, 0, z))
    poly.Close()
    face = BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()
    return _solid(BRepPrimAPI_MakeRevol(face, Z, 2 * math.pi).Shape())


def cut(a, b):
    return _solid(BRepAlgoAPI_Cut(a, b).Shape())


def torus(R, r, z):
    t = BRepPrimAPI_MakeTorus(gp_Ax2(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1)), R, r).Shape()
    return t


def ring_profile(r_in, r_out, z0, z1, ch_in, ch_out):
    """Rectangle in (r, z) with 45° chamfers at the bore (ch_in) and the
    outside (ch_out) corners."""
    a, b = ch_in, ch_out
    return [(r_in + a, z0), (r_out - b, z0), (r_out, z0 + b), (r_out, z1 - b), (r_out - b, z1),
            (r_in + a, z1), (r_in, z1 - a), (r_in, z0 + a)]


def around(make_one, n, phase=0.0):
    """n copies of a solid built at angle 0, turned about Z."""
    out = []
    for k in range(n):
        tr = gp_Trsf()
        tr.SetRotation(Z, phase + 2 * math.pi * k / n)
        out.append(_solid(BRepBuilderAPI_Transform(make_one(), tr, True).Shape()))
    return out


def _count(row, pitch_r, size, spacing):
    z = row.get("z_elements")
    return int(z) if z else max(6, int(2 * math.pi * pitch_r / (spacing * size)))


def _ch(row, key, h):
    r = row.get(key) or row.get("r_inner_min") or 0.5
    return min(r, 0.25 * h)


def _cage_band(lo, hi, z0, z1, radial=True):
    """(r0, r1, z0, z1) of a thin cage ring: the middle 40 % of the free radial
    band lo..hi between the rings (thrust bearings: the full band, thin in z)."""
    if hi <= lo:
        return None
    if radial:
        m, w = (lo + hi) / 2, 0.2 * (hi - lo)
        return (m - w, m + w, z0, z1)
    return (lo + 0.1 * (hi - lo), hi - 0.1 * (hi - lo), z0, z1)


def _joined(elems, cage):
    """All rolling elements and the cage ring as one solid (a compound of the
    elements if the band is missing or the union does not give one solid)."""
    from OCP.BRep import BRep_Builder
    from OCP.TopoDS import TopoDS_Compound
    from OCP.TopTools import TopTools_ListOfShape
    if cage:
        r0, r1, z0, z1 = cage
        args, tools = TopTools_ListOfShape(), TopTools_ListOfShape()
        args.Append(revolve([(r0, z0), (r1, z0), (r1, z1), (r0, z1)]))
        for e in elems:
            tools.Append(e)
        op = BRepAlgoAPI_Fuse()
        op.SetArguments(args)
        op.SetTools(tools)
        op.Build()
        if op.IsDone():
            shape = op.Shape()
            ex, n = TopExp_Explorer(shape, TopAbs_SOLID), 0
            while ex.More():
                n += 1
                ex.Next()
            if n == 1:
                return _solid(shape)
    comp, bb = TopoDS_Compound(), BRep_Builder()
    bb.MakeCompound(comp)
    for e in elems:
        bb.Add(comp, e)
    return comp


# ---------------------------------------------------------------------------
# bearing types
# ---------------------------------------------------------------------------

def ball_radial(row, rolling, one_way=False):
    """Deep groove (and four-point, double row approximated), single row
    angular contact (one_way: high shoulders on opposite sides)."""
    d, D, B = row["d_bore"], row["D_outside"], row["B_width"]
    h, rm = (D - d) / 2, (d + D) / 4
    Dw = row.get("Dw_element") or 0.6 * h
    ri = (row.get("d1_inner_rib") or 0) / 2 or rm - 0.24 * Dw
    ro = (row.get("D1_outer_rib") or 0) / 2 or rm + 0.24 * Dw
    ci, co = _ch(row, "r_inner_min", h / 2), _ch(row, "r_outer_min", h / 2)
    zc = B / 2
    if one_way:
        # inner ring: high shoulder at z = 0 (its back face), low at z = B;
        # outer ring: high shoulder at z = B
        lo_i, lo_o = rm - 0.42 * Dw, rm + 0.42 * Dw
        inner = revolve([(d / 2 + ci, 0), (ri, 0), (ri, zc), (lo_i, zc + 0.1 * B), (lo_i, B),
                         (d / 2 + ci, B), (d / 2, B - ci), (d / 2, ci)])
        outer = revolve([(lo_o, 0), (D / 2 - co, 0), (D / 2, co), (D / 2, B - co), (D / 2 - co, B),
                         (ro, B), (ro, zc), (lo_o, zc - 0.1 * B)])
    else:
        inner = revolve(ring_profile(d / 2, ri, 0, B, ci, 0.0 + 1e-3))
        outer = revolve(ring_profile(ro, D / 2, 0, B, 1e-3, co))
    groove = torus(rm, 0.52 * Dw, zc)
    inner, outer = cut(inner, groove), cut(outer, groove)
    balls = []
    if rolling:
        n = _count(row, rm, Dw, 1.8)
        balls = around(lambda: BRepPrimAPI_MakeSphere(gp_Pnt(rm, 0, zc), Dw / 2).Shape(), n)
    lo, hi = max(ri, rm - 0.4 * Dw), min(ro, rm + 0.4 * Dw)        # free radial band between the rings' lands
    return inner, outer, balls, _cage_band(lo, hi, zc - 0.12 * Dw, zc + 0.12 * Dw)


def cylindrical(row, rolling, form):
    """N, NU, NJ, NF, NUP, needle: ribs per form. NJ/NF one-way: the inner
    ring lifts off towards z = 0."""
    d, D, B = row["d_bore"], row["D_outside"], row["B_width"]
    h, rm = (D - d) / 2, (d + D) / 4
    Dw = row.get("Dw_element") or (0.25 * h if form == "needle" else 0.5 * h)
    F = (row.get("F_raceway") or 0) / 2 or rm - Dw / 2
    E = (row.get("E_raceway") or 0) / 2 or rm + Dw / 2
    Lw = row.get("Lw_roller") or 0.6 * B
    w = (B - Lw) / 2 - 0.02 * B                       # rib width
    ci, co = _ch(row, "r_inner_min", h / 2), _ch(row, "r_outer_min", h / 2)
    rib_i = (row.get("d1_inner_rib") or 0) / 2 or F + 0.3 * Dw
    rib_o = (row.get("D1_outer_rib") or 0) / 2 or E - 0.3 * Dw
    ribs_i = {"N": (1, 1), "NU": (0, 0), "NJ": (1, 0), "NF": (1, 1), "NUP": (1, 1), "needle": (0, 0)}[form]
    ribs_o = {"N": (0, 0), "NU": (1, 1), "NJ": (1, 1), "NF": (0, 1), "NUP": (1, 1), "needle": (1, 1)}[form]
    # inner ring profile, z = 0 .. B (rib at z = 0 is "low" side index 0)
    pi = [(d / 2 + ci, 0)]
    pi += [(rib_i, 0), (rib_i, w), (F, w)] if ribs_i[0] else [(F, 0)]
    pi += [(F, B - w), (rib_i, B - w), (rib_i, B)] if ribs_i[1] else [(F, B)]
    pi += [(d / 2 + ci, B), (d / 2, B - ci), (d / 2, ci)]
    po = [(D / 2 - co, 0), (D / 2, co), (D / 2, B - co), (D / 2 - co, B)]
    po += [(rib_o, B), (rib_o, B - w), (E, B - w)] if ribs_o[1] else [(E, B)]
    po += [(E, w), (rib_o, w), (rib_o, 0)] if ribs_o[0] else [(E, 0)]
    inner, outer = revolve(pi), revolve(po)
    rollers = []
    if rolling:
        n = _count(row, rm, Dw, 1.35)
        g = 0.01 * Dw
        rollers = around(lambda: BRepPrimAPI_MakeCylinder(
            gp_Ax2(gp_Pnt(rm, 0, w + 0.02 * B), gp_Dir(0, 0, 1)), Dw / 2 - g, Lw).Shape(), n)
    zm = w + 0.02 * B + Lw / 2
    return inner, outer, rollers, _cage_band(F, E, zm - 0.1 * Lw, zm + 0.1 * Lw)


def needle_ringless(row, kind):
    """Needle bearings without an inner ring (NK, RNA, drawn cups HK/BK) or
    without any ring (cages K): the shaft (d_bore = F_w) and, for a cage, the
    bore (D_outside = E_w) are the raceways. The needle envelope is drawn as
    two annuli split at the needle pitch circle - 'inner ring' on the shaft
    side, 'outer ring' (with the real outer ring or cup, where there is one)
    on the bore side - so the shaft and the bore each touch one ring."""
    Fw, D, B = row["d_bore"], row["D_outside"], row["B_width"]
    h = (D - Fw) / 2
    if kind == "cage":
        rm = (Fw + D) / 4
    else:
        Dw = row.get("Dw_element") or (0.5 * h if kind == "drawn_cup" else 0.4 * h)
        rm = Fw / 2 + Dw / 2
    inner = revolve([(Fw / 2, 0), (rm, 0), (rm, B), (Fw / 2, B)])
    outer = revolve([(rm, 0), (D / 2, 0), (D / 2, B), (rm, B)])
    return inner, outer, [], None


def tapered(row, rolling):
    """Cone (inner ring) z = 0 .. B with its back face at z = 0, cup (outer
    ring) z = T - C .. T. The cup's bore narrows towards z = T: the bearing
    carries the load that pushes the cone in +z."""
    d, D = row["d_bore"], row["D_outside"]
    B, C, T = row["B_width"], row["C_width"], row["T_width"]
    h, rm = (D - d) / 2, (d + D) / 4
    e = row.get("e")
    alpha = math.atan(e / 1.5) if e else math.radians(15)
    a_i = max(alpha - math.radians(4), math.radians(3))
    Dw = row.get("Dw_element") or 0.42 * h
    zm = T / 2
    R_o = lambda z: rm + 0.5 * Dw - (z - zm) * math.tan(alpha)
    R_i = lambda z: rm - 0.5 * Dw - (z - zm) * math.tan(a_i)
    ci, co = _ch(row, "r_inner_min", h / 2), _ch(row, "r_outer_min", h / 2)
    wb, wf = 0.16 * B, 0.08 * B
    rib_b = (row.get("d1_inner_rib") or 0) / 2 or R_i(wb) + 0.35 * Dw
    rib_f = R_i(B - wf) + 0.12 * Dw
    cone = revolve([(d / 2 + ci, 0), (rib_b, 0), (rib_b, wb), (R_i(wb), wb), (R_i(B - wf), B - wf),
                    (rib_f, B - wf), (rib_f, B), (d / 2 + ci, B), (d / 2, B - ci), (d / 2, ci)])
    z0 = T - C
    cup = revolve([(R_o(z0), z0), (D / 2 - co, z0), (D / 2, z0 + co), (D / 2, T - co), (D / 2 - co, T),
                   (R_o(T), T)])
    rollers = []
    if rolling:
        za, zb = wb + 0.05 * B, B - wf - 0.05 * B         # roller ends, along z (clear of the ribs)
        gap = lambda z: (R_o(z) - R_i(z))
        r1, r2 = 0.44 * gap(za), 0.44 * gap(zb)
        p1 = gp_Pnt((R_o(za) + R_i(za)) / 2, 0, za)
        p2 = gp_Pnt((R_o(zb) + R_i(zb)) / 2, 0, zb)
        v = gp_Vec(p1, p2)
        n = _count(row, rm, 0.5 * (r1 + r2) * 2, 1.3)
        rollers = around(lambda: BRepPrimAPI_MakeCone(gp_Ax2(p1, gp_Dir(v)), r1, r2, v.Magnitude()).Shape(), n)
    zm = (wb + B - wf) / 2
    z0, z1 = zm - 0.06 * B, zm + 0.06 * B
    cage = _cage_band(max(R_i(z0), R_i(z1)), min(R_o(z0), R_o(z1)), z0, z1)
    return cone, cup, rollers, cage


def spherical_roller(row, rolling):
    """Two rows of barrels approximated by tilted cylinders; outer ring with
    a spherical raceway, inner ring with a centre rib."""
    d, D, B = row["d_bore"], row["D_outside"], row["B_width"]
    h, rm = (D - d) / 2, (d + D) / 4
    Dw = row.get("Dw_element") or 0.4 * h
    ci, co = _ch(row, "r_inner_min", h / 2), _ch(row, "r_outer_min", h / 2)
    ri = (row.get("d1_inner_rib") or 0) / 2 or rm - 0.55 * Dw
    inner = revolve(ring_profile(d / 2, ri, 0, B, ci, 1e-3))
    Rs = math.hypot(rm + 0.5 * Dw, 0.25 * B)                # sphere through the roller tips
    outer = revolve(ring_profile(min(Rs, D / 2 - 0.15 * h) - 0.4 * Dw, D / 2, 0, B, 1e-3, co))
    outer = cut(outer, BRepPrimAPI_MakeSphere(gp_Pnt(0, 0, B / 2), Rs).Shape())
    rollers = []
    if rolling:
        L = 0.38 * B
        n = _count(row, rm, Dw, 1.3)
        for side in (-1, 1):
            tilt = math.radians(10) * side
            dirv = gp_Dir(math.sin(tilt) * -1, 0, math.cos(tilt))
            zc = B / 2 + side * 0.24 * B
            base = gp_Pnt(rm - 0.5 * L * dirv.X(), 0, zc - 0.5 * L * dirv.Z())
            rollers += around(lambda: BRepPrimAPI_MakeCylinder(gp_Ax2(base, dirv), 0.45 * Dw, L).Shape(), n,
                              phase=(math.pi / n) * (side > 0))
    # one band in the middle plane reaches the inner ends of both rows
    return inner, outer, rollers, _cage_band(ri, min(Rs, D / 2 - 0.15 * h) - 0.4 * Dw, B / 2 - 0.08 * B, B / 2 + 0.08 * B)


def thrust(row, rolling, element):
    """Shaft washer ("inner ring") z = 0 .. T/2 - g at its back face z = 0,
    housing washer ("outer ring") z = T/2 + g .. T; balls or rollers between."""
    d, D, T = row["d_bore"], row["D_outside"], row["T_width"]
    rm = (d + D) / 4
    Dw = row.get("Dw_element") or 0.55 * T
    g = 0.04 * T
    shaft_od = (row.get("D1_outer_rib") or 0) / 2 or D / 2 - 0.02 * (D - d)
    housing_bore = (row.get("d1_inner_rib") or 0) / 2 or d / 2 + 0.02 * (D - d)
    inner = revolve(ring_profile(d / 2, shaft_od, 0, T / 2 - g, 0.3, 0.3))
    outer = revolve(ring_profile(housing_bore, D / 2, T / 2 + g, T, 0.3, 0.3))
    if element == "ball":
        groove = torus(rm, 0.52 * Dw, T / 2)
        inner, outer = cut(inner, groove), cut(outer, groove)
    elems = []
    if rolling:
        if element == "ball":
            n = _count(row, rm, Dw, 1.6)
            elems = around(lambda: BRepPrimAPI_MakeSphere(gp_Pnt(rm, 0, T / 2), Dw / 2).Shape(), n)
        else:
            L = 0.8 * (D - d) / 2
            dw = 2 * g * 0.0 + (T - 2 * (T / 2 - g)) * 0.95 if False else 1.8 * g
            n = _count(row, rm, L / 2, 1.5)
            elems = around(lambda: BRepPrimAPI_MakeCylinder(
                gp_Ax2(gp_Pnt(rm - L / 2, 0, T / 2), gp_Dir(1, 0, 0)), 0.45 * dw, L).Shape(), n)
    return inner, outer, elems, _cage_band(housing_bore, shaft_od, T / 2 - 0.5 * g, T / 2 + 0.5 * g, radial=False)


def seal_discs(row) -> list:
    """The two shields / seals of a deep groove ball bearing closed on both
    sides: annuli between the ring lands (ri .. ro of ball_radial), inset a
    little from each side face and clear of the balls. [] if they do not fit."""
    d, D, B = row["d_bore"], row["D_outside"], row["B_width"]
    h, rm = (D - d) / 2, (d + D) / 4
    Dw = row.get("Dw_element") or 0.6 * h
    ri = (row.get("d1_inner_rib") or 0) / 2 or rm - 0.24 * Dw
    ro = (row.get("D1_outer_rib") or 0) / 2 or rm + 0.24 * Dw
    gap = 0.0 if row.get("seal") == "2RS" else min(0.2, 0.05 * (ro - ri))   # a contact seal rides on the inner ring
    r0, r1 = ri + gap, ro
    free = B / 2 - Dw / 2                       # axial room between a side face and the balls
    z0 = min(max(0.2, 0.05 * B), 0.3 * free)
    t = min(max(0.3, 0.08 * B), 1.2, free - z0 - 0.1)
    if r1 - r0 < 0.3 or t < 0.1:
        return []
    return [revolve([(r0, z0), (r1, z0), (r1, z0 + t), (r0, z0 + t)]),
            revolve([(r0, B - z0 - t), (r1, B - z0 - t), (r1, B - z0), (r0, B - z0)])]


def build(row: dict, rolling_elements: bool = True) -> list[tuple[str, object]]:
    """[(body name, solid), ...] for a parts-database bearing row."""
    t = row["type"]
    if t in ("deep_groove_ball", "four_point_contact_ball", "angular_contact_ball_double", "self_aligning_ball"):
        parts = ball_radial(row, rolling_elements)
    elif t == "angular_contact_ball":
        parts = ball_radial(row, rolling_elements, one_way=True)
    elif t.startswith("cylindrical_roller_") and not t.endswith("thrust"):
        parts = cylindrical(row, rolling_elements, t.rsplit("_", 1)[1])
    elif t == "needle_roller":
        parts = cylindrical(row, rolling_elements, "needle")
    elif t in ("needle_roller_no_inner", "needle_cage", "drawn_cup"):
        parts = needle_ringless(row, {"needle_roller_no_inner": "no_inner", "needle_cage": "cage",
                                      "drawn_cup": "drawn_cup"}[t])
    elif t == "tapered_roller":
        parts = tapered(row, rolling_elements)
    elif t in ("spherical_roller", "toroidal_roller"):
        parts = spherical_roller(row, rolling_elements)
    elif t in ("thrust_ball", "thrust_ball_double"):
        parts = thrust(row, rolling_elements, "ball")
    elif t in ("cylindrical_roller_thrust", "spherical_roller_thrust"):
        parts = thrust(row, rolling_elements, "roller")
    else:
        raise ValueError(f"no geometry builder for bearing type {t}")
    inner, outer, elems, cage = parts
    out = [("inner ring", inner), ("outer ring", outer)]
    if elems:
        out.append(("rolling elements", _joined(elems, cage)))
    if row.get("seal") and t == "deep_groove_ball":
        out += [("seals", s) for s in seal_discs(row)]
    return out


# ---------------------------------------------------------------------------
# STEP
# ---------------------------------------------------------------------------

def write_step(bodies, path: Path, product: str) -> Path:
    """One part `product` with named solids: each solid's STEP entity carries
    its body name (the name Fusion gives the body on import)."""
    from OCP.BRep import BRep_Builder
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.Interface import Interface_Static
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
    from OCP.TCollection import TCollection_HAsciiString
    from OCP.TopoDS import TopoDS_Compound
    from OCP.STEPConstruct import STEPConstruct
    from OCP.TopLoc import TopLoc_Location

    comp, bb = TopoDS_Compound(), BRep_Builder()
    bb.MakeCompound(comp)
    for _, s in bodies:
        bb.Add(comp, s)
    w = STEPControl_Writer()                                   # (initialises the STEP parameters)
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    Interface_Static.SetIVal_s("write.step.assembly", 0)      # one shape, not an assembly of solids
    Interface_Static.SetCVal_s("write.step.product.name", product)
    if w.Transfer(comp, STEPControl_AsIs) != IFSelect_RetDone:
        raise RuntimeError(f"could not transfer {product}")
    fp = w.WS().TransferWriter().FinderProcess()
    for name, s in bodies:
        item = STEPConstruct.FindEntity_s(fp, s, TopLoc_Location())
        if item is not None and hasattr(item, "SetName"):
            item.SetName(TCollection_HAsciiString(name))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if w.Write(str(path)) != IFSelect_RetDone:
        raise RuntimeError(f"could not write {path}")
    # the writer numbers the products it writes ("KM 8 1", "KM 8 2" ...); the part's name is the product name
    text = path.read_text()
    q = product.replace("'", "''")
    import re
    path.write_text(re.sub(r"PRODUCT\('" + re.escape(q) + r" \d+','" + re.escape(q) + r" \d+'",
                           lambda m: f"PRODUCT('{q}','{q}'", text))
    return path


def make(designation: str, out: Path, rolling_elements: bool = True, threads: bool = True) -> dict:
    """Build the STEP of any catalogue part; returns {family, designation, bodies}."""
    from .designation import resolve
    res = resolve(designation)
    if res is None:
        raise SystemExit(f"{designation!r} is not a catalogue designation - search the catalogue with "
                         "catalog_query (view part_v)")
    if res["row"] is None:
        raise SystemExit(f"{designation!r}: this {res['family'].replace('_', ' ')} size is not in the catalogue - "
                         "search it with catalog_query (view part_v)")
    if res["family"] == "rolling_bearing":
        row = res["row"]
        bodies, product = build(row, rolling_elements), f"{row['maker']} {row['designation']}"
    else:
        from .parts_geometry import build_part
        bodies, product = build_part(res, threads), res["designation"]
    write_step(bodies, out, product)
    return {"family": res["family"], "designation": res["designation"], "bodies": [n for n, _ in bodies]}


def main() -> int:
    import json
    ap = argparse.ArgumentParser()
    ap.add_argument("designation")
    ap.add_argument("out")
    ap.add_argument("--no-rolling-elements", action="store_true")
    ap.add_argument("--no-threads", action="store_true")
    ap.add_argument("--json", action="store_true", help="print what was built as JSON")
    a = ap.parse_args()
    info = make(a.designation, Path(a.out), not a.no_rolling_elements, not a.no_threads)
    print(json.dumps(info) if a.json else f"{info['family']} {info['designation']} -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
