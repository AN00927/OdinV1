# Real parts in Fusion with full history (mirrors)

## In plain terms
The Fusion copies of the real parts that come from STEP files are "dumb" solids: they have no timeline, so you can't see how they were made or change a size in Fusion. A **mirror** is a script that rebuilds a real part natively in Fusion, step by step, from the same numbers the build123d script uses. The result is a Fusion design with a readable timeline (named groups, fully constrained sketches, every size a named parameter) that has **exactly the shape of the real part**: each mirror is checked against the real STEP file.

build123d stays the source of truth. When a real part changes, its mirror is re-run (about 5–15 s per design), and the mirror stops by itself if the build123d script changed in a way it doesn't know about.

**Mirrored so far:**

| Part (cad folder) | Fusion design (Odinv1 / real_history / …) | Timeline | Parameters | Largest difference from the real STEP | Rebuild time | Left out |
|---|---|---|---|---|---|---|
| Knuckle block (`knuckle_block_v1`) | `knuckle_block_v1/knuckle_block` | 26 items (12 sketches + 14 features) in 8 groups | 75 | **0.010 mm**, at the anchor's seat (a 0.01 mm overlap the build123d script adds; see below) | 13 s | dowel, screws, inserts, sheath (bought) |
| Coupler body, pull-tab digits (`coupler_v2`) | `coupler_v2/coupler` | 14 items (5 sketches + 9 features) in 4 groups | 29 | **0.000 mm** (identical) | 6.5 s | steel pin Ø2 × 6 (bought) |
| Coupler body, index (`coupler_v2`) | `coupler_v2/coupler_index` | 13 items (4 sketches + 9 features) in 4 groups | 28 | **0.000 mm** (identical) | 6 s | flush steel pin Ø2 × 4 (bought) |
| Pull tab (`coupler_v2`) | `coupler_v2/tab` | 7 items (2 sketches + 5 features) in 2 groups | 20 | **0.000 mm** (identical) | 5 s | the pin pressed into it (bought) |

Every design passed the **cold check**: with every other document closed, it was reopened from the cloud and its timeline was healthy and every sketch fully constrained.

## Terms
- **Timeline / history:** Fusion's list of steps (sketch, extrude, cut ...) that make a part. Change a step and everything after it rebuilds.
- **Group:** a named folder of timeline steps. Here each group is one idea, such as "Tendon path".
- **Fully constrained sketch:** every line and circle is pinned by a dimension or a rule (parallel, tangent ...), so nothing can drift. Fusion shows it black, not blue.
- **User parameter:** a named size in Fusion (*Modify > Change Parameters*). Sketch dimensions use these names, so changing one changes the part.
- **Mirror script:** a script that rebuilds a part in Fusion from the same numbers the build123d script uses. build123d stays the real source. Fusion gets a copy you can read.
- **Source of truth:** the one place a size really lives. Everything else is copied from it.
- **Teardrop hole:** a round hole with a 45° point (cut flat) on one side, so the printer can bridge its roof without support.
- **Hull ("shrink-wrap" outline):** the outline you get by stretching a rubber band round several shapes. In Fusion it becomes straight lines that just touch (are tangent to) the round parts.
- **Chamfer / fillet:** a small flat bevel / a small rounding on an edge.
- **Tangent chain:** edges that run smoothly into each other. A chamfer on one edge of a chain runs on along the whole chain, in both programs.
- **Drift:** two copies of a design slowly stop matching because one was changed and the other wasn't.
- **STEP:** a standard 3D file format both programs read and write.
- **Cold check:** close everything, reopen the saved design, and check it again, so nothing that only lived in the open session can hide a problem.

## How a mirror works
Each mirror script sits in a folder named like the part's `cad/` folder (`knuckle_block_v1/knuckle_block_v1.py`, `coupler_v2/coupler_v2.py`) and runs **inside Fusion** through the Fusion connector. It builds each design in the same frame as the part's STEP file, so the two overlay directly. Every step of the build123d script is one Fusion feature, in the same order, and its name ends with the build123d step in brackets, for example `Tendon channel [channel]` or `Slot lips chamfer 0.2 [chamfer SLOT_C]`. So the two scripts can be read side by side.

