"""STEP geometry of the standard parts other than rolling bearings, built from
their parts-database rows (catalog/designation.py resolves a designation to
the row). Threads are modelled: ISO 68-1 basic profile, swept along a helix.

Bodies per part: the part itself (body name "part") and, for threaded parts,
the thread turns as a second body "thread". The part's threaded surface lies
at the pitch diameter d2 and the thread turns stand on it (external thread: out
to d, internal thread: in to D1) - visually a thread, kept as a body of its own
so that the turns can be told apart from the part itself.

Frames (local +Z = the `axis` of insert_part, origin = `at`):
- screws, screw plugs, grease nipples: z = 0 at the underside of the head (the
  collar face of a plug, the hexagon's seating face of a nipple), the shank
  along +Z, the head at z < 0;
- nuts, KM lock nuts, washers, MB lock washers, sealing rings, shims, retaining
  rings: one face at z = 0 (a nut's and a KM nut's bearing face), the part
  along +Z; retaining rings and MB washers have their lugs / inner tab at +X;
- pins: one end at z = 0, along +Z;
- keys: length along +Z from z = 0, bottom face at y = 0, height along +Y,
  width centred on x = 0;
- radial shaft seals: z = 0 at the face on the sealing lip's side (the oil
  side), z = b at the air side;
- O-rings: centred at z = 0 in the XY plane.
"""
from __future__ import annotations

import math

from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon,
                                BRepBuilderAPI_MakeWire, BRepBuilderAPI_Transform)
from OCP.BRepLib import BRepLib
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
from OCP.BRepPrimAPI import (BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism, BRepPrimAPI_MakeRevol,
                             BRepPrimAPI_MakeTorus)
from OCP.Geom import Geom_CylindricalSurface
from OCP.Geom2d import Geom2d_Line
from OCP.gp import gp_Ax2, gp_Ax3, gp_Dir, gp_Dir2d, gp_Pnt, gp_Pnt2d, gp_Trsf, gp_Vec

from .geometry import Z, _solid, revolve

GENERATOR_VERSION = "4"
TAN30 = math.tan(math.radians(30))


# ---------------------------------------------------------------------------
# primitives
# ---------------------------------------------------------------------------

def fuse(a, b):
    return _solid(BRepAlgoAPI_Fuse(a, b).Shape())


def cut(a, b):
    return _solid(BRepAlgoAPI_Cut(a, b).Shape())


def common(a, b):
    return _solid(BRepAlgoAPI_Common(a, b).Shape())


def cylinder(r, z0, z1, x=0.0, y=0.0):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, z0), gp_Dir(0, 0, 1)), r, z1 - z0).Shape()


def box(x0, y0, z0, x1, y1, z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape()


def prism(points_xy, z0, z1):
    """Extrusion of a closed polygon in the XY plane from z0 to z1."""
    poly = BRepBuilderAPI_MakePolygon()
    for x, y in points_xy:
        poly.Add(gp_Pnt(x, y, z0))
    poly.Close()
    face = BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(0, 0, z1 - z0)).Shape()


def turned(shape, angle_deg, axis=Z):
    t = gp_Trsf()
    t.SetRotation(axis, math.radians(angle_deg))
    return BRepBuilderAPI_Transform(shape, t, True).Shape()


