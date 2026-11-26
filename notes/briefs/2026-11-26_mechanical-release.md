# Brief: the mechanical release (tool-free lid + pull-tab coupler pins), session 10

_Written 2026-11-26 by the main session. Read `notes/STATUS.md`, then this brief, then the files named in your job. **Don't invent values:** where something is unknown, say so, mark it DEFAULT / E and say how we'd find out (CLAUDE.md). If something can't be done as written, stop and report it with options rather than guessing. **Write your files early and commit-ready after each section** (a laptop restart or the 5-hour usage limit can stop you mid-job); keep a progress log at the top of your part's README._

## 1. The problem
If power dies while the hand grips, the drives (N20 gearmotors, probably not back-drivable) keep gripping (Document 2 §15.3 and §20 item 1). Today the only release is: take out the lid's two M3 screws with a hex key, unplug the switch lead, lift the lid off, and push each coupler's press-fitted Ø2 pin out with a 1.5 mm hex key, wherever the couplers happen to be. That needs tools and is slow.

**Ahaan's choices (2026-11-26):**
- **Release type: a tool-free lid plus coupler pins with finger pull-tabs.** He chose this over a sliding drive frame and over spool clutches, knowing it is several actions, not one. It is buildable now, in the existing parts.
- **Lid: a side hinge plus a magnet catch.** A pin hinge along one side at the split line, two small magnets on the other side. Flip it open with one finger; the lid stays attached and the switch lead stays plugged in.

**Ruled out (don't reopen):** a cam that lets the bulkhead's sheath-stop face move toward the hand. It can't slacken anything: in fixed tunnels a sheath only slides along its own path, so the tendon's path length doesn't change (rule 34, D-032).

## 2. The release, as the user will do it
1. Flip the lid open (no tools). Stand pose first is forearm vertical, hand up (`STAND_POSE_FIRST`), so the lid opens like a small door on the forearm's back.
2. For each coupler, in a fixed order (top ones first): hook its pull ring with a fingernail, a pen tip or a paper clip and pull it ≈ 3 mm along the pin's axis. The pin's tip leaves the slot, both tendon loops are free, the finger's crimped loop is pulled toward the hand by the return cords, and the finger opens. Lift the coupler out on its pin (the pin stays in the coupler's near wall) and put it aside.
3. Afterwards: lay the loops back in each coupler, push the pin home, close the lid, power up, home.

