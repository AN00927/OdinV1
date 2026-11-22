# Open questions

Questions for the team, and unknowns that need a measurement or test. When something is answered, move it to **Answered** with the date and answer, and record any resulting decision in `DECISIONS.md`.

## For Ahaan / the team

| # | Question | Why it matters | Status |
|---|---|---|---|
| Q1 | What does the team or school already own? Microcontrollers, servos/motors, EMG sensors, batteries, chargers, bench power supply, multimeter, soldering iron, calipers, heat-set insert tips, screws. | Anything already owned is free, which stretches the $200–350 budget. Tools decide what assembly methods we can use. | Ahaan unsure (2026-11-21). Please check before ordering. |
| Q2 | The school printer: exact model, nozzle size, bed size, and does it print TPU reliably (direct-drive extruder)? | Sets hole and pin clearances, minimum wall thickness and the largest part we can print. | Open |
| Q3 | Teacher deadlines: design review(s), parts-order cut-off, prototype due date, final presentation. | Sets the order of work and the latest date to order AliExpress parts (2–4 week shipping). | Open |
| Q4 | Who is the EMG test subject? Their forearm circumference at the electrode sites. | Electrode placement and the strap or cuff design for the stand demo. | Open |
| Q5 | Mode-switch location: palm base (Vivek's sketch) or dorsal forearm just below the wrist (poster render)? | Changes where the switch, LED and wiring go. | **Proposed (2026-11-21):** dorsal forearm just above the wrist, LED beside it (D-017, `research/trade-studies/05-emg-sensing.md` §6). Team to confirm. |
| Q6 | The team's pre-Rev1 hardware spec and control documents (`Odin_Pro_V1_CAD_Hardware_Design_Spec.docx`, `Odin_Pro_V1_Control_Pseudocode_Rationale.docx`): do they still exist? | Low priority: they show the team's original intent, but the concept docs mostly cover it. | Not provided (2026-11-21) |
| Q7 | Does the school allow Li-ion cells (18650 or LiPo) to be built into, charged and stored in a student project? Is there a balance charger or a bench power supply? | Decides the battery (D-019: 18650 vs LiPo vs NiMH) and how stages 1–2 are powered. | Open (Phase 1 checkpoint) |
| Q8 | **Phase 1 checkpoint:** do you accept D-012 to D-022? In particular: drives in the forearm (D-013), fingers with 2 moving joints and a fixed, pre-curled tip (D-014), a thumb built first locked in opposition (D-015), and 2 muscle sensors (D-016). | These set everything Phase 2 dimensions. | Open |
| Q9 | Build the AliExpress cart from `docs/Odin_Pro_V1_Parts_List.xlsx` and report the real total, including shipping and import charges. Can the school supply wire, heat-shrink, screws, resistor/capacitor kits and tools? | The base order is ≈ $230–420 (mid ≈ $326) against the $350 cap; the real cart decides whether the test-gated upgrades are affordable (D-020). | Open |
| Q10 | Are buying exceptions to "AliExpress/Temu only" OK: battery cells from a US specialist (safety), and SparkFun / Pololu for the test-gated upgrades? Who orders and pays, and by when? | D-020. Ordering by early December beats the Chinese New Year slowdown (6 Feb 2027). | Open |
| Q11 | Motor voltage: may the 6 V motors be driven at up to ≈ 7.4 V while closing (faster, ≈ 0.7 s, but faster brush wear), or keep 6 V (≈ 1 s)? | D-012. Default is 6 V until test T5. | Open |

## Engineering unknowns (to measure or test)

| # | Unknown | How we'll find out |
|---|---|---|
| U1 | Real dimensions and performance of the chosen AliExpress parts (listings vary) | Caliper and bench-test each part on arrival, before freezing CAD |
| U2 | Print tolerances of the school printer in PLA and TPU (hole/pin fits, flexure thickness) | Print a small clearance/flexure test coupon first |
| U3 | Whether the chosen gearbox holds a grip with the power off (back-driving) | Bench test: close a finger on a scale, cut power, log the force for 60 s |
| U4 | Tendon friction through the chosen routing | Bench test: pull force in vs out with a luggage scale or load cell |
| U5 | Muscle-signal quality from budget EMG sensors on the test subject | Bench test: signal at rest vs contraction (need ≥ 3:1), also with the motors running (T6). It decides the MyoWare 2 upgrade (D-016) |
| U6 | Friction coefficient μ of the braided tendon on printed PLA, on PTFE tube and on steel pins (no published value for braid on PLA; 0.05–0.3 assumed) | Hang 1–2 kg on the tendon over a printed guide and a PTFE-lined guide at 90°/180°; μ = ln(T_in/T_out)/θ (T4) |
| U7 | Does the 2-joint underactuated finger curl the same way every time? | T5: repeat 20 closes; fingertip spread > ±2 mm → switch to the linked 1-DOF finger (D-014 fallback) |
| U8 | Is there a clean thumb-only EMG site on the test subject? | Move a third sensor while the subject flexes only the thumb: ≥ 3:1 and < 30 % crosstalk → consider channels 3–4 |
| U9 | Generic N20: real stall torque, speed and current per ratio; gearbox strength (1.5 kg·cm assumed); true ratio; encoder at 3.3 V | T0/T2 on every unit; step-load two spares to failure |
| U10 | Accuracy of duty-based grip force (I = D·V/R) as the winding warms | T5: fingertip force vs target, cold and after 5 min of gripping. It decides the DRV8876 upgrade (D-018) |
| U11 | ESP32-S3 ADC noise with Bluetooth on and motors switching | Log the EMG and pad channels at rest with the motors running |
| U12 | Real AliExpress prices, shipping and import charges | Ahaan builds the cart (Q9) |
| U13 | Does the thumb carrier geometry (study 04a) actually give pinch, tripod and key grip? CAD margins (+0.03 to +0.12) are smaller than the model error | Print the thumb with an adjustable opposed click-stop and 3–4 swappable carriers; test grips on the hand-pull rig |

## Answered
_(none yet)_
