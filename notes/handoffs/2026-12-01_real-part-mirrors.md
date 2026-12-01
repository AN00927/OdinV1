# Handoff: mirror every real part in Fusion, with full history

_Written 2026-12-01, end of session 13. **Ahaan's call (Q24):** yes, mirror all the real parts, as a separate job after the simplified study hand. The study hand is done (`2026-12-01_study-hand-done.md`). Needs a **local** session with Fusion open and the Fusion connector on. Read `notes/STATUS.md` first._

## 1. What a "mirror" is
- A mirror is the **real part, not simplified**: every feature that changes its shape, rebuilt natively in Fusion by a script, so Ahaan gets a timeline he can step through.
- **build123d + `params/` stay the source of truth.** Every check, export and document keeps reading them. The Fusion mirror is a readable copy: after a real part changes, re-run its mirror script (about 10 s) and Fusion saves a new version.
- **The pattern exists:** `study/real_history/knuckle_block_v1.py` rebuilds `cad/knuckle_block_v1` with 26 timeline items in 8 groups and 75 parameters. It matches the STEP to 0.010 mm, the volume is identical, and every hole axis deviates 0.0000. The tooling is `compare_step.py` (build123d comparison) and the write-up is `study/real_history/README.md`. Read all three first.
- **Drift guards, as in the pattern:**
  - constants that exist only in a build123d script are read from that script at run time;
  - computed values become Fusion expressions checked against the source's own value;
  - the run stops if the source's list of cuts gains or loses one.

## 2. Which parts, in what order (smallest and most stable first)
Estimates are the test agent's rough guesses from script size, not measured.

| # | Real part (cad folder → STEP) | Estimate | Notes |
|---|---|---|---|
| 1 | `coupler_v2` → coupler, coupler_index, pin_tab/tab | 20–40 min | Simple; good second example. |
| 2 | `knuckle_block_v1` index variant (`palm_frame_v1/knuckle_block_index`) | 15–30 min | Extend the existing mirror with a variant. |
| 3 | `finger_v2` → proximal, distal | 45–90 min | Teardrops, heel stops, cord lanes; the finger may change after the Stage 1 test, and then it's a re-run. |
| 4 | `thumb_v1` → thumb_proximal/distal, pulley, carrier, carrier_spigot, thenar_module_a/b | 2–3 h | Tilted 3D axes from `thumb_frame()`; the study thumb (`study/simple_hand/fusion/thumb_geom.py`) shows how to lock 3D points. |
| 5 | `battery_cradle_v1` → cradle; `stand_plate_v1` | 1–2 h | Mostly prismatic. |
| 6 | `forearm_wrist_v1` → collar, lid | 3–5 h | Lofts. |
| 7 | `palm_frame_v1` → frame | 3–5 h | Lofted shell and swept tunnels. **Try one loft first** to see whether Fusion can match it exactly. If it can't, report the deviation and ask Ahaan whether a documented tolerance is OK. |

Optional, and only if Ahaan asks: the test pieces `coupon`, `drive_v0` and `stage1_rig_v0`; `forearm_layout_v0` is a layout model, not a part.

## 3. Where things go
- **Repo:** `study/real_history/<cad folder>/<part>.py`. The existing `knuckle_block_v1.py` may move into `study/real_history/knuckle_block_v1/` to match; fix its README paths if it does. Add a `mirror_all.py` loader target that re-runs every mirror, and extend `compare_step.py` to take any part.
- **Fusion:** Odinv1 / real_history / `<cad folder>` / `<part>`, the same names as the plain-body copies in the cad folders. The plain-body copies stay where they are until Ahaan says otherwise.
- **README:** `study/real_history/README.md` gets one table row per mirrored part: timeline items, groups, the largest deviation against the STEP, the run time, and what was left out.

## 4. Acceptance per part
- Matches its STEP: volume equal to 3 decimals (Fusion's own figure; OCC volumes on Fusion STEP exports can be wrong, so also use plane sections), the bounding box identical, every cylinder or cone axis and diameter deviation ≤ 0.001, and the largest surface deviation ≤ 0.02 mm (report it).
- Every sketch fully constrained. Every dimension is a parameter or an expression; parameters have the same names as `params/` and their tags.
- One named timeline group per idea. Features are named after the build123d cut keys, as in the pattern.
- Bought parts are left out: they don't change the part's shape. The study hand already shows them.
- 3–4 renders in `study/real_history/renders/`.
- After building, close everything and reopen the design cold to check it.

## 5. How to run it (lessons from session 13)
- **One subagent at a time; commit and push after each part** (Ahaan). Main session on Opus, which reviews each part. Agents:
  - Opus high for parts 4, 6 and 7 (3D axes, lofts);
  - Sonnet xhigh for parts 1, 2, 3 and 5 once part 1 has confirmed the pattern.
- Write a brief, `notes/briefs/<date>_real-part-mirrors.md`, with a Progress section the agents append to and an Outcome entry per part, so that usage-limit check-ins can resume work. Resume a stopped agent with SendMessage after the limit resets.
- **Fusion gotchas:** see `notes/briefs/2026-11-30_study-hand.md` §1 and the Outcome entries. The main ones:
  - only one Fusion session per Autodesk account (close it on any other PC);
  - never send a script while another is still running;
  - a "Recovered Documents" dialog after a restart blocks the connector until Esc;
  - restart Fusion with `%LOCALAPPDATA%\Autodesk\webdeploy\production\6a0c9611291d45bb9226980209917c3d\FusionLauncher.exe`.
- When a real part changes later, re-run its mirror in the same commit as the build123d change. A line in `.claude/skills/fusion-sync/SKILL.md` saying so would make that routine.

## 6. Where to stop
After all seven rows of §2, or earlier if a lofted part can't match its STEP within tolerance: report that to Ahaan before mirroring the other lofted part. Update `notes/STATUS.md`, the folder row in `CLAUDE.md` if the layout changed, and write the next handoff.
