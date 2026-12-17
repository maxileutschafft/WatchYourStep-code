"""The geometric queries. Each takes the loaded Model and the caller's arguments
and returns plain text: what the geometry is, never whether it is right."""
from __future__ import annotations

import math

import numpy as np

from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt

from .rays import cull, basis, ray_first
from .geom import Body, bbox_gap, common_volume, min_distance

from .model import DELTA, Model, QueryError, fmt_dir, fmt_pt
from .model import direction as _dir
from .model import point as _pt

TOUCH = 1e-3            # mm: closer than this is touching
OVERLAP_MIN = 0.5       # mm^3: shared volume below this is reported as touching
MAX_LINES = 40


def _names(bodies) -> str:
    return ", ".join(b.name for b in bodies)


def _where(n, c) -> str:
    """A plane by its normal and offset: 'z = 130.0' for an axis normal."""
    for i, a in enumerate("xyz"):
        if abs(abs(n[i]) - 1) < 1e-6:
            return f"{a} = {c[i]:.2f}"
    return f"{float(np.dot(n, c)):.2f} along {fmt_dir(n)}"


# ---------------------------------------------------------------------------
# contacts
# ---------------------------------------------------------------------------

def _face_bbox(face):
    from OCP.BRepBndLib import BRepBndLib
    from OCP.Bnd import Bnd_Box
    box = Bnd_Box()
    BRepBndLib.Add_s(face, box)
    return box.Get()


def _boxes_near(x, y, g):
    return all(x[i] - g <= y[i + 3] and y[i] - g <= x[i + 3] for i in range(3))


def _plane_overlap(fa, fb, n, gap):
    """Area (mm^2), centre and extent of where two facing plane faces overlap,
    measured after moving B's face onto A's plane; None if they do not."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    from OCP.gp import gp_Trsf, gp_Vec
    tr = gp_Trsf()
    tr.SetTranslation(gp_Vec(*(-gap * n)))
    moved = BRepBuilderAPI_Transform(fb["face"], tr, True).Shape()
    op = BRepAlgoAPI_Common(fa["face"], moved)
    if not op.IsDone():
        return None
    g = GProp_GProps()
    BRepGProp.SurfaceProperties_s(op.Shape(), g)
    area = g.Mass()
    if area < 0.01:
        return None
    c = g.CentreOfMass()
    x = _face_bbox(op.Shape())
    cs = np.array([(a, b, c_) for a in (x[0], x[3]) for b in (x[1], x[4]) for c_ in (x[2], x[5])])
    e1, e2 = basis(n)
    return area, (c.X(), c.Y(), c.Z()), float(np.ptp(cs @ e1)), float(np.ptp(cs @ e2))


def _cyl_span(f, ax_p, ax_d, e1, e2):
    """A cylindrical face's extent along an axis (t0, t1) and its angular
    range about it (start, width) in the frame e1, e2, exactly from its
    parameter bounds."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.BRepTools import BRepTools
    s = BRepAdaptor_Surface(f["face"], True)
    u0, u1, v0, v1 = BRepTools.UVBounds_s(f["face"])
    ts = []
    for v in (v0, v1):
        q = s.Value(u0, v)
        ts.append(float((np.array([q.X(), q.Y(), q.Z()]) - ax_p) @ ax_d))
    if u1 - u0 >= 2 * math.pi - 1e-6:
        return min(ts), max(ts), 0.0, 2 * math.pi
    def ang(u):
        q = s.Value(u, v0)
        r = np.array([q.X(), q.Y(), q.Z()]) - ax_p
        return math.atan2(float(r @ e2), float(r @ e1))
    a0, am = ang(u0), ang((u0 + u1) / 2)
    width = u1 - u0
    # orientation of u about the axis in this frame
    sgn = 1 if (am - a0) % (2 * math.pi) < math.pi else -1
    start = a0 if sgn > 0 else (a0 - width)
    return min(ts), max(ts), start % (2 * math.pi), width


def _arcs_overlap(s1, w1, s2, w2) -> bool:
    if w1 >= 2 * math.pi - 1e-6 or w2 >= 2 * math.pi - 1e-6:
        return True
    for k in (-1, 0, 1):
        a, b = s2 + 2 * math.pi * k, s2 + w2 + 2 * math.pi * k
        if a < s1 + w1 - 1e-6 and s1 < b - 1e-6:
            return True
    return False


