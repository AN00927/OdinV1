# 13 — Stage 1 hardware: return cords and tendon tension

_Phase 3. Written 2026-11-24. Status: **both choices made by Ahaan on 2026-11-24 (D-032, D-033); numbers are calculated, not yet measured. The bench rig settles them (§4).** Values are in `params/odin_params.py` (`COUPLER_*`, `BULKHEAD_TENDON_HOLE_D`, `CRIMP_SLEEVE`, `RETURN_CORD_D_OPTIONS`, `CORD_SCREW`). Calculation: `research/calcs/return_cords.py` (run it with `python -I research/calcs/return_cords.py`). Forearm bay check: `cad/forearm_layout_v0/`. Rig: `cad/stage1_rig_v0/README.md`._

## In plain terms
Two small details decide whether the first finger on the bench works.

1. **How a finger opens again.** A finger is pulled shut by a tendon (a braided cord) and opened by a stretchy cord on its back. We use **one stretchy cord for each knuckle joint**, not one cord for both. The reason is the thumb: the thumb only meets the index fingertip if the index folds its big knuckle first and its middle knuckle only a little (about 80° and 11°). One shared cord folds the big knuckle completely before the middle knuckle moves at all. Two cords can be tuned so each knuckle stops where we want. The middle-knuckle cord has to be roughly **3 to 7 times stiffer** than the big-knuckle cord. We buy four cord sizes and start with a pair that gives 4.4 times; the bench finishes the tuning.
2. **How a motor's cord stays tight.** The first plan used bicycle-style screws to take up slack. A bike's screw works because its cable housing can bend sideways when the end moves. Our tubes (sheaths) run in fixed channels and cannot, so the screws would not change the tension at all. Instead: each sheath rests against the forearm's end wall, each finger cord ends in a **small crimped loop**, and a **small printed clip with a steel pin** joins that loop to the motor's cord. The motor's own software takes up slack, and a cord that stretches too far gets a new loop. To take the hand off, you push out five pins.

Nothing here has been measured on real parts yet. The numbers say the design should work; the bench test sheet is how we find out.

## Terms
- **Tendon:** the braided cord (PE8, 0.47 mm) that pulls a finger shut. **Sheath:** the smooth PTFE tube (2 × 4 mm) the tendon slides in on its way from the forearm to a knuckle.
- **MCP / PIP:** the finger's big knuckle (where the finger meets the palm) and its middle knuckle. The fingertip joint is fixed (rule 1).
- **Return cord:** the stretchy cord along the back of the finger that pulls it open again when the tendon relaxes. We use round elastic "beading" cord, 0.6 to 1.2 mm thick.
- **Pre-tension:** the pull a return cord already has when the finger is straight. It decides how much tendon force is needed before the joint starts to move.
- **Stiffness:** how many newtons a cord pulls back per millimetre it is stretched (N/mm). A thicker cord, or two strands, is stiffer; a longer cord is softer.
- **Arm (moment arm):** the distance from a joint's pin to the line of a cord. Force × arm = turning effort (torque). A joint settles where the tendon's torque equals the return cord's torque.
- **Clamp screw:** a small countersunk screw that pinches a cord against the part. Moving the cord under it changes its pre-tension.
- **Barrel adjuster:** a hollow screw that a cable housing rests against, as on a bicycle brake. Turning it moves the end of the housing.
- **Bulkhead:** the 5 mm end wall of the forearm, on the wrist side. The hand bolts on in front of it, the service bay lies behind it.
- **Sheath stop:** the surface a sheath's end pushes against so the sheath cannot move.
- **Crimp sleeve:** a tiny metal tube squeezed with crimping pliers to close a cord into a loop. **Crimped loop:** that loop.
- **Coupler:** a small printed clip (a **clevis**: a U with a pin across it). The steel pin goes through the finger cord's loop and the motor cord's loop.
- **Homing:** a firmware routine. The drive winds in until the finger stalls, then opens by the known travel. This sets "closed" and "open" again each time, so slow stretch of the braid (**creep**) is taken up automatically.
- **E / C / S:** estimated / calculated / sourced, as in the other studies.

## 1. One return cord per finger joint (D-033)

