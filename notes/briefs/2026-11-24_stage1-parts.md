# Brief: Stage 1 rig parts (Phase 3, session 6)

_Written 2026-11-24 by the main session for the subagents building the Stage 1 rig. The design is settled here; build it, check it, report. Don't reopen these choices; if something can't be built as written, stop and say why with numbers._

## Decisions behind this brief
- **Q15 (Ahaan):** the Phase 2 dimension set and D-029–D-031 are accepted.
- **Q17 = one return cord per joint (D-033):**
  - The index must close MCP-first with the PIP lagging. Study 04a's pinch pose is MCP 80.2° / PIP 11.3°; tripod 90 / 13.6.
  - `research/calcs/return_cords.py`: the PIP cord needs **≈ 3–7 ×** the MCP cord's stiffness (pre-tension ratio 0.5–1).
  - The parts give 1.4–7.9 ×: PIP cord 1 or 2 strands, cord sizes 0.6 / 0.8 / 1.0 / 1.2 mm, free lengths MCP 34.5 mm / PIP 24.4 mm.
- **D-032 (Ahaan): no barrel adjusters.** A sheath in fixed tunnels can't change tension by moving its end stop: the sheath just slides along its own path.
  - Each hand sheath stops against the forearm **bulkhead's front face**, round a Ø2.2 tendon hole (`BULKHEAD_TENDON_HOLE_D`).
  - Each finger tendon ends in a **crimped loop** (`CRIMP_SLEEVE`) that passes back through that hole when the hand comes off.
  - **Coupler** = a 5 mm printed clevis (`COUPLER_L`, `COUPLER_W`); the steel pin `COUPLER_PIN` goes through both tendon loops (finger loop and drive loop).
  - Rigid stack 10 mm (`COUPLER_STACK`). Bay room −47 → −5 = 42 mm, so **6.5 mm spare travel** (`COUPLER_MARGIN`).
  - The firmware's homing takes up braid creep.
- **All shared values are in `params/odin_params.py`** (committed): `SCREW_CLEAR`, `SCREW_PILOT`, `INSERT_HOLE`, `CSK_HEAD_D`, `CRIMP_SLEEVE`, `CORD_SCREW`, `RETURN_CORD_D_OPTIONS`, `BULKHEAD_TENDON_HOLE_D`, `COUPLER_*`. Never type these numbers into a part file. Fastener and insert holes are DEFAULT until the coupon is printed: say so in each README.

