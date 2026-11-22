# 03 — Finger mechanism: joints, return spring, segment count, finger swap

_Phase 1.3. Written 2026-11-21. Status: **recommendation, awaiting Ahaan's checkpoint.**_
_Calculations: `research/calcs/finger_statics.py` and `research/calcs/decision_matrix.py` (run with `python -I`). Material data and precedent: `research/mechanics_materials_literature.md`._

## In plain terms
Each finger is two printed PLA pieces joined by steel pins, like a door hinge. A cord on the palm side (the **tendon**) pulls the finger closed. A stretchy cord on the back pulls it open again when the motor lets go. The last knuckle is fixed at a slight curl instead of bending freely, because a finger with three free joints and only one pulling cord can't push steadily on something with its tip. It wobbles until a joint hits its stop. The fixed knuckle costs very little in grip and makes pinching and key pressing predictable.

## Terms
- **MCP / PIP / DIP:** the knuckle where the finger meets the palm / the middle knuckle / the joint nearest the tip.
- **Tendon:** the pulling cord (braided UHMWPE fishing line, "Dyneema").
- **Moment arm (r):** how far the tendon runs from a joint's pivot. Joint torque = tendon tension × r.
- **Underactuated:** fewer motors than joints. One tendon bends several joints, and the finger's shape settles by itself around an object.
- **Flexure (living hinge):** a thin flexible strip that bends instead of a pin.
- **Rolling-contact joint:** two curved surfaces that roll on each other, held together by straps.

## 1. How many joints should bend? (segment count)

| Option | What it is | Fingertip pinch | Wraps around objects | Parts / build effort | Verdict |
|---|---|---|---|---|---|
| A. 3 free joints (MCP, PIP, DIP), 1 tendon | The earlier spec | **Not statically determinate** with a tip contact: 3 joint equations, 2 contact unknowns. Calc §2 shows ≈ 20–27 N·mm of torque at the PIP/DIP that nothing balances, so the finger keeps curling or snaps straight until a stop. Pinch force depends on luck and friction. | Best | 3 joints × 4 fingers = 12 joints, plus tendon guides at each | Reject for V1 |
| **B. 2 free joints (MCP, PIP), DIP fixed at ≈ 20° curl** | Commercial hands fix the DIP at about 20° and move MCP and PIP 0–90° (i-Limb, bebionic; Belter et al. 2013, in `mechanics_materials_literature.md`) | **Determinate.** Normal force = T × r_PIP ÷ L_distal, independent of pose (calc §2): 3.4 N at T = 30 N with r_PIP = 5 mm and L = 44 mm. The MCP only sets the sideways push; with r_MCP/r_PIP ≈ 1.4 the pad stays inside the friction cone (μ 0.6) in every pose tried. | Good: proximal and distal units still curl around a bottle | 2 joints × 4 = 8 joints | **Recommended** |
| C. 3 joints, DIP coupled to PIP by a link or fixed-length cord | Human-like curl, still one motor | Determinate (DIP follows PIP) | Best | Adds a linkage per finger, harder to print and tune | V2 upgrade, if time allows |
| D. One motion: PIP linked to MCP (four-bar or tendon loop), DIP fixed | What i-Limb (tendon loop, ratio 1.09), bebionic (four-bar, 1.14) and the $250 Tact hand (four-bar) do | Determinate at any contact point; the fingertip follows the same path every time, which helps aim at keys. Tact measured 4.2 N at the tip, against 1.7 N for the Dextrus tendon finger with a free DIP. | None: fixed curl profile | One extra link + 2 small pins per finger | **Fallback** if Stage 1 shows B curls inconsistently |

**Why B over D:** both are determinate and give similar tip force: by virtual work, tip force ≈ tendon tension × tendon travel ÷ tip travel, whichever way the joints are linked. B keeps the adaptive wrap around odd shapes (bottles, controllers) with fewer parts. D gives a more repeatable fingertip path. Stage 1 (test T5) checks B's repeatability. If the fingertip wanders by more than about ±2 mm between closes, switch to D. The palm and knuckle design are the same for both.

**Looks:** the team's concept art shows three segments. Option B can keep that look: the distal unit is printed as one piece with a styled crease at the DIP. Option C stays available as a later upgrade on the same palm.

## 2. Joint type

