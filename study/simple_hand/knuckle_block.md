# Study part: knuckle block

Fusion design **Odinv1 / study_hand / knuckle_block**, built by `fusion/knuckle_block.py` (`build()`). The index finger's variant is the design **knuckle_block_index**, built by the same script (`build("index")`). The real parts are `cad/knuckle_block_v1` (`knuckle_block.step`) and the index variant in `cad/palm_frame_v1` (`knuckle_block_index.step`).

| Back of the hand (Front view) | Side (Right view) | Iso | From below (palm side) |
|---|---|---|---|
| ![front](renders/knuckle_block_front.png) | ![right](renders/knuckle_block_right.png) | ![iso](renders/knuckle_block_iso.png) | ![iso bottom](renders/knuckle_block_iso_bottom.png) |

Index variant: ![index from below](renders/knuckle_block_index_iso_bottom.png)

## In plain terms
Each finger hinges on its own small block, and the four blocks sit in a row at the front of the palm frame. At the front, two **lugs** (the fork) hold a steel **dowel**. The finger's first link has a tongue that fits between the lugs and turns on that dowel: this is the knuckle (MCP) joint. Behind the fork the block does three more jobs:
- **Tendon:** the tendon comes from the forearm inside a plastic tube (the **sheath**). The sheath ends in a **socket** in the block's rear face and pushes against the socket's floor. The tendon carries on through a thin **channel** on the palm side, 7.5 mm below the dowel, and out into the finger.
- **Return cord:** an elastic cord on the back of the finger pulls the finger straight again. Its adjustable end is clamped under the head of an **anchor screw** on the block's back. (The cord and its groove are left out of this study part; the screw and its hole stay.)
- **Fixing:** two **heat-set inserts** (brass threads) on the palm side take two M3 screws that come up through the palm frame's **shelf**. The block's rear underside is cut away (the **shelf notch**) so it sits on that shelf.

A small **wire port** at the back takes the fingertip sensor's wire into the palm.

The block is drawn with only three sketches, one for each way of looking at it: from the side, from above and from behind. Each sketch makes several features.

The design uses the finger frame, the same as the finger links: the dowel is the X axis, the finger points +Y, the back of the hand is +Z. The block sits behind the dowel (y from −28 to +6.5).

## Terms
- **MCP joint:** the knuckle joint, where the finger meets the palm.
- **Fork / lug / tongue:** a hinge made of one narrow plate (the tongue, on the finger) between two outer plates (the lugs, on the block), with a pin through all three.
- **Dowel:** a hardened steel pin. It is pressed into the lugs, so it doesn't move; the finger's tongue turns on it.
- **Sheath:** the 4 mm × 2 mm PTFE tube the tendon slides in. It carries the tendon's pull back to the forearm as a push, so the hand doesn't bend when the tendon pulls.
- **Heat-set insert:** a small threaded brass sleeve pressed into a plastic hole with a hot soldering iron. It gives a strong metal thread.
- **Pilot hole:** a hole smaller than the screw, so the screw cuts its own thread.
- **Flexion step:** the palm side cut away in front of the block, so the finger's palm corner has room when it bends to 90°.
- **Knuckle bevel:** the 45° slope from the lug circle up to the back face.

