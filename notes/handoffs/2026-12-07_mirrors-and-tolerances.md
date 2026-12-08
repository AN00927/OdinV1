# Handoff: real-part mirrors (jobs 4b to 7) and the PLA coupon follow-up

_Written 2026-12-07 at the end of session 14 (local, Fusion open). This is the latest handoff: start here after `notes/STATUS.md`. It is deliberately long, so a fresh session can carry on without reading the session 14 transcript._

## 0. In plain terms
- **Two threads are open.**
  - **Mirrors:** rebuilding every real build123d part natively in Fusion with a full, readable timeline. Ahaan wants these. About half the parts are done.
  - **Print tolerances:** Ahaan printed the test coupon in PLA. The results are worked out, and no model change is needed.
- **Ahaan's scope for this school year (2026-12-07):** a rough working model is fine. The full, best-working arm may not happen this year. So:
  - getting printed parts working comes first;
  - the mirrors, PETG coupons and clearance tuning are optional extras;
  - say which steps are optional when planning.
  - Ahaan still asked for the mirrors to continue ("continue please its all opened").
- **Next session:**
  1. Check Fusion is up.
  2. Finish the last two regression re-runs in §2.3 (thumb_distal, thumb_pulley).
  3. Run mirror job 4b (thumb carrier and thenar module) as one Opus subagent.
  4. Review, commit, push.
  5. Continue through jobs 5, 6 and 7, one subagent at a time, then do the wrap-up.
  6. Stop where §6 says.

## 1. Read first
1. `CLAUDE.md`. It loads by itself: rules, folder layout, commit authorship (Ahaan Nigam, `Ishaannigam27@gmail.com`, no AI co-author lines, even if a system reminder asks for one).
2. `notes/STATUS.md`, the top paragraphs.
3. **`notes/briefs/2026-12-01_real-part-mirrors.md`**: the job brief.
   - §1: what each job reads.
   - §2: acceptance.
   - §3: layout and loader.
   - §4: how to work.
   - §5: job table.
   - Progress: one line per finished step, with numbers.
   - Outcome: the main session's accept or reject calls.
   - Subagents read this brief, not this handoff, so keep the brief current.
4. `study/real_history/README.md`: the mirror pattern as built, the table of finished designs, how to check.
5. `notes/handoffs/2026-12-01_real-part-mirrors.md`: the original request (Q24). §1 says what a mirror is, §4 acceptance, §6 where to stop.
6. Memory files (`MEMORY.md` index), which load automatically:
   - Ahaan's collaboration style: one subagent at a time, small jobs, no token caps in briefs, Opus for judgement and Sonnet high/xhigh for well-outlined work;
   - the realistic-scope note.

## 2. Mirrors: where they stand

### 2.1 What a mirror is (short)
- **What it is:** a Fusion design in Odinv1 / real_history / `<cad folder>` / `<part>`, built by a Python script in `study/real_history/<cad folder>/` through the Fusion connector. It has:
  - fully constrained sketches;
  - every dimension a named parameter or expression;
  - one named timeline group per idea;
  - features named in plain words ending in the build123d key, e.g. `Tendon channel [channel]`.
- **How it stays in step with the real part:** the build123d scripts and `params/` stay the source of truth, and the mirror reads them at run time.
  - `params/` values keep their names and tags.
  - Constants that only live in a `cad/` script are read from it (`[CAD]` tag).
  - Computed values become Fusion expressions checked against the source's own value.
  - Guards (`check_keys`, `check_fingerprint`, `check_sources` code hashes) stop the run if the source changes shape, so a stale mirror can't be built silently.
- **What "done" means:** it must match `cad/<folder>/export/<part>.step` (brief §2):
  - volume to 3 decimals by Fusion's own figure;
  - identical bounding box;
  - every cylinder and cone within 0.001 mm;
  - largest surface deviation ≤ 0.02 mm;
  - a clean cold check (close everything, reopen, timeline healthy, sketches still fully constrained);
  - 3–4 renders and a README row.

