# Project brief — Odin Pro V1 (condensed)

_Written 2026-11-21 (session 1) from everything in `Inputs/` plus Ahaan's answers in session 1. Read this instead of re-reading all of `Inputs/`; open the originals (or their text copies in `reference/inputs-text/`) only when you need detail._

## 1. The project

- **What:** Odin Pro V1, a dual-mode myoelectric prosthetic hand (controlled by muscle signals, EMG, read from the forearm skin).
- **Who:** four-person high school team at Downingtown East HS, PLTW Capstone: Ahaan (main contact), Dom, Vivek, Jan. Proposal dated 2026-10-19. About 6 months to a working prototype (≈ April–May 2027; exact teacher deadlines unknown, see `OPEN_QUESTIONS.md`). Panels grade the process (justified decisions, testing, documentation) as much as the device.
- **Intended user:** adults with a one-sided below-elbow (transradial) amputation. Problem focus is fine motor tasks: typing, game controllers, buttons, Lego, small objects. The team's research flags weight, comfort, cost and lack of force feedback as the main reasons users abandon prostheses (Pylatiuk 2007: 100 % of surveyed users want to feel grip force; children found all hands too heavy).
- **Two modes, toggled by a switch on the hand:**
  - *General Use:* steadier, stronger whole-hand grip. (Originally also "wrist active", now dropped, see D-001.)
  - *Fine Dexterity:* faster, lower-force, finer finger control; preset grip patterns for typing, controllers, small objects. Originally "wrist locked" and the wrist's muscle inputs re-used for the fingers.
- **Outside expert (Wichita State mechanical engineering professor):** build the simplest working prototype first, add complexity in stages, fixed mount first, portable later. Also: **each finger must move independently.**
- **Team's ranked criteria:** Safety/Legal/Ethical > Customer needs > Performance > Product life > Durability & maintenance > Size & weight > Aesthetics > Ergonomics > Materials > Target cost > Operating environment > Additional > Environmental impact.
- **Team ideas to honour where sensible:** removable/swappable fingers ("metallic latch sockets"); manufacture only one finger design; soft TPU on fingertips and palm for grip and tapping; switch under a soft rubber cover with a status LED beside it.

## 2. Constraints and preferences from Ahaan (session 1, 2026-11-21)

