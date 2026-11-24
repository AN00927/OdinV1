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
| `components/` | Raw component research (specs, prices, listings, precedent) gathered by research agents |
| `mechanics_materials_literature.md` | Material data (TPU, PLA, tendon, friction) and joint/hand precedent |
| `calcs/` | Calculation scripts. Run from the repo root with `python -I research/calcs/<name>.py` |
| `print-tolerances.md` | Results of the printed clearance coupon (`cad/coupon/`) |
