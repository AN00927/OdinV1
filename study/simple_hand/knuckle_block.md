# Study part: knuckle block

Fusion design **Odinv1 / study_hand / knuckle_block**, built by `fusion/knuckle_block.py` (`build()`). The index finger's variant is the design **knuckle_block_index**, built by the same script (`build("index")`). The real parts are `cad/knuckle_block_v1` (`knuckle_block.step`) and the index variant in `cad/palm_frame_v1` (`knuckle_block_index.step`).

| Back of the hand (Front view) | Side (Right view) | Iso | From below (palm side) |
|---|---|---|---|
| ![front](renders/knuckle_block_front.png) | ![right](renders/knuckle_block_right.png) | ![iso](renders/knuckle_block_iso.png) | ![iso bottom](renders/knuckle_block_iso_bottom.png) |

Index variant: ![index from below](renders/knuckle_block_index_iso_bottom.png)

## In plain terms
Each finger hinges on its own small block, and the four blocks sit in a row at the front of the palm frame. At the front, two **lugs** (the fork) hold a steel **dowel**. The finger's first link has a tongue that fits between the lugs and turns on that dowel: this is the knuckle (MCP) joint. Behind the fork the block does three more jobs:
- **Tendon:** the tendon comes from the forearm inside a plastic tube (the **sheath**). The sheath ends in a **socket** in the block's rear face and pushes against the socket's floor. The tendon carries on through a thin **channel** on the palm side, 7.5 mm below the dowel, and out into the finger.
- **Return cord:** an elastic cord on the back of the finger pulls the finger straight again. It lies in a **groove** on the block's back and is clamped under the head of a **countersunk screw**. Loosen the screw, pull the cord tighter, tighten it again: that sets how strongly the finger opens.
- **Fixing:** two **heat-set inserts** (brass threads) on the palm side take two M3 screws that come up through the palm frame's **shelf**. The block's rear underside is cut away (the **shelf notch**) so it sits on that shelf.

A small **wire port** at the back takes the fingertip sensor's wire into the palm.

The design uses the finger frame, the same as the finger links: the dowel is the X axis, the finger points +Y, the back of the hand is +Z. The block sits behind the dowel (y from −28 to +6.5).

## Terms
- **MCP joint:** the knuckle joint, where the finger meets the palm.
- **Fork / lug / tongue:** a hinge made of one narrow plate (the tongue, on the finger) between two outer plates (the lugs, on the block), with a pin through all three.
- **Dowel:** a hardened steel pin. It is pressed into the lugs, so it doesn't move; the finger's tongue turns on it.
- **Sheath:** the 4 mm × 2 mm PTFE tube the tendon slides in. It carries the tendon's pull back to the forearm as a push, so the hand doesn't bend when the tendon pulls.
- **Heat-set insert:** a small threaded brass sleeve pressed into a plastic hole with a hot soldering iron. It gives a strong metal thread.
- **Countersunk screw / pilot hole:** a screw with a cone-shaped head that sits in a cone-shaped seat; the pilot is a hole smaller than the screw, so the screw cuts its own thread.
- **Flexion relief:** the palm side cut away in front of the block, so the finger's palm corner has room when it bends to 90°.
- **Knuckle bevel:** the 45° slope from the lug circle up to the back face.

