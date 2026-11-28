<!-- First written by docs/build_stage1_test_sheet.py. After that, fill it in by hand. -->

# Stage 1 results

_Blank template for the Stage 1 bench tests. Copy the numbers from your paper sheet or the Serial Monitor into the tables, test by test. The procedure for each test is in `research/bench/stage1_test_sheet.md` (and the printable `docs/Odin_Pro_V1_Stage1_Test_Sheet.docx`). Do not regenerate this file once it holds numbers (the generator will not overwrite it unless told to)._

## Run details

| Item | Entry |
|---|---|
| Date(s) |   |
| Who ran the tests |   |
| Bench supply voltage and current limit |   |
| Firmware version (git commit) |   |
| Motor units used (label, seller's ratio) |   |
| Spool used (A 3.0 mm / B 3.5 mm) |   |
| Cords at the start of T5 |   |
| Anything that did not go to plan |   |

## T0  Arrival measurements (only what Stage 1 needs)

**T0.1 Motors (mm). Units: write the label in the header.**

| Quantity | Default in CAD | How | Unit 1 | Unit 2 | Unit 3 | Unit 4 |
|---|---|---|---|---|---|---|
| Motor body width | 12 | across the widest side |   |   |   |   |
| Motor body height | 10 | across the narrow side |   |   |   |   |
| Gearbox length | 9 | the metal gearbox, along the shaft |   |   |   |   |
| Motor can length | 15 | the round can behind the gearbox |   |   |   |   |
| Encoder length | 8 | the board and magnet disc at the back |   |   |   |   |
| Shaft diameter | 3 | round part |   |   |   |   |
| Shaft across the flat | 2.5 | the D-shaped flat |   |   |   |   |
| Shaft length | 10 | sticking out of the gearbox face |   |   |   |   |
| Face screw spacing | 9 | centre to centre of the two gearbox-face screw holes |   |   |   |   |
| Encoder board width | 12 |   |   |   |   |   |
| Encoder board height | 10 |   |   |   |   |   |
| Room behind the encoder | 6 | for the plug and the wire bend |   |   |   |   |
| Mass (g) | (not in CAD) | kitchen scale |   |   |   |   |
| Rated current from the listing (A) | (not in CAD) | copy from the seller's page; T2 uses it as the continuous current limit |   |   |   |   |
| Stall current from the listing (A), if given | (not in CAD) | seller's page |   |   |   |   |

**T0.2 Crimp sleeves and loop (mm)**

| Item | Default in CAD | Sleeve 1 | Sleeve 2 | Sleeve 3 | Passes the 2.2 hole? (Y/N) |
|---|---|---|---|---|---|
| Sleeve inside diameter | 1 |   |   |   |   |
| Sleeve outside diameter | 1.6 |   |   |   |   |
| Sleeve length | 5 |   |   |   |   |
| Crimped loop, widest part | (not in CAD) |   |   |   |   |

**T0.3 Cords and other small parts (mm)**

| Item | Default in CAD | Measured (3 places) | Notes |
|---|---|---|---|
| Elastic cord, bought as 0.6 mm | 0.6 |   |   |
| Elastic cord, bought as 0.8 mm | 0.8 |   |   |
| Elastic cord, bought as 1 mm | 1 |   |   |
| Elastic cord, bought as 1.2 mm | 1.2 |   |   |
| Tendon (PE8 braid) | 0.47 |   |   |
| Sheath outside / inside | 4 / 2 |   |   |
| Liner stub outside / inside | 2 / 1 |   |   |
| M2 countersunk head diameter | 3.8 |   |   |
| M3 countersunk head diameter | 6 |   |   |
| Coupler pin (diameter, length) | 2 x 4 |   |   |
| Knuckle and joint pins | 3 |   |   |

## C1  Cord calibration

**C1.1 Dot distance (mm). The distance with no load is 50.0 by construction.**

| Cord (mm) | Load | True total load (g) | Dot distance, loading (mm) | Dot distance, unloading (mm) | Notes |
|---|---|---|---|---|---|
| 0.6 | clip only |   |   |   |   |
| 0.6 | 50 g |   |   |   |   |
| 0.6 | 100 g |   |   |   |   |
| 0.6 | 200 g |   |   |   |   |
| 0.6 | 200 g after 2 min |   |   |   |   |
| 0.6 | load off, after 5 min |   |   |   |   |
| 0.8 | clip only |   |   |   |   |
| 0.8 | 50 g |   |   |   |   |
| 0.8 | 100 g |   |   |   |   |
| 0.8 | 200 g |   |   |   |   |
| 0.8 | 200 g after 2 min |   |   |   |   |
| 0.8 | load off, after 5 min |   |   |   |   |
| 1 | clip only |   |   |   |   |
| 1 | 50 g |   |   |   |   |
| 1 | 100 g |   |   |   |   |
| 1 | 200 g |   |   |   |   |
| 1 | 200 g after 2 min |   |   |   |   |
| 1 | load off, after 5 min |   |   |   |   |
| 1.2 | clip only |   |   |   |   |
| 1.2 | 50 g |   |   |   |   |
| 1.2 | 100 g |   |   |   |   |
| 1.2 | 200 g |   |   |   |   |
| 1.2 | 200 g after 2 min |   |   |   |   |
| 1.2 | load off, after 5 min |   |   |   |   |

**C1.2 Results per cord size**

| Cord (mm) | E·A (N) | Stiffness at 34.5 mm (N/mm) | Stiffness at 24.4 mm (N/mm) | Kept stretch after 5 min (mm) | Dots at 26 % / 42 % force (N), if done |
|---|---|---|---|---|---|
| 0.6 |   |   |   |   |   |
| 0.8 |   |   |   |   |   |
| 1 |   |   |   |   |   |
| 1.2 |   |   |   |   |   |

## H1  Hand-pull checks on the finger

**H1.1 Pull force and travel**

| Tendon travel (mm) | 0 | 5 | 10 | 15 | 20 | 25.5 | Peak |
|---|---|---|---|---|---|---|---|
| Force (N) |   |   |   |   |   |   |   |
| Notes (finger angles, noises) |   |   |   |   |   |   |   |

**H1.2 Other checks**

| Check | Result | Expected |
|---|---|---|
| Travel, open to fully closed (mm) |   | about 25.5 (C) |
| MCP heel stop, degrees past straight |   | about 2 to 2.5 |
| PIP heel stop, degrees past straight |   | about 2 to 2.5 |
| Angle at rest after release, MCP / PIP |   | 0 / 0 |
| Force to just lift 200 g (N) |   | (none yet) |
| Force at which it starts to sink (N) |   | (none yet) |
| Cord pen marks moved? Cord out of groove? |   | no |
| Anything catching (heel bumps on the cord)? |   | no |

**H1.3 Repeatability: where the fingertip ends after each close (mm along the ruler)**

| Close | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Position |   |   |   |   |   |   |   |   |   |   |

**H1.3b closes 11 to 20**

| Close | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Position |   |   |   |   |   |   |   |   |   |   |

## K1  Coupler travel and stretch (Q16, U17)

**K1.1 Coupler position and force**

| Condition | Scale reading (mm) | Calipers from bulkhead rear face (mm) | Force (N) | Notes |
|---|---|---|---|---|
| Open, tendon just taut |   |   |   |   |
| Fully closed, light pull |   |   |   |   |
| 10 N at closed |   |   | 10 |   |
| 20 N at closed |   |   | 20 |   |
| 30 N at closed |   |   | 30 |   |
| 40 N at closed |   |   | 40 |   |
| 40 N after 60 s |   |   | 40 |   |
| Released to zero |   |   | 0 |   |

**K1.2 Derived numbers**

| Quantity | Result | Prediction |
|---|---|---|
| Travel, open to closed (mm) |   | 25.5 (C) |
| Stretch, 10 N to 40 N (mm) |   | about 0.8 (E) |
| Creep in 60 s at 40 N (mm) |   | (none yet) |
| Spare room to the comb limit at 40 N (mm) |   | about 3.2 |
| Crimped loop held 40 N for 60 s without slipping? (Y/N) |   | yes |

## K2  Coupler release: pull force and index's push (U29, U31)

**K2.1 Pull force (tabbed coupler), peak on scale B in newtons**

| Tendon tension (N) | Pin | Try 1 | Try 2 | Try 3 | Loops free at 3 mm? (Y/N) | Notes |
|---|---|---|---|---|---|---|
| 0 | dry |   |   |   |   |   |
| 10 | dry |   |   |   |   |   |
| 20 | dry |   |   |   |   |   |
| 40 | dry |   |   |   |   |   |
| 20 | PTFE film |   |   |   |   |   |
| 40 | PTFE film |   |   |   |   |   |

**K2.2 What a hand can do (highest comfortable pull on the ring, in newtons)**

| Method | At 10 N tension: worked? (Y/N) | At 20 N: worked? | At 40 N: worked? | Highest force reached (N) |
|---|---|---|---|---|
| Fingernail |   |   |   |   |
| Bent paper clip |   |   |   |   |
| Pen tip |   |   |   |   |
| Eased first (40 N) |   |   |   |   |

**K2.3 Index's push with the 1.5 mm key (feel scale 1 to 4)**

| Tendon tension (N) | Feel (1 to 4) | Pin stayed in the coupler? (Y/N) | Both loops free? (Y/N) | Notes |
|---|---|---|---|---|
| 0 |   |   |   |   |
| 10 |   |   |   |   |
| 20 |   |   |   |   |
| 40 |   |   |   |   |

**K2.4 The hex key and aiming**

| Quantity | Result | Assumed in the CAD |
|---|---|---|
| Key's long leg (mm) |   | 45 |
| Key's short leg (mm) |   | 14 |
| Pushed 4 mm: did the pin fall out? (Y/N) |   | yes |
| Aimed by feel: first-time hits out of 3 |   | (none yet) |

## U30  Coupler roll

**U30.1 Coupler roll (degrees from slot up; write the sign as seen from the comb end)**

| Condition | 5 N tension | 20 N tension | 0 N (slack) | Notes |
|---|---|---|---|---|
| Upright, as set |   |   |   |   |
| Rig on its side, tab down |   |   |   |   |
| Rig on its side, tab up |   |   |   |   |
| After a 30° twist, 10 s later |   |   |   |   |
| At the open stop |   |   |   |   |
| At the middle of travel |   |   |   |   |
| At full close |   |   |   |   |
| After 5 close and open cycles |   |   |   |   |

## T4  Tendon friction

**T4.1 Raise and lower**

| Path | θ (rad) | Weight W (N) | F_raise (N), 5 runs | F_lower (N), 5 runs | Mean F_raise | Mean F_lower | η | μ |
|---|---|---|---|---|---|---|---|---|
| 1 whole path, finger straight | 0.82 |   |   |   |   |   |   |   |
| 2 whole path, finger fully bent | 3.96 |   |   |   |   |   |   |   |
| 3 sheath alone |   |   |   |   |   |   |   |   |
| 4 straight sheath |   |   |   |   |   |   |   |   |
| Extra: PETG bar 90° / 180° | 1.57 / 3.14 |   |   |   |   |   |   |   |
| Extra: PTFE tube 90° / 180° | 1.57 / 3.14 |   |   |   |   |   |   |   |
| Extra: steel pin 90° / 180° | 1.57 / 3.14 |   |   |   |   |   |   |   |

## U15  Closing path and cord tuning

**U15.1 Closing path (one run, about every 5 frames)**

| Frame | MCP (°) | PIP (°) | PIP ÷ MCP | Scale force (N), if read | Frame | MCP (°) | PIP (°) | PIP ÷ MCP | Scale force (N), if read |
|---|---|---|---|---|---|---|---|---|---|
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |

**U15.2 Cord log**

| Run | MCP cord (mm) | MCP pre-tension (mm) | PIP strands × size | PIP pre-tension (mm) | PIP at MCP 40° | at 60° | at 80° | at 90° | Targets met? |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.8 | 0 | 2 × 1.0 | 0 |   |   |   |   |   |
| 2 |   |   |   |   |   |   |   |   |   |
| 3 |   |   |   |   |   |   |   |   |   |
| 4 |   |   |   |   |   |   |   |   |   |
| 5 |   |   |   |   |   |   |   |   |   |
| 6 |   |   |   |   |   |   |   |   |   |
| 7 |   |   |   |   |   |   |   |   |   |
| 8 |   |   |   |   |   |   |   |   |   |

## T2  Drive characterisation

**T2.1 Ratio and no-load**

| Unit | Spool | Counts per 5 turns | Counts per turn | Expected counts per turn | Difference (%) | Voltage (V) | speed_cps | Output rpm | mA_supply | duty | mA ÷ duty |
|---|---|---|---|---|---|---|---|---|---|---|---|
|   |   |   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |   |   |

**T2.2 Pull vs current (one line per weight and duty)**

| Unit / spool | Weight (kg) | Pull (N) = kg × 9.81 | Duty | Lifts? (Y/N) | Rising speed (cps) | mA_supply | mA ÷ duty | Notes |
|---|---|---|---|---|---|---|---|---|
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |

## T3  Hold without power (back-drive)

**T3.1 Creep**

| Unit / spool | Load (kg, N) | Braked: creep_counts at 60 s | Braked: creep (mm) | Coasting: creep_counts at 60 s | Coasting: creep (mm) | Notes |
|---|---|---|---|---|---|---|
|   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |

**T3.2 Optional: force on the kitchen scale after the power is cut (brake)**

| Unit | At cut (N) | 10 s | 30 s | 60 s |
|---|---|---|---|---|
|   |   |   |   |   |
|   |   |   |   |   |

## T5  Single-finger grip, speed and life

**T5.1 Fingertip force**

| Pose MCP/PIP (°) | Pad height (mm) | Pad faces (°) | Setup (riser / wedge) | Duty | Scale (g) | Force along the pad (N) = g × 0.00981 ÷ cos | mA_supply | Real MCP / PIP at contact (°) | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 0 / 0 | 86.5 | 20 |   |   |   |   |   |   |   |
| 10 to 20 / 0 (riser) | measure |   |   |   |   |   |   |   |   |
| 45 / 20 | 45.6 | 85 |   |   |   |   |   |   |   |
| 80 / 11 (wedge) | 40.6 | 111 |   |   |   |   |   |   |   |
| 90 / 14 | 43.7 | 124 |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |
|   |   |   |   |   |   |   |   |   |   |

**T5.2 Cold and warm (U10)**

| Condition | Duty | Scale (g) | Force (N) | mA_supply | Gearbox temperature (°C) |
|---|---|---|---|---|---|
| Cold |   |   |   |   |   |
| After 5 minutes of gripping |   |   |   |   |   |

**T5.3 Close and open time**

| Run | Cap (V) | Duty | close_ms | open_ms | peak_mA | Notes |
|---|---|---|---|---|---|---|
| 1 |   |   |   |   |   |   |
| 2 |   |   |   |   |   |   |
| 3 |   |   |   |   |   |   |
| 4 |   |   |   |   |   |   |
| 5 |   |   |   |   |   |   |
| Q11 test at cap 7.4 |   |   |   |   |   |   |

**T5.4 Repeatability (U7): fingertip position at the end of each close (mm along the graph paper)**

| Close | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Position |   |   |   |   |   |   |   |   |   |   |

**T5.4b closes 11 to 20**

| Close | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Position |   |   |   |   |   |   |   |   |   |   |

**T5.5 Life test checks**

| Cycles done | Failures / messages | close_ms (first / last) | Coupler open / closed (mm) | Resting angle MCP / PIP (°) | Cord marks moved? | Cracks, fraying, other | Gearbox (°C) |
|---|---|---|---|---|---|---|---|
| 0 (start) |   |   |   |   |   |   |   |
| 100 |   |   |   |   |   |   |   |
| 1,000 |   |   |   |   |   |   |   |
| 2,000 |   |   |   |   |   |   |   |
| 3,000 |   |   |   |   |   |   |   |
| 5,000 |   |   |   |   |   |   |   |
| 7,000 |   |   |   |   |   |   |   |
| 10,000 |   |   |   |   |   |   |   |

## T2 first power-up (section 6.2 of the test sheet)

| Check | Result | Notes |
|---|---|---|
| INA226 found; battery voltage |   |   |
| Count goes up when winding in? |   |   |
| `d 0.15` direction correct? |   |   |
| BOOT button coasts the motor? |   |   |
| `mA_supply` against multimeter (mA) |   |   |

## Overall notes

_Anything unexpected, and what to tell Ahaan._

