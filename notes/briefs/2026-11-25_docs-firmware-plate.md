# Brief: paperwork, Documents 1–3, the hand firmware and the stand plate (session 9, second half)

_Written 2026-11-25 by the main session for the jobs in §6. Ahaan asked for the four "no measurements needed" items, with subagents. The facts come from the repo: decisions D-012 to D-037, `params/`, the studies, the cad READMEs. **Don't invent values:** where something is unknown, say so and say how we'd find out (CLAUDE.md). If something can't be done as written, stop and report it with options._

## 1. What's being made
1. **Part breakdown** (`docs/Odin_Pro_V1_Part_Breakdown.docx`): every part of the device in one table.
2. **Assembly and tendon-tensioning procedure** (`docs/Odin_Pro_V1_Assembly_Procedure.docx`): how to build and set up the hand and the wrist end, and how to service them.
3. **Document 1, the hardware design spec** (`docs/Odin_Pro_V1_CAD_Hardware_Design_Spec.docx`), with the **physical audit** of every Rev1 dimension (kept / changed / unknown, and why) as an appendix.
4. **Documents 2 and 3** (`docs/Odin_Pro_V1_Control_Pseudocode_Rationale.docx`, `docs/Odin_Pro_V1_Complete_Pseudocode.docx`): the control behaviour and its reasons, and the complete pseudocode.
5. **The hand firmware** (`firmware/odin_hand/`): the real control program, written from Document 3, compile-tested, not yet run on hardware.
6. **The stand plate** (`cad/stand_plate_v1/`): the aluminium plate the shop teacher machines, with a model, a dimensioned drawing and the Fusion upload.

