# Study assembly: the hand

Fusion design **Odinv1 / study_hand / study_hand_assembly**, built by `fusion/study_hand_assembly.py`. It holds the whole arm: the palm frame, the four knuckle blocks, the four fingers (two links each), the thumb (thenar module, carrier, two links), the wrist end (collar and lid), the five tendon couplers with their pull tabs, and the forearm layout, with working joints. A second design, **study_vs_real**, lays the real parts from the Odinv1 project over it (see "Study vs real" below).

| Open (Iso, back of the hand) | Open (Front view: back of the hand toward you) | Open (palm side) |
|---|---|---|
| ![open iso](renders/assembly_open_iso.png) | ![open front](renders/assembly_open_front.png) | ![open palm](renders/assembly_open_palm.png) |

(The forearm in these pictures is the provisional layout: a translucent shell round the drive cartridge, five motors with their spools, two battery cells and two boards. The collar and lid are the band between the hand and the shell.)

| Fingers closed 90/90, thumb lateral (Iso) | Closed (side, Right view) | Pinch (palm and thumb side; forearm hidden) | Pinch (thumb side, Left view) | Key grip (palm and thumb side) | Key grip (Left view) |
|---|---|---|---|---|---|
| ![closed iso](renders/assembly_closed_iso.png) | ![closed side](renders/assembly_closed_right.png) | ![pinch](renders/assembly_pinch_palm.png) | ![pinch left](renders/assembly_pinch_left.png) | ![key](renders/assembly_key_palm.png) | ![key left](renders/assembly_key_left.png) |

## In plain terms
The assembly puts the study parts together where they sit in the real hand, and lets them move the way the real ones do. Each part is **linked** in from its own design, so when a part's script is re-run, the assembly can pick up the new version.

