# Palm layout model v0

**A layout model, not print-ready parts. Provisional:** it fixes where everything between the wrist and the knuckles goes and checks that it fits, moves and prints. It answers one question for study 12 (`research/trade-studies/12-palm-and-wrist.md`): **do the knuckles, the thumb base, the five tendon sheaths, the sensor wires and the wrist joint fit in a human-sized palm without hitting the fingers or the thumb?** The real parts are drawn in Phase 3 from these positions.

| Open hand, thumb opposed (palm side) | Pinch (index meets thumb) | Key grip (thumb on the index's side) |
|---|---|---|
| ![open](renders/open_opposed_from_palm.png) | ![pinch](renders/pinch.png) | ![key](renders/key_grip.png) |

| Frame with the sheaths and thumb base | One knuckle block | Frame as printed (wrist face down) |
|---|---|---|
| ![frame](renders/frame_sheaths_module.png) | ![block](renders/knuckle_block.png) | ![print](renders/frame_print_pose_radial.png) |

## In plain terms
The palm is built from separate pieces (Ahaan's choice, 2026-11-24):
- a **frame** that bolts to the forearm and carries everything,
- **four knuckle blocks**, one under each finger, screwed onto the front of the frame,
- a **thumb base** (the "thenar module") that bolts onto the thumb side.

Each finger hangs on its own knuckle block, the same block it is bench-tested on, so a finger comes off with two screws. The five tendons arrive from the forearm in smooth plastic tubes (sheaths), which the frame guides in gentle curves to each knuckle. The script builds all of this, then moves every finger and the thumb through their whole range and checks that nothing collides, that every tube has enough plastic round it, and that each part can be 3D-printed without support material.

## Terms
- **Frame:** the main palm part, printed standing on its wrist face, so its curved tunnels come out round.
- **Knuckle block:** the piece that holds one finger's knuckle pin, its tendon guide and the end of its sheath. Printed lying on its back, so the fork that holds the pin is strong.
- **Thenar module:** the bolt-on thumb base, with the thumb's swing pivot and a small ball bearing (idler) that turns the thumb tendon onto the pivot axis. It is split in two halves along the plane of the pivot axis and the thumb sheath, so each half prints flat and the bearing's axle is clamped between them.
- **Carrier:** the part the thumb hangs on; it turns on the pivot between the two click-stops.
- **Sheath / tunnel:** the 2 × 4 mm PTFE tube a tendon slides in, and the hole in the frame it lies in.
- **Shelf:** the frame's ledge on the palm side under the back of each knuckle block; the block's two screws go through it.
- **Gallery:** the tunnels that carry the fingertip sensor wires to the wrist.
- **Teardrop hole:** a round hole with a pointed (45°) top, so it prints without support.

## Run
`uv run --no-project --python 3.12 --with build123d python cad/palm_layout_v0/palm_layout_v0.py` (about 2 minutes; add `--poses` to also write the pinch, tripod, key and lateral assemblies, ≈ 6 MB each and not kept in git). It reads `params/`, imports `cad/finger_v1`, `cad/thumb_rig_v0` and `research/calcs/tendon_routes.py` (the sheath routes; nothing there is changed), prints the report and writes `export/`:
- `frame.step`, `knuckle_block.step` (the middle, ring and little blocks), `block_index.step` (the index block, trimmed by the thumb's clearance), `thenar_module_a.step` and `thenar_module_b.step` (the two halves), `carrier_opposed.step` / `carrier_lateral.step` (layout envelopes), `sheaths.step`, all in the hand frame;
- `assembly_open_opp.step`: the whole palm with the fingers and the opposed thumb open;
- `*_print.stl`: each printed part in its print pose (frame standing on its wrist face, blocks on their backs, module halves on the split face);
- `layout_report.txt`: every check below.

Frame: the hand frame of D-024 (+X little finger, +Y fingertips, +Z back of the hand; the thumb is on −X). Shared values come from the palm block of `params/odin_params.py`; the constants at the top of the script are details only this model uses (shelf thickness, insert size, gallery path, infill factors).

## What's in it
| Part | Where | Holds |
|---|---|---|
| Frame | y 0 (wrist face) to the blocks' rear faces (y 55.8–63.8); 62.5 × 43.3 at the wrist, tapering to 77.7 × 26 by y 35 | 5 sheath tunnels, 4 × M3 insert holes and 2 dowel holes in the wrist face, the harness slot (dorsal) and wire gallery, a shelf under each block, the thenar module's seat |
| Knuckle block × 4 | from 28 mm behind each MCP pin to its lug ends; 19.2 wide, 26 deep | the finger_v1 fork (heel stop, no bar), Ø3 pin, flexion relief, tendon channel + PTFE liner, the sheath socket (its floor is the sheath stop), the return-cord anchor (M3 countersunk screw in a 45° seat), a sensor-wire port, 2 M3 inserts from the palm side |
| Thenar module (2 halves) | round the swing axis, from its face 5.5 mm behind the pivot centre back to 25 mm behind it (Ø20) | the carrier's pivot socket, idler 1 (683ZZ) on a Ø3 axle, the tendon bore along the axis; keep-outs for the click-stop plunger, the Hall sensor and the lock pin |
| Carrier (envelope) | hub t −5.5 to +7.5, spigot in the module, MCP fork | the thumb's MCP pin, the sector disc the thumb tendon winds on |

## Checks (run of 2026-11-24)
- **Fingers:** each finger 0–90° at both joints (15° grid) against its own block, the neighbouring blocks, the frame and the thenar module: **0 mm³ everywhere**. At a full fist (90°/90°) the fingertip reaches 1.9 mm into the palm face; at 90°/85° it is clear. So the palm face stops the fist at about 90°/87°, which is study 04a's curled resting pose.
- **Thumb:**
  - at both click-stops, with the opposed stop at −2°, 0 and +2° (its adjustment range), MCP 0–60° and IP 0–80°: **0 mm³**;
  - the open thumb swung from stop to stop in 27 steps: **0 mm³**;
  - the thumb rig's grip poses (pinch, tripod, key, open at either stop) with the index and middle fingers: **no part of the palm touches the thumb or the fingers.**
- **Sheath routes** (arc – straight – arc, every bend radius ≥ 25 mm):

  | Digit | Length (mm) | Total bend (°) | Sheath efficiency μ 0.1 / 0.2 |
  |---|---|---|---|
  | index | 59.2 | 42.6 | 92.8 / 86.2 % |
  | middle | 59.7 | 43.0 | 92.8 / 86.1 % |
  | ring | 55.9 | 13.2 | 97.7 / 95.5 % |
  | little | 52.0 | 37.8 | 93.6 / 87.7 % |
  | thumb (to its stop in the frame) | 23.7 | 42.0 | 92.9 / 86.4 % |
- **Walls:** every sheath tunnel keeps ≥ 1.6 mm (`MIN_WALL`) to the frame's outside, to the thumb's clearance cuts and to the thenar module's seat. The thinnest wall between two channels is **2.0 mm** (index and thumb sheaths, at y ≈ 28). In the thenar module, the bores keep ≥ 1.8 mm to its trimmed side.
- **Pin bearing stress** at the 40 N peak pull: finger tongue 1.96 MPa, block lugs 1.11 MPa, thumb carrier lugs 1.67 MPa (holding at ~25 %: 0.3–0.5 MPa). All under the 5 MPa limit.
- **Mass** (PETG 1.25 g/cm³ × an infill factor, E): frame ≈ 70 g, 4 blocks ≈ 37 g, thenar module ≈ 5 g, carrier ≈ 4 g; **printed palm ≈ 116 g**.
- **Printability** (augura, in each part's print pose; MCP session, 2026-11-24):
  - **Knuckle block, on its back:** no supports. The only flags are the flat 0.7 mm tops of the teardrop holes (design rule 18a; they bridge) and the 1.4 mm cord groove.
  - **Frame, standing on its wrist face (fits the X1E):** no supports needed. Small leftovers to clean up in Phase 3:
    - the thumb sheath's stop face (a 4 mm ring at 42°, 14 mm²);
    - the short joints between wire-gallery segments (≤ 4 mm² at 15–24°, inside the tunnel);
    - a few slivers under 0.5 mm² where the thumb's clearance cut grazes the corner of the index block's shelf (augura reports a "0.00 mm" wall there).
  - **Thenar module halves, on the split face:** the trim beside the index tunnel leaves ≈ 150 mm² at 40° (just under 45°). Phase 3 makes that trim a flat cut.

## Still unverified
- **The thumb geometry itself** (U13): the printed thumb rig decides the opposed stop angle, and the module's stop screw gives ±2°.
- **PTFE sheath bend radius:** 25 mm assumed from listings (13–20 mm). Bend a piece round a 25 mm can and check it doesn't kink or drag (T4).
- **Friction μ** of the braid in PTFE (T4/U6): the efficiencies above use 0.1 and 0.2.
- **Fastener sizes:** M3 heat-set insert holes are Ø4.0 × 5.5 (DEFAULT) until the coupon (T1) sets them.
- **Sensor wire route:** the gallery and the block wire ports are placeholders until the real fingertip sensor's tail is known (STATUS open problem 8). The thumb's sensor and Hall wires still need a path across the swing pivot (Phase 3).
- **Click-stop detail** (plunger, set screw, stop tab, Hall sensor, lock pin) is shown only as keep-out holes; the hub's stop tab and the stop posts are Phase 3.
