"""`view`: a picture of the assembly in a STEP file, rendered off-screen with VTK.

Parallel projection (an engineering view: sizes on screen are true to scale
across the image), every part in its own colour with its feature edges drawn,
the origin axes (X red, Y green, Z blue) and a small axis triad in the corner.
Options: only some parts, some parts see-through (ghost) or all (xray), a
section plane that cuts away everything on one side (the cut faces are solid,
like Fusion's section analysis), and the part names written on the parts.
Each call is independent: the camera is given in full every time."""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np

from .model import Model, QueryError, fmt_dir, fmt_pt
from .model import direction as _dir
from .model import point as _pt

ORIENTATIONS = {                       # the direction looked FROM
    "front": (0, -1, 0), "back": (0, 1, 0), "right": (1, 0, 0), "left": (-1, 0, 0),
    "top": (0, 0, 1), "bottom": (0, 0, -1),
    "iso": (1, -1, 1), "iso_back": (-1, 1, 1), "iso_below": (1, -1, -1),
}
PALETTE = [(0.42, 0.56, 0.75), (0.85, 0.55, 0.30), (0.45, 0.68, 0.45), (0.78, 0.40, 0.42),
           (0.62, 0.52, 0.76), (0.60, 0.48, 0.38), (0.84, 0.58, 0.72), (0.55, 0.55, 0.55),
           (0.74, 0.72, 0.36), (0.36, 0.70, 0.75), (0.30, 0.42, 0.62), (0.70, 0.62, 0.50)]
GHOST_OPACITY, XRAY_OPACITY = 0.12, 0.3
MAX_PARTS_LISTED = 60


def part_key(name: str) -> str:
    """A body's part: its name without ' (inner ring)' or ' [2]'."""
    return re.sub(r"\s*\[\d+\]$", "", name).split(" (")[0].strip()


def _color(key: str, keys: list[str]) -> tuple:
    return PALETTE[keys.index(key) % len(PALETTE)]


def _camera_dir(orientation, azimuth, elevation) -> np.ndarray:
    """Unit vector from the target to the camera."""
    if azimuth is not None or elevation is not None:
        az, el = math.radians(float(azimuth or 0.0)), math.radians(float(elevation or 0.0))
        return np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    o = (orientation or "iso").strip().lower()
    if o not in ORIENTATIONS:
        raise QueryError(f"orientation {orientation!r}: one of {', '.join(ORIENTATIONS)}")
    v = np.array(ORIENTATIONS[o], float)
    return v / np.linalg.norm(v)


def _section(spec) -> tuple[np.ndarray, np.ndarray]:
    """(point, normal) of a section: "x=50" / "-y=0" or {"point": [...], "normal": [...]}.
    The material on the side the normal points to is cut away."""
    if isinstance(spec, str):
        m = re.fullmatch(r"\s*([+-]?)\s*([xyz])\s*=\s*([-+0-9.eE]+)\s*", spec)
        if not m:
            raise QueryError(f"section {spec!r}: give e.g. \"x=50\" (cuts away x > 50), \"-z=10\" (cuts away "
                             "z < 10) or {\"point\": [x, y, z], \"normal\": [nx, ny, nz]}")
        n = np.zeros(3)
        n["xyz".index(m.group(2))] = -1.0 if m.group(1) == "-" else 1.0
        p = np.zeros(3)
        p["xyz".index(m.group(2))] = float(m.group(3))
        return p, n
    if isinstance(spec, dict) and "point" in spec and "normal" in spec:
        return _pt(spec["point"], "section point"), _dir(spec["normal"])
    raise QueryError("section: give e.g. \"x=50\" or {\"point\": [x, y, z], \"normal\": [nx, ny, nz]}")


