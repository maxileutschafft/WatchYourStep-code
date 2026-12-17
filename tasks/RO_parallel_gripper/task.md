# Design Task — Electric Parallel Gripper

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of an electrically driven,
self-centering two-jaw parallel gripper for an industrial robot. On the left it shows a section
in the plane y = 0 seen from -Y (X to the right, Z up), with rack 4.1 behind the section plane;
on the right a top view seen from +Z (X to the right, Y up) with both racks and both jaws in the
modelled (open) position. The numbers in the figure are the position numbers of the parts list
(Table 1). The sketch is not to scale.

## Function
The gripper is bolted with its adapter plate (2) to the tool flange of a robot. Two base jaws
(3.1, 3.2) carry the gripper fingers (not part of the task) and move symmetrically towards each
other (closing) or away from each other (opening) along X.
- A **servo gearmotor** (bought part, not part of the task) sits in the housing (1) on the gripper
  axis, its shaft pointing to +Z. A **bellows coupling** (bought part, not part of the task)
  connects the motor shaft to the **pinion shaft (5)**.
- The pinion shaft (5) carries an integral **spur pinion** and turns in its own **rolling
  bearings** in the housing (1).
- The pinion meshes with two **racks** on opposite sides of it: rack 4.1 on the +Y side,
  rack 4.2 on the -Y side. Each rack is fastened to one base jaw: rack 4.1 to jaw 3.1 (+X side),
  rack 4.2 to jaw 3.2 (-X side). When the pinion turns, the two racks move in opposite
  directions, and with them the jaws: both jaws always stand at the same distance from the
  gripper axis.
- Each base jaw slides along X on **its own guide** in the housing. The guide holds the jaw in
  every direction except along X and carries all forces and moments the finger puts on the jaw;
  the rack only drives the jaw.
- **End stops** limit the motion of each jaw at both ends of its stroke.

## Notes
- **Guides** are your design (for example a dovetail or T-guide with hardened guide strips, or
  plain bushes on guide rods): there are no linear guides in the parts catalog. Make each jaw
  guide nearly free of play, long enough not to jam under the finger moments (the rack pulls
  the jaw below its guide, the finger loads it far above it), and fasten and locate every guide
  part. Each jaw slides; it does not turn and does not lift.
- The **racks** are separate parts fastened and located on their jaws. Their teeth must stay in
  mesh with the pinion over the whole stroke, and the two racks must be placed so that the jaws
  are symmetric to the gripper axis in every position.
- The **pinion shaft (5)** runs in two rolling bearing locations in a **locating/floating
  arrangement**. Choose the bearings and prove them for the operating data. The pinion's only
  axial guidance is the locating bearing.
- **End stops** for each jaw at both ends of its stroke: the jaw must be stopped at most 1 mm
  beyond each stroke end (closed and open), it must not touch a stop within the stroke, and a
  stop must take the force the gearmotor's peak torque puts on one rack (one jaw driven alone
  into its stop).
- Prove that the gearmotor's peak torque reaches the gripping force with your guide (friction
  in the guides under the finger moment) and that the pinion and racks carry it.
- The housing (1) and the adapter plate (2) are machined from aluminum alloy; there are no
  castings in this assembly. Pinion and racks run inside the housing. Grease lubrication; no
  oil space and no shaft seals are required.
- The motor space must hold the gearmotor's envelope, its centering and its four screws (Key
  dimensions), and lead the motor cable out through a passage Ø10 in the housing wall on the
  -Y side.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | Housing | – | EN AW-7075-T6 |
| 2 | 1 | Adapter plate (robot flange interface) | – | EN AW-6082-T6 |
| 3 | 2 | Base jaw (3.1 at +X, 3.2 at -X) | – | 16MnCr5, case hardened |
| 4 | 2 | Rack (4.1 on jaw 3.1, 4.2 on jaw 3.2) | – | 16MnCr5, case hardened |
| 5 | 1 | Pinion shaft (pinion integral) | – | 16MnCr5, case hardened |
| … | … | … | … | … |

Every part that is not in this excerpt (bearings, guide strips or rods, end stops, covers,
spacers, retaining rings, screws, dowel pins, …) is chosen by you and named after its standard or
its manufacturer's designation.

## Table 2: Gear data
| Pos. | Gear | Data in the name | Geometry | Note |
|------|------|------------------|----------|------|
| 5 | Spur pinion, integral with the pinion shaft 5 | z = 20, m_n = 1.25 | d = 25, d_a = 27.5 | straight teeth, zero profile shift; the data go into the name of shaft 5 |
| 4 | Racks 4.1 and 4.2 (each) | z = 10, m = 1.25 | pitch lines at y = +12.5 (4.1) and y = -12.5 (4.2) | straight teeth, 10 teeth over a toothed length of 39.3 mm |

