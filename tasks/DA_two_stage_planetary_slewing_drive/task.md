# Design Task — Two-Stage Planetary Slewing Drive

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of a two-stage planetary
slewing drive in a side view (section through the drive axis). The drive turns a slewing
ring through an overhung output pinion. The planets are drawn at the top only; each stage
has three. The numbers in the figure are the position numbers of the parts list (Table 1).
The sketch is not to scale.

## Function
A hydraulic motor (not part of the task) is flanged to the motor adapter (10) and drives the
input shaft (1) through a flexible coupling (not part of the task) on the input shaft end.
- The sun of stage 1 is integral with the input shaft (1). It drives three planets (5),
  which turn on pins in the planet carrier (4) and mesh with the ring gear (7). The ring gear
  (7) is fixed in the housing.
- The planet carrier (4) is connected to the sun shaft (2) by an involute spline
  (DIN 5480): the two cannot rotate relative to each other, and they are secured axially.
- The sun of stage 2 is integral with the sun shaft (2). It drives three planets (6),
  which mesh with the ring gear (8), also fixed in the housing. The planets (6) turn on pins
  in the planet carrier of stage 2, which is **integral with the output shaft (3)**.
- The output shaft (3) is supported in the housing (9) by a **pair of tapered roller
  bearings in O arrangement** (adjusted bearing arrangement, angestellte Lagerung in
  O-Anordnung).
- The output pinion (3A) sits **overhung** on the output shaft end outside the housing. It
  drives the external gear rim of a slewing ring (not part of the task).

## Notes
- The drive is mounted by the **flange** of the housing (9) near the output: its flange
  face seats against a machine frame plate, and a centring spigot enters the frame bore
  (see *Key dimensions*). There are no feet.
- The housing consists of the housing (9) with the mounting flange and the motor adapter
  (10) with the motor flange. You may split them further. Choose castings or weldments.
  The two ring gears (7, 8) are separate rings with different modules. Fix them in the
  housing against rotation, for example clamped and pinned in the bolted housing stack, so
  that their outer surfaces may form part of the housing wall.
- Every rotating part runs in rolling bearings: the input shaft (1), the planet carrier (4)
  with the sun shaft (2), the output shaft (3) and the planets (5, 6). The suns do **not**
  float. A shaft may be supported inside another rotating part (a pilot bearing). Choose
  types, sizes and arrangements so that every rotating part is supported in a statically
  determinate way.
- The output pinion (3A) is either a separate pinion on a spline of the output shaft (3),
  secured axially (for example by an end plate), or integral with the output shaft.
- The drive slews in **both directions**: the tangential force on the pinion changes sign.
- The drive is **oil-lubricated** (oil bath, axis horizontal, oil level at the drive axis).
  The tapered roller bearings of the output shaft also run in the oil. The coupling space in
  the motor adapter (10) stays dry. Seal the input shaft (1) towards the coupling space and
  the output shaft (3) at its exit. Provide an oil filler with breather and an oil drain
  plug.
- Prove the load capacity of your design and choose sufficient shaft diameters, materials,
  bearings and bearing spacings (see *Operating data*).

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1  | 1 | Input shaft (sun of stage 1 integral) | – | 18CrNiMo7-6 |
| 2  | 1 | Sun shaft (sun of stage 2 integral) | – | 18CrNiMo7-6 |
| 3  | 1 | Output shaft (planet carrier of stage 2 integral) | – | 42CrMo4+QT |
| 3A | 1 | Output pinion | – | 18CrNiMo7-6 |
| 4  | 1 | Planet carrier stage 1 | – | 42CrMo4+QT |
| 5  | 3 | Planet stage 1 | – | 18CrNiMo7-6 |
| 6  | 3 | Planet stage 2 | – | 18CrNiMo7-6 |
| 7  | 1 | Ring gear stage 1 | – | 42CrMo4, nitrided |
| 8  | 1 | Ring gear stage 2 | – | 42CrMo4, nitrided |
| 9  | 1 | Housing (with mounting flange) | – | EN-GJS-400-15 |
| 10 | 1 | Motor adapter (with motor flange) | – | EN-GJS-400-15 |
| …  | … | … | … | … |

You choose and name every part that is not in this excerpt after its standard or its
manufacturer's designation. This covers bearings, planet pins, covers, seals, shims,
spacers, shaft nuts, retaining rings, keys, end plate, screws, dowel pins, plugs and so on.

## Table 2: Gear data
All gears are spur gears: normal pressure angle 20°, no profile shift, standard basic rack
(ISO 53 profile A). Three planets per stage, evenly spaced (120°).

