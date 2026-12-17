# Design Task — Linear Axis with Lead Screw

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of a motor-driven linear axis
for a handling gantry. On the left it shows the top view, on the right a section through the
carriage seen from +X. The numbers in the figure are the position numbers of the parts list
(Table 1). The sketch is not to scale.

## Function
A servo motor with a holding brake (not part of the task) drives the lead screw (2) through
a flexible coupling at the screw's -X end.
- The lead screw (2) turns in two bearing locations: a **fixed bearing** in the fixed bearing
  block (5) at the motor end (-X) and a **floating bearing** in the floating bearing block (6)
  at the other end (+X).
- The lead screw nut (3), a bronze flange nut, is bolted to the carriage (4). When the screw
  turns, the nut and the carriage travel along X.
- The carriage (4) slides on two round guide shafts (8) in linear plain bushes. The guide
  shafts are held at both ends in shaft supports on the base plate (1). The guide shafts keep
  the carriage - and with it the nut - from turning.
- End-stop buffers (7) at both ends of the stroke stop the carriage if it overruns its stroke.
- The carriage carries the payload of the gantry on its top face.

## Notes
- The **thread** of the lead screw, the **length of the nut** and the **bearings** are your
  choice: size them for the operating data below (Maschinenelemente 1, Sect. 10.10).
- The fixed bearing locates the screw in **both axial directions**, with as little axial play
  as possible: the axis positions, and play there is lost motion whenever the thrust
  reverses. The floating bearing lets the screw change its length with temperature. All
  bearings are rolling bearings.
- A trapezoidal thread does not centre and must not carry transverse forces: the carriage is
  guided by the guide shafts alone, the nut only drives it.
- The carriage runs on **linear plain bushes** (your design: bushes pressed or held in the
  carriage); name them as bushes.
- The **end-stop buffers (7)** must stop the carriage at most 10 mm beyond each end of the
  stroke, before the nut or the carriage reaches a bearing block. They must not touch the
  carriage within the stroke.
- The base plate (1) is machined from steel plate; the bearing blocks (5, 6) and the shaft
  supports are bolted to it and located so that the screw axis and the guide shafts are
  parallel. There are no castings in this assembly.
- Grease lubrication (thread, bushes, bearings); no oil space and no oil seals are required.
- Self-locking of the screw is **not** required: the motor's holding brake holds the carriage
  at rest.
- The motor shaft end projects at -X; coupling and motor are not part of the task.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | Base plate | – | S235JR |
| 2 | 1 | Lead screw | – | C45+QT |
| 3 | 1 | Lead screw nut (flange nut) | – | CuSn7ZnPb |
| 4 | 1 | Carriage | – | EN AW-6082-T6 |
| 5 | 1 | Fixed bearing block | – | S235JR |
| 6 | 1 | Floating bearing block | – | S235JR |
| 7 | 2 | End-stop buffer (7.1 at -X, 7.2 at +X) | – | PUR elastomer |
| 8 | 2 | Guide shaft Ø20 h6 (8.1 at y = +70, 8.2 at y = -70) | – | Cf53, induction hardened |
| … | … | … | … | … |

Every part that is not in this excerpt (bearings, shaft supports, bushes, lock nuts, covers,
spacers, retaining rings, keys, screws, dowel pins, …) is chosen by you and named after its
standard or its manufacturer's designation.

## Key dimensions
| Item | Value |
|---|---|
| Lead screw (2) | on the X axis (y = 0, z = 0); motor end at -X |
| Fixed bearing block (5) | its inner face (towards the carriage) in the plane x = 0; the block lies at x < 0 |
| Floating bearing block (6) | its inner face in the plane x = +500; the block lies at x > 500 |
| Guide shafts (8) | Ø20 h6, parallel to X at y = +70 and y = -70, z = 0 (the height of the screw axis) |
| Carriage (4) | length 120 mm along X; its -X face at x = +40 at the -X end of the stroke and at x = +340 at the +X end |
| Stroke | 300 mm |
| Base plate (1) | top face z = -45 (screw axis 45 mm above it), thickness 20 mm: underside z = -65 |
| Mounting | the underside of the base plate (z = -65) with at least four through holes for bolting the axis to the gantry beam; the only mounting interface |
| Motor shaft end of the screw | cylindrical shaft end Ø12 k6 × 30 mm (DIN 748-1) with a parallel key DIN 6885 A 4 × 4 × 20, pointing to -X; it projects with its full length beyond the outermost part of block 5 |
| Payload interface | flat top face of the carriage with four tapped holes M6 |

## Operating data
| Quantity | Value |
|---|---|
| axial force on the carriage | F = 1.5 kN in either direction (process force plus acceleration), at any position of the stroke |
| carriage speed | v = 50 mm/s (the screw speed follows from your lead: n = v / P_h) |
| required bearing life | L_h10 = 10 000 h at F = 1.5 kN and v = 50 mm/s |
| duty | continuous handling cycles, motor-driven |
| payload incl. carriage | 25 kg |
| thread friction (bronze nut, grease) | μ = 0.12 in motion, μ0 = 0.24 at rest |
| friction of the rolling bearings | μ_B = 0.004 |
| allowable flank pressure of the nut thread | p_zul = 5 N/mm² (bronze nut, continuous duty) |
| screw strength | C45+QT, R_e = 490 N/mm²; core (d3) under the axial force and the drive torque (von Mises): S_F ≥ 3 |
| buckling of the screw | free length from the middle of the nut to the screw's -X end, carriage at the +X end of the stroke; l_K = l; S_K ≥ 3 (Euler) or ≥ 2 (Tetmajer) |
| self-locking | not required (motor holding brake) |
| shaft sizing (torque path coupling - nut) | equivalent moment M_V = 1.2 T (drive torque T); σ_W = 350 N/mm² (C45+QT); S = 3 against the allowable bending stress |
| lubrication | grease (thread, bushes, bearings) |

## Task
Design the complete linear axis and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the screw axis in the inner face of the fixed bearing
  block (5). X along the screw axis, +X towards the floating bearing block (6); the motor end
  of the screw points to -X. Z points up, away from the base plate. The guide shafts (8) lie
  at y = +70 and y = -70, z = 0; the top face of the base plate is z = -45, its underside
  z = -65.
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
- **Modelled position.** The carriage (4) with the nut (3) is modelled at the -X end of its
  stroke: the carriage's -X face at x = +40. The validator moves the carriage and the nut
  from there by 300 mm along +X and turns the screw accordingly; beyond both ends of the
  stroke the carriage must run into a buffer (7) within 10 mm.
- **Bushes and shaft supports** are separate bodies, named as such (for example
  `21.1 Linear plain bush ...`, `22.1 Shaft support ...`).
