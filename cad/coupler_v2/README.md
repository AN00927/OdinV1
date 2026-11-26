# Coupler v2 (tendon coupler with a pull-tab pin)

## Progress log (job R1, 2026-11-26; for resuming)
- **Done:**
  - `coupler_v2.py`: body, pin Ø2 × 6, PC pull tab, loops, bay placement `frame()`.
  - Params block `COUPLER_PULL` / `COUPLER_DIGITS` / `COUPLER_RELEASE_ORDER`.
  - `bay_geom.py`: the fast GJK model, checked against OCC (always 0.02 mm on the safe side).
  - `bay_check.py`: search and checks, the keep-out for job R2, render STEPs, renders.
  - coupler_v1's README marked superseded. Stage 1 rig switched to v2 and re-run.
- **How the layout was found:**
  1. First search (ring in front of the pin only): middle, ring and little had no option clear of the bay-face parts. Added the "ring end" option (the same tab turned over so its ring points toward the comb).
  2. Second search: index/middle still met body to body near the comb (best 0.31 mm). The body was made 0.47 lower (stacked-strand allowance reviewed) and given a 1.3 mm bottom bevel.
  3. Third search and the full checks: everything passes except access at 6 of 255 ring positions (below).
- **Final run:** `bay_check.py --roll` (≈ 25 min) wrote `export/bay_report.txt`; then `--keepout` rewrote the keep-out from coarse hulls.
- **Next (main session / R2):** decide the open points under "Needs a decision"; R2 builds the lid round `export/bay_keepout.step`; add `cad/coupler_v2` to CLAUDE.md's folder table; sync to Fusion.

**Provisional part (Phase 3, brief `notes/briefs/2026-11-26_mechanical-release.md`).** Replaces `cad/coupler_v1`. Same job: it joins a finger's tendon to its drive tendon in the forearm's wrist bay (5 in the forearm, 1 on the Stage 1 rig). New: the pin carries a **pull tab**, so a finger can be freed by hand, with no tools, if the power dies while the hand grips.

> **In plain terms:** the same tiny U-shaped holder as before, with a steel pin through both tendon loops. The pin is now longer, and its outer end is glued into a small flat plastic tab with a ring hole. To free a finger, hook the ring with a fingernail, a pen tip or a bent paper clip and pull it 3 mm along the pin. The pin's tip comes out of the slot, both loops are loose, and the finger springs open. The pin stays held in the holder's wall, so nothing falls into the forearm. To put it back: lay the loops in, push the tab home until it touches the holder.

