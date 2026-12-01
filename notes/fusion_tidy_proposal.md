# Fusion project Odinv1: tidy-up proposal (waiting for Ahaan's OK)

_Main session, 2026-11-30, handoff §9. Listing taken from Fusion (18 folders). Every file here is a plain body uploaded from a STEP in `cad/*/export/`, so nothing is lost: the repo stays the source and any file can be uploaded again. **Nothing moves until Ahaan says OK.** Then the files move to an `_archive` folder (same sub-folder names), nothing is deleted, and `tools/fusion_sync.py` is updated so it doesn't upload them again._

## Move to `_archive` (69 files)
| Folder | Files | Why |
|---|---|---|
| `finger_v1` | all 6 | Replaced by `finger_v2` (the finger to print). |
| `coupler_v1` | all 3 | Replaced by `coupler_v2` (D-038). |
| `palm_layout_v0` | all 9 | Layout model, replaced by `palm_frame_v1`, `knuckle_block_v1` and `thumb_v1`. |
| `thumb_rig_v0` | all 10 | The early thumb test rig, replaced by the real thumb (`thumb_v1`). It can still be printed from the repo. |
| `coupler_v2` | `bay_collar`, `bay_lid`, `bay_envelopes`, `bay_couplers_open`, `bay_couplers_mid`, `bay_couplers_closed`, `bay_couplers_worst_pair` | Check scenes from the coupler job. The collar and lid are in `forearm_wrist_v1`, and the couplers at the open stop are in its `assembly_with_hand`. |
| `forearm_layout_v0` | the 17 pieces (`battery`, `motors`, `spools`, `shell_*`, `end_cap`, ...) | All contained in `forearm_layout_v0_assembly`, which stays. |
| `forearm_wrist_v1` | `envelopes` | Contained in `assembly_with_hand`. |
| `stage1_rig_v0` | the 9 `asm_*` pieces | Pieces of the rig's `assembly`, which stays. |
| `thumb_v1` | the 7 `*_print` files | The same parts turned to their print pose. The hand-frame copies stay. |

## Keep
- **Real parts:** `finger_v2/proximal`, `distal`; `knuckle_block_v1`; `palm_frame_v1/frame`, `knuckle_block_index`; `thumb_v1` parts (`carrier`, `carrier_spigot`, `thenar_module_a/b`, `thumb_proximal`, `thumb_distal`, `thumb_pulley`); `forearm_wrist_v1/collar`, `lid`; `coupler_v2` parts (`coupler`, `coupler_with_loops`, `coupler_index`, `coupler_index_with_loops`, `pin`, `pin_tab`, `tab`); `battery_cradle_v1/cradle`; `stand_plate_v1`.
- **Assemblies:** `palm_frame_v1/assembly_open_opp`, `assembly_pinch` (the whole hand); `thumb_v1` 3 assemblies; `forearm_wrist_v1/assembly_with_hand`; `forearm_layout_v0_assembly`; `stage1_rig_v0/assembly`; `finger_v2/assembly_0deg/45deg/90deg`; `drive_v0/assembly_spoolB`.
- **Test pieces still to print:** `coupon`, `drive_v0` parts, `stage1_rig_v0` deck and rails.
- **Release demos:** `coupler_v2/coupler_pulled`, `coupler_index_pushed` (they show how the release works).
- **`study_hand`:** the new study hand.

## Questions for Ahaan
1. Is the list OK? (Optional extra: archive `finger_v2/assembly_45deg` and `90deg` too, since the study hand's joints will show the motion.)
2. **The `test` folder holds one file, "Untitled".** Is it yours? Left alone unless you say otherwise.
3. Have you made any Fusion files of your own (drawings, assemblies) that use the files above? Before moving anything, the script also checks each file for designs that reference it, and skips those.
