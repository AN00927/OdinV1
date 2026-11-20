# Handoff: Odin Pro V1 — Rethink, Plan and Build the Physical Design

**From:** the previous Claude session (research, first-pass specs, firmware pseudocode)
**To:** the next agent
**Date:** November 20, 2026
**Owner:** Ahaan (PLTW Capstone team: Ahaan, Dom, Vivek, Jan)

---

## 0. How to read this handoff

**Treat everything here as brainstorming and suggestions, not rules.** I worked fast, and some of my decisions are probably wrong. You are expected to understand the project yourself, form your own judgment, and plan for yourself. That includes overturning my choices of motors, layout, part breakdown, tools and workflow when you find something better. Where I sound definite, read it as "my current best guess."

What Ahaan wants from you, in order:

1. **Understand the project** deeply: the concept, the user, the course, the team's constraints.
2. **Think and plan before any dimensions:**
   - choose the best components (motors, transmission, sensors, battery, etc.)
   - decide where everything goes
   - decide how the fingers, thumb, wrist and forearm work mechanically
   - update the electronics and control logic to match
3. **Then set dimensions** that are consistent, checked and justified.
4. **Then construct the parts** in CAD, using the AI-CAD tools available, in whatever order and breakdown you judge best.

Go deep on every dimension of the problem: mechanical, electrical, firmware, manufacturability, cost, weight, ergonomics, testability and schedule. Flag uncertainty instead of guessing. Ahaan prefers being told "I'm not sure" over a confident wrong number.

---

## 1. The project in brief

**Odin Pro V1** is a dual-mode myoelectric prosthetic hand: the user controls it with muscle signals (EMG) read from the skin of the forearm. A four-person high school team is building it for a one-year PLTW Capstone course. They have roughly 6 months to a working prototype. Panels grade the engineering process (justified decisions, testing, documentation) as much as the final device.

The core idea, from Ahaan:
- **General Use Mode:** wrist active, strong whole-hand grip, steadier movement.
- **Fine Dexterity Mode:** wrist locked, finer and faster finger control with low fingertip force, for typing, game controllers and small objects.
- **A switch on the hand** toggles between the two modes.

The team's outside expert, a Wichita State mechanical engineering professor, advised building the simplest working prototype first and adding complexity in stages. For example, start on a fixed mount and make it portable later.

---

## 2. Files you will receive

### Ahaan's original concept
- `Add_a_heading.pdf`
- `Concept_Development_Documentation.pdf` / `.docx`: sketches and the two concept drafts (4.5 × 1.5 × 5.0 in palm with 0.75 in fingers vs 3.5 × 1.5 × 4.0 in palm with 0.60 in tapering fingers). **Look at the sketches as images.**
- `Odin_Pro_V1_Control_Pseudocode_Rationale.docx` and `Odin_Pro_V1_CAD_Hardware_Design_Spec.docx`: the team's first versions, before my work. Useful for their original intent.

### Team's Capstone log (PLTW Elements A–D)
- Proposal (A–C plus expert feedback)
- Patent analyses (B)
- Decision matrix, Improvement Factors, Concept Survey, an empty design-spec outline, a group doc, an empty pseudocode doc

### My work (first-pass, revisable)
- **Document 1:** `Odin_Pro_V1_CAD_Hardware_Design_Spec_Rev1.docx`, the hardware spec. Its physical sections are the weakest part of my work.
- **Document 2:** `Odin_Pro_V1_Control_Pseudocode_Rationale_Rev1.docx`, the firmware logic and reasoning.
- **Document 3:** `Odin_Pro_V1_Complete_Pseudocode_Rev1.docx`, the same pseudocode as one continuous listing.

All three are written in plain language for the team: a glossary, "In plain terms" boxes, and every technical term explained the first time it appears. Ahaan wants team-facing documents kept in that style.

---

## 3. What I proposed (starting points, all open to change)

- **User and scope:** adults with a one-sided below-elbow (transradial) amputation. Early testing on an able-bodied "bypass rig" or a fixed mount.
- **Actuation:**
  - one small DC gearmotor per finger (Pololu 298:1 HPCB 6 V micro metal gearmotors with 12 CPR magnetic encoders)
  - a single tendon on a spool pulls each finger closed, and printed TPU flexure hinges spring it open
  - the thumb has a passive two-position rotation (side-on / opposed) plus its own flexion motor
  - powered wrist rotation through a self-locking worm gear (N20 30:1 motor driving an 80-tooth worm ring)
