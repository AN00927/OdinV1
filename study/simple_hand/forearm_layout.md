# Study part: forearm layout (LAYOUT ONLY, PROVISIONAL)

Fusion design **Odinv1 / study_hand / forearm_layout**, built by `fusion/forearm_layout.py` (`build()`). The real layout model is `cad/forearm_layout_v0` (`export/forearm_layout_v0_assembly.step`); the motor and spool sizes come from `cad/drive_v0`, the cells from `cad/battery_cradle_v1`. The fit check is `fusion/layout_check.py`.

> **Provisional.** No motor has been measured (test T0, question U9), and the forearm's thickness halfway and near the elbow was never measured (Q14: the shell assumes 0.80 and 0.85 times the width). Every size below that is not measured says so in its parameter comment ([PROVISIONAL], [DEFAULT] or [DERIVED]) and in its group name. Do not take a clearance from this model as a result.

| Iso (shell see-through) | Side (Right view, wrist at the top) | Above (Front view) | From the elbow end (Bottom view) |
|---|---|---|---|
| ![iso](renders/forearm_layout_iso.png) | ![side](renders/forearm_layout_side.png) | ![above](renders/forearm_layout_above.png) | ![elbow end](renders/forearm_layout_elbow_end.png) |

## In plain terms
Behind the wrist collar the forearm holds the five motors that pull the tendons, the battery and the two circuit boards. This design shows **where each of them sits and how much room it takes**, as plain blocks and cylinders at their real size and place. It is a floor plan, not a part: nothing here is printed or moves. Its job is to let you see the whole forearm at once and to show what "does everything fit?" means, which the real layout model (`cad/forearm_layout_v0`) checks with numbers.

The forearm starts where the collar's service bay ends (y −47) and runs to the stand face at the elbow end (y −230). The shell is drawn see-through so you can see inside. Front view = looking at the back of the forearm, the hand's side at the top of the screen.

## Terms
- **Station:** a cross-section of the forearm at a chosen distance from the wrist. `FOREARM_STATIONS` lists three used here: y −47 (the bay end), −115 (halfway) and −230 (the stand face). **Loft:** a solid made by blending between outlines; here a smooth blend through the three station outlines. **Shell:** hollowing a solid to an even wall (2.5 mm).
- **Drive cartridge:** the frame that holds the five drives. **Drive:** one motor, with its spool and bearing. **Slot:** the window in the cartridge where one drive lies. **Comb:** the cartridge's front plate (y −47), with a hole for each tendon.
- **Motor + encoder block:** the gearmotor (gearbox 9 + motor can 15), the **encoder** board on its back (8) and room for the encoder's plug and cable (6): 38 mm long, 12 × 10 across. **Spool:** the drum the tendon winds on (Ø11 flanges). **Layer:** the three upper (dorsal) drives and two lower (palmar) drives are at z +11 and −11, with a 12 mm lane between them for the tendons.
- **18650 cell:** the rechargeable battery cell, 18.5 mm across and 65.2 mm long. **Power board / logic board:** the board with the motor drivers and the board with the microcontroller.

## The timeline, group by group
30 timeline rows in 6 groups, one component each. Every sketch (10 in all) is fully constrained and every dimension is a user parameter or an expression of them.

| # | Group (component) | Rows | What it stands for |
|---|---|---|---|
| 1 | Shell envelope: 3 station outlines lofted, shelled to 2.5 walls | 9 | The forearm's outside: three rounded rectangles (on planes at y −47, −115, −230), one loft through them, then a shell with both ends open. The first outline is the collar's bay-end outline, so the two meet. Drawn 75 % see-through. |
| 2 | Drive cartridge: one block with the 5 drive slots cut through it | 5 | One block 59.1 × 49 × 38 (y −47 to −96) and one sketch of five 13 × 12 windows, cut across it: three on the upper layer, two on the lower. |
| 3 | Motors and spools: 5 + 5 | 7 | Five 12 × 10 × 38 motor blocks, each in its slot, and five Ø11 cylinders for the spools. Three drives have their spool toward the thumb side (−X), two toward the little finger (+X), as in `DRIVE_SLOTS`. Each body is named after its drive (D1 index, D2 ring, D3 little, P1 thumb, P2 middle). |
| 4 | Battery cells: 2 × 18650 | 3 | Two cylinders Ø18.5 × 65.2 side by side (x ±10.3), along the forearm at y −108.4 to −173.6, under the hatch on the back. |
| 5 | Boards: power board and logic board | 3 | Two blocks 50 wide, 38 and 68 long, 18 high, on the palm side under the cells (y −102 to −140 and −142 to −210). |
| 6 | End cap: a block closing the shell | 3 | A plain block y −218 to −230 (`END_CAP_T` 12), 0.3 mm inside the shell. |