def hexagon(s, z0, z1, chamfer_top=False, chamfer_bottom=False):
    """Hexagon prism, width across flats s, flats parallel to the XZ plane;
    30° chamfers at the corners of the chamfered faces (as on nuts and heads)."""
    rc = s / math.sqrt(3)                                  # corner radius
    pts = [(rc * math.cos(math.radians(30 + 60 * k)), rc * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    h = prism(pts, z0, z1)
    if chamfer_top or chamfer_bottom:
        # body of revolution that cuts the corners: radius s/2 at the chamfered
        # face, growing at 30° from the face
        big = rc + 1.0
        dz = (big - 0.95 * s / 2) * TAN30
        prof = [(0, z0)]
        prof += [(0.95 * s / 2, z0), (big, z0 + dz)] if chamfer_bottom else [(big, z0)]
        prof += [(big, z1 - dz), (0.95 * s / 2, z1)] if chamfer_top else [(big, z1)]
        prof += [(0, z1)]
        h = common(h, revolve(prof))
    return h


def thread_turns(d, P, z0, z1, internal=False):
    """ISO 68-1 thread turns between z0 and z1 standing on the pitch cylinder
    d2: external out to d (crest P/8), internal in to D1 (crest P/4)."""
    d2 = d - 0.649519 * P
    if internal:
        r_base, r_tip, half_tip = d2 / 2, (d - 1.082532 * P) / 2, P / 8
    else:
        r_base, r_tip, half_tip = d2 / 2, d / 2, P / 16
    half_base = P / 4
    zs = z0 + half_base
    turns = (z1 - z0 - 2 * half_base) / P
    if turns <= 0.25:
        return None
    # a sweep over more than ~60 turns fails in OCCT (MakeSolid; model study
    # 2026-10-19, ISO 4017 M12x200): long threads are swept in pieces of whole
    # turns, each starting where the last ended, and fused
    pieces, k = [], 0.0
    while turns - k > 1e-9:
        n = min(MAX_TURNS, turns - k)
        pieces.append(_sweep(r_base, r_tip, half_tip, half_base, zs + k * P, P, n))
        k += n
    out = pieces[0]
    for q in pieces[1:]:
        out = fuse(out, q)
    return _solid(out)


MAX_TURNS = 40


def _sweep(r_base, r_tip, half_tip, half_base, zs, P, turns):
    surf = Geom_CylindricalSurface(gp_Ax3(gp_Pnt(0, 0, zs), gp_Dir(0, 0, 1)), r_base)
    line = Geom2d_Line(gp_Pnt2d(0, 0), gp_Dir2d(2 * math.pi, P))
    edge = BRepBuilderAPI_MakeEdge(line, surf, 0, turns * math.hypot(2 * math.pi, P)).Edge()
    BRepLib.BuildCurves3d_s(edge, 1e-6)
    spine = BRepBuilderAPI_MakeWire(edge).Wire()
    poly = BRepBuilderAPI_MakePolygon()
    for r, z in [(r_base, zs - half_base), (r_tip, zs - half_tip), (r_tip, zs + half_tip), (r_base, zs + half_base)]:
        poly.Add(gp_Pnt(r, 0, z))
    poly.Close()
    pipe = BRepOffsetAPI_MakePipeShell(spine)
    pipe.SetMode(gp_Dir(0, 0, 1))                          # profile stays in a plane through the axis
    pipe.Add(poly.Wire(), False, False)
    pipe.Build()
    pipe.MakeSolid()
    return _solid(pipe.Shape())


def pitch_d(d, P):
    return d - 0.649519 * P


def minor_d(d, P):
    return d - 1.226869 * P


def _bodies(part, thread=None):
    out = [("part", part)]
    if thread is not None:
        out.append(("thread", thread))
    return out


# ---------------------------------------------------------------------------
# families
# ---------------------------------------------------------------------------

def threaded_shank(d, P, l, b, threads=True):
    """Shank z = 0 .. l: plain at d up to l - b, then the pitch cylinder with a
    45° end chamfer down to the minor diameter. Without thread turns the
    thread is drawn simplified, as a cylinder at the nominal diameter (the
    tasks' modelling rule), with the same end chamfer."""
    d2, d3 = pitch_d(d, P), minor_d(d, P)
    dt = d2 if threads else d
    c = (dt - d3) / 2
    zt = max(0.0, l - b)
    prof = [(0, 0)]
    prof += [(d / 2, 0), (d / 2, zt)] if zt > 0 else []
    prof += [(dt / 2, zt), (dt / 2, l - c), (d3 / 2, l), (0, l)]
    shank = revolve(prof)
    turns = thread_turns(d, P, zt, l - c) if threads else None
    return shank, turns


def screw(row, l, threads=True):
    d, P, k = row["d_nominal"], row["P_pitch"], row["k_head"]
    b = row.get("b_thread") or l
    shank, turns = threaded_shank(d, P, l, min(b, l), threads)
    if row["standard"] == "ISO 4762":
        dk = row.get("dk_head") or 1.5 * d
        head = revolve([(0, -k), (dk / 2 - 0.08 * k, -k), (dk / 2, -0.92 * k), (dk / 2, 0), (0, 0)])
        s = row.get("s_af") or 0.5 * d
        t = row.get("t_socket") or 0.5 * k
        rc = s / math.sqrt(3)
        sock = prism([(rc * math.cos(math.radians(60 * j)), rc * math.sin(math.radians(60 * j))) for j in range(6)],
                     -k - 1, -k + t)
        head = cut(head, sock)
    else:
        head = hexagon(row["s_af"], -k, 0, chamfer_top=False, chamfer_bottom=True)
    return _bodies(fuse(head, shank), turns)


def nut(row, threads=True):
    d, P, s, m = row["d_nominal"], row["P_pitch"], row["s_af"], row["m_height"]
    body = hexagon(s, 0, m, chamfer_top=True, chamfer_bottom=True)
    d2 = pitch_d(d, P)
    da = row.get("da_max") or 1.08 * d
    bore = revolve([(0, -1), (da / 2 + 1, -1), (da / 2 + 1, 0), (da / 2, 0), (d2 / 2, (da - d2) / 2),
                    (d2 / 2, m - (da - d2) / 2), (da / 2, m), (da / 2 + 1, m), (da / 2 + 1, m + 1), (0, m + 1)])
    body = cut(body, bore)
    turns = thread_turns(d, P, 0, m, internal=True) if threads else None
    return _bodies(body, turns)


def annulus(d1, d2, s):
    return revolve([(d1 / 2, 0), (d2 / 2, 0), (d2 / 2, s), (d1 / 2, s)])


def pin(row, l):
    d = row["d_nominal"]
    c = min(row.get("c_chamfer") or 0.1 * d, 0.3 * d)
    return _bodies(revolve([(0, 0), (d / 2 - c, 0), (d / 2, c), (d / 2, l - c), (d / 2 - c, l), (0, l)]))


def plug(row, threads=True):
    d, P = row["d_nominal"], row["P_pitch"]
    i = row["i_thread"]
    dc = row["d_collar"]
    c = row.get("c_collar") or 0.2 * i
    shank, turns = threaded_shank(d, P, i, i, threads)
    collar = cylinder(dc / 2, -c, 0)
    if row["standard"] == "DIN 908":
        k = row.get("k_head") or c
        head = cylinder(dc / 2, -k, 0)
        s = row.get("s_af") or 0.4 * d
        t = row.get("t_socket") or 0.6 * k
        rc = s / math.sqrt(3)
        head = cut(head, prism([(rc * math.cos(math.radians(60 * j)), rc * math.sin(math.radians(60 * j)))
                                for j in range(6)], -k - 1, -k + t))
    else:
        k = row.get("k_head") or 0.6 * d
        head = fuse(collar, hexagon(row.get("s_af") or 0.9 * dc, -c - k, -c, chamfer_bottom=True))
    return _bodies(fuse(head, shank), turns)


def revolve_path(path):
    """Solid of revolution about Z from a closed half profile of straight and
    circular pieces in (r, z): ("line", p1, p2) or ("arc", p1, p_mid, p2) -
    smooth surfaces where a polygon would give many conical bands."""
    from OCP.GC import GC_MakeArcOfCircle, GC_MakeSegment
    w = BRepBuilderAPI_MakeWire()
    for seg in path:
        pts = [gp_Pnt(r, 0, z) for r, z in seg[1:]]
        curve = GC_MakeSegment(*pts).Value() if seg[0] == "line" else GC_MakeArcOfCircle(*pts).Value()
        w.Add(BRepBuilderAPI_MakeEdge(curve).Edge())
    face = BRepBuilderAPI_MakeFace(w.Wire(), True).Face()
    return _solid(BRepPrimAPI_MakeRevol(face, Z, 2 * math.pi).Shape())


def grease_nipple(row, threads=True):
    """DIN 71412 form A cone nipple: threaded shank z = 0 .. l_thread; above
    the seating face (z < 0) the hexagon, a collar, the waisted neck the grease
    gun's coupler grips, and the bulbous head tapering to a flat top with the
    lubrication bore, the top at the table's overall length L from the shank
    end. The table gives only L1, SW and L: hexagon height, collar, neck and
    head are proportioned after a maker's photo (2026-10-19; head Ø5.5 unless
    the row gives d_head) - good enough to see and to judge the thread
    engagement and the hexagon."""
    d, P, l, s = row["d_nominal"], row["P_pitch"], row["l_thread"], row["s_af"]
    shank, turns = threaded_shank(d, P, l, l, threads)
    H = (row.get("l_total") or l + 9.5) - l                    # head top above the seating face
    rb = (row.get("d_head") or 5.5) / 2                       # head (bulb) radius
    rc = min(1.2 * rb, s / 2 - 0.2)                           # collar
    rw, rt = 0.75 * rb, 0.53 * rb                             # neck (waist), flat top
    k = 0.36 * H                                              # hexagon height
    h1 = k + 0.09 * H                                         # collar top
    h2 = h1 + (rc - 0.2 - rw)                                 # 45° down to the neck
    h3 = h2 + 0.09 * H                                        # neck top, the bulb starts
    hm = h3 + 0.4 * (H - h3)                                  # the bulb's widest point
    z = lambda h: -h
    head = revolve_path([
        ("line", (0, z(k - 0.1)), (rc, z(k - 0.1))),
        ("line", (rc, z(k - 0.1)), (rc, z(h1 - 0.2))),
        ("line", (rc, z(h1 - 0.2)), (rc - 0.2, z(h1))),
        ("line", (rc - 0.2, z(h1)), (rw, z(h2))),
        ("line", (rw, z(h2)), (rw, z(h3))),
        ("arc", (rw, z(h3)), (rb, z(hm)), (rt, z(H))),
        ("line", (rt, z(H)), (0, z(H))),
        ("line", (0, z(H)), (0, z(k - 0.1))),
    ])
    hole = cylinder(0.5, -H - 1, -H + 1.5)                    # lubrication bore in the flat top
    body = fuse(hexagon(s, -k, 0, chamfer_top=True), shank)
    return _bodies(cut(fuse(body, head), hole), turns)


def retaining_ring(row):
    """Installed ring: DIN 471 with its bore on the groove diameter d2, DIN 472
    with its outside on d2; eccentric section (widest at the back, opposite
    the opening), lugs at +X with their holes."""
    s, d2 = row["s_thickness"], row["d2_groove"]
    b = row.get("b_radial") or 0.1 * row["d1_nominal"]
    a = row.get("a_lug") or 1.6 * b
    d5 = row.get("d5_hole") or 0.4 * a
    shaft = row["standard"] == "DIN 471"
    ecc = 0.2 * b
    gap = max(0.3 * a, 0.08 * d2)                          # opening between the lugs
    lug_w = 1.1 * a
    if shaft:
        r_in = d2 / 2
        r_lug = (row.get("d4_clearance") or (d2 + 2 * a)) / 2     # lug height a from the bore
        r_lug = max(r_lug, r_in + b + 0.1 * a)
        ring = cylinder(r_in + b - ecc, 0, s, x=-ecc)       # width b at the back (-X), narrower at the lugs
        lugs = box(r_in * 0.8, -gap / 2 - lug_w, 0, r_lug, gap / 2 + lug_w, s)
        ring = fuse(ring, common(lugs, cylinder(r_lug, 0, s)))
        ring = cut(ring, cylinder(r_in, -1, s + 1))
        r_hole = (r_in + r_lug) / 2 + 0.1 * a
    else:
        r_out = d2 / 2
        r_lug = (row.get("d4_clearance") or (d2 - 2 * a)) / 2     # lug height a from the outside
        r_lug = min(r_lug, r_out - b - 0.1 * a)
        ring = cut(cylinder(r_out, 0, s), cylinder(r_out - b + ecc, -1, s + 1, x=ecc))
        lugs = box(r_lug, -gap / 2 - lug_w, 0, r_out * 1.0 - 0.3 * b, gap / 2 + lug_w, s)
        ring = fuse(ring, cut(lugs, cylinder(r_lug, -1, s + 1)))
        ring = common(ring, cylinder(r_out, -1, s + 1))
        r_hole = (r_lug + r_out - b) / 2
    ring = cut(ring, box(0, -gap / 2, -1, 2 * d2, gap / 2, s + 1))
    for side in (-1, 1):
        y = side * (gap / 2 + lug_w / 2)
        x = math.sqrt(max(r_hole ** 2 - y ** 2, 0.0))
        ring = cut(ring, cylinder(d5 / 2, -1, s + 1, x=x, y=y))
    return _bodies(ring)


def key(row, form, l):
    """Parallel key: length along +Z, bottom at y = 0, height along +Y; form A
    with round ends, B square."""
    b, h = row["b_width"], row["h_height"]
    if form == "A" and l > b:
        core = box(-b / 2, 0, b / 2, b / 2, h, l - b / 2)
        for zc in (b / 2, l - b / 2):
            end = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(0, 0, zc), gp_Dir(0, 1, 0)), b / 2, h).Shape()
            core = fuse(core, end)
        return _bodies(core)
    return _bodies(_solid(box(-b / 2, 0, 0, b / 2, h, l)))


