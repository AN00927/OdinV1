# 02 — Where the drives go, and the tendon path

_Phase 1.2. Written 2026-11-21. Status: **recommendation, awaiting Ahaan's checkpoint.** Friction numbers: `research/calcs/finger_statics.py` §4 and `research/mechanics_materials_literature.md` §2.7. Motor data: `01-actuator.md`._

## In plain terms
The five finger motors sit together in a "drive module" in the forearm, just behind the wrist. Each motor's cord runs through a smooth plastic tube, straight across the wrist (the wrist doesn't turn, so the tubes never twist) and into the hand. The hand itself is then light and simple: printed bones, pins, cords and fingertip pads, with no motors inside. Motors are easy to reach and replace, and their heat stays away from the hand. The catch is that a real amputee with a long forearm has no room there. So this layout suits our stand demo and a strap-on test rig, and a future version would move small motors into the palm.

## Terms
- **Sheath (Bowden tube):** a smooth tube the tendon slides through, like a bicycle brake cable. The tube takes the push, the cord takes the pull.
- **Idler:** a small pulley or ball bearing that turns a tendon around a corner with almost no friction.
- **Capstan friction:** the force lost when a cord slides around a curve: T_out = T_in × e^(−μθ). It depends on the total angle the cord wraps (θ), not on the radius.
- **Residual limb:** the part of the user's arm below the elbow that remains after an amputation. It fills most of a real prosthetic forearm.

## Options

| | A. Palm, motors lengthwise + 90° idlers | B. Palm, right-angle worm N20s | C. **Forearm drive module + sheaths** |
|---|---|---|---|
| How | 4 N20s side by side under the knuckles, spools along the finger axis, each tendon turned 90° by a bearing idler; thumb motor in the thenar | Worm output turns 90° by itself, so no idlers; self-locking | 5 N20s + spools on bearings in a module behind the wrist; tendons in PTFE sheaths through the fixed wrist, fanning out in the palm to the knuckles |
| Fits? | Tight: 4 × 12 mm motors + spools ≈ 56 mm wide, ≈ 46 mm long, 10 mm thick inside a ≈ 80 × 75 × 21 mm palm cavity that also holds the thumb pivot and pad wiring. Lying the motors *across* the palm doesn't fit (2 × 46 mm > 80 mm) | Worm units are bulkier, and too weak or slow at N20 size (`01`) | Easy: the wrist interior is ≈ 57 × 38 mm (from the 62 × 43 mm wrist, 2.5 mm walls). A transverse motor + spool + bearing is ≈ 52 mm, so 5 drives fit in two layers (3 + 2) over ≈ 50 mm of length |
| Friction between drive and knuckle | ≈ 99 % (bearing idlers) | ≈ 100 % | ≈ 94 % (μ 0.1) to 88 % (μ 0.2): straight sheath + ≈ 35° fan-out (calc §4) |
| Heat | Motors inside a closed PLA palm; PLA creeps under load from ≈ 40 °C | Less (holds without current) | Motors in a ventilated module, away from load-bearing PLA |
| Hand mass | + ≈ 80 g at the end of the arm | + ≈ 80–100 g | Hand ≈ 80 g lighter |
| Wires through the wrist | ≈ 30 (5 motors × 6 + pads + switch) | ≈ 30 | ≈ 12 (5 pads + common, thumb sensor) |
| Service | Open the palm, unbury a motor | same | Open a forearm hatch; the hand detaches as a unit |
| Real transradial user | **Fits any residual-limb length** (commercial practice) | same | Works for the stand demo and an able-bodied bypass rig; a long residual limb has no room (V2 moves the drives) |

