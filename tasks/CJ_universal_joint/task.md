# Design Task — Single Universal Joint between Two Supported Shafts

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of an angled drive with a single
universal (cardan) joint. On the left it shows the section in the vertical plane through both
shaft axes (the bend plane; X to the right, Z up), on the right the view along +X onto the
joint in the modeled position (+Y to the left), drawn twice as large. The numbers in the figure
are the position numbers of the parts list (Table 1). The sketch is not to scale; it shows the
function, not how the parts are shaped, fixed or secured. The bearing locations are drawn
alike, whatever type you choose.

## Function
A geared motor (not part of the task) drives an inclined conveyor screw (not part of the task)
through a single universal joint. The axes of the two shafts meet at the joint center at a bend
angle of 20°.
- The welded base frame (1) stands on the foundation and carries the two bearing housings
  (2.1, 2.2), which are bolted to it.
- The input shaft (3) runs in two rolling bearings in bearing housing 2.1. Its coupling end
  (-X) takes the motor coupling (not modeled); the input yoke (5) is fixed on its other end.
- The output shaft (4) runs in two rolling bearings in bearing housing 2.2. The output yoke (6)
  is fixed on its lower end; its upper end is the coupling end for the conveyor screw (not
  modeled).
- The cross (7) connects the two yokes. Its four trunnions run in the needle bushings
  (8.1 ... 8.4), which sit in the eyes of the yokes: two opposite trunnions in the two eyes of
  the input yoke, the other two in the two eyes of the output yoke. The cross pivots against
  each yoke about that yoke's pair of trunnions; together the two pivots let the output shaft
  follow the input shaft at the bend angle.
- A single joint turns the output shaft non-uniformly: at a constant input speed the output
  speed swings twice per revolution between n cos β and n / cos β. This is accepted for the
  conveyor screw.
- The motor may run in both directions.

## Notes
- **Bend angle.** The shaft axes fix the bend angle at 20°. The joint itself (yokes, cross,
  bushings, their securing parts, seals and lubrication fittings) must turn through full
  revolutions **without collision at any bend angle from 0° to 25°**, so that the same joint
  can be used in other installations. At the installed 20° nothing that turns may touch the
  bearing housings, the frame or any other stationary part.
- **Yokes.** Each yoke is **one piece with two closed eyes** (no split eyes, no bolted bearing
  caps). Each yoke is fixed on its shaft end with a parallel key DIN 6885 and secured axially.
- **Cross and needle bushings.** The cross is one piece with its four trunnions; the trunnions
  are the raceways of the needles (hardened and ground). Choose the needle bushings yourself
  (for example drawn cups with a closed end, or needle bearings with an own cup or cap). Each
  bushing is held in its eye so that it cannot move outward, the cross is centered between
  each pair of opposite bushings with a small axial end play (it must not be preloaded), and
  each bushing is **sealed against dirt** where the trunnion enters it.
- **Lubrication.** Grease: a grease nipple on the cross with channels to the four trunnions;
  the support bearings greased.
- **Support bearings.** Support each shaft in two rolling bearings in its bearing housing,
  statically determinate. Each housing is closed at both ends by covers with shaft seals
  where the shaft leaves it. Bearing types and sizes are your choice.
- Prove the design (see *Operating data*): the life and the static load safety of the needle
  bushings (they swivel by ±β once per revolution), the trunnions, the yoke ears, the keys,
  the shaft diameters and the life of the support bearings, which also carry the secondary
  moments the joint puts on the shafts at the bend angle.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | Base frame (welded) | – | S235JR |
| 2 | 2 | Bearing housing (2.1 input shaft, 2.2 output shaft) | – | S355J2 |
| 3 | 1 | Input shaft | – | C45+QT |
| 4 | 1 | Output shaft | – | C45+QT |
| 5 | 1 | Input yoke | – | 42CrMo4+QT |
| 6 | 1 | Output yoke | – | 42CrMo4+QT |
| 7 | 1 | Cross | – | 18CrNiMo7-6 |
| 8 | 4 | Needle bushing (8.1 ... 8.4) | – | – |
| … | … | … | … | … |