- **Electronics:**
  - Teensy 4.1
  - 6 × Pololu DRV8874 motor drivers
  - 4 × MyoWare 2.0 muscle sensors with Cable Shields
  - 5 × Interlink FSR 400 Short fingertip sensors
  - CD74HC4067 analog multiplexer
  - DRV2605L driver + LRA vibration motor for haptics
  - 2S 18650 Li-ion pack with BMS and USB-C charger
  - Pololu Mini LV power switch, 5 V buck regulator and a separate low-noise 3.3 V supply for the EMG sensors
- **Control:**
  - two antagonist muscle pairs giving two proportional channels
  - speed control before contact, grip-force (current) control after contact, holding with slip detection
  - preset Fine grip patterns: index + thumb, tripod, key grip
  - mode changes deferred until the hand opens
  - load-aware battery protection
- **Targets:** fingertip pinch ≥ 3 N, tripod ≥ 8 N, power grasp ≥ 25 N, total mass ≤ 1 kg excluding the socket.

**You are free to change any of this,** including the motors and the transmission concept, if a better design emerges. If your choices change the electronics, pins, limits or control behaviour, **update Documents 1–3 to match**, so the hardware and code stay consistent.

---

## 4. Where I think my physical design is weak (observations to investigate)

These are my own doubts so you don't inherit them uncritically. The list is incomplete; find more.

### Overall size
- The palm is **95 × 38.1 × 108 mm**. I got that by averaging the concept drafts, not from anthropometric data. Adult hand breadth is roughly 75–90 mm and palm thickness roughly 25–30 mm.
- All four fingers are identical (16 → 13 mm diameter, 76.2 mm long). Real fingers differ in length.
- **Base the hand size on real data,** for example by measuring a teammate's hand, and see what fits.

### Finger internals
- I specified tendon moment arms (MCP 7 / PIP 5 / DIP 4 mm) without ever defining where the flexure sits in the finger's cross-section. At a 16 mm base diameter, a 7 mm offset is only possible if the hinge sits near the back of the finger.
- The flexure size (1.4 × 9 × 7 mm, TPU 95A) was a guess: its bending strain, return stiffness and range of motion were not checked.
- Other joint types are worth comparing: pin joints with springs, rolling-contact joints, different flexure profiles.
- The fingertip FSR pocket and its tail routing are tight.
- The "metal knuckle latch sockets" for quick finger swaps are undefined.

### Motor placement and tendon routing
- I put the motors flat in the palm, pointing at the fingers, with a bearing pulley turning each tendon 90°. That may be awkward. Alternatives to compare:
  - motors across the palm (no 90° turn needed)
  - motors in the forearm with tendons through the wrist
  - a different motor or gearbox type: worm or right-angle gearmotors, which may also hold a grip without power, or linear actuators
- **Grip holding:** whether a spur gearbox holds a grip when braked is uncertain. This affects the motor choice.
- **Friction:** every bend in the tendon path loses force through friction. Count them.
- **Spool load:** the spool needs proper support so the tendon pull doesn't overload the gearbox shaft.

### Thumb
- Motor, spool, a two-position rotation detent, and a tendon that must survive the rotation all have to fit in the thenar area. I doubt they fit as described.
- The opposed angle (~65°) needs a real kinematic check that the thumb tip actually meets the index and middle fingertips.

### Wrist
- How the 6806 bearing (30 × 42 × 7 mm), the m0.5 80-tooth worm wheel (≈40 mm pitch diameter, ≥14 mm bore) and the hand mount connect was never defined.
- The motor + worm (~45 mm long) mounted tangentially inside a ~62 mm inner diameter is marginal.
- About 30 wires must pass through the hollow center with ±100° of twist.
- I'm not sure a wheel with a large bore is commercially available, or whether a printed one would wear acceptably.
- Consider whether a powered wrist belongs in the first prototype at all.

### Forearm
- A **68 mm OD × 125 mm** bay was never actually packed with the cells, boards and wiring. A typical adult wrist is ~55–60 mm wide.
- The attachment to the socket or test rig is undefined.

### Missing entirely
- Print tolerances and orientations
- Fastener standard (heat-set inserts vs printed threads)
- Assembly and tendon-tensioning procedure
- Wire channels
- A mass estimate based on CAD volumes

---

## 5. Tools Ahaan has (use them as you see fit)

- **Autodesk Fusion 360.** The team will use it to view, assemble and refine parts, and possibly for final drawings.
- **Official Autodesk Fusion connector (Fusion MCP):** lets Claude create, modify and inspect geometry in a live Fusion session. Fusion must be running locally, the MCP server enabled in Fusion's preferences (General > API > Fusion MCP Server), and Claude Desktop configured.
- **Autodesk Fusion Data MCP:** manages Fusion projects and files, authenticated with Ahaan's Autodesk account.
- **build123d-mcp:** code-based parametric CAD. It can execute build123d code, render previews from multiple angles, measure geometry, and export STEP/STL/SVG/DXF. It's useful for precise, repeatable, parameter-driven parts. STEP exports import cleanly into Fusion.
- Likely a **local project folder** that is a git repo (pushed to a private GitHub repo), opened in VS Code with Claude Code.

