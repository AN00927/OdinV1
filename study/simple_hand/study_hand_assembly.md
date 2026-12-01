# Study assembly: the hand (pilot: the middle finger)

Fusion design **Odinv1 / study_hand / study_hand_assembly**, built by `fusion/study_hand_assembly.py`. For now it holds one finger, the middle one: its knuckle block, proximal link and distal link, with working joints. The other fingers, the palm frame, the thumb and the forearm parts come later; the script is written so they slot in.

| Straight (Iso) | Straight (side, Right view) | Bent 90/90 (Iso) | Bent 90/90 (side) |
|---|---|---|---|
| ![open iso](renders/assembly_open_iso.png) | ![open side](renders/assembly_open_right.png) | ![closed iso](renders/assembly_closed_iso.png) | ![closed side](renders/assembly_closed_right.png) |

## In plain terms
The assembly puts the study parts together where they sit in the real hand, and lets them move the way the real ones do. Each part is **linked** in from its own design, so when a part's script is re-run, the assembly can pick up the new version. The knuckle block is **grounded** (pinned in place) at the middle finger's knuckle. The proximal link turns on the block's dowel (the **MCP joint**), and the distal link turns on the proximal's PIP pin (the **PIP joint**). Both joints stop at 0° (straight) and 90° (bent), like the real finger.

## Terms
- **Linked component:** a part placed from another design. It shows a chain-link icon in the browser. You can't edit it here: open its own design (or re-run its script) to change it.
- **Grounded:** fixed in space. Fusion won't let you drag it.
- **Ground to parent:** a part inside another part (a pin, a screw) that moves with it. Every bought part in the study designs is set this way.
- **Joint:** tells Fusion how two parts may move against each other. A **revolute joint** lets one part turn about one axis, like a hinge. An **as-built joint** is made with the parts already where they belong, so nothing jumps when it is created.
- **Joint limits:** the smallest and largest angle a joint may reach.
- **Interference:** two parts filling the same space (a clash).
- **Hand frame:** the hand's own directions (D-024): origin on the wrist plane, +X toward the little finger, +Y toward the fingertips, +Z the back of the hand.

## The frame and the views
The assembly uses the hand frame. Fusion here is Y-up, so:
- **Front view** looks at the back of the hand, fingers pointing up the screen, the thumb side on the left;
- **Right view** looks from the little-finger side: the back of the hand is on the left, the palm on the right, and a bending finger swings to the right.

