# Stage 1 rig v0 (bench rig for one finger)

**Provisional test fixture (Phase 3).** It lays the index finger's whole tendon path flat on one printed deck, at the real lengths and bends. Tests T2–T5 and the return-cord tuning then measure what the hand will see. Procedures are in `research/bench/stage1_test_sheet.md`; this file covers the parts, assembly and the rig's numbers.

> **In plain terms:** a motor block at one end pulls a tendon. The tendon turns 4.4° through a small PTFE-lined hole (the "comb", as in the forearm) and runs 42 mm to a wall (the "bulkhead", as at the wrist). A coupler rides along that 42 mm run over an engraved millimetre scale, so you can read how far the tendon moved. Past the wall, the tendon runs in a PTFE tube (the "sheath") along the index finger's real palm route, laid flat: a 21° bend one way, a straight, and a 21° bend back. The tube ends in the knuckle block, and the finger hangs free past the end of the deck. Two tall L-shaped rails lift the deck so a kitchen scale fits under the fingertip.

| Assembled (finger at 45°) | Side (finger at 0 / 45 / 90°) |
|---|---|
| ![iso](renders/rig_iso.png) | ![side](renders/rig_side.png) |

| From above | Coupler run: open (red) and closed (green) over the scale | Coupler run, close-up |
|---|---|---|
| ![top](renders/rig_top.png) | ![run](renders/coupler_run_top.png) | ![run iso](renders/coupler_run_iso.png) |

## Terms
- **Tendon line:** the height and position the tendon runs at. Here it is 9.5 mm above the deck top (`H_T`), the height where the tendon leaves drive_v0's 3.5 mm spool.
- **Comb face:** the front face of the comb post. In the forearm this is y = −47 (`WRIST_BAY_END`).
- **Bulkhead:** the forearm's 5 mm wall at the wrist. The sheath's end presses on its front (hand-side) face, round a Ø2.2 tendon hole.
- **Coupler / stack:** see `cad/coupler_v2` (the coupler with a pull-tab pin). The stack is the finger loop's crimp sleeve + the coupler body + the drive loop's knot: 12 mm (`COUPLER_STACK`).
- **Pull tab:** the small printed plate with a ring hole on the end of the coupler's pin. Pulling it 3 mm along the pin frees both tendon loops (the release, `cad/coupler_v2`).
- **Teardrop hole, bridge:** see `DESIGN_RULES.md` 18a. A teardrop hole has a pointed 45° roof so it prints without support. A bridge is a short flat roof the printer spans in mid-air.
- **Fist slot:** a cut-out in the deck under the knuckle block, so the curled finger can tuck under, as it does under the palm.

## Rig frame
- +Y runs along the tendon from the drive toward the finger.
- The deck top is z = 0.
- Downstream of the comb, the tendon line is x = 0, z = 9.5.
- y = 0 is the bulkhead's rear (bay) face. So the forearm's y = this y − 5: the comb face is at y = −42 here (−47 in the forearm), and the bulkhead's front face is at y = +5 here (the wrist plane, y = 0, in the forearm).
- The finger route turns toward −X.

## Parts to print
| Part | Material | Pose | Notes |
|---|---|---|---|
| `deck` (`export/deck_print.stl`) | **PETG** preferred (PLA works) | On its bottom, as exported | 70.3 × 184.6 mm, 20.5 tall; fits the X1E bed. One print. 0.2 mm layers, 4 walls, 25–40 % infill. PETG because the motor warms the deck under the drive and the bulkhead carries the tendon pull for hours (rule 19b: PLA only to 42 °C). |
| `rail_left`, `rail_right` | PLA (fixture, rule 19a) | On their foot, as exported | 30 × 114.6 × 75 mm each. 3 walls, 15 % infill. |
| `coupler` + pull tab | PETG on the rig (PC in the forearm) | body standing, tab flat | see `cad/coupler_v2`; the tab sits on the rig's −X side (over the O / C / L marks), so the mm scale on +X stays readable |
| drive_v0 block + spool | PC | see `cad/drive_v0` | |
| knuckle_block_v1, finger_v2 | PETG | on their backs | see their READMEs |

