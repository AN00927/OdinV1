# Brief: the forearm's wrist end and the battery cradle (Phase 3, session 9)

_Written 2026-11-25 by the main session for four subagent jobs (§8). The choices in §1 are settled. §2 and §5 give the design problems, each with a preferred answer and fallbacks, and the agent decides within them. If something can't be built as written, stop and report it with numbers and options. Don't quietly change a settled value._

## 0. Context in one paragraph
The forearm (study 10, D-027, layout B, `cad/forearm_layout_v0`) is still a layout model. From the wrist back: a 5 mm **bulkhead** the hand bolts to (y 0 … −5), a **service bay** with the 5 tendon couplers and the hand's 12-pin plug (y −5 … −47), the drive cartridge (y −47 … −96; waits for calipered motors, T0), the firewall, the **two 18650 cells in a printed cradle** over the boards (y −102 … −180), and the end cap. The hand is now all real parts (`cad/palm_frame_v1`, D-035). This session builds the two forearm parts that don't wait for the motors or the forearm thickness (Q14): **the wrist end** (`cad/forearm_wrist_v1`) and **the battery cradle** (`cad/battery_cradle_v1`).

## 1. Settled (don't reopen)
- **Ahaan, 2026-11-25:**
  - **The wrist end is a "collar" plus a lid.** The collar is one printed part: the bulkhead + the bay's floor and side walls, y 0 … −47. The rest of the forearm (palmar tray, drive cover) bolts onto the collar's back end later. The collar can be printed and tested with the real hand now.
  - **The lid is the bay's top half-shell,** split at `FOREARM_SPLIT_Z` (z = +2), the same split line as the rest of the forearm's covers in the layout. With the lid off the bay is open from above. **The bulkhead stays whole in the collar** (full section, above and below z = 2), because the two upper wrist screws go through it.
  - Q19 (the thumb base's ears): fine as is. Next after the wrist end: the battery cradle.
- **The wrist joint (D-029, study 12 §7, palm_frame_v1):** the hand's wrist face is the frame's y = 0 face, 62.5 × 43.3 with corner radius 0.25 × 43.3 (`WRIST_OUTER_*`, `FOREARM_CORNER_FRAC`). 4 × M3 from the bay through the bulkhead into heat-set inserts in the hand (`WRIST_SCREWS`); 2 × Ø3 dowels (`WRIST_DOWELS`), press fit in the frame (its README), so they're a locating fit in the bulkhead; harness slot `WRIST_HARNESS_SLOT` in the hand's face.
- **Tendon hardware (D-032):** each hand sheath ends flush with the hand's wrist face and **stops on the bulkhead's front face** round a Ø2.2 tendon hole (`BULKHEAD_TENDON_HOLE_D`). Each finger tendon ends in a crimped loop that passes back through its hole when the hand comes off. Coupler = `cad/coupler_v1` (clevis, Ø2 × 4 pin, `COUPLER_*`). Bay budget: stack 12 + travel 25.5 + spare 4.5 (`COUPLER_MARGIN`). No barrel adjusters (rule 34).
- **Tendon lines:** each tendon runs straight from its comb point (`COMB_TENDON_XZ`, y = `WRIST_BAY_END`) to its wrist point (`WRIST_TENDON_XZ`, y = 0). The sheath leaves the hand along that same line, so **the tendon doesn't bend at the bulkhead.**
- **Forearm envelope:** outer sections from `FOREARM_STATIONS` (rounded rectangles, corner radius `FOREARM_CORNER_FRAC` × local thickness), `SHELL_WALL` 2.5, bay end `WRIST_BAY_END` −47, bulkhead `WRIST_BULKHEAD_T` 5.
- **Battery (D-026):** two loose genuine flat-top 18650 cells (`CELL_18650`) side by side under a screw-down top hatch, in a printed PETG cradle with spring + button contacts rated ≥ 5 A (or nickel-strip leaf contacts), charged outside in a 2-bay charger. BMS and fuse stay (in the power corner behind the cells).
- **Materials (D-025):** PETG on the X1E for the collar, lid and cradle (none touches a motor). Support-free real parts (rule 18a). Hole sizes from params (`SCREW_CLEAR`, `SCREW_PILOT`, `INSERT_HOLE`, `CSK_HEAD_D`, `CLEAR_*`): DEFAULT until the coupon.
- **Hardware stays cheap and common:** M2 / M3 screws, M3 heat-set inserts, Ø3 dowels, JST-PH connectors, already on the parts list where possible.
- **Frame D-024:** +X toward the little finger, +Y distal, +Z dorsal; the thumb side is −X (`P.RADIAL`). The forearm runs from y = 0 (wrist) toward −Y.

## 2. The wrist end: design problems (preferred answer first)

### Geometry facts (main session, from params, 2026-11-25)
Outer shell sections (`FOREARM_STATIONS`, wall 2.5):

| y | outer W × T | corner R | inner floor / ceiling z |
|---|---|---|---|
| 0 | 62.50 × 43.30 | 10.82 | −19.15 / +19.15 |
| −5 | 63.34 × 44.24 | 11.06 | −19.62 / +19.62 |
| −25 | 66.72 × 48.02 | 12.01 | −21.51 / +21.51 |
| −47 | 70.15 × 51.96 | 12.99 | −23.48 / +23.48 |

The station at −45 is a crease in the layout's ruled loft. **Build the collar's outside as one ruled loft from the y 0 section to the y −47 section** (it differs from the station loft by < 0.1 mm), so the crease isn't 2 mm in front of the joint. The future tray starts from the y −47 section.

Tendon lines (x, z) and tilt from the Y axis:

| digit | wrist y 0 | bay face y −5 | y −43 | comb y −47 | tilt |
|---|---|---|---|---|---|
| thumb | (−13.85, −7.50) | (−13.85, −7.50) | (−13.85, −7.50) | (−13.85, −7.50) | 0.0° |
| index | (−16.00, +8.00) | (−15.77, +7.95) | (−14.03, +7.54) | (−13.85, +7.50) | 2.7° |
| middle | (−5.00, +6.00) | (−5.94, +5.47) | (−13.10, +1.43) | (−13.85, +1.00) | 12.2° |
| ring | (+8.00, −4.00) | (+8.62, −3.57) | (+13.35, −0.34) | (+13.85, 0.00) | 8.6° |
| little | (+16.00, −10.00) | (+15.77, −9.52) | (+14.03, −5.88) | (+13.85, −5.50) | 6.1° |

- **Coupler envelopes:** Ø `COUPLER_W` (4.0) along each line from y −5.5 (open stop, 0.5 mm behind the bay face) to y −43.0 (the stack's comb end at full travel), as in forearm_layout_v0.
- **Wrist screw heads** (M3 socket head Ø5.5, on the bay face, y −5 … −8) to the nearest coupler envelope: upper thumb side 5.4 mm, upper little side 17.7, lower thumb side 7.2, **lower little side 4.5** (the little finger's coupler).
- The layout model put the hand connector (28 × 10 × 6, a mated 12-pin JST-PH pair) on the floor at x ±14, y −20 … −30, and the mode switch (6 × 6 tactile) + 3 mm LED in the cover at y ≈ −15 (D-017 "just above the wrist").
- **The 12-pin plug can't pass the hand's 16 × 3.5 harness slot.** A JST-PH 12-pin receptacle housing (PHR-12) is about 25.9 × 4.5 across its wire axis (DEFAULT, from JST's drawing; check the bought part). Since the hand comes off with its harness, the plug has to pass through the bulkhead.

### 2a. The collar (job W1)
**Requirements:**
- One printed PETG part, y 0 … −47: the bulkhead (full section, y 0 … −5) and the bay's floor and side walls up to z = 2. The back end is open for the tendons (the drive cartridge's comb plate closes it later).
- **Wrist face (y = 0):** flat, flush with the hand's wrist face all round (same outline). It carries:
  - 4 × M3 clearance holes at `WRIST_SCREWS` (screws from the bay, heads on the bay face; size the screw length and say whether a washer is needed under each head);
  - 2 dowel holes at `WRIST_DOWELS`, a locating fit (Ø3 + `CLEAR_PIN_RUNNING`), through or blind (say which, and the dowel length that suits the frame's 7 mm holes);
  - 5 tendon holes Ø2.2 along each tendon line (straight, no bend), with a small chamfer on the bay side only (the rig used 0.4 mm). Keep the front face flat round each hole: the sheath's end bears on the annulus Ø2.2–4.0 (4.6 MPa at the 40 N burst, 1.1 MPa holding);
  - a harness opening that lets the hand's 12-pin plug through (preferred: a plain rectangular opening ≈ 27.5 × 6, centred on `WRIST_HARNESS_SLOT`'s centre, inside the area that the hand's solid wrist face covers). Walls ≥ 1.6 to the outside, the tendon holes and the sheath annuli.
- **Print:** standing on its wrist face (the wrist face on the bed, −Y up), like the palm frame. The wrist face then comes out flat, and the holes along Y print round. Holes along X or Z are horizontal: give them flat-capped teardrops (rule 18a). An elephant-foot chamfer (≈ 0.4 mm) on the wrist face's outer edge.
- **Joint to the rest of the forearm (y −47):** define it now so the future tray can match it. Preferred: 4 × M3 screws along −Y from inside the bay (heads toward the bulkhead, reachable with the lid off) through bosses in the collar's back corners into inserts in the future tray's front face, plus a locating lip or spigot. Put the screw positions in params (`COLLAR_JOINT_SCREWS`, PROVISIONAL) so the tray job reads them. The joint is mostly in compression: the sheaths push the bulkhead toward the drives, and the drives pull the cartridge toward the wrist.
- **The lid's fixings in the collar** (see 2b).
- **Inside the bay:**
  - The hand connector and harness (2c), with clips or a seat.
  - Optional, if cheap: engraved labels T I M R L beside each tendon hole on the bay face, and a 5 mm tick scale on one side wall from the bay face (0 = bay face), so the team can read where each crimp sits at "open" (creep check, D-032).
- **Walls ≥ `MIN_WALL` 1.6** everywhere (inserts, bosses, holes to the outside, web between holes).

**Fallback:** if a full-height bulkhead on a U-channel that stops at z = 2 is too floppy with the lid off (check the upper part's bending with two upper sheaths at 40 N), add short gussets up the bulkhead's back face at the sides, outside the coupler envelopes and the tool lines.

### 2b. The lid (job W1)
- The bay's top half-shell: z ≥ 2, from the bulkhead's back face (y −5) to y −47. Same outer loft as the collar, wall 2.5. Its back edge meets the future drive cover at y −47 (a plain butt joint for now).
- **Fixing, preferred:** the front edge tucks under a lip or into a groove on the bulkhead's back face (above z = 2), and 2 × M3 screws at the back corners go down (−Z) through the lid into inserts in bosses on the collar's side walls. These insert holes are horizontal in the collar's standing print, so they're teardrops (the same unverified case as palm_frame_v1's mount inserts, U23). **Fallback:** 4 screws, or another layout that holds the front edge down when someone presses the mode switch (≈ 2–3 N).
- **Mode switch + LED in the lid** (D-017): a sealed 6 × 6 tactile switch and a 3 mm bicolour LED, on a 3-pin JST-PH lead so the lid comes off. Preferred: the switch soldered to a small perfboard piece held under the lid by 2 × M2 self-tapping screws into bosses, its button through a hole in the lid; the LED pushed into a Ø3 hole. Place them where they clear the couplers and the hand connector (move them back from y −15 if the connector needs the space, but keep them "just above the wrist", within about y −10 … −30).
- **Print:** choose the pose that needs no supports (standing on its front edge like the collar, or on its outside). Check with augura.

### 2c. The hand harness and connector (job W1)
- **Preferred:** the bay-side connector sits in the dorsal space **just behind the bulkhead's harness opening**, above the couplers (z ≥ the coupler envelopes + 1.5), held in a printed clip on the bulkhead's back face. Then the hand's harness runs only a few centimetres in the bay and its plug goes straight out through the opening when the hand comes off. The forearm-side harness (permanently fixed) runs down one side wall, outside the coupler envelopes, in open clips, to the floor, and back along the floor out of the collar's back end (it goes under the cartridge to the logic board, study 10 §6).
- **Fallback:** the layout's place, the connector on the floor (x ±14, y −20 … −30), with the hand's harness dropping down a side wall in open clips.
- Either way: harness and connector envelopes stay ≥ 1 mm from every coupler envelope and out of the tool lines, and every clip on the hand's side is open, so the harness lifts out without tools.

### 2d. Service and tool access (W1 designs it, W2 checks it)
With the lid off, and a slab standing in for the cartridge at y ≤ −47:
- **Removing the hand** (study 10 §8): push each coupler's pin out (1.5 mm hex key, with the tendon slackened by the drive), unplug the hand connector, undo the 4 wrist screws, slide the hand off; each crimped loop passes back through its Ø2.2 hole and the plug through the harness opening.
- **Wrist screws:** a 2.5 mm L-key (ISO 2936: short leg ≈ 18, long leg ≈ 56) with its short leg in the screw along −Y and the long leg swinging ≥ 60° in its plane, clear of the collar, the connector and the clips, **with the couplers unhooked** (loose tendons can be pushed aside). The lower screws (z −14.5) are inside the U-channel: check the swing there in particular.
- **Lid screws and collar joint screws:** a straight line for a driver or L-key.
- **Assembly:** threading the 5 crimped loops from the hand side through their holes as the hand goes on, dowels first, then screws. Say in the README how (e.g. a pull loop of thread).

## 3. Checks for the wrist end (W1 runs 1–4 and 7 while designing, W2 runs everything and reports numbers)
1. **Validity:** collar and lid each one valid solid; bbox; each fits the X1E (256 mm cube) in its print pose.
2. **The joint, against the real frame** (`cad/palm_frame_v1/export/frame.step`, hand frame; import it, don't re-run palm_frame_v1):
   - the outlines at y = 0 coincide (no step, ≤ 0.1 mm anywhere round the edge);
   - collar and frame overlap 0 mm³;
   - dowel holes and screw holes coaxial with the frame's (≤ 0.05 mm);
   - each tendon hole on its sheath's axis at y = 0 (≤ 0.05 mm) and along the comb→wrist line;
   - each sheath end (Ø4 on the frame's face) bears wholly on solid bulkhead face;
   - every opening in the bulkhead's front face is covered by the frame's solid wrist face, except where it lines up with the frame's own slot and tunnels.
3. **Coupler envelopes:** 0 mm³ against the collar, the lid, the connector, harness, clips, switch and LED; report the smallest gaps (≥ 1.0 mm, except the open stop at the bay face, which is 0.5 by design).
4. **Plug path:** the 12-pin plug envelope passes through the harness opening with ≥ 0.5 mm clearance.
5. **Tool lines** (§2d), each with its clearance.
6. **Walls ≥ 1.6:** inserts, bosses, holes to the outside and to each other, the harness opening, the web between tendon holes (report the six smallest).
7. **Printability** (`analyze_printability`, each part in its print pose): support-free, or each leftover with its area, angle and reason.
8. **Stress (hand calculations, E):** sheath-end bearing on the front face (40 N burst, 10 N holding); the bulkhead's upper part with the lid off (two upper sheaths at 40 N); the wrist screws (study 12 §7: 15 N per upper screw, 18 N with the hand's weight) and the head pressure under a washer (rule: ≤ 5 MPa sustained); the joint at y −47 in compression.
9. **Mass:** collar + lid (PETG 1.25 g/cm³, a fill factor like palm_frame_v1's 0.45, or say why another), against the layout model's share of the palmar tray and front cover over y 0 … −47 if it's easy to get.

## 4. Deliverables for the wrist end
- `cad/forearm_wrist_v1/`: `forearm_wrist_v1.py` (one script; importing it builds nothing; checks run only as a script), `README.md` (with a progress log at the top), `export/` (`collar.step`, `lid.step` in the hand frame; `collar_print.stl`, `lid_print.stl` in their print poses; `assembly_with_hand.step` = collar + lid + the real frame + envelopes of couplers, connector, harness, switch; `wrist_report.txt` with every check), `renders/`.
- **Renders (PNG):** the collar from the bay side and from the front (wrist face); the hand frame mated to the collar with the lid on; the lid off with couplers, connector, harness and an L-key on a lower wrist screw; a section through a tendon hole with the sheath end; both print poses.
- **README** in plain language: what it is, how to print, bought parts, assembly (inserts, hand on, loops through, screws, connector, lid), removing the hand, checks, **what is unverified**.

## 5. The battery cradle: design problems (job C1)
**Settled:** D-026 (§1). Layout (study 10 §4, forearm_layout_v0): dorsal, y −102 (front, toward the firewall) to −180 (rear, toward the power corner with the BMS and fuse); cells side by side along Y, centres `CELL_PITCH` 20.5 apart (the layout's local value; 1.5 mm rib between cells); per cell 75.0 mm from contact face to contact face (`CELL_18650` L 65.2 + 2 × contact 4.9); tray ≈ 43 wide × 78 long; floor 1.5 under the cells; foam (1.5) between the cells and the hatch above. ≈ 16 g. The hatch and its 2 captive screws belong to the shell (later).

**Preferred design:**
- **Electrical:** cell 1 with + at the rear, cell 2 with − at the rear: the pack's + and − contacts are at the rear end (short leads to the BMS behind); at the front end the two cells' contacts are joined (series link, by a soldered wire or nickel strip rated ≥ 5 A). The link is also the BMS's middle tap: its wire runs back along the cradle in a groove to the rear. So 4 contact parts (2 springs, 2 buttons), or a double "series" plate at the front if one is bought.
- **Contacts:** plate-type spring and button contacts slid into slots in the end walls from above; the slot's bottom puts the spring and button on the cell's axis. Plate sizes are **DEFAULT** (typical listing, e.g. ≈ 14 × 14 × 0.4 mm with a solder tab): put them in params with a note to caliper, and make the slots easy to adjust in one place. Fallback: nickel-strip leaf contacts in the same slots.
- **Spring travel:** set the face-to-face length so the spring works in its range for cells 64.8–65.2 long (flat top). Spring and button heights are DEFAULT; state the compression you designed for.
- **Cells drop in from above:** walls to about the cell centre or a bit over; a ribbon pull-tab groove under each cell; open top (the hatch foam holds them down).
- **Safety:** + and − contacts recessed in their end walls, so a dropped screwdriver can't bridge them; the rib between the cells stays solid; polarity marks (+ / − and an arrow) moulded into the floor or end walls by each cell end; a pocket for a 3 mm NTC thermistor bead touching one cell (study 10 §7.5).
- **Wire exits** at the rear end for B+, B− and the middle tap.
- **Mounting:** 2 × M3 through tabs on the long sides (diagonal corners) into bosses the future tray will carry; tab positions in params (`CRADLE_SCREWS`, PROVISIONAL). The cradle lifts out after the rear cover comes off (to reach the boards beneath, study 10 §8).
- **Print:** on its bottom, support-free, PETG.
- **Checks:** one valid solid; fits inside the layout's design envelope (forearm_layout_v0's shell exports, at its battery position) with ≥ 1.5 mm to the shell; cell + contact envelopes 0 mm³ against the cradle; walls ≥ 1.6 (the 1.5 rib between cells is the layout's value: keep it only if ≥ 1.6 can't fit, and say so); augura printability; mass against the layout's 16 g; contact pressure / cell retention by hand calculation (a 1 m drop isn't a design case, a bump while carrying is: cells shouldn't lift off their contacts at 3 g with the hatch foam).
- **Deliverables:** `cad/battery_cradle_v1/` (`battery_cradle_v1.py`, `README.md` with a progress log, `export/cradle.step` in the hand frame at the layout position, `cradle_print.stl`, `assembly_with_cells.step`, `cradle_report.txt`, `renders/`: iso with cells and contacts, top view, end view with the contacts, print pose, a section through a contact slot). README in plain language, with how to fit the contacts and wire them, polarity, and what is unverified.

## 6. Files and ownership
- **W1** creates `cad/forearm_wrist_v1/` and adds **one marked block** to `params/odin_params.py` after the "forearm and wrist" block: "forearm wrist end, Phase 3" (`COLLAR_JOINT_SCREWS`, lid screw positions, harness opening size, the plug envelope, connector place, anything the future tray or cover must match). Tag each value. Don't change existing values.
- **W2** edits only `cad/forearm_wrist_v1/` (script check functions, README, report, renders). No params changes; if a check needs one, report it.
- **C1** creates `cad/battery_cradle_v1/` and adds **one marked block** "battery cradle, Phase 3" after W1's block (`CELL_PITCH`, contact plate sizes, `CRADLE_SCREWS`, …). It starts after W1 has finished with params.
- **D1** (docs) edits READMEs (polish only), `research/trade-studies/10-forearm-packaging.md` (a new section), `research/calcs/bom.py` (+ regenerate the xlsx), `notes/OPEN_QUESTIONS.md` (new U-items), `CLAUDE.md` (folder table).
- **Read but don't edit:** `cad/palm_frame_v1`, `cad/coupler_v1`, `cad/forearm_layout_v0`, `cad/stage1_rig_v0`, `research/calcs/tendon_routes.py`, Inputs, `notes/DECISIONS.md`, `notes/STATUS.md`, `notes/DESIGN_RULES.md` (the main session writes those).
- The main session commits (params on their own), pushes and runs the Fusion sync. **Agents don't commit, push or sync.**

## 7. Rules
- **Read first:** `CLAUDE.md` (Setup notes); this brief; `notes/DESIGN_RULES.md` (rules 11, 16–18a, 19a–b, 20, 29–31, 34, 40); study 10 §4–§8; study 12 §7; `cad/coupler_v1/README.md`; `cad/palm_frame_v1/README.md` ("What it connects to", "How to print"); for C1 also D-026 in `notes/DECISIONS.md` and the battery lines in `research/calcs/bom.py`.
- Scripts run outside the MCP sandbox via `uv` (`uv run --no-project --python 3.12 --with build123d python cad/<part>/<part>.py`); they import params. Inspect the exports in the build123d MCP session: render, measure, `analyze_printability`, boolean overlaps. The session is shared: prefix your variables (W1 `wr_`, W2 `wc_`, C1 `bc_`), and never `reset` or `destroy_session`.
- Reuse code by importing (e.g. `coupler_v1`'s `td_rod()` teardrop helper, forearm_layout_v0's section helpers if they import cleanly); wrap what changes and say so.
- **Keep the job small** (one usage window). Keep the README's progress log current (done / next / open numbers) after each milestone. If you're past roughly two thirds of your budget, finish the current step, write the log and report.
- If you hit a conflict that needs a decision, stop and report with the numbers and 2–3 options.

## 8. The jobs
- **W1: the collar and the lid (Opus, effort high).** §2a–2d. Build the script, the params block, the exports, and run checks 1–4 and 7. Report: what you chose and why (numbers for what you rejected), the params added, every check number, and what's left for W2.
- **W2: full checks and renders for the wrist end (Sonnet, effort xhigh).** §3 all, §4 renders, README draft. Report failures with numbers; don't redesign (the fixes go back to W1).
- **C1: the battery cradle (Sonnet, effort xhigh).** §5, after W1's params block is in. Runs alongside W2.
- **D1: docs (Sonnet, effort high).** Study 10's new section, BOM, OPEN_QUESTIONS, CLAUDE.md, README polish, from the jobs' outcomes below.

## 9. Outcomes
_(The main session adds one entry per job when it finishes.)_

- **W1 outcome (done 2026-11-25, commits a2de4b2 params, c128cf1 part; details in `cad/forearm_wrist_v1/README.md` and `export/wrist_report.txt`; ≈ 365k tokens incl. a resume after the usage limit):**
  - **Collar:** one ruled loft y 0 → −47, wall 2.5, bulkhead solid y 0 … −5, U-channel to z = 2 behind it, 0.4 elephant-foot chamfer on the wrist face edge (the frame has none: its first layer may stand 0.2–0.4 proud at the joint). Wrist face: 4 × Ø3.4, 2 × Ø3.2 dowel through holes, 5 × Ø2.2 tendon holes along the comb→wrist lines (0.4 bay-side chamfer, cones square to the face), harness opening 27.5 × 6 at (0, 16). Engraved T I M R L labels and a 5 mm tick scale on the little-finger side wall.
  - **Wrist screws** M3 × 10 socket head + M3 washer (7 × 0.5): 4.5 mm into the hand's insert; washer needed above ≈ 73 N preload. **Dowels** Ø3 × 10 (6 in the frame, 4 in the collar).
  - **Lid fixing (changed from the brief, accepted by the main session):** 2 × M3 × 8 countersunk **along X through the lid's side walls at (y −13, z 6.5)** into inserts in two tabs on the bulkhead's back face. The back edge just rests on the wall tops (lifting it pushes the front 8 mm down onto them). Rejected: a tuck-under front edge (groove 0.57 mm from the upper wrist screw holes; the crown is taken by the harness opening and connector; a hook makes the lid slide 2.5 mm into the future drive cover) and back-corner screws (their tabs had nothing to print on).
  - **Joint at y −47 (changed from the brief, accepted by the main session):** 4 × M3 × 8 countersunk **along X through the collar's side walls at (y −44, z −2.5 / −9.5)** into inserts in two **tray tongues** that reach 6 mm forward inside the collar along its walls (`TRAY_TONGUE`). Rejected: screws along −Y (the layout cartridge leaves the tray's front face no room for bosses; head faces toward the bulkhead would face the bed in the standing print). **This is a constraint on the future tray.**
  - **Hand connector:** the hand's PHR-12 plug passes straight through the opening; its mate is a 12-pin PH header on a 37 × 7.5 perfboard standing across the bay at y −16.5, on 2 × M2 into two arms on the bulkhead's back face; 4 mm free in front of the plug to pull it off. The hand's harness needs no clips. **Forearm harness:** from the board's back, down the bay face between the middle and ring couplers (2 open clips), along the floor (2 clips), out under the cartridge; 1.24 / 1.32 mm from the middle / ring coupler envelopes.
  - **Mode switch + LED:** on a 26 × 14 board on two ceiling rails under the lid (M2), switch (−1, −28), LED (6, −28); 3-pin PH pair under the board, flying lead from the connector board.
  - **Checks:** both parts one valid solid (collar 24 858 mm³, lid 10 672 mm³), fit the X1E; joint against the real frame: outline 0.011 mm, overlap 0, hole offsets ≤ 0.004, sheath annuli fully on solid face, every face opening covered; coupler envelopes 0 mm³ against everything (smallest: 1.37 forearm harness, 1.56 connector arm; 0.077 at the open stop by design); plug path 0.75 mm. Augura: no supports needed. Flags left to locate: collar 0.10 mm thin spot (probably the joint countersink cones meeting their teardrop caps) and a 0.05 "smallest vertical feature"; lid 0.39 thin spot and 0.45 vertical feature. Solid mass collar 31.1 g, lid 13.3 g.
  - **Left for W2:** checks 5 (tool lines; W1's estimate for the lower wrist screws' L-key: ≈ 89° swing, 19° outward to 70° inward), 6, 8, 9; locate the augura flags; renders; README.
- **W2, first pass (stopped by a laptop restart; check code committed in 3217163):**
  - Checks 5, 6, 8 and 9 are done:
    - tool lines pass (upper wrist screws 266° of key swing, lower 99°; lid and joint screws have free straight lines);
    - stresses are fine (sheath end 4.56 MPa at the burst, 1.14 MPa holding; the bulkhead with the lid off is low);
    - mass is collar 26.9 g + lid 13.3 g with fill factors, 44.4 g solid, against the layout's 42.9 g.
  - **Walls fail at the countersunk screws:** the joint countersinks at y −44 break out of the back end face (0 mm); 0.97 mm is left under every cone (joint and lid); the web between the two joint countersinks is 0.98; the rims are 1.49 from the wall top. The fix went back to W1.
- **C1 outcome (done 2026-11-25, commits c672507 params, 36e16e8 part; ≈ 392k tokens incl. a resume after the restart):**
  - **Layout:**
    - a cradle 42.8 × 78 × 20.6 (57.6 wide with two M3 tabs at `CRADLE_SCREWS`), PETG, printed on its bottom, support-free (augura: only the 0.4 mm cosmetic marks flag);
    - cell pitch 20.6 (1.6 rib, `CELL_PITCH`; the layout had 20.5);
    - plate contacts recessed 3.4 into 5.2 mm end walls, 71.2 face to face; + and − at the rear, series link + BMS middle tap at the front (4 contact parts + a link wire);
    - ribbon grooves, an NTC pocket, wire slits with exits at the rear underside.
  - **Checks:**
    - cells 64.8–65.2 and contacts 0 mm³;
    - spring 4.6–5.2 N (DEFAULT sizes), 1.5 mm to solid;
    - 3 g bump: the button force stays ≥ 3.9 N; foam ≈ 6 N against 1.35 N of lift;
    - walls ≥ 1.6;
    - 1.86 mm to the layout shell, cells 1.73.
  - **Mass:** ≈ 26.5 g at the layout's counting, against its 16.4 g (+10 g, ≈ 1 % of the device; accepted, no bevels: the tabs need a flat root).
  - **For D1 and later jobs:**
    - the BOM needs 4 contact parts per pack (2 spring, 2 button; buy ≥ 6), not 3;
    - wire behind the tabs must be ≤ 1.4 mm across: thin-wall 22 AWG (PTFE or UL1061) for B+, B− and the link (fine for 4.5 A over a few cm), 24–26 AWG for the tap and the NTC;
    - unprotected flat-top cells only (protected cells are too long);
    - the future tray needs 2 M3 insert bosses with tops at `CRADLE_BOTTOM_Z` 3.23 and ≥ 1.2 mm under the cradle for the wires.
- **W1 fix (done 2026-11-25, commits 15d81d5 params, 3010fdc part; ≈ 40k extra tokens):**
  - **Pads:** `CSK_PAD` adds 1.0 mm of wall on the inside under every countersunk screw: in the lid over y −5 … −17, and on the collar over y −32 … −47 with a 45° front end.
  - **Screw positions:** the joint screws are staggered to (y −42.0, z −2.7) and (y −35.8, z −8.5); the lid screws move to z 6.9; `TRAY_TONGUE` now reaches y −32 and sits pad + gap in from the wall.
  - **Results:** nothing is under 1.6 mm any more (the smallest walls are 1.60 by design: the pilot and clip walls), and checks 1–5 are unchanged. Mass is 40.7 g with fill factors.
  - **W2** couldn't be resumed after the restart, so a fresh agent (W2b, Sonnet xhigh) is doing the flags, renders and README.
- **D1 outcome (done 2026-11-25):**
  - study 10 §15 added, and its stale wrist and cover text fixed;
  - parts list: JST-PH 12-pin set, thin-wall 22 AWG wire, ribbon, 4 contacts per pack, the screw and insert counts. Base $262–499, mid $380;
  - U25–U28 added and U23 extended;
  - CLAUDE.md `cad/` row updated.
