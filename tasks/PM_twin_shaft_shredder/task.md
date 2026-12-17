# Design Task — Twin-Shaft Shredder

## Overview
Figure 1 (`figure1_schematic.png`) shows the schematic of a twin-shaft shredder for plastic and
wood waste: a top view of the cutting chamber with both cutter stacks, the synchronizing gear pair
and the drive, and a view from +X of the cutter discs. The numbers in the figure are the position
numbers of the parts list (Table 1).

## Function
A geared motor (not part of the task) drives the drive shaft (1) through a flexible coupling at its
+X end. The material is fed from above (hopper, not part of the task) into the cutting chamber,
torn and cut between the two counter-rotating cutter stacks and falls out at the bottom.
- The drive shaft (1) and the driven shaft (2) are parallel. In the cutting chamber each is a
  **hexagon shaft** (across flats s = 90 mm) and carries a stack of ten **cutter discs** (3) with
  three hooks each alternating with ten **spacer rings** (4). Both shafts carry the same cutter disc
  and the same spacer ring. Cutters and spacer rings have a hexagon bore and are driven by the
  hexagon (form fit).
- The cutters of one shaft run between the cutters of the other (interleaved): every cutter of
  shaft 1 runs opposite a spacer ring of shaft 2 and the other way round.
- The synchronizing gear pair at the -X end, gear (1A) on the drive shaft and gear (2A) on the
  driven shaft, makes the driven shaft turn in the opposite sense and slower than the drive shaft
  (Table 2). In normal running the tops of the two stacks move towards each other and draw the
  material down into the gap between the shafts (Figure 1, view from +X). On a jam the drive
  reverses briefly.
- Each shaft runs in two rolling bearings in **bearing housings** (8) bolted to the outside of
  the two **side plates** (5). The side plates and the two **side walls** (6) form the cutting
  chamber, which is open at the top (hopper) and at the bottom (discharge).
- Each stack is **clamped axially** on its shaft (for example between a shaft shoulder and a shaft
  nut, or with clamping rings): the cutters and spacer rings must not move along the hexagon.
- Two **combs** (7), one per shaft, fixed between the side plates on the outer side of each shaft,
  reach with their fingers into the gaps between the cutters of their shaft, down to just above the
  spacer rings, and strip the material off the spacer rings.
- The synchronizing gears run in the **synchronizing housing** (9) at the -X end (oil bath).

## Notes
- **Interleaving clearances.** A cutter of one shaft runs between two cutters of the other with an
  axial running clearance of 0.5 mm on each side (cutter 20 mm, spacer ring 21 mm). The tip of
  every cutter runs 5 mm clear of the opposite spacer ring. The comb fingers keep 0.5 mm on each
  side to the cutters and 3 mm to the spacer rings. Keep these clearances in the model; the axial
  position of each stack must therefore be fixed at one place per shaft, and the axial play of
  that location must stay well below 0.5 mm.
- The cutting chamber frame (side plates 5, side walls 6) may be welded, bolted or both - your
  decision.
- **Indexing.** Neighboring cutters on a shaft are turned by 60° against each other on the hexagon,
  so that the hooks do not all bite at once.
- **Seals.** Seal the bearings against the cutting chamber (dust, chips, moisture) and against the
  outside, and seal the synchronizing housing (9) against oil leakage at every shaft passage. The
  drive shaft (1) leaves its bearing housing at +X towards the coupling; the +X end of the driven
  shaft (2) stays inside a closed bearing housing.
- Every shaft must be supported statically determinate. Bearing types, sizes and the arrangement
  are your decision.
- The bearing housings (8) and the synchronizing housing (9) are **castings**.
- Provide a suitable connection of the chamber frame (side plates 5 and side walls 6) to the stand
  (foundation, not modelled): bolts M16 through its lowest faces.
- Choose sufficient shaft diameters, materials, bearing spacings and shaft-hub connections for the
  operating data; the gears sit on round shaft ends outside the bearings at -X.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1  | 1  | Drive shaft (hexagon in the chamber) | – | 42CrMo4+QT |
| 1A | 1  | Synchronizing gear (fast) | – | 18CrNiMo7-6 |
| 2  | 1  | Driven shaft (hexagon in the chamber) | – | 42CrMo4+QT |
| 2A | 1  | Synchronizing gear (slow) | – | 18CrNiMo7-6 |
| 3  | 20 | Cutter disc | – | X153CrMoV12 |
| 4  | 20 | Spacer ring | – | 42CrMo4+QT |
| 5  | 2  | Side plate | – | S355J2 |
| 6  | 2  | Side wall | – | S355J2 |
| 7  | 2  | Comb | – | S355J2 |
| 8  | 4  | Bearing housing | – | EN-GJL-250 |
| 9  | 1  | Synchronizing housing | – | EN-GJL-250 |
| …  | …  | … | … | … |

Every part that is not in this excerpt (bearings, covers, seals, shaft nuts, clamping rings, keys,
retaining rings, screws, plugs, …) is chosen by you and named after its standard or its
manufacturer's designation. Cutters and spacer rings carry instance indices, counted on each shaft
from -X to +X: on the drive shaft (1) the cutters `3.1` … `3.10` and the spacer rings `4.1` …
`4.10`, on the driven shaft (2) the cutters `3.11` … `3.20` and the spacer rings `4.11` … `4.20`.

## Table 2: Gear data
Spur gears, module m_n = 5 mm, pressure angle 20°, no profile shift. d: pitch diameter, d_a: tip
diameter, b: face width (mm).

