# Handoff: after session 10 (the mechanical release, coupler done)

_Written 2026-11-26 at the end of session 10, for the next Claude session (Opus, effort high, fresh session). Read `notes/STATUS.md` first; this file says what to do next and where to stop. The previous handoff (`2026-11-25_phase3-after-wrist-end.md`) still holds for everything not mentioned here, in particular its §3 table "When measurements arrive"._

## 1. What session 10 did
- **Ahaan's answers (2026-11-26):**
  - nothing new yet (no bench results, no Q14, no order, no calipers);
  - **release type (Q21):** a tool-free lid plus pull-tab coupler pins, knowing it is several actions, not one;
  - **lid (Q22):** a side hinge plus a magnet catch;
  - scope: release, then the documents, then small fixes; one subagent at a time.
- **Ruled out:** the old handoff's idea of letting the bulkhead's sheath-stop face move toward the hand. It can't slacken a tendon (rule 34).
- **`cad/coupler_v2` (job R1, Opus):** the coupler with a pull-tab pin; per-digit roll and tab side; checks over every pair of positions; keep-out for the lid; the Stage 1 rig switched to it. Details in D-038 and the brief's §9.
- **Found:** with their real shapes, coupler_v1s overlapped at mid-travel (index/middle, ring/little). The wrist end's Ø4 round stand-ins hid it (rule 44). coupler_v2 fixes it.
- **Small fix:** the thumb's IP pin is Ø3 × 16, as the finger (its fork measured 15.2 mm). README, part breakdown, procedure, Document 1 and parts list corrected and regenerated.
- **Notes:** D-038, rules 44–45, U29–U30, Q21–Q22, the brief `notes/briefs/2026-11-26_mechanical-release.md` with R1's outcome.
- **Fusion:** coupler_v2 uploaded (the keep-out is skipped: `SKIP` in `tools/fusion_sync.py`); the rig's coupler files and assembly have new versions.

## 2. First: one question round
Ask Ahaan (one AskUserQuestion round):
- **Bench results, order, calipers, Q14?** If any bench results arrived, handle them first (old handoff §2 and §3).
- **Coupler roll (U30):** nothing but the braid's twist holds a coupler's roll; the layout has 20–25° of room. Options:
  - **test first (recommended):** check on the rig (K2 / U30 steps in its README) before adding parts. In the first stand pose (hand up) gravity pulls along the tendon, so there's no tipping force; it matters in the horizontal pose and when worn;
  - thin roll-guide ribs in the collar, designed in R2 (more friction on every finger's travel, more to check);
  - a two-strand drive loop (changes the spool; not now).
- No question needed on the **comb-plate pockets**: they're a constraint for the future drive cartridge (shallow pockets behind the middle, ring and little tabs, from `cad/coupler_v2/export/bay_keepout.step`). Record it in params' forearm block in its own commit when the cartridge is designed, or now as a comment.

## 3. Next: jobs R2–R4, one at a time
Brief: `notes/briefs/2026-11-26_mechanical-release.md`. Add each job's outcome to its §9.

1. **R2, the hinged lid (Opus, high: hinge and catch design in a tight bay, with judgement).** The outline is the brief's §5. Fill in before dispatching:
   - **Keep-out:** `cad/coupler_v2/export/bay_keepout.step` is gitignored (16 MB). If it's missing, run `uv run --no-project --python 3.12 --with build123d python cad/coupler_v2/bay_check.py --keepout` first.
   - **Remove or cut back the thumb-side lid-screw tab** (index's tab needs the room); the 2 lid screws, their inserts and countersinks go (`LID_SCREWS`, `LID_SCREW` become hinge and magnet params).
   - **Wrist check 3** must use the real couplers from coupler_v2 (its builders and `COUPLER_DIGITS`), not the Ø4 rods.
   - **Hinge side:** pick from the keep-out. The future drive cover at y −47 must leave the lid's back edge free to swing (a note in params).
   - Add the 0.5 mm "open" tick to the collar's scale.
   - If Ahaan chose roll guides, add them here with a check that they touch only the bodies, not the tabs, and an estimate of their friction.
   - Keep the job smaller than R1 (≈ 490k tokens, 82 min, too close to the limit): the brief can name the hinge side and the magnet size if the main session can settle them from the keep-out first.
2. **R3, text and parts list (Sonnet, high: text updates from settled decisions).** After R2. D-038 is already written; R3 updates:
   - Document 1 (coupler, lid, release), Document 2 §15.3 and §20 item 1 (the release designed, unverified), Document 3's bench step B14;
   - the assembly procedure: the hinged lid, the pull-tab pins, a new service job "emergency release" and "re-hooking after a release";
   - the part breakdown, the parts list (`bom.py`: Ø2 × 6 pins, hinge pin, magnets, CA glue; drop the 2 lid screws and 2 inserts), the Stage 1 test sheet (K2 pull force, U30 roll, the lid catch);
   - U28's text (the lid's 2 screws are gone);
   - re-run every generator.
3. **R4, the firmware's departures (Sonnet, high: a well-outlined list checked against the code).** Fold the 24 departures in `firmware/odin_hand/README.md` into Documents 2–3; fix Document 2 §18.2's `arm` list; re-run the generators. Independent of R2–R3; it can go any time.
4. **Then:** Fusion sync (`forearm_wrist_v1` UPDATE collar, lid and assemblies), STATUS, the next handoff.

**Stop and write the next handoff** when R2–R4 are done and documented, or earlier if bench results arrive.

## 4. Loose ends (small)
- From the old handoff §4: the palm frame's wrist-face chamfer, the accepted print flags, the lid board screws, the mass re-run once the tray is real, Documents 1–3 not looked at in Word, the frame's unlocated "thin wall 0.03 mm".
- coupler_v2's access fails at 6 of 255 ring positions (ring at its open stop; thumb at 0–3.2 mm of travel, where its finger is nearly open anyway). Accepted for now; say so in the procedure.
- The thumb's tab, pulled, comes 0.47 mm from the forearm harness strip (at rest ≥ 2.53). The harness is a DEFAULT envelope; check with the real harness.

## 5. Working rules and process lessons
- **Commits:** Ahaan Nigam is the sole author, with no co-author lines. Short plain subjects. Work on `main` and push.
- **Params:** changes go in their own commit, with the reason.
- **One subagent at a time** (Ahaan, 2026-11-26). Review and commit each job before the next.
- **Fusion sync** after every new or changed part; close other Fusion documents first; big assemblies in a separate call. Large intermediate files go in `SKIP` and `.gitignore`.
- **Session 10 lessons:**
  - **Check the handoff's own ideas against the rules before offering them:** the bulkhead-cam release broke rule 34.
  - **Round stand-ins in clearance checks hide real clashes** (rule 44). When a part's real shape exists, check with it.
  - R1 on Opus used ≈ 490k tokens and 82 minutes: at the upper edge. Settle what the main session can (side, sizes) before dispatching, so the agent searches less.
