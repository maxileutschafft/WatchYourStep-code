# Design Task — Hand Screw Press

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of a bench-mounted hand screw
press for pressing bushes and rolling bearings in and out. The view looks along +Y onto the
X-Z plane (X to the right, Z up); the ram is drawn in its retracted position. The numbers
in the figure are the position numbers of the parts list (Table 1). The sketch is not to
scale.

## Function
The operator turns the handwheel (5) by hand.
- The handwheel (5) is fixed on the top end of the lead screw (2); it can neither rotate
  nor move axially relative to the screw.
- The lead screw (2) is vertical and runs in the nut (3), which is fixed in the head of the
  C-frame (1). Turning the handwheel turns the screw **and** moves it along its axis
  (helical motion): turning it clockwise (seen from above) lowers the screw.
- The ram (4) is guided in a bore of the frame's lower boss and slides along Z without
  turning. The screw's lower end pushes it down through a **rolling thrust bearing**, so
  that the ram does not turn with the screw and the pressing force reaches the ram with
  little friction.
- The ram (4) is held axially on the screw's lower end: turned back, the screw lifts the
  ram.
- The pressing force flows from the ram (4) through the workpiece into the bed of the
  frame (1) and back through the frame's column and head into the nut (3).

## Notes
- The C-frame (1) is a **casting**: bed, column at -X and an upper arm with the head (nut
  seat) and the lower boss (ram guide). It is open towards +X, the operator's side.
- The nut (3) is a wear part: it carries the full pressing force into the frame head and
  must be secured there against turning and axial movement.
- Secure the ram (4) against turning; how is your choice.
- Provide an **end stop at the retracted end**: when the handwheel is turned back beyond
  the retracted position, the moving parts must run into a stop within 10 mm, before the
  screw leaves the nut or the ram leaves its guide. No stop is required at the lower end.
- The thread is **not given**: choose a single-start, right-hand trapezoidal thread (ISO
  2904), the nut length and the thrust bearing, and prove them for the operating data
  (core strength, buckling, flank pressure, self-locking, hand force).
- Grease lubrication; no oil space and no seals are required.
- The handwheel must clear the frame over the whole stroke.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | C-frame | – | EN-GJL-250 |
| 2 | 1 | Lead screw | – | C45+QT |
| 3 | 1 | Lead screw nut | – | CuSn7ZnPb |
| 4 | 1 | Ram | – | C45+QT |
| 5 | 1 | Handwheel (Ø 400, with handle) | – | EN-GJL-200 |
| … | … | … | – | … |

Every part that is not in this excerpt (bearings, caps, washers, retaining rings, keys,
pins, screws, …) is chosen by you and named after its standard or its manufacturer's
designation.

## Key dimensions
| Item | Value |
|---|---|
| Screw axis | vertical, the Z axis |
| Table surface (bed of the frame 1) | plane z = 0, under the ram |
| Ram (4) press face | flat, Ø 50 mm, normal to Z; z = +130 mm retracted, z = +30 mm at the end of the stroke |
| Stroke of the ram (4) | 100 mm along -Z |
| Throat | column of the C-frame at -X; clear distance from the screw axis to the column at least 160 mm |
| Handwheel (5) | radius 200 mm (Ø 400 mm), on the screw's top end above the frame head |
| End stop | at most 10 mm beyond the retracted position |
| Mounting | foot of the frame with at least two holes for bench bolts; the foot plane z = -60 mm is the only mounting interface |

## Operating data
| Quantity | Value |
|---|---|
| pressing force | F = 30 kN, axial, at any ram position of the stroke |
| hand force | at most 300 N at the handwheel radius 200 mm (one hand): drive torque at most 60 Nm at full pressing force, thread and thrust bearing friction included |
| self-locking | required at rest: under the pressing force the screw must not turn back by itself |
| thread friction (bronze nut, grease) | μ = 0.12 in motion, μ0 = 0.24 at rest |
| friction of a rolling thrust bearing | μ_B = 0.004 |
| allowable flank pressure of the nut thread | p_zul = 10 N/mm² (bronze nut, intermittent hand duty) |
| screw strength | C45+QT, R_e = 490 N/mm²; core (d3) under the axial force and the thread torque (von Mises): S_F ≥ 3 |
| buckling of the screw | free length from the middle of the nut to the screw's lower end, ram at the end of the stroke; l_K = l (both ends guided); S_K ≥ 3 (Euler) or ≥ 2 (Tetmajer) |
| rolling bearings | hand operation, slow: static safety s0 = C0 / P0 ≥ 2; no life requirement |
| lubrication | grease (thread and bearing) |

## Task
Design the complete press and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the screw axis in the table surface (top face of the
  bed). Z points up along the screw axis. The column of the C-frame lies at -X, the press
  is open towards +X. The underside of the frame foot lies in the plane z = -60 mm.
- **Every part is its own solid body**: frames, housings, screws, nuts, slides, guides,
  covers, bearings, seals, shims, spacers, shaft nuts, retaining rings, keys, screws,
  plugs and every other part.
- **Name every body** with its position number and its name; standard parts and bought
  parts also with their full designation (for example `21 Rolling bearing FAG 51206`,
  `22 Retaining ring DIN 471 - 30x1.5`). Parts that occur several times carry an instance
  index (`7.1`, `7.2`). Parts that are not in Table 1 get position numbers above the
  highest number in Table 1.
- **Thread data in the name.** The power screw and its nut each carry the thread
  designation of the screw pair in their names, single start and right-hand unless the
  task says otherwise (left-hand: `LH`) - for example `3 Lead screw Tr 36x6` and
  `4 Lead screw nut Tr 36x6`. A nut made in one piece with another part carries it in
  that part's name.
- **Power screw threads** are modelled simplified, as in a drawing: the screw as a
  cylinder of its nominal diameter d over its threaded length, the nut's thread as a
  bore of the same nominal diameter d over the length of the nut thread. Journals,
  collars and shoulders of the screw are modelled as designed.
- **Moving parts** are modelled in the position the task names (the case-specific
  bullets of this section); the validator moves them through their stroke from there.
- **Rolling bearings** are modelled with their catalogue boundary dimensions (bore, outside
  diameter, width or height; for tapered roller bearings also the cup and cone widths).
  Inner and outer ring (shaft and housing washer) may be one body; rolling elements are
  not modelled.
- **Fastener threads** may be shown simplified as cylinders at their nominal diameter.
- **Modelled position.** The ram (4) is modelled **retracted**: its press face at
  z = +130 mm. The lead screw (2) and the handwheel (5) stand in the matching position (the
  angle of the handwheel about Z is free). The validator moves the ram 100 mm down to
  z = +30 mm and turns the screw back beyond the retracted position to find the end stop.
- **Names of the screw pair** in this press: `2 Lead screw Tr d x P` and
  `3 Lead screw nut Tr d x P`, with the thread you chose.