## Key dimensions
| Item | Value |
|---|---|
| Gripper axis | the Z axis; the pinion shaft (5) lies on it |
| Pinion and racks | common mid-plane z = 131; rack pitch lines parallel to X at y = +12.5 (rack 4.1) and y = -12.5 (rack 4.2) |
| Stroke | 20 mm per jaw (40 mm in total) |
| Jaw positions | inner faces of the jaws (the faces towards the gripper axis) at x = ±3 when closed and x = ±23 when open; jaw 3.1 on the +X side |
| Jaw top faces (finger interface) | plane z = 170; on each jaw a flat interface centered 25 mm outboard of its inner face (x = ±48 when open, at y = 0): two tapped holes M5 × 10 deep at ±10 mm along X from the interface center and two pin holes Ø4 H7 × 6 deep at y = ±10 on the interface center |
| Gripping point | on each finger 60 mm above the jaw top face (z = 230), at y = 0 and at x of the jaw's inner face |
| Robot interface (adapter plate 2) | mounting face in the plane z = 0, facing -Z, pattern of ISO 9409-1-50-4-M6: four through holes Ø6.6 for M6 socket head screws on a bolt circle Ø50 at 45° to the X and Y axes; centering spigot Ø31.5 h7, 4 mm high (z = -4 … 0); pin hole Ø6 H7 on the bolt circle at +X (x = 25, y = 0); the only mounting interface |
| Gearmotor (not modelled) | envelope 42 × 42 mm square centered on the Z axis, z = +14 … +80; mounting face in the plane z = 80 facing +Z, centering spigot Ø22 h7 × 2 mm (z = 80 … 82); four through holes for M3 in its flange on a 31 mm square (screwed from below into the housing); smooth shaft Ø8 h6 on the Z axis up to z = 96 |
| Bellows coupling (not modelled) | envelope Ø28 on the Z axis, z = 80 … 114: no part inside it except the motor shaft and the pinion shaft |
| Coupling journal of the pinion shaft (5) | Ø10 h6 × 12 mm at its -Z end, end face in the plane z = 98 |
| Envelope | every part within \|x\| ≤ 75, \|y\| ≤ 35 and z = -4 … 170 (jaws in any position) |

## Operating data
| Quantity | Value |
|---|---|
| gripping force | F_G = 600 N = sum of both jaw forces (300 N per jaw), at the gripping point, along X; external gripping (closing) and internal gripping (opening) |
| finger loads (per jaw, acting together with the gripping force) | ±100 N along Y and ±200 N along Z at the gripping point (part weight, robot accelerations) |
| jaw speed | 40 mm/s |
| gearmotor | peak output torque 12 Nm in both senses (current-limited; the current limit sets the gripping force); the peak torque can act on one rack alone (part off center, one jaw at its end stop) |
| guide friction / mesh efficiency (for the torque proof) | μ = 0.10 (hardened steel on steel, greased) / η = 0.97 |
| rolling bearings | rated statically: s0 = C0 / P0 ≥ 2 with the peak torque on one rack; no life requirement (the pinion turns about a quarter turn per stroke and holds the force at rest) |
| pinion shaft sizing | equivalent moment M_V = 1.2 T with T = 12 Nm; 16MnCr5, σ_W = 500 N/mm², S = 3 against the allowable bending stress (Maschinenelemente 1, Eq. 17.10) |
| lubrication | grease (guides, rack and pinion, bearings) |

## Task
Design the complete parallel gripper and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the gripper axis in the robot mounting face of the adapter
  plate (2). Z along the gripper axis, pointing away from the robot towards the fingers. X along
  the stroke of the jaws; base jaw 3.1 lies on the +X side, 3.2 on the -X side. Y = Z × X:
  rack 4.1 meshes with the pinion on the +Y side, rack 4.2 on the -Y side. The pinion shaft (5)
  lies on the Z axis.
- **Every part is its own solid body**: housing, adapter plate, base jaws, racks, pinion
  shaft, guides, end stops, covers, bearings, retaining rings, screws, pins and every other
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
- **Racks** are modelled simplified like the gears, without teeth: a straight bar whose toothed
  zone is bounded by the tip plane (at 11.25 mm from the pinion axis, h_a = m) over the face
  width and the toothed length. Each rack carries its gear data in its name, for example
  `4.1 Rack z = 10, m = 1.25`.
- **Modelled position.** The jaws are modelled open: inner faces at x = +23 (jaw 3.1) and
  x = -23 (jaw 3.2). From there each jaw with its rack moves 20 mm towards the gripper axis
  (closed: inner faces at x = ±3) while the pinion shaft turns.
- **Base jaws and racks** carry their instance index: `3.1`, `3.2`, `4.1`, `4.2`.
- **Not modelled:** the gearmotor and its screws, the bellows coupling, the robot flange and
  its screws, the fingers and the gripped part.