## Rules every agent follows
- Read `notes/DESIGN_RULES.md` (especially 8a, 10, 10a, 11, 17–18c, 19a, 27, 30) and `CLAUDE.md` (Setup notes: how to run CAD scripts with `uv`; why the MCP sandbox can't import params).
- **Support-free in the print pose** (rule 18a recipe: teardrop horizontal holes, 45° cone roofs on pockets opening onto the bed, chamfered bed-side edges). Check with the build123d MCP's printability tool (`analyze_printability`, "augura") in the print pose. Report what's left and why it's acceptable.
- **Before calling a part done:** single valid solid; key dimensions measured; fit and clash checks against mating parts; walls ≥ `MIN_WALL` (1.6) between features (less only with a reason); renders from several angles saved as PNG in `cad/<part>/renders/`; STEP (and STL in print pose) in `cad/<part>/export/`; a `README.md` (what it is, material and print pose, bought parts, assembly, checks done, **what is still unverified**).
- Plain language in READMEs: short sentences, explain a term the first time.
- Scripts run outside the MCP sandbox (`uv run --no-project --python 3.12 --with build123d python cad/<part>/<part>.py`); inspect exports in the MCP session (`import_step` / `import_cad_file`, render, measure, printability, boolean overlaps).
- **Shared MCP session:** other agents use the build123d MCP at the same time. Prefix every variable you create with your agent letter (`a_`, `b_` …), and never call `reset` or `destroy_session` on a session you didn't create. If the tools take a session id, use your own.
- **Don't commit or push.** The main session reviews and commits. Don't edit files outside your list.

---

## Agent A: `cad/finger_v2/` and `cad/knuckle_block_v1/`

### finger_v2 (the finger to print from now on)
- Copy `cad/finger_v1/finger_v1.py` to `cad/finger_v2/finger_v2.py`. **Leave finger_v1 untouched:** `palm_layout_v0` and `thumb_rig_v0` import it, and v2's outer shape is the same.
- Change only the return cords. Pins, tendon path, liners, heels, pad pocket, tip outline and edges stay exactly as v1, so study 04a and the palm checks still hold. Prove it: the volume difference comes only from the cord features, and pad_point is unchanged.
- **MCP lane:** groove `CORD_W` (= `RETURN_CORD_D + 0.4`, 1.4) × `CORD_DEPTH` (1.2) on the proximal's back, from over its tongue heel (as v1) to the proximal clamp.
- **Proximal clamp:** M2 countersunk screw (`CORD_SCREW`) on the centreline, **12.5 mm in front of the MCP pin**.
  - Pilot `SCREW_PILOT["M2"]`, deep enough for an M2 × 6 with ≥ 1 mm below the tip.
  - 90° conical seat starting 0.5 below the groove floor at the pilot radius, opening to `CSK_HEAD_D["M2"]/2 + 0.1`, then straight up to the back face. Same idea as `palm_layout_v0.make_block`'s M3 anchor; the cone is the 45° roof when printing on the back.
  - The MCP cord ends here; the PIP cord starts here.
- **PIP lane:** groove **2.8 wide** × 1.2 deep (two strands ≤ 1.2 mm side by side): from the proximal clamp forward to the PIP fork slot, over the distal tongue's heel (widen v1's `heel_groove` there to 2.8), along the distal's back to the distal clamp.
- **Distal clamp:** M2 countersunk, centreline, **11.5 mm past the PIP pin** (PIP frame), same seat and pilot. It is the PIP cord's adjustable end.
- **Remove** v1's distal cord through-hole, its palm-side knot counterbore and the sideways groove jog.
- Keep ≥ 1.6 mm from each pilot and seat to:
  - the tendon channel and liner bores;
  - the distal's tendon knot pocket (cone at `y_anchor`);
  - the pin holes and the fork slots.
  Report the actual minimums.
- No test base (the knuckle block v1 is the base). Keep the link builders' length arguments (`make_proximal(l_prox)`, `make_distal(l_mid, l_tip, dip)`) for the thumb.
- **Checks:**
  - motion 0–90° at both joints (10° grid) against knuckle_block_v1: 0 mm³;
  - hyperextension stop angles as v1 (≈ 2–2.5°);
  - both links support-free on their backs.
- **Exports:**
  - STEP per link, STL per link in its print pose;
  - assemblies at 0 / 45 / 90° with the block (STEP).
- **Renders:**
  - the back of both links showing the lanes and screws;
  - the 45° side view;
  - the print layout.
- **README:**
  - cord assembly. MCP cord: block M3 anchor → proximal M2. PIP cord: proximal M2 → distal M2, 1 or 2 strands (for 2: loop round the proximal screw, both ends under the distal screw).
  - starting choice: **2 × 1.0 mm PIP + 0.8 mm MCP** (ratio 4.4).
  - how to tune: point to the test sheet `research/bench/stage1_test_sheet.md`.
  - bought parts: 2 × M2 × 6 countersunk, cords, pins Ø3 × 16 (PIP), PTFE liner stubs.

### knuckle_block_v1 (the real knuckle block; ×4 in the hand, ×1 on the rig)
- Start from `cad/palm_layout_v0/palm_layout_v0.py`: `block_profile()`, `make_block()` and the constants above them (`ZP`, `Z_LO`, `Z_HI`, `SHELF_T`, `Z_NOTCH`, `Y_NOTCH`, `Z_T`, `SOCKET_D`, `Y_SOCKET_FLOOR`, `Y_ANCHOR`, `Z_CORD`, `BLOCK_INSERTS`, `WIRE_PORT`, `WIRE_Y0`).
  - Copy them into `cad/knuckle_block_v1/knuckle_block_v1.py`, importing finger_v2's helpers. **Don't import palm_layout_v0:** it's heavy.
  - Keep every interface position identical (outline, shelf notch, insert positions, socket position and depth, tendon line, wire port), so the palm frame still fits. Print a table comparing the interface numbers with palm_layout_v0's.
