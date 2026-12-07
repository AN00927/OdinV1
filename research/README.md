# research/ — trade studies, calculations and component research

Each file states its sources and marks what is **verified** (with a source) vs **estimated/assumed**. Team-facing versions of these conclusions go into the .docx documents in `docs/` (Phase 4). These files are the working record behind them.

| Path | What |
|---|---|
| `trade-studies/01-actuator.md` | Finger actuator decision matrix (gearmotor + spool vs worm vs lead screw vs servo) |
| `trade-studies/02-actuator-placement.md` | Where the drives go (palm vs forearm), tendon path and friction |
| `trade-studies/03-finger-mechanism.md` | Joints, segment count, return spring, tendon guides, finger swap |
| `trade-studies/04-thumb.md` | Thumb rotation, flexion, tendon through the pivot, kinematic check method |
| `trade-studies/05-emg-sensing.md` | Muscle sensors (2 vs 4 channels), electrodes, fingertip and current sensing, haptics |
| `trade-studies/06-electronics-power.md` | Microcontroller, drivers, battery, protection, regulators, wiring, power tree |
| `trade-studies/07-control-changes.md` | What the design choices change in the control firmware (Documents 2–3) |
| `trade-studies/08-parts-list.md` | Costed parts list (also as `docs/Odin_Pro_V1_Parts_List.xlsx`) |
| `trade-studies/09-build-stages-and-tests.md` | Build stages, bench tests with pass criteria, schedule |
| `trade-studies/10-forearm-packaging.md` | Phase 2: forearm layout (layout B accepted 2026-11-23; values in `params/`; dimensions provisional until the motors are measured). What goes in the forearm, three layouts compared, cross-sections and clearances, access, heat, wrist routes, stand mount, mass and centre of mass. CAD check: `cad/forearm_layout_v0/` |
| `trade-studies/11-materials-and-processes.md` | Which machine and material for each part family (X1E, S5, Form 3, CNC aluminium); plastics compared on strength, layer adhesion, creep and heat; who machines the aluminium plates and what the team hands over (D-025, accepted 2026-11-23) |
| `trade-studies/12-palm-and-wrist.md` | Phase 2: the palm (frame + 4 knuckle blocks + bolt-on thumb base, Ahaan 2026-11-24), the wrist joint's hand side, the sheath fan-out, the thumb's tendon route (idler onto the swing axis, MCP sector) and click-stops, and the Phase 2 checks (force, travel, stress, mass, heat). CAD check: `cad/palm_layout_v0/` |
| `trade-studies/13-stage1-hardware.md` | Phase 3: the Stage 1 hardware decisions. One elastic return cord per finger joint (D-033: model, stiffness ratios, starting cords, bench tuning) and tendon tension without barrel adjusters (D-032: sheath stop on the bulkhead's front face, crimped loops, clevis coupler, the 42 mm bay budget, hand removal). Calculation: `calcs/return_cords.py`; rig: `cad/stage1_rig_v0/` |
| `components/` | Raw component research (specs, prices, listings, precedent) gathered by research agents |
| `mechanics_materials_literature.md` | Material data (TPU, PLA, tendon, friction) and joint/hand precedent |
| `calcs/` | Calculation scripts. Run from the repo root with `python -I research/calcs/<name>.py`. `finger_statics.py` (Phase 1 finger maths), `thumb_kinematics.py` (study 04a), `tendon_routes.py` (sheath routes and the thumb's tendon, study 12), `return_cords.py` (per-joint return cord stiffness ratios, study 13), `phase2_checks.py` (force, travel, stress, mass and balance, heat for the whole device), `decision_matrix.py`, `bom.py`, `print_tolerances.py` (PLA tolerance sheet → offsets per feature type; needs its KEY) |
| `print-tolerances.md` | Results of the printed clearance coupon (`cad/coupon/`) |
| `print-fit-inventory.md` | Every print-sensitive fit in the hand (68 values by feature type, risk, coupon coverage), questions on the PLA tolerance sheet `PLTWTolerances.xlsx`, and how far PLA offsets carry over to PETG/PC. `calcs/print_tolerances.py` turns the sheet into offsets once its KEY (feature kind, designed sizes, unit) is filled in |
