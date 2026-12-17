# Design Task — Bevel Differential Axle Drive

## Overview
Figure 1 (`figure1_schematic.png`) shows the schematic of the axle drive of a utility
vehicle, seen from above: a spiral bevel stage and an open bevel differential in one axle
housing. The numbers in the figure are the position numbers of the parts list (Table 1).
View A is the top view of the whole unit (looking down the Z axis; the input flange (3) points
towards -X, the half-shafts (7) run along Y). View B shows the differential and the housing
seen from +X, so that the cross pin (5), which is parallel to Z, and the differential
pinions (4) can be seen; the hatching marks the connection to the vehicle frame.
The unit is bolted to the vehicle frame; the half-shafts drive the wheels through drive
shafts with joints, which are not part of the task.

## Function
The propeller shaft (not shown) drives the unit through the input flange (3).
- The input flange (3) sits on a spline of the pinion shaft (1) and is clamped by the shaft
  nut. The spiral bevel pinion is integral with the pinion shaft (1), overhung in front of
  its bearings.
- The pinion meshes with the crown wheel (2A), which is bolted to the flange of the
  differential case (2). The differential case is supported in the axle housing (8).
- The cross pin (5) is held in the differential case (2) and turns with it. The two
  differential pinions (4) run on the cross pin and mesh with the two side gears (6).
- Each side gear (6) is splined to its half-shaft (7). The half-shafts leave the axle
  housing (8) to the left and to the right.
- Driving straight ahead, the differential turns as one block and both half-shafts run at
  the speed of the case. In a curve the differential pinions turn on the cross pin and the
  half-shafts run at different speeds: n(7.1) + n(7.2) = 2 n(2). The input torque is split
  equally between the half-shafts.

## Notes
- The pinion shaft (1) runs on **tapered roller bearings in O arrangement**. Their preload
  is set through the inner rings by the shaft nut that clamps the input flange (3), with a
  collapsible spacer or with shims between the inner rings. The axial position of the
  pinion (the contact pattern) is set with shims.
- The differential case (2) runs on **tapered roller bearings in an adjusted arrangement**.
  The bearing preload and the position of the crown wheel (the backlash) are set with
  threaded adjusting rings or with shims.
- The differential case (2) is **one piece**: the differential pinions (4), the side gears
  (6) and the cross pin (5) are fitted through openings in it. Secure the cross pin (5) in
  the case against turning and axial movement. Provide thrust washers behind the
  differential pinions (4) and the side gears (6).
- Each half-shaft (7) is centred at its inner end by the spline of its side gear (6) and is
  carried at its exit by a rolling bearing in the axle housing (8). Seal both exits and the
  pinion shaft (1) against oil leakage and the entry of dirt.
- The axle housing (8) is a **casting**. Make sure that the differential and the pinion
  shaft can be adjusted, and provide an oil fill plug, an oil drain plug at the lowest point
  and a breather.
- The unit is **dip-lubricated** with axle gear oil (API GL-5, SAE 80W-90): the crown wheel
  runs in the oil sump. Make sure the pinion bearings receive oil.
- All shaft bearings are rolling bearings. Prove the load capacity of your design and
  choose sufficient shaft diameters, materials and bearing spacings (see *Operating data*).

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1  | 1 | Pinion shaft (spiral bevel pinion integral) | – | 18CrNiMo7-6 |
| 2  | 1 | Differential case | – | EN-GJS-600-3 |
| 2A | 1 | Crown wheel | – | 20MnCr5 |
| 3  | 1 | Input flange | – | C45+QT |
| 4  | 2 | Differential pinion | – | 20MnCr5 |
| 5  | 1 | Cross pin | – | 16MnCr5 |
| 6  | 2 | Side gear | – | 20MnCr5 |
| 7  | 2 | Half-shaft | – | 42CrMo4+QT |
| 8  | 1 | Axle housing | – | EN-GJS-450-10 |
| …  | … | … | … | … |

Every part that is not in this excerpt (bearings, bearing caps, adjusting rings, covers,
shims, spacers, thrust washers, seals, shaft nuts, retaining rings, screws, plugs, …) is
chosen by you and named after its standard or its manufacturer's designation.

## Table 2: Gear data
The bevel stage 1 / 2A is a spiral bevel pair without offset (shaft angle 90°), i = 41/10 =
4.1; its names carry the mean normal module m_n and the mean spiral angle beta. The
differential gears 4 / 6 are straight bevel gears; their names carry the outer transverse
module m. All gears without profile shift, outer addendum h_ae = m_e; d_e outer pitch
diameter, d_m mean pitch diameter, d_ae outer tip diameter, δ pitch cone angle.

