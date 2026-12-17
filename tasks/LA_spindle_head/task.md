# Design Task — Machine-Tool Spindle Head

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of the spindle head of a
milling and drilling machine as a section in the vertical plane through the spindle axis
(X to the right, towards the spindle nose; Z up). The numbers in the figure are the position
numbers of the parts list (Table 1). The sketch is not to scale; it shows the function, not
how the parts are shaped, fixed or secured. The two bearing locations of the spindle are
drawn alike: their type is not shown.

## Function
The spindle head carries and drives the tool of the machine.
- The main spindle (2) carries the tool in its nose at +X: a tool holder with a 7:24 steep
  taper shank SK40 sits in the taper bore of the spindle nose and is pulled in by a drawbar
  running through the spindle. The tool holder, the drawbar and its clamping are not part of
  the task.
- An electric motor above the spindle head (not part of the task) drives the spindle by a
  V-belt on the belt pulley (5), which is fixed on the rear end of the spindle (-X). The belt
  is not modelled.
- The spindle turns in the spindle housing (1) on rolling bearings at two bearing locations,
  one near the nose and one near the rear end. The front cover (3) closes the housing at the
  nose, the rear cover (4) at the pulley end; the spindle leaves the housing through both
  covers.
- The cutting forces act on the nose. They go from the spindle through the bearings into the
  housing and through its foot into the machine. The belt pull acts on the pulley and goes the
  same way.

## Notes
- The spindle housing (1) is a **casting**. It stands with its foot on the machine and is
  held there by bolts through the foot; the machine itself is not part of the task.
- Choose the **bearings** yourself (type, size and the details of the arrangement) and prove
  their nominal life in every load case (*Operating data*).
- The spindle must run **without play**, radially and axially, in both axial directions: the
  bearings are preloaded, and the **preload must be adjustable** (shaft nut, ground spacers or
  shims).
- **Thermal growth.** In operation the spindle warms up more than the housing. The nose must
  keep its axial position: locate the spindle axially at the **front** bearing location (near
  the nose), so that the spindle grows towards the rear. The rear bearing location must allow
  this growth without an axial load on the bearings.
- **Sealing.** The bearings are grease-lubricated for life. Seal both exits of the spindle
  from the housing (at the nose and at the pulley end) against dust and coolant with **radial
  shaft seals**: each seal touches the spindle (or a part fixed on it) and sits in the cover.
  A labyrinth or flinger in front of a seal is allowed in addition.
- The **belt pulley** (5) transmits the drive torque to the spindle.
- Make sure that the preload can be set.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | Spindle housing | – | EN-GJL-250 |
| 2 | 1 | Main spindle | – | 16MnCr5 |
| 3 | 1 | Front cover | – | S235JR |
| 4 | 1 | Rear cover | – | S235JR |
| 5 | 1 | Belt pulley | – | EN-GJL-250 |
| … | … | … | … | … |

Every part that is not in this excerpt (bearings, shaft nuts, lock washers, spacers, shims,
seals, retaining rings, keys, screws, …) is chosen by you and named after its standard or its
manufacturer's designation.

## Key dimensions
| Item | Value |
|---|---|
| Spindle axis | on the X axis (y = 0, z = 0); +X points towards the spindle nose (the tool) |
| Spindle nose | the nose face of the spindle (2) is the plane x = 0 |
| Taper bore | steep taper SK40 (ISO 297, size 40): diameter 44.45 mm in the nose face, taper 7:24, depth at least 70 mm; behind it a through bore of at least 18 mm diameter for the drawbar, through the whole spindle |
| Length | the housing (1) with the covers (3) and (4) lies between x = -10 and x = -410 mm; the nose projects in front of it |
| Belt pulley (5) | pitch diameter 160 mm, mid-plane at x = -450 mm, width at most 60 mm |
| Foot | the underside of the housing foot is the plane z = -160 (axis height 160 mm); the foot lies within y = -130 ... +130 mm and has at least four through holes for the fixing bolts |
| Motor | above the spindle head: the belt runs up from the pulley (+Z) |

## Operating data
| Quantity | Value |
|---|---|
| spindle speed | n = 1500 1/min (design point, every load case) |
| drive power | 7.5 kW at the design point: spindle torque T = 47.8 Nm |
| required nominal bearing life | L_h10 = 20000 h in every load case at n = 1500 1/min |
| lubrication | grease, for life |
| spindle material | 16MnCr5, case-hardened |

**Load cases.** Coordinates as in *What to model*; forces in N. The nose forces act at the
centre of the nose face, the point (0, 0, 0); the belt pull acts on the axis in the
mid-plane of the pulley, the point (-450, 0, 0).

| Load case | Nose forces at (0, 0, 0) | Belt pull at (-450, 0, 0) | Torque | Speed |
|---|---|---|---|---|
| LC1 milling | radial 3000 N in any direction perpendicular to the axis (it turns with the cutter engagement), together with axial 2000 N in either direction (+X or -X) | 1500 N in +Z | 47.8 Nm | 1500 1/min |
| LC2 drilling | axial 5000 N in -X (pushing the spindle into the housing), no radial force | 1500 N in +Z | 47.8 Nm | 1500 1/min |

**Functions beyond the load cases.**
- The spindle runs without play in both axial directions and radially; the bearing preload
  is adjustable.
- The spindle is located axially at the front bearing location; its thermal growth goes to
  the rear and does not load the bearings.
- Both exits of the spindle are sealed with radial shaft seals; the bearings are greased.
- The belt pulley can be taken off the spindle end without opening the housing.

## Task
Design the complete spindle head and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the spindle axis in the nose face of the spindle (2).
  X along the spindle axis, +X towards the nose (the tool); Z points up, away from the foot.
  The spindle (2) lies on the X axis (y = 0, z = 0); the belt pulley (5) is at its -X end.
  The underside of the housing foot lies in the plane z = -160.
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
- **Taper bore.** Model the SK40 taper bore as a conical bore and the drawbar bore as a plain
  bore; the tool holder, the drawbar and its clamping are not modelled.
- **Belt pulley.** Model the pulley (5) as you design it (hub, web or disc, rim); the belt
  grooves may be left out - the rim may be a cylinder.
