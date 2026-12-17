# Design Task — Helical-Worm Gearbox for a Gate Drive

## Overview
Figure 1 (`figure1_schematic.png`) shows the schematic of a two-stage helical-worm gearbox
for a slow sliding-gate drive in two views: on the left looking along the output shaft
(front view, X to the right, Z up), on the right looking along the worm shaft (side view,
Y to the right, Z up). The input shaft lies behind the worm wheel in the side view and is
not repeated there. The numbers in the figure are the position numbers of the parts list
(Table 1).

## Function
An electric motor (not shown) drives the input shaft (1) through a flexible coupling.
- The helical pinion is integral with the input shaft (1). It meshes with the helical gear
  (2A), which sits on the worm shaft (2) at its +X end and is connected to it so that it can
  neither rotate nor move axially relative to it.
- The worm is integral with the worm shaft (2). The worm shaft lies **below** the worm wheel
  and crosses the output shaft (3) at right angles; both of its ends stay inside the housing (4).
- The worm wheel (3A) is a bronze rim on the worm wheel hub (5); the hub sits on the output
  shaft (3). Rim and hub, and hub and shaft, are connected so that they can neither rotate nor
  move axially relative to each other.
- The output shaft (3) drives the gate's drive shaft through a flexible coupling. Its output
  end leaves the housing at +Y; at the other end the housing is closed.
- The gate is opened and closed: the gearbox runs in **both directions of rotation**, and the
  axial force of the worm reverses with the direction.
- The worm stage is **self-locking at standstill**: when the motor stops, the gate cannot
  drive the gearbox backwards (single-start worm, lead angle 5.19° below the friction angle
  at rest). In motion the mesh is not self-locking; a motor brake (outside this gearbox)
  secures the gate against vibration.

## Notes
- The housing (4) is a **casting**.
- The axial position of the worm wheel relative to the worm sets the contact pattern: make it
  adjustable (for example with shims).
- Provide a suitable connection of the housing (4) to the foundation (feet, Figure 1).
- All bearings are rolling bearings. Choose the bearing arrangement of every shaft yourself;
  the worm shaft (2) must carry the large, reversing axial force of the worm.
- The gearbox is **dip-lubricated** (oil bath): the worm runs below the wheel and dips into
  the oil. Seal the housing (4) carefully against oil leakage and the entry of dirt; provide
  an oil filler/breather and a drain.
- Prove the load capacity of your design and choose sufficient shaft diameters, materials,
  bearings and bearing spacings for the operating data.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1  | 1 | Input shaft (integral helical pinion) | – | 16MnCr5 |
| 2  | 1 | Worm shaft (integral worm) | – | 16MnCr5 |
| 2A | 1 | Helical gear | – | 42CrMo4+QT |
| 3  | 1 | Output shaft | – | C45+QT |
| 3A | 1 | Worm wheel (rim) | – | CuSn12Ni2-C-GZ |
| 4  | 1 | Housing | – | EN-GJL-250 |
| 5  | 1 | Worm wheel hub | – | C45+N |
| …  | … | … | – | … |

Every part that is not in this excerpt (bearings, covers, shims, seals, spacers, shaft nuts,
retaining rings, keys, screws, plugs, …) is chosen by you and named after its standard or its
manufacturer's designation. The housing may consist of several parts (4.1, 4.2, …).

## Table 2: Gear data
Zero profile shift, normal pressure angle 20°. Diameters in mm.

| Pos. | Gear | Data in the name | Pitch diameter | Tip diameter | Width | Hand |
|---|---|---|---|---|---|---|
| 1  | Helical pinion, integral with the input shaft (1) | `z = 21, m_n = 1.5, beta = 15` | d = 32.611 | d_a = 35.611 | b = 20 | right |
| 2A | Helical gear | `z = 64, m_n = 1.5, beta = 15` | d = 99.387 | d_a = 102.387 | b = 18 | left |
| 2  | Worm, single start, integral with the worm shaft (2) | `z = 1, m = 4, q = 11` | d_1 = 44 | d_a1 = 52 | toothed length 64 | right |
| 3A | Worm wheel | `z = 29, m = 4` | d_2 = 116 | throat d_a2 = 124, outside diameter d_e2 = 128 | b_2 = 39 | right |

