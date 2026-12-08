# Status — Odin Pro V1 physical design

_Last updated: 2026-12-01, end of session 13. **Phase 2 accepted (Q15). Phase 3, printable and documented so far:**_
- _the Stage 1 rig (session 6);_
- _the real thumb (session 7, D-034, accepted);_
- _the real palm frame (session 8, `cad/palm_frame_v1`, D-035);_
- _the forearm's wrist end (session 9, `cad/forearm_wrist_v1`, D-036) and battery cradle (`cad/battery_cradle_v1`, D-037)._

_**Also session 9 (the "no measurements needed" work Ahaan asked for):**_
- _the part breakdown and the assembly procedure;_
- _Documents 1–3 as team .docx, with the physical audit;_
- _the hand firmware (compiles, not run);_
- _the aluminium stand plate (`cad/stand_plate_v1`)._

_**Sessions 10–11:** the mechanical release is designed and documented (D-038). It uses the 2-screw lid with pull-tab coupler pins, and index has a plain pin pushed out with a 1.5 mm key. The hinged lid was built, then dropped. Documents 2–3 now match the firmware._

_The whole hand is real parts. The rest of the forearm waits on the motors (T0) and the forearm thickness (Q14). **Next session: `notes/handoffs/2026-11-28_after-release.md`** (measurements, unchanged). **Session 12 (2026-11-30, cloud):** Ahaan asked for a simplified "study hand" built natively in Fusion with a readable timeline, plus a Fusion project tidy-up: handoff for a local session with Fusion open: `notes/handoffs/2026-11-30_simplified-hand-fusion.md`. **Session 13 (2026-11-30 to 12-01, local with Fusion):** the study hand is built (D-039): 16 simplified Fusion designs with readable timelines in Odinv1/study_hand, a 28-joint assembly and a study-vs-real overlay (`study/simple_hand/`). Also: the real-part history test (`study/real_history/`, Q24), the Fusion tidy-up (71 files archived) and the old-model pseudocode exercise for the team (`docs/`). **Next session: `notes/handoffs/2026-12-01_study-hand-done.md`** (open: Q23 power grip and thumb). **Then either** the measurements (`2026-11-28_after-release.md`) **or** the real-part mirrors Ahaan asked for (`2026-12-01_real-part-mirrors.md`, Q24)._

_**2026-12-07, print tolerances:** Ahaan printed the coupon in PLA (100 % infill) and caliper-measured it (`research/PLTWTolerances.xlsx`, tenths of an inch). Holes of 4 mm and up print about 0.1 mm small, slots print true (so the finger fork slot is fine on its side), and a round sideways hole sags about 0.6 mm (the hand's sideways holes are all teardrops already, rule 18a). Holes under 3.5 mm were too small for the calipers: **next is the 10-minute pin test** (`research/print-fit-inventory.md`, "What the PLA coupon showed"). No `params/` change. **Next session: `notes/handoffs/2026-12-07_mirrors-and-tolerances.md`** (mirror jobs 4b to 7 after two short re-runs; Ahaan's scope: a rough working model is fine this year)._

## How to resume (fresh agent or after compaction)
1. `CLAUDE.md` (loads automatically): rules and folder layout.
2. This file: where things stand.
3. **The latest handoff in `notes/handoffs/`:** what to do next and where to stop.
4. `notes/DECISIONS.md`:
   - D-012 to D-023: Phase 1, accepted;
   - D-024: hand frame;
   - D-025: materials;
   - D-026: battery cradle;
   - D-027: forearm layout;
   - D-028: fingertips and thumb;
   - D-029: palm build (frame + knuckle blocks + thumb base) and wrist screws;
   - D-030: thumb click-stops;
   - D-031: thumb tendon route (accepted);
   - D-032: tendon tension without barrel adjusters (sheaths stop on the bulkhead, crimped loops, clevis coupler);
   - D-033: one return cord per finger joint, set with clamp screws;
   - D-034: the real thumb: a free MCP pulley, a two-piece carrier held by a collar, click-stops in the module face (accepted 2026-11-25, Q18);
   - D-035: the real palm frame: the thumb base held by two M3 screws through ears, a second (M2) screw on the index knuckle block (decided by Claude within "function first"; Q19: Ahaan accepted the looks);
   - D-036: the forearm's wrist end: a printed collar (bulkhead + bay floor and walls) and a top half-shell lid (split chosen by Ahaan, details by Claude); the future tray must match its tongues and joint screws;
   - D-037: the battery cradle: recessed plate contacts, both pack terminals at the rear;
   - D-038: the mechanical release: the 2-screw lid, pull-tab pins on four couplers, and index's plain pin pushed out with a 1.5 mm key (`cad/coupler_v2`). A hinged lid was built and dropped.
