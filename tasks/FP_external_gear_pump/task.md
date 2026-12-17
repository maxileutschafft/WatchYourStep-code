# Design Task — External Gear Pump for a Hydraulic Power Unit

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of an external gear pump for a
hydraulic power unit. On the left it shows the section in the plane through both shaft axes
(X to the right, Z up), on the right the section through the gears in their mid-plane, seen
from +X (+Y to the right, Z up), with the suction and the pressure port. The numbers in the
figure are the position numbers of the parts list (Table 1). The sketch is not to scale; it
shows the function, not how the parts are shaped, fixed or sealed. The bearing locations are
drawn alike, whatever type you choose.

## Function
An electric motor (not part of the task) drives the pump through a flexible coupling on the
keyed end of the drive shaft (1). The pump draws oil from the tank through the suction port
and delivers it through the pressure port to the hydraulic system.
- The drive gear sits on the drive shaft (1), the driven gear on the driven shaft (2). The two
  equal spur gears mesh; the drive gear turns the driven gear.
- The gears run in the gear chamber of the center body (3): a bore around each gear, the two
  bores overlapping where the gears mesh. The tooth tips run close to the chamber wall and the
  side faces of the gears close to the faces that bound the chamber in X.
- The drive shaft turns about +X (right-hand rule), the driven shaft about -X. Each gear
  carries the oil in its tooth spaces along the chamber wall from the suction side (-Y) to the
  pressure side (+Y); where the teeth come into mesh they push it out into the pressure port.
  The meshing teeth and the narrow gaps at the tips and side faces separate the pressure side
  from the suction side. The pump runs in this one direction of rotation only.
- The housing is made of three layers along X: the front cover (4) at -X, the center body (3)
  and the rear cover (5) at +X. Dowel pins locate the three parts against each other; through
  bolts clamp them together.
- The drive shaft (1) leaves the housing through the front cover (4); a radial shaft seal in
  the front cover seals it. The driven shaft (2) and the +X end of the drive shaft stay inside
  the housing.
- The pump is mounted with the flange of the front cover (4) on a pump carrier (bell housing)
  of the motor; a centring spigot on the flange centres it.

## Notes
- **Bearings.** Both shafts run on both sides of their gear, in the covers (or in bearing seats
  you add to the housing). Choose **plain bushings or needle bearings** yourself; both are
  lubricated by the pumped oil. The radial load comes mainly from the pressure on the gears
  (see *Operating data*); prove the bushings (mean pressure) or the needle bearings (life).
- **Axial location.** The side faces of the gears run against the faces that bound the gear
  chamber (bushing faces or cover faces): they locate both shafts axially in both directions.
  No rolling bearing has to take axial load.
- **Separation of suction and pressure side.** Apart from the meshing teeth and the running
  gaps at the gears, nothing may connect the pressure side with the suction side or with the
  outside. The joints between the center body and the covers are sealed (O-rings or sealed flat
  joints: your choice).
- **Shaft seal.** The radial shaft seal of the drive shaft must not see the pump pressure: the
  space between the seal and the bearing next to it is connected to the suction side by a drain
  bore in the housing.
- The housing parts (3), (4), (5) are **castings**. The ports, the mounting flange and the
  shaft end are given interfaces (*Key dimensions*).
- The gears may be **integral with their shafts** (gear shafts) or separate gears fixed on the
  shafts so that they can neither turn nor shift on them. A separate gear gets the position
  number 1A (on shaft 1) or 2A (on shaft 2).
- Prove the design for the *Operating data*: the bearings, the shaft diameters, the
  shaft-hub connection of the shaft end and the through bolts.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | Drive shaft (drive gear integral, or separate gear 1A) | – | 16MnCr5 |
| 2 | 1 | Driven shaft (driven gear integral, or separate gear 2A) | – | 16MnCr5 |
| 3 | 1 | Center body (gear chamber, suction and pressure port) | – | EN-GJL-250 |
| 4 | 1 | Front cover (mounting flange, shaft seal) | – | EN-GJL-250 |
| 5 | 1 | Rear cover | – | EN-GJL-250 |
| … | … | … | … | … |

Every part that is not in this excerpt (bushings or needle bearings, the radial shaft seal,
O-rings, dowel pins, through bolts, washers, keys, retaining rings, plugs, …) is chosen by you
and named after its standard or its manufacturer's designation.

## Table 2: Gear data
Spur gears, pressure angle 20°, standard basic rack (ISO 53 profile A), positive profile shift,
equal on both gears; full tip height (no tip shortening).

| Pos. | Gear | Data in the name | Profile shift factor x | Pitch diameter d (mm) | Working pitch diameter d_w (mm) | Tip diameter d_a (mm) | Root diameter d_f (mm) | Face width b (mm) |
|---|---|---|---|---|---|---|---|---|
| 1 (or 1A) | Drive gear | `z = 14, m_n = 3` | +0.3853 | 42.00 | 44.00 | 50.31 | 36.81 | 20 |
| 2 (or 2A) | Driven gear | `z = 14, m_n = 3` | +0.3853 | 42.00 | 44.00 | 50.31 | 36.81 | 20 |