The parts themselves are drawn in the **finger frame** (dowel = X axis through the origin, finger +Y, back +Z). Every finger is the same finger frame shifted to its knuckle (no turning, no splay), as in the real hand. The middle knuckle's MCP pin sits at:
- x = `RADIAL` × 0.5 × `FINGER_PITCH` = −9.75 (half a finger pitch toward the thumb);
- y = `MCP_Y` + `MCP_Y_OFFSETS["middle"]` = 91.8 (distance from the wrist plane);
- z = `MCP_PIN_DORSAL_OFFSET` = 2.1 (the pin is 2.1 mm toward the back of the palm's mid-plane).

The distal link's own origin is its PIP pin, so it goes at the proximal's PIP pin: 25.4 (`FINGER_L_PROX`) further along and 0.8 (`PIP_PIN_DROP`) toward the palm.

## The timeline
| # | Group | What's in it |
|---|---|---|
| 1 | Finger: middle (block grounded at its knuckle, two links, MCP + PIP joints) | 3 linked components (knuckle_block, finger_proximal, finger_distal) placed at the knuckle, and the two joints. 6 items. |

The parameters (Modify > Change Parameters) hold the layout values from `params/odin_params.py` (`FINGER_PITCH`, `MCP_Y`, `MCP_Y_OFFSETS_*`, `MCP_PIN_DORSAL_OFFSET`, `RADIAL`, the link sizes, `FINGER_ROM_*_MAX`) and the study values `MIDDLE_MCP_X`, `MIDDLE_MCP_Y` and `PIP_PIN_DROP`. The script reads them to place the parts. **Editing them in Fusion doesn't move the parts:** the block is grounded at a fixed spot. Change `params/` and re-run the script.

## The joints
| Joint | Between | Axis | Limits | Positive angle |
|---|---|---|---|---|
| MCP joint (knuckle): middle | knuckle block (fixed) and proximal link | the block's dowel, along −X | 0 to 90° (`FINGER_ROM_MCP`) | bends the finger toward the palm (−Z) |
| PIP joint (middle joint): middle | proximal link and distal link | the proximal's PIP pin, along −X | 0 to 90° (`FINGER_ROM_PIP`) | bends the tip toward the palm |

The axis points along −X so that, by the right-hand rule, a positive angle is a bend toward the palm. The script checks this when it makes each joint (+10° must lower the link's tip).

## How to drag the finger
1. Open `study_hand_assembly`. If Fusion shows "out of date" on the toolbar, click it to load the latest parts.
2. Drag the proximal link with the mouse: it turns about the dowel and stops at 0° and 90°. The distal link swings with it.
3. Drag the distal link: it turns about the PIP pin, also 0 to 90°.
4. For an exact angle: in the browser, open **Joints**, right-click a joint > **Edit Joint Limits**, or use **Drive Joints** (Assemble menu) and type an angle.
5. To check for clashes: **Inspect > Interference**, select all the components, Compute.

In the real hand the tendon bends both joints together and the return cords set which goes first (the knuckle). Here they move separately; the study parts have no tendon.

## How the parts meet
- **Block and proximal (MCP):** the proximal's 6.8 mm tongue sits in the block's 7.2 mm fork slot, 0.2 mm free each side. The Ø3 dowel is pressed in the block's lugs (Ø3.0 holes) and turns in the tongue's Ø3.2 hole. Behind the tongue the heel stop faces the slot wall, so the finger can't bend backwards.
- **Proximal and distal (PIP):** the same idea one joint further: the distal's tongue in the proximal's fork, the Ø3 pin pressed in the proximal's lugs.
- **Tendon line:** the block's channel is 7.5 mm below the dowel (`R_MCP`), and so is the start of the proximal's channel; the proximal's channel ends 5.5 mm below the PIP pin (`R_PIP`), where the distal's starts.
- **Return cord:** the block's anchor screw (22 mm behind the dowel) and the two clamp screws (12.5 mm past the MCP pin on the proximal, 11.5 mm past the PIP pin on the distal) mark where the cord would be fixed. The cord and its grooves are not modelled.
- **Flexion step:** at 90° the proximal's palm corner swings into the cut-away space in front of the block's palm side, and the distal's into the step under the proximal's PIP end. Both steps are lines in the parts' side profiles; without them the parts would clash.

## Clash check
Fusion's interference analysis (through the API, `clash()` in the script), every body in the assembly, at five poses (MCP / PIP): 0/0, 45/45, 90/90, 90/0, 0/90.

| Pose | Result |
|---|---|
| all five | 3 overlaps, the same at every pose: the M3 anchor screw in the block (12.96 mm³), the proximal's M2 clamp screw (6.79 mm³), the distal's M2 clamp screw (6.79 mm³) |

All three are intended, and each is exactly the ring between a screw's plain shank and its smaller pilot hole: π/4 × (3² − 2.5²) × 6 = 12.96 mm³ for the M3, π/4 × (2² − 1.6²) × 6 = 6.79 mm³ for each M2. A self-tapping screw is bigger than its pilot on purpose: it cuts its own thread there. The screw heads sit on the surface of a plain hole, so they overlap nothing. There is **no clash** between the block and the links, between the two links, or between a link and a pin or the dowel, at any pose. (Touching faces, like the dowel in its press-fit hole, don't count.)

## Check against the real parts
build123d on the real STEPs, mm, hand frame unless noted.

| Interface | Study (Fusion) | Real | Match |
|---|---|---|---|
| Middle block: MCP pin and outline | pin (−9.75, 91.8, 2.1); x −19.35 to −0.15, y 63.8 to 98.3, z −13 to 13 | `palm_frame_v1/export/assembly_open_opp.step`, middle block: same | yes |
| Proximal at 0° | x −17.35 to −2.15, y 86.35 to 123.2, z −7.6 to 7.6 | same assembly: same | yes |
| Distal at 0° | x −16.75 to −2.75, y 111.85 to 160.19, z −10.88 to 7.6 | same assembly: same | yes |
| Distal at 90/90 (finger frame) | y −43.8 to 4.6, z −31.7 to −13.2 | `finger_v2/export/assembly_90deg.step`: y −43.79 to 4.55, z −31.7 to −13.22 | yes |
| Finger at 0° against the block (finger frame) | block at the origin, proximal y −5.45 to 31.4, distal y 20.05 to 68.39 | `finger_v2/export/assembly_0deg.step`: same | yes |
| Fork slot vs tongue | 7.2 vs 6.8 | 7.2 vs 6.8 | yes |

## What was left out (for now)
- The other three fingers, the palm frame, the thumb, the wrist end, the couplers and the forearm (job 7 adds them; the real positions of the other blocks are index x −38.85 to −19.65, y 61.8 to 96.3; ring x 0.15 to 19.35, y 61.8 to 96.3; little x 19.65 to 38.85, y 55.8 to 90.3).
- The tendon and the return cords: the joints move separately here.
- The shelf screws (they come with the palm frame).

## Model it yourself
1. **New design, insert the parts.** Save it first, then Insert into Current Design: the knuckle block, then the two links.
2. **Place the block.** Move it so its origin (the dowel's centre) is at (−9.75, 91.8, 2.1), then right-click > Ground.
3. **Place the links.** The proximal goes at the same point; the distal at (−9.75, 117.2, 1.3).
4. **Joints.** Assemble > As-built Joint, type Revolute: proximal and block, pick the dowel hole's edge. Again for distal and proximal on the PIP pin hole's edge. Edit Joint Limits: 0 to 90°. Check which way is positive; flip the axis if bending is negative.
5. **Check.** Drive the joints to 45° and 90° and run Inspect > Interference.

## Self-check questions
1. **Why is the block grounded and not the finger?** The block is screwed to the palm; it never moves against the hand. The links move against the block, so they hang off it by joints.
2. **Why does the distal go at (−9.75, 117.2, 1.3) and not 2.1 high like the MCP pin?** The PIP pin sits 0.8 mm nearer the palm than the MCP pin (`PIP_PIN_DROP`), so that the backs of both links are flush.
3. **Why does a positive angle bend toward the palm?** The joint axis points along −X. Curl your right hand's fingers with the thumb along −X: they turn from +Y (fingertip direction) toward −Z (palm).
4. **The interference check finds the screws overlapping their parts. Is that a mistake?** No: a self-tapping screw is bigger than its pilot hole on purpose; the overlap is where it cuts its thread. (You can check it: the overlap volume equals the shank's volume minus the pilot's.)
5. **What stops the finger at 0°?** In the assembly, the joint limit. In the real part, the heel stop on the tongue meets the block's slot wall about 2° past straight.
