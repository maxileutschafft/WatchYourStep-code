# Design Task — Hand Rope Winch with Ratchet

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of a hand rope winch. On the
left it shows the section in the vertical plane through both shaft axes (X to the right, Z
up), on the right the view from +X onto side frame 1.2 with the ratchet wheel, the pawl and
the pawl spring (+Y to the right). The numbers in the figure are the position numbers of the
parts list (Table 1). The sketch is not to scale; it shows the function, not how the parts are
shaped, fixed or secured. The bearing locations are drawn alike, whatever type you choose.

## Function
The winch pulls a rope with a load by hand. The rope and the load are not part of the task.
- Two side frames (1.1, 1.2) stand on the foundation and carry both shafts. They are joined
  by spacer bars bolted to both frames.
- The operator turns the crank (10). It is fixed on the -X end of the crank shaft (2), outside
  side frame 1.1.
- The pinion is integral with the crank shaft (2). It meshes with the gear (5) on the drum
  shaft (3).
- The gear (5) and the rope drum (4) are fixed on the drum shaft (3), so that they can neither
  turn nor shift on it. The rope is wound onto the barrel of the drum.
- The ratchet wheel (6) is fixed on the +X end of the crank shaft (2), outside side frame 1.2.
  The pawl (7) pivots on the pawl pin (8), which is fixed in side frame 1.2; the pawl spring
  (9) presses the pawl into the teeth of the ratchet wheel.
- Hoisting: the crank shaft turns about +X (right-hand rule), the drum about -X, and the rope
  is wound in. The pawl rides over the teeth.
- When the operator lets go of the crank, the rope pull tries to turn the drum back (about +X)
  and the crank shaft about -X: the pawl catches the next tooth and holds the load.
- Lowering: the operator holds the crank, lifts the pawl out of the teeth by hand and lets the
  crank turn back slowly. When the operator lets go of the pawl, the spring brings it back into
  the teeth.

## Notes
- Both shafts are carried in **both side frames**. Choose **rolling bearings or plain bearings**
  (bushes) yourself; lubrication is grease (sealed rolling bearings, or bushes with a grease
  supply). Locate each shaft axially in both directions, statically determinate.
- **Ratchet and pawl.** Design the ratchet wheel (6), the pawl (7) and the pawl pin (8)
  yourself (number and shape of the teeth, sizes). The pawl must hold the load **by form fit**:
  in the blocked sense the loaded tooth face pushes against the face of the pawl, and the line
  of this force - the normal to the loaded tooth face at the contact - passes through the
  pivot of the pawl or slightly on the ratchet-axis side of it. In practice: the pivot lies on
  or near the tangent to the ratchet wheel at the point of engagement, and the loaded tooth
  face is undercut by a few degrees more than the friction angle. The tooth force then holds
  the pawl in the tooth gap or draws it deeper; it must never lift it. In the hoisting sense
  the backs of the teeth lift the pawl and the spring presses it back. The spring only keeps
  the pawl in contact; it must not be needed to hold the load.
- The pawl can be **lifted out of the teeth by hand** (give it a handle or a lug for the
  fingers) and engages again by itself when released.
- The drum, the gear, the ratchet wheel and the crank are secured on their shafts against
  turning and against axial shifting; the pawl is held axially on its pin.
- The side frames are **steel plates** (no castings) with feet; the rope drum is a welded part.
- Prove the design (see *Operating data* and *Load cases*): the hand force, the static load
  safety of the rolling bearings (or the pressure of plain bearings), the shaft diameters, the
  shaft-hub connections and the ratchet teeth, the pawl and the pawl pin.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 2 | Side frame (1.1 at -X, 1.2 at +X) | – | S235JR |
| 2 | 1 | Crank shaft (pinion integral) | – | 16MnCr5 |
| 3 | 1 | Drum shaft | – | C45+QT |
| 4 | 1 | Rope drum (welded) | – | S235JR |
| 5 | 1 | Gear (spur) | – | 16MnCr5 |
| 6 | 1 | Ratchet wheel | – | C45+QT |
| 7 | 1 | Pawl | – | C45+QT |
| 8 | 1 | Pawl pin | – | C45+QT |
| 9 | 1 | Pawl spring | – | EN 10270-1 SH |
| 10 | 1 | Crank | – | S235JR |
| … | … | … | … | … |

Every part that is not in this excerpt (bearings or bushes, spacer bars, bearing covers,
spacers, retaining rings, keys, screws, nuts, washers, the handle grip, …) is chosen by you and
named after its standard or its manufacturer's designation.

## Table 2: Gear data
Spur gears, pressure angle 20°, no profile shift, standard basic rack (ISO 53 profile A).

| Pos. | Gear | Data in the name | Pitch diameter d (mm) | Tip diameter d_a (mm) | Face width b (mm) |
|---|---|---|---|---|---|
| 2 | Pinion (integral with the crank shaft 2) | `z = 17, m_n = 2.5` | 42.50 | 47.50 | 28 |
| 5 | Gear | `z = 137, m_n = 2.5` | 342.50 | 347.50 | 25 |

Centre distance a = 192.5 mm, ratio i = 137 / 17 = 8.059.

