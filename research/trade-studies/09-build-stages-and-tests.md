# 09 — Build stages, bench tests and schedule

_Phase 1.9. Written 2026-11-21. Status: **plan, awaiting Ahaan's checkpoint and the teacher deadlines (Q3).**_

## In plain terms
We build the hand in small steps and test each step before adding the next, as the outside expert advised. First a single finger with one motor on a test block, then the whole hand on a stand, then the battery and electronics packed into the forearm. A strap-on version comes last, only if there's time. Every test has a number to pass, so the team can show the review panel what was measured, not just what was built.

## Terms
- **Bench test:** a measured experiment on the workbench, with a pass/fail number decided in advance.
- **Load cell / luggage scale / kitchen scale:** ways to measure force. A kitchen scale reads grams; × 0.00981 gives newtons (100 g ≈ 0.98 N).
- **Back-drive:** the load turning the motor backwards when it's not powered.
- **Box and Block Test:** a standard clinical hand test: move as many 2.5 cm wooden cubes as possible over a low wall in 60 s. Cheap to copy and widely used, so results can be compared with published prosthesis numbers.

## Stages

| Stage | What gets built | Tests | Depends on | Suggested window* |
|---|---|---|---|---|
| **0. Order + calibrate** | Order all parts (with spares). Print the **clearance test coupon** (`cad/coupon/`). Caliper every part on arrival. | T0, T1 | Checkpoint approval of the parts list | Order **by early December 2026** |
| **1. One finger on a test block** | One finger + one drive + driver + microcontroller on a printed block, with a spool or carriage, a tendon, a return cord and a fingertip sensor. Bench power supply or a battery. Separately, a one-sensor EMG test on a teammate. | T2–T6 | Parts arrived | Mid Dec – mid Jan |
| **2. Full hand on a stand** | All four fingers + thumb, palm, drive module, wiring on perfboard beside it, mode switch, LED, haptic motor, EMG cuff on a teammate | T7–T9 | Stage 1 passes (or design fixed) | Mid Jan – end Feb |
| **3. Forearm housing + battery** | Battery, BMS, charger, regulators and boards packed in the forearm shell; stand mount at the elbow end | T10–T12 | Stage 2 works on bench power | Mar |
| **4. Strap-on (optional)** | Able-bodied "bypass" mount: cuff and brace that carries the device beside or below the tester's own forearm | T13 + task tests worn | Time left after stage 3 | Apr |
| Final | Documentation, presentation, demo | — | — | Apr – May |

\* Windows assume a final presentation around late April or May 2027 (Q3 is still open). **AliExpress shipping slows for 2–4 weeks around Chinese New Year (6 February 2027)**, so anything re-ordered after mid-January may arrive late. That's another reason to order spares in the first order.

## Test list (pass criteria decided now; numbers marked ✱ are confirmed in Phase 2)

