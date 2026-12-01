# Study part: finger proximal link

Fusion design **Odinv1 / study_hand / finger_proximal**, built by `fusion/finger_proximal.py`. The real part is `cad/finger_v2` (`proximal.step`).

| Back of the finger (Front view) | Side (Right view) | Iso | Palm side (Back view) |
|---|---|---|---|
| ![front](renders/finger_proximal_front.png) | ![right](renders/finger_proximal_right.png) | ![iso](renders/finger_proximal_iso.png) | ![back](renders/finger_proximal_back.png) |

## In plain terms
The proximal link is the first bone of the finger, from the knuckle to the middle joint. At its back end, a narrow **tongue** sits in the knuckle block's fork and turns on a steel pin (the knuckle, or MCP joint). At its front end, a **fork** holds the next link's tongue on a second pin (the middle joint, or PIP joint). That pin is pressed tight into this link. The **tendon** runs through a channel on the palm side. Pulling it bends both joints. A small screw on the back clamps the ends of the elastic **return cords** that straighten the finger again (the cords and their grooves are left out of this study part).

This part is drawn with very few steps on purpose: one side-view sketch gives the whole body, the tongue and both pin holes, so you can see how much one good sketch can do.

## Terms
- **MCP / PIP:** the knuckle joint and the middle joint of the finger.
- **Tongue / fork:** a joint made of one narrow plate (tongue) between two outer plates (the fork's lugs), with a pin through all three.
- **Heel stop:** the flat face behind the tongue's pin. When the finger is straight it meets the fork's back wall, so the joint can't bend backwards (only about 2° past straight).
- **Moment arm:** how far the tendon runs from a joint's pin. A bigger arm gives more turning force for the same pull.
- **Return cord:** round elastic cord on the back of the finger that opens it.
- **Pilot hole:** a hole smaller than the screw, so the screw cuts its own thread in the plastic.
- **Fully constrained sketch:** every line has a fixed size and place (it shows black in Fusion).

## The timeline, group by group
| # | Group | Why it's there |
|---|---|---|
| 1 | Body and MCP tongue: one side profile | **One sketch, two extrudes.** The sketch is a side view with two outlines that share an edge: the link body (length, depth, the round end round the PIP pin, and the cut-away step under it so the next link's palm corner has room when the PIP bends), and the narrow MCP tongue behind it. The tongue outline ends in the heel stop face, so the stop needs no feature of its own. Two circles are drawn in the same sketch: the MCP hole (0.2 mm bigger than the pin so it turns) in the tongue, and the PIP hole (exactly pin size, because the pin is pressed in) in the body. Extrude the body to the full width, then the tongue to the narrower tongue width. |
| 2 | PIP fork slot and clamp screw hole: one top view | One sketch from above: the slot rectangle and one small circle. The slot is cut through, which makes the fork for the next link's tongue. The circle is the clamp screw's pilot hole, cut from the back face down 7 mm (a plain round hole). |
| 3 | Tendon path: palm-side channel at the moment arms | A straight round channel, drawn as one line, that starts 7.5 mm below the MCP pin and ends 5.5 mm below the PIP pin. Those two distances are the moment arms. |
| – | Palm-side edges rounded | One fillet on the two long palm-side edges (a single feature, so Fusion doesn't group it). |
| 4 | Bought part: PIP pin, pressed into this link's fork | The Ø3 × 16 steel pin, its own component, sitting in the PIP hole. |
| 5 | Bought part: M2 cord clamp screw | The M2 × 6 screw, its own component, head resting on the back face. |

**9 timeline items of its own** (3 sketches, 6 features), plus 6 for the two bought parts (15 in all). Every sketch is fully constrained, and every dimension is a user parameter or an expression of them (Modify > Change Parameters shows them all, with their source in the comment).

## The dimensions that matter
| Name | Value (mm) | Tag | Where it comes from |
|---|---|---|---|
| `FINGER_L_PROX` | 25.4 | PROVISIONAL | MCP pin to PIP pin: the link's working length |
| `FINGER_W_BASE`, `FINGER_D_BASE` | 15.2, 15.2 | PROVISIONAL | Width and depth at the knuckle, from Ahaan's measured finger (0.6 in) |
| `MCP_PIN_DORSAL_OFFSET` | 2.1 | DERIVED | Pin 2.1 mm toward the back of centre, so the tendon gets a 7.5 mm arm (`finger_statics.py` §7) |
| `PIP_PIN_DROP` (study) | 0.8 | from params | PIP pin this far palm-side of the MCP pin, so both links' backs line up |
| `R_MCP`, `R_PIP` | 7.5, 5.5 | DERIVED | Tendon moment arms at the knuckle and middle joint (ratio 1.36) |
| `PIN_D` + `CLEAR_PIN_RUNNING` / `CLEAR_PIN_PRESS` | 3.2 / 3.0 | PROVISIONAL / DEFAULT | MCP hole (pin turns) / PIP hole (pin pressed in) |
| `TONGUE_W`, `SLOT_W` (study) | 6.8, 7.2 | from `KNUCKLE_LUG_T` 4.0, `LUG_SIDE_GAP` 0.2 | Tongue = width − 2 lugs − 2 gaps; slot = tongue + 2 gaps |
| `Y_CLAMP` (study) | 12.5 | from `finger_v2.py` | Clamp screw position; sets the MCP cord's free length (34.5 mm, `return_cords.py`) |

"(study)" means a local parameter of this design, either a relation between the params (its expression shows it) or a value copied from `cad/finger_v2/finger_v2.py`, with the reason in its comment.

## What was simplified from the real part
| Real part (`cad/finger_v2`) | Study part |
|---|---|
| Fork lugs: round end + 45° chamfer up to the back (prints without support) | Round end, then straight up to the back |
| Cut-away step under the PIP end, roof 0.1 mm above the lug circle | The step is kept (without it the links hit at 90°), as two lines of the side profile, roof on the lug circle (0.1 mm lower) |
| Tongue heel has a 1.5 mm 45° chamfer on top | Square heel; the heel stop is part of the tongue outline, not a separate feature |
| Two cord lanes on the back (1.4 mm for the MCP cord, 2.8 mm for the two-strand PIP cord, 1.2 mm deep, deeper over the heel) | Left out: no cord, so no lanes |
| Cord clamp: M2 countersunk screw in a cone seat, its head 0.6 mm below the back face | Plain Ø1.6 pilot hole, 7 mm deep; the screw is a button head resting on the back face (its top is 1.3 mm above the back, not below it) |
| Tendon channel is a flat-topped teardrop (prints on its back), with a PTFE liner counterbore (Ø2.05 × 3) at each end | Plain round channel, no liners |
| Pin holes are teardrops | Round holes |
| PIP pin hole cut as its own step after the fork slot | Drawn in the side profile, so it is part of the body extrude |
| Back long edges chamfered 1 mm (the bed side when printing) | Square |

**Bought parts skipped** (they add clutter, not understanding): the two PTFE liner stubs, the tendon itself (it runs through the whole finger and belongs in the assembly), the two elastic cords, and the MCP dowel (it belongs to the knuckle block, which holds it fixed).

## Check against the real part
Measured in Fusion (study) and on `cad/finger_v2/export/proximal.step` with build123d (real), finger frame, mm.

| Interface | Study | Real | Match |
|---|---|---|---|
| MCP pin hole: Ø, axis (y, z) | 3.2 at (0, 0), along X | 3.2 at (0, 0), along X | yes |
| PIP pin hole: Ø, axis (y, z) = link length | 3.0 at (25.4, −0.8) | 3.0 at (25.4, −0.8) | yes |
| Tendon channel: Ø, start, slope | 1.37 from (6.0, −7.5), rises 0.1 per mm | same | yes |
| Tendon arms: below MCP pin / below PIP pin | 7.5 / 5.5 | 7.5 / 5.5 | yes |
| Width, depth at the base | 15.2 × 15.2 (z −9.7 … 5.5) | 15.2 × 15.2 | yes |
| Width at the PIP end, front of the lugs | 15.2, y 31.4 | 15.2, y 31.4 | yes |
| MCP tongue width, heel face | 6.8 (x ±3.4), y −5.45 | 6.8, y −5.45 | yes |
| PIP fork slot width, back wall | 7.2 (x ±3.6), y 19.9 | 7.2, y 19.9 | yes |
| Clamp pilot: Ø, position | 1.6 at y 12.5 | 1.6 at y 12.5 | yes |
| Relief roof | z −6.8 | z −6.7 | 0.1 lower (simplified) |
| Volume | 4561 mm³ | 4382 mm³ | +4.1 % (no liners, chamfers, teardrops; the real lanes' removed material is missing here) |

## Model it yourself
1. **New design, parameters first.** Add `FINGER_L_PROX`, `FINGER_W_BASE`, `FINGER_D_BASE`, `MCP_PIN_DORSAL_OFFSET`, `PIN_D` and the clearances as user parameters. Put the MCP pin on the X axis at the origin.
2. **One side profile on the YZ plane.** Draw the body outline: back face at `Z_BACK`, palm face at `−Z_PALM`, the step at `RELIEF_Y`, and an arc of radius `R_LUG` round a point at the PIP pin. Next to it, sharing its rear edge, draw the tongue outline: round palm-side end `R_TONGUE` round the origin, and the heel stop face at the back. Add the Ø3.2 circle at the origin and the Ø3.0 circle at the PIP pin. Make it black (fully constrained). Extrude the body profile (the one with the PIP circle as a hole) symmetric to `FINGER_W_BASE`, then the tongue profile (with the MCP circle as a hole) symmetric to `TONGUE_W`, as a join.
3. **Top view on the XY plane.** Draw the slot rectangle (`SLOT_W` wide, from 5.5 mm behind the PIP pin to past the front) and a Ø1.6 circle at `Y_CLAMP`. Cut the slot through all. Cut the circle from the back face down 7 mm (Extrude, "2 sides", up 6.5 and down 1.5 from the sketch plane).
4. **Tendon.** Draw one line on the YZ plane from 7.5 mm under the MCP pin to 5.5 mm under the PIP pin and use Pipe (cut, Ø1.37).
5. **One fillet** (R2) on the two long palm-side edges.

## Self-check questions
1. **Why is the MCP pin 2.1 mm toward the back of the finger, not in the middle?** The tendon on the palm side needs a big moment arm (7.5 mm) for a strong grip that doesn't slip at the fingertip (`finger_statics.py` §2: 6/5 mm arms let the pad slip at friction 0.6, 7/5 holds). With the pin moved 2.1 mm back in a 15.2 mm finger, the arm fits and 3.9 mm of wall is still left over the pin (§7).
2. **Why is the MCP hole 3.2 mm but the PIP hole 3.0 mm?** The tongue must turn on its pin, so it gets 0.2 mm clearance (`CLEAR_PIN_RUNNING`). The PIP pin is pressed into this link's lugs and must not move, so its hole is pin size (`CLEAR_PIN_PRESS` = 0; printed holes come out slightly small).
3. **The real link has two cord lanes on its back, one 1.4 mm wide and one 2.8 mm. Why different?** The middle joint's cord must be about 3–7 times stiffer than the knuckle's, so the knuckle closes first and the middle joint follows (D-033, `return_cords.py`). Two strands side by side double the stiffness, and they need the wider lane. (The lanes are not modelled here.)
4. **What stops the finger bending backwards?** The heel stop: the flat face behind the tongue's pin meets the knuckle block's slot wall about 2° past straight (`HEEL_GAP` 0.15 mm).
5. **Why the cut-away step under the PIP end?** When the PIP bends to 90°, the distal link's palm corner swings into this space. Without the step the two links would hit before 90°.
6. **Why can one sketch make both the body and the tongue, when they have different widths?** A sketch only describes the side view. The width comes from each extrude, so the same drawing can be pushed out 15.2 mm for the body and 6.8 mm for the tongue.