## Key dimensions
| Item | Value |
|---|---|
| Drum shaft (3) | on the X axis (y = 0, z = 0) |
| Crank shaft (2) | parallel to X at y = 0, z = +192.5 mm (centre distance a, directly above the drum shaft) |
| Side frames | inner faces in the planes x = -170 mm (1.1) and x = +170 mm (1.2); both shafts are carried in both side frames |
| Rope drum (4) | barrel Ø160 mm between its flanges from x = -150 to x = +40 (rope zone); flanges at most Ø240 mm |
| Spur stage | pinion and gear (5) between the drum and side frame 1.2, within x = +50 ... +170 |
| Ratchet wheel (6), pawl (7), pawl pin (8) | outside side frame 1.2 (x > +170) on the +X end of the crank shaft; the pawl pin is fixed in side frame 1.2 |
| Crank (10) | outside side frame 1.1 on the -X end of the crank shaft; radius 300 mm from the crank shaft axis to the middle of the handle grip; the middle of the grip at x = -290 mm |
| Rope run-off | the rope leaves the underside of the barrel (z = -80) horizontally towards +Y: no spacer bar or other part in its path below the barrel towards +Y over the rope zone |
| Feet | foot plane z = -220 mm (underside of the feet of both side frames), feet within y = -150 ... +150 mm; at least two holes per side frame for foundation bolts; the foot plane is the only mounting interface |
| Envelope | x = -340 ... +260 mm (crank and grip included), z at most +320 mm |

## Operating data
| Quantity | Value |
|---|---|
| rope pull | F = 5000 N |
| lever arm of the rope | 80 mm (the rope force acts at the barrel surface, Ø160) - rope torque on the drum T3 = 400 Nm |
| crank | radius 300 mm; hand force at most **200 N** at the full rope pull while hoisting |
| efficiency rope -> crank | η = 0.85 (count it for the hand force) |
| speeds | crank about 30 1/min when hoisting (by hand), drum 3.72 1/min |
| rolling bearings | hand-operated and slow: static load safety s0 = C0 / P0 ≥ 2 in every load case; no life requirement |
| shaft sizing | equivalent moment M_V = 1.8 · T with T = 60 Nm (crank shaft, largest crank torque) and T = 400 Nm (drum shaft); fatigue strength σ_W = 0.5 R_m of the shaft material (16MnCr5: 500 N/mm², C45+QT: 350 N/mm²); safety S = 3 against the allowable bending stress |
| lubrication | grease (bearings, open spur stage, pawl pin) |

**Load cases**

| Load case | Situation | Forces |
|---|---|---|
| LC1 hoisting | the operator turns the crank in the hoisting sense (crank shaft about +X) against the full rope pull; the pawl rides over the teeth | rope: 5000 N in +Y at the underside of the barrel (y = 0, z = -80), anywhere in the rope zone x = -150 ... +40; hand: up to 200 N at the middle of the grip (x = -290, radius 300), perpendicular to the crank, in any crank position (crank torque up to 60 Nm about +X) |
| LC2 holding | the operator lets go of the crank at full rope pull: the pawl alone holds the load (at any crank position, after the crank shaft has turned back by at most one tooth pitch) | rope as in LC1; no hand force; the rope torque reaches the pawl through the spur stage |

## Task
Design the complete winch and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the axis of the drum shaft (3), midway between the inner
  faces of the side frames. X along both shafts: +X towards side frame 1.2 (ratchet side),
  -X towards side frame 1.1 (crank side). Z points up, away from the foundation. The drum
  shaft (3) lies on the X axis; the crank shaft (2) parallel to it at y = 0, z = +192.5 mm.
  The foot plane is z = -220 mm. The rope runs off the barrel towards +Y.
- **Every part is its own solid body**: frames, brackets, housings, shafts, axles, hubs,
  rollers, covers, bearings, seals, shims, spacers, shaft nuts, retaining rings, keys,
  screws, plugs and every other part.
- **Name every body** with its position number and its name; standard parts and bought
  parts also with their full designation (for example `21 Rolling bearing FAG 6206-C`,
  `22 Retaining ring DIN 471 - 30x1.5`). Parts that occur several times carry an instance
  index (`7.1`, `7.2`). Parts that are not in Table 1 get position numbers above the
  highest number in Table 1.
- **Rolling bearings** are modelled with their catalogue boundary dimensions (bore, outside
  diameter, width or height; for tapered roller bearings also the cup and cone widths).
  Inner and outer ring (shaft and housing washer) may be one body; rolling elements are
  not modelled.
- **Ropes, belts and the load** are not modelled; the task gives where their forces act.
- **Fastener threads** may be shown simplified as cylinders at their nominal diameter.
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
- **Pinion in the shaft's name.** The crank shaft carries the pinion data:
  `2 Crank shaft z = 17, m_n = 2.5`; the gear is named `5 Gear z = 137, m_n = 2.5`.
- **Side frames.** The two side frames are separate bodies `1.1 Side frame` (at -X) and
  `1.2 Side frame` (at +X).
- **Ratchet teeth** are modelled with their real shape - every tooth with its loaded face and
  its back. Unlike the simplified gears, the ratchet wheel needs real teeth for the pawl to
  engage.
- **Modelled position.** The pawl (7) is modelled **engaged**: its face rests on the loaded
  face of a ratchet tooth and its tip lies in the tooth gap. The crank may stand in any
  position.
- **Pawl spring.** The pawl spring (9) is modelled in its installed position, touching the
  pawl and its support; it may be simplified as the solid envelope of its turns (helical
  spring) or as its strip (leaf spring).
