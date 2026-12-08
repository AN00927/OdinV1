# Coupler v2 (tendon coupler with a pull-tab pin)

## Progress log (for resuming)
- **Fix (2026-12-08):** `bay_geom.tray_tongues()` built the thumb-side tongue of the future tray at z −25 … −12 instead of −12 … 1. Its outline is mirrored and was extruded along its own normal (rule 48). With the tongue in its place, plain `bay_check.py` (2.9 min) still passes. One number changed: middle's pulled tab comes 0.51 mm (OCC 0.53) from that tongue at full travel, roll −20°. The aim is ≥ 0.3 mm; the old figure was 2.53 to the harness strip. The collar's own joint pad had the same mistake (`cad/forearm_wrist_v1`, fixed too). `--roll` was not re-run: the roll room is measured against the fixed parts, and only middle's pulled figure moved here.
- **Job R1 (2026-11-26), done:**
  - `coupler_v2.py`: body, pin Ø2 × 6, PC pull tab, loops, bay placement `frame()`.
  - Params block `COUPLER_PULL` / `COUPLER_DIGITS` / `COUPLER_RELEASE_ORDER`.
  - `bay_geom.py`: the fast GJK model, checked against OCC (always 0.02 mm on the safe side).
  - `bay_check.py`: search and checks, the keep-out, render STEPs, renders.
  - coupler_v1's README marked superseded. Stage 1 rig switched to v2 and re-run.
  - How the layout was found:
    1. First search (ring in front of the pin only): middle, ring and little had no option clear of the bay-face parts. Added the "ring end" option (the same tab turned over so its ring points toward the comb).
    2. Second search: index/middle still met body to body near the comb (best 0.31 mm). The body was made 0.47 lower (stacked-strand allowance reviewed) and given a 1.3 mm bottom bevel.
    3. Third search and the full checks: everything passed except access at 6 of 255 ring positions, and **index's tab ran through the collar's thumb-side lid-screw tab** (see below).
