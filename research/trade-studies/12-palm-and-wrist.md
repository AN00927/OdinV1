# 12 — Palm, wrist joint and the thumb's tendon

_Phase 2. Written 2026-11-24. Status: **layout done and checked; Ahaan chose the four main options on 2026-11-24 (§2).** Values are in `params/odin_params.py` (palm block, §13). CAD check: `cad/palm_layout_v0/`; route maths: `research/calcs/tendon_routes.py`; Phase 2 checks: `research/calcs/phase2_checks.py`. Labels: **V** = read in a cited source; **S** = from a seller's listing or search summary, likely but unchecked; **E** = my estimate, working shown; **C** = calculated here._

## In plain terms
The palm is the part between the wrist and the knuckles. It has to hold the four finger knuckles and the thumb's swing joint, guide five tendons from the wrist to their fingers, carry the fingertip-sensor wires to the wrist, and bolt to the forearm. It must not get in the way of any finger or the thumb as they move.

We build it from separate pieces:
- a **frame** that bolts to the forearm and tapers from the 43 mm-thick wrist into the 26 mm palm, like a real hand;
- **four knuckle blocks**, one per finger, screwed onto the front of the frame;
- a **bolt-on thumb base**.

Each finger hangs on its own block, which is the same block it gets tested on at the bench. The tendons arrive in smooth plastic tubes (sheaths). Tunnels in the frame guide each tube in a gentle curve to its knuckle block, where the tube ends.

The thumb's tendon has to run along the thumb's swing axis, so that swinging the thumb doesn't pull on it. That axis passes only 1.9 mm from the thumb's knuckle pin, which on its own would give the tendon almost no leverage. So the tendon winds round a small curved "sector" on the thumb's first bone, which gives it a steady 7.5 mm lever, the same as a finger.

Everything was checked in CAD. Every finger and the thumb move through their whole range without touching the palm, every tube has enough plastic round it, and each part prints without support material (small leftovers noted in §9). The whole device comes to about **810 g** (hand ≈ 220 g, forearm ≈ 590 g) against the 1 kg target.

## Terms
- **MCP joint (knuckle):** where a finger meets the palm. **PIP:** the middle finger joint. **IP:** the thumb's tip joint.
- **Fork / tongue:** the knuckle's two outer plates (lugs) with the pin through them, and the finger's centre plate that turns on the pin.
- **Knuckle block:** the palm piece that carries one finger's fork, its tendon guide and the end of its sheath.
- **Frame:** the main palm piece. **Shelf:** its ledge under each block's back, where the block's two screws go in.
- **Thenar module:** the bolt-on thumb base (the thenar is the fleshy pad at the base of a thumb).
- **Carrier:** the part the thumb hangs on; it swings about the thumb's **swing axis** between two **click-stops**.
- **Sheath:** the 2 × 4 mm PTFE tube a tendon slides in; its two ends sit against **stops**, so the tube takes the push and the tendon the pull (like a bicycle brake cable).
- **Moment arm:** how far from a joint's pin the tendon pulls. Torque = tendon pull × moment arm.
- **Capstan friction:** a cord sliding round a curve loses pull: T_out = T_in × e^(−μθ), where θ is the total angle it wraps, whatever the radius. μ is the friction coefficient.
- **Idler:** a small ball bearing the tendon runs over at a turn, with almost no friction.
- **Sector:** a curved track on the thumb's first bone, centred on the knuckle pin; the tendon winds on it.
- **Closing path:** the order and rate in which a digit's two joints bend when its tendon pulls with nothing in the way.
- **Teardrop hole:** a round hole with a pointed 45° top, so it prints without support.
- **Heat-set insert:** a brass threaded sleeve melted into a printed hole.
- **CSC curve:** a curve made of an arc, a straight and an arc. For a given smallest radius it turns the least in total.