| Criterion (team ranking order) | Pin joint (steel pin in PLA knuckles) | TPU flexure (printed living hinge) | Rolling-contact joint |
|---|---|---|---|
| Safety | Pinch points at knuckles (cover with TPU skin) | Soft, forgiving | Pinch points |
| Performance: defined moment arm | **Fixed pivot, so r stays exactly as designed** | Pivot drifts as it bends; r changes | Pivot moves on purpose (can be good) but harder to model |
| Performance: side and twist stiffness | **Stiff** (good for pressing keys and buttons) | Floppy sideways and in twist unless wide; a fingertip push buckles it | Needs side guides |
| Product life / fatigue | Pin wear in PLA is slow at these loads (≈ 5 µm per 100k cycles, est.); pins cost cents | Bending fatigue is *not* the problem: unloaded NinjaFlex hinges survived > 2 million 180° folds. The problems are **relaxation** (29–38 % loss of return force when held bent) and **buckling**: a plain 10 × 1 × 6 mm strip buckles at ≈ 27 N of tendon compression. Stiffness also varies 7× between "95A" brands (9–67 MPa). | Straps fatigue |
| Durability & maintenance | **Replace a pin or a phalanx in minutes** | A broken flexure means reprinting the joint | Re-strap |
| Printing | PLA only, prints flat, no multi-material | PLA + TPU joined (single-extruder printer → separate parts glued or clamped) | PLA, needs smooth curved faces |
| Cost | Ø2 mm steel pins / dowels, ≈ $2 per 50 | Filament only | Filament + strap material |
| Ease for the team | Easiest to build, test and reason about | Tuning thickness takes print iterations | Hardest |
| **Verdict** | **Recommended** | Use TPU for pads and covers, not for load paths | Not for V1 |

Pin details for Phase 2: **Ø3 mm steel dowel pins** where the finger section allows (Ø2 mm only if space forces it). Reason: sustained stress in PLA should stay below about 5 MPa because PLA creeps, especially when warm. A 60 N joint load gives ≈ 4 MPa on a Ø3 mm pin in two 2.5 mm lugs, but ≈ 7.5 MPa on Ø2 mm in 2 mm lugs (literature file, takeaway 9). Running clearance ≈ 0.15–0.25 mm on diameter (published for PLA joints, search-summary quality), confirmed on our printer with the coupon (rows A/B). Best practice: print the hole slightly undersize and drill it to size. Knuckle bearing length ≥ 2 × pin diameter in total.

## 3. How the finger opens (return spring)

| Option | Force profile | Wear | Adjustable | Space | Verdict |
|---|---|---|---|---|---|
| **Elastic cord on the back of the finger, running into the palm/forearm to an adjustable anchor** (e-NABLE, Flexy-Hand style) | Long free length, so low strain (25 mm stretch on ~80 mm cord ≈ 30 %) and fairly constant force | Rubber ages; replace yearly or when slack. $3 buys metres | **Yes** (anchor screw) | Small: a 1–1.5 mm dorsal channel | **Recommended** |
| Small torsion springs at each pin | Rises with angle | Good if not over-bent | No (swap spring) | Needs ~4–5 mm of knuckle width; tight at 15 mm finger width | Fallback |
| TPU dorsal band/flexure | Short band, so very high strain: ≈ 47 % if it sits 6 mm off the pivot over a 20 mm length | Fatigues and relaxes | Reprint | Small | Reject |
| Second (extensor) tendon driven by the motor | Opens actively, no spring force to beat | Two tendons to tension | Yes | Tendon path on both sides | V2 idea; needs equal moment arms front and back |

**Cost of the spring to grip:** the return torque subtracts from the tendon torque. Phase 2 sizes it to just hold the open hand against gravity and the tendon's own friction, ≈ 10–15 % of the grip torque.