### Where the numbers come from
- **params/odin_params.py** values become Fusion parameters with the same name and the same status tag (`[PROVISIONAL]`, `[DEFAULT]` ...). Values inside a params dictionary (such as `COUPLER_PULL["tab_t"]`) take the tag written on their own line.
- **Constants that live only in a build123d script** (the lug radius 6.5, the coupler's slot width 1.4 ...) are **read from that script** when the mirror runs. Fusion's Python has no build123d, so it can't import the script, but it can evaluate its plain number lines (and plain-math functions, such as the coupler's `ring_centre()`). Such a parameter has the tag `[CAD]`.
- A value the source **computes** (for example `PIN_Z = FLOOR_T + LOOP_T + LOOP_GAP + PIN_D / 2`) is written as a Fusion expression, so the relation shows in Fusion, and it is **checked against the source's own value**. If someone changes the formula in build123d, the run stops and says which parameter to fix.
- **The list of steps is checked too.** For the knuckle block, the run stops if `block_tools()` gains or loses a cut. For the coupler, the run stops if any of its build functions (`make_coupler`, `make_tab`, `tab_outline`, `td_rod`, `td_edges`) changes at all: a new cut, another choice of edges, or a changed number written inside the function. The mirror keeps a short "fingerprint" of each function (the steps it calls and the numbers written in it, in order).
- A few small sizes sit inline in the build123d functions (a cut's 0.01 mm run-out, the tab's 0.3 mm chamfers). They are copied by hand as `[CAD]` parameters, each with a comment naming where it comes from; the fingerprint check stops the run if any of them changes in the source.
- A rule the source uses to place something becomes a sketch dimension where it can. The tab's ring hole sits where `ring_centre()` puts it: 0.8 mm of wall from the pin bore. In Fusion, the ring's centre is dimensioned 4.05 mm (`RING_TO_BORE`) from the bore's end point, so the rule shows in the sketch, and the run checks the result against the source's position.

