# Brief: Fusion mirrors of every real part, with full history (session 14, local)

_Written by the main session, 2026-12-01, from `notes/handoffs/2026-12-01_real-part-mirrors.md` (read it: §1 what a mirror is, §4 acceptance, §5 Fusion gotchas). Ahaan's call (Q24): mirror all the real parts. Each job appends to **Progress** as it finishes a step; the main session adds an **Outcome** entry after reviewing each job, then commits and pushes before the next job starts._

## 1. Read first (every job)
1. `study/real_history/README.md`: the pattern, how to run it, how it was checked.
2. `study/real_history/knuckle_block_v1.py` (or its new place after job 1) and `study/real_history/compare_step.py`.
3. `notes/briefs/2026-11-30_study-hand.md` §1 (connector gotchas), §2 (the loader), §3 (`_common.py` helpers). The helpers in `study/simple_hand/fusion/_common.py` are shared with the study hand: **add helpers, don't change existing behaviour** (the study hand's scripts must still rebuild unchanged).
4. The real part's build123d script and README in `cad/<folder>/`.
5. This brief's Progress and Outcome sections (earlier jobs' lessons).

## 2. What every mirror must meet (handoff §4)
- **Same shape as the real STEP** (`cad/<folder>/export/<part>.step`, the part frame, not a `_print` pose):
  - volume equal to 3 decimals by **Fusion's own figure** (OCC volumes of Fusion STEP exports can be wrong on lofts: use plane sections there);
  - bounding box identical;
  - every cylinder or cone matched, axis and diameter deviation ≤ 0.001 mm;
  - largest surface deviation ≤ 0.02 mm (report the number and where it is).
  - If something can't meet this, stop and say so in your report (don't loosen the check yourself).