## 4. Tendon path inside the finger
- The finger itself is the biggest friction loss in the whole drive: about 180–190° of wrap at full flexion (MCP 90° + PIP 90–100°). The capstan equation gives ≈ 72 % efficiency on PTFE or polished steel (μ ≈ 0.10) but ≈ 39–53 % on bare printed PLA (μ ≈ 0.2–0.3) (calc §4). Published μ: UHMWPE on metal or PTFE ≈ 0.05–0.13; braid on printed PLA has **no published measurement** (0.2–0.3 assumed). Cheap PTFE tube varies, and good 3D-printer feeder tube is better. So μ is unknown U6, measured in test T4.
- So the tendon should pass each joint over a **smooth guide: a PTFE tube sleeve or a polished steel pin** set at the designed moment arm, never over a bare printed edge. Edges get ≥ 3 mm fillets.
- Moment arms: aim for r_MCP ≈ 7–8 mm and r_PIP ≈ 5–6 mm (ratio ≈ 1.3–1.4). The calc shows the 6/5 mm pair lets the pad slip at μ 0.6, while 7/5 and 8/6 hold. Fitting 7–8 mm inside a 15 mm deep finger means the pin must sit **dorsal of centre** (≈ 2–3 mm toward the back). Feasibility check (calc §7, Ø3 mm pin, 2 mm PTFE liner, 1.2 mm palm wall): **it fits**. At the MCP (15.2 mm deep), a pin 2–3 mm dorsal of centre gives a 7.4–8.4 mm tendon arm and leaves 3–4 mm of wall over the pin. At the PIP (13–14 mm deep), a pin ≈ 1 mm dorsal gives 5.3–5.8 mm. The return cord then has a 5–7 mm arm over the back of each knuckle. Phase 2 fixes the exact offsets.
- Tendon travel for full flexion: 18.8 mm (r 7/5, MCP and PIP 0–90° as on commercial hands) to 23.0 mm (r 8/6, 90/100°). So the actuator needs **≈ 20–25 mm of travel per finger**, plus ≈ 3 mm for take-up and stretch.
- Tendon line: braided UHMWPE "PE braid" **PE6–PE10 (0.40–0.52 mm, ≈ 80–120 lb)**. At a 50 N peak it works at ≈ 10–15 % of its rating, and stays above 3× safety even after a knot (knots keep only 63–80 %). Braid creeps under steady load, so each tendon gets a **tension adjuster**.

## 5. Grip numbers this implies (per finger, before path friction)
| Tendon tension T at the finger | Fingertip pinch (r_PIP 5, L 44) | Power grasp, 4 fingers (r 7/5) |
|---|---|---|
| 20 N | 2.3 N | ≈ 19 N |
| 30 N | 3.4 N | ≈ 29 N |
| 40 N | 4.5 N | ≈ 39 N |

So **T ≈ 30 N at the finger** meets the pinch (≥ 3 N) and power (≥ 25 N) targets.

**How these targets compare (Belter et al. 2013, measured):** commercial hands give power 62–77 N, tripod 11–78 N, lateral 16–51 N and single-fingertip 3–16 N. Published ADL minimums for power grip are 45 N (Vinet) to 68 N (Heckathorne), while 9 of 12 everyday key-pinch tasks need < 10.5 N (Smaby). Our targets are **deliberately below commercial hands**: this is a light-duty prototype aimed at fine-motor tasks, and the documents should say so plainly. **Stretch goal:** 45 N power if the chosen actuator allows it, measured in T7. Allowing ≈ 75–85 % path efficiency between the actuator and the knuckle, the **actuator must deliver ≈ 35–40 N of tendon pull**, with short peaks to ≈ 50 N. The tripod target (≥ 8 N) comes from the thumb pushing against two fingers (≈ 3.4 N each + thumb), so it needs ≈ 35 N at the finger or the sum is just under; Phase 2 checks it with the real geometry.

**Caveat:** the power-grasp model is crude (2 contacts, fixed pose). It shows the proximal link lifting off the object for these moment arms. Real fingers settle differently, so treat the 4-finger numbers as ± 30 %. Bench test: grip-capability test in `09-build-stages-and-tests.md`.

