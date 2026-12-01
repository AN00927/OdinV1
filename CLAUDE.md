# Odin Pro V1 — Project Guide for Claude

This repo is the working space for **Odin Pro V1**, a dual-mode myoelectric prosthetic hand built by a four-person high school PLTW Capstone team (Ahaan, Dom, Vivek, Jan). Ahaan is the main contact.

## Start here
**Resuming work? Read `notes/STATUS.md` first.** It says where things stand, what's next, and which notes to read. You only need steps 1–2 below for a full re-read.

1. Read `Inputs/Odin_Pro_V1_Handoff_Physical_Design.md` first. It explains the project, what has been done, where the previous work is weak, and what Ahaan wants next.
2. Then read the rest of `Inputs/`: the team's concept files and Capstone log, plus Documents 1–3 (hardware spec, control pseudocode with rationale, complete pseudocode). Look at the concept sketches as images, not just their text. Plain-text copies of the .docx/.xlsx/.pdf inputs are in `reference/inputs-text/`.

## How to approach the work
- **The handoff is suggestions, not rules.** Form your own judgment and plan for yourself. That includes changing motors, layout, part breakdown, tools or workflow when you find something better. Explain why.
- **Think, then dimension, then construct.** Settle components, placement and mechanics before setting dimensions, and set dimensions before building CAD parts.
- **Keep everything consistent.** If design changes affect the electronics, pins, limits or control behaviour, update the hardware spec and pseudocode documents to match.
- **Flag uncertainty instead of guessing.** Ahaan prefers "I'm not sure, here's how we'd find out" over a confident wrong number. Mark unverified values clearly.
- **Explain your reasoning** so the team can follow it and defend it to a review panel.
- **Team-facing documents use plain language:** a glossary, short "In plain terms" summaries, and every technical term explained the first time it appears. Write them as original documents, with no references to earlier versions or lists of what changed.
- **Pick the subagent model to fit the task** (Ahaan, 2026-11-23). Before dispatching, judge how much critical thinking the task needs:
  - **Opus** for work that needs judgement: design trade-offs, solving or searching geometry, reviewing another agent's results, anything where a wrong call is costly or hard to spot.
  - **Sonnet on high or xhigh effort** is often enough for a well-outlined task with a clear brief and checkable output: wiring params into a script, text updates from decisions already made, re-running checks and reporting numbers. It costs much less.
  - Pass `model` and `effort` explicitly, and say in one line why you chose them.

## Repo conventions
- **`Inputs/` is reference material. Don't edit or delete it;** put new or revised versions elsewhere.
- **The rest of the folder layout is yours to design.** Organize it in whatever way best helps you and any later agents pick up the work: parameters, part files, renders, checks, documents, decisions, status. Once you've set it up, **document the layout in this file** (add a "Folder layout" section) and keep it current.
- **Leave a trail for the next session.** Keep short, current notes on decisions made (and why), open questions, and what's done vs next, so a fresh agent can resume without re-reading everything.
- **Use small, descriptive git commits** so changes, especially to shared dimensions, can be traced and undone.
- **Commit authorship:** Use Ahaan Nigam (`Ishaannigam27@gmail.com`) as the sole author and committer for every commit.
- **No AI co-authors:** Never credit Claude, another assistant, or a tool as a co-author. Do not add `Co-authored-by` trailers or equivalent co-author attribution.
- **Commit messages:** Use short, plain-language subjects. Keep bodies brief while preserving important decisions, results, and next steps in the project timeline.