- The **palm frame** is **grounded**: it is pinned in space, and everything else hangs off it.
- Each **knuckle block** is held to the frame by a **rigid joint**, because in the real hand it is screwed to its shelf.
- Each finger's first link turns on its block's dowel (the **MCP joint**, the knuckle), and the second link turns on the first link's pin (the **PIP joint**). Both stop at 0° (straight) and 90°.
- The **thenar module** (the thumb's base) is rigid to the frame. The **carrier** turns in it about the tilted swing axis (the **swing joint**), from the **opposed** click-stop (0°, facing the fingers) to the **lateral** click-stop (125.3°, beside the index finger). The thumb's first link turns on the carrier's pin (**thumb MCP**, 0–60°), and its tip link on the first link's pin (**thumb IP**, 0–80°).

- The **wrist collar** is bolted to the palm frame's wrist face, so it is joined to the frame by a rigid joint; the **lid** is screwed to the collar (rigid joint); the **forearm layout** starts where the collar ends and is joined to the collar (rigid).
- Each of the five **couplers** sits in the collar's service bay on its own tendon line. It slides along that line, so its joint is a **slider**: 0 is the open stop (finger fully open), and it can travel 25.5 mm toward the elbow (finger fully closed). The four **pull tabs** are rigid to their couplers (the index has none).

Every bending joint has a positive angle toward the palm.

## Terms
- **Linked component:** a part placed from another design. It shows a chain-link icon in the browser. You can't edit it here: open its own design (or re-run its script) to change it.
- **Grounded:** fixed in space. Fusion won't let you drag it.
- **Rigid joint:** joins two parts so they move as one (here: a block or the thenar module on the frame).
- **Revolute joint:** lets one part turn about one axis, like a hinge. An **as-built joint** is made with the parts already where they belong, so nothing jumps when it is created.
- **Joint limits:** the smallest and largest angle a joint may reach.
- **Motion link:** a Fusion rule that makes one joint follow another (here an optional demo, switched off).
- **Slider joint:** lets one part slide along one line (here each coupler along its tendon). Its angle is replaced by a distance.
- **Study vs real overlay:** the design `study_vs_real`, which holds this assembly and the real parts at the same place, so you can see where they agree.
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
| 7 | Wrist end: collar (rigid to the frame) + lid (rigid to the collar) | `wrist_collar` and `wrist_lid` at the origin (both are drawn in the hand frame), each with its rigid joint. 4 rows. |
| 8 | Couplers: 5 couplers + 4 pull tabs (sliders along the tendons, 0 = open stop) | 5 × `coupler` placed by `coupler_check.matrix(digit)`, each with a slider joint to the collar; 4 × `coupler_tab` placed by `tab_matrix(digit)` (none for the index), each with a rigid joint to its coupler. 18 rows. |
| 9 | Forearm (layout only, provisional): rigid to the collar | `forearm_layout` at the origin with its rigid joint to the collar. 2 rows. |
| 10 | Demo motion links (suppressed) | One per finger: MCP drives PIP 1:1. All switched off. 4 rows. |

62 rows in all. Fusion names each insert row "Component Insert <design>:n" and ignores a new name, so the joints carry the plain names. The parameters (Modify > Change Parameters) hold the layout values from `params/odin_params.py` (`FINGER_PITCH`, `MCP_Y`, `MCP_Y_OFFSETS_*`, `MCP_PIN_DORSAL_OFFSET`, `RADIAL`, the link lengths, `FINGER_ROM_*_MAX`, `THUMB_ROM_*_MAX`, `THUMB_DETENT_SWING`, `TENDON_TRAVEL`) and the study values `<DIGIT>_MCP_X`, `<DIGIT>_MCP_Y`, `PIP_PIN_DROP` and `PIN_D_HOLE`. The script reads them to place the parts. **Editing them in Fusion doesn't move the parts.** Change `params/` and re-run the script.

**Where the wrist-end parts go.** The collar, lid and forearm layout are drawn in the hand frame (the real STEPs are too), so they go in at the origin with no move. Each coupler's design has its own frame (the pin is the X axis, the tendon line the Y axis), so it is placed by `coupler_check.matrix(digit)`: the pin centre on the tendon line at the open stop (index (−15.41, −12.99, 7.86), thumb (−13.85, −13.00, −7.50), middle (−7.42, −12.83, 4.64), ring (9.61, −12.92, −2.90), little (15.41, −12.96, −8.76)), turned by the digit's roll. Thumb and index are turned half a turn about the slot so the pin sticks out on the tab's side, and each tab sits on its real side and ring end (`tab_matrix`). At travel 0 and at travel 25.5, every coupler's origin equals `coupler_check.frame(digit, travel)` (0.000 mm), and the tabs follow.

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
| Wrist collar on the frame (rigid: 4 screws and 2 dowels) | collar and frame | – | – | – |
| Wrist lid on the collar (rigid: 2 screws) | lid and collar | – | – | – |
| Thumb / Index / Middle / Ring / Little coupler travel (slider) | coupler and collar | its tendon line, from the wrist point toward the comb | 0 (open stop) to 25.5 mm (`TENDON_TRAVEL`) | the coupler moves toward the elbow (the finger closing) |
| Thumb / Middle / Ring / Little pull tab on its coupler (rigid) | tab and coupler | – | – | – |
| Forearm layout on the collar (rigid; provisional layout) | forearm and collar | – | – | – |

28 joints in all: 11 revolute (the 8 finger joints, thumb swing, MCP and IP), 5 sliders (the couplers) and 12 rigid (4 blocks, the thenar module, collar, lid, forearm and 4 tabs), plus the 4 suppressed motion links.

Each bending joint's axis points along the link's −X, so by the right-hand rule a positive angle bends toward the palm side. The script checks this as it makes each joint (+10° must turn the link's +Y toward its own −Z), and checks that +10° of swing is a right-handed turn about u (the MCP pin lands where a 10° rotation about the swing axis puts it).

**How the tilted swing joint was made.** No principal axis lines up with the swing axis, so the joint sits on a circular edge of the carrier's spigot: the edge's centre lies on the swing axis and its normal is u. `JointGeometry.createByCurve(edge, CenterKeyPoint)` then gives a joint whose Z axis is the swing axis. Fusion reports that joint axis in the edge's own part frame, so for the turned thumb links the script turns the wanted direction into that frame before comparing.

**How the coupler sliders were made.** A slider slides along its joint's own Z axis, and a joint made on a straight edge has its Z axis along that edge. So each coupler's joint sits on one of the coupler body's straight edges that runs along the tendon line (the script tries the parallel edges until +1 mm of slide moves the coupler toward the elbow). Giving the slide direction as an edge (the "custom direction" option) was ignored by the API: the slide ran along the pin instead. The limits are 0 and `TENDON_TRAVEL` (25.5 mm).

## How to drag the hand
1. Open `study_hand_assembly`. If Fusion shows "out of date" on the toolbar, click it to load the latest parts.
2. **A finger:** drag its proximal link: it turns about the dowel and stops at 0° and 90°; the distal link swings with it. Drag the distal link to bend the PIP joint.
3. **The thumb's swing:** drag the carrier (the round hub on the thumb's base): the whole thumb turns about the tilted swing axis and stops at opposed (0°) and lateral (125.3°).
4. **The thumb's bend:** drag the thumb's first link (MCP, 0–60°) or its tip (IP, 0–80°).
5. **A coupler:** drag a coupler (the small fork in the bay; hide the lid first: click its light bulb in the browser) along its tendon line: it stops at the open stop and at 25.5 mm. Its pull tab goes with it. Assemble > Drive Joints, "<Digit> coupler travel", takes a distance in mm.
6. **Exact angles:** Assemble > **Drive Joints**, pick the joint by its name, type an angle. Or in the browser, open **Joints**, right-click a joint > Edit Joint Limits.
7. **Clashes:** Inspect > Interference, select the components, Compute.
8. **The motion link demo:** in the timeline group "Demo motion links (suppressed)", right-click a link > Unsuppress. Dragging that finger's MCP joint should now turn its PIP joint by the same angle (the links are built and report healthy, but setting a joint from a script doesn't drive its partner, so the drag itself hasn't been tried yet). Suppress it again when done.

**Why the motion links are off.** The real finger is **underactuated**: one tendon flexes both joints. The return cords make the knuckle (MCP) bend first, and once the first link touches something, the tip (PIP) keeps closing round it. So the split between the two joints depends on the load, and no fixed rule like "PIP = MCP" is true. The demo shows what a fixed coupling would look like; the joints stay free so you can pose each one.

## The poses checked
The pinch and key poses are the ones the real hand's kinematic study (04a, `cad/thumb_rig_v0` POSES) uses, posed the way `cad/palm_frame_v1` posed `assembly_pinch.step` (ring and little like the middle finger). `pose(mcp, pip, digit)`, `thumb_pose(swing, mcp, ip)` and `set_pose(name)` in the script set them (`set_pose` also puts every coupler back at travel 0; `coupler_travel(digit, mm)` slides one).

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
Fusion's interference analysis through the API (`clash(pose, regions)` in the script). The region `"whole"` puts every part (about 125 bodies) in one run, 1–2 s per pose; the other regions (each finger with the frame and its neighbours' blocks, the thumb with the frame and the index and middle fingers, the wrist end, the couplers, the forearm) are there for shorter runs.