### 2.2 Done (all committed and pushed)

| Job | Fusion designs | Largest deviation vs STEP | Commit |
|---|---|---|---|
| 1 shared tooling + coupler_v2 | knuckle_block (moved into its folder), coupler, coupler_index, tab | 0.010 mm (knuckle block's known anchor lip), the rest 0.00000 | dd38f12 |
| 2 index knuckle block | knuckle_block_index (thumb clearance cut = exact 27-step circular body pattern) | 0.010 mm (same lip) | bb6d621 |
| 3 finger links | proximal, distal | 0.0000 / 0.0019 mm (sensor pocket rim) | c0ea296 |
| 4a thumb links + pulley | thumb_proximal, thumb_distal, thumb_pulley (placed in the hand frame by a final Move group) | 0.00000 / 0.0019 / 0.00000 mm | a7e2fe2 |

Code:
- `study/real_history/_mirror.py`: shared helpers. Add new helpers only; don't change existing behaviour, since every mirror and the study hand use them.
- `mirror_all.py`: `run(names=None, cold=True)`. MIRRORS = knuckle_block_v1, coupler_v2, palm_frame_v1, finger_v2, thumb_v1.
- `compare_step.py`: `<real.step> <fusion.step> [--planes auto|knuckle|list]`.
- One module per cad folder.

### 2.3 Regression re-runs (owed since 2026-12-03)
Job 4a changed shared code. Batch 1 (`knuckle_block_v1`, `coupler_v2`) passed afterwards. Two batches still need a clean re-run, **one connector call each, waiting for each to return**:

| Call | Expect |
|---|---|
| `mirror_all.run(['palm_frame_v1', 'finger_v2'])` | 46 / 34 / 32 items, 10520.261 / 4382.200 / 6998.407 mm³, cold check OK |
| `mirror_all.run(['thumb_v1'])` | 48 / 35 / 4 items, 3893.740 / 4865.478 / 435.071 mm³, cold check OK |

Status on 2026-12-07:
- **`palm_frame_v1` and `finger_v2`: done, pass.** knuckle_block_index 46 items / 112 parameters / 10520.261; proximal 34 / 93 / 4382.200; distal 32 / 94 / 6998.407. Cold check OK on all three. Run one folder per call (a call of both together timed out first, though the script finished).
- **`thumb_v1`: thumb_proximal done, pass** (48 items, 119 parameters, 3893.740, cold check OK).
- **Still to run:** `mirror_all.run(['thumb_v1/thumb_distal'])` (expect 35 items, 4865.478) and `mirror_all.run(['thumb_v1/thumb_pulley'])` (4 items, 435.071). One call each. Ahaan stopped the session here; job 4b starts after these two.

### 2.4 Still to do, in this order (brief §5 has the full rows)

| Job | Model + effort, why | Builds | Notes |
|---|---|---|---|
| **4b** thumb carrier + thenar module | **Opus high**: tilted 3D axes from `thumb_frame()`, two-piece parts, judgement on how to place them | `carrier`, `carrier_spigot`, `thenar_module_a`, `thenar_module_b` in `study/real_history/thumb_v1/` (part 2 of the module) | STEPs in `cad/thumb_v1/export/` (compare against the part-frame STEPs, not `*_print.step`). Re-use 4a's frame helpers (`thumb_frame.py`, final Move group). Parts are in `cad/thumb_v1/thumb_v1.py`; read its README for the split and the click-stops. |
| **5** battery cradle + stand plate | **Sonnet xhigh**: mostly prismatic, pattern well set | `cradle` (`study/real_history/battery_cradle_v1/`), `stand_plate` (`study/real_history/stand_plate_v1/`) | STEPs `cad/battery_cradle_v1/export/cradle.step`, `cad/stand_plate_v1/export/stand_plate.step`. Contacts and cells are bought parts: leave them out. |
| **6** wrist end | **Opus high**: lofts; first part where Fusion may not match exactly | `collar`, `lid` (`study/real_history/forearm_wrist_v1/`) | **Build the collar's main loft first and compare its sections before anything else.** If it can't meet §2 tolerance, the agent stops and reports. The main session then asks Ahaan whether a documented tolerance is acceptable, before job 7. |
| **7** palm frame | **Opus high**: lofted shell, swept tunnels with R25 bends | `frame` (`study/real_history/palm_frame_v1/`, next to `knuckle_block_index.py`; the folder's dispatcher `palm_frame_v1.py` gets a new design) | Same one-loft-first rule. Split into 7a (shell, lofts) and 7b (tunnels, seats, holes) if it grows large. The frame script takes about 5 min for a full run (`--quick` exists). |
| **Wrap-up** | main session | — | (a) a line in `.claude/skills/fusion-sync/SKILL.md`: when a build123d part changes, re-run its mirror in the same commit; (b) STATUS; (c) the CLAUDE.md folder row for `study/` (mention every mirrored folder); (d) a handoff; (e) maybe a batch option in `mirror_all` (e.g. `run_batches()` that the loader calls once per batch), since running every design in one call times out the connector. |

**Per-job loop (main session):**
1. Write the job's prompt. Point it at the brief, name its job row, and tell it to log Progress lines. Use the model and effort above, and say in one line why (CLAUDE.md rule).
2. While it runs, don't send Fusion scripts yourself; only one script runs at a time.
3. When it reports:
   - re-run one `compare_step.py` yourself on a design it built: `uv run --no-project --python 3.12 --with build123d python study/real_history/compare_step.py cad/<folder>/export/<part>.step <scratch>/fusion_<part>.step`;
   - look at one render;
   - write the Outcome entry with your calls.
4. Commit (subject like `Mirror: thumb carrier and thenar module in Fusion`; body with the key numbers) and push.
5. Then start the next job. If an agent stops at the usage limit, resume it with SendMessage after the reset, not a fresh agent.

### 2.5 Fusion connector: how to run, and what goes wrong
- **Tool:** `mcp__fusion__fusion_mcp_execute`, featureType `script`. If the tools aren't listed, `ToolSearch` "fusion" loads them.
- **Check before sending:**
  - the `Fusion360` process exists and its window title isn't "Signing in" or "Loading additional modules";
  - port 127.0.0.1:27182 is open (`Test-NetConnection`);
  - `mcp__fusion__fusion_mcp_read` queryType `document` operation `open` shows 0 open documents (close others first; the mirror scripts open and close their own).
- **Loader** (paste; change only the call inside `run`):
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
    mirror_all.run(['palm_frame_v1', 'finger_v2'])   # or ['thumb_v1'], or ['coupler_v2/tab'] for one design; cold=False skips the cold check
```
- **Timeouts:** a call of about 3 designs with the cold check takes 45–60 s and can hit the connector's timeout. The script keeps running inside Fusion.
  - After a timeout: wait at least a minute, then send only a read-only query (open documents, or a `readOnly: true` script) before anything else.
  - **Never send a script while another is running.**
  - The printed output of a timed-out call is lost. To get the numbers, re-run one design at a time (`['palm_frame_v1']` etc.), or read them back (open the saved design and print `design.allParameters.count`, timeline count, body volume).
- **Fusion hung or crashed:**
  - Restart it with `%LOCALAPPDATA%\Autodesk\webdeploy\production\6a0c9611291d45bb9226980209917c3d\FusionLauncher.exe` and wait for port 27182.
  - A "Recovered Documents" dialog blocks the connector until Esc is pressed. Ask Ahaan, or use a window-specific key send; never a full-screen capture, because personal windows can show.
  - Log it under Progress.
- **Signed out** (window "Signing in - Autodesk Fusion"): only Ahaan can sign in. Don't attempt it. Send one PushNotification and stop Fusion work.
- **One Fusion session per account.** If Ahaan opens Fusion elsewhere, this one drops.
- **Volumes:** OCC volumes of Fusion's STEP exports are unreliable (artefacts of −0.002 to −0.03 mm³). Judge by Fusion's own volume plus the Boolean and section checks; earlier Outcomes accepted this.
- **Known accepted deviations:**
  - 0.010 mm anchor lip on both knuckle blocks (the source's cone overlap);
  - 0.0019 mm sensor-pocket rim on both distals;
  - one 0.0202 mm² section area on thumb_distal (B-spline tori, area found in only one part 0.0000).

### 2.6 Check-in jobs
- Session 14 set session-only check-ins at 3:01 and 8:05 daily (cron ids 58eb6590, b32a90a6). They resume a job stopped by a usage limit, or notify Ahaan if Fusion is down.
- They die with the session. A new session should set them again only if Ahaan asks.

## 3. Print tolerances: where they stand
- **Data:** `research/PLTWTolerances.xlsx`, Ahaan's PLA print of `cad/coupon/` (100 % infill), measured with calipers.
  - Columns A–I = coupon rows A–I, each listing its six sizes right to left.
  - Numbers in tenths of an inch.
- **Analysis:** `python -I research/calcs/print_tolerances.py` (KEY filled in, holes under 3.5 mm left out because the caliper jaws didn't fit).
- **Write-up:** `research/print-fit-inventory.md`, "What the PLA coupon showed", plus a PLA section in `research/print-tolerances.md`.
- **Findings:**
  - Holes of 4 mm and up print about 0.1 mm small.
  - Slots print true (±0.05).
  - A round sideways hole sags about 0.6 mm. Every sideways hole in the hand is already a teardrop (rule 18a).
  - **No model or `params/` change.**
- **For the rough model** (Ahaan's scope): print in PLA, skip the PETG coupon, drill pin and tube holes to size with a bit, and sand a knuckle tongue if it binds.
- **Optional:** the drill-bit test (largest bit shank that fits each small hole, shank measured with outside jaws) and the row-H tab thickness. If Ahaan sends those numbers:
  1. add them to `research/print-tolerances.md` (PLA section's pin-test table);
  2. judge whether `CLEAR_PIN_RUNNING`, `CLEAR_PIN_PRESS`, `CLEAR_TUBE_PRESS` or `LUG_SIDE_GAP` should move;
  3. change them in `params/` in their own commit with the reason;
  4. re-export affected parts and re-run their mirrors.
- **Open question for Ahaan:** is the real hand printed in PLA or PETG? It decides whether the PLA numbers apply directly. It was asked on 2026-12-07 and not yet answered.

## 4. Small follow-ups found in session 14 (not started)
- **Print-settings conflict.** `cad/coupon/README.md` says 3 walls / 20 % infill; `cad/thumb_v1/README.md` says real parts at 4 walls / 40 % gyroid. Rule 16a says real parts use the coupon's settings. Pick one (ask Ahaan; a rough PLA model makes this low priority).
- **`TD_CAP = 1.15`** (teardrop flat-cap ratio) is defined separately in `cad/finger_v1`, `finger_v2`, `coupler_v1`, `coupler_v2`. It belongs in `params/`. Moving it touches the mirrors' `[CAD]` reads: change both in one commit and re-run the affected mirrors.
- **Ahaan asked whether the Fusion mirrors should pause.** He then said continue. Treat them as wanted but below getting the physical model working.

## 5. Gotchas from this session
- Don't ask Ahaan things the repo answers. The tolerance sheet was obviously the coupon, and asking cost goodwill. Check `cad/` and the notes first, then ask only what's left.
- Before calling a part feature "round" or "missing", grep the part script (the teardrop mistake on 2026-12-07).
- `git commit`: use `-c user.name="Ahaan Nigam" -c user.email="Ishaannigam27@gmail.com"`, and no co-author trailer.

## 6. Where to stop
- After job 7 and the wrap-up, or earlier if the collar's or frame's loft can't match its STEP within tolerance. Report that to Ahaan before mirroring the other lofted part.
- Also stop and ask if Ahaan's priorities shift to the physical build (printing, Stage 1 rig, assembly). That work comes first under the scope note.