| Pos. | Gear | Data in the name | d | d_a | b | Mates with |
|------|------|------------------|---|-----|---|------------|
| 1A | Synchronizing gear (fast), on shaft 1 | `z = 39, m_n = 5` | 195 | 205 | 85 | 2A |
| 2A | Synchronizing gear (slow), on shaft 2 | `z = 47, m_n = 5` | 235 | 245 | 80 | 1A |

Ratio i = 47/39 = 1.2051.

## Key dimensions
| Item | Value |
|---|---|
| Center distance of the shafts (1) – (2) | a = 215 mm |
| Cutter discs (3) | tip diameter Ø260 mm over the three hooks, thickness 20 mm, hexagon bore for s = 90 mm |
| Spacer rings (4) | outside diameter Ø160 mm, width 21 mm, hexagon bore for s = 90 mm |
| Cutter mid-planes, shaft (1): 3.1 … 3.10 | x = −194.75, −153.75, −112.75, −71.75, −30.75, 10.25, 51.25, 92.25, 133.25, 174.25 mm |
| Cutter mid-planes, shaft (2): 3.11 … 3.20 | x = −174.25, −133.25, −92.25, −51.25, −10.25, 30.75, 71.75, 112.75, 153.75, 194.75 mm |
| Stacks (cutters and spacer rings) | shaft (1): x = −204.75 … 205.25 mm; shaft (2): x = −205.25 … 204.75 mm; clamping parts beyond these ends |
| Side plates (5) | 30 mm thick, inner faces at x = ±230 mm |
| Side walls (6) | inner faces at y = −160 mm and y = +375 mm |
| Mid-plane of the synchronizing gears (1A, 2A) | x = −400 mm; the synchronizing housing (9) stays within x ≥ −500 mm |
| Drive shaft end (1), coupling | Ø80 m6 × 170 mm (DIN 748), parallel keys DIN 6885-1; end face at x = +550 mm |
| Mounting face of the chamber frame (5, 6) on the stand | z = −200 mm; nothing reaches below it |
| Top faces of the chamber frame (hopper flange) | z = +200 mm |

## Operating data
| Quantity | Value |
|---|---|
| Geared motor output: P, n1, T1 | 7.5 kW, 25 1/min, 2864.8 Nm |
| Driven shaft (2): n2 | 20.745 1/min |
| Application factor | K_A = 1.75 |
| Required nominal bearing life | L_h10 = 20 000 h |
| Direction of rotation | normal running as in Figure 1; reversing on a jam (both senses) |
| External loads on the shaft end of (1) | torque only (flexible coupling) |
| Lubrication | synchronizing gears in an oil bath; bearings your choice |

Load cases (cutting forces act tangentially at the effective cutting radius r_eff = 107.5 mm, at
the top of the stack, against the motion of the hooks; both senses):

| Load case | Drive shaft (1) | Driven shaft (2) | Gear pair (1A/2A) |
|---|---|---|---|
| LC1 nominal (bearing life, P = K_A F) | half the power: resultant 13 325 N (1 332 N per cutter) | half the power: resultant 16 058 N (1 606 N per cutter) | transmits half the power, 1432.4 Nm on 1A |
| LC2 strength (shafts, hexagon, shaft-hub connections), K_A included | all the cutting on shaft 1: 46 636 N, on one cutter in the stack middle | – | – |
| LC3 strength, K_A included | – | all the cutting on shaft 2: 56 202 N, on one cutter in the stack middle | transmits the full power, 2864.8 Nm on 1A (x K_A) |

## Task
Design the complete shredder (cutting unit with drive-side interfaces) and build it as an assembly
in CAD.

## What to model
- **Coordinate system.** Origin on the axis of the drive shaft (1), in the mid-plane of the cutting
  chamber (halfway between the inner faces of the side plates). X along the shafts; the coupling
  end of the drive shaft points to +X, the synchronizing gears are at -X. The drive shaft (1) lies
  on the X axis, the driven shaft (2) parallel to it at y = +215 mm, z = 0. Z points up (feed from
  above), the mounting face is at z = −200 mm.
- **Every part is its own solid body**: shafts, gears, cutter discs, spacer rings, combs, side
  plates, side walls, bearing housings, synchronizing housing, covers, bearings, seals, shaft
  nuts, retaining rings, keys, screws, plugs and every other part.
- **Name every body** with its position number and its name; standard parts and bought
  parts also with their full designation (for example `21 Rolling bearing FAG 6212`,
  `22 Retaining ring DIN 471 - 60x2`). Parts that occur several times carry an instance
  index (`7.1`, `7.2`). Parts that are not in Table 1 get position numbers above the
  highest number in Table 1.
- **Gear data in the name.** Every gear also carries its gear data in its name, exactly as
  Table 2 gives it: number of teeth z and normal module m_n - for example `4A Gear z = 47, m_n
  = 3`. A pinion integral with its shaft carries its data in the shaft's name.
- **Gears** are modelled simplified, as in a drawing to DIN ISO 2203: no teeth. The toothed
  zone is a cylinder of the tip diameter d_a over the face width. Hubs, webs and rims are
  modelled as designed.
- **Rolling bearings** are modelled with their catalogue boundary dimensions (bore, outside
  diameter, width; for tapered roller bearings also the cup and cone widths). Inner and
  outer ring may be one body; rolling elements are not modelled.
- **Threads** may be shown simplified as cylinders at their nominal diameter.
- **Cutters and spacer rings** are modelled with their hexagon bores on the hexagon of the shaft
  (form fit, not round bores); the hooks of the cutters are modelled; every cutter, spacer ring and
  comb is its own body. Cutters and spacer rings carry the instance indices below Table 1 (shaft 1:
  `3.1` … `3.10`, `4.1` … `4.10`; shaft 2: `3.11` … `3.20`, `4.11` … `4.20`; each counted from -X).