def shaft_nut(row, threads=True):
    """KM lock nut: locating face at z = 0 (chamfered down to d1), four slots."""
    d, P, B = row["d_nominal"], row["P_pitch"], row["B_width"]
    D2 = row["d2_outside"]
    D1 = row.get("d1_face") or D2
    ch = max((D2 - D1) / 2, 0.0)
    d2 = pitch_d(d, P)
    prof = [(d2 / 2, 0), (D1 / 2, 0)] + ([(D2 / 2, ch)] if ch > 0 else []) + [(D2 / 2, B), (d2 / 2, B)]
    body = revolve(prof)
    bs, hs = row.get("b_slot"), row.get("h_slot")
    if bs and hs:
        for k in range(4):
            body = cut(body, turned(box(D2 / 2 - hs, -bs / 2, -1, D2 / 2 + 1, bs / 2, B + 1), 90 * k))
    turns = thread_turns(d, P, 0, B, internal=True) if threads else None
    return _bodies(body, turns)


def lock_washer(row):
    """MB lock washer, flat (tabs not bent): inner tab at +X, outer tabs around."""
    d, B, D2 = row["d_bore"], row["B_thickness"], row["d2_tabs"]
    D1 = row.get("d1_ring") or (d + D2) / 2
    ring = annulus(d, D1, B)
    bt = row.get("b_tab") or 0.12 * D2
    n = max(6, int(math.pi * D1 / (2.6 * bt)))
    rim = cylinder(D2 / 2, -1, B + 1)
    for k in range(n):
        tab = common(box(D1 / 2 - 0.5, -bt / 2, 0, D2 / 2 + 1, bt / 2, B), rim)
        ring = fuse(ring, turned(tab, 360.0 * (k + 0.5) / n))
    f = row.get("f_tab") or 0.12 * d
    M = row.get("M_tab")
    r_tip = (M - d / 2) if M else 0.85 * d / 2
    if r_tip < d / 2:
        ring = fuse(ring, box(r_tip, -f / 2, 0, d / 2 + 0.5, f / 2, B))
    return _bodies(ring)


