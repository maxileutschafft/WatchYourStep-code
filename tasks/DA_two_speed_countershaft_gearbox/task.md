# Design Task — Two-Speed Countershaft Gearbox

## Overview
Figure 1 (`figure1_schematic.png`) shows the schematic of a two-speed shift gearbox with a
countershaft, the main drive of a machine tool. It is drawn in neutral. The numbers in the
figure are the position numbers of the parts list (Table 1).

## Function
An electric motor (not shown) drives the input shaft (1) through a flexible coupling; the
output shaft (3) drives the spindle drive of the machine (not shown) through a second flexible
coupling. Input and output shaft are coaxial.
- The input shaft (1) carries the constant-mesh pinion (1A), integral with the shaft. It meshes
  with the gear (2A) on the countershaft (2). The countershaft always turns while the input
  shaft turns.
- The countershaft (2) carries the pinion (2B), integral with the shaft, and the gear (2C).
  2A and 2C are fixed on the countershaft so that they can neither rotate nor move axially
  relative to it.
- The pinion (2B) meshes with the idler gear (3A) of the 1st speed, the gear (2C) with the
  idler gear (3B) of the 2nd speed. Both idler gears (3A, 3B) run on **needle bearings** on the
  output shaft (3) and are located axially on it; each carries a ring of dog teeth on the side
  facing the sliding sleeve (5).
- The clutch hub (4) is splined to the output shaft (3) and fixed axially on it. The sliding
  sleeve (5) slides on the external teeth of the hub (4) and turns with it. Shifted towards +X
  it engages the dog teeth of the idler gear (3A): **1st speed**. In the middle position it
  engages neither: **neutral**. Shifted towards -X it engages the dog teeth of the idler gear
  (3B): **2nd speed**. The engaged idler gear transmits the torque through the sleeve (5) and
  the hub (4) to the output shaft (3); the other idler gear turns freely on its needle bearing.
- The shift fork (6) is fixed on the shift rod (7); its pads run in a groove of the sliding
  sleeve (5). The shift rod (7) slides axially in bores of the housing (8); one end leaves the
  housing for the shift actuator (not part of the task). A detent - the ball (9), pressed by the
  compression spring (10) into one of three notches of the shift rod (7) - holds the rod in
  the 2nd, neutral and 1st position.
- The inner end of the input shaft (1) is supported in a bore of the output shaft (3) by a
  rolling bearing (**pilot bearing**).

## Notes
- The housing (8) is a **casting**.
- Provide a suitable connection of the housing (8) to the foundation (foot mounting, Figure 1).
- All bearings of the shafts (1), (2) and (3) are rolling bearings; the idler gears (3A, 3B)
  run on needle bearings. Every shaft must be supported statically determinate. How the input
  shaft (1) and the output shaft (3) share their support through the pilot bearing is your
  decision.
- The spindle motor **reverses**: both directions of rotation occur in both speeds. The
  helical gears therefore load every bearing and the idler gears' axial locations in both
  axial directions.
- Gears are helical. Helix hands: 2A, 2B, 2C right hand; 1A, 3A, 3B left hand (Table 2).
- The gearbox is **dip-lubricated** (oil bath); the countershaft gears dip into the oil. The
  needle bearings of the idler gears and the pilot bearing are lubricated by splash oil -
  provide access for the oil. Seal the housing (8) carefully against oil leakage and the entry
  of dirt, at the shaft ends and where the shift rod (7) leaves the housing.
- Choose sufficient shaft diameters, materials and bearing spacings for the operating data.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1  | 1 | Input shaft | – | 16MnCr5 |
| 1A | 1 | Pinion, constant mesh (integral with the input shaft 1) | – | 16MnCr5 |
| 2  | 1 | Countershaft | – | 16MnCr5 |
| 2A | 1 | Gear, constant mesh | – | 16MnCr5 |
| 2B | 1 | Pinion, 1st speed (integral with the countershaft 2) | – | 16MnCr5 |
| 2C | 1 | Gear, 2nd speed | – | 16MnCr5 |
| 3  | 1 | Output shaft | – | 16MnCr5 |
| 3A | 1 | Idler gear, 1st speed | – | 16MnCr5 |
| 3B | 1 | Idler gear, 2nd speed | – | 16MnCr5 |
| 4  | 1 | Clutch hub | – | 16MnCr5 |
| 5  | 1 | Sliding sleeve | – | 16MnCr5 |
| 6  | 1 | Shift fork | – | C45 |
| 7  | 1 | Shift rod | – | C45 |
| 8  | 1 | Housing | – | EN-GJL-250 |
| 9  | 1 | Detent ball | ISO 3290-1 | 100Cr6 |
| 10 | 1 | Compression spring (detent) | EN 13906-1 | EN 10270-1 |
| …  | … | … | … | … |

