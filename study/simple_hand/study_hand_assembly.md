# Study assembly: the hand

Fusion design **Odinv1 / study_hand / study_hand_assembly**, built by `fusion/study_hand_assembly.py`. It holds the whole hand: the palm frame, the four knuckle blocks, the four fingers (two links each) and the thumb (thenar module, carrier, two links), with working joints. The wrist end, the five tendon couplers and the forearm layout come next (job 7b, see the end of this sheet).

| Open (Iso, back of the hand) | Open (Front view: back of the hand toward you) | Open (palm side) |
|---|---|---|
| ![open iso](renders/assembly_open_iso.png) | ![open front](renders/assembly_open_front.png) | ![open palm](renders/assembly_open_palm.png) |

| Fingers closed 90/90, thumb lateral (Iso) | Closed (side, Right view) | Pinch (palm and thumb side) | Pinch (thumb side, Left view) | Key grip (palm and thumb side) | Key grip (Left view) |
|---|---|---|---|---|---|
| ![closed iso](renders/assembly_closed_iso.png) | ![closed side](renders/assembly_closed_right.png) | ![pinch](renders/assembly_pinch_palm.png) | ![pinch left](renders/assembly_pinch_left.png) | ![key](renders/assembly_key_palm.png) | ![key left](renders/assembly_key_left.png) |

## In plain terms
The assembly puts the study parts together where they sit in the real hand, and lets them move the way the real ones do. Each part is **linked** in from its own design, so when a part's script is re-run, the assembly can pick up the new version.

