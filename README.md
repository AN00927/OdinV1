# Odin Pro V1

**A low-cost, dual-mode myoelectric prosthetic hand for a high-school PLTW Capstone project.**

Odin Pro V1 is a working design and build repository for a right-hand prosthetic intended to perform useful fine-motor tasks while remaining safe, affordable, understandable, and maintainable by the team.

The repository contains original reference material, engineering research, calculations, shared dimensions, parametric CAD, test rigs, bench firmware, generated team documents, and working notes. It is designed to support both the engineering process and the final prototype: a panel should be able to inspect why a choice was made, how it was tested, and where the implementation is.

> [!IMPORTANT]
> This README explains the project and repository. For changing implementation status, open [notes/STATUS.md](notes/STATUS.md). For confirmed or proposed engineering decisions, open [notes/DECISIONS.md](notes/DECISIONS.md). For team questions and unresolved measurements, open [notes/OPEN_QUESTIONS.md](notes/OPEN_QUESTIONS.md).

---

## Table of contents

1. [Project overview](#project-overview)
2. [Operating modes](#operating-modes)
3. [How the system works](#how-the-system-works)
4. [Stable design direction](#stable-design-direction)
5. [Build stages and acceptance tests](#build-stages-and-acceptance-tests)
6. [Repository map](#repository-map)
7. [Start here](#start-here)
8. [Parameter system](#parameter-system)
9. [Research and decision process](#research-and-decision-process)
10. [CAD workflow](#cad-workflow)
11. [Firmware workflow](#firmware-workflow)
12. [Documents and reports](#documents-and-reports)
13. [How changes fit together](#how-changes-fit-together)
14. [Git and contribution conventions](#git-and-contribution-conventions)
15. [Environment and setup](#environment-and-setup)
16. [Current state without locking it down](#current-state-without-locking-it-down)
17. [Glossary](#glossary)

---

## Project overview

Odin Pro V1 is a dual-mode prosthetic controlled by muscle activity measured from the skin. The team is:

- **Ahaan** — main contact and owner
- **Dom**
- **Vivek**
- **Jan**

The project was created for a one-year PLTW Capstone course. The team has a limited budget, limited shop and fabrication access, and a schedule that is as important as the final mechanism. The engineering process is therefore part of the deliverable: alternatives must be compared, uncertainties must be measured, and test results must be traceable back to design choices.

The intended population is adults with a one-sided below-elbow amputation. Early demonstrations may instead use a fixed stand and electrodes on an able-bodied team member. Stand testing is intentionally simpler and safer than immediate wearable use. A strap-on or socket-compatible version may follow only if the main hand works reliably.

### Goals

The project aims to combine several requirements that are often in tension:

- independent finger movement
- enough grip force for useful objects
- low fingertip force for fine manipulation
- repeatable movement and repeatable tests
- low cost and readily available parts
- manageable size and mass
- safe bench testing
- simple assembly and maintenance
- enough documentation for a panel to understand and defend the design

The repository is not a claim that every target has already been proven. Numbers and architecture in the repository are tagged or dated so they can be distinguished from real measured results.

### Constraints

The current project constraints include:

| Area | Working constraint |
|---|---|
| Budget | A $200–350 parts budget, excluding filament |
| Suppliers | Primarily AliExpress or Temu, with safety-related exceptions identified in the decision log |
| Printing | PLA and TPU; PETG or nylon are not assumed to be available |
| Hand side | Right hand |
| Wrist | Fixed in V1 |
| Demonstration | Stand-mounted first; wearable use is a later possibility |
| Time | A one-year course with substantial design, testing and documentation |
| Software tools | Python, build123d, Autodesk Fusion 360, PlatformIO or Arduino IDE |

These constraints came from the team and project guidance. They can change, but every change should be documented and allowed to propagate through the affected calculations, CAD, hardware, firmware and documents.

---

## Operating modes

The hand has two main control modes. The exact thresholds and behavior are expected to evolve with testing.

### General Use Mode

General Use Mode favors steadiness and stronger whole-hand grips. Its role is to hold larger or heavier objects and maintain useful power without constantly adjusting individual fingers.

Typical candidates include:

- bottles and cups
- bags or boxes
- large household objects
- tests that measure whole-hand power

The mode does not imply an uncontrolled high-force setting. The motor duty, battery state, measured current and fingertip contact should all help enforce safe limits.

### Fine Dexterity Mode

Fine Dexterity Mode favors faster, lower-force, more controlled finger behavior. It is intended for typing, game controllers, small parts, buttons and objects that need less force but more precision.

Fine mode may use preset patterns or coordinated finger groups, including:

- index and thumb pinch
- tripod pinch
- key/lateral grip
- other hand configurations selected by future firmware

The switch between modes should occur only when it is safe: the hand should open or reach a stable state before changing control behavior.

### Muscle-signal control

The underlying control model uses measured muscle activity rather than switches to select every finger position. One flexor/extensor muscle pair is the primary closing/opening pair. Additional channels, when present, may control thumb position or separate finger groups.

The final firmware should distinguish:

- rest
- intentional muscle effort
- opening effort
- closing effort
- co-contraction
- grip contact
- slip or load change
- low battery or fault

Signal processing, thresholds and sensor quality are separate from mechanics. Good motors cannot compensate for a noisy or badly placed muscle sensor.

---

## How the system works

At a high level, the project is a control loop through five main subsystems:

```text
Muscle sensors
      |
      v
ESP32-S3 signal processing
      |
      v
Mode and grip-state logic
      |
      v
Motor drivers -> N20 motors -> spools
                                  |
                                  v
Tendons -> wrist -> finger/thumb joints
                                  |
                                  v
Encoders, current, fingertip pads -> feedback
```

### Mechanical path

The proposed architecture separates power and finger mechanics:

1. Motors and spools are located in a forearm drive module.
2. Tendons cross the fixed wrist in sheaths.
3. Tendons attach to the finger and thumb mechanisms.
4. Motor rotation winds a tendon onto a spool.
5. Pin joints allow the finger to bend.
6. A return elastic or cord pulls the finger open.
7. Encoders, motor current and contact sensors provide feedback.

A forearm-mounted drive module keeps the hand itself simpler and leaves space in the hand for joints and fingertip hardware. It also creates a significant tendon-routing problem, so friction and adjustment must be treated as first-class engineering requirements.

### Electrical path

The proposed electronics include:

- an ESP32-S3 microcontroller
- independent motor drivers
- DC gearmotors with magnetic encoders
- one or more muscle-sensor modules
- thin-film fingertip contact pads
- an INA226-style current and bus-voltage sensor
- a vibration motor for feedback
- a mode switch and status indicator
- a protected, low-voltage battery or external bench supply

The bench-stage power source is separate from the final battery decision. This lets motor and tendon tests proceed while battery rules and real cells are still being confirmed.

### Data path

Bench firmware should record more than a success/failure label. Useful data includes:

- motor direction and duty
- encoder counts
- closing time
- measured current
- finger position
- fingertip contact
- muscle-sensor rest and contraction values
- battery voltage
- repeated-cycle drift or failure

The goal is for a test to end with a number or graph that can feed a decision, not only a verbal “it worked.”

---

## Stable design direction

The project has moved through an initial architecture study and into early test-piece work. The items below describe the broad direction that the repository is built around. They are not promises that every detail is final.

### Fixed wrist

V1 has no powered wrist rotation. The fixed wrist removes a motor, worm gear, rotating bearing and twisting harness. It also simplifies the tendon and wire paths from the forearm to the hand.

### Tendon-driven fingers

The working finger architecture uses:

- Ø3 mm steel pin joints
- two moving joints
- a fixed or highly limited DIP section
- one flexor tendon
- a return elastic cord
- metal or PTFE-lined guide surfaces
- a support and stop arrangement that prevents unwanted movement

The finger design is shared across four fingers where practical. Length and finger spacing may vary, but dimensions and joint behavior should remain parameterized.

### Forearm-mounted drives

The high-level option chosen for study places the actuators behind the wrist in the forearm. Tendons run through sheaths to the fingers. This is more buildable than fitting many motors in the palm, but it introduces friction and requires enough forearm volume for the drive module, battery and electronics.

### Thumb

The thumb requires a separate kinematic and packaging study. The current proposal separates:

- rotation between lateral and opposed positions
- flexion of the thumb joints
- a tendon path that survives thumb rotation

The first build may lock the thumb in an opposed position. Passive detents or the powered thumb rotation can come after the base hand works.

### EMG, touch and feedback

The first sensing model assumes two primary EMG channels, with extra channels kept available in the firmware and wiring. Finger or motor contact can be inferred from encoder speed, motor duty or current, and thin-film fingertip pads can provide direct confirmation.

Haptic feedback is separate from sensing. It gives the user a cue about grip state or force without replacing the electrical measurement system.

### Power

Bench testing uses a current-limited bench supply or its equivalent. The portable power study is independent of the first mechanics so that a motor, finger or driver can be tested before a battery pack is assembled.

For safety and procurement, battery decisions must account for school rules, charging method, storage, fuse protection, BMS protection, pack assembly and fire procedures.

---

## Build stages and acceptance tests

The work is staged so that each result answers a smaller question before the full hand is assembled.

### Stage 0 — Characterize and inspect

Before final CAD, measure the school printer and actual purchased parts.

- print a clearance coupon
- measure holes, pins and inserts
- caliper motors and bearings
- verify ratings and part dimensions
- update shared parameters

### Stage 1 — One motor and one tendon

Build one N20 drive and one spool rig.

Tests include:

- encoder counts and ratio
- no-load speed
- stall protection
- holding without power
- tendon pull versus motor current
- friction through the sheath
- close time

### Stage 2 — One finger

Use a finger test piece with a hand-pull tendon and elastic return.

Tests include:

- full tendon travel
- close force
- repeatability
- hyperextension and flexion stops
- joint clearance
- print quality
- tendon-guide friction

### Stage 3 — One finger plus drive

Connect the test finger to the Stage 1 drive.

Tests include:

- fingertip force
- homing
- duty-based force estimates
- thousands of repeated cycles
- heat
- drift
- failure modes

### Stage 4 — Full hand

Only after a one-finger rig is stable should the team assemble:

- four fingers
- thumb
- palm
- fixed wrist
- forearm drive module
- battery or bench power
- complete sensing

### Stage 5 — Portable-ready revision

A later revision may address a socket or harness. This is intentionally outside the critical path. A hand that cannot work on a stand should not be made more complex by immediately attaching it to a person.

### Test acceptance rules

Every test should define:

- setup
- equipment
- starting condition
- procedure
- pass or fail threshold
- uncertainty
- repeated-trial behavior
- a stop condition

If a target cannot be met, the result should tell the team what to change: geometry, gearing, spool radius, tendon routing, spring return, driver, sensor or firmware.

---

## Repository map

```text
OdinV1/
├── Inputs/                         Original read-only reference material
├── reference/
│   ├── inputs-text/                Plain-text copies of source documents
│   └── images/                     Extracted concept sketches and images
├── notes/                          Working process and project memory
├── research/
│   ├── trade-studies/              Architecture and component decisions
│   ├── components/                 Collected component evidence
│   ├── calcs/                      Calculation scripts
│   ├── figures/                    Generated figures
│   └── mechanics_materials_literature.md
├── params/
│   ├── odin_params.py              Single source for shared dimensions
│   └── README.md                   Parameter and coordinate rules
├── cad/
│   ├── coupon/                     Printed clearance test
│   ├── finger_v0/                  Hand-pull test finger
│   ├── drive_v0/                   One-motor Stage 1 test rig
│   └── <future parts>/             Final or more complete mechanisms
├── firmware/
│   ├── bench_stage1/               Serial bench-test firmware
│   └── platformio.ini              Firmware build configuration
├── docs/                           Team-facing Word, spreadsheet and figures
├── tools/                          Extraction and document-style helpers
├── CLAUDE.md                       Agent and repository operating guide
├── .mcp.json                       CAD MCP configuration
└── .gitignore                      Shared ignore rules
```

Not every folder represents the same level of maturity. Reference material is stable; `notes/STATUS.md` is the current status; calculations, test pieces and parameters are intentionally reviewed and may change.

### `Inputs/`

This folder contains the original project materials:

- the physical-design handoff
- concept and patent documents
- the Capstone log
- first-pass hardware and pseudocode documents
- concept sketches and screenshots

`Inputs/` is read-only. It preserves the team’s source evidence. Revised or rebuilt documents belong in `docs/`.

### `reference/`

`reference/inputs-text/` contains plain-text copies of source documents for fast searching. `reference/images/` contains extracted images. These files should be regenerated by the extraction tool rather than edited by hand.

### `notes/`

The notes folder is the project’s short-term memory:

- `STATUS.md` — current state and next actions
- `PROJECT_BRIEF.md` — condensed project requirements
- `DECISIONS.md` — proposed and accepted decisions
- `OPEN_QUESTIONS.md` — team questions and engineering unknowns
- `DESIGN_RULES.md` — durable rules learned from calculations and tests

Read `STATUS.md` before starting a new work session.

### `research/`

The research folder separates:

- **raw component evidence** — component options and listings
- **trade studies** — a defined choice among alternatives
- **calculations** — repeatable numerical work
- **literature and materials** — assumptions about loads, stiffness, friction and print behavior

A trade study explains alternatives and a recommendation. A decision log records which recommendation the team accepted or changed. A parameter file stores the resulting dimensions.

### `params/`

`odin_params.py` is the shared parameter source for dimensions that must stay synchronized. A CAD script or calculation should import a parameter instead of declaring its own copy.

### `cad/`

Each CAD area should contain:

- a source script
- an explanation in a local `README.md`
- STEP exports
- STL or 3MF print files where useful
- renders
- known limits and test status

Renders are evidence for panel review, but they do not replace dimension checks or physical testing.

### `firmware/`

Firmware is separated by purpose. Bench firmware is for a simple test rig and is allowed to use serial commands and development libraries. The later hand firmware should remain separate until the control model and hardware are stable.

### `docs/`

`docs/` contains deliverables intended for the team and panel:

- Word documents
- the generated parts spreadsheet
- figures
- document-build scripts

For generated documents or spreadsheets, edit the generator rather than hand-editing the output.

### `tools/`

Tools are shared scripts that perform repeatable repository tasks:

- extracting source documents into text
- applying consistent .docx styles
- generating team-facing documents

---

## Start here

### If this is your first time

1. Read [notes/PROJECT_BRIEF.md](notes/PROJECT_BRIEF.md).
2. Read [notes/STATUS.md](notes/STATUS.md).
3. Read [notes/DECISIONS.md](notes/DECISIONS.md) to understand the proposed architecture.
4. Read [notes/OPEN_QUESTIONS.md](notes/OPEN_QUESTIONS.md) to separate decisions from unresolved questions.
5. Read [research/README.md](research/README.md), then open only the trade studies relevant to the current task.
6. Read [params/README.md](params/README.md) before changing dimensions.
7. Read the README in the CAD or firmware area you are changing.

### If you are reviewing a handoff

Start with [notes/STATUS.md](notes/STATUS.md). It summarizes recent work and identifies the next checkpoint.

### If you are building hardware

1. Print the clearance coupon.
2. Caliper real parts.
3. Update the relevant parameter values.
4. Print the test pieces.
5. Follow the local test instructions.
6. Record results.
7. Update decisions, parameters and design rules.

### If you are writing firmware

1. Read [firmware/README.md](firmware/README.md).
2. Inspect [research/trade-studies/07-control-changes.md](research/trade-studies/07-control-changes.md).
3. Confirm pin assignments and power limits against the latest hardware decision.
4. Start with serial bench tests, not the full hand.
5. Keep emergency-stop behavior and stall protection simple and visible.

---

## Parameter system

The master parameter file is [params/odin_params.py](params/odin_params.py). It is the intended source of truth for dimensions shared by multiple scripts or parts.

Every parameter should carry an uncertainty or evidence tag:

| Tag | Meaning |
|---|---|
| `[MEASURED]` | From a real part or person |
| `[DERIVED]` | Calculated from named values or calculations |
| `[PROVISIONAL]` | A working engineering choice not yet accepted or tested |
| `[DEFAULT]` | A typical nominal value waiting for an actual measurement |

This matters because the repository contains many plausible numbers. A “[DEFAULT]” motor size is not the same as a caliper measurement. The README or local source should say how to replace it.

### Coordinate convention

The right-hand parameter system uses:

- origin at the center of the wrist plane
- `+Y` toward the fingertips
- `+X` toward the thumb side
- `+Z` toward the back of the hand
- the palm facing `-Z`

A mirror value can support a left-hand version later, but V1 is modeled as a right hand.

### Units

Unless explicitly labeled otherwise:

- lengths are in millimeters
- angles are in degrees
- forces are in newtons
- time is in milliseconds or seconds
- electrical values use standard SI units

### Parameter-change rules

1. Put shared dimensions in `params/odin_params.py`.
2. Do not copy the same shared dimension into several CAD scripts.
3. Add a source or test reference in the comment.
4. Change a parameter’s uncertainty tag when evidence improves.
5. Commit parameter-only changes separately when practical.
6. Update CAD, calculations and documents that consume the changed value.

---

## Research and decision process

Each trade study follows the same basic pattern:

- define the problem
- list alternatives
- identify weighted criteria
- record evidence and uncertainty
- score the options
- state the recommended choice
- identify what test could overturn it

The Phase 1 decisions are in [notes/DECISIONS.md](notes/DECISIONS.md). Their supporting studies are in [research/trade-studies/](research/trade-studies/).

The main study areas are:

| Study | Main question |
|---|---|
| 01 | Which actuator and transmission family is best for a low-cost finger |
| 02 | Where the actuators should live |
| 03 | How finger joints, tendons and return should work |
| 04 | How the thumb should rotate and flex |
| 05 | How EMG, touch and haptic feedback should work |
| 06 | Which microcontroller, drivers and power system fit |
| 07 | How component decisions change firmware behavior |
| 08 | What the projected parts list costs |
| 09 | In what order to build and test the system |

Decision matrices are based on the team’s ranked criteria and build risk. They are not treated as mathematical truth. Sensitivity checks and close calls are intentionally preserved so a small weight or cost change does not hide uncertainty.

---

## CAD workflow

### Preferred tools

The repository uses two complementary CAD paths:

- **build123d** for parametric, repeatable Python-generated parts
- **Fusion 360** for team inspection, assembly, joint studies and drawings

Build123d produces STEP, STL and other export formats from source scripts. Fusion can import STEP output for assembly and visual review. No CAD model should exist only as an opaque export if a repeatable source script is practical.

### Export conventions

Within a CAD part directory:

- `*.py` is the source
- `export/*.step` is for CAD assembly and inspection
- `export/*print*.stl` is for printing
- `export/*.3mf` may preserve slicer-ready arrangements
- `renders/*.png` documents the shape for team review

STEP files are intended to be the primary geometry format for downstream CAD. STL and 3MF files are export artifacts for manufacturing or slicers.

### Build123d with parameters

CAD scripts that import `odin_params.py` should be run through `uv` from the repository root:

```powershell
uv run --no-project --python 3.12 --with build123d python cad/finger_v0/finger_v0.py
```

The build123d MCP sandbox has import restrictions, while scripts run from the shell can import project parameters. After export, use the MCP session to inspect, measure and render the generated STEP geometry.

### Before a part is considered done

A model is not complete just because it opens or exports:

- render it from several angles
- inspect its key dimensions
- check mating parts
- check clearances and overlaps
- check print orientation
- identify supports
- check weak walls and load concentrations
- compare it with actual caliper measurements
- mark every uncertain value
- explain assembly and fasteners

Printability is especially important because PLA can be strong in some directions and weak in others. A clean model is not automatically a manufacturable part.

### Mechanical design cautions

General principles currently used in this repository include:

- avoid PLA flexures for structural finger joints
- use steel pins where a joint carries repeated load
- support spool loads on bearings rather than gearmotor shafts
- use liners or polished surfaces for sliding tendon bends
- provide hyperextension and flexion stops
- add clearance behind each joint
- keep return cords away from tendon paths
- keep heat-producing motors away from load-bearing PLA

These are design rules, not substitutes for real testing.

---

## Firmware workflow

The first firmware area is [firmware/bench_stage1/](firmware/bench_stage1/).

It is for a motor, one finger and sensors on a bench. It is not the final hand controller. It should remain easy to:

- stop the motor
- reverse the motor
- change voltage or duty
- read encoder counts
- run timed tests
- read sensor values
- print CSV-compatible measurements
- run a test cycle repeatedly

### Safe bench setup

Before powering an actuator:

- set a low bench-supply current limit
- confirm motor polarity
- confirm the encoder voltage level
- confirm shared grounds
- keep fingers away from pinch points
- add an independent stop if needed
- isolate the tendon from people and clothing

The firmware should never be the only safety system. A bench supply limit and mechanical stop are also necessary.

### Firmware build options

The `platformio.ini` file provides a PlatformIO build path. Firmware can also be opened in Arduino IDE if the ESP32 boards package and board settings are installed.

The exact build state should be stated in [firmware/README.md](firmware/README.md). It should distinguish:

- written
- compiled
- uploaded
- benchtop tested
- repeated-cycle tested
- not yet verified

### Later control program

The final hand firmware should be built only after Stage 1 behavior is known. Its responsibilities will likely include:

- sensor filtering
- rest calibration
- effort thresholds
- mode switching
- finger states
- grip-state detection
- stall and slip handling
- low-battery behavior
- serial or wireless diagnostics
- watchdog and safe shutdown

Hardware changes must update pin maps and control limits in the team documents.

---

## Documents and reports

Team-facing documents should be written as finished engineering documents, not as change logs or internal prompt transcripts.

The current requirements are:

- plain language
- first-time explanations of technical terms
- a glossary
- short “In plain terms” summaries
- clear values and units
- sources or test references
- uncertainty labels
- consistent diagrams and tables

Team documents live in `docs/`. Source scripts for generated Word or spreadsheet files should remain in `docs/` or `tools/` so the output can be rebuilt.

Examples include:

- the architecture summary
- the parts and order spreadsheet
- the hardware specification
- the control pseudocode rationale
- the complete control pseudocode
- figures and diagrams

When code or hardware changes, update every document affected by that change. A change to motor ratio, voltage, spool radius or force limit may affect both hardware and control documentation.

---

## How changes fit together

The repository is interconnected. A typical part or architecture change should follow this order:

```text
1. Identify uncertainty or failure
2. Add or update the trade study
3. Record or revise a decision
4. Update shared parameters
5. Update calculations
6. Update CAD
7. Update firmware constants and pin maps
8. Update bench tests
9. Update team documents
10. Record actual results and remaining unknowns
```

Examples:

- a new measured motor changes the gearmotor parameters and spool range
- a spool radius change changes torque, travel, grip force and motor stall limits
- a finger guide change changes friction and tendon travel
- a finger design change changes print files and finger statics
- a sensor choice changes wiring, voltage levels and firmware input handling
- a battery choice changes protection, power limits and charging instructions

A one-line parameter edit can have several downstream consequences. Never silently alter only a CAD script or only a firmware constant.

---

## Git and contribution conventions

### Branches

Work should happen directly on `main`. Pull before starting and before pushing so that edits made through GitHub or by teammates are included.

Old branches are not the source of truth.

### Commit style

Use small, descriptive commits at meaningful steps:

- a complete set of trade studies
- a parameter update with the reason
- a finished CAD test piece
- a firmware bench milestone
- a generated team document

Avoid commits containing unrelated research, CAD, parameter and document changes. This makes it possible to trace or undo a shared dimension.

Every commit should include the project-required Copilot trailer when applicable:

```text
Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
```

### Generated files

Keep source and generated output together where practical:

- `.docx` output plus its `.py` generator
- `.xlsx` output plus the `.py` generator
- STEP/STL plus the CAD source

Do not ignore STEP, STL, 3MF, rendered evidence or team-facing documents. These files are useful project deliverables.

### Read-only files

Do not modify files in `Inputs/`. If original information is outdated, preserve it and create a revised document elsewhere.

---

## Environment and setup

### General tools

Useful tools include:

- Git
- Python
- `uv`
- build123d
- Autodesk Fusion 360
- PlatformIO or Arduino IDE
- Microsoft Word or compatible .docx software
- Excel or compatible .xlsx software

The repository is used on Windows, but scripts should prefer repository-relative paths or `pathlib`-style logic when practical.

### Text extraction

Run input extraction from the repository root:

```powershell
python -I tools/extract_inputs.py
```

Do not hand-edit the generated text copies.

### build123d

The project setup uses Python 3.12 and build123d 0.13.0 for shell-based CAD scripts. Scripts that read shared parameters run outside the build123d MCP sandbox.

### Word documents

Team documents can be generated with:

```powershell
uv run --no-project --python 3.12 --with python-docx python <generator>.py
```

Document generators should use [tools/docx_helpers.py](tools/docx_helpers.py) for consistent team-facing formatting.

### Fusion MCP

Fusion 360 must be running with the local API server enabled. The MCP configuration is stored in [.mcp.json](.mcp.json). Changes to that file require an MCP restart.

Fusion Data MCP is not required for parametric STEP work and is not the source of truth for repository files.

### .gitignore

The ignore file is a living document. Add a pattern only for local caches, scratch work or tool-generated temporary output that is not needed as evidence. Do not ignore CAD exports or team documents that demonstrate the project.

---

## Current state without locking it down

The repository has a stable process but a deliberately changing design state.

The active status can include:

- completed or in-progress research
- proposed and accepted decisions
- CAD test pieces
- parameter values awaiting real measurements
- firmware written but not yet compiled or run
- team questions and shopping decisions
- unknown component and printer values

The authoritative summary belongs in [notes/STATUS.md](notes/STATUS.md), not in this README. This avoids stale claims about printed parts, hardware arrivals, firmware compilation or decision checkpoints.

Before making a claim in a presentation or document, verify it against:

1. the exact physical part or test
2. the latest parameter
3. the latest decision status
4. the firmware build or bench result
5. the document generator or source data

If evidence is missing, mark it as proposed, estimated or unverified rather than presenting it as a proven fact.

---

## Glossary

| Term | Plain-language meaning |
|---|---|
| Actuator | A device that creates motion, usually a motor in this project |
| BMS | Battery Management System; protects a battery pack from unsafe voltage and charging conditions |
| Bowden cable | A flexible inner cable moving through an outer sheath, often used for tendon routing |
| CMC / CMC joint | Carpometacarpal joint; the joint at the base of the thumb |
| DIP | Distal interphalangeal joint; the joint near the fingertip |
| DOF | Degree of freedom; one independent way a mechanism can move |
| Duty | The fraction of a control cycle that a motor receives power |
| Elastic return | An elastic cord or band that restores a finger toward an open position |
| EMG | Electromyography; measuring the electrical activity of muscle |
| Encoder | A sensor that reports motor rotation or position |
| FSR | Force-sensing resistor; an electrical pad that changes with pressure |
| Gearmotor | A DC motor combined with a gearbox |
| Hall sensor | A sensor that detects magnetic fields; often used for motor encoders or thumb position |
| MCP | Metacarpophalangeal joint; the main knuckle at the palm |
| N20 | A small cylindrical DC gearmotor size and product family |
| PIP | Proximal interphalangeal joint; the joint between the two upper finger sections |
| PLA | A common rigid 3D-printing plastic |
| PTFE | A low-friction plastic commonly used as a liner or sheath |
| Slip | When an object is moving relative to the hand or fingertip even though grip is requested |
| Spool | A wheel or drum on which a tendon is wound |
| Stall | When a motor is forced to stop while voltage is still applied |
| Tendon | A flexible cable that pulls a finger or thumb closed |
| TPU | A flexible, rubber-like 3D-printing plastic |
| Trade study | A documented comparison of alternative engineering choices |
| Transradial | An amputation below the elbow |
| Underactuation | One motor or tendon affecting several joints in a coordinated way |

---

## Safety note

This is an engineering prototype, not a medical device. It is not a substitute for a clinically approved prosthesis and should not be worn or used for a person without appropriate supervision and safety review.

Motor stall, battery charging, tendon failure and grip force can cause injury or fire if tested incorrectly. Use current-limited power, guarding, emergency stop, eye protection and appropriate battery procedures. Stop testing if a part heats, smells, swells, cracks or behaves unpredictably.