## Decision matrix
Scored with `research/calcs/decision_matrix.py` (weights from the team's ranked criteria).

### Where the finger drives go

| Criterion (weight) | Palm: N20 lengthwise + 90° idlers | Palm: right-angle worm N20s | Forearm drive module + sheaths |
|---|---|---|---|
| Safety (5) | **3** motor heat inside a closed PLA palm (PLA creeps at 40 °C) | **4** holds without current, so less heat | **4** heat kept away from the hand and from load-bearing PLA |
| Customer needs (5) | **5** self-contained hand fits any residual-limb length (commercial practice) | **5** self-contained hand | **3** right for the stand and a bypass rig; a long residual limb needs a palm drive (V2) |
| Performance (4) | **4** short tendon path; bearing idlers; spool size limited by the 26 mm palm | **2** worm efficiency ≈ 30–40 %: slower and more current while moving | **4** room for bearings and the best spool; straight sheaths ≈ 94 % efficient |
| Product life (3) | **3** heat near load-bearing PLA | **3** worm wear; heat while moving | **4** cool motors; serviceable |
| Durability & maintenance (3) | **2** motors buried in the palm; ≈ 30 wires cross the wrist | **2** buried in the palm | **5** open a hatch to swap a motor; the hand detaches |
| Size & weight (3) | **3** ≈ 80 g more at the end of the arm; palm interior full | **2** worm gearboxes are bulkier | **4** hand ≈ 80 g lighter; forearm a little longer |
| Cost (3) | **4** idler bearings | **3** worm units cost more | **4** a few $ of PTFE tube |
| Buildability & schedule risk (4) | **2** 4 motors + thumb pivot + idlers + pad wiring in 85 × 92 × 26 mm | **2** tight packaging | **5** simple hand; drive module tested on its own in Stage 1 |
| **Weighted total** (max 150) | **100** | **91** | **122** ✔ |

Ranking: Forearm drive module + sheaths (122) > Palm: N20 lengthwise + 90° idlers (100) > Palm: right-angle worm N20s (91). Equal weights: winner = Forearm drive module + sheaths. Halving or doubling any single weight never changes the winner.

The forearm module wins by a wide margin and survives every weight change. It loses only on "customer needs", and it's honest to say so to the panel: **V1 proves the hand, the control and the drive; V2 shrinks the drive into the palm.** The hand's only connection to the drives is the tendon interface at the wrist, so a palm-drive V2 can reuse the same fingers and palm.

## The tendon path (concept; Phase 2 dimensions it)
1. **Spool** (r 3.0–3.5 mm) on a bearing in the drive module; the tendon leaves tangentially, toward the wrist.
2. **Tension adjuster** at the module: a screw-adjusted sheath stop for each tendon. UHMWPE braid creeps under steady load, so tension must be re-settable (literature file). _Refined by D-032 (2026-11-24): a sheath in fixed tunnels can't change tension this way, so the screw adjusters are gone. Each sheath stops on the forearm bulkhead's front face, the tendon ends in a re-crimpable loop, and the drive's firmware homing takes up creep (study 13)._
3. **PTFE sheath, 2 × 4 mm** (good-quality 3D-printer feeder tube; cheap tube can be draggier), straight through the fixed wrist. Keep the bend radius large and the total bend small.
4. **Wrist interface plate:** sheath ends, plus a **tendon coupler** for each finger (a crimped loop on the finger tendon hooking a short drive tendon), so the hand comes off with 4 screws and 5 hooks.
5. **Palm fan-out:** gentle, PTFE-lined channels to each MCP; no sharp corners, ≥ 3 mm fillets.
6. **Thumb:** its own sheath, across the palm base to the hollow thenar pivot (`04`). The turn onto the pivot axis goes over a **683ZZ bearing idler** rather than a printed corner.
7. **In the finger:** PTFE liner or polished steel guide pins at each joint (`03` §4). That's the largest wrap angle of the whole path.

Total path efficiency, fully flexed: ≈ 0.94 × 0.72 ≈ **0.68 at μ 0.1** and ≈ 0.88 × 0.53 ≈ **0.47 at μ 0.2**. The difference is almost entirely inside the finger, so μ is measured early (T4) and the finger guides get the most attention.

## Forearm layout (concept)
Wrist plate (hand mount, tendon couplers) → **drive module** (5 motors, ≈ 50 mm) → **electronics bay** (perfboard ≈ 70 × 50 mm, MCU, drivers, mux) → **battery bay** (2 × 18650 side by side, ≈ 37 × 19 × 70 mm; separate printed bay, padded) → **elbow end cap** with a **1/4"-20 tripod thread** (a captured nut), so the stand can be any camera tripod or a printed base with a desk clamp. The mode switch and LED go on the dorsal forearm just above the wrist (`05` §6). Rough mass: hand ≈ 200 g, forearm ≈ 400 g (shell ≈ 150, drives ≈ 100, electronics ≈ 60, battery ≈ 110). **≈ 600 g total, against the ≤ 1 kg target** (estimate; Phase 2 makes it from CAD volumes).

## Open points for Phase 2
- Drive module packaging and spool bearing arrangement (two bearings, or one bearing + a bushing at the motor face).
- Tendon coupler design, so it can travel 25 mm in its channel without catching.
- Sheath stop / tension adjuster detail.
- Whether to add a **one-lever tendon release** (all sheath stops on one plate that a cam lets slide) as a power-loss safety feature. It's less critical because spur N20s can be back-driven by hand.
- Forearm shell split (top/bottom halves or clamshell), hatch, ventilation, and where the EMG cable enters.
