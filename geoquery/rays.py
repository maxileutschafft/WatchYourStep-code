"""Tessellation and ray casting against triangle meshes (Moeller-Trumbore),
used by the query tools and the renderer."""
from __future__ import annotations

import numpy as np

from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS

DEFLECTION, ANGLE = 0.05, 0.15      # tessellation: chordal deviation (mm), angular deflection (rad)


# ---------------------------------------------------------------------------
# tessellation and rays
# ---------------------------------------------------------------------------

def tessellate(shape, deflection=DEFLECTION, angle=ANGLE, with_faces=False):
    """(vertices, triangles, vertex normals) of a solid: vertices merged across
    faces, normals averaged over every face at a vertex (outward). With
    with_faces, also the index of each triangle's B-rep face (the order of
    Body.faces)."""
    BRepTools.Clean_s(shape)            # the same mesh whatever was meshed before
    BRepMesh_IncrementalMesh(shape, deflection, False, angle, True)
    V, F, fid = [], [], []
    e = TopExp_Explorer(shape, TopAbs_FACE)
    nf = -1
    while e.More():
        nf += 1
        f = TopoDS.Face_s(e.Current())
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is not None:
            tr = loc.Transformation()
            off = len(V)
            for i in range(1, tri.NbNodes() + 1):
                p = tri.Node(i).Transformed(tr)
                V.append((p.X(), p.Y(), p.Z()))
            rev = f.Orientation() == TopAbs_REVERSED
            for i in range(1, tri.NbTriangles() + 1):
                a, b, c = tri.Triangle(i).Get()
                F.append((off + a - 1, off + c - 1, off + b - 1) if rev else (off + a - 1, off + b - 1, off + c - 1))
                fid.append(nf)
        e.Next()
    if not F:
        empty = (np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 3)))
        return empty + (np.zeros(0, int),) if with_faces else empty
    V, F = np.array(V, float), np.array(F, int)
    _, first, inv = np.unique(np.round(V / 1e-4).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    V, F = V[first], inv.reshape(-1)[F]
    tn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    tn /= np.maximum(np.linalg.norm(tn, axis=1)[:, None], 1e-12)
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], tn)
    N /= np.maximum(np.linalg.norm(N, axis=1)[:, None], 1e-12)
    return (V, F, N, np.array(fid, int)) if with_faces else (V, F, N)


def _mt(O, d, v0, e1, e2, p, inv, tmax):
    """Möller-Trumbore for every ray O against every triangle: t where the
    ray meets it (0 < t < tmax), inf elsewhere; rays x triangles."""
    s = O[:, None, :] - v0[None]
    u = (s * p[None]).sum(2) * inv[None]
    q = np.cross(s, e1[None])
    v = (q * d).sum(2) * inv[None]
    t = (q * e2[None]).sum(2) * inv[None]
    return np.where((u >= 0) & (u <= 1) & (v >= 0) & (u + v <= 1) & (t > 1e-6) & (t < tmax), t, np.inf)


GRID = 64                  # cells a side of the bucket grid across the ray direction
GRID_MIN = 2_000_000       # rays x triangles from which the grid pays off


def _ray_pairs(O, d, V, F):
    """The rays O along d and the triangles (V, F) in groups that can meet:
    all rays are parallel, so a triangle can only meet the rays whose origin
    falls into its shadow across d. The shadows are bucketed into a grid of
    at most GRID x GRID cells; a triangle whose shadow covers more than 64
    cells is tested against every ray. Yields (ray indices, triangle rows)."""
    E = basis(d)
    P = np.stack([O @ E[0], O @ E[1]], 1)
    T = V[F]
    t1, t2 = T @ E[0], T @ E[1]
    lo = np.stack([t1.min(1), t2.min(1)], 1)
    hi = np.stack([t1.max(1), t2.max(1)], 1)
    if len(O) * len(F) < GRID_MIN:
        yield np.arange(len(O)), np.arange(len(F))
        return
    g0 = np.minimum(P.min(0), lo.min(0)) - 1e-6
    h = max(float((np.maximum(P.max(0), hi.max(0)) - g0).max()) / GRID, 1e-3)
    c_lo = np.floor((lo - 1e-6 - g0) / h).astype(int)        # a hair wider: a ray on a shadow edge
    c_hi = np.floor((hi + 1e-6 - g0) / h).astype(int)
    n = (c_hi - c_lo + 1).prod(1)
    big = n > 64
    if big.any():
        yield np.arange(len(O)), np.nonzero(big)[0]
    small = np.nonzero(~big)[0]
    if not len(small):
        return
    nx = (c_hi[small, 0] - c_lo[small, 0] + 1)
    cnt = n[small]
    tri = np.repeat(small, cnt)
    k = np.arange(int(cnt.sum())) - np.repeat(np.cumsum(cnt) - cnt, cnt)
    cx = c_lo[tri, 0] + k % np.repeat(nx, cnt)
    cy = c_lo[tri, 1] + k // np.repeat(nx, cnt)
    W = GRID + 2
    tkey = cx * W + cy
    rc = np.floor((P - g0) / h).astype(int)
    rkey = rc[:, 0] * W + rc[:, 1]
    to, ro = np.argsort(tkey, kind="stable"), np.argsort(rkey, kind="stable")
    tk, rk = tkey[to], rkey[ro]
    keys = np.intersect1d(tk, rk)
    ta, tb = np.searchsorted(tk, keys, "left"), np.searchsorted(tk, keys, "right")
    ra, rb = np.searchsorted(rk, keys, "left"), np.searchsorted(rk, keys, "right")
    for a0, a1, b0, b1 in zip(ra, rb, ta, tb):
        yield ro[a0:a1], tri[to[b0:b1]]