def _patch_lines(a: Body, b: Body, g: float) -> list[str]:
    """Faces of A that face faces of B within the gap g: planes with opposite
    normals, cylinders on one axis, cones with one apex."""
    from .geom import same_line
    out, seen, planes, cyls = [], set(), {}, {}
    for fa in a.faces:
        if fa["type"] not in ("plane", "cylinder", "cone"):
            continue
        ba = None
        for fb in b.faces:
            if fb["type"] != fa["type"]:
                continue
            ba = ba or _face_bbox(fa["face"])
            if not _boxes_near(ba, _face_bbox(fb["face"]), g + TOUCH):
                continue
            if fa["type"] == "plane":
                n = np.array(fa["normal"], float)
                gap = float(np.dot(n, np.subtract(fb["point"], fa["point"])))
                if not (float(np.dot(n, fb["normal"])) < -0.9999 and -TOUCH < gap < g + TOUCH):
                    continue
                ov = _plane_overlap(fa, fb, n, gap)
                if ov is None:
                    continue
                area, c, w, h = ov
                key = ("plane", tuple(np.round(n, 4)), round(float(np.dot(n, fa["point"])), 2), round(gap, 3))
                r = planes.setdefault(key, {"n": n, "at": fa["point"], "gap": gap, "area": 0.0, "c": np.zeros(3),
                                            "pts": []})
                r["area"] += area
                r["c"] += area * np.array(c)
                r["pts"].append(np.array(c))
            elif fa["type"] == "cylinder":
                ra, rb = fa["radius"], fb["radius"]
                if abs(ra - rb) > g + TOUCH or not same_line(fa["axis_point"], fa["axis_dir"], fb["axis_point"],
                                                              fb["axis_dir"], 0.01, 1e-4):
                    continue
                ax_p, ax_d = np.array(fa["axis_point"], float), np.array(fa["axis_dir"], float)
                e1, e2 = basis(ax_d)
                ta0, ta1, sa, wa = _cyl_span(fa, ax_p, ax_d, e1, e2)
                tb0, tb1, sb, wb = _cyl_span(fb, ax_p, ax_d, e1, e2)
                lo, hi = max(ta0, tb0), min(ta1, tb1)
                if hi - lo < 0.01 or not _arcs_overlap(sa, wa, sb, wb):
                    continue
                # A's face is convex (A inside) when its outward normal points away from the axis
                from .geom import face_normal
                from OCP.BRepAdaptor import BRepAdaptor_Surface
                from OCP.BRepTools import BRepTools
                u0, u1, v0, v1 = BRepTools.UVBounds_s(fa["face"])
                sq = BRepAdaptor_Surface(fa["face"], True).Value((u0 + u1) / 2, (v0 + v1) / 2)
                q = np.array([sq.X(), sq.Y(), sq.Z()])
                r = (q - ax_p) - float((q - ax_p) @ ax_d) * ax_d
                convex = float(r @ np.array(face_normal(fa["face"], tuple(q)))) > 0
                key = ("cyl", tuple(np.round(ax_d, 4)), round(ra, 3), round(rb, 3), convex)
                r = cyls.setdefault(key, {"lo": lo, "hi": hi, "full": False, "ax_p": ax_p, "ax_d": ax_d,
                                          "ra": ra, "rb": rb, "convex": convex})
                r["lo"], r["hi"] = min(r["lo"], lo), max(r["hi"], hi)
                r["arc"] = r.get("arc", 0.0) + min(wa, wb)
            else:
                if (np.linalg.norm(np.subtract(fa["apex"], fb["apex"])) > 0.05
                        or abs(fa["half_angle"] - fb["half_angle"]) > 1e-3
                        or abs(abs(float(np.dot(fa["axis_dir"], fb["axis_dir"]))) - 1) > 1e-6):
                    continue
                key = ("cone", tuple(np.round(fa["apex"], 2)), round(fa["half_angle"], 4))
                if key in seen:
                    continue
                seen.add(key)
                out.append(f"cone: half angle {math.degrees(fa['half_angle']):.2f}°, apex {fmt_pt(fa['apex'])}, "
                           f"axis {fmt_dir(fa['axis_dir'])}: a cone face of {a.name} on one of {b.name}")
    lines = []
    for r in planes.values():
        P = np.array(r["pts"])
        e1, e2 = basis(r["n"])
        lines.append((r["gap"], f"plane: the face of {a.name} with outward normal {fmt_dir(r['n'])} at "
                      f"{_where(r['n'], r['at'])} faces {b.name}, gap {max(r['gap'], 0.0):.2f} mm, "
                      f"overlap {r['area']:.0f} mm^2 around {fmt_pt(r['c'] / r['area'])}"))
    for r in cyls.values():
        inner, outer = (a, b) if r["convex"] else (b, a)
        ri, ro = (r["ra"], r["rb"]) if r["convex"] else (r["rb"], r["ra"])
        c = ro - ri
        fit = f"radial clearance {max(c, 0.0):.3f} mm" if c > -5e-4 else f"radial overlap {-c:.3f} mm"
        arc = "" if r["arc"] >= 2 * math.pi - 1e-3 else f", over {math.degrees(min(r['arc'], 2 * math.pi)):.0f}° of the circumference"
        lines.append((max(c, 0.0), f"cylinder: {inner.name} (Ø {2 * ri:.3f}) inside {outer.name} (Ø {2 * ro:.3f}), "
                      f"{fit}; axis through {fmt_pt(r['ax_p'] + r['lo'] * r['ax_d'])} along {fmt_dir(r['ax_d'])}, "
                      f"over {r['hi'] - r['lo']:.1f} mm{arc}"))
    return [x for _, x in sorted(lines, key=lambda t: t[0])] + out


