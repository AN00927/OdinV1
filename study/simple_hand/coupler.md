# Study parts: coupler (clevis body + steel pin) and coupler tab

Two Fusion designs in **Odinv1 / study_hand**, both in the coupler's own frame:
- **coupler**: the printed U-shaped body and the bought steel pin. Built by `fusion/coupler.py` (`build()`). Real parts: `cad/coupler_v2` (`coupler.step`, `pin.step`).
- **coupler_tab**: the printed pull tab. Built by `fusion/coupler_tab.py` (`build()`). Real part: `cad/coupler_v2` (`tab.step`).

They are two designs because each digit's tab sits differently (which side of the coupler, which way its ring points; index has none). The assembly inserts the coupler five times and the tab four times, turned for each digit. The check of that in the wrist bay is `fusion/coupler_check.py`.

| coupler: Front view (the slot's open side) | Right view (the far wall, from +X) | Iso | Top view (end on: the U) |
|---|---|---|---|
| ![front](renders/coupler_front.png) | ![right](renders/coupler_right.png) | ![iso](renders/coupler_iso.png) | ![top](renders/coupler_top.png) |

| coupler_tab: Front view (the plate face) | Iso | Iso from below |
|---|---|---|
| ![front](renders/coupler_tab_front.png) | ![iso](renders/coupler_tab_iso.png) | ![iso bottom](renders/coupler_tab_iso_bottom.png) |

Five couplers and four tabs in the study wrist collar, inserted the way the assembly does it (lid hidden):

| Iso from behind (from the comb end) | Straight from the comb end (Bottom view: looking into the bay) | From above (Front view) |
|---|---|---|
| ![bay iso](renders/coupler_in_bay_inserted_iso_behind.png) | ![comb end](renders/coupler_in_bay_inserted_comb_end.png) | ![above](renders/coupler_in_bay_inserted_above.png) |

## In plain terms
A finger is pulled by a thin braided line, the **tendon**. In the hand it runs through a plastic tube to the wrist. In the forearm, a motor winds a second tendon on a spool. The **coupler** is the small joint between the two. Each tendon ends in a small **loop**; both loops drop into the coupler's slot and one steel **pin** goes through both. Pull on the motor's tendon and the finger's tendon follows, because the loops hook round the same pin.

The coupler is a tiny U-shaped block (a **clevis**): two walls and a floor, with a **slot** between the walls open on top, and a hole through both walls for the pin. The pin is longer than the block. On its outer end it carries a flat **pull tab** with a ring-shaped hole in it. That tab is the **release**:
- Hook the ring with a fingernail, a pen tip or a bent paper clip and pull the tab 3 mm along the pin.
- The pin's tip slides out of the slot, so neither loop is on it any more. The hand's tendon is free and the finger springs open. The pin stays held in the block's wall, so nothing falls into the forearm.
- That is how a finger is freed by hand, with no tools, if the power dies while the hand grips (decision D-038).

**Index is the exception.** Its tab would run into the lid's screw tab, so the real index coupler has no tab: a plain 4 mm pin sits flush with both sides, and you push it 3 mm with a 1.5 mm hex key from the thumb side. The study `coupler` is the tabbed one (thumb, middle, ring and little have a tab). For index the assembly inserts the same coupler and **no tab**; its pin then stands 2 mm out of one side where the real one is flush.

The study parts keep three pieces: the printed **body**, the printed **tab** (a separate piece, glued on the pin's end) and the bought **pin**. The tendon loops, the crimp sleeve and the knot are left out.

Frame: the real part's own frame, for both designs. The pin is the **X axis** through the origin, the tendon line is the **Y axis** (+Y = toward the hand, −Y = toward the drive), and +Z is the side the slot opens toward. The pin runs from x −4 to x +2, and the tab is on the −X side with its ring toward the hand, so the tab design sits at home against the coupler with no move. In the bay each coupler is placed and turned about its tendon line (below).

## Terms
- **Tendon, loop, crimp, knot:** the tendon is the braided line. The hand's end is folded into a loop and squeezed with a small metal **crimp sleeve**; the drive's end is tied into a loop with a **knot**.
- **Clevis:** a U-shaped fitting with a cross pin. **Slot:** the 1.4 mm gap between the two walls, open on top, where both loops sit.
- **Near wall / far wall:** the wall on the tab's side (near) and the other one (far). The pin is a snug fit in the near wall (it can't creep out by itself) and a running fit in the far wall (it slides freely).
- **Pull tab, ring, boss:** the printed plate on the pin's end. The **ring** is the Ø4.5 hole you hook. The **boss** is the part that grips the pin; its face resting on the body is the pin's "home" stop.
- **Pull stroke:** how far the tab is pulled to free both loops: 3.0 mm.
- **Roll:** turning of the coupler about its own tendon line, like a bead turning on a string. The tendons give it no stiffness, so the design roll is set when it is assembled.
- **Open stop / travel:** the open stop is the coupler's position with the finger fully open (the stack's front 0.5 mm behind the wall of the bay). Travel is how far it has moved from there toward the comb as the finger closes (up to about 25.5 mm).
- **Bay, comb:** the **service bay** is the open channel in the forearm behind the wall at the wrist; the **comb** is the plate at its far end (y −47) where the drives take over the tendons.
- **Fit (snug, running):** a printed hole drilled a little bigger than the pin. Snug = the same size (the pin holds still). Running = 0.2 mm bigger (the pin slides).