## The timeline, group by group
| # | Group | Why it's there |
|---|---|---|
| 1 | Body: side profile (lug end, knuckle bevel, flexion relief, shelf notch) | One side-view drawing, pushed out to the block's width (`BLOCK_W`), gives the whole outline: the back and palm faces flush with the palm, the round lug end round the dowel, the bevel, the flexion relief step and the shelf notch. The same sketch holds the dowel's circle for group 2. |
| 2 | MCP joint: fork slot, dowel hole and the Ø3 dowel | A slot from the top view makes the two lugs. The dowel hole is pin size (pressed in). The dowel itself is extruded from the same circle as a new component, 18 mm long, so it ends 0.6 mm inside each side face. |
| 3 | Tendon path: rear sheath socket, tendon channel and the sheath end | One sketch on the rear face, three circles round the tendon line (7.5 mm under the dowel = the tendon's moment arm `R_MCP`). The socket is cut `BLOCK_SOCKET_DEPTH` deep; its floor stops the sheath. The channel goes on through to the relief. The sheath end is extruded from the ring between the socket and the sheath's bore, as its own component. |
| – | Wire port (fingertip sensor wire, plain tunnel) | One feature from the same rear sketch, so Fusion doesn't group it: a plain Ø2.5 tunnel from the rear face to 9 mm behind the dowel. |
| 4 | Shelf screws: 2 insert holes from the palm side and the 2 inserts | A plane at the notch face, two hole centres. The holes are cut `INSERT_HOLE` deep, then the two inserts are extruded from the ring between the hole and the M3 thread, as one component. (Index variant: one insert on the little-finger side, plus the M2 pilot.) |
| 5 | Return cord: back groove and anchor screw seat | The groove is a side-view rectangle cut to the cord's width, at the same floor height as the finger's cord lane, so the cord runs straight. The anchor seat is a half-section revolved round the screw's axis: straight bore, 45° cone (the head pinches the cord here), pilot and drill point. |
| 6 | Bought part: M3 anchor screw (the cord's adjustable end) | The M3 × 6 countersunk screw, its own component, seated in the cone. |

26 features in all (16 for the block, 10 for its four bought parts), 7 sketches, every sketch fully constrained, every dimension a user parameter or an expression of them. The index variant has 27.

## The dimensions that matter
| Name | Value (mm) | Tag | Where it comes from |
|---|---|---|---|
| `BLOCK_W` | 19.2 | PROVISIONAL | Finger pitch 19.5 minus a 0.3 mm gap between neighbouring blocks |
| `BLOCK_BACK` | 28.0 | PROVISIONAL | Dowel to rear face: room for the fork, relief, channel and sheath socket |
| `Z_HI`, `Z_LO` (study) | 10.9, −15.1 | from `PALM_THICKNESS` 26, `MCP_PIN_DORSAL_OFFSET` 2.1 | Back and palm faces flush with the palm; the dowel sits 2.1 above the palm's mid-plane |
| `PIN_D` + `CLEAR_PIN_PRESS` | 3.0 | PROVISIONAL / DEFAULT | Dowel hole: pin size, the dowel is pressed in |
| `SLOT_W` (study) | 7.2 | from `FINGER_W_BASE`, `KNUCKLE_LUG_T` | Finger width − 2 lugs = the finger's 6.8 tongue + 0.2 each side |
| `R_MCP` | 7.5 | DERIVED | Tendon line below the dowel: the knuckle's moment arm |
| `SOCKET_D` (study), `BLOCK_SOCKET_DEPTH` | 4.05, 10.0 | DEFAULT, PROVISIONAL | Sheath 4.0 + press clearance; 10 deep, floor at y −18 |
| `INSERT_HOLE_D`, `INSERT_HOLE_L` | 4.0, 5.5 | DEFAULT (coupon row G) | M3 heat-set insert holes at (±6, −23), from the notch face up |
| `NOTCH_FRONT` (study), `SHELF_T` (study) | 14.6, 3.5 | from `knuckle_block_v1.py` | The block sits on the frame's 3.5 mm shelf from the rear face to y −14.6 |
| `CORD_FLOOR`, `ANCHOR_BACK` (study) | 4.3, 22 | from `RETURN_CORD_D` (DEFAULT) | Groove floor = the finger's MCP cord lane floor; anchor screw 22 behind the dowel |
| `INDEX_BLOCK_SCREW2` (index only) | (−4.5, −18) | PROVISIONAL | The M2's pilot, Ø1.6 × 6, in place of the thumb-side insert |

"(study)" means a local parameter of this design: either a relation between the params (its expression shows it) or a value copied from `cad/knuckle_block_v1/knuckle_block_v1.py`, with the reason in its comment.

## What was simplified from the real part
| Real part (`cad/knuckle_block_v1`) | Study part |
|---|---|
| Dowel hole, sheath socket and wire tunnel are teardrops (they print without support) | Round holes |
| Flexion relief roof 0.1 mm above the lug circle | Roof on the lug circle (0.1 mm lower) |
| PTFE liner stub (Ø2.05 × 3 counterbore) at the fork end of the tendon channel | Plain Ø1.37 channel all the way, no liner |
| Wire port: a cross slot from the cord groove, then the tunnel | Only the tunnel (a plain hole from the rear face) |
| Cord groove runs from the anchor to y +7 (over the bevel) | Runs from the anchor into the fork slot (the same cut, where it matters) |
| Index variant: the thumb's swing space cuts about 29 mm³ out of the thumb-side rear corner; the M2 pilot ends in a 118° drill point | Not modelled (the thumb comes later); flat-bottomed pilot |
| The sheath is 4.0 mm across, pressed into a 4.05 socket | Drawn at the socket's 4.05 |

**Bought parts modelled:** the Ø3 × 18 dowel, 2 heat-set inserts (a 4.0/3.0 sleeve × 5), the M3 × 6 countersunk anchor screw, the sheath's end (the last 20 mm: 10 in the socket, 10 behind the block).
**Skipped:** the PTFE liner stub (one tiny tube that adds nothing to how the block works), the two M3 shelf screws and the index's M2 socket-head screw (they come up through the palm frame's shelf, so they belong with the palm frame in the assembly), the tendon and the return cord (they run through the whole finger; the assembly is the place for them).

## Check against the real part
Measured in Fusion (study) and on `cad/knuckle_block_v1/export/knuckle_block.step` and `cad/palm_frame_v1/export/knuckle_block_index.step` with build123d (real), finger frame, mm.

| Interface | Study | Real | Match |
|---|---|---|---|
| Width; rear face; back / palm faces | 19.2 (x ±9.6); y −28.0; z 10.9 / −15.1 | same | yes |
| Dowel hole: Ø, axis | 3.0 on the X axis through the origin | same | yes |
| Lug circle | R 6.5 | R 6.5 | yes |
| Fork slot: width, back wall | 7.2 (x ±3.6), y −5.6 | same | yes (proximal tongue 6.8: 0.2 a side) |
| Shelf notch | rear face to y −14.6, underside z −11.6 | same | yes |
| M3 insert holes | Ø4.0 at (±6, −23), z −11.6 to −6.1 | same | yes |
| Sheath socket | Ø4.05, y −28 to −18, centre z −7.5 | same | yes |
| Tendon line | Ø1.37 at z −7.5 | Ø1.37 at z −7.5, + liner bore y −13.6 to −10.6 | yes (no liner) |
| Cord groove | 1.4 wide (x ±0.7), floor z 4.3 | same | yes |
| Anchor | pilot Ø2.5 at y −22 to z −1.45 + 45° point; seat Ø6.2 from z 5.65 | same | yes |
| Wire tunnel | Ø2.5 at (6.5, 6.5), y −28 to −9 | same + cross slot | tunnel yes |
| Flexion relief | wall y −10.6, roof z −6.5 | wall −10.6, roof −6.4 | 0.1 lower (simplified) |
| Index: M2 pilot | Ø1.6 at (−4.5, −18), z −11.6 to −5.6 | same + drill point | yes |
| Volume | 10 663 mm³ (index 10 720) | 10 549 (index 10 520) | +1.1 % (+1.9 %: no thumb cut) |

## Model it yourself
1. **Parameters, then the side profile.** Add `BLOCK_W`, `BLOCK_BACK`, `PALM_THICKNESS`, `MCP_PIN_DORSAL_OFFSET` and `PIN_D`. On the YZ plane draw the outline: back face at `Z_HI`, palm face at `Z_LO`, rear face at −`BLOCK_BACK`, an arc of radius 6.5 round the origin, the 45° bevel tangent to it, the relief step and the shelf notch. Add the Ø3 circle at the origin. Make it black, extrude it symmetric to `BLOCK_W`.
2. **Fork.** Sketch the 7.2 mm slot from the top (XY plane) from 5.6 mm behind the dowel forward, and cut through all. Cut the dowel circle through all.
3. **Rear face.** Offset plane at the rear face. Draw the socket (Ø4.05) and the channel (Ø1.37) round a point 7.5 mm below the dowel's height, and the wire hole. Cut the socket 10 deep, the channel through all, the wire hole 19 deep.
4. **Palm side.** Offset plane at the notch face (z −11.6). Two points at (±6, −23), Ø4.0 circles, cut 5.5 up.
5. **Back.** A side-view rectangle for the cord groove (floor at 4.3), cut symmetric 1.4 wide. Then a half-section of the anchor seat (bore, 45° cone, pilot, point) and Revolve-cut it round its axis.

## Self-check questions
1. **Why is the dowel hole 3.0 mm but the finger's hole on the same dowel 3.2 mm?** The dowel is pressed into the block's lugs and must not move (`CLEAR_PIN_PRESS` = 0). The finger's tongue must turn on it, so its hole gets 0.2 mm clearance (`CLEAR_PIN_RUNNING`).
2. **Why does the sheath push on a floor instead of just ending in a hole?** The tendon pulls the finger; the sheath carries the same force back to the forearm as a push. The floor takes that push (about 4 MPa on the sheath's end ring at the 40 N peak, `knuckle_block_v1` README). Without a floor the sheath would slide forward into the finger.
3. **Why is the tendon channel 7.5 mm below the dowel?** That distance is the knuckle's moment arm `R_MCP`. A bigger arm gives more turning force for the same pull; 7.5 mm (with 5.5 at the middle joint) keeps a pinch from slipping at the fingertip (`finger_statics.py` §2, §7).
4. **Why is the cord groove's floor at 4.3 mm?** It's the same height as the proximal link's cord lane floor, so the cord runs in a straight line from the finger onto the block without kinking at the joint.
5. **Why does the index block have one insert and an M2 instead of two inserts?** The thumb swings close to the index block and cuts away the corner where the thumb-side insert was. The M2 sits further in (−4.5, −18), clear of the thumb, and still holds the block (worst case 46 N on the M2, limit 60 N, `palm_frame_v1` README).
