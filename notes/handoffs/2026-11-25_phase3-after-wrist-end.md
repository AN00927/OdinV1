# Handoff: Phase 3 after the wrist end and battery cradle

_Written 2026-11-25 at the end of session 9, for the next Claude session (Opus, effort high, fresh session). Read `notes/STATUS.md` first; this file says what to do next and where to stop._

## 1. What session 9 did
- **Ahaan's answers (2026-11-25):**
  - no bench results yet, and the motors aren't measured (T0);
  - Q19 (the thumb base's ears) fine as is; Q20 (the collar's visible side screws) fine as is;
  - Q14 (forearm thickness) still open: no calipers. Q14 now explains how to measure it with a ruler and two books.
- **`cad/forearm_wrist_v1` (D-036):** the forearm's wrist end.
  - **Collar:** the bulkhead plus the bay's floor and walls, printed standing on its wrist face.
  - **Lid:** the bay's top half-shell, with the mode switch.
  - **Interfaces:**
    - the 4 wrist screws with washers and the 2 dowels;
    - the 5 tendon holes along the comb→wrist lines;
    - a 27.5 × 6 opening that the hand's 12-pin plug passes, with its header on a small board just behind it;
    - 4 staggered countersunk side screws into tongues on the future tray.
  - **Every check passes against the real palm frame.**
- **`cad/battery_cradle_v1` (D-037):** two 18650s with recessed plate contacts; + and − at the rear, the series link at the front.
- **Rules 41–43; study 10 §15** (and its stale wrist and cover text fixed); **U25–U28**; parts list base **$262–499, mid $380**.
- **How the work was split:**

  | Job | What | Model | Tokens |
  |---|---|---|---|
  | W1 | collar + lid geometry, checks 1–4 and 7 | Opus high | ≈ 365k, incl. a resume after the usage limit |
  | W1 fix | countersink pads, staggered joint screws | Opus (resumed) | ≈ 40k |
  | W2 | tool lines, walls, stresses, mass | Sonnet xhigh | stalled, then lost in a laptop restart; its check code was committed first |
  | W2b | print flags, renders, README | Sonnet xhigh | see the brief's §9 |
  | C1 | battery cradle, complete | Sonnet xhigh | ≈ 392k, incl. a resume after the restart |
  | D1 | study 10, parts list, U-items, CLAUDE.md | Sonnet high | ≈ 157k |

## 2. First: one question round
Ask Ahaan (one AskUserQuestion round):
- **Bench results?** If any, handle them first, as in `notes/handoffs/2026-11-24_phase3-after-rig.md` §2. New with the coupon:
  - the collar's insert holes: lid tabs in teardrops, U23;
  - the countersunk screws through padded walls (U28);
  - the cradle's contact slots (U26).

  After a coupon update, re-run palm_frame_v1, then `forearm_wrist_v1.py --full` and the cradle.
- **Motors calipered (T0)?** Then the drive cartridge can be built.
- **Q14 measured (ruler and books are fine)?** Then the forearm's main shell can be built (§3).
- **Has the order gone in** (Q9, Q10)? The bought-part sizes (PH connectors, battery contacts, crimp sleeves) can then be checked.
- **Which next step** (§3), with a recommendation.

## 3. Next: what can be built depends on what's measured