Working centre distance a_w = 44.00 mm (reference centre distance m z = 42 mm), working pressure
angle α_w = 26.24°, ratio i = 1. Contact ratio ε_α = 1.33; tip clearance 0.44 mm. The gears are
case hardened and ground.

## Key dimensions
| Item | Value |
|---|---|
| Drive shaft (1) | on the X axis (y = 0, z = 0); keyed end at -X |
| Driven shaft (2) | parallel to X at y = 0, z = +44 mm (working centre distance a_w) |
| Gears | mid-plane x = 0; side faces of both gears in the planes x = -10 and x = +10 mm |
| Suction port | on the -Y side of the center body (3), axis along Y in the plane x = 0 at z = +22 mm; bore Ø20 mm into the gear chamber, connection thread M27x2 with a flat sealing face around it |
| Pressure port | on the +Y side of the center body (3), axis along Y in the plane x = 0 at z = +22 mm; bore Ø12 mm into the gear chamber, connection thread M22x1.5 with a flat sealing face around it |
| Mounting flange | on the front cover (4): flange face in the plane x = -45 mm, facing -X; centring spigot Ø80 mm, 5 mm long (x = -50 ... -45), coaxial with the drive shaft; **2 through holes for M10 bolts** on a bolt circle Ø100 mm about the drive shaft axis, one at +Y and one at -Y (z = 0) |
| Drive shaft end | d = 20 mm k6, 36 mm long, end face at x = -90 mm; parallel key DIN 6885 A 6 × 6 × 28 |
| Shaft exits | only the drive end of shaft 1 leaves the housing (through the front cover); shaft 2 and the +X end of shaft 1 end inside the housing |

## Operating data
| Quantity | Value |
|---|---|
| speed | n = 1450 1/min (drive shaft about +X) |
| pressure | 180 bar rated pressure difference between the pressure and the suction port (suction port about 0 bar) |
| displacement | V = 17.88 cm³/rev (from the gear data: V = 2π b (r_a² − r_w² − p_b²/12), r_a the tip radius, r_w = a_w/2 the working pitch radius, p_b the base pitch) |
| flow | 24.1 L/min at the rated point (volumetric efficiency 0.93) |
| drive torque | T = 56.9 Nm (hydraulic-mechanical efficiency 0.90); drive power 8.6 kW |
| application factor | K_A = 1.25 on the torque (pressure peaks) for the shafts and the key |
| radial load on the gears | the pressure pushes each gear from the pressure side towards the suction side (−Y): about 15 800 N per gear (hydraulic force on the gear periphery 14 500 N plus the tooth force), half on each bearing location of the gear |
| plain bushings | mean pressure p = F / (B · D) ≤ 25 N/mm² (bronze or steel-backed composite bushings, lubricated by the pumped oil) |
| needle bearings | nominal life L10h ≥ 3000 h at the rated point (P = the radial load on the bearing) |
| shaft sizing | equivalent moment M_V = √(M_b² + 0.4 T²) with T = K_A · 56.9 Nm and the bending moment of the bearing forces; fatigue strength σ_W = 0.5 R_m (16MnCr5: 500 N/mm²); safety S = 3 against the allowable bending stress |
| through bolts | the oil pressure on the pressure-side half of the gear chamber tries to lift each cover off the center body |
| fluid | mineral hydraulic oil, 10 … 80 °C |

## Task
Design the complete pump and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the axis of the drive shaft (1) in the mid-plane of the
  gears. X along both shafts: the keyed drive end of shaft 1 points to -X (front cover 4,
  mounting flange), the rear cover (5) lies at +X. The drive shaft (1) lies on the X axis; the
  driven shaft (2) parallel to it at y = 0, z = +44 mm. The suction port opens to -Y, the
  pressure port to +Y. The mounting flange face lies in the plane x = -45.
- **Every part is its own solid body**: shafts, gears, center body, covers, bushings or
  bearings, seals, dowel pins, bolts, washers, retaining rings, keys, plugs and every other
  part.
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
- **Names of the gear shafts.** Gears integral with their shafts: `1 Drive shaft z = 14, m_n = 3`
  and `2 Driven shaft z = 14, m_n = 3`. Separate gears: `1A Drive gear z = 14, m_n = 3` and
  `2A Driven gear z = 14, m_n = 3`.
- **Plain bushings** are named as bushes with their size and material, for example
  `21 Bush 25x28x25 CuSn8`; needle bearings with their catalogue designation.
- **Running gaps are not modelled.** The gear tips touch the chamber bores and the gear side
  faces touch the faces that bound the chamber (nominal sizes); likewise journals and bushings.
- **Housing parts.** The center body, the front cover and the rear cover are separate bodies
  `3 Center body`, `4 Front cover` and `5 Rear cover`. Model the ports with their bores and
  connection threads (as cylinders at the nominal diameter) and the drain bore of the shaft
  seal space.
