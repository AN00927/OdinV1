# research/ folder: detail

Loads only when working under `research/`. Each file states its sources and marks verified vs estimated. Run scripts with `python -I research/calcs/<name>.py`. Index: `research/README.md`.

- `trade-studies/01–13`: 01–09 the Phase 1 decisions, 10–12 Phase 2 (forearm, materials, palm), 13 Phase 3 (return cords, tendon hardware, Stage 1 rig); one file per topic.
- `components/`: raw part research (specs, prices, sources).
- `calcs/`: scripts: `finger_statics.py`, `thumb_kinematics.py` (04a), `tendon_routes.py` (palm sheath routes, thumb tendon), `phase2_checks.py` (force, travel, stress, mass, heat), `return_cords.py` (per-joint cord stiffness/pre-tension vs 04a's pinch pose), `magnet_pull.py` (pull between two disc magnets, an estimate), `decision_matrix.py` + `decision_matrix_data.py`, `bom.py` = the parts list. Also `mechanics_materials_literature.md`, `print-tolerances.md` (coupon results), and `document1_audit.md` (every item of the team's first hardware spec: kept / changed / unknown / removed, and where it lives now; Document 1 parses it).
- `bench/`: Stage 1 test sheet + results template; bench results go here.