### Shared code
| File | What |
|---|---|
| `_mirror.py` | Helpers every mirror uses: reading the build123d constants, `[CAD]` parameters and their checks, the step-list checks, Fusion folders (Odinv1/real_history/<cad folder>), build + save + close, the cold check, `measure()` (Fusion's own volume, box, round faces, STEP export), `shots()` (pictures), teardrop holes, rectangles dimensioned from the origin, edges found by position, chamfers. |
| `mirror_all.py` | Re-runs every mirror, or a named list, with the cold check, and prints one line per design. Add each new mirror to its `MIRRORS` list. |
| `compare_step.py` | The comparison with the real STEP (runs in build123d, see below). |
| `../simple_hand/fusion/_common.py` | The study hand's helpers (parameters, constrained sketches, extrudes, groups, saving, report), used as they are. |

## How to re-run
Fusion running with no documents open. Paste this loader into the connector (`mcp__fusion__fusion_mcp_execute`, featureType `script`), changing only the call in `run`:

```python
import sys, importlib
for P in (r'c:\Users\Ahaan\OdinV1\OdinV1\study\simple_hand\fusion', r'c:\Users\Ahaan\OdinV1\OdinV1\study\real_history'):
    if P not in sys.path:
        sys.path.insert(0, P)
import _common, _mirror                    # shared helpers first
importlib.reload(_common); importlib.reload(_mirror)
import mirror_all
importlib.reload(mirror_all)

def run(_context: str):
    mirror_all.run(["coupler_v2"])         # or run() for every mirror, or ["coupler_v2/tab", "knuckle_block_v1"]
```

`mirror_all.run()` rebuilds every design (about 30 s for the four), saves a new version of each, reopens each one cold, checks it again, and closes everything. It prints one line per design: timeline items, groups, parameters, Fusion's volume and seconds.

If a run stops with "the build123d source changed", "cuts changed" or "<function>() changed", the real part was edited: update the matching parameter expression or feature in the mirror, then (for a fingerprint) paste the new fingerprint the message prints into the mirror's `FINGERPRINTS`.

### How to check a mirror against the real part
1. Export the Fusion design to STEP (a second loader call):
   ```python
   def run(_context: str):
       m = mirror_all.module("coupler_v2")
       m.open_saved("coupler")
       _mirror.measure(r"<temp folder>\fusion_coupler.step")   # prints Fusion's own volume, box, round faces
       _mirror.close_all()
   ```
   `m.shots("coupler")` retakes the pictures (before `close_all()`).
2. Compare in build123d, from the repo root (≈ 15–20 s):
   `uv run --no-project --python 3.12 --with build123d python study/real_history/compare_step.py cad/coupler_v2/export/coupler.step <temp folder>/fusion_coupler.step`
   It prints the volumes, boxes, the material found in only one of the two, every round face (cylinder, cone, torus) matched by axis and size, plane sections, the largest surface distance and where it is, and a PASS/FAIL summary against the acceptance rules. `--planes auto` (the default) cuts 5 sections across the box on each axis plus two through the axis of every round face; `--planes knuckle` gives the knuckle block's 17 planes; `--planes x=0,y=-23,z=4.5` takes your own.

Keep temporary STEP files out of `cad/` (use a temp folder or a `scratch/` folder, which git ignores).

## Knuckle block (`knuckle_block_v1`)
Design `knuckle_block` in Odinv1 / real_history / knuckle_block_v1. Frame of `cad/knuckle_block_v1/export/knuckle_block.step`: the MCP pin is the X axis through the origin, the finger points +Y and the back of the hand is +Z. Fusion is Y-up, so in the **Front** view you look at the block's back with the finger pointing up. Every cut of the build123d part (`block_tools()` in `cad/knuckle_block_v1/knuckle_block_v1.py`) is one Fusion feature.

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

| Check | Real (build123d) | Fusion mirror | Difference |
|---|---|---|---|
| Volume, Fusion's own | 10 549.321 mm³ (OCC) | 10 549.322 mm³ | +0.001 mm³ |
| Volume, OCC on the Fusion STEP | 10 549.321 mm³ | 10 549.322 mm³ | +0.001 mm³ |
| Material in only one part (Booleans) | | | 0.0000 mm³ only in real; 0.0013 mm³ only in Fusion (at the anchor seat lip) |
| Bounding box | x ±9.600, y −28.000..6.500, z −15.100..10.900 | same | 0.000 |
| 16 cylinder and cone faces (dowel hole, lug circles, insert holes, socket, liner bore, channel, wire tunnel and cross hole, anchor pilot, seat and drill point) | | | 0.0000 axis and size |
| 17 plane sections (x 0, 3, 6.5, −6; y −23, −22, −18.2, −12, −9, −2, 3; z −7.5, −9, 0, 4.5, 6.5, 9) | | | largest 0.0004 mm² |
| Surface distance (points on every edge, to the other part's faces) | | | **largest 0.010 mm**, real → Fusion, at the anchor seat (1.833, −19.487, 5.660); 0.000 the other way |
| Faces | 65 | 63 | the 2 faces of the lip below |

**Largest deviation: 0.010 mm, at the anchor's seat.** In build123d the anchor's cones are made 0.01 mm bigger than the cylinders they meet, so the cuts overlap cleanly. That leaves a 0.01 mm lip where the seat cone meets the straight bore above it. The mirror draws the exact section without the 0.01, so the lip isn't there. Nothing else differs. (The volume check "equal to 3 decimals" reads 10 549.321 against 10 549.322 because of this lip.)

What was hard through the API, and what wasn't:
- **Teardrop holes** (6 of them): one arc + three lines, held by 2 tangencies, 2 × 45° angles, the radius and the cap's distance from the centre. Three teardrops drawn inside each other in one sketch (socket, liner, channel) make ring-shaped regions; picking the right ones needs a small filter by the radius of each region's outer arc.
- **A unitless parameter** (`TD_CAP = 1.15`) can't be read as a length. Read it with unit `""`.
- **The countersunk anchor** (seat cone, straight bore, pilot, drill point) became one revolve of a fully dimensioned half-section. Fusion's Hole feature offers a counterbore or a countersink. I don't think it can make both in one hole (not checked), and the revolve was simpler anyway.

## Coupler (`coupler_v2`)
Three designs in Odinv1 / real_history / coupler_v2, each in the frame of its STEP in `cad/coupler_v2/export/`: the pin axis is the X axis through the origin, the tendon line is Y (+Y = hand side), +Z = the side the slot opens toward; the tab sits on −X. In the **Front** view you look down into the slot.
- `coupler`: the body for the digits with a pull tab (`make_coupler(-1)`, `coupler.step`): near wall Ø2.0 snug (the tab's side), far wall Ø2.2 running.
- `coupler_index`: index's body (`make_coupler(+1, plain=True)`, `coupler_index.step`): both walls Ø2.0 for the flush pin that a 1.5 mm hex key pushes out. The body is symmetric, so the source's mirror image is the same shape.
- `tab`: the printed pull tab (`make_tab(-1)`, `tab.step`).

| Group (timeline) | `coupler` | `coupler_index` | Features |
|---|---|---|---|
| Body: 4 × 5 block, upright corners R0.8, bottom edges chamfered 0.4, top edges R0.4 | 5 | 5 | plan sketch, extrude, fillet, chamfer (8 edges), fillet (8 edges) |
| Bottom bevels: 45° × 1.3 along both bottom long edges | 2 | 2 | end-view sketch with two triangles, cut |
| Loop slot: 1.4 wide, open on top, lips chamfered 0.2 | 3 | 3 | sketch, cut, chamfer (tangent chain) |
| Pin holes: teardrops, roof up (the body prints standing) | 4 | 3 | `coupler`: one teardrop sketch per hole (Ø2.0, Ø2.2) + 2 cuts; `coupler_index`: one Ø2.0 sketch, 2 cuts |
| **Total** | **14 items (5 sketches + 9 features), 29 parameters** | **13 items (4 sketches + 9 features), 28 parameters** | |

| Group (timeline) | `tab` | Features |
|---|---|---|
| Plate: the outline round the pin boss and the ring (hull), 3.6 thick, edges chamfered 0.3 | 4 | one sketch (2 boss lines, 2 tangent lines, the ring's arc, the ring hole), symmetric extrude, bed-side chamfer, top chamfer |
| Holes: the ring hole Ø4.5 and the pin bore (teardrop, roof up; the pin bottoms in it) | 3 | cut (the ring circle of the first sketch), bore sketch, cut |
| **Total** | **7 items (2 sketches + 5 features), 20 parameters** | |

All sketches are fully constrained. Comparison with the real STEPs (`compare_step.py`, `--planes auto`):

| Check | `coupler` | `coupler_index` | `tab` |
|---|---|---|---|
| Volume, Fusion's own / OCC on the real STEP | 47.2187 / 47.2187 mm³ | 48.0118 / 48.012 mm³ | 92.3656 / 92.3656 mm³ |
| Volume, OCC on the Fusion STEP | 47.219 (diff 0.0000) | 48.012 (diff 0.0000) | 92.366 (diff 0.0000) |
| Material in only one part | 0.0000 / 0.0000 mm³ | 0.0000 / 0.0000 mm³ | 0.0000 / 0.0000 mm³ |
| Bounding box | x ±2.000, y ±2.500, z −2.870..1.950: identical | identical | x −8.780..−2.000, y −1.800..7.000, z ±1.800: identical |
| Faces | 46 / 46 | 46 / 46 | 23 / 23 |
| Round faces (cylinders, cones, tori) | 20 of 20 matched, 0.0000 axis and size | 20 of 20, 0.0000 | 5 of 5, 0.0000 |
| Plane sections | 23, all 0.0000 mm² | 23, all 0.0000 mm² | 18, all 0.0000 mm² |
| **Largest surface distance** | **0.0000 mm** | **0.0000 mm** | **0.0000 mm** |

**Nothing differs**: the hull outline, the small fillets and chamfers, the bevels and the teardrop holes all came out identical on the first build.

What was hard through the API, and what wasn't:
- **The tab's hull** (build123d's `make_hull` of a rectangle and a circle) is two of the rectangle's edges, two straight lines that just touch the ring, and the ring's arc. The script works out which corners lie on the outline and stops if that ever changes (for example if the ring moved so that another corner sticks out).
- **Fillets and chamfers on chosen edges** are found by position (for example "the 8 edges in the plane of the top face" or "the 2 straight edges along Y at the top of the slot"). The script stops if it doesn't find exactly the expected number.
- **The slot's lip chamfer** in build123d runs on round the end fillets and down the slot's end edges, because they form a smooth chain with the lip. A Fusion chamfer with "tangent chain" on does exactly the same.
- **Fusion's STEP export writes the four corner tori as B-spline surfaces** (in Fusion they are true tori). `compare_step.py` matches such a face by its area and centre and measures the distance between the two faces instead (0.0000 here).
- **Two teardrops with their flat caps on one line** (the coupler's Ø2.0 and Ø2.2 holes both end 1.15 above the pin axis) would overlap in one sketch, so each hole has its own sketch.

## Recommendation for the other real parts
Keep build123d as the source of truth and mirror a part in Fusion once it has stopped changing, with a script like these that is re-run after each change. The alternatives were: (a) don't mirror (plain solids, no history), or (c) move a part's source of truth to Fusion. Option (c) would cut the part out of every check that imports the build123d part (walls, motion grid, interface tables, socket bearing) and out of the exports, parts list and documents, which is how errors slip in.

| | (a) Don't mirror | (b) Mirror script per part, re-run after each change, build123d stays the source | (c) Move a part's source of truth to Fusion |
|---|---|---|---|
| History in Fusion | none (plain solids as now) | yes, readable, but a hand edit in Fusion is lost at the next re-run | yes, and editable |
| Checks | unchanged | unchanged (they still run on build123d) | lost or rewritten for Fusion |
| Drift risk | none | low: the mirror reads the build123d constants, stops on a changed formula or step list, and `compare_step.py` shows any difference | high for everything that still reads the old script |
| Cost | 0 | script per part + about 1 min per re-run | rewrite of every check that uses the part |

Remaining parts, in order (estimates, not measurements):

| Part | build123d script | Hard features | Estimated effort |
|---|---|---|---|
| Index knuckle block (`palm_frame_v1`'s variant) | (in palm_frame_v1) | a variant of the knuckle block: M2 second screw, the thumb's seat cut | 15–30 min |
| finger_v2 (proximal + distal) | 586 lines | tip outline (arcs), 13 teardrops, ~11 chamfers on chosen edges, countersunk clamps | 45–90 min |
| thumb_v1 (module halves, carrier, pulley, links) | 1177 lines | tilted frames from `thumb_frame()`, many small parts | 2–3 h |
| battery_cradle_v1, stand_plate_v1 | | mostly flat faces and holes | 30–60 min |
| forearm_wrist_v1 (collar, lid) | 1197 lines | about 20 lofts, sweeps, chamfers | 3–5 h; exact matching of lofts is uncertain |
| palm_frame_v1 | 1485 lines | 5 lofts, 5 swept tunnels with R25 bends, hulls | 3–5 h; same uncertainty |

The palm frame and forearm could cost more if Fusion's lofts don't follow build123d's exactly. The way to find out is to mirror one loft first and compare its sections before doing the rest.

## Pictures
| Design | Iso | Front | Right | One more |
|---|---|---|---|---|
| knuckle_block | ![iso](renders/knuckle_block_iso.png) | ![front](renders/knuckle_block_front.png) | ![right](renders/knuckle_block_right.png) | ![rear face and palm side](renders/knuckle_block_iso_bottom.png) (rear face and palm side) |
| coupler | ![iso](renders/coupler_iso.png) | ![front](renders/coupler_front.png) | ![right](renders/coupler_right.png) | ![bottom bevels](renders/coupler_iso_bottom.png) (bottom bevels) |
| coupler_index | ![iso](renders/coupler_index_iso.png) | ![front](renders/coupler_index_front.png) | ![right](renders/coupler_index_right.png) | ![bottom bevels](renders/coupler_index_iso_bottom.png) (bottom bevels) |
| tab | ![iso](renders/tab_iso.png) | ![front](renders/tab_front.png) (the outline) | ![right](renders/tab_right.png) (the pin bore) | ![top](renders/tab_top.png) |

## Files
| File | What |
|---|---|
| `_mirror.py` | Shared mirror helpers (see "Shared code"). |
| `mirror_all.py` | Re-runs every mirror or a named list, with the cold check: `run(names=None, cold=True)`. |
| `compare_step.py` | Comparison of any real STEP with a Fusion STEP (runs in build123d). |
| `knuckle_block_v1/knuckle_block_v1.py` | Mirror of `cad/knuckle_block_v1`: design `knuckle_block`. `build()`, `open_saved()`, `shots()`. |
| `coupler_v2/coupler_v2.py` | Mirror of `cad/coupler_v2`: designs `coupler`, `coupler_index`, `tab`. `build(name)`, `open_saved(name)`, `shots(name)`. |
| `renders/` | The pictures above, `<design>_<view>.png`. |
