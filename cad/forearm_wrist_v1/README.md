# Forearm wrist end v1: the collar and the lid

**Provisional (Phase 3).** The wrist end of the forearm, as two printed PETG parts: the **collar** (the wall the hand bolts to, plus the floor and side walls of the service bay behind it) and the **lid** (the bay's top half-shell, hinged, held shut by magnets, opened without tools). Every check was run on the computer with the real hand frame and the real couplers. Nothing has been printed yet. The last full run passed every check as written; the exceptions are listed.

| Lid shut, hinge side (+X), hand frame on | Lid open at its stop, couplers at mid travel | From above, lid open: the release |
|---|---|---|
| ![shut](renders/lid_shut_hinge_side.png) | ![open](renders/lid_open_with_couplers.png) | ![release](renders/release_view_from_above.png) |

| Collar, wrist face (the hand's side) | Section through a tendon hole with the sheath end |
|---|---|
| ![face](renders/collar_wrist_face.png) | ![section](renders/section_tendon_hole_sheath.png) |

(In the pictures the collar is pale blue, the lid red, the hand frame green or cream and the couplers green; the renderer picks the colours.)

## Progress log, job R2 (hinged lid + magnet catch; brief `notes/briefs/2026-11-26_mechanical-release.md` §5–6)
- **Plan (settled 2026-11-27, session 11):**
  - Hinge axis parallel to Y at **x 33.2, z 3.5** (1.5 mm above the split line, so the barrels clear the +X joint countersink's head path at y −42 and the tick scale; see the README text for why). Barrel R 2.7, knuckles collar C1 (y −17.8 … −30.45, on the axis) / lid L1 (−30.9 … −36.0) / collar C2 (−36.45 … −47). 45° cone ends on every knuckle (print-safe in both standing poses).
  - Pin Ø2 × 20 from the collar's back end face: snug in C2, running in L1 and C1 (blind).
  - Stop at 105°: a stop shelf on C2 (outside, under the hinge) whose top is the plane the lid's outer face reaches at 105°.
  - 3 magnet pairs Ø3 × 2 on −X at y −20.4 / −24.7 / −29.0, bosses with 45° fronts (no locating pip: no room between the pockets); fingernail notch 0.9 deep in the lid's −X lower edge at y −10 … −15.5.
  - Lid front edge 0.3 behind the bulkhead; lid screws, tabs, pads, inserts removed.
- **Done (all files on disk, the script runs):**
  - params block `LID_FRONT_GAP`, `LID_HINGE`, `LID_MAGNETS` + drive-cover note (replaces `LID_SCREWS` / `LID_SCREW`).
  - `forearm_wrist_v1.py`: hinge (knuckles, reliefs, stop shelf, bores, pin), magnet bosses/pockets, notch, "open" tick at y −5.5, switch lead envelopes (`lead_points()`), check 3 with the real couplers, new checks 10 (swing) and 11 (lead), check 5 with the lid open, walls/stress rows for the new features. Old lid tabs/pads/Ø4 rod couplers removed.
  - `cad/coupler_v2/bay_geom.py` / `bay_check.py` read `FW.hinge_parts()` instead of the lid tabs/pads; the lid's lead parts count as lid parts.
  - First results: stop works (0 overlap to 104°, contact from 105°); check 3 real couplers ≥ 1.14 mm (index, collar behind the bay face); plain bay_check: pairs and access unchanged from R1 (0.68 / 0.99 / 0.94; access 249/255), lid magnet boss 1.16 from index's pulled tab, BUT ring's pulled tab hit the lid part of the switch lead (−0.02) → lead rerouted along the +X wall and under the lid board at z 12.9 (4-pin pair now on a right-angle header, `PLUG4_*`).
  - Augura (before the last fixes): collar and lid need no supports except my own slivers, now fixed (cone/cylinder seam in `cone_region`, flat blind-bore end in C1 → drill-point cone, lid bore now runs through L1, notch run-out 1.5 × depth). Still to look at: augura's thin-wall 0.00 (collar) / 0.09 (lid), most likely the 45° knife edges of the knuckle cones (C1's front cone tip, hollow back cones).
- **After the pause (2026-11-27):** fixed the switch lead (rerouted up the +X wall at x 27.0 and over the upper +X wrist screw's key line), the lid knuckle's back end (1.66 to the +X joint countersink), the notch (0.85 deep), the pin fits (snug moved to the front knuckle C1 so it can be drilled through C2's running hole; Ø1.5 push-out hole in C1's tip), and a tolerance fault in the collar (`build_collar` now repairs it). Check 11 measures the lead wrapped over the edges.
- **Done:** final runs: plain `bay_check.py` (numbers as coupler_v2's README; hinge and catch ≥ 1.16) and `forearm_wrist_v1.py --full` (every check passes; exceptions listed below); augura on both print poses; renders `lid_shut_hinge_side`, `lid_open_with_couplers`, `release_view_from_above`; this README. Print-pose STEPs deleted.
- **Not done (follow-up):** render polish and new print-pose pictures (the old ones show the screwed lid); the stop shelf's sub-0.6 mm outer edge could be trimmed (`stop_shelf()`); docs, parts list and procedure belong to job R3.
- **Steps:** [x] params [x] hinge + magnets + removals [x] check 3 [x] bay_geom/bay_check [x] lead [x] final checks [x] augura [x] renders (basic) [x] README text.

## Progress log, earlier jobs (W1/W2)
- **Done:**
  - `forearm_wrist_v1.py` builds the collar, the lid and stand-in shapes ("envelopes") of the bought parts and harnesses. Checks 1-4 run in about 30 s; `--full` adds checks 5, 6, 8 and 9 and writes the text of check 7 (3-4 min). Augura itself (check 7) is run by hand in the CAD session on the print-pose STEPs (`--print-step` writes them; delete them afterwards).
  - Augura flags were located one by one (see "Printability" and the report's section 7).
  - Renders are in `renders/`.
  - **Rails fixed:** the helper `prism_yz()` used to extrude toward -X for a clockwise polygon, which put the lid's two board rails 5 mm out of place (and the forearm harness's floor stand-in 8 mm out). It now works out the direction itself. After the fix: the lid has its rails at x −10.5 … −5.5 and +9.5 … +14.5 with both M2 pilots inside them; the harness floor strip is at x −2.7 … +5.3; the clip posts and the collar are unchanged. Check 6 now reads the rails from the built lid (their side faces, the pilot's wall ring and the pilot's distance to the rail ends), so a misplaced rail can't hide.
- **Switch-board screw holes moved:** the first M2 hole was only 0.529 mm from the 45° front end of its rail. It is now at y −26 (was −24): 2.53 mm from the rail end; the second (x +12, y −32) is 3.20 mm from the rail's flat back end. Both are 2.2 mm or more under the lid's outside. Check 6 has nothing under 1.6 mm.
- **Next:**
  1. Print the collar and the lid; test-fit them on a printed hand frame (`cad/palm_frame_v1`). Do the print-tolerance coupon rows F and G first (every hole size here is a default until then).
  2. Measure the bought parts (plug, header, switch, LED, harness bundle) and put their sizes in `params/`.
- **Open numbers:** see "What is unverified".

## In plain terms
The forearm ends at the wrist, where the hand bolts on. This part of the forearm is two printed pieces.

- The **collar** is a plate (the **bulkhead**, 5 mm thick) with a floor and two side walls behind it, like an open-topped box 47 mm long. The hand bolts to the plate with four screws and two small pins. Five tendons (the strings that pull the fingers) come through five small holes in the plate. The open box behind the plate is the **service bay**: the five tendons hook onto sliding connectors (**couplers**) there, and the hand's plug meets the forearm's wiring there.
- The **lid** closes the top half of the bay. It carries the mode switch and a small light. It opens **without tools**, like a small door: it swings on a pin hinge along the little-finger side and is held shut by three pairs of tiny magnets on the thumb side. Lift its thumb-side edge with a fingernail at the notch, and it flips over to about 105°, where it rests on a stop. The switch lead stays plugged in.

This is the first step of the emergency release (decision D-038): with the lid open, each coupler's pull tab can be hooked and pulled to free a finger (`cad/coupler_v2`).

Both pieces print **standing on end**, so they need no support material. The computer checks include fitting against the real hand frame (the holes line up to within 0.004 mm), the real couplers in every position, the lid's whole swing, the plug and tendon paths, the room for a hex key at every screw, wall thickness, the stresses and the mass.

## Terms
- **Bulkhead:** the 5 mm plate at the wrist that the hand bolts to. **Wrist face:** its front side, against the hand. **Bay face:** its back side, inside the bay.
- **Service bay:** the open space behind the bulkhead (47 mm long) where the tendons hook to the couplers and the plug connects.
- **Collar, lid:** the two printed parts. The lid sits on the collar's side-wall tops, which are at height z = 2 (the **split line**, `FOREARM_SPLIT_Z`).
- **Hinge, knuckle, pin, axis:** the hinge is a row of short tubes (**knuckles**) on one line (the **axis**), taking turns between the collar and the lid, with one steel pin through all of them. **Barrel:** the outside of a knuckle. **Relief:** the cut in one part that leaves room for the other part's knuckle to turn. **Proud:** how far something stands out from the shell's outer surface.
- **Snug / running fit:** a snug hole grips the pin so it can't slide out; a running hole is 0.2 mm bigger so the pin turns freely.
- **Stop shelf:** a small ledge under the hinge, outside the collar. The opened lid's outer face lands on it at 105°.
- **Magnet catch, boss, pocket:** pairs of disc magnets, one in the collar and one in the lid, facing each other across the split line. Each sits in a round **pocket** in a **boss** (a thickening on the inside of the wall).
- **Top dead centre:** the angle where the lid's weight is straight above the hinge. Past it, the lid falls open by itself instead of closed.
- **Tendon, sheath, crimped loop:** a tendon is the thin cord that pulls a finger. A sheath is the 2 × 4 mm PTFE tube it slides in (like a bicycle brake cable). The tendon's end is a small metal sleeve pressed round a loop (**crimped**), which hooks onto its coupler. The sheath ends against the hand's wrist face, and its end bears on the bulkhead's front face round the tendon hole.
- **Coupler, pull tab, comb:** the coupler is the small printed U-shaped holder with a Ø2 pin through both tendon loops (`cad/coupler_v2`); the pin carries a printed **pull tab** with a ring hole, so it can be pulled out by hand. The comb is the row of five tendon points at the back of the bay (y −47) where the drive cartridge will later take over.
- **Keep-out:** the space every coupler (with its tab) can occupy over its whole travel, roll and pull, plus the paths a probe needs to reach each tab's ring (`cad/coupler_v2/export/bay_keepout.step`).
- **Hand frame, dowel, heat-set insert, countersunk screw, self-tapping screw:** the hand frame is the printed palm. A dowel is a smooth steel pin that fixes the position of two parts. A heat-set insert is a small brass thread pushed into a printed hole with a hot soldering iron. A countersunk screw has a cone-shaped head that sits flush with the surface. A self-tapping screw cuts its own thread into a plain pilot hole.
- **Rail, pad, tongue:** the **rails** are two blocks under the lid's roof that carry the switch board. A **pad** is a thickening on the inside of a wall under a countersunk screw so that enough plastic is left under the cone (1.0 mm, `CSK_PAD`). A **tongue** is a plate on the future tray that slides into the collar to carry the joint's inserts.
- **Harness, header, plug, perfboard:** a harness is a bundle of thin wires. The hand's 12-pin plug (JST PHR-12) mates with a 12-pin JST PH header, which is soldered on a small piece of perfboard (a board with a grid of holes). A **right-angle header** has its pins bent 90°, so the plug lies flat along the board.
- **Hex key / L-key:** the L-shaped Allen key (2.5 mm for the wrist screws, 2.0 mm for the countersunk screws).
- **Teardrop hole:** a round hole with a pointed top (45°) so that it can print lying on its side without support. **Elephant foot:** the first layer squashes outward; a 0.4 mm chamfer on the bed edge counters it.
- **Print pose:** how the part stands on the printer's bed. **Bridge:** printing across a short gap with nothing below it; fine up to a few millimetres.
- **PETG, X1E:** the plastic and the printer (Bambu X1E, 256 mm cube) used for all structural parts. **Augura:** the printability checker used in the CAD session (`analyze_printability`).
- **Coordinates:** the hand frame (+X toward the little finger, +Y toward the fingers, +Z toward the back of the hand). The wrist face is at y = 0 and the bay runs from y = −5 to y = −47. The thumb side is −X.

## Sizes (from `params/odin_params.py`: `LID_HINGE`, `LID_MAGNETS`, `LID_FRONT_GAP`)
| What | Value | Why |
|---|---|---|
| Hinge axis | parallel to Y at **x 33.2, z 3.5** | Parallel to Y, not to the wall: the wall flares 4.66°, and an axis along it would push the lid's front edge about 6.5 mm into the bulkhead as it opens. z 3.5 is 1.5 above the split line, so every barrel stays at z ≥ 0.8: clear of the +X joint screw's head path (y −42, top z 0.3), the tick scale (z ≤ 0) and the tray tongue (top z 1.0). x 33.2 keeps the barrels ≤ 3 mm proud at the hinge's front and the rear knuckle clear of the tray tongue |
| Knuckles | collar C1 y −17.8 … −30.45, lid L1 −30.9 … −35.6, collar C2 −36.05 … −47 (on the axis); barrel R 2.7 | The lid knuckle sits between the tick scale and the joint screw's head path, where its relief in the collar thins nothing |
| Knuckle ends | 45° cones, 0.45 mm apart along the axis (0.32 across the cone faces) | each knuckle prints standing in both print poses without support |
| Reliefs | R 3.0 round the other part's knuckles (0.3 radial running gap) | |
| Pin | steel dowel **Ø2 × 20** (or a 14 G = 2.0 mm stainless bicycle spoke cut to 20) | in from the collar's back end face, 0.3 below it; its front end rests on the step in C1 |
| Pin holes | C2 and L1: **drill Ø2.2** (running); C1: **drill Ø2.0** (snug, holds the pin; drilled through C2's 2.2 hole); C1's tip Ø1.5 (the pin's stop; push-out hole) | DEFAULT until coupon rows F/G |
| Stop | lid's outer face on the stop shelf at **105°** | top dead centre is at about 72° in the horizontal pose, so the open lid stays open |
| Lid's front edge | 0.3 behind the bulkhead's back face (`LID_FRONT_GAP`) | running gap: the lid swings past the bulkhead |
| Magnets | **3 pairs of Ø3 × 2 N35 discs** (the thumb's `THUMB_MAGNET`, one purchase), centres y −20.4 / −24.7 / −29.0, 0.2 outward of the inner wall face | between index's tab (in front) and the tray tongue (behind, y −32) |
| Magnet pockets | Ø3.2 teardrops, 2.2 deep: each magnet's face 0.15 below its part's split face, 0.05 of CA under it | 0.3 gap between the two faces when shut |
| Magnet bosses | R 2.4 round each pocket, 3.0 high (0.8 floor), 45° front end | |
| Fingernail notch | lid's −X lower edge, y −10 … −15.5, 0.85 deep, 1.2 high, then 45° | leaves 1.65 of the 2.5 wall |
| Switch lead | 4 × 28 AWG, twisted (Ø2 envelope), right-angle 4-pin PH pair under the lid board | see "Switch lead" |

## What it connects to
- **The hand (y = 0):** 4 × M3 screws (`WRIST_SCREWS`, at x ±23.5, z ±14.5) go from the bay through the bulkhead into four heat-set inserts in the hand frame. Two Ø3 × 10 dowels (`WRIST_DOWELS`, x ±10, z −16): 6 mm pressed into the frame, 4 mm in the collar's Ø3.2 hole (a locating fit). Five Ø2.2 tendon holes on the lines from each comb point to each wrist point (`COMB_TENDON_XZ`, `WRIST_TENDON_XZ`): the tendon does not bend at the bulkhead. A 27.5 × 6 opening at (x 0, z 16) lets the hand's 12-pin plug through (`WRIST_HARNESS_OPENING`).
- **The drive cartridge and the rest of the forearm (y = −47):** four countersunk M3 × 8 screws along X through the collar's side walls into inserts in two **tongues** of the future palmar tray (see "What the future tray must match").
- **The lid:** the hinge pin along the +X side and the magnets on the −X side. No screws.

## Design
- **Outside shape:** one ruled loft (straight-line blend) from the y = 0 section (62.5 × 43.3 mm, corner radius 10.82) to the y = −47 section (70.15 × 51.96, R 12.99), wall 2.5 mm. The bulkhead is solid over y 0 to −5. Behind it, everything above z = 2 belongs to the lid, except the collar's two knuckles, which stand above the split line on the +X side.
- **Wrist face:** the four Ø3.4 screw holes, the two Ø3.2 dowel holes, the five Ø2.2 tendon holes (each with a 0.4 mm chamfer on the bay side) and the harness opening all run along Y, so they print round. A 0.4 mm chamfer runs round the face's outer edge against the elephant foot. The hand frame has no such chamfer, so the first layer of the collar may stand about 0.2-0.4 mm proud at the joint.
- **Wrist screws:** M3 × 10 socket-head screws, each with an M3 washer (Ø7 × 0.5) under its head. They go 4.5 mm into the hand's 5 mm insert. The washer keeps the pressure under each head at or below 5 MPa up to about 147 N of preload (without it only 73 N). Tighten to "snug" (about 0.09 N·m).
- **Hand connector:** the hand's PHR-12 plug comes straight through the opening and mates with a 12-pin PH header on a 37 × 7.5 perfboard that stands across the bay at y −16.5. Two M2 self-tapping screws hold the board in two arms that grow from the bay face. Mated, the plug runs from y −9 to −15, which leaves 4 mm in front of it to pull it off. The hand's harness is a short straight run from the hand's slot to the plug (no clips).
- **Forearm harness:** soldered to the board's back, goes under the board, down the bay face between the middle and ring couplers in 2 open clips, along the floor in 2 clips and out of the back end (under the future cartridge).
- **The hinge (+X side):** three knuckles on one axis parallel to Y: C1 (collar, at the front), L1 (lid, in the middle) and C2 (collar, at the back, running out to the collar's end face). The knuckles' ends are 45° cones that nest into each other, so both parts print standing on end without support, and the bores run along Y, so they print round. The collar is cut back round L1 and the lid round C1 and C2. The axis sits 1.5 mm above the split line, so the lid's lower edge near the hinge turns up and inward as the lid opens and never digs into the collar's wall top.
- **The pin** goes in from the collar's back end face through C2 and L1 (running) and is pressed into C1 (snug, about 3.6 mm of grip), where it stops on a step: C1's tip has only a Ø1.5 hole, for pushing the pin out again. The snug fit in C1 holds it; it doesn't rely on the future drive cover, which will cover its end anyway. (The snug fit is in the front knuckle so that it can be drilled with the 2.0 drill through the rear knuckle's 2.2 hole.)
- **The stop:** a small ledge (the stop shelf) under the hinge on C2, outside the collar, 0.8 … 2.0 mm high. Its top is exactly the plane the lid's outer face reaches at 105°, so the lid's face lands flat on it. In the horizontal pose (back of the hand up) the lid is then 33° past top dead centre and stays open; in the stand pose (forearm vertical, hand up) gravity runs along the hinge, so nothing moves the lid either way.
- **The catch (−X side):** three magnet pairs in bosses on the inside of the walls, one boss in the collar below the split line and its twin in the lid above it. When shut, the lid's edges rest on the collar's wall tops and the bosses meet face to face; the magnets stop 0.15 short of each face, so plastic seats before magnet, and the magnets never touch. The pull: see check 8.
- **Fingernail notch:** a 0.85 mm groove in the lid's −X lower edge at y −10 … −15.5, just in front of the magnets. Put a fingernail in it and lift.
- **Mode switch and light:** a 26 × 14 perfboard under the lid's roof at y −21 … −35, held by 2 × M2 self-tapping screws into two rails. The switch is at (x −1, y −28) and the LED at (x 6, y −28). The board's two screw holes are at 3.0 mm from the thumb-side edge, 5.0 mm from the front edge (the edge toward the bulkhead) for the first, and 23.0 mm from the thumb-side edge (3.0 from the little-finger-side edge), 11.0 mm from the front edge (3.0 from the back edge) for the second; drill them there in the perfboard (the board is 26 × 14: its x runs across the forearm).
- **Switch lead:** a 4-pin PH pair on a right-angle header under the lid board (x 6 … 15, y −24 … −34, the plug lying flat with its wires out toward +X). Lid part: from the plug along the board's underside to the lid's +X wall, then down the wall to a tie point at (28.6, −12, 3.2), just above the split line. Free span: to a tie point on the collar's +X wall at (29.2, −19.5, 1.0), just below it. Collar part: up the +X wall at x 27.0 to z 14.5, then inward at z 17.3 behind the connector board (above the upper little-side wrist screw's key line) to its solder point on the board's back. The two tie points (hot glue or a stick-on cable clip) sit just in front of the hinge, close to its axis, so the free span between them changes length little as the lid opens. Routed along the +X wall, the lead stays out of ring's pull tab (which reaches z 10.5 and x 24.1) and out of the lid's lower inner edge, which swings 0.4 mm inward near the split line as the lid opens.
- **Extras:** engraved T I M R L labels on the bay face and a tick scale on the little-finger side wall's inner face to read the coupler positions: a short "open" tick at y −5.5 (the couplers' open stop, 0.5 behind the bay face), then a tick every 5 mm (y −10 … −30).

## How to print
**Both parts:** PETG, 0.4 mm nozzle, 0.2 mm layers, X1E. The walls are 2.5 mm, so 6 wall lines: they print solid (mass factor 1.0). The 5 mm bulkhead has 4 walls on each face and about 15 % infill between (mass factor 0.72). **No supports.**
- **Collar:** **standing on its wrist face** (`export/collar_print.stl` is already in that pose). The 0.4 mm chamfer round the bed edge is deliberate.
- **Lid:** **standing on its front edge** (`export/lid_print.stl`).
- **Holes to check or drill:**
  - **Hinge:** from the collar's back end face, drill C2 **Ø2.2** (running), then C1 **Ø2.0** (snug) with the 2.0 drill through C2's hole, stopping at the step (C1's tip has a Ø1.5 hole). Drill the lid's knuckle L1 **Ø2.2** on its own. Check that the lid swings freely on a Ø2 rod before pressing the pin in.
  - **Magnet pockets (6):** Ø3.2 teardrops, 2.2 deep: a Ø3 × 2 magnet must drop in and sit 0.15 below the face. Deburr the teardrop's point with a knife if the magnet catches.
  - The five Ø2.2 tendon holes: pass a tendon's crimped loop through each. If a loop binds, run a 2.2-2.4 mm drill through along the hole (unverified).
  - The two Ø3.2 dowel holes: they should slide over a Ø3 dowel with light resistance. Ream with a 3.2 mm drill if tight.
  - The four Ø3.4 wrist screw holes (vertical in the print, so round) and the four countersunk joint holes (horizontal teardrops): run an M3 screw through each. A 3.4 mm drill cleans them if needed.
  - The M2 pilots (Ø1.6): **don't drill**; the screw cuts its own thread.
- **No heat-set inserts in these parts.** The tray's four joint inserts are not part of this part.

## Bought parts (per forearm wrist end)
| Part | Number | Notes |
|---|---|---|
| M3 × 10 socket-head screws | 4 | wrist, from the bay |
| M3 flat washers Ø7 × 0.5 | 4 | under those heads |
| Ø3 × 10 dowels (steel) | 2 | wrist |
| **Ø2 × 20 steel dowel** (or 20 mm of a 14 G stainless spoke) | 1 | hinge pin |
| **Ø3 × 2 N35 disc magnets** | 6 | the catch; the same part as the thumb's |
| Thin CA glue | | magnets |
| M3 × 8 countersunk screws (ISO 10642) | 4 | joint to the tray (their 4 inserts belong to the tray) |
| M2 self-tapping screws | 4 | 2 for the connector board, 2 for the switch board; **length not final** (about M2 × 6, to be checked) |
| 12-pin JST PH header (2.0 mm pitch) and 37 × 7.5 perfboard | 1 | the hand's PHR-12 plug is counted with the hand |
| Forearm harness: 12 × 28 AWG wires | 1 | to the drive and battery boards; length set later |
| Sealed 6 × 6 tactile switch, overall height ≥ 8 mm | 1 | mode switch (D-017) |
| 3 mm bicolour LED, 26 × 14 perfboard | 1 | lid board |
| **4-pin JST PH pair, right-angle (side-entry) header** + 4 × 28 AWG lead | 1 | switch lead (see "Switch lead" for its length) |
| Hot glue or 2 stick-on cable clips | | the lead's two tie points |
| Couplers with pull-tab pins | 5 | `cad/coupler_v2` |
| Hex keys 2.5 mm and 2.0 mm | 1 each | wrist screws, joint screws |

(Not yet checked against `docs/Odin_Pro_V1_Parts_List.xlsx`.)

## Assembly order
1. **Magnets.** Stack two magnets so they attract; mark the top face of the stack. Glue one into a collar pocket with a drop of CA, marked face up, then press its partner into the lid pocket above it with the opposite face out (test: the loose magnet must pull toward the glued one). Do all three pairs the same way, so every pair attracts. Let the glue cure with the lid off.
2. **Hinge.** Lay the lid on the collar, line up the knuckles, and push the Ø2 × 20 pin in from the collar's back end face through C2 and L1, then press it into C1 until it stops on the step (its back end about 0.3 below the end face). Swing the lid through its full range: it must turn freely and rest on the stop at about 105°.
3. **Connector board.** Solder the PH header to the perfboard, solder the forearm harness to the board's back, and screw the board to its two arms (2 × M2) with the header facing the bulkhead. Lay the harness down the bay face between the middle and ring couplers' places and along the floor in the four open clips, and out of the back end.
4. **Lid board and lead.** Screw the lid board onto its rails (2 × M2). Solder the lead to the connector board's back, plug it into the lid board's right-angle pair, and fix it at its two tie points (hot glue or clips) with the lid shut, leaving the free span between the ties loose by the amount in check 11. Open and close the lid twice and watch that the lead doesn't snag.
5. **Dowels.** Press the two dowels 6 mm into the hand frame's holes (they rest in the collar's holes later).
6. **Loops through their holes.** Park the couplers at the open stop (the drive slackens the tendons). The hand's sheaths end flush with its wrist face; pass each tendon's crimped loop back through its own Ø2.2 hole (the labels T I M R L on the bay face show which). Thread the hand's 12-pin plug through the harness opening at the same time.
7. **Hand on.** Lid open. Offer the hand: dowels first, then 4 × M3 × 10 with a washer each, from the bay, snug (key swing: check 5).
8. **Plug.** Push the hand's plug onto the header (it ends at y −15, 4 mm from the bay face).
9. **Loops onto couplers.** Hook each loop into its coupler and push its pull-tab pin home (`cad/coupler_v2`: roll and tab side per digit).
10. **Lid.** Swing it shut; the magnets pull it down.

## Release (power off, hand gripping)
1. Put a fingernail in the notch on the thumb side of the lid and lift. The lid swings over to the little-finger side and rests on its stop. The switch lead stays connected.
2. Pull the couplers' tabs in the order index, ring, middle, little, thumb (`cad/coupler_v2`, "Release").
3. Afterwards: loops back in, pins home, close the lid, power up, home the drives.

## Removing the hand
1. Open the lid (no tools).
2. Park the couplers at the open stop (the lower wrist screws' key swing is only about 30°-50° with them anywhere else), or free them with their pull tabs.
3. Pull the hand's plug off the header along +Y by hand or tweezers (grip it top and bottom: the arms are 0.8 mm from its sides).
4. Undo the four wrist screws with a 2.5 mm key. Pull the hand straight off along +Y; the dowels slide out and the crimped loops pull back through their holes.

To take the lid off the collar (only to replace it): open it, push a straightened paper clip (Ø1 … 1.4) into the Ø1.5 hole in the tip of the front collar knuckle and push the pin out backward through the collar's end face (the tray must be off).

## Checks (CAD, 2026-11-27; every number is in `export/wrist_report.txt` and `cad/coupler_v2/export/bay_report.txt`)
| # | Check | Result |
|---|---|---|
| 1 | Validity and size | collar and lid are each one valid solid (24 423 and 10 524 mm³); no overlap; both fit the X1E in their print pose (collar 72.4 × 48.1 × 47.0, lid 71.0 × 25.2 × 41.7) |
| 2 | Joint against the real frame | the collar's outline matches the frame's wrist face to 0.011 mm; collar/frame overlap 0.0000 mm³; every screw, dowel and tendon hole lines up to ≤ 0.004 mm (limit 0.05); every tendon hole is exactly on its comb-to-wrist line (0.00°); the sheath ends sit fully on solid bulkhead face; every opening in the bulkhead face lies inside a hole of the frame at the same place |
| 3 | The real couplers (coupler_v2) against everything, open / mid / full travel, design roll ± 10° | smallest gaps: 1.14 to the collar behind the bay face (index at the open stop), 1.82 connector board, 2.55 forearm harness, 4.36 closed lid and its magnet boss, 4.60 lid board's plug, 5.87 switch lead; the hinge, pin and stop shelf are more than 9 mm away. The full grid (17 × 17 positions × 3 × 3 rolls, `bay_check.py`): pairs 0.68 / 0.99 / 0.94 (pulled), fixed parts ≥ 1.12 at rest, hinge and catch ≥ 1.16 (index's tab, pulled, to the lid's magnet boss), access 249 / 255: all as in coupler_v2's README |
| 4 | Plug path | plug 25.9 × 4.5 through the 27.5 × 6.0 opening: 0.80 / 0.75 mm per side; swept plug to the collar 0.750 mm (needs ≥ 0.5); unplug room 4.0 mm (needs 4.0, default); straight up from the plug a Ø6 path is free for 60 mm with the lid open |
| 5 | Tool lines, lid open | hex key swing: upper wrist screws 266° (thumb side) and 126° (little side, stopped by the open lid), lower 90° and 87° (needs ≥ 60°). With the couplers anywhere in their travel (their keep-out hulls, pulled or not, ± 10° roll) the lower screws have no free arc (thumb side) and 17° (little side): park the couplers at the open stop first (then 90° / 87°). Tray-joint screws: straight line out ≥ 120 mm; the +X head at y −42 passes 0.50 mm under the hinge's rear knuckle and stop shelf; key swing 193-360° |
| 6 | Walls (needs ≥ 1.6) | under 1.6 only round the magnets (accepted, see below): pocket skins to the outside 1.09, webs between pockets 0.86, boss round each pocket and pocket floors 0.80. The hinge: knuckles round the running bore 1.60 (by design); the lid knuckle's relief to the +X joint countersink 1.66; fingernail notch to the lid's inside 1.64. All earlier walls unchanged (connector-arm pilots and clip posts 1.60, joint countersinks to the wall top 1.69, rails 1.70) |
| 7 | Printability (augura) | collar: no supports (the 5 bed-edge chamfer faces as before); lid: no supports; findings below |
| 8 | Stresses (hand calculations, estimates) | as before for the sheath ends (4.56 MPa at a 40 N burst), bulkhead, wrist screws and joint. Switch press: 3 N onto the wall tops and the hinge pin. Magnet hold: 3 × 1.70 = **5.1 N** (4.0 … 6.9 N for a 0.1 … 0.5 mm gap), against ~0.2 N needed to stay shut and the 3-8 N aim for one finger. Stop shelf: ~1.3 N from the open lid's weight; about 2 N pushed at the open lid's free edge could break it (E) |
| 9 | Mass | collar 26.3 g + lid 13.2 g = **39.5 g** with fill factors (43.7 g solid), against the layout model's 42.9 g for the same length; pin and magnets add about 0.5 g |
| 10 | Lid swing, 0 … 105° in 5° steps | the lid with its board, switch, LED, plug and lead: 0 overlap with the collar, the hand frame (≥ 5.3 mm), the connector board, header, plug, harnesses, the collar part of the lead and the couplers' keep-out (≥ 6.85 mm once open; 0.80 shut, to the inflated keep-out: the real gap is 1.16, check 3) at every step. Running gap lid-to-collar 0.30 at the knuckles. Contact only at 105° on the stop shelf (0.0009 mm³ touch; 0.26 mm³ at 105.5°). The open lid is 11.6 mm or more from every access path. The barrels stand at most **2.98 mm** proud (front collar knuckle), the stop shelf 2.71 |
| 11 | Switch lead | free span between the tie points 7.8 mm shut; opened, it bends over the collar's inner wall-top edge and the lid's inner lower edge: at most 13.7 mm (+5.9) at 105°. **Cut the span 17 mm between the ties.** Lead to the coupler keep-out ≥ 2.93 (collar part 4.61; bay_check: ring's nearest fixed part stays the harness at 2.57); to the hinge ≥ 1.22 |

## Printability (check 7, augura, in the print poses)
- **Collar** (standing on its wrist face): no supports.
  - 5 "overhang" warnings at the very bottom: the 0.4 mm elephant-foot chamfer round the bed edge at 39-45°. It is two layers tall, by design.
  - Bridges (0.4-0.9 mm, teardrop caps, tick-scale grooves, the magnet pockets' caps): fine.
  - **0.05 mm "smallest vertical feature":** the hinge bore's step from Ø2.2 to Ø2.0 at the back of C1 (print height 30.25) next to the tick scale's y −30 groove cap (30.3). Two unrelated flat faces at almost the same height: the slicer puts them in the same layer. Harmless. (The tick-scale top at 10.3 and the connector arms' pilot ends at 10.5 are 0.2 apart, as before.)
  - **"Thin wall 0.00 mm":** found by cropping in the rear knuckle and stop shelf. The shelf's outer edge tapers to nothing where its 105° top plane comes down to its 0.8 mm floor; the slicer drops the last few tenths of a millimetre. The lid lands on the shelf nearer the axis. If wanted, trim the shelf where it is under 0.6 mm thick (a small change in `stop_shelf()`, not done).
  - **0.47 mm thin spot:** in a crop holding only the magnet bosses: the teardrop pockets' points against the boss edges. Non-structural, glued.
- **Lid** (standing on its front edge): no supports.
  - Bridges (switch and LED hole caps, the magnet pockets' caps, a 0.1 mm² facet at the notch's run-out): fine.
  - **0.025 mm "smallest vertical feature":** the fingernail notch's tapered back end (its last 0.05 mm of depth) at print height 11.475 next to a flat at 11.5. Harmless.
  - **0.47 mm thin spot:** the magnet pockets, as in the collar.

## Accepted exceptions
1. **Elephant-foot chamfer warnings** (5 faces at the bed edge): deliberate; two layers tall.
2. **Walls of exactly 1.60 mm** at the connector arms' M2 pilots, the harness clip posts and round the hinge's running bores: at the limit, by design.
3. **Round the magnets, walls under 1.6** (skins 1.09, webs 0.86, floors and boss rims 0.80): non-structural, the magnets are glued, and the magnet pull is small (≈ 1.7 N a pair). The brief allows it.
4. **Unplug room 4.0 mm = the 4.0 needed:** zero margin, on default sizes. Check on a real PH pair.
5. **Lower wrist screws, key swing with the couplers anywhere in their travel (none / 17°, under the 60° aim):** service rule: park the couplers at the open stop first (90° / 87°).
6. **Connector arms 0.80 mm from the mated plug:** too tight to pinch it from the sides; grip it top and bottom.
7. **Sheath end bearing 4.56 MPa at the 40 N burst** (limit 5 MPa sustained): short peak only; cut the sheath ends flush with the hand's face.
8. **The hinge axis is 1.5 mm above the split line** (the brief asked for ≈ 2): see "Sizes".
9. **The stop shelf's thin outer edge and its strength** (about 2 N at the open lid's edge): see "What is unverified".
10. **The +X tray-joint screw's head passes 0.50 mm under the hinge** (y −42): enough for the head, not for fat fingers; use the key.

## What the future forearm tray and drive cover must match
These values are in `params/odin_params.py` ("forearm wrist end, Phase 3"):
- **Joint screws** `COLLAR_JOINT_SCREWS = ((−42.0, −2.7), (−35.8, −8.5))`: (y, z), one each side (x = ±). They are M3 × 8 countersunk screws (`COLLAR_JOINT_SCREW`) along X through the collar's side walls, 4.35 mm into an M3 × 5 insert in each tongue. The two rims are staggered in y so that 1.6 mm stays between them, under the wall top (z 2) and in front of the end face. On the +X side the head passes under the hinge's rear knuckle and stop shelf (check 5).
- **Tongues** `TRAY_TONGUE = dict(y=(−32.0, −47.0), z=(−12.0, 1.0), t=6.0, gap=0.15)`: the tray carries two plates, one on each side, reaching forward into the collar along its side walls. Each is 6 mm thick, sits `CSK_PAD` (1.0) + gap (0.15) in from the collar wall's inner surface and spans z −12 … +1; its inserts line up with the screws above. The collar's inner pad (45° front end) covers the same area. The rear collar knuckle stays above z 1.4 where it is inside the wall line, clear of the +X tongue.
- **End section:** the tray starts from the y = −47 section of the loft (70.15 × 51.96 mm, corner radius 12.99, wall 2.5). The collar's end face bears on the tray's front face, so it must be flat and square. The hinge pin's end is in that face at (x 33.2, z 3.5), 0.3 below it, and the rear knuckle and stop shelf stand outside the section there on +X (up to x 35.9 and 37.3): the tray and cover must leave them room.
- **Drive cover:** the lid's back edge is at y −47 and swings about the hinge axis. The future drive cover's front face must stay at y ≤ −47.3 (`WRIST_BAY_END − LID_FRONT_GAP`) wherever the lid's section passes as it opens, or keep a running gap of at least 0.3 to the lid's back face (params note under `LID_MAGNETS`).
- **Bay clearances at the back:** the couplers' stack runs to y −43 at full travel; the forearm harness leaves the bay's back end on the floor, about 8 mm wide and 1.5 mm thick (x −2.7 … +5.3), under the future cartridge.
- **Layout model values** (`cad/forearm_layout_v0`): the drive cartridge's plates reach x ±29.55 over z ±17 and its rails sit at z ±17 … 19, which is why the joint screws go along X rather than along −Y.

## What is unverified
- **Nothing has been printed.** Every hole size is a default (`SCREW_CLEAR`, `SCREW_PILOT`, `DOWEL_HOLE`, the hinge's snug Ø2.0 / running Ø2.2, the magnet pockets' Ø3.2) until the coupon rows F and G are measured.
- **The hinge pin's snug fit** in C1 (about 3.6 mm of grip) is what keeps the pin in. If the printed hole comes out loose, add a drop of thin CA at the pin's back end (then the lid can only come off by drilling the pin out).
- **The magnet pull** is an estimate (`research/calcs/magnet_pull.py`, ±20 %), and so is the gap: 0.3 mm nominal, 0.1 … 0.5 with print and glue tolerances, giving about 4.0 … 6.9 N for the three pairs. Test it on the first print with a spring scale at the notch (it becomes a bench test in job R3). Glue the magnets with the right poles facing, or the lid will push itself open.
- **The stop shelf is small** (about 1.2 mm thick, close to the hinge). It holds the open lid's weight with a big margin, but a push on the open lid's free edge of about 2 N (estimate) could break it. Don't force the open lid further. If it breaks on the bench, the options are a thicker shelf that stands out further than 3 mm, or moving the +X joint screw so the shelf can go lower.
- **The lid's yaw:** a single 5 mm lid knuckle on a 0.2 mm running fit lets the open lid twist up to about 2° about a vertical axis; when shut, the magnets and the wall tops hold it. Its front edge, 0.3 mm from the bulkhead, may brush the bulkhead as it closes. Watch it on the first print; a tighter pin hole (Ø2.1) or a locating pip next to the magnets would fix it.
- **The switch lead's routing and tie points** are a first plan (DEFAULT): the lead's size (Ø2 envelope), the right-angle 4-pin PH pair's size, and the hot-glue ties. Check its length on the real parts and that nothing snags over the swing.
- **All other bought-part sizes are defaults:** the PHR-12 plug and PH header (25.9 × 4.5 × 6.0 and the header's length), the switch (6 × 6 × 3.5, 8 mm overall), the LED (Ø3), the perfboards and the forearm harness bundle (12 × 28 AWG folded to 8 × 1.5). Caliper the real parts. The 4.0 mm unplug room is a guess; test it on a real PH pair.
- **The crimped loops passing through Ø2.2 holes:** the loop size is not measured; the holes may need drilling to 2.4.
- **L-key sizes** (2.5 mm: long leg 56, short leg 18; 2.0 mm: 50 and 16) are from memory of ISO 2936; measure the real keys.
- **Hand-calculation stresses** and the **insert pull-out** (400-1000 N) are estimates from the literature.
- **Mass** uses estimated fill factors (0.72 for the bulkhead, 1.0 for the walls); the real printed weights will differ.
- **The coupler keep-out** errs up to 0.4 mm on the large side, so the lid-swing gaps to it are on the safe side; the couplers' roll is not held (coupler_v2, U30): the clearances assume ± 10°.
- **The thumb and fingers are not in this model** (the frame alone stands for the hand), so the tool-line checks do not include them.
- **The Fusion copies** of the exported parts have not been refreshed.

## Files
| File | What |
|---|---|
| `forearm_wrist_v1.py` | The script. Run: `uv run --no-project --python 3.12 --with build123d python cad/forearm_wrist_v1/forearm_wrist_v1.py [--full] [--print-step]` (without `--full` about 3.5 min: build, exports, checks 1-4 with the real couplers; `--full` adds checks 10, 11, 5, 6, 8 and 9, about 15 min in all; `--print-step` also writes the print-pose STEPs that augura needs, which are not kept in git). Checks 5, 10 and 11 read `cad/coupler_v2/export/bay_keepout.step` (gitignored: `bay_check.py --keepout` rebuilds it). Importing the script builds nothing; other scripts use `hinge_parts()`, `rotate_lid()`, `lead_points()` and the envelopes. It reads every shared size from `params/odin_params.py`. |
| `export/collar.step`, `lid.step` | The two parts in the hand frame (lid shut). |
| `export/collar_print.stl`, `lid_print.stl` | The two parts in their print poses (collar on its wrist face, lid on its front edge). |
| `export/envelopes.step` | Stand-ins for the bought parts (connector, harnesses, lid board, switch lead), the real couplers at the open stop, the magnets and the hinge pin (display and checks only). |
| `export/assembly_with_hand.step` | Collar + lid + the real hand frame + envelopes. |
| `export/wrist_report.txt` | Every check, with numbers. |
| `renders/` | Current: `lid_shut_hinge_side`, `lid_open_with_couplers`, `release_view_from_above`, `collar_wrist_face`, `section_tendon_hole_sheath`. Older pictures of the screwed lid (`collar_bay_side`, `hand_frame_on_collar_lid_on`, `lid_off_envelopes_lkey`, `collar_print_pose`, `lid_print_pose`) are out of date; Document 1 still uses two of them until it is updated. |
