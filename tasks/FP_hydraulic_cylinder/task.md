# Design Task — Hydraulic Cylinder

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of a double-acting single-rod
hydraulic cylinder for 160 bar, mounted between two pins: a fixed eye on the cap end and an
eye on the rod end. The view looks along +Y onto the X-Z plane (X to the right, Z up); the
cylinder is drawn retracted. The numbers in the figure are the position numbers of the parts
list (Table 1); A and B are the two ports. The sketch is not to scale.

## Function
The cylinder pushes and pulls a load that is pinned to the rod eye (7); the cap end (5) is
pinned to the machine frame. Neither the pins nor the machine are part of the task.
- The cylinder tube (1) is closed by the cap end (5) at -X and by the cylinder head (4) at
  +X. The piston (3) divides it into two chambers: the cap-side chamber (port A in the cap
  end) and the rod-side chamber (port B in the head).
- Oil under pressure at port A pushes the piston (3) with the piston rod (2) out (+X, push
  force on the full piston area) while the rod-side chamber empties through port B; oil at
  port B pulls them back (-X, pull force on the annulus) while the cap side empties through
  port A. The maximum pressure acts in either chamber, so every part is loaded in **both
  directions**, alternately.
- The piston (3) is fastened on the piston rod (2). A piston seal separates the two
  chambers; guide rings on the piston guide it in the tube bore.
- The piston rod (2) leaves the cylinder through the head (4). There it is guided by the rod
  guide bush (6) and sealed by a rod seal against the pressure in the rod-side chamber and
  by a wiper against dirt from outside.
- The rod eye (7) is screwed onto the rod end. Piston, rod and rod eye may turn together
  about the cylinder axis; no anti-rotation is required.

## Notes
- **Joints of the cylinder body.** Head (4) and cap end (5) are joined to the tube (1)
  detachably - tie rods, bolted flanges or threads are your choice; no welding. The joints
  carry the pressure forces of both chambers and are sealed statically (O-rings).
- **Piston fastening.** The piston (3) is held on the rod (2) in both axial directions; its
  nut (or whatever holds it) is secured against loosening under the alternating load. The
  rod eye (7) is secured against loosening on the rod end in the same way.
- **Stroke and end stops.** The stroke is 400 mm exactly, limited mechanically by the piston
  meeting stop faces of the cap end at the retracted end and of the head at the extended
  end. No end-of-stroke cushioning is required. At both stroke ends the oil from the port
  must still reach the piston face, so that the piston can start from the stop.
- **Guidance.** At full extension the distance from the middle of the piston's guide rings
  to the middle of the rod guide bush (6) is at least the bore diameter.
- **Rod diameter** is not given: choose it from the ISO 3320 series and prove push force,
  pull force and buckling (operating data). Also prove the tube wall and the joints of the
  cylinder body for the maximum and the test pressure.
- The rod eye (7) must clear the head (4) when the rod turns about its axis.
- Seals and guide rings that are not in the parts catalog (piston seal, guide rings, rod
  seal, wiper) are named by their type and size or by a maker's designation.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | Cylinder tube | EN 10305-1 (honed tube) | E355+SR |
| 2 | 1 | Piston rod | – | C45+QT, hard chrome plated |
| 3 | 1 | Piston | – | C45 |
| 4 | 1 | Cylinder head | – | S355J2 |
| 5 | 1 | Cap end with eye | – | S355J2 |
| 6 | 1 | Rod guide bush | – | CuSn7ZnPb |
| 7 | 1 | Rod eye | – | C45 |
| … | … | … | – | … |

Every part that is not in this excerpt (piston nut, seals, guide rings, O-rings, tie rods,
screws, nuts, washers, pins, retaining rings, …) is chosen by you and named after its
standard or its manufacturer's designation.

## Key dimensions
| Item | Value |
|---|---|
| Cylinder axis | the X axis; the rod leaves the cylinder towards +X |
| Bore of the tube (1) | Ø 50 mm |
| Stroke | 400 mm |
| Pin-to-pin distance (eye centre of the cap end 5 to eye centre of the rod eye 7) | 650 mm retracted, 1050 mm extended |
| Eyes of the cap end (5) and the rod eye (7) | pin bore Ø 25 mm, axis parallel to Y, width along Y at most 32 mm |
| Ports A (cap end 5) and B (head 4) | G 1/2 to ISO 1179-1, on top (towards +Z) |
| Envelope | no part of the cylinder body further than 50 mm from the cylinder axis in Y and Z, except the port bosses (up to 60 mm towards +Z) |

## Operating data
| Quantity | Value |
|---|---|
| maximum operating pressure | p = 160 bar, in either chamber |
| test pressure | 1.5 p = 240 bar (common maker practice), static, in either chamber: tube, head, cap end and their joints without yielding |
| push force | at least 30 kN at 160 bar (port A) |
| pull force | at least 15 kN at 160 bar (port B) |
| pump flow | 12 l/min |
| buckling of the rod | the cylinder is pinned at both eyes (Euler case 2): l_K = pin-to-pin distance at full extension = 1050 mm, rod cross-section over the whole length; S_K ≥ 3.5 |
| piston rod | C45+QT, R_e = 490 N/mm², E = 210 000 N/mm² |
| cylinder tube | E355+SR, R_eH = 450 N/mm² |
| fluid | mineral hydraulic oil HLP 46, -20 ... +80 °C |
| piston speed | at most 0.25 m/s |

## Task
Design the complete cylinder and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin at the centre of the eye of the cap end (5): on the pin axis,
  in the cylinder's middle plane y = 0. The cylinder axis is the X axis; the rod leaves the
  cylinder towards +X. Both pin axes are parallel to Y. Z points up; the ports A and B face
  +Z.
- **Every part is its own solid body**: tube, piston rod, piston, cylinder head, cap end,
  guide bush, rod eye, seals, guide rings, O-rings, nuts, tie rods, screws, washers, retaining
  rings, plugs and every other part.
- **Name every body** with its position number and its name; standard parts and bought parts
  also with their full designation (for example `21 Hexagon nut ISO 4032 - M16`, `22 Retaining
  ring DIN 471 - 30x1.5`). Parts that occur several times carry an instance index (`7.1`,
  `7.2`). Parts that are not in Table 1 get position numbers above the highest number in Table
  1.
- **Threads** may be shown simplified as cylinders at their nominal diameter.
- **Seals and guide rings** (piston seal, guide rings, rod seal, wiper) are modelled in their
  installed shape: each fills its groove and touches the sliding surface without overlapping
  it. O-rings may be drawn with their round catalog cross-section.
- **Pins and the load** are not modelled; the eyes end with their pin bores.
- **Modelled position.** The cylinder is modelled **retracted**: the piston (3) against the
  stop of the cap end (5), the rod eye's pin axis at x = 650 mm, z = 0 and parallel to Y.
