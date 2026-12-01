# Study part: palm frame

Fusion design **Odinv1 / study_hand / palm_frame**, built by `fusion/palm_frame.py` (`build()`). The real part is `cad/palm_frame_v1` (`frame.step`).

| Back of the hand (Front view) | Palm side (Back view) | Iso | Thumb side (Left view) | Wrist face (Bottom view) |
|---|---|---|---|---|
| ![dorsal](renders/palm_frame_dorsal.png) | ![palm side](renders/palm_frame_palm_side.png) | ![iso](renders/palm_frame_iso.png) | ![thumb side](renders/palm_frame_thumb_side.png) | ![wrist face](renders/palm_frame_wrist_face.png) |

## In plain terms
The palm frame is the palm's one big printed piece. It joins everything else together:
- **Wrist face:** its flat back end, the same size and shape as the forearm. Four screws from the forearm go into four **heat-set inserts** here, and two steel **dowels** line the two parts up. A slot lets the wire harness through.
- **Shelves:** four ledges at the front, one under each finger's **knuckle block**. Each block sits on its ledge and against the step behind it. Two screws come up through the ledge from the palm side into the block. The index block takes one M3 screw and one M2 screw.
- **Sheath tunnels:** five tubes run through the frame from the wrist face, one to each block's socket and one to the thumb. Each holds a plastic **sheath** that the tendon slides in.
- **Thumb seat:** a round cradle on the thumb side. The thumb's base (the **thenar module**) lies in it and is held by two screws into two inserts.

The design uses the hand frame: origin on the wrist face, +X toward the little finger, +Y toward the fingertips, +Z the back of the hand. The thumb side is −X. In Fusion (Y up), the Front view looks at the back of the hand with the fingers pointing up.

## Terms
- **Heat-set insert:** a small threaded brass sleeve pressed into a plastic hole with a hot soldering iron. It gives a strong metal thread.
- **Dowel:** a hardened steel pin. It is pressed 6 mm into the frame; the other 4 mm locate in the forearm collar.
- **Shelf:** the 3.5 mm ledge under the rear of a knuckle block. The block's **shelf notch** sits on it.
- **Sheath / tunnel:** the 4 × 2 mm PTFE tube the tendon slides in, and the 4.4 mm hole in the frame it lies in. The sheath takes the tendon's pull as a push, like a bicycle brake cable.
- **Socket:** the 10 mm deep hole in the knuckle block's rear face where the sheath ends.
- **Thenar module:** the thumb's base. It holds the thumb's swing axle and lies in the frame's seat.
- **Swing axis:** the line the thumb swings around (from `thumb_frame()` in params).
- **3D line:** a sketch line whose ends are not on the sketch's plane. Fusion can't put dimensions on such points, so the script places them from params and locks them.