5. `notes/DESIGN_RULES.md`: rules learned from calcs and CAD. Read it before designing any part.
   - 8a and 18a–c: support-free printing;
   - 19a–f: materials;
   - 21–26a, 27–28: thumb and palm;
   - 29–31: printing palm parts standing;
   - 32–33: tendon routes and closing paths;
   - 34–35: no sheath-stop adjusters in fixed tunnels; per-joint cord stiffness ratios;
   - 36–39: the real thumb (pulley on the pin, offset cord, click-stops in the face, module screws designed with the frame);
   - 40: mounting a module in a cradle (removal direction first, then the screws);
   - 41–43: the forearm (pad countersunk screws in thin walls; a plug must pass every opening it goes through; screw seats never face the bed);
   - 44–45: check moving parts with their real shapes over every pair of positions; no roll stiffness between two pulls on one line, and the pull needed to free a loaded loop;
   - 46–47: a stop near a hinge axis multiplies the push at the lid's edge; check release features against the lid's fixed screw tabs.
6. `notes/OPEN_QUESTIONS.md`: open team questions (incl. Q13 school checks, Q14 forearm thickness) and unknowns U1–U28.
7. `research/README.md`: index of the trade studies (`01–13`, `04a`). Read a study only when working on its topic. `notes/briefs/`: the design briefs given to subagents.
8. `notes/PROJECT_BRIEF.md` and `Inputs/` only for background.

## Where we are
**Phase 0 — Intake: DONE. Phase 1 — Architecture: DONE and accepted (Ahaan, 2026-11-22).**
- Summary for the team: `docs/Odin_Pro_V1_Phase1_Architecture.docx`.
- Parts list: `docs/Odin_Pro_V1_Parts_List.xlsx`. Base order ≈ $254–483 (mid ≈ $368) against the $350 cap, incl. D-026, the thumb and the palm frame hardware (2026-11-25); the real cart decides (Q9).

**Phase 2 — Dimensions: DONE (sessions 2–5) and accepted (Ahaan, 2026-11-24: Q15–Q17).** Settled:
- **`params/odin_params.py`:** master parameters, frame D-024 (+X little finger, +Y distal, +Z dorsal; thumb side −X, `P.RADIAL`).
- **Finger (`cad/finger_v1`):**
  - Prints on its back with **no supports** (heel stops, teardrop holes).
  - Fingertip end corners **R4.5** (D-028).
  - **Print v1, not v0.**
- **Thumb (D-015, D-028; study 04a):**
  - Pivot (−41.9, 54.5, −7.5), splay 21.5°, tilt 26.3°, carrier 6.3 mm bent 17.8°, twist −194.7°, fork −57.0°.
  - Click-stops 163.3° / **38.1°** (passes 37.5–38.5); links 24.7 / 31.2 mm.
  - Margin **+0.010**: pinch +0.01, tripod +0.09, key +0.03. This counts the real fingertip shapes; the model matches the CAD within 0.03 mm.
  - Thin, so the opposed stop is built adjustable and the rig decides.
  - `python -I research/calcs/thumb_kinematics.py --check` (≈ 2 s) re-checks everything.
- **Thumb rig (`cad/thumb_rig_v0`): ready to print.**
  - Pinch and tripod are clear at the 04a poses (CAD tip gaps 0.14 / 0.32 mm, model 0.2 / 0.3).
  - The knuckle clears the palm 0–60° at both stops.
  - The key grip touches the index's first segment, as expected.
- **Forearm (D-027, study 10, `cad/forearm_layout_v0`): layout B.**
  - From the wrist back: a wrist service bay (adjusters, couplers, hand plug), the 5 drives across the arm in one removable frame, cells under a top hatch, the boards beneath them, and an end cap with the stand mount.
  - 230 mm long; the drive bay is +4 / +3 mm over human size.
  - ≈ 593 g.
  - Values in params (`FOREARM_*`, `WRIST_*`, `DRIVE_*`); the script checks it agrees with them.
- **Materials (D-025, study 11):**
  - PETG on the X1E for the hand and shell; PC for spools and the drive frame; TPU 95A pads; PLA for fixtures only.
  - Aluminium plates are machined by the shop teacher from our Fusion files and drawings: the stand plate first.
- **Battery (D-026):** two removable 18650 cells in a printed cradle (contacts ≥ 5 A), external 2-bay charger.
- **Palm and wrist (D-029, D-030, D-031; study 12, `cad/palm_layout_v0`):**
  - Frame printed standing on its wrist face (62.5 × 43.3 tapering into the 77.7 × 26 palm).
  - 4 identical knuckle blocks on their backs, 2 M3 each from the palm side.
  - Thenar module split in two, holding the pivot and idler 1.
  - Wrist: 4 × M3 from the forearm's bay into inserts in the hand, 2 dowels, harness slot on the back side.
  - Sheath fan-out 13–43° (arc–straight–arc at R 25).
  - **Thumb tendon:** idler onto the swing axis, then a 7.5 mm MCP sector (the axis passes only 1.9 mm from the MCP pin).
  - **All CAD checks pass:** fingers 0–90°; the thumb at both stops (±2°), through its swing and in the grip poses; walls ≥ 1.6 mm; support-free prints (small leftovers listed in study 12 §9). 04a `--check` is unchanged: +0.010.
