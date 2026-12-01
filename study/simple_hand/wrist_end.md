# Study parts: wrist collar and wrist lid (the forearm's wrist end)

Fusion designs **Odinv1 / study_hand / wrist_collar** and **wrist_lid**, built by `fusion/wrist_collar.py` and `fusion/wrist_lid.py` (`build()`). The real parts are `cad/forearm_wrist_v1` (`collar.step`, `lid.step`). The fit check with the study palm frame is `fusion/wrist_check.py`.

| Collar (Iso) | Collar, wrist face (Top view) | Collar, bay side (Bottom view) | Lid (Iso) | Lid, from above (Front view) |
|---|---|---|---|---|
| ![collar iso](renders/wrist_collar_iso.png) | ![wrist face](renders/wrist_collar_wrist_face.png) | ![bay side](renders/wrist_collar_bay_side.png) | ![lid iso](renders/wrist_lid_iso.png) | ![lid dorsal](renders/wrist_lid_dorsal.png) |

| Palm frame + collar + lid (Iso) | Side (Right view) | Lid off | Lid off, the bay from behind (Bottom view) |
|---|---|---|---|
| ![on frame](renders/wrist_end_on_frame_iso.png) | ![side](renders/wrist_end_on_frame_side.png) | ![lid off](renders/wrist_end_on_frame_lid_off_iso.png) | ![bay](renders/wrist_end_on_frame_lid_off_bay.png) |

(Other views: `wrist_collar_iso_bottom`, `wrist_collar_dorsal`, `wrist_collar_thumb_side`, `wrist_lid_iso_bottom`, `wrist_lid_thumb_side`, `wrist_end_on_frame_iso_bottom`. The pictures with the frame come from an unsaved scratch design; it was closed without saving.)

## In plain terms
The forearm ends at the wrist, and the hand bolts on there. The forearm's end is two printed pieces:
- **The collar** is a 5 mm plate (the **bulkhead**) with a U-shaped channel behind it: a floor and two side walls. The hand's palm frame is pressed against the plate's front face. Four screws go from behind the plate into the frame, and two steel pins (**dowels**) line the two parts up. Five small holes let the five tendons through, and a slot lets the hand's wiring plug through. The open channel behind the plate is the **service bay**, where each tendon hooks onto its **coupler**.
- **The lid** is the top half of the bay: a curved cover with two screws, one each side, into two blocks (**tabs**) on the collar. The mode switch and its light poke through two holes in its roof.

Take the lid off and you can reach the couplers and the four wrist screws. That's how you free the fingers or take the hand off.

Both designs use the hand frame: origin on the wrist plane, +X toward the little finger, +Y toward the fingertips, +Z the back of the hand. The forearm runs toward −Y: the bulkhead is y 0 to −5, the bay y −5 to −47. In Fusion (Y up) the **Top** view looks at the wrist face, the **Bottom** view looks into the bay from behind, and the **Front** view looks down on the lid.

## Terms
- **Bulkhead:** the 5 mm plate at the wrist. **Wrist face:** its front (y 0), against the hand. **Bay face:** its back (y −5).
- **Split line:** the height z = 2 where the collar's side walls end and the lid starts (`FOREARM_SPLIT_Z`).
- **Loft:** a solid made by blending between two outlines. Here both outlines are rounded rectangles, and the blend is straight, so the forearm widens a little toward the elbow.
- **Shell:** a Fusion feature that hollows a solid out to an even wall thickness (2.5 mm here) and opens the faces you pick.
- **Heat-set insert:** a small threaded brass sleeve pressed into a plastic hole with a hot soldering iron.
- **Dowel:** a hardened steel pin. The palm frame holds the two dowels (6 mm deep); their last 4 mm slide into the collar's holes.
- **Comb:** the row of five tendon points at the back of the bay (y −47) where the drive takes over each tendon. They're drawn as points in the bay-end sketch.
- **Coupler:** a small printed fork in the bay with a steel pin through both tendon loops (the hand's and the drive's). It slides back and forth as the finger moves (job 6 models it).
- **Tray tongue:** a plate on the future forearm tray that slides into the collar along its side wall and carries two inserts for the joint screws.