**At every pose** these overlaps are there, and all are intended or harmless:
- 15 screw shanks in their own pilot holes: the M3 anchor screw in each block (12.96 mm³ = π/4 × (3² − 2.5²) × 6) and the M2 clamp screws in the links (6.79 mm³ each = π/4 × (2² − 1.6²) × 6). A self-tapping screw is bigger than its pilot on purpose: it cuts its own thread.
- The frame's M2 screw in the index block's Ø1.6 pilot: 5.09 mm³ (the same thing, across two parts).

There are **no sheath joins any more**: each finger's sheath is drawn in two pieces (the frame's tunnel piece and the block's 10 mm stub) and the two used to overlap by 0.2–1.7 mm³ at the slanted join. The frame's pieces are now trimmed flat where the stub starts, so they meet end to end (gap 0.0000 mm, overlap 0.0000 mm³ for all four fingers).

The wrist end, the couplers and the forearm add **nothing**: the three static regions (wrist: frame + collar + lid; couplers: collar + lid + 5 couplers + 4 tabs; forearm: collar + lid + the layout) show 0 interferences, and so do the couplers at travel 0, 12.75 and 25.5 mm (all five together, and each alone at 25.5).

| Pose | Anything else |
|---|---|
| open | nothing |
| swing ¼, ½, ¾ | nothing |
| pinch | nothing (the tips leave 0.138 mm, see "Pinch tip gap") |
| key | the thumb's tip on the index finger's first link, 4.64 mm³: the key grip itself (the real parts touch there too, 0.2 mm³) |
| fist_90_85 | the frame is clear (as in the real hand: the fingertips reach the palm at 90/88). **The index fingertip runs into the thumb** when the thumb stays opposed and straight: 1246 mm³ with the thumb's first link, 233 with its tip, and 38 / 33 / 1.5 with its IP pin and two clamp screws |
| closed (90/90) | all four fingertips press into the palm frame (82 index, 125–126 the others) and 2.1 mm³ into each block screw head, because 90/90 is past the point where the real fingertips touch the palm (90/88). The index tip also runs into the opposed thumb (1230 mm³ first link, 77 tip) |
| closed_lateral (90/90) | the same fingertips-in-the-palm overlaps; the thumb is out of the way apart from 1.24 mm³ (thenar module) against the index tip, only past 90/85 |

