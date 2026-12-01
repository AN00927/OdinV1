# Real-part history test: knuckle_block_v1 in Fusion

## In plain terms
The Fusion copies of the real parts are "dumb" solids: they arrive from the build123d STEP files with no timeline, so you can't see how they were made or change a size in Fusion. To find out whether real history is worth having, **one real part, the knuckle block, was rebuilt natively in Fusion by a script**: the full real part, every hole and cut included, nothing simplified.

**Verdict:** it worked, it was quick, and it matches the real part to **0.01 mm**. The script took about 6½ minutes of agent time to write and get matching, and it rebuilds the part in about 10 s. The design is `knuckle_block_v1` in the Fusion project **Odinv1**, folder **real_history**. It has a readable timeline: 8 named groups, 26 items, every sketch fully constrained, and every size driven by a named parameter.

**Recommendation:** keep build123d as the source of truth. Mirror a part in Fusion **only when it has stopped changing**, using a script like this one that is re-run after each change (option b below). Start with the cheap parts: coupler, then the finger links. Leave the palm frame and the forearm/wrist until after the Stage 1 tests, because they cost the most to mirror and change the most.

## Terms
- **Timeline / history:** Fusion's list of steps (sketch, extrude, cut ...) that make a part. Change a step and everything after it rebuilds.
- **Group:** a named folder of timeline steps. Here each group is one idea, such as "Tendon path".
- **Fully constrained sketch:** every line and circle is pinned by a dimension or a rule (parallel, tangent ...), so nothing can drift. Fusion shows it black, not blue.
- **User parameter:** a named size in Fusion (*Modify > Change Parameters*). Sketch dimensions use these names, so changing one changes the part.
- **Mirror script:** a script that rebuilds a part in Fusion from the same numbers the build123d script uses. build123d stays the real source. Fusion gets a copy you can read.
- **Source of truth:** the one place a size really lives. Everything else is copied from it.
- **Teardrop hole:** a round hole with a 45° point (cut flat) on one side, so the printer can bridge its roof without support.
- **Drift:** two copies of a design slowly stop matching because one was changed and the other wasn't.
- **STEP:** a standard 3D file format both programs read and write.

## What was built
`knuckle_block_v1.py` (in this folder) runs inside Fusion through the connector. It makes the design `knuckle_block_v1` in Odinv1 / real_history, the same frame as the real STEP: the MCP pin is the X axis through the origin, the finger points +Y and the back of the hand is +Z. Fusion is Y-up, so in the **Front** view you look at the block's back with the finger pointing up.

Every cut of the build123d part (`block_tools()` in `cad/knuckle_block_v1/knuckle_block_v1.py`) is one Fusion feature, and its name ends with the build123d key in brackets (for example `Tendon channel [channel]`), so the two scripts can be read side by side.

| Group (timeline) | Items | Features |
|---|---|---|
| Body: side profile (box behind the pin, lug circle, 45° knuckle bevel) | 2 | side-profile sketch, symmetric extrude 19.2 |
| Seat on the frame shelf: notch under the rear | 2 | sketch, cut |
| Flexion relief: room for the finger's palm corner at 90° | 2 | sketch, cut |
| MCP joint: fork slot + Ø3 dowel hole (teardrop) | 4 | 2 sketches, 2 cuts |
| Tendon path: sheath socket, liner bore, tendon channel (teardrops) | 4 | 1 rear sketch with 3 nested teardrops, 3 cuts |
| Return-cord anchor: cord groove + M3 countersunk seat, pilot and drill point | 4 | 2 sketches, cut + revolve cut (one half-section gives seat, pilot and drill point) |
| Sensor wire port: cross slot, cross hole, tunnel to the rear face | 6 | 3 sketches, 3 cuts |
| Shelf screws: 2 × M3 heat-set insert holes | 2 | sketch, cut |