## The timeline, group by group
### coupler (6 own items, 8 rows with the bought pin)
| # | Group | Why it's there |
|---|---|---|
| 1 | Clevis body: the U cross-section (bevelled bottom, 1.4 loop slot) extruded 5 mm, corners rounded | One **end-view sketch** on the XZ plane draws the whole U as one outline: flat bottom, the two 45° bevels that cut the bottom corners, the two walls and the slot between them. It is pushed out 5 mm along the tendon line (symmetric about the origin, so the pin axis is in the middle). One fillet (R0.8) rounds the four upright corners. The pin axis is the sketch's origin, 2.87 mm above the bottom: floor 0.8 + two stacked strands 0.94 + 0.13 spare + the pin's radius. |
| 2 | Pin holes: Ø2.0 snug in the near wall, Ø2.2 running in the far wall | One sketch on the YZ plane holds two circles round the origin. The Ø2.0 disc is cut from outside the near wall to the middle of the slot; the Ø2.2 disc plus the thin ring round it are cut from the middle of the slot out through the far wall. The two diameters are the point of this group: the pin must stay put on the tab's side and slide on the other. |
| 3 | Bought part: the steel pin Ø2 × 6 | The pin-hole disc extruded from x −4 (2 mm beyond the body, where the tab goes) to x +2 (flush with the far face), as its own component. |

### coupler_tab (4 own items)
| # | Group | Why it's there |
|---|---|---|
| 1 | Tab plate: a flat rectangle with the Ø4.5 ring hole, 3.6 thick, on the coupler's near side | One sketch on the XY plane: a rectangle (6.78 × 8.8, its inner face on the body's side face x −2) with the Ø4.5 ring circle inside it, tangent to its outer end and its hand-side edge. The rectangle with its ring hole is extruded 3.6 mm, centred on the pin axis. |
| 2 | Pin bore: Ø2.0, 2.0 deep into the tab's inner face, where the pin's end is glued in | One circle on the YZ plane, cut 2 mm into the plate from its inner face (x −2 to −4), so the pin bottoms in it. |

Every sketch is fully constrained (2 in each design), and every dimension is a user parameter or an expression of them.

