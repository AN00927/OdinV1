# Handoff: Phase 3 after the real thumb

_Written 2026-11-24 at the end of session 7, for the next Claude session (Opus, effort high, fresh session). Read `notes/STATUS.md` first; this file says what to do next and where to stop._

## 1. What session 7 did
- **`cad/thumb_v1` (D-034, proposed; Q18 asks Ahaan):** the real thumb.
  - **Parts:** thenar module (2 halves on their split faces), carrier + spigot piece (glued, pegged), a free PC pulley on the MCP pin, thumb links built from finger_v2.
  - **Click-stops in the module face:**
    - the lateral stop is printed;
    - the opposed stop is an M3 × 12 set screw, 4.9° per turn;
    - an M4 plunger;
    - an A3144 + magnet;
    - a Ø2 lock pin.
  - **IP rest stop:** an M2 set screw, 1.8° per turn.
  - **Checks:** all motion 0 mm³; tendon arm 7.50 mm; 04a +0.010. Report in `cad/thumb_v1/export/thumb_report.txt`, README with assembly and settings.
- **Params:** a "thumb base, Phase 3" block (`THUMB_BOSS_R` 11.5, `THUMB_MODULE_TRIM`, hub, spigot, collar, pulley, cord lane, plunger/Hall angles, bought-part sizes). `palm_layout_v0`'s module envelope reads it; its checks all pass.
- **Parts list:** the thumb's small parts added. Base ≈ $253–481, mid $367.
- **Fusion:** `thumb_v1` uploaded; palm_layout_v0's frame, module halves, carriers and assembly have new versions.
- **Notes:** rules 36–39, U21–U22, Q18, study 12 §14.
- **Lesson:**
  - The single Opus CAD agent did the whole thumb but hit the 5-hour usage limit at ≈ 670k tokens, just before finishing (two renders and the report were left; the main session finished them).
  - Keep each CAD agent's job small enough for one usage window: e.g. one agent per part or per check set, each told to keep its README progress log current.

## 2. First: bench results, and Q18
- Ask Ahaan (one AskUserQuestion round) whether **Q18** is accepted: the pulley, the glued two-piece carrier, R 11.5, the M2 IP stop. Ask also whether any bench results have come in.
- Handle bench results first, as in `notes/handoffs/2026-11-24_phase3-after-rig.md` §2 (coupon, motors, cords, closing path, coupler, thumb rig).
- **New with the coupon:** the thumb's socket (Ø8.3 for the Ø8 spigot), its 0.15 collar play, the Ø3.2 pulley bore and the M2/M3 pilots all follow `CLEAR_*` / `SCREW_PILOT`. Re-run `cad/thumb_v1` after a coupon update.

## 3. If there are no bench results: the real palm frame
**Next part: `cad/palm_frame_v1/`**, the real frame, built from `palm_layout_v0`'s frame (study 12 §3, §7–§9, §14) round the real parts: knuckle_block_v1 ×4, `cad/thumb_v1`.
- **Mount the thenar module (rule 39).** The layout's 2 × M3 along hand Z don't clear the real module. Options from `cad/thumb_v1/README.md`:
  - (a) two M3 parallel to the swing axis through small ears on the module's back edge (psi ≈ −170, where the frame is behind it) into frame inserts;
  - (b) a printed strap screwed to the frame across the module's exposed side;
  - (c) M3 along Z through ears outside the boss.

  Decide with the frame (ask Ahaan if it's a real trade-off). Any ears change the module: update `thumb_v1` and params, and re-run both. The module must come out for thumb service.
- **Keep reachable with the hand assembled:**
  - the opposed M3 set screw and its nut (from the module's palm side);
  - the lock pin (from the thumb side);
  - the module's screws.

  The plunger is set before the module goes in.
- **Wires:** the A3144's leads leave the module through a slot at its rim and a groove along its side; route them on into the gallery. Leave 3–4 mm extra in the hub clearance on its exposed side for the thumb pad's service loop. The real sensor's tail size is still unknown, so this is a reservation.
- **Study 12 §9 leftovers:** the thumb sheath's stop face (42°), the joints between gallery segments, the slivers at the index block's shelf corner.
- **Keep what the layout already settled:**
  - the frame prints standing on its wrist face, support-free, and fits the X1E;
  - wrist inserts, dowels and harness slot (`WRIST_*`);
  - shelves and inserts matching knuckle_block_v1 (`BLOCK_INSERTS`, insert size from params);
  - the 5 sheath tunnels (`tendon_routes.py`).
- **Checks** (as palm_layout_v0, with the real parts):
  - fingers 0–90° with finger_v2 + knuckle_block_v1;
  - the thumb at both stops ±2° and through the swing with thumb_v1;
  - rule 30 (tunnels vs seats and clearance cuts);
  - walls, printability, mass;
  - `thumb_kinematics.py --check` unchanged.
- **Split the work (lesson §1):** for example one Opus agent for the frame body, tunnels and module mount; one Sonnet agent for re-running and reporting checks, the README and the parts list. The main session reviews, commits and syncs Fusion.

**Stop and write the next handoff** when the frame is printable and documented, or earlier if bench results arrive or Ahaan changes D-034.

**After the frame:** the forearm parts (study 10; keep the bay length), the wire routes once the sensors are known, and the handoff items in STATUS ("Handoff items not yet covered").

## 4. Loose ends (small)
- `notes/handoffs/2026-11-24_phase3-after-rig.md` §4 still applies (the rig's deck bridge and sheath hold-down, the T5 pinch-pose note, the coupler's 1.3 mm walls, the Phase 2 checkpoint doc left as history).
- `cad/thumb_v1` exports `*_print.step` as well as STL. They were synced to Fusion too (7 extra designs). Drop them from the script if they're not wanted.
- The thumb's MCP cord (free 19.9 mm, arm 6.0–7.1 mm) and IP cord (16.1 mm, arm ≈ 7.0) aren't in `research/calcs/return_cords.py` yet. Add a thumb section when the cord stiffness is measured (C1, U18).

## 5. Working rules (unchanged)
- **Commits:** Ahaan Nigam is the sole author, with no co-author lines. Short plain subjects. Work on `main` and push.
- **Params:** changes go in their own commit, with the reason.
- **Ask early:** give options with a recommendation.
- **Subagents** for well-briefed jobs: Opus for judgement, Sonnet high for outlined jobs. Say in one line why each model was picked.
- **Fusion sync** after every new or changed part (`tools/fusion_sync.py`; add new folders to `FOLDERS`), with no other Fusion document open.
