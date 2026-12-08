# Forearm wrist end v1: the collar and the lid

**Provisional (Phase 3).** The wrist end of the forearm, as two printed PETG parts: the **collar** (the wall the hand bolts to, plus the floor and side walls of the service bay behind it) and the **lid** (the bay's top half-shell). Every check was run on the computer with the real hand frame. Nothing has been printed yet. The last full run passed every check as written.

| Collar, bay side | Collar, wrist face (the hand's side) | Hand frame bolted on, lid on |
|---|---|---|
| ![bay](renders/collar_bay_side.png) | ![face](renders/collar_wrist_face.png) | ![mated](renders/hand_frame_on_collar_lid_on.png) |

| Lid off, with the five real couplers at the open stop, the connector and the harness | Section through a tendon hole with the sheath end | Collar in its print pose | Lid in its print pose (seen from inside) |
|---|---|---|---|
| ![lid off](renders/lid_off_real_couplers.png) | ![section](renders/section_tendon_hole_sheath.png) | ![collar print](renders/collar_print_pose.png) | ![lid print](renders/lid_print_pose.png) |

(In the lid-off picture, seen from behind and above, the green parts are the real couplers (`cad/coupler_v2`) and the red blocks are simple stand-ins for the bought parts: the connector board and header across the bay, and the harness strip down the bay face and along the floor. Pictures of index's key push-out are in `cad/coupler_v2/README.md`. In the section picture, left to right: the hand frame with its tunnel (pink), the PTFE sheath (green) and the collar's bulkhead (pale blue) with the 0.4 mm chamfer on the bay side of the hole. The pictures' colours are assigned by the renderer and may differ if you redo them.)

## Progress log (for resuming)
- **Fix (2026-12-08):** two features were built in the wrong place. Each was a flat outline mirrored to the other side and extruded along its own normal, which points the other way for the mirrored copy (rule 48). Both now extrude upward (`dir=(0, 0, 1)`). Found while rebuilding the collar in Fusion (`study/real_history/forearm_wrist_v1`).
  - **The thumb-side joint pad** sat at z −25 … −12 instead of −12 … 1, so the two thumb-side joint countersinks had no pad behind them (rule 41). It now matches the little-finger side.
  - **The little-finger-side bay-face clip lips** sat under their posts, joined by a 0.05 mm strip, so they would have printed loose. They now sit beside the posts like the thumb side's.
  - `--full` re-run: every check passes as before. The only changes are the collar's volume (25 196 mm³, +121), its mass (27.3 g; collar + lid 40.9 g) and the joint end face (304 mm², 0.66 MPa). `cad/coupler_v2`'s bay check had the same mistake in its tray tongue; it was fixed and re-run there.
- **Job L1 (2026-11-28), done:** the hand frame now has the same 0.4 mm elephant-foot chamfer on its wrist face (`EF_CHAMFER`, now in `params/` for both parts). The collar's chamfer was rebuilt as an exact cut: OCC's chamfer had come out 0.09–0.53 mm deep round the outline. The collar is 25 075 mm³ (−4). Check 2 now compares the two parts' outlines at the joint line, inside their chamfers: 0.020 mm. Its openings test leaves the chamfer ring out. `--full` re-run: everything else is unchanged, apart from 17.3 mm (was 17.0) handle clearance at the lid screws. Augura on the new collar: 21 findings (see "Printability").
- **Job R2b (2026-11-27), done:** the screwed lid with the pull-tab couplers. Brief: `notes/briefs/2026-11-26_mechanical-release.md` §8.
  - **The clash:** index's outward pull tab ran through the collar's thumb-side lid-screw tab (1.8 mm deep at rest, 4.8 pulled, from the open stop to about 10 mm of travel). No small change to the tab could fix it: over y −5 … −40 index filled the whole band the tab needs.
  - **The fix (Ahaan's choice): index has no pull tab.** It keeps coupler_v2's body and roll with a flush Ø2 × 4 pin (as coupler_v1), pushed out with a 1.5 mm hex key from the thumb side. The other four keep their tabs. The lid, its 2 screws and both tabs are unchanged; so are the collar and the tray joint.
  - **Check 3 now uses the real couplers** (`check_real_couplers()`, OCC): ≥ 1.14 at rest, index 4.52 from the thumb-side lid tab. Check 5 uses them too (the lower wrist screws), and its coupler-pin part now points to `cad/coupler_v2/bay_check.py` (access for the 4 tabs, the key for index). The exports carry the real couplers at the open stop instead of the Ø4 rods.
  - **Index's key works from 5 mm of its travel on, not at the open stop** (its pin then lines up with the lid screw). Planned removal needs index parked at about 7 mm: a decision for the main session (`cad/coupler_v2/README.md`, "Needs a decision").
  - `--full` re-run (7.6 min): every check passes. The collar and lid didn't change, so walls, mass and printability are as before (augura not re-run).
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
- The **lid** closes the top half of the bay. It carries the mode switch and a small light, and two screws hold it on.
- To free the fingers (for example if the power dies while the hand grips), take the lid off. Four couplers have a small pull tab: hook it and pull 3 mm. Index's coupler has a plain pin instead: push it 3 mm with a 1.5 mm Allen key from the thumb side.

Both pieces print **standing on end**, so they need no support material. The computer checks include fitting against the real hand frame (the holes line up to within 0.004 mm), the plug and tendon paths, the room for a hex key at every screw, wall thickness (nothing under 1.6 mm), the stresses and the mass (about 41 g for both).

## Terms
- **Bulkhead:** the 5 mm plate at the wrist that the hand bolts to. **Wrist face:** its front side, against the hand. **Bay face:** its back side, inside the bay.
- **Service bay:** the open space behind the bulkhead (47 mm long) where the tendons hook to the couplers and the plug connects.
- **Collar, lid:** the two printed parts. The lid sits on the collar's side-wall tops, which are at height z = 2 (the **split line**, `FOREARM_SPLIT_Z`).
- **Tendon, sheath, crimped loop:** a tendon is the thin cord that pulls a finger. A sheath is the 2 × 4 mm PTFE tube it slides in (like a bicycle brake cable). The tendon's end is a small metal sleeve pressed round a loop (**crimped**), which hooks onto its coupler. The sheath ends against the hand's wrist face, and its end bears on the bulkhead's front face round the tendon hole.
- **Coupler, comb:** the coupler is the small printed sliding clevis (fork) with a Ø2 steel pin through both tendon loops (`cad/coupler_v2`). On four digits the pin carries a **pull tab** (a small plate with a ring hole); index has a plain flush pin. The comb is the row of five tendon points at the back of the bay (y −47) where the drive cartridge will later take over.
- **Hand frame, dowel, heat-set insert, countersunk screw, self-tapping screw:** the hand frame is the printed palm. A dowel is a smooth steel pin that fixes the position of two parts. A heat-set insert is a small brass thread pushed into a printed hole with a hot soldering iron. A countersunk screw has a cone-shaped head that sits flush with the surface. A self-tapping screw cuts its own thread into a plain pilot hole.
- **Tab, rail, pad, tongue:** a **tab** is a block inside the collar's side wall that holds a lid-screw insert. The **rails** are two blocks under the lid's roof that carry the switch board. A **pad** is a thickening on the inside of a wall under a countersunk screw so that enough plastic is left under the cone (1.0 mm, `CSK_PAD`). A **tongue** is a plate on the future tray that slides into the collar to carry the joint's inserts.
- **Harness, header, plug, perfboard:** a harness is a bundle of thin wires. The hand's 12-pin plug (JST PHR-12) mates with a 12-pin JST PH header, which is soldered on a small piece of perfboard (a board with a grid of holes).
- **Hex key / L-key:** the L-shaped Allen key (2.5 mm for the wrist screws, 2.0 mm for the countersunk screws).
- **Teardrop hole:** a round hole with a pointed top (45°) so that it can print lying on its side without support. **Elephant foot:** the first layer squashes outward; a 0.4 mm chamfer on the bed edge counters it.
- **Print pose:** how the part stands on the printer's bed. **Bridge:** printing across a short gap with nothing below it; fine up to a few millimetres.
- **PETG, X1E:** the plastic and the printer (Bambu X1E, 256 mm cube) used for all structural parts. **Augura:** the printability checker used in the CAD session (`analyze_printability`).
- **Coordinates:** the hand frame (+X toward the little finger, +Y toward the fingers, +Z toward the back of the hand). The wrist face is at y = 0 and the bay runs from y = −5 to y = −47. The thumb side is −X.

## What it connects to
- **The hand (y = 0):** 4 × M3 screws (`WRIST_SCREWS`, at x ±23.5, z ±14.5) go from the bay through the bulkhead into four heat-set inserts in the hand frame. Two Ø3 × 10 dowels (`WRIST_DOWELS`, x ±10, z −16): 6 mm pressed into the frame, 4 mm in the collar's Ø3.2 hole (a locating fit). Five Ø2.2 tendon holes on the lines from each comb point to each wrist point (`COMB_TENDON_XZ`, `WRIST_TENDON_XZ`): the tendon does not bend at the bulkhead. A 27.5 × 6 opening at (x 0, z 16) lets the hand's 12-pin plug through (`WRIST_HARNESS_OPENING`).
- **The drive cartridge and the rest of the forearm (y = −47):** four countersunk M3 × 8 screws along X through the collar's side walls into inserts in two **tongues** of the future palmar tray (see "What the future tray must match").
- **The lid:** 2 × M3 × 8 countersunk screws along X through its side walls at y −13, z 6.9 into two inserts in the collar's tabs.

## Design
- **Outside shape:** one ruled loft (straight-line blend) from the y = 0 section (62.5 × 43.3 mm, corner radius 10.82) to the y = −47 section (70.15 × 51.96, R 12.99), wall 2.5 mm. The bulkhead is solid over y 0 to −5. Behind it, everything above z = 2 belongs to the lid.
- **Wrist face:** the four Ø3.4 screw holes, the two Ø3.2 dowel holes, the five Ø2.2 tendon holes (each with a 0.4 mm chamfer on the bay side) and the harness opening all run along Y, so they print round. A 0.4 mm chamfer runs round the face's outer edge against the elephant foot (`EF_CHAMFER`). The hand frame's wrist face has the same chamfer, so the two edges meet and the joint shows a small, even V-groove.
- **Wrist screws:** M3 × 10 socket-head screws, each with an M3 washer (Ø7 × 0.5) under its head. They go 4.5 mm into the hand's 5 mm insert. The washer keeps the pressure under each head at or below 5 MPa up to about 147 N of preload (without it only 73 N). Tighten to "snug" (about 0.09 N·m).
- **Hand connector:** the hand's PHR-12 plug comes straight through the opening and mates with a 12-pin PH header on a 37 × 7.5 perfboard that stands across the bay at y −16.5. Two M2 self-tapping screws hold the board in two arms that grow from the bay face. Mated, the plug runs from y −9 to −15, which leaves 4 mm in front of it to pull it off. The hand's harness is a short straight run from the hand's slot to the plug (no clips).
- **Forearm harness:** soldered to the board's back, goes under the board, down the bay face between the middle and ring couplers in 2 open clips, along the floor in 2 clips and out of the back end (under the future cartridge).
- **Lid fixing:** one pair of screws holds the whole lid. The lid's edges rest on the collar's wall tops, so lifting its back edge would push the front edge down into them, and pressing the switch only pushes the lid onto them.
- **Mode switch and light:** a 26 × 14 perfboard under the lid's roof at y −21 … −35, held by 2 × M2 self-tapping screws into two rails. The switch is at (x −1, y −28) and the LED at (x 6, y −28). The board's two screw holes are at 3.0 mm from the thumb-side edge, 5.0 mm from the front edge (the edge toward the bulkhead) for the first, and 23.0 mm from the thumb-side edge (3.0 from the little-finger-side edge), 11.0 mm from the front edge (3.0 from the back edge) for the second; drill them there in the perfboard (the board is 26 × 14: its x runs across the forearm). A 4-pin PH pair under the board takes the switch lead. A flying lead runs from the connector board, so the lid comes off after you unplug that lead.
- **Extras:** engraved T I M R L labels on the bay face and a 5 mm tick scale on the little-finger side wall (y −10 … −30) to read the coupler positions.

## How to print
**Both parts:** PETG, 0.4 mm nozzle, 0.2 mm layers, X1E. The walls are 2.5 mm, so 6 wall lines: they print solid (mass factor 1.0). The 5 mm bulkhead has 4 walls on each face and about 15 % infill between (mass factor 0.72). **No supports.**
- **Collar:** **standing on its wrist face** (`export/collar_print.stl` is already in that pose: 70.1 × 48.1 mm on the bed, 47.0 mm tall). The 0.4 mm chamfer round the bed edge is deliberate.
- **Lid:** **standing on its front edge** (`export/lid_print.stl`: 70.1 × 24.0 on the bed, 42.0 mm tall).
- **Heat-set inserts (2 in the collar):** two M3 × 5 inserts in the lid tabs (the holes are Ø4.0, default until coupon row G, and go right through the 6 mm tab; they lie on their sides, so they are teardrops). Press each insert in from the bay side until its end is flush with the tab's outer face (the side the screw arrives from), then check that it grips. The tray's four joint inserts are not part of this part.
- **Holes to check or drill:**
  - The five Ø2.2 tendon holes: pass a tendon's crimped loop through each. If a loop binds, run a 2.2-2.4 mm drill through along the hole (unverified).
  - The two Ø3.2 dowel holes: they should slide over a Ø3 dowel with light resistance. Ream with a 3.2 mm drill if tight.
  - The four Ø3.4 wrist screw holes (vertical in the print, so round) and the six countersunk holes of the lid and the joint (horizontal teardrops): run an M3 screw through each. A 3.4 mm drill cleans them if needed.
  - The M2 pilots (Ø1.6): **don't drill**; the screw cuts its own thread.
- **Nothing else needs tapping.**

## Bought parts (per forearm wrist end)
| Part | Number | Notes |
|---|---|---|
| M3 × 10 socket-head screws | 4 | wrist, from the bay |
| M3 flat washers Ø7 × 0.5 | 4 | under those heads |
| Ø3 × 10 dowels (steel) | 2 | wrist |
| M3 × 5 heat-set inserts | 2 | lid tabs (the hand's own 4 are counted with the hand) |
| M3 × 8 countersunk screws (ISO 10642) | 2 | lid |
| M3 × 8 countersunk screws (ISO 10642) | 4 | joint to the tray (their 4 inserts belong to the tray) |
| M2 self-tapping screws | 4 | 2 for the connector board, 2 for the switch board; **length not final** (about M2 × 6, to be checked) |
| 12-pin JST PH header (2.0 mm pitch) and 37 × 7.5 perfboard | 1 | the hand's PHR-12 plug is counted with the hand |
| Forearm harness: 12 × 28 AWG wires | 1 | to the drive and battery boards; length set later |
| Sealed 6 × 6 tactile switch, overall height ≥ 8 mm | 1 | mode switch (D-017) |
| 3 mm bicolour LED, 26 × 14 perfboard, 4-pin PH pair with lead | 1 | lid board |
| Couplers: printed clevis (`cad/coupler_v2`) | 5 | 4 with a Ø2 × 6 pin and a printed pull tab (thumb, middle, ring, little); index with a plain Ø2 × 4 pin |
| Hex keys 2.5 mm, 2.0 mm and 1.5 mm | 1 each | wrist screws; lid and joint screws; index's coupler pin |

(Not yet checked against `docs/Odin_Pro_V1_Parts_List.xlsx`.)

## Assembly order
1. **Inserts.** Press the two M3 inserts into the lid tabs. Test-fit the lid and its two countersunk screws on the bare collar.
2. **Connector board.** Solder the PH header to the perfboard, solder the forearm harness to the board's back, and screw the board to its two arms (2 × M2) with the header facing the bulkhead. Lay the harness down the bay face between the middle and ring couplers' places and along the floor in the four open clips, and out of the back end.
3. **Dowels.** Press the two dowels 6 mm into the hand frame's holes (they rest in the collar's holes later).
4. **Loops through their holes.** Park the couplers at the open stop (the drive slackens the tendons). The hand's sheaths end flush with its wrist face; pass each tendon's crimped loop back through its own Ø2.2 hole (the labels T I M R L on the bay face show which). Thread the hand's 12-pin plug through the harness opening at the same time.
5. **Hand on.** Offer the hand: dowels first, then 4 × M3 × 10 with a washer each, from the bay, snug. The upper screws have a free key swing of 266°, the lower ones 99° (key straight up is free).
6. **Plug.** Push the hand's plug onto the header (it ends at y −15, 4 mm from the bay face).
7. **Loops onto couplers.** Drop both loops into each coupler's slot (open on top) at its design roll and slide the pin in (`cad/coupler_v2`, "Assembly"): the four tabbed pins from their tab side until the tab meets the body, index's flush Ø2 × 4 pin from the little-finger side (+X) until it is flush both sides.
8. **Lid.** Plug the switch lead (4-pin PH) from the connector board into the lid's board, lay the lid on the wall tops and fit 2 × M3 × 8 countersunk screws from the outside.

## Removing the hand
1. **Park.** With the hand powered, put the digits at the open stop and index at its service position, about 7 mm of tendon travel (about a quarter closed). Then power off. The key can't reach index's pin at the open stop, where the pin lines up with the lid screw; it works from 5 mm of travel on. The firmware has no service position yet: a decision for the main session (`cad/coupler_v2/README.md`).
2. **Lid off.** Take out the two lid screws (2.0 mm key), lift the lid a little, unplug the switch lead (4-pin PH) from the lid's board, and lift the lid off.
3. **Couplers out, in the order index, ring, middle, little, thumb** (`cad/coupler_v2`, "Release"):
   - index: the 1.5 mm key's short leg into the pin hole from the thumb side, behind the lid-screw tab, with the long leg leaning up and out over the side wall; push the pin 3 mm toward the little finger;
   - the other four: hook the pull tab's ring and pull it 3 mm along the pin;
   - lift each coupler out (its pin stays in it).
4. **Plug.** Pull the hand's plug off the header along +Y by hand or tweezers (grip it top and bottom: the arms are 0.8 mm from its sides).
5. **Wrist screws.** Undo the four wrist screws with a 2.5 mm key: the lower ones have a 99° swing with the couplers out (31°–32° with couplers left in the bay away from the open stop). Pull the hand straight off along +Y; the dowels slide out and the crimped loops pull back through their holes.

**Emergency release** (power lost while the hand grips): steps 2 and 3 only. A gripping index is normally closed more than 5 mm, so the key reaches it. If it isn't, that finger is nearly open anyway; free the other four.

## Checks (CAD, 2026-11-25, checks 3 and 5 redone 2026-11-27; every number is in `export/wrist_report.txt`)
| # | Check | Result |
|---|---|---|
| 1 | Validity and size | collar and lid are each one valid solid (25 079 and 10 875 mm³); no overlap; both fit the X1E in their print pose (collar 70.1 × 48.1 × 47.0, lid 70.1 × 24.0 × 42.0) |
| 2 | Joint against the real frame | the two outlines meet at the joint line to 0.020 mm (both chamfered 0.4 mm; the frame's face is inset 0.387–0.392 from the nominal section at y 0.01); collar/frame overlap 0.0000 mm³; every screw, dowel and tendon hole lines up to ≤ 0.004 mm (limit 0.05); every tendon hole is exactly on its comb-to-wrist line (0.00°); the sheath ends sit fully on solid bulkhead face (0.0000 mm² off); every opening in the bulkhead face lies inside a hole of the frame at the same place |
| 3 | The real couplers (`cad/coupler_v2`) against everything | Open stop, mid and full travel, design roll ±10°, at rest and pulled (index: pin pushed out); OCC. **At rest (need ≥ 1.0):** 1.14 collar (index to the connector arm), 1.82 connector board, 2.55 forearm harness (middle), 3.50 header, 3.74 plug, 4.52 thumb-side lid-screw tab (index), 4.87 little-side lid tab (ring); the lid, its pads and the switch board ≥ 6. **Pulled (aim ≥ 0.3):** 0.49 harness (thumb's tab), 2.36 little-side lid tab (ring), 2.87 plug (index's pushed pin). Pairs on this coarse grid ≥ 0.93; `bay_check.py`'s 17 × 17 grid gives 0.68 (index/middle). The crimp's 0.5 to the bay face at the open stop is by design |
| 4 | Plug path | plug 25.9 × 4.5 through the 27.5 × 6.0 opening: 0.80 / 0.75 mm per side; swept plug to the collar 0.750 mm (needs ≥ 0.5); unplug room 4.0 mm (needs 4.0, default) |
| 5 | Tool lines | hex key swing: upper wrist screws 266°, lower 99° (needs ≥ 60°), also with the real couplers parked at the open stop. With them anywhere in their travel the lower screws' arc is 31° (thumb side, stopped by index) and 32° (little side, by ring), so take the couplers out first. Lid and joint screws: straight line out ≥ 120 mm and 360° of key swing. Coupler pins: in `cad/coupler_v2/bay_check.py`: the four pull tabs' rings reachable at 199 of 204 positions; index's 1.5 mm key works from 5 mm of travel on, not at the open stop |
| 6 | Walls (needs ≥ 1.6) | **0 under 1.6.** Smallest: 1.600 connector-arm pilots, lid-screw insert holes to the tab top, harness clip posts (by design); 1.69 joint countersinks to the wall top; 1.70 insert holes to the tab's back edge, both rails' pilots to the rail sides; 1.73 joint countersink to the back end face. Both rails stand where designed and both pilots are inside solid rail (100 % of a ring round each); the pilots are 2.53 and 3.20 mm from their rail's ends and 2.23 and 2.78 mm under the lid's outside. Bulkhead holes among themselves: 2.65 (harness opening to the outside), 3.94 (index tendon hole to the opening); sheath ends to neighbours: 3.48 smallest |
| 7 | Printability (augura) | collar: no supports; 21 findings, all explained below; lid: no supports; 6 findings, all explained below (see "Printability") |
| 8 | Stresses (hand calculations, estimates) | sheath end on the bulkhead 4.56 MPa at a 40 N burst, 1.14 MPa holding (limit 5); bulkhead above the split with the lid off 1.54 MPa (4.6 at the sharp corner); wrist screws 15 N each (18 N with the hand's weight), bound 52 N, insert pull-out margin ≥ 8; joint compression 0.66 MPa; mode-switch press 1.5 N on each M2 screw |
| 9 | Mass | collar 27.3 g + lid 13.6 g = **40.9 g** with fill factors (45.1 g solid), against the layout model's 42.9 g for the same length |

## Printability (check 7, augura, in the print poses)
- **Collar** (standing on its wrist face; re-run 2026-11-28 after the chamfer was rebuilt): 21 findings, none needs support.
  - 8 "overhang" warnings at the very bottom: the 0.4 mm elephant-foot chamfer round the bed edge, at 42.2-42.8° on its 4 sides and 4 corners (the loft's 4.6° flare makes it a little flatter than 45°). It is two layers tall, by design.
  - 11 bridges (flat ceilings 0.4-1.1 mm wide: teardrop and tick-scale caps): fine.
  - **0.10 mm thin spot:** the engraved letters **M and R** on the bay face. They are cut 0.4 mm deep; where two strokes meet at a sharp angle they leave a thin wedge of plastic standing between them (edge angles 19° and 34° in the M, 34° in the R). Cosmetic: nothing carries load there. Found by cropping: the M alone and the R alone each show 0.10, the tendon holes alone show none, and with the five letter recesses filled in a test copy the collar's value goes from 0.10 to 0.40 mm. The countersinks and the tendon holes are not involved (the sharpest edge anywhere else is 45°). The 0.40 left is the 45° lips of the harness clips.
  - **0.2 mm "smallest vertical feature":** two unrelated flat faces 0.2 mm apart in print height: the top of the tick scale's y −10 groove (print height 10.3) and the blind end of the connector arms' M2 pilots (print height 10.5). The slicer puts them in neighbouring layers; 0.2 mm is the planned layer height anyway.
- **Lid** (standing on its front edge): 6 findings (4 bridges, 2 warnings), none needs support. The flat ceilings are teardrop caps (0.8-1.1 mm spans) that bridge.
  - **0.45 mm "smallest vertical feature":** the bottoms of the round switch hole (print height 21.00) and the LED hole (21.45); their radii differ by 0.45. Harmless.
  - **0.39 mm thin spot** (accepted, see below): not the rails and not the screw holes: it is still there with both in their final places. It shows up only in a crop holding both the switch hole and the LED hole (a crop with either alone loses it, as it does the 0.45 above). A ray scan puts the thinnest samples (0.45 mm) on the switch hole's 45° flanks next to the cap corners, where the flank meets the roof's slightly sloped inner surface; augura's 0.39 is most likely the same sliver sampled closer to the edge (not confirmed). It carries no load.

## Accepted exceptions
1. **Elephant-foot chamfer warnings** (8 faces at the bed edge): deliberate; two layers tall.
2. **Walls of exactly 1.60 mm** at the connector arms' M2 pilots, the lid-screw insert holes (to the tab top) and the harness clip posts: at the limit, by design.
3. **The couplers' crimp sleeves at the open stop, 0.5 mm from the bay face:** by design (the open stop is 0.5 mm behind the bay face). Everything else on the real couplers is ≥ 1.14 mm away at rest.
4. **Unplug room 4.0 mm = the 4.0 needed:** zero margin, on default sizes. Check on a real PH pair.
5. **Lower wrist screws, key swing with the couplers anywhere in their travel (31° / 32°, under the 60° aim):** service rule: take the couplers out first (or park them at the open stop): 99°.
6. **Connector arms 0.80 mm from the mated plug:** too tight to pinch it from the sides; grip it top and bottom.
7. **Lid, augura 0.39 mm thin spot:** a sliver at the switch and LED holes' teardrop flanks where they meet the sloped roof. No load, and check 6 (every wall between features) has nothing under 1.6 mm; the slicer drops it. Its exact spot is not pinned.
8. **Sheath end bearing 4.56 MPa at the 40 N burst** (limit 5 MPa sustained): short peak only; cut the sheath ends flush with the hand's face (a square cut would touch along an edge first).
9. **Index's coupler pin can't be pushed out at the open stop:** the key works from 5 mm of index travel on. Planned removal parks index at about 7 mm (service position, to be added); an emergency release reaches it whenever index grips.

## What the future forearm tray must match
These values are in `params/odin_params.py` ("forearm wrist end, Phase 3"):
- **Joint screws** `COLLAR_JOINT_SCREWS = ((−42.0, −2.7), (−35.8, −8.5))`: (y, z), one each side (x = ±). They are M3 × 8 countersunk screws (`COLLAR_JOINT_SCREW`) along X through the collar's side walls, 4.35 mm into an M3 × 5 insert in each tongue. The two rims are staggered in y so that 1.6 mm stays between them, under the wall top (z 2) and in front of the end face.
- **Tongues** `TRAY_TONGUE = dict(y=(−32.0, −47.0), z=(−12.0, 1.0), t=6.0, gap=0.15)`: the tray carries two plates, one on each side, reaching forward into the collar along its side walls. Each is 6 mm thick, sits `CSK_PAD` (1.0) + gap (0.15) in from the collar wall's inner surface and spans z −12 … +1; its inserts line up with the screws above. The collar's inner pad (45° front end) covers the same area.
- **End section:** the tray starts from the y = −47 section of the loft (70.15 × 51.96 mm, corner radius 12.99, wall 2.5). The collar's end face (304 mm²) bears on the tray's front face, so it must be flat and square.
- **Bay clearances at the back:** the couplers' stack runs to y −43 at full travel; the forearm harness leaves the bay's back end on the floor, as designed about 8 mm wide and 1.5 mm thick (x −2.7 … +5.3), under the future cartridge; the lid's back edge rests on the collar's wall tops (z 2) and meets the drive cover at y −47.
- **Layout model values** (`cad/forearm_layout_v0`): the drive cartridge's plates reach x ±29.55 over z ±17 and its rails sit at z ±17 … 19, which is why the joint screws go along X rather than along −Y.

## What is unverified
- **Nothing has been printed.** Every hole size is a default (`SCREW_CLEAR`, `SCREW_PILOT`, `INSERT_HOLE`, `CSK_HEAD_D`, `DOWEL_HOLE`) until the coupon rows F and G are measured. The M3 inserts in horizontal teardrop holes (open question U23) are untested: check that the two grip.
- **All bought-part sizes are defaults:** the PHR-12 plug and PH header (25.9 × 4.5 × 6.0 and the header's length), the switch (6 × 6 × 3.5, 8 mm overall), the LED (Ø3), the perfboards and the forearm harness bundle (12 × 28 AWG folded to 8 × 1.5). Caliper the real parts. The 4.0 mm unplug room is a guess; test it on a real PH pair.
- **The crimped loops passing through Ø2.2 holes:** the loop size is not measured; the holes may need drilling to 2.4.
- **L-key sizes** (2.5 mm: long leg 56, short leg 18; 2.0 mm: 50 and 16) are from memory of ISO 2936; measure the real keys. The key's tip depth in the socket (2.0 mm) is a default; 1.3 and 3.0 mm change the arc by 1° at most.
- **Hand-calculation stresses** (sheath end, bulkhead, screws, joint) and the **insert pull-out** (400-1000 N) are estimates from the literature. The 0.4 mm elephant-foot chamfer on both wrist faces is a default: the coupon's first layer says whether it takes up the squash.
- **Mass** uses estimated fill factors (0.72 for the bulkhead, 1.0 for the walls); the real printed weights will differ.
- **The thumb and fingers are not in this model** (the frame alone stands for the hand), so the tool-line checks do not include them.
- **Index's key push-out** assumes a 1.5 mm key with a 14 mm short leg (from memory of ISO 2936) and that a person can find the pin hole behind the lid-screw tab by feel. Try it on a printed collar with a real key.
- **The Fusion copies** of the exported parts have not been refreshed after the latest exports.

## Files
| File | What |
|---|---|
| `forearm_wrist_v1.py` | The script. Run: `uv run --no-project --python 3.12 --with build123d python cad/forearm_wrist_v1/forearm_wrist_v1.py [--full] [--print-step]` (without `--full` about 4-5 min: build, exports, checks 1-4, check 3 with the real couplers of `cad/coupler_v2`; `--full` adds checks 5, 6, 8 and 9 and the text of check 7, about 7.5 min in all; `--print-step` also writes the print-pose STEPs that augura needs, which are not kept in git). Importing it builds nothing. It reads every shared size from `params/odin_params.py`. |
| `export/collar.step`, `lid.step` | The two parts in the hand frame. |
| `export/collar_print.stl`, `lid_print.stl` | The two parts in their print poses (collar on its wrist face, lid on its front edge). |
| `export/envelopes.step` | The five real couplers at the open stop (from `cad/coupler_v2`) and stand-ins for the sheath ends, connector, harnesses and the lid board (for display and the checks only). |
| `export/assembly_with_hand.step` | Collar + lid + the real hand frame + envelopes. |
| `export/wrist_report.txt` | Every check, with numbers. |
| `renders/` | `collar_bay_side`, `collar_wrist_face`, `hand_frame_on_collar_lid_on`, `lid_off_real_couplers`, `section_tendon_hole_sheath`, `collar_print_pose`, `lid_print_pose`. |