## The dimensions that matter
| Name | Value (mm) | Tag | Where it comes from |
|---|---|---|---|
| `COUPLER_W` × `COUPLER_L` | 4.0 × 5.0 | PROVISIONAL | Body width across and length along the tendon (the stack: finger crimp 5 + body 5 + drive knot 2 = 12) |
| `COUPLER_H` (study) | 4.82 (z −2.87 … +1.95) | from `FLOOR_T`, `TENDON_D`, `LOOP_GAP`, `PIN_SMALL_D` | Pin axis 2.87 above the bottom (`PIN_Z`) + the real hole roof 1.15 + 0.8 wall |
| `SLOT_W` (study), `FLOOR_T` (study) | 1.4, 0.8 | from `coupler_v2.py` | Both loops side by side need 0.94; the slot's floor is 0.8 thick (top at z −2.07) |
| `BOT_BEVEL` (study) | 1.3 | from `coupler_v2.py` | 45° bevel on both bottom corners: keeps index and middle apart near the comb |
| `PIN_SMALL_D`, `COUPLER_PIN_L` | Ø2.0 × 6.0 | PROVISIONAL | Steel dowel: 4.0 through the body, 2.0 in the tab |
| `NEAR_HOLE_D`, `FAR_HOLE_D` (study) | Ø2.0, Ø2.2 | DEFAULT (coupon rows F, G) | Snug / running: `PIN_SMALL_D`, `PIN_SMALL_D + CLEAR_PIN_RUNNING` |
| `TAB_T` | 3.6 | PROVISIONAL | Tab thickness, centred on the pin axis (inside the body's height) |
| `TAB_RING_D`, `TAB_RIM`, `TAB_RING_X/Y` | Ø4.5, 1.0, (−5.53, 3.75) | PROVISIONAL / DERIVED | The ring for a fingernail or paper clip; its centre is 0.8 from the bore and clear of the body |
| `TAB_FRONT`, `TAB_OUT_X` (study) | y 7.0, x −8.78 | PROVISIONAL / derived | The tab's hand-side edge (1.0 from the bay wall at the open stop) and its outer edge (6.78 beyond the body's side) |
| `TAB_BORE_D` (study), `TAB_GRIP` | Ø2.0, 2.0 deep | DEFAULT / PROVISIONAL | The pin is pressed into the bore and glued; the script stops if the pin length is not the body width + `TAB_GRIP` |
| Pull stroke | 3.0 | DERIVED (real part) | Far wall 1.3 + slot 1.4 + 0.3; not modelled here (no joint) |

"(study)" means a local parameter of the design: either a relation between params (its expression shows it) or a value copied from `cad/coupler_v2/coupler_v2.py`, with the reason in its comment.

## What was simplified from the real part
| Real part (`cad/coupler_v2`) | Study parts |
|---|---|
| Both pin holes are teardrops (a 45° roof so the body prints standing up) | Round holes, so the hole reaches 1.0 above the axis (real: its roof ends 1.15 up) |
| Rounded and chamfered edges: top edges R0.4, bottom edges 0.4 × 45°, 0.2 chamfer on the slot lips | Only the four upright corners are rounded (R0.8) |
| Tab outline is the hull of the pin boss and the ring (92 mm³), edges chamfered 0.3 | A plain rectangle 6.78 × 8.8 with the ring hole (151 mm³, same bounding box), square edges |
| The tab's bore is a teardrop, blind | Round bore, same depth |
| Tab can be fitted on either side, ring toward the hand or the comb; the pin is longer on that side | One tab design (tab on −X, ring toward the hand) and one pin position; the assembly turns the tab and, for thumb and index, the whole coupler (see below) |
| Index: no tab; body drilled Ø2.0 both walls; plain Ø2 × 4 pin flush with both faces; pushed out 3.0 toward +X with a 1.5 mm hex key | Same coupler as the others (Ø2.0 / Ø2.2 holes, Ø2 × 6 pin), no tab. Its pin stands 2 mm out toward +X |
| Crimp sleeve (5 mm), drive knot (2 mm), the two tendon loops round the pin | Left out |

