# params/ — master parameters

`odin_params.py` is the **single source of truth for every shared dimension**: body reference measurements, print clearances, bought-part sizes, finger, thumb, hand layout, and forearm. CAD scripts (`cad/`) and calculations (`research/calcs/`) import it, so changing a value here updates every part that uses it.

## Rules
1. **Change a shared dimension here, never inside a part file.** A part may have its own local details (fillet sizes, rib positions), but anything another part depends on lives here.
2. **Commit a parameter change on its own**, with the reason in the message (for example "Raise CLEAR_PIN_RUNNING to 0.25 from coupon row A"), so it can be traced and undone.
3. **Every value carries a status tag** in its comment:
   - `[MEASURED]`: from a real person or part (source given).
   - `[DERIVED]`: calculated (the calc is named).
   - `[PROVISIONAL]`: a working choice, to be confirmed at a checkpoint or by a test.
   - `[DEFAULT]`: a typical value until our own test replaces it (coupon T1, arrival check T0).
4. When a test or measurement replaces a value, update its tag and say where the number came from.

## Use
```python
import os, sys
sys.path.insert(0, os.path.join(REPO_ROOT, "params"))
import odin_params as P
print(P.R_MCP, P.FINGER_L_PROX)
```
List the values that still need confirming: `python -I params/odin_params.py PROVISIONAL` (or `DEFAULT`, `DERIVED`, `MEASURED`).

## Coordinates (right hand, D-024)
Origin at the centre of the wrist plane; **+X toward the little finger (ulnar)**, +Y toward the fingertips, +Z toward the back of the hand. The palm faces −Z and **the thumb side is −X**. This is a right-handed frame, the same kind Fusion and build123d use, so the coordinates build a right hand.

Check it with your own right hand: lay it palm down on the desk, fingers pointing away from you. +X points right (toward the little finger), +Y points away from you, +Z points up. The thumb is on the left, at negative X.

In scripts, write thumb-side positions with `P.RADIAL` (= −1) rather than a bare minus sign, for example `x = P.RADIAL * 41.7` for a point 41.7 mm toward the thumb side. For a left hand, build the right hand and mirror every finished part about the YZ plane (`MIRROR = True`).

Each part file may also use its own local frame (for example `cad/finger_v0`: pin axis along X, finger along +Y, +Z dorsal); its README says how it sits in the hand frame.

## Status (2026-11-22)
Started early, before the Phase 1 checkpoint, so most values are **PROVISIONAL**. The finger cross-section values (`R_MCP`, `R_PIP`, pin offsets) are derived and checked (`research/calcs/finger_statics.py` §2 and §7). Print clearances are **DEFAULT** until the coupon is printed.