| Topic | Answer |
|---|---|
| Cost | "As low-cost as possible wherever possible. Don't use overtly expensive motors/electronics; some lower levels of electronics are fine." |
| Budget | **$200–350** for all parts (motors, electronics, sensors, battery, screws), **excluding filament**. |
| Suppliers | **AliExpress / Temu** (2–4 week shipping → order early, measure parts on arrival). |
| Wrist | **Fixed, no rotation** in V1 (D-001). |
| Existing inventory | Unknown ("not sure rn"). Assume nothing owned until Ahaan checks. |
| Printers | **Ultimaker S5, Bambu Lab X1E** (FDM: all the usual filaments, no carbon fibre) and **Formlabs Form 3** (resin, SLA). Ahaan, 2026-11-23. |
| CNC | **ShopSabre 23** (spindle can run low enough for aluminium), **ShopSabre RC8** (wood and similar, parts too large for the 23), **Intellitek Benchmill 6000** (small cutting area, cuts metal). Ahaan, 2026-11-23. **The shop teacher machines the team's files**: a Fusion model plus a dimensioned drawing for each part. |
| Filaments | **PETG** for the hand (Bambu X1E), **PC** for the spools and the drive frame, **TPU 95A** for the pads, **PLA** only for fixtures; no nylon, no carbon fibre (D-025, accepted by Ahaan 2026-11-23). The school stocks PETG, PC or ASA, and TPU. |
| Demo | **Stand first** (electrodes on a teammate's forearm), forearm designed so it **could be strapped on later** if time allows. |
| Hand | **Right hand.** |
| Team documents | Real document files: **.docx in `docs/`**. Not Claude Docs. |
| CAD tools | build123d-mcp + Fusion MCP, both configured in `.mcp.json` (session 1). Fusion Data MCP: Ahaan sets it up if ever needed. |
| Working style | Ask Ahaan early whenever unsure; he'd rather answer a question than have effort wasted. Pause before big phases if context compaction would help. |

## 3. Reference dimensions from Ahaan (a starting base, not rigid)

| Measurement | in | mm |
|---|---|---|
| Finger length | 3.0 | 76.2 |
| Finger diameter, base / top | 0.6 / 0.5 | 15.24 / 12.7 |
| Finger segment, joint to joint (not including the joint) | 0.85 | 21.59 |
| Palm height (length) | 3.615 | 91.82 |
| Palm width | 3.326 | 84.48 |
| Palm thickness | 1.02 | 25.91 |
| Wrist, long direction (width) | 2.461 | 62.51 |
| Wrist, short direction (thickness) | 1.703 | 43.26 |
| Forearm diameter halfway to elbow | 2.822 | 71.68 |
| Forearm diameter near elbow | 3.08 | 78.23 |

- **Style:** blocky; four identical fingers; a slightly smaller thumb. Ahaan: adjusting these is "okay, and honestly good"; the hand "can be bigger or smaller" than a human hand.
- Note: 3 segments × 21.6 mm = 64.8 mm, so ≈ 11 mm of the 76.2 mm finger is joints and tip.
- **Team's current Fusion model** (`Inputs/image (1).png`, which Ahaan calls "inappropriately dimensioned"): a hollow conical forearm with two lugs at the wrist end; the palm as two flat plates with notches for the knuckles; capsule-shaped finger segments joined by lug-and-fork knuckles.

## 4. Concept drafts (both now in `Inputs/`)

- **Concept poster** (`Add a heading.pdf`): palm 4.5 × 1.5 × 5.0 in, fingers 3 in × 0.75 in uniform; "servo motors and tendon-driven coreless DC motors"; TPU joints; motors "mostly stored in the wrist"; whole arm < 5 lb; carbon fibre in the final product, printed prototype. The render shows a black hand with three-segment fingers, a palm pad, a two-segment thumb, a carbon-look forearm and a **low-profile round mode button on the forearm just below the wrist** (dorsal side).
- **Vivek's Concept 3** (`Concept Development Documentation.docx`, sketch in `reference/images/concept3_vivek_sketch.png`): palm 3.5 × 1.5 × 4.0 in, fingers 3 in × 0.6 in tapering; **switch on the palm base** with ON/OFF LED; thumb out to the side; the forearm tapers toward the wrist.
- The two disagree on switch location (palm base vs forearm near the wrist). Still open, see `OPEN_QUESTIONS.md`.

## 5. The previous agent's design (Documents 1–3, "Rev1"). Starting points only.

**Document 1 (hardware spec)**, key content:
- Palm 95 × 38.1 × 108 mm (averaged from the concept drafts, not from data). Fingers 16 → 13 mm diameter, 76.2 mm, three phalanges; thumb 18 mm base, two phalanges, ~60 mm long, **passive two-position rotation** (0° side-on for key grip, ~65° opposed) with spring-ball detents.
- Joints: TPU 95A flexures 1.4 × 9 × 7 mm (unchecked guess). Tendon moment arms MCP 7 / PIP 5 / DIP 4 mm (flexure location never defined). Silicone pads.
- Actuators: 5 × Pololu 298:1 HPCB 6 V micro metal gearmotor + 12 CPR encoder (~110 rpm, 1.5 A stall, 3.4 kg·cm stall). Spool Ø8 core (r ≈ 4.3 mm), tendon excursion ≈ 22 mm ≈ 0.8 turn, close time ≈ 0.45 s. Tendon 0.5–0.6 mm UHMWPE (Dyneema), anchored with ≥ 3 wraps.
- Grip model: tendon tension T = torque ÷ spool radius; F_tip ≈ T × r_MCP ÷ L (L ≈ 70 mm to the tip, ≈ 25 mm for a proximal contact). **Targets:** pinch ≥ 3 N, tripod ≥ 8 N, power ≥ 25 N, hold a 0.5 kg bottle, key press 0.5–1.5 N, total mass ≤ 1 kg (hand ≤ 450 g).
- Motors lie flat in the palm pointing at the fingers; an MR63ZZ idler bearing turns each tendon 90°. The spool hub is supported in the chassis.
- Wrist: 6806 bearing + m0.5 80T worm ring + 30:1 N20, ±90°. **Dropped (D-001).**
- Electronics: Teensy 4.1; 6 × Pololu DRV8874 (current-sense output); CD74HC4067 analog mux; 4 × MyoWare 2.0 + cable shields on a low-noise 3.3 V rail; 5 × Interlink FSR 400 Short; DRV2605L + LRA haptics; Omron B3F mode switch (guarded, dorsal palm base) and power button; Pololu Mini LV power switch with OFF pin; 2S 18650 + BMS + USB-C charger; MP1584 5 V buck; bi-colour LED. The full pin map is in Document 1 §5.
- Mass estimate ≈ 660 g (hand 245, wrist 85, forearm 330). Seven verification tests in §7.
- At ≈ $600+ this parts list is far over the new budget and uses non-AliExpress parts. It must be re-chosen.

**Documents 2 and 3 (control firmware)**, key content:
- Muscle-sensor reading in a 2 kHz background task (RMS windows 150 ms General / 50 ms Fine); 100 Hz main loop; 100 ms watchdog.
- Key settings: activation on 10 % / off 7 %; co-contraction reject 30 %; Fine gain 1.35×; switch tap 0.15–0.8 s / hold 1.5–4 s; motor voltage cap 4.5 V General / 6.0 V Fine; grip current 0.80 / 0.40 A; hold 0.45 / 0.30 A; fingertip force limit 6 N / 2 N; contact 0.25 N on / 0.15 N off or a 0.12 A current jump; slip = 40 encoder counts; total current 4.5 A; battery warn 6.8 V, cut-off 6.4 V, collapse 5.9 V for 2 s; battery 55 °C; idle off 15 min; 60 s grace to let go.
- Muscle sites: A = ch0 flexor (close) / ch1 extensor (open) → the hand; B = ch2/ch3 wrist rotators → wrist (General) or thumb (Fine). Two-site fallback: co-contraction toggles what site A controls.
- Finger states: free (speed ∝ effort) → gripping (current PI loop, target = effort × limit) → holding (hold current, tighten on slip). Homing: close slowly to the stall, open = closed − measured travel, never unwind past open.
- Fine grip patterns: index + thumb, tripod, key grip (other fingers curled). A mode change waits until the hand opens. Low-battery: let go, then off.
- Bench bring-up checklist (11 stages).
- **All of this must be revised** for the fixed wrist, the cheaper parts, and whatever actuators are chosen.

## 6. Known weak points to resolve (from handoff §4, plus new ones)

- Hand size not based on data (now we have Ahaan's measurements, §3).
- Finger internals: where the flexure sits vs the tendon moment arms; flexure bending strain, stiffness and range not checked; compare flexures vs pin joints + springs vs rolling-contact joints; the FSR pocket and tail are tight; "latch sockets" undefined.
- Motor placement and tendon routing: the 90° idler turn; motors across the palm or in the forearm; worm/right-angle/linear actuators; **whether a gearbox holds a grip when unpowered**; count friction points; support spools so the gearbox shaft isn't overloaded.
- Thumb: packaging motor + spool + rotation detent + a tendon that survives rotation in the thenar area; a kinematic check that the opposed thumb tip actually meets the index and middle tips.
- Forearm: never actually packed; stand attachment undefined.
- Missing entirely: print tolerances and orientations; fastener standard (heat-set inserts vs printed threads); assembly and tendon-tensioning procedure; wire channels; a CAD-based mass estimate.
- **New (session 1):** structure must work in **PLA** (brittle, creeps under sustained load, softens ≈ 55–60 °C; Document 1 said to avoid it for load-bearing parts). **TPU** is available for flexures and pads. The printer is unknown, so test coupons for clearances should come first. (Since D-025, 2026-11-23, the hand is PETG and the parts next to the motors PC; the load-path rules below still apply.)

## 7. First implications of the session-1 answers (to work through in Phase 1; not decisions yet)

- **Fixed wrist:** no wrist motor, worm, bearing or twisting harness. Tendons or wires can cross the wrist without twisting, so **motors in the forearm with tendons (or Bowden cables) through the wrist** becomes realistic. Compare it against motors in the palm: for a real transradial user the residual limb fills most of the forearm, and a self-contained hand is easier to swap and test.
- **EMG channels:** site B's wrist job is gone. Options: keep 4 sensors (site B drives the thumb or a second finger group in both modes), or use 2 sensors plus sequential/co-contraction switching. EMG sensors are likely the biggest single cost lever.
- **Budget + AliExpress** rule out Pololu, MyoWare and Interlink. Candidates to research: N20 gearmotors with Hall encoders (spur, worm/self-locking, or N20 lead-screw linear actuators); hobby servos (MG90S class); DRV8833/TB6612 drivers; budget EMG modules (MyoWare-v1 clones, BioAmp-type); thin-film FSRs; a coin ERM vibration motor; MCU options (ESP32-S3, RP2040, STM32 "Black Pill", Teensy if sold there). Check real AliExpress availability and dimensions; Ahaan may need to confirm listings, because AliExpress blocks automated browsing.
- **PLA structure:** design load paths for it: thicker sections, metal pins and inserts at joints and spool axles, no PLA flexures, TPU only where flexibility is wanted.
- **Stand first:** define a stand-mount interface at the elbow end of the forearm; keep the mass reasonable for a later strap-on.
- **Right hand:** the thumb is on the radial side (on the left when looking at the back of the hand with the fingers up).