- **Changes:**
  - insert holes from `P.INSERT_HOLE["M3"]`;
  - anchor pilot from `P.SCREW_PILOT["M3"]`, seat from `P.CSK_HEAD_D["M3"]`;
  - the M3 anchor at `Y_ANCHOR` (−22) is now the **MCP cord's adjustable end**, and its groove matches finger_v2's MCP lane;
  - the Ø3 × 18 knuckle dowel press-fits both lugs, as before.
- **Checks:**
  - motion with finger_v2;
  - walls between: inserts and sheath socket; anchor pilot and socket; wire port and cord groove; socket and outside;
  - the sheath socket floor annulus area, and its stress at 40 N;
  - support-free on its back;
  - mass in PETG (infill ≈ 0.45).
- **Renders:** iso, back (cord lane + anchor), palm side (inserts, notch), a section along the tendon line.
- **README:**
  - print PETG on the X1E, on its back, no supports;
  - drill the teardrop holes round; press the dowel;
  - 2 × M3 heat-set inserts from the palm side;
  - the sheath goes into the rear socket to its floor;
  - on the rig it sits on a shelf like the frame's.

---

## Agent B: `cad/coupler_v1/`, `cad/stage1_rig_v0/`, and the `cad/drive_v0/` tweaks

### coupler_v1 (forearm bay, ×5; ×1 on the rig)
- **Body:** `COUPLER_L` (along the tendon) × `COUPLER_W` (across) × ≈ 5 tall, edges rounded ≈ 0.6–0.8.
- **Slot:** 1.4 wide, through the full length, open on top. Both tendon loops drop into it from above: the finger's crimped loop from the hand end, the drive tendon's loop (crimped or knotted) from the comb end.
- **Pin:** steel `COUPLER_PIN` (Ø2 × 5) across the slot, press fit (`PIN_SMALL_D + CLEAR_PIN_PRESS`), through both loops. It is pushed out with a 1.5 mm hex key to unhook the hand.
  - Height the pin so a doubled 0.47 mm loop wraps under it with ≥ 0.6 mm to the slot floor; keep ≥ 0.8 mm of wall above and below.
  - Both loops pull the pin in opposite directions, so the body carries almost no load; it only retains the pin. Say so in the README with the numbers.
- **Print:** PC on the X1E (it sits beside the drives in the forearm; PETG is fine on the rig), standing on its bottom, slot up; pin hole teardrop.
- **Checks:**
  - printability;
  - the stack (body + crimp) = `COUPLER_STACK`;
  - it passes nothing it shouldn't. The crimped loop must pass a Ø`BULKHEAD_TENDON_HOLE_D` hole; check the crimp sleeve OD from `CRIMP_SLEEVE` and flag it as unverified (T0).
- **Renders:** iso with the pin and two loops drawn as thin tori or bent rods, and the print pose.

### drive_v0 tweaks (provisional block, motors not measured yet)
- Add **4 × M3 clearance holes** (`SCREW_CLEAR["M3"]`) in the base corners, ≥ 3 mm from edges and clear of the cradle, face plate, pillar and socket block. The rig screws the drive down through them.
- Add a **hanging slot** through the base under the spool's winding: at x = `WIND_X`, y from −(r + 2.5) to +(r + 2.5), 4 wide. A tendon can then hang straight down from either side of the spool for T2/T3 (drive unscrewed from the rig and clamped at the bench edge).
- Keep everything else. Re-export.
- In its README, replace the "No tension adjuster yet …" line with D-032 (tension via the coupler loop + firmware homing), and add the T2/T3 setup in one short paragraph.

### stage1_rig_v0 (the bench rig for tests T2–T5 and the cord tuning)
**Frame:** rig axis +Y from the drive toward the finger; deck top at z = 0; the downstream tendon line at x = 0, **z = H_T = drive_v0's `AXIS_Z − SPOOL_R_OPTIONS[1]` (9.5)**. Import drive_v0, coupler_v1, and knuckle_block_v1 + finger_v2. Fall back to `palm_layout_v0.make_block` + finger_v1 only until Agent A's files exist (same interfaces), then re-run with A's files before you report.