### 1.1 Why
- **The thumb needs it (C).** Study 04a's pinch only works if the index closes **MCP-first with the PIP lagging**: pinch pose MCP 80.2° / PIP 11.3°, tripod 90° / 13.6°.
- **A shared cord can't do that (rule 33, C).** The joint with the lower ratio of cord arm to tendon arm closes first. For the finger the MCP does (0.65 against 1.04), and it closes completely before the PIP moves.
- **Two cords can (C).** Each joint settles where the tendon's torque meets its own cord's torque, so the closing path comes from the cords' stiffness and pre-tension.

### 1.2 The model (`return_cords.py`, C)
For each joint at tendon tension T: tendon torque = T × (tendon arm, from the finger's free spans); cord torque = cord arm × (pre-tension + stiffness × stretch). The joint's angle is where they cross. Stiffness = strands × (cord's force for 100 % stretch) ÷ free length. The real force-for-stretch of the elastic cord is **unknown (U)** until it is hung with weights (test C1), so the script works in **ratios to the MCP cord**, where the unknown cancels.

Inputs from the parts (C, from the CAD): cord arm over the back MCP 4.8 mm, PIP 5.6 mm (+ up to 1.0 mm lift over the heels, E); free lengths MCP 34.5 mm, PIP 24.4 mm (clamp screw to clamp screw); stretch at 90° MCP 8.9 mm (26 %), PIP 10.2 mm (42 %). Friction, finger weight and the heel stops are ignored.

Output of the script (example MCP cord 0.1 N/mm, 0.5 N pre-tension):

| PIP/MCP stiffness | PIP/MCP pre-tension | PIP angle at MCP 80° | at MCP 90° |
|---|---|---|---|
| 1.00 | 1.00 | 47.5° | 81.2° |
| 1.41 | 1.00 | 29.2° | 70.0° |
| 2.83 | 1.00 | 13.5° | 32.2° |
| 4.40 | 1.00 | 8.8° | 19.2° |
| 4.40 | 0.00 | 19.2° | 31.0° |
| 2.83 | 0.50 | 21.5° | 42.0° |

**Best fit to the pinch pose:** PIP cord 6.75 × the MCP cord's stiffness and 0.5 × its pre-tension gives PIP 9.5° at MCP 80° (target 11.3°) and 16.2° at MCP 90° (target 13.6°), with PIP ≤ 0.2 × MCP below MCP 60° (the PIP must not lead early). So the PIP cord needs **≈ 3–7 × the stiffness** with a pre-tension ratio between 0.5 and 1. Row 1 shows two identical cords: the PIP is already at 47° when the MCP is at 80°, far past the pinch pose.

### 1.3 What the parts give
The ratio follows from strands, cord size and length: strands × (PIP cord ⌀ ÷ MCP cord ⌀)² × (34.5 ÷ 24.4).

| PIP cord | MCP cord | Stiffness ratio |
|---|---|---|
| 1 × 1.0 | 1.0 | 1.41 |
| 2 × 1.0 | 1.0 | 2.83 |
| 1 × 1.0 | 0.8 | 2.21 |
| **2 × 1.0** | **0.8** | **4.42** |
| 2 × 1.2 | 1.0 | 4.07 |
| 2 × 1.2 | 0.8 | 6.36 |
| 2 × 1.0 | 0.6 | 7.86 |

That is 1.4–7.9 × across the four sizes (0.6 / 0.8 / 1.0 / 1.2 mm), so the 3–7 target sits inside what we can buy. The MCP groove takes a cord up to 1.0 mm; the PIP groove (2.8 mm wide) takes two strands up to 1.2 mm.

### 1.4 Starting choice and bench tuning
- **Start with 2 × 1.0 mm for the PIP and 0.8 mm for the MCP** (ratio 4.4). Re-running the model at that ratio with a PIP/MCP pre-tension of 0.75 gives PIP ≈ 11.5° at MCP 80° and ≈ 22° at MCP 90°, with PIP ≤ 0.09 × MCP below 60° (C; this row is not in the script's printout). The PIP at 90° is higher than 04a's tripod value (13.6°), so the tripod pose is the one to watch.
- **Tune with the clamp screws:** the MCP cord's adjustable end is the M3 screw in the knuckle block, the PIP cord's is the M2 screw on the distal link. More PIP pre-tension, or a stiffer PIP cord, lowers the PIP angle; less or a softer one raises it. Swapping the cord size is a few minutes' work.
- **Target (U15):** PIP 9.5–13° when the MCP reaches 80°, and PIP ≤ 0.2 × MCP below MCP 60°. The measured path is then sent back to re-score study 04a, whose model assumed a straight path (U20).
- Procedure, tables and the cord calibration (hang 50 / 100 / 200 g on 50 mm of each size to find the real stiffness) are on the test sheet: `research/bench/stage1_test_sheet.md`.

### 1.5 What it costs the grip
At the pinch pose the tendon must give 0.9 N just to get the example cords there, out of ≈ 30 N reaching the finger: **≈ 3 %**, inside study 03's 10–15 % budget (C). That scales with the real cord stiffness, which is unmeasured, so the number is only as good as test C1. If the cords turn out stiffer than the example, the first fix is thinner cords with the same ratio, not a lower ratio.

### 1.6 Parts that follow
2 × M2 × 6 countersunk screws per finger (`CORD_SCREW`; thumb included: 10 + spares), the M3 anchor already in each knuckle block, and the four cord sizes. Elastic cord is cheap; the parts list carries one line for it. Grooves and clamp positions are in `cad/finger_v2/README.md` and `cad/knuckle_block_v1/README.md`.

## 2. Tendon tension hardware (D-032)

### 2.1 Why a sheath-stop adjuster can't work here
- **Plan before D-032:** a barrel adjuster on the bulkhead for each tendon, like a bicycle brake-cable adjuster, to take up slack.
- **Why it fails (C, reasoning):** the tendon's total path is the free cord before the sheath, plus the sheath's own path, plus the free cord after it. Our sheath lies in fixed tunnels, so it can't change its path. Moving one end stop only slides the sheath along that same path, and the tendon with it; the total length is unchanged, so the tension is unchanged. A bicycle's housing hangs in the open and **bows sideways** when its end moves, which does change the path length. Ours can't bow.
- **A second problem:** an adjuster on the bulkhead would trap each finger tendon's end loop when the hand comes off.
- **So the length adjustment goes onto the tendon itself, or the drive takes it up** (design rule 34).

### 2.2 What replaces it
1. **Sheath stop on the bulkhead's front face.** Each hand sheath ends against the bulkhead's hand-side face, round a Ø2.2 hole (`BULKHEAD_TENDON_HOLE_D`) the tendon passes through. The sheath's end presses on a ring from Ø2.2 to Ø4.0: 8.8 mm², so **4.6 MPa at the 40 N burst, 1.1 MPa holding** (C; the sustained limit for printed plastics is 5 MPa, rule 3). The other end of each sheath rests on its knuckle block's socket floor.
2. **Crimped loop on each finger tendon.** The tendon is doubled back and closed with a crimp sleeve (`CRIMP_SLEEVE`: 1.0 mm hole, 1.6 mm outside, 5 mm long, DEFAULT; fishing crimp sleeves for doubled PE8). The loop and sleeve are small enough to pass back through the Ø2.2 hole (0.6 mm to spare, C); **the sleeve's real size is U until caliper test T0.**
3. **Clevis coupler** (`cad/coupler_v1`): a 5 mm printed body (`COUPLER_L` × `COUPLER_W` = 5 × 4 mm) with a slot. A Ø2 × 4 mm steel pin (`COUPLER_PIN`, flush with the body) goes through the finger tendon's crimped loop and the motor tendon's loop. The motor tendon ends in a knotted loop round the pin (no crimp), which adds 2 mm (`DRIVE_LOOP_KNOT`). Both loops pull the pin in opposite directions, so the printed body carries almost no load; it only keeps the pin in place.
4. **Homing and re-crimping.** Firmware homing re-finds "closed" and "open" at each start-up, so slow creep is absorbed. If the spare travel ever runs out, the finger loop is cut off and re-crimped with fishing crimping pliers.

### 2.3 The bay budget (C)
The service bay runs from the bulkhead to the cartridge's comb: 47 mm, of which the bulkhead is 5.

| Part of the bay | mm |
|---|---|
| Room behind the bulkhead (47 − 5) | **42.0** |
| Rigid coupler stack: finger crimp 5 + clevis 5 + drive loop knot 2 (`COUPLER_STACK`) | 12.0 |
| Tendon travel to close a finger fully (`TENDON_TRAVEL`) | 25.5 |
| **Spare travel** (`COUPLER_MARGIN`) | **4.5** |

42 = 12 + 25.5 + 4.5. The braid stretches ≈ 0.8 mm at 40 N (E: ≈ 0.4 % of ≈ 200 mm), which leaves **≈ 3.7 mm for creep** before a re-crimp (`phase2_checks.py`). The bay length is unchanged; the room the adjusters would have used goes to the couplers. In the forearm layout each coupler's sweep envelope (Ø4) runs from 0.5 mm behind the bulkhead to y = −43, leaving 4.0 mm to the comb, and neighbouring envelopes stay ≥ 1.57 mm apart (`cad/forearm_layout_v0`). Stack 12 mm, travel and spare are **provisional** until the rig's scale reads the real values (§4).

### 2.4 Taking the hand off
1. Front cover off.
2. Push the pin out of each of the five couplers with a 1.5 mm hex key.
3. Unplug the 12-pin hand connector and undo the 4 wrist screws.
4. Slide the hand off. Each sheath comes with it, and each finger tendon's crimped loop slides back through its Ø2.2 hole.

Putting it on is the same in reverse: loops through the holes, pins in, plug, screws.

### 2.5 Other options looked at
- **An M2 wrap-and-clamp anchor at each fingertip** (adjustable by hand): 5 more screws, and holding 30 N on braid with a clamp screw would need testing. Not chosen.
- **Keeping the adjusters:** they would not adjust anything.

## 3. Where this gets tested
- **The rig:** `cad/stage1_rig_v0/README.md`. It reproduces the real path (drive, comb, the 42 mm coupler run with an engraved scale, the bulkhead, the index's sheath route, a knuckle block and finger) so the bay budget, the loops and the cords are checked on the bench.
- **The test sheet:** `research/bench/stage1_test_sheet.md` (printable copy `docs/Odin_Pro_V1_Stage1_Test_Sheet.docx`): cord calibration, hand-pull checks, T2–T5, coupler travel and stretch (Q16, U17), and the closing-path tuning (U15).

## 4. Still open
| Item | How we settle it |
|---|---|
| Real stiffness of the elastic cords (E·A) | Test C1: hang 50 / 100 / 200 g on 50 mm of each size |
| The closing path, and whether 2 × 1.0 + 0.8 mm lands on 9.5–13° at MCP 80° | Film the finger closing against a grid; tune with clamp screws (U15); then re-score 04a (U20) |
| Crimp sleeve size and whether the loop passes the Ø2.2 hole | Caliper the sleeves (T0); try it on the rig |
| Real coupler travel, stretch at 40 N and spare room | Read the rig's mm scale at open, closed and under a 40 N pull (Q16, U17, T5) |
| Bulkhead face under the sheath (4.6 MPa at the burst) | The bulkhead's print orientation decides whether this load runs across the layers (weaker, × 0.4, rule 17); check it when the first shell half is test-printed (study 10 §2) |
| Whether homing alone holds tension over many cycles | T5's 1,000 and 10,000 cycle runs |

## 5. Decisions this study records
- **D-032 (Ahaan, 2026-11-24):** no barrel adjusters; sheath stops on the bulkhead's front face; crimped loop and clevis coupler; 4.5 mm spare coupler travel; homing and re-crimping for creep.
- **D-033 (Ahaan chose one cord per joint, 2026-11-24):** knuckle-block anchor and two M2 clamps per finger; PIP cord 1 or 2 strands; four cord sizes; start 2 × 1.0 PIP + 0.8 MCP.
- **Design rules** 12 (amended), 34 and 35.

## Sources
- `notes/DECISIONS.md` D-032, D-033; `notes/OPEN_QUESTIONS.md` Q16, Q17, U15, U17, U20.
- `research/calcs/return_cords.py` (C), `research/calcs/phase2_checks.py` (travel, bay room, stretch), `research/calcs/tendon_routes.py` (free-span arms).
- Study 04a (pinch and tripod poses), 03 (return-cord budget, 10–15 %), 10 (forearm bay), 12 (sheath ends, travel).
- `cad/finger_v2`, `cad/knuckle_block_v1`, `cad/coupler_v1`, `cad/forearm_layout_v0` (geometry and clearances).
- Braid stretch ≈ 0.4 % at 40 N (E, PE8 at ≈ 10 % of break load; not measured).