def shaft_seal(row):
    """Radial shaft seal (elastomer-covered, one body): outer case on d2, web on
    the air side (z = b), sealing lip touching d1 near the oil side (z = 0);
    form AS with a dust lip on d1 at the air side."""
    R1, R2, b = row["d1_shaft"] / 2, row["d2_bore"] / 2, row["b_width"]
    H = R2 - R1
    if row["form"] == "AS":
        top = [(R2, 0), (R2, b), (R1 + 0.10 * H, b), (R1, 0.96 * b), (R1, 0.92 * b), (R1 + 0.28 * H, 0.84 * b)]
    else:
        top = [(R2, 0), (R2, b), (R1 + 0.30 * H, b), (R1 + 0.30 * H, 0.85 * b)]
    prof = top + [(R1, 0.30 * b), (R1, 0.22 * b), (R1 + 0.10 * H, 0.08 * b), (R1 + 0.22 * H, 0.10 * b),
                  (R1 + 0.45 * H, 0.70 * b), (R2 - 0.25 * H, 0.70 * b), (R2 - 0.25 * H, 0)]
    return _bodies(revolve(prof))


def o_ring(row):
    d1, d2 = row["d1_inner"], row["d2_section"]
    t = BRepPrimAPI_MakeTorus(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), d1 / 2 + d2 / 2, d2 / 2).Shape()
    return _bodies(_solid(t))


