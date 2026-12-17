# Design Task — Coaxial Helical Gearbox

## Overview
Figure 1 (`figure1_schematic.png`) shows the schematic of a two-stage coaxial (reverted)
helical gearbox: on the left a top view onto the horizontal plane through the shaft axes
(cover removed), on the right a view from the output end (+X) with the foot mounting. The
numbers in the figure are the position numbers of the parts list (Table 1). The pinions 1A
and 2B are integral with their shafts 1 and 2 and therefore carry no balloon of their own.

## Function
The gearbox is driven by an electric motor (not shown) through a flexible coupling on the
input shaft (1). It drives a machine through a coupling on the output shaft (3).
- The input shaft (1) carries the helical pinion 1A, integral with the shaft. Pinion 1A
  meshes with the gear 2A on the intermediate shaft (2) (stage 1).
- The gear 2A is connected to the intermediate shaft (2) so that it can neither rotate nor
  move axially relative to it. The intermediate shaft (2) carries the helical pinion 2B,
  integral with the shaft.
- Pinion 2B meshes with the gear 3A on the output shaft (3) (stage 2). The gear 3A is
  connected to the output shaft (3) so that it can neither rotate nor move axially relative
  to it.
- The input shaft (1) and the output shaft (3) lie on one common axis. Both stages have the
  same centre distance.
- The inner end of the input shaft (1) is supported in a bore of the inner end of the
  output shaft (3) (pilot bearing). The input shaft therefore has one bearing location in
  the housing (4) and one in the output shaft (3). Both rings of the pilot bearing rotate.
- The intermediate shaft (2) and the output shaft (3) are each supported in the housing (4).

## Notes
- The housing (4) is a **casting**; intermediate walls of the housing are your decision.
- Provide a suitable connection of the housing (4) to the foundation (foot mounting).
- All bearings are rolling bearings. Every shaft needs a statically determinate bearing
  arrangement.
- The gearbox is **dip-lubricated** (oil bath). Seal the housing (4) carefully against oil
  leakage and the entry of dirt.
- Gear data: normal pressure angle 20°, no profile shift. The two gears on the intermediate
  shaft (2) have the same helix hand, so that their axial forces partly cancel.
- Prove the load capacity of your design and choose sufficient shaft diameters, materials
  and bearing spacings (see *Operating data*).

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1  | 1 | Input shaft (with integral pinion 1A) | – | 16MnCr5 |
| 2  | 1 | Intermediate shaft (with integral pinion 2B) | – | 16MnCr5 |
| 2A | 1 | Gear (helical) | – | 16MnCr5 |
| 3  | 1 | Output shaft | – | 42CrMo4+QT |
| 3A | 1 | Gear (helical) | – | 16MnCr5 |
| 4  | 1 | Housing (may consist of several parts) | – | EN-GJL-250 |
| …  | … | … | … | … |

Every part that is not in this excerpt (bearings, housing cover, bearing covers, seals,
spacers, retaining rings, keys, screws, plugs, …) is chosen by you and named after its
standard or its manufacturer's designation.

## Table 2: Gear data
All gears case-hardened (16MnCr5), normal pressure angle 20°, profile shift 0. Centre
distance of both stages a = 114.916 mm.

| Pos. | Gear | Data in the name | d [mm] | d_a [mm] | b [mm] | Helix hand |
|------|------|------------------|--------|----------|--------|------------|
| 1A | Pinion, integral with the input shaft (data in the name of 1) | `z = 19, m_n = 2, beta = 15` | 39.340 | 43.340 | 27 | left |
| 2A | Gear | `z = 92, m_n = 2, beta = 15` | 190.491 | 194.491 | 25 | right |
| 2B | Pinion, integral with the intermediate shaft (data in the name of 2) | `z = 17, m_n = 3, beta = 15` | 52.799 | 58.799 | 43 | right |
| 3A | Gear | `z = 57, m_n = 3, beta = 15` | 177.032 | 183.032 | 40 | left |

