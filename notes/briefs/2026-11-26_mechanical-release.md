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

## 6. Job R2: settled details (main session, session 11, 2026-11-26)
Read §5 first; this section settles what the main session could, so the job searches less. **If something here can't work, stop and report with options** rather than working round it.

**Ahaan (session 11):** no bench results yet. **Coupler roll (U30): test first** on the rig; **no roll guides** in R2.

**Measured from `cad/coupler_v2/export/bay_keepout.step`** (main session's scratch scan; the keep-out errs up to 0.4 mm large):
- Near the split line the keep-out stays **8–12 mm from the +X wall's inner face** over the whole bay.
- On the −X side, the room from the inner wall face to the keep-out in the lid's band (z 2 … 5) grows from **2.0 mm at the front** (index's tab, y −8) to 3.2 (y −19), 3.7 (y −23), 4.2 (y −27), 4.7 (y −31), 5.5 (y −37) and ≥ 6.8 behind y −39. In the collar's band (z −1.5 … 2) it is about 1.2 mm more.
- All five access paths lean toward −X (ring's reaches x −49.5 at z 30).

**Hinge:**
- **Side: +X** (the little-finger side), so the opened lid swings over to +X, clear of the access paths.
- **The axis must be parallel to Y, not to the flared wall.** Points of a lid swinging about an axis tilted by α in the XY plane move along Y by tan α × their X travel. The wall flares 4.66°, and the lid's −X edge travels about 80 mm in X by 105°. So a wall-parallel axis drives the lid's front edge about 6.5 mm into the bulkhead's back face (y −5). An axis parallel to Y also makes every knuckle bore vertical in both print poses.
- **The axis is at z ≈ 2** (the split line). You choose its x, the knuckle count and spans, and any relief grooves. The +X outer wall runs from x 31.66 (y −5) to 35.08 (y −47), so the barrel's proud height varies along the hinge. Report the largest; **aim ≤ 3 mm proud.**
- A short hinge on the back part only is fine if it works better. Avoid the +X joint countersinks at (y −42.0, z −2.7) and (y −35.8, z −8.5) and keep their straight tool lines along +X clear. Avoid the tick scale (+X inner face, y −10 … −30, z −4.5 … 0).
- **Pin:** steel Ø2 (`PIN_SMALL_D`): snug in one collar knuckle, running in the lid's knuckles (fits DEFAULT until coupon rows F/G).
  - Its retention must not rely on the future drive cover.
  - Name a buyable part: a stock dowel length, or a cut Ø2 rod (a 14 G = 2.0 mm stainless bicycle spoke is one cheap source; check it).
- **The lid's front edge** needs a running gap to the bulkhead's back face now that it swings (e.g. 0.3 mm, a new param).
- **Stop at ≈ 100–110°**, where the lid rests: say how it stops. In the horizontal pose (back of the hand up) the lid is then past top dead centre and stays open. In the stand pose (forearm vertical, hand up) gravity runs along the axis, so nothing moves it.

**Magnet catch (on −X):**
- **Magnet:** **Ø3 × 2 N35 discs, the same part as `THUMB_MAGNET`** (one purchase), in facing pairs, axes along Z, faces at the split line, glued with CA (polarity marked at assembly).
- **Hold estimate:** `research/calcs/magnet_pull.py` (E, ±20 %). A Ø3 × 2 pair gives 1.95 / 1.70 / 1.49 / 1.32 N at 0.2 / 0.3 / 0.4 / 0.5 mm. So **3 pairs ≈ 4.0–5.1 N** (2 pairs ≈ 2.6–3.4 N), against the 3–8 N aim. Pick the count and the recess depth (so the plastic seats before the magnets touch) to land inside the aim, and state the gap you assume.
  - The need to hold shut is tiny: lid weight ≈ 0.13 N, a 3 g bump ≈ 0.4 N at the lid's centre of mass, about half that at the magnets.
- **Where:** pair centres between **y ≈ −19 and −29.5**. In front of that, index's tab leaves no room. Behind it, the future tray's tongue (`TRAY_TONGUE`, y ≤ −32, z up to 1.0, 1.15 mm in from the inner wall face) is in the way of a collar-side boss, so keep the collar bosses ≥ 0.5 mm in front of y −32.
  - Bosses stay ≥ 1.0 from the real coupler shapes, closed and during the swing.
  - Skins round the pockets may go under 1.6 (non-structural, glued); state them as accepted exceptions.
- Add a **fingernail notch** at the −X edge so the lid can be lifted with one finger. Its edge is flush with the shell today.

**Remove:**
- the 2 lid screws, the 2 collar tabs (`lid_tabs()`), the lid pads (`lid_pads()`), the tab insert holes and the lid countersinks;
- `LID_SCREWS` and `LID_SCREW` in params, which become hinge and magnet params. Propose the params block; the main session commits it on its own.
- `cad/coupler_v2/bay_geom.py` and `bay_check.py` read `FW.lid_tabs()` / `FW.lid_pads()`: make them read the new lid's fixed parts (knuckles, magnet bosses) instead, and **re-run plain `bay_check.py`** (no `--roll`) to confirm its numbers hold. Don't regenerate the keep-out unless the fixed parts change it.

**Switch lead:**
- Route it from the connector board to the lid board along the hinge line, so the lid opens with it plugged in. You may move the lid board's 4-pin pair toward +X; keep the switch and LED positions unless they block the design.
- Check its length change over the swing against the slack you give it, and that it clears the couplers (≥ 1.0) and the hinge.

**Checks to add or redo (`forearm_wrist_v1.py`):**
- The swing in steps (≤ 5°) from shut to the stop: lid vs collar (0 overlap; running gaps only at the knuckles), vs the hand frame, the connector board and header, the harnesses, and the coupler hulls (bodies, pins, tabs, crimps, knots, at any position).
- **The open lid vs the access paths:** 0 overlap. The access paths only matter with the lid fully open.
- **Check 3 with the real couplers** (coupler_v2's builders and `COUPLER_DIGITS`: open, mid and full travel, design roll ± 10°) against the collar, the closed lid and the envelopes, in place of the Ø4 rods. bay_check keeps the full pair grid.
- **Check 5 (tool lines) with the lid attached and open:** the wrist screws' hex-key swing, unplugging the hand plug, the joint screws along X past the barrel.
- Walls (check 6) for the new features; printability (augura, check 7) for both print poses; mass (check 9).
- Add the **0.5 mm "open" tick** to the collar's scale.

**Size of the job:**
- Write the part early, keep a progress log at the top of the README, and commit-ready files after each step.
- Order: hinge + magnets + removals → swing and check 3 → tool lines, walls, print → lead → renders (lid shut, lid open, release view) and README.
- If you run long, stop after the checks and leave the renders and README polish for a follow-up.
- Don't run `bay_check.py --roll` or `--search`.

**Don't:** sync to Fusion, edit Documents 1–3, the procedure or the parts list (job R3), or commit (the main session reviews and commits).

## 7. Job R4: the firmware's departures into Documents 2–3 (settled, session 11)
**The code is the reference**: it compiles and was written from Document 3 with the same names. Where the two differ, Document 3 (and Document 2's reasoning) are brought in line with the code, unless the code is clearly wrong. In that case stop and report it; don't change the firmware.

**Input:** `firmware/odin_hand/README.md`, "Departures from Document 3" (22 numbered items; the earlier count of 24 may include sub-items: list what you find). Confirm each item against the source in `firmware/odin_hand/` before writing it into the documents.

**Where things go:**
- Document 3 (`docs/build_document3.py`) holds the pseudocode, the constants table (the `K(...)` rows), the command list (§5.12) and the pin map as data.
- Document 2 (`docs/build_document2.py`) holds the reasons, the fault table and §18.2's command groups. It imports Document 3's data.
- Document 1 imports some of it too: re-run every generator at the end.

**Items:**
- Each departure becomes either a corrected pseudocode line or constant row in Document 3, or a sentence of reasoning in Document 2, or both.
- New constants and commands (`STALL_TORQUE_KGCM`, `BENCH_STALL_MS`, `BENCH_DUTY_MAX`, `resume`, `digitcal`, `wdttest`, `get` with no name) get rows and command entries in the documents' usual style, each with the test that sets it.
- Item 1: rows marked "ceiling" that are really floors (`BATT_CUT_V`, `BATT_COLLAPSE_V`) need the table to say "floor"; add a floor marker if the table has none.

**Document 2 §18.2's `arm` list:** make it match the code's command table (`firmware/odin_hand/README.md` "Commands": the ones marked "armed"). Today it says only `d`, `goto`, `mode`, `pattern`. The code also arms `cal`, `home`, `newtendon`, `t2`, `t3`, `t5`, `emg … m` and `wdttest`. Check each against the source. Also: while a test runs, only `stop` and `coast` are accepted.

**Release text:** the firmware README's "What is undecided" still says the mechanical release is "not designed". Leave the documents' release text to job R3, but correct that README line: designed (D-038), not yet built or tested.

**Style:** team documents are original documents in plain language. Write the corrected behaviour as the design, with no "changed from" notes or lists of earlier versions. Afterwards, the firmware README's "Departures" section says the documents match the code as of the date, and keeps only anything you deliberately left different (with the reason).

**Checks:**
- Every generator runs.
- Grep the generated text (convert the .docx with the project's helpers or python-docx) for each of the 22 items and for every armed command.
- Report anything in the documents that contradicts the code beyond the README's list (spot-check the constants table against `config.h`).

**Don't** edit the firmware's code, CAD or params, commit, or run another agent.

## 8. Job R2b: the screwed lid with the pull-tab couplers (session 11, after R2 was reverted)
**Why:** R2's hinged lid worked, but its stop at 105° can't be made strong. The stop sits 3.5 mm from the axis and the lid's far edge is 67 mm out, so about 2 N at the edge could break it, and no layout reaches 20 N. **Ahaan (2026-11-27):** tools are fine; go back to the screwed lid. R2's commits are reverted (5912808, e4a1de3), so `cad/forearm_wrist_v1` and params are back to the 2-screw lid. **coupler_v2 stays:** it also fixed the real v1 couplers' mid-travel clash.

**Job (Opus, high; small and narrow):**
1. **The thumb-side lid-screw tab blocks index's pull tab at the open stop** (coupler_v2 README, R1). Fix it with the least change, for example:
   - cut back or reshape the −X tab (and its lid pad);
   - move the −X screw along y (`LID_SCREWS` is shared ±X; split it per side only if needed).

   Keep the lid held by 2 screws, every wall ≥ 1.6, the countersink rules (rule 41, `CSK_PAD`) and support-free printing standing. Index's tab needs ≥ 1.0 mm at rest from every fixed part, as R1's check.
2. **Check 3 with the real couplers:** replace the Ø4 rods with coupler_v2's builders and `COUPLER_DIGITS` (open, mid, full travel; design roll ± 10°) against the collar, the lid and the envelopes. R2 did this: `git show 5ea4b2c -- cad/forearm_wrist_v1/forearm_wrist_v1.py` has its code to reuse. Take only check 3, not the hinge.
3. **Release with the screwed lid:**
   - the access paths must be clear with the lid off (as R1 assumed);
   - the order becomes: 2 screws out with a 2.0 hex key, unplug the switch lead, lid off, then pull the tabs.

   Re-run plain `cad/coupler_v2/bay_check.py` (no `--roll`, no `--search`) if the fixed parts it reads change. `bay_geom.py` reads `FW.lid_tabs()` / `FW.lid_pads()`, so keep those names working. Expected: R1's numbers, with index ≥ 1.0 from the tab.
   - `bay_keepout.step` (gitignored) was last regenerated by R2 with the hinge parts. Regenerate it with `bay_check.py --keepout` if the tab change needs it.
4. Re-run `forearm_wrist_v1.py --full`. Augura on the collar if the tab changed. Update the README: the lid-tab text, the check 3 numbers, the coupler_v1 mentions now coupler_v2, and Ø2 × 6 pins with pull tabs. Update the coupler_v2 README's lid-tab paragraph.
5. Params changes go in the file; the main session commits them separately. **No commits, no Fusion, no other agents.** Keep a progress log at the top of the README.

## 8b. The release as built (after R2b; this replaces §5–§6 for every text job)
- **Lid:** the 2-screw lid (R2's hinged lid was reverted: its 105° stop couldn't take more than ≈ 2 N at the lid's edge). Ahaan: tools are fine.
- **Couplers (`cad/coupler_v2`):**
  - thumb, middle, ring, little have pull-tab pins (Ø2 × 6 + a PC tab);
  - **index has a plain flush Ø2 × 4 pin, pushed out 3 mm with a 1.5 mm hex key from the thumb side.** Its tab would run 1.8 mm into the lid's thumb-side screw tab.
- **Index's key reaches its pin only from 5 mm of index travel on.** At the open stop it lines up with the lid-screw insert.
  - **Planned hand removal:** park index at ≈ 7 mm with `arm` then `goto 1 0.27`. That's 7 / 25.5 of travel, an existing firmware command, so the firmware doesn't change.
  - **Emergency release:** index works unless it is within 5 mm of open, and then the finger is nearly open anyway.
- **Release steps:**
  1. 2 lid screws out (2.0 mm key);
  2. unplug the switch lead, lift the lid off;
  3. in the order index (key), ring, middle, little, thumb (pull the rings 3 mm);
  4. lift each coupler out.
  
  Afterwards: loops back, pins home, lid on, power up, home.
- **Unverified:** the pull force (K2, U29), index's push force (K2), roll (U30, test first on the rig), every fit (coupon F/G), the 1.5 mm key's legs.

## 10. Job R3+R4 (one Sonnet agent, high): documents, parts list and the firmware's departures
**Do R3 first, then R4 (§7).**

**R3 sources:** §8b above (the release as built), `cad/coupler_v2/README.md`, `cad/forearm_wrist_v1/README.md`, the params blocks "coupler v2" and "forearm wrist end".

**R3 updates:**
- **Notes:**
  - D-038 in `notes/DECISIONS.md`: rewrite it to the release as built. Hinged lid considered and dropped, and why; index without a tab.
  - Q21–Q22 in `notes/OPEN_QUESTIONS.md`: answered as built.
  - U28–U30, plus a new U for index's push force and key reach.
  - Rules 44–45 in `notes/DESIGN_RULES.md` if anything new was learned. **A stop near a hinge axis multiplies the push at the lid's edge by edge distance over stop distance** is worth a rule.
- **Document 1** (`docs/build_document1.py`): the coupler, the lid and the release.
- **Document 2:** §15.3 and §20 item 1 (the release is designed, not yet built or tested).
- **Document 3:** bench step B14.
- **Assembly procedure** (`docs/build_assembly_procedure.py`):
  - the couplers (4 tabbed, index plain), assembly with the right pin per digit;
  - a service job "emergency release";
  - a service job "re-hooking after a release";
  - the hand-removal job with index parked at ≈ 7 mm;
  - coupler_v2's 6 of 255 access failures, stated.
- **Part breakdown** and **parts list** (`research/calcs/bom.py`):
  - pins: 4 × Ø2 × 6 + 1 × Ø2 × 4 per hand, plus the rig's;
  - a 1.5 mm hex key, CA glue, optional dry PTFE spray;
  - the lid screws and inserts stay.
- **Stage 1 test sheet:** K2 (the pull force under load; index's push force), U30 (roll with the rig on its side).
- **Re-run every generator** and `bom.py`.

**Style:** plain language, original documents (no "changed from" notes), each new term explained the first time.

**Then R4 (§7).**

**Report:** what changed in each file, the generators' run results, anything that didn't fit, and any contradiction you found between documents, CAD READMEs and code.

**Don't** touch CAD, params or firmware code (R4 may fix one line in the firmware README, as §7 says), commit, or start other agents.

## 9. Outcomes (the main session adds one entry after each job)
- **R1 (Opus high, ≈ 490k tokens, ≈ 82 min; committed 3fafddd params, 4c7c301 part):**
  - Done as briefed: `cad/coupler_v2`, the `COUPLER_PULL` / `COUPLER_DIGITS` / `COUPLER_RELEASE_ORDER` params, the bay checks (`bay_check.py`), the keep-out (`export/bay_keepout.step`, 16 MB, gitignored: regenerate with `bay_check.py --keepout`), and the Stage 1 rig on v2 with K2 instructions.
  - Used brief option 2 (a lower body, 4.82 tall, with bottom bevels) plus per-digit roll; no comb-point change.
  - Pairs ≥ 0.68 mm, fixed parts ≥ 1.12 mm at rest; access 249 / 255.
  - Found: roll has no tension stiffness (U30); comb-side rings cost 1.4–2.6 mm of spare travel at full close unless the comb plate gets pockets; the pull force estimate is 4–36 N (U29); the thumb-side lid tab blocks index.
  - Main session: D-038, rules 44–45, U29–U30, Q21–Q22; Fusion: coupler_v2 uploaded (keep-out skipped via `SKIP` in `tools/fusion_sync.py`), rig coupler files and assembly given new versions.
  - **R2 waits on the next session** (Ahaan asked to wrap up session 10 here). Before R2: Ahaan's call on roll guides (test first, or ribs in the collar).
- **R2 (Opus high, session 11; committed 6556d56 + 5ea4b2c, then reverted 5912808 + e4a1de3):**
  - Built the hinged lid: hinge on +X parallel to Y at z 3.5, stop at 105°, 3 pairs of Ø3 × 2 magnets on −X, switch lead along +X. Every check passed.
  - Its stop shelf sits 3.5 mm from the axis, with the lid's edge 67 mm out, so ≈ 2 N at the edge could break it, and no layout reached 20 N (rule 46).
  - **Ahaan: tools are fine, back to the screwed lid.** The paused-and-resumed agent was interrupted twice by session ends.
- **R2b (Opus high; committed 28be663 params, d515064 part):**
  - The screwed lid's thumb-side tab overlaps index's pull tab, 1.8 mm at rest.
  - Ahaan chose **index without a tab**: a flush Ø2 × 4 pin pushed out with a 1.5 mm key, reachable from 5 mm of index travel.
  - Checks 3 and 5 now use the real couplers. Access 199 / 204 for the tabbed four.
  - Fusion: coupler_v2 index files uploaded; bay-layout files, the wrist assembly and envelopes have new versions.
- **R3 + R4 (one Sonnet high agent; committed 3633823; stopped once at the 5-hour limit and resumed):**
  - D-038 rewritten, rules 46–47, U31.
  - Documents 1–3, the procedure (S7 emergency release, S8 re-hooking), the part breakdown, the parts list (base $268–513, mid $390) and the test sheet (K2, U30).
  - The firmware's 22 departures folded into Documents 2–3 (149 constants; the `arm` list fixed).
  - The main session fixed the last stale release comment in `safety.cpp` (a comment only).
