# Status — Odin Pro V1 physical design

_Last updated: 2026-11-22, end of session 2 (Phase 1 done; early Phase 2/3 groundwork done; thumb study done). Next session starts at "Open problems" below._

## How to resume (fresh agent or after compaction)
1. `CLAUDE.md` (loads automatically): rules and folder layout.
2. This file: where things stand and what's next.
3. `notes/DECISIONS.md`: **D-012 to D-023 are the Phase 1 proposals**, one line of "why" each.
4. `notes/OPEN_QUESTIONS.md`: Q7–Q11 are the checkpoint questions for Ahaan.
5. `research/README.md`: index of the trade studies (`research/trade-studies/01–09`). Read a study only when working on its topic.
6. `notes/PROJECT_BRIEF.md` and `Inputs/` only for background.

## Where we are
**Phase 0 — Intake: DONE (session 1).**

**Phase 1 — Architecture: DONE, awaiting Ahaan's checkpoint (session 2).**
- Work moved to `main` (D-011); `v1-design` was fast-forwarded into it.
- Four research subagents gathered component and literature data: `research/components/actuators.md`, `sensing_emg_haptics.md`, `electronics_power.md`, and `research/mechanics_materials_literature.md`.
- Nine trade studies, each with weighted decision matrices and a sensitivity check (`research/calcs/decision_matrix.py`).
- Proposed architecture (D-012 to D-021):
  - **Actuators:** generic 6 V N20 + Hall encoder + 3.0–3.5 mm spool on its own bearing, in a **forearm drive module**. Tendons run in PTFE sheaths through the fixed wrist.
  - **Fingers:** MCP + PIP on Ø3 mm steel pins, DIP fixed ≈ 20°, one tendon, elastic-cord return.
  - **Thumb:** passive lateral/opposed click-stops with a Hall position sensor, tendon through a hollow pivot, built first locked opposed.
  - **Muscle sensing:** 2 EMG channels.
  - **Touch:** contact from the motors plus thin-film fingertip pads; coin vibration motor for feedback.
  - **Mode switch:** dorsal forearm above the wrist.
  - **Electronics:** ESP32-S3 (N8R2/N8); one DRV8833 per motor with duty-based force; INA226; mux.
  - **Power:** bench supply first, then 2S 18650 genuine cells + BMS + fuse + soft switch.
- **Purchase rule (D-020):** cheap first where a fast US upgrade exists (MyoWare 2 if T6 fails; DRV8876 if T5 fails); spares and both motor gearings from AliExpress now.
- Costed parts list: `research/calcs/bom.py` → `research/trade-studies/08-parts-list.md` and `docs/Odin_Pro_V1_Parts_List.xlsx`. **Base order ≈ $230–420 (mid ≈ $326) against the $350 cap.** Tight; the real cart decides.
- Build stages, 14 bench tests with pass criteria, and a schedule: `09-build-stages-and-tests.md`.
- Firmware change list for Documents 2–3: `07-control-changes.md`.
- **Print-tolerance coupon (Phase 3 item, done early):** `cad/coupon/` (STL/3MF/STEP, README, results template `research/print-tolerances.md`). Can be printed now.
- Team-facing Phase 1 summary: `docs/Odin_Pro_V1_Phase1_Architecture.docx` (see below).

**Early Phase 2/3 groundwork (provisional; started before the checkpoint, decision-robust items only):**
- `params/odin_params.py`: the master parameter file (status-tagged values; README in `params/`).
- `notes/DESIGN_RULES.md`: rules learned from calcs and CAD checks (read before designing any part).
- `cad/finger_v0/`: printable **hand-pull test finger** (base block + 2 links) with a README of five bench tests. CAD-checked: zero overlap 0–90°, stops work, tendon and cord paths clear. It can be printed and tested before any motor arrives.
- `cad/drive_v0/`: printable **one-motor drive block** (N20 cradle, 683ZZ-supported spool, PTFE sheath socket) plus spools for both gearings, for the Stage 1 rig. CAD-checked. **Update `params/N20` from calipered motors before printing.**
- `firmware/bench_stage1/`: **Stage 1 bench-test firmware** (ESP32-S3, serial commands for T2/T3/T5/T6, CSV output; wiring and cheat-sheet in `firmware/README.md`). **Not yet compiled**: the PlatformIO ESP32 toolchain isn't installed (about 1–2 GB), so build it in the Arduino IDE or with `pio run` and fix any small errors.
- Thumb kinematic feasibility study **done (provisional)**: `research/trade-studies/04a-thumb-kinematics.md`. The simple pivot-at-knuckle thumb fails; a short bent carrier (5.9 mm) between pivot and knuckle passes pinch, tripod, key grip and open clearance, but with margins smaller than the model error. Build the opposed click-stop angle adjustable and print swappable carriers. Params NOT updated yet. **Also found: the params frame (+X radial, +Y distal, +Z dorsal) is left-handed and builds a left hand; fix before hand CAD.**