| Pos. | Gear | Data in the name | Pitch diameter d (mm) | Tip diameter d_a (mm) | Face width b (mm) |
|---|---|---|---|---|---|
| 1 | Sun stage 1 (integral with the input shaft 1) | `z = 17, m_n = 2.5` | 42.5 | 47.5 | 32 |
| 5 | Planet stage 1 | `z = 31, m_n = 2.5` | 77.5 | 82.5 | 30 |
| 7 | Ring gear stage 1 (internal) | `z = 79, m_n = 2.5` | 197.5 | 192.5 (tip bore) | 30 |
| 2 | Sun stage 2 (integral with the sun shaft 2) | `z = 19, m_n = 4` | 76 | 84 | 47 |
| 6 | Planet stage 2 | `z = 29, m_n = 4` | 116 | 124 | 45 |
| 8 | Ring gear stage 2 (internal) | `z = 77, m_n = 4` | 308 | 300 (tip bore) | 45 |
| 3A | Output pinion | `z = 17, m_n = 10` | 170 | 190 | 80 |

Ratios with the ring gears fixed: stage 1 i1 = 1 + 79/17 = 5.647, stage 2
i2 = 1 + 77/19 = 5.053, total i = 28.53.

## Key dimensions
| Item | Value |
|---|---|
| Drive axis | all shafts and carriers on the X axis (y = z = 0); input at -X, output pinion at +X |
| Planet axes, stage 1 | on a circle of radius a1 = 60 mm about the X axis, 3 planets 120° apart |
| Planet axes, stage 2 | on a circle of radius a2 = 96 mm about the X axis, 3 planets 120° apart |
| Mounting flange (housing 9) | flange face at x = 0, facing +X, seats against the machine frame plate (x = 0 ... +40 mm, not part of the task). Centring spigot Ø250 f7 into the frame bore Ø250 H7, projecting at most 35 mm beyond the flange face (x ≤ +35). 8 through holes for bolts M16 (ISO 4017, 8.8) on a bolt circle Ø380 mm, evenly spaced, the first at 22.5° from +Z. Flange outside diameter at most 440 mm |
| Housing envelope | everything except the mounting flange within Ø400 mm |
| Output pinion (3A) | mid-plane of the face width at x = +100 mm (pinion from x = +60 to +140 mm); it passes through the frame bore Ø250 when mounted |
| Slewing ring (not part of the task) | external gear rim `z = 120, m = 10` (pitch diameter 1200 mm, face width 70 mm, axis parallel to X); centre distance to the pinion 685 mm; its axis lies directly below the drive axis at y = 0, z = -685 mm |
| Motor flange (motor adapter 10) | flange face at x = -560 mm, facing -X; centring bore Ø160 H7 for the motor spigot; 4 tapped holes M12 on a bolt circle Ø200 mm, at 45° + k·90° from +Z |
| Input shaft end (1), at -X | cylindrical shaft end Ø32 k6 × 58 mm (DIN 748-1) with a parallel key DIN 6885 form A 10 × 8 × 50 for the coupling hub; end face at x = -490 mm. The coupling and the motor shaft use the space between the end face and the motor flange |

## Operating data
| Shaft | Speed | Torque |
|---|---|---|
| Input shaft (1) | n1 = 428.0 1/min | T1 = 140.2 Nm |
| Planet carrier (4) and sun shaft (2) | n2 = 75.79 1/min | T2 = 791.7 Nm |
| Output shaft (3) with pinion (3A) | n3 = 15.0 1/min | T3 = 4000 Nm |

| Quantity | Value |
|---|---|
| output power | P = 6.28 kW (hydraulic motor) |
| required bearing life | L_h10 = 10 000 h for every bearing, including the planet bearings |
| external load | mesh force of the slewing ring on the pinion (3A), in its mid-plane x = +100 mm: tangential force F_t = 47.06 kN along ±Y (both directions of slewing), radial force F_r = 17.13 kN along +Z (away from the slewing ring); no axial force (spur gears) |
| direction of rotation | both |
| efficiency | count the torques without losses (T3 = T1 · i) |
| shaft sizing | shafts 1 and 2: equivalent moment M_V = 1.2 · T; output shaft 3: M_V = √(M_b² + 0.4 T²) with the bending moment M_b of the pinion force at the pinion-side output bearing; fatigue strength σ_W = 0.5 R_m of the shaft material (18CrNiMo7-6: 600 N/mm², 42CrMo4+QT: 550 N/mm²); safety S = 3 against the allowable bending stress |
| lubrication | oil bath, gear oil CLP ISO VG 220 |

## Task
Design the complete slewing drive and build it as an assembly in CAD.

## What to model
- **Coordinate system.** The origin lies on the drive axis in the face of the mounting
  flange (the face that seats against the machine frame). The drive axis is the X axis.
  The output pinion (3A) and the output shaft end point to +X. The input shaft end (motor
  side) points to -X. Z points up; the slewing ring lies below the pinion (-Z).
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
- **Suns in the shafts' names.** The suns are integral with their shafts and carry their
  data in the shafts' names: `1 Input shaft z = 17, m_n = 2.5` and
  `2 Sun shaft z = 19, m_n = 4`. Planets are named per instance, for example
  `5.1 Planet stage 1 z = 31, m_n = 2.5`. An output pinion integral with the output shaft
  puts its data in the shaft's name (`3 Output shaft z = 17, m_n = 10`).
- **Not modelled:** the motor, the coupling, the machine frame and the slewing ring.
