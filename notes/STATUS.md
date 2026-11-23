# Status — Odin Pro V1 physical design

_Last updated: 2026-11-23, session 4 **paused by Ahaan** (support-free finger_v1; thumb re-solved with the real finger shape; rig on v1 links). Both background studies (04a tip-shape check, forearm packaging) were stopped before reporting; see "In progress". Next session starts at "Next actions" below._

## How to resume (fresh agent or after compaction)
1. `CLAUDE.md` (loads automatically): rules and folder layout.
2. This file: where things stand and what's next.
3. `notes/DECISIONS.md`: D-012 to D-023 (Phase 1, **accepted**) and D-024 (hand frame), one line of "why" each.
4. `notes/DESIGN_RULES.md`: rules learned from calcs and CAD (read before designing any part; 8a and 18a–b are the support-free printing rules, 21–26 the thumb and palm rules).
5. `notes/OPEN_QUESTIONS.md`: Q1–Q4, Q7, Q9–Q11 still open; unknowns U1–U13.
6. `research/README.md`: index of the trade studies (`research/trade-studies/01–09`, `04a`). Read a study only when working on its topic.
7. `notes/PROJECT_BRIEF.md` and `Inputs/` only for background.

## Where we are
**Phase 0 — Intake: DONE (session 1).** **Phase 1 — Architecture: DONE and accepted (Ahaan, 2026-11-22).** All of D-012 to D-023 stand as proposed (forearm drives, 2-joint fingers with fixed tip, passive 2-stop thumb, 2 EMG channels, ESP32-S3 + DRV8833, 18650 pack, purchase rule with its exceptions). Summary for the team: `docs/Odin_Pro_V1_Phase1_Architecture.docx`. Parts list: `docs/Odin_Pro_V1_Parts_List.xlsx` (base order ≈ $230–420, mid ≈ $326, against the $350 cap).

**Phase 2 — Dimensions: started.** Done so far (sessions 2–4):
- `params/odin_params.py`: master parameters. **Hand frame (D-024): +X toward the little finger, +Y distal, +Z dorsal; the thumb side is −X (`P.RADIAL = −1`).** The old frame was left-handed and would have built a left hand.
- **Thumb design in params** (PROVISIONAL, study 04a **re-solved with the finger_v1 links**, session 4): pivot (−41.6, 52.5, −9.2), splay 21.6°, tilt 20.2°, carrier 6.85 mm bent 17.4°, twist −197.7°, fork −56.9°, click-stops 164.6° / **36.7°** (passes only 36.3–37.2°), links 24.7 / 32.1 mm, closing paths 3.3° / 11.0°. Margin +0.027 (pinch +0.03, tripod +0.12, key +0.05). `P.thumb_frame(stop)` turns them into pivot, axis, knuckle position and pin axis for CAD.
- `research/calcs/thumb_kinematics.py` now models the finger_v1 links exactly. `--check` (≈ 2 s) prints a CAD check, pinned to the design the rig was first measured with, which matches within 0.04 mm, plus the params margins. The first design fails pinch by 0.02 with the real links.
- **`cad/finger_v1/` (session 4): the finger redesigned to print on its back with NO supports.** Same pins, tendon path, lever arms and pad as v0, so v0's test plan applies; **print v1, not v0.**
  - The hyperextension stop is a heel on each tongue against the fork's slot wall (2–2.5° past straight), replacing v0's 0.7 mm bar.
  - Holes are flat-topped teardrops; the fingertip back is flat with a 45° bevel; the support-free test base mounts palm-up.
  - augura: nothing needs support. `cad/finger_v0/` is kept for reference.
