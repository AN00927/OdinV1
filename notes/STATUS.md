# Status — Odin Pro V1 physical design

_Last updated: 2026-11-21, end of session 1 (intake)._

## How to resume (fresh agent or after compaction)
1. `CLAUDE.md` (loads automatically): rules and folder layout.
2. This file: where things stand and what's next.
3. `notes/PROJECT_BRIEF.md`: the condensed project, constraints, reference dimensions and the previous design.
4. `notes/DECISIONS.md` and `notes/OPEN_QUESTIONS.md`.
5. Only when you need detail: `Inputs/` originals, or their text copies in `reference/inputs-text/`.

## Where we are
**Phase 0 — Intake: DONE (session 1).**
- Read all inputs, including Document 1 and the concept poster, which Ahaan added during the session.
- Gathered constraints from Ahaan: budget $200–350, AliExpress/Temu, fixed wrist, PLA + TPU, stand first, right hand, .docx documents (see `DECISIONS.md` D-001 to D-007).
- Set up the repo layout, notes, plain-text copies of the inputs, and `.gitignore`.
- Configured the CAD tools in `.mcp.json`: build123d-mcp 0.3.91 (verified it starts) and the Fusion MCP (verified the server answers on port 27182). **They load only after Claude Code restarts.**
- Work is on branch `v1-design` (D-010).

## Phase plan
1. **Phase 1 — Architecture (think; no dimensions yet).** Produce trade studies in `research/`, decisions in `DECISIONS.md`, and a costed parts list. Topics, in order:
   1. *Actuator trade study:* N20 spur gearmotor + Hall encoder + spool / N20 worm gearmotor (self-locking) / N20 lead-screw micro linear actuator (self-locking, pulls the tendon straight) / MG90S-class micro servo. Score cost, size, force vs the grip targets, speed, holding without power, sensing (position, force), wiring, consistency between AliExpress sellers, ease for the team. Present it as a PLTW-style decision matrix the team can defend.
   2. *Where the actuators go:* palm vs forearm (the fixed wrist makes forearm + tendons through the wrist viable); the tendon path and friction count; spool or carriage support.
   3. *Finger mechanism:* TPU flexure vs pin joint + spring vs rolling-contact joint; return-spring method; strain and fatigue in TPU; PLA load paths; swappable finger attachment.
   4. *Thumb:* passive rotation positions plus flexion; check that the opposed thumb tip meets the index and middle tips.
   5. *Muscle sensors:* 2 vs 4 channels with site B's wrist job gone; budget EMG boards; electrode cuff for the stand demo.
   6. *Electronics and power:* microcontroller, motor drivers, current or force sensing, fingertip sensors, haptics, battery/BMS/charger/regulators, switch + LED, wiring (fixed wrist). Lower-level electronics are fine.
   7. *Control changes* this implies for Documents 2–3.
   8. *Costed parts list* within $350 (aim for ≈ $250 to leave margin and spares).
   9. *Build stages and bench tests:* (1) one finger + actuator on a test block, (2) full hand on a stand, (3) forearm housing + battery; strap-on only if time allows.
   → **Checkpoint with Ahaan** before Phase 2. Show the decisions and the parts list, so parts can be ordered early.
2. **Phase 2 — Dimensions.** Master parameter file in `params/`; hand size from Ahaan's measurements; finger, joint, spool and motor placement; checks (forces, tendon travel, strain, thumb kinematics, packaging, mass) in `research/`. → Checkpoint.
3. **Phase 3 — CAD.** Parts in `cad/` with build123d; assembly and fit checks in Fusion; renders from several angles, key dimensions, mating fits, printability, mass from CAD volumes. Clearance test coupon first.
4. **Phase 4 — Documents.** Rewrite Documents 1–3 as .docx in `docs/` (plain language, glossary, "In plain terms" boxes), consistent with the design; open questions for the team.

## Next actions
1. **(Ahaan)** Restart Claude Code so the CAD tools load, approve the two project MCP servers (`build123d`, `fusion`) when asked, and keep Fusion open with its MCP server on whenever CAD work happens.
2. **(Claude)** After the restart, confirm the tools respond (`/mcp`, then render a test cube with build123d), then start Phase 1.1.
3. **(Ahaan)** When convenient: inventory check (Q1), printer model (Q2), deadlines (Q3) in `OPEN_QUESTIONS.md`.
