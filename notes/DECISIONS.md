# Decision log

One entry per decision: what was decided, who decided, why, what else was considered, and status. Newest at the bottom. Reference entries by ID (D-001…) in commits, notes and documents. If a decision is reversed, don't delete it: add a new entry that supersedes it and mark the old one **Superseded by D-xxx**.

---

### D-001 — Fixed wrist (no rotation) in V1
- **Date / who:** 2026-11-21, Ahaan.
- **Decision:** V1 has no wrist rotation, powered or passive. The wrist is a fixed structural joint.
- **Why:** removes a motor, a worm gear set, a thin-section bearing and a 30-wire harness that would twist ±90°. Saves cost, build time and the hardest packaging problem in the previous design.
- **Alternatives considered:** powered rotation built last as an add-on (Claude's recommendation at the time); passive friction wrist.
- **Consequences:** General and Fine modes now differ only in finger behaviour (speed, force limits, which fingers move, grip patterns). The second muscle-sensor pair (site B) loses its wrist job. Tendons and wires can cross the wrist without twisting. Keep the wrist interface simple enough that a rotation module could be added in a later version.
- **Status:** final for V1.

### D-002 — Budget $200–350 for parts, excluding filament
- **Date / who:** 2026-11-21, Ahaan.
- **Why:** team budget; Ahaan wants it "as low-cost as possible wherever possible", and lower-level electronics are acceptable.
- **Consequences:** the previous parts list (≈ $600+: Pololu motors, MyoWare 2.0, Teensy 4.1, Pololu drivers and power switch) is out. Every component is re-chosen with cost in mind; keep a costed parts list.
- **Refined 2026-11-28 (Ahaan):** **$350 is a guideline, not a hard cap.** Keep costs low, but a base order a little over it (mid ≈ $390) is acceptable; the real cart decides (Q9).
- **Status:** final.

### D-003 — Buy parts from AliExpress / Temu
- **Date / who:** 2026-11-21, Ahaan.
- **Consequences:** 2–4 week shipping, so order early (and order spares of anything critical). Listing specs vary between sellers, so design around measured parts: caliper every part on arrival before freezing CAD. Prefer parts sold by many sellers in a standard size (N20 motors, 18650 cells, DRV8833 boards…) so a replacement fits.
- **Status:** final.

### D-004 — Print in PLA and TPU only
- **Date / who:** 2026-11-21, Ahaan (what the school has).
- **Consequences:** load-bearing parts must be designed for PLA: brittle, creeps under sustained load, softens around 55–60 °C. Use metal pins, screws and inserts where loads concentrate. TPU is used where flexibility is wanted (hinges, pads, covers).
- **Status:** **Superseded by D-025** (accepted 2026-11-23): the school's printers take PETG, PC and ASA.

### D-005 — Demo on a stand first; wearable strap-on later if time allows
- **Date / who:** 2026-11-21, Ahaan (matches the expert's "fixed first, portable later" advice).
- **Consequences:** the forearm holds the battery and electronics and bolts to a stand at its elbow end. Keep mass and balance reasonable so a strap-on version stays possible.
- **Status:** final.

### D-006 — Right hand
- **Date / who:** 2026-11-21, Ahaan.
- **Consequences:** model it as a right hand. Keep the CAD mirrorable (one parameter) in case a left hand is ever wanted.
- **Status:** final.

### D-007 — Team documents are .docx files in `docs/`
- **Date / who:** 2026-11-21. Ahaan: "a document is better, don't do a Claude Doc". Claude chose .docx in the repo.
- **Why .docx:** matches the team's existing documents, opens in Word and Google Docs, can be printed and submitted, and is versioned in git alongside the design it describes.
- **Status:** final.

### D-008 — CAD workflow: build123d-mcp for parametric parts, Fusion MCP for assembly and fit
- **Date / who:** 2026-11-21. Ahaan approved; Claude set up `.mcp.json` (build123d-mcp 0.3.91 pinned, run through `uv` with Python 3.12; Fusion's local MCP server at `http://127.0.0.1:27182/mcp`).
- **Why:** parts defined in code read their dimensions from one parameter file, so a change in one place updates every part, and the build is repeatable and reviewable in git. STEP exports import cleanly into Fusion, where the team views, assembles and checks fits.
- **How the split may evolve:** decide per part in Phase 3. Fusion stays the team's viewing and assembly tool.
- **Status:** tools configured; they load after Claude Code is restarted.

### D-009 — Repo layout (see CLAUDE.md "Folder layout")
- **Date / who:** 2026-11-21, Claude.
- **Why:** separates read-only inputs, working notes, research and calculations, the master parameters, CAD, and team-facing documents, so any agent or teammate can find things and see what is current.
- **Status:** active; folders are added as each phase needs them.

### D-010 — Work on git branch `v1-design`
- **Date / who:** 2026-11-21, Claude.
- **Why:** keeps `main` (which the team also edits through GitHub's web upload) clean until Ahaan reviews and merges. Small commits, each tied to one change.
- **Status:** **Superseded by D-011** (2026-11-21).

### D-011 — Work directly on `main`
- **Date / who:** 2026-11-21, Ahaan ("stay on origin/main").
- **Decision:** `v1-design` was fast-forwarded into `main` (no divergence, nothing lost). All work now happens on `main` and is pushed to `origin/main`. Commits are made at big steps (a phase, a set of trade studies, a finished part), not for every small edit.
- **Why:** Ahaan's preference; one branch is simpler for the team to follow. The team also uploads files to `main` through GitHub's web page, so always `git pull` before starting work and before pushing.
- **Status:** active. The remote `v1-design` branch still exists; delete it only if Ahaan asks.

---

## Phase 1 decisions (2026-11-21): **Accepted by Ahaan, 2026-11-22**

Each links to its trade study in `research/trade-studies/`. The decision matrices are scored with `research/calcs/decision_matrix.py` (see D-022 for the method). Ahaan accepted D-012 to D-023 as proposed at the Phase 1 checkpoint (2026-11-22). A later change gets a new entry that supersedes the old one.

### D-012 — Finger actuator: generic 6 V N20 gearmotor + Hall encoder + spool
- **Decision:** one generic 6 V N20 metal-gear motor with a Hall encoder per digit, winding the tendon on a 3.0–3.5 mm spool carried on its own bearing. Buy both gearings (≈ 1:150 and ≈ 1:250, 5 of each); Stage 1 picks one from measurements. The Pololu HPCB is the targeted upgrade for any digit that falls short.
- **Why:** best matrix score (102 vs Pololu 98, bus servo 94). Cheapest, smallest, most precedent (X-Limb, Dextra). It flips to Pololu only if performance counts double or cost half. Self-locking options (worm, lead screw) are 2–3× slower at this size.
- **Watch:** generic N20 power is marginal (≈ 0.42 W at 6 V against ≈ 0.5 W needed for 40 N in 0.8 s). Either close at up to 7.4 V (Q11) or accept ≈ 1 s. No published gear limit: keep ≤ 1.5 kg·cm. Not self-locking: holding is measured in T3.
- **Study:** `01-actuator.md`. **Status:** Accepted 2026-11-22 (Ahaan). Q11 (close at up to 7.4 V?) still open; 6 V until T5.

### D-013 — Drives in a forearm module; tendons in PTFE sheaths through the fixed wrist
- **Decision:** the 5 drives sit in a module just behind the wrist. Tendons run in 2 × 4 mm PTFE sheaths straight through the fixed wrist, with tension adjusters and tendon couplers at the wrist plate so the hand detaches.
- **Why:** wins every weighting (122 vs palm 100). Simple, light hand; heat away from load-bearing PLA; ≈ 12 wires through the wrist instead of ≈ 30; easy service. Matches the poster's "motors stored in the wrist".
- **Trade-off stated openly:** a real user with a long residual limb has no forearm space. V2 moves the drives into the palm, and the hand-to-drive interface is only the tendons.
- **Study:** `02-actuator-placement.md`. **Status:** Accepted 2026-11-22 (Ahaan). Refined by **D-027**: the tension adjusters and couplers sit on the forearm side of the wrist, and the drives sit behind a wrist service bay.

### D-014 — Fingers: MCP + PIP steel-pin joints, DIP fixed ≈ 20°, one tendon, elastic-cord return
- **Decision:** two free joints with Ø3 mm steel pins (Ø2 only if space forces it); fixed DIP pre-curled ≈ 20° (3-segment look kept with a styled crease); one flexor tendon (PE6–PE10 braid) over PTFE or polished-steel guides; elastic-cord return on the back of the finger; one finger design ×4, hung on the MCP pin for swapping.
- **Why:** a fingertip contact is statically determinate only with 2 free joints; with 3 the finger keeps curling (calc). Pin joints beat TPU flexures, whose stiffness varies 7× between brands, which relax 29–38 % when held bent and buckle at ≈ 27 N. Commercial hands also fix the DIP at about 20°. Pins Ø3 keep PLA bearing stress < 5 MPa.
- **Fallback:** a 1-DOF finger with PIP linked to MCP (as in i-Limb, bebionic and Tact) if Stage 1 shows inconsistent curling.
- **Study:** `03-finger-mechanism.md`. **Status:** Accepted 2026-11-22 (Ahaan).

### D-015 — Thumb: passive 2-position rotation + flexion motor; tendon through a hollow pivot
- **Decision:** the thumb swings between lateral and opposed click-stops (set by the sound hand), with a Hall sensor reporting the position. One motor flexes its 2 pin joints. The tendon runs along the hollow pivot axis, so rotation doesn't change its length. **Built first locked in opposition**; the detent is unlocked once the hand works.
- **Why:** narrow matrix win over a fixed opposed thumb (117 vs 115), so it's staged. It's the only option that gives key/lateral grip.
- **Study:** `04-thumb.md`, kinematic check `04a-thumb-kinematics.md` (needs a short bent carrier; thin margins, so built adjustable). **Status:** Accepted 2026-11-22 (Ahaan).

### D-016 — Muscle sensing: 2 EMG channels (room for 4); budget modules first, MyoWare 2 if T6 fails
- **Decision:** flexor + extensor sites (the clinical standard); firmware and wiring keep channels 3–4 available. First order 3 single-supply envelope-output modules; upgrade to 2 × MyoWare 2 (SparkFun) if they fail T6.
- **Why:** 2 channels win robustly (91 vs 59). MyoWare 2 is the best board (117 vs clones 92), but the budget can't carry it alongside everything else, and it ships from the US in about a week. See D-020.
- **Study:** `05-emg-sensing.md`. **Status:** Accepted 2026-11-22 (Ahaan).

### D-017 — Touch, feedback and mode switch
- **Decision:** contact from the motors (encoder speed drop, duty) plus 7.6 mm thin-film fingertip pads; a coin vibration motor (ERM) on a MOSFET for grip-force feedback. Mode switch: a sealed 6 × 6 mm tactile switch under a TPU membrane with a guard ring, **on the dorsal forearm just above the wrist**, LED beside it. This proposes an answer to Q5.
- **Study:** `05-emg-sensing.md`. **Status:** Accepted 2026-11-22 (Ahaan), including the mode-switch location (Q5).

### D-018 — Electronics: ESP32-S3; DRV8833 per motor with duty-based force; DRV8876 if T5 fails
- **Decision:** ESP32-S3-DevKitC-1 **N8R2/N8** (+1 spare). One DRV8833 board per motor (bridges in parallel). Grip force from duty at stall (I = D·V/R) plus fingertip pads, with an INA226 for total current and battery voltage. CD74HC4067 mux; MP1584 5 V buck; separate low-noise 3.3 V LDO for the sensors; star ground; Bluetooth logging.
- **Why:** ESP32-S3 wins (93 vs RP2350B 87, Teensy 82). DRV8876 is the better driver (95 vs 85) and stays the test-gated upgrade (D-020).
- **Study:** `06-electronics-power.md`. **Status:** Accepted 2026-11-22 (Ahaan).

### D-019 — Power: bench supply for stages 1–2; 2S Li-ion pack for stage 3
- **Decision:** 2 genuine 18650 cells (Samsung 25R/30Q or Molicel P28A) from a US specialist, a balancing 2S BMS, a 7.5 A fuse, XT30 "2S ONLY", a soft-power module with an MCU OFF input (rocker fallback), and an external balance charger. Bought in February.
- **Why:** near-tie with a 2S LiPo pouch (110 vs 109); steel-cased cells are more robust. Deciding facts: school Li-ion rules (Q7) and whether the team can make a safe pack. NiMH is the fallback.
- **Study:** `06-electronics-power.md`. **Status:** Accepted 2026-11-22 (Ahaan), subject to the school's Li-ion rules (Q7, open); NiMH is the fallback. **The soldered pack and balance charger are replaced by D-026** (removable cells); the cells, BMS, fuse and soft-power parts stay.

### D-020 — Purchase rule, and exceptions to D-003
- **Decision:** buy quality and spares where an upgrade would be slow (AliExpress); buy cheap where a fast upgrade exists (US vendors, about a week), and let a bench test decide. **Exceptions to D-003 (AliExpress/Temu only):** battery cells from a US specialist (fake cells are common on AliExpress: safety), and the test-gated upgrades from SparkFun / Pololu.
- **Why:** the base order is ≈ $230–420 (mid ≈ $326) against a $350 cap. Premium parts everywhere would be ≈ $470.
- **Study:** `08-parts-list.md`. **Status:** Accepted 2026-11-22 (Ahaan), exceptions included. Still open (Q9, Q10): the real cart total, and who orders and pays by when.

### D-021 — Grip and speed targets kept, and stated honestly
- **Decision:** keep pinch ≥ 3 N, tripod ≥ 8 N, power ≥ 25 N, hold a 0.5 kg bottle, key press 0.5–1.5 N, close ≈ 0.7–1.0 s. State in the documents that these sit **below commercial hands** (power 62–77 N, tripod 11–78 N; Belter 2013) because V1 is a light-duty, fine-motor prototype. Stretch goal: 45 N power (the published ADL minimum).
- **Study:** `03-finger-mechanism.md` §5. **Status:** Accepted 2026-11-22 (Ahaan).

### D-022 — How Phase 1 decisions were scored
- **Decision:** weighted 1–5 matrices. Weights come from the team's ranked criteria: Safety 5, Customer needs 5, Performance 4, Product life 3, Durability & maintenance 3, Size & weight 3, Ergonomics 2, Aesthetics 1. Two stated changes: **Cost raised to 3** (Ahaan's instruction and the fixed budget) and **Buildability & schedule risk added at 4** (the expert's advice; the 6-month schedule). Every matrix is re-checked with equal weights and with each weight halved and doubled, and close calls are reported as close.
- **Where:** `research/calcs/decision_matrix.py`. **Status:** Accepted 2026-11-22 (Ahaan).

### D-023 — Print the clearance coupon before any real part
- **Decision:** `cad/coupon/` (plate + 2 tabs) measures the school printer's real hole, slot and insert fits. Results go to `research/print-tolerances.md`, then `params/`.
- **Status:** **Done (CAD ready to print)**: 2026-11-21.

---

## Phase 2 decisions

### D-024 — Hand coordinate frame: +X ulnar, +Y distal, +Z dorsal
- **Date / who:** 2026-11-22. Claude proposed, Ahaan chose this option.
- **Decision:** origin at the centre of the wrist plane; **+X toward the little finger (ulnar)**, +Y toward the fingertips, +Z toward the back of the hand. The thumb side is **−X**. Seen from the back of the hand (from +Z) with the fingers pointing up the screen, +X points right and the thumb is on the left. A left hand is the mirror of every part about the YZ plane (`MIRROR`).
- **Why:** the old frame (+X radial, +Y distal, +Z dorsal) is left-handed for a right hand, so Fusion and build123d, which are right-handed, would have built a left hand. Flipping X is the smallest fix: +Y and +Z keep their meaning, so the finger and drive test pieces (symmetric in X) don't change. Only the thumb study's x values and vectors change sign.
- **Alternatives considered:** +Z palmar (thumb stays at +X, but every dorsal/palmar sign and bend direction in the scripts flips).
- **Status:** Accepted.

### D-025 — Materials and processes baseline for the school's machines
- **Date / who:** 2026-11-23. Claude proposed, after Ahaan listed the equipment (Ultimaker S5, Bambu Lab X1E, Formlabs Form 3, ShopSabre 23, ShopSabre RC8, Intelitek BenchMill 6000).
- **Decision:**
  - **X1E for every real part.** **PETG** for the hand's structure (finger and thumb links, palm, thumb carrier, first wrist plate, forearm shell). **PC** for the drive spools and anything touching a motor (ASA if the school has no PC). **TPU 95A** for the pads. **PLA** only for fixtures and geometry-only test pieces.
  - **S5** for parts that need supports (PVA or Breakaway in its second nozzle; first use: the thumb rig's palm block in PLA + PVA) and for any part longer than 256 mm.
  - **Form 3** only for jigs, moulds (e.g. silicone pads, if TPU grips poorly) and covers; never for parts under steady load.
  - **CNC aluminium (6061)** only for flat 2.5D plates: the stand plate first; the wrist plate and the drive module's motor plate once their printed versions have proven the layout. **RC8** for the wooden stand base. Spools stay printed unless a lathe is available; knuckle pins stay bought steel dowel pins.
  - Clearances (`CLEAR_*`) are measured on the X1E in PETG (`CLEAR_FOR`); fit-critical parts in another material get their own coupon.
- **Why:** PETG prints as easily as PLA but is about twice as tough and creeps 2–7× less (UltiMaker CPE data, Dogan 2022), with 12 °C more heat margin. PC is the only common filament that barely creeps at 60 °C and 20 MPa, which is where the spools sit (cord pressure 8–31 MPa next to a warm gearbox). The X1E's heated, filtered chamber makes PC and ASA practical. Flat plates are the only parts that are both worth machining and realistic for a student team. Details and data: `research/trade-studies/11-materials-and-processes.md`.
- **Alternatives considered:** stay with PLA (D-004; weakest creep and heat); Tough PLA (2× better creep than PLA but the same heat limit; fallback if no PETG); ASA/ABS for the whole hand (weaker layer bond, warps, fumes); nylon (tough but creeps the most); resin parts (brittle, creep, UV ageing, 5–15× the cost); machined knuckles and spools (3-D shapes or a lathe needed; not worth it while printed parts stay under 5 MPa).
- **Consequences:** coupon printed on the X1E in PETG first, then in PC. If accepted: T11's "PLA surface < 45 °C" becomes "PETG < 50 °C, PC/ASA touching motors < 70 °C", and the firmware's ≈ 45 °C motor-area limit (`07`) can rise to ≈ 55 °C after T11. Design rules 16a, 18c, 19a–19f. Parts list: filament and PVA as "mat" lines (outside the budget, D-002), aluminium plate and taps as "opt".
- **Depends on (Q12):** what filament the school stocks for each printer (X1E 1.75 mm, S5 2.85 mm), whether ABS/ASA/PC may be printed in the classroom, CNC access and supervision, aluminium stock, and whether there is a lathe.
- **Answers (Ahaan, 2026-11-23):** the school has PETG, PC or ASA, and TPU filament, and some aluminium (alloy and thickness unknown). PC/ASA on the enclosed printers is thought to be fine (confirm with the teacher). **The shop teacher machines the aluminium parts from our files**, so each machined part needs a Fusion model plus a dimensioned drawing (material, stock thickness, holes, threads). Still to check at school: aluminium alloy and thickness, TPU diameter, Form 3 resins and wash/cure, end mills and taps, a lathe, an AMS on the X1E.
- **Status:** **Accepted 2026-11-23 (Ahaan).** Supersedes **D-004**.

### D-026 — Battery: two removable 18650 cells in a printed cradle, external charger
- **Date / who:** 2026-11-22/23. Ahaan asked for removable cells behind a hatch with an external charger; study 10 proposed the details; Ahaan accepted them.
- **Decision:** two loose genuine 18650 cells in a printed cradle with spring + button contacts **rated ≥ 5 A** (or nickel-strip leaf contacts), behind a screw-down hatch on top of the forearm. They are charged as a matched pair in a 2-bay Li-ion charger, which charges each cell separately, so the pair stays balanced. The BMS (protection) and fuse stay, wired to the cradle's 3 contacts. The XT30 becomes the bench-supply input.
- **Why:** cells can be swapped and charged outside the hand, and no soldered pack or balance lead is needed.
- **Alternatives considered:** a bought 2 × 18650 holder (contacts often rated only 2–3 A against our 4.5 A cap); keep D-019's soldered pack.
- **Watch:** check the contacts' voltage drop in T10.
- **Study:** `10-forearm-packaging.md` §12. **Status:** **Accepted 2026-11-23 (Ahaan).** Replaces the pack and charger parts of D-019.

### D-027 — Forearm layout B: service bay, drives across the arm, cells over the boards
- **Date / who:** 2026-11-23. Study 10 proposed it; Ahaan chose it.
- **Decision:**
  - **Layout, from the wrist back:**
    - wrist service bay (five tension adjusters, five tendon couplers, the hand's 12-pin connector);
    - the five drives lying across the forearm in one removable frame (three on top, two underneath, a 12 mm tendon lane between);
    - the two cells under a top hatch, with the boards beneath;
    - an end cap with the stand mount.
  - **Size:** 230 mm from the wrist plane to the stand face. The drive bay is **4 mm wider and 3 mm thicker** than a human forearm there (Ahaan allowed up to +10 mm). The wrist stays 62.5 mm wide.
  - **Placement:**
    - couplers and adjusters on the **forearm side** of the wrist, so the palm only carries the hand-side sheath ends;
    - an 8-pin GX12 socket near the elbow for the EMG cuff;
    - a USB socket on the side panel.
  - **Stand:** the stand pose designed and tested first is **hand pointing up**; the 1/4"-20 aluminium stand plate also takes a tilt head.
  - **Materials:** the drive frame in PC first, aluminium face and bearing plates once the motors are measured.
  - **Print test:** test-print one shell half standing on end.
- **Why:** the only layout that fits five 59 mm drives with their plugs and keeps the tendons serviceable. It scored 126 against 104 and 109, and no weight change flips the winner. Forearm ≈ 592 g; ≈ 792 g with the hand (under 1 kg).
- **Alternatives considered:**
  - A: drives at the wrist (doesn't fit; bulges where a wrist is slimmest);
  - C: drives lengthwise (longer tendon runs, harder to service);
  - B without the flare, with the drives moved 35 mm back.
- **Open:** forearm thickness halfway and near the elbow (assumed 0.80 / 0.85 × width; the team measures). The motor encoder's plug direction (if it points backward, each drive grows ≈ 6 mm).
- **Study:** `10-forearm-packaging.md`; params `FOREARM_*`, `WRIST_*`, `DRIVE_*`. **Status:** **Accepted 2026-11-23 (Ahaan).** **Refined by D-032** (2026-11-24): no barrel adjusters in the service bay; the sheaths stop on the bulkhead's front face.

### D-028 — Rounder fingertips (R4.5) and a thumb solved with the real tip shapes
- **Date / who:** 2026-11-23. Study 04a's tip-shape check found the problem; Ahaan chose the fix.
- **Decision:**
  - Round the palm-end corner of every fingertip **4.5 mm** (was 3; `FINGERTIP_END_R`).
  - Use the thumb design 04a solved with the real tip shapes:
    - pivot (−41.9, 54.5, −7.5);
    - opposed stop 38.1° (passes 37.5–38.5);
    - links 24.7 / 31.2 mm;
    - margin +0.010.
  - The real thumb's opposed stop is **built adjustable**, and the printed rig decides the final angle.
- **Why:** the fingertip pads face each other at about 140°, so with R3 tips the thumb's end corner hit the index pad while the pads were still 3.8 mm apart. With real tip shapes no design passed (best −0.010). R4.5 tips give a pass with the pads meeting first. The CAD agrees with the model within 0.03 mm (first contact) and 0.06 mm (tip gaps).
- **Alternatives considered:**
  - relax the pad-gap limits to 3.5 / 4.5 mm (passes, but small objects would be pinched by tip corners);
  - a fixed opposed thumb (no key grip);
  - print the rig with the old design first.
- **Study:** `04a-thumb-kinematics.md` ("Tip-shape check"). **Status:** **Accepted 2026-11-23 (Ahaan).** PROVISIONAL in params until the thumb rig is tested (U13).

### D-029 — Palm: frame + four knuckle blocks + bolt-on thumb base; wrist screws from the forearm side
- **Date / who:** 2026-11-24. Claude gave the options (study 12 §2); Ahaan chose the recommended ones.
- **Decision:**
  - **Frame** printed in PETG **standing on its wrist face**: 62.5 × 43.3 at the wrist, tapering into the 77.7 × 26 palm by y 35. It carries the 5 sheath tunnels, the wrist face, the wire gallery and a shelf under each block.
  - **Four identical knuckle blocks** (19.2 wide, 28 mm behind the MCP pin), printed on their backs, each with finger_v1's fork, the tendon channel and liner, the sheath socket (its floor is the sheath stop), the return-cord anchor and a wire port. Two M3 screws each, from the palm side through the frame's shelf. A finger and its block are the bench-test unit; a finger swaps with two screws.
  - **Thenar module** (bolt-on thumb base), split along the plane of the swing axis and the thumb tendon so both halves print flat; it holds the pivot, idler 1 and the click-stop parts.
  - **Wrist joint:** 4 × M3 screws from the forearm's service bay through the bulkhead into heat-set inserts in the hand's wrist face; 2 × Ø3 dowels; the 12-wire harness slot on the back side. (Study 10 had the inserts in the bulkhead.)
  - **No cosmetic cover in V1.**
- **Why:** with four forks in one part the middle and ring pins can't be inserted. Separate blocks also print their forks the strong way, make fingers swappable and reuse the bench-tested block. A standing frame gets round tunnels and a natural wrist taper.
- **Alternatives considered:** a frame with a screwed knuckle cap; blocks with a palm-side cover (flat back, 9 mm step at the wrist); screws from the hand side; a printed back cover or a glove.
- **Study:** `12-palm-and-wrist.md`; CAD `cad/palm_layout_v0/`; params palm block. **Status:** **Chosen by Ahaan 2026-11-24; accepted with the Phase 2 checkpoint (Q15, 2026-11-24).** Values PROVISIONAL until Phase 3 and the coupon.

### D-030 — Thumb click-stops: M3 set-screw opposed stop, M4 ball plunger, Hall sensor, lock pin
- **Date / who:** 2026-11-24. Claude proposed; Ahaan chose.
- **Decision:** hard stops at both ends of the swing. The opposed one is an M3 set screw (≈ 4.9° per turn as built in `cad/thumb_v1`, locked by a nut) so the rig's ±2° can be dialled in. An M4 ball plunger with a strong spring (12–22 N) clicks into a notch at each stop and presses the carrier onto its stop. A magnet in the carrier and a Hall sensor in the module report the stop. The first build is locked in opposition with a pin (study 04's staged plan).
- **Why:** a pinch pushes the thumb toward the lateral stop with 13–51 N·mm (study 12 §6), so only the click-stop holds opposition. A strong plunger holds ≈ 75–140 N·mm; magnets would hold only ≈ 20–30.
- **Alternatives considered:** magnets as the click; swappable printed stop blocks.
- **Status:** **Chosen by Ahaan 2026-11-24; accepted with the Phase 2 checkpoint (Q15).** The holding margin is to be checked on the rig.

### D-031 — Thumb tendon route: idler onto the swing axis, sheath stop in the frame, MCP sector
- **Date / who:** 2026-11-24. Claude (study 12 §5), for the Phase 2 checkpoint.
- **Decision:**
  - The thumb sheath stops at the end of its tunnel in the **frame**.
  - 12 mm of free tendon runs to a **683ZZ idler** in the thenar module, which turns it 44° onto the swing axis.
  - It runs along the axis through the hollow pivot, leaves the axis over a **flared PTFE liner mouth** in the carrier (37°), and winds onto a **7.5 mm-radius sector** on the thumb's first link, centred on the MCP pin.
- **Why:** the MCP pin sits only 1.9 mm from the swing axis, so a tendon coming off the axis has almost no lever. The sector gives a constant 7.5 mm arm, and the tendon doesn't slide on it while the knuckle bends. The index sheath runs 2 mm from the thumb sheath, so the thumb sheath's stop must be in the same part (the frame).
- **Numbers:** 86 % / 75 % of the spool's pull reaches the MCP (μ 0.1 / 0.2); travel 7.9 mm (MCP) + 9.8 mm (IP) = 17.7 mm.
- **Alternatives considered:** a second bearing at the axis exit (overlaps the sector); a finger-style guide on the carrier (a hairpin wrap > 200°); a deeper exit point (≈ 1 % gain, a bigger rotating hub).
- **Status:** **Accepted 2026-11-24 (Ahaan, Q15).**

### D-032 — Tendon tension without barrel adjusters: sheaths stop on the bulkhead, crimped loops, a clevis coupler
- **Date / who:** 2026-11-24. Claude found the problem while designing Phase 3's forearm-side tendon hardware; Ahaan chose the recommended fix.
- **Decision:**
  - **No barrel adjusters** in the forearm's service bay. Each hand sheath ends flush with the hand's wrist face and **stops against the forearm bulkhead's front face**, round a Ø2.2 tendon hole (`BULKHEAD_TENDON_HOLE_D`).
  - Each finger tendon ends in a **crimped loop** (`CRIMP_SLEEVE`) in the bay. The loop passes back through the Ø2.2 hole, so the hand comes off with its sheaths and tendons.
  - **Coupler:** a 5 mm printed clevis (`COUPLER_L`, `COUPLER_W`) whose flush Ø2 × 4 steel pin goes through the finger's crimped loop and the drive tendon's knotted loop (no crimp on the drive end). Push the pin out to unhook.
  - **Bay budget** (bay unchanged, −5 to −47): coupler stack 12 mm (finger crimp 5 + body 5 + drive knot 2, `COUPLER_STACK`) + `TENDON_TRAVEL` 25.5 + **4.5 mm spare** (`COUPLER_MARGIN`; ≈ 3.7 after braid stretch).
  - **Creep:** the firmware's homing takes up braid creep within the spare travel (≈ 3.2 mm after stretch, measured from the 0.5 mm open stop). If the spare runs out, **fit a new tendon** crimped at the open mark. Cutting off the old loop and crimping again doesn't work: a crimped loop uses ≈ 10 mm of the tendon's end, far more than the few millimetres of creep (found while writing the assembly procedure, 2026-11-25). If renewals turn out to be frequent on the bench, an adjustable fingertip anchor (the M2 wrap-and-clamp alternative below) is the fix.
- **Why:**
  - A sheath lying in fixed tunnels can't change a tendon's tension by moving one of its end stops. The sheath only slides along its own path, so the tendon's path length doesn't change. A bike's barrel adjuster works because its housing can bow; ours can't.
  - Study 10's adjusters would also have trapped each tendon's end loop when the hand came off.
  - Dropping them also gives the couplers the 8 mm the adjusters took. That leaves 4.5 mm of travel margin, against the 0 mm that Q16 found, which also settles Q16. (The rig check found that the drive tendon's end also travels; the knotted drive loop keeps it to 2 mm.)
- **Alternatives considered:**
  - the same, plus an M2 wrap-and-clamp tendon anchor at each fingertip (adjustable by hand; 5 more screws, and holding 30 N on braid would need testing);
  - keeping study 10's adjusters (they would not adjust anything).
- **Refines:** D-027 (adjusters on the forearm side) and Q16's answer (the shorter coupler).
- **Study:** `13-stage1-hardware.md`; params `COUPLER_*`, `DRIVE_LOOP_KNOT`, `BULKHEAD_TENDON_HOLE_D`, `CRIMP_SLEEVE`. **Status:** **Chosen by Ahaan 2026-11-24.** The crimp sleeve size and the travel margin are confirmed on the Stage 1 rig (T0, T5).

### D-033 — One elastic return cord per finger joint, set with clamp screws
- **Date / who:** 2026-11-24. Q17 (Ahaan: one cord per joint); Claude designed the details.
- **Decision:**
  - **MCP cord:** from the knuckle block's M3 countersunk anchor (the adjustable end) to an M2 countersunk clamp on the proximal link, 12.5 mm in front of the MCP pin.
  - **PIP cord:** from that clamp to an M2 clamp on the distal unit, 11.5 mm past the PIP pin (the adjustable end). It can be 1 or 2 strands.
  - Grooves: MCP 1.4 wide (cord ≤ 1.0 mm); PIP 2.8 wide (two strands ≤ 1.2 mm).
  - Cords bought in 0.6 / 0.8 / 1.0 / 1.2 mm. Start with **2 × 1.0 mm PIP + 0.8 mm MCP** and tune on the bench.
  - The parts are `cad/finger_v2` and `cad/knuckle_block_v1`. finger_v1 stays as the geometry reference for the layout models.
- **Why:**
  - Study 04a's thumb only pinches if the index closes MCP-first with the PIP lagging: pinch MCP 80° / PIP 11°.
  - A shared cord closes the MCP fully first (rule 33).
  - With a cord per joint, each joint settles where its cord's torque meets the tendon's. `research/calcs/return_cords.py` finds the PIP cord needs ≈ 3–7 × the MCP cord's stiffness. Strand count, cord size and the free lengths (34.5 / 24.4 mm) give 1.4–7.9 ×, and pre-tension fine-tunes it at the clamps.
  - The cords cost ≈ 3 % of the finger's pull at the pinch pose (well inside study 03's 10–15 % budget), but this scales with the real cord stiffness, which hasn't been measured.
- **Alternatives considered:**
  - knotted cord ends (re-tie to tune);
  - a steel torsion spring at the PIP (study 03's fallback; tight at a 15 mm finger width);
  - the shared cord plus a re-solved thumb (Q17's other option).
- **Study:** `13-stage1-hardware.md`, `research/calcs/return_cords.py`. **Status:** **Proposed in detail (Q17 chosen by Ahaan 2026-11-24).** The closing path is measured and tuned on the Stage 1 rig (U15), then study 04a is re-scored with the measured (curved) path (U20).

### D-034 — The real thumb: a free MCP pulley, a two-piece carrier held by a collar, the click-stops in the module face
- **Date / who:** 2026-11-24. Claude (brief `notes/briefs/2026-11-24_thumb-base.md`, CAD `cad/thumb_v1`). Accepted by Ahaan 2026-11-25 (Q18).
- **Decision:**
  - **MCP pulley:** the thumb tendon winds onto a **free printed pulley (PC) on the MCP pin** instead of a fixed sector on the first link. The radius (7.5 mm) and the route are unchanged (D-031). The proximal's tongue becomes two 2 mm cheeks either side of it.
  - **Carrier:** two printed pieces, glued with epoxy and pinned with 2 × Ø2 pegs. They are the carrier (hub and MCP fork) and the spigot piece (the hub's back face with the stop tab and the magnet, the spigot, a partial collar and the PTFE-lined bell mouth at G0).
  - **Retention:** the collar is trapped in a groove that the two module halves close round, so the carrier can't pull out (axial play 0.15 mm).
  - **Module boss R 11.5** (study 12: 10), with a flat trim beside the index tunnel. Its click-stops all sit on its face, inside the hub's radius:
    - a stop tab in an arc groove whose printed end is the lateral stop;
    - an M3 × 12 cup-point set screw as the opposed stop (≈ 4.9° per turn, lock nut), turned from the module's palm side;
    - an M4 ball plunger from the rear, with notches at both stops (≈ 63–115 N·mm frictionless against ≥ 51 needed);
    - an A3144 in the face, with the magnet in the hub at opposed;
    - a Ø2 × 12 lock pin.
  - **Return cords:**
    - The MCP cord runs 2.7 mm to the side of the tendon plane, from a knot in the hub to its own M2 clamp on the proximal.
    - The IP cord runs as on finger_v2.
    - An **M2 cup-point set screw** in the proximal is the IP's tunable rest stop (≈ 1.8° per turn, −1.8° to > +4°).
  - **Not decided:** the module's screws into the frame. The layout's 2 × M3 along hand Z can't clear the module's core (best wall 0.58 mm), so they are designed together with the real frame.
- **Why:**
  - The tendon slides on the MCP turn whenever the IP moves. A fixed printed sector breaks rule 11 (no bare printed surface where the tendon slides) and costs IP pull. A free pulley gives the same constant arm with almost no sliding friction.
  - The hub sits on the back of the thumb's knuckle, so the tendon from G0 comes down just behind the MCP heel. The cord had to move sideways.
  - A one-piece carrier would need supports under the spigot.
  - R 10 left no 1.6 mm walls round the stop screw, the Hall pocket and the lock pin.
- **Checks** (`cad/thumb_v1/export/thumb_report.txt`):
  - all motion 0 mm³: at both stops, opposed ±2°, MCP −2…60°, IP 0…80°, and swung stop to stop;
  - 0 mm³ against the layout frame and index block;
  - grip poses unchanged;
  - tendon arm 7.50 mm at MCP 0 / 30 / 60, travel 7.9 / 17.7 mm;
  - 04a `--check` +0.010;
  - palm_layout_v0 re-run with the R 11.5 module: all checks pass;
  - thumb printed mass ≈ 16.7 g.
- **Below the rules, accepted with a reason:**
  - the module walls next to the flat trim are 0.9–1.2 mm (no load);
  - the carrier pegs are 1.2–1.5 mm from the slots;
  - the pulley bore reaches 9.2 MPa at the 40 N burst, which is why it is PC.
- **Alternatives considered:**
  - the fixed sector, lined with PTFE film or bare;
  - the MCP cord along the outside of a lug, or a torsion spring;
  - shims for the IP rest stop;
  - a module boss under R 12 with a smaller spigot.
- **Status:** **Accepted** (Ahaan, 2026-11-25, Q18): the pulley, the glued two-piece carrier, R 11.5 and the M2 IP stop. Values stay PROVISIONAL / DEFAULT in params ("thumb base, Phase 3") until the coupon and the rig. The module's screws into the frame are designed with the real frame (rule 39).

### D-035 — The real palm frame: the thumb base held by two screws through ears, a second screw on the index block
- **Date / who:** 2026-11-25. Claude, within Ahaan's "function first" for the mount (2026-11-25). Brief `notes/briefs/2026-11-25_palm-frame.md`, CAD `cad/palm_frame_v1`. Ahaan to confirm the looks (Q19).
- **Decision:**
  - **Frame:** `cad/palm_frame_v1` is the printable palm frame. It is palm_layout_v0's frame (D-029) built round the real parts: knuckle_block_v1 ×4 (the index as a variant), finger_v2 and thumb_v1. It still prints standing on its wrist face, with no supports, and fits the X1E.
  - **Thenar module mount:**
    - The frame wraps the module only on its little-finger side, so the module (with carrier, thumb, tendon and wires) can come out only sideways toward the thumb: within ±5° of psi 102 (`THENAR_REMOVAL_PSI`).
    - Each module half has **one ear**. An **M3 × 10 socket-head screw with a washer** goes through each ear (head outside, on the thumb side) into an **M3 heat-set insert** in the frame.
    - The screws pull the module into the middle of its cradle (psi 115, `THENAR_MOUNT_*`, `THENAR_EAR`), so the cradle takes the load and the ears keep a 0.4 mm gap. The two screws sit diagonally, 36 mm apart.
  - **Seat without a 45° roof:** the swing axis is 33.5° from the print's vertical, so the seat's wall is 56.5° from horizontal; its end is swept out along the removal direction (rule 29 refined).
  - **Thumb service with the hand assembled:**
    1. unpin the thumb tendon's coupler in the forearm bay;
    2. undo the two screws (2.5 mm hex key);
    3. lift the module out on its tether: the tendon and the A3144 wires. Full separation means fitting a new thumb tendon (D-032).

    The opposed stop's set screw and nut and the lock pin can be reached with the module in place.
  - **Index knuckle block variant** (`knuckle_block_index`): knuckle_block_v1 minus the thumb's clearance cut. That cut takes the block's thumb-side insert, so the block is held by its other M3 and an **M2 × 6 socket-head screw**, thread-formed in a pilot at block (−4.5, −18.0) (`INDEX_BLOCK_SCREW2`). The other three blocks and the rig's block are unchanged.
  - **Wires:**
    - the A3144's leads run from the module's groove into the gallery in a Ø2.5 channel;
    - the hub clearance is 3.5 mm wider on its open side for the thumb pad's wire loop (a reservation);
    - the gallery's corners are teardrop balls, and the port ends neck to Ø3.
- **Why:**
  - The handoff's three mount options didn't fit:
    - screws along the swing axis run out of the back of the hand;
    - screws along hand Z through the core leave 0.58 mm walls;
    - Z screws through ears have no frame above or below them on the exposed side.
  - A strap would add a part and needs a frame lip that isn't there.
  - On the index block, no thumb-side screw position keeps every wall ≥ 1.6. With one screw, a 20 N sideways knock at 45/45 puts 264 N on it; with the M2 added, 77 N on the M3 and 46 N on the M2 (limits 100 / 60).
- **Accepted exceptions:**
  - the index tunnel's wall to the hub clearance is 0.99–1.05 mm over a patch about 2 × 3 mm (only the 0.6 mm clearance round the hub makes it thin; the sheath puts almost no net side load on it);
  - the thumb sheath's stop face prints at 42° (13.7 mm²);
  - the index block's M2 counterbore is 0.85 mm from the thumb's grown clearance cut (1.45 mm from the real thumb) and 1.10 mm from the shelf's front edge.
- **Checks** (`cad/palm_frame_v1/export/frame_report.txt`):
  - fingers 0–90°: 0 mm³;
  - the thumb at both stops, ±2°, MCP −2…60°, IP 0…80° and swung stop to stop: 0 mm³;
  - grip poses unchanged;
  - removal path 25 mm: 0 mm³;
  - all 7 tool lines clear;
  - rule 30: 0 mm³ except the accepted exception;
  - channel walls ≥ 2.02; gallery to outside ≥ 1.71;
  - 04a `--check` +0.010;
  - hand printed mass 166 g.
- **Alternatives considered:**
  - the three handoff options and a strap (above);
  - screws through the frame into the module;
  - one screw on the index block;
  - moving every block's inserts (it doesn't clear the cut).
- **Status:** **Decided** (Claude, 2026-11-25, within "function first"). Values PROVISIONAL / DEFAULT in params ("palm frame, Phase 3") until the coupon and a test fit. Unverified: U23, U24.


### D-036 — The forearm's wrist end: a printed collar and a top half-shell lid
- **Date / who:** 2026-11-25. Ahaan chose the split: a collar plus a lid that is the bay's whole top half. Claude decided the details within it. Brief `notes/briefs/2026-11-25_wrist-end-and-cradle.md`, CAD `cad/forearm_wrist_v1`.
- **Decision:**
  - **Collar** (PETG, printed standing on its wrist face, no supports) runs y 0 … −47 (`WRIST_BAY_END`). It holds:
    - the 5 mm wrist bulkhead, whole over the full section;
    - the service bay's floor and side walls up to the forearm's split line z = 2 (`FOREARM_SPLIT_Z`).
  - **Outside:** one ruled loft from the y 0 section (62.5 × 43.3) to the y −47 section (70.15 × 51.96), so there is no crease just in front of the joint (`COLLAR_LOFT_Y`).
  - **Wrist face:**
    - 4 × M3 × 10 socket-head screws with Ø7 washers, from the bay into the hand's inserts (`WRIST_SCREW`, `WRIST_WASHER`);
    - 2 × Ø3 × 10 dowels, pressed into the hand and locating in the collar;
    - 5 × Ø2.2 tendon holes along each comb-to-wrist line, so the tendon doesn't bend there; each sheath's end bears wholly on solid face;
    - a 27.5 × 6 harness opening (`WRIST_HARNESS_OPENING`), so the hand's 12-pin plug passes through when the hand comes off. The hand's face covers the rest of the opening.
  - **Hand connector:** a 12-pin PH header on a small board standing across the bay just behind the opening (`HAND_CONNECTOR`). The hand's plug runs straight through the opening to it, with no clips. The forearm-side harness runs down the bay face between the middle and ring couplers, then along the floor and out under the cartridge.
  - **Lid:**
    - the bay's top half-shell (z ≥ 2, y −5 … −47);
    - held by 2 × M3 × 8 countersunk screws along X through its side walls at (y −13, z 6.9) into inserts in tabs on the bulkhead's back face (`LID_SCREWS`). Its back edge rests on the collar's wall tops;
    - it carries the mode switch and LED on a small board at y ≈ −28 (`MODE_SWITCH_XY`), on a 4-pin plug so the lid comes off.
  - **Joint to the future palmar tray:**
    - 4 × M3 × 8 countersunk screws along X through the collar's side walls, staggered at (y −42.0, z −2.7) and (y −35.8, z −8.5) each side (`COLLAR_JOINT_SCREWS`);
    - into inserts in two tray tongues that reach forward inside the collar to y −32 and locate it (`TRAY_TONGUE`).
  - **Countersunk screws in 2.5 mm walls:** the wall is padded 1.0 mm on the inside under each one (`CSK_PAD`), so ≥ 1.6 mm is left under the cone (rule 41).
  - **Shell construction changes:** the palmar tray now starts at y −47, not at the bulkhead. The drive bay gets its own cover, separate from the bay lid.
- **Why:**
  - The collar can be printed and tested with the real hand now. It doesn't wait for the motors (T0) or the forearm's thickness (Q14).
  - The wrist joint (dowels, screws, sheath stops) is in one part, with its mating face printed flat on the bed and every hole along Y printed round.
  - Lid fixing:
    - A tuck-under front edge didn't fit: its groove came within 0.57 mm of the upper wrist screw holes, and the crown is taken by the harness opening.
    - Screws at the back corners had nothing to print their tabs on.
    - The two front screws are enough, because lifting the back edge presses the front edge onto the wall tops.
  - Joint:
    - Screws along −Y don't fit: the layout's cartridge fills the tray's front face.
    - Heads facing the bulkhead would face the bed in the collar's standing print.
    - With the screws stacked one above the other, the countersinks broke out of the back face and left 0.98 mm webs. Staggering them in y fixes both.
  - Connector: the PH plug (about 25.9 × 4.5) can't pass the hand's 16 × 3.5 slot. Putting the header right behind a larger opening keeps the hand's harness short and lets it come off with no tools.
- **Checks** (`cad/forearm_wrist_v1/export/wrist_report.txt`):
  - against the real palm frame: outline 0.011 mm, overlap 0 mm³, hole offsets ≤ 0.004 mm;
  - coupler envelopes 0 mm³ against everything (smallest gap 1.37 mm, apart from the 0.5 mm open stop by design);
  - plug path 0.75 mm;
  - L-key swing: upper wrist screws 266°, lower 99° (≥ 60° needed); every countersunk screw has a free line;
  - walls ≥ 1.6 mm;
  - sheath end 4.56 MPa at the 40 N burst, 1.14 MPa holding;
  - collar + lid 40.7 g with fill factors (44.9 g solid), against the layout's 42.9 g share;
  - no supports needed.
- **Alternatives considered:**
  - a bulkhead plate built into a one-piece forearm tray (waits on Q14);
  - a window lid on a closed collar (tighter access to the lower couplers and screws);
  - the hand connector on the bay floor, as in the layout;
  - button-head screws.
- **Status:** the split was chosen by Ahaan (2026-11-25); the details were decided by Claude. The values in params ("forearm wrist end, Phase 3") stay PROVISIONAL / DEFAULT until the coupon and a test fit. Unverified: U23 (inserts in teardrop holes), U25–U28. **Constraint on the future tray:** its tongues and joint inserts must match `TRAY_TONGUE` and `COLLAR_JOINT_SCREWS`.

### D-037 — The battery cradle: plate contacts, both pack terminals at the rear
- **Date / who:** 2026-11-25. Claude, within D-026. Brief as D-036, CAD `cad/battery_cradle_v1`.
- **Decision:**
  - **Cradle:** one PETG part, 42.8 × 78 × 20.6, printed on its bottom with no supports, at y −102 … −180 (`CRADLE_Y`). Two cells lie side by side, 20.6 apart (`CELL_PITCH`, with a 1.6 mm rib between them), and drop in from above. A ribbon pull-tab runs under each cell, and the hatch foam holds the cells down.
  - **Contacts:**
    - plate-type spring and button contacts slide into slots in 5.2 mm end walls, recessed 3.4 mm, 71.2 mm face to face (`CONTACT_*`, `CONTACT_FACE_TO_FACE`; sizes DEFAULT until the bought parts are calipered);
    - cell 1 has + at the rear and cell 2 has − at the rear, so the pack's + and − are both at the rear, close to the BMS;
    - the front contacts are joined by a link wire, which is also the BMS's middle tap;
    - 4 contact parts per pack.
  - **Safety:** recessed contacts (a dropped tool can't bridge + and −), a solid rib between the cells, moulded polarity marks, and a pocket for a 10 k NTC bead against one cell.
  - **Mounting:** 2 × M3 × 8 through diagonal tabs (`CRADLE_SCREWS`) into insert bosses on the future tray, with their tops at `CRADLE_BOTTOM_Z` (3.23).
  - **Wires:** they leave at the rear underside. Thin-wall 22 AWG (≤ 1.4 mm across) for B+, B− and the link, because the slits behind the contact tabs are 2 mm wide.
- **Why:** both pack terminals at one end keep the high-current leads short. Recessed plate contacts are cheap and replaceable, and their slots can be resized in one place once the parts arrive.
- **Checks:**
  - cells 64.8–65.2 and contacts: 0 mm³;
  - spring force 4.6–5.2 N, 1.5 mm before the spring is fully pressed (DEFAULT sizes);
  - in a 3 g bump the contact force stays ≥ 3.9 N;
  - walls ≥ 1.6;
  - 1.86 mm to the layout's shell;
  - ≈ 26.5 g (the layout estimated 16.4 g: thicker end walls and the wire slits).
- **Alternatives considered:**
  - a bought 2 × 18650 holder (its contacts are often rated only 2–3 A);
  - a double series plate at the front (it fixes the cell pitch to the plate's spacing);
  - bevelled lower corners (−4 g, but the tabs need a flat root).
- **Status:** **Decided** (Claude, 2026-11-25). Unprotected flat-top cells only. Unverified: the contact sizes (U26) and the wire size in the slits (U27).

### D-038 — The mechanical release: pull-tab coupler pins and the screwed lid
- **Date / who:** 2026-11-26 to 2026-11-27. Ahaan chose the release type (Q21) and, after the hinged lid was dropped, the screwed lid (Q22). Claude designed the coupler (job R1, then R2b; brief `notes/briefs/2026-11-26_mechanical-release.md`, CAD `cad/coupler_v2`).
- **Decision (the release as built):**
  - **The lid** stays the 2-screw lid of D-036 (2 × M3 × 8 countersunk, a 2.0 mm hex key).
  - **Release steps:** take out the 2 lid screws, unplug the switch lead (4-pin PH), lift the lid off. Then free the couplers in the order index, ring, middle, little, thumb (`COUPLER_RELEASE_ORDER`), and lift each one out.
  - **Four couplers have a pull tab** (thumb, middle, ring, little): a steel Ø2 × 6 pin whose outer end is glued into a printed PC tab with a Ø4.5 ring. Hook the ring with a fingernail, a pen tip or a paper clip and pull it 3 mm along the pin. The pin's tip leaves the slot, both tendon loops are free, and the return cords open the finger. The pin stays in the coupler's near wall (snug), so nothing falls into the forearm.
  - **Index has no tab**: a plain flush Ø2 × 4 pin, pushed 3 mm out toward the little finger with a 1.5 mm hex key from the thumb side. Its tab would have run 1.8 mm into the lid's thumb-side screw tab.
  - **Index's key reaches its pin only from 5 mm of index travel on** (at the open stop the pin lines up with the lid screw's insert).
    - **Planned hand removal:** park index at about 7 mm of travel first (`arm`, then `goto 1 0.27`: 7 of 25.5 mm; an existing command, so the firmware does not change).
    - **Emergency release:** index works unless it is within 5 mm of open, and then the finger is nearly open anyway.
  - **Coupler v2:**
    - body 4.0 × 5.0 × 4.82 (v1: 5.29 tall), pin 2.87 above the bottom, 1.3 × 45° bevels on the bottom long edges;
    - tabbed digits: the near wall (tab side) is drilled Ø2.0 (snug), the far wall Ø2.2 (running); index: both walls Ø2.0;
    - per digit, a roll angle, a tab side and a ring end (toward the hand or the comb), all in `COUPLER_DIGITS` (ring end 0 = no tab);
    - the stack stays 12 mm.
- **Why:**
  - Ahaan preferred a release buildable now in the existing parts over a sliding drive frame or spool clutches, which wait on the motors (T0). It is several actions, not one, and he accepted that.
  - **Hinged lid considered and dropped (2026-11-27).** Job R2 built a side hinge with a magnet catch and a stop at 105°. A stop near a hinge axis multiplies the push at the lid's far edge by (edge distance ÷ stop distance): the stop sat 3.5 mm from the axis and the lid's far edge is 67 mm out, so about 2 N at the edge could break it, and no layout that fitted the bay made the stop strong enough (rule 46). Ahaan: tools are fine, go back to the screwed lid. R2's commits were reverted; the wrist end is as D-036.
  - **Ruled out:** letting the bulkhead's sheath-stop face move toward the hand. In fixed tunnels a sheath only slides along its own path, so the tendon's path length doesn't change (rule 34).
  - **A clash found on the way:** with their real shapes (4 wide × 5.29 tall), not the Ø4 round stand-ins of the wrist-end check, the index/middle and ring/little couplers overlapped at mid-travel when the fingers close together (rule 44). The lower body, the bevels and the per-digit roll fix it. The wrist end's check 3 now uses the real couplers.
- **Checks** (`cad/coupler_v2/export/bay_report.txt`; every pair of positions on a 17 × 17 grid, at the design roll and ± 10°):
  - coupler to coupler ≥ 0.68 mm at rest (index/middle); ≥ 0.94 mm while one is pulled;
  - to fixed parts ≥ 1.12 mm at rest (index to the connector board's arm); 0.47 mm while the thumb's tab is pulled (to the harness strip); index is 4.50 mm from the lid's thumb-side screw tab (the wrist end's own check: 4.52);
  - **access** to the four rings from the open top, lid off: 199 of 204 positions (4 rings × 51); the 5 failures are the ring at its open stop and the thumb at 0–3.2 mm of travel, where those fingers are nearly open anyway;
  - **index's key push-out** works from 5.0 mm of travel on, at every roll, up to full close; not at the open stop;
  - the Stage 1 rig carries coupler_v2 (tab on −X): 0 overlap, 1.0 mm to the deck and the bulkhead post.
- **Still open:**
  - **pull force:** 4–36 N plus the near wall's grip (estimate). Bench test K2 on the rig decides (U29). Index's push force is a second K2 reading (U31);
  - **roll:** the two tendons pull along one line, so tension gives no roll stiffness. Only the braid's twist holds a coupler's roll; the tab's weight tips it when the forearm is horizontal. The layout has 20–25° of room at its tightest. **Test first on the rig (Ahaan, 2026-11-27); no roll guides yet** (U30);
  - **spare travel:** the comb-side rings (middle, ring, little) cut the spare travel at full close from 4.0 to 1.4–2.6 mm (little ≈ 0.5 after stretch), unless the future comb plate gets shallow pockets behind those tabs (`export/bay_keepout.step` shows where);
  - the 1.5 mm key's leg lengths (45 / 14 mm, from memory) and whether a hand can aim the key behind the lid tab by feel (U31).
- **Alternatives considered:** a hinged lid with a magnet catch (built and dropped, above); a sliding drive frame on an over-centre lever (one action; waits on T0); spool clutches (full release; 5 clutches, waits on T0); thumb screws or a lift-off magnetic lid; a two-strand drive loop for roll stiffness (changes the spool); a pull tab on index too (needs the lid's thumb-side screw tab cut away or moved).
- **Status:** release type **chosen by Ahaan** (2026-11-26); lid back to the screwed lid (his call, 2026-11-27); coupler v2 **designed by Claude**, printable, unverified (fits DEFAULT until coupon rows F/G). Documents 1–3, the procedure, the part breakdown, the parts list and the test sheet describe it (job R3). **Unverified as a release** until T3 (do the drives hold without power?), K2 (pull and push forces) and U30 (roll).

### D-039 — The study hand: simplified teaching parts built natively in Fusion
- **Date / who:** 2026-11-30 to 2026-12-01. Ahaan asked for it (handoff `notes/handoffs/2026-11-30_simplified-hand-fusion.md`), chose the level ("fewer features only", 8–12 own timeline steps per part, bought parts kept in each design) and asked for every part plus the optional extras. Claude planned it, built it through subagents and reviewed each part.
- **Decision:**
  - The study parts are Fusion designs **built by scripts in `study/simple_hand/fusion/`** through the Fusion connector. A 6-line pasted loader imports them from disk, so the repo stays the source and every design can be rebuilt.
  - **Every value comes from `params/odin_params.py`** as a Fusion user parameter with the same name and its tag. Values that exist only in a part script become `[STUDY]` parameters with the reason.
  - Interfaces are exact (pin holes, screw holes, sockets, tendon lines, the wrist face). Everything else is simplified, and each part's study sheet lists what was dropped.
  - Odinv1 / study_hand holds 16 designs. `study_hand_assembly` has 28 joints (finger MCP/PIP, thumb swing/MCP/IP, coupler sliders). `study_vs_real` puts the real parts over it, translucent.
- **Why:** the real parts are too complex to learn from. Ahaan studies these, measures them, then models his own versions from scratch. A STEP upload has no history, and build123d can't write a Fusion timeline.
- **Checks:** every part was compared with its real STEP, and the assembly was clash-checked at open, closed, pinch, key and swing poses. The pinch gap is 0.138 mm, the same as the real hand.
- **Status:** done (commits 65df868 to the real-part test). The real-part history test (`study/real_history/`, knuckle_block_v1, matches its STEP to 0.010 mm) recommended a mirror script per part, with build123d staying the source. **Ahaan chose it for all real parts (Q24, 2026-12-01)**, as a separate job: `notes/handoffs/2026-12-01_real-part-mirrors.md`.

