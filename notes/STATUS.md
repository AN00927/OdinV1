# Status — Odin Pro V1 physical design

_Last updated: 2026-11-22, end of session 3 (Phase 1 accepted; frame fixed; thumb in params; firmware compiles; thumb test rig built). Next session starts at "Next actions" below._

## How to resume (fresh agent or after compaction)
1. `CLAUDE.md` (loads automatically): rules and folder layout.
2. This file: where things stand and what's next.
3. `notes/DECISIONS.md`: D-012 to D-023 (Phase 1, **accepted**) and D-024 (hand frame), one line of "why" each.
4. `notes/DESIGN_RULES.md`: rules learned from calcs and CAD (read before designing any part; 21–25 are the thumb and palm rules).
5. `notes/OPEN_QUESTIONS.md`: Q1–Q4, Q7, Q9–Q11 still open; unknowns U1–U13.
6. `research/README.md`: index of the trade studies (`research/trade-studies/01–09`, `04a`). Read a study only when working on its topic.
7. `notes/PROJECT_BRIEF.md` and `Inputs/` only for background.

## Where we are
**Phase 0 — Intake: DONE (session 1).** **Phase 1 — Architecture: DONE and accepted (Ahaan, 2026-11-22).** All of D-012 to D-023 stand as proposed (forearm drives, 2-joint fingers with fixed tip, passive 2-stop thumb, 2 EMG channels, ESP32-S3 + DRV8833, 18650 pack, purchase rule with its exceptions). Summary for the team: `docs/Odin_Pro_V1_Phase1_Architecture.docx`. Parts list: `docs/Odin_Pro_V1_Parts_List.xlsx` (base order ≈ $230–420, mid ≈ $326, against the $350 cap).