- **Fully constrained sketches**, every dimension a parameter or an expression. `params/` values keep their names and tags (`_common.param`); constants that only live in a build123d script are read from it at run time (`[CAD]` tag); computed values are Fusion expressions checked against the source's own value; the run stops if the source's list of cuts changes (the knuckle pattern's `check_tool_list`). The few inline numbers you must copy by hand get a `[CAD]` parameter with a comment naming where they come from.
- **One named timeline group per idea**; features named in plain words ending in the build123d key in brackets, e.g. `Tendon channel [channel]`.
- **Bought parts left out** (pins, screws, inserts, sheaths, cells, contacts).
- **3–4 renders** per part in `study/real_history/renders/<part>_<view>.png` (iso, front, right, one more that shows the part's key feature).
- **Cold check:** after building, close every document, reopen the saved design and check the timeline is healthy and the sketches are still fully constrained.
- **README row** in `study/real_history/README.md` per part: timeline items, groups, parameters, largest deviation against the STEP, run time, what was left out. Keep the README's existing plain-language style (CLAUDE.md "team-facing documents").

## 3. Layout (job 1 sets it up; later jobs follow it)
- **Repo:** `study/real_history/<cad folder>/<part or folder>.py`, one module per cad folder (it may build several designs). Shared code in `study/real_history/_mirror.py` (the source-constant reader, `cad()`, `check_same()`, the cut-list check, saving into nested Fusion folders, `open_saved`, `measure`, `shots`). `knuckle_block_v1.py` moves to `study/real_history/knuckle_block_v1/` and uses `_mirror.py`.
- **`study/real_history/mirror_all.py`**: one loader target that re-runs every mirror (or a named list) and prints one line per design (items, groups, parameters, volume, seconds).
- **`compare_step.py`** takes any part: `compare_step.py <real.step> <fusion.step> [--planes auto|<list>]`. `auto` cuts sections at several fractions of the box on each axis plus the axis of every round face. Keep the knuckle block's 17 planes reproducible (`--planes knuckle` or similar).
- **Fusion:** Odinv1 / real_history / `<cad folder>` / `<part>`, the part named like its STEP (`coupler`, `coupler_index`, `tab`, ...). The existing design `real_history/knuckle_block_v1` moves into `real_history/knuckle_block_v1/` and is renamed `knuckle_block` if the API allows a move and rename without breaking it (`DataFile.move`, `DataFile.name`); otherwise build a fresh one there and archive the old one to `_archive/real_history` (never delete a data file).
- **Loader** (final form, set by job 1; paste this, changing only the call in `run`):
```python
import sys, importlib
for P in (r'c:\Users\Ahaan\OdinV1\OdinV1\study\simple_hand\fusion', r'c:\Users\Ahaan\OdinV1\OdinV1\study\real_history'):
    if P not in sys.path:
        sys.path.insert(0, P)
import _common, _mirror
importlib.reload(_common); importlib.reload(_mirror)
import mirror_all
importlib.reload(mirror_all)

def run(_context: str):
    mirror_all.run(["coupler_v2"])      # run() = every mirror; ["coupler_v2/tab"] = one design; cold=False skips the cold check
```
  A part module is `study/real_history/<cad folder>/<cad folder>.py` with `FOLDER`, `DESIGNS`, `build(name)`, `open_saved(name)`, `shots(name)`; `mirror_all.module(folder)` imports it as `<folder>.<folder>`; add the folder to `mirror_all.MIRRORS`. STEP export for the comparison: `m = mirror_all.module("coupler_v2"); m.open_saved("coupler"); _mirror.measure(r"<scratch>\fusion_coupler.step"); _mirror.close_all()` (README "How to check"). Copy `coupler_v2/coupler_v2.py` as the pattern: `sources()` (`M.load` + `M.check_fingerprint` per build function, or `M.check_keys` for a tool dict), `cad()` / `check_same()` / `M.param_key()` parameters, `M.teardrop(..., roof=±1, cap=...)`, `M.edges()` + `M.need()` to pick fillet/chamfer edges, `M.chamfer(..., tangent=True)`. Renders: `<design>_<view>.png`.

## 4. How to work
- **Fusion connector:** `mcp__fusion__fusion_mcp_execute`, featureType `script`; if its tools are missing, `ToolSearch` "fusion" reconnects them. Fusion runs locally with no other document open. **Never send a script while another is still running**; after a connector timeout wait about a minute and send a read-only query before anything else. If Fusion crashed (ECONNREFUSED, no `Fusion360` process), restart it with `%LOCALAPPDATA%\Autodesk\webdeploy\production\6a0c9611291d45bb9226980209917c3d\FusionLauncher.exe`, wait for port 27182, press Esc on a "Recovered Documents" dialog if one blocks, log it under Progress and carry on.
- **build123d comparison:** `uv run --no-project --python 3.12 --with build123d python study/real_history/compare_step.py ...` from the repo root (≈ 20 s). Temporary STEP exports go in the scratchpad or a `scratch/` folder (gitignored), not in `cad/`.
- **Don't edit** `cad/`, `params/` or `Inputs/`. If a real part's script has something a mirror can't read cleanly, say so in the report; the main session decides.
- **Don't commit**; the main session reviews, commits and pushes.
- Log each finished step under **Progress** (one line, with numbers), so a usage-limit stop can resume.
- **End with a report:** per part, the groups and item counts, parameters, the comparison numbers (Fusion volume, OCC volumes, box, round faces, sections, surface deviation and where), the run time, what was left out and why, gotchas found, open questions.

## 5. Jobs (one at a time; the main session reviews, commits and pushes after each)

| Job | Model | Owns | Status |
|---|---|---|---|
| 1. Shared tooling + `coupler_v2` | Opus high: sets the generalised pattern every later job copies | `_mirror.py`, `mirror_all.py`, `compare_step.py`, knuckle block moved, `coupler_v2/coupler_v2.py` → `coupler`, `coupler_index`, `tab` | **done** (dd38f12) |
| 2. Index knuckle block | **Opus high** (changed by the main session: the variant's extra cut is the thumb's clearance cut, a union of many tilted swing envelopes from `palm_layout_v0.thumb_clearance_cut()` plus `service_loop()`, moved into the block frame; finding and mirroring exactly the pieces that touch the block is 3D judgement work) | `palm_frame_v1/knuckle_block_index.py` (re-using the knuckle mirror's builder, without insert_0) → design `knuckle_block_index` in real_history/palm_frame_v1 (its STEP is `cad/palm_frame_v1/export/knuckle_block_index.step`) | **done** |
| 3. Finger links | Sonnet xhigh: the pattern is set; teardrops and chamfers on chosen edges are mechanical | `finger_v2/finger_v2.py` → `proximal`, `distal`, written so the thumb links (job 4a) can call it with the thumb lengths | — |
| 4a. Thumb links + pulley | Sonnet xhigh: re-uses job 3's builders; the pulley is a revolve | `thumb_v1/thumb_v1.py` (part 1) → `thumb_proximal`, `thumb_distal`, `thumb_pulley` | — |
| 4b. Thumb carrier + thenar module | Opus high: tilted 3D axes from `thumb_frame()`, two-piece parts | `thumb_v1/thumb_v1.py` (part 2) → `carrier`, `carrier_spigot`, `thenar_module_a`, `thenar_module_b` | — |
| 5. Battery cradle + stand plate | Sonnet xhigh: mostly prismatic | `battery_cradle_v1/` → `cradle`; `stand_plate_v1/` → `stand_plate` | — |
| 6. Wrist end | Opus high: lofts; first job where Fusion may not match exactly | `forearm_wrist_v1/` → `collar`, `lid`. **Build the collar's main loft first and compare its sections before the rest.** If Fusion can't match it within §2, stop and report (the main session asks Ahaan whether a documented tolerance is OK) | — |
| 7. Palm frame | Opus high: lofted shell and swept tunnels with R25 bends | `palm_frame_v1/` → `frame`. Same rule: one loft first, compare, stop and report if it can't match. May be split into 7a (shell and lofts) and 7b (tunnels, seats, holes) if it grows large | — |
| Wrap-up | Main | `.claude/skills/fusion-sync/SKILL.md` line (re-run a part's mirror in the same commit as a build123d change), STATUS, CLAUDE.md folder row, handoff, final commit | — |

Stop rule (handoff §6): after all rows, or earlier if a lofted part can't match its STEP within tolerance; report that to Ahaan before mirroring the other lofted part.

## Progress
- 2026-12-01 (main): brief written; Fusion started locally (it was not running at session start); check-in jobs set for 3:01 and 8:05 daily (session-only) to resume a job stopped by a usage limit.
- job 1 (2026-12-01): `_mirror.py`, `mirror_all.py`, generalised `compare_step.py` written (compare self-test coupler.step vs itself: all 0, 23 auto planes, 11 s); `knuckle_block_v1.py` moved to `study/real_history/knuckle_block_v1/` and ported; `coupler_v2/coupler_v2.py` written (not yet run). Fusion: `real_history/knuckle_block_v1` moved with `DataFile.move` + renamed with `DataFile.name` to `real_history/knuckle_block_v1/knuckle_block` (versions kept, v3). Next: re-run the knuckle block and compare.
- job 1: knuckle_block re-run through `mirror_all.run(["knuckle_block_v1"])`: 26 items (12 sketches + 14 features), 8 groups, 75 parameters, Fusion volume 10 549.322, 24.1 s (first open of the moved file), cold check OK. compare_step `--planes knuckle`: OCC 10 549.321 / 10 549.322, box identical, 16/16 round faces 0.0000, 17 sections <= 0.0004 mm2, largest surface deviation 0.010 mm (anchor seat lip, (1.833, -19.487, 5.660)): same as before. Renders retaken as `renders/knuckle_block_*.png`. Gotcha: a "Recovered Documents" dialog (an old Untitled from 08:19) popped up during an open and blocked the connector (timeouts) until Esc; the script then finished on its own.
- job 1: `coupler` built first try: 14 items (5 sketches + 9 features), 4 groups, 29 parameters, 6.5 s; Fusion volume 47.2187 = OCC real 47.2187; compare_step (auto, 23 planes): box identical, 46/46 faces, 20 round faces 0.0000 (Fusion's STEP writes the 4 tori as B-splines: compare_step now matches such a face by area + centre and measures face-to-face distance: 0.00000), sections 0.0000, surface deviation 0.00000 mm both ways. The lip chamfer with tangent chain follows the source's chain (round the end fillets and down the slot's end edges) exactly.
- job 1: `coupler_index` (13 items: 4 sketches + 9 features, 4 groups, 28 parameters, 5.1 s; Fusion 48.0118 = OCC 48.012) and `tab` (7 items: 2 sketches + 5 features, 2 groups, 20 parameters, 4.0 s; Fusion 92.3656 = OCC 92.366) built first try; compare_step: boxes identical, all round faces 0.0000, every section 0.0000, surface deviation 0.00000 mm both ways for both. Next: full mirror_all run with cold check, renders, README.
- job 1: done. Full `mirror_all.run()` (both mirrors, cold check on): knuckle_block 13.3 s, coupler 6.5 s, coupler_index 6.1 s, tab 5.2 s, 46.3 s in all; cold check all OK (healthy, fully constrained, same volume on reopening). Renders `renders/coupler_*`, `coupler_index_*`, `tab_*` (4 each). README rewritten for all mirrors (table per design, loader, how to check); loader block above in its final form. `_common.py` unchanged (nested folders via a temporary swap of `_common._study_folder` inside `_mirror.in_folder`). All Fusion documents closed.
- job 2: touch analysis (build123d, block frame, scratch script): the current source rebuilds `knuckle_block_index.step` exactly (10 520.2594 mm3, xor 0). The thumb's clearance cut removes **85.67 mm3** from the block (not ~29). Pieces that touch: the hub (30.3 mm3 alone), the lug cylinder at swing steps 0-18 (36.06..124.16 deg), the sector disc at steps 10-26 (80.11..163.32), the knuckle box at steps 0-3 (step 3: 0.009 mm3), the flexion sweep at 36.06/38.06/40.06 (all 6 pieces) and at 163.32 (rotated box + sector 3). Clear: lugs 19-26 (closest 0.012 mm at 163.32), discs 0-9 (closest 0.20), boxes 4-26 (closest 0.58), the other lateral-sweep pieces (>= 7.0), `service_loop()` (2.38 mm: removes nothing). Every step's carrier piece (lug+disc+box) touches somewhere, so the mirror patterns the source's 27 swing steps whole. The fork frame at any phi is the phi0 frame turned about +u by phi-phi0 (checked to 1e-15), so the steps are a Fusion circular pattern about the swing axis.
- job 2: `palm_frame_v1/knuckle_block_index.py` (+ dispatcher `palm_frame_v1/palm_frame_v1.py`, `mirror_all.MIRRORS`), knuckle builder gained `make(skip={"insert_0"})`, `_mirror` gained `load(keep=)`, degree values in `cad()`/`check_same()`, `source_hash()`/`check_sources()`/`check_assignments()`. First build OK: 46 items (18 sketches + 28 features), 14 groups, 112 parameters, Fusion volume 10 520.261 (source 10 520.2594), 20.6 s, folder real_history/palm_frame_v1 created. Next: STEP compare.
- job 2: knuckle_block_index compare (auto, 50 planes): box identical, 33/33 round faces 0.0000 (incl. 17 tilted lug cylinders R7.1 and the M2 pilot + 59 deg cone), booleans 0.0000 only-real / 0.0013 only-Fusion (the knuckle block's known anchor lip), sections <= 0.0014 mm2, surface deviation 0.010 mm real->Fusion at the anchor seat (1.833, -19.487, 5.660), 0.000 the other way. Fusion volume 10 520.2607 (source 10 520.2594, +0.0013 = the lip). OCC volume of the Fusion STEP reads 10 520.232 (-0.027) even at eps 1e-9, but mesh volumes (tol 0.0005) agree to 0.001 (10 520.2701 / 10 520.2712): an OCC integration artefact on Fusion's STEP, as the brief warns. Next: re-run knuckle_block + cold check.
- job 2: done. knuckle_block re-run with the refactored builder: 26 items, 8 groups, 75 parameters, 10 549.322, 11.7 s, compare `--planes knuckle` unchanged (16/16 round faces 0.0000, 17 sections <= 0.0004, largest deviation 0.010 mm at the anchor lip). Final `mirror_all.run(["palm_frame_v1"])`: knuckle_block_index 21.4 s, cold check OK (healthy, 18 sketches fully constrained, same volume). Swing axis hidden in the pictures; renders `knuckle_block_index_{iso,front,right,thumb_cut}.png` (`_mirror.shot_from` for the custom thumb-side view). README row + section. All Fusion documents closed.

## Outcome
- **Job 1 (2026-12-01, main):** accepted. The coupler comparison was re-run in the main session: PASS on every line, 0.00000 mm. Iso render checked. Calls:
  - The knuckle block's 0.001 mm³ volume "FAIL" in the summary is the known 0.01 mm anchor lip (the source's cone overlap). It is accepted as before; no change to the mirror.
  - The verbose full-run output stays as it is; the one-line-per-design summary at the end is enough.
  - The pattern is confirmed: later jobs use `_mirror.py` (`check_keys`/`check_fingerprint`, `teardrop`, `chamfer`, `in_folder`, `cold_check`) and add their module to `mirror_all.MIRRORS`.
- **Job 2 (2026-12-01, main):** accepted. The comparison was re-run in the main session: box, 33/33 round faces and sections pass; the largest deviation is 0.010 mm at the anchor lip (as knuckle_block). The thumb_cut render was checked: the stepped swing scallop on the palm-side corner matches the source's union of discrete steps. Calls:
  - **The whole source cut is built** (all 27 swing steps as an exact circular body pattern, the flexion sweeps, and the service-loop room that cuts nothing today), not only the touching pieces. It is exact and doesn't depend on a touch analysis that a params change could invalidate.
  - The OCC volume line (−0.027 mm³) is a measurement artefact on Fusion's STEP: the Booleans find only the 0.0013 mm³ lip, and Fusion's own volume differs by +0.0013. Accepted, as for knuckle_block.
  - The thumb frame placed by locked points (re-run the script after a `THUMB_*` change) is accepted; the README says so.
  - Correction: the thumb's cut removes 85.67 mm³ from the block (the "29" in the study-hand notes was something else).
