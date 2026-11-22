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

## Coordinates (right hand)
Origin at the centre of the wrist plane; +Y toward the fingertips, +X toward the thumb side, +Z toward the back of the hand (the palm faces −Z). `MIRROR = True` flips X for a left hand.

## Status (2026-11-22)
Started early, before the Phase 1 checkpoint, so most values are **PROVISIONAL**. The finger cross-section values (`R_MCP`, `R_PIP`, pin offsets) are derived and checked (`research/calcs/finger_statics.py` §2 and §7). Print clearances are **DEFAULT** until the coupon is printed.
