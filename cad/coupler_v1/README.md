# Coupler v1 (tendon coupler, forearm wrist bay)

> **Superseded by `cad/coupler_v2`** (pull-tab pin for the tool-free release, 2026-11-26). Kept for reference; print v2.

**Provisional part (Phase 3, D-032).** The coupler joins a finger's tendon to its drive tendon. It sits in the forearm's wrist bay, between the comb (where the drive tendons leave the motor cartridge) and the bulkhead (the forearm's wall at the wrist). There are 5 in the forearm and 1 on the Stage 1 rig (`cad/stage1_rig_v0`).

> **In plain terms:** a tiny printed U-shaped holder with a steel pin across it. Each tendon ends in a small loop: the finger tendon's loop is crimped, the drive tendon's loop is knotted. Both loops drop into the U from above, and the pin goes through both. The two tendons pull the pin in opposite directions, so the plastic around the pin hardly feels any load. To take the hand off, push the pin out with a 1.5 mm hex key and lift the loops out.

| With the pin and both loops (display only) | Print pose (standing, slot up) |
|---|---|
| ![iso](renders/coupler_iso_loops.png) | ![print](renders/coupler_print_pose.png) |

## Terms
- **Clevis:** a U-shaped holder with a pin across the open slot.
- **Crimped loop:** the tendon end folded back and squeezed inside a short metal tube (a **crimp sleeve**) with crimping pliers.
- **Stack:** the rigid length that moves in the wrist bay: the finger loop's crimp sleeve + the coupler body + the drive loop's knot.
- **Knotted loop:** a loop tied in the tendon end itself (a double overhand loop or a perfection loop), no metal part.
- **Teardrop hole:** a round hole with a pointed 45° roof, so it prints without support. Drill it round after printing.

## Sizes (all from `params/odin_params.py`)
| What | Value | Where it comes from |
|---|---|---|
| Body | 4.0 wide × 5.0 long × 5.29 tall | `COUPLER_W`, `COUPLER_L`; height set by the pin rules below |
| Slot | 1.4 wide, the full length, open on top | both loops side by side need 2 × 0.47 = 0.94 |
| Side walls | 1.3 each | 4.0 − 1.4. This is under `MIN_WALL` (1.6); the width is fixed by `COUPLER_W` |
| Pin | steel dowel Ø2 × 4, press fit, flush with both sides | `COUPLER_PIN`, hole `PIN_SMALL_D + CLEAR_PIN_PRESS` |
| Pin centre | 3.34 above the bottom | floor 0.8 + doubled loop 0.94 + gap 0.6 + pin radius 1.0 |
| Wall above the pin hole | 0.80 (teardrop roof top at 4.49) | rule: ≥ 0.8 |
| Under the pin | 1.54 to the slot floor = 0.94 (two strands) + 0.60 | rule: ≥ 0.6 |
| Stack | finger crimp 5.0 + body 5.0 + drive knot 2.0 = 12.0 | equals `COUPLER_STACK` (the script checks this); 42 − 12 − 25.5 = 4.5 mm spare travel (`COUPLER_MARGIN`) |

The **pin centre is on the tendon line.** Each loop's two strands leave the pin top and bottom and meet again in the crimp, on the line. In the frame the script uses, the pin axis is the X axis through the origin and the tendon runs along Y.

## Loads (why the body carries almost nothing)
- Both loops pull the pin with the same tension (40 N at the burst, `TENDON_PULL_PEAK`), in opposite directions. **The net pull on the body is about zero.** The body only keeps the pin in place.
- Pin shear: 40 N on a Ø2 pin = 12.7 MPa (steel: trivial).
- The loops sit side by side, so the two pulls are offset sideways. Worst case (loops pressed against opposite walls, 1.07 mm apart), that makes a twist of 43 N·mm. The two walls take it as about 16 N each, a bearing stress of about 6.1 MPa on the Ø2 × 1.3 hole. With the loops side by side in the middle (0.47 mm apart) it is about 2.7 MPa. These are short peaks; the steady holding load is lower. PC creeps very little at these stresses (study 11).

## Checks done in CAD (2026-11-24)
- One valid solid, 60.7 mm³.
- Pin and loop models don't overlap the body (0 mm³).
- **Through the bulkhead hole (Ø2.2, `BULKHEAD_TENDON_HOLE_D`):** the round crimp sleeve (OD 1.6, `CRIMP_SLEEVE`) clears it by 0.3 mm per side. A crimp flattens the sleeve. Keeping its perimeter, a sleeve squashed to 1.2 / 1.0 / 0.9 mm thick is about 1.83 / 1.94 / 2.00 mm wide, so it still passes. **Unverified:** caliper real crimped sleeves (test T0).
- **The coupler can't go through the hole:** its smallest section is 4.0 mm.
- **Printability (augura, standing on its bottom):** no supports needed. Two notes:
  - The pin hole's flat roof is a 0.5 mm bridge.
  - The 0.8 mm floor and roof walls are exactly 2 perimeters (flagged at the limit).
  - Augura recommends a brim because the footprint is small (13 mm²). Print several at once on one brim.

## Print
- **Forearm: PC** on the X1E (it sits beside the warm drives; rule 19a/19b). **Rig: PETG is fine.**
- Stand it on its bottom, slot up (`export/coupler_print.stl`). 0.12 mm layers, 100 % infill, brim.
- Drill the pin hole Ø2.0 after printing, then press the pin in from one side until it is flush on both sides.

## Bought parts (per coupler)
- 1 × steel dowel pin Ø2 × 4.
- 1 × crimp sleeve (ID 1.0, OD 1.6, 5 long; `CRIMP_SLEEVE`) for the finger loop. The drive loop is a knot (no part).
- Tool: fishing crimping pliers; a 1.5 mm hex key to push the pin out.

## Assembly
1. Thread the finger tendon back through the hand and the bulkhead hole. Crimp its loop so the sleeve's front end sits about 0.5 mm behind the bulkhead with the finger straight (the "open" mark on the rig's scale).
2. Tie the drive tendon's loop on the comb side: a double overhand loop or a perfection loop, knot no longer than 2 mm (`DRIVE_LOOP_KNOT`), sized so the knot sits just outside the coupler's comb-side end.
3. Drop both loops into the slot, finger loop from the hand side and drive loop from the comb side. Push the pin through both.
4. Firmware homing takes up the remaining slack and, later, braid creep (D-032).

## Still unverified / open
- **Crimp sleeve size and crimped width** (T0): DEFAULT values.
- **The drive loop's knot** (≤ 2 mm, `DRIVE_LOOP_KNOT`, DEFAULT): tie a few and check their length and that they don't slip at 40 N on the rig (knots in PE braid can slip).
- Side walls 1.3 mm (below `MIN_WALL`) and the press fit (`CLEAR_PIN_PRESS` = 0, DEFAULT): check on the first print that the pin holds and the walls don't split.

## Files
- `coupler_v1.py`: run `uv run --no-project --python 3.12 --with build123d python cad/coupler_v1/coupler_v1.py`. It prints the checks above and exports. Other scripts import its `make_coupler()`, `make_pin()`, `loop()` and the teardrop helper `td_rod()`.
- `export/coupler.step` (coupler frame), `export/coupler_print.stl`, `export/pin.step`, `export/coupler_with_loops.step`, `export/pin_and_loops.step` (finger loop with its crimp, drive loop with its knot).