**Bought parts modelled:** the Ø2 × 6 steel pin (one component in `coupler`). **Printed pieces:** the body and the tab.
**Skipped:** the crimp sleeve, the knot and both loops, the glue, and the 1.5 mm hex key.

## Check against the real part
Measured with build123d on the Fusion STEP exports of these designs and on `cad/coupler_v2/export/coupler.step`, `pin.step` and `tab.step` (coupler frame, mm).

| Interface | Study | Real | Match |
|---|---|---|---|
| Body: width, length, height | 4.0 × 5.0 × 4.82 (x ±2.0, y ±2.5, z −2.87 … 1.95) | same | yes |
| Pin axis | X axis through the origin (Ø2.0 near wall x −2.0 … −0.7, Ø2.2 far wall x 0.7 … 2.0) | same axis and diameters | yes (round, not teardrop) |
| Loop slot | x ±0.7 (1.4 wide), floor top z −2.07, open on top, full 5.0 long | same; walls end z 1.75 (0.2 lip chamfer) | yes (no lip chamfer) |
| Bottom bevels | 1.3 × 45°, from (±2.0, −1.57) to (±0.7, −2.87) | same | yes |
| Upright corners | R0.8 | R0.8 | yes |
| Pin | Ø2 × 6, x −4.0 … +2.0 | same | yes |
| Tab: bounding box | x −8.78 … −2.0, y −1.8 … 7.0, z ±1.8 | same | yes |
| Ring hole | Ø4.5 at (−5.53, 3.75), through | same | yes |
| Tab bore | Ø2.0, x −4.0 … −2.0 on the pin axis | same | yes |
| Volumes | body 48.75, tab 151.25, pin 18.85 mm³ | 47.22, 92.37, 18.85 | +3 % (edge treatments), +64 % (rectangular tab), 0 |