## 3. Settled requirements
**Pin and pull tab:**
- Steel Ø2 dowel (`PIN_SMALL_D`), longer than today's Ø2 × 4 so it carries a **printed PC pull tab** on its outer end (pressed and glued; pick a stock length: Ø2 × 6 / 8 / 10 / 12).
- The tab lies in the plane that holds the pin axis and the tendon line, at the pin's height, so it adds nothing to the coupler's extent across that plane beyond its own thickness. It has a hole ≥ 4.5 mm for a fingernail, pen tip or paper clip.
- **Fit:** the near wall (tab side) holds the pin **snug**, so the pin can't walk out under vibration when the tendons are slack and stays in the body after the pull; the far wall is a running fit. Both fits are DEFAULT until coupon row F/G; name the drill sizes.
- **Pull stroke** to free both loops: far wall + slot + ≈ 0.3 mm. State it.
- **Pull force (estimate, unverified):** each loop wraps the pin ≈ 180°, so axial friction ≈ π μ T in total for the two loops (scalar normal force ≈ π T / 2 per loop). With T = 10–40 N and μ = 0.1–0.2 (PE braid on steel, E): ≈ 3–25 N. Check this estimate, give your own, and say what lowers it (polished pin, dry PTFE lube). It becomes a bench test (K2) in job R3.
- **Normal use must never release it:** no neighbour, harness or wall may touch a tab in any configuration (that's what the clearance checks below are for).

**The coupler body (new part `cad/coupler_v2`, PC; coupler_v1 stays for reference, marked superseded):**
- Keep the stack along the tendon at 12 mm (`COUPLER_STACK`: crimp 5 + body 5 + knot 2), so `COUPLER_MARGIN` stays 4.5 mm. If you need more body length, stop and report the cost in spare travel first.
- Keep what works in coupler_v1: pin centre on the tendon line, 1.4 slot open on top for both loops, the loads (net pull on the body ≈ 0), the crimp can't-pass-the-coupler check, a support-free print.
- **Fix the stacking clash (new finding, 2026-11-26):** with the real body (4 wide × 5.29 tall, pin 3.34 above its bottom), not the Ø4 round stand-ins the wrist-end check used, **index/middle and ring/little overlap at mid-travel** when the fingers close together. The main session's box scan (scratch, not in the repo) gave: all slot-up → 0.00 mm (overlap); index and ring turned slot-down → 0.76 / 1.22 mm. Ways to fix it, in this order of preference:
  1. a roll orientation per coupler (slot up or down; any roll angle the loops hold);
  2. a lower or reshaped body, if the loop clearances allow it (review the 0.94 mm "doubled loop" allowance under the pin against the real loop and crimp geometry);
  3. **last resort:** move the comb points (`COMB_TENDON_XZ`). That changes the collar's tendon-hole directions (job R2 re-runs it) and the forearm layout's channel. Propose it and stop for the main session's OK first.
- **Roll:** each coupler hangs on its two loops and can roll about its tendon line. Estimate the loops' restoring stiffness against roll (tension × geometry) and the tab's weight torque, and **run the clearance checks at the design roll ± 10°**, so the layout doesn't depend on a perfect roll.

**Clearances (real shapes: body + pin + tab; every pair of positions):**
- Each coupler travels on its tendon line (`point_at_y` in `cad/forearm_wrist_v1/forearm_wrist_v1.py`) from the open stop (stack front at y −5.5) to full travel + spare (stack back at y −43; `CPL_Y0`, `CPL_Y1`). Fingers move independently, so check **every pair over a grid of both positions** (≥ 15 × 15 steps plus the ends), at design roll and ± 10°.
- **Between couplers (with tabs), at rest:** ≥ 0.5 mm. **During one coupler's pull stroke** (the others at rest anywhere): ≥ 0.3 mm.
- **To fixed parts:** ≥ 1.0 mm to the collar, the connector board and its header, the hand plug, the forearm harness and clips, the lid's switch board and its tails/plug (lid closed), and the future tray tongues (`TRAY_TONGUE`). Read these from `forearm_wrist_v1.py` (its envelopes) or its exported STEPs; don't copy coordinates by hand.
- **The lid's two screw tabs may go** (job R2 replaces the screws with a hinge and magnets). Design the pull layout without needing the tab space if you can, and say whether the tabs (`lid_tabs()`, y −4.9 … −17, z 2 … 10.5) are in the way of your best layout.
- **Access:** for each ring, a straight path for a Ø3 probe from the open top of the bay (above the split line z = 2, lid open) down to the ring's hole, free of fixed parts and of every coupler **not yet removed in the release order**, for all their positions. If 100 % isn't reachable, report the share of configurations that work and where it fails.

**Outputs of job R1** (they're inputs for job R2):
- `cad/coupler_v2/`: `coupler_v2.py` (builders `make_coupler`, `make_pin`, `make_tab`, `loop()` as v1, plus the per-digit orientation and pull side), exports (coupler, pin + tab, print STLs), renders, README in the usual style (plain terms, terms, sizes table, checks, how to print, bought parts, assembly, release, unverified).
- **A keep-out volume** for job R2: every coupler with its tab, swept over its travel, the ± 10° roll and its pull stroke, plus each ring's access path (`export/bay_keepout.step`, and its digit list in the README).
- **Params:** a `COUPLER_PULL` (or similar) dict with each digit's roll and pull side, the pin length and fit values, the tab sizes. Put them in `params/odin_params.py` in one block with tags; the main session commits params on its own.
- **Stage 1 rig:** `cad/stage1_rig_v0` imports coupler_v1. Switch it to coupler_v2 and re-run it; check the tab clears the rig's coupler run and scale (the rig is where the pull force gets measured). If it doesn't fit, report it with a small fix.

## 4. Jobs (one at a time; the main session reviews and commits each before the next)
| Job | What | Model, effort | Why |
|---|---|---|---|
| **R1** | Coupler v2 with pull-tab pins, the per-digit orientation and pull side, the bay clearance and access checks, the keep-out, the rig switch-over (§3) | Opus, high | geometry search with judgement; a wrong layout is costly and hard to spot |
| **R2** | The lid's hinge and magnet catch, the lid screws and inserts removed, the switch lead's route, the swing checks, the wrist checks re-run with the real couplers, the collar's "open" tick (§5) | Opus, high | hinge and catch design inside a tight bay, with judgement |
| **R3** | Text and parts list from R1–R2: decisions, rules, questions, Documents 1–3, the assembly procedure (with an "emergency release" service job), the part breakdown, the parts list, the test sheet (K2: pin pull force under load; the lid catch), the thumb IP pin length fix | Sonnet, high | text updates from decisions already made, checkable output |
| **R4** | Fold the firmware's 24 departures (`firmware/odin_hand/README.md`) into Documents 2–3; fix Document 2 §18.2's `arm` list | Sonnet, high | a well-outlined list, checkable against the code |

## 5. Job R2 in outline (the main session fills in its details after R1)
- **Hinge:** along Y at the split line (z = 2), on whichever side R1's keep-out leaves free. Knuckles alternate on the collar's wall top and the lid's edge, round a steel Ø2 pin. Both parts print standing (collar on its wrist face, lid on its front edge), so the knuckles' bores print vertical and round. The lid opens to a stop at ≈ 100–110° and rests there. Report how far the barrel stands proud of the shell.
- **Magnet catch:** 2 small cheap magnets (e.g. Ø5 × 2 or Ø6 × 3 N35) glued in pockets on the far side. Estimate the hold (skin gap included): enough for the lid's weight in any pose and a 3 g bump, little enough to open with one finger (aim ≈ 3–8 N). The switch press pushes the lid shut, so it doesn't count against the catch.
- **Remove** the 2 lid screws, their inserts and countersinks (`LID_SCREWS`, `LID_SCREW`); keep or drop the front tabs as locators.
- **Switch lead:** routed along the hinge line so the lid opens with it plugged in. Check its length change over the swing against its slack.
- **Swing checks:** clear of the collar, the hand frame, the couplers and tabs (R1's keep-out), the connector board, the harness. The future drive cover at y −47 must leave the lid's back edge free to swing: add a note for the drive cover in params.
- **Re-run** `forearm_wrist_v1.py --full`, with check 3 now using R1's real couplers and tabs instead of Ø4 rods. Add the 0.5 mm "open" tick to the collar's scale. Update the README and renders (lid shut, lid open, release view).

## 9. Outcomes (the main session adds one entry after each job)
- **R1 (Opus high, ≈ 490k tokens, ≈ 82 min; committed 3fafddd params, 4c7c301 part):**
  - Done as briefed: `cad/coupler_v2`, the `COUPLER_PULL` / `COUPLER_DIGITS` / `COUPLER_RELEASE_ORDER` params, the bay checks (`bay_check.py`), the keep-out (`export/bay_keepout.step`, 16 MB, gitignored: regenerate with `bay_check.py --keepout`), and the Stage 1 rig on v2 with K2 instructions.
  - Used brief option 2 (a lower body, 4.82 tall, with bottom bevels) plus per-digit roll; no comb-point change.
  - Pairs ≥ 0.68 mm, fixed parts ≥ 1.12 mm at rest; access 249 / 255.
  - Found: roll has no tension stiffness (U30); comb-side rings cost 1.4–2.6 mm of spare travel at full close unless the comb plate gets pockets; the pull force estimate is 4–36 N (U29); the thumb-side lid tab blocks index.
  - Main session: D-038, rules 44–45, U29–U30, Q21–Q22; Fusion: coupler_v2 uploaded (keep-out skipped via `SKIP` in `tools/fusion_sync.py`), rig coupler files and assembly given new versions.
  - **R2 waits on the next session** (Ahaan asked to wrap up session 10 here). Before R2: Ahaan's call on roll guides (test first, or ribs in the collar).