## 2. Settled (don't reopen)
- **Decisions D-012 to D-037** (`notes/DECISIONS.md`) and every value in `params/odin_params.py`. Study 07 (`research/trade-studies/07-control-changes.md`) is the agreed list of what the control program does differently from Rev1. Studies 05 (EMG) and 06 (electronics, power, pins) give the sensors, boards and pin plan, and `research/components/electronics_power.md` §3.2 the draft pin map.
- **The real parts are the source of truth** for anything physical: the cad READMEs (finger_v2, knuckle_block_v1, thumb_v1, palm_frame_v1, coupler_v1, forearm_wrist_v1, battery_cradle_v1, stage1_rig_v0, drive_v0, coupon), and `cad/forearm_layout_v0` for the forearm parts not yet built (tray, covers, hatch, cartridge, firewall, end cap).
- **Team documents** (CLAUDE.md "How to approach the work"):
  - plain language, short sentences;
  - an "In plain terms" box per main section, a glossary, every technical term explained the first time it appears;
  - **written as original documents: no "Rev2", no "changed from", no lists of what changed** (the audit appendix is the one place that compares to Rev1, because that's its job);
  - unverified numbers marked (DEFAULT, E, "measure in T0");
  - file names without revision numbers.
- **How .docx files are made:** with a generator script in `docs/` (like `docs/build_stage1_test_sheet.py`), using `tools/docx_helpers.py` (`new_document`, `heading`, `para`, `bullets`, `numbered`, `plain_terms`, `decision_box`, `unsure_box`, `table`, `glossary`, `figure`, `save`). Run with `uv run --no-project --python 3.12 --with python-docx python docs/<builder>.py`. To change a document, change its generator, then re-run it. Figures may reuse `cad/*/renders/*.png` and `docs/figures/`.
- **Materials, printers, stages:** D-025 / study 11 (PETG on the X1E, PC next to motors, TPU pads, PLA fixtures only); build stages and tests from study 09 and `research/bench/stage1_test_sheet.md`.

## 3. Jobs 1–2: the part breakdown and the assembly procedure
**Part breakdown:**
- **Columns:**
  - part;
  - module (finger, knuckle, palm, thumb, wrist end, forearm, battery, drive, bench/test);
  - quantity per device;
  - material and printer (or "bought");
  - print pose and supports;
  - fasteners and bought parts it takes;
  - build stage (study 09);
  - file (STL/STEP path);
  - status: "ready to print", "ready once the coupon is done", or "not designed yet: waits on T0 / Q14".
- Cover the whole device: the hand (4 fingers of finger_v2 links, 4 knuckle blocks with the index variant, the palm frame, the thumb's parts), the wrist end (collar, lid, couplers), the battery cradle, and the forearm parts not designed yet (from the layout, marked as such), plus the bench pieces (coupon, Stage 1 rig, thumb rig).
- Add a short count summary: printed parts per material, total print mass (from the READMEs / `hand_parts.json` / the reports), and fasteners by type.
- Prefer a generator that reads the numbers it can from the repo (params, `cad/palm_frame_v1/export/hand_parts.json`, the reports) and keeps the rest in one data table in the script, so the table stays current.

**Assembly and tendon-tensioning procedure:**
- Tools and bought parts first. Then, in order:
  1. after the coupon: drilling and reaming holes, heat-set inserts (temperature, flush);
  2. a finger on its block (pins, liners, return cords and their clamp screws, D-033);
  3. the palm frame: blocks onto their shelves (the index variant with its M2), sheaths into their tunnels;
  4. the thumb module (thumb_v1 README: carrier, collar, pulley, stops, plunger, Hall, lock pin) into its seat;
  5. the wrist end: the collar's inserts, the connector board, the lid's switch board;
  6. the hand onto the collar (dowels, the crimped loops threaded through the bulkhead holes, 4 wrist screws with washers, the plug);
  7. crimping each finger tendon's loop at the "open" mark (D-032; the collar's tick scale);
  8. the couplers and their pins;
  9. firmware homing;
  10. tuning the return cords' closing path (D-033, test sheet C1 and U15).
- Then service:
  - removing the hand;
  - taking out the thumb module;
  - re-crimping after creep;
  - swapping a finger;
  - the battery: cells in and out, wiring the cradle's contacts and polarity;
  - charging.
- Each step: what, how, a check ("the finger falls open under its own weight", "the pin is flush"), and the pitfall to avoid. Mark steps that need a bench result first.
- Where the forearm beyond the wrist end isn't designed yet (cartridge, tray), say what will go there and stop.

## 4. Jobs 3–4: Document 1 and the physical audit
**The audit first** (`research/document1_audit.md`, then the appendix of Document 1):
- Read `reference/inputs-text/Odin_Pro_V1_CAD_Hardware_Design_Spec_Rev1.txt` (and the original .docx in `Inputs/` for tables if the text copy loses them).
- For **every dimension, part choice and spec line**, give a row with these columns:
  - Rev1 value;
  - status: kept, changed or unknown;
  - current value;
  - where it lives now (params name, D-number, study or cad folder);
  - the reason, in one line.

  "Unknown" means it waits on a measurement or test: say which one.

**Document 1**, an original document describing the hardware as it is now:
- overview and requirements;
- the hand: fingers, knuckle blocks, palm frame, thumb;
- tendons, sheaths and couplers;
- the wrist joint;
- the forearm layout and the parts built so far;
- actuators and drives;
- electronics, power and the battery;
- sensors;
- the pin map;
- materials and printing;
- fasteners;
- mass and budget;
- safety;
- what is still unverified;
- glossary;
- the audit as an appendix.

Use figures from the renders. Keep it consistent with Documents 2–3 (pins, limits, sensors).

## 5. Job 5: Documents 2 and 3; job 6: the firmware
**Document 2 (control pseudocode with rationale):**
- the behaviour, state by state: power-up, homing, idle, General mode, Fine mode and its patterns, the thumb position, contact, grip force, holding, release, faults, power loss, logging;
- each value with its reason and its status (starting value or tuned in which test);
- the bring-up checklist (study 07 §"Bring-up checklist").

**Document 3 (complete pseudocode):** the whole program as structured pseudocode, module by module, with the pin map and every constant in one table.

Build both from study 07's "New behaviour" column and the hardware facts:
- ESP32-S3; 5 N20 drives on DRV8833s; INA226;
- MyoWare 2 envelopes on 2 sites;
- FSR pads via the CD74HC4067 mux; the thumb's Hall switch;
- mode switch + LED on the bay lid (D-036);
- ERM haptics on a MOSFET; BLE logging;
- the soft-power module;
- homing that takes up braid creep within the coupler's spare travel (`COUPLER_MARGIN`, D-032).

**Firmware** (`firmware/odin_hand/`):
- The real program, written from Document 3. Use the same names, so a reader can follow one into the other. Arduino framework on the ESP32-S3, pinned to the same platform as `bench_stage1` (`espressif32@8.0.0`).
- Its own PlatformIO environment, either a `[env:odin_hand]` in `firmware/platformio.ini` (the current file sets `src_dir = bench_stage1` globally, so restructure carefully and **keep `bench_stage1` building**) or its own project folder.
- **Compile-test it:** PlatformIO is at `~/.platformio/penv/Scripts/pio.exe`.
- Small modules, one per concern: config/pins, EMG, modes and patterns, motors and encoders, homing, contact, force and hold, thumb, sensors via the mux, haptics, safety (watchdog, battery, temperature, power loss), logging (serial + BLE), commands.
- Every tunable value in one config file, marked with the test that sets it.
- README:
  - says plainly **"compiles; not yet run on hardware"**;
  - how to build and flash;
  - the wiring, from Document 3's pin map;
  - the bring-up order;
  - the serial and BLE commands.
- Update `firmware/README.md`'s table.

## 6. Job 7: the stand plate (`cad/stand_plate_v1/`)
- **Plate:**
  - 6061 aluminium, 60 × 50 mm, thickness `AL_STOCK_T[2]` (1/4 in = 6.35, DEFAULT until the school's stock is calipered, Q13);
  - a 2.5D part (rule 19f): through holes, an outline, inside corners ≥ `CNC_MIN_INSIDE_R`.
- **Holes:**
  - 4 × M4 clearance on the `STAND_BOLT_SQUARE` (30 mm) pattern, **countersunk on the tripod side** so the face that sits on a tripod head stays flat; the screws go into M4 inserts in the future end cap (study 10 §9);
  - a **1/4"-20 UNC tapped hole in the centre** for a tripod (tap drill #7 / 5.1 mm, through).
  - Study 10 says "and/or 3/8"-16". Include it only if it fits without weakening the plate (≥ 1.5 mm walls, rule 19f), and say which you chose.
- **Edges:** a small chamfer or edge break on all edges (deburr note).
- **Exports:** a build123d script reading params, `export/stand_plate.step`, a DXF of the outline and holes (for CAM), a **dimensioned drawing** as PDF and PNG for the shop teacher, and renders.
  - The drawing needs a title block: part, material 6061-T6, stock thickness (with "caliper the stock" until Q13), quantity 1, units mm, general tolerance ±0.1, deburr all edges, the tap callout, the countersink callout.
  - The build123d MCP's instructions point to **draftwright** for drawings (it can be imported inside the MCP's `execute`). If that doesn't work, make the drawing another way that is still clear and fully dimensioned, and say how.
- **Checks:** walls ≥ 1.5 between holes and edges; mass; the M4 head flush on the tripod side; the 1/4"-20 thread depth = the plate thickness.
- **README:** in the team style, including what to hand the shop teacher (STEP + drawing PDF) and what's unverified (stock thickness, the end cap's insert positions until it's designed).
- **Fusion:** the main session uploads the STEP (the agent doesn't).

## 7. Rules for every job
- **Read first:** CLAUDE.md (style and Setup notes), this brief, and the sources your job lists. Don't read more than you need: keep the job small, one usage window. If you're past about two thirds of your budget, finish the current step, write a progress note in your output folder's README (or in your report), and report.
- **Own files only:** each job edits only the files listed for it in §8.
  - Don't edit `notes/` (except a README progress log in your own folder), `params/`, `Inputs/`, or other cad folders.
  - Don't edit `research/calcs/bom.py`: report any parts-list change for the main session to make.
- Don't commit, push or run the Fusion sync.
- **Report back (concise):** what you made (files), the key choices, anything you couldn't verify, and anything inconsistent you found in the repo (with file and line).

## 8. Jobs, models and file ownership
| Job | What | Model | Files it owns |
|---|---|---|---|
| J1 | part breakdown | Sonnet high | `docs/build_part_breakdown.py`, `docs/Odin_Pro_V1_Part_Breakdown.docx` |
| J2 | assembly and tensioning procedure | Sonnet xhigh | `docs/build_assembly_procedure.py`, `docs/Odin_Pro_V1_Assembly_Procedure.docx` |
| J3 | Document 1 audit | Sonnet high | `research/document1_audit.md` |
| J4 | Document 1 | Sonnet xhigh | `docs/build_document1.py`, `docs/Odin_Pro_V1_CAD_Hardware_Design_Spec.docx` (after J3) |
| J5 | Documents 2 and 3 | Sonnet xhigh | `docs/build_document2.py`, `docs/build_document3.py`, the two .docx files |
| J6 | hand firmware | Sonnet xhigh | `firmware/odin_hand/`, `firmware/platformio.ini`, `firmware/README.md` (after J5) |
| J7 | stand plate | Sonnet xhigh | `cad/stand_plate_v1/` |

## 9. Outcomes
_(The main session adds one entry per job.)_
- **Order (Ahaan, 2026-11-25: one subagent at a time):** J1 → J2 → J5 → J6 → J3 → J4 → J7. The first wave (J1, J3, J5 in parallel) hit the usage limit before writing anything.
- **J1 outcome (done, commit 208f96d; ≈ 215k tokens):**
  - `docs/Odin_Pro_V1_Part_Breakdown.docx` from `docs/build_part_breakdown.py`: 49 rows in 9 module groups, landscape, with a glossary of 30 terms;
  - masses are read from `hand_parts.json` and `wrist_report.txt`: printed hand 166.5 g, built so far 237 g; the counts are summed from one `ROWS` table;
  - the main session fixed:
    - the parts list: 11 M2 cord-clamp screws (8 + the thumb's 3), and 4 M3 cord anchors (the thumb's MCP cord is knotted in its carrier);
    - the end-cap row: M4 inserts + 1/4"-20 fallback inserts, study 10 §9.
  - **Still open:** the thumb's IP pin. `cad/thumb_v1/README.md:55` says Ø3 × 14 "as finger_v2", but finger_v2's PIP pin is Ø3 × 16. Measure the thumb's IP fork width in thumb_v1's export to settle it (the dowel assortment covers both). The stand plate row says "being designed" until J7.
- **J2 outcome (done, commit cb0caf7; ≈ 330k tokens):**
  - `docs/Odin_Pro_V1_Assembly_Procedure.docx` (20 pages): 10 build steps and 6 service jobs, each with "needs first / parts and tools / what / how / check / pitfall"; 7 figures; a glossary of 28 terms.
  - **Found:** re-crimping in place can't take up creep, because a loop uses ≈ 10 mm of tendon. D-032 and rule 12 now say to fit a new tendon once the spare travel is used up.
  - **Corrected:** D-030's turn rate (4.9°).
  - **No "open" tick on the collar:** step 7 uses a 0.5 mm spacer.
- **J5 outcome (done, commit dda5b92; ≈ 427k tokens):**
  - Documents 2 and 3 share one pin map (36 ESP32-S3 pins: thumb motor and encoders and the EMG as on the bench; I2C 8/9; mux selects 7, 10, 3, 0; vibration gate 43; mode switch 44; LED 5/48; OFF 4) and one table of 146 constants.
  - **Homing:** a creep warning at 2.5 mm and F_CREEP at 3.2 mm (the digit is parked open; fit a new tendon).
  - **The main session then made the lid plug 4-pin** (switch + bicolour LED + ground; commit cc4808d) and aligned the procedure's new-tendon trigger with 2.5 / 3.2 mm.
  - **For the team (Document 2 §20):**
    - **the mechanical release on power loss isn't designed** (today: lid off, push the coupler pins out);
    - HOLD_MODE (T3); the Point pattern (T8); the closing voltage (Q11);
    - homing order (thumb first);
    - auto-open at the end of the 60 s low-battery grace (the default);
    - DRV8876 (T5); the soft-power module's OFF input; the A3144 supply (assumed 5 V with a 3.3 V pull-up, U21); pad calibration; whether the cheap EMG boards pass T6.
  - **Bench vs hand pins differ:** the vibration gate (47 → 43), the stop button on 0 (now a mux select), and the pad (direct → mux).
- **J6 outcome (done; ≈ 406k tokens):**
  - `firmware/odin_hand/`: its own PlatformIO project, ≈ 3,600 lines in 15 modules plus config. It **compiles with 0 warnings** (-Wall -Wextra): flash 20.6 %, RAM 21.4 %. **Not run on hardware.** `bench_stage1` still builds.
  - **Safe defaults:** pins coast at boot; the watchdog starts first; motors stay off until the self-test, calibration and homing pass; `set` refuses unsafe values.
  - **24 departures from Document 3**, listed in its README (e.g. `mode`/`pattern`/`cal` need `arm`; `F_SELFTEST_BATT` is raised; grip current is capped by the gearbox limit; flash writes lengthen the watchdog). **To do:** fold them back into Document 3 (and Document 2 §18.2's `arm` list) so the document and the code agree.
- **J3 outcome (done, commit 0b76069; ≈ 236k tokens incl. two usage-limit resumes):**
  - `research/document1_audit.md`: 164 Rev1 items: 21 kept, 94 changed, 19 unknown (each names its test or question), 30 removed (mostly the powered wrist, D-001).
  - **Couldn't place**, so treated as unverified in Document 1:
    - the fillet rule;
    - pad thickness and pocket cover;
    - the FSR backing, and the sensor wire along the finger;
    - the tendon's anchor on the spool;
    - ESP32 back-feed protection;
    - the DRV8833 nSLEEP ties (no spare pin);
    - the 0–45 °C charging rule;
    - the hatch seal;
    - the mode switch's membrane and guard;
    - the clinical-supervision statement.
  - **The main session fixed:** the power module's "≥ 9 V" wording (a rating above the 8.4 V pack); study 06's stale pin-budget line; the pin-count comment in `pins.h`.
- **J4 outcome (done; ≈ 292k tokens):**
  - `docs/Odin_Pro_V1_CAD_Hardware_Design_Spec.docx` from `build_document1.py`: ≈ 23k words, ≈ 55 pages, 74 tables, 11 figures, a glossary of 49 terms.
  - **It imports its data, so later edits flow through:** the pin map and constants from Document 3's data, the fasteners from the Part Breakdown's, the budget from `bom.py`; Appendix A is parsed from the audit (164 rows).
  - **The main session corrected the audit:** C16, the spool anchor, is kept (documented in `cad/drive_v0`); the mass rows now read ≈ 812 g; the fixed inconsistencies were removed from section J.
  - **Document 1 §5.1 says the stand plate "is being designed":** update it after J7. It doesn't yet include J6's 24 firmware departures (to fold into Document 3 first).
- **J7 outcome (done, commits 727adb7 params, e437bb9 part; ≈ 252k tokens):**
  - `cad/stand_plate_v1/`: a 6061 plate 60 × 50 × 6.35 (DEFAULT stock), R4 corners, plain rectangle; 4.5 mm inside the end section.
  - **Holes:** 4 × Ø4.5 with a 90° Ø9.4 countersink on the tripod face (an ISO 10642 max head sits 0.22 mm below the face); 1/4"-20 UNC tapped through the centre (#7 drill, Ø6.6 chamfers both faces); no 3/8"-16 (off-axis, 4 turns, a second tap; a $2 adapter covers it).
  - **Checks:** walls ≥ 5 mm; 49 g.
  - **Exports:** STEP, DXF, and a **matplotlib drawing** (draftwright isn't installed in the MCP; a standalone draftwright run recognised the same features as an independent check).
  - **Parts list:** M4 × 12 flat-head screws and M4 inserts added: base **$264–504, mid $384**.
  - **Fusion:** `stand_plate_v1/stand_plate` uploaded.
