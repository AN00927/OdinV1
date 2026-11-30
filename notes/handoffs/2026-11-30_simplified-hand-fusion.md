# Handoff: the simplified "study hand", built in Fusion with real history

_Written 2026-11-30 (session 12, cloud) for a **local** Claude Code session on Ahaan's computer with Fusion open and the Fusion connector on (`mcp__fusion__fusion_mcp_execute`). The cloud session can't reach Fusion, so it wrote this handoff and nothing else. Read `notes/STATUS.md` first; the measurement work in `2026-11-28_after-release.md` is unchanged and still waits on Ahaan._

## 1. What Ahaan wants, in his words and answers
- The real parts are very complex and hard to follow. As an exercise, he wants **simpler versions with the same ideas**: the same placement, holes and joints, drawn more simply. They don't have to be fully working or polished.
- **Use:** he studies your model, takes measurements off it, then **models his own version from scratch**. So the models are teaching material. The point is how readable they are, not how complete.
- **Scope:** the **whole hand, roughly**. Every main part, but **not "10 blocks"**: there should be some real complexity, while staying clearly simpler than the real parts.
- **Detail level:** between "level 1" (a block at the real size with the holes and pins that matter) and "level 2" (plus the features that meet the next part), **chosen part by part**.
- **Fits:** simple, but the parts **should fit each other**. Use the real interface dimensions from `params/`.
- **On screen only.** No printing, so ignore printability (supports, teardrops, overhangs, elephant foot).
- **Readable, scrollable Fusion history.** Every one of his current Fusion files is a plain imported body (see `tools/fusion_sync.py`: STEP upload, direct modelling). He wants a timeline he can step through. Later, maybe the real parts too (§7).

## 2. Can the Fusion connector give real history? Yes.
`mcp__fusion__fusion_mcp_execute` with featureType `script` runs Python **inside Fusion with the full Fusion API** (`adsk.fusion`). `tools/fusion_sync.py` already works this way. A script can create everything a person can in the UI, and it all lands in the timeline:
- **user parameters** (Modify > Change Parameters), with expressions and comments;
- sketches with **dimensions and constraints**;
- extrudes, revolves, holes (real Hole features), fillets, chamfers, patterns, mirrors, lofts and sweeps;
- **components** and **joints**: revolute joints with limits, so the fingers can be dragged through their range;
- **names on every feature and sketch**, and **timeline groups** (Timeline > Group) with a name.

The current files have no history because they were **uploaded STEP files**, which are only shapes. build123d (the code CAD the repo uses, and the build123d-mcp) is excellent for exact parametric parts, measuring, clash checks and export. But it can't write a Fusion timeline: its output is always a plain solid. So the study hand must be **built natively in Fusion through the connector**, not in build123d.

**Before building anything:** run a tiny test script. Make a user parameter, a dimensioned sketch, one extrude and one named timeline group, then check in Fusion that the history and parameters show up and are editable. Tell Ahaan if anything doesn't behave as expected (e.g. sketch dimensions not driven by parameters).

## 3. What to build
**Fusion location:** project **Odinv1**, new folder **`study_hand`**, one design per part plus one assembly design `study_hand_assembly` (parts inserted as linked components, joined with joints). Keep the existing Odinv1 folders untouched.

