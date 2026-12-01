# Brief: the simplified "study hand" in Fusion (session 13, local)

_Written by the main session, 2026-11-30, from `notes/handoffs/2026-11-30_simplified-hand-fusion.md` (read it: §1 what Ahaan wants, §4 the per-part keep/simplify table, §5 how the history must read). This brief adds what the connector test settled and the conventions every study-part script follows. Each job appends a line to **Progress** as it finishes a step, and the main session adds an **Outcome** entry after reviewing each job._

## 1. Connector test results (main session, 2026-11-30): all of §2 of the handoff works
Tested with `mcp__fusion__fusion_mcp_execute` (featureType `script`) on Fusion 2706.1.17:
- User parameters with expressions (`PIN_D + CLEAR_PIN`) and comments; sketch dimensions driven by them (`dim.parameter.expression = "BLOCK_W / 2"`); a parameter edit rebuilds the model.
- Fully constrained sketches (check `sketch.isFullyConstrained`), extrudes, a real Hole feature from a sketch point, names on sketches, features, bodies and components, named timeline groups.
- Components (`occurrences.addNewComponent`), an as-built revolute joint on a hole's circular edge, with 0–90° limits; driving `jointMotion.rotationValue` moves the part.
- Saving into the new folder **Odinv1 / study_hand** (it exists now, empty), and inserting a saved design into another as a **linked** component.

