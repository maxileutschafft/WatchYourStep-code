# Design Task — Machine Vise

## Overview
Figure 1 (`figure1_schematic.png`) shows the principle sketch of a machine vise for a
milling machine. On the left it shows a side view as a section along the lead screw (X to the
right, Z up) with the movable jaw in the modelled position, on the right a section through the
movable jaw (2) looking along the screw. The numbers in the figure are the position numbers of
the parts list (Table 1). The sketch is not to scale.

## Function
The vise clamps workpieces between a fixed and a movable jaw by hand.
- The **base (1)** carries the **fixed jaw** (cast in one piece with it) and a **guideway**
  on which the **movable jaw (2)** slides along X. The movable jaw slides, it does not turn.
- The **lead screw (3)** lies below the jaws on the X axis. It is turned by hand with the
  **crank handle (7)** on its end at +X.
- The **lead screw nut (4)** is bolted into the movable jaw (2). Turning the screw moves the
  nut and with it the movable jaw along X: the jaws close or open.
- The screw is located axially in the **rear end wall** of the base (1) at +X, in both
  directions, by **rolling bearings**, and turns there in a **plain bore**. It does not move
  axially relative to the base.
- When clamping, the workpiece pushes the movable jaw back towards +X: the clamping force
  runs from the jaw through the nut into the screw and from the screw into the rear end wall.
  Opening needs only a small axial force in the other direction.
- **Jaw plates (5)** of hardened steel are screwed to the clamping faces of both jaws.

## Notes
- The base (1) and the movable jaw (2) are **castings**.
- The clamping force acts on the jaw plates, well above the guideway and the screw: it tilts
  the movable jaw and lifts its front end. Two **hold-down strips (6)**, screwed to the
  movable jaw underneath the lips of the base's guideway, hold it down; the guideway guides
  it sideways.
- Choose the **thread of the lead screw** (trapezoidal thread, ISO 2904 / ISO 2902), the
  **nut length**, the **bearings** of the axial support and their fixing yourself, and prove
  them for the operating data: strength of the screw, buckling of the compressed screw, flank
  pressure in the nut, self-locking, hand force.
- The vise must be **self-locking**: the clamped workpiece must not push the jaw open when
  the crank is released.
- The screw's thread must engage the full length of the nut in every jaw position from
  closed to fully open; nothing of the moving set (movable jaw with nut, jaw plate and strips)
  may collide with the base or the screw's support over the opening range.
- The vise is **grease-lubricated** (no oil space).
- Mounting: the vise is clamped onto the milling machine table with T-slot bolts, at the
  table's edge: the crank end (+X) overhangs the table, so the crank may sweep below the
  foot plane.

## Table 1: Parts list (excerpt)
| Pos. | Qty | Name | Standard | Material |
|------|-----|------|----------|----------|
| 1 | 1 | Base with fixed jaw | – | EN-GJL-250 |
| 2 | 1 | Movable jaw | – | EN-GJL-250 |
| 3 | 1 | Lead screw | – | C45+QT |
| 4 | 1 | Lead screw nut | – | CuSn7ZnPb (Rg7) |
| 5 | 2 | Jaw plate (5.1 on the fixed jaw, 5.2 on the movable jaw) | – | 16MnCr5, case hardened |
| 6 | 2 | Hold-down strip (6.1, 6.2) | – | C45+N |
| 7 | 1 | Crank handle | – | C45+N |
| … | … | … | … | … |

Every part that is not in this excerpt (bearings, washers, shaft nuts, retaining rings, pins,
screws, grease nipples, …) is chosen by you and named after its standard or its
manufacturer's designation.

## Key dimensions
| Item | Value |
|---|---|
| Lead screw (3) | on the X axis (y = 0, z = 0); the crank end points to +X |
| Clamping face of the fixed jaw | the face of jaw plate 5.1 lies in the plane x = 0; the movable jaw is on the +X side |
| Jaw plates (5) | clamping faces 125 mm wide (y = −62.5 … +62.5) and 40 mm high (z = +35 … +75) |
| Jaw opening | 0 … 125 mm (clamping face of jaw plate 5.2 at x = 0 … +125); closed position: plates 0.5 mm apart (x = +0.5) |
| Modelled position | jaws 40 mm open: clamping face of jaw plate 5.2 at x = +40 |
| Base (1) envelope | x = −80 … +300, y = −100 … +100; the crank handle (7) lies outside the base at +X |
| Foot plane | underside of the base (1) in the plane z = −70 |
| Crank | crank radius 200 mm (screw axis to the axis of the handle grip) |
| Mounting | foot plane on the machine table; at least two slots or holes for T-slot bolts M12 (T-slots 14 mm, DIN 650) |