So the hand moves freely through all its working poses. Two things to know: the fingers can't reach 90/90 (the palm stops them a little before), and a full fist needs the thumb swung to lateral (or bent) first, since the opposed, straight thumb stands in the index finger's path.

**Found and fixed by this check:** the study index block first had no room for the thumb. At the opposed stop the carrier overlapped it by 14.6 mm³ and the carrier's MCP pin by 10.2 mm³, and up to 29 mm³ across the swing. The real index block has the thumb's clearance cut taken out of it; the study block had not. `knuckle_block.py` now cuts the frame's thumb-seat cylinder on into the index block (one 3D line and one Pipe cut, see [knuckle_block.md](knuckle_block.md)), and every interface of the block is unchanged.

## Pinch tip gap
At the pinch pose the real parts (`assembly_pinch.step`, build123d) leave **0.138 mm** between the thumb's tip and the index tip (the 04a model says about 0.2). The study parts leave **0.138 mm** too (`tip_gap()`; overlap 0.000 mm³).

They used to **overlap by 0.615 mm³**, in the box x −24.1 to −22.9, y 80.5 to 82.1, z −58.5 to −54.3. Crossing the parts showed it was the study **index** distal link, and the box shows where: x −22.9 is the side of the index fingertip (12.7 wide), so the culprit was the long edge of the fingertip's pad, which was square, where the real one is rounded R2. The fix is the one R2 fillet in `finger_distal` (see [finger_distal.md](finger_distal.md)): on the two long palm-side edges of the middle section and the two long edges of the tip's pad. Rounding the middle section's edges alone (what the first version of the part had) would not have helped, because they are not where the tips meet. The thumb's tip keeps square edges and the gap is still the real one.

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

## Study vs real
The design **Odinv1 / study_hand / study_vs_real** (built by `fusion/study_vs_real.py`, no joints) holds this assembly (linked, at the origin) and, in a component called **REAL (from Odinv1)**, the real designs from the Odinv1 project, linked at the origin and drawn see-through red:
- `palm_frame_v1 / assembly_open_opp`: the real hand, open, thumb opposed;
- `forearm_wrist_v1 / assembly_with_hand`: the real collar and lid on the palm frame, with the couplers and the wrist plug;
- `forearm_layout_v0 / forearm_layout_v0_assembly`: the real forearm layout.

Everything is in the hand frame, so nothing is moved, and the study and real parts lie on top of each other: where a surface is the same in both you see a mottled red-and-grey pattern (two surfaces in the same place). Pictures: `renders/study_vs_real_iso.png` (the whole arm), `study_vs_real_front.png`, `study_vs_real_hand_iso.png` and `study_vs_real_hand_palm.png` (the forearm layouts switched off).

