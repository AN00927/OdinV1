# Study part: finger distal link

Fusion design **Odinv1 / study_hand / finger_distal**, built by `fusion/finger_distal.py`. The real part is `cad/finger_v2` (`distal.step`).

| Back of the finger (Front view) | Side (Right view) | Iso | Palm side (Back view) |
|---|---|---|---|
| ![front](renders/finger_distal_front.png) | ![right](renders/finger_distal_right.png) | ![iso](renders/finger_distal_iso.png) | ![back](renders/finger_distal_back.png) |

## In plain terms
The distal link is the second bone of the finger plus the fingertip, made as one piece. The real fingertip joint (DIP) doesn't move in our hand: the tip is printed already bent 20° toward the palm, the way most commercial hands do it. At the back end, a **tongue** sits in the proximal link's fork and turns on the PIP pin. The **tendon** comes in under the tongue, runs along the palm side, turns up through a hole and is knotted in a small cone-shaped pocket on the back. So pulling the tendon pulls on this link and bends both joints. The **return cord** for the middle joint runs in a groove on the back and is clamped by a small screw.

This design sits at its **own origin**: the PIP pin is the X axis. In the assembly it goes at the proximal link's PIP pin (25.4 mm along the finger, 0.8 mm palm-side of the MCP pin).

## Terms
- **PIP / DIP:** the middle joint, and the fingertip joint (fixed here at `FINGER_DIP_FIXED` = 20°).
- **Crease:** where the fingertip bends, `FINGER_L_MID` past the PIP pin.
- **Tongue / heel stop / moment arm / return cord / countersunk / pilot hole:** see the proximal sheet (`finger_proximal.md`).
- **Knot pocket:** a cone-shaped hole on the back where the tendon's knot sits and is glued.
- **Pad:** the palm side of the fingertip, the part that touches what you grip.