## Tools available
- **Autodesk Fusion 360** (the team's CAD program), plus the official Autodesk Fusion connector (live modeling in a running Fusion session) and the Fusion Data MCP (project and file access).
- **build123d-mcp:** code-based parametric CAD with rendering, measuring, and STEP/STL export.

Choose how to use them. A common pattern is precise parametric parts in code, with assembly and fit checks in Fusion.

**Setup notes:**

- Both CAD connections are defined in `.mcp.json`. build123d-mcp is started through `uv`, pinned to 0.3.91. To update it, change the version there and restart.
- The Fusion connection needs Fusion running with *Preferences > General > API > Fusion MCP Server* enabled; it listens on `http://127.0.0.1:27182/mcp`.
- After any change to `.mcp.json`, restart Claude Code and approve the servers.
- The Fusion Data MCP is not configured yet; it needs Ahaan's Autodesk sign-in.
- **Fusion copies of every part (Ahaan wants to see them there):** Fusion project **Odinv1** in Ahaan's hub, one folder per `cad/` folder, one Fusion design per exported STEP.
  - Sync steps (including closing other Fusion documents first): skill `fusion-sync`.
  - The Fusion files are plain bodies; the build123d scripts and `params/` stay the source of truth.
- **CAD and .docx commands** (the `uv run` lines, and why CAD scripts that read `params/` run outside the build123d sandbox): skill `cad-docx-commands`.

## Folder layout

| Path | What's in it | Rules |
| --- | --- | --- |
| `Inputs/` | Reference material: handoff, Documents 1–3 (Rev1), Capstone log, concept poster and Concept 3, team CAD screenshot. | Read-only. Never edit or delete. |
| `reference/inputs-text/` | Plain-text copies of the .docx/.xlsx files in `Inputs/`, plus a hand transcription of the concept poster PDF. | Regenerate with `python -I tools/extract_inputs.py`; don't hand-edit. |
| `reference/images/` | Images pulled out of input documents (e.g. Vivek's Concept 3 sketch). | |
| `notes/` | Working notes: `STATUS.md` (done/next, how to resume), `PROJECT_BRIEF.md` (condensed inputs and constraints), `DECISIONS.md` (decision log, D-xxx), `OPEN_QUESTIONS.md` (team questions Q-x, unknowns U-x). `handoffs/<date>_<topic>.md`: one handoff per big step, written when a session stops (the latest one says what to do next and where to stop). `briefs/<date>_<topic>.md`: design briefs the main session writes for subagents (settled choices, part specs, file ownership). | Update at the end of every work session. |
| `tools/` | Helper scripts: `extract_inputs.py` (text copies of the inputs), `docx_helpers.py` (shared style for team .docx files: "In plain terms" boxes, glossary, tables), `fusion_sync.py` (Fusion-side script: uploads the `cad/*/export` STEP files to the Fusion project Odinv1, or adds new versions; `SKIP` lists large gitignored files it never uploads; run through the Fusion connector, see Setup notes). | Run from the repo root with `python -I`; .docx builders through `uv` (see Setup notes). |
| `research/` | Trade studies (01–13), component research, calcs scripts, bench sheets. Full detail: `research/CLAUDE.md`. Index: `research/README.md`. | Each file states its sources and marks verified vs estimated. Run scripts with `python -I research/calcs/<name>.py`. |
| `params/` | `odin_params.py`: the master parameter file, the single source of truth for shared dimensions, each value tagged MEASURED / DERIVED / PROVISIONAL / DEFAULT, plus `thumb_frame()` (thumb geometry from the THUMB_* values). Hand frame (D-024): +X toward the little finger, +Y distal, +Z dorsal; thumb side −X (`RADIAL`). `README.md`: rules, import snippet, coordinate convention. | Parts and calcs import it. Change a shared dimension here, never inside a part file, and commit it on its own with the reason. |
| `cad/` | One folder per part or test piece: `<name>.py` (build123d script), `export/` (STEP/STL/3MF), `renders/`, `README.md` (what it is, how to print, checks). Full part list and print status: `cad/CLAUDE.md`. | Parts read every shared dimension from `params/` and run through `uv` (see Setup notes); the self-contained coupon runs in the MCP session. |
| `study/` | `simple_hand/`: the study hand (D-039), simplified teaching parts built natively in Fusion (Odinv1/study_hand) by the scripts in `fusion/` (a short loader pasted into the Fusion connector imports them; every value comes from `params/`), one study sheet `.md` per part, `renders/`, and a README (part list, loader, which way is up). `real_history/`: the real knuckle_block_v1 rebuilt in Fusion with full history (Odinv1/real_history), `compare_step.py`, and a README with the mirror recommendation (Q24). | The scripts are the source of the Fusion study designs: re-run a part through the loader when its interfaces change. build123d + `params/` stay the source of truth for the real parts. Job log and Fusion gotchas: `notes/briefs/2026-11-30_study-hand.md`. |
| `firmware/` | Microcontroller code. `bench_stage1/` = Stage 1 bench-test firmware (one finger + drive + sensors, serial test commands; `firmware/platformio.ini`); `odin_hand/` = the real hand program, written from Document 3 with the same names, its own PlatformIO project (`cd firmware/odin_hand && pio run`; compiles, not yet run on hardware; its README lists where it departs from Document 3); `README.md` (wiring, build, test cheat-sheet). | Say in the README whether code has been compiled and run on hardware. |
| `docs/` | Team-facing files: `Odin_Pro_V1_Parts_List.xlsx` (order sheet, generated by `research/calcs/bom.py`), the Phase 1 decisions summary and Phase 2 checkpoint (.docx), the Stage 1 test sheet (.docx, `build_stage1_test_sheet.py`), the part breakdown (`build_part_breakdown.py`), the assembly and tendon-tensioning procedure (`build_assembly_procedure.py`), and Documents 1–3: the hardware spec with the physical audit as an appendix (`build_document1.py`), the control rationale (`build_document2.py`) and the complete pseudocode (`build_document3.py`, which holds the pin map and constants as data that Documents 1–2 import). Also the old-model pseudocode exercise for the team and its separate answer key (`build_old_model_pseudocode.py`). | Plain-language style (see above). For generated files, change the generator, not the file. |
| `.mcp.json` | CAD tool connections for Claude Code. | See "Setup notes" above. |
| `.gitignore` | Files git ignores. | Keep current (below). |

Folders marked with a phase are created when that phase starts; add new folders to this table when you create them.

**Standing rules:**

- **Keep `.gitignore` current** as a background task. Whenever a tool starts producing caches, temp or lock files, large intermediate outputs or personal settings, add a pattern in the same commit. Never ignore files the team needs (STEP/STL exports, .docx documents, renders used in documents).
- **Work directly on `main` and push to `origin/main`** (`notes/DECISIONS.md` D-011). Commit at the end of each big step (a phase, a trade study set, a part), not after every small edit. The old `v1-design` branch is merged into `main` and no longer used.

## Before calling a part done
Render it from several angles, check its key dimensions and its fit against mating parts, check that it can be 3D printed, and note anything still unverified against real parts. Then sync its exports to Fusion (Odinv1, `tools/fusion_sync.py`).