def contacts(m: Model, part, max_gap: float = 0.5) -> str:
    A = m.resolve(part)
    others = [b for b in m.bodies if b not in A]
    max_gap = max(0.0, float(max_gap))
    rows = []
    for a in A:
        for b in others:
            if bbox_gap(a, b) > max_gap + 1e-6:
                continue
            d = min_distance(a, b)
            if not d <= max_gap + 1e-6:
                continue
            lines = _patch_lines(a, b, max_gap)
            vol = common_volume(a, b) if d < TOUCH else 0.0
            if vol == vol and vol > OVERLAP_MIN:
                lines.insert(0, f"shared volume {vol:.1f} mm^3 (the two bodies overlap)")
            elif vol != vol:
                lines.insert(0, "shared volume could not be measured")
            faced = any((" gap 0.00 mm" in x) or ("clearance 0.000" in x) or ("overlap" in x and "radial" in x)
                        or x.startswith("cone") for x in lines)
            if not lines or (d < TOUCH and not faced and not (vol == vol and vol > OVERLAP_MIN)):
                ext = BRepExtrema_DistShapeShape(a.shape, b.shape)
                q1 = ext.PointOnShape1(1) if ext.IsDone() and ext.NbSolution() else None
                at = f" near {fmt_pt((q1.X(), q1.Y(), q1.Z()))}" if q1 is not None else ""
                lines = ([f"touches along an edge or at a point{at}"] if d < TOUCH else [f"gap {d:.2f} mm{at}, "
                         "no facing surfaces"]) + lines
            rows.append((d, a, b, lines))
    rows.sort(key=lambda r: (r[0], r[2].name))
    head = f"contacts of {_names(A)} ({len(A)} bod{'y' if len(A) == 1 else 'ies'}), all bodies within {max_gap:g} mm"
    if not rows:
        return head + ": none."
    out = [head + ":"]
    for d, a, b, lines in rows:
        who = b.name if len(A) == 1 else f"{b.name} (with {a.name})"
        state = "touching" if d < TOUCH else f"{d:.2f} mm apart"
        out.append(f"- {who} - {state}")
        out += [f"    {x}" for x in lines]
    return "\n".join(out[:MAX_LINES * 3]) + ("\n..." if len(out) > MAX_LINES * 3 else "")


# ---------------------------------------------------------------------------
# moving parts along a line
# ---------------------------------------------------------------------------

def _moving(m: Model, parts, ignore):
    M = m.resolve(parts)
    skip = m.resolve(ignore, "ignored part") if ignore else []
    S = [b for b in m.bodies if b not in M and b not in skip]
    return M, S


def _at_rest(M, S):
    """Static bodies that already share volume with a moving one: left out of
    the motion tests (they would block at once), reported."""
    out = {}
    for b in S:
        for a in M:
            if bbox_gap(a, b) > 1e-6 or min_distance(a, b) > TOUCH:
                continue
            v = common_volume(a, b)
            if v == v and v > OVERLAP_MIN:
                out[b.idx] = (b, v, a)
                break
    return out