**Ideas, not instructions:**
- You could generate precise parametric parts in build123d and use Fusion for assembly, checking fits, and the things Fusion does better (organic shells, drawings, joints, motion studies).
- Or you could model directly in Fusion through the connector.
- Weigh the trade-offs (repeatability, ease of editing by the team, reliability of the AI tooling) and pick what works.

---

## 6. Ideas on workflow (suggestions only)

- **Set up the repo layout first, for yourself and later agents.** You'll be working in a GitHub repo that already contains `CLAUDE.md` (project guide) and `inputs/` (all reference files, including this handoff). Treat `inputs/` as read-only. Design the rest of the folder structure however best supports this project and the agents or sub-agents who will continue it: parameters, per-part work, renders and checks, assemblies, updated documents, a decisions log, a status/next-steps note, or whatever you judge useful. Then add a "Folder layout" section to `CLAUDE.md` explaining it, and keep it current as the project grows.

- **Plan, then dimension, then construct.** Ahaan explicitly wants the thinking and planning done before any dimensions are set.
- **Single source of truth.** Shared dimensions could live in one master parameter file (or Fusion user parameters) that every part reads from.
- **Reuse where it makes sense.** For example, one parametric finger module instantiated four times (maybe with per-finger lengths), and a shared spool or motor-clamp module. Ahaan raised this himself. Decide the right granularity.
- **Planner + builders.** Ahaan is considering having a planning agent (you) define the parts, with separate agents or sub-agents building individual parts. It can work well if the builders work from the shared parameters and a clear spec per part, and someone checks the full assembly afterwards. Decide whether and how to use it.
- **Build in stages that match the expert's advice.** For example:
  1. one finger + motor + spool on a test block
  2. full hand on a fixed stand
  3. wrist and forearm
  
  Early, cheap test prints of joints, clamps and spools feed real measurements back into the design.
- **Verify every part:**
  - render it from several angles
  - check dimensions and interference
  - check printability
  - compare against official part drawings or caliper measurements of real parts
- **Real-world inputs you should ask Ahaan for:**
  - 3D printer model, nozzle and materials
  - a teammate's hand measurements
  - budget and teacher deadlines
  - caliper measurements of parts once they arrive

---

## 6a. Real hand measurements from a team member (guidelines, not exact targets)

Ahaan measured these. Treat them as reference proportions; the prosthesis need not match them exactly.

| Measurement | Inches | mm |
|---|---|---|
| Pointer finger length | 3.0 | 76.2 |
| Pointer finger diameter | 0.6 | 15.2 |
| Palm height (length) | 3.615 | 91.8 |
| Palm width | 3.326 | 84.5 |
| Palm thickness | 1.02 | 25.9 |
| Wrist, long direction (assumed width) | 2.461 | 62.5 |
| Wrist, short direction (assumed thickness) | 1.703 | 43.3 |
| Forearm diameter, halfway to elbow | 2.822 | 71.7 |
| Forearm diameter, near elbow | 3.08 | 78.2 |

Notes:
- These suggest a much thinner and narrower palm than my spec (25.9 × 84.5 mm vs 38.1 × 95 mm). Fitting motors in a realistic palm may be what pushes the design toward a different motor placement (e.g., motors in the forearm).
- The wrist appears to be an oval of about 62 × 43 mm, not a 68 mm circle.
- Missing measurements you may want to ask for: the other finger lengths and widths, finger segment lengths, knuckle spacing, thumb position and length, thenar (thumb pad) thickness, wrist-to-elbow length, comfortable grip diameter, and printer details.

---

## 7. What would be useful to hand back (adapt as you see fit)

- **Design rationale:** component and architecture choices with alternatives considered and why, including any changes to motors and electronics.
- **Physical audit:** each dimension in Document 1 kept, changed or still unknown, with reasons.
- **Master parameter set and part breakdown:** each part, its module, quantity, material, print orientation, fasteners and build stage.
- **Generated parts:** CAD files (STEP/STL plus Fusion files) with previews and check results, produced in the order you choose.
- **Updated Documents 1–3:** kept consistent with each other and with your design, in the same plain-language style. Write them as original documents, with no references to earlier versions or lists of what changed.
- **Open questions for the team.**

---

## 8. Notes on Ahaan's preferences

- He'd rather hear "I'm not sure" than a confident guess.
- He wants problems identified thoroughly, with the underlying cause named and a concrete fix proposed.
- Team-facing documents should explain every technical term simply.
- His team is checking and working alongside you, so explain your reasoning so they can follow and defend it in front of a panel.
