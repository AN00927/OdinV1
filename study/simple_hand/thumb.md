# Study part: the thumb (module, carrier, two links)

Four Fusion designs in **Odinv1 / study_hand**, built by four scripts:

| Design | Script | Real part (`cad/thumb_v1`) |
|---|---|---|
| `thumb_module` | `fusion/thumb_module.py` | `thenar_module_a` + `thenar_module_b` (two halves) |
| `thumb_carrier` | `fusion/thumb_carrier.py` | `carrier` + `carrier_spigot` (two glued pieces), `thumb_pulley` |
| `thumb_proximal` | `fusion/finger_proximal.py`, `build("thumb")` | `thumb_proximal` |
| `thumb_distal` | `fusion/finger_distal.py`, `build("thumb")` | `thumb_distal` |

`fusion/thumb_geom.py` works out the thumb's 3D layout from `params/` (it builds nothing), and `fusion/thumb_check.py` runs the fit check below.

| Module (Iso) | Carrier (Iso) | Thumb proximal (Iso) | Thumb distal (Side) |
|---|---|---|---|
| ![module](renders/thumb_module_iso.png) | ![carrier](renders/thumb_carrier_iso.png) | ![prox](renders/thumb_proximal_iso.png) | ![dist](renders/thumb_distal_right.png) |

| On the study palm frame: opposed, open (palm side) | Opposed, pinch pose (thumb side) | Lateral, key pose (thumb side) |
|---|---|---|
| ![opp](renders/thumb_on_frame_opposed_open_back.png) | ![pinch](renders/thumb_on_frame_opposed_pinch_left.png) | ![key](renders/thumb_on_frame_lateral_key_left.png) |

More views: `renders/thumb_module_*`, `thumb_carrier_*`, `thumb_proximal_*`, `thumb_distal_*` and `thumb_on_frame_*` (the last ones come from an unsaved scratch design, see "Fit check").

## In plain terms
The thumb does two different things:
1. **It swings** between two fixed positions. In **lateral** it lies beside the index finger, as when you hold a key. In **opposed** it faces the fingers, as when you pinch. Two click-stops hold it at each one.
2. **It bends** at two joints, the knuckle (**MCP**) and the tip joint (**IP**), pulled by one tendon, like a finger.

So there are four parts:
- The **thenar module** is the thumb's base. It is screwed into the palm frame's seat with two screws through two small tabs (**ears**). It has a round hole, the **socket**, along the swing axis.
- The **carrier** turns in that socket on a short shaft (the **spigot**). A ring on the spigot sits in a groove inside the module, so the carrier can't pull out. At its other end the carrier is a **fork** that holds the thumb's knuckle pin.
- The **thumb's two links** are the finger's links at thumb lengths: 24.7 mm and 31.2 mm, with a straight tip.
- A free **pulley** turns on the knuckle pin, between two cheeks of the first link. The tendon winds round it, so it always pulls 7.5 mm from the pin.

### The swing axis, in plain terms
Your own thumb doesn't swing round a line that runs along the hand or across it. Its base turns round a line that leans in all three directions. Odin copies that. The swing axis starts at the **pivot** P0, 41.9 mm to the thumb side of the hand's centre line, 54.5 mm up from the wrist and 7.5 mm toward the palm. From there it is turned **21.5°** toward the thumb side (`THUMB_SPLAY`) and tilted **26.3°** toward the palm (`THUMB_TILT`). Because it leans in every direction, no ordinary sketch plane lines up with it. So the scripts work out the points on it from `params/` and lock them in a 3D sketch. Then they make **construction planes** through those points: one through the axis itself, one square to the knuckle pin. Every other sketch is drawn and dimensioned on those planes. Turning the carrier about this axis by **125.3°** (`THUMB_DETENT_SWING`) takes the thumb from opposed to lateral.