def _joined(m: Model, bodies):
    Vs, Fs, Ns, Os, off = [], [], [], [], 0
    for b in bodies:
        V, F, N, O = m.mesh(b)
        Vs.append(V)
        Fs.append(F + off)
        Ns.append(N)
        Os.append(O)
        off += len(V)
    if not Vs:
        z = np.zeros((0, 3))
        return z, np.zeros((0, 3), int), z, z
    return np.vstack(Vs), np.vstack(Fs), np.vstack(Ns), np.vstack(Os)


def _shadow_ok(boxes_m, box_s, d, E, reach):
    """Can the box of a static body lie in the path of the moving boxes?"""
    def corners(b):
        return np.array([(x, y, z) for x in (b[0], b[3]) for y in (b[1], b[4]) for z in (b[2], b[5])])
    cm = np.vstack([corners(b) for b in boxes_m])
    cs = corners(box_s)
    for e in E:
        if (cs @ e).max() < (cm @ e).min() - 0.01 or (cs @ e).min() > (cm @ e).max() + 0.01:
            return False
    if (cs @ d).max() < (cm @ d).min() - 0.01:
        return False
    return not (np.isfinite(reach) and (cs @ d).min() > (cm @ d).max() + reach + 0.01)


def _first_hit(m, Mj, b, d, E, reach):
    """Distance the moving set travels along d before it meets b (or None),
    and where."""
    VM, FM, NM, OM = Mj
    Vb, Fb, Nb, Ob = m.mesh(b)
    best = None
    lim = reach + DELTA if np.isfinite(reach) else np.inf
    c = cull(OM, d, Vb, Fb, E, lim)
    if c is not None:
        h = ray_first(OM[c[0]], d, Vb, c[1], lim)
        if h:
            i = c[0][h[1]]
            s = h[0] - DELTA * float(NM[i] @ d)
            best = (max(0.0, s), OM[i] + h[0] * d)
    c = cull(Ob, -d, VM, FM, E, lim)
    if c is not None:
        h = ray_first(Ob[c[0]], -d, VM, c[1], lim)
        if h:
            i = c[0][h[1]]
            s = h[0] - DELTA * float(Nb[i] @ -d)
            if best is None or s < best[0]:
                best = (max(0.0, s), Ob[i] + DELTA * Nb[i])
    if best is None or (np.isfinite(reach) and best[0] > reach):
        return None
    return best


def move_test(m: Model, parts, direction, distance=None, ignore=None) -> str:
    M, S = _moving(m, parts, ignore)
    d = _dir(direction)
    reach = float(distance) if distance not in (None, "", 0) else np.inf
    if reach <= 0:
        raise QueryError("distance: a positive length in mm, or leave it out for 'as far as the model goes'")
    rest = _at_rest(M, S)
    E = basis(d)
    Mj = _joined(m, M)
    boxes = [a.bbox for a in M]
    hits = []
    for b in S:
        if b.idx in rest or not _shadow_ok(boxes, b.bbox, d, E, reach):
            continue
        h = _first_hit(m, Mj, b, d, E, reach)
        if h:
            hits.append((h[0], b, h[1]))
    hits.sort(key=lambda x: x[0])
    span = f"{reach:g} mm" if np.isfinite(reach) else "as far as the model goes"
    out = [f"moving {_names(M)} along {fmt_dir(d)} ({span}), everything else standing:"]
    if not hits:
        out.append("- nothing in the way.")
    for s, b, p in hits[:12]:
        out.append(f"- meets {b.name} after {s:.1f} mm, first at about {fmt_pt(p)}")
    if len(hits) > 12:
        out.append(f"- ... and {len(hits) - 12} more further on")
    if rest:
        out.append("not tested, they already share volume with the moving parts: "
                   + "; ".join(f"{b.name} ({v:.0f} mm^3 with {a.name})" for b, v, a in rest.values()))
    out.append("(distances measured on a fine mesh, to about 0.1 mm)")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# straight ways out
# ---------------------------------------------------------------------------

def _axes(M, limit=6):
    groups = []
    for a in M:
        for f in a.faces:
            if f["type"] not in ("cylinder", "cone"):
                continue
            u = np.array(f["axis_dir"], float)
            for g in groups:
                if abs(float(g[0] @ u)) > math.cos(math.radians(1)):
                    g[1] += f["area"]
                    break
            else:
                groups.append([u, f["area"]])
    groups.sort(key=lambda g: -g[1])
    return [g[0] for g in groups[:limit]]


