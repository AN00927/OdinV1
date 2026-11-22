# Open questions

Questions for the team, and unknowns that need a measurement or test. When something is answered, move it to **Answered** with the date and answer, and record any resulting decision in `DECISIONS.md`.

## For Ahaan / the team

| # | Question | Why it matters | Status |
|---|---|---|---|
| Q1 | What does the team or school already own? Microcontrollers, servos/motors, EMG sensors, batteries, chargers, bench power supply, multimeter, soldering iron, calipers, heat-set insert tips, screws. | Anything already owned is free, which stretches the $200–350 budget. Tools decide what assembly methods we can use. | Ahaan unsure (2026-11-21). Please check before ordering. |
| Q2 | The school printer: exact model, nozzle size, bed size, and does it print TPU reliably (direct-drive extruder)? | Sets hole and pin clearances, minimum wall thickness and the largest part we can print. | Open |
| Q3 | Teacher deadlines: design review(s), parts-order cut-off, prototype due date, final presentation. | Sets the order of work and the latest date to order AliExpress parts (2–4 week shipping). | Open |
| Q4 | Who is the EMG test subject? Their forearm circumference at the electrode sites. | Electrode placement and the strap or cuff design for the stand demo. | Open |
| Q5 | Mode-switch location: palm base (Vivek's sketch) or dorsal forearm just below the wrist (poster render)? | Changes where the switch, LED and wiring go. Claude will propose one with reasons in Phase 1. | Open |
| Q6 | The team's pre-Rev1 hardware spec and control documents (`Odin_Pro_V1_CAD_Hardware_Design_Spec.docx`, `Odin_Pro_V1_Control_Pseudocode_Rationale.docx`): do they still exist? | Low priority: they show the team's original intent, but the concept docs mostly cover it. | Not provided (2026-11-21) |

## Engineering unknowns (to measure or test)

| # | Unknown | How we'll find out |
|---|---|---|
| U1 | Real dimensions and performance of the chosen AliExpress parts (listings vary) | Caliper and bench-test each part on arrival, before freezing CAD |
| U2 | Print tolerances of the school printer in PLA and TPU (hole/pin fits, flexure thickness) | Print a small clearance/flexure test coupon first |
| U3 | Whether the chosen gearbox holds a grip with the power off (back-driving) | Bench test: close a finger on a scale, cut power, log the force for 60 s |
| U4 | Tendon friction through the chosen routing | Bench test: pull force in vs out with a luggage scale or load cell |
| U5 | Muscle-signal quality from budget EMG sensors on the test subject | Bench test: signal at rest vs contraction (need ≥ 3:1) |

## Answered
_(none yet)_
