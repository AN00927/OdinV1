# Handoff: the study hand is built; what's next

_Written 2026-12-01, end of session 13 (local, with Fusion). It closes `2026-11-30_simplified-hand-fusion.md`. The measurement work in `2026-11-28_after-release.md` is unchanged and still waits on Ahaan (T0 motors, Q14 forearm thickness)._

## What was done (all committed and pushed to origin/main)
- **The study hand (D-039).** Simplified teaching versions of every part are in Fusion project **Odinv1 / study_hand**, each with a readable timeline, constrained sketches and values from `params/`.
  - **Parts (16 designs):**
    - fingers: finger_proximal, finger_distal;
    - knuckle blocks: knuckle_block, knuckle_block_index;
    - palm: palm_frame;
    - thumb: thumb_module, thumb_carrier, thumb_proximal, thumb_distal;
    - wrist end: wrist_collar, wrist_lid;
    - couplers: coupler, coupler_tab;
    - forearm: forearm_layout (level 1, provisional);
    - assemblies: study_hand_assembly, study_vs_real.
  - **The level is Ahaan's:** 8–12 own timeline steps per part, bought parts kept in each design.
  - **The assembly** has 28 joints: finger MCP/PIP 0–90°, thumb swing 0–125.3° between the click-stops, thumb MCP 0–60° and IP 0–80°, and coupler sliders 0–25.5 mm. It was clash-checked at open, closed, pinch, key and swing poses. The pinch gap is 0.138 mm, the same as the real hand. Every joint axis matches the real hand assemblies.
  - **`study_vs_real`** shows the real parts (from Odinv1) translucent red over the study hand. The light bulb on "REAL (from Odinv1)" toggles them.
  - Scripts, study sheets (one `.md` per part) and renders are in `study/simple_hand/`. The how-to and loader are in its README. The full job log is in `notes/briefs/2026-11-30_study-hand.md` (Progress + Outcome).
- **Real-part history test** (`study/real_history/`): knuckle_block_v1 rebuilt natively in Fusion (Odinv1 / real_history), 26 timeline items, matching the STEP to 0.010 mm; a rebuild takes about 10 s. Recommendation in its README: option (b), a mirror script per stable part (Q24).
- **Fusion tidy-up:** 71 superseded files moved to `Odinv1/_archive`, plus the 2 broken `_old` study assemblies to `_archive/study_hand`. `tools/fusion_sync.py` skips them.
- **Old-model pseudocode exercise** for the team: `docs/Odin_Old_Model_Pseudocode_Exercise.docx` (2 pages, 12 planted mistakes) and a separate answer key, built by `docs/build_old_model_pseudocode.py`.

## Rules learned (also in the brief §1 and Outcome)
- **Only one Fusion session per Autodesk account.** If Fusion is open on another PC (e.g. a school PC), this one is suspended and every connector call times out. Ask Ahaan to close the other session, then restart Fusion here with `%LOCALAPPDATA%\Autodesk\webdeploy\production\6a0c9611291d45bb9226980209917c3d\FusionLauncher.exe`. A "Recovered Documents" dialog may then block the connector until it's closed with Esc.
- **Never send a script while another is still running in Fusion** (after a connector timeout, wait and check with a read-only `document open` query). Overlapping scripts crashed Fusion once.
- **Save the host before inserting linked designs.** After building an assembly, close everything and reopen it cold to check its links; a hot session can hide stale version links.
- **Subagents hit the 5-hour usage limit twice.** Resuming them with SendMessage after the reset worked, and no work was lost.

## Open for Ahaan
1. **Q23:** does a power grip need the thumb swung or bent first? (The study index runs into the opposed thumb at 90/85.) Check with the real parts.
2. **Q24:** mirror the real parts in Fusion? Recommended (b), coupler_v2 next.
3. **CLAUDE.md:**
   - Ahaan's uncommitted edit moves the cad and research details into `cad/CLAUDE.md` and `research/CLAUDE.md`, and the setup notes into the `.claude/skills/` skills.
   - `.gitignore` line 35 (`CLAUDE.md`) ignores the two sub-files, so they aren't in git.
   - The folder table still needs rows for `study/simple_hand/` and `study/real_history/`; the session asked Ahaan how to commit this.

## Next
- Measurements (T0 motors, Q14 forearm thickness), as in `2026-11-28_after-release.md`; then the rest of the forearm.
- If Ahaan picks Q24 (b): `coupler_v2` mirror next (about 20–40 min), using `study/real_history/knuckle_block_v1.py` as the pattern.
- If a real part changes, re-run its study script only if one of its interfaces changed (the study scripts read `params/`, so a re-run picks up new values).