## Terms
- **Clevis / body:** the U-shaped printed holder. **Slot:** the 1.4 mm gap between its two walls, open on top, where both loops sit.
- **Near wall / far wall:** the body's wall on the tab's side / the other wall. The pin is a **snug** fit in the near wall (it can't creep out on its own) and a **running** fit (slides freely) in the far wall.
- **Pull tab:** the 3.6 mm thick printed PC plate on the pin's outer end. Its **ring** is the Ø4.5 hole you hook. Its **boss** is the part that grips the pin; the boss's face resting on the body is the pin's "home" stop.
- **Pull stroke:** how far the tab must be pulled to free both loops: 3.0 mm.
- **Roll:** turning of the coupler about its own tendon line (like a bead turning on a string). **Design roll:** the angle each coupler is fitted at.
- **Stack:** the rigid length that travels in the bay: finger crimp 5 + body 5 + drive knot 2 = 12 mm (`COUPLER_STACK`, unchanged).
- **Teardrop hole:** a round hole with a pointed 45° roof so it prints without support; drilled round afterwards.
- **GJK:** a standard computer method for the exact distance between two convex shapes; used here for the fast clearance scans.

## Sizes (all from `params/odin_params.py`: `COUPLER_L`, `COUPLER_W`, `COUPLER_PULL`)
| What | Value | Why |
|---|---|---|
| Body | 4.0 wide × 5.0 long × **4.82 tall**, pin centre 2.87 above the bottom; 1.3 × 45° bevel along both bottom long edges | width and length as coupler_v1 (stack unchanged). 0.47 lower than v1: under the pin 1.07 = two stacked strands 0.94 + 0.13 (v1 had a 0.6 gap; under tension the strands hug the pin, and at assembly two strands lying stacked on the floor still leave the pin's path 0.13 clear). The bevel keeps index and middle apart near the comb |
| Slot | 1.4 wide, open on top | both loops side by side need 0.94 |
| Pin | steel dowel **Ø2 × 6** (a stock length) | 4.0 through the body + 2.0 in the tab |
| Near wall hole | **drill Ø2.0** (snug) | holds the pin when the tendons are slack; DEFAULT until coupon rows F/G |
| Far wall hole | **drill Ø2.2** (running, +0.2) | the pin slides out easily; DEFAULT |
| Tab bore | **drill Ø2.0**, 2.0 deep (blind), pin pressed in + CA glue | the pin bottoms in it, which sets its length past the tab |
| Tab | 3.6 thick, centred on the pin axis; reaches 6.78 beyond the body's side (8.78 from the tendon line); 8.8 long along the tendon | 0.8 wall round the bore; ring rim 1.0 |
| Ring | Ø4.5 hole, centre 5.53 out and 3.75 along from the pin | brief: ≥ 4.5; 0.8 wall to the bore |
| Pull stroke | **3.0** = far wall 1.3 + slot 1.4 + 0.3 | pulled, the pin's tip is 0.30 into the near wall, 0.48 clear of the nearest loop strand; 1.0 of the near wall still grips the pin |

The tab lies in the plane of the pin axis and the tendon line, at the pin's height. Its 3.6 mm thickness is inside the body's 5.29 mm height, so it adds nothing across that plane. One printed tab serves every coupler: turned over about the pin it puts its ring toward the comb instead of the hand, and flipped it works on the other side of the body (it is symmetric about its mid-plane).

## Pull force (estimate, unverified: bench test K2)
- **Loops:** each loop wraps the pin about 180°. With tension T in the tendon, a loop presses on the pin with a total (scalar) force of about π T / 2. The axial friction from both loops is about **π μ T**. That agrees with the brief.
- **Walls (added here):** the two loops sit side by side, so the two tendon pulls are offset sideways by 0.47–0.93 mm. That twist is taken by the two walls (2.7 mm apart) as a pair of forces of T × offset / 2.7. The walls' friction on the pin adds 2 μ_w × that force (PC on steel, μ_w 0.25–0.4, estimate).
- **Snug grip** of the near wall: unknown, guessed 1–3 N.

| Tension T | μ 0.1 (polished, lubed) | μ 0.2 (dry) |
|---|---|---|
| 10 N | 4.0–5.9 N + grip | 7.2–9.0 N + grip |
| 20 N | 8.0–11.8 N + grip | 14.3–18.1 N + grip |
| 40 N | 16–24 N + grip | 29–36 N + grip |

A fingernail manages roughly 5–10 N (a guess; K2 will tell). So **release by hand works at low tension but may not at a hard grip.** Things that lower it:
- a polished pin and dry PTFE lube (μ toward 0.1);
- a narrower slot (it keeps the loops close together, so the wall term shrinks);
- easing the tension first: push the gripped finger slightly further closed by hand, which slackens its tendon, then pull the tab.

## Roll: what holds each coupler's angle (important)
- **The tendons give no roll stiffness, at any tension.** Both tendons pull along one straight line through the pin's centre. Turning the coupler about that line moves each loop's contact point round the line at a fixed distance, so neither tendon gets longer or changes direction. Nothing pulls it back.
- **What does hold it:**
  - the braids' own twist stiffness. Unknown. A solid Ø0.47 PE rod would give about 1.4 N·mm² of twist rigidity; a braid perhaps 1–10 % of that. Over 30 mm of free tendon that is about 0.0005–0.005 N·mm per radian (estimate);
  - friction and contact with neighbours.
- **What turns it:**
  - the tab and pin hang off the line: the whole coupler weighs about 0.32 g with its centre of mass about 2.2 mm off the line, so up to ≈ 0.007 N·mm when the forearm is horizontal. That is enough to turn it a long way against the braid's twist;
  - in the stand pose (forearm vertical, hand up) gravity runs along the line and the torque is zero.
- **So the design roll is set at assembly and is not actively held.** The checks below use the design roll ± 10° (as the brief asks) and also report how far each coupler can turn before it touches something. A roll test on the rig (tilt the rig on its side with the tendon under 5 N and watch the tab) should come before the forearm is printed.

## Pictures
| Five couplers seen from the comb end (worst index/middle pair) | From above, mid-travel | Open stop | One coupler: home and pulled |
|---|---|---|---|
| ![comb end](renders/bay_from_comb_worst_pair.png) | ![top](renders/bay_top_mid_travel.png) | ![open](renders/bay_open_iso.png) | ![pulled](renders/coupler_home_and_pulled.png) |

In the comb-end view, +X (little-finger side) is to the right. On the thumb side, index is on top with its tab out and tipped down; middle is under it with its tab tipped 30° down and out; thumb is at the bottom with its tab inward. On the little-finger side, ring's tab points up and out and little's points inward. The red blocks are the connector board, header and harness stand-ins.

## Layout in the bay (`COUPLER_DIGITS`, found by `bay_check.py --search`)
Roll is measured about each tendon line (right-hand rule about its hand-ward direction): 0 = slot open toward +Z (the back of the hand), +90 = toward +X (the little-finger side). "Ring end" says whether the tab is fitted with its ring toward the hand or toward the comb (the same tab, turned over).

| Digit | Roll | Tab points (pull direction) | Ring end | Why |
|---|---|---|---|---|
| index | −15° | outward (−X), tipped 15° down | hand | the connector board's arms sit 3.6 above its line at the front, so it must stay slot-up; only outward tabs clear the board and the upper wrist screw head |
| middle | −30° | outward (−X), tipped 30° down | comb | a flat tab crosses the index tendon or meets the bay-face harness; tipped down it clears both |
| thumb | −15° | inward (+X), tipped 15° up | hand | outward-up tabs meet middle's tab |
| ring | +135° | toward +X, tipped 45° up | comb | in front of the pin every option met the bay-face harness or clips |
| little | −15° | inward (−X), tipped 15° down | comb | outward meets the lower wrist screw head; in front, the lower clip |

**Release order** (`COUPLER_RELEASE_ORDER`, top ones first): index, ring, middle, little, thumb.

## Checks (run `bay_check.py`; numbers from `export/bay_report.txt`)
All with the real shapes (body + pin + tab, plus the crimp sleeve and knot that travel with them). Each coupler travels from the open stop (stack front at y −5.5) to full travel (stack back at y −43). Rolls are the design roll ±10°.

**Pairs, 17 × 17 positions × 3 × 3 rolls.** The rest checks need ≥ 0.5 mm; the pull checks need ≥ 0.3 (one coupler pulled, the other anywhere). All pass.

| Pair | Rest | One pulled | Where |
|---|---|---|---|
| index / middle | **0.68** (OCC 0.70) | 0.68 | both at full travel, body to body; the tightest pair |
| thumb / middle | 1.51 | 0.94 (middle pulled) | middle's tab over thumb's body |
| ring / little | 0.99 (OCC 1.03) | 0.99 | both at full travel, body to body |
| all others | > 5 | > 5 | |

**Fixed parts (need ≥ 1.0 at rest).** All pass:
- index 1.12 (the connector board's arm above it, at the open stop, roll −25°);
- middle 2.53, ring 2.57 (the bay-face harness strip, from the crimp);
- thumb 2.90, little 4.63.

Pulled by the stroke, the nearest are thumb 0.47 (the harness strip; aim 0.3) and index 1.12. Other digits' tendons are ≥ 2.78 away. The tab edges are ≥ 1.0 from the bay face (the crimp's front stays at the designed 0.5 open-stop gap).

The fast model's worst cases were re-measured with OCC on the real solids: the same to within its 0.02 mm allowance.

**The lid's screw tabs are in the way, for index only.** Index's outward tab touches the collar's front-left lid-screw tab (`lid_tabs()`, y −4.9 … −17) at the open stop. Every other digit keeps ≥ 2.27 mm from the tabs and the lid's pads. Index has no other option clear of the board's arm and the wrist screw head. So job R2 must remove (or at least cut back) the lid-screw tab on the thumb side.

**Spare travel cost of the comb-side rings.** A ring toward the comb puts the tab 2.5 mm behind the stack's back end. At full travel (stack back at y −43), the comb face (y −47) is then this close:

| Digit | Nearest part to the comb face | Gap |
|---|---|---|
| middle | tab | 2.57 |
| ring | tab | 2.19 |
| little | tab | 1.36 |
| index, thumb (ring toward the hand) | knot | 3.97 / 4.00 |

So the spare travel before a hard stop drops from 4.0 to 1.4–2.6 for those three. Braid stretch at 40 N is ≈ 0.8, so little has ≈ 0.5 left for creep. The cheap fix is in the future drive cartridge: a shallow pocket in the comb plate behind each of those tabs. This keep-out shows where.

**Roll room** (how far each coupler can turn from its design roll before it comes under its need, and before it touches anything):

| Digit | Under the need at | Touches at |
|---|---|---|
| index | −25 / +25° | −35 / +30° |
| middle | −20 / +20° | −25 / +20° |
| thumb | −30 / beyond +90° | −35 / beyond +90° |
| ring | −30 / +60° | beyond −90 / +60° |
| little | −50 / +25° | beyond −90 / +30° |

Nothing holds the roll (see above), so this is the real margin.

## Access for the release
- **The test:** a straight Ø3 probe from above (lid open, up to z 30) into each ring's hole, within 20° of the ring's axis. It must clear the fixed parts, the bay walls below the split line, the bulkhead and comb planes, its own coupler, and every coupler not yet removed, in all 17 positions × 3 rolls.
- The most nearly vertical free direction is used, so the opened lid has the least to avoid.

| Order | Digit | Reachable | Probe angle from vertical |
|---|---|---|---|
| 1 | index | 51 / 51 | 2–14° |
| 2 | ring | 50 / 51 | 15–67° (its ring faces 45° sideways) |
| 3 | middle | 51 / 51 | 2–43° |
| 4 | little | 51 / 51 | 1–28° |
| 5 | thumb | 47 / 51 | 1–38° |

**Overall: 249 of 255 (98 %).** The 6 that fail are all at or near the open stop:
- ring at travel 0 (blocked by the harness strip, −0.35 mm);
- thumb at travel 0–3.2 mm, where its hand-side ring sits under the hand plug, the connector board and the bulkhead.

A finger that close to open hardly needs releasing. Since the roll is free, the coupler can also be nudged round with the probe first.

## Keep-out for job R2 (`export/bay_keepout.step`, 30 solids)
For each digit (thumb, index, middle, ring, little), six solids:
- `<digit> body swept`, `<digit> pin swept`, `<digit> tab swept`, `<digit> crimp swept`, `<digit> knot swept`: the convex hull of each piece over its whole travel, rolls −10 … +10° (5 steps), at rest and pulled by the stroke;
- `<digit> ring access path`: the hull of the Ø3 probes used, up to z 30.

Overall x −49.5 … 24.1, y −46.0 … −4.9, z −15.2 … 31.4 (the 0.4 mm inflation puts the crimps' front 0.07 past the bay face: ignore that sliver). The wide wedge in the picture is ring's access path, leaning across the open top toward −X.

![keep-out](renders/keepout_from_comb.png) Job R2's lid, hinge and magnets must stay out of all of it, open and shut.
- All five access paths lean toward −X (the thumb side): ring's clearly (it reaches x −49.5 at z 30), the others only slightly. So a hinge on the **+X side**, with the lid swinging over to +X, keeps the opened lid out of them.
- The hulls are built from coarse tessellations snapped to a 0.25 mm grid, with every vertex pushed 0.4 mm outward (the fine hulls made a 250 MB file), so the keep-out errs up to about 0.4 mm on the large side. `bay_report.txt` section 6 lists the fine-hull extents from the full run; `--keepout` wrote the file in `export/`.

## Print
- **Material:** PC on the X1E for the forearm (beside the warm drives, rule 19a/19b); PETG is fine on the rig. Use 0.12 mm layers and 100 % infill.
- **Body:** stands on its bottom, slot up (`export/coupler_print.stl`). Augura: no supports, two short bridges (0.5 and 0.8 mm) over the hole roofs. Use a **brim**: the bevels leave only a 6 mm² footprint, so print several on one brim.
- **Tab:** lies flat (`export/tab_print.stl`). Augura: no supports; one 0.5 mm bridge; a 0.65 mm wall over the bore's teardrop roof (glue-only load); brim recommended (21 mm²).
- **Drill after printing:** near wall Ø2.0, far wall Ø2.2 (which wall is "near" depends on the digit's tab side; mark it), tab bore Ø2.0 × 2.0 deep (blind).

## Bought parts (per coupler)
- 1 × steel dowel pin **Ø2 × 6** (polished if you can get it).
- 1 × crimp sleeve (ID 1.0 × OD 1.6 × 5, `CRIMP_SLEEVE`) for the finger loop; the drive loop is a knot.
- CA glue (thin) for the tab; optional dry PTFE spray for the pin.

## Assembly
1. Press the pin into the tab's bore until it bottoms, with a drop of CA. 4.0 mm sticks out.
2. Tie and crimp the loops as for coupler_v1 (its README): finger loop crimped at the open mark, drive loop knotted ≤ 2 mm.
3. Drop both loops into the slot. Turn the coupler to its design roll with the tab on its side (table above), slide the pin in from the tab side through both loops until the tab's face meets the body. The far tip ends flush with the far face.

## Release (power off, hand gripping)
1. Open the lid (job R2: hinge and magnets).
2. In the order index, ring, middle, little, thumb: hook the ring (fingernail, pen tip or bent paper clip), pull it 3 mm along the pin (the table's pull direction) until it stops loosening. The finger opens.
3. Lift the coupler out on its pin and put it aside.
4. If a pull is too hard: push that finger a little further closed by hand to slacken its tendon, then pull.
5. Afterwards: loops back in, pins home, lid shut, power up, home the drives.

## Needs a decision (main session)
- **Roll is not held by anything reliable** (see "Roll"). The layout keeps its clearances for ±10° and has 20–25° of room at its tightest (middle, index). Options:
  - accept it, and test the roll on the rig first;
  - add light roll guides to the collar (job R2), for example thin ribs that the bodies (not the tabs) can rest on;
  - a two-strand drive loop. Its two strands would give real roll stiffness under tension, but this changes the spool. Not recommended now.
- **Lid-screw tab (thumb side):** must go or be cut back for index (R2 removes the screws anyway).
- **Spare travel:** middle, ring and little lose 1.4–2.6 mm of spare at full travel unless the future comb plate gets pockets behind their tabs.
- **Pull force:** may be more than a fingernail at a hard grip. Bench test K2 decides (rig: tab on −X, hook a spring scale in the ring).

## Still unverified
- All fits: near wall snug Ø2.0, far wall Ø2.2, tab bore Ø2.0 + CA. These are DEFAULT until coupon rows F/G (T1).
- Pull force 4–36 N + grip (K2); the snug grip itself (guessed 1–3 N).
- The braid's twist stiffness and how far a coupler rolls on the rig with the forearm horizontal.
- The reduced 0.13 mm assembly gap under two stacked strands (check that the pin passes over both loops easily on the first print).
- The 0.33 mm of plastic under the far hole's mouth beside the bevel (watch it on the first print).
- The ring's 45° probe angle: try it with a real paper clip.
- Envelopes from forearm_wrist_v1 (harness, plug, board) are DEFAULT sizes until the bought parts are measured.
- **Not yet synced to Fusion** (Odinv1, `tools/fusion_sync.py`); the main session does it.

## Files
- `coupler_v2.py`: the part. Run `uv run --no-project --python 3.12 --with build123d python cad/coupler_v2/coupler_v2.py` (about 10 s; `--print-step` also writes the print-pose STEPs). Importing it builds nothing. Other scripts use:
  - `make_coupler(side)`, `make_pin(side)`, `make_tab(side, end)`, `make_pin_tab(side, pulled, end)` and `loop()`;
  - `stack_pieces()`;
  - `frame(d, s, roll_extra)` and `coupler_in_bay(d, s, ...)`, the bay placement (the same tendon lines as forearm_wrist_v1, re-derived from params so that forearm_wrist_v1 can import this file);
  - `pull_dir_world(d)`.
- `bay_geom.py`: the fast clearance model (GJK on convex hulls of the real solids' tessellations; the fixed parts come from forearm_wrist_v1's builders).
- `bay_check.py`: the checks above. `--roll` adds the roll room (about 25 min in all). `--keepout` redoes only the access and keep-out. `--search [--only=index|ring]` is the layout search (≈ 6 min a group).
- `export/`:
  - parts: `coupler.step`, `pin.step`, `tab.step`, `pin_tab.step`, `coupler_with_loops.step`, `coupler_pulled.step`, `coupler_print.stl`, `tab_print.stl`, `coupler_report.txt`;
  - bay: `bay_report.txt`, `bay_search.txt` (the last search run: the thumb-side group), `bay_keepout.step`;
  - for renders: `bay_couplers_{open,mid,closed,worst_pair}.step`, `bay_collar.step`, `bay_lid.step`, `bay_envelopes.step`.