## Terms
- **Swing axis, t, psi:** the line the carrier turns on. *t* is the distance along it from the pivot (negative = into the palm). *psi* is the angle round it (0 = toward the palm face, 90 = toward the thumb side), measured at the opposed stop.
- **Opposed / lateral:** the thumb's two swing positions (facing the fingers / beside the index finger).
- **Click-stop:** a position the thumb is held at. In the real part, a spring-loaded ball drops into a notch there.
- **Thenar module:** the thumb's base (the thenar is the fleshy base of your own thumb).
- **Ear:** a small flat tab on the module with a screw hole. An M3 screw goes through it into a heat-set insert in the frame.
- **Spigot / socket:** the carrier's short round shaft, and the hole in the module it turns in.
- **Retaining ring:** a ring that sits in a groove on the spigot, inside a wider recess in the module, so the carrier can't be pulled out.
- **Fork, lugs, slot:** the carrier's end that holds the knuckle pin: two outer plates (lugs) with a slot between them for the first link's tongue.
- **Pulley:** a disc that turns free on the knuckle pin. The tendon wraps round it.
- **G0:** the point on the swing axis (t −4) where the tendon leaves the axis and runs to the pulley.
- **Idler 1:** the small ball bearing (in the real module) where the tendon from the frame turns onto the swing axis, at t −19.
- **Construction plane through three points:** a plane Fusion makes through three chosen points. Here the points come from `params/`.
- **Offset dimension:** the distance from a line to a point or a parallel line. On the tilted planes every point is placed by two of them, one from the swing axis and one from a line square to it.
- **Split body / Remove:** cut a body in two at a plane and delete one piece. That is how the module gets its flat trim.

## The timelines, group by group

### thumb_module (11 items of its own, 19 with the bought screws and washers)
| # | Group | Why it's there |
|---|---|---|
| 1 | Swing axis and 3D points from params (locked), the plane through the axis | A 3D sketch with locked points from `params/`: the swing axis from the pivot back to the module's rear face, a short line square to it, three points of the trim plane, the tendon line, and the mount screws' lines. Then a construction plane through the axis, square to the mount screws, so the ears can be drawn on it. |
| 2 | Boss: half section with the socket, ring recess and tendon bore, revolved round the swing axis | **One half section, one Revolve.** On the axial plane, draw half the module's side view as straight lines along and across the axis: the boss (R 11.5, t −25 to −5.5), the socket (Ø 8.3, back to t −12.35), the recess for the retaining ring (Ø 13.4) and the tendon bore along the axis from idler 1 (Ø 1.6, from t −19). Revolving it round the projected axis makes the whole boss with every hole along the axis. |
| 3 | Flat trim beside the index sheath (THUMB_MODULE_TRIM) | A construction plane through three points of the trim plane, a Split Body at it, and a Remove of the thin piece beyond it. The trim is 8.13 mm from the axis at psi −89° and leans 6°, so the index finger's sheath passes 1.1 mm clear. |
| 4 | Ears: 2 tabs with their M3 holes, on the frame's mount-screw axes | One sketch on the axial plane: two rectangles (the tabs) and two Ø 3.4 circles on the screw axes. Each tab is extruded 4 mm thick, starting 0.4 mm above the frame's floor under it (ear a sits 2 mm higher than ear b, so they need two extrudes). The hole circles are left out of the extrude, so the holes stay open. |
| – | Tendon path: from the frame's thumb sheath onto the swing axis | One Pipe cut (Ø 1.6) along the line from the sheath's end in the frame to idler 1 on the axis. With the bore along the axis, this is the tendon's whole path through the module. |
| 5 | Bought parts: 2 M3 × 10 socket-head screws + washers | Each screw is two Pipes along its screw line (head Ø 5.5 × 3, shank Ø 3 × 10), on a washer (Ø 7 × 0.5). |

### thumb_carrier (12 items of its own, 18 with the pin, pulley and ring)
| # | Group | Why it's there |
|---|---|---|
| 1 | Swing axis, MCP pin and tendon from params (locked), the carrier's two planes | A 3D sketch with locked points: the swing axis, the MCP pin (at the opposed stop), two short lines along the thumb's fork frame, and the tendon from G0 to where it meets the pulley. Two construction planes: one through the swing axis and the pin's centre, one square to the pin. |
| 2 | Hub and spigot: half section with the ring groove and liner bore, revolved round the swing axis | **One half section, one Revolve**, as on the module: the spigot (Ø 8, t −11.85 to −5.45) with the ring's groove (Ø 6.6), the hub (R 8, to t 7.5) and the 1 × 2 PTFE liner's bore (Ø 2.05) along the axis up to G0. |
| 3 | MCP fork: lugs, cut-away, slot, pulley slit, pin hole (one sketch on the fork plane) | **One sketch, five features.** On the plane square to the pin: the lug outline (R 6.5 round the pin, flat on the palm side), the cut-away (everything in front of the pin except the lug, and the palm side behind it, so the thumb can bend to 60°), the slot rectangle, the pulley's slit circle (Ø 17) and the pin hole (Ø 3.0). Extrude the lugs 15.2 wide (Join). Cut the cut-away right through, the slot 7.2 wide, the slit 3.0 wide, and the pin hole right through. The outlines overlap, so each feature takes the regions inside its own outline (`_common.profiles_inside`). |
| – | Tendon path: from G0 on the swing axis to the pulley | One Pipe cut (Ø 2) from G0 to just past the point where the tendon meets the pulley. |
| 4 | Bought parts: MCP pin, pulley, retaining ring | One Pipe each, along lines of the 3D sketch: the pin Ø 3 × 15.2 along the pin axis; the pulley a plain disc Ø 16.4 × 2.4 with a Ø 3.2 bore, centred on the pin; the ring Ø 13 × 1 with a Ø 6.6 bore, in the spigot's groove. |

