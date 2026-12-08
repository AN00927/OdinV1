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
| Index knuckle block (`palm_frame_v1`) | `palm_frame_v1/knuckle_block_index` | 46 items (18 sketches + 28 features) in 14 groups | 112 | **0.010 mm**, the same anchor-seat lip as the knuckle block; the thumb's cut itself: 0.000 mm | 21 s | the M2 and M3 screws, the insert (bought) |
| Finger, proximal link (`finger_v2`) | `finger_v2/proximal` | 34 items (14 sketches + 20 features) in 8 groups | 93 | **0.000 mm** (identical) | 12 s | MCP and PIP steel pins, 2 PTFE liners, the M2 clamp screw (bought) |
| Finger, distal link (`finger_v2`) | `finger_v2/distal` | 32 items (13 sketches + 19 features) in 7 groups | 94 | **0.002 mm**, on the rim of the sensor pocket (see below) | 10 s | PIP pin, PTFE liner, the M2 clamp screw, the force sensor (bought) |
| Thumb, proximal link (`thumb_v1`) | `thumb_v1/thumb_proximal` | 48 items (20 sketches + 28 features) in 11 groups | 119 | **0.000 mm** (identical) | 17 s | MCP and PIP steel pins, 2 PTFE liners, 2 M2 clamp screws, the IP set screw (bought) |
| Thumb, distal link (`thumb_v1`) | `thumb_v1/thumb_distal` | 35 items (14 sketches + 21 features) in 8 groups | 98 | **0.002 mm**, on the rim of the sensor pocket (same as the finger's distal) | 11 s | PIP pin, PTFE liner, the M2 clamp screw, the force sensor (bought) |
| Thumb, MCP pulley (`thumb_v1`) | `thumb_v1/thumb_pulley` | 4 items (2 sketches + 2 features) in 2 groups | 10 | **0.000 mm** (identical) | 4 s | the MCP steel pin it turns on (bought) |
| Thumb carrier: hub and MCP fork (`thumb_v1`) | `thumb_v1/carrier` | 40 items (17 sketches + 23 features) in 12 groups | 89 | **0.001 mm**, on an edge of the tilted hub (how Fusion's STEP writes that edge; see below) | 26 s | the MCP pin, 2 Ø2 dowels, the PTFE liner (bought) |
| Thumb carrier: spigot piece (`thumb_v1`) | `thumb_v1/carrier_spigot` | 29 items (12 sketches + 17 features) in 9 groups | 78 | **0.000 mm** (identical) | 15 s | the magnet, 2 Ø2 dowels, the PTFE liner (bought) |
| Thenar module, half A (`thumb_v1`) | `thumb_v1/thenar_module_a` | 64 items (23 sketches + 41 features) in 15 groups | 163 | **0.001 mm**, where the free tendon's hole meets idler 1's roof cones (see below) | 50 s | 683ZZ bearing, Ø3 axle, Ø2 peg and lock pin, M2 join screws, M3 stop screw and nut, M3 mount screws, ball plunger, Hall sensor (bought) |
| Thenar module, half B (`thumb_v1`) | `thumb_v1/thenar_module_b` | 64 items (23 sketches + 41 features) in 15 groups | 163 | **0.001 mm**, the same edge | 50 s | as half A |
| Battery cradle (`battery_cradle_v1`) | `battery_cradle_v1/cradle` | 45 items (19 sketches + 26 features) in 13 groups | 90 | **0.000 mm** (identical) | 33 s | the two 18650 cells, the four plate contacts (2 spring, 2 button), wires, pull ribbons, thermistor (bought) |
| Stand plate (`stand_plate_v1`) | `stand_plate_v1/stand_plate` | 10 items (3 sketches + 7 features) in 3 groups | 15 | **0.000 mm** (identical) | 8 s | the four M4 flat-head screws (bought) |
| Forearm wrist collar (`forearm_wrist_v1`) | `forearm_wrist_v1/collar` | 95 items (37 sketches + 58 features) in 18 groups | 172 | **0.002 mm**, on the elephant-foot chamfer's back edge (see below); the engraved letters: 0.000 mm | 66 s | the 4 wrist screws and washers, 2 dowels, 4 joint screws and 2 lid screws, the inserts, the sheaths, the couplers, the connector board (bought or other parts) |
| Forearm wrist lid (`forearm_wrist_v1`) | `forearm_wrist_v1/lid` | 38 items (16 sketches + 22 features) in 8 groups | 68 | **0.000 mm** (identical) | 19 s | the 2 M3 × 8 countersunk lid screws, the 2 M2 board screws, the mode switch, the LED, the switch board (bought parts) |
| Palm frame, **in progress: shell, tunnels, free tendon, wire gallery** (`palm_frame_v1`) | `palm_frame_v1/frame` | 166 items (58 sketches + 108 features) in 18 groups | 127 | **0.003 mm**, on the elephant-foot chamfer's back edge; the tunnels and the wire gallery: 0.000 mm (compared with a build123d build of the same partial frame, not yet with `frame.step`) | 90 s | the 4 wrist inserts, 2 dowels, the M3 and M2 block screws, the PTFE sheaths (bought); the thumb seat and cuts are not built yet (job 7d) |

Every design passed the **cold check**: with every other document closed, it was reopened from the cloud and its timeline was healthy and every sketch fully constrained.

**The thenar module halves' volume:** Fusion's own figure is 0.003 mm³ (half A) and 0.008 mm³ (half B) off the real part's. The same kind of measurement noise as the carrier's, and larger on this part: the same half reads 3583.563 mm³ at low, medium and high accuracy and 3583.597 at very high, and the last Move alone shifts half B's figure by 0.027 mm³. The Booleans find nothing in either direction (see "Thenar module").

**The collar's volume:** Fusion's own figure is 25 194.267 mm³. build123d's usual figure for the real part is 25 196.404, but that number is itself 2.2 mm³ off: measured with OCC's precise setting, the real part is 25 194.161 mm³ (a mesh of it gives 25 194.20). Fusion's figure is 0.106 mm³ above that, and Fusion's figure for the same part moves by 0.10 mm³ when the part is only turned (a rigid Move). So the gap is measurement, not shape: see "Forearm wrist collar".

**The lid's volume:** Fusion's own figure is 10 874.651 mm³, and it equals the real part's volume as OCC reads it with its precise setting (10 874.6508) to 3 decimals; after every single feature Fusion's figure equals the real script's precise figure to 0.00001 mm³. build123d's usual figure for the lid (10 874.628 as read from the STEP, 10 874.6315 as built) is the one that is 0.02 mm³ off, the same OCC integration problem as on the collar. See "Forearm wrist lid".

**The two carrier pieces' volume:** Fusion's own volume figure of the finished designs is 0.003–0.004 mm³ off the real part's (see "Thumb carrier"). This is accepted as measurement noise, not a difference in shape. Fusion's figure moves by that much when the body is only moved (no shape change), and on the spigot piece it changes by up to 0.02 mm³ with Fusion's calculation-accuracy setting (low 729.438, high 729.416, very high 729.424 mm³). Every shape check (Booleans, round faces, sections, surface distance) says the parts are the same.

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
- **Hand frame:** the coordinate system of the whole hand in `params/`: +X toward the little finger, +Y toward the fingertips, +Z the back of the hand; the thumb is on the −X side.
- **Countersink / edge break:** a cone-shaped dish round the mouth of a screw hole so a flat-head screw sits flush / a small 45° bevel on an edge (what a machinist does by hand when deburring).
- **Hole feature:** Fusion's own drilling step (diameter, depth, a countersink if wanted) placed on sketch points; it makes the same surfaces as cutting with a cylinder and a cone.
- **Polarity mark:** the + and - moulded or engraved into the battery cradle so a cell goes in the right way round.
- **Move (free move):** the Fusion feature that moves a body, here by a fixed rotation and shift. The thumb's links are drawn upright on their own pin and then moved into the hand frame by one Move.
- **Wall pad:** a thickening on the inside of a wall under a countersunk screw, so enough plastic is left under the cone (1.0 mm on the wrist lid and collar).
- **Board rail:** a small block under the lid's roof that carries the switch board; the board's two screws go into the rails.
- **Pipe (sweep):** a solid made by sliding a circle along a path, always square to it. Along a straight line it makes a cylinder; along an arc it makes a **torus** (a doughnut-shaped surface). The palm frame's sheath tunnels are pipes cut out of the frame.
- **Tangent join (G1):** two pieces of a path that meet heading the same way, with no corner. The tunnels' paths are made only of such joins.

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
| `_mirror.py` | Helpers every mirror uses: reading the build123d constants, `[CAD]` parameters and their checks (lengths, angles in degrees, plain numbers), the step-list checks (`check_keys`, `check_fingerprint`, and the stricter `check_sources`: a short hash of a function's or assignment's code, so a renamed value counts as a change too), Fusion folders (Odinv1/real_history/<cad folder>), build + save + close, the cold check, `measure()` (Fusion's own volume, box, round faces, STEP export), `shots()` and `shot_from()` (pictures from a standard view or from any direction), teardrop holes, rectangles dimensioned from the origin, edges found by position, chamfers, `combine()` (join or cut whole bodies, for a part the source builds from separate pieces), `plane_on_path()` and `teardrop_local()` (a plane square to a tilted line, and a teardrop hole drawn on it), `place_points()` and `polygon()` (points and closed polygons placed from expressions: each coordinate is dimensioned once and a repeated coordinate is aligned with the first, because Fusion refuses a second dimension for it). |
| `mirror_all.py` | Re-runs every mirror, or a named list, with the cold check, and prints one line per design. Add each new mirror to its `MIRRORS` list. |
| `compare_step.py` | The comparison with the real STEP (runs in build123d, see below). A real face that the STEP writes as two pieces of one surface is matched to the one Fusion face of that surface, even when another unused Fusion face of the same kind exists (the thumb proximal's clamp seat cone needed this). If the plain Boolean fails (on the carrier it returned the whole part), it retries with a tiny tolerance (OCC's "fuzzy" option, 0.000001 to 0.0001 mm) and says which one worked. It prints OCC's volume twice: the default reading, which is off by a few mm³ on lofted parts, and a precise one (information line in the summary). Two options for the palm frame: `--skip-booleans` (there the whole-part Boolean returns a broken shape and the fuzzy retry crashes the program; check it box-wise instead) and `--robust-deviation` (an extra surface-distance line that also projects each point onto the nearby faces and keeps a projection that lands inside the face: OCC's own point-to-face distance once reported 0.13 mm for a point that was 0.00003 mm from a small torus face). |
| `thumb_v1/thumb_frame.py` | The thumb's frames and the moves into the hand frame (see "Thumb links"), used by every `thumb_v1` mirror. |
| `thumb_v1/thumb_carrier.py` | Besides the carrier mirror: `SwingFrame` (the swing axis drawn as locked points in any frame, with a plane square to it and a plane through it), `knuckle0()` (the tendon's G0, the pulley's tangent point and the turn at G0, ported from `tendon_routes.py` as plain maths), `hub_surface_y()`, and the sketch helpers the module mirror uses too (`_teardrop_toward`, `_polar`, `_lines`, `_inline`, `_computed`, `_place_group`). |
| `thumb_v1/thumb_module.py` | Besides the module mirror: `route()` (the thumb sheath's route, `tendon_routes.thumb_route()`, ported as plain maths; the palm frame's mirror builds its thumb tunnel on it, with `_dir`, `_arc_chord` and `_solve3`) and `module_values()` (the split plane's angle and idler 1's centre in the swing-axis frame), both also run in plain Python; `axial_plane()` (a plane through the swing axis at a parameter angle) and `_ang()` (an angle dimension that accepts whichever of the angle's forms the drawing measures). |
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

`mirror_all.run()` rebuilds every design (about 470 s for all eighteen, with the cold check), saves a new version of each, reopens each one cold, checks it again, and closes everything. It prints one line per design: timeline items, groups, parameters, Fusion's volume and seconds. A single connector call of that length timed out (the script did finish), so run the whole set in four calls of up to four designs: `run(["knuckle_block_v1", "coupler_v2"])`, `run(["palm_frame_v1", "finger_v2"])`, `run(["thumb_v1/thumb_proximal", "thumb_v1/thumb_distal", "thumb_v1/thumb_pulley"])` and `run(["thumb_v1/carrier", "thumb_v1/carrier_spigot"])` (about 43 s, 59 s, 48 s and 60 s). The two thenar module halves take about 50 s each without the cold check: run each in its own call with `cold=False`, then its cold check in another call (see "Thenar module"). The battery cradle and the stand plate fit in one call, `run(["battery_cradle_v1", "stand_plate_v1"])` (about 50 s); the first call that creates a new design can fail at the cold check's reopen ("Missing key for PIMOpenWorkflowTracker"): run `_mirror.cold_check(folder, name)` alone afterwards. The forearm collar takes about 74 s with its cold check, past the connector's limit (the script finishes): wait until Fusion is idle before the next call. The palm frame (in progress, with the wire gallery) takes about 90 s without the cold check, past the connector's limit: run `run(["palm_frame_v1/frame"], cold=False)` (the script finishes and saves), wait until Fusion is idle, then `_mirror.cold_check("palm_frame_v1", "frame")` in a second call (about 5 s). The forearm lid takes about 25 s with its cold check and fits in one call (`run(["forearm_wrist_v1/lid"])`); `run(["forearm_wrist_v1"])` builds both, so run the collar alone with `cold=False` and its cold check in a second call. Wait for each call to return before sending the next. Fusion once stopped responding for several minutes during a save in the third call (the window was not responding; I think a cloud save hung, which I didn't confirm); after a connector timeout, wait a minute and send a small read-only query before anything else.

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
   It prints the volumes, boxes, the material found in only one of the two, every round face (cylinder, cone, torus) matched by axis and size (a surface that the real STEP cuts into two faces and Fusion keeps as one is matched to that one face and said so), plane sections, the largest surface distance and where it is, and a PASS/FAIL summary against the acceptance rules. `--planes auto` (the default) cuts 5 sections across the box on each axis plus two through the axis of every round face; `--planes knuckle` gives the knuckle block's 17 planes; `--planes x=0,y=-23,z=4.5` takes your own.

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
| Material in only one part (Booleans) | | | **0.0000 / 0.0000 mm³** for the whole part; also cut into 61 boxes outside the letters' boxes, 0.00000 / 0.00000 mm³ in every box (one box by the middle tendon hole hangs OCC and was checked as two halves) |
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

## Index knuckle block (`palm_frame_v1`)
Design `knuckle_block_index` in Odinv1 / real_history / palm_frame_v1, in the frame of `cad/palm_frame_v1/export/knuckle_block_index.step` (the same frame as the knuckle block). It is the block on the index finger. The build123d part (`index_block()` in `cad/palm_frame_v1/palm_frame_v1.py`) is the knuckle block with three changes:
1. **No thumb-side insert hole** (`insert_0`): the thumb's clearance cut would open into it. The mirror re-uses the knuckle block mirror's own builder with that hole left out (`make(skip={"insert_0"})`), so the knuckle block's cuts are written only once.
2. **A second screw**, an M2 from the palm side: a Ø1.6 pilot 6 mm deep with a 118° drill point (one revolve of a half section).
3. **The thumb's clearance cut.** The palm frame (`palm_layout_v0.thumb_clearance_cut()`) leaves room for the thumb's carrier as it swings from the opposed stop (set 2° low) to the lateral stop, and for the thumb's first link bending 0–60°. All of it is grown by 0.6 mm (`ENVELOPE_GROW`). The source cuts the swing in 27 equal steps. The index block's thumb-side palm corner sits inside that room, so the same cut takes a scalloped bite out of it (85.7 mm³; see the `thumb_cut` picture).

**How the thumb's cut is built.** The thumb turns about a tilted swing axis. At any swing angle, the carrier (and the fork on its end) is the first step's carrier turned about that axis. So the mirror draws the carrier once, at the first step, and copies it round the axis with a **circular pattern**: 27 copies over the whole swing, the same count and angles as the source (`SWING_STEPS + 1` copies over `SWING_SPAN`, both parameters). The flexion sweep is drawn once too, then patterned to the other three swing angles. Each piece is a separate "tool" body, and one **Combine** cuts them all from the block.
- The **tilted frame** comes from params' `thumb_frame()`: one sketch of locked points (the swing axis, and the fork's centre and directions at the first step), as in the study hand's thumb. Fusion can't dimension points that lie off a sketch plane, so the script computes these when it runs. Every sketch on the tilted planes is dimensioned from them: radii, the knuckle box's corners as distances from the fork's lines, the 60° bend as an angle.
- **Which pieces touch the block** (checked in build123d): the hub, the fork lugs at swing steps 1–19, the sector disc at steps 11–27, the knuckle box at steps 1–4, and the flexion sweep at all four angles. Every step's carrier touches somewhere, so the whole pattern is needed. The **service-loop room** (`service_loop()`) is 2.4 mm clear of the block and cuts nothing today. It is built anyway, so the cut stays the source's own if params change.
- The run stops if any of the 26 source functions and frame lines it follows changes (`check_sources`), or if a computed value (the swing's first angle, span and step count, every grown size) differs from the source's own.

| Group (timeline) | Items | Features |
|---|---|---|
| Knuckle block groups 1–7 (as the knuckle block) | 24 | the knuckle block mirror's own builder |
| Shelf screw: 1 × M3 insert hole (no `insert_0`) | 2 | sketch, cut |
| Second screw: M2 pilot, 118° drill point | 3 | plane, half-section sketch, revolve cut |
| Thumb frame: swing axis and the fork at the first swing step (locked points) | 4 | sketch, axis, plane square to the swing axis, fork plane |
| Carrier hub clearance (Ø17.2 on the swing axis) | 2 | sketch, extrude (tool) |
| Service-loop room (cuts nothing today) | 2 | sketch, extrude (tool) |
| Carrier: lugs, sector disc, knuckle box, turned stop to stop in 27 steps | 4 | sketch, 2 extrudes (tools), circular pattern |
| Knuckle flexion 0–60° at −2°, 0, +2° and the lateral stop | 4 | sketch (2 boxes + 4 arcs), extrude (tool), 2 circular patterns |
| Thumb clearance cut (one feature, outside a group) | 1 | combine: cuts all 60 tools from the block |

**46 timeline items (18 sketches + 28 features) in 14 groups, all 18 sketches fully constrained, 112 user parameters.**

| Check | Real (build123d) | Fusion mirror | Difference |
|---|---|---|---|
| Volume, Fusion's own | 10 520.259 mm³ (OCC) | 10 520.261 mm³ | +0.0013 mm³ (the anchor lip) |
| Volume, OCC on the Fusion STEP | 10 520.259 mm³ | 10 520.232 mm³ | −0.027 mm³: a wrong reading, see below |
| Material in only one part (Booleans) | | | 0.0000 mm³ only in real; 0.0013 mm³ only in Fusion (anchor seat lip) |
| Bounding box | x ±9.600, y −28.000..6.500, z −15.100..10.900 | same | 0.000 |
| 33 cylinder and cone faces (the knuckle block's, the M2 pilot and its 59° cone, 17 tilted lug faces R7.1 from 13 swing steps) | | | 0.0000 axis and size |
| 50 plane sections (5 per axis + 2 through each round face's axis) | | | largest 0.0014 mm² |
| Surface distance | | | **largest 0.010 mm**, real → Fusion, at the anchor seat (1.833, −19.487, 5.660); 0.000 the other way |
| Faces | 103 | 101 | the 2 faces of the anchor lip |

**Largest deviation: 0.010 mm, at the anchor seat**, the same lip as the knuckle block (see above). The thumb's cut matches exactly. OCC's volume of Fusion's STEP reads 0.027 mm³ low, but that figure is wrong: the Booleans find only the 0.0013 mm³ lip, and volumes from a fine mesh of the two files (tolerance 0.0005 mm) agree to 0.001 mm³ (10 520.2701 and 10 520.2712). The brief warned that OCC's volumes of Fusion's STEP files can be off. For the same reason, the section areas near the tilted lug faces differ by up to 0.0011 mm², while the area found in only one part there is 0.0002 mm².

What was hard through the API, and what wasn't:
- **Circular patterns of bodies** take their count and angle as expressions (`SWING_STEPS + 1`, with `ceil()`) and spread the copies over the angle with both ends included, as `swing_phis()` does. The script checks that the last copy's lug lies on the lateral stop's MCP pin, so the pattern turns the right way.
- **Combine with a tool that misses the block** (the service-loop room) stays healthy in Fusion: no warning.
- **A construction axis through two sketch points** needs `setByTwoPoints`. `setByLine` takes only a math line, which a parametric design can't use.
- **Sketches on tilted planes**: lines are drawn without automatic horizontal/vertical constraints. Those could over-constrain a sketch if a line happened to lie along the sketch's own axes. Each corner arc of the flexion sweep starts on the box's corner and ends on the turned box's edge (not on its corner), which avoids one redundant constraint.

## Finger links (`finger_v2`)
Two designs in Odinv1 / real_history / finger_v2, each in the frame of its STEP in `cad/finger_v2/export/`: **`proximal`** has the MCP pin as the X axis through the origin, **`distal`** has the PIP pin as the X axis through the origin (each link in its own pin frame, as exported). The finger points +Y and +Z is the back of the finger. In the **Front** view you look at the back of the finger (cord lanes and clamps); in **Right** you look at the side (pin holes, the heel stops, the flexion relief); **Back** shows the palm side.

Each feature is named after the build123d step it follows: `link_box`, `lug_end`, `tongue`, the keys of `proximal_tools()` and `distal_tools()` (`pip_slot`, `mcp_pin`, `channel`, `liner_mcp`, `relief`, `anchor_hole`, `knot_pocket`, `pad_pocket` ...) and the cord cuts (`mcp_lane`, `heel_groove`, `pip_lane`, `clamp`, `lane`).

| Group (timeline) | `proximal` | Features |
|---|---|---|
| Link body: 15.2 square section, palm edges R2, back edges chamfered 1 | 4 | section sketch, extrude along Y, fillet (2 edges), chamfer (2 edges) |
| Fork lug at the PIP: round, 45° up to the back, back edges chamfered | 4 | outline sketch, extrude as its own body, chamfer, join to the body |
| PIP fork slot | 2 | sketch, cut |
| MCP tongue with the heel stop behind the pin | 2 | outline sketch (arc, heel, 45° chamfer), join |
| Pin holes: two teardrops, roof toward the palm | 4 | 2 × (sketch, cut) |
| Tendon channel and two liner bores along a line that rises 5.7° | 8 | line sketch, plane square to it at each end, teardrop sketches on those planes, 3 cuts |
| Flexion relief under the PIP | 2 | sketch, cut |
| Return cord: MCP lane, heel groove, PIP lane, M2 countersunk clamp | 8 | 3 × (sketch, cut), clamp half-section sketch + revolve |
| **Total** | **34 items (14 sketches + 20 features), 93 parameters** | |

| Group (timeline) | `distal` | Features |
|---|---|---|
| Middle section: 14 square, palm edges R2, back edges chamfered 1 | 4 | as the proximal's body |
| Fingertip: curled 20° palm-ward about the crease, R4.5 rounded end, 45° back bevel | 5 | outline sketch, extrude as its own body, chamfer (4 edges), fillet (8 edges), join |
| PIP tongue with the heel stop | 2 | outline sketch, join |
| PIP pin hole (teardrop) | 2 | sketch, cut |
| Tendon: channel and liner bore (teardrops), anchor hole, knot pocket cone, drill point | 9 | 4 sketches, 2 cuts, 1 hole cut, 2 revolve cuts |
| Fingertip pad pocket (sensor disc, Ø8.2, 0.4 deep, tilted with the pad) | 4 | pad-normal sketch, plane square to it, circle sketch, cut |
| Return cord: PIP lane, heel groove, M2 countersunk clamp | 6 | 2 × (sketch, cut), clamp sketch + revolve |
| **Total** | **32 items (13 sketches + 19 features), 94 parameters** | |

All sketches are fully constrained. Comparison with the real STEPs (`compare_step.py`, `--planes auto`), on the designs as saved and reopened:

| Check | `proximal` | `distal` |
|---|---|---|
| Volume, Fusion's own / OCC on the real STEP | 4382.2001 / 4382.2001 mm³ | 6998.4074 / 6998.4065 mm³ (+0.0009) |
| Volume, OCC on the Fusion STEP | 4382.198 (a wrong reading, see below) | 6998.392 (a wrong reading, see below) |
| Material in only one part (Booleans) | 0.0000 / 0.0000 mm³ | 0.0000 / 0.0000 mm³ |
| Bounding box | x ±7.600, y −5.450..31.400, z −9.700..5.500: identical | x ±7.000, y −5.350..42.989, z −12.176..6.300: identical |
| Round faces (cylinders, cones, tori) | 17 real faces matched, 0.0000 axis and size | 24 real faces (2 tori, the tilted fillets and sensor pocket) matched, 0.0000 |
| Plane sections | 24, all 0.0000 mm² | 34, all 0.0000 mm² |
| **Largest surface distance** | **0.0000 mm** both ways | **0.0019 mm**, Fusion → real, at (0.891, 36.199, −12.051); 0.0000 the other way |
| Faces | 73 / 72 | 70 / 69 |

**What the small differences are.**
- **One face fewer in Fusion (73 vs 72, 70 vs 69).** The real STEP cuts the conical seat of each clamp into two faces; Fusion keeps one face. Both are the same cone (`compare_step.py` says so for that face: "same surface as a Fusion face already matched"), and the Booleans and sections agree.
- **The clamp.** The build123d clamp runs each cone on by 0.01 mm so it meets the next cut cleanly. That leaves two tiny 0.01 mm steps (where the drill point meets the pilot and where the seat meets the bore). The half-section sketch has them too, so the clamp is exact here (the knuckle block's anchor leaves them out and shows a 0.010 mm lip).
- **The distal's 0.0019 mm** sits on the rim of the sensor pocket, 4.0 mm from its centre. The Booleans find no difference there. I think it is how Fusion's STEP file writes that circular edge, not a difference in the part (I haven't checked this). The same 0.0019 mm appears at the same place in the thumb-length test below. It is a tenth of the 0.02 mm limit.
- **The distal's volume, +0.0009 mm³ (one part in 8 million).** Volumes after each feature agree to 0.0001 mm³ up to the tendon anchor; the pad pocket cut adds +0.0005 and the clamp +0.0004. The fingertip alone, after its chamfer and fillet, matches to 0.00005 mm³ (3935.69369 / 3935.69373). The Booleans find nothing, so I read it as the two programs' volume sums differing in the seventh digit.
- **OCC's volume of Fusion's STEP** (−0.002 and −0.014 mm³) is the known wrong reading on Fusion's STEP files (it writes the tori and tilted fillets as B-spline surfaces); Fusion's own figure and the Booleans are the checks.

What was hard through the API, and what wasn't:
- **The tilted tendon channel.** The channel and both liner bores of the proximal run along a line that rises 5.7° from the MCP to the PIP, so their teardrop holes are square to that line, not to a model axis. The mirror draws the line in a side-view sketch and makes **planes square to it** (*plane along path*) at each end. Fusion puts the sketch origin on the line and one sketch axis on the model X axis, so the teardrop is drawn in the plane's own coordinates, centred on the origin, with no extra dimensions. Each hole is then a plain extrude along the line. The fingertip's sensor pocket is done the same way (its axis is the pad's normal, 20° off).
- **The fingertip** is the one piece that needed some thought: its side outline is the tip's block turned about the crease. It is drawn from a handful of dimensions: where the palm face starts (turned about the crease), the 20° curl of the palm face, a perpendicular end face, the R4.5 corner tangent to both, the 45° back bevel and 10 mm of flat back. The values the source computes are Fusion expressions with sines and cosines, checked against the source's numbers. Straight fingertips (the thumb's, curl 0) take a shorter outline with no bevel.
- **Which edges get the chamfer and the round.** The source picks them by position (back and bevel edges chamfered, palm and end edges rounded, including the short edge where the chamfer ends on the end face). The mirror picks the same edges by position and stops if the count differs (4 + 8 for the curled tip, 2 + 6 for a straight one). Fusion's corner blends came out the same as build123d's.
- **Separate bodies, then join.** The source adds the lug and the fingertip to the link as separate solids, each with its own chamfers. The mirror does the same (a new body, its chamfer, a Combine that joins it), so the edges meet exactly as in the source.

### Using the finger builders for the thumb links
`cad/thumb_v1` builds its links from finger_v2's: the distal is `make_distal(l_mid=L_MID, l_tip=L_TIP, dip=0.0, y_clamp=Y_CLAMP_DIST)`, the proximal is finger_v2's with its own cord cuts. The Fusion builders take the same arguments and can leave named cuts out:

```python
fv = mirror_all.module("finger_v2")      # inside the thumb mirror's make()
fv.sources(keep=True)                    # reads finger_v2.py's constants and checks its code hashes (keep=True: add to what is loaded)
param("THUMB_L_PROX"); param("THUMB_L_MID"); param("THUMB_L_DIST")     # the parameters the expressions name
C.local("THUMB_Y_CLAMP_DIST", "7 mm", "thumb_v1.py Y_CLAMP_DIST", tag="CAD")
fv.make_distal(l_mid="THUMB_L_MID", l_tip="THUMB_L_DIST - THUMB_L_MID", dip="0 deg", y_clamp="THUMB_Y_CLAMP_DIST",
               body_name="Thumb distal")
fv.make_proximal(l_prox="THUMB_L_PROX", skip=fv.PROX_CORD_KEYS, body_name="Thumb proximal")
# the thumb's own cord cuts, pulley slot and IP stop follow; its clamps: fv.clamp_cut(y_expr, "Z_TOP", name, x_expr=None)
```
Every argument is a Fusion **expression** (`None` means the finger's own value). `skip` takes any key of `PROX_TOOL_KEYS` / `PROX_CORD_KEYS` / `DIST_TOOL_KEYS` / `DIST_CORD_KEYS`. `clamp_cut()` is the M2 clamp's revolve at any y (and any x, for the thumb's off-centre MCP clamp). Tried with the thumb's lengths, in scratch documents (not saved), against the same build123d calls:

| Call | Fusion volume / source | Round faces | Largest surface distance |
|---|---|---|---|
| `make_distal(l_mid=18, l_tip=13.17, dip=0, y_clamp=7)` | 4865.4781 / 4865.4783 mm³ | 22 of 22, 0.0000 | 0.0019 mm (the sensor pocket's rim) |
| `make_proximal(l_prox=24.69, skip=` all cord cuts `)` | 4293.7399 / 4293.7399 mm³ | 11 of 11, 0.0000 | 0.0000 mm |
| the same, plus two clamps (one at x = 2.7 mm) | 4240.6913 / 4240.6913 mm³ | 19 of 19, 0.0000 | 0.0000 mm |

The thumb's lane boxes, ramp, pulley slot and IP screw are not in these builders; the thumb mirror adds them (next section). The group names say the tendon line's rise from the actual numbers (5.7° for the finger, 6.1° for the thumb).

## Thumb links (`thumb_v1`)
Three designs in Odinv1 / real_history / thumb_v1: `thumb_proximal`, `thumb_distal` and `thumb_pulley`, the printed links and the MCP pulley of `cad/thumb_v1` (`make_proximal()`, `make_distal()`, `make_pulley()`). The carrier's two pieces and the thenar module's two halves have their own sections below.

**Frame.** The three STEPs in `cad/thumb_v1/export/` are in the **hand frame with the thumb at its opposed stop** (not the `_print` poses, and not a pin frame as the finger's are). In the source this is `Thumb.at(0)`: `sl * FL * link`, where `FL = palm_layout_v0.thumb_fork_loc(PHI_OPP)` puts the thumb's MCP pin centre at (−42.437, 59.375, −11.462), with the pin tilted off all three hand axes (its direction is (−0.7685, −0.4509, −0.4540)). Each mirror draws its part upright in the **finger's own pin frame** (the MCP pin is the X axis through the origin, the thumb points +Y, +Z is its back), so the finger_v2 builders are used as they are, and **the last group of every design moves the body into the hand frame**: one free Move whose matrix comes from `params/`' `thumb_frame()`. The distal first gets a parametric shift onto the proximal's PIP pin, `Pos(0, THUMB_L_PROX, Z_PIP)` (source `pose()`), so it follows the proximal's length. Because a tilted frame can't be dimensioned in a Fusion sketch, the Move's matrix is a number computed when the script runs: **after a change to a `THUMB_*` value in `params/`, re-run the mirror** (the group's sketch of locked points shows the frame; a Move can't be a Fusion parameter).

**Frame helpers** (`thumb_v1/thumb_frame.py`; `fork_frame()` and `ax_frame()` also run in plain Python):

| Helper | What |
|---|---|
| `fork_frame(phi=None)` | The MCP fork frame `FL` in the hand frame, as `dict(O, x, y, z)`: origin = MCP pin centre, x = the pin, z = the thumb's back (pin × open direction), y = the open thumb's direction. At the opposed stop: O (−42.437, 59.375, −11.462), x (−0.7685, −0.4509, −0.4540), y (0.4856, 0.0511, −0.8727), z (0.4166, −0.8911, 0.1797). Every link and the pulley are in this frame (distal with the extra `Pos(0, L_PROX, Z_PIP)`). |
| `ax_frame()` | The swing-axis frame `AX = palm_layout_v0.AX`: origin `THUMB_PIVOT`, z = the swing axis, x = `DS` (the direction toward the palm face, square to the axis). The carrier, spigot and thenar modules are drawn about it; not used by the links. |
| `frame_sketch(frame, name, length)` | A sketch of locked points and construction axes that shows a frame in the design (fully constrained). |
| `place(bodies, frame, name)` | The free Move that takes bodies from a part's own frame into the hand frame. |
| `translate(bodies, x, y, z, name)` | A Move by three Fusion expressions (parametric). |
| `look(frame, view)` | `(direction, up)` for `_mirror.shot_from`: views `front`, `right`, `back`, `top`, `iso`, `iso_bottom`, `mcp_back`, all relative to the thumb. |
| `check_frame_source()` | Stops the run if the cad code that builds these frames or places the exports changed (`FRAME_SOURCES`). |

**What the mirror reads from the source.** `finger_v2.make_proximal(l_prox="THUMB_L_PROX", skip=PROX_CORD_KEYS)` and `make_distal(l_mid, l_tip, dip=0°, y_clamp)` do the common work. Constants that live only in `thumb_v1.py` (`Y_CLAMP_MCP`, `Y_CLAMP_IP`, `Y_CLAMP_DIST`, `MCP_LANE_Y0`, the IP screw's `IPS_X0/X1/H/SLOPE`, `PULLEY_*`) are read from it as `[CAD]` parameters; inline numbers (the ramp's 0.3 and 0.01, the slot's 0.2 and 0.3, the screw's 1.0 and 0.5) are `[CAD]` parameters with a comment. The run stops if any function it follows changes (18 hashes, plus 8 for the frames) or if `proximal_cord_tools()` gains or loses a cut. `source_hash` in `_mirror.py` now accepts `"Class.method"` names for `Thumb.at`.

| Group (timeline) | `thumb_proximal` | Features |
|---|---|---|
| Groups 1–7: finger_v2's proximal at the thumb's length, without its cord cuts (link body, fork lug, PIP slot, MCP tongue, pin holes, tendon channel and liners, flexion relief) | 26 | as the finger's proximal |
| Return cord: the MCP lane **off the tendon plane** (x = `THUMB_MCP_CORD_X`), its 45° ramp up to the back, the IP lane, and the two M2 clamps (the MCP one off-centre) | 12 | lane box (sketch, cut), ramp (plane, side-view sketch, cut), IP lane (sketch, cut), 2 × (clamp half-section, revolve), plane for the off-centre clamp |
| Pulley slot through the tongue (R8.5 about the MCP pin, 0.2 clearance a side) | 2 | circle sketch, symmetric cut |
| IP rest-stop screw: Ø1.6 pilot through the back face onto the slot wall, **tilted in all three directions** | 6 | top-view axis sketch, vertical plane through it, axis sketch in that plane, plane square to the axis, circle sketch, cut |
| Placed in the hand frame (see Frame) | 2 | frame sketch, Move |
| **Total** | **48 items (20 sketches + 28 features) in 11 groups, 119 parameters** | |

| Group (timeline) | `thumb_distal` | Features |
|---|---|---|
| Groups 1–7: finger_v2's distal, straight tip (`dip` 0), with the thumb's clamp position `THUMB_Y_CLAMP_DIST` | 32 | as the finger's distal (middle section, fingertip with R4.5 end, PIP tongue, PIP pin hole, tendon, sensor pocket, return cord) |
| Placed: shifted onto the proximal's PIP pin, then into the hand frame | 3 | Move by `(0, THUMB_L_PROX, Z_PIP)`, frame sketch, Move |
| **Total** | **35 items (14 sketches + 21 features) in 8 groups, 98 parameters** | |

| Group (timeline) | `thumb_pulley` | Features |
|---|---|---|
| Disc with a 90° V groove, revolved about the MCP pin (the tendon's centre winds at `THUMB_SECTOR_R`) | 2 | half-section sketch (7 points), revolve about X |
| Placed in the hand frame | 2 | frame sketch, Move |
| **Total** | **4 items (2 sketches + 2 features) in 2 groups, 10 parameters** | |

All sketches are fully constrained. Comparison with the real STEPs (`compare_step.py`, `--planes auto`), on the designs as saved and reopened:

| Check | `thumb_proximal` | `thumb_distal` | `thumb_pulley` |
|---|---|---|---|
| Volume, Fusion's own / OCC on the real STEP | 3893.7400 / 3893.7400 mm³ | 4865.4781 / 4865.4782 mm³ | 435.0715 / 435.0715 mm³ |
| Volume, OCC on the Fusion STEP | 3893.738 (−0.0024, a wrong reading) | 4865.472 (−0.0062, a wrong reading) | 435.071 (diff 0.0000) |
| Material in only one part (Booleans) | 0.0000 / 0.0000 mm³ | 0.0000 / 0.0000 mm³ | 0.0000 / 0.0000 mm³ |
| Bounding box (hand frame) | x −48.299..−21.102, y 51.856..71.591, z −41.949..−4.443: identical | x −36.274..−9.033, y 53.362..71.600, z −62.971..−26.077: identical | x −48.606..−36.269, y 51.515..67.235, z −19.313..−3.611: identical |
| Round faces (cylinders, cones, tori) | 24 real faces matched, 0.0000 axis, size and direction | 22 real faces (incl. 2 tori) matched, 0.0000 | 5 matched, 0.0000 |
| Plane sections | 31, all 0.0000 mm² | 39, largest 0.0202 mm² (see below) | 17, all 0.0000 mm² |
| **Largest surface distance** | **0.0000 mm** both ways | **0.0019 mm**, Fusion → real, at (−20.928, 68.014, −58.414); 0.0000 the other way | **0.0000 mm** both ways |
| Faces | 88 / 87 | 65 / 64 | 7 / 7 |

**What the small differences are.**
- **One face fewer in Fusion (88 vs 87, 65 vs 64).** As in the finger: the real STEP cuts the M2 clamp's conical seat into two faces; Fusion keeps one. The Booleans and sections agree. (Matching the proximal's two pieces to the right Fusion face needed the `compare_step.py` fix above: it first matched the second piece to the drill-point cone and printed a false 5.9 mm deviation.)
- **The distal's 0.0019 mm** is the sensor pocket's rim again, the same value at the same place as the finger's distal; see "Finger links".
- **The distal's section area difference, 0.0202 mm².** It is one section plane through the axis of a palm-edge fillet (an R2 cylinder), (its axis passes through (17.33, −0.66, −43.44) in the hand frame). I think the difference comes from the two corner tori, which Fusion's STEP writes as B-spline surfaces (I haven't confirmed which surface it is). The area differs there, but the area found in only one of the two parts is 0.0000 and the Booleans find nothing, so it reads as a measurement artefact, not a difference in the part.
- **OCC's volume of Fusion's STEP** reads 0.002 and 0.006 mm³ low for the two links, the same known wrong reading as for the finger's links; Fusion's own volume and the Booleans are the checks.

**What was hard through the API, and what wasn't:**
- **Tilted frames.** The hand-frame placement is by Move (above). Everything else is drawn in the pin frame, so the sketches have ordinary dimensions.
- **The IP rest-stop screw's pilot hole** is tilted about all three axes. A hole like that can't be dimensioned in one plane, so the mirror builds it in steps: the axis's top view (a construction line with the x and y of its two ends), a **vertical plane** through that line (*angle plane*, 90°), the axis in that plane (each end stands on the top-view line at the heights `Z_TOP` and the tip's height), a **plane square to the axis** at its entry, the Ø1.6 circle, and an extrude along the axis. Every number is a parameter; the entry and tip positions are Fusion expressions checked against the source's `ip_screw_axis()`. Rebuilt with four sets of changed parameter values (scratch documents, not saved), Fusion's volume equalled build123d's for the same values each time.
- **A sketch that lost its geometry.** In the vertical plane's sketch, lines that share the projected (reference) top-view points directly lose them when Fusion recomputes after a parameter change. Separate points tied to them with a `coincident` constraint survive; the sketch stays fully constrained.
- **The MCP clamp is off-centre** (x = `THUMB_MCP_CORD_X`), so `clamp_cut()` takes an `x_expr` and draws its half section on a plane there. The MCP lane's ramp is a side-view triangle on a plane at that x, with its 45° as an angle dimension.
- **The pulley's V** is one 7-point half section revolved about the pin axis; the rim points sit `PULLEY_V_DEPTH` either side of the groove bottom. The run stops if the flat land beside the V gets down to 0.1 mm (the source asserts this).
- **Left out:** the MCP and PIP pins, the PTFE liners, the M2 clamp screws, the IP set screw, the force sensor (all bought; they don't change the printed shape).

## Thumb carrier (`thumb_v1`)
Two designs in Odinv1 / real_history / thumb_v1: **`carrier`** (the hub and the MCP fork, `make_carrier()`) and **`carrier_spigot`** (the spigot piece, `make_spigot()`). The thumb hangs on the carrier, which turns on the swing axis in the thenar module. It is printed in two pieces that are glued and pegged together, because one piece can't print without supports. Both STEPs in `cad/thumb_v1/export/` are in the hand frame at the opposed stop, like the links. The mirror is `thumb_v1/thumb_carrier.py`.

**Frames.** Each piece is drawn in the frame that gives its sketches plain dimensions, and its last group moves the body into the hand frame (as the links do):
- **carrier: in the fork frame** (the MCP pin is the X axis through the origin, the open thumb points +Y, +Z is the thumb's back). Most of its features belong to the fork: the lugs, the cut in front of the pin, the side trims, the fork slot, the flexion relief, the pin hole, the pulley slit and the return cord's cuts. They are ordinary sketches on the origin planes. The hub, the bell mouth and the dowel holes sit on the **swing axis**, which is tilted in this frame. The first group draws it as **locked points** (the pivot P0, a point 10 mm along the axis, a point 10 mm toward the palm face), with a construction axis, a plane square to the axis and a plane through it. Those sketches are dimensioned from the projected axis lines.
- **spigot piece: in the swing-axis frame** (the pivot at the origin, Z = the swing axis, X = toward the palm face). Every feature is about the swing axis, so all its sketches are plain.

**Values the source computes outside `params/`.** Fusion's Python has neither build123d nor numpy, so it can't import `palm_layout_v0` or `tendon_routes`. The mirror handles them like this:
- The two frames come from `thumb_frame.py` (`fork_frame()`, `ax_frame()`: plain maths on `params` `thumb_frame()`), as for the links.
- The tendon's geometry at G0 (`tendon_routes.thumb_knuckle("opposed", 0)`: the point G0 where the tendon leaves the axis, the pulley's tangent point tp, and the turn at G0) is **ported line for line as plain maths** (`knuckle0()`). Checked against the source: identical (G0 0.0, tp 9 × 10⁻¹⁶ mm, turn 0.0°).
- The cord tunnel's exit (`hub_surface_y()`, a search in 0.02 mm steps) is **run the same way** in the mirror, so it gives the source's own number (−11.379999999999844, identical).
- These numbers become `[CAD]` parameters marked "computed by the mirror" (`TURN_G0`, `CORD_EXIT_Y`, `G0_TP_LEN`) or locked sketch points (G0 and tp, the ends of the tendon slot). **After a change to a `THUMB_*` value in `params/`, re-run the mirror.** The run stops if any of the 60 source functions and assignments it follows changes (56 in `thumb_v1.py`, `x_cyl` in `finger_v2.py`, `thumb_knuckle`, `angle`, `unit` in `tendon_routes.py`), or if `cord_cuts()` gains or loses a cut.

| Group (timeline) | `carrier` | Features |
|---|---|---|
| Swing axis in the fork's frame (locked points) | 4 | sketch, construction axis, plane square to the axis, plane through it |
| Hub: Ø16 on the swing axis, from the glued joint to its end | 2 | circle sketch, extrude along the axis |
| MCP fork: lug circles R6.5, nothing else in front of the pin, the hub trimmed to the fork's width | 5 | side sketch (lug circle + the front box), join, cut, top sketch, cut |
| Fork slot | 2 | sketch, cut |
| Flexion relief | 2 | sketch, cut |
| MCP pin hole Ø3: a teardrop whose point aims along the swing axis | 2 | sketch, cut |
| Pulley slit, R8.5 | 2 | sketch, cut |
| Bell mouth G0 (see below) | 2 | half section in the plane through the axis, revolve cut |
| Tendon slot: the free span from G0 to the pulley, R1 | 4 | locked points G0 and tp, plane square to the span, circle, cut |
| Return cord: opening, raised ceiling, tunnel (teardrop), 45° knot cone | 10 | 2 × (sketch, cut), plane, teardrop sketch, cut, plane, half section, revolve cut |
| Dowel holes Ø2, 1.6 deep with a 45° tip | 3 | plane 0.5 outside the joint face, two points, hole feature (90° tip) |
| Placed in the hand frame | 2 | frame sketch, Move |
| **Total** | **40 items (17 sketches + 23 features) in 12 groups, 89 parameters** | |

| Group (timeline) | `carrier_spigot` | Features |
|---|---|---|
| Flange and spigot (Ø16 × 2, Ø8) | 3 | one sketch with both circles, extrude, join |
| Retaining collar: 0.5 straight, then 45° into the spigot, only over the plunger's arc | 2 | half section, revolve from `COLLAR_A0` to `COLLAR_A1` (two-sided angle) |
| Stop tab (annular sector) | 2 | sketch, join |
| Bell mouth G0 | 2 | half section, revolve cut |
| Tendon slot | 4 | as the carrier's |
| Plunger notches: two 90° V grooves in the collar's back face | 9 | 2 × (plane through the axis, V sketch, tool extrude), circle sketch, cut that keeps the notches 2.7 from the axis, combine cut |
| Magnet pocket, open to the rim | 3 | sketch (circle + slot), 2 cuts |
| Dowel holes Ø2, straight through | 2 | sketch, cut |
| Placed in the hand frame | 2 | frame sketch, Move |
| **Total** | **29 items (12 sketches + 17 features) in 9 groups, 78 parameters** | |

All sketches are fully constrained. Comparison with the real STEPs (`compare_step.py`, `--planes auto`), on the designs as saved and reopened:

| Check | `carrier` | `carrier_spigot` |
|---|---|---|
| Volume, Fusion's own / OCC on the real STEP | 1603.7862 / 1603.7889 mm³ (−0.0027); **before the last Move 1603.7889, equal** | 729.4237 / 729.4193 mm³ (+0.0044); before the last Move 729.4223 (+0.0030) |
| Volume, OCC on the Fusion STEP | 1603.807 (+0.018, a wrong reading) | 729.434 (+0.015, a wrong reading) |
| Material in only one part (Booleans) | 0.00000 / 0.00000 mm³ with OCC's fuzzy tolerance 0.0001 mm (the plain Boolean fails on this pair: OCC returns the whole part) | 0.0000 / 0.0000 mm³ |
| Bounding box (hand frame) | x −52.437..−32.438, y 47.199..68.563, z −20.704..1.180: identical | x −48.324..−32.554, y 41.021..56.027, z −13.161..2.067: identical |
| Round faces (cylinders, cones, tori) | 24 of 24 matched (the bell's torus, 5 cones, the teardrop pin hole and cord tunnel, the tilted tendon slot), 0.0000 | 16 of 16 (the torus, the notches' 2.7 mm faces), 0.0000 |
| Plane sections | 27; area found in only one part 0.0000 everywhere; areas differ by up to 0.0204 mm² (see below) | 25, all 0.0000 mm² |
| **Largest surface distance** | **0.0014 mm**, Fusion → real, at (−51.140, 56.243, −9.055); 0.0000 the other way | **0.0000 mm** both ways |
| Faces | 53 / 53 | 30 / 30 |

**What the small differences are.**
- **Fusion's own volume (the open point at the top).** Before the last group, both designs were measured after every feature and compared with the source's volume after the same step. The carrier matches to 0.00001 mm³ all the way (1603.78890 against 1603.78889). The **Move** into the hand frame changes no shape, but Fusion's figure moves by −0.0027 mm³ (carrier) and +0.0014 mm³ (spigot piece). The spigot piece matches to 0.00001 mm³ up to the bell mouth. The tendon slot then cuts a 0.0065 mm³ sliver off it, and Fusion reads that cut as 0.0035 mm³ (physical properties) or as −0.0074 mm³ (`body.volume`, so the body seems to *grow* when it is cut). So I read the 0.003–0.004 mm³ as Fusion's volume sums on tilted round faces, not a difference in the part. The Booleans find nothing at 0.0001 mm, and the sections and round faces agree. Strictly, though, the brief's rule (equal to 3 decimals on Fusion's own figure) is **not met**: 1603.786 vs 1603.789 and 729.424 vs 729.419.
- **The carrier's 0.0014 mm** is on an edge where the tilted hub cylinder meets the fork's flat faces, at fork (7.0, −6.5, −0.4). Fusion's STEP writes such intersection edges as approximate curves. It is 7 % of the 0.02 mm limit.
- **The carrier's section areas** (up to 0.0204 mm², on a plane through the lug circles' axis) differ while the area found in only one part is 0.0000: the same reading on Fusion's B-spline surfaces as the thumb distal's.
- **The front cut.** The source cuts a box minus a lug cylinder W1 + 2 wide. The mirror cuts the box minus the lug circle 60 wide. The difference lies outside ±W1/2, and the next feature (the hub trimmed to the fork's width) removes that anyway, so the part is the same.

**What was hard through the API, and what wasn't:**
- **The bell mouth** is one half section: the liner bore, a 45° torus arc tangent to it (radius `THUMB_BELL_R`, starting at `T_BELL = THUMB_G0_T − R_WRAP × tan(TURN_G0 / 2)`), a 45° line tangent to the arc, and a 45° roof back to the axis. It is fully held by the two tangencies, the arc's radius and the two 45° angles, plus the ends' distances from the axis and from the DS line. In the carrier these are distances from the projected axis lines.
- **Teardrops whose point aims along the swing axis.** `rod_up()` points each teardrop along the part of the print's up direction (the swing axis) that is square to the hole. The mirror projects the swing-axis line into the hole's sketch and holds the teardrop's flat cap square to it. The roof follows the axis with no computed angle. The run stops if `rod_up()` would now make either hole round.
- **The partial collar** is one revolve with a two-sided angle (`COLLAR_A1` one way, `−COLLAR_A0` the other). The run checks that the collar covers the right arc, not its mirror image.
- **The notches** are V prisms on planes through the swing axis (*plane at angle* about Z, checked square to the radial direction). They are made as tool bodies, cut back to 2.7 mm from the axis, then cut from the collar, as `notch_cut()` does.
- **The carrier's dowel holes** are a Fusion hole feature (Ø2, 2.1 deep from a plane 0.5 mm outside the joint face, 90° tip). The run checks that the holes cut material, so they point into the carrier.
- **First save of a new design:** the cold check's reopen failed once per design with "Missing key for PIMOpenWorkflowTracker", right after the design was created. Re-running (the design now exists) passed. Later runs only add versions, so this should not recur.
- **Left out:** the MCP pin, the two Ø2 dowels, the magnet and the PTFE liner (bought).

## Thenar module (`thumb_v1`)
Two designs in Odinv1 / real_history / thumb_v1: **`thenar_module_a`** and **`thenar_module_b`**, the two halves of the thumb's base. The source builds the module once (`make_module()`: the boss minus the flat trim, plus the two mount ears, minus 23 cuts) and then splits it along the **split plane** (`split_halves()`): the plane through the pivot that holds the swing axis and the thumb sheath's line. Half A is the part on the +NS side of it (NS = the plane's normal, which is also idler 1's axle). The mirror does the same: both designs build the whole module, then **Split Body** at the split plane and **Remove** the other half. The mirror is `thumb_v1/thumb_module.py`.

**Frame.** Every feature of the module is about the swing axis, so it is drawn in the **swing-axis frame** (the pivot at the origin, Z = the swing axis, X = toward the palm face), as the carrier's spigot piece is, and the last group moves the body into the hand frame. Directions that are off the origin planes (the split plane, the mount screws, the stop screw, the lock pin, the trim) are **construction planes through the Z axis at a parameter angle** (`axial_plane()`: the XZ plane turned about Z by, for example, `NS_PSI - 90 deg`). So the split plane, the ears and every hole on it follow their parameters.

**Values the source computes outside `params/`.** The split plane comes from the thumb sheath's route, `tendon_routes.thumb_route()`: a search over the sheath's last heading (a 5° grid, then a 1° grid round the best), each heading scored by an arc–straight–arc solve (Newton's method). Fusion's Python has no numpy, so the mirror **ports that search step for step as plain maths** (`route()`, with a small 3 × 3 solver in place of numpy's). Checked offline against the source: the sheath's heading, its tip, the point q where the tendon meets the axis, idler 1's centre and its wrap are **identical** (difference 0.0), and the split plane's angle differs by 4 × 10⁻¹⁴ degrees. Two numbers become `[CAD]` parameters marked "computed by the mirror": **`NS_PSI`** (63.76°, the split plane's normal round the swing axis) and **`IDLER1_WRAP`** (44.16°, the tendon's turn over idler 1). Everything else on the tendon's path is a sketch dimension from those: q on the axis at `THUMB_IDLER1_T`, the sheath tip `THUMB_FREE_TO_IDLER` from q at `180° − IDLER1_WRAP` to the axis, and idler 1's centre at `IDLER_TURN_R / cos(IDLER1_WRAP / 2)` from q at `90° − IDLER1_WRAP / 2`. **After a change in `params/` (`THUMB_*`, `WRIST_*`, `SHEATH_*`, `COMB_*`), re-run the mirror.** The run stops if any of the 93 source functions and assignments it follows changes (79 in `thumb_v1.py`, 3 in `finger_v2.py`, 4 in `palm_layout_v0.py`, 10 in `tendon_routes.py`, plus the frame sources) or if `module_tools()` gains or loses a cut. (A build123d-written number file was the other option; the port needs no extra step, as for the carrier's `knuckle0()`.)

| Group (timeline) | Items | Features |
|---|---|---|
| Boss: Ø23 on the swing axis, rear face to module face | 2 | circle sketch, extrude |
| Flat trim beside the index tunnel | 3 | plane through the axis at `TRIM_PSI`, sketch of the half-space beyond the trim line (`TRIM_D` from the axis, tilted `TRIM_BETA`), cut |
| Mount ears | 10 | split plane, plane square to the mount screws, 2 × (sketch of the lug slot round the screw's two ends and its web to the axis, extrude along NS into its own half as a tool body), slab sketch, 2 × intersect (kept between `EAR_GAP` and `EAR_GAP + EAR_T` above the frame floor), combine |
| Socket for the spigot | 2 | circle, cut |
| Collar groove | 2 | half section, revolve cut from `COLLAR_GROOVE_A0` to `A1` (two-sided angle, checked) |
| Arc groove (the stop tab's track; its ends are the two stops) | 2 | annular sector, cut |
| Opposed stop: M3 set screw (teardrop), the U above it, the nut's spot face | 7 | plane through the axis, plane 0.9 before the groove end, teardrop + U sketch, 2 cuts, spot-face sketch, cut |
| Lock pin: radial hole and the slot above it | 4 | plane, sketch (circle + slot), 2 cuts |
| Hall sensor: pocket, lead slot, wire groove, its turned part | 7 | 3 top-view sketches, 4 cuts |
| Ball plunger (teardrop) | 2 | sketch, cut |
| Tendon path: idler 1, tendon bore, free tendon | 9 | tendon sketch in the split plane (q, sheath tip, idler centre), plane through idler 1's centre, half section (pocket, two 45° roof cones, axle), revolve cut, bore circle, cut, plane at the sheath tip, circle, cut |
| Joining the halves: 2 M2 countersunk screws, Ø2 peg | 7 | 2 planes, one sketch with both screws' half sections, 2 revolve cuts, peg sketch, cut |
| Mount screw holes Ø3.4 | 3 | sketch, 2 cuts |
| Split at the split plane, one half kept | 2 | Split Body, Remove |
| Placed in the hand frame | 2 | frame sketch, Move |
| **Total** | **64 items (23 sketches + 41 features) in 15 groups, 163 parameters** | |

All sketches are fully constrained. Rebuilt with ten parameters changed (boss radius, ear radius, trim tilt and distance, mount-screw angle, `NS_PSI`, `IDLER1_WRAP`, plunger angle, join-screw offset, stop-screw radius; scratch document, not saved), the timeline stayed healthy and fully constrained (the volume at those values was not compared with build123d). Comparison with the real STEPs (`compare_step.py`, `--planes auto`), on the designs as saved and reopened:

| Check | `thenar_module_a` | `thenar_module_b` |
|---|---|---|
| Volume, Fusion's own / build123d | 3583.597 / 3583.600 mm³ (−0.003); before the Move 3583.595 | 2516.083 / 2516.090 mm³ (−0.008); before the Move 2516.109 |
| Volume, OCC on the real / Fusion STEP | 3583.603 / 3583.616 (a wrong reading, +0.013) | 2516.090 / 2516.093 (+0.002) |
| Material in only one part (Booleans) | 0.0000 / 0.0000 mm³ (plain Boolean) | 0.0000 / 0.0000 mm³ |
| Bounding box (hand frame) | x −50.956..−27.284, y 15.103..52.295, z −15.389..12.810: identical | x −46.501..−27.042, y 31.247..61.905, z −14.327..18.061: identical |
| Round faces (cylinders, cones) | 30 of 30 matched (the collar groove's 45.1° seat cone, idler 1's roof cones, the tilted mount holes, the join screws' cones), 0.0000 | 24 of 24, 0.0000 |
| Plane sections | 39; area found in only one part 0.0000 everywhere; areas differ by up to 0.030 mm² | 31; only in one part 0.0000 everywhere; one area differs by 0.032 mm² |
| **Largest surface distance** | **0.0008 mm**, Fusion → real, at (−34.197, 35.953, −0.385); 0.0004 the other way | **0.0008 mm**, Fusion → real, at (−33.024, 36.739, 0.225); 0.0004 the other way |
| Faces | 79 / 79 | 43 / 43 |

**What the small differences are.**
- **Fusion's own volume.** Measured after every cut in a scratch build, Fusion's figure equals the source's to 0.00001 mm³ up to the arc groove (7004.89870 against 7004.898704 mm³), then wanders by up to 0.18 mm³ either way while the shape stays the same (the final Booleans find nothing). The same states measured at Fusion's four accuracy settings differ by up to **0.78 mm³** (after the stop screw's U: low and medium 6945.277, high 6944.494, very high 6944.565 mm³); the finished half A reads 3583.563 at low, medium and high and 3583.595 at very high; and the last Move, which can't change a volume, shifts half B's figure from 2516.109 to 2516.083. So I read the 0.003 and 0.008 mm³ as Fusion's volume sums on this part, not a difference in shape: accepted under the rule from job 4b. Strictly, "equal to 3 decimals" by Fusion's own figure is not met.
- **The 0.0008 mm** is at t −21.15 in the swing-axis frame, on the edge where the free tendon's R0.8 hole meets idler 1's roof cones: an intersection curve between a tilted cylinder and a cone, which Fusion's STEP writes as an approximate curve. It is 4 % of the 0.02 mm limit.
- **Section areas** differing by 0.03 mm² while the area found in only one part is 0.0000: the same reading on Fusion's spline edges as the carrier's.

**What was hard through the API, and what wasn't:**
- **The split** is Fusion's Split Body at the split plane, then Remove of the half that isn't wanted (picked by which side of the plane its centre of mass lies). Both designs run the same 60 steps up to there, so they can't drift apart.
- **The ears.** Each ear is a prism along NS (the print's vertical) between two planes square to its screw. The mirror draws the lug's slot and its web on the split plane, extrudes it 40 mm into its own half only (the source's prism is 80 long, then cut at the split plane, which gives the same thing), then keeps it between the two planes with an *intersect* extrude, and joins both ears to the boss. The lug centres in the split plane are Fusion expressions (`MOUNT_A_S * cos(THENAR_MOUNT_PSI − NS_PSI) − (MOUNT_A_B + EAR_GAP) * sin(…)`), checked against the source's own projection. In the slot sketch, the first arc's radius and the four tangencies already fix the second arc, so it gets an *equal* constraint, not a second radius (a second radius makes Fusion's solver fail).
- **Teardrops.** The stop screw's and the plunger's holes are teardrops whose point aims along the part of NS square to the hole (`rod_up()`). The plunger's flat cap is held square to an NS line in its sketch, so it follows `NS_PSI`. The stop screw's teardrop roof points outward along the radius: its cap is held parallel to the swing axis. The run stops if `rod_up()` would now make it round.
- **The U above the stop screw and the slot above the lock pin** are rectangles in the same sketch as their hole, with their near edge's midpoint on the hole's centre. The overlapping regions are picked for each cut by testing every profile's outline.
- **Idler 1** (pocket, two 45° roof cones, the axle) is one half section revolved about the axle, which is NS through idler 1's centre. The sketch sits on a plane through that centre (a plane square to a line from the centre to the swing axis). The source's four cuts are coaxial, so one revolve is the same solid; the run stops if the cones and the axle would no longer meet the way the drawing assumes.
- **Angles past 180°.** A Fusion angle dimension is never more than 180°. The arc groove runs from 86° to 237.5°, so its second edge is dimensioned from the first (`LAT_STOP_A − STOP_SCREW_PSI`); `_ang()` accepts whichever form of an angle (a, 180° − a, a − 180° …) the drawing measures.
- **Long runs.** A saved build takes about 50 s, and with the cold check it ran past the connector's time limit (the script still finished and the cold check passed). Run these two designs one per call, `run(["thumb_v1/thenar_module_a"], cold=False)`, then the cold check in a second call (`_mirror.cold_check("thumb_v1", "thenar_module_a")`).
- **Left out:** the 683ZZ bearing, its Ø3 axle, the Ø2 peg and lock pin, the two M2 join screws, the M3 stop screw and its nut, the two M3 mount screws, the ball plunger and the Hall sensor (all bought).

## Battery cradle (`battery_cradle_v1`)
Design `cradle` in Odinv1 / real_history / battery_cradle_v1, in the frame of `cad/battery_cradle_v1/export/cradle.step`: the hand frame, with the cradle where it sits in the forearm (front face at y = −102 toward the wrist, rear face at y = −180, cell axes at z = 14.93, underside at z = 3.23). In Fusion's **Front** view you look at the cradle from above, the front end at the top of the picture and cell 1 (thumb side, −x) on the left; **Back** looks at the underside.

The STEP is `build_full()` (what the script's `main()` exports): the block with every cut and the raised polarity marks, then the engraved + and − on the two end faces. The two 18650 cells and the four plate contacts are bought parts (`cells.step`, `contacts.step`) and are left out. The source measures along the cradle from the front face (`s`, 0 to 78); the mirror's expressions do the same (`CRADLE_Y_FRONT − s`).

| Group (timeline) | Items | Features |
|---|---|---|
| Block 42.8 × 78 × 20.6, bottom edges chamfered 0.4 | 3 | plan sketch, extrude, chamfer (4 edges) |
| Outer long walls lowered to 4.0 above the cell axis | 2 | sketch of both wall tops, cut |
| Mounting tabs: two plates, bottom edges chamfered, joined | 4 | sketch, extrude (2 new bodies), chamfer (the 3 outside edges of each), join |
| Cell troughs (half-round, open at the top) and a pull-ribbon groove under each | 4 | 2 × (end-view sketch, cut) |
| Contact plate slots (14.4 × 0.6, open at the top), one at each end of each cell | 2 | sketch of the 4 slots, cut |
| Wire slits through the floor behind each plate, back part with a 45° roof | 3 | side-view sketch (front and rear outline), one cut per cell |
| Windows: Ø10.6 teardrops through each lip | 3 | end-view sketch of both teardrops, front cut, rear cut |
| Underside wire grooves: link groove, middle-tap groove, B+ and B− grooves | 6 | 3 × (sketch, cut), each with its 45° roof where the source has one |
| Thermistor: pocket, lead hole, lead groove | 6 | 3 × (sketch, cut) |
| Mounting holes: M3 clearance through the tabs | 2 | sketch of 2 circles, cut |
| Raised + and − marks on the end walls | 2 | sketch (2 plus signs, 2 minus signs), join |
| Arrows on the outer wall tops, with raised heads | 2 | sketch (2 arrow outlines), join |
| Engraved + and − on the two end faces | 6 | 2 × (side-view sketch of the front and rear bars), cuts per cell |
| **Total** | **45 items (19 sketches + 26 features) in 13 groups, 90 parameters** | |

All sketches are fully constrained. Cuts that the source makes with the same span for both cells (the troughs, the plate slots, the windows ...) share one sketch and one feature, named with all the source's keys. Rebuilt with eleven parameters changed (cell spacing, bore, window radius, edge chamfer, tab thickness, slit thickness, arrow end, mark size, engraving depth, thermistor x, cradle length; scratch document, not saved) every step stayed healthy and every sketch fully constrained (the arrows' own sizes, both ends, head length and width, shaft width and height, were changed in a second scratch run with the same result); the volumes at those values were not compared with build123d. Comparison with the real STEP (`compare_step.py`, `--planes auto`), on the design as saved and reopened:

| Check | Real (build123d) | Fusion mirror | Difference |
|---|---|---|---|
| Volume, Fusion's own | 23 530.8710 mm³ (OCC) | 23 530.8710 mm³ | 0.0000 |
| Volume, OCC on the Fusion STEP | 23 530.871 mm³ | 23 530.871 mm³ | 0.0000 |
| Material in only one part (Booleans) | | | 0.0000 / 0.0000 mm³ |
| Bounding box | x ±28.800, y −180.000..−102.000, z 3.230..23.830 | same | 0.000 |
| Round faces (cylinders) | 10 | 10 matched | 0.0000 axis and size (the 4 trough faces, 4 windows R5.3, 2 tab holes R1.7) |
| Plane sections | | | 22, all 0.0000 mm² |
| **Largest surface distance** | | | **0.0000 mm** both ways |
| Faces | 219 | 219 | 0 |

Fusion's own volume was also read after **every feature** of a scratch build and equals the source's volume after the same step each time (for example 67 435.680 for the block, 25 883.287 after the troughs, 23 529.591 after the tab holes, 23 534.071 with the marks, 23 544.119 with the arrows, 23 530.871 at the end).

What was hard through the API, and what wasn't:
- **Placing points that share a coordinate.** The first sketches stopped with "Sketch geometry is over constrained" as soon as a second point took the same x as the first (two holes in one column, the two ends of a bar). Fusion accepts one dimension for a coordinate and then wants a plain alignment for the others. `polygon()` and `place_points()` in `_mirror.py` do this: each coordinate class (points tied by horizontal or vertical lines) gets one dimension from the origin, and a later class with the same expression is aligned with the first. So a rectangle is 4 dimensions, a plus sign 8 plus alignments, and the relation (one hole directly above the other) shows in the sketch.
- **The trough** is the source's cylinder plus box, which is one U-shaped outline: a half circle (radius `BORE_R`, centre on the axis, its two ends level with the centre) and two straight sides going up to `Z_TOP + 1`.
- **The windows** are the same teardrop as the couplers' pin holes (`M.teardrop`, roof up, flat cap at `TD_CAP × radius`); `TD_CAP` is read from `coupler_v1.py`, because the source takes that file's default.
- **Roofs.** The slits and the three underside grooves have 45° roofs so they print without supports; each roof is part of the outline, with its corner expressions written as in the source (for example `Z_THIN + SLIT_T / 2` for the link groove's peak).
- **The tabs.** The source chamfers each tab on its own (the three bottom edges outside the long wall) and then joins it. The mirror does the same, with a New Body extrude, one Chamfer on those six edges and a Combine.
- **Left out:** the two 18650 cells, the four plate contacts (spring and button, with their solder tabs), the wires, the pull ribbons and the thermistor (all bought).

## Stand plate (`stand_plate_v1`)
Design `stand_plate` in Odinv1 / real_history / stand_plate_v1, in the frame of `cad/stand_plate_v1/export/stand_plate.step`: the origin is the datum corner of the tripod face, x along the 60 mm side, y along the 50 mm side, z out of the tripod face (the plate fills z = −6.35 to 0). In Fusion's **Front** view you look at the tripod face (the countersinks); **Back** shows the end-cap face. The four M4 screws (`build_screw`) are bought parts and left out.

| Group (timeline) | Items | Features |
|---|---|---|
| Plate 60 × 50 × 6.35, R4 corners, 0.3 edge break on both faces | 4 | outline sketch, extrude, fillet (4 corner edges), chamfer (the 16 outline edges) |
| M4 holes: Ø4.5 through, 90° countersink Ø9.4 on the tripod face, 0.3 break on the end-cap face | 3 | sketch of the four centres, Hole feature (countersink), chamfer (4 edges) |
| Tapped hole 1/4"-20: tap-drill hole Ø5.105 through the centre, 90° chamfer Ø6.6 on both faces | 3 | centre sketch, Hole feature, chamfer (2 edges) |
| **Total** | **10 items (3 sketches + 7 features) in 3 groups, 15 parameters** | |

The source cuts every hole with a cylinder and two cones (`cone_z`). The mirror uses a real Fusion **Hole** feature (a countersunk hole through all, on sketch points) and a **Chamfer** on the hole's other edge: the same surfaces (the 90° cone, the 45° break), and the holes stay editable by their diameter. The countersink depth (2.45) and the tap chamfer depth (0.7475) are `[CAD]` parameters written as the source's formulas and checked against its own values; the four hole centres are Fusion expressions checked against the source's `BOLTS`. The run stops if `build_plate()` or any assignment it uses changes (16 hashes).

All 3 sketches are fully constrained. Rebuilt with eight parameters changed (width, corner radius, edge break, bolt square, M4 clearance, countersink diameter, tap drill, thickness; scratch document, not saved) the timeline stayed healthy and fully constrained (the volume at those values was not compared with build123d). Comparison with the real STEP (`compare_step.py`, `--planes auto`), on the design as saved and reopened:

| Check | Real (build123d) | Fusion mirror | Difference |
|---|---|---|---|
| Volume, Fusion's own | 18 165.9059 mm³ (OCC) | 18 165.9059 mm³ | 0.0000 |
| Volume, OCC on the Fusion STEP | 18 165.906 mm³ | 18 165.906 mm³ | 0.0000 |
| Material in only one part (Booleans) | | | 0.0000 / 0.0000 mm³ |
| Bounding box | x 0..60, y 0..50, z −6.350..0 | same | 0.000 |
| Round faces (cylinders and cones) | 27 | 27 matched | 0.0000 axis, size and direction (4 R4 corners with their breaks, the M4 holes with cone and break, the tap hole with its two chamfers) |
| Plane sections | | | 23, all 0.0000 mm² |
| **Largest surface distance** | | | **0.0000 mm** both ways |
| Faces | 41 | 41 | 0 |

What was hard through the API, and what wasn't:
- **A through-all Hole feature must be told to go the way the hole's own direction points.** `setAllExtent(NegativeExtentDirection)` failed with "InternalValidationError : logicalSelection"; `PositiveExtentDirection` drills down into the plate from a sketch on the tripod face (z = 0). A fixed distance longer than the plate works as well.
- **Four holes in a square** are 2 dimensions and 4 alignments (`place_points()`), not 8 dimensions: Fusion refuses the second dimension for a repeated x or y.
- **Left out:** the four M4 × 12 flat-head screws (bought).

## Forearm wrist collar (`forearm_wrist_v1`)
Design `collar` in Odinv1 / real_history / forearm_wrist_v1, in the frame of `cad/forearm_wrist_v1/export/collar.step`: the hand frame, with the wrist face at y = 0 and the bay running back to y = −47. Fusion is Y-up, so the part stands on its back end with the wrist face on top. **Front** looks down from the back of the hand (+Z) into the open bay; **Right** looks at the little-finger side. The mirror is `forearm_wrist_v1/forearm_wrist_v1.py` (`build_collar()`; the lid, `build_lid()`, is in the same module: see "Forearm wrist lid" below).

**How Fusion's loft compared with build123d's (the first lofted part).** The collar's outside is a **loft**: a solid stretched between two outlines, here two rounded rectangles, 62.5 × 43.3 at the wrist and 70.1 × 52.0 at y −47, with corner radii a quarter of each one's thickness. build123d makes it **ruled**: every point of the front outline is joined to the matching point of the back outline by a straight line. Fusion's loft has no "ruled" switch, so before anything else the main loft was built alone in both programs and compared:
- With just the two outlines and nothing else (no rails, no centre line, free ends), Fusion's loft is straight between them too. Both programs give the same solid: Fusion's volume 142 994.1023 mm³ and build123d's 142 994.1023, the same ten face areas, Booleans 0.0000 both ways, largest surface distance 0.00000 mm.
- The edges match the way they should: straight side to straight side, corner arc to corner arc. Fusion keeps the flat sides as **planes** and the corners as **slanted (elliptical) cones**. build123d stores the same surfaces as general B-spline patches; it's the same shape described in two ways. One setting matters: `isTangentEdgesMerged = False`, so Fusion keeps the four sides and four corners as separate faces, as build123d does.
- Every outline of this loft has width, thickness and corner radius changing in a straight line with y. So any two outlines of the same inset give part of the same surface, and the inner wall, the tab band and the final trim are all lofts between two such outlines, as in the source.

The helpers that do this (`loft_parameters()`, `section(y, inset)`, `loft()`, `loft_y()`) are used by the lid as they are.

| Group (timeline) | Items | Features |
|---|---|---|
| Outer shell: one ruled loft, wrist section to y −47 | 5 | 2 planes, 2 outline sketches, loft |
| Elephant-foot chamfer 0.4 round the wrist face | 8 | the "keep" loft (outline inset 0.4 at y 0 to the full outline at y −0.4), a cutter box, cutter less the keep, shell less the cutter (the source's exact construction) |
| Hollow: the inner wall, a loft inset 2.5 from y −5 to y −48, cut | 5 | 2 planes, 2 sketches, loft cut |
| The lid's half removed above z 2 behind the bulkhead | 2 | sketch, cut |
| Lid screw tabs | 13 | band = loft inset 3.65 less loft inset 9.65 (4 planes, 4 sketches, 2 lofts), a box intersect, join |
| Joint pads over the tray tongues | 2 | sketch of both outlines, join |
| Connector arms | 2 | sketch, join |
| Harness clips on the bay face | 5 | post sketch, join; lip sketch, 2 joins (upper and lower clips) |
| Harness clips on the floor | 6 | post and lip sketches (side view), 4 joins |
| Trim: nothing outside the shell (no group: one feature) | 1 | loft intersect, re-using the outer shell's two sketches |
| Tendon holes Ø2.2 along each tendon's line, 45° chamfer square to the bay face | 20 | wrist points, comb points, the five lines between them; per tendon a plane square to its line, a circle and a two-sided cut; one sketch of five circles cut as 45° cones (a tapered extrude) |
| Wrist screws, dowel holes, harness opening | 6 | 3 × (sketch, cut) |
| Insert holes in the lid tabs: Ø4 teardrops, roof toward −Y | 3 | teardrop sketch, 2 cuts |
| Pilot holes in the connector arms | 2 | sketch, cut |
| Tray joint screws: countersunk M3 along x | 10 | teardrop sketch, countersink sketch, 4 × (hole cut, 45° cone cut) |
| Engraved T I M R L | 2 | sketch (Arial text, exploded and locked, see below), cut 0.4 |
| Tick scale | 3 | sketch of 5 ticks, 2 cuts (the short and the long ticks) |
| **Total** | **95 items (37 sketches + 58 features) in 18 groups, 172 parameters** | |

All sketches are fully constrained. The run stops if any of 62 functions and assignments of `forearm_wrist_v1.py` it follows changes, or `td_edges` / `TD_CAP` of `coupler_v1.py`, or the label positions, or the number of entries of `LID_SCREWS`, `COLLAR_JOINT_SCREWS`, `WRIST_SCREWS`, `WRIST_DOWELS`. Comparison with the real STEP (`compare_step.py`, `--planes auto`) on the design as saved and reopened, plus a few extra checks in a scratch script (Booleans in pieces, precise areas, the letters):

| Check | Real (build123d) | Fusion mirror | Difference |
|---|---|---|---|
| Volume, Fusion's own / OCC precise on the real part | 25 194.161 mm³ (precise; 25 196.404 with OCC's default setting) | 25 194.267 mm³ | +0.106 (measurement: see below) |
| Material in only one part (Booleans) | | | the whole-part Boolean fails (OCC returns the whole part, also with its fuzzy tolerance), so the part was cut into 61 boxes (outside the letters' boxes) and each pair compared: **0.00000 / 0.00000 mm³ in every box** (one box by the middle tendon hole hung OCC twice and was checked as two halves) |
| Bounding box | x ±35.073, y −47.000..0, z −25.980..22.111 | same | 0.000 |
| Round faces (cylinders, cones) | 28 | 28 matched | 0.0000 axis, size, apex (5 tilted tendon holes and their 5 chamfer cones, 4 wrist screws, 2 dowels, 2 arm pilots, 2 insert teardrops, 4 joint-screw teardrops and their 4 countersinks) |
| Plane sections | 49 | | area found in only one part 0.0000 on 44 planes. compare_step's area column shows differences up to 6.2 mm²; with OCC's precise area setting the y sections agree to 0.0000 mm², z −21.171 to 0.005 and z 17.302 to 0.014, x = ±28.058 to 0.21 (they graze the lid tabs' lofted outer face at a slope of 1 in 12). On the planes through the joint and insert screws' axes (z −8.5, 6.9) OCC's section of the Fusion STEP loses most of its faces (also 0.01 mm off them, and in a 0.02 mm slab); a point test on a 0.2 mm grid in those planes finds every point on the same side in both parts (12 663 and 9 727 inside). On z ±14.5 the section Boolean fails with equal areas (0.006 mm²) |
| **Largest surface distance** | | | **0.0021 mm**, Fusion → real, at (30.749, −0.400, 14.193): the back edge of the elephant-foot chamfer; 0.0003 the other way. Sampled inside every face as well (81 points a face): real → Fusion 0.0000 mm, Fusion → real 0.0008 mm (inside the index tendon hole by the bay face) |
| The five engraved letters (inside 4 × 4 mm boxes round each, 0.9 deep) | 10.812 / 11.424 / 10.344 / 10.500 / 10.849 mm³ of material in the boxes (T I M R L) | the same | Booleans 0.00000 / 0.00000 mm³ and largest edge distance 0.00000 mm for every letter |
| Faces | 247 | 247 | 0 |

**The volume.** build123d's usual volume figure for this part (25 196.404 mm³) is OCC's default integration, and on this part it is 2.2 mm³ off: OCC's precise setting gives 25 194.161, and a fine mesh of the same STEP gives 25 194.20. Fusion's own figure, 25 194.267, is 0.106 above the precise one. It reads 25 194.457 at low and high accuracy and 25 194.267 at very high, turning the finished body with a rigid Move changes it by 0.103 (to 25 194.369, and back after a second Move), and Fusion's `body.volume` reads 25 194.46. So Fusion's figure is only good to about ±0.1–0.2 mm³ on this part (under 0.001 %), and the gap is measurement under the brief's rule: the shape checks above pass. On a scratch build of the first version (before the pad and lip fix) the volumes after each step were compared with the source's, measured on small pieces (which OCC integrates accurately): they agree to 0.00001 mm³ for the tabs, pads, arms, clips, trim, tendon holes, screws, dowels, opening and pilots, and differ only at the elephant foot (+0.244), the inner wall (−0.057), the lid cut (−0.066) and the chamfer cones (−0.015), all steps that cut through the slanted corner faces.

**The 0.0021 mm** is on the edge where the elephant-foot chamfer meets the outer shell at y −0.4. Three surfaces meet on that curve (the shell, the chamfer loft and the cutter's back face), and Fusion stores the edge as a fitted curve. It is a tenth of the 0.02 mm limit.

**The engraved letters.** build123d writes T I M R L in its default font, Arial, with `font_size` 3.0 (the font's em size; the capitals are 2.147 tall). Fusion's text height is the capitals' height, so the mirror sets it to `LABEL_SIZE × 1466 / 2048` (Arial's capital height in its own font units). build123d centres each letter on its advance width and on the font's line box; Fusion centres the letter's outline. So each letter is moved by its own small offset in font units (`ARIAL_SHIFT_*`, `ARIAL_MID`, measured on the source's letters, for example 67.5 units = 0.099 mm for R). Fusion can't report a sketch that holds live text as fully constrained (tested: not even with every corner of the text's frame fixed), so the mirror writes each letter as Fusion text, explodes it into its outline curves and locks them. **After a change to a label, re-run the mirror** (the label parameters stay in the table and say where the letters came from). The outlines are the same as build123d's (same font file, same 10 / 6 / 17 / 29 / 8 faces per letter): inside the letters' boxes the two parts are identical (Booleans and edge distances 0.00000), so the letters needed no separate tolerance after all.

**Found by the mirror:** the first mirror run showed that the source extruded the thumb-side joint pad and the little-finger-side clip lips the wrong way (down), because their outlines' normals flipped with the point order. The source was fixed in f9ec24d (`extrude(..., dir=(0, 0, 1))`) and the mirror follows it.

**What was hard through the API, and what wasn't:**
- **Points with the same coordinate.** Fusion's sketch solver refuses a distance dimension to a point drawn exactly at a coordinate other points share, or at a mirror-image position ("over constrained"), even when the points are independent (tested: two points at x −13.85 failed; the same with one 0.00001 mm off worked). Three comb points share x −13.85 and the wrist screws sit on a ±23.5 × ±14.5 grid. `_free_point()` draws each point a few thousandths of a mm off, adds its dimensions at the drawn size and then gives them their expressions, which moves the point exactly into place (checked).
- **A line from a sketch's own point to a point off its plane frees the first point** (it can then move out of the plane). So each tendon line is drawn in a third sketch between two **included** points (the wrist point from a sketch at y 0, the comb point from a sketch at y −47); then a plane square to the line carries the hole's circle. The cut runs (5 + 1) × length / 47 one way and 1 × length / 47 the other, so it spans y +1 to −6 as the source's `rod()`.
- **45° cones** (the tendon-hole chamfers and the countersinks) are circles extruded with a −45° taper from where the source's cone starts; their apex and angle match to 0.0000.
- **The source's lofts are cut and intersected with participant bodies**, so a loft that cuts the tab band never touches the collar.
- **Run time.** A saved build with the cold check takes about 74 s (66 s to build), longer than the connector waits; the script finishes anyway. Wait until Fusion is idle before the next call. If a call is cut short, `run(["forearm_wrist_v1/collar"], cold=False)` and then `_mirror.cold_check("forearm_wrist_v1", "collar")` in a second call do the same.
- **Left out:** the 4 wrist screws with their washers, the 2 dowels, the 4 tray-joint and 2 lid screws, the heat-set inserts, the sheaths, the couplers and the connector board (bought or other parts).

## Forearm wrist lid (`forearm_wrist_v1`)
Design `lid` in Odinv1 / real_history / forearm_wrist_v1, in the frame of `cad/forearm_wrist_v1/export/lid.step`: the hand frame, the lid spanning y −5 to y −47 and z 2 to 26 (it sits on the collar's side-wall tops at z 2). Fusion is Y-up, so the lid stands on its back end with its front edge (y −5) on top. **Front** looks down from the back of the hand (+Z) onto the lid's roof (the switch and LED holes); **Right** looks at the little-finger side (the lid screw's countersink); the extra **inside** picture looks up into the half-shell from below. The mirror is in the same module as the collar (`build_lid()`).

The lid is the **same loft shell as the collar, cut at the split**: its outside is the collar's outside surface (one ruled loft between two rounded rectangles, see "Forearm wrist collar"), only starting at y −5 instead of y 0, and the loft helpers (`loft_y()`, `section()`) are used as they are. The pad band and the rail trim are lofts of the same kind.

| Group (timeline) | Items | Features |
|---|---|---|
| Outer shell: one ruled loft from y −5 to y −47 | 5 | 2 planes, 2 outline sketches, loft |
| Hollow: the inner wall, a loft inset 2.5 from y −4 to y −48 (past both ends, so the shell is an open tube), cut | 5 | 2 planes, 2 sketches, loft cut |
| The half above the split kept (z 2 and up) | 2 | sketch of the box, box intersect |
| Wall pads: the side walls 1.0 thicker inside round the lid screw (y −5 … −17, z 2 … 10.5) | 9 | band = loft inset 2.45 less loft inset 3.5 (4 sketches, 2 lofts), box sketch, box intersect, join |
| Board rails: two 5 mm wide rails under the roof, 45° front end, trimmed to the outer shell | 5 | one side-view outline, 2 extrudes (one per rail), one loft intersect that trims both, join |
| Board screws: 2 × M2 self-tapping pilots Ø1.6 into the rails | 2 | sketch, cut |
| Lid screw: M3 countersunk along x through both side walls | 6 | teardrop sketch, countersink sketch, 2 × (hole cut, 45° cone cut) |
| Switch and LED holes: Ø4.0 and Ø3.1 teardrops along z up through the roof | 4 | 2 × (teardrop sketch, cut) |
| **Total** | **38 items (16 sketches + 22 features) in 8 groups, 68 parameters** | |

All sketches are fully constrained. Each group is one idea and each feature's name ends with the build123d step in brackets, for example `Trim the rails to the outer shell [rail & loft_y(-BH, YB)]`. The run stops if any of 38 functions and assignments of `forearm_wrist_v1.py` it follows changes (the lid has its own list, so a change that only touches the collar doesn't stop the lid, and the other way round), or `td_edges` / `TD_CAP` of `coupler_v1.py`, or the number of entries of `LID_SCREWS`, `SB_SCREWS` and `RAIL_X`. Comparison with the real STEP (`compare_step.py`, `--planes auto`) on the design as saved and reopened:

| Check | Real (build123d) | Fusion mirror | Difference |
|---|---|---|---|
| Volume, OCC precise (eps 1e-6) on the real STEP / Fusion's own figure | 10 874.6508 mm³ | 10 874.651 mm³ (its STEP read the same way: 10 874.6505) | **0.0000**: equal to 3 decimals. OCC's default setting reads the real STEP as 10 874.628 and the script's solid as 10 874.6315, which is why compare_step's first volume line shows +0.022 |
| Volume after every feature (the script's precise figure / Fusion) | shell 21 120.29897, half 10 140.14949, pads 10 344.14949, rails 11 033.94290, pilots 11 015.84732, lid screw's 4 cuts 10 982.60553 / 10 971.55044 / 10 938.30864 / 10 927.25355, switch 10 894.38969, LED 10 874.65083 | the same figures to 0.00001 | 0.00001 at most |
| Material in only one part (Booleans) | | | **0.0000 / 0.0000 mm³** on the whole part (also with OCC's precise volume: 0.0 / 0.0) |
| Bounding box | x ±35.073, y −47.000 … −5.000, z 2.000 … 25.980 | same | 0.000 |
| Round faces (cylinders, cones) | 8 | 8 matched | 0.0000 axis, size, apex (the 2 board-screw pilots, the switch and LED teardrop holes, the lid screw's 2 teardrop holes and its 2 countersinks) |
| Plane sections | 23 | | area found in only one part 0.0000 on every plane. compare_step's area column differs by up to 0.24 mm² on the y planes (OCC's default area on a section made of one closed spline curve); with OCC's precise setting 12 planes (the y planes, the planes through the pilots, the switch and LED holes, the lid screw's axis and z 19) agree to 0.0000 |
| **Largest surface distance** | | | **0.00000 mm**, both ways |
| Faces | 52 | 52 | 0 |

**The volume.** Unlike the collar, nothing is left to explain: Fusion's own volume (10 874.651), the real part read with OCC's precise setting (10 874.6508) and the saved Fusion STEP read the same way (10 874.6505) agree, and so do the two programs after each feature. The only figure that disagrees is build123d's default one, which is off by 0.02 mm³ on this loft-based part (10 874.628 from the STEP, 10 874.6315 from the script; the lid is symmetric but the script's two countersink cones differ by 0.007 mm³ in that reading, Fusion's are equal). `compare_step.py` now prints that precise volume under its first volume line.

**Things the lid showed:**
- **One loft cuts both rails.** The two rails are pushed out of one side-view outline (it runs up to z 40, past the roof) and one loft intersect with the outer shell trims both, because Fusion applies an intersect to every body it is given.
- **The kept half has the shell's own end faces.** The box that keeps z 2 and up spans exactly y −5 … −47, the same planes as the shell's two ends, and Fusion's intersect handles that without any run-out.
- **Switch and LED in separate sketches.** Their centres share y = −28 and Fusion's sketch solver can refuse a second dimension for a coordinate another point has (see the collar's notes), so each hole has its own sketch. Both holes run along +Z with the teardrop's roof toward −Y, drawn on an XY sketch.
- **Nothing in `build_lid()` is extruded the wrong way** (design rule 48): the rails come from `prism_yz()`, which turns a clockwise outline round itself, and every hole from `td_rod()` and `cone()`, which build their faces on a plane with a fixed direction. The lid screw's two sides cut equal volumes (33.24 and 11.06 mm³ each).
- **One thing in the source worth knowing, not a fault:** the board screws' pilots are 4.5 mm long from the board's top face. At y −26 the roof's underside is only 4.32 mm above it, so the first pilot ends 0.18 mm inside the roof (a small dimple on the underside, with 2.3 mm of roof left above it); the second ends 0.37 mm short of it. The mirror copies both.
- **Run time.** A saved build takes about 19 s (24 s with the cold check). The first time the design was saved, the cold check's reopen failed once with "Missing key for PIMOpenWorkflowTracker" (the known first-save hiccup, see the other parts); `_mirror.cold_check("forearm_wrist_v1", "lid")` alone passed.
- **Left out:** the two M3 × 8 countersunk lid screws, the two M2 board screws, the mode switch, the LED and the switch board (bought parts).

## Palm frame (`palm_frame_v1`): in progress
**In progress: the shell (job 7a), the sheath tunnels, free tendon and its mouth (job 7b) and the wire gallery (job 7c); the thumb seat and cuts (7d) to come.** Design `frame` in Odinv1 / real_history / palm_frame_v1, in the frame of `cad/palm_frame_v1/export/frame.step`: the hand frame, the wrist face at y = 0 and the fingers toward +Y. Fusion is Y-up, so the frame stands on its wrist face as it prints. **Front** looks down onto the back of the hand; **Right** looks at the little-finger side. The mirror is `palm_frame_v1/frame.py` (`build_frame()` of `cad/palm_frame_v1/palm_frame_v1.py`).

**In plain terms:** the palm frame is the biggest part, so it is mirrored in steps. The first step built the outside shape and everything that is added to it (the pad under the thumb module's screw, the four shelves the knuckle blocks sit on), then the simple holes in the wrist face and the notch at the thumb corner. The second step cuts the five round tunnels the PTFE sheaths run in, from the wrist face to each knuckle block and to the thumb's seat, plus the thumb tendon's own small hole and the countersink at its mouth. The third step cuts the wire gallery: the small channels that carry the fingertip sensors' wires from the harness slot in the wrist face to each knuckle block, and the Hall sensor's leads from the thumb module. The real script adds everything first and only cuts after that, so this partial frame is a real stage of the part. It was checked against a build123d model of exactly the same stage (`scratch/mirrors/frame_7c_src.py --partial`), not yet against the finished `frame.step`.

**Two lofts in a row.** The frame's outside is two **ruled lofts** (solids stretched straight between two outlines): from the wrist outline (62.5 × 43.3, corners R 10.8) to the palm outline at y 35 (77.7 × 26, corners R 5), then on unchanged to y 64.8. Before anything else the two lofts and the stepped front were built alone in both programs and compared. Fusion's two separate lofts, joined at the palm outline, give exactly build123d's shape: volume 133 906.8637 mm³ in both, the same 24 faces, Booleans 0, largest surface distance 0.00000 mm. The different corner radii at the two ends make no difference: as on the collar, each corner becomes a slanted (elliptical) cone.

**The tunnels.** Each tunnel follows its tendon's route from `research/calcs/tendon_routes.py`: a straight lead in from the wrist face, an R 25 arc, a straight, a second R 25 arc and a straight lead into the knuckle block's socket (the thumb's ends at its sheath tip, inside the thumb's seat). Every join is tangent. The routes are worked out by a small search (the thumb's) and a Newton solve (all five). That code uses numpy, which Fusion's Python doesn't have, so the mirror carries a plain-maths copy of it (`finger_route()`, `csc_segs()`, `route_wire()`, `thumb_route()` built on the thenar module mirror's `route()`). Checked offline against build123d, every end point, arc mid point, arc centre and radius agrees to 0.0000000002 mm or better. A tilted 3D path can't be dimensioned inside a Fusion sketch, so each route is a sketch of **locked points** computed when the mirror runs (lines between them; each arc by its locked centre and its two ends). The tunnel itself is a **pipe** of diameter `SHEATH_TUNNEL_D` along that path, so its size stays a live parameter. After a change to a route in `params/` (WRIST_*, COMB_*, SHEATH_*, BLOCK_*, MCP_*, THUMB_*), re-run the mirror.

**The sweep check came first:** the index tunnel alone and the thumb tunnel alone (it has a tiny 0.6° arc) were built in both programs and compared. Both were identical: the same 7 faces (3 cylinders, 2 tori R 25 / r 2.2, 2 end discs) with the same areas to 6 decimals, the same volume, Booleans 0, every round face 0.0000, surface distance 0.00000 mm. Because the joins are tangent, build123d's "round" corner option never acts, and Fusion's pipe gives exactly its sweep.

**The wire gallery.** Seven branches of Ø4 channel (the Hall leads' is Ø2.5), each a centreline of straight legs: the **trunk** from inside the harness slot to a hub behind the middle knuckle, four **port branches** from the hub to each knuckle block's wire port, the **thumb branch** from the hub toward the thenar module, and the **Hall lead channel** from the floor of the module's sensor groove up the thumb side into the thumb branch's end. The frame prints standing on its wrist face (+Y up), so each leg is shaped to print without support:
- a leg that runs within 45° of +Y is a plain round hole (a pipe along the leg);
- any other leg is a **pointed teardrop**: a circle with a 45° roof whose point aims along +Y as seen down the leg. In Fusion the roof's direction is not a computed angle. A +Y line at the leg's start is projected onto the plane square to the leg, the teardrop's point sits on that projection, and one roof line is dimensioned at `GAL_TD_ANGLE` (45°) to it;
- every corner (and a closed end) gets a **teardrop ball**: a sphere `GAL_BALL_R` (√2 × the channel radius + 0.02) with a 45° cone on top toward +Y, so no corner has a flat ceiling. It is a revolve of the half section about the +Y line through the corner;
- each port branch's last 3 mm narrow to Ø3 through a short cone (the "neck", whose steepness follows `PORT_NECK_FLANK` and the leg's lean), so enough wall is left beside the block's port.

The points come from `palm_layout_v0.gallery_paths()` (its trunk and thumb points are written as numbers there), the knuckle blocks' wire ports (`mcp_pin` + `WIRE_PORT`), the inward shift of the port corners (`GALLERY_CORNER_SHIFT`) and, for the Hall channel's start, the thumb's swing-axis frame (`thumb_frame.ax_frame()`). The mirror computes them in plain maths and checks them offline against build123d (`frame_7c_src.py --points`: equal to 0.000000000000004 mm). As for the tunnels, each branch's centreline is a sketch of locked points; the sizes (`GALLERY_D`, `HALL_WIRE_D`, `PORT_NECK_D`, the ball radii, the 45° angles) are live parameters. Each branch's pieces are made as separate bodies and then cut from the frame together, as build123d's `gallery_branch()` is their union. That way a piece that removes nothing on its own (the Hall channel's end ball sits inside the thumb branch's bigger one) doesn't make a failed cut. After a change of a gallery point (params' harness slot, `MCP_*`, `BLOCK_BACK`, `THUMB_*`, or the numbers in the sources), re-run the mirror.

**The one-branch check came first:** the index branch alone (a teardrop leg, a round leg, the neck, the Ø3 leg and the corner ball) built in both programs. The two were the same: the same 10 faces, box, Booleans 0, every cylinder and cone 0.0000, the sphere's centre and radius to 0.0000000000002 mm, largest surface distance 0.0005 mm. Fusion's volume (542.0740 mm³ against 542.0755) moved by more than that gap when the same pieces were joined in the other order (542.0714) or the body was turned (542.0702, 541.9922), and every piece alone equals its exact volume, so the gap is how Fusion adds up volumes, not shape.

| Group (timeline) | Items | Features |
|---|---|---|
| Shell: two ruled lofts, cut to the stepped front | 9 | 2 planes, 3 outline sketches, 2 lofts (the second joined), the stepped-front outline (top view), intersect |
| Elephant-foot chamfer 0.4 round the wrist face | 8 | the "keep" loft (wrist outline inset 0.4 at y 0 to the shell's own outline at y 0.4), 1 plane, cutter box, cutter less the keep, shell less the cutter (the collar's construction) |
| Insert pad under the thenar module's ear a | 11 | a 3D sketch of locked points (the screw axis and the 45° sweep direction), 3 planes, 3 sketches, the pad cylinder and its copy moved along the sweep (2 extrudes), the slab through the axis and the top disc swept along the sweep direction (2 sweeps) |
| Block shelves | 14 | shelf boxes (one sketch, 4 bodies), the palm outline, 4 intersects (one per shelf), hole and counterbore sketches, 4 cuts, join |
| Sheath tunnels (index, middle, ring, little, thumb) | 10 | 5 × (route sketch of locked points: lead, arc, straight, arc, lead; pipe Ø4.4, cut) |
| Wire gallery: trunk | 14 | centreline sketch (locked points and +Y reference lines), 3 round legs (pipes), 3 × (plane, half-section sketch, revolve) for the balls, cut |
| Wire gallery: index, middle, little branches | 13 each | centreline sketch (with the neck's two points), a teardrop leg (plane square to the leg, teardrop sketch, sweep), a round leg, the neck (plane, half section, revolve), the Ø3 leg, the corner ball (plane, sketch, revolve), cut |
| Wire gallery: ring branch | 11 | as the other port branches, but its first leg is round |
| Wire gallery: thumb branch | 14 | centreline sketch, 2 teardrop legs, 2 balls (a corner and the end), cut |
| Wire gallery: Hall lead channel | 22 | centreline sketch, 2 teardrop legs, 2 round legs (Ø2.5), 4 balls, cut |
| Harness slot, wrist-screw inserts, dowel holes | 6 | 3 × (end-view sketch, cut) |
| Free tendon hole | 2 | a line between two locked points (0.5 inside the thumb tunnel's end to 1 past idler 1's point on the swing axis), pipe Ø1.37, cut |
| Free tendon mouth | 4 | a sketch of locked points (where the hole meets the seat's rear wall, the wall's normal), a plane through that normal and the hole, the cone's half section (apex `MOUTH_RC` below the wall, height and top radius `MOUTH_RC + MOUTH_PAST`), revolve, cut |
| Thenar-corner notch | 2 | side-view outline, cut |
| **Total so far** | **166 items (58 sketches + 108 features, the 24 construction planes counted as features) in 18 groups, 127 parameters** | |

All sketches are fully constrained. The run stops if any of 88 functions and assignments it follows changes (in `palm_frame_v1.py`, `palm_layout_v0.py`, `finger_v1.py`, `finger_v2.py`, `thumb_rig_v0.py`, `thumb_v1.py`, `tendon_routes.py`), including the whole of `build_frame()`, every route function and every gallery function, so any edit to the frame, a route or the gallery stops it until the mirror is checked (tested offline on six gallery edits, from moving the hub by 1 mm to changing a ball's extra 0.02: each one stops the run). In a test, changing the tunnel diameter, the tendon hole's size and the mouth's sizes one after another left every step healthy and every sketch fully constrained; so did changing the gallery's diameter, the Hall channel's, the neck's, the balls' extra and both 45° angles. Comparison on the design as saved and reopened (`compare_step.py --skip-booleans --robust-deviation`, plus the box-wise Booleans of `scratch/mirrors/frame_7c_boxes.py`, `frame_7c_efboxes.py`, `frame_7c_efsub.py` and `frame_7c_subbox.py`, and the point grids of `frame_7c_boxgrid.py` and `frame_7c_planegrid.py`):

| Check | Real (build123d, same partial frame) | Fusion mirror | Difference |
|---|---|---|---|
| Material in only one part (Booleans) | | | The whole-part Boolean fails in OCC on this pair (it returns a broken shape and the retry crashes). Cut into 144 boxes (6 × 6 × 4): **0.0000 in all 134 boxes off the chamfered wrist edge and the gallery's hub**. Along the chamfered edge (7 boxes, as in 7a and 7b) the plain box Boolean fails; the fuzzy option (0.000001 mm) gives 0.0000 in 5 of them, and the 2 corner boxes split 4 × 4 × 2 give 0 in every piece. Round the gallery's hub (3 boxes) the boxes split down to 1.9 × 1.9 × 1.25 mm give 0.0000 in 92 pieces (2 of them with the fuzzy option); in the other 9, round the balls' cone tips, OCC fails even fuzzy, and a grid of points every 0.0625 mm there (185 473 points) finds 89 462 inside both parts, 96 011 outside both and none in only one |
| Bounding box | x −39.328..38.850, y 0..77.000, z ±21.551 | same | 0.000 |
| Faces | 194 | 194 in Fusion; 195 in its STEP | Fusion's STEP writes one cone of the Hall channel's third ball as two faces (see below) |
| Round faces | 94 | 94 matched (+ the second piece of that cone) | 0.0000 (the 7a and 7b faces, and 38 more from the gallery: its cylinders, the four necks' cones and the balls' 45° cones); the 12 sphere faces are not in `compare_step.py`'s list: the index branch's was checked alone (centre and radius 0.0000) |
| Plane sections | 132 | | area found in only one part 0.0000 on 124 planes. On 8 planes OCC's section fails: z −16 (as in 7a and 7b) and 7 through the gallery's hub and ball axes (z 8, 8.5, 8.62, x 8, x −30.6 and two tilted ones). A 0.4 mm point grid in those 8 finds the same 128 115 points inside both parts and none in only one |
| **Largest surface distance** | | | **0.0031 mm**, at (26.902, 0.400, 19.496): the back edge of the elephant-foot chamfer, as in 7a; 0.0025 the other way. Points sampled inside every face (8 450): 0.0000 both ways |

**The surface distance needs the projection check here.** OCC's plain point-to-face distance reports 0.1317 mm at (11.950, 58.668, −5.382), on the ring tunnel's short second bend. That point is 0.00003 mm from Fusion's torus face (worked out from the torus itself, and its projection lands inside the face), so the 0.13 is OCC's distance search missing near the torus's seam and falling back to the end of the edge. `--robust-deviation` adds that projection and reads 0.0031 mm.

**The volume.** Fusion's own figure is 128 582.384 mm³ (very high accuracy), and the real partial frame is 128 582.1975 (OCC precise). The gap of 0.19 mm³ is the same as at the end of 7b (0.19) and is measurement, not shape: Fusion reads the same finished shape as 128 584.490 at its other accuracy settings (2.1 mm³ higher), and a rigid 17° turn moves its figure again (+0.005 at very high, −0.019 at the others). What each port branch removes agrees with the source to 0.01 mm³ (index 502.402 against 502.399; the trunk, thumb and Hall steps differ only because the source cuts the harness slot and the free tendon first, the mirror after). OCC reads the Fusion STEP 1.16 mm³ low (7b: 1.12), nearly all of it in the boxes along the chamfered wrist edge, as in 7a; the rest in the hub boxes where OCC's Booleans fail.

**Things the frame showed:**
- **Coordinates shared by several points.** The four shelves, their screw holes and the wrist holes repeat coordinates and mirror images everywhere (±23.5, 89.8 for both index and ring). Fusion's solver refuses a second dimension to a point drawn exactly at such a coordinate. So every point is drawn a few thousandths of a mm off and then moved into place by its dimension (`_dim_free`, `_jpoly`), as the collar's `_free_point`.
- **The pad's 45° sweep** is a Fusion sweep along a straight line with the profile kept parallel to itself (the "parallel" orientation). That is exactly build123d's `extrude(face, amount, dir=v)` along a slanted direction. The moved copy of the pad cylinder is buried in the frame and adds nothing (true in both programs).
- **The shelves get their holes before they are joined**, as in the source (the holes are cut from the shelf bodies only, so they can never cut into the frame itself).
- **Arcs in a route sketch are drawn by their centre.** An arc through three locked points (start, middle, end) was refused as "over constrained" on the thumb's 0.6° bend, which is nearly straight. Drawing each arc by its locked centre and its two ends works for every bend. Fusion makes its own centre point for such an arc, so that point is the one locked.
- **Nothing in this part is built the wrong way** (design rule 48): the shelves' prism goes +Y as intended, the pad's prisms use an explicit direction, the notch is extruded both ways, the free tendon's rod runs between two given points, and the mouth's cone has an explicit axis (it opens toward the seat, +U, and narrows into the frame).
- **Fusion's STEP splits one gallery cone in two.** The Hall channel's ball at its third corner (−28, 32.5, 9) keeps a strip of its 45° cone that runs across the place where Fusion starts the revolve. Fusion's own body has 194 faces, like build123d's, but its STEP writes that cone as two faces (3.7375 + 0.0631 mm², the real one is 3.8002) that share a straight edge, a line on the same cone through its tip. So `compare_step.py` counts 195 faces and one Fusion round face "left unmatched": it is the second piece of an already matched cone (same tip, axis and 45°).
- **OCC's Booleans fail round the gallery's hub.** The box-wise Booleans fail in 3 of the 144 boxes, where the trunk's corner and hub balls meet five branches (x 0..15, y 25..55). Split down to 1.9 × 1.9 × 1.25 mm boxes, every piece works except 9 small ones round the balls' cone tips, where even OCC's fuzzy option fails; a 3D grid of points every 0.0625 mm in those 9 finds the same points inside both parts (see the table).
- **Pieces as bodies, then one cut per branch.** Each branch's legs, neck and balls are new bodies, cut from the frame in one Combine. A tool that removes nothing on its own (the Hall channel's end ball, inside the thumb branch's) would make a plain cut feature fail.
- **Nothing in the gallery is built the wrong way** (design rule 48): `rod_td_up` builds its teardrop on a plane whose normal is the leg's direction and extrudes along it (probed: the solid's centre is the leg's middle), the neck cone has an explicit axis, and the balls are spheres and cones with given axes.
- **Run time.** A saved build takes about 90 s, past the connector's limit (see "How to run"), and the cold check about 5 s.
- **How 7d continues:** `_frame()` calls one function per group in the source's order. A comment marks where the thumb seat, inserts, clearance cut, hub, service loop and trim (7d) go. All of them are cuts, so the shape doesn't depend on where they sit in the timeline.
- **Left out:** the 4 wrist-screw inserts, the 2 dowels, the M3 and M2 block screws, the PTFE sheaths (bought parts).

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
| battery_cradle_v1, stand_plate_v1 | 500 and 363 lines | flat faces, holes, a few 45° roofs | done (about 1.5 h for both, mostly the sketch tooling) |
| forearm_wrist_v1 (collar, lid) | 1197 lines | about 20 lofts, sweeps, chamfers | done: collar (Fusion's two-outline loft matches build123d's ruled loft exactly) and lid (same loft helpers) |
| palm_frame_v1 | 1485 lines | 5 lofts, 5 swept tunnels with R25 bends, hulls | 3–5 h; same uncertainty |

The palm frame could cost more if its lofts (more than two outlines, or outlines that don't match point for point) don't follow build123d's exactly. The way to find out is to mirror one loft first and compare it before doing the rest, as was done for the collar.

## Pictures
| Design | Iso | Front | Right | One more |
|---|---|---|---|---|
| knuckle_block | ![iso](renders/knuckle_block_iso.png) | ![front](renders/knuckle_block_front.png) | ![right](renders/knuckle_block_right.png) | ![rear face and palm side](renders/knuckle_block_iso_bottom.png) (rear face and palm side) |
| coupler | ![iso](renders/coupler_iso.png) | ![front](renders/coupler_front.png) | ![right](renders/coupler_right.png) | ![bottom bevels](renders/coupler_iso_bottom.png) (bottom bevels) |
| coupler_index | ![iso](renders/coupler_index_iso.png) | ![front](renders/coupler_index_front.png) | ![right](renders/coupler_index_right.png) | ![bottom bevels](renders/coupler_index_iso_bottom.png) (bottom bevels) |
| tab | ![iso](renders/tab_iso.png) | ![front](renders/tab_front.png) (the outline) | ![right](renders/tab_right.png) (the pin bore) | ![top](renders/tab_top.png) |
| knuckle_block_index | ![iso](renders/knuckle_block_index_iso.png) | ![front](renders/knuckle_block_index_front.png) | ![right](renders/knuckle_block_index_right.png) | ![thumb's cut](renders/knuckle_block_index_thumb_cut.png) (the thumb's cut, seen from the thumb side, the rear and the palm side; the M2 pilot beside it) |
| proximal | ![iso](renders/proximal_iso.png) | ![front](renders/proximal_front.png) (the back: cord lanes and the clamp) | ![right](renders/proximal_right.png) (pin teardrops, the heel, the relief) | ![back](renders/proximal_back.png) (the palm side) |
| distal | ![iso](renders/distal_iso.png) | ![front](renders/distal_front.png) (the back: lane, clamp, knot pocket) | ![right](renders/distal_right.png) (the curled tip, the pin teardrop, the heel) | ![back](renders/distal_back.png) (the palm side with the sensor pocket) |
| thumb_proximal | ![iso](renders/thumb_proximal_iso.png) | ![front](renders/thumb_proximal_front.png) (the back of the thumb, MCP end at the bottom: the offset MCP lane and its clamp, the IP lane and clamp, and the tilted IP-screw hole, the oval) | ![right](renders/thumb_proximal_right.png) (pin teardrops, the heel, the relief) | ![from behind the MCP end](renders/thumb_proximal_mcp_back.png) (from behind the MCP end: the pulley slot between the tongue's lugs and the offset cord lane) |
| thumb_distal | ![iso](renders/thumb_distal_iso.png) | ![front](renders/thumb_distal_front.png) (the back: lane, clamp, knot pocket) | ![right](renders/thumb_distal_right.png) (the straight tip, the pin teardrop, the heel) | ![back](renders/thumb_distal_back.png) (the palm side with the sensor pocket) |
| thumb_pulley | ![iso](renders/thumb_pulley_iso.png) | ![front](renders/thumb_pulley_front.png) (the V groove in profile) | ![right](renders/thumb_pulley_right.png) (looking along the pin: the disc and its bore) | ![other side](renders/thumb_pulley_iso_bottom.png) (the other face and the bore) |
| carrier | ![iso](renders/carrier_iso.png) | ![front](renders/carrier_front.png) (from the thumb's back, nearly along the swing axis: the glued joint face with the 2 dowel holes, the bell mouth, the cord opening and the knot cone at the bottom) | ![right](renders/carrier_right.png) (along the MCP pin: a lug with the teardrop pin hole, the hub below it) | ![back](renders/carrier_back.png) (the hub's outer end: fork slot, bell bore, the hub's curved face) |
| thenar_module_a | ![iso](renders/thenar_module_a_iso.png) | ![front](renders/thenar_module_a_front.png) (along the swing axis onto the module face: the socket, the arc groove, the stop screw's U, the Hall pocket, the lock pin's slot) | ![right](renders/thenar_module_a_right.png) (from the thumb side: ear a and its screw hole, the stop screw's exit at the top) | ![split face](renders/thenar_module_a_split.png) (the flat split face: the socket, the collar groove and its seat, the tendon bore, idler 1's pocket with its roof cone and axle, the free tendon's half groove, the two join screws' pilots and the peg hole) |
| thenar_module_b | ![iso](renders/thenar_module_b_iso.png) | ![front](renders/thenar_module_b_front.png) (along the swing axis onto the module face) | ![right](renders/thenar_module_b_right.png) (from the thumb side) | ![split face](renders/thenar_module_b_split.png) (the flat split face: the same half grooves, the join screws' clearance holes, ear b with its screw hole) |
| carrier_spigot | ![iso](renders/carrier_spigot_iso.png) | ![front](renders/carrier_spigot_front.png) (along the swing axis: the flange's joint face with the dowel holes, the bell mouth and the magnet pocket open to the rim) | ![right](renders/carrier_spigot_right.png) (side view: flange, stop tab, spigot, collar) | ![collar](renders/carrier_spigot_collar.png) (from behind the collar: the two V notches, the stop tab) |
| cradle | ![iso](renders/cradle_iso.png) | ![front](renders/cradle_front.png) (from above, front end at the top: troughs, plate slots, the thermistor pocket, the raised + and − and the two arrows) | ![underside](renders/cradle_back.png) (from below, mirrored left to right: the link, middle-tap and rear wire grooves, the thermistor lead groove and the tabs) | ![rear end](renders/cradle_iso_bottom.png) (the rear end: engraved + and −, the rear grooves) |
| stand_plate | ![iso](renders/stand_plate_iso.png) | ![front](renders/stand_plate_front.png) (the tripod face: four countersinks and the tapped hole) | ![back](renders/stand_plate_back.png) (the end-cap face: the 0.3 breaks on the holes) | ![bottom](renders/stand_plate_iso_bottom.png) (the end-cap face from an angle) |
| collar | ![iso](renders/collar_iso.png) (the wrist face: tendon holes, wrist screws, dowels, the harness opening) | ![front](renders/collar_front.png) (from the back of the hand, into the open bay: tabs, arms, clips, floor) | ![right](renders/collar_right.png) (the little-finger side: the two joint screws' countersinks) | ![bay face](renders/collar_back.png) (from behind, onto the bay face: the letters T I M R L by their chamfered tendon holes, the arms with their pilots, the harness clips with their lips) |
| lid | ![iso](renders/lid_iso.png) (the roof with the switch and LED holes and the lid screw's countersink; the lid stands on its back end) | ![front](renders/lid_front.png) (from the back of the hand onto the roof: the Ø4.0 and Ø3.1 teardrop holes, roof toward the bottom of the picture) | ![right](renders/lid_right.png) (the little-finger side: the countersunk lid-screw hole) | ![inside](renders/lid_inside.png) (from below into the half-shell: the thicker wall pads at the front edge, the two board rails with their 45° front ends and M2 pilots, the switch and LED holes) |
| frame (7a, shell only) | ![iso](renders/frame_7a_iso.png) | ![front](renders/frame_7a_front.png) (the back of the hand, fingers up: the stepped front, the harness slot at the wrist) | ![right](renders/frame_7a_right.png) (the little-finger side) | ![palm side](renders/frame_7a_palm.png) (from the palm and thumb side: the four shelves with their counterbores, the thenar-corner notch, the insert pad's cylinder) |
| frame (7c, with the wire gallery) | ![iso](renders/frame_7c_iso.png) | ![front](renders/frame_7c_front.png) (the back of the hand, fingers up) | ![right](renders/frame_7c_right.png) (the little-finger side) | ![gallery](renders/frame_7c_gallery.png) (see-through, from the back of the hand: the trunk from the harness slot up the little-finger side to the hub, the four branches to the blocks' wire ports with their necks, the thumb branch and the Hall channel coming up the thumb side, plus the 7b tunnels) |
| frame (7b, with the tunnels) | ![iso](renders/frame_7b_iso.png) | ![front](renders/frame_7b_front.png) (the back of the hand, fingers up: the tunnel ends in the blocks' rear faces) | ![right](renders/frame_7b_right.png) (the little-finger side) | ![tunnels](renders/frame_7b_tunnels.png) (see-through, from the back of the hand: the five tunnels from the wrist face to the blocks and the thenar seat, the free tendon's hole and its countersunk mouth on the thumb side) |

## Files
| File | What |
|---|---|
| `_mirror.py` | Shared mirror helpers (see "Shared code"). |
| `mirror_all.py` | Re-runs every mirror or a named list, with the cold check: `run(names=None, cold=True)`. |
| `compare_step.py` | Comparison of any real STEP with a Fusion STEP (runs in build123d). |
| `knuckle_block_v1/knuckle_block_v1.py` | Mirror of `cad/knuckle_block_v1`: design `knuckle_block`. `build()`, `open_saved()`, `shots()`. |
| `coupler_v2/coupler_v2.py` | Mirror of `cad/coupler_v2`: designs `coupler`, `coupler_index`, `tab`. `build(name)`, `open_saved(name)`, `shots(name)`. |
| `palm_frame_v1/palm_frame_v1.py` | The `palm_frame_v1` mirror's entry (what `mirror_all` imports): passes each design on to its own module. Designs so far: `knuckle_block_index`, `frame` (in progress). |
| `palm_frame_v1/knuckle_block_index.py` | Mirror of `index_block()` in `cad/palm_frame_v1`: design `knuckle_block_index`. |
| `palm_frame_v1/frame.py` | Mirror of `build_frame()` in `cad/palm_frame_v1`: design `frame`, in progress (shell, job 7a; tunnels, free tendon and mouth, job 7b). `build()`, `open_saved()`, `shots()`, `scratch(step, keep_open, trace)`, `loft_check(step)` (the two lofts and the stepped front alone), `sweep_check(digit, step)` (one tunnel alone), `route_sketch()` (a path of lines and arcs through locked points); plain maths: `pad_frame()`, `mcp_pin()`, the routes (`finger_route()`, `thumb_route()`, `csc_segs()`, `route_wire()`, `tunnel_paths()`, `free_values()`). `python -I study/real_history/palm_frame_v1/frame.py --hashes` prints the source hashes, `--values` the pad's frame, `--routes` the ported routes as JSON. |
| `finger_v2/finger_v2.py` | Mirror of `cad/finger_v2`: designs `proximal`, `distal`. `build(name)`, `open_saved(name)`, `shots(name)`, and the builders for reuse: `make_proximal()`, `make_distal()`, `clamp_cut()`, `sources()`. |
| `thumb_v1/thumb_v1.py` | The `thumb_v1` mirror's entry (what `mirror_all` imports): passes each design on to `thumb_links` or `thumb_carrier`. Designs so far: `thumb_proximal`, `thumb_distal`, `thumb_pulley`, `carrier`, `carrier_spigot`. `build(name)`, `open_saved(name)`, `shots(name)`. |
| `thumb_v1/thumb_links.py` | Mirror of the thumb's links and pulley in `cad/thumb_v1` (`make_proximal()`, `make_distal()`, `make_pulley()`); reuses `finger_v2`'s builders. |
| `thumb_v1/thumb_frame.py` | The thumb frames (`fork_frame()`, `ax_frame()`), the moves into the hand frame (`place()`, `translate()`, `frame_sketch()`) and the camera directions (`look()`), shared by every `thumb_v1` mirror. |
| `thumb_v1/thumb_carrier.py` | Mirror of the carrier's two pieces in `cad/thumb_v1` (`make_carrier()`, `make_spigot()`): designs `carrier`, `carrier_spigot`. Also `SwingFrame`, `knuckle0()`, `hub_surface_y()` (plain maths, also run in plain Python) and `scratch(name)` (a build in an unsaved document, for trying changes). |
| `thumb_v1/thumb_module.py` | Mirror of the thenar module in `cad/thumb_v1` (`make_module()` + `split_halves()`): designs `thenar_module_a`, `thenar_module_b`. Also `route()` and `module_values()` (plain maths, also run in plain Python: `python -I study/real_history/thumb_v1/thumb_module.py` prints them, `--hashes` prints the source hashes) and `scratch(name, step, keep_open, stop_after)` (a build in an unsaved document that prints Fusion's volume after each cut). |
| `battery_cradle_v1/battery_cradle_v1.py` | Mirror of `cad/battery_cradle_v1`: design `cradle` (`build_full()`). `build(name)`, `open_saved(name)`, `shots(name)` and `scratch(name, step, keep_open, trace)` (a build in an unsaved document; `trace=True` prints Fusion's volume after every feature). |
| `stand_plate_v1/stand_plate_v1.py` | Mirror of `cad/stand_plate_v1`: design `stand_plate` (`build_plate()`). Same entry points; `scratch(name, step, keep_open)`. |
| `forearm_wrist_v1/forearm_wrist_v1.py` | Mirror of `cad/forearm_wrist_v1`: designs `collar` (`build_collar()`) and `lid` (`build_lid()`). `build(name)`, `open_saved(name)`, `shots(name)` (the lid's four views are `lid_shots()`), `scratch(name, step, keep_open, trace)`, `loft_check(step)` (the main loft alone), and the loft helpers both designs use: `loft_parameters()`, `W(y)`, `T(y)`, `half_in(y)`, `floor_in(y)`, `section(y, inset)`, `loft()`, `loft_y()`. `python -I study/real_history/forearm_wrist_v1/forearm_wrist_v1.py --hashes` prints the source hashes. |
| `renders/` | The pictures above, `<design>_<view>.png`. |
