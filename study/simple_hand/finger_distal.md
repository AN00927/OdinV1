# Study part: finger distal link

Fusion design **Odinv1 / study_hand / finger_distal**, built by `fusion/finger_distal.py`. The real part is `cad/finger_v2` (`distal.step`).

| Back of the finger (Front view) | Side (Right view) | Iso | Palm side (Back view) |
|---|---|---|---|
| ![front](renders/finger_distal_front.png) | ![right](renders/finger_distal_right.png) | ![iso](renders/finger_distal_iso.png) | ![back](renders/finger_distal_back.png) |

## In plain terms
The distal link is the second bone of the finger plus the fingertip, made as one piece. The real fingertip joint (DIP) doesn't move in our hand: the tip is printed already bent 20° toward the palm, the way most commercial hands do it. At the back end, a **tongue** sits in the proximal link's fork and turns on the PIP pin. The **tendon** comes in under the tongue, runs along the palm side, turns up through a hole and is knotted on the back. So pulling the tendon pulls on this link and bends both joints. A small screw on the back clamps the end of the return cord for the middle joint (the cord and its groove are left out of this study part).

This design sits at its **own origin**: the PIP pin is the X axis. In the assembly it goes at the proximal link's PIP pin (25.4 mm along the finger, 0.8 mm palm-side of the MCP pin).

## Terms
- **PIP / DIP:** the middle joint, and the fingertip joint (fixed here at `FINGER_DIP_FIXED` = 20°).
- **Crease:** where the fingertip bends, `FINGER_L_MID` past the PIP pin.
- **Tongue / heel stop / moment arm / return cord / pilot hole:** see the proximal sheet (`finger_proximal.md`).
- **Pad:** the palm side of the fingertip, the part that touches what you grip.