### thumb_proximal (11 items of its own, 21 with the IP pin and two clamp screws)
The finger proximal's three groups and fillet (see [finger_proximal.md](finger_proximal.md)), with `THUMB_L_PROX` as the length, plus:
- the top-view sketch has **two** clamp holes: the MCP cord's at (x 2.7, y 10.6), off the centre line on the cord's lane, and the IP cord's at (0, 15.55);
- **Pulley slot: the MCP tongue split into two cheeks**: one circle round the MCP pin (Ø 17) cut 2.8 wide through the tongue, so the pulley turns between two 2 mm cheeks.

### thumb_distal (10 items of its own, 13 with its clamp screw)
The finger distal's groups and fillet (see [finger_distal.md](finger_distal.md)), with `THUMB_L_MID` (18) to the crease and `THUMB_L_DIST − THUMB_L_MID` (13.17) for the tip. **The thumb's tip is straight** (no fixed curl), so the tip outline is a plain box with no bevel, still rounded R 4.5 at the pad's end. The finger link's second fillet (R2 on the palm-side long edges) is **not** made on the thumb's tip: the pinch pose already leaves the real 0.138 mm between the thumb tip and the index tip with the thumb's edges square (`VARIANTS["thumb"]["edges"]` in the script turns it on), so the thumb distal keeps its 10 items. The clamp screw is 7 mm past the IP pin.

Every sketch in all four designs is fully constrained, and every dimension is a user parameter or an expression of them. Points that Fusion can't dimension off a sketch plane (on the swing axis, the trim plane, the pin, the tendon and screw lines) are placed by the script from `params/` and locked: change `params/` and re-run to move them.

## Link placement (fork frame)
`thumb_proximal` and `thumb_distal` are drawn in the finger frame, not the hand frame: the MCP pin on the X axis, the thumb pointing +Y, its back +Z (the distal at its own origin on the IP pin). In the hand, that frame is the thumb's **fork frame**: origin on the MCP pin, X along the pin, Y along the open thumb. At the opposed stop it is origin (−42.437, 59.375, −11.462), X (−0.769, −0.451, −0.454), Y (0.486, 0.051, −0.873), Z (0.417, −0.891, 0.180). The distal sits at (0, 24.69, −0.8) in that frame. To compare with the real `thumb_proximal.step` / `thumb_distal.step` (which are in the hand frame), move them back by that frame. The module and the carrier use the hand frame like their real STEPs, so the real parts overlay them directly.