## The dimensions that matter, and what is not measured
| Name | Value (mm) | Tag | Status and how to measure it |
|---|---|---|---|
| `FOREARM_STATIONS` | y −47: 70.15 × 51.96; −115: 71.7 × 57.4; −230: 78.2 × 66.5 | PROVISIONAL | Widths at the wrist, halfway and near the elbow are measured. **Thicknesses at −115 and −230 are assumed (Q14).** Measure the forearm's back-to-palm thickness at 11.5 cm and 23 cm from the wrist crease (arm palm-down, relaxed; two books and a ruler if no calipers), average 2–3 readings, and put them in `FOREARM_STATIONS`. |
| `SHELL_WALL` | 2.5 | PROVISIONAL | Print choice. |
| `N20` (`MOTOR_W` × `MOTOR_H`, gearbox, can, encoder, `CABLE_EXIT`) | 12 × 10; 9, 15, 8, 6 long | DEFAULT | Typical GA12-N20 gearmotor with encoder. **Caliper each real motor (T0.1 in `research/bench/stage1_results.md`):** body width and height, gearbox and can length, encoder board and where its plug points. A plug that points backward may need 12 mm, not 6. |
| `SPOOL_FLANGE_D`, `SPOOL_X0`, `SPOOL_END` (study) | Ø11; 3.0 … 15.1 from the gearbox face | from `drive_v0.py` | Printed part; set by the spool design. |
| `DRIVE_Y`, `DRIVE_LAYER_Z` | y −56.5, −71.5, −86.5; z ±11 | DERIVED / PROVISIONAL | Layout choice: 12 mm drive body + 3 mm air, 12 mm lane between the layers. |
| `CELL_18650` | Ø18.5 × 65.2, contact 4.9 | DEFAULT | Caliper the real cells; buy flat-top, unprotected cells only (a protected cell is longer). |
| `CELL_PITCH`, `CRADLE_AXIS_Z`, `CRADLE_Y` | 20.6; 14.93; −102 … −180 | PROVISIONAL / DERIVED | From `cad/battery_cradle_v1` (cells 1.5 mm below the hatch under the thinnest part of the shell). Moves if the thickness (Q14) changes. |
| Board sizes (study) | 50 × 38 and 50 × 68, 18 high | DEFAULT | Estimates from listings. Caliper the real boards with their headers and plugs when they arrive. |
| `END_CAP_T` | 12 | PROVISIONAL | The real cap has a 4 mm end plate, side walls, bosses for the M4 and 1/4"-20 inserts. |

## What was simplified from the real model
| Real layout (`cad/forearm_layout_v0`) | Study design |
|---|---|
| Shell straight between four stations (creases at y −45 and −115), split into a palm tray, two covers and a hatch, with the firewall and the end cap's pocket | One smooth see-through hollow tube through three outlines (the width is up to 0.6 mm less than the real line between the stations). No split, no hatch, no firewall (y −97 to −100) |
| Cartridge: four flat plates, rails, a comb plate with its tendon holes, a rear plate | One solid block with five tunnels. It fills the corners the real plates leave open, so it is closer to the shell (0.9 against the real 2.06) |
| Motor: gearbox, can, encoder, plug and the 10 mm shaft | One block (no shaft) |
| Spool: flanges, cone, hub, D-bore, anchor hole, the Ø3 stub axle into its bearing | One Ø11 cylinder from the spool's start to its hub end (the stub, 4 mm more, is left out) |
| Cells with the cradle (`battery_cradle_v1`), contacts and foam | The two cells only |
| Boards: perfboards and the USB plug zone | Two blocks |
| End cap with pocket, bosses and inserts, stand plate behind it | A plain block inside the shell, and no stand plate |

**Skipped altogether** (all in the real layout): the tendons and the couplers' travel (see the `coupler` design), the hand connector, harness and mode switch/LED, the BMS, fuse holder and soft-power module, the power button, USB-C and EMG sockets, the stand's inserts and plate, the motor leads and wiring, fasteners.

## Check against the real model
Measured with build123d on the Fusion STEP export and on `forearm_layout_v0_assembly.step`; overlaps with Fusion's Boolean on copies of the saved designs (`layout_check.py`); gaps with Fusion's minimum-distance measure. Hand frame, mm.