## 6. Swappable fingers (the team's "latch socket" idea)
- Proposal: each finger is a module made of a proximal phalanx and a distal unit. It hangs on the **MCP pin** (a Ø2–3 mm steel pin through the palm's knuckle lugs, held by a printed clip or an M2 grub screw).
- The tendon ends in a small **crimped loop** (or a figure-8 knot + glue) that hooks onto a stub at the base of the finger, or the tendon runs on to the actuator and is tied off there. To swap: open the hand's back cover, slip the loop off, push out the pin. Target: under 5 minutes, no tools beyond a hex key.
- One finger design for all four ("manufacture only one finger design", a team idea) is kept. Per-finger length differences (Ahaan's set is uniform) can be added later with one parameter.

## 7. Decision matrices

Scored with `research/calcs/decision_matrix.py` (weights from the team's ranked criteria; see the script header). Scores are judgements backed by the sections above; the sensitivity line shows whether the winner survives halving or doubling any one weight.

### Finger: how many joints bend

| Criterion (weight) | 3 free joints | 2 joints + fixed tip | 3 joints, tip coupled | 1 motion: MCP-PIP linked |
|---|---|---|---|---|
| Customer needs (5) | **2** pinch and key pressing unstable (finger keeps curling) | **4** stable pinch and key press; still wraps a bottle | **5** human-like curl and stable pinch | **4** repeatable fingertip path (good for keys) but no wrap-around |
| Performance (4) | **2** tip contact not statically determinate (calc §2) | **4** tip force = T·r_PIP/L, predictable (calc §2) | **5** determinate, natural curl | **5** deterministic; used by i-Limb, bebionic and the low-cost Tact hand |
| Product life (3) | **3** 12 joints to wear | **4** 8 joints | **3** linkage wear | **4** link pins wear |
| Durability & maintenance (3) | **3** more guides, more parts | **5** fewest parts | **2** linkage per finger | **3** extra link and two pins per finger |
| Cost (3) | **4** a few more pins | **5** fewest pins | **4** extra pins and links | **4** extra pins |
| Buildability & schedule risk (4) | **3** needs joint stops tuned by trial | **5** simplest to build and tune | **2** small linkages are hard to print and tune | **3** linkage geometry to design; no spring tuning |
| Aesthetics (1) | **5** matches the concept art | **3** 3-segment look kept with a styled crease | **5** matches the concept art | **3** 2-segment look with a styled tip |
| **Weighted total** (max 115) | **65** | **101** ✔ | **85** | **88** |

Ranking: 2 joints + fixed tip (101) > 1 motion: MCP-PIP linked (88) > 3 joints, tip coupled (85) > 3 free joints (65). Equal weights: winner = 2 joints + fixed tip. Halving or doubling any single weight never changes the winner.

### Finger: joint type

| Criterion (weight) | Steel pin joint | TPU flexure | Rolling contact |
|---|---|---|---|
| Safety (5) | **4** knuckle gaps covered by the TPU skin | **5** soft and forgiving | **3** pinch points; straps can fail |
| Performance (4) | **5** fixed pivot keeps the designed moment arm; stiff sideways | **2** pivot drifts; floppy sideways; buckles under tip load | **4** low friction, but harder to model |
| Product life (3) | **4** ≈ 5 µm wear per 100k cycles (est.); keep PLA bearing stress < 5 MPa → Ø3 mm pins | **2** folding fatigue fine unloaded, but held bent it loses 29–38 % of its return force; a plain strip buckles at ≈ 27 N tendon load | **3** strap fatigue |
| Durability & maintenance (3) | **5** swap a pin or a phalanx in minutes | **2** broken flexure = reprint, re-join two materials | **3** re-strap |
| Size & weight (3) | **4** Ø3 mm pins fit a 15 mm finger (Ø2 mm if space forces it) | **4** compact | **3** needs side guides |
| Cost (3) | **5** ≈ $2 for a pack of pins | **5** filament only | **4** filament + strap material |
| Buildability & schedule risk (4) | **5** PLA only, no tuning by trial | **2** thickness tuned by repeated TPU prints | **2** precise curved faces + strap tensioning |
| **Weighted total** (max 125) | **114** ✔ | **80** | **78** |

Ranking: Steel pin joint (114) > TPU flexure (80) > Rolling contact (78). Equal weights: winner = Steel pin joint. Halving or doubling any single weight never changes the winner.

### Finger: how it opens (return spring)

| Criterion (weight) | Elastic cord | Torsion springs | TPU band | Extensor tendon |
|---|---|---|---|---|
| Performance (4) | **4** long cord → low strain, near-constant force | **4** force rises with angle | **2** short band → ≈ 47 % strain; force fades | **5** opens actively; no spring force to beat |
| Product life (3) | **3** rubber ages; replace yearly | **4** good if not over-bent | **2** fatigue + relaxation | **4** line wear |
| Durability & maintenance (3) | **5** re-tension or replace in minutes | **3** tiny parts to swap | **3** reprint | **3** two tendons to keep tensioned |
| Size & weight (3) | **5** 1–1.5 mm dorsal channel | **3** takes 4–5 mm of knuckle width | **4** thin | **4** second tendon path |
| Cost (3) | **5** ≈ $3 for metres | **4** assortment box | **5** filament | **5** line only |
| Buildability & schedule risk (4) | **5** proven in e-NABLE / Flexy-Hand designs | **3** fiddly assembly | **3** tuning by trial | **2** needs equal moment arms front/back or slack appears |
| **Weighted total** (max 100) | **90** ✔ | **70** | **62** | **76** |

Ranking: Elastic cord (90) > Extensor tendon (76) > Torsion springs (70) > TPU band (62). Equal weights: winner = Elastic cord. Halving or doubling any single weight never changes the winner.

## 8. Open points for Phase 2
- Pin position vs finger depth (moment arm vs wall thickness around a Ø3 mm pin) and the fixed DIP angle (≈ 20°).
- Fingertip sensor pocket (see `05`), pad material (TPU 85A/95A or cast silicone), pad friction μ (measure).
- Return-cord routing, anchor and tension.
- Joint stops: hard stops at full extension (prevent hyperextension) and at full flexion.
- Bench checks: U2 (pin fit), U4 (friction per joint).