## The timeline, group by group
### wrist_collar (11 features of its own, 20 with the bought parts)
| # | Group | Why it's there |
|---|---|---|
| 1 | Outside: wrist outline (with its holes) lofted to the bay-end outline | **Wrist-face sketch** (on the wrist plane y 0): the outline (62.5 × 43.3, corners R 10.8, the same as the palm frame's), 4 screw holes, 2 dowel holes, the plug opening and 5 tendon holes. A **plane at y −47** and the **bay-end sketch**: the larger outline there (70.1 × 52.0, R 13.0, from the forearm stations) and the 5 comb points. One **loft** joins the two outlines into a solid: the forearm's outside. |
| 2 | Walls and bulkhead: shell to 2.5 walls, then the 5 mm bulkhead with its holes | The **shell** hollows the loft to 2.5 walls with both ends open: a tube. The **bulkhead** is the wrist-face outline extruded 5 mm back (Join). The hole circles stay out of the extrude, so all the holes are there already. |
| 3 | Service bay: cut away everything above the split line behind the bulkhead (U channel) | A **side-view sketch** with one rectangle (y −5 back to −48, z 2 up) and the hole circles for later. Cutting the rectangle across the part removes the lid's half. What's left behind the bulkhead is a U channel: the floor and two side walls. |
| 4 | Lid-screw tabs and side holes: 2 tabs on the bay face, their insert holes, 4 tray joint holes | A **top-view sketch** with the two tab rectangles. Extruded from z 2 to 10.5 (Join), each tab grows from the bay face, above the split line, inside where the lid's wall will be. One cut along X from the side-view circles makes the two Ø4 insert holes through the tabs (on the lid screws' axis) and the four Ø3.4 tray joint screw holes through the side walls. |
| 5 | Bought parts: 4 wrist screws M3 × 10 with washers | One sketch of 4 × (shank, head, washer) circles; three extrudes make the washers on the bay face, the socket heads, and the shanks through the bulkhead into the palm frame's inserts (4.5 mm in). |
| 6 | Bought parts: 2 heat-set inserts M3 × 5 in the lid-screw tabs | One ring sketch, two extrudes: an insert in each tab, flush with the tab's outer face. |

### wrist_lid (10 features of its own, 16 with the bought screws)
| # | Group | Why it's there |
|---|---|---|
| 1 | Outside: the collar's loft, wrist outline to bay-end outline | The same two outlines and loft as the collar, so the two parts' outsides are one surface. |
| 2 | Half-shell: shell to 2.5 walls, keep only the bay's top half | The same shell. Then one **side-view sketch** with an L-shaped outline: the bulkhead's length (y > −5) and everything under the split line. Cutting it across the part leaves the lid: the bay's top half, from y −5 to −47, above z 2. |
| 3 | Holes: 2 lid screws along X, the mode switch and its light in the roof | One cut along X from the lid-screw circle in the side sketch makes both Ø3.4 screw holes (one each side wall). A **top-view sketch** with the switch (Ø4.0) and LED (Ø3.1) circles; one cut through the roof. |
| 4 | Bought parts: 2 lid screws M3 × 8 | One sketch, a head and a shank each side. The heads sit on the lid's outside; the shanks go through the lid into the collar's tab inserts. |

Every sketch is fully constrained (6 in the collar, 5 in the lid) and every dimension is a user parameter or an expression of them. The bay-end outline's size is worked out in the parameters from the forearm stations (`BAY_END_W`, `BAY_END_T`), so you can see where the 70.1 × 52.0 comes from.