| Whole arm (Iso) | Hand and wrist, forearm off (Iso) | Hand and wrist from the palm side |
|---|---|---|
| ![overlay iso](renders/study_vs_real_iso.png) | ![overlay hand iso](renders/study_vs_real_hand_iso.png) | ![overlay palm](renders/study_vs_real_hand_palm.png) |

**How to switch parts on and off.** In the browser, click the light bulb next to **REAL (from Odinv1)** to hide all the real parts (and back), or next to `study_hand_assembly` to hide the study hand. Inside the real component, each real design has its own bulb. (The real forearm layout keeps its own colours where its parts carry them.)

**Is every study part where the real one is?** `compare()` in the script matches each real body (volume 100 mm³ or more; 15 mm³ for the wrist end) to the study body whose centre is within 8 mm and compares their tight boxes in the hand frame (the largest difference on any of the six faces). The real designs are plain bodies with no part names, so the match is by position and size. Result: **nothing is out of place.** Every difference over 1 mm is a part the study draws differently on purpose:

| Real part | Offset | Why |
|---|---|---|
| Palm frame, 4 knuckle blocks, 4 proximal + 4 distal links, thumb distal, thumb pulley (15 bodies) | 0.00–0.10 mm | same boxes (the frame's outline is 0.04–0.10 mm off) |
| Thumb proximal link | 1.70 mm | simplified corners on a turned part |
| Thumb carrier | 4.8 mm | the study's carrier is one piece with its spigot; the real collar and spigot are a separate body (it has no study counterpart: "none") |
| Thenar module | 7.6 mm | the study draws the two real halves as one block (the other half has no counterpart) |
| 4 finger sheaths | 20 mm | one real tube from 8.1 mm behind the wrist face to the block's socket is two pieces here (the frame's piece, trimmed at y 0 and at the block's stub plane, and the block's 10 mm stub) |
| Thumb sheath | 8 mm | the real tube starts 8 mm behind the wrist face; the study's is trimmed at y 0 |
| Collar, lid, 5 couplers, 5 pins | under 0.3 mm | match |
| 3 of the 4 pull tabs | 0.6–1.0 mm | the real tab is a hull, the study's a rectangle |
| Forearm: drive cartridge, 2 battery cells, 2 boards | under 1 mm | match |
| 5 motors | 10 mm | the study leaves out the motor shaft |
| 5 spools | 4 mm | the study leaves out the spool's stub |
| End cap | 3.3 mm | simplified outline |

Real parts with no study counterpart at all (they are not modelled): the mode switch and LED, the wiring plug and harness, the tray tongue, the real forearm shell's separate covers (the study has one shell envelope), the stand, the front panel, the wiring, the end-cap mounts and the real hardware items. Study parts with no real counterpart: the block screws, dowels, pins and sheath stubs (the real STEPs have fewer separate bought parts), the lid screws, and the shell envelope.

**One thing to know about how it is built.** The real forearm layout has to be inserted at the root and then moved into the REAL component: inserting it straight into the component drops the placement of its inner parts (the cells and boards piled up at the origin).

## Re-running the assembly
Build the assembly with **no other Fusion document open**, and check it by closing everything and opening it again: the assembly stores which version of each part it links to, and that record can go stale if a part document was already open (and had been re-saved) when the assembly was built. A stale record makes the assembly open with broken links for those parts, and it cannot be repaired afterwards (Update, Get Latest Version and Replace all fail). The designs `study_hand_assembly_old` and `study_vs_real_old` in the folder are the first versions, whose links broke that way; they can be deleted. `study_hand_assembly.build(name=...)` and `study_vs_real.build(name=...)` can build into a fresh name for the same reason.