def _prep(d, V, F):
    v0 = V[F[:, 0]]
    e1, e2 = V[F[:, 1]] - v0, V[F[:, 2]] - v0
    p = np.cross(d, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-12
    return ok, v0, e1, e2, p, np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)


def ray_hits(O, d, V, F, tmax=np.inf) -> bool:
    """Does any ray O + t d (0 < t < tmax) meet a triangle (Möller-Trumbore)?"""
    if len(O) == 0 or len(F) == 0:
        return False
    ok, v0, e1, e2, p, inv = _prep(d, V, F)
    for ri, ti in _ray_pairs(O, d, V, F):
        ti = ti[ok[ti]]
        if not len(ti) or not len(ri):
            continue
        for k in range(0, len(ri), 256):
            r = ri[k:k + 256]
            if np.isfinite(_mt(O[r], d, v0[ti], e1[ti], e2[ti], p[ti], inv[ti], tmax)).any():
                return True
    return False


def ray_first(O, d, V, F, tmax=np.inf):
    """The nearest hit of the rays O + t d (0 < t < tmax) on the triangles:
    (t, index of the ray), or None."""
    if len(O) == 0 or len(F) == 0:
        return None
    ok, v0, e1, e2, p, inv = _prep(d, V, F)
    best = None
    for ri, ti in _ray_pairs(O, d, V, F):
        ti = ti[ok[ti]]
        if not len(ti) or not len(ri):
            continue
        for k in range(0, len(ri), 256):
            r = ri[k:k + 256]
            t = _mt(O[r], d, v0[ti], e1[ti], e2[ti], p[ti], inv[ti], tmax if best is None else min(tmax, best[0]))
            i = np.unravel_index(np.argmin(t), t.shape)
            if np.isfinite(t[i]) and (best is None or t[i] < best[0]):
                best = (float(t[i]), int(r[i[0]]))
    return best


def basis(d):
    a = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(d, a)
    e1 /= np.linalg.norm(e1)
    return e1, np.cross(d, e1)


def cull(O, d, V, F, E, tmax=np.inf):
    """Rays from O along d and the triangles of (V, F), both culled to their
    common shadow (and to the reach tmax)."""
    e1, e2 = E
    P = np.stack([O @ e1, O @ e2], 1)
    T = V[F]
    t1, t2 = T @ e1, T @ e2
    lo = np.stack([t1.min(1), t2.min(1)], 1)
    hi = np.stack([t1.max(1), t2.max(1)], 1)
    plo, phi = P.min(0) - 0.01, P.max(0) + 0.01
    keep = (hi[:, 0] >= plo[0]) & (lo[:, 0] <= phi[0]) & (hi[:, 1] >= plo[1]) & (lo[:, 1] <= phi[1])
    keep &= (T @ d).max(1) > (O @ d).min() + 1e-6
    if np.isfinite(tmax):
        keep &= (T @ d).min(1) < (O @ d).max() + tmax
    if not keep.any():
        return None
    tlo, thi = lo[keep].min(0) - 0.01, hi[keep].max(0) + 0.01
    keepO = (P[:, 0] >= tlo[0]) & (P[:, 0] <= thi[0]) & (P[:, 1] >= tlo[1]) & (P[:, 1] <= thi[1])
    if not keepO.any():
        return None
    return np.nonzero(keepO)[0], F[keep]