def build_part(res: dict, threads: bool = True) -> list[tuple[str, object]]:
    """[(body name, solid), ...] for a resolved designation (catalog.designation.resolve)."""
    fam, row, size = res["family"], res["row"], res.get("size", {})
    if fam == "screw":
        return screw(row, size["l"], threads)
    if fam == "nut":
        return nut(row, threads)
    if fam == "washer":
        return _bodies(annulus(row["d1_inner"], row["d2_outer"], row["h_thickness"]))
    if fam == "pin":
        return pin(row, size["l"])
    if fam == "plug":
        return plug(row, threads)
    if fam == "grease_nipple":
        return grease_nipple(row, threads)
    if fam == "sealing_ring":
        return _bodies(annulus(row["d1_inner"], row["d2_outer"], row["s_thickness"]))
    if fam == "retaining_ring":
        return retaining_ring(row)
    if fam == "shim":
        return _bodies(annulus(row["d1_inner"], row["d2_outer"], row["s_thickness"]))
    if fam == "key":
        return key(row, size["form"], size["l"])
    if fam == "shaft_nut":
        return shaft_nut(row, threads)
    if fam == "lock_washer":
        return lock_washer(row)
    if fam == "shaft_seal":
        return shaft_seal(row)
    if fam == "o_ring":
        return o_ring(row)
    raise ValueError(f"no geometry builder for part family {fam}")
