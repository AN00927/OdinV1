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

## Repo conventions
- **`Inputs/` is reference material. Don't edit or delete it;** put new or revised versions elsewhere.
- **The rest of the folder layout is yours to design.** Organize it in whatever way best helps you and any later agents pick up the work: parameters, part files, renders, checks, documents, decisions, status. Once you've set it up, **document the layout in this file** (add a "Folder layout" section) and keep it current.
- **Leave a trail for the next session.** Keep short, current notes on decisions made (and why), open questions, and what's done vs next, so a fresh agent can resume without re-reading everything.
- **Use small, descriptive git commits** so changes, especially to shared dimensions, can be traced and undone.

## Tools available
- **Autodesk Fusion 360** (the team's CAD program), plus the official Autodesk Fusion connector (live modeling in a running Fusion session) and the Fusion Data MCP (project and file access).
- **build123d-mcp:** code-based parametric CAD with rendering, measuring, and STEP/STL export.

Choose how to use them. A common pattern is precise parametric parts in code, with assembly and fit checks in Fusion.

**Setup notes:**

- Both CAD connections are defined in `.mcp.json`. build123d-mcp is started through `uv`, pinned to 0.3.91 (uv fetches Python 3.12 itself). To update it, change the version there and restart.
- The Fusion connection needs Fusion running with *Preferences > General > API > Fusion MCP Server* enabled; it listens on `http://127.0.0.1:27182/mcp`.
- After any change to `.mcp.json`, restart Claude Code and approve the servers.
- The Fusion Data MCP is not configured yet; it needs Ahaan's Autodesk sign-in.
- Writing .docx files: `uv run --no-project --python 3.12 --with python-docx python <script>` (no global install needed).

## Folder layout

| Path | What's in it | Rules |
| --- | --- | --- |
| `Inputs/` | Reference material: handoff, Documents 1–3 (Rev1), Capstone log, concept poster and Concept 3, team CAD screenshot. | Read-only. Never edit or delete. |
| `reference/inputs-text/` | Plain-text copies of the .docx/.xlsx files in `Inputs/`, plus a hand transcription of the concept poster PDF. | Regenerate with `python -I tools/extract_inputs.py`; don't hand-edit. |
| `reference/images/` | Images pulled out of input documents (e.g. Vivek's Concept 3 sketch). | |
| `notes/` | Working notes: `STATUS.md` (done/next, how to resume), `PROJECT_BRIEF.md` (condensed inputs and constraints), `DECISIONS.md` (decision log, D-xxx), `OPEN_QUESTIONS.md` (team questions Q-x, unknowns U-x). | Update at the end of every work session. |
| `tools/` | Helper scripts. | Run from the repo root with `python -I`. |
| `research/` *(Phase 1)* | Trade studies, calculations, component research, datasheet notes. | Each file states its sources and marks what is verified vs assumed. |
| `params/` *(Phase 2)* | The master parameter file: the single source of truth for shared dimensions. | Parts read from it. Change a shared dimension here, never inside a part file, and commit it on its own with the reason. |
| `cad/` *(Phase 3)* | build123d part scripts, STEP/STL exports, renders, check results, Fusion assembly files. | |
| `docs/` *(Phase 4)* | Team-facing documents as .docx (Documents 1–3 and others). | Plain-language style (see above). |
| `.mcp.json` | CAD tool connections for Claude Code. | See "Setup notes" above. |
| `.gitignore` | Files git ignores. | Keep current (below). |

Folders marked with a phase are created when that phase starts; add new folders to this table when you create them.

**Standing rules:**

- **Keep `.gitignore` current** as a background task. Whenever a tool starts producing caches, temp or lock files, large intermediate outputs or personal settings, add a pattern in the same commit. Never ignore files the team needs (STEP/STL exports, .docx documents, renders used in documents).
- **Work on branch `v1-design`** until Ahaan merges it (`notes/DECISIONS.md` D-010).

## Before calling a part done
Render it from several angles, check its key dimensions and its fit against mating parts, check that it can be 3D printed, and note anything still unverified against real parts.
