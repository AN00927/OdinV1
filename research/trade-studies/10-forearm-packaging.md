# 10 — Forearm packaging (what goes where in the forearm)

_Phase 2. Written 2026-11-23. Status: **provisional layout, for Ahaan's review.** No motor has been measured yet (the N20 sizes in `params/` are typical values, tagged DEFAULT), so every dimension here is provisional and gets re-checked when the parts arrive. CAD check: `cad/forearm_layout_v0/` (run its script to reproduce every clearance, mass and centre-of-mass number below). Decision matrix: `python -I research/calcs/decision_matrix.py forearm`._

## In plain terms
The forearm is a hollow, slightly squared-off tube, 230 mm from the wrist to the stand mount and about as wide as Ahaan's own forearm. It has four zones, from the wrist back to the elbow:

1. **The wrist service bay** (the first 47 mm). The five finger cords from the motors meet the cords from the hand here, hooked together so the hand can come off. A screw for each cord sets its tightness.
2. **The drive bay.** The five motors sit across the forearm in two layers (three on top, two underneath) in one removable frame, the "cartridge".
3. **The battery and electronics bay.** The two battery cells lie on top, under a screw-down hatch, so they come out without touching anything else. The two circuit boards lie underneath them.
4. **The end cap** with the stand mount.

Everything fits in a human-sized forearm except the drive bay. There the forearm has to be **4 mm wider and 3 mm thicker** than Ahaan's arm, a gentle swelling just behind the wrist, inside the "+10 mm" he allowed. The forearm weighs about **590 g**, so the whole device comes to about **790 g** with the hand, under the 1 kg target. Its balance point sits **160 mm in front of the stand mount**.

## Terms
- **Envelope:** the outside shape and size the forearm must stay inside. "Human-sized" = Ahaan's measured forearm; "design" = what this study proposes.
- **Shell:** the printed outer skin. Here it's a **palmar tray** (the bottom half, the structural backbone) plus **dorsal covers** (the top halves) and a **battery hatch**.
- **Drive:** one N20 gearmotor + its spool + the bearing that carries the spool's far end (exactly the drive tested in `cad/drive_v0`).
- **Cartridge:** the frame that holds all five drives, lifted in and out as one piece.
- **Tendon:** the braided cord that pulls a finger closed. **Sheath:** the smooth PTFE tube it slides in.
- **Coupler:** where the motor's cord hooks onto the finger's cord (a crimped loop and a hook), so the hand can come off.
- **Barrel adjuster (sheath stop):** a hollow screw the sheath end sits against. Turning it moves the sheath end, which tightens or slackens the tendon, like a bicycle brake-cable adjuster.
- **Comb:** a plate with a hole for each tendon at the front of the cartridge. It holds each tendon in its place and, for three of them, turns it slightly.
- **Tendon lane:** the 12 mm gap between the two motor layers, where the rear motors' tendons pass the front motors.
- **Firewall:** a wall between the warm motor bay and the battery.
- **Clearance:** the gap between two parts, or between a part and the shell wall.
- **Centre of mass (balance point):** the point where the device would balance on a knife edge. The further it is from the stand mount, the harder the mount has to work.
- **Heat-set insert:** a brass threaded sleeve melted into a printed hole, so screws grip metal instead of plastic.
- **BMS (battery management system):** the small board that protects the cells from over-charge, over-discharge and short circuits.

## 1. What has to fit
Sources: the decisions D-013, D-016 to D-019 and the component files in `research/components/`. **V** = verified from a datasheet or listing, **E** = estimate, **DEFAULT** = typical value until we caliper our own part.

