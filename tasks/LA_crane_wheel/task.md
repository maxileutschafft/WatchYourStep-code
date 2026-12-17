# Design Task — Crane Travel Wheel in an End Carriage

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of one travel wheel of an
overhead travelling crane as a section in the vertical plane through the wheel axis (Y to the
right, along the axle; Z up). The numbers in the figure are the position numbers of the parts
list (Table 1). The sketch is not to scale; it shows the function, not how the parts are
shaped, fixed or secured. The bearing symbols mark the two bearing locations of the wheel, not
their type.

## Function
The end carriage of the crane runs on a rail along X. The part to design is one of its wheel
units.
- The wheel (2) has a cylindrical tread and a flange on each side; the flanges guide it on the
  rail. It rolls on the rail head and carries the wheel load into the end carriage.
- The wheel turns on rolling bearings on the **axle** (3). The axle **stands still**: it sits in
  bores of the two vertical webs of the end carriage (1) and is held there by the retainer
  plates (4.1, 4.2), which are bolted to the outside faces of the webs.
- The end carriage (1) is a welded box. Its top face is the mounting face to the crane girder,
  which is not part of the task.
- The wheel load goes from the rail into the tread, through the wheel and its bearings into
  the axle, and from the axle into the two webs. A lateral force from the rail on a flange
  goes the same way; its axial part reaches the carriage through the axle and a retainer plate.

## Notes
- Choose the **bearings** of the wheel yourself (type, size, arrangement) and prove their
  life for the load cases (*Operating data*). Size the axle for the bending from the load
  cases.
- **Functions beyond the load cases:**
  - The axle (3) is held in the webs **against turning and against axial movement in both
    directions** by the retainer plates (4.1, 4.2).
  - The wheel is held axially **in both directions**: the lateral force acts either way.
  - **Maintenance:** after one retainer plate is removed and the axle is pulled out sideways
    through its web bore, the wheel **together with its bearings** can be lowered out of the
    carriage between the webs as one unit. Design the carriage so that nothing blocks this.
    Put it together in the reverse order.
  - The bearings are **grease-lubricated** and **sealed** on both sides of the wheel against
    dirt and water from the track.
- The end carriage (1) is a welded part: model it as one body (welds not modelled). Its webs
  may be reinforced around the axle bores.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | End carriage (welded) | – | S355J2 |
| 2 | 1 | Wheel | – | 42CrMo4+QT |
| 3 | 1 | Axle | – | C45+QT |
| 4 | 2 | Retainer plate | – | S235JR |
| … | … | … | … | … |

Every part that is not in this excerpt (bearings, spacer sleeves, covers, seals, retaining
rings, shims, screws, washers, grease nipples, …) is chosen by you and named after its
standard or its manufacturer's designation.

## Key dimensions
| Item | Value |
|---|---|
| Wheel axis | the Y axis (x = 0, z = 0); the axle (3) lies on it |
| Origin | on the wheel axis in the wheel's mid-plane; the centre line of the rail lies in the plane y = 0 and runs along X |
| Rail | rail head top in the plane z = -125 (the tread rolls on it), head width 50 mm; the rail is not modelled |
| Wheel (2) | cylindrical tread Ø250 mm, 70 mm wide between the flanges (y = -35 ... +35), flanges Ø300 mm on both sides; the wheel and every part that turns with it lie within y = -65 ... +65 |
| Webs of the end carriage (1) | two vertical plates parallel to the XZ plane with their inner faces at y = -80 and y = +80; the axle passes through both |
| Mounting face | the top face of the end carriage in the plane z = +200, with at least 4 through holes Ø22 mm for M20 bolts to the crane girder |
| End carriage (1) | the modelled piece spans x = -300 ... +300 (closed by end plates); its lowest point at z ≥ -100 (at least 25 mm above the rail top) |
| Width | the end carriage with the axle ends, the retainer plates and their screws within y = -130 ... +130 |

## Operating data
**Load cases** (forces that the rail exerts on the wheel, in the coordinates of *Key dimensions*):

| Load case | Force on the wheel F (N) | Point of action (mm) | Wheel speed |
|---|---|---|---|
| LC1 travel | (0, 0, +40 000): wheel load 40 kN, upwards | tread contact point (0, 0, -125) | 64 1/min |
| LC2 skewing | (0, +4 000, +40 000) or (0, -4 000, +40 000): the wheel load with a lateral flange force of 4 kN along the axle, in either direction | at the tread radius, point (0, 0, -125) | 64 1/min |

| Quantity | Value |
|---|---|
| wheel speed | n = 64 1/min (travel speed about 50 m/min at the tread Ø250) |
| required nominal bearing life | L_h10 ≥ 10 000 h, with the less favourable load case acting over the whole life |
| lubrication | grease |

## Task
Design the complete wheel unit with its piece of the end carriage and build it as an assembly
in CAD.

## What to model
- **Coordinate system.** Origin on the wheel axis in the wheel's mid-plane. Y along the axle
  (the wheel axis), X along the rail (the travel direction), Z up. The wheel (2) and the axle
  (3) lie on the Y axis (x = 0, z = 0); the rail head top is the plane z = -125, the top face
  of the end carriage (1) the plane z = +200.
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
- **Rail.** The rail is not modelled; the load cases give where its forces act.
- **Wheel.** Model the tread and the flanges as solids of revolution about the Y axis
  (cylindrical tread, flanges with their flanks as you design them); the wheel (2) is one
  body. Any angular position of the wheel.
