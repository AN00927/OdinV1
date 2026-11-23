# Drive test block v0 (Stage 1 rig, motor side)

**Provisional test piece, made before the Phase 1 checkpoint and before any motor has been measured.** It holds one N20 gearmotor (D-012) with a tendon spool, for the Stage 1 one-finger rig (`research/trade-studies/09`). A PTFE sheath runs from this block to the base of the test finger (`cad/finger_v0`), standing in for the tendon's path through the wrist.

| Assembled (grey = motor stand-in, not printed) | From above |
|---|---|
| ![iso](renders/drive_iso.png) | ![top](renders/drive_top.png) |

> **Before printing:** caliper a real motor (test T0) and put its sizes into `N20` in `params/odin_params.py`: body width and height, gearbox and can length, shaft length and flat, and the screw spacing on the gearbox face. Then re-run the script. The current numbers are typical GA12-N20 values, tagged DEFAULT.

## What's in it
| Part | Purpose |
|---|---|
| `drive_block` | Base plate (49 × 44 mm; clamp or screw it to a board). Motor cradle with two zip-tie tunnels. Face plate the gearbox screws to (2 × M1.6, Ø5.2 hole for the output boss). Bearing pillar with a **683ZZ pocket** (3 × 7 × 3 mm). **4 mm PTFE sheath socket** on the line the tendon leaves the spool. |
| `spool_A_r3.0` | Spool for the **≈ 1:150** motor: tendon wraps at 3.0 mm radius (study 01, option A). |
| `spool_B_r3.5` | Spool for the **≈ 1:250** motor: 3.5 mm radius (option B). |
| Ø3 × 8 mm steel pin (bought) | Stub axle pressed into the spool's outer end; it turns in the 683ZZ, so the motor shaft only gives torque and never carries the tendon's pull (design rule 13). |

Spool details: D-bore pressed onto the motor's 3 mm D-shaft. The bore is 0.05 mm undersize; tune it with coupon row C. Flanges are Ø11 with a 45° cone so it prints upright without supports. There's 2.3–2.8 mm of cylinder to wind on (the tendon needs about 0.7 mm for 1.3 turns), and a Ø1.2 anchor hole through the core: tie a knot on the far side and take at least 3 wraps before loading.

## Files
- `drive_v0.py`: run `uv run --no-project --python 3.12 --with build123d python cad/drive_v0/drive_v0.py`.
- `export/*_print.stl`: print files. The block lies on its base; the spools stand upright, hub end down (material and settings below).
- `export/*.step`: parts, plus `assembly_spoolB.step` (with the motor stand-in and stub axle) for Fusion.

## Print (PC on the Bambu X1E)
**Material: polycarbonate (PC)** for the block and both spools (D-025, study 11). The block touches the motor, which can reach 50–70 °C while gripping, and the tendon presses on the spool core at ≈ 8–31 MPa next to the warm gearbox (design rules 19b–19c). PC is the only common filament that barely creeps there; PLA would soften and creep. The X1E's heated chamber makes PC printable. **No PC?** Use ASA for the block, and PETG spools only for short tests (check them for grooves).

| Part | Pose (as exported) | Settings |
|---|---|---|
| `drive_block_print.stl` | Lying on its base | Bambu Studio's PC profile, door closed, glue stick, **brim on** (PC warps). 0.2 mm layers, 4 walls, 40 % infill (the pillar takes the tendon load). No supports |
| `spool_A_r3.0_print.stl`, `spool_B_r3.5_print.stl` | Upright, hub end down | Same profile; **0.12–0.16 mm layers** for a clean cone and D-bore; 100 % infill (they're tiny). No supports |

Dry the PC before printing (it soaks up water). Afterwards, clean the small horizontal holes with a drill: Ø5.2 boss hole, Ø1.8 screw holes. Press the 683ZZ in with a vice. The D-bore's press fit on the motor shaft is set by coupon row C, **printed in PC** (rule 16a).

**Later, not on this test block:** the real 5-motor module gets a machined aluminium motor plate once the motors are calipered (study 11 §5), and a turned metal spool only if PC spools groove in T5 and a lathe is available.

## Checks done in CAD (2026-11-22)
- All parts are valid single solids. Volumes: block 15.4 cm³, spools 0.54 / 0.56 cm³.
- The spin envelope of either spool (Ø11) clears the block. The motor stand-in and the stub axle don't touch the block.
- Both tendon lines (spool A and B) run clear from the spool to the sheath socket. The 3.0 mm spool's tendon enters the socket 0.5 mm higher, which the Ø1.5 lead-in absorbs.
- Printability: the spools need no supports; the block has only small horizontal-hole bridges.

## Stage 1 tests this rig runs (see `09-build-stages-and-tests.md`)
T2 (pull vs current: hang water bottles from the tendon at the sheath end), T3 (hold without power), T4 (friction through sheath + finger) and T5 (fingertip force, close time, 1,000 → 10,000 cycles), each with both motor gearings and both spools.

## Known limits
- Only one tendon path, exiting toward +Y. The real 5-motor module (Phase 2/3) needs transverse motors packed in two layers in the forearm (study 02).
- No tension adjuster yet: re-tie the tendon. The real module gets a screw-adjusted sheath stop (design rule 12).
- The motor sizes are not measured yet.