def removal_directions(m: Model, parts, ignore=None, directions=None) -> str:
    M, S = _moving(m, parts, ignore)
    cands = []

    def add(v, why):
        v = v / np.linalg.norm(v)
        for c in cands:
            if float(c[0] @ v) > math.cos(math.radians(0.5)):
                return
        cands.append((v, why))

    for i in range(3):
        for s in (1, -1):
            v = np.zeros(3)
            v[i] = s
            add(v, "model axis")
    for u in _axes(M):
        add(u, "axis of a round face of the part")
        add(-u, "axis of a round face of the part")
    for x in directions or []:
        add(_dir(x), "asked")
    rest = _at_rest(M, S)
    Mj = _joined(m, M)
    VM, FM, NM, OM = Mj
    boxes = [a.bbox for a in M]
    free, blocked = [], []
    for v, why in cands:
        E = basis(v)
        by = []
        for b in S:
            if b.idx in rest or not _shadow_ok(boxes, b.bbox, v, E, np.inf):
                continue
            h = _first_hit(m, Mj, b, v, E, np.inf)
            if h:
                by.append((h[0], b))
        by.sort(key=lambda x: x[0])
        (blocked if by else free).append((v, why, by))
    out = [f"straight ways out for {_names(M)}, everything else standing:"]
    out.append("free: " + ("; ".join(f"{fmt_dir(v)} ({why})" for v, why, _ in free) if free else "none of the "
                           f"{len(cands)} directions tried"))
    for v, why, by in blocked:
        more = f"; and {len(by) - 6} more further on" if len(by) > 6 else ""
        out.append(f"blocked {fmt_dir(v)} ({why}): " + "; ".join(f"{b.name} after {s_:.1f} mm" for s_, b in by[:6])
                   + more)
    if rest:
        out.append("not tested, they already share volume with the moving parts: "
                   + "; ".join(f"{b.name} ({v:.0f} mm^3 with {a.name})" for b, v, a in rest.values()))
    out.append("(tried: the model axes, the axes of the part's round faces and the directions asked; "
               "a straight line all the way out)")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# room for a tool
# ---------------------------------------------------------------------------

def tool_access(m: Model, point, direction, diameter, length, ignore=None) -> str:
    p, d = _pt(point), _dir(direction)
    dia, L = float(diameter), float(length)
    if dia <= 0 or L <= 0:
        raise QueryError("diameter and length: positive lengths in mm")
    skip = m.resolve(ignore, "ignored part") if ignore else []
    cyl = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*p), gp_Dir(*d)), dia / 2, L).Shape()
    tool = Body(-1, "tool", cyl)
    found, unknown = [], []
    for b in m.bodies:
        if b in skip or bbox_gap(tool, b) > 1e-6:
            continue
        v = common_volume(tool, b)
        if v != v:
            unknown.append(b)
            continue
        if v <= 0.01:
            continue
        from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
        from OCP.BRepBndLib import BRepBndLib
        from OCP.Bnd import Bnd_Box
        box = Bnd_Box()
        BRepBndLib.Add_s(BRepAlgoAPI_Common(cyl, b.shape).Shape(), box)
        x = box.Get()
        cs = np.array([(a, bb, c) for a in (x[0], x[3]) for bb in (x[1], x[4]) for c in (x[2], x[5])])
        s = max(0.0, float(((cs - p) @ d).min()))
        found.append((s, b, v))
    found.sort(key=lambda r: r[0])
    out = [f"a cylinder Ø {dia:g} mm, {L:g} mm long, from {fmt_pt(p)} along {fmt_dir(d)}:"]
    if not found:
        out.append("- free: no body inside it" + (f" (not counting {_names(skip)})" if skip else "") + ".")
    for s, b, v in found[:12]:
        out.append(f"- {b.name} inside it from about {s:.1f} mm along the axis ({v:.0f} mm^3 inside)")
    if unknown:
        out.append("could not be measured: " + _names(unknown))
    return "\n".join(out)


# ---------------------------------------------------------------------------
# interference and minimum distance (Fusion's Inspect > Interference / Measure)
# ---------------------------------------------------------------------------

