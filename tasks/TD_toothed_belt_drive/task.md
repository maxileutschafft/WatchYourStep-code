# Design Task — Toothed Belt Drive of a Fan

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of a toothed belt drive between
a flange-mounted electric motor and the drive shaft of a centrifugal fan, in two views: the
front view from -Y onto the belt plane (X to the right, Z up) and the top view from +Z (X to
the right, Y up). The numbers in the figure are the position numbers of the parts list
(Table 1). The sketch is not to scale; it shows the function, not how the parts are shaped,
fixed or secured. The tensioner arm (9) is drawn as a line with a fixed pivot; its kind of
guidance (pivot or slide) and its lock are your design. The bearing types are not shown.

## Function
The drive turns the fan at a fixed speed ratio, without slip.
- The electric motor (10) is bolted with its B5 flange to the motor bracket (11). Its shaft
  end carries the motor pulley (5). The motor drives.
- A toothed belt (6) of the profile HTD 8M runs over the motor pulley (5) and the driven
  pulley (4). The driven pulley sits on the end of the driven shaft (3), which turns on rolling
  bearings at two bearing locations in the bearing block (2).
- At the other end of the driven shaft (+Y) a flexible coupling (not part of the task) connects
  the shaft to the fan. The coupling transmits only torque.
- The idler pulley (7) is a toothed pulley inside the belt loop. It presses on the slack span
  (the upper span, see *Operating data*) from inside and so sets the belt tension. It turns on
  its own rolling bearings on the idler axle (8), which the tensioner arm (9) carries. The arm
  can be set to move the idler and can be locked in any position of its range.
- The motor bracket (11) and the bearing block (2) are bolted to the common base plate (1),
  which rests on the foundation.
- The belt pull goes from the pulleys through the shafts and the bearings into the bracket
  and the bearing block, and from there through the base plate into the foundation.

## Notes
- The bearing block (2) is a **casting**. The base plate (1), the motor bracket (11) and the
  tensioner arm (9) are steel parts; bolt them, do not weld them to each other.
- **Speed ratio.** The fan must turn at n2 = 960 1/min with the motor at n1 = 1440 1/min: the
  ratio i = z2/z1 = 1.5, exactly. Use the pulleys of Table 2.
- **Center distance and belt length.** Choose the center distance e between the motor axis and
  the axis of the driven shaft within 380 to 420 mm, and the belt from the pitch lengths the
  supplier stocks (Table 2). The belt is endless: its pitch length is fixed, so the center
  distance, the idler position and the belt length must fit together (see *What to model*).
- **Tensioner.** From its running position the tensioner must be able to move the idler so
  that the belt's path becomes at least 36 mm shorter (0.03 L_w) and at
  least 12 mm longer (0.01 L_w; reserve for elongation and re-tensioning). The arm is locked
  by clamping or by a form fit; a locked arm holds the idler in place under the belt force.
- **Alignment.** The pulleys (4), (5) and the idler (7) run in one plane: their toothed zones
  are symmetric to the belt mid-plane y = 0, and all three axes are parallel to Y.
- **Flanges.** The belt is guided sideways by flanges: at least one of the two pulleys (4) and
  (5) has a flange on both sides of the belt. A flange reaches 1 to 2 mm beyond the belt back
  (Table 2). The idler needs no flanges.
- Choose the **bearings** of the driven shaft (3) and of the idler (7) yourself (type, size,
  arrangement) and prove their nominal life (*Operating data*). The bearings are greased. Seal
  both exits of the driven shaft from the bearing block with **radial shaft seals**.
- Fasten the pulleys (4) and (5) on their shafts so that they transmit the torque and are held
  axially; the kind of shaft-hub connection is your choice.
- A belt guard is not part of the task: do not model one.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | Base plate | – | S235JR |
| 2 | 1 | Bearing block | – | EN-GJL-250 |
| 3 | 1 | Driven shaft | – | C45+QT |
| 4 | 1 | Driven pulley | – | C45 |
| 5 | 1 | Motor pulley | – | C45 |
| 6 | 1 | Toothed belt | HTD 8M | CR with glass cord |
| 7 | 1 | Idler pulley | – | C45 |
| 8 | 1 | Idler axle | – | C45 |
| 9 | 1 | Tensioner arm | – | S235JR |
| 10 | 1 | Electric motor IEC 100L B5 | – | bought part |
| 11 | 1 | Motor bracket | – | S235JR |
| … | … | … | … | … |

Every part that is not in this excerpt (bearings, covers, seals, spacers, retaining rings,
keys, end washers, screws, nuts, washers, pins, …) is chosen by you and named after its
standard or its manufacturer's designation.

## Table 2: Belt and pulley data
| Pos. | Part | Data in the name | Teeth | Pitch diameter d_w (mm) | Outside diameter d_a (mm) | Flange outside diameter (mm) |
|---|---|---|---|---|---|---|
| 5 | Motor pulley | `HTD 8M z = 36` | 36 | 91.67 | 90.30 | 96.7 ... 98.7 |
| 4 | Driven pulley | `HTD 8M z = 54` | 54 | 137.51 | 136.14 | 142.5 ... 144.5 |
| 7 | Idler pulley (toothed, no flanges) | `HTD 8M z = 40` | 40 | 101.86 | 100.49 | – |
| 6 | Toothed belt | `<L_w>-8M-30`, e.g. `1200-8M-30` | L_w / 8 | – | – | – |