What's on the deck, in order along +Y:
1. **Drive mount:** 4 × Ø2.5 pilot holes (`SCREW_PILOT["M3"]`) under drive_v0's corner holes, at (−24.8, −95.4), (14.7, −92.3), (−27.5, −60.9) and (12.1, −57.8). The drive is turned **4.4°** (the index's comb bend, `phase2_checks.py` `COMB_BEND`). Its tendon reaches the comb at exactly 4.4° to the rig axis: it leaves the drive at (0.77, −53.97) and passes through the bend point in the comb's middle (0.000 mm miss). The drive's own sheath socket stays empty.
2. **Comb post** (y −46 to −42, 10 wide, 13.5 tall): a Ø2.05 teardrop bore for a **1 × 2 mm PTFE liner stub, 4 mm long**, with 0.4 mm chamfered mouths both ends.
3. **Coupler run:** 42.0 mm from the comb face to the bulkhead's rear face (= −`WRIST_BAY_END` − `WRIST_BULKHEAD_T`). It has an **engraved mm scale** beside it (+X side): 1 mm ticks, longer 5 mm ticks, numbers every 10, zero at the bulkhead. On the −X side are the marks **O** (open, 0.5), **C** (closed, 26.0 = 0.5 + `TENDON_TRAVEL`) and **L** (comb limit, 30.0 = 42 − `COUPLER_STACK`). Spare travel at closed: 4.0 mm (≈ 3.2 after 0.8 mm of braid stretch at 40 N).
4. **Bulkhead post** (y 0 to +5, 20 wide, 14.5 tall): a Ø2.2 teardrop tendon hole (`BULKHEAD_TENDON_HOLE_D`), chamfered 0.4 mm on the bay side. The sheath's end presses on its front face.
5. **Sheath groove:** the index's palm route made flat, from `tendon_routes.finger_route("index")`. In order: 3.0 straight, an arc of R 25 × 21.28°, 40.63 straight, an arc of 21.28° the other way, 3.0 straight into the block's socket. That's 42.56° in all, offset 18.15 mm sideways.
   - The groove is an open-top U, 4.4 wide (`SHEATH_TUNNEL_D`), in a rib 8.4 wide (2.0 walls). Its floor is 7.3 and its top 11.7 above the deck, so the sheath sits fully in it, centred at 9.5.
   - **4 bridges**, each 2.5 long, sit over the four arc ends. Under them the groove has a 45° roof. The middles of both arcs stay open so you can see a kink.
