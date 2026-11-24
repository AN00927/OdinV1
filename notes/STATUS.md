# Status — Odin Pro V1 physical design

_Last updated: 2026-11-23, end of session 4. **Next session: follow `notes/handoffs/2026-11-23_phase2-palm-wrist.md`** (palm and wrist interface, thumb tendon, Phase 2 checks, then the Phase 2 checkpoint with Ahaan)._

## How to resume (fresh agent or after compaction)
1. `CLAUDE.md` (local only, loads automatically): rules and folder layout.
2. This file: where things stand.
3. **The latest handoff in `notes/handoffs/`:** what to do next and where to stop.
4. `notes/DECISIONS.md`:
   - D-012 to D-023: Phase 1, accepted;
   - D-024: hand frame;
   - D-025: materials;
   - D-026: battery cradle;
   - D-027: forearm layout;
   - D-028: fingertips and thumb.
5. `notes/DESIGN_RULES.md`: rules learned from calcs and CAD. Read it before designing any part.
   - 8a and 18a–c: support-free printing;
   - 19a–f: materials;
   - 21–26a: thumb and palm.
6. `notes/OPEN_QUESTIONS.md`: open team questions (incl. Q13 school checks, Q14 forearm thickness) and unknowns U1–U13.
7. `research/README.md`: index of the trade studies (`01–11`, `04a`). Read a study only when working on its topic.
8. `notes/PROJECT_BRIEF.md` and `Inputs/` only for background.

## Where we are
**Phase 0 — Intake: DONE. Phase 1 — Architecture: DONE and accepted (Ahaan, 2026-11-22).**
- Summary for the team: `docs/Odin_Pro_V1_Phase1_Architecture.docx`.
- Parts list: `docs/Odin_Pro_V1_Parts_List.xlsx`. Base order ≈ $231–424 against the $350 cap.

**Phase 2 — Dimensions: about two-thirds done** (sessions 2–4). Settled:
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
  - ≈ 593 g; ≈ 793 g with a 200 g hand.
  - Values in params (`FOREARM_*`, `WRIST_*`, `DRIVE_*`); the script checks it agrees with them.
- **Materials (D-025, study 11):**
  - PETG on the X1E for the hand and shell; PC for spools and the drive frame; TPU 95A pads; PLA for fixtures only.
  - Aluminium plates are machined by the shop teacher from our Fusion files and drawings: the stand plate first.
- **Battery (D-026):** two removable 18650 cells in a printed cradle (contacts ≥ 5 A), external 2-bay charger.
- **Fusion:** every part's STEP is in Ahaan's project **Odinv1**, one folder per `cad/` folder, kept current with `tools/fusion_sync.py`.
- **Also ready:**
  - `cad/coupon/` (print first);
  - `cad/drive_v0/` (Stage 1 drive; update `params/N20` from calipered motors first);
  - `firmware/bench_stage1/` (compiles; not yet run on hardware).

**Still to do in Phase 2:** palm and wrist interface, thumb tendon route, Phase 2 checks (force, travel, stress, mass), checkpoint with Ahaan. See the handoff.

## What the CAD taught us (design rules 8a, 18a–c, 21–26a)
1. **The palm needs a bending cut-out behind the thumb knuckle**, covering the thumb link's first 18 mm (rule 22).
2. The thumb knuckle fork needs tongue clearance behind the pin as well (rule 23).
3. Keyed parts printed upright seat best on a 45° cone (rule 24).
4. **Support-free links:** heel stops, flat-topped teardrop holes, 45° lug chamfers, coaxial liner bores (rules 8a, 18a, 18b).
5. **Check real tip shapes, not just pad points** (rules 26, 26a). With R3 fingertips the thumb's tip corner hit the index pad 3.8 mm before the pads met; R4.5 fixes it.