## Five couplers and four tabs in the wrist bay
The assembly inserts the `coupler` design five times and the `coupler_tab` design four times (not for index), each at its pin centre and roll at the open stop (job 5's numbers, in `wrist_end.md`). The placement comes from the real frames of `cad/coupler_v2` (`frame()`, `COUPLER_DIGITS`), rebuilt in `fusion/coupler_check.py`:

| Call | What it gives |
|---|---|
| `coupler_check.matrix(digit, travel=0.0)` | The Fusion `Matrix3D` (cm) for the `coupler` design. |
| `coupler_check.tab_matrix(digit, travel=0.0)` | The `Matrix3D` for the `coupler_tab` design, or `None` for index. |
| `coupler_check.frame(digit, travel)`, `coupler_frame(...)`, `tab_frame(...)` | The same as (origin, x, y, z) in mm: `frame` is the real `coupler_v2` frame (pin centre and roll), `coupler_frame` is the one `matrix` uses. |

Why the placements are not all the plain real frame: the real pin and tab sit on a different side of the body for each digit.
- **Coupler for thumb and index** (tab, or for index the pin's exit, on +X): `matrix` turns the coupler half a turn about its own slot axis (its x and y axes reversed). The body is symmetric, so it looks the same, but the pin now sticks out on +X and the snug hole is in the tab's wall.
- **Tab for each digit:** the tab design (tab on −X, ring toward the hand) is turned half a turn about the tendon line for tab-on-+X (thumb), about the pin axis for ring-toward-the-comb (middle, ring, little). `tab_matrix` does this: the thumb's tab has x, y, z axes (−x, +y, −z) of the coupler's real frame; middle, ring and little have (+x, −y, −z).

Hand frame, mm. The pin centres and rolls are the real ones: thumb (−13.850, −13.000, −7.500) roll −15°; index (−15.406, −12.992, 7.862) −15°; middle (−7.416, −12.831, 4.635) −30°; ring (9.608, −12.916, −2.901) +135°; little (15.407, −12.958, −8.759) −15°. They agree with `cad/coupler_v2` to 0.0001 mm.

Axes of the **coupler** placement (columns x, y, z) and of the **tab** placement (same origin):

| Digit | Coupler x axis | Coupler y axis | Coupler z axis | Tab x axis | Tab y axis | Tab z axis |
|---|---|---|---|---|---|---|
| thumb | (−0.9659, 0, −0.2588) | (0, −1, 0) | (−0.2588, 0, 0.9659) | (−0.9659, 0, −0.2588) | (0, 1, 0) | (0.2588, 0, −0.9659) |
| index | (−0.9650, −0.0414, −0.2588) | (0.0457, −0.9989, −0.0106) | (−0.2581, −0.0221, 0.9659) | none | none | none |
| middle | (0.8414, −0.2113, 0.4973) | (0.1840, 0.9774, 0.1040) | (−0.5080, 0.0040, 0.8613) | (0.8414, −0.2113, 0.4973) | (−0.1840, −0.9774, −0.1040) | (0.5080, −0.0040, −0.8613) |
| ring | (−0.6943, −0.1464, −0.7046) | (−0.1231, 0.9888, −0.0842) | (0.7090, 0.0283, −0.7046) | (−0.6943, −0.1464, −0.7046) | (0.1231, −0.9888, 0.0842) | (−0.7090, −0.0283, 0.7046) |
| little | (0.9660, −0.0195, 0.2576) | (0.0455, 0.9944, −0.0952) | (−0.2543, 0.1037, 0.9615) | (0.9660, −0.0195, 0.2576) | (−0.0455, −0.9944, 0.0952) | (0.2543, −0.1037, −0.9615) |

**Clearance, placed as the assembly will** (measured in an unsaved scratch design with the study collar, its screws, washers and inserts, and the lid; overlaps by Boolean intersection, gaps by Fusion's minimum-distance measure):
- **No overlaps at all** (28 bodies: the 5 couplers with their pins, the 4 tabs, the collar, the lid and their hardware).
- **Inside each coupler:** the tab touches its body and its pin with 0.0000 gap and 0.0000 mm³ overlap (the pin sits in its bore and holes), so every tab is on the right side of its pin.
- **Smallest gaps:**
  - thumb's tab to the bay wall 1.00 (the tightest; it is the real 1.0 at the open stop);
  - other tabs to the collar 4.21 (middle), 4.80 (ring), 5.81 (little); index's pin 5.44;
  - every body to the collar ≥ 5.09 (floor and side walls); every coupler to the lid ≥ 9.8;
  - couplers apart ≥ 2.07 (index to middle), 2.56 (ring to little), 3.82 (thumb to middle).
- Index's pin is 2 mm longer than the real one (Ø2 × 6 against Ø2 × 4); it is the one in the table above (5.44 to the collar).

The real layout (`cad/coupler_v2`, `bay_check.py`) chose each digit's tab side and ring end for these clearances, and checks the full travel (this check is the open stop only) and the loops, crimps and knots, which are not modelled here.

## Model it yourself
1. **Parameters and the U.** Add `COUPLER_W` 4, `COUPLER_L` 5, `PIN_SMALL_D` 2, `SLOT_W` 1.4, `FLOOR_T` 0.8, `BOT_BEVEL` 1.3 and the body height 4.82 (so the top is 1.95 above the pin axis). On the XZ plane draw the U: bottom at −2.87, the 1.3 bevels, 4.0 wide, the 1.4 slot from z −2.07 up. Extrude it 5 mm symmetric, and round the four upright corners R0.8.
2. **The pin holes.** On the YZ plane draw a Ø2.0 and a Ø2.2 circle on the origin. Cut the Ø2.0 disc from x −3 to 0 and the Ø2.2 disc (and its ring) from 0 to +3.
3. **The pin.** Extrude the Ø2.0 circle from x −4 to +2 as a new component.
4. **The tab, in its own design.** On the XY plane draw a rectangle from x −8.78 to −2 and from y −1.8 to 7, and a Ø4.5 circle centred at (−5.53, 3.75). Extrude the rectangle (with its ring hole) 3.6, symmetric. On the YZ plane draw a Ø2.0 circle on the origin and cut it 2 mm into the tab's inner face.
5. **Try the release.** Insert the tab design into the coupler design, then move the pin and the tab together 3 mm toward −X and see the pin's tip leave the slot.

## Self-check questions
1. **Where does 2.87 mm (the pin's height above the bottom) come from?** Floor 0.8, two tendon strands stacked under the pin 2 × 0.47 = 0.94, a 0.13 mm spare, and half the pin's diameter (1.0). Two strands is the worst case when both loops lie on the floor.
2. **Why is one hole Ø2.0 and the other Ø2.2?** The tab holds the pin on the near side, and the near hole grips the pin snugly so it can't creep out when the tendons go slack. The far hole is a running fit (0.2 more) so the pin slides out when you pull the tab.
3. **Why does the pull stroke have to be 3.0 mm?** To free the loops the pin's tip must pass the whole slot: far wall 1.3 + slot 1.4, and then 0.3 more so it is clear of the nearest strand. After that 1.0 mm of the near wall still holds the pin, so it stays in the block.
4. **Why does index have no tab?** Its pin lines up, at the open stop, with the lid's screw tab, so a tab on its thumb side would run through that block. Its flush pin is pushed out with a 1.5 mm key instead. The key only gets in once index is at least 5 mm closed (it is blocked at the fully open stop).
5. **Why are the couplers turned to different rolls (−15°, −30°, +135°)?** Each tab has to point where nothing is in the way: round the bay face's harness and screw heads, past the neighbours' tabs, and clear of the lid screws. The roll is set at assembly; nothing in the tendons holds it, which is why the layout keeps 20–25° of room on either side.
6. **The tab design has its tab on −X with the ring toward the hand. What turn gives middle its tab (ring toward the comb)?** A half turn about the pin axis (the X axis): y and z reverse, x stays. That is `tab_matrix('middle')`: its axes are (+x, −y, −z) of the coupler's frame. Thumb's tab (on +X, ring toward the hand) is a half turn about the tendon line (the Y axis): x and z reverse.

## Notes for the assembly (job 7)
Exact calls, after the host design is saved (a linked insert needs a saved host) and with `_common` and `coupler_check` imported and reloaded (`import coupler_check as K`):

```python
for d in K.DIGITS:                                   # thumb, index, middle, ring, little
    asm.occurrences.addByInsert(coupler_file, K.matrix(d), True)          # 5 couplers (body + pin)
    m = K.tab_matrix(d)
    if m is not None:                                                      # 4 tabs: not for index
        asm.occurrences.addByInsert(coupler_tab_file, m, True)
```

`coupler_file` and `coupler_tab_file` are the `coupler` and `coupler_tab` data files in study_hand.
- Both matrices take an optional `travel` (mm along the tendon line from the open stop): use the same `travel` for a digit's coupler and tab so they move together.
- Neither design has joints. Ground the couplers and tabs, or fix each tab to its coupler (the two touch face to face, 0.0 gap) and each coupler to the collar or leave it free along its tendon line.
- **Done in the assembly** (`study_hand_assembly`, group "Couplers"): the same two calls, then a slider joint from each coupler to the collar (0 to 25.5 mm along its tendon line) and a rigid joint from each tab to its coupler. At travel 0, 12.75 and 25.5 mm the five couplers and four tabs clear the collar, the lid and each other (0 interferences). The slider sits on a straight edge of the coupler body that runs along the tendon line (see `study_hand_assembly.md`).
- `coupler_check.scene()` and `report()` rebuild exactly this arrangement from the saved designs in an unsaved scratch design (clearances above).