| # | Test | Procedure | Pass | Feeds |
|---|---|---|---|---|
| T0 | Arrival inspection | Caliper motors, boards, bearings, pins, tube; weigh them; photo + record in `research/parts-measured.md` | Every CAD-critical dimension recorded | U1, Phase 2 |
| T1 | Print-tolerance coupon | Print the coupon on the X1E in PETG first, then once in PC (D-025, rule 16a), and the TPU strip in TPU; test-fit pins, PTFE tube, M2/M3 screws, inserts, tendon holes | Pick the clearance per feature that gives a slip fit and a press fit | U2, `params/` |
| T2 | Drive characterisation | No-load speed and current at the planned voltage; encoder counts per output turn (confirms the gear ratio); tendon pull vs current, using hanging weights (water bottles of known mass) on the spool or carriage | Pull ≥ 35 N✱ within the continuous current limit; counts match the ratio ±2 % | Firmware current-to-force table |
| T3 | Hold without power (back-drive) | Load the drive with ≈ 35 N✱ of hanging weight, then remove power (coast) and short the motor (brake). Log encoder creep for 60 s | Creep ≤ 0.5 mm of tendon in 60 s braked; otherwise firmware uses hold current (and T11 checks the heat) | U3, holding strategy |
| T4 | Tendon friction | Pull the tendon through the full path with a luggage scale; compare in vs out force with the finger straight and fully bent | Path efficiency ≥ 70 %✱ fully bent | U4, routing |
| T5 | Single-finger grip + speed + life | Fingertip force on a kitchen scale vs current; time a full close and open; 1,000 automatic cycles, then 10,000 | Tip ≥ 3 N; close ≤ 1.0 s; no cracks, fraying or loss of return after 10,000 | Requirements |
| T6 | EMG signal quality | Teammate at rest vs strong contraction, flexor and extensor sites, with the motors running nearby | Contraction ÷ rest ≥ 3 : 1 for each site, also with motors running | U5, sensor choice |
| T7 | Whole-hand grip | Tripod and power grasp on a scale or load cell; hold a 0.5 kg bottle for 60 s; press keyboard keys | Tripod ≥ 8 N, power ≥ 25 N, bottle held 60 s, key press 0.5–1.5 N | Requirements |
| T8 | Task tests | Box and Block Test (60 s), type a set sentence, press set controller buttons, pick up 2×2 Lego bricks, a coin, a pen. Both modes, 3 trials each, timed | Record; Fine mode faster on the small-object tasks | Customer needs; panel evidence |
| T9 | Mode-switch false trigger | Rest the hand on a desk and a keyboard wrist-rest for 10 min; bump it on a table edge 20 times | Zero false mode changes | Switch design |
| T10 | Power and rails | All five motors at their current limit together; then battery only | No BMS trip; 5 V and 3.3 V rails within ±5 %; no reset | Power tree |
| T11 | Heat | 10 min of repeated grip–hold–release. IR thermometer on motors, drivers and the printed parts nearest them | PETG parts < 50 °C (PETG softens ≈ 69 °C); PC/ASA parts touching motors < 70 °C; motors < 70 °C (D-025, rule 19b) | Safety of the printed parts; whether the ≈ 45 °C motor-area limit (`07`) can rise to ≈ 55 °C |
| T12 | Runtime | Scripted "day-in-the-life" cycle until the low-battery cut-off | ≥ 4 h✱ (stand demo); record it | Battery size |
| T13 | Safety | Pinch points covered; force limits work (try to over-squeeze a soft object); power-loss behaviour (see note) | No exposed pinch gaps > 3 mm in closed knuckles; limits never exceeded | Safety (top criterion) |

**Power-loss note (T13):** if the drives can't be back-driven (worm, lead screw, or a high-ratio gearbox that holds), a hand that loses power while gripping **stays closed**. Firmware opens the hand before the low-battery cut-off, but the hand also needs a **mechanical release**: for example, a tendon quick-release at the wrist the user can pull. This goes into the Phase 2 design.

## Equipment the tests need (check what the school has, Q1)
Calipers (0.01 mm), kitchen scale (1 g), luggage scale (≈ 0.05 kg resolution), multimeter, bench power supply (adjustable, current-limited, ideal for stage 1 safety), IR thermometer, a stopwatch or phone, Box and Block kit (printable or wood). Cost if bought: ≈ $25–60 total; most schools have the multimeter, calipers and scales.

## Team split (suggestion; the team assigns names)
| Role | Owns |
|---|---|
| Mechanical (hand) | Fingers, thumb, palm, pins, tendon routing, coupons |
| Drive + forearm | Actuator module, spools or carriages, forearm shell, stand mount, battery bay |
| Electronics + power | Wiring, drivers, sensors, battery safety, power tests |
| Firmware + EMG | EMG sites, calibration, control code, logging, task tests |
Ahaan stays the integrator: assembly, the master parameters, and documents.