## Key dimensions
| Quantity | Value |
|---|---|
| centre distance, stage 1 (1A / 2A) and stage 2 (2B / 3A) | a = 114.916 mm (both) |
| axes of shafts 1 and 3 | common axis, the X axis |
| axis of the intermediate shaft 2 | parallel to X at y = +114.916 mm, z = 0 |
| shaft height | all three axes 160 mm above the foot plane (foot plane z = -160 mm) |
| input shaft end (1), at -X | Ø24 k6 × 50 mm, parallel key DIN 6885, for the coupling hub |
| output shaft end (3), at +X | Ø50 k6 × 110 mm, parallel key DIN 6885, for the coupling hub |
| mounting | feet on the foot plane z = -160 mm, four foot bolts (size and spacing chosen by you); nothing of the gearbox reaches below the foot plane |

## Operating data
| Shaft | Speed | Torque |
|---|---|---|
| Input shaft (1) | n1 = 1450 1/min | T1 = 49.39 Nm (P = 7.5 kW) |
| Intermediate shaft (2) | n2 = 299.46 1/min | T2 = 239.17 Nm |
| Output shaft (3) | n3 = 89.31 1/min | T3 = 801.91 Nm |

| Quantity | Value |
|---|---|
| total ratio | i = 16.235 (stage 1: 92/19, stage 2: 57/17); losses neglected in the torques |
| required bearing life | L_h10 = 20 000 h |
| shaft sizing | fatigue strength by material, safety S = 3 against the allowable bending stress |
| external loads | none besides the torques: both shaft ends drive through flexible couplings |
| direction of rotation | both directions |
| lubrication | dip lubrication (oil bath) |

## Task
Design the complete gearbox and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the common axis of the input shaft (1) and the output
  shaft (3), in the mid-plane of stage 1 (the middle of the face width of the gear 2A). The
  common axis is the X axis; the input end of the input shaft (1) points to -X, the output
  end of the output shaft (3) points to +X. The intermediate shaft (2) lies parallel to X at
  y = +114.916 mm, z = 0. Z points up, away from the foundation; the foot plane is
  z = -160 mm. The intermediate shaft (2) does not leave the housing.
- **Every part is its own solid body**: shafts, gears, housing parts, covers, bearings,
  seals, shims, spacers, shaft nuts, retaining rings, keys, screws, plugs and every other
  part.
- **Name every body** with its position number and its name; standard parts and bought
  parts also with their full designation (for example `21 Rolling bearing FAG 6212`,
  `22 Retaining ring DIN 471 - 60x2`). Parts that occur several times carry an instance
  index (`7.1`, `7.2`). Parts that are not in Table 1 get position numbers above the
  highest number in Table 1.
- **Gear data in the name.** Every gear also carries its gear data in its name, exactly as
  Table 2 gives it: number of teeth z, module (m_n: normal module of a cylindrical gear,
  mean normal module of a spiral bevel gear; m: outer transverse module of a straight
  bevel gear, axial module of a worm) and, for helical and spiral bevel gears, the helix
  angle or mean spiral angle beta in degrees; a worm also its diameter factor q - for
  example `4A Gear z = 47, m_n = 3, beta = 12`. A pinion or worm integral with its shaft
  carries its data in the shaft's name.
- **Gears** are modelled simplified, as in a drawing to DIN ISO 2203: no teeth. The toothed
  zone is a solid of revolution bounded by the tip cylinder (cylindrical gears; the bore of
  an internal gear), the tip cone (bevel gears) or, for a worm wheel, its outside diameter
  and throat, over the face width. Hubs, webs and rims are modelled as designed.
- **Splines, dog teeth and plate drives** are modelled as form fits that hold the parts
  against rotation - with their teeth or as a few lugs in matching slots - not as bare
  cylinders.
- **Rolling bearings** are modelled with their catalogue boundary dimensions (bore, outside
  diameter, width; for tapered roller bearings also the cup and cone widths). Inner and
  outer ring may be one body; rolling elements are not modelled.
- **Threads** may be shown simplified as cylinders at their nominal diameter.
- **Integral pinions.** The input shaft (1) is named with the data of pinion 1A (for example
  `1 Input shaft z = 19, m_n = 2, beta = 15`), the intermediate shaft (2) with the data of
  pinion 2B.