## Open problems
1. **Thumb margins (U13):** +0.010 is far inside the model's error. The printed rig decides `THUMB_PHI_OPPOSED`. If no carrier pinches, the fallback is a fixed opposed thumb (D-028 alternatives).
2. **Thumb tendon route** isn't designed: through the hollow pivot, over a 683ZZ idler, round the knuckle (≈ 60–100° of wrap when open). In the handoff.
3. **Motor sizes unmeasured** (T0): `params/N20` is DEFAULT.
   - drive_v0 and the forearm layout wait on real motors.
   - If the encoder plug points backward, each drive grows ≈ 6 mm.
4. **Forearm thickness** halfway and near the elbow is assumed (0.80 / 0.85 × width): the team measures it (Q14).
5. **Parts list lacks D-026's items:** contacts rated ≥ 5 A (or a holder), a 2-bay Li-ion charger, the GX12 8-pin pair and a USB-C panel extension. The 2S balance charger may drop. Needs price research.
6. **Firmware not run on hardware**; its core 2.x `#if` branches are not compile-tested.
7. **Team questions still open:**
   - Q1 (inventory), Q3 (deadlines), Q4 (EMG subject);
   - Q7 (school Li-ion rules), Q9 (real cart total), Q10 (who orders and pays), Q11 (7.4 V closing);
   - Q13 (school checks: aluminium alloy and thickness, TPU diameter, Form 3 resins, taps and end mills, lathe, AMS, PC fumes), Q14 (forearm thickness, tripod).
8. **Fingertip sensor wiring** waits for the real sensor's tail size.

## Next actions
1. **(Ahaan) Order early December**, to beat the Chinese New Year slowdown (6 Feb 2027):
   - build the cart from the spreadsheet;
   - report the total (Q9);
   - say who orders and pays (Q10);
   - check the school's Li-ion rules (Q7).
2. **(Team) Print and test, in this order.** Record results in `research/bench/`.
   1. **Coupon** on the X1E in PETG → fill in `research/print-tolerances.md`.
   2. **finger_v1** in PETG, no supports → its five hand-pull tests.
   3. **Thumb rig**, per `cad/thumb_rig_v0/README.md`: the palm block on the S5 in PLA with PVA supports; the links and carriers on the X1E.
3. **(Team) Measurements and checks:**
   - Ahaan's forearm thickness halfway and near the elbow (Q14);
   - the Q13 list at school;
   - calipers on the motors when they arrive (T0).
4. **(Claude, next session):** `notes/handoffs/2026-11-23_phase2-palm-wrist.md`. Recommended: Opus at effort xhigh. It stops at the Phase 2 checkpoint and writes the next handoff.
5. **Later:** Phase 3 (Stage 1 rig: one finger + one drive, then hand, palm, thumb, forearm); Phase 4 (rewrite Documents 1–3 as .docx with `tools/docx_helpers.py`, consistent with D-012 to D-028 and study 07).

## Handoff items not yet covered (from `Inputs/...Handoff...md` §4 and §7)
Fold these into Phase 2/3; don't lose them:
- **Physical audit** of every Document 1 dimension: kept, changed or unknown, with the reason.
- **Part breakdown table:** each part, its module, quantity, material (D-025), print orientation, fasteners, build stage.
- **Fastener standard:** heat-set inserts vs printed threads (decide with coupon results).
- **Assembly and tendon-tensioning procedure.**
- **Wire channels** through the wrist and palm (the forearm side is in study 10).
- **Mass estimate** for the whole arm (the forearm is done: ≈ 593 g).
- ~~Forearm packing~~ (study 10) and ~~Fusion files~~ (project Odinv1): done.

## Watch-outs for the next session
- Use `P.RADIAL` and `P.thumb_frame()` for anything on the thumb side; never type a bare thumb-side sign or copy thumb coordinates.
- **Re-run `research/calcs/thumb_kinematics.py --check` after any finger, fingertip, palm or thumb size change**, and the rig script after any thumb change. If the margin goes negative, the thumb must be re-solved.
- If the motor ratio, spool radius or driver changes after Stage 1 tests, update `01`, `07` and the parameters together.
- All AliExpress prices are estimates until Ahaan's cart (U12).
- Commits: Ahaan is the sole author, with no AI co-author lines (CLAUDE.md).
