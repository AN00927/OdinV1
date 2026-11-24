# Handoff: Phase 3 — real parts, starting with the Stage 1 rig

_Written 2026-11-24 at the end of session 5, for the next Claude session (Opus, effort xhigh, fresh session). Read `notes/STATUS.md` first; this file says what to do next and where to stop._

## 1. Before you start: Ahaan's checkpoint answers
Phase 2 is done and waits for Ahaan's review of `docs/Odin_Pro_V1_Phase2_Checkpoint.docx`. **Ask for his answers first** (one AskUserQuestion round) if they aren't in `notes/OPEN_QUESTIONS.md` yet:
- **Q15:** accept the Phase 2 dimension set and **D-031** (thumb tendon route)?
- **Q16:** coupler travel margin. (a) Shorter coupler (recommended); (b) +3 mm service bay; (c) wait for T5.
- **Q17:** finger return springs. One cord per joint, tuned on the finger_v1 tests (recommended), or re-solve the thumb for a knuckle-first index.
- Also ask about: the cart total and ordering (Q9, Q10), and any bench results.

Record each answer in `OPEN_QUESTIONS.md` and set the status of D-029 to D-031 in `DECISIONS.md`. If Q17 = re-solve, that is a 04a search (`thumb_kinematics.py --pf-multistart`, 30–40 min). Give it to an Opus subagent with θ_i fixed at 0.

## 2. Your job, and where to stop
Phase 3 turns the layout models into **real, printable parts**, in build order (study 09). **This session: the Stage 1 rig** (one finger, its knuckle block, one drive, a real sheath path, coupler and adjuster), so the team can run tests T2–T5 as soon as the motors arrive.

**Do, in this order:**
1. **Knuckle block v1** (`cad/knuckle_block_v1/`): the palm layout's block made into a real part.
   - Start from `cad/palm_layout_v0` `make_block()`.
   - Add the per-joint return-spring anchors if Q17 = (a). The finger_v1 links need matching changes: a cord for each joint (`cad/finger_v2`?). Think it through first.
   - Insert and pin holes from the coupon results if they're in (`research/print-tolerances.md`), else the DEFAULT values with a note.
2. **Tendon coupler + barrel adjuster v1**: the forearm-side tendon hardware (study 10 §6).
   - If Q16 = (a), the coupler is ≤ 5 mm long (crimp loop + hook).
   - The adjuster: an M4 hollow screw (sheath stop) or a printed thread; check the coupon.
3. **Stage 1 rig base** (`cad/stage1_rig_v0/`):
   - a plate that holds `cad/drive_v0`, a comb hole, a coupler run, the adjuster, a sheath laid in a groove with the **same bends as the index route** (≈ 4° comb + 43° palm, R 25; `tendon_routes.py`), the knuckle block and finger_v1;
   - mounts for a kitchen scale or luggage-scale hook (T2, T5), and a place to read the coupler's travel (T5, Q16).
4. Make every part support-free, checked with augura in its print pose, rendered, and synced to Fusion (`tools/fusion_sync.py`, add the new folders to `FOLDERS`).
5. A **test sheet** for T2–T5 in `research/bench/`: what to measure, the pass criteria from study 09, and where the results go in params.

**Stop and write the next handoff** when the Stage 1 rig is printable and documented.

**Hand off earlier if:**
- the conversation is compacted twice;
- bench results arrive that move many params at once (calipered motors, the coupon);
- Ahaan's answers change the plan.

## 3. What is settled (don't reopen without asking Ahaan)
D-012 to D-030 (accepted or chosen), study 12's layout, and the frame D-024. In particular:
- **Palm build (D-029):** frame printed standing + 4 identical knuckle blocks on their backs + split thenar module. Wrist: 4 × M3 from the forearm bay into inserts in the hand. No cover.
- **Thumb stops (D-030):** M3 set-screw opposed stop, a strong M4 ball plunger, Hall sensor + magnet, a lock pin for the first build.
- **Sheath fan-out:** arc–straight–arc at R ≥ 25 (`SHEATH_BEND_R_MIN`). Sheaths stop on the floor of each block's socket; the thumb's stops in the frame.
- **Materials (D-025):** PETG for the hand; PC for spools and the drive frame.

