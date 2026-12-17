# Design Task — Slewing Bearing of a Pillar Jib Crane

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of a pillar jib crane as a
section in the vertical plane through the slewing axis and the arm (X to the right, along the
arm; Z up). The numbers in the figure are the position numbers of the parts list (Table 1).
The sketch is not to scale: the region around the pillar head is drawn enlarged. It shows the
function - which part turns on what, where the bearing locations are and where the forces
act - not how the parts are shaped, fixed or secured, and not the bearing types.

## Function
The crane serves a workshop bay: a hoist with its trolley (not part of the task) runs on the
lower flange of the arm and lifts loads within a circle of 3 m radius around the pillar.
- The pillar (1) stands on a concrete foundation. It is a welded part: a steel tube with a
  foot plate, held on the foundation by anchor bolts through the foot plate, and a head
  plate at its top.
- The pillar head pin (3) is bolted onto the head face of the pillar (1). It stands still.
- The jib (2) is a welded part: a vertical slewing tube that encloses the pin (3), and a
  horizontal I-beam arm welded to the slewing tube. The jib turns about the pin on **two
  bearing locations**, both on the pin (3): an **upper** one and a **lower** one at least
  500 mm below it.
- The **upper bearing location** carries the vertical forces of the jib in **both
  directions** (its weight and the load downwards, an uplift upwards) and a radial force; the
  **lower bearing location** carries radial force only.
- The load hangs at the arm far outside the slewing axis. Its tipping moment reaches the pin
  as a radial couple: the upper bearing location is pushed one way, the lower one the other
  way. From the pin, the forces and the moment go through its bolting into the pillar and
  through the foot plate and the anchor bolts into the foundation.
- The operator slews the jib by hand, pulling at the load: slowly, in either direction,
  through **360°** and any number of turns (no end stop).

## Notes
- Choose the **bearings** of both bearing locations yourself (type, size, how each ring is
  held) and prove their **static safety** for the load cases (*Operating data*). Size the pin
  (3) for the bending moment from the load cases.
- **Functions beyond the load cases:**
  - The jib is held **against lifting off** the pin: in every load case, with or without a
    load, and also when it is pushed upwards at the arm end (LC2). The upper bearing location
    is held axially in both directions on the pin and in the jib.
  - The jib **slews freely through 360°** about the pin, clear of the pillar, the pin and
    their fasteners.
  - The bearings are **grease-lubricated** and **covered** against dust and rain: a cap over
    the upper end of the slewing tube and a seal or cover at its lower end, where it meets
    the pin. These are not oil seals.
  - The jib can be **taken off** the pin and put on again without removing the pillar from
    its foundation.
- The pillar (1) and the jib (2) are welded parts: model each as one body (welds not
  modelled).

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | Pillar | – | S355J2 |
| 2 | 1 | Jib | – | S355J2 |
| 3 | 1 | Pillar head pin | – | 42CrMo4+QT |
| … | … | … | … | … |

Every part that is not in this excerpt (bearings, end plates, caps, covers, seals, spacers,
retaining rings, shaft nuts, screws, …) is chosen by you and named after its standard or its
manufacturer's designation.

## Key dimensions
| Item | Value |
|---|---|
| Slewing axis | the Z axis (x = 0, y = 0): pillar (1), pin (3) and the slewing tube of the jib (2) are coaxial on it |
| Foot plane | the underside of the foot plate of the pillar (1) is the plane z = 0 |
| Foot plate | within a square of 600 x 600 mm centred on the axis, edges parallel to X and Y; at least four through holes for anchor bolts M24 |
| Pillar (1) | steel tube, outside diameter 273 mm |
| Pillar head face | the top face of the pillar (1), on which the pin (3) is bolted: the plane z = 2400 |
| Bearing locations | both on the pin (3), above the head face; distance between their centres at least 500 mm |
| Arm | horizontal, along +X in the modelled position; the underside of its lower flange (the running face of the trolley) in the plane z = 2800; end face of the arm at x = 3150 |
| Load point | the point (3000, 0, 2800): reach r = 3000 mm, on the underside of the arm |
| Centre of gravity of the jib (2) | on the vertical line x = 1500, y = 0 (r = 1500 mm) |
| Height | no part higher than z = 3250 |

## Operating data
**Load cases** (forces on the jib (2), in N; points in mm in the coordinates of *What to
model*; the loads slew with the jib - they are given for the modelled position, arm along +X):

| Load case | Forces on the jib | Point of action | Slewing |
|---|---|---|---|
| LC1 rated load | load F = (0, 0, -10 000): 10 kN downwards (load with hoist and trolley) **and** jib weight G = (0, 0, -3 000): 3 kN downwards | F at the load point (3000, 0, 2800); G on the line x = 1500, y = 0 | by hand, slowly (at most 2 1/min), and standstill |
| LC2 uplift | F_up = (0, 0, +2 000): 2 kN upwards (the load swinging up or rebounding); the jib weight is **not** counted (it would hold the jib down) | at the load point (3000, 0, 2800) | standstill |

| Quantity | Value |
|---|---|
| slewing speed | by hand, at most 2 1/min |
| bearings | slewed slowly and loaded at standstill: static safety s0 = C0 / P0 ≥ 2 for every bearing in every load case; no life requirement |
| lubrication | grease |

## Task
Design the pillar head with the slewing bearing of the jib, the pillar and the jib, and build
the crane as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the slewing axis in the foot plane (underside of the foot
  plate). Z points up along the slewing axis; X points along the arm of the jib in the
  modelled position; Y completes a right-handed system. The pillar (1), the pin (3) and the
  slewing tube of the jib (2) are coaxial on the Z axis (x = 0, y = 0). The head face of the
  pillar lies in the plane z = 2400, the underside of the arm in the plane z = 2800.
- **Every part is its own solid body**: frames, brackets, housings, shafts, axles, hubs,
  rollers, covers, bearings, seals, shims, spacers, shaft nuts, retaining rings, keys,
  screws, plugs and every other part.
- **Name every body** with its position number and its name; standard parts and bought
  parts also with their full designation (for example `21 Rolling bearing FAG 6206-C`,
  `22 Retaining ring DIN 471 - 30x1.5`). Parts that occur several times carry an instance
  index (`7.1`, `7.2`). Parts that are not in Table 1 get position numbers above the
  highest number in Table 1.
- **Rolling bearings** are modelled with their catalogue boundary dimensions (bore, outside
  diameter, width or height; for tapered roller bearings also the cup and cone widths).
  Inner and outer ring (shaft and housing washer) may be one body; rolling elements are
  not modelled.
- **Ropes, belts and the load** are not modelled; the task gives where their forces act.
- **Fastener threads** may be shown simplified as cylinders at their nominal diameter.
- **Modelled position.** The jib (2) is modelled with its arm along **+X**. From there the
  validator turns the jib with everything fixed to it through a full revolution about the
  Z axis.
- **Hoist, trolley, foundation and anchor bolts** are not modelled; the foot plate has the
  holes for the anchor bolts.