## Operating data
| Quantity | Value |
|---|---|
| clamping force | F = 20 kN, at any opening from 0 to 125 mm |
| hand force at the crank | at most 250 N while clamping with F |
| opening force | at most 2 kN (axial force on the screw towards −X) |
| self-locking | required (at rest) |
| duty | hand-operated, intermittent, slow; no bearing life is required: size the rolling bearings by their static safety s0 = C0 / P0 ≥ 2 |
| lead screw material | C45+QT, R_e = 490 N/mm² |
| thread friction (bronze nut, grease, run in) | μ = 0.12 in motion, μ0 = 0.24 at rest (Maschinenelemente 1, Tab. 10.25); support friction of a rolling thrust bearing μ_B = 0.004 |
| allowable flank pressure | p_zul = 10 N/mm² (bronze nut, intermittent duty) |
| screw sizing | core safety S_F = R_e / σ_v ≥ 3 (σ_v from the axial force and the thread torque in the core cross-section); buckling of the compressed screw with l_K = 1.0 × free length (nut middle to the screw end, worst jaw position), S_K ≥ 3 (Euler) or ≥ 2 (Tetmajer) |
| lubrication | grease (thread, guideway, bearings) |

## Task
Design the complete machine vise and build it as an assembly in CAD.

## What to model
- **Coordinate system.** Origin on the axis of the lead screw (3) in the plane of the fixed
  jaw's clamping face (the face of jaw plate 5.1). Z points up, away from the machine table.
  The lead screw lies on the X axis; its crank end points to +X; the movable jaw (2) is on
  the +X side of the fixed jaw. The jaw plates' clamping faces span y = −62.5 … +62.5 and
  z = +35 … +75. The foot plane (underside of the base) is the plane z = −70.
- **Every part is its own solid body**: frames, housings, screws, nuts, slides, guides,
  covers, bearings, seals, shims, spacers, shaft nuts, retaining rings, keys, screws,
  plugs and every other part.
- **Name every body** with its position number and its name; standard parts and bought
  parts also with their full designation (for example `21 Rolling bearing FAG 51206`,
  `22 Retaining ring DIN 471 - 30x1.5`). Parts that occur several times carry an instance
  index (`7.1`, `7.2`). Parts that are not in Table 1 get position numbers above the
  highest number in Table 1.
- **Thread data in the name.** The power screw and its nut each carry the thread
  designation of the screw pair in their names, single start and right-hand unless the
  task says otherwise (left-hand: `LH`) - for example `3 Lead screw Tr 36x6` and
  `4 Lead screw nut Tr 36x6`. A nut made in one piece with another part carries it in
  that part's name.
- **Power screw threads** are modelled simplified, as in a drawing: the screw as a
  cylinder of its nominal diameter d over its threaded length, the nut's thread as a
  bore of the same nominal diameter d over the length of the nut thread. Journals,
  collars and shoulders of the screw are modelled as designed.
- **Moving parts** are modelled in the position the task names (the case-specific
  bullets of this section); the validator moves them through their stroke from there.
- **Rolling bearings** are modelled with their catalogue boundary dimensions (bore, outside
  diameter, width or height; for tapered roller bearings also the cup and cone widths).
  Inner and outer ring (shaft and housing washer) may be one body; rolling elements are
  not modelled.
- **Fastener threads** may be shown simplified as cylinders at their nominal diameter.
- **Modelled position.** The jaws are 40 mm open: the clamping face of jaw plate 5.2 lies
  at x = +40. The movable jaw (2) with the nut (4), jaw plate 5.2 and the hold-down strips
  (6) moves from there by −39.5 mm (closed, plates 0.5 mm apart) to +85 mm (125 mm open)
  along X.
- **Thread designation.** The thread is your choice; the lead screw is single start and
  right-hand.
- **Jaw plates and hold-down strips** carry their instance index: `5.1` on the fixed jaw,
  `5.2` on the movable jaw; `6.1`, `6.2`.
