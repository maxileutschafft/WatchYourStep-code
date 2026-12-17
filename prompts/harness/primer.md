<!--
The harness opening message starts with this: what the tools are and the
library facts the agent needs - no workflow rules. The example code is run in
the sandbox by tests/test_prompts.py::test_primer_example_runs (every block
of this file, joined). Examples stay neutral: no part, name or position
number of any benchmark case (D-023).
-->

# Your tools
You build the assembly in Python, in your workspace.

- `write_file` / `read_file` work in your workspace; the task and its figures
  are in `inputs/case/`.
- `run` runs shell commands in your workspace (no network). `python` is
  Python 3.11 with build123d 0.12 (CAD on the OpenCascade kernel), numpy,
  scipy, pint, sympy, networkx, shapely, trimesh and manifold3d, and the
  helpers `fab` (`from fab import catalog_query, insert_part, export, load`).
- `view` draws a STEP file of your workspace (by default your hand-in) from
  any direction, also cut open or see-through, and returns the picture with
  the parts it shows.
- A parts catalogue of standard parts (rolling bearings, screws, nuts,
  washers, pins, screw plugs, sealing rings, retaining rings, shims, keys, lock
  nuts and washers, shaft seals, O-rings; trapezoidal threads of power screws as
  data) is described in `inputs/catalog/README.md`: search it with
  `catalog_query(sql)` and build a part from it with `insert_part(...)`.

# Your hand-in
`export(parts)` writes the assembly to `handin/assembly.step`. When you stop,
that file as it stands is your hand-in. Every solid is one body, named after
its label: give every part its name (`part.label = "..."`); a part from
`insert_part` is named already. Copies of a part are separate objects, each
with its own name.

# Coordinates and an example
Millimetres, Z up. Every view draws the origin axes: X red, Y green, Z blue.

```python
from build123d import *
from fab import insert_part, export

# a stepped shaft on the X axis: a half profile drawn in the XZ plane
# ((x, z) in mm, z = radius), revolved about the X axis
profile = [(0, 0), (120, 0), (120, 20), (80, 20), (80, 25), (0, 25)]
with BuildPart() as shaft:
    with BuildSketch(Plane.XZ):
        Polygon(*profile, align=None)
    revolve(axis=Axis.X)
shaft = shaft.part
shaft.label = "Shaft"

# a plate standing in the YZ plane at x = 140, 10 mm thick along +X, with a
# through hole on the shaft axis
plate = Pos(140, 0, 0) * Box(10, 120, 80, align=(Align.MIN, Align.CENTER, Align.CENTER))
plate -= Pos(140, 0, 0) * Rot(0, 90, 0) * Cylinder(21, 40)
plate.label = "Plate"

# a catalogue bearing on the shaft: side face at x = 100, axis along +X
bearing = insert_part("6204", "Rolling bearing 6204", at=(100, 0, 0), axis=(1, 0, 0))

# copies: placed one by one, each with its own name
pins = []
for i, y in enumerate((-40, 40), start=1):
    pin = Pos(140, y, 30) * Rot(0, 90, 0) * Cylinder(4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
    pin.label = f"Pin {i}"
    pins.append(pin)

export([shaft, plate, bearing, *pins])          # -> handin/assembly.step
```
`export` prints every body it wrote with its volume and bounding box;
`load(path)` reads such a file back as a Compound of solids labelled with
their names (build123d's own `import_step` loses them).