Every part that is not in this excerpt (support bearings, covers, shaft seals, bushing seals,
retaining rings or caps, keys, end plates, screws, washers, the grease nipple, …) is chosen by
you and named after its standard or its manufacturer's designation.

## Key dimensions
| Item | Value |
|---|---|
| Joint center | at the origin: the center of the cross, where the two shaft axes meet |
| Input shaft (3) | on the X axis; coupling end at -X: Ø30 k6, 55 mm long, parallel key DIN 6885 A 8 x 7, end face at x = -360 mm |
| Output shaft (4) | axis through the origin in the XZ plane, direction (cos 20°, 0, sin 20°) (rising towards +X); coupling end Ø30 k6, 55 mm long, key 8 x 7, end face 360 mm from the origin along the axis, at (338.29, 0, 123.13) mm |
| Bearing housings (2.1, 2.2) | their joint-side faces at least 125 mm from the origin, measured along their shaft |
| Joint | everything that turns with the joint within a radius of 80 mm about each shaft axis |
| Base frame (1) | foot plane z = -200 mm (underside of the frame), the frame within x = -400 ... +380 mm and y = -160 ... +160 mm; at least four holes Ø18 for M16 foundation bolts; the foot plane is the only mounting interface |

## Operating data
| Quantity | Value |
|---|---|
| nominal torque at the input shaft | T_N = 200 Nm, both directions of rotation |
| input speed | n = 300 1/min (P = 6.28 kW) |
| application factor | K_A = 1.5 |
| peak torque (start) | T_max = 400 Nm |
| bend angle | installed β = 20°; the joint rated for β_max = 25° |
| output speed at β = 20° | 281.9 ... 319.3 1/min (twice per revolution) |
| needle bushings | L_h10 ≥ 10 000 h at K_A T_N and β_max; static load safety s0 = C0 / P0 ≥ 2 at T_max and β_max |
| support bearings | L_h10 ≥ 10 000 h at K_A T_N and the installed β, including the secondary moments |
| shaft sizing | equivalent moment from T = K_A T_N and the secondary bending moment; fatigue strength σ_W = 0.5 R_m of the shaft material (C45+QT: 350 N/mm²); safety S = 3 against the allowable bending stress |
| lubrication | grease |

## Task
Design the complete angled drive with the universal joint and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin at the joint center (the center of the cross). X along the
  input shaft (3): +X from its coupling end towards the joint. Z points up, away from the
  foundation. The output shaft (4) lies in the XZ plane and rises towards +X at 20°: its axis
  runs through the origin in the direction (cos 20°, 0, sin 20°). The foot plane is
  z = -200 mm.
- **Every part is its own solid body**: frame, shafts, yokes, cross, bearing housings, covers,
  bearings, needle bushings, seals, shims, spacers, shaft nuts, retaining rings, keys, screws,
  grease nipple and every other part.
- **Name every body** with its position number and its name; standard parts and bought
  parts also with their full designation (for example `21 Rolling bearing FAG 6212`,
  `22 Retaining ring DIN 471 - 60x2`). Parts that occur several times carry an instance
  index (`7.1`, `7.2`). Parts that are not in Table 1 get position numbers above the
  highest number in Table 1.
- **Rolling bearings** are modelled with their catalogue boundary dimensions (bore, outside
  diameter, width; for tapered roller bearings also the cup and cone widths). Inner and
  outer ring may be one body; rolling elements are not modelled.
- **Threads** may be shown simplified as cylinders at their nominal diameter.
- **Needle bushings** are modeled like rolling bearings with their catalog boundary
  dimensions (bore = trunnion diameter, outside diameter, width); the needles are not modeled.
  They are named `8.1 Needle bushing` ... `8.4 Needle bushing` with their designation.
- **Modeled position.** The joint is modeled in the position in which the trunnion axis of the
  input yoke (5) is parallel to Y (its two eyes at +Y and -Y); the trunnion axis of the output
  yoke (6) then lies in the XZ plane, normal to the output shaft.
- **Cross.** The cross (7) is one body with its four trunnions; the grease nipple is a body of
  its own.
- **Bearing housings.** The two bearing housings are separate bodies `2.1 Bearing housing`
  (input shaft) and `2.2 Bearing housing` (output shaft).