## 1. What the palm must do
| Job | Requirement | Source |
|---|---|---|
| Hold 4 knuckle forks | finger_v1's fork (heel stop, no bar), pins at `FINGER_PITCH` 19.5 and `MCP_Y` 91.8 with the knuckle arc, flexion relief behind each pin | D-014, rules 6, 8a, 23 |
| Hold the thumb's swing joint | pivot at `THUMB_PIVOT` on axis u, two click-stops, the opposed one adjustable ±2°; clear the thumb's knuckle sweep | D-015, D-028, rule 22 |
| Guide 5 sheaths | from `WRIST_TENDON_XZ` to each knuckle; small total bend; liner or pin at every bend | D-013, rule 11 |
| Fasten to the forearm | screws, alignment, 12-wire harness to the hand connector | D-027, study 10 §6 |
| Carry sensor wires | 5 fingertip pads + the thumb's Hall sensor | D-017 |
| Look like a hand | 84.5 wide, 26 thick (Ahaan's hand); match the 62.5 × 43.3 wrist | `PALM_*`, `WRIST_OUTER_*` |
| Print | support-free (rules 17, 18a–c), PETG on the X1E (D-025) | |
| Stay inside 04a's palm box near the thumb | x ±42.25, y 0–91.8, z ±13, or the thumb design must be re-checked | study 04a |

## 2. Decisions (Ahaan, 2026-11-24)
1. **Palm build: frame + 4 knuckle blocks + bolt-on thumb base, no cover.**
   - **Why the blocks:** with all four forks in one part, the middle and ring finger pins can't be inserted from outside, because the neighbouring forks are in the way.
   - Separate blocks fix this. They also let the knuckle forks print on their backs (strong, rule 17), let each finger be swapped with two screws, and reuse the block the finger is bench-tested on.
   - The frame, freed of the forks, prints **standing on its wrist face**. It can then taper smoothly into the wrist on all sides, and its curved sheath tunnels come out round.
   - Alternatives considered: a frame with a screwed knuckle cap (fewer parts, but each fork is split across two parts and all four fingers come loose together); blocks with a palm-side cover and open channels (the back of the hand stays flat with a ≈ 9 mm step at the wrist).
2. **Thumb click-stops: a set-screw stop and a spring plunger.**
   - Hard stops at both ends. The opposed stop is an M3 set screw (1 turn ≈ 3°, locked with a nut).
   - An M4 ball plunger clicks into a notch at each stop and presses the carrier onto its stop.
   - A magnet in the carrier and a Hall sensor in the module tell the firmware which stop the thumb is at.
   - First build: a lock pin holds the thumb in opposition (study 04's staged plan).
   - Alternatives: magnets as the click (too weak, §6); swappable printed stop blocks.
3. **Wrist screws from the forearm side.**
   - 4 × M3 from inside the service bay (its cover is off anyway when the hand comes off) into heat-set inserts in the hand's wrist face; 2 dowels line it up. No screw heads show on the hand.
   - This moves study 10's inserts from the bulkhead to the hand.
4. **No cosmetic cover in V1.** The printed parts are the finished surfaces, with TPU pads.

## 3. The layout
| Open hand, palm side | Pinch | Key grip |
|---|---|---|
| ![open](../../cad/palm_layout_v0/renders/open_opposed_from_palm.png) | ![pinch](../../cad/palm_layout_v0/renders/pinch.png) | ![key](../../cad/palm_layout_v0/renders/key_grip.png) |

| Part | Size and place | Printed | Holds |
|---|---|---|---|
| **Frame** | y 0 to the blocks' rear faces (55.8–63.8). 62.5 × 43.3 at the wrist (the forearm's section), tapering to 77.7 × 26 by y 35 | PETG, X1E, **standing on its wrist face** | 5 sheath tunnels; wrist face with 4 × M3 inserts, 2 Ø3 dowel holes, the harness slot; wire gallery; a shelf under each block; the thenar module's seat |
| **Knuckle block × 4** | 19.2 wide (pitch 19.5 − 0.3 gap), 26 deep, from 28 mm behind the MCP pin to the lug ends | PETG, X1E, **on its back** | finger_v1's fork, Ø3 × 18 dowel, flexion relief, tendon channel + 1 × 2 PTFE liner, the sheath socket (its floor = the sheath stop), the return-cord anchor (M3 countersunk in a 45° seat), a wire port, 2 × M3 inserts screwed from the palm side through the shelf |
| **Thenar module** (2 halves) | Ø20 round the swing axis, from 5.5 to 25 mm behind the pivot | PETG, X1E, **each half on its split face** | the carrier's pivot socket, idler 1 (683ZZ) on a Ø3 axle clamped between the halves, the tendon bore on the axis; click-stop plunger, Hall sensor, lock pin |
| **Carrier** | hub Ø16 from 5.5 mm inside to 7.5 mm outside the pivot, spigot Ø8 in the module, MCP fork | PETG (Phase 3 detail) | the thumb's MCP pin; the sector rides on the thumb's first bone inside its fork |

**Why split the thenar module.** The sheath arrives 44° off the swing axis. Printed upright, either the pivot bore or the sheath's bore would overhang. Splitting it along the plane that holds both the axis and the tendon's path to the idler means each half prints flat, every bore is an open half-groove, and the idler's axle is clamped between the halves.

**Why the thumb sheath stops in the frame.** The index sheath passes only 2 mm from the thumb sheath. That's too close for a joint between two parts there (each needs 1.6 mm of wall). So the thumb sheath ends at the end of its own tunnel in the frame, and 12 mm of free tendon runs on into the module to idler 1.

**The thenar module is trimmed** on its little-finger side to leave the frame's 1.6 mm wall round the index tunnel. The first CAD run found the index tunnel cutting through the module (§9).

## 4. Tendon fan-out (finger sheaths)
Each sheath starts where its tendon crosses the wrist plane (`WRIST_TENDON_XZ`). It leaves heading the way the forearm sends it, from its comb hole (`COMB_TENDON_XZ`). It ends in its knuckle block's socket, heading straight along the finger on the line of the block's tendon channel, so the tendon is straight from the sheath to the knuckle.

In between is the least-bend curve for the allowed radius: arc, straight, arc (C, `tendon_routes.py`). A cubic curve needed 5–8° more on the index and middle.

**Bend radius:** sellers list 13–20 mm as the smallest bend for 2 × 4 PTFE tube (S: USA Sealing 20 mm, Parker 12.7 mm). We use **25 mm** (`SHEATH_BEND_R_MIN`), 1.25 × the largest. Capstan friction doesn't depend on the radius, so a larger radius costs nothing in friction; it only protects the tube from kinking.

| Digit | From (x, z) at the wrist | To the block socket (x, y, z) | Length (mm) | Total bend (°) | Through the sheath, μ 0.1 / 0.2 | + forearm comb bend |
|---|---|---|---|---|---|---|
| index | (−16, +8) | (−29.25, 61.8, −5.4) | 59.2 | 42.6 | 92.8 / 86.2 % | 4.4° |
| middle | (−5, +6) | (−9.75, 63.8, −5.4) | 59.7 | 43.0 | 92.8 / 86.1 % | 17.3° |
| ring | (+8, −4) | (+9.75, 61.8, −5.4) | 55.9 | 13.2 | 97.7 / 95.5 % | 14.7° |
| little | (+16, −10) | (+29.25, 55.8, −5.4) | 52.0 | 37.8 | 93.6 / 87.7 % | 13.4° |

**Against study 02:** study 02 assumed ≈ 35° of fan-out (94 / 88 %). The real fan-out is 38–43° for three fingers, because each knuckle sits 13–19 mm off its wrist crossing point. With the comb bend the whole forearm-to-knuckle path keeps **90–95 % at μ 0.1** and **81–91 % at μ 0.2** (§10). That is close to study 02, so its overall estimates stand.

The middle tendon loses most: it leaves the forearm heading away from its knuckle (17° at the comb, then back). Moving its wrist crossing point toward the thumb side would save ≈ 10°, a 1.5 % gain. Not worth reopening study 10 for.

## 5. The thumb's tendon
**Path:**
1. Sheath from the wrist, a 42° bend, to its stop in the frame.
2. 12 mm of free tendon.
3. **Idler 1** (683ZZ bearing) in the thenar module turns it 44° onto the swing axis, 19 mm behind the pivot (`THUMB_IDLER1_T`).
4. Along the axis through the hollow pivot into the carrier. Here the thumb's swing only twists the tendon, so swinging doesn't change its length (D-015).
5. It leaves the axis 4 mm behind the pivot over the **flared mouth of a PTFE liner** (point G0, a 37° turn).
6. It winds onto the **MCP sector**.
7. It runs into the thumb's first bone, the finger's channel and the IP joint, to its anchor in the tip.

**Why a sector.** The thumb's knuckle pin sits only **1.9 mm** from the swing axis: the carrier puts it 6.3 mm out at 17.8° from the axis (study 04a).
- A tendon coming straight off the axis would pass 1.9 mm from the pin: almost no lever, falling to ≈ 0.8 mm at 60° of bend (C).
- Turning it round a guide fixed to the carrier on the palm side would mean a hairpin (> 200° of wrap).
- Instead, a curved track (sector) of radius **7.5 mm** (`THUMB_SECTOR_R`) on the first bone, centred on the pin, gives a **constant 7.5 mm moment arm**, the same as a finger's at straight.
- The tendon is wound on it, so it doesn't slide on the sector while the knuckle bends. It slides only when the tip joint moves, and that friction lowers the tip joint's pull, not the knuckle's.

| Thumb route numbers (C, `tendon_routes.py`) | Value |
|---|---|
| Sheath bend (wrist → frame stop) | 42.0° |
| Idler 1 wrap (bearing) | 44.2° |
| G0 turn (PTFE liner mouth) | 36.9° |
| Sector wrap | 111° open, 51° at 60° knuckle bend |
| MCP moment arm | 7.5 mm, constant |
| Tension reaching the MCP, μ 0.1 / 0.2 | 86 / 75 % of the spool's (incl. the comb) |
| Tendon travel: MCP 0–60° / + IP 0–80° | 7.9 / 17.7 mm (fingers 25.5 mm, the actuator's design travel) |

A second bearing at G0 doesn't fit: it would overlap the sector. Moving G0 further back (deeper into the module) would cut its turn to ≈ 25°, but needs a larger rotating hub inside the module. That gains ≈ 1 %, so not worth it now.

**Does the thumb close the way 04a assumed?** With one elastic return cord over both joints, the joint whose ratio of cord arm to tendon arm is lower moves first.
- Thumb MCP: 4.9 / 7.5 = 0.65. IP: 5.7 / 5.5 = 1.04.
- So the knuckle closes fully before the tip moves (closing path θ = 0°), where 04a assumed 3.8°.
- Re-running 04a with θ = 0° gives −0.006 (pinch fails by a hair); θ = 1–2° gives **+0.019 to +0.024**, better than the stored 3.8° (+0.010) (C, `thumb_kinematics.py`).
- θ = 1–2° means the tip joint is only 0.2–0.5° bent at the pinch. In practice that is set by **where the thumb's IP stop rests**, not by the cord.
- So the tip joint's **rest stop** decides it. The best is about 0.5° bent at the pinch: the stored design's 0.9° gives +0.010, straight gives −0.006, and a finger-style stop 2° past straight is outside the model and probably worse.
- **Recommendation:** half a degree is about 0.04 mm at the stop, far below print accuracy. So give the thumb's IP a **tunable rest stop** (a tiny set screw or a shim) in Phase 3 and set it on the thumb rig. No change to params now.

**The index finger is the bigger issue (found here, belongs to the finger design).**
- 04a needs the index to close with its PIP moving at ≈ 0.13 × the MCP's rate (θ 6.5–8.5°).
- A shared return cord closes it MCP-first (θ ≈ 0°, cord-to-tendon ratios 0.65 vs 1.04). 04a scores that **−0.12 (pinch fails)**.
- Fix: a return spring per joint, with the PIP spring ≈ 5–6 × stiffer than the MCP's per unit of tendon arm (C: k_PIP/k_MCP = r_PIP / (0.13 r_MCP)).
- Tune it on the finger_v1 bench tests: film the closing path and compare it with 04a.

## 6. Click-stops and the adjustable opposed stop
How hard does a grip push the thumb about its swing axis (C, `phase2_checks.py` §1)?
- **Pinch:** 13–51 N·mm at the 40 N burst, toward the **lateral** stop (away from the opposed hard stop). It depends strongly on the pad force's direction, so the range is wide.
- **Key grip:** pushes into the lateral hard stop.

So only the click-stop holds the thumb in opposition. An M4 ball plunger with a 12–22 N spring (S: TE-Co / Vlier listings) in a 90° notch at a 6.5 mm radius holds ≈ 75–140 N·mm: enough, though not by a wide margin at the top of the range. **Use the strong plunger**, and fit the lock pin for heavy pinch work. A magnet click holds only ≈ 20–30 N·mm (E) and would let the thumb flick off its stop, which is why it was not chosen.

The opposed hard stop is an **M3 set screw** acting on a tab on the hub's rim. One turn (0.5 mm) moves the stop ≈ 3° at the tab's radius (E), so the rig's ±2° range is about a turn either way. The layout carries keep-out holes for the plunger, the Hall sensor and the lock pin; the tab and stop posts are Phase 3 detail.

## 7. The wrist joint (hand side)
- **Hand's wrist face** = the frame's y = 0 face, the same 62.5 × 43.3 section as the forearm.
- **4 × M3** at (±23.5, ±14.5) (`WRIST_SCREWS`): screws from the service bay through the bulkhead into heat-set inserts in the wrist face. Their heads sit in the service bay beside the coupler paths, well clear of them.
- **2 × Ø3 dowels** at (±10, −16) (`WRIST_DOWELS`).
- **Harness slot** 16 × 3.5 at (0, +16) (`WRIST_HARNESS_SLOT`), on the back side, so the wires meet the knuckle blocks' ports (z ≈ +7.6) without crossing the sheaths. In the forearm the flat harness drops to the hand connector on the bay floor.
- **5 sheaths** leave the wrist face at `WRIST_TENDON_XZ` and end against the **bulkhead's front face** (D-032), round a Ø2.2 tendon hole (`BULKHEAD_TENDON_HOLE_D`) that the finger tendon passes through. The sheath does not go through the bulkhead: the hand comes off with its sheaths, and each tendon's crimped end loop slides back through its hole. There are no barrel adjusters (design rule 34, study 13).
- **Load:** forearm horizontal with 0.5 kg at the fingertips, 0.89 N·m at the wrist → 15 N per upper screw (insert pull-out > 1000 N, lit. takeaway 8). The tendons add nothing here: each sheath takes its tendon's pull between its two stops (the bulkhead's front face and the knuckle block's socket floor).

## 8. Sensor wires
- Each block has a 2.5 mm wire port from its back groove (beside the return cord) to its rear face.
- The frame's gallery runs from the dorsal harness slot along the little-finger side, to a hub at y 48, and branches to the four ports and to the thenar module.
- All gallery tunnels are teardrops pointing toward the print's top, so they print standing.
- **This is a reservation, not a design.** The real fingertip sensor's tail size is still unknown (STATUS open problem 8). The thumb's sensor and Hall wires still need a way across the swing joint: a loop round the hub, or beside the tendon through the hollow pivot (Phase 3).

## 9. CAD checks (`cad/palm_layout_v0/export/layout_report.txt`, 2026-11-24)
- **Fingers 0–90° at both joints** (15° grid) against their blocks, the neighbouring blocks, the frame and the module: **0 mm³**. A full 90/90 fist stops on the palm face at ≈ 90°/87°, as 04a's curled pose assumes.
- **Thumb:**
  - at both stops (opposed at −2°, 0, +2°), MCP 0–60°, IP 0–80°: **0 mm³**;
  - swung from stop to stop (27 steps): **0 mm³**;
  - the rig's pinch, tripod and key poses with the index and middle: **the palm touches nothing.**
- **Walls:** every tunnel keeps ≥ 1.6 mm to the outside, to the thumb's clearance cuts and to the module seat. The thinnest wall between two channels is 2.0 mm (index / thumb sheaths). The module's bores keep ≥ 1.8 mm.
  - The first run found the **index tunnel cutting through the thenar module**, which is why the module is trimmed and the thumb sheath stops in the frame (§3).
- **Pin bearing stress** at the 40 N burst: 1.1–2.0 MPa (holding 0.3–0.5) < 5 MPa.
- **Printability** (augura, each part in its print pose):
  - blocks: support-free;
  - frame (fits the X1E standing): support-free, after giving the module seat and the thumb hub's clearance a 45° roof and making the wire gallery teardrops;
  - thenar module halves: support-free except ≈ 150 mm² at 40° on the trim beside the index tunnel (Phase 3: make it a flat cut);
  - small leftovers: the thumb sheath's stop face (42°, 14 mm²), short joints between gallery segments, and slivers under 0.5 mm² where the thumb's clearance cut grazes the corner of the index block's shelf.
- **Thumb kinematics (04a):** the palm moved nothing 04a assumed. The MCP positions, palm thickness, pivot and box are unchanged, and the near-thumb palm lies inside 04a's box or is cut clear. `thumb_kinematics.py --check` still gives **+0.010 (PASS)**.

## 10. Phase 2 checks (`research/calcs/phase2_checks.py`)
**Force** (spool pull 40 N burst, the design value: ≤ 60 % of stall and ≤ 1.5 kg·cm on the gears for option B; holding = 25 % of stall ≈ 18 N, E until T2):

| Grip (D-021 target) | μ 0.1 | μ 0.2 | Holding current only | Verdict |
|---|---|---|---|---|
| Pinch, index pad (≥ 3 N) | 5.4 N | 4.3 N | 2.5 / 1.9 N | **PASS at burst**; holding a 3 N pinch needs gearbox friction / brake mode (T3) |
| Thumb holding that pinch | needs 21 N of its 40 N | needs 26 N | gives way slightly | **PASS at burst** |
| Tripod, index + middle (≥ 8 N) | 11.1 N | 8.5 N | | **PASS** (thin at μ 0.2); the thumb rests on its stops |
| Power, 4 fingers (≥ 25 N; stretch 45 N) | ≈ 54 N | ≈ 52 N | ≈ 24 N | **PASS** (rough: depends on where the object touches) |
| Hold a 0.5 kg bottle (≥ 20 N squeeze at μ_pad 0.5, ×2 safety) | holds | holds | holds (≈ 24 N) | **PASS** |
| Key press (0.5–1.5 N) | 8.5 N | 6.6 N | 3–4 N | **PASS**; the firmware limits it to the target |

These stay **below commercial hands** (D-021; power 62–77 N, Belter 2013), as stated in Phase 1.

**Travel** (C):
- A finger needs 25.5 mm (the finger_v0 CAD with free spans; integrating its coarse arm table gives 25.2 mm; 20.4 mm with constant-radius guides, which Ahaan has deferred). The thumb needs 17.7 mm.
- Spool turns for 25.5 mm: 1.35 (option A, 1:150, r 3.0) / 1.16 (option B, 1:250, r 3.5).
- Encoder: 223 / 318 counts per mm of tendon (4.5 / 3.1 µm per count).
- **The forearm's coupler room (D-032):** the bay is 47 mm, less the 5 mm bulkhead and the 12 mm rigid coupler stack (`COUPLER_STACK`: the finger loop's 5 mm crimp sleeve, a 5 mm clevis and the drive loop's 2 mm knot), leaves 30 mm for 25.5 mm of travel. That is **4.5 mm spare** (`COUPLER_MARGIN`, PROVISIONAL). The braid stretches ≈ 0.8 mm at 40 N (E), so ≈ 3.7 mm is left for creep before a re-crimp. T5 and Q16 read the real travel and margin on the Stage 1 rig's scale.

**Stress** (C; steady limit 5 MPa, across layers × 0.4):
- **Pins:** finger tongue 1.96, block lugs 1.11, carrier lugs 1.67 MPa at the burst (0.3–0.5 holding).
- **Sheath ends:** on the block socket floor 4.24 MPa at the burst (1.06 holding).
- **Idler 1's axle:** 1.66 MPa in the module.
- **Wrist:** 15 N per screw; the frame's section 0.30 MPa across its layers.
- **Stand plate:** forearm horizontal 2.82 N·m (1.27 own weight + 1.55 with the bottle) → 47 N per upper M4 insert, 8.4 MPa in the 6061 plate.
- A 20 N sideways knock on a fingertip puts ≈ 15 MPa (rough) in a block's lug root. It runs along the layers because the blocks print on their backs (PETG ≈ 45–50 MPa).
- **All PASS.**

**Mass and balance** (CAD volumes × density × infill; bought parts E): hand ≈ **219 g** (frame 70, blocks 37, finger links 43, thumb links + carrier + module 17, sheaths 9, bought parts ≈ 44), forearm 583 g → **≈ 802 g in total** against ≤ 1000 g (**PASS**). The centre of mass is 161 mm in front of the stand face; with the forearm horizontal, the device's own weight puts 1.27 N·m on the stand face.

**Heat** (rule 19b):
- The motors touch only the PC cartridge (and later aluminium plates); the PETG shell is ≥ 2.5 mm away.
- The drivers dissipate ≈ 0.08 W each.
- The hand has no heat sources.
- **PASS** by layout; T11 measures it.

## 11. Changes this study makes to earlier work
- **Study 10:** the 4 wrist inserts move from the bulkhead into the hand's wrist face (screws from the bay). The harness slot is on the back side (0, +16). The forearm script now also checks the comb crossing points against `COMB_TENDON_XZ`.
- **Study 02 §6:** "the turn onto the pivot axis over a 683ZZ idler" stands; the turn is 44°, not ≈ 90°. The thumb also needs the MCP sector and the G0 liner mouth, which study 02 didn't foresee.
- **Study 04a:** the closing-path findings in §5 (thumb IP rest angle, index return springs).

## 12. Open items and how we'd settle them
| Item | How |
|---|---|
| Thumb geometry (U13) | Print and test the thumb rig; set the opposed stop with the set screw |
| PTFE bend radius (25 mm assumed) | Bend a sheath round a 25 mm can; check it doesn't kink and the tendon still slides freely (T4) |
| μ of braid in PTFE (U6) | T4 friction test; the forces above span μ 0.1–0.2 |
| Index closing path (04a needs θ 6.5–8.5°) | finger_v1 bench test: film the closing path; per-joint return springs |
| Thumb IP rest stop (≈ 0.5° bent at the pinch, tunable) | Phase 3 thumb link; set on the rig |
| Coupler travel and spare room (4.5 mm spare, ≈ 3.7 after stretch) | Stage 1 rig's mm scale at open and closed, and with a 40 N pull (Q16, T5); study 13 §3 |
| Click-stop holding (≈ 75–140 N·mm vs ≤ 51 needed) | Rig: pinch hard in opposition and check the thumb stays on its stop |
| Fastener and insert sizes | Coupon (T1) |
| Sensor-wire tails | The real sensors |
| Holding a 3 N pinch on 25 % current | T3 (back-drive / brake-mode holding) |

## 13. Parameters (in `params/`, palm block, committed 2026-11-24)
`SHEATH_BEND_R_MIN` 25, `SHEATH_LEAD` 3, `SHEATH_TUNNEL_D` 4.4, `BLOCK_W` 19.2, `BLOCK_BACK` 28, `BLOCK_SOCKET_DEPTH` 10, `BLOCK_SCREW` M3, `WRIST_SCREWS`, `WRIST_DOWELS`, `WRIST_HARNESS_SLOT`, `COMB_TENDON_XZ` (derived from study 10), and the thumb route: `THUMB_IDLER1_T` −19, `THUMB_FREE_TO_IDLER` 12, `THUMB_SOCKET_DEPTH` 5, `THUMB_BOSS_FACE_T` −5.5, `THUMB_HUB_END_T` 7.5, `THUMB_G0_T` −4, `THUMB_SECTOR_R` 7.5. All PROVISIONAL.

## 14. Phase 3: the real thumb (`cad/thumb_v1`, D-034)
The thumb's envelopes above are now real parts. Where they differ from this study:
- **The MCP turn is a free pulley on the knuckle pin**, not a fixed sector. Same 7.5 mm radius, same route and travel (7.9 / 17.7 mm), but the tendon doesn't slide on plastic when the tip joint moves. The pulley is PC (its bore takes ≈ 9 MPa at the burst).
- **The module's boss is R 11.5** (§3 had 10), so the stop screw, Hall pocket and lock pin keep 1.6 mm walls. Its index-side trim is a flat cut (§9's leftover). This layout model now reads both from params, and every check above still passes.
- **The click-stops (§6)** all sit on the module's face, inside the hub's radius:
  - a tab in an arc groove (the lateral stop is printed);
  - an M3 set screw as the opposed stop, ≈ 4.9° per turn;
  - the M4 plunger, which holds ≈ 63–115 N·mm frictionless (≥ 51 needed);
  - the Hall sensor and magnet, and the lock pin.
- **The carrier** is two glued pieces, held in the module by a collar the two halves close round.
- **The thumb's IP rest stop (§5)** is an M2 set screw, ≈ 1.8° per turn, from −1.8° to > +4°.
- **Still open:** the module's screws into the frame. The 2 × M3 along hand Z shown in this layout don't clear the real module's bores, so they are designed with the real frame.

## 15. Phase 3: the real frame (`cad/palm_frame_v1`)
The layout frame is now a printable part, built round the real knuckle blocks, finger_v2 and thumb_v1. Every number is in `cad/palm_frame_v1/export/frame_report.txt` (full run ≈ 4.5 min); the README there is the team-facing description. Where it differs from this study:
- **The thumb base's mount (§3 left it open).** Each module half has an ear; an M3 × 10 socket-head screw with a washer goes through each ear into an M3 × 5 heat-set insert in the frame. The module sits in a cradle that wraps its little-finger side, and lifts out sideways, out of the thumb edge of the palm, along psi 102° (hand direction (−0.94, −0.27, +0.19)), on its tendon and Hall-wire tether, with the hand assembled and a 2.5 mm hex key. The 25 mm sweep of module, carrier and open thumb touches nothing (0 mm³). Full separation needs a re-crimp of the tendon loop (D-032). The mount screws first considered (2 × M3 along hand Z, or along the swing axis) don't work: the axis runs out of the back of the hand, and a Z screw through the module's core leaves a 0.58 mm wall. Fallbacks not needed: a printed strap, or screws through the frame into the module.
- **The seat has no 45° roof** over the module's round part (the layout had one). The swing axis is 33.5° from the print's vertical, so the seat's wall is already 56.5° from horizontal and prints without it, and the roof's space is where ear b's insert sits. The seat's front end leaves two remnants of 0.9 + 0.4 mm² at 33.5°.
- **The index block's second screw.** The thumb's clearance cut (§3, rule 22) opens the index block's thumb-side insert hole and its shelf hole and counterbore (the layout never noticed). The index variant therefore has no insert there (the hole is filled in) and carries **an M2 × 6 socket-head screw** instead, self-tapping into a Ø1.6 pilot, from the palm face through a Ø2.4 hole and a Ø4.2 counterbore in the shelf, at block (−4.5, −18.0) (`INDEX_BLOCK_SCREW2`, PROVISIONAL). A grid search of 1275 positions found none that met all three wall limits; the one chosen has its counterbore 0.85 mm from the thumb's cut (limit 1.0, but the cut already includes the 0.6 mm clearance, so the real thumb is 1.45 mm away) and 1.10 mm from the shelf's front edge. One M3 alone failed the holding check (264 N at a 45/45 knock toward the thumb, tipping about a bottom edge 3.4 mm from the screw). With the M3 and the M2: **worst case 77 N on the M3 (limit 100 N) and 46 N on the M2 (limit 60 N)**; every loaded face ≥ 18 mm wide. The variant is 29.1 mm³ lighter than the plain block; the other three are unchanged.
- **Hall channel and service loop.** A Ø2.5 teardrop channel takes the A3144 leads from the module's wire groove at its rear face into the gallery's thumb end (walls ≥ 1.73 mm; only its first leg opens into the seat, on purpose). The hub clearance is 3.5 mm wider on the thumb's open side (`HUB_SERVICE_LOOP`) so a loop of the thumb pad's wires can lie round the hub; it takes only 14.7 mm³ from the frame. The frame's own side of the hub can't take it (the index tunnel's wall zone would lose 111 mm³). The real sensor's tail size is still unknown, so this is a reservation.
- **The gallery's walls to the outside** were not checked in the layout. Two corner balls came within 0.16 and 0.55 mm of the surface; the corner points moved inward and each port branch's last 3 mm narrows from Ø4 to Ø3 (45° neck, still wider than the block's Ø2.5 port). Now every branch keeps ≥ 1.71 mm (the port stretches ≥ 1.77 mm).
- **Accepted exceptions** (reasons in the README): the index tunnel's wall to the hub clearance is 1.05 mm at its thinnest (a 1.58 mm³ patch of the 1.6 mm wall zone; the wall is on the outside of the sheath's bend, where the load nets out); the thumb sheath's stop face prints at 42° (13.7 mm²; 4.24 MPa at 40 N); the M2's counterbore distances above; and the print leftovers (insert teardrop caps, seat remnants, a 16.3 mm² flat ceiling and slivers on the index block).
- **Check summary:** frame one valid solid (77.7 × 77.0 × 43.3 mm, fits the X1E standing); fingers 0–90° at both joints 0 mm³ (fist at 90/85 clear; the palm face is first touched at 90/88); thumb at both stops, knuckle −2…60°, tip 0…80° and swung stop to stop 0 mm³ (key grip: the known 0.2 mm³ tip contact); module halves vs seat 0 mm³; removal path 0 mm³; every tool line clear at both thumb stops; insert walls ≥ 1.80 mm; rule 30 0 mm³ apart from the exception; channel-to-channel ≥ 2.02 mm; mount screws ≤ 106 N at a 20 N tip knock (insert pull-out margin ≥ 3.8, estimates); `thumb_kinematics.py --check` +0.010 PASS.
- **Mass (§10 recomputed with the real parts):** frame 69.6 g (123.7 cm³ × 0.45), four blocks 36.9 g, module + carrier + spigot 8.6 g, **printed palm 115 g** (§10: 116 g). The whole hand is **≈ 219 g** with the bought parts and the device **≈ 802 g** against the 1000 g target (§10: 219 g and 802 g); the hand's centre of mass is 69 mm in front of the wrist, and the whole device's is at y −69 mm, 161 mm in front of the stand face (`phase2_checks.py`). Still estimates: infill factors and the bought parts.
- **Unverified:** all hole sizes (coupon rows F, G); the heat-set inserts' grip in horizontal teardrop holes; the M2's thread-forming in PETG (≈ 150–300 N pull-out, estimate); the real removal by hand; the Ø3 port necks' wire fit; the thumb pad's service-loop size.

## Sources
- Decisions D-013 to D-028 (`notes/DECISIONS.md`); design rules 3, 6, 8a, 9, 11, 17–19b, 21–26a (`notes/DESIGN_RULES.md`).
- Studies 01 (motor options, stall and gear limits), 02 (tendon path), 03 (finger), 04 / 04a (thumb geometry, grip poses, palm box), 10 (forearm, wrist crossing points, comb bends), 11 (materials).
- `research/components/actuators.md` (N20 data, E/V marks as there); `research/mechanics_materials_literature.md` takeaway 8 (insert pull-out).
- PTFE 2 × 4 tube bend radius (S): USA Sealing listings via Motion / Zoro (20 mm), Parker via Zoro (1/2 in), New Age Industries table (13 mm).
- M4 ball plungers (S): TE-Co 64001 (≈ 4 N initial / 10 N final), Bossard/Vlier SSM4A (12 / 22.7 N).
- `cad/finger_v0/README.md` (free-span moment arms and the 25.5 mm travel).