| Part | Qty | Size used in the layout (mm) | Mass (g) | Source / status |
|---|---|---|---|---|
| N20 gearmotor + Hall encoder | 5 | 12 × 10 section; gearbox 9 + motor 15 + encoder 8 behind the gearbox face; Ø3 × 10 shaft | 15 each | `params/N20` DEFAULT; 15 g V (SparkFun BJ-N20 datasheet, `actuators.md` ref 6) |
| Encoder plug + cable bend behind the motor | 5 | 6 mm along the motor axis | – | **assumed**: the plug may point backward (worst case) or sideways; check on arrival |
| Spool, Ø3 steel stub axle, 683ZZ bearing in its own plate (design rule 13) | 5 | spool Ø11 flanges, 12.1 long; 683ZZ 3 × 7 × 3 | ≈ 1.8 each | `cad/drive_v0` (PROVISIONAL); 683 DEFAULT |
| **One whole drive, end to end** | 5 | **59.1** along its axis (plug to bearing plate) × 14 × 12 | – | derived from drive_v0 + the 6 mm plug allowance |
| 18650 cells (removable) | 2 | Ø18.5 × 65.2 (genuine flat-top cells are 18.3–18.6 × 64.8–65.2) | ≈ 46 each | DEFAULT / E (cell datasheets give 45–48 g); caliper on arrival |
| Cell contacts (spring + button each end) | 1 set | 4.9 per end when compressed | 6 | E |
| Battery tray (printed cradle) | 1 | cavity 75 long × 2 cells side by side, 43 × 78 overall | 16 (CAD) | this study |
| ESP32-S3-DevKitC-1 (N8R2/N8) | 1 | ≈ 63–70 × 26 | ≈ 10 | E (`06`, `electronics_power.md`) |
| DRV8833 driver boards | 5 | ≈ 18 × 16 each | ≈ 1.5 each | E |
| INA226, CD74HC4067 mux, MP1584 buck, 3.3 V LDO modules | 1 each | ≈ 20 × 15, 40 × 18, 22 × 17, 15 × 10 | ≈ 8 total | E |
| **Power board** (perfboard: 5 × DRV8833 + INA226 + bulk capacitor + motor plugs) | 1 | 50 × 38, 18 tall with headers | 28 | E (layout estimate) |
| **Logic board** (perfboard: ESP32 + mux + LDO + buck + plugs) | 1 | 50 × 68, 18 tall | 30 | E |
| 2S BMS | 1 | 45 × 15 × 4 | 3 | E |
| Inline blade-fuse holder + 7.5 A fuse | 1 | ≈ 35 × 13 × 10 | 6 | E |
| Soft power module (latching push-button with OFF input) | 1 | ≈ 25 × 12 × 8 | 3 | E |
| Power button (also the emergency stop) | 1 | 12 mm panel button, 18 deep | 4 | E |
| Mode switch (6 × 6 tactile on a small board, TPU membrane) + 3 mm LED | 1 | 12 × 12 × 7; LED Ø3 | 2 | D-017; E |
| Hand connector (12-pin JST-PH pair) | 1 | 28 × 10 × 6 | 2 | E |
| Tendon interface: barrel adjuster + coupler + PTFE sheath | 5 | adjuster Ø7 × 8; coupler Ø4 × 8 moving 25.5 mm (`TENDON_TRAVEL`); sheath 2 × 4 | ≈ 2.5 each | E |
| EMG / vibration-motor cuff connector (GX12 8-pin panel socket) | 1 | Ø12 hole, 20 deep inside | 6 | **new part**, E |
| USB-C panel extension (socket end) | 1 | 12 × 8 × 14 inside | 8 | **new part**, E |
| Stand-mount inserts (1/4"-20 × 2, M4 × 4) | 6 | 1/4"-20: Ø9.5 × 12.7 | ≈ 8 | E |

**Not in the forearm (checked against the decisions):**
- **The EMG sensor boards** sit on the electrodes on the tester's arm. Both the budget modules and the MyoWare 2 snap straight onto the electrodes, and only their processed signal travels down a cable (`05` §3). The forearm needs a **connector** for that cable, not the boards. The connector also reserves pins for channels 3–4 (D-016 "room for 4").
- **The coin vibration motor (ERM)** goes in the cuff on the tester's forearm, ≥ 30 mm from any electrode (`05` §5), because it has to buzz against skin. Its MOSFET and diode sit on the logic board; its two wires share the cuff connector.
- **No charging board:** the cells are charged outside the forearm in a separate charger (Ahaan, 2026-11-22).

## 2. The envelope
**Human-sized envelope.** Ahaan's measurements (`PROJECT_BRIEF` §3) give the widths. The thicknesses at the middle and the elbow end were **not measured**, so this study assumes the forearm is 0.80 × as thick as it is wide halfway and 0.85 × near the elbow (a real forearm is flatter than round). That is an assumption: open question 1. The halfway measurement is placed at y = −115 (half of 230) and the elbow one at the stand face.

| Station (y, mm) | Width, human (mm) | Thickness, human (mm) | Source |
|---|---|---|---|
| 0 (wrist) | 62.5 | 43.3 | MEASURED |
| −115 (halfway) | 71.7 | 57.4 | width MEASURED; thickness ASSUMED (0.80 × width) |
| −230 (stand face) | 78.2 | 66.5 | width MEASURED; thickness ASSUMED (0.85 × width) |

**Cross-section shape:** a rounded rectangle with corner radius 0.25 × thickness (≈ 11 mm at the wrist, 17 mm at the elbow). The rounded corners hold far more than an oval of the same width and thickness, and the shape matches the team's "blocky" style. With an oval section the boards would not fit (they need ≈ 50 mm of width low in the forearm).

**Wrist width:** the brief's target was 55–60 mm, but Ahaan's own wrist is 62.5 mm. The wrist plane itself only has to pass 5 sheaths, a 12-wire harness and 4 screws (≈ 45 mm), so it could be narrower. This layout keeps it at 62.5 × 43.3 to match Ahaan's arm (open question 3).

**Design envelope (proposed):** the human envelope plus a **flare of +4 mm in width and +3 mm in thickness at y = −45**, fading to zero at the wrist and at y = −115. It is needed because one drive is 59.1 mm long and lies across the forearm (§5). The largest growth anywhere is +4 mm, well inside Ahaan's +10 mm.

**Shell construction:** a **palmar tray** (bottom half, one piece, the wrist bulkhead to the end cap) is the structural backbone: the wrist bulkhead, the cartridge, the firewall, the boards and the end cap all bolt to it. Two **dorsal covers** close it: a front cover over the wrist bay and drive bay, carrying the mode switch and LED, and a rear cover with the battery hatch and the power button. The split is at z = +2 mm, just above mid-height.
- **Printing:** each half is 230 mm long, so it fits the school's **Bambu X1E** (256 mm cube) or the **Ultimaker S5** (≈ 330 × 240 × 300 mm) in one piece, with no joint along the length. Two ways to print them, both support-free:
  - standing on end, wrist end down (study 11's suggestion): the rounded corners print perfectly, and the layers run across the arm, which is fine at ≈ 0.2 MPa (§7);
  - flat, with the outer face on the bed and the edges that touch the bed chamfered at 45° (design rule 18a).
  A test print of one half in Phase 3 decides. A one-piece closed tube would be stiffer, but every part would then have to go in through hatches and the open end. The two-half shell is better while the team is still building and debugging (Stage 3).
- **Material assumptions:** these follow study 11 (`11-materials-and-processes.md`, decision D-025, still Proposed). That decision belongs to study 11; this study only notes what the forearm needs.
  - **Shell, end cap, firewall, battery tray:** PETG, 2.5 mm walls (`SHELL_WALL`).
  - **Drive cartridge plates:** PC, because they touch the motors.
  - **Stand plate:** 6061 aluminium.
  - The mass numbers below use PLA's density (1.24 g/cm³). PETG (≈ 1.27, E) adds ≈ 5 g, and PC (≈ 1.20, E) changes nothing that matters. If D-025 is not accepted, PLA works everywhere except the face-plate caveat in §7.

## 3. Three layouts
| | A. Drives at the wrist, bays in a row | **B. Service bay, drives behind it, battery over the boards** (recommended) | C. Drives lengthwise at the wrist |
|---|---|---|---|
| Order from the wrist | drives → boards → battery → end cap; couplers and adjusters in the palm base | wrist service bay (couplers, adjusters, hand connector) → drive cartridge → firewall → battery on top of the boards → end cap | lengthwise drives with 90° bearing idlers → boards → battery |
| Drive bay width | ≈ 59 mm block right at the wrist, where the forearm is narrowest: wrist ≈ 4–5 mm wider than Ahaan's | block moved back 47 mm to where the forearm is naturally wider; still needs +4 mm there | ≈ 46 mm wide × 42 tall: fits a 55–60 mm wrist |
| Tendons | leave the spools straight toward the wrist | front drives straight; rear drives slope through the lane and turn 13–17° at the comb | each turns 90° on an idler, then converges (≈ 5 % more loss) |
| Hand removal | open the palm base to unhook the couplers | lift the front cover: couplers, adjusters and hand plug are all there | as B |
| Length | uses ≈ 228 of 230 mm | fits; spare space beside and under the battery for wiring and upgrades | fits |
| Risk | palm base must hold couplers + fan-out + thumb tendon route | a wiring plan between the battery level and the board level | a new drive geometry the Stage 1 rig doesn't test; tendon walks across the idler |

### Decision matrix
Scored with `research/calcs/decision_matrix.py` (weights from the team's ranked criteria, D-022).

| Criterion (weight) | A: drives at the wrist, bays in a row | B: service bay, drives behind it, battery over boards | C: drives lengthwise at the wrist |
|---|---|---|---|
| Safety (5) | **4** motors and battery in separate bays; hatch for the cells | **4** firewall between motors and cells; drivers far from the motors | **4** as B |
| Customer needs (5) | **3** ≈ 59 mm drive block right at the wrist: wrist ≈ 4–5 mm wider than Ahaan's | **4** human-sized except a ≈ 4 mm flare over the drive bay (Ahaan allows +10) | **4** slimmest wrist (≈ 55–60 mm possible) |
| Performance (4) | **4** tendons leave the spools straight toward the wrist | **4** front drives straight; rear drives slope through a 12 mm lane and turn 13–17° at the comb | **3** a 90° bearing idler per tendon plus converging bends (≈ 5 % more loss) |
| Durability & maintenance (3) | **3** tendon couplers and adjusters move into the palm base: open the palm to detach the hand | **5** one cover opens couplers, adjusters and drives; hand detaches from the forearm side | **4** drives reachable; 5 more bearings to align |
| Size & weight (3) | **3** bays in a row use ≈ 228 of 230 mm: no spare room for upgrades | **4** fits 230 mm with spare room; heavy cells mid-forearm | **4** slim, but ≈ 66 mm long and ≈ 42 mm tall at the wrist |
| Cost (3) | **5** same parts as B | **5** same parts as A | **4** +5 idler bearings and pins |
| Buildability & schedule risk (4) | **3** palm base must hold couplers + fan-out + thumb route | **4** boards under the battery need a wiring plan; S5 prints each shell half in one piece | **2** new drive geometry the Stage 1 rig doesn't test; tendon walks across the idler |
| Ergonomics (2) | **3** USB and battery each need their own opening along the forearm | **4** battery hatch on top; USB and EMG plug near the elbow; switch above the wrist | **4** as B |
| Aesthetics (1) | **2** bulge at the wrist, where a real forearm is slimmest | **4** natural taper with a gentle flare behind the wrist | **5** closest to a real wrist |
| **Weighted total** (max 150) | **104** | **126** ✔ | **109** |

Ranking: B (126) > C (109) > A (104). Equal weights: winner = B. Halving or doubling any single weight never changes the winner.

**Recommendation: B.** It keeps the drive the team tests on the Stage 1 rig, keeps everything the team will adjust or unplug (tendon tension, couplers, hand plug, motors) under one cover, and keeps the palm free for its own crowded job (tendon fan-out and the thumb route). It also needs the least extra width: +4 mm against ≈ 4–5 mm right at the wrist for A.

## 4. Layout B, zone by zone
| Covers on (wrist end at the front) | Covers off, seen from the elbow end | Covers off, from above (wrist at the top) |
|---|---|---|
| ![covers on](../../cad/forearm_layout_v0/renders/layout_iso.png) | ![covers off](../../cad/forearm_layout_v0/renders/layout_iso_open.png) | ![top](../../cad/forearm_layout_v0/renders/layout_top_open.png) |

| Zone | y (mm) | What's there |
|---|---|---|
| Wrist bulkhead | 0 to −5 | forearm half of the wrist joint: 4 × M3 inserts for the hand's wrist plate, 5 sheath holes, a slot for the hand harness |
| Wrist service bay | −5 to −47 | 5 barrel adjusters (−5 to −13); 5 couplers, each with 25.5 mm of travel plus its own 8 mm length (−13 to −47); the hand connector lying on the floor (−20 to −30); above it, on the front cover, the **mode switch + LED** (y ≈ −15, "just above the wrist", D-017) |
| Drive cartridge | −47 to −96 | front comb plate; drives at y = −56.5, −71.5, −86.5 (15 mm apart): dorsal layer (z = +11) index, ring, little; palmar layer (z = −11) thumb, middle; 12 mm tendon lane between the layers; rear plate |
| Firewall | −97 to −100 | wall with a wiring slot; joins the two cover halves |
| Battery (dorsal) | −102 to −180 | 2 cells side by side in a printed cradle, foam under the hatch |
| Boards (palmar) | power board −102 to −140; logic board −142 to −210 | under the battery, with ≈ 10 mm of wiring space between |
| Power corner (dorsal) | −182 to −214 | BMS, fuse, soft power module; power button on top (y −206); USB-C socket (ulnar side) and cuff connector (radial side) at y −206 |
| End cap | −218 to −230 | stand mount: 4 × M4 inserts + 1/4"-20 inserts (§9) |

**Drive map** (spool radius 3.5 mm; "−X" = thumb side, `P.RADIAL`):

| Drive | Digit | Axis (y, z) | Spool side | Tendon crosses the wrist plane at (x, z) | Turn at the comb |
|---|---|---|---|---|---|
| D1 | index | −56.5, +11 | −X | (−16.0, +8.0) | 3° |
| P1 | thumb | −56.5, −11 | −X | (−13.85, −7.5) | 0–3° |
| P2 | middle | −71.5, −11 | −X | (−5.0, +6.0) | 17° |
| D2 | ring | −71.5, +11 | +X | (+8.0, −4.0) | 14° |
| D3 | little | −86.5, +11 | +X | (+16.0, −10.0) | 13° |

The thumb and index (the pinch pair) get the front drives and almost straight paths. The digits with the lowest loads (ring, little) and the middle finger take the rear drives. The wrist crossing points sit near mid-thickness, in finger order across the wrist, so the palm's fan-out (next palm task) starts from a tidy row. **They are the interface the palm design must start from.**

## 5. Cross-sections and clearances
Numbers from `cad/forearm_layout_v0` (`export/layout_report.txt`). "Tightest" = the smallest gap from any part at that station to the shell wall (the hand harness and connector lie on the floor by design and are left out).

| y (mm) | Zone | Design outer W × T | Human W × T | Growth | Tightest part at this station |
|---|---|---|---|---|---|
| −20 | wrist bay (adjusters, couplers) | 65.9 × 47.0 | 64.1 × 45.7 | +1.8 / +1.3 | couplers ≥ 10 mm from the walls (roomy) |
| −35 | wrist bay | 68.4 × 49.9 | 65.3 × 47.5 | +3.1 / +2.3 | couplers ≥ 12 mm |
| −48 | cartridge front | 70.2 × 52.0 | 66.3 × 49.1 | +3.8 / +2.9 | cartridge 3.0 mm |
| −56.5 | front drives | 70.4 × 52.7 | 67.0 × 50.2 | +3.3 / +2.5 | motor leads 1.6 mm; motor ends 2.5 mm |
| −86.5 | rear drive | 71.0 × 55.1 | 69.4 × 53.9 | +1.6 / +1.2 | motor leads 2.0 mm |
| −140 | battery over power board | 73.1 × 59.3 | same | 0 | power board 2.9 mm |
| −190 | power corner over logic board | 76.0 × 63.3 | same | 0 | logic board 5.0 mm |
| −208 | buttons and sockets | 77.0 × 64.7 | same | 0 | soft power module 3.7 mm |

| Wrist bay, y −25 (looking toward the hand) | Front drives, y −56.5 | Battery over the power board, y −140 |
|---|---|---|
| ![wrist bay](../../cad/forearm_layout_v0/renders/section_wrist_bay.png) | ![drives](../../cad/forearm_layout_v0/renders/section_drives.png) | ![battery](../../cad/forearm_layout_v0/renders/section_battery.png) |

![Side section along the little-finger tendon column (x = +13.85): wrist on the left, stand plate on the right](../../cad/forearm_layout_v0/renders/section_side.png)

**Tightest clearances (design envelope):**
- **Drive bay:** cartridge to shell **2.05 mm**; motor ends (with the 6 mm plug allowance) to shell **2.5 mm**; flat motor leads along the side walls 1.5 mm from the shell and 0.3 mm from the cartridge plates.
- **Tendons in the lane:** the ring tendon passes **0.7 mm** under the index motor with the 3.0 mm spool (1.0 mm with the 3.5 mm spool). Every other tendon clears every drive by ≥ 1.2 mm.
- **Couplers** in the wrist bay: two pairs (ring/little and index/middle) come within 1.5–2 mm of each other when both fingers are fully closed. That is enough, because a coupler under tension stays on its tendon's line. No walls are needed between them.
- **Adjusters:** ≥ 1.3 mm apart (Ø7 bodies, ≥ 8.5 mm between centres).
- **Rear bay:** power board 1.4 mm from the shell at its front-bottom corner; cells 1.75 mm from the shell under the hatch foam; everything else ≥ 2 mm.

**Does it fit human-sized?** **No, not in the drive bay.** With Ahaan's measured widths the cartridge touches the shell, the motor leads have no room, and the motor ends clear the wall by only 0.5 mm. Everything else fits the human envelope with ≥ 1.3 mm. **The +4 mm / +3 mm flare over y = 0 to −115 (peak at −45) solves it** and uses less than half of the +10 mm Ahaan allowed. The remaining +6 mm is the reserve for the real motors (§11).

## 6. Wire and sheath routes through the wrist
**What crosses the wrist plane** (D-013 said about 12 wires; this confirms it):
- 5 tendons in 2 × 4 mm PTFE sheaths, at the points in the drive map.
- 1 flat 12-wire harness to the hand: 5 fingertip pads + common, thumb Hall sensor (3 wires), 3 spares. It comes through a slot in the bulkhead and plugs into the 12-pin connector on the bay floor.
- 4 × M3 screws holding the hand's wrist plate to the bulkhead.

**Tendon path:** spool → free span through the cartridge (in the 12 mm lane for the rear drives) → comb → coupler → barrel adjuster on the bulkhead → PTFE sheath through the wrist into the palm.
- **Why a lane:** a rear drive's tendon has to pass under (or over) the drives in front of it in the same layer. It leaves its spool sloping about 15–19° toward the middle of the cartridge and passes 0.7–1.3 mm clear of the motors in front. Study 02's two-layer block without a lane doesn't work: the tendons would hit the front motors. With only two spool positions across the forearm (x = ±13.85 mm), a dorsal rear tendon going down and a palmar rear tendon going up on the same side would cross. So the layer assignment above puts both palmar drives on the thumb side and both rear dorsal drives on the little-finger side.
- **The 13–17° turn at the comb** (middle, ring and little only) brings each tendon back toward mid-thickness. Line those three comb holes with PTFE or use a polished Ø3 steel pin (design rule 11): ≈ 2–3 % loss each at μ = 0.1, ≈ 4.5–6 % at μ = 0.2. If test T4 measures μ ≥ 0.2, swap those three for 683ZZ bearing idlers (≈ 1 %).
- **Sideways moves:** from spool to comb each tendon stays square to its spool, so nothing pulls it against a spool flange. Between the comb and the wrist the tendons move sideways toward their fingers, by up to 9 mm (middle) over 47 mm. That sideways part is already included in the comb angles above.

**Wires inside the forearm:**
- **Motor leads:** flat 6-wire leads from each encoder end run back along the side walls to the power board just behind the firewall. They stay in the front half, away from the EMG lines.
- **Hand harness:** flat under the cartridge to the logic board.
- **Mode switch + LED:** a 3-pin plug on the front cover, so the cover comes off.
- **Through the firewall:** ≈ 30 motor wires + 12 hand wires + 3 switch wires in one slot.
- **EMG noise:** the cuff signals enter at the elbow end (GX12 socket) and go straight to the logic board's ADC pins, the far end of the forearm from the motors. Use a shielded cuff cable, twist the vibration-motor pair, and fit the 100 nF capacitors across the motors (`06` §2).

## 7. Heat (design rule 19: keep motors and drivers away from load-bearing printed parts)
**Heat sources (estimates):**
- **Motors.** One N20 winding is ≈ 9 Ω (6 V ÷ 0.67 A stall, V5).
  - Holding at ≤ 25 % of stall current (`07`): ≈ 0.26 W per motor, ≈ 1.3 W if all five hold.
  - A grip burst at stall: ≈ 4 W per motor for ≤ 2–3 s, about +1.6 °C per burst in a 15 g motor.
- **Drivers:** DRV8833 with both bridges in parallel, ≈ 0.08 W at stall current. Negligible.
- **5 V buck:** ≈ 0.5 W at its 0.6 A full load (E, ≈ 85 % efficient).
- **ESP32 with Bluetooth + LDO:** ≈ 0.5 W (E).
- **Cells:** ≈ 0.2 W at 2 A (E).
- **Total:** ≈ 2–2.5 W at worst while holding.
- **Whole shell:** ≈ 0.056 m² at ≈ 10 W/m²·K (natural convection + radiation, E). That sheds ≈ 0.56 W per °C, so the shell's average temperature rises only ≈ 4 °C. The real concern is local: the motor cans and what touches them.

**Load-bearing printed parts near heat:**
1. **Gearbox-face plates.** These are the one real concern. The tendon's 40 N on a 3.5 mm spool twists the motor with 0.14 N·m. Two M1.6 screws 9 mm apart resist it, so each pushes ≈ 16 N on a 2.5 mm plate: **≈ 3.9 MPa**. That is close to PLA's 5 MPa sustained limit (literature takeaway 7), right next to the warm gearbox.
   - **Recommendation, in two steps that match study 11.** First print the cartridge in **PC**, which barely creeps when warm (study 11 §6). Once the motors are measured and Stage 1 has passed, cut the two face plates and the two bearing plates from **1/8 in (3.2 mm) 6061 aluminium** on the BenchMill 6000 (or the ShopSabre 23).
   - Each plate is a flat 2D profile, ≈ 50 × 36 mm, with holes and windows: the easiest kind of part to machine.
   - Aluminium can't creep, spreads the motors' heat, and holds the 683ZZ bearings in accurate bores.
   - Cost of the aluminium version: ≈ +32 g (63 g vs 31 g printed; `layout_report.txt`).
2. **Bearing plates** carry the 40 N tendon pull at ≈ 1.9 MPa on the bearing seat. They sit at the spool end, 21 mm from the motor can. Fine printed, better in aluminium (above).
3. **Shell:** the motor ends are ≥ 2.5 mm from the walls (the cans never touch the shell). Add vent slots in the front cover above the cans and in the tray's side walls beside them. Bending stress in the shell is tiny (≈ 0.2 MPa at the stand face, calc), but the shell creeps if it gets hot, so the vents matter more than the stress.
4. **Cells:** separated from the motors by the firewall and ≈ 6 mm of air. The drivers on the power board under the battery make almost no heat.
5. **Monitoring:** a thermistor on the cartridge (firmware limit ≈ 45 °C, `07`; study 11 suggests ≈ 55 °C if PETG and PC are adopted) and one touching a cell. Test T11 measures the real temperatures.

## 8. Access and service
- **Battery (often):**
  - Undo 2 captive M3 screws and lift the hatch. The cells lift out on a ribbon pull-tab; there are no tools inside and nothing else to move.
  - Polarity marks are moulded into the cradle. The firmware refuses to run below 6.0 V, which also catches a cell put in backwards.
  - Charge the cells as a matched pair in a 2-bay Li-ion charger.
- **USB for programming (often during the build):** a short right-angle USB-C extension runs from the ESP32's native USB port (the one the firmware uses, `firmware/README.md`) to a panel socket on the ulnar side near the elbow (y ≈ −206). Nothing has to be opened. Bluetooth logging (D-018) and, later, Wi-Fi updates (OTA) reduce how often the cable is needed.
- **Tendon tension:** lift the front cover (4 screws) and turn the barrel adjusters on the bulkhead. The firmware's homing (close to the stall, then open by the measured travel) also takes up slow tendon creep automatically. The adjusters are for setting up and for larger slack (design rule 12).
- **Removing the hand:**
  1. Front cover off.
  2. Unhook the 5 couplers. Bend each finger closed by hand if its coupler sits too close to the bulkhead to reach.
  3. Unplug the 12-pin hand connector.
  4. Undo the 4 wrist screws. The hand slides off with its sheaths and tendon tails.
- **A motor:** unhook its coupler, unplug its lead, lift the cartridge out (the drive is the Stage 1 rig's drive).
- **The boards:** rear cover off, then lift out the battery tray (2 screws).
- **Mode switch** on the front cover, power button on the rear cover: both are reachable on the stand.

## 9. Stand mount (elbow end)
- **Printed end cap** (y −218 to −230, PETG, ≈ 75 % infill around the inserts) with:
  - 4 × M4 heat-set inserts on a 30 mm square in the end face. This is the forearm's standard mounting pattern.
  - A 1/4"-20 insert in the end face and another in the palmar face. These are camera-tripod threads, a fallback that works without any plate.
- **Stand plate: 60 × 50 mm, 1/4 in (6.35 mm) 6061 aluminium, cut on the BenchMill 6000 or the ShopSabre 23.** Study 11 picks this as the first CNC job.
  - 4 × M4 clearance holes, plus a 1/4"-20 (and/or 3/8"-16) thread tapped in the centre.
  - It fits any camera tripod or light stand. Threads tapped in aluminium don't creep or wear like printed ones.
  - A wooden base or desk clamp (ShopSabre RC8) can use the same 4-hole pattern.
- **Poses:**
  - **Upright, hand pointing up:** the load is the device's weight along the forearm, ≈ 7.8 N of compression. This is the easiest pose for printed parts.
  - **Horizontal on a tripod tilt head:** the moment at the stand face is **1.24 N·m** from the device's own weight, plus 1.55 N·m while it holds a 0.5 kg bottle, ≈ 2.8 N·m in total. Over the 30 mm bolt square that puts ≈ 47 N on each upper M4 insert. Pull-out strength is far higher: M3 inserts in PLA held 1350–1550 N (literature takeaway 8); no M4 data was found, but they are larger.
- **Strap-on later:** the same 4-hole pattern takes a bracket to a forearm brace (the able-bodied "bypass" rig, `09` stage 4).

## 10. Mass and centre of mass
CAD volumes for the printed parts (PLA 1.24 g/cm³, V; infill factors stated in the script; PETG adds ≈ 5 g, §2) plus a parts table (masses in §1). Hand mass from study 02 (≈ 200 g, E). The stand plate (≈ 50 g of aluminium) stays on the stand and is not counted.

| Group | Mass (g) | Notes |
|---|---|---|
| Printed parts | 250 | palmar tray 86, front cover 36, rear cover 31, battery hatch 12, end cap 29, firewall 9, cartridge 31, battery tray 16 |
| Motors + spools | 84 | 5 × 15 g motors (V) + spools, stub axles, bearings |
| Battery | 98 | 2 cells ≈ 46 g each (E) + contacts |
| Electronics | 70 | both boards, BMS, fuse, soft power module (E) |
| Panel parts, tendon interface, wiring, inserts, fasteners | 90 | E |
| **Forearm total** | **≈ 590** | **centre of mass at y ≈ −119 mm** (about mid-forearm), z ≈ +2 mm |
| **With the hand** | **≈ 790** | **centre of mass at y ≈ −70 mm, i.e. 160 mm in front of the stand face** |

- **Against the targets:** total ≤ 1 kg (brief, D-021) is met with ≈ 210 g to spare. It is heavier than study 02's rough 600 g guess for the whole device, because the shell is the biggest single item (≈ 165 g at 2.5 mm solid walls).
- **Ways to save weight:**
  - Walls at 2.0 mm (−30 g; needs a stiffness check).
  - Lighter covers with vent slots (−10 to −15 g).
  - Smaller end cap pockets.
- **For a strap-on:** the cells sit mid-forearm. Moving them toward the elbow would pull the balance point back by about 10 mm but would put the boards' USB and connectors under the battery. Not worth it for V1.

## 11. When the real motors arrive (T0)
Caliper all five and update `params/N20` (new keys proposed in §13), then re-run `cad/forearm_layout_v0/forearm_layout_v0.py` and read `export/layout_report.txt`.
- **Drive length** (gearbox + motor + encoder + plug) sets the forearm width over the drive bay: each extra millimetre needs about 1 mm more width. Today 59.1 mm with 2.5 mm per side to spare in the design envelope. Up to ≈ 65 mm still fits inside the +10 mm limit.
  - **The biggest unknown is the encoder plug.** If it sticks out backward (≈ 12 mm with the plug and the cable bend), the drive grows by 6 mm. Then either use ≈ +7 mm of the allowance, cut the plug off and solder the leads flat, or buy motors whose encoder board has a side-facing header.
- **Some encoder boards are wider than the motor** (one listing: 18.5 mm). Then the motors can't sit 15 mm apart: the cartridge grows by ≈ 8 mm and the lane shrinks. Re-run the tendon check.
- **Gearbox length differs between ratios** (Pololu's 1000:1 is 3.5 mm longer). Measure both ratios bought.
- **Motor height** (10 mm today): +1 mm narrows the tendon lane by 2 mm. The ring tendon has only 0.7 mm to spare, so it may need a lower comb point.
- **If the Pololu HPCB upgrade is used** for some digit: it is shorter (≈ 24–26 mm + shaft), so it fits.
- **If the DRV8876 upgrade happens:** 15 × 18 mm boards, the same footprint, so the power board is unchanged.

## 12. Things this study changes or questions (for the decision log)
1. **Removable cells vs D-019.** D-019 planned a soldered 2S pack with a balance lead, a balance charger and an XT30 "2S ONLY" connector. Ahaan now wants removable cells in a holder and an external charger.
   - **Proposed new decision (D-026; D-025 is study 11's materials decision):** two loose genuine 18650 cells in a printed cradle with spring + button contacts behind a screw-down hatch, charged as a matched pair in a 2-bay Li-ion charger (it charges each cell separately, so the pair stays balanced).
   - The BMS stays (protection), wired to the cradle's 3 contacts. The fuse stays. The XT30 becomes the bench-supply input.
   - **Watch:** cheap spring contacts are often rated only 2–3 A against our 4.5 A cap. Use contacts rated ≥ 5 A or nickel-strip leaf contacts, and check their voltage drop in T10.
   - **Parts list:** add the contacts (or a 2 × 18650 holder), a 2-bay charger (if the school has none), the GX12 connector pair and the USB-C panel extension.
2. **Study 02 said** 5 drives fit in two layers "just behind the wrist" inside a 57 × 38 mm interior. A drive is 59.1 mm long with its plug, so it doesn't fit at the wrist, and the two layers need a 12 mm tendon lane. Hence layout B and the flare.
3. **Where tension adjusters and couplers sit:** D-013 says "at the wrist plate". Layout B puts them on the forearm side of the wrist (the bulkhead and the service bay). The palm and wrist-plate task must design the matching hand side.
4. **FOREARM_LENGTH 260 → 230 mm** (Ahaan). The old figure `docs/figures/forearm_layout.png` still says ≈ 260 mm; regenerate it when the Phase 2 documents are written.
5. **The brief's 55–60 mm wrist** is narrower than Ahaan's measured 62.5 mm; this layout uses 62.5 (open question 3).
6. **EMG boards and vibration motor:** a forearm parts list might include them, but D-016/D-017 and study 05 put them in the cuff on the tester's arm. This study follows the decisions: the forearm holds only their connector and the vibration motor's MOSFET.

## 13. Proposed parameters
`params/` is unchanged. These lines are proposed for the forearm section of `params/odin_params.py`, to be reviewed and committed on their own. Until then the script carries the same values as local constants marked PROPOSED.

```python
# ------------------------------------------------------------------ forearm and wrist (D-013; study 10, layout B)
FOREARM_LENGTH = 230.0         # [PROVISIONAL] wrist plane -> stand-mount face at the elbow end (Ahaan, 2026-11-22)
FOREARM_STATIONS = (           # [PROVISIONAL] shell outer (y, width, thickness), lofted straight between stations
    (0.0, 62.5, 43.3),         #   wrist = REF_WRIST_* [MEASURED]
    (-45.0, 70.1, 51.8),       #   drive-bay flare: human 66.1 x 48.8 + 4.0 / + 3.0 (study 10 §5; Ahaan allows +10)
    (-115.0, 71.7, 57.4),      #   width REF_FOREARM_DIA_MID [MEASURED]; thickness ASSUMED 0.80 x width
    (-230.0, 78.2, 66.5),      #   width REF_FOREARM_DIA_ELBOW [MEASURED]; thickness ASSUMED 0.85 x width
)
FOREARM_CORNER_FRAC = 0.25     # [PROVISIONAL] outer corner radius = 0.25 x local thickness (rounded-rectangle sections)
FOREARM_SPLIT_Z = 2.0          # [PROVISIONAL] palmar tray / dorsal covers split height
WRIST_OUTER_W = 62.5           # [PROVISIONAL] = ref (unchanged)
WRIST_OUTER_T = 43.3           # [PROVISIONAL] = ref (unchanged)
SHELL_WALL = 2.5               # [PROVISIONAL] (unchanged)
WRIST_BULKHEAD_T = 5.0         # [PROVISIONAL] forearm side of the wrist joint, y 0 .. -5
WRIST_BAY_END = -47.0          # [DERIVED] bulkhead 5 + adjusters 8 + TENDON_TRAVEL 25.5 + coupler 8 + 0.5
WRIST_TENDON_XZ = {            # [PROVISIONAL] where each tendon crosses the wrist plane (x, z): the palm starts here
    "thumb": (RADIAL * 13.85, -7.5), "index": (RADIAL * 16.0, 8.0), "middle": (RADIAL * 5.0, 6.0),
    "ring": (-RADIAL * 8.0, -4.0), "little": (-RADIAL * 16.0, -10.0),
}
DRIVE_PITCH = 15.0             # [PROVISIONAL] drive spacing along Y (12 mm body + 3 mm air)
DRIVE_LAYER_Z = 11.0           # [PROVISIONAL] drive axes at z = +-11 -> 12 mm tendon lane between the layers
DRIVE_Y = (-56.5, -71.5, -86.5)  # [DERIVED] drive axes, front to rear
DRIVE_SLOTS = {                # [PROVISIONAL] digit: (layer +1 dorsal / -1 palmar, slot 0 = front, spool side x RADIAL)
    "index": (+1, 0, +1), "ring": (+1, 1, -1), "little": (+1, 2, -1), "thumb": (-1, 0, +1), "middle": (-1, 1, +1),
}
FIREWALL_Y = (-97.0, -100.0)   # [PROVISIONAL]
END_CAP_T = 12.0               # [PROVISIONAL] y -218 .. -230
STAND_THREAD = "1/4-20 UNC"    # [PROVISIONAL] (unchanged) tapped in the aluminium stand plate; inserts in the end cap
STAND_BOLT_SQUARE = 30.0       # [PROVISIONAL] 4 x M4 inserts on a 30 mm square in the end face
CELL_18650 = dict(d=18.5, L=65.2, contact=4.9, mass=46.0)  # [DEFAULT] flat-top cell + spring/button contact per end
```

And three new keys in the existing `N20` dict (all `[DEFAULT]`, caliper on arrival): `encoder_w=12.0, encoder_h=10.0, cable_exit=6.0` (encoder board width and height; room behind the encoder for its plug and cable bend).

## 14. Open questions for Ahaan
1. **Forearm thickness:** please measure your forearm's back-to-palm thickness halfway to the elbow and near the elbow. Was the 71.7 mm a side-to-side width or roughly round? The layout assumes 0.80 / 0.85 × width.
2. **Stand pose:** hand pointing up, or forearm horizontal (palm down or thumb up)? Which tripod or stand will you use? This decides which mount is primary and where the battery hatch faces.
3. **Wrist width:** keep your 62.5 mm, or narrow it toward the brief's 55–60 mm for looks? Nothing inside needs more than ≈ 45 mm at the wrist plane.
4. **Battery hardware:** printed cradle with bought contacts, or a bought 2 × 18650 holder? Does the school have a 2-bay Li-ion charger (Q1, Q7)?
5. **Aluminium parts:** can the team (or a teacher) cut the stand plate first, then the two motor face plates and two bearing plates, on the BenchMill 6000 or ShopSabre 23 (study 11's question 5)? If not, all of them work printed (PC for the cartridge), with the face-plate stress caveat (§7).
6. **Couplers in the forearm:** OK to keep the tendon couplers and adjusters on the forearm side (layout B), so the palm task designs only the hand-side sheath ends?
7. **The cuff:** is plugging the EMG + vibration cable into the forearm near the elbow (radial side) convenient for the demo set-up?

## Sources
- Decisions D-001 to D-024 (`notes/DECISIONS.md`); design rules 11–13, 18a, 19 (`notes/DESIGN_RULES.md`); Ahaan's measurements (`notes/PROJECT_BRIEF.md` §3) and his answers of 2026-11-22 (envelope, length, battery, stand).
- Studies `02` (placement, tendon path), `05` (EMG cuff, vibration motor, mode switch), `06` (electronics, power, safety rules), `07` (holding current, thermistor limit), `09` (tests T4, T10, T11).
- `research/components/actuators.md` (N20: 15 g with encoder, 0.67 A stall), `electronics_power.md` (board and module sizes, all E), `sensing_emg_haptics.md` (sensor boards snap onto the electrodes; 1027 ERM).
- `research/mechanics_materials_literature.md` takeaways 7 (PLA creep, 5 MPa sustained) and 8 (heat-set insert pull-out); PLA density 1.24 g/cm³ (UltiMaker TDS, V).
- `cad/drive_v0` (spool, motor stand-in, bearing plate; reused directly by the layout script).
- School equipment (Ahaan, 2026-11-23): Ultimaker S5, Bambu X1E, Formlabs Form 3; ShopSabre 23, ShopSabre RC8, Intelitek BenchMill 6000. Materials and machine choices: study 11 (`11-materials-and-processes.md`, D-025 Proposed).