- Profile HTD 8M: pitch p = 8 mm; d_w = z p / π; d_a = d_w - 2u with the pitch line
  differential u = 0.686 mm. Belt height 5.6 mm, tooth height 3.4 mm, so the belt body from
  the tooth land to the back is 2.2 mm thick. Belt width 30 mm.
- Pitch lengths L_w the supplier stocks: 1120, 1200 and 1280 mm (140, 150 and 160 teeth).
- Toothed width of each pulley: at least 32 mm between flanges, at least 38 mm on a pulley
  without flanges.

## Key dimensions
| Item | Value |
|---|---|
| Driven shaft (3) | on the Y axis (x = 0, z = 0); the pulley end at -Y, the coupling end at +Y; the shaft end for the coupling reaches to y = +320 mm |
| Belt plane | the belt mid-plane is the plane y = 0; the belt lies within y = -15 ... +15 mm |
| Motor axis | parallel to Y at x = -e, z = 0 (both axes at the same height); e = 380 ... 420 mm, your choice |
| Base plate (1) | top face in the plane z = -160 (both axes 160 mm above it); it rests with its underside on the foundation and has at least four through holes for the foundation bolts |
| Motor (10), IEC 100L, flange FF215 | flange face (the face that bears on the bracket) in the plane y = +45 mm, the motor body toward +Y. Flange: outside diameter 250 mm, 12 mm thick; spigot 180 j6 × 4 mm in front of the flange face (toward -Y); four through holes Ø15 mm on a bolt circle Ø215 mm at 45° to the X and Z axes. Body: cylinder Ø200 mm from the back of the flange to y = +345 mm. Shaft end: Ø28 j6 × 60 mm from the flange face (y = +45 ... -15 mm), keyway for a parallel key DIN 6885 A 8x7, tapped center hole M10 × 22 mm deep in its end face |
| Idler (7) | inside the belt loop on the upper span; its position along the span is your choice |

## Operating data
| Quantity | Value |
|---|---|
| motor power | P = 3.0 kW at n1 = 1440 1/min: motor torque T1 = 19.9 Nm |
| sense of rotation | the motor turns clockwise seen from -Y (about +Y): the lower span is the tight span, the upper span the slack span |
| fan speed | n2 = 960 1/min: torque on the driven shaft T2 = 29.84 Nm (at the coupling end) |
| idler speed | n = 1296 1/min |
| operating factor | C_B = 1.5 (fan, three-phase motor, 10 to 16 h per day) |
| required nominal bearing life | L_h10 = 40000 h for the bearings of the driven shaft (3) and of the idler (7) |
| belt pull on the driven pulley (4) | 521 N in the belt mid-plane y = 0, toward the motor (-X); design value for the bearings and the shaft |
| radial force on the idler (7) | 521 N in the belt mid-plane y = 0; design value for the idler bearings |
| lubrication | grease |

## Task
Design the complete belt drive with its base plate, motor bracket, bearing block and
tensioner, and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the axis of the driven shaft (3) in the belt mid-plane.
  Y along the shafts, +Y from the belt toward the bearing block (2) and the coupling end of
  the shaft; Z points up, away from the base plate; X completes the right-handed system (the
  motor lies at -X). The driven shaft (3) lies on the Y axis; the motor axis at x = -e, z = 0.
  The top face of the base plate (1) lies in the plane z = -160.
- **Every part is its own solid body**: base plate, bearing block, motor bracket, shafts,
  pulleys, belt, idler axle, tensioner arm, motor, covers, bearings, seals, spacers, shaft
  nuts, retaining rings, keys, screws and every other part.
- **Name every body** with its position number and its name; standard parts and bought
  parts also with their full designation (for example `21 Rolling bearing FAG 6212`,
  `22 Retaining ring DIN 471 - 60x2`). Parts that occur several times carry an instance
  index (`7.1`, `7.2`). Parts that are not in Table 1 get position numbers above the
  highest number in Table 1.
- **Rolling bearings** are modeled with their catalog boundary dimensions (bore, outside
  diameter, width; for tapered roller bearings also the cup and cone widths). Inner and
  outer ring may be one body; rolling elements are not modeled.
- **Threads** may be shown simplified as cylinders at their nominal diameter.
- **Toothed pulleys** are modeled simplified, without teeth: the toothed zone is a cylinder of
  the outside diameter d_a over the toothed width; flanges, hub and web as designed. Each
  pulley carries its data from Table 2 in its name, for example `5 Motor pulley HTD 8M z =
  36`.
- **Toothed belt.** Model the belt (6) as one closed, smooth band without teeth, 30 mm wide
  (y = -15 ... +15) and 2.2 mm thick: its inner face lies on the outside diameter d_a of the
  pulleys (4), (5) and of the idler (7) over the arcs it wraps them, and runs as straight spans
  tangent to them in between. Its pitch line lies 0.686 mm outside its inner face; the length
  of the pitch line is the belt's pitch length L_w (±0.5 mm). Name it with its designation,
  for example `6 Toothed belt 1200-8M-30`.
- **Running position.** Model the drive in its running position: the belt tensioned at its
  pitch length, the idler set accordingly and the tensioner arm locked there.
- **Electric motor.** Model the motor (10) as ONE body with the dimensions of *Key
  dimensions* (flange with spigot and holes, body cylinder, shaft end with keyway and
  tapped center hole); its inside is not modeled.
