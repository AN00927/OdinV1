# The study hand

## In plain terms
The real Odin parts (`cad/`) are exact, printable and complicated, and their Fusion copies are plain shapes with no history. The **study hand** is a set of simpler versions of the same parts, built natively in Fusion so that each one has a short, readable timeline you can step through. They keep the real interfaces: pin holes, joint widths, tendon lines, screw positions, link lengths, all taken from `params/odin_params.py`. Everything else is drawn more simply. They are for learning how each part works and then modelling your own version. They are **not for printing**.

Each part has:
- a **Fusion design** in project **Odinv1**, folder **study_hand**;
- a **script** in `fusion/` that builds that design (the source: re-run it after a params change);
- a **study sheet** `<part>.md`: what the part does, why each timeline group is there, the dimensions that matter, what was simplified, a check against the real part, "model it yourself" steps and self-check questions;
- **screenshots** in `renders/`.

## Parts
| Part | Fusion design | Script | Study sheet | Status |
|---|---|---|---|---|
| Finger proximal link | `finger_proximal` | `fusion/finger_proximal.py` | [finger_proximal.md](finger_proximal.md) | Built (9 own timeline items, 15 with its bought parts), checked against the real STEP |
| Finger distal link | `finger_distal` | `fusion/finger_distal.py` | [finger_distal.md](finger_distal.md) | Built (11 own items, 14 with its bought screw; the one palm-side fillet is also what lets the pinch show the real 0.138 mm tip gap), checked against the real STEP |
| Knuckle block | `knuckle_block` | `fusion/knuckle_block.py` (`build()`) | [knuckle_block.md](knuckle_block.md) | Built (10 own items, 19 with its 4 bought parts), checked against the real STEP |
| Knuckle block, index variant (1 insert + M2 pilot + the thumb's clearance) | `knuckle_block_index` | `fusion/knuckle_block.py` (`build("index")`) | [knuckle_block.md](knuckle_block.md) | Built (13 own items, 22 with its bought parts), checked against the real STEP |
| Assembly: the whole arm (palm frame grounded, 4 blocks on rigid joints, 4 fingers with MCP + PIP joints, the thumb with swing, MCP and IP joints, the wrist collar and lid, 5 couplers on sliders with 4 pull tabs, the forearm layout) | `study_hand_assembly` | `fusion/study_hand_assembly.py` | [study_hand_assembly.md](study_hand_assembly.md) | Built (62 rows in 10 groups, 28 joints); clash-free in the working poses (open, pinch, key, swing ¼–¾, fist 90/85 with the thumb lateral) apart from screw shanks in their pilots, with the pinch tips 0.138 mm apart as in the real hand; the wrist end, couplers (at any travel) and forearm are clash-free; every pin axis matches `palm_frame_v1`'s assemblies to 0.0000 mm |
| Palm frame (wrist face, 4 knuckle shelves, 5 sheath tunnels, thumb seat, ear b pocket) | `palm_frame` | `fusion/palm_frame.py` | [palm_frame.md](palm_frame.md) | Built (17 own features, 44 rows with the bought parts and the sheath trims), checked against the real STEP; the real blocks sit on its shelves |
| Thumb base: thenar module (one block, 2 ears) | `thumb_module` | `fusion/thumb_module.py` | [thumb.md](thumb.md) | Built (11 own items, 19 with 2 screws + washers), checked against the real STEPs |
| Thumb carrier (hub, spigot, MCP fork) + pin, pulley, retaining ring | `thumb_carrier` | `fusion/thumb_carrier.py` | [thumb.md](thumb.md) | Built (12 own items, 18 with its bought parts), checked against the real STEPs |
| Thumb proximal link | `thumb_proximal` | `fusion/finger_proximal.py` (`build("thumb")`) | [thumb.md](thumb.md) | Built (11 own items, 21 with pin + 2 screws), checked against the real STEP |
| Thumb distal link | `thumb_distal` | `fusion/finger_distal.py` (`build("thumb")`) | [thumb.md](thumb.md) | Built (10 own items, 13 with its screw), checked against the real STEP |
| Wrist collar (bulkhead + U-channel bay, lid-screw tabs) + 4 wrist screws, 2 inserts | `wrist_collar` | `fusion/wrist_collar.py` | [wrist_end.md](wrist_end.md) | Built (11 own items, 20 with its bought parts), checked against the real STEP; fits the study palm frame (`fusion/wrist_check.py`) |
| Wrist lid (the bay's top half-shell) + 2 lid screws | `wrist_lid` | `fusion/wrist_lid.py` | [wrist_end.md](wrist_end.md) | Built (10 own items, 16 with its screws), checked against the real STEP |
| Coupler: U clevis with its pin holes and loop slot + the steel pin (index's plain-pin version is a note) | `coupler` | `fusion/coupler.py` | [coupler.md](coupler.md) | Built (6 own timeline items, 8 rows with the bought pin), checked against the real STEPs |
| Coupler pull tab (plate with its ring hole and pin bore; the assembly turns it per digit, none for index) | `coupler_tab` | `fusion/coupler_tab.py` | [coupler.md](coupler.md) | Built (4 own timeline items), checked against the real STEP; 5 couplers + 4 tabs placed in the study collar's bay with no overlap (`fusion/coupler_check.py`) |
| Forearm layout, **layout only, provisional** (shell, cartridge with 5 drive slots, 5 motors + spools, 2 cells, 2 boards, end cap) | `forearm_layout` | `fusion/forearm_layout.py` | [forearm_layout.md](forearm_layout.md) | Built (30 timeline rows in 6 groups, one component each), checked against `forearm_layout_v0_assembly.step`; meets the collar at y −47, 0 overlaps (`fusion/layout_check.py`) |
| Overlay: the study assembly with the real designs from Odinv1 (palm_frame_v1 assembly_open_opp, forearm_wrist_v1 assembly_with_hand, forearm_layout_v0 assembly) laid over it in the same frame, see-through red, in a component "REAL (from Odinv1)" you can switch off | `study_vs_real` | `fusion/study_vs_real.py` | [study_hand_assembly.md](study_hand_assembly.md#study-vs-real) | Built (no joints); every real body matched to a study body by its box: nothing out of place, every difference over 1 mm is a known simplification |

## How to read a design in Fusion
- **Timeline** (bottom bar): one named group per idea, in modelling order. Expand a group to see its sketches and features. Drag the marker back to watch the part build up.
- **Modify > Change Parameters**: every size. Names from `params/odin_params.py` keep their name, value and status tag (`[PROVISIONAL]`, `[DEFAULT]`, ...) in the comment. `[STUDY]` parameters are local to the design: either a relation between params (the expression shows it) or a value copied from the real part's script, with the reason. Change one and the model rebuilds (but the next script run resets it: change `params/` for real changes).
- **Bought parts** (pins, screws, inserts, the sheath end) are their own components inside the part that holds them fixed, "ground to parent" so they move with it in the assembly.
- **The assembly** links the part designs in. After a part's script is re-run, open the assembly and click "out of date" on the toolbar to load the new version (re-running the assembly script does this too).
- **Which way is up:** Ahaan's Fusion is Y-up. Each finger link uses the real part's finger frame: the joint pin on the X axis through the origin, the finger pointing +Y, the back of the finger +Z. So the **Front** view looks at the back of the finger with the fingertip pointing up the screen, and the **Right** view shows the side profile with the back of the finger on the left and the palm side on the right. The knuckle block uses the same finger frame (the dowel is the X axis), and so do the thumb's two links (the thumb's MCP pin on the X axis; `thumb.md` gives where that frame sits in the hand). The coupler and its tab use the coupler's own frame (the pin is the X axis, the tendon line the Y axis, +Z the side the slot opens toward). The thumb module and carrier, the wrist collar, the wrist lid and the forearm layout use the hand frame, like their real STEPs (for the wrist end: Top view = the wrist face, Bottom view = into the bay from behind, Front view = down on the lid; the forearm layout: Front = the back of the forearm with the hand's side up the screen, Right = the side with the wrist at the top). The assembly uses the hand frame (+X toward the little finger, +Y toward the fingertips, +Z the back of the hand), so there too Front = the back of the hand, fingers up, and Right = the side view with the palm on the right.

## How to re-run a part
The scripts run inside Fusion through the Fusion connector (`mcp__fusion__fusion_mcp_execute`, featureType `script`). Paste only this loader, with the part name in it:

```python
import sys, importlib
P = r'c:\Users\Ahaan\OdinV1\OdinV1\study\simple_hand\fusion'
if P not in sys.path:
    sys.path.insert(0, P)
import _common                           # shared helpers first: reload them before the part
importlib.reload(_common)
import finger_proximal                   # the part module to run
importlib.reload(finger_proximal)

def run(_context: str):
    finger_proximal.build()               # add finger_proximal.shots() for new screenshots
```

For the wrist lid and for the forearm layout, import and reload `wrist_collar` before `wrist_lid` or `forearm_layout` (they share the collar's outside and its parameters). For the thumb and for the assembly, also import and reload `thumb_geom` after `_common` (and `thumb_module` before `thumb_carrier`, which uses its polygon helper). The assembly also needs `coupler_check` imported and reloaded after `_common` (it places the couplers). `study_vs_real` needs only `_common`. The thumb links: `finger_proximal.build("thumb")`, `finger_distal.build("thumb")`.

What a run does:
- It opens the design if it exists, clears its timeline and parameters, rebuilds it and saves **a new version**, so links to it (the assembly) stay valid. The data file is never deleted. A design that doesn't exist yet is created in study_hand.
- It closes other study_hand documents first (saved ones only). It stops if any other document is open: close yours first.
- It ends with a report: feature count, group names, any unhealthy feature, any sketch not fully constrained (the build stops before saving if there is one), and body volumes.
- `<part>.measure()` prints the holes and side faces used for the check against the real part.
- The assembly script also has `set_pose(name)` (the poses in its study sheet), `pose(mcp, pip, digit)`, `thumb_pose(swing, mcp, ip)`, `coupler_travel(digit, mm)`, `clash(pose, regions)` (Fusion's interference analysis by region; the region `"whole"` checks every part in one run), `tip_gap()`, `fit(pose, path)` (data for the check against the real assemblies), `shots()` and `where()`. Its build needs every part design built first, and **no other Fusion document open** (the assembly records which version of each part it links to: a part document that was already open and had been re-saved can make that record stale, and the assembly then opens with broken links; close everything, build, then close everything and open it again to check). `study_vs_real` has `build()`, `compare()` (each real body against the study body it stands for), `dump()` and `shots()`.

`fusion/_common.py` holds the shared helpers (parameters with tags, open/clear/save, `open_existing` to open a design just to look at it, groups, constrained sketches, features such as `extrude_span` that start and end at chosen heights, bought parts, screenshots, report, `own_count`). Later parts add helpers there without changing the existing ones.

**How simple is a part?** The aim is about 8–12 timeline items of the part's own (sketches count), with the bought parts (pins, screws, inserts, sheaths) kept inside each design on top of that. One sketch should make several features: outlines that share an edge in one side-profile sketch, extruded to different widths, give a body and its tongue in two steps.

## Folder
| Path | What |
|---|---|
| `fusion/_common.py` | Shared helpers, imported by every part script |
| `fusion/<part>.py` | One script per Fusion design, with `build()`, `shots()`, `measure()` (the finger link scripts also build the thumb links: `build("thumb")`) |
| `fusion/thumb_geom.py` | The thumb's 3D layout from params (swing axis, fork frame, trim plane, tendon points); builds nothing |
| `fusion/thumb_check.py` | Thumb fit check on the study palm frame (Fusion Booleans on copies, nothing saved): `check()`, `scene(dphi, c, d)` |
| `fusion/wrist_check.py` | Wrist end fit check on the study palm frame (Fusion Booleans on copies, nothing saved): `check()`, `export_steps(dir)`, `scene()` + `shots()` |
| `fusion/coupler_check.py` | The five couplers and four tabs in the study collar's bay, placed the way the assembly inserts them (Fusion Booleans and minimum distances on copies, nothing saved): `matrix(digit, travel)` (where the `coupler` design goes), `tab_matrix(digit, travel)` (where `coupler_tab` goes; `None` for index), `frame`, `coupler_frame`, `tab_frame` (the same in mm), `scene()`, `report()`, `shots(tag)` |
| `fusion/study_vs_real.py` | The overlay design: the study assembly and the real designs from Odinv1 laid over each other: `build()`, `compare()`, `dump()`, `shots()` |
| `fusion/layout_check.py` | Forearm layout fit check against the study collar and lid (nothing saved): `overlaps()`, `scene()`, `gaps()` |
| `<part>.md` | Study sheet per part |
| `renders/<part>_<view>.png` | Screenshots: `front` (back of the finger), `right` (side), `iso`, `back` or `iso_bottom` (palm side); `assembly_open_<iso|front|right|palm>`, `assembly_closed_<iso|right>` (fingers 90/90, thumb lateral), `assembly_pinch_<palm|left>` and `assembly_key_<palm|left>` (`palm` = from the palm and thumb side; the open and closed ones include the wrist end and the forearm layout, pinch and key hide them); `study_vs_real_<iso|front|hand_iso|hand_palm>` (the overlay, `hand_*` with the forearm layouts switched off); the palm frame uses `dorsal`, `palm_side`, `thumb_side`, `wrist_face`, `iso`, `iso_bottom`; `thumb_on_frame_<pose>_<view>` shows the thumb on the palm frame (`back` = palm side, `left` = thumb side); the wrist collar and lid use `wrist_face` (Top view), `bay_side` (Bottom view), `dorsal` (Front view), `thumb_side`, `iso`, `iso_bottom`, and `wrist_end_on_frame_<view>` shows them on the palm frame (with `lid_off_*`); the coupler and the coupler tab use `front`, `right`, `iso`, `top`, `iso_bottom` (as `coupler_<view>` and `coupler_tab_<view>`) and `coupler_in_bay_inserted_<iso_behind|comb_end|above>` shows the five couplers and four tabs in the bay; the forearm layout uses `iso`, `iso_bottom`, `side` (Right view), `above` (Front view), `elbow_end` (Bottom view) |
