# Handoff: after session 11 (the mechanical release, as built and documented)

_Written 2026-11-28 at the end of session 11, for the next Claude session. Read `notes/STATUS.md` first; this file says what to do next. Still valid: §3 "When measurements arrive" in `2026-11-25_phase3-after-wrist-end.md`, and the loose ends below._

## 1. What session 11 did
- **Ahaan's answers:** no bench results, order or measurements yet. Coupler roll (U30): **test first** on the rig.
- **R2, the hinged lid:** built on +X with 3 magnet pairs, and every check passed. **Then reverted.**
  - Its 105° stop sat 3.5 mm from the axis, with the lid's edge 67 mm out, so ≈ 2 N at the edge could break it, and no layout fitted that took a firm push (rule 46).
  - **Ahaan: tools are fine, keep the 2-screw lid.**
- **R2b:**
  - the screwed lid's thumb-side tab overlaps index's pull tab, so **index has no tab**: a flush Ø2 × 4 pin pushed out with a 1.5 mm key, reachable from 5 mm of index travel (rule 47, U31);
  - the wrist end's checks 3 and 5 now use the real couplers.
- **R3 + R4:**
  - D-038 rewritten; Documents 1–3, the procedure (S7 emergency release, S8 re-hooking), the part breakdown, the parts list (base $268–513, mid $390) and the test sheet (K2, U30);
  - the firmware's 22 departures folded into Documents 2–3; the `arm` list fixed.
- **Fusion:** coupler_v2's index files uploaded; the bay layouts, the wrist assembly and the envelopes have new versions. The Fusion data API failed twice ("InternalValidationError ... folders") and then worked again: if it happens, wait and retry rather than debugging the script.
- **Params:** comb-plate pockets note; index's plain pin (`COUPLER_DIGITS["index"]` ring end 0 = no tab, `plain_pin`, `plain_hole`). `research/calcs/magnet_pull.py` stays as a general estimate.

## 2. First: one question round
Ask Ahaan (one AskUserQuestion round):
- **Anything new:** bench results, the order and cart total (Q9/Q10), calipers on the motors (T0), forearm thickness (Q14)? If bench results arrived, handle them first (§3 of the 2026-11-25 handoff).
- **K2 pass marks** (proposed by R3, not confirmed):
  - a tab pull ≤ 10 N at 20 N tendon tension;
  - index's push "a firm thumb push or easier" on a 1–4 feel scale.

  Accept, or change them?
- **The parts list is $390 mid against the $350 cap.** The new hex key set and CA glue add $4–9; the school may have both. Make them optional?

## 3. Next work (pick with Ahaan; one subagent at a time)
The release and documents are done. Most of what's left waits on parts or measurements, so the useful work without them is small:
1. **Loose ends (main session or one small agent):**
   - the palm frame's wrist-face chamfer;
   - the frame's unlocated "thin wall 0.03 mm";
   - the lid board screws' length;
   - study 08's hand-kept totals are behind `bom.py` (regenerate with `bom.py --md` or say it's superseded);
   - Documents 1–3 never looked at in Word: a visual pass, ideally by Ahaan;
   - the wrist end's old print-pose renders.
2. **When the motors arrive (T0):** caliper them into `params/N20` and re-run drive_v0 and the forearm layout. Then the drive cartridge with the comb plate's pockets (params note), and the drive cover (it must clear the lid's back edge at y −47).
3. **When Q14 arrives:** the forearm tray, covers and end cap.

## 4. Loose ends carried over
- The palm frame's wrist-face chamfer, the accepted print flags, the lid board screws, the mass re-run once the tray is real, the frame's "thin wall 0.03 mm".
- Access fails at 5 of 204 tabbed positions: ring at its open stop, and thumb within 3.2 mm of its open stop. It's stated in the procedure.
- The thumb's pulled tab is 0.47 mm from the forearm harness strip, a DEFAULT envelope: check with the real harness.
- With the couplers anywhere, the lower wrist screws have only 31° / 32° of key swing, so take the couplers out before removing the hand (in the procedure).

## 5. Working rules and process lessons
- **Commits:** Ahaan Nigam is the sole author, with no co-author lines. Short plain subjects. Work on `main` and push. Params in their own commit.
- **One subagent at a time.** Review and commit each job before the next.
- **Never put token limits in a subagent's brief** (Ahaan, 2026-11-27). Control size by splitting work into well-scoped jobs in the main session.
- **To pause a subagent,** SendMessage it to stop at a safe point and log progress. A long run it started keeps going, and its end wakes the agent, so also tell it to stay paused when that happens. A session end kills in-flight runs: on resume, check `git status` and tell the agent what is actually on disk.
- **A usage-limit stop is resumable:** SendMessage the same agent after the reset. Check its changes (diff, grep for anything odd) before resuming, because its work wasn't reviewed.
- **Session 11 lessons:**
  - Before building a mechanism, estimate its weakest point's load with the lever arms: rule 46 would have caught the hinge stop before a ≈ 490k-token job.
  - Check release features against the lid's fixed parts, not only against each other (rule 47).
  - "Tools are fine" removed the whole reason for the hinge. Ask what a feature is for before designing it.
