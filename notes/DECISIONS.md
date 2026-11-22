# Decision log

One entry per decision: what was decided, who decided, why, what else was considered, and status. Newest at the bottom. Reference entries by ID (D-001…) in commits, notes and documents. If a decision is reversed, don't delete it: add a new entry that supersedes it and mark the old one **Superseded by D-xxx**.

---

### D-001 — Fixed wrist (no rotation) in V1
- **Date / who:** 2026-11-21, Ahaan.
- **Decision:** V1 has no wrist rotation, powered or passive. The wrist is a fixed structural joint.
- **Why:** removes a motor, a worm gear set, a thin-section bearing and a 30-wire harness that would twist ±90°. Saves cost, build time and the hardest packaging problem in the previous design.
- **Alternatives considered:** powered rotation built last as an add-on (Claude's recommendation at the time); passive friction wrist.
- **Consequences:** General and Fine modes now differ only in finger behaviour (speed, force limits, which fingers move, grip patterns). The second muscle-sensor pair (site B) loses its wrist job. Tendons and wires can cross the wrist without twisting. Keep the wrist interface simple enough that a rotation module could be added in a later version.
- **Status:** final for V1.

### D-002 — Budget $200–350 for parts, excluding filament
- **Date / who:** 2026-11-21, Ahaan.
- **Why:** team budget; Ahaan wants it "as low-cost as possible wherever possible", and lower-level electronics are acceptable.
- **Consequences:** the previous parts list (≈ $600+: Pololu motors, MyoWare 2.0, Teensy 4.1, Pololu drivers and power switch) is out. Every component is re-chosen with cost in mind; keep a costed parts list.
- **Status:** final.

### D-003 — Buy parts from AliExpress / Temu
- **Date / who:** 2026-11-21, Ahaan.
- **Consequences:** 2–4 week shipping, so order early (and order spares of anything critical). Listing specs vary between sellers, so design around measured parts: caliper every part on arrival before freezing CAD. Prefer parts sold by many sellers in a standard size (N20 motors, 18650 cells, DRV8833 boards…) so a replacement fits.
- **Status:** final.

### D-004 — Print in PLA and TPU only
- **Date / who:** 2026-11-21, Ahaan (what the school has).
- **Consequences:** load-bearing parts must be designed for PLA: brittle, creeps under sustained load, softens around 55–60 °C. Use metal pins, screws and inserts where loads concentrate. TPU is used where flexibility is wanted (hinges, pads, covers).
- **Status:** final unless the team gets PETG.

### D-005 — Demo on a stand first; wearable strap-on later if time allows
- **Date / who:** 2026-11-21, Ahaan (matches the expert's "fixed first, portable later" advice).
- **Consequences:** the forearm holds the battery and electronics and bolts to a stand at its elbow end. Keep mass and balance reasonable so a strap-on version stays possible.
- **Status:** final.

### D-006 — Right hand
- **Date / who:** 2026-11-21, Ahaan.
- **Consequences:** model it as a right hand. Keep the CAD mirrorable (one parameter) in case a left hand is ever wanted.
- **Status:** final.

### D-007 — Team documents are .docx files in `docs/`
- **Date / who:** 2026-11-21. Ahaan: "a document is better, don't do a Claude Doc". Claude chose .docx in the repo.
- **Why .docx:** matches the team's existing documents, opens in Word and Google Docs, can be printed and submitted, and is versioned in git alongside the design it describes.
- **Status:** final.

### D-008 — CAD workflow: build123d-mcp for parametric parts, Fusion MCP for assembly and fit
- **Date / who:** 2026-11-21. Ahaan approved; Claude set up `.mcp.json` (build123d-mcp 0.3.91 pinned, run through `uv` with Python 3.12; Fusion's local MCP server at `http://127.0.0.1:27182/mcp`).
- **Why:** parts defined in code read their dimensions from one parameter file, so a change in one place updates every part, and the build is repeatable and reviewable in git. STEP exports import cleanly into Fusion, where the team views, assembles and checks fits.
- **How the split may evolve:** decide per part in Phase 3. Fusion stays the team's viewing and assembly tool.
- **Status:** tools configured; they load after Claude Code is restarted.

### D-009 — Repo layout (see CLAUDE.md "Folder layout")
- **Date / who:** 2026-11-21, Claude.
- **Why:** separates read-only inputs, working notes, research and calculations, the master parameters, CAD, and team-facing documents, so any agent or teammate can find things and see what is current.
- **Status:** active; folders are added as each phase needs them.

### D-010 — Work on git branch `v1-design`
- **Date / who:** 2026-11-21, Claude.
- **Why:** keeps `main` (which the team also edits through GitHub's web upload) clean until Ahaan reviews and merges. Small commits, each tied to one change.
- **Status:** active. If Ahaan prefers working directly on `main`, switch and record it here.