**Phase 2 — Dimensions: started.** Done so far (sessions 2–3):
- `params/odin_params.py`: master parameters. **Hand frame (D-024): +X toward the little finger, +Y distal, +Z dorsal; the thumb side is −X (`P.RADIAL = −1`).** The old frame was left-handed and would have built a left hand.
- **Thumb design in params** (PROVISIONAL, from study 04a): pivot (−41.7, 52.9, −9.1), splay 22.2°, tilt 25.3°, carrier 5.94 mm bent 16.4°, twist −200.2°, fork −57.9°, click-stops 160.4° / 31.9°, links 24.6 / 30.1 mm, closing-path shapes. `P.thumb_frame(stop)` turns them into pivot, axis, knuckle position and pin axis for CAD; `research/calcs/thumb_kinematics.py` checks it agrees with its model.
- Thumb study 04a re-run in the new frame: every margin identical, only x signs changed. The script keeps the brief's 30/28 mm thumb as its starting point, so its scenarios stay repeatable.
- `cad/finger_v0/`: hand-pull test finger (link builders now take lengths; knuckle relief raised 0.1 mm to remove a sliver).
- `cad/drive_v0/`: one-motor drive block for the Stage 1 rig. **Update `params/N20` from calipered motors before printing.**
- **`cad/thumb_rig_v0/` (new):** palm block with index + middle knuckles and a keyed thumb socket, plus 4 thumb pose carriers (opposed at 04a's angle and ±2°, lateral). Tests whether the 04a thumb really pinches, tripods and key-grips with printed parts (U13). CAD-checked: all fits clear, poses match 04a's facing angles exactly. Printable now. See its README for printing, assembly, tests and a results format.
- `firmware/bench_stage1/`: Stage 1 bench firmware. **Compiles cleanly** (PlatformIO espressif32 8.0.0 = Arduino-ESP32 3.3.12, pinned in `platformio.ini`). Not yet run on hardware.
- `cad/coupon/`: print-tolerance coupon (print first).

## What the thumb rig CAD taught us (now design rules 21–25)
1. **The palm needs a bending cut-out behind the thumb knuckle**: in the opposed stop the thumb's first link hits the palm's thumb-side edge from about 35° of knuckle bend. 04a's pinch and tripod don't need that much bend, but a power grip does.
2. The thumb knuckle fork needs tongue clearance behind the pin as well.
3. **04a's stick model and the finger_v0 links differ by about 0.6 mm** (middle-joint pin and fingertip height), so CAD pad gaps are 0.7–1.4 mm larger than the model's. Re-run 04a with the real finger geometry before freezing the thumb.
4. Keyed parts printed upright seat best on a 45° cone (support-free, self-centring).

## Open problems
1. **Thumb margins (U13):** the rig exists; the team prints and tests it. Results decide whether `THUMB_PHI_OPPOSED` moves, or the fallback (fixed opposed thumb) is needed.
2. **Thumb tendon route** isn't designed: through the hollow pivot, then round the knuckle, where the −58° fork angle means about 60–100° of wrap when the thumb is open. Phase 2 item; the rig poses the thumb by hand.
3. **Motor sizes unmeasured** (T0): `params/N20` is DEFAULT; drive_v0 and the forearm packaging wait on real motors.
4. **Firmware not run on hardware**; its core 2.x `#if` branches are not compile-tested (Arduino IDE users on core 3.x are fine).
5. **Team questions still open:** Q1 (inventory), Q2 (printer), Q3 (deadlines), Q4 (EMG subject), Q7 (school Li-ion rules), Q9 (real cart total), Q10 (who orders and pays, by when), Q11 (7.4 V closing).
6. The 04a search finds the passing region only from some seeds (see "Search check" below): one more reason to test the rig before trusting the numbers.

## Search check (04a `--search`, re-run after the frame fix)
Done (38 min, seed 7): the path-consistent search reached only −0.44, so the recommended design was **not** re-found (now 2 of 5 seeds). The stored design still evaluates at +0.03, and the new `thumb_frame()` check correctly flagged that this run's result differs from params. **Params unchanged.** New: free-joint searches found a knuckle-on-pivot family (+0.02), but it fails with real one-tendon closing (−1.6). Searches seeded from it found two more passing bent-carrier designs (+0.037, +0.049; details in 04a "Risks"). So passing designs are thin and hard to find, but not unique: use all three as starting points when 04a is re-run with the real finger geometry.

## Next actions
1. **(Ahaan) Order early December** (beats the Chinese New Year slowdown, 6 Feb 2027): build the cart from the spreadsheet, report the total (Q9), say who orders and pays (Q10), and check the school's Li-ion rules (Q7).
2. **(Team) Print in this order:** coupon → fill in `research/print-tolerances.md`; finger_v0 → its five hand-pull tests; thumb rig → its tests (`cad/thumb_rig_v0/README.md`). Record results in `research/bench/`.
3. **(Claude, next session) Phase 2 work that doesn't need hardware:**
   1. Palm and wrist plate layout in the D-024 frame: knuckle forks with relief, the thumb socket and its bending cut-out, tendon paths to the wrist, the wrist plate with couplers and tension adjusters.
   2. Thumb tendon route through the hollow pivot and round the knuckle; thumb moment arms.
   3. Support-free redesign of the finger links (design rule 18); then re-run 04a with the real finger geometry (rule 25).
   4. Forearm drive-module packaging on DEFAULT motor sizes, clearly marked provisional.
   Then, as results arrive: coupon → clearances in params; finger_v0 → guides vs free spans (rule 9); thumb rig → thumb angles; motors → drive module.
4. **(Claude) Phase 2 checks** (force, travel, strain, mass) → Phase 2 checkpoint with Ahaan.
5. **(Claude) Phase 3:** one finger + one drive on the Stage 1 rig, then hand, palm, thumb, forearm. **Phase 4:** rewrite Documents 1–3 as .docx (`tools/docx_helpers.py`), consistent with D-012 to D-024 and study 07.

## Handoff items not yet covered (from `Inputs/...Handoff...md` §4 and §7)
Fold these into Phase 2/3; don't lose them:
- **Physical audit** of every Document 1 dimension: kept, changed or unknown, with the reason.
- **Part breakdown table:** each part, its module, quantity, material, print orientation, fasteners, build stage.
- **Fastener standard:** heat-set inserts vs printed threads (decide with coupon results).
- **Assembly and tendon-tensioning procedure.**
- **Wire channels** through the wrist and forearm.
- **Mass estimate** from CAD volumes.
- **Forearm:** pack the cells, boards and wiring for real (the old 68 mm × 125 mm bay never was); wrist width target 55–60 mm; define the attachment to the socket or test rig.
- **Fusion files** of the parts alongside STEP/STL.

## Watch-outs for the next session
- Use `P.RADIAL` and `P.thumb_frame()` for anything on the thumb side; never type a bare thumb-side sign or copy thumb coordinates.
- **Re-run `research/calcs/thumb_kinematics.py` after any finger, palm or thumb size change** (the thumb must be re-solved), and the rig script after any thumb change.
- If the motor ratio, spool radius or driver changes after Stage 1 tests, update `01`, `07` and the parameters together.
- All AliExpress prices are estimates until Ahaan's cart (U12).