6. **Knuckle block shelf:** top at 5.4 (= 9.5 − (`Z_T` − `Z_NOTCH`)). The block's notch sits on it and the block's tendon line lands on 9.5.
   - The block is held by 2 × M3 × 8 countersunk screws, from below, into the block's heat-set inserts (4.5 mm of thread in the insert).
   - The deck ends at the shelf's front, 0.2 mm short of the notch, so the block's fork and the finger hang free.
   - Under the block, a **fist slot** (19.2 wide, 34 deep) removes the deck up to the palm level (z 1.9, the block's palm face). The shelf there is 3.5 mm thick, as on the palm frame.
7. **Rails:** L-section, under the deck sides, **75 mm tall**, with 22 mm foot flanges for C-clamps.
   - They stop 70 mm behind the deck's front, so a scale can slide under the front.
   - 6 × M3 × 12 countersunk screws go from the deck top into Ø2.5 pilots in the rails' 8 mm webs.

## Bought parts for the rig
| Part | Qty | Note |
|---|---|---|
| PTFE tube 2 × 4 mm (sheath) | **75.2 mm** cut length | 3.0 + 18.57 (arcs) + 40.63 + 3.0 + 10.0 (socket to its floor). Cut square; deburr the inside. |
| PTFE tube 1 × 2 mm (liner stub) | 1 × 4 mm | comb post |
| Steel dowel Ø2 × 6 | 1 (+ spares) | coupler pin: 4 mm through the body, 2 mm in the pull tab (`cad/coupler_v2`) |
| Crimp sleeve 1.0 ID × 1.6 OD × 5 | 1 (+ spares) | finger loop only; the drive loop is a knot |
| M3 × 10 socket or pan head | 4 | drive block → deck pilots |
| M3 × 8 countersunk | 2 | deck shelf → knuckle block inserts |
| M3 × 12 countersunk | 6 | deck → rails |
| C-clamps | 2–4 | rail feet to the bench |
| Kitchen scale (pan ≤ 30 mm tall), card shims | 1 | T5 |
The drive (motor, 683ZZ, Ø3 × 8 stub, M1.6 screws), the knuckle block (2 × M3 inserts, Ø3 × 18 dowel, M3 cord anchor) and the finger (pins, liners, cords, M2 screws) are listed in their own READMEs.

## Assembly order
1. Print. Drill the comb bore Ø2.05 and the bulkhead hole Ø2.2 round. Press the 4 mm liner stub into the comb post, flush both sides.
2. Screw the rails under the deck (6 × M3 × 12 countersunk from the top).
3. Build the finger and knuckle block (their READMEs), with the heat-set inserts in the block.
4. **Sheath:** push one end into the groove from the block end and slide it back under the 4 bridges until it touches the bulkhead's front face. The other end now stands where the block's socket will be.
5. **Block:** set it on the shelf about 10 mm forward of its place, slide it back onto the sheath end until the sheath reaches the socket floor, then screw it down (2 × M3 × 8 from below, through the fist slot's ceiling).
6. **Drive:** screw drive_v0 down (4 × M3 × 10). Wind the drive tendon on the spool (drive_v0 README), lead it through the empty socket and the comb liner, and tie its loop on the bay side of the comb (double overhand or perfection loop, knot ≤ 2 mm, just outside the coupler's comb-side end).
7. **Finger tendon:** thread it from the finger's anchor back through the block, the sheath and the bulkhead hole. With the finger straight, crimp its loop so the sleeve's front end sits on the **O** mark (0.5 mm behind the bulkhead).
8. Drop both loops into the coupler, push the pin (with its tab) in until the tab's face meets the body, run the firmware homing.

## How to read the scale
- Read where the **front end of the finger loop's crimp sleeve** (the hand-side end of the stack) lines up. Zero is the bulkhead's rear face; numbers grow toward the comb.
- The coupler body's front face is at the reading + 5, and the pin at the reading + 7.5.
- **O** 0.5: open (finger straight, at the start).
- **C** 26.0: fully closed, if the tendon needs the planned 25.5 mm of travel.
- **L** 30.0: the stack (crimp + body + drive knot) touches the comb face. Keep at least 1 mm from it, even at 40 N (Q16, U17).

## Test setups (procedures: `research/bench/stage1_test_sheet.md`)
- **T2 / T3 (pull and hold):** take the drive off the rig and clamp it at the bench edge; the tendon hangs through drive_v0's base slot (drive_v0 README).
- **T4 (friction):** the tendon runs the whole rig path: comb 4.4° + sheath 42.6° + finger. Test with the finger straight, and taped fully bent (the rig lets the finger close to 90/87, the same as the palm). Then test the sheath alone, with the finger removed and the tendon pulled at the block's socket end.
- **Coupler travel and stretch (Q16, U17):** read the scale at open, at the fist, and with a 40 N pull.
- **Release pull force (K2):** with the tendon held at a known tension (10, 20, 40 N), hook a small spring scale or luggage scale into the pull tab's ring and pull along −X (along the pin) until the loops come free. Note the peak force, with a dry pin and with dry PTFE lube on the pin. The estimate is 4–36 N plus the near wall's grip, so expect a fingernail pull to be possible only at low tension (see `cad/coupler_v2`).
  - The rig's coupler keeps its pull tab, although the rig carries the index's tendon path. **In the forearm, index has no tab** (its tab would hit the lid's screw tab): a plain flush Ø2 × 4 pin, pushed out 3 mm with a 1.5 mm hex key.
  - To try that on the rig, print `cad/coupler_v2/export/coupler_index_print.stl`, drill both walls Ø2.0 and fit a Ø2 × 4 pin. At the same tensions, push the pin 3 mm with the key and note whether a firm thumb push does it.
  - For a number, press the key's bend down onto a kitchen scale's pan while the rig lies on its side (pin vertical). This is a suggestion, not yet tried.
- **Cord tuning and the closing path (U15):** film from the −X side. The finger hangs past the deck's front edge with nothing behind it below the deck. The cord screws are on the top (back) of the block and the links.
- **T5 (tip force):** the scale stands on the bench under the fingertip, with card shims under the scale to set the pose. **At flexed poses the pad faces backward** (85–124° from straight down at 45/20 to 90/14), so on a level pan the rounded tip end touches first, not the pad. For pad force, put the scale on a riser for near-straight poses (the pad faces 20° from down at 0/0), or on a wedge so its pan is square to the pad (tare it tilted). See the table below.

### Finger height above the bench (rails on the bench)
| MCP / PIP (deg) | Pad centre height | Pad centre ahead of the deck front | Pad faces (from straight down) | Lowest point of the finger |
|---|---|---|---|---|
| 0 / 0 | 86.5 | 72.6 | 20° | 85.0 |
| 40 / 0 | 52.0 | 51.7 | 60° | 46.7 |
| 45 / 20 | 45.6 | 36.2 | 85° | 38.0 |
| 60 / 10 | 41.5 | 27.8 | 90° | 33.5 |
| 80 / 11 | 40.6 | 7.2 | 111° | **30.0** |
| 90 / 14 | 43.7 | −4.2 | 124° | 32.1 |

- The MCP pin is 98.0 mm above the bench (rails 75 + deck 6 + 17).
- Over the whole 0–90 / 0–90 range, the finger never comes lower than 29.6 mm above the bench.
- So a 30 mm-tall scale pan meets the finger at the pinch pose (80/11). Shims under the scale raise it to meet the finger at smaller angles: about 17 mm of shims for MCP 40.
- A lower pan needs (30 − pan height) more shims.
- The pad is 7–73 mm ahead of the deck front and 77–143 mm ahead of the rails. A scale fits if its pan centre is at most ≈ 77 mm from its back edge, or if it is narrower than the 54 mm gap between the rails.

## Checks done in CAD (2026-11-24, with finger_v2 + knuckle_block_v1)
Run the script; it writes `export/rig_report.txt`.
- **Valid single solids:** deck, both rails. Each fits the 256 × 256 bed.
- **One line, one height:** comb liner, bulkhead hole, sheath start and block tendon line are all at x 0.00 / z 9.50 (offsets 0.00 mm). The finger route ends at x −18.15, z 9.50. The MCP measured these hole centres on the exported deck too.
- **Run:** comb face to bulkhead rear face = 42.00 mm.
- **Groove, measured on the CAD path:** both arcs R 25.00; total bend 42.56° (matches `tendon_routes`); path length 65.20.
- **Coupler sweep** (coupler_v2: body, pin and pull tab on −X; the 12 mm stack from open to closed, at rest and with the tab pulled 3 mm), re-run 2026-11-26:
  - box round them x −11.78 … 2.00, z 6.63 … 11.45 above the deck top: 0 mm³ overlap with the deck and posts;
  - the tab is 7.70 above the deck top (over the O / C / L marks; the mm scale on +X is not covered);
  - tab front edge 1.00 from the bulkhead's rear face at open (the crimp's front 0.50, by design);
  - body, pin and tab 6.0 from the comb face at closed; the drive knot 4.0.
- **Fixed parts:** drive block, spool, motor stand-in, rails, block and sheath don't overlap the deck (0 mm³). The block's notch sits exactly on the shelf (5.40).
- **Finger motion** (10° grid on both joints, against the deck, shelf, rib, rails and block): 99/100 poses clear.
  - The only contact is 90/90; first contact is at MCP 87.5° with PIP 90°.
  - 90/80, 90/85 and 90/87 are clear. The palm in `palm_layout_v0` also stops the fist at ≈ 90/87.
- **Printability (augura).**
  - **Rails:** no findings.
  - **Deck:** the comb, bulkhead and bridge roofs are short bridges (0.5–2 mm). Three warnings are left:
    - The fist slot's ceiling is a **19.2 mm flat bridge** (593 mm²). The X1E bridges that in PETG or PLA without support. Expect up to ≈ 0.3 mm of sag on the first layer, which only lowers the "palm" the finger tucks under.
    - A 0.14 mm "thin wall" and a 0.075 mm "smallest vertical feature". These come from the engraving (gaps between digits) and from roofs at slightly different heights. They are cosmetic.

## Still unverified / open
- **Rail height changed from the planned ≈ 45 mm to 75 mm.** With 45 mm rails, the hanging finger reaches the bench at 80/11 (lowest point 0.0 mm), and a 30 mm pan would meet it only below MCP ≈ 35°. 75 = 30 (pan) + 68.0 (lowest finger point below the MCP at 80/11) − 23.0 (MCP above the deck bottom). It is one number in the script (`RAIL_H`); measure the real scale and adjust.
- **The pad faces backward at the flexed poses** (85–124° from straight down for 45/20 to 90/14). On a flat, level pan the first contact is then the rounded tip end, not the pad, and the pad sensor won't see the force. For pad force: near-straight poses with the scale on a riser; flexed poses with the scale on a wedge so its pan is square to the pad, tared tilted. A load-cell scale reads force square to its pan. Check that it still reads correctly when tilted. The test sheet decides.
- **The drive loop's knot** (≤ 2 mm, DEFAULT): check its real length and that it doesn't slip at 40 N.
- **Sheath straight (40.6 mm) has no bridge.** If the sheath lifts out of the groove under load, hold it with a strip of tape.
- **Deck front overhang:** the deck's front 70 mm overhangs the rails. Under a 10 N tip force it should bend about 0.2–0.5 mm (estimate, not checked). If the closing path looks affected, clamp a block under the deck's front.
- **Bulkhead post:** 40 N at 9.5 mm height on a 20 × 5 section gives ≈ 4.6 MPa of bending across the layers. The rib fused to its front face stiffens it. Watch for cracks at its base.
- **DEFAULT values until the coupon and T0:** all screw pilot and clearance holes, the liner and sheath fits, the crimp sleeve size, the motor size (drive_v0).
- **Not measured on real parts:** the real scale, the engraving's legibility at 3.5 mm text, the bridge sag, and how firmly the clamps hold the rails.
- **Not yet synced to Fusion** (Odinv1, `tools/fusion_sync.py`).

## Files
- `stage1_rig_v0.py`: run `uv run --no-project --python 3.12 --with build123d python cad/stage1_rig_v0/stage1_rig_v0.py` (about 1 minute). It imports drive_v0, coupler_v2, finger_v2 and knuckle_block_v1 (falling back to finger_v1 + palm_layout_v0's block if those are missing; the first report line says which) and `research/calcs/tendon_routes.py`.
- `export/deck.step`, `rail_left.step`, `rail_right.step` (rig frame); `*_print.stl` in print pose.
- `export/assembly.step` (everything: deck, rails, drive with spool B, stub and motor stand-in, coupler at open and at closed, sheath tube, block, finger at 0/45/90). It is also split into `asm_*.step` files for colouring in Fusion.
- `export/rig_report.txt`: the numbers above.