## Model it yourself
1. **New design, ground the frame.** Save it first, then Insert into Current Design: `palm_frame`, at the origin. Right-click > Ground.
2. **Blocks.** Insert a knuckle block and move it so its origin (the dowel's centre) is at the knuckle (table above). Assemble > As-built Joint, type Rigid, block and frame. Repeat for each finger (the index uses `knuckle_block_index`).
3. **Fingers.** Insert the proximal link at the knuckle and the distal 25.4 mm further and 0.8 mm lower. As-built Joint, Revolute: the proximal and block on the dowel hole's edge, the distal and proximal on the PIP hole's edge. Edit Joint Limits: 0 to 90°. Check which way is positive; flip the axis if bending is negative.
4. **Thumb base.** Insert `thumb_module` and `thumb_carrier` at the origin. Rigid joint: module and frame. As-built Joint, Revolute: carrier and module, picking the round edge of the carrier's spigot (its centre is on the swing axis). Limits 0 to 125.3°.
5. **Thumb links.** Insert `thumb_proximal` and move it onto the carrier's fork: its origin on the MCP pin, its X along the pin, its Y along the open thumb (the fork frame above; Align on the pin hole does it by hand). Revolute on the carrier's pin hole, 0 to 60°. The distal the same way on the IP pin, 0 to 80°.
6. **Wrist end.** Insert `wrist_collar` and `wrist_lid` at the origin (no move). As-built Joint, Rigid: collar and frame; lid and collar.
7. **Couplers.** Insert `coupler` for each digit and move it to its tendon line (table under "The timeline"; Align on the pin hole does it by hand), turned so its slot opens toward the digit's tab side. Insert `coupler_tab` the same way, with the pin through its bore. As-built Joint, Slider, coupler and collar, along the tendon line (pick a long straight edge of the coupler that runs along the line; limits 0 and 25.5 mm). As-built Joint, Rigid: each tab and its coupler.
8. **Forearm.** Insert `forearm_layout` at the origin and join it rigidly to the collar.
9. **Check.** Drive the joints to the poses above and run Inspect > Interference.

## Self-check questions
1. **Why is only the frame grounded?** Everything else hangs off it: the blocks and the thenar module are screwed to it (rigid joints), and the moving parts hang off those by their joints. Grounding one part and joining the rest keeps the assembly honest: if a joint is wrong, the part ends up in the wrong place.
2. **Why is the swing joint on the carrier's spigot edge, not on an X, Y or Z axis?** The swing axis leans in all three directions. A circular edge whose centre lies on the axis and whose face is square to it gives Fusion the axis exactly.
3. **Why does the thumb's first link need a turned placement, when the finger links are only shifted?** The fingers all point along +Y; the thumb points out of the palm along its own fork frame, which is turned in all three directions.
4. **Why can't the fingers close to 90/90?** Their tips reach the palm at about 90/88. In the real hand the tendon just stops there; in Fusion the joint limit is 90°, so the study lets them pass into the palm.
5. **Why isn't the PIP joint tied to the MCP joint?** The real finger is underactuated: one tendon, two joints, and the split depends on what the finger grips. The motion-link demo shows a fixed 1:1 rule, which the real finger doesn't follow.
6. **Why does the pinch need a rounded edge on the index fingertip to show the real 0.138 mm of air?** Every pin axis matches the real hand exactly, so the pose is right. What is left is the shape of the tips: a square pad edge on the index poked into the thumb tip by 0.6 mm³, where the real edge is rounded R2 and leaves the air. Rounding only the edges away from the contact (the middle section's) changes nothing, which is why the fillet had to be on the tip's pad edges.
7. **Why are the couplers sliders and the pull tabs rigid?** A coupler really slides along its tendon (up to 25.5 mm as the finger closes). A tab is glued on the coupler's pin, so it moves with the coupler and has no joint of its own.
8. **The overlay shows the real parts in red. What does a mottled red-and-grey surface mean?** The study and real surfaces are in the same place, so the two compete for the pixels: the parts line up. A clean red or grey patch with no mottling means only one of the two has a surface there.

## What is not modelled
The wrist end, couplers and forearm are built to the level of their own study sheets (`wrist_end.md`, `coupler.md`, `forearm_layout.md`). Not in this assembly: the tendons, loops, crimps and return cords, the real tray tongue and forearm shell covers, and the wiring. The forearm layout is provisional (unmeasured sizes, `T0`, Q14). The couplers slide in the assembly, but the tendon, sheath and finger joints are not linked to them (a motion link from a finger joint to a coupler would need the tendon's moment arms; left out).