| Pos. | Gear | Data in the name | z | Module (mm) | Spiral / pressure angle | d_e (mm) | d_m (mm) | d_ae (mm) | b (mm) | δ (°) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Spiral bevel pinion (integral with the pinion shaft 1) | `z = 10, m_n = 4.5481, beta = 35` | 10 | m_e = 6.5, m_n = 4.5481 | β_m = 35°, left hand; α_n = 20° | 65.0 | 55.52 | 77.63 | 40 | 13.71 |
| 2A | Crown wheel | `z = 41, m_n = 4.5481, beta = 35` | 41 | m_e = 6.5, m_n = 4.5481 | β_m = 35°, right hand; α_n = 20° | 266.5 | 227.64 | 269.58 | 40 | 76.29 |
| 4 | Differential pinion (2×) | `z = 11, m = 6.5` | 11 | m = 6.5 | straight; α = 25° | 71.5 | 61.07 | 82.59 | 20 | 31.43 |
| 6 | Side gear (2×) | `z = 18, m = 6.5` | 18 | m = 6.5 | straight; α = 25° | 117.0 | 99.93 | 123.78 | 20 | 58.57 |

Outer cone distance R_e = 137.16 mm (bevel stage) and 68.56 mm (differential). All pitch
cones have their apex at the origin.

## Key dimensions
| Item | Value |
|---|---|
| Bevel apex = differential centre | at the origin; the pinion axis (X) and the half-shaft axis (Y) intersect there |
| Crown wheel (2A) | on the +Y side of the centre |
| Input flange (3), propeller-shaft side | flange face at x = −340 mm; outside diameter 150 mm, centring spigot Ø 90 mm, 4 holes for M12 on a bolt circle Ø 125 mm |
| Half-shaft ends (7) | Ø 45 mm, 60 mm long outside the housing, ending at y = −310 mm (7.1) and y = +310 mm (7.2); connection to the drive-shaft joints (not part of the task), may be shown as plain cylinders |
| Housing envelope | side faces at \|y\| ≤ 250 mm; no part above the pad plane z = +175 mm |
| Mounting to the frame | two pads on top of the axle housing (8), their faces in the plane z = +175 mm (the highest faces of the unit), centred at x = 0, y = ±150 mm, each 100 mm (X) × 80 mm (Y) with 4 threaded holes M16 for the frame bolts |

## Operating data
Design point: the vehicle driving straight ahead at its typical load. Lossless.

| Shaft | Speed | Torque |
|---|---|---|
| Pinion shaft (1) | n1 = 2500 1/min | T1 = 350 Nm (P = 91.6 kW) |
| Differential case (2) | n2 = 609.8 1/min | T2 = 1435 Nm |
| Half-shafts (7.1, 7.2), straight running | 609.8 1/min each | 717.5 Nm each |

| Quantity | Value |
|---|---|
| required bearing life | L_h10 = 2000 h at the design point, every shaft bearing |
| tooth forces at the design point (mean diameters) | F_t = 12 608 N; pinion (1): F_a = 9904 N towards −X, F_r = 3350.5 N; crown wheel (2A): F_a = 3350.5 N towards +Y, F_r = 9904 N |
| direction of rotation (forward) | the pinion turns counter-clockwise seen from the input flange (looking in +X); with the left-hand pinion the axial forces point away from the apex |
| stall torque (static load case) | both wheels at the adhesion limit: T = 6600 Nm at the differential case, 3300 Nm per half-shaft, 1610 Nm at the input flange - for the static strength of the differential gears, the cross pin, the splines and the crown-wheel joint |
| external loads | none on the half-shaft ends: the drive-shaft joints transmit torque only |
| lubrication | dip lubrication, axle gear oil API GL-5, SAE 80W-90 |

## Task
Design the complete axle drive and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin at the apex of the spiral bevel pair, which is also the
  differential centre (where the half-shaft axis meets the axis of the cross pin). Z points
  up, towards the vehicle frame. The pinion shaft (1) lies on the X axis; its input end with
  the input flange (3) points to −X. The half-shafts (7) lie on the Y axis: half-shaft 7.1
  leaves the housing at −Y, half-shaft 7.2 at +Y. The crown wheel (2A) sits on the +Y side
  of the centre. Model the differential with the cross pin (5) parallel to the Z axis
  (differential pinion 4.1 at +Z, 4.2 at −Z).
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
- **Left and right.** The side gear and the half-shaft at −Y are 6.1 and 7.1, those at +Y
  6.2 and 7.2.