**Gotchas found (follow these):**
- The root component can't be renamed (it takes the document name).
- `sketchLines.addTwoPointRectangle` adds **no** horizontal/vertical constraints: add them, or the sketch stays blue.
- Timeline **group** rows report `healthState` 5. Check the features inside the groups, not the group rows.
- `occurrences.addByInsert(dataFile, matrix, True)` fails with "InternalValidationError : group" **unless the host design has been saved first.** Save the assembly, then insert.
- Closing a document invalidates other `Document` handles: re-query `app.documents` after each close.
- Data-API calls are slow (each file's date or author is a network call). A script that walked all of Odinv1 with dates timed out on the connector **but kept running inside Fusion**, and the next script sent on top of it **crashed Fusion**. Rules: keep data-API work small; after a connector timeout, wait about a minute and check with a read-only `document open` query before sending anything else.
- **If Fusion crashes** (connector says ECONNREFUSED, `Get-Process Fusion360` shows nothing): start the launcher the Start-menu shortcut uses, `%LOCALAPPDATA%\Autodesk\webdeploy\production\6a0c9611291d45bb9226980209917c3d\FusionLauncher.exe` (the launcher inside the newest build folder fails with "Error Launching Streamed Application"). Fusion takes about a minute; wait until port 27182 answers and a read-only `document open` query works (if the tools vanished, a ToolSearch for "fusion" reconnects them), note it under Progress, and carry on. Unsaved work is lost, which is one more reason the scripts are the source.
- Ahaan's Fusion uses **Y-up** (default modeling orientation = 0).
- **Only one Fusion session per account.** If Fusion opens on another computer with Ahaan's account, this one shows "Session Suspended" and every connector call times out. Ask Ahaan to close the other one, then restart Fusion here. After a restart, a "Recovered Documents" dialog can block the connector until it's closed (Esc).

## 2. How the scripts run: a short loader, the repo files are the source
The connector runs pasted text, but that text can import modules from disk. So the real scripts live in the repo and **only this loader is pasted** (it also keeps the agent's context small):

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
    finger_proximal.build()
```

`print()` output from the modules comes back as the tool's output. Exceptions come back with a traceback (don't catch them).

## 3. `_common.py` (job 1 writes it; later jobs may add helpers but not change existing behaviour silently)
- **Parameters straight from `params/odin_params.py`.** It has no imports, so `_common` adds `c:\Users\Ahaan\OdinV1\OdinV1\params` to `sys.path` and imports (and reloads) it. No hand-copied numbers.
  - `param(name)` adds a Fusion user parameter with the **same name** and the module's value. The comment is `[TAG] <short source comment> (params/odin_params.py)`, with the tag parsed from that name's line in the source file.
  - For a derived value that is an expression of other params in the source, prefer a Fusion expression (`PTFE_LARGE_OD + 0.4 mm`) so Ahaan sees the relation.
  - `local(name, expr, why)` adds a one-off study value, comment `[STUDY] <why>`. No unexplained numbers anywhere.
- **Re-runnable designs in Odinv1 / study_hand.** `open_or_create(name)`: if the design exists, open it, move the timeline marker to 0, `deleteAllAfterMarker()`, delete all user parameters, rebuild, and save **a new version**. That keeps the assembly's links valid. **Never delete the data file.** If it doesn't exist, create it (parametric, mm) and `saveAs` into study_hand.
- `group(name)`: a context manager that records the timeline index and makes a named group on exit.
- Sketch helpers: a constrained rectangle (with H/V constraints), a circle with diameter and position dimensions, and dimensions set by expression. **Fail loudly** (raise) if a sketch ends not fully constrained.
- `screenshot(path, view)`: set the camera to a standard or iso view, fit, and save with `app.activeViewport.saveAsImageFile`, straight to `study/simple_hand/renders/`. Don't pull screenshots into context except to spot-check one.
- `report()`: print the feature count, the group names, any unhealthy feature, any sketch not fully constrained, and body volumes. Every build ends with it.

## 4. Frames, names, internals
- **Each part design uses the real part's own export frame**, so the real STEP (in Odinv1 and in `cad/*/export/`) overlays directly. Finger links and knuckle block: the **finger frame** (MCP pin = X axis through the origin, finger +Y, back of the finger +Z), as in `cad/finger_v2/export/proximal.step`, `distal.step` and `cad/knuckle_block_v1/export/knuckle_block.step`. Check whether `distal.step` sits at its assembled place (PIP at `FINGER_L_PROX`) or at its own origin, and match it. For other parts, read the part's README for its export frame.
- **The assembly** uses the hand frame (D-024): origin on the wrist plane, +X toward the little finger, +Y distal, +Z dorsal. Fusion is Y-up, so **Front view = looking at the back of the hand, fingers pointing up**. Say so in the README.
- **Design names** (in study_hand): `finger_proximal`, `finger_distal`, `knuckle_block`, then `palm_frame`, `thumb`, `wrist_collar`, `wrist_lid`, `coupler`, `forearm_layout`, and `study_hand_assembly`.
- **Names on everything:** sketches "SK …", features in plain words, bodies, components. Internals named with their size, e.g. "Dowel Ø3 × 16 (MCP)", "M2 × 4 countersunk (PIP cord clamp)".
- **Internals** (handoff §4 "Internals as separate parts"): each bought part is its own sub-component, **inside the design of the part that holds it fixed** (a pressed pin goes with the part it's pressed into, a clamp screw with its link, a heat-set insert with its block). Check the real READMEs to see which part holds each pin. Moving joints exist only in the assembly. Shapes stay simple: pins = cylinders; screws = head + shank, no threads; insert = sleeve; liner = tube; cord or tendon = a thin sweep along its line, or one cylinder per straight run. Sizes come from params, or are tagged `[DEFAULT] until measured (T0)`. The study sheet lists what was skipped.
- **Timeline length and detail (Ahaan, 2026-12-01: "still a little too complex"; he chose "fewer features only"):** each printed part's **own** timeline is about **8–12 features**. Its bought parts (pins, screws, inserts, sheaths) stay inside the part's design as now and don't count toward that.
  - **Keep:** the body, the joints (pin holes, fork and tongue), every hole, slot or socket that meets another part (screw holes, sheath sockets, the tendon's path), and one or two features that show how the part works.
  - **Drop or merge:** heel stops and stop faces as separate features (draw them into the main profile sketch, or drop them); flexion reliefs; cord lanes and grooves (keep just the clamp or anchor hole); countersinks, seats and drill points (plain holes); knot pockets; sensor pockets; teardrops; all fillets but one or two that change the look. Put several outlines in one sketch where one extrude can make them.
  - Each dropped feature gets one line in the study sheet's "simplified" table.

## 5. Jobs (one at a time, the main session reviews, commits **and pushes to origin/main** after each before the next; Ahaan, 2026-12-01)
**Ahaan, 2026-12-01: don't stop at the pilot. Build every part, the full assembly and the optional extras (the real-part history test, §7 of the handoff).** Questions for him are collected at the end and don't block the build.

| Job | Model | Owns | Status |
|---|---|---|---|
| 1. `_common.py` + finger links | Opus high (sets the pattern) | `fusion/_common.py`, `finger_proximal.py`, `finger_distal.py`, their study sheets, `README.md`, `renders/finger_*` | **done** (commit 65df868) |
| 2. Knuckle block (+ index variant) + pilot assembly | Opus high (keep/simplify judgement, joints) | `knuckle_block.py` (with the index variant, M2 second screw, as a build option or its own design `knuckle_block_index`), `study_hand_assembly.py` (pilot: 1 block + 1 finger at middle's MCP in the hand frame, MCP + PIP revolute joints with limits; written so job 7 extends it to the whole hand), `knuckle_block.md`, `study_hand_assembly.md`, `renders/knuckle_*`, `renders/assembly_*` | **done** (eaec685) |
| 3. Palm frame | Opus high (hardest part, level 1.5) | `palm_frame.py`, `palm_frame.md`, `renders/palm_frame_*` | **done** |
| 3b. Simplify the done parts | Sonnet xhigh (clear drop list in §4) | rebuild `finger_proximal`, `finger_distal`, `knuckle_block` (+index) at the §4 level, update their study sheets and renders, re-run `study_hand_assembly` + its clash check and interface check | — |
| 4. Thumb | Opus high (swing axis from `thumb_frame()`) | `thumb_module.py` (one block for the two thenar halves), `thumb_carrier.py` (one piece + collar + pulley), thumb links by re-using the finger link builders with the thumb lengths (designs `thumb_proximal`, `thumb_distal`), `thumb.md`, renders | — |
| 5. Wrist collar + lid | Opus high (must meet the palm frame's wrist face) | `wrist_collar.py`, `wrist_lid.py`, `wrist_end.md`, renders | — |
| 6. Coupler + forearm layout | Sonnet xhigh (level 1, clear brief) | `coupler.py`, `forearm_layout.py` (marked "layout only, provisional"), `coupler.md`, `forearm_layout.md`, renders | — |
| 7. Full assembly + fit check | Opus high | extends `study_hand_assembly.py`: 4 fingers at the knuckle positions (`MCP_Y_OFFSETS`, `FINGER_PITCH`), the thumb with its joints, wrist end, 5 couplers, forearm; fit check of every interface; overlay of each real STEP from Odinv1; screenshots open and closed | — |
| 8. Real-part history test (handoff §7) | Opus high | `study/real_history/knuckle_block_v1.py`: rebuild the real `knuckle_block_v1` natively in Fusion from `params/` (main features), time it, compare with the STEP (volume, hole positions), write up whether it's worth keeping in sync | — |
| Wrap-up | Main | STATUS, CLAUDE.md folder row, handoff, final commit | — |

**Every job:** don't commit (the main session commits); keep one Fusion document open at a time; log progress below; end with a report: what was built; per part the group names and feature count; fully constrained yes/no; interface dimensions checked against params and the real part; deviations from this brief; open issues.

## Progress
- 2026-11-30 (main): connector test done (§1); `study_hand` folder created in Odinv1; Fusion crashed once on a project walk and was restarted.
- job 1: `_common.py` written and tested; `finger_proximal` built (22 features, 7 groups + 1 lone fillet, all sketches fully constrained) and saved in study_hand. Next: screenshots + interface check, then finger_distal, study sheets, README.
- job 1: `finger_distal` built (20 features, 7 groups, all sketches fully constrained) and saved; screenshots of both links in `study/simple_hand/renders/`. Next: re-run test of proximal (open + clear + new version), interface table, study sheets, README.
- job 1: done. Re-run test passed (finger_proximal now v2, links stay valid). Interface check against the real STEPs: every pin hole, tendon line, clamp, width, depth, tongue and slot matches; only the proximal's relief roof is 0.1 mm lower (simplified). Study sheets `finger_proximal.md`, `finger_distal.md` and `study/simple_hand/README.md` written. finger_proximal is left open in Fusion (saved).
- job 2: `knuckle_block` (26 features, 6 groups + 1 lone feature, all sketches fully constrained, 10.66 cm³) and `knuckle_block_index` (27 features; build("index")) built and saved in study_hand, screenshots `renders/knuckle_block*_*.png`. `_common.py` got new helpers (direction-aware extrudes, `plane_at`, `has_radii`, `name_new_part`, nested `param` keys). Loader note: import + reload `_common` BEFORE importing the part module (a stale `_common` breaks `from _common import ...`). Next: interface check vs the real STEP, then the assembly.
- job 2: interface check of both blocks against the real STEPs done (all interfaces match; relief roof 0.1 lower, no liner/teardrops/cross slot/thumb cut). `study_hand_assembly` built (middle finger: block grounded at (-9.75, 91.8, 2.1), proximal + distal linked, as-built MCP and PIP revolute joints 0-90 deg, +angle = flexion), clash check at 0/0, 45/45, 90/90, 90/0, 0/90: only the 3 intended screw-in-pilot overlaps. Found and fixed: bought parts made after a design's first component were not "ground to parent", so in the assembly the proximal's clamp screw stayed behind; `_common.finish()` now grounds every internal occurrence to its parent, and knuckle_block(_index) and finger_proximal were re-run (new versions, same geometry). The assembly refreshes out-of-date links on insert. All Fusion documents closed. Next: study sheets + README.
- job 2: done. Study sheets `knuckle_block.md` and `study_hand_assembly.md` written, README part list updated. Every Fusion document is closed (all saved).
- job 3 (2026-12-01): re-planned to the new level (own timeline 15: wrist-face sketch, top-view sketch, palm extrude, 1 fillet, taper loft, wrist-face cut, shelf join, 5 tunnel pipes, seat pipe, 2 mount-hole pipes; bought parts in sub-components). `fusion/palm_frame.py` written (not yet run); `_common.py` got new helpers (fixed/3D sketch points, include, rounded_rect, extrude_from, pipe_path, loft_join, profile_centroid). Real frame.step interface numbers measured in build123d. **Blocked:** Fusion shows "Session Suspended" (another session on Ahaan's account, machine DE-24-135TE-04); "Check again" doesn't restore it. An unsaved scratch document (Untitled) is open in Fusion: close it without saving before the next run.
- job 3: Fusion back. `palm_frame` built and saved in study_hand: 16 own timeline items (the 3D lines needed their own sketch: a sketch that also holds 3D curves stops reporting its 2D geometry as fully constrained), 37 items with bought parts, 5 groups, all 5 sketches fully constrained. A "Recovered Documents" dialog after the restart blocked the connector until closed. Screenshots `renders/palm_frame_*.png`. Next: interface check, block fit check, study sheet.
- job 3: done. Interface check against frame.step (build123d on both STEPs): wrist outline, screw/dowel/slot positions, tendon entry points, tunnel exits, front steps, shelf tops, shelf holes, thumb-mount insert holes and the thumb sheath stop all match (no chamfer/counterbores/gallery; wrist holes one depth 6.5; finger tunnels straight + 10 mm lead). Real knuckle blocks at the 4 knuckles: 0.000 mm3 overlap, notch on the shelf top, rear on the step, insert/M2 axes on the shelf holes. Study sheet `palm_frame.md`, README part list updated. All Fusion documents closed (palm_frame saved).

## Outcome
- **Job 1 (2026-12-01, main):** accepted. Renders checked (proximal iso, distal side: the tip bends palm-ward). Main-session calls on its open questions: the clamp screw head flush with the back face is enough detail (the real 0.6 mm recess goes on the simplification table); the fingertip sensor pocket stays out (listed as dropped); 20–22 features per link is the right level for links, and simpler parts should land nearer 8–15.
- **Job 2 (2026-12-01, main):** accepted. Closed-finger render checked. Calls on its questions:
  - The block's 26 features are fine: 16 are the block itself, the rest are its bought parts, which explain how it's held and fastened.
  - The MCP and PIP joints stay separate, so Ahaan can pose each one. A fixed coupling would be wrong anyway: the real finger is underactuated, so how far each joint bends depends on the load. Job 7 may add an optional Fusion motion link, switched off, as a demo.
  - `_common.finish()` now grounds every bought part to its parent (Fusion only did it for the first one). Any part with bought parts must be built through it.
  - The loader in §2 now matches the README: reload `_common` before importing the part.
- **2026-12-01, Ahaan:** the parts are still a little too complex. New level in §4 (8–12 own features, bought parts kept in each design). Job 3 got it mid-run. **Job 3b** (after job 3) redoes finger_proximal, finger_distal and knuckle_block(+index) at this level, and re-runs the assembly and its clash check.
- **Job 3 (2026-12-01, main):** accepted. Iso render checked. Calls on its questions:
  - 16 own features is fine: the extras are the tunnel pipes and mount holes, and each one meets another part.
  - The finger tunnels stay straight with a 10 mm lead into each socket. Their kinks (20/13/2.5/17°) go on the simplification table; no R25 arcs.
  - The 1 % volume gap between Fusion and the STEP export doesn't matter.
  - Fusion was suspended once because Ahaan's account had Fusion open on another PC (DE-24-135TE-04). After a restart, a "Recovered Documents" dialog blocked the connector until Esc. Both go in the brief §1 gotchas.