## The timeline, group by group
| # | Group | Why it's there |
|---|---|---|
| 1 | Body: wrist outline, palm block with its stepped front, rounded edges, taper | Two sketches and three features make the whole body. **Wrist-face sketch** (on the wrist plane y = 0): the outline (62.5 × 43.3, corners R 10.8, the same as the forearm's), the hole circles and the five tendon entry points. **Top-view sketch:** the palm's outline from y 35 to the front, with a step at each block's rear face, and the four shelves with their screw holes. The palm block is that outline extruded 26 thick. One fillet rounds its four long edges (R 5). A loft joins the wrist outline to the palm block's back face: the taper from forearm size to palm size. |
| 2 | Wrist face: insert holes, dowel holes, harness slot + 4 inserts, 2 dowels | One cut from the wrist sketch makes the 4 insert holes, the 2 dowel holes and the harness slot. The inserts are extruded from the rings between the Ø4 holes and the M3 thread circles; the dowels from the dowel circles (6 mm in, 4 mm out). Each set is its own component. |
| 3 | Knuckle shelves: 4 ledges with their screw holes + the block screws | The shelves are extruded from the top-view sketch, 3.5 up from the palm face. The screw-hole circles aren't extruded, so the holes stay open. The block screws (7 × M3 × 8, 1 × M2 × 8) are their own components, heads on the palm face. |
| 4 | Sheath tunnels: 4 fingers + the thumb, and the 5 PTFE sheaths | A sketch of 3D lines: each finger's line runs from its wrist entry point straight to 10 mm behind its block, then 10 mm along +Y into the socket. The thumb's has a 3 mm straight start, one R 25 arc, then a straight run to idler 1 on the swing axis. Each tunnel is a Pipe cut (Ø 4.4) along its line. The sheaths are hollow pipes (4 × 2) along the same lines, as one component. A finger sheath stops where the knuckle block's own sheath end begins; the thumb sheath stops 12 mm short of idler 1. The finger sheaths head straight at their blocks, so their ends are slanted: one cut (a sketch of the wrist outline in the sheath component) trims their wrist ends flat at y 0, and four more cuts from the same sketch (one per finger) trim their other ends flat at the plane where the knuckle block's own sheath end begins, so the two pieces of each sheath meet end to end with no overlap. All five cuts are inside the sheath component, so the frame's own count stays at 17. |
| 5 | Thumb seat: cradle on the swing axis, ear b pocket, 2 insert holes + 2 inserts | One Pipe cut along the swing axis makes the cradle (Ø 23.4 = module boss + 0.2 all round, from the module's rear face on past the carrier hub to t 20, `SEAT_END_T`, so the carrier's fork, the pulley and the thumb's first link can swing). One Pipe cut along ear b's screw makes a round, flat-floored pocket (Ø 12.5) under the module's ear b: its floor is the real frame's floor there, so the ear sits 0.4 above it. Two Pipe cuts along the screw directions make the two Ø4 insert holes. The two inserts are hollow pipes. |

**17 features of its own** (3 sketches and 14 features) and 44 with the bought parts and the sheath trims. Every sketch is fully constrained. Two sketches are fully dimensioned from user parameters. The 3D-line sketch has locked end points placed from params (see "3D line" above). The 3D lines needed a sketch of their own, because Fusion stops reporting a sketch as fully constrained once it also holds 3D curves. The count is above the 8–12 aim because each of the five tunnels, the two mount holes and the ear pocket needs its own Pipe: every one is an interface with another part.

## The dimensions that matter
| Name | Value (mm) | Tag | Where it comes from |
|---|---|---|---|
| `WRIST_OUTER_W` × `WRIST_OUTER_T`, `WRIST_R` (study) | 62.5 × 43.3, R 10.8 | PROVISIONAL | The forearm's wrist section; corner = `FOREARM_CORNER_FRAC` × thickness |
| `WRIST_SCREWS` | (±23.5, ±14.5) | PROVISIONAL | 4 × M3 from the forearm into Ø4.0 inserts |
| `WRIST_DOWELS`, `WRIST_DOWEL_L` | (±10, −16), 10 | PROVISIONAL / DEFAULT | Ø3 dowels, 6 in the frame, 4 into the collar |
| `WRIST_HARNESS_SLOT` | (0, 16), 16 × 3.5 | PROVISIONAL | Flat 12-wire harness, on the back-of-hand side |
| `WRIST_TENDON_XZ` | thumb (−13.85, −7.5), index (−16, 8), middle (−5, 6), ring (8, −4), little (16, −10) | PROVISIONAL | Where each tendon crosses the wrist plane |
| `FRAME_W` (study) | 77.7 | from `FINGER_PITCH`, `BLOCK_W` | Palm width = the outer faces of the outer blocks |
| `MCP_Y` + `MCP_Y_OFFSETS`, `FINGER_PITCH` | 91.8 + (−2, 0, −2, −8); 19.5 | PROVISIONAL | Knuckle positions. Block rear faces (frame steps) at y 61.8, 63.8, 61.8, 55.8 |
| `SHELF_T`, `NOTCH_FRONT` (study) | 3.5; shelves to 14.8 behind the pin | from palm_layout_v0 / knuckle_block | Shelf top at z −9.5 = the block's notch face |
| Block screw holes | Ø3.4 at pin + (±6, −23); index M2 Ø2.4 at pin + (−4.5, −18) | DEFAULT / PROVISIONAL | `SCREW_CLEAR`, `INDEX_BLOCK_SCREW2` |
| `SOCKET_Z` (study), `SHEATH_TUNNEL_D` | z −5.4; Ø4.4 | DERIVED / PROVISIONAL | Socket axis = `R_MCP` below the pin; sheath 4.0 + 0.4 |
| `THUMB_BOSS_R` + 0.2, `THUMB_BOSS_BACK_T`, `SEAT_END_T` (study) | R 11.7; t −25.2 to +20 | PROVISIONAL / STUDY | Thumb seat cylinder on the swing axis; its far end is the real frame's hub clearance end (`HUB_CUT_END_T`) |
| `THENAR_MOUNT_SCREWS`, `THENAR_MOUNT_PSI`, `INSERT_HOLE` | a (14, −29, 2), b (−15.5, −9, 0); 115°; Ø4 × 5.5 | PROVISIONAL / DEFAULT | The two thumb-mount insert holes, along the screw direction; ear b's pocket floor at b = 0 |
| `EAR_POCKET_D` (study) | Ø 12.5, 15 deep | STUDY | Round pocket under ear b: clears the study ear's tab where it leaves the seat (5.8 from the screw) + 0.4 |

"(study)" means a local parameter of this design: either a relation between params (its expression shows it) or a value copied from the real part's script, with the reason in its comment.

## What was simplified from the real part
| Real part (`cad/palm_frame_v1`) | Study part |
|---|---|
| Body: ruled loft from the wrist (y 0) to the palm section at y 35, then straight; palm section with R 5 corners | Palm block extruded from a top view, 4 long edges filleted R 5, then a loft from the wrist outline to its back face. Same shape |
| 0.4 mm × 45° chamfer round the wrist face's edge (against elephant foot) | Dropped (a printing detail) |
| Sheath tunnels: smooth 3D curves (arc, straight, arc, R ≥ 25) that leave the wrist face along the forearm's tendon line | Straight from the wrist entry to 10 mm behind the block, then 10 mm straight into the socket. The kink there is 20° (index), 13° (middle), 2.5° (ring), 17° (little). A real sheath can't take a kink; this only shows where the tunnel goes |
| Each finger sheath leaves the wrist face heading along its forearm comb line, and runs on in one piece into its block's socket | Heads straight at its block and ends 10 mm short of the block's rear face, where the block's own 10 mm sheath end begins. Its slanted ends (up to 0.7 mm past the wrist face and up to 0.6 mm past the block's stub plane) are trimmed off flat by cuts in the sheath component (`SHEATH_TRIM`: one at y 0, one per finger at the stub plane), so it ends square against the collar and square against the stub (0.0000 mm gap and overlap between each frame piece and block stub) |
| Thumb tunnel ends at a stop face (the sheath pushes on it); a Ø1.4 hole takes the free tendon on to idler 1 | The Ø4.4 tunnel runs on into the seat; the sheath still stops at the real stop point (within 0.02 mm) |
| Wire gallery (Ø4 channel from the harness slot to each block's wire port and the thumb), Hall-sensor channel, service-loop room round the hub | Dropped. The harness slot is a plain 6.5 mm deep slot |
| Block screw holes with head counterbores (Ø6 × 1.8; M2 Ø4.2 × 2.2) | Plain clearance holes; screw heads sit on the palm face, so the screws are 2 mm longer (M3 × 8, M2 × 8) |
| Shelves trimmed to the palm's rounded section; index shelf corner trimmed by a flat face; thenar corner notch | Square shelves; no trim; no notch |
| Insert holes 6 deep, dowel holes 6.5, harness slot 8 | One cut, all 6.5 deep |
| Thumb seat: the module's boss + 0.2 with a flat trim beside the index tunnel, swept 30 mm out along the module's way out; ear pockets swept the same way; a pad under ear a's insert; hub clearance (R 8.6) out to t 20; the thumb's full clearance sweep (carrier and knuckle at every swing angle) | One cylinder R 11.7 from the module's rear face to t 20 (it doubles as the hub clearance), and one round pocket under ear b (floor at the real floor). No trim, no pocket under ear a (the frame's surface there is already below the ear), no pad, no sweep. The index tunnel opens into the seat (the real one keeps a 1.05 mm wall) |
| Insert holes are teardrops with a Ø3.4 screw tail | Plain Ø4 holes, no tail |

**Bought parts modelled:** 4 + 2 heat-set inserts M3 × 5 (wrist face, thumb mount), 2 dowels Ø3 × 10 (wrist), 7 M3 × 8 and 1 M2 × 8 socket-head block screws, 5 PTFE sheaths 4 × 2.
**Skipped:** the 4 wrist screws (they pass through the forearm collar into these inserts, so they belong to the collar), the 2 thumb-mount screws and washers (they pass through the module's ears, so they belong to the thumb), the tendons and the wire harness (the assembly is the place for them).

## Check against the real part
Measured on the study design's STEP export and on `cad/palm_frame_v1/export/frame.step`, both with build123d. Hand frame, mm.

| Interface | Study | Real | Match |
|---|---|---|---|
| Wrist outline at y 0 | x ±31.25, z ±21.65 (62.5 × 43.3) | x ±30.85, z ±21.25 (the same outline less its 0.4 chamfer; full size from y 0.4) | yes (no chamfer) |
| Wrist screw inserts | Ø4.0 at (±23.5, ±14.5), 6.5 deep | Ø4.0, same places, 6.0 deep | position yes, 0.5 deeper |
| Dowel holes | Ø3.0 at (±10, −16) | same | yes |
| Harness slot | 16 × 3.5 at (0, 16) | same | yes (6.5 deep, real 8) |
| Tendon entries on the wrist face | Ø4.4 at the five `WRIST_TENDON_XZ` points | same points | yes; the finger tunnels' headings differ (see above) |
| Tunnel exits at the block rear faces | Ø4.4 at (−29.25, 61.8), (−9.75, 63.8), (9.75, 61.8), (29.25, 55.8), z −5.4, along +Y | same | yes |
| Front steps (block rear faces) | y 61.8 / 63.8 / 61.8 / 55.8 | same | yes |
| Shelf tops (z −9.5) | index x −38.85…−19.65, y 61.8…75.0; middle −19.35…−0.15, 63.8…77.0; ring 0.15…19.35, 61.8…75.0; little 19.65…38.85, 55.8…69.0 | same, outer corners rounded to ±38.62 | yes |
| Shelf screw holes | 7 × Ø3.4 at pin + (±6, −23) (index +6 only); Ø2.4 at (−33.75, 71.8) | same | yes (no counterbores) |
| Thumb-mount insert holes | bottoms at (−32.63, 23.45, −7.36) and (−30.12, 56.05, 6.98), axis (−0.912, −0.158, 0.379) | same | yes |
| Thumb sheath stop | (−28.19, 29.71, −1.98), heading (−0.623, 0.745, 0.240), bend 41.9° | (−28.18, 29.72, −2.00), (−0.624, 0.743, 0.242), 42.0° | yes (≤ 0.02 mm) |
| Volume | 125 723 mm³ (126 105 before job 4's ear b pocket and longer seat) | 123 668 mm³ | +2 % (no gallery, tunnels straight, smaller thumb cuts) |

**Blocks on the shelves:** checked in build123d with the real `knuckle_block.step` (middle, ring, little) and `knuckle_block_index.step` (index), each moved to its knuckle (the middle block's pin at (−9.75, 91.8, 2.1)). Each block overlaps the frame by 0.000 mm³ and touches it (distance 0). Its notch face lies on the shelf top at z −9.5, and its rear face on the frame step. Every block insert hole is on the same axis as its shelf hole, and the index block's M2 pilot is under the M2 hole. The block screws reach into the insert holes without touching the block. The M2 shank overlaps the Ø1.6 pilot by 5 mm³, as intended: it cuts its own thread.

## Model it yourself
1. **Wrist face.** On the XZ plane draw a 62.5 × 43.3 rounded rectangle centred on the origin (corners R 10.8). Add the 4 insert circles (Ø4 at ±23.5, ±14.5), 2 dowel circles (Ø3 at ±10, −16), the 16 × 3.5 slot at (0, 16) and the five tendon points.
2. **Palm block.** On the XY plane draw the palm outline: back edge at y 35, sides at x ±38.85, the front stepped at each block's rear face (61.8, 63.8, 61.8, 55.8 from the thumb side). Add the four shelf rectangles in front (19.2 wide, to 14.8 behind each pin) and the screw holes. Extrude the palm outline 26 symmetric, fillet its 4 long edges R 5, and Loft from the wrist outline to its back face (Join).
3. **Holes and shelves.** Cut the wrist holes 6.5 deep. Extrude the shelf areas (not the hole circles) from z −13 up 3.5 (Join).
4. **Tunnels.** In a new sketch, draw a line from each tendon point to 10 mm behind each block socket, and on 10 mm along +Y. Use Pipe (Cut, Ø4.4) along each one.
5. **Thumb seat.** Draw the swing axis (from params `thumb_frame()`): pivot (−41.9, 54.5, −7.5), turned 21.5° toward the thumb and 26.3° toward the palm. Pipe-cut a Ø23.4 cylinder along it from t −25.2 to +20. Pipe-cut a Ø12.5 pocket along ear b's screw, from its floor outward. Add the two insert holes along the mount screw direction.

## Self-check questions
1. **Why does the frame's front have steps?** Each knuckle sits at a different distance from the wrist (the knuckle arc: little 8 mm back, index and ring 2 mm). Each block's rear face sits against the frame, so the frame's front follows them.
2. **Why do the screws come up from the palm side into the block, not down from the back?** The back of the block carries the return cord and its anchor screw, and the inserts in the block take the thread. From the palm side the screws stay reachable with the fingers fitted.
3. **Why must a sheath tunnel never kink (keep R ≥ 25)?** The tendon slides inside the sheath. Every bend adds friction (capstan effect, `tendon_routes.py`), and a tight bend can crush a PTFE tube. That's why the real tunnels are smooth curves. The study's kinks only show where the tunnels go.
4. **Why does the index block take an M2 screw instead of a second M3?** The thumb swings close beside the index block and cuts away the corner where the thumb-side insert was. The M2 sits further in, clear of the thumb (worst case 46 N on it, limit 60 N).
5. **Why is the thumb seat a cylinder open on the thumb side?** The thenar module is round where it sits. The frame wraps only its little-finger side, so the module lifts out sideways (after two screws are undone) without taking the hand apart.

## Notes for the other parts
- **Wrist collar (job 5):** the wrist face outline, insert, dowel and slot positions above are the real ones. The dowels stick out 4 mm along −Y. The finger sheath ends are trimmed flat at the wrist face (y 0), so they bear on the collar's bulkhead without overlapping it (wrist_check: 0 overlaps).
- **Thumb (job 4, done):** the module keeps the flat trim beside the index tunnel (`THUMB_MODULE_TRIM`): 1.11 mm clear of the index sheath. Ear b sat about 4 mm inside frame material, so the frame got one Pipe cut: a Ø 12.5 pocket along ear b's screw with its floor at the real floor (re-run 2026-12-01; every number in the check table above is unchanged, only the volume and insert hole b's top edge, which now lies on the pocket floor). Ear a needs nothing: the frame's surface under it is below the ear (0.1 mm clear at the nearest corner); its insert top is 0.1 mm under the ear. The seat used to end at the hub's end (t 7.5), with no hub clearance after it, so the carrier's fork lugs overlapped the frame by 39.5 mm³ at the opposed stop (the real `carrier.step` too), and the proximal and the pulley touched it. The seat now runs on to t 20 (`SEAT_END_T`, the real frame's `HUB_CUT_END_T`): −131 mm³ of frame, every thumb pose clear (`thumb.md`). Both re-runs left every number in the check table unchanged except the volume and insert hole b's top edge.
- **Assembly (job 7):** the knuckle block's sheath end (10 mm behind the block) continues the frame's finger sheath; together they make one sheath. The two pieces used to overlap by 0.2-1.7 mm³ at the slanted join; the four trims above made them meet end to end (index, middle, ring, little: gap 0.0000 mm, overlap 0.0000 mm³, measured in the assembly). The seat cylinder takes about 13 mm² off the index shelf's thumb-side top (real: more), clear of both its screw holes.