## The timeline, group by group
| # | Group | Why it's there |
|---|---|---|
| 1 | Body: one side profile (lug end, knuckle bevel, flexion step, shelf notch, dowel hole) | One side-view drawing, pushed out to the block's width (`BLOCK_W`), gives the whole outline: the back and palm faces flush with the palm, the round lug end round the dowel, the bevel, the flexion step (two lines) and the shelf notch. The dowel hole is a circle drawn inside the outline, so it is part of the same extrude. |
| 2 | Top view: fork slot, 2 insert holes and the anchor screw hole | One sketch from above. The slot rectangle is cut through (it makes the two lugs). The two insert circles (each with a ring round it for the insert) are cut `INSERT_HOLE` deep, starting at the shelf notch face and going up. The small circle on the centre line is the anchor screw's pilot hole, cut 7 mm down from the back face. Each cut starts and ends at its own height (`extrude_span` in the script), so the sketch stays on the plain XY plane. (Index variant: one insert hole, plus the M2 pilot as a fourth cut.) |
| 3 | Rear view: sheath socket, tendon channel and wire port | One sketch seen from behind, on the XZ plane: three circles round the tendon line (7.5 mm under the dowel = the tendon's moment arm `R_MCP`) and the wire circle. The socket (Ø4.05) is cut `BLOCK_SOCKET_DEPTH` deep from the rear face; its floor stops the sheath. The channel (Ø1.37) goes through everything, out into the flexion step. The wire port is a plain Ø2.5 tunnel from the rear face to 9 mm behind the dowel. |
| 3b | Thumb clearance (index variant only): the frame's seat cylinder continued into the block | A 3D sketch with one locked line on the thumb's swing axis (end points from `params/` `thumb_frame()`, moved into the block's frame), and one Pipe cut along it: the palm frame's thumb seat cylinder (Ø 23.4 = `SEAT_D`, on to `SEAT_END_T` = t 20) carried on into the block. It takes 232 mm³ off the block's rear, palm-side corner on the thumb side, so the thumb's carrier, pin and pulley swing past. Without it the study hand's assembly showed the carrier inside the block (25 mm³ at the opposed stop). |
| 4 | Bought part: the Ø3 dowel | Extruded from the dowel circle in sketch 1, as a new component, 18 mm long, so it ends 0.6 mm inside each side face. |
| 5 | Bought part: PTFE sheath end in its socket | Extruded from the ring between the sheath's bore and the socket in sketch 3, as its own component: 10 mm in the socket, 10 mm behind the block. |
| 6 | Bought part: heat-set inserts | Extruded from the rings in sketch 2, as one component. |
| 7 | Bought part: M3 anchor screw | The M3 × 6 screw, its own component, head resting on the back face. |

**10 timeline items of its own** (3 sketches, 7 features), plus 9 for the four bought parts (19 in all). The index variant has 13 of its own (the M2 pilot, and the thumb clearance's sketch and cut) and 22 in all. Every sketch is fully constrained, and every dimension is a user parameter or an expression of them. The bought parts come last in the timeline, after every cut, so no cut touches them.

## The dimensions that matter
| Name | Value (mm) | Tag | Where it comes from |
|---|---|---|---|
| `BLOCK_W` | 19.2 | PROVISIONAL | Finger pitch 19.5 minus a 0.3 mm gap between neighbouring blocks |
| `BLOCK_BACK` | 28.0 | PROVISIONAL | Dowel to rear face: room for the fork, step, channel and sheath socket |
| `Z_HI`, `Z_LO` (study) | 10.9, −15.1 | from `PALM_THICKNESS` 26, `MCP_PIN_DORSAL_OFFSET` 2.1 | Back and palm faces flush with the palm; the dowel sits 2.1 above the palm's mid-plane |
| `PIN_D` + `CLEAR_PIN_PRESS` | 3.0 | PROVISIONAL / DEFAULT | Dowel hole: pin size, the dowel is pressed in |
| `SLOT_W` (study) | 7.2 | from `FINGER_W_BASE`, `KNUCKLE_LUG_T` | Finger width − 2 lugs = the finger's 6.8 tongue + 0.2 each side |
| `R_MCP` | 7.5 | DERIVED | Tendon line below the dowel: the knuckle's moment arm |
| `SOCKET_D` (study), `BLOCK_SOCKET_DEPTH` | 4.05, 10.0 | DEFAULT, PROVISIONAL | Sheath 4.0 + press clearance; 10 deep, floor at y −18 |
| `INSERT_HOLE_D`, `INSERT_HOLE_L` | 4.0, 5.5 | DEFAULT (coupon row G) | M3 heat-set insert holes at (±6, −23), from the notch face up |
| `NOTCH_FRONT` (study), `SHELF_T` (study) | 14.6, 3.5 | from `knuckle_block_v1.py` | The block sits on the frame's 3.5 mm shelf from the rear face to y −14.6 |
| `ANCHOR_BACK` (study) | 22 | from `knuckle_block_v1.py` | Anchor screw 22 behind the dowel |
| `INDEX_BLOCK_SCREW2` (index only) | (−4.5, −18) | PROVISIONAL | The M2's pilot, Ø1.6 × 6, in place of the thumb-side insert |

"(study)" means a local parameter of this design: either a relation between the params (its expression shows it) or a value copied from `cad/knuckle_block_v1/knuckle_block_v1.py`, with the reason in its comment.

## What was simplified from the real part
| Real part (`cad/knuckle_block_v1`) | Study part |
|---|---|
| Dowel hole, sheath socket and wire tunnel are teardrops (they print without support) | Round holes |
| Flexion step roof 0.1 mm above the lug circle | The step is kept (without it the finger's palm corner hits the block at 90°), as two lines of the side profile, roof on the lug circle (0.1 mm lower) |
| PTFE liner stub (Ø2.05 × 3 counterbore) at the fork end of the tendon channel | Plain Ø1.37 channel all the way, no liner |
| Wire port: a cross slot from the cord groove, then the tunnel | Only the tunnel (a plain hole from the rear face) |
| Cord groove on the back (1.4 mm wide, floor at z 4.3, from the anchor to over the bevel) | Left out: no cord, so no groove |
| Anchor seat: a 45° cone Ø6.2 where the screw head pinches the cord, then a Ø2.5 pilot to z −1.45 ending in a drill point | A plain Ø2.5 pilot, 7 mm deep from the back face (z 10.9 down to 3.9); the screw is a button head resting on the back face |
| Dowel hole as its own cut after the fork slot | Drawn in the side profile, so it is part of the body extrude |
| Index variant: the thumb's clearance cut (the carrier and knuckle swept from stop to stop, grown 0.6 mm, plus the hub cut) takes about 29 mm³ out of the thumb-side rear corner; the M2 pilot ends in a 118° drill point | One cylinder on the swing axis, the frame's seat cylinder continued (232 mm³: bigger than the real cut, but every interface and the M2 pilot's walls stay clear); flat-bottomed pilot |
| The sheath is 4.0 mm across, pressed into a 4.05 socket | Drawn at the socket's 4.05 |

**Bought parts modelled:** the Ø3 × 18 dowel, 2 heat-set inserts (a 4.0/3.0 sleeve × 5), the M3 × 6 anchor screw, the sheath's end (the last 20 mm: 10 in the socket, 10 behind the block).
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
| Anchor screw pilot | Ø2.5 at (0, −22), from the back face down to z 3.9 | Ø2.5 at (0, −22), down to z −1.45 + 45° point | position yes; depth simplified |
| Wire tunnel | Ø2.5 at (6.5, 6.5), y −28 to −9 | same + cross slot | tunnel yes |
| Flexion step | wall y −10.6, roof z −6.5 | wall −10.6, roof −6.4 | 0.1 lower (simplified) |
| Index: M2 pilot | Ø1.6 at (−4.5, −18), z −11.6 to −5.6 | same + drill point | yes |
| Volume | 10 968 mm³ (index 10 793) | 10 549 (index 10 520) | +4.0 % (+2.6 %: no cord groove or anchor cone; a bigger thumb cut) |

## Model it yourself
1. **Parameters, then the side profile.** Add `BLOCK_W`, `BLOCK_BACK`, `PALM_THICKNESS`, `MCP_PIN_DORSAL_OFFSET` and `PIN_D`. On the YZ plane draw the outline: back face at `Z_HI`, palm face at `Z_LO`, rear face at −`BLOCK_BACK`, an arc of radius 6.5 round the origin, the 45° bevel tangent to it, the flexion step and the shelf notch. Add the Ø3 circle at the origin. Make it black, extrude the outline (with the circle as a hole) symmetric to `BLOCK_W`.
2. **Top view on the XY plane.** Draw the 7.2 mm slot rectangle (from 5.6 mm behind the dowel forward), two Ø4.0 circles at (±6, −23) (each with a Ø3 circle inside it), and a Ø2.5 circle at (0, −22). Cut the slot through all. Cut the Ø4.0 circles 5.5 mm up from the notch face (z −11.6) and the Ø2.5 circle 7 mm down from the back face.
3. **Rear view on the XZ plane.** Draw the Ø4.05 socket circle, the Ø1.37 channel circle (concentric, 7.5 mm below the dowel's height) and the Ø2.5 wire circle at (6.5, 6.5). Cut the socket 10 mm deep from the rear face (y −28), the channel through all, the wire hole 19 mm deep from the rear face.
4. **Bought parts last.** Extrude the dowel, the sheath end and the insert rings as new components.

## Self-check questions
1. **Why is the dowel hole 3.0 mm but the finger's hole on the same dowel 3.2 mm?** The dowel is pressed into the block's lugs and must not move (`CLEAR_PIN_PRESS` = 0). The finger's tongue must turn on it, so its hole gets 0.2 mm clearance (`CLEAR_PIN_RUNNING`).
2. **Why does the sheath push on a floor instead of just ending in a hole?** The tendon pulls the finger; the sheath carries the same force back to the forearm as a push. The floor takes that push (about 4 MPa on the sheath's end ring at the 40 N peak, `knuckle_block_v1` README). Without a floor the sheath would slide forward into the finger.
3. **Why is the tendon channel 7.5 mm below the dowel?** That distance is the knuckle's moment arm `R_MCP`. A bigger arm gives more turning force for the same pull; 7.5 mm (with 5.5 at the middle joint) keeps a pinch from slipping at the fingertip (`finger_statics.py` §2, §7).
4. **In the real block the cord groove's floor is at 4.3 mm. Why that height?** It's the same height as the proximal link's cord lane floor, so the cord runs in a straight line from the finger onto the block without kinking at the joint. (The groove is not modelled here, but the anchor screw sits where the cord ends.)
5. **Why does the index block have one insert and an M2 instead of two inserts?** The thumb swings close to the index block and cuts away the corner where the thumb-side insert was. The M2 sits further in (−4.5, −18), clear of the thumb, and still holds the block (worst case 46 N on the M2, limit 60 N, `palm_frame_v1` README).
6. **Why can the top-view sketch sit on the plain XY plane when the insert holes start 11.6 mm below it?** An extrude can start at any distance from its sketch plane, so one sketch serves features at different heights. That is why this block has no offset planes.
