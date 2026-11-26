# Handoff: after session 9 (wrist end, battery cradle, the documents, firmware and stand plate)

_Written 2026-11-26 at the end of session 9, for the next Claude session (Opus, effort high, fresh session). Read `notes/STATUS.md` first; this file says what to do next and where to stop._

## 1. What session 9 did
- **Ahaan's answers (2026-11-25):**
  - no bench results yet; motors not measured (T0);
  - Q19 (thumb ears) and Q20 (the collar's visible side screws): fine as is;
  - Q14 (forearm thickness) still open: no calipers. Q14 now says how to measure with a ruler and two books;
  - **one subagent at a time** from now on.
- **Real forearm parts:**
  - **`cad/forearm_wrist_v1` (D-036):** collar + lid. Every check passes against the real palm frame.
  - **`cad/battery_cradle_v1` (D-037).**
  - **`cad/stand_plate_v1`:** the aluminium plate, with a dimensioned drawing for the shop teacher.

  All three are in Fusion.
- **Team documents** (each made by its `docs/build_*.py`):
  - Part Breakdown;
  - Assembly and Tendon-Tensioning Procedure;
  - **Documents 1–3:** hardware spec with the physical audit as Appendix A; control rationale; complete pseudocode.
- **Hand firmware** `firmware/odin_hand/`: compiles with 0 warnings; not run.
- **Corrections found along the way:**
  - re-crimping can't take up creep: fit a new tendon after homing's spare travel is used (D-032, rule 12);
  - the lid's plug is 4-pin;
  - parts-list counts fixed (11 M2 clamps, 4 M3 anchors, M4 stand hardware);
  - D-030's turn rate is 4.9° per turn.
- **Rules 41–43.** Parts list base **$264–504, mid $384**: it straddles the $350 cap; the real cart decides (Q9).
- **How the work was split:** see the outcomes in `notes/briefs/2026-11-25_wrist-end-and-cradle.md` §9 and `notes/briefs/2026-11-25_docs-firmware-plate.md` §9. Most jobs took 200–440k tokens each on Sonnet; W1 used Opus.

## 2. First: one question round
Ask Ahaan (one AskUserQuestion round):
- **Bench results?** If any, handle them first (`notes/handoffs/2026-11-24_phase3-after-rig.md` §2). After a coupon update, re-run palm_frame_v1, then `forearm_wrist_v1.py --full`, the cradle and the plate. The documents regenerate from params.
- **Has the order gone in** (Q9, Q10), and **are there calipers** (borrowed or bought)? Every bench step starts with them.
- **Q14 measured** (ruler and books are fine)? Then the forearm tray can be built.
- **The mechanical release (§3, item 1):** confirm it's the next design job, and ask which kind of release Ahaan prefers. Give 2–3 options with a recommendation.

## 3. Next: what's worth doing before measurements
**Realistic runway:** about 1–2 more useful sessions without measurements. After that, returns drop fast; the project's bottleneck is building and testing, not design.
1. **The mechanical release** (safety; Opus, design judgement). Document 2 §20 item 1: if power dies while the hand grips, the non-back-drivable drives keep gripping. Today the only release is lid off, then push the coupler pins out with a key.
   - **Goal:** one quick action, with no tools, that slackens all five tendons, reachable with the hand on the stand.
   - **Candidates to weigh:**
     - a cam or lever that lets the bulkhead's sheath-stop face move toward the hand by a few mm, which slackens every tendon at once (it touches the wrist joint, so check it against D-036);
     - a pull-ring that frees the couplers;
     - a release at the drive cartridge (waits on T0).
   - It must not open during normal grips (40 N bursts).
   - Mark it unverified until T3 shows whether the drives hold without power.
2. **Fold the firmware's 24 departures into Documents 2–3** (Sonnet high; listed in `firmware/odin_hand/README.md`), so the documents and the code agree. Fix Document 2 §18.2's `arm` list to match. Re-run the generators.
3. **Small fixes:**
   - the thumb IP pin: `cad/thumb_v1/README.md:55` says Ø3 × 14, but finger_v2's PIP pin is Ø3 × 16. Measure the IP fork in thumb_v1's export, then correct the README, the part breakdown and Document 1's thumb box;
   - the collar's tick scale has no "open" tick at 0.5 mm (the procedure uses a spacer). Optional: add one.

**When measurements arrive:**

| Arrives | Then build |
|---|---|
| **Q14** (ruler and books) | Update `FOREARM_STATIONS` in its own commit. Keep the collar's y −47 section fixed: make the drive-bay flare an explicit design value. Re-run forearm_layout_v0 and check the cradle's `CRADLE_AXIS_Z` (14.93) still leaves ≥ 1.5 mm to the hatch. Then the palmar tray, covers, hatch and end cap. They must match `TRAY_TONGUE`, `COLLAR_JOINT_SCREWS`, `CRADLE_SCREWS`, `CRADLE_BOTTOM_Z`, and the end cap the plate's M4 square (`STAND_BOLT_SQUARE`). |
| **T0** (calipered motors, encoder plug direction) | The drive cartridge (PC first, aluminium plates later), comb plate at y −47. |
| **The coupon (T1)** | Every hole size in params, then re-run all parts and documents. |
| **Bought parts** (PH connectors, battery contacts, crimp sleeves, cord) | U25–U28, U18, U19: resize slots in params. |
| **Bench (H1, C1, T2–T5)** | The thumb margin (U13), the cord ratios, coupler travel, hold mode: the real design decisions. |

**Stop and write the next handoff** when the chosen work is done and documented, or earlier if bench results arrive.

## 4. Loose ends (small)
- **Palm frame's wrist face:** the collar's wrist face has a 0.4 mm elephant-foot chamfer and the frame's doesn't. Consider the same chamfer on palm_frame_v1 at its next re-run (cosmetic).
- **Accepted print flags:**
  - collar: 0.10 mm from the engraved M and R letters;
  - lid: a 0.39 mm sliver between the switch and LED holes.

  See the slicer preview.
- **Lid board screws:** M2 × 6 into 4.5 mm rail pilots. If one bottoms, use M2 × 5.
- **Mass:** ≈ 812 g (E). Re-run the mass chain once the tray is real.
- **Documents 1–3 render unchecked:** no Word on the agents' side. The procedure was checked in Word page by page; open the others once and look at the layout.
- **From earlier handoffs:** the frame's unlocated "thin wall 0.03 mm"; the thumb's `*_print.step` exports; the thumb's return cords in `return_cords.py` (after C1); the rig items in `2026-11-24_phase3-after-rig.md` §4.

## 5. Working rules and process lessons
- **Commits:** Ahaan Nigam is the sole author, with no co-author lines. Short plain subjects. Work on `main` and push.
- **Params:** changes go in their own commit, with the reason. If a params edit is mixed with other work, stage just that block (build it from HEAD + the block and `git update-index --cacheinfo`).
- **One subagent at a time** (Ahaan, 2026-11-26). Order the jobs by dependency and value; review and commit each before the next.
- **Fusion sync** after every new or changed part (`tools/fusion_sync.py`; all folders listed). Close other Fusion documents first; upload big assemblies in a separate call.
- **Process lessons from session 9:**
  - **Commit each job's work the moment it reports, even half-finished.** A laptop restart lost a live agent; only its committed checks survived.
  - **The 5-hour usage limit stops agents mid-job.** Resuming them with SendMessage after the reset works; a stalled (watchdog) agent can't be resumed. Tell agents to write their files early and save after each section.
  - **Renders catch geometry bugs:** W2b's renders showed the lid's rails 5 mm off (a polygon winding bug) that every numeric check had missed. Make the check measure the built part, not a separately built copy.
  - **Writing the procedure and the pseudocode found real design gaps:** the re-crimp, the 4-pin plug, the missing mechanical release. Documents are a design check, not just output.