- `cad/drive_v0/`: one-motor drive block for the Stage 1 rig. **Update `params/N20` from calipered motors before printing.**
- **`cad/thumb_rig_v0/`:** palm block with index + middle knuckles and a keyed thumb socket, plus 4 thumb pose carriers (opposed at 04a's angle and ±2°, lateral). Tests whether the 04a thumb really pinches, tripods and key-grips with printed parts (U13).
  - It uses finger_v1 links and the re-solved thumb; all links print without supports, only the palm block needs them.
  - CAD: all fits clear; the thumb knuckle clears palm and carrier through 0–60°; pad gaps and facing angles match 04a.
  - **But the thumb's tip end touches the index pad before the pads meet** (rule 26). Hold the carriers until the tip-shape re-run (below) reports.
- `firmware/bench_stage1/`: Stage 1 bench firmware. **Compiles cleanly** (PlatformIO espressif32 8.0.0 = Arduino-ESP32 3.3.12, pinned in `platformio.ini`). Not yet run on hardware.
- `cad/coupon/`: print-tolerance coupon (print first).

## Equipment (Ahaan, 2026-11-23)
- **Printers:** Ultimaker S5 and Bambu Lab X1E (FDM, all the usual filaments, no carbon fibre) and Formlabs Form 3 (resin).
- **CNC:** ShopSabre 23 (can cut aluminium), ShopSabre RC8 (wood and similar, large parts), Intellitek Benchmill 6000 (small area, cuts metal).
- Not yet used in any design. Options to weigh when resuming:
  - FDM materials stronger than PLA (PETG/ASA/nylon) on the enclosed X1E;
  - soluble or breakaway supports with the S5's second extruder;
  - resin for small precise parts;
  - machined aluminium for the most loaded parts: knuckle pins and lugs, spools, drive brackets, the wrist and stand plates.
  - Ask Ahaan before changing any material or process decision.

## In progress when paused (background agents stopped; nothing from them reviewed or committed)
- **04a tip-shape check:** adds the touching tips' real shapes to the grip checks, validates against the CAD first contact (pinch 1.5° before the 04a pose, pads 3.8 mm apart; tripod 4.1 mm), re-searches PF, centres the result. It was stopped mid-search. Its partial edits to `research/calcs/thumb_kinematics.py` are **left uncommitted in the working tree**. When resuming, check `git status`, then either resume the agent or review/discard those edits and re-run (`--check`, `--pf-multistart`).
- **Forearm packaging study** (stopped before writing any file): `research/trade-studies/10-forearm-packaging.md` + `cad/forearm_layout_v0/` (layout model, not printable parts). Ahaan's inputs (2026-11-22): human-sized forearm, up to ≈ +10 mm in diameter where needed; **230 mm** wrist plane → stand mount (params still says 260); **removable 18650 cells** behind a screw-down hatch, external charger, no charging board.

## What the CAD taught us (design rules 8a, 18a–b, 21–26)
1. **The palm needs a bending cut-out behind the thumb knuckle**: in the opposed stop the thumb's first link hits the palm's thumb-side edge from about 35° of knuckle bend. 04a's pinch and tripod don't need that much bend, but a power grip does.
2. The thumb knuckle fork needs tongue clearance behind the pin as well.
3. ~~04a's stick model and the finger links differ by about 0.6 mm~~: fixed in session 4, the model now matches the CAD.
4. Keyed parts printed upright seat best on a 45° cone (support-free, self-centring).
5. **Support-free links:** heel stops, flat-topped teardrop holes, 45° lug chamfers, coaxial liner bores (rules 8a, 18a, 18b).
6. **Tip ends meet before pads** when the pads face each other at ≈ 141° (rule 26). With the re-solved thumb, first contact comes with the pads 3.8 mm apart in pinch (limit 3.0) and 4.1 mm in tripod (limit 4.0).
7. The re-solved thumb grazes the palm edge 14–15 mm out at 50–60°, so the palm's bending cut-out covers the link's first 18 mm (rule 22).

## Open problems
1. **Thumb margins (U13):** still thin (+0.027 by the point-pad model), and a near-miss once real tip shapes count (rule 26). The tip-shape re-run decides the design to print; the rig then decides whether `THUMB_PHI_OPPOSED` moves, or the fallback (fixed opposed thumb) is needed.
2. **Thumb tendon route** isn't designed: through the hollow pivot, then round the knuckle, where the −57° fork angle means about 60–100° of wrap when the thumb is open. Phase 2 item; the rig poses the thumb by hand.
3. **Motor sizes unmeasured** (T0): `params/N20` is DEFAULT; drive_v0 and the forearm packaging wait on real motors.
4. **Firmware not run on hardware**; its core 2.x `#if` branches are not compile-tested (Arduino IDE users on core 3.x are fine).
5. **Team questions still open:** Q1 (inventory), Q3 (deadlines), Q4 (EMG subject), Q7 (school Li-ion rules), Q9 (real cart total), Q10 (who orders and pays, by when), Q11 (7.4 V closing).
6. The 04a search finds the passing region only from some seeds (see "Search check" below); the session-4 multistart from known designs passed 9 of 9, but every passing design is thin.
7. **Fingertip sensor wiring** not designed yet: the plan is to cross each joint on the outside of the fork lug at the pin axis. It waits for the real sensor (tail length and width vary).

## Search check (04a `--search`, re-run after the frame fix)
Done (38 min, seed 7): the path-consistent search reached only −0.44, so the recommended design was **not** re-found (now 2 of 5 seeds). The stored design still evaluates at +0.03, and the new `thumb_frame()` check correctly flagged that this run's result differs from params. **Params unchanged.** New: free-joint searches found a knuckle-on-pivot family (+0.02), but it fails with real one-tendon closing (−1.6). Searches seeded from it found two more passing bent-carrier designs (+0.037, +0.049; details in 04a "Risks"). So passing designs are thin and hard to find, but not unique: use all three as starting points when 04a is re-run with the real finger geometry.

## Next actions
1. **(Ahaan) Order early December** (beats the Chinese New Year slowdown, 6 Feb 2027): build the cart from the spreadsheet, report the total (Q9), say who orders and pays (Q10), and check the school's Li-ion rules (Q7).
2. **(Team) Print in this order:** coupon → fill in `research/print-tolerances.md`; **finger_v1** (no supports) → the five hand-pull tests; thumb rig → its tests (`cad/thumb_rig_v0/README.md`), **after the tip-shape re-run settles the carriers**. Record results in `research/bench/`.
3. **(Claude, next session) Phase 2 work that doesn't need hardware:**
   1. Review and commit the two background studies (04a tip-shape check → params in its own commit, then re-run `cad/thumb_rig_v0`; forearm packaging → FOREARM_* params in their own commit).
   2. Palm and wrist plate layout in the D-024 frame: knuckle forks (finger_v1 design: slot wall as stop, no bar) with relief, the thumb socket and its 18 mm bending cut-out, tendon paths to the wrist, the wrist plate with couplers and tension adjusters. Ask Ahaan before deep work where his answer changes the plan.
   3. Thumb tendon route through the hollow pivot and round the knuckle; thumb moment arms.
   4. Fingertip sensor wire route once the sensor's tail is known.
   Done in session 4: support-free finger (finger_v1); 04a re-run with the real finger geometry.
   Then, as results arrive: coupon → clearances in params; finger_v1 → guides vs free spans (rule 9); thumb rig → thumb angles; motors → drive module and forearm layout.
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