## 4. Phase 3 work after the Stage 1 rig (for later sessions)
- **Real thenar module + carrier:**
  - the 7.5 mm MCP sector on the thumb's first link with its own hyperextension stop, and a **tunable** IP rest stop set on the rig to ≈ 0.5° bent at the pinch (study 12 §5);
  - G0's flared liner mouth;
  - the stop tab and posts, plunger notches, Hall pocket, lock pin;
  - the two halves' joining screws, and the module's screws to the frame;
  - a flat trim beside the index tunnel (study 12 §9).
- **Real frame:** clean the leftovers in study 12 §9:
  - the thumb sheath's stop face;
  - the joints between gallery segments;
  - the slivers at the corner of the index block's shelf.
- **Wire routes:** wait for the real sensors; the thumb's wires need a way across the swing joint.
- **Forearm parts** (study 10): palmar tray, covers, cartridge (PC), end cap, battery cradle.
- **Handoff items** from `Inputs/...Handoff...md` (STATUS lists them): the physical audit of Document 1, the part breakdown table, the fastener standard, and the assembly and tensioning procedure.

## 5. Results that may arrive from the team meanwhile
| Result | Do |
|---|---|
| Coupon (`research/print-tolerances.md`) | Set `CLEAR_*` and the insert hole size in params (own commit); re-run finger_v1, palm_layout_v0, drive_v0; decide the fastener standard |
| finger_v1 hand-pull tests | Travel (25.5 predicted), friction, stops, **closing path (U15, Q17)** |
| Thumb rig | Set `THUMB_PHI_OPPOSED` (the set screw covers ±2°); re-run `--check` and the palm layout; check the click-stop holds (U16) |
| Motors calipered (T0) | Update `params/N20`; re-run drive_v0, forearm_layout_v0, then the palm layout and `phase2_checks.py` |
| Sheath bend test (U14) | If 25 mm kinks or drags, raise `SHEATH_BEND_R_MIN`, re-run `tendon_routes.py` and the palm layout (the fan-out bends grow) |
| School checks (Q13), forearm thickness (Q14) | As in STATUS |

## 6. Working rules (from CLAUDE.md and Ahaan's preferences)
- **Commits:** Ahaan Nigam is the sole author. **No Co-authored-by or other AI credit.** Short plain subjects. Work on `main`, push to `origin/main`. Params changes go in their own commit with the reason.
- **CLAUDE.md is local only.** Edit it freely; it isn't committed.
- **Ask early:** options plus a recommendation (first option, "(Recommended)"). Say plainly when to pause, test or restart.
- **Keep costs low:** Opus for judgement; Sonnet (high or xhigh) for well-outlined jobs.
- **Fusion:** every new or changed part goes to project **Odinv1** with `tools/fusion_sync.py`; have no other Fusion document open while it runs.
- **Before calling a part done:** renders, key dimensions, fits against mating parts, augura printability, unverified items noted, Fusion sync. **Rule 30:** check each channel against neighbouring parts' seats, not just against each other.

## 7. Files to read for this job
1. `notes/STATUS.md`, `notes/DESIGN_RULES.md` (all, especially 8a, 11, 17–19b, 27–33).
2. `research/trade-studies/12-palm-and-wrist.md` (the palm, the routes and the checks), `09-build-stages-and-tests.md` (Stage 1 and T2–T5), `10-forearm-packaging.md` §6 (coupler, adjuster, comb).
3. `cad/palm_layout_v0/palm_layout_v0.py` (`make_block`), `cad/finger_v1/finger_v1.py`, `cad/drive_v0/drive_v0.py`, `firmware/bench_stage1/README.md`.
4. `research/calcs/tendon_routes.py` and `phase2_checks.py`.