**26 timeline items (12 sketches + 14 features) in 8 groups, all 12 sketches fully constrained, 75 user parameters.** Bought parts (dowel, screws, inserts, sheath) are left out: they don't change the part's shape, and the study hand already shows them.

### Where the numbers come from
- **params/odin_params.py** values become Fusion parameters with the same name and the same status tag (through `study/simple_hand/fusion/_common.py`).
- **Constants that live only in the build123d scripts** (`finger_v2.py`, `knuckle_block_v1.py`, such as the lug radius 6.5, the shelf thickness 3.5, the anchor's y −22) are **read from those files** when the script runs. Fusion's Python has no build123d, so it can't import them. It does evaluate their plain number lines. A plain number goes straight into a parameter (tag `[CAD]`). A value the source computes, such as `Y_NOTCH = -(LINER_L - RELIEF_MCP_Y) - 1`, is written as a Fusion expression, so the relation shows in Fusion, and **checked against the source's own value**. If someone changes the formula in build123d, the run stops and says which parameter to fix.
- **The list of cuts is checked too:** if `block_tools()` gains or loses a cut, the run stops ("new [...], gone [...]").
- About ten small sizes that sit inline in the build123d functions (cut run-outs, the relief box's far corner, the 0.2 inset of the wire slot) are copied by hand as `[CAD]` parameters, each with a comment naming where it comes from. The comparison below catches them if they ever differ.

## Time and size

| | build123d (the source) | Fusion study version (simplified, job 3b) | Fusion mirror (this test) |
|---|---|---|---|
| What it is | `cad/knuckle_block_v1/knuckle_block_v1.py` | `study/simple_hand/fusion/knuckle_block.py` | `study/real_history/knuckle_block_v1.py` |
| Shape steps | 1 profile + 14 cuts (the anchor cut is 4 solids) | 10 own timeline items (+ 9 for bought parts) | 26 timeline items (12 sketches + 14 features) |
| Detail | everything | no teardrops, liner bore, cross hole, relief, countersink or drill point | everything except a 0.01 mm overlap (see below) |
| Script length | 243 lines (≈ 100 for the part, the rest checks) | 267 lines | 465 lines + 145 for the comparison |
| Run time | ≈ 20 s with the motion check | not timed | **9–11 s** for a full rebuild + save (3 runs); a parameter change in Fusion rebuilds in < 0.1 s |

**Effort (agent wall-clock, rough):** about **6½ minutes** from starting to read the files to the first build that matched (three runs: one fixed a unitless parameter, one fixed a profile filter for nested teardrops). Another **3 minutes** went on the build123d comparison. That is fast because the shared helpers from the study hand (`_common.py`: parameters, constrained sketches, extrude-between-coordinates, timeline groups, saving) were already written and tested, and because this part is simple: flat faces, cylinders and cones, with no lofts or sweeps. A person rebuilding it by hand in the Fusion window would need much longer. That is not measured; my guess is 1–2 hours.

## Comparison with the real STEP
Fusion's design was exported to STEP and compared in build123d with `cad/knuckle_block_v1/export/knuckle_block.step` (`compare_step.py`), plus Fusion's own volume.

| Check | Real (build123d) | Fusion mirror | Difference |
|---|---|---|---|
| Volume, Fusion's own | 10 549.321 mm³ (OCC) | 10 549.322 mm³ | +0.001 mm³ |
| Volume, OCC on the Fusion STEP | 10 549.321 mm³ | 10 549.322 mm³ | +0.001 mm³ |
| Material in only one part (Booleans) | | | 0.0000 mm³ only in real; 0.0013 mm³ only in Fusion (at the anchor seat lip) |
| Bounding box | x ±9.600, y −28.000..6.500, z −15.100..10.900 | same | 0.000 |
| Dowel hole Ø3.0, X axis through the origin (both lugs) | | | 0.0000 axis, 0.0000 diameter |
| Lug circle R6.5 (both lugs) | | | 0.0000 |
| Insert holes Ø4.0 at (±6, −23), z −11.61..−6.11 | | | 0.0000 |
| Sheath socket Ø4.05 at (x 0, z −7.5) | | | 0.0000 |
| Liner bore Ø2.05, tendon channel Ø1.37 (same line) | | | 0.0000 |
| Wire tunnel Ø2.5 at (6.5, 6.5) along Y; cross hole Ø2.5 along X at (y −9, z 6.5) | | | 0.0000 |
| Anchor: pilot Ø2.5, seat Ø6.2, 45° cone seat and 45° drill point on (0, −22) | | | 0.0000 axis and size; face areas differ ≤ 0.26 mm² (the lip below) |
| 17 plane sections (x 0, 3, 6.5, −6; y −23, −22, −18.2, −12, −9, −2, 3; z −7.5, −9, 0, 4.5, 6.5, 9) | | | largest 0.0004 mm² (area only in one part) |
| Surface distance (points on every edge, to the other part's faces) | | | **largest 0.010 mm**, real → Fusion, at the anchor seat (y −19.5, z 5.66); 0.000 the other way |
| Faces | 65 | 63 | the 2 faces of the lip below |

**Largest deviation: 0.010 mm, at the anchor's seat.** In build123d the anchor's cones are made 0.01 mm bigger than the cylinders they meet, so the cuts overlap cleanly. That leaves a 0.01 mm lip where the seat cone meets the straight bore above it. The mirror draws the exact section without the 0.01, so the lip isn't there. Nothing else differs.

**What I left out:** only that 0.01 mm overlap at the anchor's two cones. The teardrops were not hard through the API (see below), so they are all in. The real part has no elephant-foot chamfers to leave out.

## What was hard through the API, and what wasn't
- **Teardrop holes** (6 of them): one arc + three lines, held by 2 tangencies, 2 × 45° angles, the radius and the cap's distance from the centre. They came out fully constrained on the first try. One snag: three teardrops drawn inside each other in one sketch (socket, liner, channel) make ring-shaped regions, and picking the right ones needed a small filter by the radius of each region's outer arc.
- **A unitless parameter** (`TD_CAP = 1.15`) can't be read as a length. Read it with unit `""`.
- **The countersunk anchor** (seat cone, straight bore, pilot, drill point) became one revolve of a fully dimensioned half-section. Fusion's Hole feature offers a counterbore or a countersink. I don't think it can make both in one hole (not checked), and the revolve was simpler anyway.
- **Saving into a new folder:** `_common.py` works in the study_hand folder. This script points it at real_history for the run (and back afterwards) and creates the folder if it's missing. `_common.py` itself is unchanged.
- Not tested here, and harder for other parts: **lofts and sweeps** (the palm frame and forearm/wrist have many), **fillets and chamfers on chosen edges** (the edges have to be found by position in a script), and **hulls** (build123d's "shrink-wrap" outlines in the coupler and the palm frame have to be redrawn as tangent arcs and lines). Earlier jobs also found that OCC volumes of Fusion's loft surfaces are unreliable, so those parts need plane-section comparisons.

## Recommendation for the other real parts
Three options:

| | (a) Don't mirror | (b) Mirror script per part, re-run after each change, build123d stays the source | (c) Move a part's source of truth to Fusion |
|---|---|---|---|
| History in Fusion | none (plain solids as now) | yes, readable, but a hand edit in Fusion is lost at the next re-run | yes, and editable |
| Checks (walls, motion grid, interface tables, socket bearing) | unchanged | unchanged (they still run on build123d) | lost or rewritten for Fusion: they all import the build123d part |
| Exports, parts list, documents | unchanged | unchanged | each part's STEP/STL must come from Fusion; the palm frame and assembly scripts that import the part break |
| Drift risk | none | low: the mirror reads the build123d constants, stops on a changed formula or cut list, and `compare_step.py` shows any difference (0.01 mm here) | high for everything that still reads the old script |
| Cost | 0 | script per part (below) + about 1 min per re-run | rewrite of every check that uses the part |

**My pick: (b), part by part, only once a part is stable.** It gives Ahaan a readable history without breaking anything, and the self-checks keep the mirror honest. Option (c) would cut the part out of the check chain, which is how errors slip in. Mirror next the parts that are cheap and least likely to change, and leave the big ones until after Stage 1.

Estimated agent effort per part (rough; based on the size of each build123d script and its hard features; the knuckle block took about 10 minutes with the comparison):

| Part | build123d script | Hard features | Estimated effort | When |
|---|---|---|---|---|
| coupler_v2 (body, pin, tab) | 429 lines | 3 hull outlines, small fillets/chamfers | 20–40 min | now |
| finger_v2 (proximal + distal) | 586 lines | tip outline (arcs), 13 teardrops, ~11 chamfers on chosen edges, countersunk clamps | 45–90 min | after the Stage 1 finger test |
| thumb_v1 (module halves, carrier, pulley, links) | 1177 lines | tilted frames from `thumb_frame()`, many small parts | 2–3 h | after the thumb's bench test |
| palm_frame_v1 | 1485 lines | 5 lofts, 5 swept tunnels with R25 bends, hulls | 3–5 h, and exact matching of lofts is uncertain | last, when the layout is frozen |
| forearm_wrist_v1 | 1197 lines | about 20 lofts, sweeps, chamfers | 3–5 h, same uncertainty | last |

These are estimates, not measurements. The palm frame and forearm could cost more if Fusion's lofts don't follow build123d's exactly. Before committing to either, the way to find out is to mirror one loft and compare its sections.

## How to re-run
Fusion running with no documents open; paste this loader into the connector (`mcp__fusion__fusion_mcp_execute`, featureType `script`):

```python
import sys, importlib
for P in (r'c:\Users\Ahaan\OdinV1\OdinV1\study\simple_hand\fusion', r'c:\Users\Ahaan\OdinV1\OdinV1\study\real_history'):
    if P not in sys.path:
        sys.path.insert(0, P)
import _common                       # shared helpers first
importlib.reload(_common)
import knuckle_block_v1
importlib.reload(knuckle_block_v1)

def run(_context: str):
    knuckle_block_v1.build()                     # rebuilds and saves a new version (≈ 10 s)
    _common.S['doc'].close(False)
```

Then check it:
1. Open the saved design and export a STEP: `knuckle_block_v1.open_saved()` then `knuckle_block_v1.measure(r'<temp folder>\fusion_knuckle_block_v1.step')` (prints Fusion's volume, box and every cylinder). `knuckle_block_v1.shots()` retakes the pictures. Close the document afterwards.
2. Compare: `uv run --no-project --python 3.12 --with build123d python study/real_history/compare_step.py <temp folder>/fusion_knuckle_block_v1.step` (≈ 20 s). Expect a largest surface distance of 0.010 mm (the anchor lip) and section differences under 0.001 mm².

If the build stops with "the build123d source changed" or "block_tools() cuts changed", the real part was edited: update the matching parameter expression or add the new cut here, then re-run.

## Pictures
| Iso | Back of the block (Front view) | Side (Right view) | Rear face and palm side (iso from below) |
|---|---|---|---|
| ![iso](renders/knuckle_block_v1_iso.png) | ![front](renders/knuckle_block_v1_front.png) | ![right](renders/knuckle_block_v1_right.png) | ![iso bottom](renders/knuckle_block_v1_iso_bottom.png) |

## Files
| File | What |
|---|---|
| `knuckle_block_v1.py` | The mirror script (runs in Fusion): `build()`, `open_saved()`, `measure(step_path)`, `shots()`. |
| `compare_step.py` | The comparison with the real STEP (runs in build123d). |
| `renders/` | The four pictures above. |
