# Handoff: Phase 3 after the real palm frame

_Written 2026-11-25 at the end of session 8, for the next Claude session (Opus, effort high, fresh session). Read `notes/STATUS.md` first; this file says what to do next and where to stop._

## 1. What session 8 did
- **Q18 accepted** (D-034, the real thumb), no bench results yet.
- **`cad/palm_frame_v1` (D-035):** the real palm frame. Brief and per-job outcomes: `notes/briefs/2026-11-25_palm-frame.md`.
  - **Thumb base mount:**
    - one ear per module half, 2 × M3 × 10 socket-head screws with washers into frame inserts;
    - the module lifts out sideways toward the thumb (psi 102), on its tendon and wire tether;
    - no roof on the seat (rule 29 refined).
  - **Index knuckle block variant:** the thumb's cut takes its thumb-side insert, so an M2 × 6 at (−4.5, −18) replaces it. Holding check 77 / 46 N.
  - **Wires and printing:** A3144 lead channel, a service-loop allowance round the hub, gallery corners and port necks fixed, the free tendon hole countersunk.
  - **Every check with the real parts passes** (`export/frame_report.txt`). Three items below the rules are accepted, with reasons (D-035).
  - **Hand 219 g, device 802 g.** Parts list base $254–483, mid $368.
- **thumb_v1:** the module got the mount ears and screw holes. Its thumb-vs-frame checks moved to palm_frame_v1.
- **Notes:** D-035, Q19 (the ears' looks), U23–U24, rules 29 (refined) and 40, study 12 §15. Fusion synced.
- **How the work was split** (lesson, see §5):

  | Job | What | Model | Tokens |
  |---|---|---|---|
  | A | mount | Opus | 486k |
  | B1 | frame features | Opus | 303k |
  | B2 | full checks | Sonnet | 394k |
  | B3 | second screw search + fix | Sonnet | 415k, incl. a resumed second pass |
  | C | docs, renders, BOM | Sonnet | 254k |

## 2. First: one question round
Ask Ahaan (one AskUserQuestion round):
- **Bench results?** If any, handle them first, as in `notes/handoffs/2026-11-24_phase3-after-rig.md` §2. New with the coupon: the frame's insert holes (including the two horizontal teardrop mount inserts, U23) and the M2 pilots (U24). Re-run `cad/palm_frame_v1` and `cad/thumb_v1` after a coupon update.
- **Motors calipered (T0)?** That decides whether the forearm's drive cartridge can be built yet.
- **Q19:** are the mount ears OK to look at? (Tweaks if not: button heads, a lower back ear.)
- **Which next step** (§3), with a recommendation.

## 3. Next: the forearm, or the hand's paperwork
The hand is now all real parts. The forearm (study 10, D-027, `cad/forearm_layout_v0`, layout B) is still a layout. Which parts can be built depends on what's measured:

| Part | Depends on | Ready? |
|---|---|---|
| **Wrist bulkhead + service bay** (sheath stops round Ø2.2 holes, the hand's 4 wrist screws from the bay, dowels, harness slot, coupler runs; D-032) | `WRIST_*`, `COUPLER_*`, palm_frame_v1's wrist face | **yes** |
| **Battery cradle** (D-026, two 18650s, contacts ≥ 5 A) | cell size (standard), contact parts (seller data) | **yes** (contacts DEFAULT) |
| **End cap + stand plate** (aluminium 2.5D plate, rule 19f; Fusion model + drawing for the shop teacher) | stand mount, `AL_STOCK_T` (Q13) | mostly |
| **Drive cartridge** (5 drives in a removable PC frame) | **calipered motors (T0)**, encoder plug direction | no, until T0 |
| **Forearm shell** | **Q14** (forearm thickness), the boards' sizes | no, until Q14 |

**Recommended, if the motors aren't measured:**
- Build the wrist end first, `cad/forearm_wrist_v1`: the bulkhead, the service bay and its cover. It mates with palm_frame_v1's wrist face, so check the joint with both parts.
- Then the battery cradle.
- Same pattern as this session: a brief with settled choices and preferred answers, small jobs (Opus for geometry with judgement, Sonnet for porting checks, re-runs and docs), and the main session reviewing, committing and syncing Fusion.

**Alternative (no CAD):** the hand's paperwork from STATUS "Handoff items not yet covered":
- a part breakdown table (each hand part: module, quantity, material, print pose, fasteners, build stage);
- the hand's assembly and tendon-tensioning procedure.

Now that every hand part is real, both can be written as team .docx files (`tools/docx_helpers.py`). Good for a Sonnet job from a clear outline.

**Stop and write the next handoff** when the chosen parts are printable and documented, or earlier if bench results arrive.

## 4. Loose ends (small)
- **The frame:**
  - augura reports an unlocated "thin wall 0.03 mm" (the layout frame has it too): look at the slicer preview before printing.
  - The mount screws are drawn only in the renders, not in the exports. A section through a mount screw wasn't rendered.
- **Index block:** the plain block and the variant both exist. The README says which to print where; check that the team prints the variant for the index.
- **Thumb exports:** `cad/thumb_v1` still exports `*_print.step`, and they are in Fusion too. Drop them if not wanted.
- **The thumb's return cords** aren't in `research/calcs/return_cords.py` yet: add them when C1 measures the cord stiffness (U18).
- `notes/handoffs/2026-11-24_phase3-after-rig.md` §4 still applies (the rig's deck bridge, the sheath hold-down, the T5 pinch note, the coupler's 1.3 mm walls).

## 5. Working rules (unchanged) and process lessons
- **Commits:** Ahaan Nigam is the sole author, with no co-author lines. Short plain subjects. Work on `main` and push.
- **Params:** changes go in their own commit, with the reason.
- **Ask early:** give options with a recommendation.
- **Fusion sync** after every new or changed part (`tools/fusion_sync.py`; add new folders to `FOLDERS`). Close other Fusion documents first. Run uploads and big updates (assemblies) as separate calls, to stay inside the connector's timeout.
- **Process lessons from session 8:**
  - **Briefs:** a brief with an "outcome" entry per job let each fresh agent start from the last one's decisions without re-deriving them.
  - **Follow-up fixes:** resuming the agent that had just written the code (SendMessage) was cheaper than briefing a new one.
  - **Sonnet at xhigh** handled porting checks, grid searches and re-runs well. It found both of B2's real failures. Keep design judgement (what to accept, which option) in the main session.
  - **Even split jobs ran 250–490k tokens.** Keep them that narrow or narrower.
