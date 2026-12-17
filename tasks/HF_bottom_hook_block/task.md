# Design Task — Bottom Hook Block with Load Hook

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of the bottom hook block of a
crane hoist as a view along +Y onto the vertical plane through the sheave axle (X to the
right, Z up). The numbers in the figure are the position numbers of the parts list
(Table 1). The sketch is not to scale; it shows the function, not how the parts are shaped,
fixed or secured. For the sketch the hook is drawn in the plane of the figure.

## Function
The bottom block hangs in four strands of the hoist rope and carries the load on its hook.
- Two rope sheaves (3.1, 3.2) turn on a common **sheave axle** (2). Each sheave carries two
  vertical rope strands that leave it upwards. The ropes and the hoist above the block are
  not part of the task.
- The axle (2) stands still: it is held in the two **side plates** (1.1, 1.2), which form the
  frame of the block. The side plates are bolted together by **spacer bolts** to one rigid
  frame.
- The **crosshead** (4) lies below the sheaves, parallel to the sheave axle. Its two ends
  are held in the side plates, in which it can pivot about its own axis, so that the hook
  swings into the direction of the load across the axle.
- The **load hook** (5) hangs in a vertical bore of the crosshead. Its shank carries an M36
  thread at its upper end; the **hook nut** (6) on this thread rests on a **thrust bearing**
  on the top of the crosshead. The hook can therefore be turned about its vertical axis
  under load.
- Load path: load -> hook (5) -> hook nut (6) -> thrust bearing -> crosshead (4) -> side
  plates (1) -> sheave axle (2) -> sheave bearings -> sheaves (3) -> rope strands.

## Notes
- The side plates (1) are cut from plate, the sheaves (3) are **castings**, the crosshead
  (4) and the hook nut (6) are machined from steel, the hook (5) is forged.
- Choose the **bearings** of the sheaves and of the hook yourself (type, size, arrangement)
  and prove them for the load cases of the *Operating data*: the sheave bearings by their
  nominal life, the hook's thrust bearing by its static load safety.
- The sheaves turn **independently** of each other on the axle. They must not shift along
  the axle (held in both axial directions), and their bearings are grease-lubricated and
  protected against dirt.
- The sheave axle (2) is secured in the side plates against **turning and axial shifting**.
- The crosshead (4) is held in the side plates in both axial directions and can **pivot**
  about its axis.
- The hook (5) **turns about its vertical axis under load** (by hand, slowly). It is held
  axially in both directions: downwards by the hook nut (6) on the thrust bearing, so that
  it cannot fall out of the unloaded block; upwards (hook set down on the ground and pushed
  up) by a stop, so that it cannot rise out of its bearing seat.
- The hook nut (6) is **secured against turning** on the hook shank by a form fit.
- The four rope strands run vertically upwards from the sheaves in their mid-planes, at
  y = −115 and y = +115 (rope Ø10 on the pitch diameter 230 mm): keep these paths free of
  the parts of the block.
- Make sure that the hook can turn through a full revolution under the block.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 2 | Side plate | – | S355J2 |
| 2 | 1 | Sheave axle | – | C45+QT |
| 3 | 2 | Rope sheave | – | EN-GJS-400-15 |
| 4 | 1 | Crosshead | – | C45+QT |
| 5 | 1 | Load hook | – | 34CrMo4+QT |
| 6 | 1 | Hook nut | – | C45+QT |
| … | … | … | … | … |

Every part that is not in this excerpt (bearings, spacers, retaining rings, covers, the
spacer bolts, axle retainers, locking parts of the nut, screws, …) is chosen by you and
named after its standard or its manufacturer's designation.

## Key dimensions
| Item | Value |
|---|---|
| Sheave axle (2) | its axis is the X axis (y = 0, z = 0) |
| Side plates (1.1, 1.2) | inner faces in the planes x = −75 (1.1) and x = +75 mm (1.2) |
| Rope sheaves (3.1, 3.2) | outside diameter 250 mm; mid-planes at x = −35 (3.1) and x = +35 mm (3.2); rope Ø10 on the pitch diameter 230 mm |
| Crosshead (4) | its axis parallel to X at y = 0, z = −235 mm |
| Load hook (5) | axis = the Z axis; shank thread M36 at the upper end |
| Hook bowl | bowl inner diameter 60 mm, its centre on the Z axis at z = −420 mm (the point of action of the load); mouth opening at least 45 mm |
| Width | the whole block (side plates, bolt heads and nuts) within x = −115 … +115 mm |

## Operating data
The block is part of a crane hoist; nominal load 50 kN on the hook, carried by four rope
strands of 12.5 kN each.

**Load cases**

| Load case | Forces and moments | Point of action | Speeds |
|---|---|---|---|
| LC1 rated load | hook load F = (0, 0, −50 000) N | the hook bowl centre (0, 0, −420) | sheaves (3.1, 3.2): n = 20 1/min relative to the axle (hoisting); hook (5): turned by hand under load, slowly |
| | rope strands on sheave 3.1: (0, 0, +25 000) N (2 × 12.5 kN, vertical) | its mid-plane on the axle axis (−35, 0, 0) | |
| | rope strands on sheave 3.2: (0, 0, +25 000) N (2 × 12.5 kN, vertical) | its mid-plane on the axle axis (+35, 0, 0) | |
| LC2 block hanging unloaded | only the weight of the block (not to be calculated) | – | – |

| Quantity | Value |
|---|---|
| Sheave bearings | nominal life L_h10 ≥ 3 200 h in LC1 |
| Hook bearing | static load safety s0 = C0 / P0 ≥ 1.5 in LC1 (it turns only by hand) |
| Functions in LC2 | the hook is held by its nut and does not fall out; the sheaves do not shift on the axle |
| Lubrication | grease (sheave bearings, hook bearing, crosshead pivots) |

## Task
Design the complete bottom hook block and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the axis of the sheave axle in the mid-plane between
  the two side plates. X along the sheave axle (sheave 3.1 and side plate 1.1 at −X,
  sheave 3.2 and side plate 1.2 at +X); Z points up; Y completes a right-handed system.
  The sheave axle (2) lies on the X axis; the crosshead axis is parallel to X at
  y = 0, z = −235; the hook axis is the Z axis.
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
- **Instances.** The side plates are `1.1` (at −X) and `1.2` (at +X), the sheaves `3.1`
  (at −X) and `3.2` (at +X).
- **Modelled position.** The hook (5) hangs vertically, its shank on the Z axis; the hook
  lies in the plane y = 0 with its mouth open towards +X. The crosshead (4) is modelled in
  the position that belongs to this hook position.
- **Rope sheaves.** The rope groove may be modelled (radius for the Ø10 rope on the pitch
  diameter 230 mm) or left as a plain rim of the outside diameter 250 mm; it is not judged.
- **Load hook.** The forged hook is modelled simplified: the shank (with the thread M36 as
  a cylinder of its nominal diameter, see *Fastener threads*) and a C-shaped body of round
  or rectangular cross-section around the bowl of inner diameter 60 mm.
