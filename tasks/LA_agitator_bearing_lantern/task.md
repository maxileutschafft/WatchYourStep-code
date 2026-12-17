# Design Task — Agitator Shaft with Bearing Lantern

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of the bearing unit of a
top-entry agitator as a section in the vertical plane through the shaft axis (X to the right,
Z up). The numbers in the figure are the position numbers of the parts list (Table 1). The
two bearing symbols mark the two bearing LOCATIONS of the shaft; they say nothing about the
bearing type or arrangement. The sketch is not to scale; it shows the function, not how the
parts are shaped, fixed or secured.

## Function
An agitator stirs the content of a closed vessel. Its shaft enters the vessel from above
through a nozzle in the vessel lid.
- The bearing lantern (1) is a casting. It stands with its lower flange on the flange of the
  vessel nozzle and is bolted to it. It carries the agitator shaft (2) in two bearing
  locations and forms the housing of the bearings.
- The agitator shaft (2) is vertical. Its upper end carries the coupling hub (3), the
  shaft-side half of a flexible coupling. A geared motor on a separate motor stand (not part
  of the task) drives the shaft through the motor-side coupling half, which is not modelled
  either.
- The lower end of the shaft hangs through the nozzle into the vessel and carries the
  impeller (not modelled). The impeller loads the shaft with the torque, an axial force (down
  or up, depending on the operating state) and a radial force (*Operating data*).
- The upper bearing cover (4) closes the lantern at the top, where the shaft leaves it towards
  the coupling. The lower bearing cover (5) closes it at the bottom, where the shaft leaves it
  towards the vessel, and carries the shaft seal there.
- The forces of the impeller go from the shaft through the bearings into the lantern and from
  its flange into the vessel nozzle.

## Notes
- Choose the **bearings** (type, size) and the **bearing arrangement** yourself and prove the
  required nominal life in **every load case** of the *Operating data*.
- The shaft must be **held axially in both directions**: it must neither drop into the vessel
  (load case LC1) nor rise (load case LC2), also when the agitator stands still and the shaft
  is unloaded.
- **Lubrication:** grease is intended; an oil filling is your choice, then the oil space must
  be closed and sealed.
- **Shaft seal towards the vessel:** where the shaft leaves the lantern at the bottom, a shaft
  seal in the lower bearing cover (5) keeps the vessel's vapours and splashes out of the
  bearings and the lubricant in. The vessel is not under pressure.
- **Top exit:** where the shaft leaves the lantern at the top, the upper bearing cover (4)
  seals the shaft against dust and keeps the lubricant in.
- The **lantern flange** is the mounting face: a flat face with the hole pattern of the
  nozzle flange (*Key dimensions*). It is the lowest face of the lantern (no spigot); only the
  shaft reaches below it, through the nozzle into the vessel.
- The coupling hub (3) transmits the full torque to the shaft and is secured on it axially.
- Where your arrangement needs it, make sure that the bearing play can be adjusted.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | Bearing lantern | – | EN-GJL-250 |
| 2 | 1 | Agitator shaft | – | C45+QT |
| 3 | 1 | Coupling hub | – | C45+N |
| 4 | 1 | Upper bearing cover | – | S235JR |
| 5 | 1 | Lower bearing cover | – | S235JR |
| … | … | … | … | … |

Every part that is not in this excerpt (bearings, shaft nuts, lock washers, retaining rings,
spacers, shims, seals, keys, screws, washers, …) is chosen by you and named after its
standard or its manufacturer's designation.

## Key dimensions
| Item | Value |
|---|---|
| Shaft axis | the Z axis (x = 0, y = 0); Z points up |
| Mounting face | the underside of the lantern flange is the plane z = 0; it is the lowest face of the lantern (1) |
| Lantern flange | flange of EN 1092-1 DN 150 PN 10: outside diameter 285 mm, 8 through holes Ø22 mm (bolts M20) on the pitch circle Ø240 mm, holes off the X and Y axes (22.5° from the X axis) |
| Vessel nozzle | free bore Ø160 mm below the flange face; only the shaft (2) passes through it |
| Lantern envelope | the lantern (1) with the upper bearing cover (4) between z = 0 and z = +450 mm, within the flange diameter Ø285 mm |
| Bearing spacing | the two bearing locations of the shaft (2) at least 300 mm apart (centre to centre) |
| Coupling hub (3) | upper face (interface to the motor-side coupling half) in the plane z = +540 mm; outside diameter at most 160 mm |
| Shaft (2) | lower end in the plane z = -940 mm; the impeller hub (not modelled) sits on the shaft between z = -940 and z = -860 mm |
| Impeller forces | act on the shaft axis at z = -900 mm (the point (0, 0, -900)) |

## Operating data
| Quantity | Value |
|---|---|
| shaft speed | n = 150 1/min, constant |
| torque | T = 400 Nm, from the coupling hub (3) to the impeller |
| required nominal bearing life | L_h10 = 30 000 h in each load case (each as if it acted all the time) |
| application factor | K_A = 1 (the load cases already contain the fluctuation of the hydraulic forces) |
| lubrication | grease (or oil, your choice) |

**Load cases** (forces on the shaft from the impeller, at the point (0, 0, -900); the radial
force can act in any horizontal direction):

| Load case | Axial force F_a | Radial force F_r | Torque | Speed |
|---|---|---|---|---|
| LC1 down thrust (weight of shaft and impeller + hydraulic thrust) | 5000 N towards -Z | 1500 N, horizontal, any direction | 400 Nm | 150 1/min |
| LC2 up thrust (lifting when the vessel is flooded) | 3000 N towards +Z | 1500 N, horizontal, any direction | 400 Nm | 150 1/min |

Functions beyond the load cases: the shaft is held axially in both directions also without
load; both shaft exits are sealed; the lantern is bolted to the nozzle flange.

## Task
Design the complete bearing unit (lantern, shaft with its bearings, covers, seals and the
coupling hub) and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the shaft axis in the mounting face of the lantern flange
  (its underside, which sits on the vessel nozzle). Z along the shaft axis, pointing up
  (away from the vessel); X and Y horizontal, the flange holes 22.5° off the X axis. The
  vessel lies below z = 0; the shaft (2) runs from z = -940 to the coupling hub (3) at the
  top.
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
- **Not modelled:** the vessel and its nozzle, the bolts of the nozzle flange (the through
  holes in the lantern flange are modelled), the impeller with its hub, the motor-side
  coupling half and the geared motor.
- **Shaft ends.** The lower shaft end carries the seat of the impeller hub (z = -940 ... -860)
  as you design it (for example a cylindrical seat with a keyway); the upper end carries the
  coupling hub (3), whose upper face lies in the plane z = +540.