## Open problems (fix these first, in this order)
1. **Params frame is left-handed.** `params/odin_params.py` uses +X radial, +Y distal, +Z dorsal. For a right hand that set is left-handed, so build123d/Fusion builds a mirror (left) hand. Fix: flip one axis (proposed: +X ulnar->radial stays, make +Z **palmar**, or keep +Z dorsal and define +X as ulnar), update `params/README.md`, re-run `cad/finger_v0`, `cad/drive_v0` and `research/calcs/thumb_kinematics.py`, and re-check. Commit on its own with the reason. Single fingers are symmetric, so finger_v0/drive_v0 prints are unaffected; the palm and thumb are not.
2. **Thumb values not in params.** Study 04a's carrier design (pivot (41.7, 52.9, -9.1) mm, axis (0.342, 0.837, -0.427), carrier 5.9 mm at 16.4 deg, fork at -57.9 deg, click-stops 128.5 deg apart, links 24.6/30.1 mm vs params 30/28) is in old-frame coordinates. Convert after fix 1, then add to params tagged PROVISIONAL.
3. **Thumb margins are too thin to trust** (U13). Design the thumb with an adjustable opposed stop and swappable carriers; test on hardware before freezing. The 04a search found the design in 2 of 4 seeds and `--search` wasn't re-run end to end after the last edits: re-run it once after fix 1 as a check.
4. **Firmware never compiled.** `firmware/bench_stage1` needs a first build (Arduino IDE or `pio run`) and small fixes.
5. **Motor sizes unmeasured.** `params/N20` is DEFAULT; drive_v0 must be re-run after calipering real motors (T0).
6. **Phase 1 checkpoint unanswered** (Q7–Q11): D-012 to D-023 are still Proposed.
7. **Untracked root `README.md`** (not written by Claude in session 2): Ahaan to decide whether to commit it.

## Next actions
1. **(Ahaan) Checkpoint:** read `docs/Odin_Pro_V1_Phase1_Architecture.docx` and answer Q7–Q11 in `OPEN_QUESTIONS.md`: accept or change D-012 to D-023, school Li-ion rules, the real AliExpress cart total, the buying exceptions, and the motor voltage.
2. **(Ahaan) Order early December** (beats the Chinese New Year slowdown, 6 Feb 2027). Use the spreadsheet's search terms and checklist (`08` §Ordering).
3. **(Team) Print the coupon now** and fill in `research/print-tolerances.md`; then print `cad/finger_v0` and run its hand-pull tests (README). Also Q1–Q3 (inventory, printer model, deadlines).
4. **(Claude, next session, no checkpoint needed)** Open problems 1–3, then compile-check the firmware if a toolchain is available.
5. **(Claude, after the checkpoint) Phase 2 — Dimensions:**
   1. Finger geometry: guides vs free spans (from finger_v0 tests), DIP angle, pad pocket, support-free shape.
   2. Thumb: base, carrier, adjustable stop, thenar volume check.
   3. Drive module packaging and spool/bearing design (needs measured motors).
   4. Palm and wrist plate (palm relief behind each knuckle).
   5. Forearm layout.
   6. Force, travel, strain and mass checks.
   → Checkpoint.
6. **(Claude) Phase 3 order:** one finger + one drive module on a test block (Stage 1 rig), then hand, palm, thumb, forearm.
7. **(Claude) Phase 4:** rewrite Documents 1–3 as .docx using `tools/docx_helpers.py`, consistent with D-012 to D-023 and `07`.

## Phase 2 priorities learned so far (see `notes/DESIGN_RULES.md`)
1. Decide **tendon guides at the joints** (constant moment arm, 20.4 mm travel) vs **free spans** (5.7–10.3 mm arm, 25.5 mm travel). The finger_v0 hand-pull tests give the data.
2. **Palm relief behind every knuckle** (about 10 mm behind the MCP pin, below the lug circle). It shapes the palm's distal edge.
3. **Support-free finger geometry** for the final parts (finger_v0 needs supports).
4. **Thumb needs a bent carrier** between pivot and knuckle (04a); the swing must go the way that clears the palm; one real closing path per digit.
5. Forearm drive-module packaging: 5 transverse N20s in two layers, spool bearings, tension adjusters, tendon couplers. Needs measured motors.

## Handoff items not yet covered (from `Inputs/...Handoff...md` §4 and §7)
Fold these into Phase 2/3; don't lose them:
- **Physical audit** of every Document 1 dimension: kept, changed or unknown, with the reason.
- **Part breakdown table:** each part, its module, quantity, material, print orientation, fasteners, build stage.
- **Fastener standard:** heat-set inserts vs printed threads (decide with coupon results).
- **Assembly and tendon-tensioning procedure.**
- **Wire channels** through the wrist and forearm.
- **Mass estimate** from CAD volumes.
- **Forearm:** pack the cells, boards and wiring for real (the old 68 mm x 125 mm bay never was); wrist width target 55–60 mm; define the attachment to the socket or test rig.
- **Fusion files** of the parts alongside STEP/STL.

## Watch-outs for the next session
- Mark the D-0xx statuses Accepted or Superseded as Ahaan answers.
- If the motor ratio, spool radius or driver changes after Stage 1 tests, update `01`, `07` and the parameters together.
- All AliExpress prices are estimates until Ahaan's cart (U12).
- Any thumb or palm CAD made before fix 1 will come out mirrored.