## The dimensions that matter
| Name | Value (mm) | Tag | Where it comes from |
|---|---|---|---|
| `WRIST_OUTER_W` × `WRIST_OUTER_T`, `WRIST_R` (study) | 62.5 × 43.3, R 10.8 | PROVISIONAL | The wrist section; corner = `FOREARM_CORNER_FRAC` × thickness. The same outline as the palm frame's wrist face |
| `BAY_END_W` × `BAY_END_T`, `BAY_END_R` (study) | 70.15 × 51.96, R 12.99 | from `FOREARM_STATIONS` | The forearm's section at y −47, on the straight line between its −45 and −115 stations |
| `WRIST_BULKHEAD_T`, `SHELL_WALL`, `WRIST_BAY_END` | 5; 2.5; −47 | PROVISIONAL | Bulkhead thickness, wall, bay end (the drive cartridge's comb plate) |
| `FOREARM_SPLIT_Z` | 2 | PROVISIONAL | Where the collar ends and the lid begins |
| `WRIST_SCREWS`, `SCREW_CLEAR` | (±23.5, ±14.5); Ø3.4 | PROVISIONAL / DEFAULT | 4 × M3 through the bulkhead into the palm frame's inserts |
| `WRIST_DOWELS`, `DOWEL_HOLE_D` (study) | (±10, −16); Ø3.2 = `PIN_D` + `CLEAR_PIN_RUNNING` | PROVISIONAL / DEFAULT | The frame's dowels locate in these holes |
| `WRIST_HARNESS_OPENING` | 27.5 × 6 at (0, 16) | PROVISIONAL | The hand's 12-pin plug passes through. It's wider than the frame's 16 × 3.5 slot, which carries only the flat cable |
| `WRIST_TENDON_XZ`, `BULKHEAD_TENDON_HOLE_D` | thumb (−13.85, −7.5), index (−16, 8), middle (−5, 6), ring (8, −4), little (16, −10); Ø2.2 | PROVISIONAL | Tendon holes on the frame's five entry points. The sheath ends bear on the ring round each hole |
| `COMB_TENDON_XZ` | thumb (−13.85, −7.5), index (−13.85, 7.5), middle (−13.85, 1), ring (13.85, 0), little (13.85, −5.5) at y −47 | DERIVED | The comb points: each tendon runs straight from its wrist point to its comb point |
| `LID_SCREWS`, `TAB_X_IN`…`TAB_X_OUT`, `TAB_TOP` (study) | (y −13, z 6.9) each side; tabs x ±23.0…29.0, y −5…−17, z 2…10.5 | PROVISIONAL / STUDY | The lid's two screws and the tabs that take their inserts |
| `COLLAR_JOINT_SCREWS` | (y −42, z −2.7) and (y −35.8, z −8.5), each side | PROVISIONAL | 4 × M3 along X into the future tray's tongues |
| `MODE_SWITCH_XY`, `MODE_LED_XY` | (−1, −28), (6, −28) | PROVISIONAL | Switch (Ø4.0 hole) and LED (Ø3.1) in the lid's roof |

"(study)" means a local parameter of the design: either a relation between params (its expression shows it) or a value copied from the real part's script, with the reason in its comment.

## What was simplified from the real part
| Real part (`cad/forearm_wrist_v1`) | Study part |
|---|---|
| 0.4 mm × 45° chamfer round the wrist face's edge (against elephant foot) | Dropped. The outline is full size at y 0 |
| Tendon holes lean along each tendon's line from its wrist point to its comb point, with a 0.4 chamfer on the bay side | Straight along Y at the wrist points (the same on the wrist face). At the bay face they sit up to 1.08 mm off the real ones (middle; ring 0.76, little 0.53, index 0.23, thumb 0). The comb points are in the bay-end sketch to show the real line |
| Connector board arms on the bay face with M2 pilots; the header, board and plug | Dropped (no board in the study) |
| 4 harness clips on the bay face and 4 on the floor | Dropped |
| T I M R L labels on the bay face, 5 mm tick scale on the side wall | Dropped |
| Joint pads: the side walls 1 mm thicker inside over the tray tongues, with a 45° front end; countersunk joint holes | No pads; plain Ø3.4 holes |
| Lid-screw tabs follow the wall's flare, 1.15 mm in from the lid's wall (under the lid's 1 mm pad) | Straight blocks, x 23.0…29.0, 0.15 from the lid's inner wall at the bay face (the gap grows to 1.1 at y −17 as the lid flares). The inserts sit 0.35 mm further out than the real ones |
| Teardrop holes (insert holes, joint holes, switch and LED holes) | Round holes |
| Lid: 1 mm pads round its screws, two rails with M2 pilots for the switch board, the board itself | Dropped |
| Countersunk lid screws (ISO 10642) with countersunk holes | Plain Ø3.4 holes; button-style heads (Ø6 × 1.7) sitting on the lid's outside at their rear edge (the outside flares, so a flat head touches there) |

**Bought parts modelled:** collar: 4 M3 × 10 socket-head wrist screws with 4 washers 7 × 0.5, 2 M3 × 5 heat-set inserts (lid tabs); lid: 2 M3 × 8 lid screws.
**Skipped:** the 2 wrist dowels (the palm frame holds them), the 4 tray joint screws and their inserts (they belong to the future tray), the connector board, header, plug and their M2 screws, the switch, LED, lid board and its M2 screws, the harnesses, and the couplers (they are the `coupler` design: see [coupler.md](coupler.md), which also checks five of them in this bay).

## Check against the real part
Measured with plane sections in build123d on the study designs' STEP exports and on `cad/forearm_wrist_v1/export/collar.step` and `lid.step`, plus Fusion's own point tests for the study bay's inner walls. Hand frame, mm.

| Interface | Study | Real | Match |
|---|---|---|---|
| Outside, collar and lid | x ±35.07, y 0…−47, z −25.98…22.11 (collar), z 2…25.98 (lid) | same | yes |
| Wrist outline at y 0 | x ±31.25, z ±21.65 | x ±30.86, z ±21.26 (less its 0.4 chamfer) | yes (no chamfer). At y −0.5, −2.5 and −5 the outlines agree to 0.001 |
| Wrist screw holes | Ø3.4 at (±23.5, ±14.5), through | same | yes; on the palm frame's insert axes |
| Dowel holes | Ø3.2 at (±10, −16) | same | yes; on the frame's dowels |
| Plug opening | 27.5 × 6, x ±13.75, z 13…19 | same | yes; it contains the frame's 16 × 3.5 slot |
| Tendon holes on the wrist face | Ø2.2 at the 5 `WRIST_TENDON_XZ` points | same points | yes; the frame's 5 entry points |
| Tendon holes at the bay face (y −5) | the same points (straight) | on the comb line: index (−15.77, 7.95), middle (−5.94, 5.47), ring (8.62, −3.57), little (15.77, −9.52), thumb (−13.85, −7.5) | no, by design (see above) |
| Bay inner walls (z −5) | x ±30.37 at y −20, ±31.18 at y −30 | ±30.38, ±31.19 | yes (0.01: the shell offsets square to the sloping wall) |
| Bay floor top (x −10) | z −21.90 at y −30 | −21.91 | yes |
| Bay length, split line | y −5…−47; wall tops z 2 | same | yes |
| Lid-screw insert holes | Ø4.0 on the axis (y −13, z 6.9) along X | same axis | yes |
| Tabs | x 23.01…29.01 (straight), y −5…−17, z 2…10.5 | x 22.08…28.08 at y −6, 22.94…28.94 at y −16.5 (follows the wall); same y and z | y, z yes; x simplified |
| Tray joint screw holes | Ø3.4 at (y −42, z −2.7) and (y −35.8, z −8.5), each side | same axes | yes (no countersinks) |
| Lid outline | at y −5.5, −13, −28, −46.5: x ±31.70, ±32.31, ±33.53, ±35.03; z 2…22.16, 22.85, 24.23, 25.93 | same at every section | yes |
| Lid screw holes | Ø3.4 on (y −13, z 6.9) along X | same | yes (no countersinks) |
| Switch and LED holes | Ø4.0 at (−1, −28), Ø3.1 at (6, −28) | same | yes (round, not teardrop) |
| Volume (Fusion) | collar 24 073 mm³, lid 10 096 mm³ | 25 075, 10 875 | −4 %, −7 % (no arms, clips, pads or rails) |

**Fit and clash check** (`wrist_check.check()`: every body of palm_frame, wrist_collar and wrist_lid, 399 pairs, Fusion Booleans): the collar and the lid touch along the split line and the bay face without overlapping. The wrist screws' shanks sit in the frame's insert bores, and the lid screws in the tab inserts, both with 0 overlap (shank = insert bore, 3.0). The dowels sit in the Ø3.2 holes with 0.1 all round. There are no overlaps at all (0 of 399 pairs). The study frame's finger sheaths head straight at their knuckle blocks, so their ends used to be slanted and reached up to 0.7 mm into the bulkhead; the frame now trims them flat at y 0, so they bear on the bulkhead face round each tendon hole, as the real ones do.

## Model it yourself
1. **Outside.** On the XZ plane draw a 62.5 × 43.3 rounded rectangle centred on the origin (R 10.8). Make a plane 47 mm behind it and draw a 70.15 × 51.96 rectangle (R 13.0). Loft between them.
2. **Walls and bulkhead.** Shell the loft 2.5 mm inside, removing both end faces. In the first sketch add the 4 screw circles (Ø3.4), 2 dowel circles (Ø3.2), the 27.5 × 6 opening and the 5 tendon circles (Ø2.2). Extrude the outline region (not the holes) 5 mm back, Join.
3. **The bay.** On the YZ plane draw a rectangle from the bay face (y −5) back past the end, from z 2 up past the top. Cut it symmetric across the part. You now have the U channel.
4. **Tabs and holes.** On the XY plane draw two 6 × 12 rectangles at x ±23…29, y −5…−17; extrude them from z 2 to 10.5, Join. Cut Ø4 holes along X at (y −13, z 6.9) and Ø3.4 holes at the two joint points.
5. **Lid.** Start a new design with the same loft and shell. Cut away the first 5 mm and everything under z 2. Add the Ø3.4 screw holes on (y −13, z 6.9) and the switch and LED holes in the roof.

## Self-check questions
1. **Why do the screws go from the forearm into the hand, and not the other way?** Behind the palm frame's wrist face there are sheath tunnels and the thumb's seat, and no open space to reach a screw head from inside the hand. From the bay, with the lid off, all four heads face you and a hex key can swing there (the real part checks that swing). So the threads, as inserts, go in the palm frame.
2. **Why are there dowels as well as screws?** The screw holes are clearance holes (Ø3.4 for an M3), so the screws alone would let the hand shift by up to 0.2 mm. The dowels fit their holes closely (Ø3 in Ø3.2) and set the position. The screws only clamp.
3. **Why does each real tendon hole lean?** Each tendon runs in a straight line from its wrist point to its comb point at the back of the bay. If the hole lay along Y, the tendon would bend at the hole's edge and rub there. Leaning along the line, the tendon passes through without touching (middle's leans most: 1.08 mm over the 5 mm plate).
4. **Why are the lid's screws on its sides, near the front, and not on top?** The two tabs grow from the bulkhead, so they print standing on the wrist face without support. With the lid's edges resting on the collar's wall tops, one pair of screws near the front holds the whole lid: lifting its back edge would push its front edge down onto the walls.
5. **Why is the plug opening (27.5 × 6) bigger than the frame's harness slot (16 × 3.5)?** The frame's slot carries only the flat cable. The collar's opening has to let the hand's 12-pin plug (25.9 × 4.5) pass through when the hand comes off.

## Notes for the other parts
- **Couplers (built: [coupler.md](coupler.md)):** the bay is y −5 to −47 (42 long). Its floor top falls from z −19.61 at the bay face to −23.48 at the end, its inner width grows from 58.31 to 65.15 (flat side walls at z −5: x ±29.23 at y −6, ±31.18 at y −30), and the walls end at z 2. Each coupler slides along its tendon line from its wrist point (`WRIST_TENDON_XZ`, y 0) to its comb point (`COMB_TENDON_XZ`, y −47). At the open stop the stack's front (the crimp) is at y −5.5, 0.5 behind the bay face, and the pin centre is 7.5 further along the line (`cad/coupler_v2` `frame()`): thumb (−13.85, −13.00, −7.50), index (−15.41, −12.99, 7.86), middle (−7.42, −12.83, 4.64), ring (9.61, −12.92, −2.90), little (15.41, −12.96, −8.76). The roll about the line comes from `COUPLER_DIGITS` (0 = slot open toward +Z): thumb −15°, index −15°, middle −30°, ring 135°, little −15°. Full travel: 25.5 + 4.5 spare, the stack's back end reaching y −43.
- **Assembly (job 7):** both designs are in the hand frame, so insert each at the identity (no move), the same as the palm frame. Ground the collar, or fix it to the frame with a rigid joint. The lid needs no joint of its own: it sits at identity on the collar. *Done in `study_hand_assembly`, group "Wrist end": the collar has a rigid joint to the frame, the lid a rigid joint to the collar; frame, collar and lid show 0 interferences.*