In order along +Y:
1. **Drive:**
   - drive_v0 screwed down with 4 × M3 into pilots (`SCREW_PILOT["M3"]`) in the deck;
   - yawed **4.4°** (the index's forearm comb bend, `research/calcs/phase2_checks.py` `COMB_BEND`) so its tendon reaches the comb at 4.4° to the rig axis;
   - its front socket stays empty (in the forearm this span is free tendon).
2. **Comb post:**
   - a 1 × 2 PTFE liner stub (`LINER_D` bore, 3–4 mm long) on the tendon line;
   - rounded mouths;
   - its front face is the "comb face" (the forearm's y = −47).
3. **Coupler run:**
   - exactly `−WRIST_BAY_END − WRIST_BULKHEAD_T` (42 mm) from the comb face to the bulkhead post's rear face;
   - an **engraved mm scale** on the deck beside the run: 1 mm ticks, 5 mm ticks longer, numbers every 10, zero at the bulkhead;
   - marks for "open" (coupler ≈ 0.5 mm from the bulkhead), "closed" (+ `TENDON_TRAVEL`) and "comb limit" (42 − `COUPLER_STACK`). This is where T5 and Q16 read the real travel and margin.
   - Check the coupler's swept envelope (`COUPLER_W` × `COUPLER_STACK`, over the full travel) clears everything by ≥ 1 mm.
4. **Bulkhead post:**
   - `WRIST_BULKHEAD_T` (5) thick;
   - a Ø`BULKHEAD_TENDON_HOLE_D` tendon hole on the line, rounded or chamfered on the bay side;
   - the sheath's end bears on its **front** (hand-side) face.
5. **Sheath channel:**
   - **the index's palm route made flat**: `SHEATH_LEAD` (3) straight; an arc R `SHEATH_BEND_R_MIN` (25) of 21.28°; 40.63 straight; an arc of 21.28° the other way (total 42.56°, the index's; `tendon_routes.finger_route("index")`); `SHEATH_LEAD` straight into the block's socket mouth; then the socket's 10 mm to its floor.
   - Sheath centre at H_T.
   - Open-top U groove (width `SHEATH_TUNNEL_D`) in a raised rib (walls ≥ 2), with 3–4 printed bridges over it at the arcs to hold the sheath down. The sheath threads under them, and the arcs stay visible so a kink can be seen.
   - Report the sheath's cut length (lead + arcs + straight + lead + socket depth).
   - Check the groove's bend radius and total bend from the CAD path.
6. **Knuckle block mount:**
   - a shelf like the frame's under the block's notch, top at H_T − (Z_T − Z_NOTCH) (= 5.4 above the deck), spanning the notch (block frame y −28 to `Y_NOTCH`);
   - 2 × M3 clearance holes at `BLOCK_INSERTS` through shelf and deck, counterbored from the deck's underside with cone roofs (they print on the bed side);
   - the block's tendon line lands on H_T;
   - **the deck ends at the shelf's front**, so the block's fork and the finger hang free as in the hand;
   - check finger_v2 0–90 / 0–90 against deck, shelf, rails and rib: report the first contact (the fist may touch the deck's front edge, like the palm).
7. **Rails:**
   - 2 L-section rails under the deck sides (separate prints, on their foot, support-free), ≈ 45 mm tall, so the MCP axis is ≈ 65–70 mm above the bench;
   - a kitchen scale (pan ≤ 30 mm high) then sits on the bench under the fingertip and meets the pad between MCP ≈ 40° and 80°, with card shims setting the pose. Report the pad height above the bench at a few poses (0/0, 45/20, 80/11, 90/14) so the test sheet can use them.
   - Feet flanges for C-clamps; M3 screws deck → rails.
8. **Fit and size:** deck and rails each fit the X1E bed (256 × 256). Prefer one deck print. Fixture material PLA or PETG (rule 19a: fixtures PLA; the drive block itself is PC).

- **Checks:**
  - the comb hole, bulkhead hole and sheath centre on one line and height (report offsets);
  - the 42 mm run;
  - groove radii and bends;
  - coupler sweep clearances;
  - finger clearances;
  - printability of deck and rails in their print poses;
  - all solids valid.
- **Exports:** STEP per printed part + STL in print pose; an assembly STEP (drive_v0 + motor dummy, coupler at open and at closed, bulkhead, sheath as a swept Ø4 tube, block, finger_v2 at 0/45/90) for Fusion.
- **Renders:** iso, top (the scale readable), side; a close-up of the coupler run.
- **README:**
  - parts to print (material, pose);
  - bought parts: sheath cut length, screws (count and lengths), liner stubs, crimp sleeves, Ø2 × 5 coupler pin;
  - assembly order;
  - how to read the scale;
  - setups for T2/T3 (drive off the rig), T4, T5 (scale under the tip) and the cord tuning; point to `research/bench/stage1_test_sheet.md` for procedures;
  - unverified items.

---

## Agent C: make the rest of the repo match D-032 and D-033 (text and the forearm layout)
Owns: `cad/forearm_layout_v0/` (script, README, renders, export), `research/calcs/phase2_checks.py`, `research/calcs/bom.py` + `docs/Odin_Pro_V1_Parts_List.xlsx` (regenerate: `uv run --no-project --python 3.12 --with openpyxl python research/calcs/bom.py --xlsx`), `research/trade-studies/02`, `10`, `12`, the new `13`, `research/README.md`, `notes/DESIGN_RULES.md`.

1. **forearm_layout_v0:**
   - remove the barrel adjuster envelopes (`ADJ_LEN`, `Y_ADJ`, `adjuster_*`);
   - each coupler's travel envelope runs from just behind the bulkhead's bay face (y = −5 − 0.5) over `COUPLER_STACK + TENDON_TRAVEL` toward the comb, Ø `COUPLER_W`;
   - the bulkhead's holes are tendon holes Ø`BULKHEAD_TENDON_HOLE_D`, and the sheaths now end at the wrist plane (y = 0) against the bulkhead;
   - the params-agreement check for `WRIST_BAY_END` uses bulkhead + `COUPLER_STACK` + `TENDON_TRAVEL` + `COUPLER_MARGIN`.
   - Re-run it. Report coupler-to-coupler and coupler-to-wall clearances, and anything else that changed. Re-render only the renders that show the bay; update its README.
2. **phase2_checks.py:** the bay-room line uses `P.COUPLER_STACK` / `P.COUPLER_MARGIN` (6.5 mm spare, ≈ 5.7 after 0.8 mm stretch). Re-run and report the changed output lines.
3. **Studies:**
   - **10:** terms (drop "barrel adjuster"; add "sheath stop on the bulkhead"); the §1 table; the §4 zone table (bay: couplers + hand connector; the first 8 mm is now spare coupler room); §5 adjuster clearances; §6 tendon path; §8 tension/service and hand-removal steps (unhook coupler pin → loops slide back through the Ø2.2 holes with the hand); §12 item 3 and §13 `WRIST_BAY_END` (now PROVISIONAL, with the D-032 note).
   - **12:** §7 (sheaths stop against the bulkhead's front face), §10 travel paragraph (6.5 mm spare), §12 table row.
   - **02:** a one-line "refined by D-032" note where it plans the screw-adjusted sheath stop.
   - Keep each study's style.
4. **New study `research/trade-studies/13-stage1-hardware.md`** (team-facing, plain language: "In plain terms", Terms, sections, sources). It covers:
   - (a) **per-joint return cords (D-033):** why (rule 33, 04a's pinch pose), the model and the ratios from `return_cords.py` (run it, quote its table), what the parts give, the starting choice and how the bench tunes it, the cost to grip;
   - (b) **tendon tension hardware (D-032):** why a sheath-stop adjuster can't work in fixed tunnels (the bike comparison: a bike's housing can bow), the bulkhead-face sheath stop, the crimped loop, the clevis coupler, the bay budget (42 = 10 + 25.5 + 6.5), the hand-removal steps, creep handled by homing and re-crimping;
   - (c) a short pointer to the rig (`cad/stage1_rig_v0/README.md`) and the test sheet.
   - Mark E/C/S values like the other studies. Add it to `research/README.md`.
5. **DESIGN_RULES:**
   - amend rule 12 ("a way to take up slack on every tendon: here firmware homing + a re-crimpable end loop; see 34");
   - add **34**: "a sheath-stop (barrel) adjuster only changes tension where the sheath can change its path (bow); in fixed tunnels put length adjustment on the tendon itself, or let the drive take it up (D-032)";
   - add **35**: "per-joint return cords: the closing path is set by each joint's cord stiffness × arm² against its tendon arm; for finger_v2 the PIP cord needs 3–7 × the MCP cord's stiffness (return_cords.py, D-033)".
6. **BOM:**
   - elastic cord line → "round elastic (beading) cord 0.6 / 0.8 / 1.0 / 1.2 mm, one per finger joint (D-033)";
   - add **M2 × 6 countersunk screws** (2 per finger incl. thumb = 10, + spares);
   - the M3 countersunk line's note → "the 4 knuckle-block MCP cord anchors + the thumb's";
   - crimp sleeves note → "finger tendon end loops (≈ 1.0 ID; D-032) + drive loops";
   - add **fishing crimping pliers** (≈ $4–8, AliExpress, or check the school, Q1);
   - the Ø2 pin line note → add "+ 5 × Ø2 × 5 coupler pins (D-032)".
   - Regenerate the xlsx; report the new base total.
- Don't touch `cad/drive_v0`, `cad/finger_*`, `cad/knuckle_block_v1`, `cad/coupler_v1`, `cad/stage1_rig_v0`, `notes/DECISIONS.md`, `notes/OPEN_QUESTIONS.md`, `notes/STATUS.md`, `params/`.

---

## Agent D: the Stage 1 test sheet
Owns: `research/bench/` (new): `stage1_test_sheet.md`, `stage1_results.md` (a blank results template), and a printable team copy `docs/Odin_Pro_V1_Stage1_Test_Sheet.docx` built by a generator `docs/build_stage1_test_sheet.py` (use `tools/docx_helpers.py`: "In plain terms" boxes, glossary, tables; run it with `uv run --no-project --python 3.12 --with python-docx python docs/build_stage1_test_sheet.py`).

- Read `research/trade-studies/09-build-stages-and-tests.md` (T2–T5 and their pass numbers), `firmware/bench_stage1/README.md` (the real serial commands: use them by name), this brief (the rig's features), `cad/finger_v1/README.md` (the five hand-pull tests), `research/calcs/return_cords.py` (run it) and `notes/OPEN_QUESTIONS.md` (U3, U4, U6, U7, U9, U10, U14, U15, U17).
- For each test: what it answers, the equipment, the setup (with the rig features in this brief), step-by-step procedure, what to write down (a table), the **pass number** from study 09 (keep its wording), and **where the result goes** (which param or file changes, which unknown it closes).
- **Tests:**
  - **T0 (only what Stage 1 needs):** caliper the motor (→ `params/N20`, re-run drive_v0), crimp sleeves (→ `CRIMP_SLEEVE`), cords.
  - **C1 cord calibration (new):** hang 50 / 100 / 200 g on 50 mm of each cord size and measure the stretch → E·A per size.
  - **Hand-pull checks** on finger_v2 before the motor: free close, stops, return.
  - **T2:** drive off the rig, clamped at the bench edge, tendon hanging through drive_v0's base slot; water bottles of known mass.
  - **T3.**
  - **T4:** the raise-and-lower (hysteresis) method, η = √(F_lower / F_raise), μ = ln(F_raise / F_lower) / (2 × total wrap). With the tendon pulled through the whole rig path (comb 4.4° + sheath 42.6° + finger), finger straight and taped fully bent; also the sheath alone. Pass ≥ 70 % fully bent.
  - **Coupler travel and stretch (Q16, U17):** read the coupler on the rig's mm scale at open and fist, and with a 40 N pull; check it stays ≥ 1 mm from the comb limit.
  - **U15 closing path and cord tuning:** film the finger closing slowly from the side against a grid (phone, 60 fps); read MCP and PIP angles every few frames. **Target: PIP 9.5–13° when the MCP reaches 80°, and PIP ≤ 0.2 × MCP below MCP 60°.** Start with 2 × 1.0 mm PIP + 0.8 mm MCP. A tuning table: PIP too high → more PIP pre-tension or a stiffer PIP cord, or a softer MCP cord; too low → the opposite. Record the final cords and pre-tensions, and send the measured path to Claude to re-score study 04a (its straight-path assumption).
  - **T5:** tip force on the kitchen scale vs current at the rig's poses (card shims), close/open time, then 1,000 and 10,000 cycles with the firmware.
- **Safety notes:** current-limited bench supply, fingers clear of the spool, eye protection when loading the tendon to 40 N.
- Plain language throughout, every term explained the first time (glossary). The .docx is an original document: no "v1/v2" history, no references to earlier versions.
- Don't touch any other file.