## The dimensions that matter
| Name | Value | Tag | What it sets |
|---|---|---|---|
| `THUMB_PIVOT` | (−41.90, 54.49, −7.52) | PROVISIONAL | The swing axis's pivot P0 |
| `THUMB_SPLAY`, `THUMB_TILT` | 21.49°, 26.32° | PROVISIONAL | Swing axis direction u = (−0.3284, 0.8340, −0.4434) |
| `THUMB_PHI_OPPOSED`, `THUMB_PHI_LATERAL`, `THUMB_DETENT_SWING` | 38.06°, 163.32°, 125.3° | PROVISIONAL / DERIVED | The two click-stops; the carrier is modelled at opposed |
| `THUMB_CARRIER_L`, `_BEND`, `THUMB_PLANE_TWIST`, `THUMB_FORK_ANGLE` | 6.30, 17.80°, −194.71°, −57.03° | PROVISIONAL | Where the MCP pin sits on the carrier and which way the thumb points |
| `THUMB_BOSS_R`, `THUMB_BOSS_BACK_T`, `THUMB_BOSS_FACE_T` | 11.5; t −25 to −5.5 | PROVISIONAL | The module's boss |
| `THUMB_SPIGOT_D` + `THUMB_SPIGOT_CLEAR` | 8.0 in 8.3 | PROVISIONAL / DEFAULT | Spigot in its socket, 0.15 a side |
| `THUMB_HUB_R`, `THUMB_HUB_END_T` | 8.0, t 7.5 | PROVISIONAL | The carrier's hub |
| `THUMB_MODULE_TRIM` | psi −89°, tilt −6°, 8.13 from P0 | DERIVED | Flat trim beside the index sheath |
| `THENAR_MOUNT_SCREWS`, `THENAR_MOUNT_PSI`, `THENAR_EAR` | a (14, −29, 2), b (−15.5, −9, 0); 115°; 4 thick, 0.4 gap | PROVISIONAL | Ear positions and screw axes (the frame's insert holes share them) |
| `THUMB_IDLER1_T`, `THUMB_G0_T`, `THUMB_SECTOR_R` | t −19, t −4, 7.5 | PROVISIONAL | The tendon: onto the axis at idler 1, off it at G0, 7.5 from the MCP pin on the pulley |
| `THUMB_PULLEY` | 2.4 wide, rim R 8.2 | PROVISIONAL | The pulley |
| `THUMB_L_PROX`, `THUMB_L_DIST`, `THUMB_L_MID` | 24.69, 31.17, 18.0 | PROVISIONAL | Link lengths |
| `RING_*` (study) | Ø 13 × 1, bore 6.6 | DEFAULT / STUDY | The study's retaining ring (a stand-in for the real partial collar) |

## What was simplified from the real part
| Real part (`cad/thumb_v1`) | Study part |
|---|---|
| Module in two halves, split along the plane through the axis and the thumb sheath, joined by 2 × M2 × 12 screws and a Ø2 peg (so the halves can close round the collar) | One block. A one-piece module couldn't be assembled round the ring, so in the real part the split is needed |
| Partial retaining collar on the spigot (R 6.5, 158°, a 45° cone, two V notches for the plunger) | A full ring in a plain groove on the spigot, in a plain recess in the module |
| Click-stops: stop tab in an arc groove (printed lateral stop), M3 set screw (adjustable opposed stop) with lock nut, M4 ball plunger from the module's rear into the collar's notches, Ø2 lock pin | **Dropped**, with no detent holes: in the study the two stops are the swing joint's limits in the assembly (0° and 125.3°). Detent holes would each need their own plane or Pipe and would not show how the stop works |
| A3144 Hall pocket, lead slot and wire groove in the module; magnet pocket in the hub | Dropped |
| Idler 1 (683ZZ) pocket, its cone roofs and its Ø3 axle hole | Dropped: the tendon hole runs straight onto the axis at idler 1 |
| Ears: prisms along the split plane's normal, cut by planes square to the screw (so they print without support) | Rectangular tabs in the same slab (same screw axis, thickness and gap), from 1 mm inside the boss out to the lug's edge |
| Carrier in two pieces (carrier + spigot piece), epoxy and 2 × Ø2 pegs | One piece |
| Hub trimmed to the fork's width (15.2) | Not trimmed: the hub pokes up to 0.7 mm past the lugs' outer faces |
| Bell mouth at G0 (a torus and a 45° cone the liner is flared onto) | The liner bore ends at G0 with a sharp turn into the tendon slot |
| MCP return cord: opening, tunnel through the hub, knot cone | Dropped |
| Pin holes as teardrops | Round |
| Pulley with a 90° V groove (tendon at R 7.5) | Plain disc Ø 16.4 |
| Thumb proximal: MCP cord lane with a 45° ramp, IP cord lane, countersunk clamp seats, M2 set screw as the IP rest stop | Clamp pilots only (plain, button-head screws on the back face); no lanes, no IP rest-stop screw |
| Links: everything listed in the finger links' sheets (liners, teardrops, chamfers, pad pocket) | As the finger links |

**Bought parts modelled:** module: 2 × M3 × 10 socket-head screws and 2 washers. Carrier: MCP pin Ø 3 × 15.2, pulley, retaining ring. Proximal: IP pin Ø 3 × 16, 2 × M2 × 6 clamp screws. Distal: 1 × M2 × 6 clamp screw.
**Skipped:** the idler bearing (683ZZ) and its Ø3 × 8 axle, the ball plunger (its spring and ball), the magnet, the Hall sensor, the M3 stop set screw and nut, the M2 IP rest set screw, the Ø2 lock pin, the Ø2 flange pegs and module peg, the 2 × M2 × 12 joining screws, the PTFE liners, the cords and the tendon. They explain how the real thumb is tuned and sensed, not how it moves, and each would need its own pocket.

## Check against the real part
Measured with build123d on STEP exports of the study designs and on the real `cad/thumb_v1/export/*.step` (and `cad/palm_frame_v1/export/frame.step`), hand frame, mm. "0.000" means the axes coincide to the third decimal.

| Interface | Study | Real | Match |
|---|---|---|---|
| Swing axis: module socket, ring recess, boss; carrier spigot and hub | All on the params axis (P0, u): 0.000 mm, 0.000° | Module socket, carrier hub, spigot: 0.000 mm | yes |
| Spigot / socket | Ø 8.0 / Ø 8.3, socket t −12.35 to −5.5 | Ø 8.0 / Ø 8.3 | yes |
| Ear holes (Ø 3.4) vs the study frame's insert holes (Ø 4) | Coaxial, 0.000 mm, both ears | – | yes |
| Ear holes vs the real ears' holes; study vs real frame insert holes | 0.000 mm, 0.000° | – | yes |
| Carrier fork: pin hole Ø 3.0, lugs R 6.5, pulley slit R 8.5 | Coaxial with the real ones, 0.000 | same | yes |
| Pulley: rim R 8.2, bore Ø 3.2, centre | (−42.437, 59.375, −11.462) = the MCP pin centre | same | yes |
| Tendon meets the pulley (fork frame) | (0, −6.994, 2.709) | (0, −6.994, 2.709) | yes |
| Thumb proximal: MCP hole Ø 3.2 at 0; IP hole Ø 3.0 at (24.69, −0.8); tongue R 4.6; lugs R 6; pulley slot R 8.5 × 2.8; clamp pilots Ø 1.6 at (2.7, 10.6) and (0, 15.55); tendon channel Ø 1.37 from (6.0, −7.5) | as listed | same, every axis 0.000 away | yes |
| Thumb proximal size | x ±7.6, y −5.45 to 30.69, z −9.7 to 5.5 | same | yes |
| Thumb distal: IP hole Ø 3.2; anchor Ø 1.37 at y 14.0; clamp Ø 1.6 at y 7.0; tip round R 4.5 at (26.67, −1.9); size x ±7, y −5.35 to 31.17, z −7.7 to 6.3 | as listed | same | yes |
| Module to the index sheath (study frame) | 1.108 mm clear | real half B: 1.108 | yes (≥ 1.1) |
| Volume | module 6774, carrier 2382, proximal 4053, distal 5041 mm³ | halves 6100, carrier + spigot piece 2333, 3894, 4865 | +11 % / +2 % / +4 % / +4 % (no internal pockets, lanes, liners) |

## Fit check on the study palm frame
`fusion/thumb_check.py` copies every body of `palm_frame`, `thumb_module`, `thumb_carrier`, `thumb_proximal` and `thumb_distal`, adds the real `knuckle_block_index.step` at the index knuckle, turns the carrier and the links into each pose, and measures every overlap with Fusion's own Boolean (nothing is saved). Poses: opposed and lateral, each open (0/0), at full bend (MCP 60°, IP 80°) and at the real grip pose (pinch at opposed: MCP 14°, IP 0.9°; key at lateral: MCP 60°, IP 72°, from `cad/thumb_rig_v0` POSES), and open at ¼, ½ and ¾ of the swing.

| Pair | Result |
|---|---|
| Module (+ screws, washers) vs frame, frame inserts, sheaths, index block | 0 mm³ (after the frame's ear b pocket, below) |
| Carrier, pulley, links vs frame | 0 at every pose (after the frame's longer seat, below) |
| Carrier, pin, pulley, ring vs module | 0 at every pose (spigot 0.15 clear in its socket, hub 0.05 off the module's face) |
| Carrier vs links, pulley vs links, proximal vs distal | 0 at every pose |
| Any thumb part vs the real index block or the index sheath | 0 at every pose (the **study** index block first had no thumb clearance and overlapped the carrier; it now carries the frame's seat cylinder on into it, and the assembly's clash check is clear: [study_hand_assembly.md](study_hand_assembly.md)) |
| Clamp screw shanks in their Ø 1.6 pilots | 6.79 mm³ each (3 screws), as intended: the screw cuts its own thread |
**The frame's longer seat.** At first the study frame's seat ended at the hub's end (t 7.5), with no hub clearance after it. The carrier's lugs then overlapped the frame by 39.5 mm³ at opposed (23.3 / 8.3 at ¼ / ½ swing), the proximal by 3.6 at full bend and the pulley by 0.3 at lateral, all at t 7.6–10.8. The real `carrier.step` gave the same 39.5, so this was the frame's simplification, not the thumb's. The seat cylinder (R 11.7) now runs on to t 20 (`SEAT_END_T`, the real frame's `HUB_CUT_END_T`): 131 mm³ less frame, and every pose above is clear.

**The frame's ear b pocket.** Without pockets, ear b sat about 4 mm inside frame material. `palm_frame.py` got one Pipe cut: a Ø 12.5 pocket along ear b's screw, with its floor at the real frame's floor (`MOUNT_B_B`). After both frame changes, every number in `palm_frame.md`'s check table is unchanged (`measure()` output compared): only the volume (−251 mm³ for the pocket, −131 mm³ for the longer seat) and the top edge of insert hole b, which now lies on the pocket floor. Ear a needed nothing: the frame's surface under it lies below the ear (0.1 mm clear at the nearest corner), and its insert's top is 0.1 mm under the ear.

## Model it yourself
1. **Parameters and the axis.** Add `THUMB_PIVOT`, `THUMB_SPLAY`, `THUMB_TILT`. Make a 3D sketch with the pivot point and a second point 25 mm along the axis, into the palm. (By hand: u = (−sin 21.49° cos 26.32°, cos 21.49° cos 26.32°, −sin 26.32°).)
2. **The axial plane.** Make a construction plane through the axis and a third point off it. Sketch half the module's side view on it, project the axis line in (as construction), and Revolve round it.
3. **The trim.** Make a construction plane 8.13 mm from the axis, facing psi −89°, leaning 6°. Split the body with it and remove the thin piece.
4. **The ears.** On the axial plane, draw each tab as a rectangle with its hole circle, and extrude it 4 mm from 0.4 mm above the frame's floor.
5. **The carrier.** Same axial trick for the hub and spigot (revolve), then a plane square to the knuckle pin for the fork: one sketch with the lug, the cut-away, the slot, the slit and the pin hole, and one extrude or cut per outline.
6. **The links.** Copy the finger links, change the lengths to 24.69 and 31.17, straighten the tip, and cut the pulley slot through the proximal's tongue.

## Self-check questions
1. **Why does the swing axis lean in all three directions?** To swing the thumb from beside the index finger to facing the fingers in one turn, with its pad landing on the index and middle fingertips in pinch and on the index's side in key grip. The kinematic study (04a) searched for the axis that passes all three grips; a simple axis along or across the hand can't do it.
2. **Why is the carrier modelled at the opposed stop, and how do you get to lateral?** The real `carrier.step` is exported at opposed, so the study part overlays it. Turn it 125.3° about the swing axis (right-handed about u, which points out of the palm).
3. **Why does the tendon go along the swing axis?** A tendon that runs exactly along the axis doesn't get longer or shorter when the thumb swings. So swinging the thumb doesn't bend it, and bending doesn't swing it.
4. **Why a free pulley instead of a fixed curved surface on the first link?** The tendon then rolls instead of sliding on plastic as the joints move, and it keeps the same 7.5 mm lever on the knuckle.
5. **Why does the module have a flat side?** The index finger's sheath passes right beside it. The flat trim keeps 1.1 mm between them.
6. **Why is the real module in two halves?** The ring (the real collar) on the spigot sits in a groove wider than the socket. You can only get it there by closing the module round it. The study block can't really be assembled, which is one thing the study simplifies away.
7. **What holds the thumb at each stop in the real part, and why isn't it in the study?** A stop tab hits a printed face (lateral) or an adjustable screw (opposed), and a spring-loaded ball clicks into a notch at each stop. They are small parts on the module's face that show how the thumb is tuned, not how it moves; the study shows the stops as the joint's limits in the assembly.
8. **Why are the ears at different heights?** Each ear sits 0.4 mm above the frame's floor under it, and the frame's floor is 2 mm higher under ear a than under ear b. The two screws are on opposite corners of the module so it can't rock.