def _overlap_region(a: Body, b: Body):
    """(centre, box min, box max) of the volume two bodies share, or None."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    from OCP.BRepBndLib import BRepBndLib
    from OCP.Bnd import Bnd_Box
    op = BRepAlgoAPI_Common(a.shape, b.shape)
    if not op.IsDone():
        return None
    r = op.Shape()
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(r, g)
    box = Bnd_Box()
    BRepBndLib.Add_s(r, box)
    if box.IsVoid() or g.Mass() <= 0:
        return None
    x = box.Get()
    c = g.CentreOfMass()
    return np.array([c.X(), c.Y(), c.Z()]), np.array(x[:3]), np.array(x[3:])


def interference(m: Model, parts=None, include_touching: bool = False) -> str:
    """Every pair of bodies that share volume (or, with include_touching, also
    touch), among all bodies or between `parts` and the rest."""
    A = m.resolve(parts) if parts else list(m.bodies)
    inA = {b.idx for b in A}
    rows, touch, unknown = [], [], []
    for a in A:
        for b in m.bodies:
            if b.idx == a.idx or (b.idx in inA and b.idx < a.idx):
                continue
            if bbox_gap(a, b) > TOUCH:
                continue
            vol = common_volume(a, b)
            if vol != vol:
                unknown.append((a, b))
            elif vol > OVERLAP_MIN:
                rows.append((vol, a, b))
            elif include_touching and min_distance(a, b) < TOUCH:
                touch.append((a, b))
    rows.sort(key=lambda r: -r[0])
    scope = f"{_names(A)} against every other body" if parts else f"all {len(m.bodies)} bodies"
    out = [f"interference of {scope}: {len(rows)} pair(s) sharing volume"
           + (f", {len(touch)} pair(s) touching" if include_touching else "")]
    for vol, a, b in rows[:MAX_LINES]:
        reg = _overlap_region(a, b)
        where = (f" around {fmt_pt(reg[0])}, within {fmt_pt(reg[1])} .. {fmt_pt(reg[2])}" if reg else "")
        out.append(f"- {a.name} / {b.name}: {vol:.1f} mm^3 shared{where}")
    if len(rows) > MAX_LINES:
        out.append(f"... {len(rows) - MAX_LINES} more pairs")
    if include_touching:
        for a, b in touch[:MAX_LINES]:
            out.append(f"- {a.name} / {b.name}: touching (no shared volume)")
        if len(touch) > MAX_LINES:
            out.append(f"... {len(touch) - MAX_LINES} more touching pairs")
    if unknown:
        out.append("could not be measured: " + "; ".join(f"{a.name} / {b.name}" for a, b in unknown[:12]))
    return "\n".join(out)


def measure(m: Model, a, b) -> str:
    """The minimum distance between two parts (or sets of parts) and the two
    closest points."""
    A, B = m.resolve(a, "part a"), m.resolve(b, "part b")
    if {x.idx for x in A} & {x.idx for x in B}:
        raise QueryError("a and b name the same body - give two different parts")
    best = None
    for x in A:
        for y in B:
            ext = BRepExtrema_DistShapeShape(x.shape, y.shape)
            if not ext.IsDone() or ext.NbSolution() == 0:
                continue
            if best is None or ext.Value() < best[0]:
                p, q = ext.PointOnShape1(1), ext.PointOnShape2(1)
                best = (ext.Value(), x, y, np.array([p.X(), p.Y(), p.Z()]), np.array([q.X(), q.Y(), q.Z()]))
    if best is None:
        return "measure: the distance could not be computed"
    d, x, y, p, q = best
    if d < TOUCH:
        vol = common_volume(x, y)
        state = (f"they share {vol:.1f} mm^3 of volume" if vol == vol and vol > OVERLAP_MIN else "they touch")
        return f"minimum distance 0 between {x.name} and {y.name}: {state}, e.g. at {fmt_pt(p)}"
    v = q - p
    return (f"minimum distance {d:.3f} mm between {x.name} at {fmt_pt(p)} and {y.name} at {fmt_pt(q)}; "
            f"from the first to the second: ({v[0]:.3f}, {v[1]:.3f}, {v[2]:.3f}) mm")


TOOLS = {"contacts": contacts, "move_test": move_test, "removal_directions": removal_directions,
         "tool_access": tool_access, "interference": interference, "measure": measure}
