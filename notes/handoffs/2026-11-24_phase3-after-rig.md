# Handoff: Phase 3 after the Stage 1 rig

_Written 2026-11-24 at the end of session 6, for the next Claude session (Opus, effort high or xhigh, fresh session). Read `notes/STATUS.md` first; this file says what to do next and where to stop._

## 1. What session 6 did
- **Checkpoint answers recorded (Q15–Q17):** Phase 2 accepted; one return cord per joint.
- **D-032:** no barrel adjusters. They couldn't change tension, because the sheaths sit in fixed tunnels.
  - Sheaths stop on the bulkhead face.
  - Finger tendons end in a crimped loop; the drive tendon in a knotted loop.
  - The coupler is a clevis with a flush Ø2 × 4 pin.
  - Stack 12 mm; 4.5 mm spare travel.
- **D-033:** per-joint return cords with clamp screws. The PIP cord needs 3–7 × the MCP cord's stiffness (`research/calcs/return_cords.py`).
- **Built and checked:**
  - `cad/finger_v2`, `cad/knuckle_block_v1`, `cad/coupler_v1`, `cad/stage1_rig_v0`;
  - drive_v0 tweaks;
  - the test sheet (`research/bench/`, `docs/Odin_Pro_V1_Stage1_Test_Sheet.docx`);
  - the firmware `guard` command;
  - the forearm layout, studies and parts list brought into line;
  - new study 13.
- **Fusion:** finger_v2, knuckle_block_v1, coupler_v1 and stage1_rig_v0 are uploaded, and drive_v0 has new versions. **forearm_layout_v0 is only partly updated: 7 of 18 files are at v2.** The run stopped when a Fusion document (the rig assembly) was opened.
  - **Still at v1:** motors, mount, panel, power, shell_front_cover, shell_palmar_tray, shell_rear_cover, spools, stand, tendons, wiring.
  - With no other Fusion document open, re-run `tools/fusion_sync.py` with `FOLDERS = ["forearm_layout_v0"]` and `UPDATE` listing those 11 stems (`"forearm_layout_v0/motors"`, …).
  - The connector times out after a few files but Fusion keeps going. Afterwards, check the versions with a read-only script.
- **Way of working:** a design brief in `notes/briefs/`, four parallel subagents (Opus for CAD geometry, Sonnet for text and docs), and the main session reviewing and committing. It worked well; keep it. The agents shared the build123d MCP with prefixed variables and had no clashes.

## 2. First: any bench results?
Ask Ahaan (one AskUserQuestion round) whether any of these exist yet, and handle them first:

| Result | Do |
|---|---|
| **Coupon** (`research/print-tolerances.md`) | Set `CLEAR_*`, `SCREW_PILOT`, `INSERT_HOLE` in params (own commit). If the M3 insert hole grows past 4.0, the knuckle block's insert-to-side wall drops below 1.6: move the inserts in (`BLOCK_INSERTS`) and re-check the frame shelf. Re-run finger_v2, knuckle_block_v1, the rig, drive_v0, palm_layout_v0. Decide the fastener standard. |
| **Motors calipered (T0)** | `params/N20`; re-run drive_v0, the rig (tendon height H_T follows the drive), forearm_layout_v0, phase2_checks. |
| **Cord calibration (C1, U18)** | Put E·A per cord size into `return_cords.py`; predict the closing path with the real cords; recommend the starting pair. |
| **Closing path filmed (U15)** | **Re-score study 04a with the measured curved path (U20).** 04a's `path_angles` assumes straight lines, so add a mode that takes a measured (MCP, PIP) table. This is an Opus job: it is the thumb's pass/fail. |
| **Coupler travel / stretch (K1, U17), crimp size (U19)** | Update `CRIMP_SLEEVE`, check `COUPLER_MARGIN` against the measured travel. |
| **Thumb rig** | As the previous handoff: `THUMB_PHI_OPPOSED`, `--check`, palm layout. |

Hand off early if many params move at once.

## 3. If there are no bench results: Phase 3 continues (build order, study 09)
**Next part: the real thenar module + thumb carrier** (D-029, D-030, D-031; study 12 §5–6; previous handoff §4):
- The carrier, with the 7.5 mm MCP sector on the thumb's first link and its own hyperextension stop. Build the thumb links from finger_v2 (`make_proximal(l_prox)`, `make_distal(..., y_clamp=...)`): the short thumb distal needs `y_clamp` 5.2–8.3.
- A **tunable IP rest stop** (set screw or shim), set on the rig to ≈ 0.5° bent at the pinch.
- G0's flared PTFE liner mouth.
- The click-stop parts (D-030): M3 set-screw opposed stop + nut, M4 ball plunger notches, Hall sensor pocket + magnet, the Ø2 lock pin.
- The module's two halves and their joining screws; the module's screws to the frame; the flat trim beside the index tunnel (study 12 §9).
- Checks as in palm_layout_v0 (thumb at both stops ±2°, swing, grip poses, tunnel-vs-seat rule 30). Re-run `thumb_kinematics.py --check` if anything thumb-side moves.

**Then:** the real palm frame (study 12 §9 leftovers), the wire routes (wait for real sensors), the forearm parts (study 10; keep the bay length: its 4.5 mm spare is the creep allowance), and the handoff items in STATUS ("Handoff items not yet covered").

**Stop and write the next handoff** when the thenar module and carrier are printable and documented, or earlier if bench results arrive.

## 4. Loose ends from session 6 (small)
- **The rig:**
  - The deck's fist slot has a 19.2 mm flat ceiling. augura says it needs support; the X1E should bridge it (≈ 0.3 mm sag). Look at the slicer preview before printing.
  - The sheath's 40.6 mm straight has no bridge holding it down. Add one if the sheath lifts in T4.
- **The test sheet:**
  - At the pinch pose (80/11) the pad faces 111° from down, so a pan can't be square to it. T5 there is approximate.
  - Study 09's "continuous current limit" has no number. T0 fills it from the motor listing.
- **The coupler:** its side walls are 1.3 mm (width 4, slot 1.4). It carries almost no load, but check it after the T5 life test.
- **The checkpoint doc** `docs/Odin_Pro_V1_Phase2_Checkpoint.docx` still describes the adjusters. It is a historical checkpoint record: leave it. Phase 4's Documents 1–3 must follow D-032.

## 5. Working rules (unchanged)
- **Commits:** Ahaan Nigam is the sole author, with no co-author lines. Short plain subjects. Work on `main` and push.
- **Params:** changes go in their own commit, with the reason.
- **CLAUDE.md** is local only.
- **Ask early:** give options with a recommendation.
- **Subagents** for well-briefed jobs: Opus for judgement, Sonnet high for outlined jobs. Say in one line why each model was picked.
- **Fusion sync** after every new or changed part, with no other Fusion document open.