- **Phase 2 checks (`research/calcs/phase2_checks.py`):**
  - pinch 4.3–5.4 N (target 3); tripod 8.5–11 N (8); power ≈ 52–54 N (25); bottle held; key 6.6–8.5 N (firmware limits it);
  - **device ≈ 802 g** (hand 219 + forearm 583, after D-032) against 1000 g; centre of mass 161 mm in front of the stand face;
  - stresses ≤ 4.2 MPa peak in printed parts; heat passes by layout.
- **Fusion:** every part's STEP is in Ahaan's project **Odinv1**, one folder per `cad/` folder, kept current with `tools/fusion_sync.py`.
- **Also ready:**
  - `cad/coupon/` (print first);
  - `cad/drive_v0/` (Stage 1 drive; update `params/N20` from calipered motors first);
  - `firmware/bench_stage1/` (compiles; not yet run on hardware).

**Phase 3 — Real parts: STARTED (session 6). Stage 1 rig done** (study 13, `notes/briefs/2026-11-24_stage1-parts.md`):
- **Checkpoint answers (Ahaan):** Phase 2 set and D-029–D-031 accepted; one return cord per joint (Q17); Q16 settled by D-032.
- **D-032, tendon tension:** the planned barrel adjusters couldn't work (a sheath in fixed tunnels only slides along its own path). Sheaths now stop on the forearm bulkhead's face round a Ø2.2 hole; finger tendons end in crimped loops; coupler = printed clevis + flush Ø2 × 4 pin through the finger's crimped loop and the drive's knotted loop. Stack 12 mm → **4.5 mm spare travel** in the unchanged bay (3.7 after stretch). Creep: firmware homing, else re-crimp.
- **D-033, return cords:** `research/calcs/return_cords.py`: the PIP cord needs ≈ 3–7 × the MCP cord's stiffness to give 04a's pinch pose (80° / 11°). Parts give 1.4–7.9 × (1–2 PIP strands, cords 0.6–1.2 mm); start 2 × 1.0 PIP + 0.8 MCP and tune on the bench.
- **`cad/finger_v2`** (print this finger): finger_v1 + per-joint cord lanes and M2 clamps. Same outer shape (pad point identical), 0 mm³ clash 0–90°, stops 2.5° / 2.0°, support-free.
- **`cad/knuckle_block_v1`**: the real block (×4 hand, ×1 rig); interfaces identical to the palm layout; M3 × 6 cord anchor; socket floor 4.2 MPa at 40 N; walls ≥ 1.6 (inserts to side face exactly 1.6: watch the coupon's insert size).
- **`cad/coupler_v1`**: 4 × 5 × 5.3 clevis, PC; body carries ≈ no load.
- **`cad/stage1_rig_v0`**: deck + two 75 mm rails; drive_v0 yawed 4.4° to a lined comb; 42 mm coupler run with an engraved mm scale (open 0.5, closed 26, comb limit 30); bulkhead post; the index's palm route made flat (2 × R25, 42.56°, sheath 75.2 mm); block shelf with a fist slot. Tendon line offsets 0.00; fist stops at 90/87 like the palm. Pad heights for the kitchen-scale test in its README.
- **`cad/drive_v0`**: + 4 base screw holes and a hanging slot for T2/T3 (still waits for calipered motors).
- **Test sheet:** `research/bench/stage1_test_sheet.md` + printable `docs/Odin_Pro_V1_Stage1_Test_Sheet.docx` (T0, C1 cord calibration, H1 hand-pull, K1 coupler travel, T4, U15 closing path + tuning, T2, T3, T5); blank `research/bench/stage1_results.md`.
- **Firmware:** `guard <ms>` command for held-load readings (compiles; not run on hardware).
- **Consistency:** forearm layout re-run without adjusters (all checks pass), studies 02/08/10/12 + new 13, rules 12/34/35, parts list (base ≈ $251–477, mid $364).

**The real thumb (session 7, `cad/thumb_v1`, D-034, brief `notes/briefs/2026-11-24_thumb-base.md`). Printable and documented; it goes into the real frame (not designed yet).**
- **Parts:** `thenar_module_a` / `_b` (two halves, each printed on its split face), `carrier` + `carrier_spigot` (glued and pegged), `thumb_pulley` (PC), `thumb_proximal`, `thumb_distal` (finger_v2's links at the thumb lengths). Mass ≈ 16.7 g.
- **Free pulley on the MCP pin** instead of the fixed sector: same 7.5 mm arm and route, no sliding on plastic.
- **Click-stops in the module face:**
  - the lateral stop is printed;
  - the opposed stop is an M3 set screw, ≈ 4.9° per turn;
  - the M4 plunger holds ≈ 63–115 N·mm (≥ 51 needed);
  - the A3144 and magnet; a Ø2 lock pin.
- **The carrier** is held by a collar trapped between the module halves.
- **Return cords:** the MCP cord runs 2.7 mm off the tendon plane. The IP rest stop is an M2 set screw, ≈ 1.8° per turn, from −1.8° to > +4°.
- **Checks:**
  - all motion 0 mm³ (both stops, opposed ±2°, MCP −2…60°, IP 0…80°, the whole swing), and against the layout frame;
  - tendon arm 7.50 mm; travel 7.9 / 17.7 mm;
  - 04a `--check` +0.010.
- **Module boss R 11.5** (was 10), with a flat trim. palm_layout_v0 reads it from params and all its checks pass.
- **Not done:** the module's screws into the frame, designed with the real frame (rule 39).
- **Parts list:** M2 set screws, M3 × 12 set screw, M2 × 12 countersunk, dowel lengths, epoxy, M4 tap if needed. Base ≈ **$253–481, mid $367**.
- **Fusion:** `thumb_v1` uploaded; the palm layout's frame, module and carriers have new versions.

**The real palm frame (session 8, `cad/palm_frame_v1`, D-035, brief `notes/briefs/2026-11-25_palm-frame.md`). Printable and documented.**
- **Frame:** palm_layout_v0's frame built round the real parts. It prints standing on its wrist face, support-free, on the X1E. 69.6 g.
- **Thumb base mount:**
  - The frame wraps the module only on its little-finger side, so the module (with the thumb on it) comes out sideways toward the thumb (psi 102 ± 5°).
  - One ear per module half, 2 × M3 × 10 socket-head screws with washers (heads on the thumb side) into M3 inserts in the frame. They pull the module into its cradle.
  - Thumb service with the hand assembled: unpin the thumb coupler, 2 screws, lift out on the tendon and wire tether.
  - Looks: one ear stands ≈ 5 mm above the back of the hand, and the thumb base is ≈ 12 mm longer toward the wrist (Q19).
- **The seat needs no 45° roof:** its axis is 33.5° from the print's vertical (rule 29 refined).
- **Index knuckle block variant:**
  - It is knuckle_block_v1 minus the thumb's clearance cut, which takes its thumb-side insert. So it is held by its other M3 and an M2 × 6 at (−4.5, −18).
  - Holding check, worst case a 20 N knock at 45/45: M3 77 N, M2 46 N (limits 100 / 60; one screw alone gave 264 N).
- **Wires:**
  - the A3144 leads run in a channel into the gallery;
  - the hub clearance is 3.5 mm wider on its open side for the thumb pad's wire loop (a reservation);
  - the gallery corners print support-free, and its port ends neck to Ø3;
  - gallery walls to the outside ≥ 1.71.
- **Checks (all with the real parts, `export/frame_report.txt`):**
  - fingers 0–90°: 0 mm³; the thumb at both stops, ±2° and through the swing: 0 mm³; grip poses unchanged;
  - removal path 25 mm: 0 mm³; all 7 tool lines clear;
  - rule 30: 0 mm³, except one accepted patch (the index tunnel 0.99–1.05 mm from the hub clearance);
  - channel walls ≥ 2.02;
  - 04a +0.010;
  - hand 219 g, device 802 g.
- **Accepted below the rules:**
  - that index tunnel patch;
  - the thumb sheath's stop face at 42°;
  - the index M2 counterbore 0.85 mm from the thumb's grown cut (1.45 from the real thumb).
- **Parts list:** 13 M3 inserts per hand, mount screws and washers, the index M2 × 6. Base ≈ **$254–483, mid $368**.
- **Fusion:** `palm_frame_v1` uploaded (frame, index block, two assemblies); thumb_v1's module halves and assemblies have new versions.

**The forearm's wrist end (session 9, `cad/forearm_wrist_v1`, D-036, brief `notes/briefs/2026-11-25_wrist-end-and-cradle.md`). Printable and documented.**
- **Parts:**
  - **Collar** (PETG, printed standing on its wrist face, no supports): the 5 mm bulkhead + the service bay's floor and walls up to z 2, y 0 … −47; one ruled loft 62.5 × 43.3 → 70.15 × 51.96.
  - **Lid:** the bay's top half-shell, held by 2 × M3 × 8 countersunk screws through its sides near the front. It carries the mode switch + LED at y ≈ −28 on a plug-off lead.
- **Wrist face:**
  - 4 × M3 × 10 socket-head screws with washers into the hand's inserts;
  - 2 × Ø3 × 10 dowels;
  - 5 Ø2.2 tendon holes along the comb→wrist lines;
  - a 27.5 × 6 harness opening so the hand's 12-pin PH plug passes through. Its header sits on a small board just behind the opening.
- **Joint to the future palmar tray:** 4 × M3 × 8 countersunk along X, staggered (y −42.0, z −2.7) / (y −35.8, z −8.5), into inserts in two tray tongues that reach to y −32 (`TRAY_TONGUE`, `COLLAR_JOINT_SCREWS`). Every countersunk screw has a 1 mm inner pad (`CSK_PAD`, rule 41).
- **Checks (`export/wrist_report.txt`, `--full`):**
  - against the real palm frame: outlines within 0.020 (both wrist faces chamfered 0.4, `EF_CHAMFER`), overlap 0, hole offsets ≤ 0.004, each sheath end on solid face;
  - coupler envelopes 0 mm³ (smallest gap 1.37);
  - plug path 0.75;
  - L-key swing: upper wrist screws 266°, lower 99°;
  - walls ≥ 1.6;
  - sheath end 4.56 MPa at the burst;
  - collar + lid 40.7 g.

**The battery cradle (session 9, `cad/battery_cradle_v1`, D-037). Printable and documented.**
- 42.8 × 78 × 20.6, PETG, printed on its bottom with no supports. Two cells 20.6 apart, dropped in from above.
- Recessed plate contacts, 71.2 mm face to face: + and − at the rear, series link + BMS middle tap at the front. Ribbon pull-tabs, an NTC pocket, moulded polarity marks.
- 2 × M3 tabs (`CRADLE_SCREWS`) for bosses on the future tray.
- **Checks:**
  - cells 64.8–65.2: 0 mm³;
  - springs 4.6–5.2 N (DEFAULT sizes);
  - 3 g bump OK;
  - walls ≥ 1.6;
  - 1.86 mm to the layout shell;
  - ≈ 26.5 g (+10 g over the layout).
- Device ≈ 812 g (E).

**Parts list:** + the JST-PH 12-pin set, thin-wall 22 AWG wire, ribbon, 4 contacts per pack, the screw and insert counts. Base **$264–504, mid $384** (with the stand plate's M4 screws and inserts); it straddles the $350 cap, so the real cart decides (Q9).

**Fusion:** `battery_cradle_v1` and `forearm_wrist_v1` uploaded.

**Team documents and firmware (session 9, brief `notes/briefs/2026-11-25_docs-firmware-plate.md`; every .docx is made by its `docs/build_*.py`, so change the generator, not the file).**
- **Part breakdown** (`docs/Odin_Pro_V1_Part_Breakdown.docx`): 49 rows in 9 modules, with masses read from the CAD reports (printed hand 166.5 g) and fastener counts summed from one table.
- **Assembly and tendon-tensioning procedure** (`docs/Odin_Pro_V1_Assembly_Procedure.docx`, ≈ 20 pages): 10 build steps and 6 service jobs, each with a check and a pitfall.
  - Writing it showed that **a crimped loop can't be re-crimped to take up creep** (a loop uses ≈ 10 mm of tendon). Homing takes up creep within the spare travel; then the team fits a new tendon (D-032 refined, rule 12).
- **Document 1, the hardware design spec** (`docs/Odin_Pro_V1_CAD_Hardware_Design_Spec.docx`, ≈ 55 pages):
  - the whole device as it is now;
  - Appendix A is the **physical audit** of the team's first spec (`research/document1_audit.md`): 164 items, 22 kept, 94 changed, 18 unknown (each with its test), 30 removed.
- **Document 2 (control rationale) and Document 3 (complete pseudocode):**
  - one pin map (36 ESP32-S3 pins) and one table of 146 constants, each with the test that sets it;
  - the lid's switch lead is a **4-pin** plug (switch + bicolour LED);
  - Document 2 §20 lists what the team must settle.
- **Hand firmware** (`firmware/odin_hand/`, its own PlatformIO project):
  - ≈ 3,600 lines in 15 modules, written from Document 3 with the same names;
  - **compiles with 0 warnings** (flash 21 %, RAM 21 %); **not run on hardware**;
  - safe defaults: pins coast at boot, the watchdog starts first, nothing moves before homing;
  - 24 departures from Document 3 are listed in its README, to fold back into Document 3.
- **Stand plate** (`cad/stand_plate_v1/`): the 6061 plate the shop teacher machines, with STEP, DXF and a dimensioned drawing (details in its README).

**The mechanical release as built (session 11, D-038; the brief's §8b and §9):**
- **The lid keeps its 2 screws** (2.0 mm key). A hinged lid with a magnet catch was built (job R2, reverted). Its 105° stop sits 3.5 mm from the axis while the lid's edge is 67 mm out, so about 2 N at the edge could break it (rule 46). Ahaan: tools are fine.
- **Couplers:** thumb, middle, ring and little have pull tabs (Ø2 × 6 pins). **Index has a flush Ø2 × 4 pin, pushed out 3 mm with a 1.5 mm key from the thumb side.** Its tab ran 1.8 mm into the lid's thumb-side screw tab (rule 47).
  - The key reaches index's pin from 5 mm of index travel on.
  - **Planned removal:** park index at about 7 mm (`arm`, `goto 1 0.27`).
  - **Emergency:** index works unless it is within 5 mm of open.
- **Release:** 2 lid screws out, unplug the switch lead, lid off; then index (key), ring, middle, little, thumb (pull the rings 3 mm); lift each coupler out.
- **Checks with the real couplers:**
  - the wrist end's check 3 passes: ≥ 1.14 mm to fixed parts at rest;
  - bay_check: pairs ≥ 0.68; access 199 / 204 for the four tabbed digits.
  - **Hand removal:** lower wrist screws have 99° of key swing with the couplers out, 31° / 32° with them anywhere. Take the couplers out first.
- **Documents:**
  - Documents 1–3, the procedure (S7 emergency release, S8 re-hooking), the part breakdown (51 rows) and the test sheet (K2 pull and push forces, U30 roll) describe it.
  - Documents 2–3 also now match the firmware: its 22 departures are folded in, the `arm` list is fixed, 149 constants.
- **Parts list:** Ø2 × 6 and Ø2 × 4 pins, a hex key set, CA glue. Base **$268–513, mid $390** (cap $350; the real cart decides, Q9).
- **Fusion:** coupler_v2's index files uploaded; the bay layouts, the wrist assembly and the envelopes have new versions.

**Session 10's coupler work (`cad/coupler_v2`, brief `notes/briefs/2026-11-26_mechanical-release.md`; the lid parts above replace its plan for a hinged lid):**
- **Ahaan's choices:** a tool-free lid plus pull-tab coupler pins (Q21); the lid on a side hinge with a magnet catch (Q22).
- **Ruled out:** a cam letting the bulkhead's sheath-stop face move toward the hand: it can't slacken a tendon in fixed tunnels (rule 34).
- **`cad/coupler_v2`** (replaces coupler_v1; **print this coupler**):
  - body 4.0 × 5.0 × 4.82 with bottom bevels; steel Ø2 × 6 pin, snug in the near wall, running in the far wall; a PC pull tab with a Ø4.5 ring; pull 3.0 mm to free both loops;
  - each digit has its own roll, tab side and ring end (`COUPLER_DIGITS`); release order index, ring, middle, little, thumb;
  - **found on the way:** with their real shapes the v1 couplers overlapped at mid-travel (index/middle, ring/little); the round stand-ins had hidden it (rule 44);
  - checks over every pair of positions (17 × 17, roll ± 10°): couplers ≥ 0.68 mm, fixed parts ≥ 1.12 mm at rest; access from the open top at 249 of 255 ring positions;
  - the Stage 1 rig now carries coupler_v2, with the pull-force test K2 in its README.
- **Open:** the pull force (estimate 4–36 N, U29, K2); roll is held only by the braid's twist (U30); the comb-side rings cost 1.4–2.6 mm of spare travel at full close unless the future comb plate gets pockets; the lid hinge, magnets and switch-lead route (job R2, round `export/bay_keepout.step`).
- **Also:** the thumb's IP pin is Ø3 × 16, as the finger (fork measured 15.2 mm).
- **Fusion:** coupler_v2 uploaded; the rig's coupler files and assembly have new versions.

## What the CAD taught us (design rules 8a, 18a–c, 21–33)
1. **The palm needs a bending cut-out behind the thumb knuckle**, covering the thumb link's first 18 mm (rule 22).
2. The thumb knuckle fork needs tongue clearance behind the pin as well (rule 23).
3. Keyed parts printed upright seat best on a 45° cone (rule 24).
4. **Support-free links:** heel stops, flat-topped teardrop holes, 45° lug chamfers, coaxial liner bores (rules 8a, 18a, 18b).
5. **Check real tip shapes, not just pad points** (rules 26, 26a). With R3 fingertips the thumb's tip corner hit the index pad 3.8 mm before the pads met; R4.5 fixes it.
6. **One fork per part** (rule 27): inner knuckle pins can't be inserted between neighbouring forks, hence the knuckle blocks.
7. **The thumb's tendon needs an MCP sector** (rule 28): its swing axis passes only 1.9 mm from the MCP pin.
8. **Check channels against neighbouring parts' seats too** (rule 30): the first palm run had the index sheath going straight through the thumb base.
9. **A shared return cord closes the joints one after the other** (rule 33): 04a's index path needs a spring per joint.
10. **A sheath-stop (barrel) adjuster can't change tension in fixed tunnels** (rule 34, D-032): adjust the tendon itself, or let the drive take up slack.
11. **Per-joint cords set the closing path by stiffness × arm² against the tendon arm** (rule 35): the PIP cord needs 3–7 × the MCP's.
12. **Count every rigid end that travels** (the rig check): the drive tendon's end moves toward the comb with the coupler, so the stack includes its knot.

## Open problems
1. **Thumb margins (U13):** +0.010 is far inside the model's error. The printed rig decides `THUMB_PHI_OPPOSED`. If no carrier pinches, the fallback is a fixed opposed thumb (D-028 alternatives).
2. **Closing paths (U15, U20):** per-joint cords (D-033) are tuned on the rig to PIP 9.5–13° at MCP 80°. Their path is curved, while 04a scores straight paths: re-score 04a with the measured path. Cord stiffness unknown until C1 (U18). The thumb's IP still needs a tunable rest stop (≈ 0.5° bent at the pinch).
3. **Motor sizes unmeasured** (T0): `params/N20` is DEFAULT.
   - drive_v0 and the forearm layout wait on real motors.
   - If the encoder plug points backward, each drive grows ≈ 6 mm.
4. **Forearm thickness** halfway and near the elbow is assumed (0.80 / 0.85 × width): the team measures it (Q14).
5. **Coupler travel:** 4.5 mm spare (D-032), 3.7 after the estimated stretch (U17). The rig's scale measures it (K1, T5). Crimp sleeve size unverified (U19).
6. **Firmware not run on hardware**; its core 2.x `#if` branches are not compile-tested.
7. **Team questions still open:**
   - Q1 (inventory), Q3 (deadlines), Q4 (EMG subject);
   - Q7 (school Li-ion rules), Q9 (real cart total), Q10 (who orders and pays), Q11 (7.4 V closing);
   - Q13 (school checks: aluminium alloy and thickness, TPU diameter, Form 3 resins, taps and end mills, lathe, AMS, PC fumes), Q14 (forearm thickness, tripod).
8. **Fingertip sensor wiring** waits for the real sensor's tail size; the palm has a reserved gallery. The thumb's wires still need a way across the swing joint (Phase 3).
9. **Holding force:** on 25 % current alone a pinch gives only 1.9–2.5 N (target 3 N), so sustained grips rely on gearbox friction / brake mode (T3).
10. **The real thumb (U21, U22):**
    - its bought parts (A3144, magnet, plunger, M4 threads in PETG) and printed fits are unverified;
    - the glued carrier joint is unproven;
    - the module walls by the flat trim are 0.9–1.2 mm.
11. **The real palm frame (U23, U24):**
    - heat-set inserts in horizontal teardrop holes (the thumb base's mount);
    - the index block's M2 thread-formed in PETG, and its 47 MPa short bearing peak in a sideways knock;
    - the gallery is a reservation until the real fingertip sensor's tail is known.
12. **The wrist end and the cradle (U23, U25–U28):**
    - the JST-PH plug and header sizes and the 4 mm unplug room;
    - the battery contacts' plate, spring and button sizes (they set the slots and the spring travel);
    - the wire size in the cradle's 2 mm slits (thin-wall 22 AWG);
    - countersunk M3 screws into inserts in teardrop holes through padded walls;
    - the bought parts aren't ordered yet, so every one of these is DEFAULT.
13. **The future forearm tray must match the real parts:**
    - the collar's y −47 section;
    - its two tongues to y −32 with 4 inserts at `COLLAR_JOINT_SCREWS`;
    - 2 cradle bosses at `CRADLE_SCREWS` with tops at z 3.23;
    - ≥ 1.2 mm under the cradle for its wires.

    The drive bay gets its own cover, separate from the wrist bay's lid.
14. **Safety: the mechanical release is designed and documented, not tested** (D-038). Unverified until:
    - T3: does the drive hold without power?
    - K2: the tab pull force (U29), index's push force and key reach (U31);
    - U30: the couplers' roll;
    - the coupon (rows F/G): every fit.

## Next actions
1. **(Ahaan) Order early December**, to beat the Chinese New Year slowdown (6 Feb 2027). New in the list: elastic cord 0.6–1.2 mm, M2 × 6 countersunk screws, crimping pliers:
   - build the cart from the spreadsheet;
   - report the total (Q9);
   - say who orders and pays (Q10);
   - check the school's Li-ion rules (Q7).
2. **(Team) Print and test, in this order.** Record results in `research/bench/`.
   1. **Coupon** on the X1E in PETG → fill in `research/print-tolerances.md`.
   2. **finger_v2 + knuckle_block_v1** in PETG on their backs, no supports → the hand-pull checks (H1) and the cord calibration (C1) in the test sheet.
   3. **The Stage 1 rig** (`cad/stage1_rig_v0`: deck, rails, coupler) once the coupon has set the hole sizes; the drive block after the motors are calipered.
   4. **Thumb rig**, per `cad/thumb_rig_v0/README.md`: the palm block on the S5 in PLA with PVA supports; the links and carriers on the X1E.
3. **(Team) Measurements and checks:**
   - Ahaan's forearm thickness halfway and near the elbow (Q14);
   - bend a 2 × 4 PTFE sheath round a 25 mm can with a tendon in it (U14);
   - the Q13 list at school;
   - calipers on the motors when they arrive (T0).
4. **(Ahaan):** order before December. The parts list now also has:
   - the frame's hardware;
   - the wrist end's screws (4 × M3 × 10 socket head + washers, 6 × M3 × 8 countersunk, 4 × M2 self-tapping);
   - the 12-pin JST-PH set;
   - 4 battery contacts per pack;
   - thin-wall 22 AWG wire;
   - ≈ 26 M3 inserts.
5. **(Team):** print the collar and the lid after the coupon, and test-fit them to the printed palm frame: the dowels, the 4 wrist screws, the sheath ends on the bulkhead, the 12-pin plug through the opening. Then:
   - try index's 1.5 mm key behind the lid tab (U31);
   - print one tabbed coupler and one index coupler for K2 on the rig.
6. **(Claude, next session):** `notes/handoffs/2026-11-28_after-release.md`.
7. **Later:** the rest of Phase 3 (forearm tray, covers, cartridge, end cap, wires). Phase 4's Documents 1–3 are written; keep them in step with every change (their generators import params, Document 3's data and the audit).

## Handoff items not yet covered (from `Inputs/...Handoff...md` §4 and §7)
Fold these into Phase 2/3; don't lose them:
- ~~**Physical audit**~~ (`research/document1_audit.md`, Appendix A of Document 1) and ~~**part breakdown table**~~ (`docs/Odin_Pro_V1_Part_Breakdown.docx`): done (session 9).
- **Fastener standard:** heat-set inserts vs printed threads (decide with coupon results).
- ~~**Assembly and tendon-tensioning procedure**~~ (`docs/Odin_Pro_V1_Assembly_Procedure.docx`): done (session 9).
- ~~Wire channels through the wrist and palm~~ (reserved, study 12 §8; finalised with the real sensors).
- ~~Mass estimate for the whole arm~~ (≈ 802 g, `phase2_checks.py`), ~~forearm packing~~ (study 10) and ~~Fusion files~~ (project Odinv1): done.

## Watch-outs for the next session
- Use `P.RADIAL` and `P.thumb_frame()` for anything on the thumb side; never type a bare thumb-side sign or copy thumb coordinates.
- **The thumb base's shared sizes live in params** ("thumb base, Phase 3": `THUMB_BOSS_R` 11.5, `THUMB_MODULE_TRIM`, hub, spigot, collar, plunger/Hall angles). palm_layout_v0's module envelope reads them. `cad/thumb_v1` imports palm_layout_v0 (heavy, ≈ 2 min run; `--quick` skips the motion grids).
- `palm_layout_v0` and `thumb_rig_v0` still import finger_v1 and their own block: the outer shapes equal finger_v2 / knuckle_block_v1, so their checks hold. Real thumb links built from finger_v2 need `y_clamp` 5.2–8.3 on the short distal (the script refuses 11.5).
- Fusion sync: the connector times out on long runs but Fusion keeps going; list the folder afterwards with a read-only script before re-running.
- **Re-run `research/calcs/thumb_kinematics.py --check` after any finger, fingertip, palm or thumb size change**, and the rig script after any thumb change. If the margin goes negative, the thumb must be re-solved.
- **After any hand size change, re-run `cad/palm_frame_v1` (≈ 5 min; `--quick` skips the motion grids; it writes `export/hand_parts.json`, which `research/calcs/phase2_checks.py` reads) and then phase2_checks.** Its rule-30 check catches parts running through each other; it never subtracts keep-outs to hide a thin wall (the layout's check did, and hid one). palm_frame_v1 owns every thumb-vs-frame check; thumb_v1 keeps its own motion checks. palm_layout_v0 stays as the layout model only.
- **The index knuckle block is a variant** (`cad/palm_frame_v1/export/knuckle_block_index*`): print it for the hand's index finger; the plain knuckle_block_v1 is for the other three fingers and the rig.
- **`cad/forearm_wrist_v1` imports the real hand frame from `cad/palm_frame_v1/export/frame.step`** for its joint checks: after any frame change, re-run palm_frame_v1 first, then `forearm_wrist_v1.py --full` (≈ 30 s plain, longer with `--full`). Any new forearm part must match `TRAY_TONGUE`, `COLLAR_JOINT_SCREWS`, `CRADLE_SCREWS` and `CRADLE_BOTTOM_Z` from params.
- If the motor ratio, spool radius or driver changes after Stage 1 tests, update `01`, `07` and the parameters together.
- All AliExpress prices are estimates until Ahaan's cart (U12).
- Commits: Ahaan is the sole author, with no AI co-author lines (CLAUDE.md).