| Interface | Study | Real | Match |
|---|---|---|---|
| Shell outside: width × thickness at y −47.5, −115, −229.5 | 70.15 × 52.01; 71.70 × 57.41; 78.17 × 66.47 | 70.16 × 52.01; 71.71 × 57.41; 78.18 × 66.47 | yes (0.02) |
| Shell outside between stations: y −80, −140, −180, −217 | width 70.70, 72.70, 74.78, 77.23 (thickness within 0.02) | 70.90, 73.12, 75.38, 77.47 | no, by design: up to 0.60 narrower (smooth loft) |
| Where the layout meets the collar | shell starts at y −47.000; outline 70.15 × 51.96 = the collar's bay-end outline; cartridge face y −47 | collar ends at y −47.000 | yes: 0.000 gap, 0 overlap with the collar and the lid |
| Cartridge | x ±29.55, y −47 … −96, z ±19 | same envelope (plates and rails) | yes |
| Motors (5) | x −29.55 … 8.45 (ring, little) and −8.45 … 29.55 (index, thumb, middle); y at −56.5, −71.5, −86.5 ± 6; z ±(6 … 16) | same, with the shaft (x to ±18.45) | yes (no shaft) |
| Spools (5) | Ø11, x ±(11.45 … 23.55), same y and z | x to ±27.55 (the stub axle) | yes (no stub) |
| Cells | Ø18.5, x ±(1.05 … 19.55), z 5.68 … 24.18, y −108.4 … −173.6 | x ±(1.0 … 19.5): same y and z | yes (0.05: `CELL_PITCH` 20.6, the layout used 20.5) |
| Boards | x ±25, y −102 … −140 and −142 … −210, z −23.68 … −5.68 | same | yes (0.00) |
| End cap | block x ±35.96, z ±29.98, y −218 … −230 | outer envelope x ±39.10, z ±33.25 (the shell's wall makes up the rest) | by design |
| Overlaps | 0 in 374 pairs (the 17 layout bodies against each other, the collar and the lid) | the real layout also has 0 | yes |
| Gaps to the shell's inside | cartridge 0.90, power board 1.40, cells 1.75, motors 2.49 – 2.96, logic board 2.92, spools ≥ 6.99 | cartridge 2.06, motor ends 2.5, power board 1.4, cells 1.75 (design envelope) | boards, cells and motors agree; the cartridge's corners are the difference (above) |

## Model it yourself
1. **Parameters.** Add the three stations from `FOREARM_STATIONS`, `SHELL_WALL`, the motor and spool sizes and the five drive positions.
2. **Shell.** Make planes at y −47, −115 and −230. On each, a rounded rectangle (corner = a quarter of the thickness). Loft through the three outlines, then Shell with both end faces removed.
3. **Cartridge.** On the XZ plane draw its 59.1 × 38 outline and extrude from y −47 to −96. On the YZ plane draw five 13 × 12 rectangles at the drive positions and cut them across the block.
4. **Motors and spools.** On the YZ plane draw the five 12 × 10 rectangles and the five Ø11 circles at the same centres. Extrude each set from its gearbox face outward (two extrudes each, because the drives point two ways).
5. **Cells, boards, cap.** One sketch each, extruded to their lengths.

## Self-check questions
1. **Why are the drives in two layers, 22 mm apart in z?** Each drive lies across the forearm (59 mm wide) and takes 15 mm along it. Five in one row would need 75 mm of forearm length; in two layers (three and two) they need 45. The 12 mm lane between the layers is where the rear drives' tendons pass the front ones (the tightest is 0.7 mm).
2. **Why must the forearm be measured before the real layout is trusted?** The shell's thickness at y −115 and −230 is assumed. A thinner arm makes the cells and boards tight (the power board has only 1.4 mm, the cells 1.75). Change `FOREARM_STATIONS` and re-run.
3. **Why do the cells sit above the boards?** The cells go under a hatch on the back so they lift straight out with a ribbon, and the boards go on the palm side. Between them there are 11.4 mm for wiring (the cells' underside is at z 5.68, the boards' top at z −5.68).
4. **Why does the cartridge here come out closer to the shell than in the real layout?** This study block fills its corners; the real cartridge's plates and rails leave them open.

## Notes for the assembly (job 7)
- The design is in the hand frame: insert it at the identity (no move), as the collar and the palm frame. It starts at y −47 exactly where the collar ends, so there is no gap and no overlap. Ground it, or fix it to the collar with a rigid joint.
- **Done in the assembly:** inserted at the identity, rigid joint to the collar (group "Forearm (layout only, provisional)"); 0 interferences with the collar and lid.
- It has no joints and nothing in it moves. The shell body is set 75 % see-through (browser: opacity), so the blocks show.
- The couplers' travel space (y −5.5 to −43) ends just in front of the cartridge's comb face at y −47.