The integral pinions (1A, 2B) are not separate bodies: their data go into the name of their
shaft (see *What to model*). Every part that is not in this excerpt (bearings, needle bearings,
thrust washers, covers, shims, seals, spacers, shaft nuts, retaining rings, keys, screws,
plugs, …) is chosen by you and named after its standard or its manufacturer's designation.

## Table 2: Gear data
All gears: normal module m_n = 2.5 mm, helix angle beta = 15°, normal pressure angle 20°, no
profile shift. d: pitch diameter, d_a: tip diameter, b: face width (mm).

| Pos. | Gear | Data in the name | d | d_a | b | Helix hand | Mates with |
|------|------|------------------|---|-----|---|------------|------------|
| 1A | Pinion, constant mesh (on shaft 1) | `z = 25, m_n = 2.5, beta = 15` | 64.705 | 69.705 | 28 | left | 2A |
| 2A | Gear, constant mesh | `z = 53, m_n = 2.5, beta = 15` | 137.174 | 142.174 | 25 | right | 1A |
| 2B | Pinion, 1st speed (on shaft 2) | `z = 31, m_n = 2.5, beta = 15` | 80.234 | 85.234 | 33 | right | 3A |
| 3A | Idler gear, 1st speed | `z = 47, m_n = 2.5, beta = 15` | 121.645 | 126.645 | 30 | left | 2B |
| 2C | Gear, 2nd speed | `z = 49, m_n = 2.5, beta = 15` | 126.821 | 131.821 | 25 | right | 3B |
| 3B | Idler gear, 2nd speed | `z = 29, m_n = 2.5, beta = 15` | 75.058 | 80.058 | 28 | left | 2C |

Ratios: constant mesh 53/25 = 2.12; 1st speed i1 = (53/25)·(47/31) = 3.214; 2nd speed
i2 = (53/25)·(29/49) = 1.255.

## Key dimensions
| Item | Value |
|---|---|
| Centre distance countershaft (2) – input/output axis, all three gear pairs | a = 100.939 mm |
| Height of the input/output axis above the foot plane | 250 mm (foot plane z = −250 mm) |
| Input shaft end (1), coupling | Ø 30 k6 × 58 mm (DIN 748), parallel key DIN 6885-1; end face at x = −210 mm |
| Output shaft end (3), coupling | Ø 40 k6 × 82 mm (DIN 748), parallel key DIN 6885-1; end face at x = +290 mm |
| Shift travel of the sliding sleeve (5) and the shift rod (7) | 10 mm from neutral to each speed (1st: +X, 2nd: −X); detent notches 10 mm apart |
| Envelope of the housing (8) with its covers (shaft ends excluded) | −150 mm ≤ x ≤ +220 mm, \|y\| ≤ 150 mm, z ≤ +140 mm |

## Operating data
| Quantity | 1st speed | 2nd speed |
|---|---|---|
| Input power P | 11 kW | 11 kW |
| Input shaft (1): n1, T1 | 1500 1/min, 70.0 Nm | 1500 1/min, 70.0 Nm |
| Countershaft (2): n2, T2 | 707.5 1/min, 148.5 Nm | 707.5 1/min, 148.5 Nm |
| Output shaft (3): n3, T3 | 466.7 1/min, 225.1 Nm | 1195.5 1/min, 87.9 Nm |
| Time share | 40 % | 60 % |

| Quantity | Value |
|---|---|
| Required nominal bearing life | L_h10 = 15 000 h, with the time shares above |
| Direction of rotation | both (reversing drive), in both speeds |
| External loads on the shaft ends | torque only (flexible couplings) |
| Lubrication | oil bath (dip lubrication) |

## Task
Design the complete gearbox and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the common axis of the input shaft (1) and the output shaft
  (3), in the mid-plane of the constant-mesh pair 1A/2A. Z points up, away from the foundation.
  The input shaft (1) and the output shaft (3) lie on the X axis; the input end of shaft (1)
  points to -X, the output end of shaft (3) to +X. The countershaft (2) lies parallel to the X
  axis in the plane y = 0 below them, at z = −100.939 mm. The shift rod (7) lies parallel to
  the X axis in the plane y = 0 above the output shaft (z > 0); its outer end leaves the housing
  towards +X.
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
- **Model the gearbox in neutral**: sliding sleeve (5) and shift rod (7) in the middle
  position, the detent ball (9) in the middle notch, the dog teeth of the sleeve clear of the
  dog teeth of both idler gears.
- **Integral pinions.** The input shaft (1) carries the data of the pinion (1A), the
  countershaft (2) the data of the pinion (2B) in its name, for example
  `1 Input shaft z = 25, m_n = 2.5, beta = 15`.
- **Needle bearings** without a catalogue entry (needle roller and cage assemblies, drawn
  cups) are modelled with their boundary dimensions (shaft raceway diameter, bore of the
  gear, width) and named with their full designation.