- The **palm frame** is **grounded**: it is pinned in space, and everything else hangs off it.
- Each **knuckle block** is held to the frame by a **rigid joint**, because in the real hand it is screwed to its shelf.
- Each finger's first link turns on its block's dowel (the **MCP joint**, the knuckle), and the second link turns on the first link's pin (the **PIP joint**). Both stop at 0° (straight) and 90°.
- The **thenar module** (the thumb's base) is rigid to the frame. The **carrier** turns in it about the tilted swing axis (the **swing joint**), from the **opposed** click-stop (0°, facing the fingers) to the **lateral** click-stop (125.3°, beside the index finger). The thumb's first link turns on the carrier's pin (**thumb MCP**, 0–60°), and its tip link on the first link's pin (**thumb IP**, 0–80°).

Every bending joint has a positive angle toward the palm.

## Terms
- **Linked component:** a part placed from another design. It shows a chain-link icon in the browser. You can't edit it here: open its own design (or re-run its script) to change it.
- **Grounded:** fixed in space. Fusion won't let you drag it.
- **Rigid joint:** joins two parts so they move as one (here: a block or the thenar module on the frame).
- **Revolute joint:** lets one part turn about one axis, like a hinge. An **as-built joint** is made with the parts already where they belong, so nothing jumps when it is created.
- **Joint limits:** the smallest and largest angle a joint may reach.
- **Motion link:** a Fusion rule that makes one joint follow another (here an optional demo, switched off).
- **Underactuated:** fewer motors than joints. One tendon bends both finger joints, and how far each one bends depends on what the finger touches.
- **Interference:** two parts filling the same space (a clash).
- **Hand frame:** the hand's own directions (D-024): origin on the wrist plane, +X toward the little finger, +Y toward the fingertips, +Z the back of the hand.
- **Swing axis:** the tilted line the thumb's carrier turns about (see [thumb.md](thumb.md)).
- **Fork frame:** the thumb links' own frame in the hand: origin on the thumb's MCP pin, X along the pin, Y along the open thumb, Z its back.

## The frame and the views
The assembly uses the hand frame. Fusion here is Y-up, so:
- **Front view** looks at the back of the hand, fingers pointing up the screen, the thumb on the left;
- **Back view** looks at the palm;
- **Right view** looks from the little-finger side (back of the hand on the left, a bending finger swings to the right); **Left view** looks from the thumb side.

The palm frame, the thenar module and the carrier are drawn in the hand frame, so they go in at the origin with no move. The blocks and finger links are drawn in the finger frame (dowel = X axis through the origin, finger +Y, back +Z), so each is shifted to its knuckle (no turning, no splay, as in the real hand):

| Knuckle (MCP pin centre) | x | y | z |
|---|---|---|---|
| Index (1.5 pitches toward the thumb) | −29.25 | 89.8 | 2.1 |
| Middle (0.5 pitch) | −9.75 | 91.8 | 2.1 |
| Ring (0.5 pitch toward the little finger) | 9.75 | 89.8 | 2.1 |
| Little (1.5 pitches) | 29.25 | 83.8 | 2.1 |

x = `RADIAL` × slot × `FINGER_PITCH` (19.5), y = `MCP_Y` + `MCP_Y_OFFSETS[digit]`, z = `MCP_PIN_DORSAL_OFFSET`. Each distal link sits 25.4 (`FINGER_L_PROX`) further along and 0.8 (`PIP_PIN_DROP`) toward the palm. The thumb links are placed by the fork frame at the opposed stop: origin (−42.437, 59.375, −11.462), X (−0.769, −0.451, −0.454), Y (0.486, 0.051, −0.873); the thumb's distal link sits at (0, 24.69, −0.8) in that frame.

## The timeline
| # | Group | What's in it |
|---|---|---|
| 1 | Palm: frame (grounded) + knuckle blocks (rigid joints) | `palm_frame` inserted at the origin, "Ground the palm frame", then each block (the index one is `knuckle_block_index`) with its rigid joint to the frame. 10 rows. |
| 2–5 | Index / Middle / Ring / Little finger: two links, MCP + PIP joints | `finger_proximal` and `finger_distal` at the knuckle, the MCP and PIP joints. 4 rows each. |
| 6 | Thumb: module (rigid), carrier (swing joint), two links (MCP + IP joints) | `thumb_module` + its rigid joint, `thumb_carrier` + the swing joint, `thumb_proximal` + thumb MCP, `thumb_distal` + thumb IP. 8 rows. |
| 7 | Demo motion links (suppressed) | One per finger: MCP drives PIP 1:1. All switched off. 4 rows. |

38 rows in all. Fusion names each insert row "Component Insert <design>:n" and ignores a new name, so the joints carry the plain names. The parameters (Modify > Change Parameters) hold the layout values from `params/odin_params.py` (`FINGER_PITCH`, `MCP_Y`, `MCP_Y_OFFSETS_*`, `MCP_PIN_DORSAL_OFFSET`, `RADIAL`, the link lengths, `FINGER_ROM_*_MAX`, `THUMB_ROM_*_MAX`, `THUMB_DETENT_SWING`) and the study values `<DIGIT>_MCP_X`, `<DIGIT>_MCP_Y`, `PIP_PIN_DROP` and `PIN_D_HOLE`. The script reads them to place the parts. **Editing them in Fusion doesn't move the parts.** Change `params/` and re-run the script.

## The joints
| Joint | Between | Axis | Limits | Positive angle |
|---|---|---|---|---|
| Index / Middle / Ring / Little knuckle block on the frame (rigid: screwed to its shelf) | block and frame | – | – | – |
| Index / Middle / Ring / Little MCP (knuckle) | block (fixed) and proximal link | the block's dowel, along −X | 0 to 90° (`FINGER_ROM_MCP`) | bends the finger toward the palm (−Z) |
| Index / Middle / Ring / Little PIP (middle joint) | proximal and distal link | the proximal's PIP pin, along −X | 0 to 90° (`FINGER_ROM_PIP`) | bends the tip toward the palm |
| Thenar module on the frame (rigid: 2 screws into the seat) | module and frame | – | – | – |
| Thumb swing (opposed ↔ lateral) | carrier and module | the swing axis through P0 (−41.90, 54.49, −7.52) along u = (−0.328, 0.834, −0.443), on the carrier spigot's edge | 0 (opposed) to 125.3° (lateral, `THUMB_DETENT_SWING`) | right-handed about u (out of the palm): opposed toward lateral |
| Thumb MCP (knuckle) | carrier and thumb proximal | the carrier's pin hole, along the fork frame's −X | 0 to 60° (`THUMB_ROM_MCP`) | bends the thumb toward its palm side |
| Thumb IP (tip joint) | thumb proximal and distal | the proximal's IP pin, along the fork frame's −X | 0 to 80° (`THUMB_ROM_IP`) | bends the tip toward its palm side |

Each bending joint's axis points along the link's −X, so by the right-hand rule a positive angle bends toward the palm side. The script checks this as it makes each joint (+10° must turn the link's +Y toward its own −Z), and checks that +10° of swing is a right-handed turn about u (the MCP pin lands where a 10° rotation about the swing axis puts it).

**How the tilted swing joint was made.** No principal axis lines up with the swing axis, so the joint sits on a circular edge of the carrier's spigot: the edge's centre lies on the swing axis and its normal is u. `JointGeometry.createByCurve(edge, CenterKeyPoint)` then gives a joint whose Z axis is the swing axis. Fusion reports that joint axis in the edge's own part frame, so for the turned thumb links the script turns the wanted direction into that frame before comparing.

## How to drag the hand
1. Open `study_hand_assembly`. If Fusion shows "out of date" on the toolbar, click it to load the latest parts.
2. **A finger:** drag its proximal link: it turns about the dowel and stops at 0° and 90°; the distal link swings with it. Drag the distal link to bend the PIP joint.
3. **The thumb's swing:** drag the carrier (the round hub on the thumb's base): the whole thumb turns about the tilted swing axis and stops at opposed (0°) and lateral (125.3°).
4. **The thumb's bend:** drag the thumb's first link (MCP, 0–60°) or its tip (IP, 0–80°).
5. **Exact angles:** Assemble > **Drive Joints**, pick the joint by its name, type an angle. Or in the browser, open **Joints**, right-click a joint > Edit Joint Limits.
6. **Clashes:** Inspect > Interference, select the components, Compute.
7. **The motion link demo:** in the timeline group "Demo motion links (suppressed)", right-click a link > Unsuppress. Dragging that finger's MCP joint should now turn its PIP joint by the same angle (the links are built and report healthy, but setting a joint from a script doesn't drive its partner, so the drag itself hasn't been tried yet). Suppress it again when done.

**Why the motion links are off.** The real finger is **underactuated**: one tendon flexes both joints. The return cords make the knuckle (MCP) bend first, and once the first link touches something, the tip (PIP) keeps closing round it. So the split between the two joints depends on the load, and no fixed rule like "PIP = MCP" is true. The demo shows what a fixed coupling would look like; the joints stay free so you can pose each one.

## The poses checked
The pinch and key poses are the ones the real hand's kinematic study (04a, `cad/thumb_rig_v0` POSES) uses, posed the way `cad/palm_frame_v1` posed `assembly_pinch.step` (ring and little like the middle finger). `pose(mcp, pip, digit)`, `thumb_pose(swing, mcp, ip)` and `set_pose(name)` in the script set them.

| Pose | Fingers (MCP / PIP) | Thumb (swing / MCP / IP) |
|---|---|---|
| open | all 0 / 0 | 0 (opposed) / 0 / 0 |
| closed | all 90 / 90 | opposed / 0 / 0 |
| fist_90_85 | all 90 / 85 (curled) | opposed / 0 / 0 |
| closed_lateral | all 90 / 90 | 125.3 (lateral) / 0 / 0 |
| pinch | index 80.2 / 11.3; middle, ring, little 90 / 85 | opposed / 14 / 0.9 |
| key | index 90 / 60.6; middle, ring, little 90 / 85 | lateral / 60 / 72 |
| swing_1/4, 1/2, 3/4 | all 0 / 0 | 31.3, 62.7, 94.0 / 0 / 0 |

## Clash check
Fusion's interference analysis through the API (`clash(pose)` in the script). To keep each run short it works by region: each finger with the frame and its neighbours' blocks, and the thumb with the frame and the index and middle fingers. Each pose takes about 2 s.

**At every pose** these overlaps are there, and all are intended or harmless:
- 15 screw shanks in their own pilot holes: the M3 anchor screw in each block (12.96 mm³ = π/4 × (3² − 2.5²) × 6) and the M2 clamp screws in the links (6.79 mm³ each = π/4 × (2² − 1.6²) × 6). A self-tapping screw is bigger than its pilot on purpose: it cuts its own thread.
- The frame's M2 screw in the index block's Ø1.6 pilot: 5.09 mm³ (the same thing, across two parts).
- Each finger's PTFE sheath, where the frame's piece meets the block's piece: index 1.66, little 1.41, middle 1.07, ring 0.20 mm³. It is one tube in the real hand, drawn as two pieces (the frame's tunnel piece and the block's 10 mm stub), and the two pieces overlap a little at the join. Not a clash.

| Pose | Anything else |
|---|---|
| open | nothing |
| swing ¼, ½, ¾ | nothing |
| pinch | the thumb's tip and the index tip overlap by 0.615 mm³ (see "Pinch tip gap") |
| key | the thumb's tip on the index finger's first link, 4.64 mm³: the key grip itself (the real parts touch there too, 0.2 mm³) |
| fist_90_85 | the frame is clear (as in the real hand: the fingertips reach the palm at 90/88). **The index fingertip runs into the thumb** when the thumb stays opposed and straight: 1260 mm³ with the thumb's first link, 233 with its tip |
| closed (90/90) | all four fingertips press into the palm frame (89–141 mm³ each, and 3.8 mm³ into each block screw head), because 90/90 is past the point where the real fingertips touch the palm (90/88). The index tip also runs into the opposed thumb (1236 mm³) |
| closed_lateral (90/90) | the same fingertips-in-the-palm overlaps; the thumb is out of the way apart from 1.85 mm³ (carrier) and 1.27 mm³ (thenar module) against the index tip, only past 90/85 |

So the hand moves freely through all its working poses. Two things to know: the fingers can't reach 90/90 (the palm stops them a little before), and a full fist needs the thumb swung to lateral (or bent) first, since the opposed, straight thumb stands in the index finger's path.

**Found and fixed by this check:** the study index block first had no room for the thumb. At the opposed stop the carrier overlapped it by 14.6 mm³ and the carrier's MCP pin by 10.2 mm³, and up to 29 mm³ across the swing. The real index block has the thumb's clearance cut taken out of it; the study block had not. `knuckle_block.py` now cuts the frame's thumb-seat cylinder on into the index block (one 3D line and one Pipe cut, see [knuckle_block.md](knuckle_block.md)), and every interface of the block is unchanged.

## Pinch tip gap
At the pinch pose the real parts (`assembly_pinch.step`, build123d) leave **0.138 mm** between the thumb's tip and the index tip (the 04a model says about 0.2). The study parts **overlap by 0.615 mm³** instead (in the box x −24.1 to −22.9, y 80.5 to 82.1, z −58.5 to −54.3). Crossing the parts shows where it comes from:

| | real index tip | study index tip |
|---|---|---|
| real thumb tip | 0.000 mm³ (0.138 mm clear) | 0.548 mm³ |
| study thumb tip | 0.000 mm³ | 0.615 mm³ |

So it is the study's **index** distal link: its palm-side edges are square, where the real one is rounded (that fillet was dropped when the part was simplified, see [finger_distal.md](finger_distal.md)). Every joint axis matches the real hand exactly (next section), so the pose is right; only the simplified edge pokes in.

## Check against the real hand
The real `cad/palm_frame_v1/export/assembly_open_opp.step` and `assembly_pinch.step` (build123d: each solid's box and its Ø3.0 / Ø3.2 pin holes) against the study parts at the same poses (Fusion: each part's tight box along X/Y/Z and its pin-hole cylinders), hand frame, mm.

| Part | Pin-hole axes (every one) | Box, open | Box, pinch |
|---|---|---|---|
| 4 knuckle blocks (dowel holes) | 0.0000 off | 0.000 | 0.000 |
| 4 finger proximal links (MCP Ø3.2, PIP Ø3.0) | 0.0000 off | 0.000 | 0.000 (index: max y +0.65, z +0.26: the bent link's corner is square in the study) |
| 4 finger distal links (PIP Ø3.2) | 0.0000 off | 0.000 | max y +0.04 (index) / +0.13 (curled fingers): corner shapes |
| Thumb carrier (MCP pin hole Ø3.0) | 0.0000 off | y −4.8, z +0.9: the study's one-piece carrier + spigot (the real collar and spigot are a separate piece) and its untrimmed hub | same |
| Thumb pulley (bore Ø3.2) | 0.0000 off | 0.000 | 0.000 |
| Thumb proximal (MCP Ø3.2, IP Ø3.0) | 0.0000 off | up to 1.7 (x max): simplified corners on a turned part | up to 1.6 |
| Thumb distal (IP Ø3.2) | 0.0000 off | up to 0.9 (straight box tip) | up to 0.9 |
| Palm frame (wrist dowel holes) | 0.0000 off | x −0.04, z ±0.10 (outline) | same |

Every interface (every pin axis of every joint, at both poses) matches to 0.0000 mm, well inside the 0.05 mm aim. The boxes match exactly for the fingers at the open pose; where they differ, it is the simplified bodies (square corners, one-piece carrier), which is allowed.

## Model it yourself
1. **New design, ground the frame.** Save it first, then Insert into Current Design: `palm_frame`, at the origin. Right-click > Ground.
2. **Blocks.** Insert a knuckle block and move it so its origin (the dowel's centre) is at the knuckle (table above). Assemble > As-built Joint, type Rigid, block and frame. Repeat for each finger (the index uses `knuckle_block_index`).
3. **Fingers.** Insert the proximal link at the knuckle and the distal 25.4 mm further and 0.8 mm lower. As-built Joint, Revolute: the proximal and block on the dowel hole's edge, the distal and proximal on the PIP hole's edge. Edit Joint Limits: 0 to 90°. Check which way is positive; flip the axis if bending is negative.
4. **Thumb base.** Insert `thumb_module` and `thumb_carrier` at the origin. Rigid joint: module and frame. As-built Joint, Revolute: carrier and module, picking the round edge of the carrier's spigot (its centre is on the swing axis). Limits 0 to 125.3°.
5. **Thumb links.** Insert `thumb_proximal` and move it onto the carrier's fork: its origin on the MCP pin, its X along the pin, its Y along the open thumb (the fork frame above; Align on the pin hole does it by hand). Revolute on the carrier's pin hole, 0 to 60°. The distal the same way on the IP pin, 0 to 80°.
6. **Check.** Drive the joints to the poses above and run Inspect > Interference.

## Self-check questions
1. **Why is only the frame grounded?** Everything else hangs off it: the blocks and the thenar module are screwed to it (rigid joints), and the moving parts hang off those by their joints. Grounding one part and joining the rest keeps the assembly honest: if a joint is wrong, the part ends up in the wrong place.
2. **Why is the swing joint on the carrier's spigot edge, not on an X, Y or Z axis?** The swing axis leans in all three directions. A circular edge whose centre lies on the axis and whose face is square to it gives Fusion the axis exactly.
3. **Why does the thumb's first link need a turned placement, when the finger links are only shifted?** The fingers all point along +Y; the thumb points out of the palm along its own fork frame, which is turned in all three directions.
4. **Why can't the fingers close to 90/90?** Their tips reach the palm at about 90/88. In the real hand the tendon just stops there; in Fusion the joint limit is 90°, so the study lets them pass into the palm.
5. **Why isn't the PIP joint tied to the MCP joint?** The real finger is underactuated: one tendon, two joints, and the split depends on what the finger grips. The motion-link demo shows a fixed 1:1 rule, which the real finger doesn't follow.
6. **The pinch shows the tips overlapping, but the real hand has 0.14 mm of air. Is the thumb wrong?** No: every pin axis matches the real hand exactly. The study's index tip has square edges where the real one is rounded; that edge is what overlaps.

## What job 7b adds
The wrist end (`wrist_collar`, `wrist_lid`), the five tendon couplers (5 × `coupler`, 4 × `coupler_tab`) and the forearm layout (`forearm_layout`), each in its own timeline group, then a clash check of the whole assembly, overlays of the real STEPs from Odinv1, and final pictures. How they attach:
- `wrist_collar`: hand frame, insert at the origin, **rigid joint to the frame** (4 screws in the wrist face). Only the frame stays grounded.
- `wrist_lid`: hand frame, at the origin, rigid joint to the collar.
- Couplers: `insert(files["coupler"], coupler_check.matrix(d), f"coupler:{d}")` for each digit, and `insert(files["coupler_tab"], coupler_check.tab_matrix(d), f"tab:{d}")` for every digit but index (`tab_matrix` is None there). Rigid to the collar at travel 0 (or an as-built slider along `coupler_check.tendon_line(d)`'s direction if the travel should be draggable); the tab rigid to its coupler.
- `forearm_layout`: hand frame, at the origin, rigid joint to the collar (it starts at y −47, the collar's end).
- Add each new design to `PARTS`, a role per occurrence (the `insert()` call takes it), and regions in `REGIONS` (e.g. "wrist": frame, collar, lid, couplers, tabs; "forearm": collar, lid, forearm_layout) so `clash()` covers them.