| Part | Depends on | Ready? |
|---|---|---|
| **Hand + wrist paperwork** (team .docx): a part breakdown table (each part: module, quantity, material, print pose, fasteners, build stage) and the assembly and tendon-tensioning procedure for the hand and the wrist end | nothing new | **yes** |
| **Stand plate** (aluminium 2.5D plate, rule 19f; Fusion model + dimensioned drawing for the shop teacher) | `AL_STOCK_T` (Q13: caliper the school's stock), `STAND_BOLT_SQUARE` | mostly (thickness DEFAULT) |
| **Forearm tray + drive cover + rear cover + hatch** | **Q14**; must match the collar (`TRAY_TONGUE`, `COLLAR_JOINT_SCREWS`, y −47 section) and the cradle (`CRADLE_SCREWS`, `CRADLE_BOTTOM_Z`) | no, until Q14 |
| **End cap** | its outline at y −230 depends on Q14 | no, until Q14 |
| **Drive cartridge** (5 drives in a removable PC frame, comb plate at y −47) | **calipered motors (T0)**, the encoder plug's direction | no, until T0 |

**Recommended if neither T0 nor Q14 has arrived: the paperwork.** Every hand part and the wrist end are real now, so the part breakdown and the assembly procedure can be written from the READMEs. These are the handoff items not yet covered (STATUS). Two Sonnet jobs from a clear outline:
1. **The part breakdown:** a table generated from the cad READMEs and params, as a .docx built with `tools/docx_helpers.py`. Possibly a generator script like `bom.py`, so it stays current.
2. **The assembly and tensioning procedure:**
   - order: inserts, fingers on blocks, blocks, sheaths, thumb module, the hand onto the collar, the crimped loops through, couplers, homing;
   - re-crimping after creep (D-032).

   As a team .docx.

Then the stand plate, if time allows: a build123d plate plus a Fusion drawing, or Fusion directly.

**When Q14 arrives:**
- Update `FOREARM_STATIONS` in params, in its own commit.
- **Keep the collar's y −47 section fixed.** The drive-bay flare (the y −45 station) is a design value set by the drives, not the arm, so make it explicit rather than "human + growth".
- Re-run `cad/forearm_layout_v0` and check that the cradle's `CRADLE_AXIS_Z` (14.93, derived from the layout shell) still leaves ≥ 1.5 mm to the hatch.
- Then the tray and covers.

**Realistic runway without measurements (told to Ahaan, 2026-11-25):** about 3–4 more useful sessions.
1. the hand and wrist paperwork;
2. Document 1 (hardware spec) with the physical audit;
3. Documents 2–3 plus a compile-tested full-hand firmware;
4. optionally the stand plate on DEFAULT stock.

After that, returns drop fast: the forearm tray on an assumed thickness risks a redo. Everything else waits on the coupon, calipered motors and bought parts, and the bench tests (the thumb's +0.010 margin, the cord ratios, coupler travel).
- **A 5-minute ruler-and-books Q14 measurement unlocks 1–2 more sessions** (tray, covers, end cap).
- **Calipers** (on the parts list as an optional tool, $8–20, or borrowed from school) gate the coupon, T0 and every bought-part size.

**Stop and write the next handoff** when the chosen work is printable or written and documented, or earlier if bench results arrive.

## 4. Loose ends (small)
- **Palm frame's wrist face:** the collar's wrist face has a 0.4 mm elephant-foot chamfer and the frame's doesn't, so the frame's first layer may stand 0.2–0.4 mm proud at the joint. Consider the same chamfer on palm_frame_v1 at its next re-run (≈ 5 min); it's cosmetic.
- **Print flags:** the collar's 0.10 mm and the lid's 0.39 / 0.45 mm augura flags. W2b's findings are in `cad/forearm_wrist_v1/README.md` ("Printability"); look at the slicer preview before printing.
- **Lid board screws:** M2 × 6 into the lid's 4.5 mm rail pilots leaves 0.1 mm to the bottom. Use M2 × 5 if one bottoms (parts list note).
- **Device mass:** ≈ 812 g (E). The layout model still carries its own estimates for the collar and cradle. Re-run the mass chain (phase2_checks, forearm_layout_v0) once the tray is real.
- **Thumb IP pin length:** `cad/thumb_v1/README.md:55` says Ø3 × 14 "as finger_v2", but finger_v2's PIP pin is Ø3 × 16. Measure the thumb's IP fork in its export and correct the README and the part breakdown.
- From earlier handoffs: the frame's unlocated "thin wall 0.03 mm"; the thumb's `*_print.step` exports; the thumb's return cords in `return_cords.py` (after C1 bench calibration); the rig items in `2026-11-24_phase3-after-rig.md` §4.

## 5. Working rules (unchanged) and process lessons
- **Commits:** Ahaan Nigam is the sole author, with no co-author lines. Short plain subjects. Work on `main` and push.
- **Params:** changes go in their own commit, with the reason. When two jobs edit params at once, stage one block on its own (build the staged file from HEAD + that block and `git update-index --cacheinfo`), as session 9 did.
- **Ask early:** give options with a recommendation. Ahaan answers fast.
- **Fusion sync** after every new or changed part (`tools/fusion_sync.py`; both new folders are in `FOLDERS`). Close other Fusion documents first. Run big uploads as separate calls.
- **Process lessons from session 9:**
  - **Commit each job's work as soon as it reports**, even half-finished check code. A laptop restart lost W2's live agent, and only its committed check code survived; the replacement (W2b) started from that.
  - **Resuming an agent stopped by the usage limit worked** (SendMessage after the reset). An agent that *stalled* (watchdog) couldn't be resumed after a restart: brief a fresh, narrow job instead.
  - **Sonnet's check pass found the real failure** (the joint countersinks broke out of the collar's back face). Sending the fix back to the Opus agent that wrote the geometry was quick (≈ 40k).
  - **A design-and-check job in one Sonnet agent** (C1, a small part) fitted in one window at ≈ 390k. Keep parts that small, or split them.