## The timeline, group by group
| # | Group | Why it's there |
|---|---|---|
| 1 | Body, bent tip and PIP tongue: one side profile | **One sketch, three extrudes.** The side view holds three outlines that share edges: the middle section (a plain box from just in front of the proximal's lugs to the crease, as wide as it is deep, 14 mm), the fingertip, and the narrow PIP tongue behind the box. The tip is drawn around a construction line (its centre line) turned 20° palm-ward; it is `FINGER_L_TIP` long and `FINGER_D_TIP` deep, its back stays flat for 10 mm, then bevels down at 45° to the end. Change `FINGER_DIP_FIXED` and the tip re-bends. The tongue outline ends in the heel stop face, and the PIP hole (0.2 mm bigger than the pin, so the link turns on it) is a circle in the same sketch. Extrude the box (14 mm wide), the tip (12.7 mm, join) and the tongue (6.8 mm, join). |
| 2 | Tendon path: palm-side channel at the PIP moment arm | One line 5.5 mm under the PIP pin (`R_PIP`, the PIP moment arm), from the tongue to 4 mm before the crease, cut as a round channel. |
| 3 | Anchor and clamp screw holes: one top view | One sketch from above with two circles. The first (Ø1.37) is cut from the back down to the channel's centre: the tendon turns up through it and is knotted on the back. The second (Ø1.6, 11.5 mm past the PIP pin) is the clamp screw's pilot hole, 7 mm deep. Both are plain round holes. |
| – | Fingertip end rounded (pad meets pad first) | One fillet, R4.5, on the fingertip's palm-end corner, so thumb and index meet pad to pad, not corner first. |
| – | Palm-side long edges rounded | One fillet, R2 (`EDGE_R`), on four edges at once: the two long palm-side edges of the middle section, and the two long edges of the fingertip's pad. The fingertip's pad edges carry on round the R4.5 end as one smooth chain, so Fusion rounds them together. **Why it matters:** in a pinch the thumb tip lies against the index tip's pad. With these edges left square, the index tip's pad edge poked 0.6 mm³ into the thumb tip (the real parts leave 0.138 mm of air); with them rounded the study leaves the same 0.138 mm. |
| 4 | Bought part: M2 cord clamp screw | The M2 × 6 screw as its own component, head resting on the back. This screw is the PIP cord's adjustable end. |

**11 timeline items of its own** (3 sketches, 8 features), plus 3 for the bought screw (14 in all). Every sketch is fully constrained, and every dimension is a user parameter or an expression of them.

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
| `EDGE_R` (study) | 2 mm | from `finger_v2.py` | Round on the palm-side long edges of the middle section and the tip's pad |
| `Y_CLAMP` (study) | 11.5 mm | from `finger_v2.py` | Clamp screw past the PIP pin; PIP cord free length 24.4 mm (`return_cords.py`) |

## What was simplified from the real part
| Real part (`cad/finger_v2`) | Study part |
|---|---|
| Tip outline drawn by rotating points in code | Same shape, drawn with a construction line, an angle and perpendicular/parallel constraints |
| Tip's palm-side and end edges rounded R2, middle section's palm edges rounded R2; back edges chamfered 1 mm | The palm-side long edges of the middle section and of the tip's pad rounded R2 (one fillet on four edges), plus the end corner R4.5; the tip's end-face edges and all the back-edge chamfers are left out |
| Fingertip pad pocket for the force sensor (Ø8.2 × 0.4) | Left out |
| Tendon channel is a teardrop, with a PTFE liner counterbore (Ø2.05 × 3) at the entry and a cone at the channel's end | Plain round channel and hole |
| Knot pocket: a 45° cone, Ø4.2 at the back face, 1.5 mm deep into the link | Left out: the anchor hole is a plain Ø1.37 hole from the back to the channel |
| Return-cord lane on the back (2.8 mm wide, 1.2 mm deep, deeper over the heel chamfer) | Left out: no cord, so no lane |
| Clamp: M2 countersunk screw in a cone seat 0.5 mm below the lane floor | Plain Ø1.6 pilot hole, 7 mm deep; the screw is a button head resting on the back face |
| Heel chamfer on the tongue | Square heel; the heel stop is part of the tongue outline, not a separate feature |
| Middle section, tip, tongue and the PIP hole as separate steps | One side-profile sketch, three extrudes |

**Bought parts skipped:** the PTFE liner stub, the tendon (it belongs in the assembly, from the motor to this link's knot), the cord, and the PIP pin (pressed into the proximal, so it lives in `finger_proximal`).

## Check against the real part
Measured in Fusion (study) and on `cad/finger_v2/export/distal.step` with build123d (real), PIP frame, mm.

| Interface | Study | Real | Match |
|---|---|---|---|
| PIP pin hole: Ø, axis (y, z) | 3.2 at (0, 0), along X | 3.2 at (0, 0), along X | yes |
| Tendon channel: Ø, height, run | 1.37 at z −5.5 (= `R_PIP` below the pin), from y 5.5 | same | yes |
| Anchor hole: Ø, position | 1.37 at y 17.6, up to the back | same | yes |
| Clamp pilot: Ø, position | 1.6 at y 11.5 | 1.6 at y 11.5 | yes |
| Width: middle section / tip | 14.0 / 12.7 | 14.0 / 12.7 | yes |
| Palm face height at the sides of the middle section | z −5.7 at the rounded edges (the R2 fillet), −7.7 in the middle | z −5.7 at the rounded edges | yes |
| Depth at the PIP (back, palm) | 14.0 (z −7.7 … 6.3) | 14.0 | yes |
| Tip extremes: furthest y, lowest z | 42.99, −12.18 | 42.99, −12.18 | yes |
| Tongue width, heel face | 6.8 (x ±3.4), y −5.35 | 6.8, y −5.35 | yes |
| Volume | 7146 mm³ | 6998 mm³ | +2.1 % (no pad pocket, liner, chamfers) |

**Fit with the study proximal:** tongue 6.8 in the 7.2 slot (0.2 mm each side); heel face 0.15 mm in front of the slot wall (5.35 vs 5.5 mm behind the pin).

## Model it yourself
1. **Parameters and one side profile.** Add the params in the table. On the YZ plane draw three outlines that share edges: a rectangle from `BODY_START` to `FINGER_L_MID` (back at `Z_BACK`, palm at `−Z_PALM`); the tip (a point at the crease and a construction line `FINGER_L_TIP` long at `FINGER_DIP_FIXED` below horizontal; flat back for 10 mm, a 45° bevel, an end face square to the construction line, a pad face parallel to it `TIP_PAD_OFFSET` away, closed by the vertical crease line); and the tongue (round palm-side end `R_TONGUE` round the origin, heel stop face at the back). Add the Ø3.2 circle at the origin.
2. **Three extrudes.** Box symmetric to the middle width; tip symmetric to `FINGER_W_TIP` (join); tongue profile symmetric to `TONGUE_W` (join).
3. **Tendon.** A line 5.5 mm under the pin from the tongue to `ANCHOR_Y`; Pipe cut Ø1.37.
4. **Top view.** On the XY plane, two circles on the centre line: Ø1.37 at `ANCHOR_Y`, Ø1.6 at `Y_CLAMP`. Cut the first from the back down to the channel (up 1 mm, down 5.5 mm from the sketch plane) and the second 7 mm deep from the back.
5. **Fillets.** First the tip's palm-end corner, R4.5. Then one R2 fillet on the palm-side long edges: select the two long palm-side edges of the middle section and one long pad edge on each side of the tip (the round at the tip's end follows as a tangent chain). Then try changing `FINGER_DIP_FIXED` to 30° and watch the tip follow.

## Self-check questions
1. **Why is the fingertip fixed at 20° instead of having a third joint?** A third joint driven by the same tendon makes the finger curl differently each time and grip less hard at the tip (study 03 §1). A fixed tip, like most commercial hands, gives the same fingertip path every time and fewer parts.
2. **Why is the PIP pin only 0.7 mm toward the back, when the MCP pin is 2.1 mm?** The PIP needs a smaller moment arm (5.5 mm) than the MCP (7.5 mm): the ratio of about 1.36 keeps the pinch force inside the friction limit (study 03 §4, `finger_statics.py` §2). In a 14 mm deep link, 0.7 mm gives exactly 5.5 mm with 4.7 mm of wall over the pin.
3. **Where does the tendon pull on this link?** At the knot on the back. Because the channel runs 5.5 mm under the PIP pin, the tension turns the link about the pin with a 5.5 mm arm.
4. **Why is the clamp screw here the PIP cord's "adjustable end"?** The PIP cord starts at the proximal's screw and ends here. Loosen this screw, pull the cord to the pre-tension you want, and tighten: that sets how hard the middle joint is pulled straight.
5. **Why round the fingertip's palm-end corner so much (4.5 mm)?** So that the thumb and index meet pad to pad in a pinch, not corner to corner (study 04a tip-shape check).