## The timeline, group by group
| # | Group | Why it's there |
|---|---|---|
| 1 | Body: middle section | A plain box from just in front of the proximal's lugs to the crease, as wide as it is deep (14 mm). |
| 2 | Fingertip: tip bent at the fixed DIP angle | A side profile drawn around a construction line (the tip's centre line) turned 20° palm-ward. The tip is `FINGER_L_TIP` long and `FINGER_D_TIP` deep. Its back stays flat for 10 mm, then bevels down at 45° to the end. Change `FINGER_DIP_FIXED` and the tip re-bends. |
| 3 | PIP joint: tongue, heel stop and pin hole | Same idea as the proximal's MCP tongue: narrow tongue, 0.2 mm running clearance on the pin, heel stop against the proximal's slot wall. |
| 4 | Tendon path: palm-side channel, anchor hole and knot pocket | The channel sits `R_PIP` (5.5 mm) under the PIP pin: that is the PIP moment arm. 4 mm before the crease, a hole goes straight up to the back, and a 90° countersink makes the knot pocket. The back-face plane made here is reused in group 5. |
| 5 | Return cord: back lane and clamp screw hole | A 2.8 mm lane for the two-strand PIP cord, from over the heel to an M2 countersunk clamp 11.5 mm past the PIP pin. This screw is the PIP cord's adjustable end. |
| 6 | Finish: round the palm-side edges and the fingertip end | Palm-side edges of the middle section R2. The fingertip's palm-end corner R4.5 (`FINGERTIP_END_R`), so thumb and index meet pad to pad, not corner first. |
| 7 | Bought part: M2 cord clamp screw | The M2 × 6 countersunk screw as its own component. |

20 features in all, 7 sketches, every sketch fully constrained, every dimension a user parameter or an expression of them.

## The dimensions that matter
| Name | Value | Tag | Where it comes from |
|---|---|---|---|
| `FINGER_L_MID` | 21.6 mm | PROVISIONAL | PIP pin to the crease (= Ahaan's measured finger segment, 0.85 in) |
| `FINGER_L_TIP` | 21.6 mm | PROVISIONAL | Crease to the fingertip end |
| `FINGER_DIP_FIXED` | 20° | PROVISIONAL | Fixed tip curl (commercial hands ≈ 20°) |
| `FINGER_D_PIP`, `FINGER_D_TIP`, `FINGER_W_TIP` | 14.0, 12.7, 12.7 mm | PROVISIONAL | Section at the PIP (square) and at the tip |
| `PIP_PIN_DORSAL_OFFSET` | 0.7 mm | DERIVED | Pin 0.7 mm toward the back, so the tendon gets a 5.5 mm arm with 4.7 mm wall over the pin (`finger_statics.py` §7) |
| `R_PIP` | 5.5 mm | DERIVED | Tendon moment arm at the PIP |
| `PIN_D` + `CLEAR_PIN_RUNNING` | 3.2 mm | PROVISIONAL / DEFAULT | Tongue hole: turns on the PIP pin |
| `TONGUE_W` (study) | 6.8 mm | from `KNUCKLE_LUG_T`, `LUG_SIDE_GAP` | Fits the proximal's 7.2 mm slot with 0.2 mm each side |
| `FINGERTIP_END_R` | 4.5 mm | PROVISIONAL | Round palm-end corner of the tip (04a tip-shape check) |
| `Y_CLAMP` (study) | 11.5 mm | from `finger_v2.py` | Clamp screw past the PIP pin; PIP cord free length 24.4 mm (`return_cords.py`) |

## What was simplified from the real part
| Real part (`cad/finger_v2`) | Study part |
|---|---|
| Tip outline drawn by rotating points in code | Same shape, drawn with a construction line, an angle and perpendicular/parallel constraints |
| Tip's palm-side and end edges rounded R2; back edges chamfered 1 mm | Only the end corner R4.5 and the middle section's palm edges R2 |
| Fingertip pad pocket for the force sensor (Ø8.2 × 0.4) | Left out |
| Tendon channel is a teardrop, with a PTFE liner counterbore (Ø2.05 × 3) at the entry and a cone at the channel's end | Plain round channel and hole |
| Knot pocket: a 45° cone, Ø4.2 at the back face, 1.5 mm deep into the link | A 90° countersink Ø4.2 at the back face (the same cone, down to the hole) |
| Clamp seat 0.5 mm below the lane floor; lane cut deeper over the heel chamfer | Countersink at the back face; one lane depth, square heel |

**Bought parts skipped:** the PTFE liner stub, the tendon (it belongs in the assembly, from the motor to this link's knot), the cord, and the PIP pin (pressed into the proximal, so it lives in `finger_proximal`).

## Check against the real part
Measured in Fusion (study) and on `cad/finger_v2/export/distal.step` with build123d (real), PIP frame, mm.

| Interface | Study | Real | Match |
|---|---|---|---|
| PIP pin hole: Ø, axis (y, z) | 3.2 at (0, 0), along X | 3.2 at (0, 0), along X | yes |
| Tendon channel: Ø, height, run | 1.37 at z −5.5 (= `R_PIP` below the pin), y 5.5 → 17.6 | same | yes |
| Anchor hole: Ø, position | 1.37 at y 17.6, up to the back | same | yes |
| Clamp pilot: Ø, position | 1.6 at y 11.5 | 1.6 at y 11.5 | yes |
| Width: middle section / tip | 14.0 / 12.7 | 14.0 / 12.7 | yes |
| Depth at the PIP (back, palm) | 14.0 (z −7.7 … 6.3) | 14.0 | yes |
| Tip extremes: furthest y, lowest z | 42.99, −12.18 | 42.99, −12.18 | yes |
| Tongue width, heel face | 6.8 (x ±3.4), y −5.35 | 6.8, y −5.35 | yes |
| Volume | 7126 mm³ | 6998 mm³ | +1.8 % (no pad pocket, liner, chamfers) |

**Fit with the study proximal:** tongue 6.8 in the 7.2 slot (0.2 mm each side); heel face 0.15 mm in front of the slot wall (5.35 vs 5.5 mm behind the pin).

## Model it yourself
1. **Parameters and the box.** Add the params in the table. On the YZ plane draw a rectangle from `BODY_START` to `FINGER_L_MID`, back at `Z_BACK`, palm at `−Z_PALM`; extrude symmetric to the middle width.
2. **The bent tip.** In a new sketch put a point at the crease and draw a construction line `FINGER_L_TIP` long at `FINGER_DIP_FIXED` below horizontal. Draw the outline: flat back for 10 mm, a 45° bevel, an end face square to the construction line through its end, and a pad face parallel to it `TIP_PAD_OFFSET` away. Close it with a vertical line at the crease. Extrude to `FINGER_W_TIP` (join).
3. **Tongue and hole.** As on the proximal: tongue profile with heel and the Ø3.2 circle, extrude the whole profile, then cut the circle through all.
4. **Tendon.** A line 5.5 mm under the pin from the tongue to `ANCHOR_Y`; Pipe cut Ø1.37. A back-face plane, a point at `ANCHOR_Y`, and a countersunk Hole down to the channel (Ø1.37, countersink Ø4.2).
5. **Cord and finish.** Lane rectangle on the back plane, cut 1.2 mm, countersunk M2 hole at its end. Fillet the palm edges R2 and the tip's end corner R4.5. Then try changing `FINGER_DIP_FIXED` to 30° and watch the tip follow.

## Self-check questions
1. **Why is the fingertip fixed at 20° instead of having a third joint?** A third joint driven by the same tendon makes the finger curl differently each time and grip less hard at the tip (study 03 §1). A fixed tip, like most commercial hands, gives the same fingertip path every time and fewer parts.
2. **Why is the PIP pin only 0.7 mm toward the back, when the MCP pin is 2.1 mm?** The PIP needs a smaller moment arm (5.5 mm) than the MCP (7.5 mm): the ratio of about 1.36 keeps the pinch force inside the friction limit (study 03 §4, `finger_statics.py` §2). In a 14 mm deep link, 0.7 mm gives exactly 5.5 mm with 4.7 mm of wall over the pin.
3. **Where does the tendon pull on this link?** At the knot on the back. Because the channel runs 5.5 mm under the PIP pin, the tension turns the link about the pin with a 5.5 mm arm.
4. **Why is the clamp screw here the PIP cord's "adjustable end"?** The PIP cord starts at the proximal's screw and ends here. Loosen this screw, pull the cord to the pre-tension you want, and tighten: that sets how hard the middle joint is pulled straight.
5. **Why round the fingertip's palm-end corner so much (4.5 mm)?** So that the thumb and index meet pad to pad in a pinch, not corner to corner (study 04a tip-shape check).