| Stage | Centre distance | Ratio |
|---|---|---|
| Helical stage 1 / 2A | a = 65.999 mm | 64/21 = 3.048 |
| Worm stage 2 / 3A | a = 80 mm | 29 |
| Total | – | 88.38 |

Worm: lead angle γ = 5.194°, axial module m = 4 mm, diameter factor q = 11; the worm is case
hardened and ground.

## Key dimensions
| Item | Value |
|---|---|
| Output shaft (3) | on the Y axis; the worm wheel's mid-plane is the plane y = 0 |
| Worm shaft (2) | parallel to X, in the plane y = 0, 80 mm below the output shaft (z = -80) |
| Input shaft (1) | parallel to X, in the plane y = 0, 65.999 mm above the worm shaft (z = -14.001) |
| Helical stage | at the +X end of the worm shaft, outside the worm-wheel space |
| Input shaft end | d = 20 mm k6, length 40 mm, parallel key DIN 6885 A 6 × 6 × 32; points to +X |
| Output shaft end | d = 40 mm k6, length 80 mm, parallel key DIN 6885 A 12 × 8 × 70; points to +Y |
| Foot mounting | underside of the feet in the plane z = -150 (output shaft axis 150 mm above the foundation) |

## Operating data
| Shaft | Speed | Torque (nominal) |
|---|---|---|
| Input shaft (1) | n1 = 1450 1/min | T1 = 7.24 Nm (P1 = 1.1 kW) |
| Worm shaft (2) | n2 = 475.8 1/min | T2 = 21.64 Nm |
| Output shaft (3) | n3 = 16.41 1/min | T3 = 413.2 Nm |

| Quantity | Value |
|---|---|
| efficiencies | helical stage η = 0.98 (assumed), worm stage η = 0.66 (running, tooth friction μ ≈ 0.044) |
| tooth forces, helical stage (nominal) | F_t = 444.3 N, F_r = 167.4 N, F_a = 119.1 N |
| tooth forces, worm stage (nominal) | worm: F_t1 = 983.5 N (= axial force on the wheel), wheel: F_t2 = 7124 N (= axial force on the worm), radial F_r = 2615 N on both |
| required bearing life | L_h10 = 8 000 h at the design loads |
| direction of rotation | both (gate opens and closes); intermittent duty, no thermal rating required |
| external loads | none: both shaft ends drive through flexible couplings |
| shaft sizing | equivalent moment M_V = √(M_b² + 0.4 T²); safety S = 3 against the allowable bending stress σ_W / S |
| lubrication | oil bath (dip lubrication), worm dipping |

## Task
Design the complete gearbox and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin at the centre of the worm wheel (on the axis of the output
  shaft (3), in the mid-plane of the worm wheel). Z points up, away from the foundation. The
  output shaft (3) lies on the Y axis; its output end points to +Y, its other end stays inside
  the housing. The worm shaft (2) lies parallel to the X axis in the plane y = 0 at z = -80,
  below the worm wheel; both of its ends stay inside the housing and the helical gear (2A)
  sits at its +X end. The input shaft (1) lies parallel to the X axis in the plane y = 0 at
  z = -14.001, directly above the worm shaft; its input end points to +X. The underside of
  the feet lies in the plane z = -150.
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
- **Names of the gear-carrying parts** in this gearbox:
  - `1 Input shaft z = 21, m_n = 1.5, beta = 15`
  - `2A Helical gear z = 64, m_n = 1.5, beta = 15`
  - `2 Worm shaft z = 1, m = 4, q = 11`
  - `3A Worm wheel z = 29, m = 4`

  The worm is a solid of revolution bounded by its tip cylinder over its toothed length.