**Repo location:** new folder `study/simple_hand/` (add it to CLAUDE.md's folder table):
- `fusion/<part>.py`: the Fusion script that builds each part. It must be re-runnable: it deletes and rebuilds its own design, or refuses if one exists.
- `fusion/_common.py` text pasted at the top of each script. The connector runs pasted text, so imports between scripts may not work: test it, and if they don't, copy the shared helpers into each script.
- `<part>.md`: the **study sheet** (§5).
- `README.md`: what the study hand is, the part list, and how to re-run it.

Model each part in the **hand frame** (D-024, `params/README.md`): +X toward the little finger, +Y distal (toward the fingertips), +Z dorsal (back of the hand), origin on the wrist plane. Fusion's view default may be Y-up: set the design so that this frame reads naturally, and say in the README which way is up.

## 4. The parts and how simple each one is
**Rule for every part:**
- **Interfaces are real:** pin diameters and positions, screw holes, hole spacing, the wrist outline, knuckle positions, sheath sockets and tendon lines. They come from `params/odin_params.py`, the same numbers as the real parts, as **Fusion user parameters with the same names** (`PIN_D`, `FINGER_L_PROX`, `BLOCK_W`, ...). Each parameter's comment keeps its tag, e.g. "[PROVISIONAL] from odin_params.py".
- **Everything else is simplified:** boxes, cylinders and straight lines instead of lofts and curves, with round numbers. Each simplification is listed on the study sheet ("real part: tapered loft; here: straight box").
- **Not too simple:** each part keeps the 3–8 features that explain how it works.

Below is a starting proposal. Check it against each real part's README and renders (and the real STEP in Odinv1), then adjust it. Ask Ahaan if in doubt.

| Part (real source) | Keep (real dims) | Simplify or drop |
|---|---|---|
| **Finger: proximal + distal links** (`cad/finger_v2`) | Link lengths `FINGER_L_PROX`, `FINGER_L_MID` + `FINGER_L_TIP` with the fixed 20° tip bend (`FINGER_DIP_FIXED`). Ø3 pin holes at MCP/PIP with their dorsal offsets (`MCP_PIN_DORSAL_OFFSET`, `PIP_PIN_DORSAL_OFFSET`). Tongue and fork at the PIP (`KNUCKLE_LUG_T`, `LUG_SIDE_GAP`). Palm-side tendon hole at the moment arms `R_MCP`/`R_PIP`. One return-cord groove + one M2 clamp hole per link. Width and depth at base and tip. | Tapered lofts become straight boxes with a taper cut or a fillet. Drop the PTFE liners, teardrop holes, pad pocket and side lanes. Heel stops become simple flat stop faces. One fillet for the fingertip. |
| **Knuckle block** (`cad/knuckle_block_v1`) | `BLOCK_W`, `BLOCK_BACK`. The fork with the Ø3 dowel at the MCP. Tendon channel along the tendon line to the rear sheath socket (`BLOCK_SOCKET_DEPTH`, PTFE outside diameter). 2 × M3 holes on the palm side. The shelf notch. | Cord groove becomes one straight slot + screw hole. Wire port becomes a plain hole. No inserts modelled, just the holes. |
| **Palm frame** (`cad/palm_frame_v1`) | The wrist face: outline, `WRIST_SCREWS`, `WRIST_DOWELS`, `WRIST_HARNESS_SLOT`. The 4 block shelves at `MCP_Y` + `MCP_Y_OFFSETS`, `FINGER_PITCH`, with their M3 holes. Sheath tunnels from the wrist face to each block socket. The thumb seat with its 2 M3 holes. | The organic lofted shell becomes a filleted box or a 2–3-section loft (`PALM_WIDTH`, `PALM_THICKNESS`). Tunnels become straight lines or a single arc each (keep ≥ `SHEATH_BEND_R_MIN` if curved). Drop the Hall channel, chamfers and the wire channels (or one simple slot). This is the hardest part: it's fine at "level 1.5". |
| **Thumb** (`cad/thumb_v1`) | The swing axis and its position (`thumb_frame()` in params). The spigot `THUMB_SPIGOT_D` in its socket. Hub `THUMB_HUB_R`. The two ears with M3 holes. The thumb's two links reuse the simplified finger links (thumb lengths). | The thenar module is one block, not two clam halves. Carrier is one piece. The retaining collar becomes a simple groove + ring. Pulley is a plain cylinder. Drop the click-stop plunger and the Hall. |
| **Forearm wrist end: collar + lid** (`cad/forearm_wrist_v1`) | The wrist face matching the palm frame (screws, dowels, harness slot). 5 tendon holes where the sheaths stop. Bay floor and side walls. The lid's 2 screws. | The bay becomes a simple U channel. The lid is a plain half-shell. Drop the connector board, switch and LED features, or show them as one boss each. |
| **Couplers ×5** (`cad/coupler_v2`) | The U clevis with its Ø2 pin hole and loop slot. The 5 positions in the bay at the open stop. | One shape used 5 times. Pull tabs become a simple ring on the pin. Index's plain pin is noted, not modelled. |
| **Forearm, rest** (`cad/forearm_layout_v0`, `drive_v0`, `battery_cradle_v1`) | Shell stations (`FOREARM_STATIONS`), the drive cartridge's 5 drive slots, 2 cells, 2 boards. **Level 1 only:** motors and the forearm thickness are still unmeasured (T0, Q14). | Blocks and cylinders. Mark it clearly "layout only, provisional". |

**Internals as separate parts (Ahaan, 2026-11-30).** Model the bought and internal parts too, each as its own component, whenever that helps show how the part works. Keep them simple: cylinders, boxes, a helix for a spring.
- **Joints:** steel dowels and pins.
- **Fasteners:** screws (M2, M3, M4) and heat-set inserts.
- **Tendon path:** PTFE sheaths and liners, the tendon itself (a thin swept line along its route), the elastic return cords, crimp sleeves.
- **Thumb:** the pulley, the idler axle, the ball-plunger spring and ball, the magnet and the Hall sensor.
- **Forearm:** motors and spools (drive_v0 sizes), the 18650 cells, the battery contacts with their spring, the boards and the connector.

Each one sits where the real one sits. Give its sizes as parameters, tagged DEFAULT until measured (the T0 list), and list them on the part's study sheet. Skip any that would only add clutter, and say which were skipped.

**In the assembly**, add revolute joints with limits: MCP and PIP 0–90° (`FINGER_ROM_*`) and the thumb swing. Ahaan can then drag a finger closed and watch the parts move. Add one finger first and pattern it ×4 at the knuckle positions.

## 5. How the history must read (this is the deliverable)
- **One timeline group per idea**, named in plain words in the order a person would model it. For example, finger proximal link:
  1. "Body: base box"
  2. "MCP joint: pin hole + rounded end"
  3. "PIP joint: fork for the next link"
  4. "Tendon path: palm-side hole"
  5. "Return cord: back groove + clamp hole"
  6. "Finish: fillets"
- **Every sketch is fully constrained** (black in Fusion), and **every dimension uses a user parameter** or a simple expression (`PIN_D + CLEAR_PIN_RUNNING`). No unexplained numbers. A one-off number becomes a local parameter with a comment.
- **Names on everything:** sketches ("SK MCP side profile"), features, bodies, components.
- **Short timeline:** about 8–25 features per part. If a part needs more, it's not simplified enough.
- **Study sheet per part** (`study/simple_hand/<part>.md`), plain language as in CLAUDE.md:
  - "In plain terms": what the part does and what it connects to;
  - the timeline group list with one sentence each on **why** that feature exists;
  - a table of the 5–10 dimensions that matter: name, value, tag, where it comes from;
  - a table of what was simplified from the real part;
  - **3–5 suggested "model it yourself" steps**, plus a few self-check questions for Ahaan (e.g. "Why is the MCP pin hole 2.1 mm toward the back of the finger?" with the answer from the calcs).
- Take screenshots in Fusion (several angles, the assembly open and closed) and put them in `study/simple_hand/renders/`.

## 6. Order of work and where to stop
1. **Connector test** (§2). Report to Ahaan.
2. **Pilot: finger links + knuckle block + their assembly with joints.** Show Ahaan, and ask whether the level, the history style and the study sheet are right **before** doing the rest. Expect changes.
3. Palm frame, then thumb, wrist end, couplers, rough forearm. Then the full assembly.
4. **Fit check:** in the assembly, measure that the interfaces line up: pins in holes, blocks on shelves, wrist face to collar, frame screws to collar screws. Then overlay the real STEP from Odinv1 for each part and compare the interface positions. Report any mismatch rather than hiding it.
5. Commit the scripts, study sheets and screenshots. Update `notes/STATUS.md`, CLAUDE.md's folder table, and write the next handoff.

**Stop** after the pilot if Ahaan hasn't answered, and at the end of step 5.

**Models (per CLAUDE.md):**
- **Main session on Opus:** deciding what to keep per part and judging geometry is judgement work.
- **Subagents only after the pilot sets the pattern:** Sonnet (high effort) can then write one part's script and study sheet from a clear brief. Opus for the palm frame and thumb.
- **One subagent at a time;** review each part in Fusion before the next.

## 7. The real parts with history: one test part for now
Ahaan does want real history on the real parts eventually. **For now, one test part is enough** (below). Weigh these before going further:
- **It's big.** The real parts have lofts, swept tunnels, many small cut features and checks that run in build123d. Rebuilding one in Fusion is many times the work of a study part, and lofts/sweeps through the API need care.
- **Two sources of truth.** Today `params/` + the build123d scripts are the source, and every check, export and document reads them. A Fusion-native copy would go stale at the next change, unless Fusion becomes the source for that part, which would break the check chain.
- **The test (do it in this handoff, after the study hand):** rebuild **one** real part natively, e.g. `knuckle_block_v1` (small, important). Time it, compare it to the STEP (volume, hole positions), and let Ahaan judge whether the history is worth keeping in sync. One middle option: a script per real part that rebuilds its **main features** in Fusion from `params/`, re-run after each change. Fusion is then a readable mirror, while build123d stays the source and keeps the checks.

## 8. Practical notes
- **Fusion setup:** Fusion running with *Preferences > General > API > Fusion MCP Server* on. Close other documents before running, because scripts act on the active document.
- **Repo path on Ahaan's PC:** `c:\Users\Ahaan\OdinV1\OdinV1` (from `tools/fusion_sync.py`).
- **If the Fusion data API fails** with "InternalValidationError ... folders", wait and retry. It came back by itself last time.
- **Commits:** Ahaan Nigam (`Ishaannigam27@gmail.com`) as sole author, no co-author lines, short plain subjects.

## 9. Separate job: tidy up the Fusion project (Ahaan asked, 2026-11-30)
Ahaan sees in-between files in Odinv1. For example, some assemblies are fully contained in later ones, and some parts were replaced by later versions (finger_v0/v1, coupler_v1, palm_layout_v0's knuckle block, thumb_rig_v0). He wants to clear them out, but **not whole v1 parts**.
- **It's safe in principle:** every Odinv1 file is a plain body made from a STEP in `cad/*/export/`. The repo stays the source, so a deleted Fusion file can be re-uploaded. Check whether Ahaan has made any Fusion files of his own that reference these (drawings, his own assemblies) before removing anything.
- **Do it as a separate job, in this order:**
  1. List every file in Odinv1 with its folder and date.
  2. Match each one against the repo: current, superseded, or contained in a later assembly. Use the READMEs and DECISIONS.
  3. Show Ahaan the proposed list and **get his OK on it**.
  4. **Move the files to an `_archive` folder rather than deleting them.** Check what Fusion's trash keeps and for how long before any real delete.
- **Then update `tools/fusion_sync.py`:** otherwise its next run re-uploads every missing STEP. Take archived folders out of `FOLDERS`, or add the files to `SKIP`.
