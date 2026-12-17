<!--
Added to the opening message after the task by the variants checklist_high,
checklist_tools_high and plan_log_high (variants/*/variant.toml): how the finished assembly is judged,
in words. Level of detail decided by the user 2026-10-22: what is checked and
why, never how the validator measures it, no thresholds, no check ids. Written
from validate/checklist.py and validate/README.md; when a check changes there,
this text does NOT follow by itself - a changed text is a new variant.
Not in the base harness: there, how a design is judged stays validator-only.
-->

# How the design will be judged

Your design should be complient to common engineering metrics and requirements. Below is a list of things to keep in mind. Not all may apply to every construction.

## A valid model
- **Clean solids.** Every body is a valid, closed solid.
- **Names.** Every body is named with its position number and name as the task asks, standard parts with their designation; identical parts may carry an instance index.
- **Complete parts list.** Every position the task lists is there, with its quantity and designation.
- **No interference.** No two bodies share volume. The simplified gear bodies of a mesh, a fastener in its thread and an O-ring drawn undeformed in its groove are listed separately, not counted.

## Standard parts
- **Catalog dimensions.** Every part named with a catalog designation has that part's catalog dimensions. A bearing named as sealed on both sides is drawn with its seals.
- **Seats.** Standard parts sit in seats made for them: retaining rings in grooves of the catalog size, keys in keyways of the standard cross-section and depth and no longer than the hub, shaft seals on a shaft and in a bore of their size, shaft nuts on their thread with the matching lock washer, O-rings squeezed as the catalog intends.
- **Bearing abutments.** Shoulders, spacers and covers against a rolling bearing support its ring within the abutment dimensions of the catalog: high enough to carry the ring, and clear of the other ring and the cage.
- **Screw connections.** Every screw, screw plug and grease nipple is screwed into a part deep enough for that part's material, or into a fitting nut. Holes in the clamped parts are clearance holes of standard size.

## Arrangement and gear data
- **Axes where the task puts them.** Every shaft lies on the axis the task's coordinate system gives it; repeated members (planets) sit in their pattern.
- **Gear stages consistent with their data.** The axes of every stage stand as its kind requires (bevel axes meet at the apex, cylindrical axes are parallel, a worm crosses its wheel). Center distances and tip diameters match the gear data declared in the gear names, the tooth counts give the required ratio, and the gears of each pair touch, so the stage meshes. A planetary stage satisfies the conditions for its tooth counts.

## Function
- **Nothing floats.** Every body touches another, and all bodies form one connected assembly.
- **Only what should move moves.** With the housing held, every part moves only as the task's kinematics allow: shafts and other rotating members turn about their axes, mechanisms move only in their joint, every other part is held. Every motion the task asks for exists.
- **Free running.** Every rotating member turns through a full revolution without colliding with anything. Shifting parts collide with nothing in any shift state, and a screw drive's moving parts travel the whole stroke without collision and meet their end stops.
- **Screw drives.** Screw and nut carry the same declared trapezoidal thread, drawn to its dimensions, and the nut stays on the thread over the whole stroke. With the drive held the output cannot move; turning the drive moves the output by the lead. A drive the task requires to be self-locking is.

## Static fixing
- **Statically determinate bearing support.** In each axial direction exactly one bearing location carries a rotating member's axial load: a locating and a floating bearing, an adjusted pair or a floating arrangement, never one that is over-constrained.
- **Bearing arrangement as asked.** Where the task prescribes an arrangement, the bearing types and their mounting directions allow it.
- **Ring fixing.** Every bearing ring is held axially as its role requires; an adjusted arrangement has an element to adjust it.
- **No double fits.** No part is located twice in the same direction. Axially, no part has two contacts that stop it the same way while the parts behind them are joined to each other: both can only bear if their distances match exactly. Radially, no part is centered by two fits whose other ends are joined without it. Parts that adjust, clamp or deform (screws, nuts, washers, shaft nuts, adjusting rings, shims, collapsible spacers, seals) do not count as locating.

## Sizing
- **Bearing life.** Every bearing reaches the life the task requires under the operating loads.
- **Static load safety.** Bearings that stand still, swing or turn slowly under load are safe against their static load rating in the worst static load case.
- **Shaft strength.** Every shaft is thick enough for the torque and bending it carries.
- **Power screws.** The screw core carries the load and the thread torque and does not buckle over its free length; the nut is long enough to keep the flank pressure within what its material allows; a power-screw nut is held against the working load.

## Housing
- **Sealed shaft exits.** Every shaft that leaves the housing passes through a seal that touches the shaft and the housing.
- **Closed oil space.** The space around the gears is closed to the outside, except through seals, plugs and a breather.
- **Mounting.** The housing has the mounting face the task asks for, with at least two holes or bolts through it.

## Assemblability
- **Assembly by straight motions.** The assembly can be taken apart completely, and so put together, by moving one part or one already joined set of parts at a time along a straight line, or by a short lift followed by a straight line. Elastic parts (O-rings, gaskets, retaining rings) come off first; a fastener moves along its axis; a separable bearing parts along its axis; gears part along their axes or away from each other; parts the task names as a pre-assembled unit move as one.
- **Tool clearance.** Every hex head screw, nut and screw plug has room for a socket wrench, every socket head screw for a hex key, among the parts present when it goes in, unless the set it joins can be pre-assembled on the bench.

## Castability
- **Castable housing.** Cast housing parts have walls thick enough to cast, without large thin sections.
- **Moldable housing.** Every cast housing part can be molded in a two-part mold: there is a pull direction with no undercut on its outside, and it has no closed cavity.