def _cut(shape, p, n, size):
    """`shape` without what lies on the +n side of the plane through p."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
    nz = gp_Dir(*n)
    ref = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    x = np.cross(ref, n)
    x /= np.linalg.norm(x)
    y = np.cross(n, x)
    corner = p - size * x - size * y
    box = BRepPrimAPI_MakeBox(gp_Ax2(gp_Pnt(*corner), nz, gp_Dir(*x)), 2 * size, 2 * size, 2 * size).Shape()
    op = BRepAlgoAPI_Cut(shape, box)
    if not op.IsDone():
        return None
    return op.Shape()


def _mesh(shape):
    from .rays import tessellate
    V, F, _ = tessellate(shape)
    return np.asarray(V, float), np.asarray(F, int)


def _polydata(V, F):
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    pts = vtk.vtkPoints()
    pts.SetData(numpy_to_vtk(np.ascontiguousarray(V), deep=True))
    cells = np.hstack([np.full((len(F), 1), 3), F]).astype(np.int64).ravel()
    ca = vtk.vtkCellArray()
    ca.SetCells(len(F), numpy_to_vtkIdTypeArray(cells, deep=True))
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(ca)
    return pd


def _actors(pd, color, opacity):
    import vtk
    nrm = vtk.vtkPolyDataNormals()
    nrm.SetInputData(pd)
    nrm.SetFeatureAngle(35)
    nrm.SplittingOn()
    nrm.ConsistencyOn()
    m = vtk.vtkPolyDataMapper()
    m.SetInputConnection(nrm.GetOutputPort())
    a = vtk.vtkActor()
    a.SetMapper(m)
    pr = a.GetProperty()
    pr.SetColor(*color)
    pr.SetOpacity(opacity)
    pr.SetAmbient(0.25)
    pr.SetDiffuse(0.75)
    pr.SetSpecular(0.1)
    fe = vtk.vtkFeatureEdges()
    fe.SetInputData(pd)
    fe.BoundaryEdgesOff()
    fe.ManifoldEdgesOff()
    fe.NonManifoldEdgesOff()
    fe.FeatureEdgesOn()
    fe.SetFeatureAngle(35)
    em = vtk.vtkPolyDataMapper()
    em.SetInputConnection(fe.GetOutputPort())
    em.ScalarVisibilityOff()
    em.SetResolveCoincidentTopologyToPolygonOffset()
    e = vtk.vtkActor()
    e.SetMapper(em)
    e.GetProperty().SetColor(0.12, 0.12, 0.12)
    e.GetProperty().SetOpacity(min(1.0, opacity * 1.6) if opacity < 1 else 1.0)
    e.GetProperty().SetLineWidth(1.0)
    return [a, e]


def _axes(length):
    import vtk
    out = []
    for i, (c, lab) in enumerate((((0.85, 0.1, 0.1), "X"), ((0.1, 0.6, 0.1), "Y"), ((0.1, 0.25, 0.9), "Z"))):
        ls = vtk.vtkLineSource()
        tip = [0.0, 0.0, 0.0]
        tip[i] = length
        ls.SetPoint1(0, 0, 0)
        ls.SetPoint2(*tip)
        m = vtk.vtkPolyDataMapper()
        m.SetInputConnection(ls.GetOutputPort())
        a = vtk.vtkActor()
        a.SetMapper(m)
        a.GetProperty().SetColor(*c)
        a.GetProperty().SetLineWidth(2.5)
        out.append(a)
        t = vtk.vtkBillboardTextActor3D()
        t.SetInput(lab)
        t.SetPosition(*tip)
        t.GetTextProperty().SetColor(*c)
        t.GetTextProperty().SetFontSize(14)
        t.GetTextProperty().BoldOn()
        out.append(t)
    return out


def _label(text, pos):
    import vtk
    t = vtk.vtkBillboardTextActor3D()
    t.SetInput(text)
    t.SetPosition(*pos)
    tp = t.GetTextProperty()
    tp.SetFontSize(12)
    tp.SetColor(0.05, 0.05, 0.05)
    tp.SetBackgroundColor(1, 1, 1)
    tp.SetBackgroundOpacity(0.75)
    tp.SetJustificationToCentered()
    tp.SetVerticalJustificationToCentered()
    return t


def view(m: Model, out: str, orientation: str | None = None, azimuth: float | None = None,
         elevation: float | None = None, zoom: float = 1.0, look_at=None, parts=None, ghost=None,
         xray: bool = False, section=None, labels: bool = False, width: int = 1000, height: int = 750) -> dict:
    """Render the model to `out` (PNG). Returns {"text", "image"}."""
    import vtk
    shown = m.resolve(parts, "part") if parts else list(m.bodies)
    ghosts = set(b.idx for b in m.resolve(ghost, "part")) if ghost else set()
    keys = []
    for b in m.bodies:
        k = part_key(b.name)
        if k not in keys:
            keys.append(k)
    lo = np.min([b.bbox[:3] for b in shown], axis=0)
    hi = np.max([b.bbox[3:] for b in shown], axis=0)
    diag = float(np.linalg.norm(hi - lo)) or 1.0
    sec = _section(section) if section is not None else None
    if sec is not None and orientation is None and azimuth is None and elevation is None:
        cam = sec[1].copy()                                   # look at the cut face
    else:
        cam = _camera_dir(orientation, azimuth, elevation)

    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    vis_lo, vis_hi, drawn, cut_away, failed = [], [], [], 0, []
    for b in shown:
        shape = b.shape
        if sec is not None:
            shape = _cut(b.shape, sec[0], sec[1], diag * 2)
            if shape is None:
                failed.append(b)
                continue
            V, F = _mesh(shape)
            if len(F) == 0:
                cut_away += 1
                continue
        else:
            V, F = m.mesh(b)[:2]
            V, F = np.asarray(V, float), np.asarray(F, int)
        if len(F) == 0:
            continue
        op = GHOST_OPACITY if b.idx in ghosts else (XRAY_OPACITY if xray else 1.0)
        for a in _actors(_polydata(V, F), _color(part_key(b.name), keys), op):
            ren.AddActor(a)
        vis_lo.append(V.min(axis=0))
        vis_hi.append(V.max(axis=0))
        drawn.append(b)
    if not drawn:
        raise QueryError("nothing left to draw" + (" - the section cuts away every shown part" if sec is not None else ""))
    vlo, vhi = np.min(vis_lo, axis=0), np.max(vis_hi, axis=0)
    centre = _pt(look_at, "look_at") if look_at is not None else (vlo + vhi) / 2
    for a in _axes(0.18 * diag):
        ren.AddActor(a)
    if labels:
        done = set()
        for b in drawn:
            k = part_key(b.name)
            if k in done or b.idx in ghosts:
                continue
            done.add(k)
            pb = [x for x in drawn if part_key(x.name) == k]
            c = (np.min([x.bbox[:3] for x in pb], axis=0) + np.max([x.bbox[3:] for x in pb], axis=0)) / 2
            ren.AddActor(_label(k, c))

    # camera: parallel projection framing the drawn parts (or centred on look_at)
    up = np.array([0, 0, 1.0]) if abs(cam[2]) < 0.99 else np.array([0, 1.0, 0])
    c = ren.GetActiveCamera()
    c.ParallelProjectionOn()
    c.SetFocalPoint(*centre)
    c.SetPosition(*(centre + cam * diag * 4))
    c.SetViewUp(*up)
    c.OrthogonalizeViewUp()
    right = np.cross(-cam, np.array(c.GetViewUp()))
    right /= np.linalg.norm(right)
    vup = np.array(c.GetViewUp())
    corners = np.array([[x, y, z] for x in (vlo[0], vhi[0]) for y in (vlo[1], vhi[1]) for z in (vlo[2], vhi[2])])
    half_w = float(np.max(np.abs((corners - centre) @ right))) * 1.08 + 1e-6
    half_h = float(np.max(np.abs((corners - centre) @ vup))) * 1.08 + 1e-6
    zoom = float(zoom or 1.0)
    if zoom <= 0:
        raise QueryError("zoom must be > 0")
    scale = max(half_h, half_w * height / width) / zoom
    c.SetParallelScale(scale)
    ren.ResetCameraClippingRange()

    # the axis triad in the lower left corner, turned with the camera
    tri = vtk.vtkRenderer()
    tri.SetViewport(0.0, 0.0, 0.14, 0.14 * width / height)
    tri.SetLayer(1)
    tri.InteractiveOff()
    for a in _axes(1.0):
        tri.AddActor(a)
    tc = tri.GetActiveCamera()
    tc.SetFocalPoint(0, 0, 0)
    tc.SetPosition(*(cam * 5))
    tc.SetViewUp(*c.GetViewUp())
    tc.ParallelProjectionOn()
    tc.SetParallelScale(1.6)
    tri.ResetCameraClippingRange()

    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetNumberOfLayers(2)
    win.AddRenderer(ren)
    win.AddRenderer(tri)
    win.SetSize(int(width), int(height))
    win.SetMultiSamples(4)
    win.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(win)
    grab.ReadFrontBufferOff()
    grab.Update()
    png = vtk.vtkPNGWriter()
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    png.SetFileName(str(out))
    png.SetInputConnection(grab.GetOutputPort())
    png.Write()
    win.Finalize()

    mm_px = 2 * scale / height
    lines = [f"view from {fmt_dir(cam)} towards {fmt_pt(centre)}, parallel projection, "
             f"{width}x{height} px, 1 px = {mm_px:.3f} mm (the image spans {mm_px * width:.0f} x {mm_px * height:.0f} mm)"]
    if sec is not None:
        lines.append(f"section: cut away everything beyond the plane through {fmt_pt(sec[0])} with normal "
                     f"{fmt_dir(sec[1])}" + (f"; {cut_away} bod{'y' if cut_away == 1 else 'ies'} entirely cut away"
                                             if cut_away else "")
                     + (f"; could not be cut, left out: {', '.join(b.name for b in failed)}" if failed else ""))
    if ghost:
        lines.append(f"see-through: {', '.join(sorted({part_key(b.name) for b in m.bodies if b.idx in ghosts}))}")
    if xray:
        lines.append("x-ray: every part drawn see-through")
    lines.append(f"model: {len(m.bodies)} bodies in {len(keys)} parts, box {fmt_pt(np.min([b.bbox[:3] for b in m.bodies], axis=0))}"
                 f" .. {fmt_pt(np.max([b.bbox[3:] for b in m.bodies], axis=0))} mm; drawn: {len(drawn)} bodies")
    shown_keys = []
    for b in drawn:
        k = part_key(b.name)
        if k not in shown_keys:
            shown_keys.append(k)
    lines.append("parts drawn (colour order): " + "; ".join(shown_keys[:MAX_PARTS_LISTED])
                 + (f"; ... ({len(shown_keys)} in all)" if len(shown_keys) > MAX_PARTS_LISTED else ""))
    return {"text": "\n".join(lines), "image": str(out)}


STANDARD_VIEWS = ("iso", "front", "back", "left", "right", "top", "bottom")


def standard_views(step: str | Path, out_dir: str | Path, width: int = 1000, height: int = 750) -> list[str]:
    """The seven standard views of a hand-in as <out_dir>/<name>.png (a run's
    final/views/, shown on the results site)."""
    m = Model(step)
    out = []
    for name in STANDARD_VIEWS:
        p = Path(out_dir) / f"{name}.png"
        view(m, str(p), orientation=name, width=width, height=height)
        out.append(str(p))
    return out


if __name__ == "__main__":                     # python -m geoquery.render <step> <out dir>
    import sys
    print("\n".join(standard_views(sys.argv[1], sys.argv[2])))
