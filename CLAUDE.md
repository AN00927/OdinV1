# Odin Pro V1 — Project Guide for Claude

This repo is the working space for **Odin Pro V1**, a dual-mode myoelectric prosthetic hand built by a four-person high school PLTW Capstone team (Ahaan, Dom, Vivek, Jan). Ahaan is the main contact.

## Start here
1. Read `inputs/Odin_Pro_V1_Handoff_Physical_Design.md` first. It explains the project, what has been done, where the previous work is weak, and what Ahaan wants next.
2. Then read the rest of `inputs/`: the team's concept files and Capstone log, plus Documents 1–3 (hardware spec, control pseudocode with rationale, complete pseudocode). Look at the concept sketches as images, not just their text.

## How to approach the work
- **The handoff is suggestions, not rules.** Form your own judgment and plan for yourself. That includes changing motors, layout, part breakdown, tools or workflow when you find something better. Explain why.
- **Think, then dimension, then construct.** Settle components, placement and mechanics before setting dimensions, and set dimensions before building CAD parts.
- **Keep everything consistent.** If design changes affect the electronics, pins, limits or control behaviour, update the hardware spec and pseudocode documents to match.
- **Flag uncertainty instead of guessing.** Ahaan prefers "I'm not sure, here's how we'd find out" over a confident wrong number. Mark unverified values clearly.
- **Explain your reasoning** so the team can follow it and defend it to a review panel.
- **Team-facing documents use plain language:** a glossary, short "In plain terms" summaries, and every technical term explained the first time it appears. Write them as original documents, with no references to earlier versions or lists of what changed.

## Repo conventions
- **`inputs/` is reference material. Don't edit or delete it;** put new or revised versions elsewhere.
- **The rest of the folder layout is yours to design.** Organize it in whatever way best helps you and any later agents pick up the work: parameters, part files, renders, checks, documents, decisions, status. Once you've set it up, **document the layout in this file** (add a "Folder layout" section) and keep it current.
- **Leave a trail for the next session.** Keep short, current notes on decisions made (and why), open questions, and what's done vs next, so a fresh agent can resume without re-reading everything.
- **Use small, descriptive git commits** so changes, especially to shared dimensions, can be traced and undone.

## Tools available
- **Autodesk Fusion 360** (the team's CAD program), plus the official Autodesk Fusion connector (live modeling in a running Fusion session) and the Fusion Data MCP (project and file access).
- **build123d-mcp:** code-based parametric CAD with rendering, measuring, and STEP/STL export.

Choose how to use them. A common pattern is precise parametric parts in code, with assembly and fit checks in Fusion.

## Before calling a part done
Render it from several angles, check its key dimensions and its fit against mating parts, check that it can be 3D printed, and note anything still unverified against real parts.
