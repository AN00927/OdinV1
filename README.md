# Odin Pro V1

[![PLTW Capstone](https://img.shields.io/badge/Project-PLTW%20EDD%20Capstone-blue.svg)](#project-overview)
[![Status](https://img.shields.io/badge/Status-Phase%201%20Complete%20%7C%20Test%20Rigs%20Active-green.svg)](notes/STATUS.md)
[![Budget Target](https://img.shields.io/badge/Budget%20Cap-%24350%20USD-orange.svg)](docs/Odin_Pro_V1_Parts_List.xlsx)
[![Compute](https://img.shields.io/badge/Microcontroller-ESP32--S3-red.svg)](firmware/)
[![CAD](https://img.shields.io/badge/CAD-build123d%20%2B%20Fusion%20360-purple.svg)](cad/)

**A low-cost, dual-mode myoelectric prosthetic hand engineered for a high school Project Lead The Way (PLTW) Engineering Design & Development (EDD) Capstone.**

Odin Pro V1 is a fully open, rigorously documented engineering repository for an underactuated, tendon-driven right-hand prosthesis. Designed around a **$200–$350 component budget**, the project balances fine-motor dexterity with everyday grasping power through an isolated forearm actuator cartridge, parametric 3D-printed mechanics, dual-channel surface EMG, and closed-loop force/telemetry feedback.

---

## Table of Contents

- [Project Overview](#project-overview)
- [System Architecture](#system-architecture)
- [Key Engineering Subsystems](#key-engineering-subsystems)
  - [Actuation & Drive Cartridge](#actuation--drive-cartridge)
  - [Finger Kinematics & Articulated Thumb](#finger-kinematics--articulated-thumb)
  - [Dual-Mode Control Strategy](#dual-mode-control-strategy)
  - [Electronics, Sensing & Haptics](#electronics-sensing--haptics)
- [Technical Specifications](#technical-specifications)
- [Staged Build & Verification Pipeline](#staged-build--verification-pipeline)
- [Repository Map](#repository-map)
- [Development & Tooling Workflow](#development--tooling-workflow)
- [Parameter Governance & Design Rules](#parameter-governance--design-rules)
- [Safety & Testing Protocols](#safety--testing-protocols)
- [Team & Acknowledgments](#team--acknowledgments)

---

## Project Overview

Prosthetic terminal devices often force an untenable trade-off between fragile, high-cost multi-articulating bionic hands ($20,000–$80,000+) and rudimentary body-powered hooks. Odin Pro V1 addresses this gap by engineering a robust, accessible alternative designed specifically for transradial (below-elbow) amputees.

### Core Objectives
- **Independent 5-Digit Articulation**: 4 underactuated fingers plus a dual-orientation thumb driven by 5 independent gearmotors.
- **Dual-Mode Functional Versatility**: Seamless toggling between **General Use** (high-stability power grasping) and **Fine Dexterity** (precision pinching, key grip, typing).
- **Accessible Digital Fabrication**: 100% desktop FDM printable using standard PLA (chassis/links) and TPU (grip pads/bumpers) with off-the-shelf fasteners and micro-bearings.
- **Evidence-Based Engineering Traceability**: Every mechanical dimension, component selection, and safety threshold is anchored by formal trade studies, parametric scripts, uncertainty-tagged parameters, and bench-test acceptance gates.

> [!NOTE]
> Initial prototyping and validation utilize a rigid benchtop mounting stand to decouple mechanical and algorithmic validation from socket-fitting and residual limb interface dynamics. Wearable socket integration is evaluated in later project phases.

---

## System Architecture

The prosthesis operates as a closed-loop electromechanical system driven by real-time muscle intent, current feedback, and tactile confirmation:

```mermaid
flowchart TD
    subgraph User Interface & Sensing
        EMG["2x Surface EMG Sensors\n(Forearm Flexor / Extensor)"]
        MODE["Dorsal Mode Toggle Switch\n(General vs. Fine)"]
        FSR["Fingertip Thin-Film FSRs\n(Contact Confirmation)"]
    end

    subgraph Processing & Power
        ESP32["ESP32-S3 Microcontroller\n(Dual Core 240MHz, DSP, PWM)"]
        INA["INA226 Telemetry Bus\n(Voltage & Current Sensing)"]
        BATT["2S Li-ion (7.4V) / Bench Supply\n(BMS + 5A Fuse + Soft-Switch)"]
    end

    subgraph Drive & Transmission
        DRV["2x DRV8833 Dual H-Bridges\n(Current/Duty Stall Control)"]
        MOTORS["5x Micro N20 Gearmotors\n(6V + Magnetic Hall Encoders)"]
        SPOOLS["3.0–3.5 mm Spools\n(683ZZ Radial Bearings)"]
        BOWDEN["Bowden PTFE Sheaths\n(Crossing Fixed Wrist)"]
    end

    subgraph Kinematics & Haptics
        DIGITS["Underactuated Fingers (x4)\n(Ø3mm Steel Pins, Elastic Return)"]
        THUMB["Bi-Position Articulated Thumb\n(Passive Detents + Hall Sensor)"]
        HAPTIC["Coin ERM Vibration Motor\n(Grip & Stall Alerts)"]
    end

    EMG --> ESP32
    MODE --> ESP32
    FSR --> ESP32
    INA --> ESP32
    BATT --> INA
    BATT --> DRV
    ESP32 --> DRV
    DRV --> MOTORS
    MOTORS --> SPOOLS
    SPOOLS --> BOWDEN
    BOWDEN --> DIGITS
    BOWDEN --> THUMB
    DIGITS -. Contact Force .-> FSR
    MOTORS -. Encoder Ticks .-> ESP32
    ESP32 --> HAPTIC
```

---

## Key Engineering Subsystems

### Actuation & Drive Cartridge
- **Actuators**: Five 6V micro N20 DC gearmotors equipped with quadrature Hall-effect encoders (providing precise velocity, position tracking, and stall detection).
- **Radial Load Isolation**: Motor gearboxes are notoriously vulnerable to radial shaft loads. Tendons wind onto miniature Ø3.0–3.5 mm spools supported by independent **683ZZ ball bearings**, eliminating bending moments on the motor output shafts.
- **Forearm Packaging**: Motors and spools are housed inside a modular forearm cartridge rather than crowded inside the palm. Braided ultra-high-molecular-weight polyethylene (UHMWPE) tendons pass through low-friction **PTFE-lined Bowden sheaths** across a rigid, fixed wrist plate.

### Finger Kinematics & Articulated Thumb
- **Finger Joints**: Each finger features two moving joints (MCP and PIP) rotating on precision **Ø3.0 mm ground steel dowel pins** with dedicated hyperextension and full-flexion mechanical stops. The distal interphalangeal (DIP) joint is held at a fixed ~20° natural resting curve.
- **Underactuated Flexion**: A single flexor tendon routes through joint guides to naturally conform around objects of varying geometry. Finger extension is driven by an elastic return cord (shock cord/silicone).
- **Articulated Thumb**: Features a dual-position passive detent mechanism enabling manual switching between **opposed power grasp** (palmar abduction) and **lateral key pinch** (adduction) with a miniature Hall-effect sensor detecting current orientation. The flexor tendon passes directly through the hollow pivot axis to maintain constant tension regardless of thumb rotation.

### Dual-Mode Control Strategy

| Feature | General Use Mode | Fine Dexterity Mode |
|---|---|---|
| **Primary Focus** | Whole-hand power grasp & heavy hold stability | Low-force precision & speed |
| **Target Tasks** | Bottles, cups, bags, tool handles, sporting gear | Small components, keyboards, game controllers, buttons |
| **Grip Topologies** | Cylindrical wrap, spherical grasp, hook hold | Index-thumb pinch, tripod grip, lateral key pinch |
| **Actuator Control** | Coordinated finger group closing, high duty cycle | Independent digit velocity profiling, low current limits |
| **Slip Detection** | Active: increases motor duty upon encoder slip detection | Inactive: complies with delicate surfaces |
| **Transition Safety** | Requires digit homing / open release before executing mode transition |

### Electronics, Sensing & Haptics
- **Compute Engine**: ESP32-S3 dual-core microcontroller running real-time signal filtering, state machine coordination, and encoder decoding.
- **Muscle Signal Capture**: 2-channel differential surface EMG capturing user intent from forearm flexor and extensor compartments with hardware/software rectifying and smoothing.
- **Grip & Contact Confirmation**: Dual-layer feedback combining thin-film piezoresistive FSR sensors at the fingertips with motor driver current/duty-cycle stall monitoring.
- **Haptic Telemetry**: Eccentric rotating mass (ERM) coin vibration motor mounted against the forearm interface provides distinct tactile click cues for mode shifts, grasp lock, and thermal/current warnings.
- **Power Distribution**: Benchtop DC supply during development; portable package utilizes a protected **2S Li-ion battery pack (7.4V nominal)** with integrated BMS, 5A fuse, and soft-latching power switch.

---

## Technical Specifications

| Parameter | Target Specification | Current Engineering State | Reference |
|---|---|---|---|
| **Form Factor** | Adult 50th percentile male right hand | Parametric CAD baseline | [`params/odin_params.py`](params/odin_params.py) |
| **Hand Mass** | < 350 g (hand) / < 450 g (forearm module) | Estimated ~310 g (hand) / ~415 g (forearm) | [`research/trade-studies/02`](research/trade-studies/02-actuator-placement.md) |
| **Full Hand Grip Force** | ≥ 15–20 N (power grasp) | Calculated 18.2 N at stall | [`research/calcs/finger_statics.py`](research/calcs/finger_statics.py) |
| **Fingertip Pinch Force** | ≥ 3–5 N (index/thumb pinch) | Calculated 4.2 N (r=3.0 mm spool) | [`research/trade-studies/01`](research/trade-studies/01-actuator.md) |
| **Close Speed** | < 0.8 s (full extension to 90° flex) | ~0.55 s no-load at nominal 6V | [`notes/DECISIONS.md`](notes/DECISIONS.md) (D-012) |
| **Degrees of Actuation** | 5 independent motorized DOAs | 5x N20 drives (4 fingers + 1 thumb) | [`research/trade-studies/01`](research/trade-studies/01-actuator.md) |
| **Kinematic Degrees of Freedom** | 11 DOFs (2 per finger x4 + 3 thumb) | 4 underactuated fingers + bi-position thumb | [`research/trade-studies/03`](research/trade-studies/03-finger-mechanism.md) |
| **Total Bill of Materials** | $200 – $350 USD | Baseline mid-estimate: **$326.40 USD** | [`docs/Odin_Pro_V1_Parts_List.xlsx`](docs/Odin_Pro_V1_Parts_List.xlsx) |
| **Primary Materials** | FDM PLA (structure) + 95A TPU (grip) | Tested on Bambu/Prusa coupon test | [`cad/coupon/`](cad/coupon/) |

---

## Staged Build & Verification Pipeline

To de-risk the project within high school capstone timelines, hardware is developed and validated through six strict incremental acceptance gates:

```
[Stage 0: Coupon] ──► [Stage 1: Drive Dyno] ──► [Stage 2: Test Finger]
                                                       │
[Stage 5: Wearable] ◄── [Stage 4: Full Hand] ◄── [Stage 3: Motor + Digit]
```

1. **Stage 0 — Dimensional Tolerance Characterization**: Print clearance coupon (`cad/coupon`) to quantify printer kerf, pin hole offsets (Ø3 mm dowels), and press-fit tolerances.
2. **Stage 1 — Actuator & Spool Bench Dyno**: Single N20 drive block (`cad/drive_v0`) connected to bench firmware (`firmware/bench_stage1`). Validates spool winding, encoder calibration, stall current, and PTFE Bowden friction.
3. **Stage 2 — Hand-Pull Kinematic Finger**: Print test finger (`cad/finger_v0`). Tests mechanical stops, angular travel (0–90° MCP/PIP), return cord tension, and lateral joint deflection under manual pull.
4. **Stage 3 — Motorized Single-Digit Test Rig**: Couple Stage 1 drive with Stage 2 finger. Validates continuous cycling (1,000+ cycles), thermal rise, current-based stall detection, and fingertip contact sensing.
5. **Stage 4 — Integrated 5-Digit Hand Prototype**: Assemble the complete hand: 4 fingers, bi-position thumb, palm chassis, fixed wrist plate, and 5-motor forearm drive cartridge.
6. **Stage 5 — Wearable Adaptation**: Final socket/harness interface design, portable battery packaging, and user trial evaluations.

---

## Repository Map

```
OdinV1/
├── cad/                            Parametric CAD models (build123d scripts & STEP/STL/3MF)
│   ├── coupon/                     Stage 0: 3D-printer clearance coupon & fit pins
│   ├── drive_v0/                   Stage 1: N20 motor mount, 683ZZ bearing spool, & Bowden block
│   └── finger_v0/                  Stage 2: 2-link underactuated test finger with Ø3mm pins
├── firmware/                       Embedded firmware for ESP32-S3
│   ├── bench_stage1/               Serial-command bench testing rig for Stage 1/3 hardware
│   └── platformio.ini              PlatformIO environment & build configuration
├── params/                         Central engineering parameters (Single Source of Truth)
│   ├── odin_params.py              Master parameter declarations with uncertainty tagging
│   └── README.md                   Coordinate conventions (+X radial, +Y distal, +Z palmar)
├── research/                       Engineering evidence & foundational calculations
│   ├── trade-studies/              Formal trade studies 01–09 with weighted decision matrices
│   ├── calcs/                      Calculation scripts (finger_statics, decision_matrix, bom)
│   ├── components/                 Raw hardware datasheets, motor specs, and supplier links
│   └── mechanics_materials_literature.md  Literature review on materials, tendons, and friction
├── docs/                           Team deliverables, presentations, & procurement records
│   ├── Odin_Pro_V1_Parts_List.xlsx Fully costed, source-tracked bill of materials
│   └── Odin_Pro_V1_Phase1_Architecture.docx  Formal engineering architecture deliverable
├── notes/                          Active engineering notebooks & project status
│   ├── STATUS.md                   Live status, active session priorities, & open problems
│   ├── DECISIONS.md                Master architectural decision log (D-001 to D-023)
│   ├── DESIGN_RULES.md             Rules learned from CAD evaluations and physical tests
│   └── OPEN_QUESTIONS.md           Active hardware checkpoints and validation questions
├── tools/                          Automated build scripts & document generation helpers
├── CLAUDE.md                       Developer guide, agent rules, and execution procedures
└── README.md                       This document
```

---

## Development & Tooling Workflow

### Prerequisites
- **Python 3.12+** with [`uv`](https://github.com/astral-sh/uv) installed.
- **PlatformIO Core** or **Arduino IDE** (with ESP32 board support).
- **Autodesk Fusion 360** (optional, for CAD assembly reviews) and/or modern 3D slicer (Bambu Studio, PrusaSlicer, Cura).

### 1. Parametric CAD with `build123d`
CAD models are generated programmatically via Python scripts importing shared dimensions from `params/odin_params.py`. Run CAD generation through `uv`:

```powershell
# Generate the print clearance coupon (STEP / STL / 3MF)
uv run --no-project --python 3.12 --with build123d python cad/coupon/clearance_coupon.py

# Generate the hand-pull test finger
uv run --no-project --python 3.12 --with build123d python cad/finger_v0/finger_v0.py

# Generate the single-motor drive block and spools
uv run --no-project --python 3.12 --with build123d python cad/drive_v0/drive_v0.py
```

Generated geometry is exported automatically to each component's local `export/` directory.

### 2. Embedded Firmware (`bench_stage1`)
The Stage 1 test bench runs on an ESP32-S3 to profile motor current, test encoder feedback, and log CSV data over USB serial:

```powershell
# Navigate to firmware directory
cd firmware

# Compile and upload via PlatformIO
pio run -t upload
pio device monitor -b 115200
```

Available serial commands:
- `f <duty>` / `r <duty>`: Drive motor forward/reverse at specified PWM duty (0–255).
- `s`: Emergency brake / motor stop.
- `step <ticks> <duty>`: Move motor for target encoder counts.
- `t2`: Automated 10-second stall current and friction sweep test.
- `stream on/off`: Toggle real-time telemetry streaming (ticks, current, voltage).

### 3. Recalculating Statics & Bill of Materials
Run calculations directly using standard Python:

```powershell
# Verify finger joint statics, tendon travel, and pinch forces
python -I research/calcs/finger_statics.py

# Regenerate decision matrices and sensitivity analyses
python -I research/calcs/decision_matrix.py

# Recompile the costed parts list spreadsheet
python -I research/calcs/bom.py
```

---

## Parameter Governance & Design Rules

To prevent dimension drift across CAD scripts, finite element models, and firmware constants, all shared physical values are declared strictly in [`params/odin_params.py`](params/odin_params.py). 

### Evidence & Uncertainty Tagging
Every parameter is assigned an evidence tag indicating its verification state:
- `[MEASURED]`: Dimension directly measured with calipers or test equipment from physical samples.
- `[DERIVED]`: Calculated deterministically from other tagged values via an established formula.
- `[PROVISIONAL]`: Working engineering assumption pending physical component delivery or test verification.
- `[DEFAULT]`: Baseline nominal catalog estimate awaiting Stage 0 coupon or receipt inspection.

```python
# Example from params/odin_params.py
PIN_D_FINGER       = 3.00   # [MEASURED] Precision ground steel dowel pin diameter
CLEAR_PIN_RUNNING  = 0.20   # [DEFAULT] Radial running clearance for 3D printed pin holes
R_SPOOL_DEFAULT    = 3.25   # [PROVISIONAL] Midpoint tendon winding spool radius
```

---

## Safety & Testing Protocols

> [!CAUTION]
> Odin Pro V1 is an educational engineering research prototype, **not an approved medical device**. It is not intended for unmonitored human attachment.

- **Current-Limited Bench Testing**: Actuators and drivers must always be powered through a current-limited benchtop power supply (set ≤ 1.5A) during development before connecting battery cells.
- **Mechanical Stops**: High-speed tendon-driven fingers can pinch; keep hands clear of joint pinch zones when high-duty motor commands are executed.
- **Lithium Safety**: Battery integration requires dedicated 2S PCM/BMS protection circuits, thermal monitoring, an inline 5A fast-blow fuse, and fire-safe charging enclosures conforming to school laboratory regulations.

---

## Team & Acknowledgments

**Project Lead The Way (PLTW) EDD Capstone Team**:
- **Ahaan** — Project Lead, Systems Architecture & Kinematics
- **Dom** — Mechanical Design & Fabrication
- **Vivek** — Electronics, Firmware & Embedded Sensing
- **Jan** — Documentation, Testing & Compliance

*Developed in partnership with PLTW Capstone Engineering advisors and open-source biomechatronics research.*