- **Job R2b (2026-11-27), done:** the lid stays the 2-screw lid, so **index has no pull tab** (Ahaan's choice).
  - Index keeps this body (with both walls drilled Ø2.0) and its roll, and carries a plain flush Ø2 × 4 pin, as coupler_v1 did. A 1.5 mm hex key pushes it out from the thumb side.
  - The other four digits keep their tabs.
  - Code: ring end 0 in `COUPLER_DIGITS` means "no tab". The builders, `coupler_in_bay`, `bay_geom` and the keep-out handle it. `bay_check.py` has a new check 5 (the key push-out). The collar's lid-screw tabs and the closed lid's pads are now ordinary fixed parts in every check.
  - Plain `bay_check.py` re-run (3.5 min): everything as in R1, and index is now 4.50 mm from the lid tabs. The key works from 5.0 mm of index travel on, **not at the open stop** (see "Index: the key push-out").
- **Next (main session):** decide the points under "Needs a decision" (index's service position above all); add `cad/coupler_v2` to CLAUDE.md's folder table; sync to Fusion (new files: `coupler_index*.step`).

**Provisional part (Phase 3, brief `notes/briefs/2026-11-26_mechanical-release.md`).** Replaces `cad/coupler_v1`. Same job: it joins a finger's tendon to its drive tendon in the forearm's wrist bay (5 in the forearm, 1 on the Stage 1 rig).
- New: the pin carries a **pull tab**, so a finger can be freed by hand, with no tools, if the power dies while the hand grips.
- **Index is the exception.** Its tab would run into the lid's screw tab, so index has a plain pin that you push out with a 1.5 mm hex key.

> **In plain terms:** the same tiny U-shaped holder as before, with a steel pin through both tendon loops.
> - **Thumb, middle, ring, little:** the pin is longer, and its outer end is glued into a small flat plastic tab with a ring hole. To free a finger, hook the ring with a fingernail, a pen tip or a bent paper clip and pull it 3 mm along the pin. The pin's tip comes out of the slot, both loops are loose, and the finger springs open. The pin stays held in the holder's wall, so nothing falls into the forearm.
> - **Index:** there's no room for a tab beside it (the screw that holds the lid is in the way), so its pin is a plain 4 mm pin, flush with both sides. You push it 3 mm with a 1.5 mm Allen key from the thumb side, and the finger is free. The pin also stays in the holder.
> - **The catch:** at the fully-open position, index's pin lines up with the lid screw and the key can't get in. Index has to be at least a little closed (5 mm of tendon travel; plan on 7). Use the service position for planned removal; in an emergency, a gripping finger is closed further than that anyway.

## Terms
- **Clevis / body:** the U-shaped printed holder. **Slot:** the 1.4 mm gap between its two walls, open on top, where both loops sit.
- **Near wall / far wall** (tabbed digits): the body's wall on the tab's side / the other wall. The pin is a **snug** fit in the near wall (it can't creep out on its own) and a **running** fit (slides freely) in the far wall.
- **Pull tab:** the 3.6 mm thick printed PC plate on the pin's outer end. Its **ring** is the Ø4.5 hole you hook. Its **boss** is the part that grips the pin; the boss's face resting on the body is the pin's "home" stop.
- **Pull stroke:** how far the tab must be pulled to free both loops: 3.0 mm.
- **Flush pin, push-out** (index): a plain Ø2 × 4 pin, as long as the body is wide, so it ends flush with both faces. **Exit side:** the side the pin is pushed out of (index: +X, toward the little finger). The key comes in from the other side (the thumb side).
- **Hex key / L-key:** an L-shaped Allen key. Its **short leg** goes into the hole; the **long leg** is the handle. **Bend:** the corner between the two.
- **Roll:** turning of the coupler about its own tendon line (like a bead turning on a string). **Design roll:** the angle each coupler is fitted at.
- **Stack:** the rigid length that travels in the bay: finger crimp 5 + body 5 + drive knot 2 = 12 mm (`COUPLER_STACK`, unchanged).
- **Travel:** how far a coupler has moved from the **open stop** (finger fully open, the stack's front 0.5 mm behind the bay face) toward the comb; about 25.5 mm at full close.
- **Teardrop hole:** a round hole with a pointed 45° roof so it prints without support; drilled round afterwards.
- **GJK:** a standard computer method for the exact distance between two convex shapes; used here for the fast clearance scans.

## Sizes (all from `params/odin_params.py`: `COUPLER_L`, `COUPLER_W`, `COUPLER_PULL`)
| What | Value | Why |
|---|---|---|
| Body | 4.0 wide × 5.0 long × **4.82 tall**, pin centre 2.87 above the bottom; 1.3 × 45° bevel along both bottom long edges | width and length as coupler_v1 (stack unchanged). 0.47 lower than v1: under the pin 1.07 = two stacked strands 0.94 + 0.13 (v1 had a 0.6 gap; under tension the strands hug the pin, and at assembly two strands lying stacked on the floor still leave the pin's path 0.13 clear). The bevel keeps index and middle apart near the comb |
| Slot | 1.4 wide, open on top | both loops side by side need 0.94 |
| Pin (tabbed digits) | steel dowel **Ø2 × 6** (a stock length) | 4.0 through the body + 2.0 in the tab |
| Near wall hole | **drill Ø2.0** (snug) | holds the pin when the tendons are slack; DEFAULT until coupon rows F/G |
| Far wall hole | **drill Ø2.2** (running, +0.2) | the pin slides out easily; DEFAULT |
| Tab bore | **drill Ø2.0**, 2.0 deep (blind), pin pressed in + CA glue | the pin bottoms in it, which sets its length past the tab |
| Tab | 3.6 thick, centred on the pin axis; reaches 6.78 beyond the body's side (8.78 from the tendon line); 8.8 long along the tendon | 0.8 wall round the bore; ring rim 1.0 |
| Ring | Ø4.5 hole, centre 5.53 out and 3.75 along from the pin | brief: ≥ 4.5; 0.8 wall to the bore |
| Pull stroke | **3.0** = far wall 1.3 + slot 1.4 + 0.3 | pulled, the pin's tip is 0.30 into the near wall, 0.48 clear of the nearest loop strand; 1.0 of the near wall still grips the pin |
| **Index pin** | steel dowel **Ø2 × 4**, flush both sides (`plain_pin`) | as coupler_v1; no tab |
| **Index holes** | **drill both walls Ø2.0** (snug / press, `plain_hole`) | as coupler_v1; DEFAULT until coupon rows F/G |
| **Index push** | **3.0** toward +X with a 1.5 mm hex key from −X | the trailing end ends 0.30 past the slot (0.48 clear of the nearest strand), so both loops are free; 1.0 of the pin stays in the exit wall and 3.0 stands out of it. Pushed right through (4.0), the pin falls out |

The tab lies in the plane of the pin axis and the tendon line, at the pin's height. Its 3.6 mm thickness is inside the body's 4.82 mm height, so it adds nothing across that plane. One printed tab serves every tabbed coupler: turned over about the pin it puts its ring toward the comb instead of the hand, and flipped it works on the other side of the body (it is symmetric about its mid-plane).

## Pull and push force (estimate, unverified: bench test K2)
- **Loops:** each loop wraps the pin about 180°. With tension T in the tendon, a loop presses on the pin with a total (scalar) force of about π T / 2. The axial friction from both loops is about **π μ T**. That agrees with the brief.
- **Walls (added here):** the two loops sit side by side, so the two tendon pulls are offset sideways by 0.47–0.93 mm. That twist is taken by the two walls (2.7 mm apart) as a pair of forces of T × offset / 2.7. The walls' friction on the pin adds 2 μ_w × that force (PC on steel, μ_w 0.25–0.4, estimate).
- **Snug grip** of the near wall: unknown, guessed 1–3 N. **Index:** snug or pressed in both walls, so its grip is larger and also unknown.

| Tension T | μ 0.1 (polished, lubed) | μ 0.2 (dry) |
|---|---|---|
| 10 N | 4.0–5.9 N + grip | 7.2–9.0 N + grip |
| 20 N | 8.0–11.8 N + grip | 14.3–18.1 N + grip |
| 40 N | 16–24 N + grip | 29–36 N + grip |

A fingernail manages roughly 5–10 N (a guess; K2 will tell). So **release by hand works at low tension but may not at a hard grip.** A thumb pushing a hex key manages far more (tens of newtons), so index's push should not be the limit. Things that lower the force:
- a polished pin and dry PTFE lube (μ toward 0.1);
- a narrower slot (it keeps the loops close together, so the wall term shrinks);
- easing the tension first: push the gripped finger slightly further closed by hand, which slackens its tendon, then pull the tab or push the pin.

## Roll: what holds each coupler's angle (important)
- **The tendons give no roll stiffness, at any tension.** Both tendons pull along one straight line through the pin's centre. Turning the coupler about that line moves each loop's contact point round the line at a fixed distance, so neither tendon gets longer or changes direction. Nothing pulls it back.
- **What does hold it:**
  - the braids' own twist stiffness. Unknown. A solid Ø0.47 PE rod would give about 1.4 N·mm² of twist rigidity; a braid perhaps 1–10 % of that. Over 30 mm of free tendon that is about 0.0005–0.005 N·mm per radian (estimate);
  - friction and contact with neighbours.
- **What turns it:**
  - the tab and pin hang off the line: a tabbed coupler weighs about 0.32 g with its centre of mass about 2.2 mm off the line, so up to ≈ 0.007 N·mm when the forearm is horizontal. That is enough to turn it a long way against the braid's twist;
  - index has no tab and a centred pin, so its centre of mass is close to the line, and gravity hardly turns it;
  - in the stand pose (forearm vertical, hand up) gravity runs along the line and the torque is zero.
- **So the design roll is set at assembly and is not actively held.** The checks below use the design roll ± 10° (as the brief asks) and also report how far each coupler can turn before it touches something. A roll test on the rig (tilt the rig on its side with the tendon under 5 N and watch the tab) should come before the forearm is printed.

## Pictures
| Five couplers seen from the comb end (worst index/middle pair) | From above, mid-travel | Open stop, from behind | One coupler: home and pulled |
|---|---|---|---|
| ![comb end](renders/bay_from_comb_worst_pair.png) | ![top](renders/bay_top_mid_travel.png) | ![open](renders/bay_open_iso.png) | ![pulled](renders/coupler_home_and_pulled.png) |

| Index: flush pin, home and pushed 3 mm | Index's key at 8 mm of travel (works) | Index's key at the open stop (blocked by the lid tab) |
|---|---|---|
| ![index pin](renders/coupler_index_home_and_pushed.png) | ![key works](renders/index_key_pushout_travel8_comb_end.png) | ![key blocked](renders/index_key_open_stop_blocked.png) |

- **Comb-end views** (looking from the comb toward the hand): the thumb side is on the left. Index is top left; middle is under it with its tab tipped 30° down and out; thumb is at the bottom with its tab inward. On the little-finger side, ring's tab points up and out and little's points inward. The red blocks are the connector board, header and harness stand-ins.
- **Index key pictures:**
  - **Works:** the 1.5 mm key's short leg goes into index's pin from the thumb side, behind the lid-screw tab, and its long leg leans up and out over the side wall.
  - **Blocked** (cut at y −14.5): at the open stop the short leg runs into the thumb-side lid-screw tab (with its insert hole) on the left.
- Renderer colours are automatic.

## Layout in the bay (`COUPLER_DIGITS`, found by `bay_check.py --search`)
Roll is measured about each tendon line (right-hand rule about its hand-ward direction): 0 = slot open toward +Z (the back of the hand), +90 = toward +X (the little-finger side). "Ring end" says whether the tab is fitted with its ring toward the hand or toward the comb (the same tab, turned over); 0 = no tab.

| Digit | Roll | Tab points (pull direction) | Ring end | Why |
|---|---|---|---|---|
| index | −15° | **no tab**: flush pin, pushed toward +X (inward) by a 1.5 mm key from −X | 0 | it must stay slot-up (the connector board's arms sit 3.6 above its line at the front). Its only tab position (outward) ran through the thumb-side lid-screw tab, and the lid keeps its screws |
| middle | −30° | outward (−X), tipped 30° down | comb | a flat tab crosses the index tendon or meets the bay-face harness; tipped down it clears both |
| thumb | −15° | inward (+X), tipped 15° up | hand | outward-up tabs meet middle's tab |
| ring | +135° | toward +X, tipped 45° up | comb | in front of the pin every option met the bay-face harness or clips |
| little | −15° | inward (−X), tipped 15° down | comb | outward meets the lower wrist screw head; in front, the lower clip |

**Release order** (`COUPLER_RELEASE_ORDER`): index, ring, middle, little, thumb.
- **Index stays first.** Its key path doesn't depend on the other couplers (check 5 gives the same result with them in or out).
- Left in, index's body would block middle's ring at 9 of 51 positions, so taking index out first keeps the others' access as R1 found it.
- If index can't be reached (it sits within 5 mm of the open stop, so its finger is nearly open anyway), free the other four in the same order with index left in.
  - Ring and little are not affected.
  - Middle and thumb each lose a few ring positions (9 and 4 of 51), all within about 3 mm of their own open stop, where those fingers are nearly open too.

## Checks (run `bay_check.py`; numbers from `export/bay_report.txt`, 2026-11-27)
All with the real shapes (body + pin + tab, plus the crimp sleeve and knot that travel with them; index: body + flush pin). Each coupler travels from the open stop (stack front at y −5.5) to full travel (stack back at y −43). Rolls are the design roll ±10°. The collar's lid-screw tabs and the closed lid's pads are fixed parts like the others.

**Pairs, 17 × 17 positions × 3 × 3 rolls.** The rest checks need ≥ 0.5 mm; the pull checks need ≥ 0.3 (one coupler pulled or, for index, its pin pushed out; the other anywhere). All pass.

| Pair | Rest | One pulled / pushed | Where |
|---|---|---|---|
| index / middle | **0.68** (OCC 0.70) | 0.68 | both at full travel, body to body; the tightest pair |
| thumb / middle | 1.51 | 0.94 (middle pulled) | middle's tab over thumb's body |
| ring / little | 0.99 (OCC 1.03) | 0.99 | both at full travel, body to body |
| all others | > 5 | > 5 | |

**Fixed parts (need ≥ 1.0 at rest; pulled or pushed: aim ≥ 0.3).** All pass:

| Digit | At rest | Pulled / pushed | Lid-screw tabs and pads |
|---|---|---|---|
| index | 1.12 (the connector board's arm above it, open stop, roll −25°) | 0.65 (OCC 0.67): the pushed pin's end to the connector board, travel 4.8 | 4.50 |
| middle | 2.53 (the bay-face harness strip, from the crimp) | 0.51 (OCC 0.53): its tab to the thumb-side tray tongue at full travel (26.4), roll −20° | 3.01 |
| ring | 2.57 (harness strip) | 2.27 (its tab to the little-side lid tab) | 2.27 |
| thumb | 2.90 | 0.47 (the harness strip) | 10.2 |
| little | 4.80 | 4.18 | 10.3 |

Other digits' tendons are ≥ 2.78 away. The tab edges are ≥ 1.0 from the bay face (the crimp's front stays at the designed 0.5 open-stop gap). The fast model's worst cases were re-measured with OCC on the real solids: the same to within its 0.02 mm allowance. `cad/forearm_wrist_v1`'s check 3 measures the same couplers against the real collar and lid with OCC: ≥ 1.14 at rest; index is 4.52 from the thumb-side lid tab.

**Why index lost its tab.** R1's layout gave index an outward tab, but that tab ran through the collar's thumb-side lid-screw tab (x −28.7 … −22.7, y −4.9 … −17, z 2 … 10.5).
- At rest it reached x −24.48, an overlap of 1.8 mm; pulled, x −27.43 (4.8 mm).
- Over y −5 … −40, index's tab, body and pin filled the whole band where that lid tab sits, so the lid tab couldn't simply be cut back.
- With the screwed lid kept (the hinged lid, R2, was reverted), index went to a flush pin instead.

**Spare travel cost of the comb-side rings.** A ring toward the comb puts the tab 2.5 mm behind the stack's back end. At full travel (stack back at y −43), the comb face (y −47) is then this close:

| Digit | Nearest part to the comb face | Gap |
|---|---|---|
| middle | tab | 2.57 |
| ring | tab | 2.19 |
| little | tab | 1.36 |
| index, thumb | knot | 3.97 / 4.00 |

So the spare travel before a hard stop drops from 4.0 to 1.4–2.6 for those three. Braid stretch at 40 N is ≈ 0.8, so little has ≈ 0.5 left for creep. The cheap fix is in the future drive cartridge: a shallow pocket in the comb plate behind each of those tabs. The keep-out shows where.

**Roll room** (R1's `--roll` run, how far each coupler can turn from its design roll before it comes under its need, and before it touches anything; index's figures were with its tab, so without it they can only be the same or larger):

| Digit | Under the need at | Touches at |
|---|---|---|
| index | −25 / +25° | −35 / +30° |
| middle | −20 / +20° | −25 / +20° |
| thumb | −30 / beyond +90° | −35 / beyond +90° |
| ring | −30 / +60° | beyond −90 / +60° |
| little | −50 / +25° | beyond −90 / +30° |

Nothing holds the roll (see above), so this is the real margin.

## Access for the release: the four pull tabs (check 4)
- **The test:** a straight Ø3 probe from above (lid off, up to z 30) into each ring's hole, within 20° of the ring's axis. It must clear the fixed parts (the collar's lid-screw tabs included), the bay walls below the split line, the bulkhead and comb planes, its own coupler, and every coupler not yet removed, in all 17 positions × 3 rolls.
- The most nearly vertical free direction is used.

| Order | Digit | Reachable | Probe angle from vertical |
|---|---|---|---|
| 1 | index | key, see below | |
| 2 | ring | 50 / 51 | 15–67° (its ring faces 45° sideways) |
| 3 | middle | 51 / 51 (tightest 0.23, to the thumb-side lid tab) | 2–44° |
| 4 | little | 51 / 51 | 1–28° |
| 5 | thumb | 47 / 51 | 1–39° |

**Overall: 199 of 204 (98 %).** The 5 that fail are all at or near the open stop:
- ring at travel 0 (blocked by the harness strip, −0.35 mm);
- thumb at travel 0–3.2 mm, where its hand-side ring sits under the hand plug, the connector board and the bulkhead.

A finger that close to open hardly needs releasing. Since the roll is free, the coupler can also be nudged round with the probe first.

## Index: the key push-out (check 5)
- **The test:** a 1.5 mm hex key, legs 45 and 14 mm (ISO 2936 from memory: measure the real key), modelled with round legs at the hex's across-corners size (Ø1.73).
  - Its short leg goes along index's pin axis from the thumb side, and its tip pushes the pin 3.0 mm toward +X.
  - The long leg is swung round the short leg in 5° steps.
  - It works if the pushed pin, the short leg and the long leg all clear everything by ≥ 0.3 mm, and the long leg has a free arc ≥ 20° to hold it in.
  - Lid off; the collar's lid-screw tabs stay; the other couplers anywhere; 17 positions × 3 rolls.
- **Result:**
  - **The key works from 5.0 mm of index travel on, at every roll, up to full close.** That is 80 % of the travel (a 0.25 mm scan; on bay_check's 17-step grid, from 6.4 mm: 39 of 51 cases).
  - At 5.0 mm the short leg clears the lid tab's back by 0.42 and the long leg has a 35° free arc; from 6.5 mm on, 1.91 and 40–50°.
  - The long leg leans up and out over the thumb-side wall.
- **It does not work at the open stop (or within 5 mm of it).** There index's pin sits at y −13.0, z 7.5, right in line with the lid screw's insert (y −13, z 6.9). The key's short leg would have to pass through the thumb-side lid-screw tab (−0.89 mm).
  - A shorter short leg doesn't save it: cut down to 7 mm it works at 2 of 3 rolls at the open stop, still not at −10°.
  - From the other side (pin pushed toward −X, key from inside the bay) it is worse: the hand plug, the harness strip under the connector board and the board itself block the key up to 8 mm of travel.
- **Push 3 mm, not right through.** Pushed 3 mm, the pin stays in the coupler. Pushed right out (4 mm), it falls into the bay, and at 4.8 mm of travel its end comes within 0.13 mm of the connector board.
- **So:**
  - **planned removal:** park index at about 7 mm of travel first (the service position, a decision for the main session: see below);
  - **emergency release** (power lost while gripping): a gripping index is normally closed further than 5 mm. If it isn't, that finger is nearly open anyway; release the other four.

## Keep-out (`export/bay_keepout.step`, 29 solids; gitignored: regenerate with `bay_check.py --keepout`)
- **Tabbed digits** (thumb, middle, ring, little), six solids each:
  - `<digit> body swept`, `<digit> pin swept`, `<digit> tab swept`, `<digit> crimp swept`, `<digit> knot swept`: the convex hull of each piece over its whole travel, rolls −10 … +10° (5 steps), at rest and pulled by the stroke;
  - `<digit> ring access path`: the hull of the Ø3 probes used, up to z 30.
- **Index:**
  - `index body swept`, `index pin swept` (with the pin pushed 3 mm), `index crimp swept`, `index knot swept`;
  - `index key path`: the hull of the key (short leg + long leg held at its most upright free angle) and the pushed pin, over every working position.

Overall x −49.5 … 24.1, y −46.0 … −4.9, z −15.2 … 50.9 (the key's long leg reaches z 50.9). The 0.4 mm inflation puts the crimps' front 0.07 past the bay face: ignore that sliver.

![keep-out](renders/keepout_from_comb.png)

The lid and the future drive cover must stay out of it (with the lid off for the access paths and the key). The hulls are built from coarse tessellations snapped to a 0.25 mm grid, with every vertex pushed 0.4 mm outward (the fine hulls made a 250 MB file), so the keep-out errs up to about 0.4 mm on the large side.

## Print
- **Material:** PC on the X1E for the forearm (beside the warm drives, rule 19a/19b); PETG is fine on the rig. Use 0.12 mm layers and 100 % infill.
- **Body:** stands on its bottom, slot up (`export/coupler_print.stl`; index: `export/coupler_index_print.stl`, the same body with both holes at Ø2.0). Augura on each: no supports, two short bridges (0.5 mm) over the hole roofs. Use a **brim**: the bevels leave only a 6 mm² footprint, so print several on one brim.
- **Tab:** lies flat (`export/tab_print.stl`). Augura: no supports; one 0.5 mm bridge; a 0.65 mm wall over the bore's teardrop roof (glue-only load); brim recommended (21 mm²). Four needed (index has none).
- **Drill after printing:**
  - tabbed bodies: near wall Ø2.0, far wall Ø2.2 (which wall is "near" depends on the digit's tab side; mark it), tab bore Ø2.0 × 2.0 deep (blind);
  - index body: both walls Ø2.0.

## Bought parts
- Steel dowel pins: 4 × **Ø2 × 6** (thumb, middle, ring, little) and 1 × **Ø2 × 4** (index), polished if you can get them (+ spares).
- 5 × crimp sleeve (ID 1.0 × OD 1.6 × 5, `CRIMP_SLEEVE`) for the finger loops; the drive loops are knots.
- CA glue (thin) for the tabs; optional dry PTFE spray for the pins.
- A 1.5 mm hex key (for index's pin; keep it with the hand).

## Assembly
1. Tabbed digits: press the pin into the tab's bore until it bottoms, with a drop of CA. 4.0 mm sticks out.
2. Tie and crimp the loops as for coupler_v1 (its README): finger loop crimped at the open mark, drive loop knotted ≤ 2 mm.
3. Tabbed digits: drop both loops into the slot. Turn the coupler to its design roll with the tab on its side (table above), slide the pin in from the tab side through both loops until the tab's face meets the body. The far tip ends flush with the far face.
4. Index: drop both loops into the slot, slot up, and press the Ø2 × 4 pin in from the little-finger side (+X) until it is flush with both faces.

## Release (lid off)
1. **Planned removal:** with the hand powered, put index at its service position (about 7 mm of tendon travel, about a quarter closed; the other digits at the open stop), then power off. **Emergency:** nothing to do first.
2. Take out the lid's 2 countersunk screws with a 2.0 mm hex key, lift the lid a little, unplug the switch lead (4-pin PH) from the lid's board, and lift the lid off.
3. **Index:** put the 1.5 mm key's short leg into index's pin hole from the thumb side, behind the lid-screw tab, with the long leg leaning up and out over the side wall. Push the pin 3 mm toward the little finger, until the key's bend is about 10 mm from the body. The finger opens, and the pin stays in the coupler. Lift the coupler out.
4. Then ring, middle, little, thumb: hook the ring (fingernail, pen tip or bent paper clip), pull it 3 mm along the pin (the table's pull direction) until it stops loosening. The finger opens. Lift the coupler out on its pin and put it aside.
5. If a pull or push is too hard: push that finger a little further closed by hand to slacken its tendon, then try again.
6. Afterwards: loops back in, pins home, switch lead plugged in, lid on with its 2 screws, power up, home the drives.

## Needs a decision (main session)
- **Index's service position** (new, R2b): the key can't reach index's pin at the open stop. For planned removal the drive must park index at about 7 mm of travel (≥ 5.0 needed, 7 for margin) instead of the open stop.
  - Today the firmware's normal shut-down parks every digit at the open stop and has no service position (`firmware/odin_hand`).
  - Options: a service command or pose (firmware + Document 3); or the bench's manual position commands until then.
  - Emergency release is unaffected unless index is within 5 mm of open.
- **Roll is not held by anything reliable** (see "Roll"). The layout keeps its clearances for ±10° and has 20–25° of room at its tightest (middle, index). Options:
  - accept it, and test the roll on the rig first;
  - add light roll guides to the collar, for example thin ribs that the bodies (not the tabs) can rest on;
  - a two-strand drive loop. Its two strands would give real roll stiffness under tension, but this changes the spool. Not recommended now.
- **Spare travel:** middle, ring and little lose 1.4–2.6 mm of spare at full travel unless the future comb plate gets pockets behind their tabs.
- **Pull force:** may be more than a fingernail at a hard grip. Bench test K2 decides (rig: tab on −X, hook a spring scale in the ring). Try index's push the same way.

## Still unverified
- All fits: near wall snug Ø2.0, far wall Ø2.2, tab bore Ø2.0 + CA, index's two Ø2.0 walls. These are DEFAULT until coupon rows F/G (T1).
- Pull force 4–36 N + grip (K2); the snug grip itself (guessed 1–3 N); index's push force (both walls snug or pressed: unknown).
- The 1.5 mm hex key's leg lengths (45 / 14, from memory of ISO 2936): measure the real key. A longer short leg moves the bend further out and needs more room (the 5.0 mm threshold assumes 14).
- Whether a person can aim the key's short leg into index's pin by feel behind the lid tab. Try it on a printed collar.
- The braid's twist stiffness and how far a coupler rolls on the rig with the forearm horizontal.
- The reduced 0.13 mm assembly gap under two stacked strands (check that the pin passes over both loops easily on the first print).
- The 0.33 mm of plastic under the far hole's mouth beside the bevel (watch it on the first print).
- The ring's 45° probe angle: try it with a real paper clip.
- Envelopes from forearm_wrist_v1 (harness, plug, board) are DEFAULT sizes until the bought parts are measured.
- **Not yet synced to Fusion** (Odinv1, `tools/fusion_sync.py`); the main session does it.

## Files
- `coupler_v2.py`: the part. Run `uv run --no-project --python 3.12 --with build123d python cad/coupler_v2/coupler_v2.py` (about 10 s; `--print-step` also writes the tabbed body's print-pose STEPs). Importing it builds nothing. Other scripts use:
  - `make_coupler(side, plain=False)`, `make_pin(side)`, `make_plain_pin(side, pushed)`, `make_tab(side, end)`, `make_pin_tab(side, pulled, end)` (end 0: `[flush pin, None]`) and `loop()`;
  - `stack_pieces()`;
  - `frame(d, s, roll_extra)` and `coupler_in_bay(d, s, ...)`, the bay placement (the same tendon lines as forearm_wrist_v1, re-derived from params so that forearm_wrist_v1 can import this file). A no-tab digit has no `"tab"` entry, and `pulled=True` pushes its pin out;
  - `has_tab(d)`, `pull_dir_world(d)` (for index: the push direction).
- `bay_geom.py`: the fast clearance model (GJK on convex hulls of the real solids' tessellations; the fixed parts come from forearm_wrist_v1's builders, the lid-screw tabs and pads included).
- `bay_check.py`: the checks above. Plain run about 3.5 min. `--roll` adds the roll room (about 25 min in all). `--keepout` redoes only the access, the key check and the keep-out. `--search [--only=index|ring]` is the layout search (≈ 6 min a group; it searches tabbed layouts only).
- `export/`:
  - parts: `coupler.step`, `pin.step`, `tab.step`, `pin_tab.step`, `coupler_with_loops.step`, `coupler_pulled.step`, `coupler_print.stl`, `tab_print.stl`; index: `coupler_index.step`, `coupler_index_with_loops.step`, `coupler_index_pushed.step`, `coupler_index_print.stl`; `coupler_report.txt`;
  - bay: `bay_report.txt`, `bay_search.txt` (the last search run: the thumb-side group), `bay_keepout.step`;
  - for renders: `bay_couplers_{open,mid,closed,worst_pair}.step`, `bay_collar.step`, `bay_lid.step`, `bay_envelopes.step`.
- Known quirk: OCC's mesher once in a while fails to tessellate a fixed part (`'NoneType' object has no attribute 'NbNodes'`, seen 2 of 4 times in one side script during R2b, never in `bay_check.py` itself). Run it again if it happens.
