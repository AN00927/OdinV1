# 11 — Materials and processes for the school's machines

_Phase 2. Written 2026-11-23, after Ahaan listed the school's equipment. Status: **D-025 accepted by Ahaan as proposed (2026-11-23).** His answers about the school's stock and machines are in §9, with the list of what is still to check at school. Labels as in `research/mechanics_materials_literature.md`: **V** = I read the number in the cited source; **S** = from a search summary or a seller's listing, likely but unchecked; **E** = my estimate, working shown. Sources are numbered in §10._

## In plain terms
Until now the design assumed an unknown printer and PLA plastic. PLA is easy to print but brittle, it slowly stretches under a steady load ("creep"), and it goes soft at about 55–60 °C. The school has much better kit: two good filament printers (one of them sealed and heated inside, which is what tougher plastics need), a resin printer and three CNC machines.

The plan in one paragraph: **print the real hand in PETG on the Bambu X1E.** PETG is about as easy to print as PLA, roughly twice as tough, creeps far less and takes more heat. **Print the parts next to the motors (spools and motor holders) in polycarbonate (PC),** the only common plastic that barely creeps when warm. **Fingertip and palm pads stay TPU.** **Keep PLA for test fixtures** where the material doesn't matter. Use the **Ultimaker S5's second nozzle for dissolvable supports** on the one test part that needs supports. Use the **Form 3 resin printer only for jigs, moulds and covers,** never for parts under steady load. **Machine aluminium only for flat plates:** the stand mount first, then the wrist plate and the motor plates once their designs stop changing. The shop teacher runs the CNC machines; the team hands over a Fusion model and a dimensioned drawing for each plate. The knuckle pins stay bought steel dowel pins.

None of this changes any part's shape yet; it changes what each part is printed in and on which machine. The school stocks PETG, PC or ASA, and TPU filament, and has aluminium plate; a few things are still to check at school (§9).

## Terms
- **FDM printing:** a nozzle lays down melted plastic filament layer by layer (both the S5 and the X1E work this way).
- **Resin printing (SLA):** a laser hardens liquid resin layer by layer (the Form 3). Very fine detail; the parts need washing in alcohol and a UV "post-cure".
- **CNC mill / router:** a machine that cuts a block or plate with a spinning cutter (an **end mill**) following a computer path. A mill is stiff and slow and cuts metal well; a router is bigger, faster and lighter, made for wood and plastic.
- **2.5D part:** a flat plate whose features (holes, pockets, outline) are all cut straight down from one side. The easiest kind of part to machine.
- **CAM / post-processor:** CAM software (Fusion 360 has it) turns a CAD part into cutter paths; the post-processor writes them in the dialect of one machine's controller.
- **Stock:** the raw material a part is cut from, e.g. a 1/4 in aluminium plate.
- **Tap:** a hardened screw-shaped cutter that cuts threads into a drilled hole.
- **Layer adhesion / Z strength:** how well printed layers stick to each other. Printed parts are weakest when pulled across their layers.
- **Creep:** slow, permanent stretching under a steady load. It speeds up sharply as a plastic warms toward its softening point.
- **HDT (heat deflection temperature):** the temperature at which a standard bar bends a set amount under a set load (here 0.45 MPa). A practical "starts to go soft" number.
- **Hygroscopic:** soaks up water from the air. Wet filament prints badly; it gets dried in an oven or dryer first.
- **Dual extrusion:** two nozzles in one print head, so a part can be printed with a second material, usually a support.
- **AMS:** Bambu's optional automatic material system; it feeds up to four spools into the X1E's single nozzle, swapping between them during a print.
- **Brim:** a thin skirt of plastic printed round a part's first layer to stop its corners lifting. **Infill / gyroid:** the inside of a printed part is a lattice (gyroid is one pattern); 40 % infill means 40 % of the inside is plastic. **PEI plate:** the X1E's removable, coated build plate.
- **Soluble / breakaway support:** temporary scaffolding printed in a second material that dissolves in water (PVA) or snaps off cleanly (Breakaway).
- **PLA, PETG, ASA, ABS, PC, nylon (PA), TPU:** the common filament plastics. TPU is rubbery; the rest are rigid. ASA is a weather-resistant cousin of ABS.
- **Shore 95A:** a hardness scale for rubbery materials; 95A is firm, like a shoe heel.

## 1. The machines

| Machine | What it is | Size it can make | Good at | Limits | Use in Odin |
|---|---|---|---|---|---|
| **Bambu Lab X1E** | FDM, enclosed, **heated chamber up to 60 °C**, HEPA + carbon filter, direct-drive extruder, hardened-steel 0.4 mm nozzle (0.2/0.6/0.8 optional), 320 °C hot end, bed 120 °C on 110 V, **1.75 mm filament** [2] V | 256 × 256 × 256 mm [2] V | Fast, accurate, self-calibrating; prints PETG, ABS, ASA and PC properly because the chamber is warm and the fumes are filtered. Bambu rates PLA/PETG/TPU/PVA "optimal" and ABS/ASA/PC/PA "superior" on it [2] V | One nozzle: a second material (supports) needs the optional AMS feeder and wastes filament on each swap | **Main machine for every real part** |
| **Ultimaker S5** | FDM, **dual extrusion** with swappable print cores (AA for build materials, BB for PVA/Breakaway), **2.85 mm filament**, nozzles 0.25/0.4/0.6/0.8, 180–280 °C, glass bed 20–140 °C [1] V | **330 × 240 × 300 mm, also in dual extrusion** [1] V | Clean soluble or breakaway supports; the largest build volume; officially supports PLA, Tough PLA, ABS, nylon, CPE, PC, PP, TPU 95A, PVA, Breakaway [1] V | Slower; its filament is a different diameter from the X1E's, so the school needs separate stock | **Parts that need supports; parts longer than 256 mm** |
| **Formlabs Form 3** | Resin (SLA) | 145 × 145 × 185 mm; layers 25–300 µm [3] S | Very fine detail, smooth surfaces, accurate small holes | Most resins are brittle, creep under steady load and age in sunlight; washing and post-cure needed; costs roughly 5–15× more per part than PETG (§4) | **Jigs, moulds, covers, fit tests only** |
| **Intelitek BenchMill 6000** | Small CNC mill that cuts metal | Travel 260 × 152 × 180 mm, table 400 × 145 mm, spindle 100–5000 rpm, tools up to Ø10 mm, ±0.038 mm positioning [4] S. Older units list a 1/3 hp motor [4] S | Accurate small aluminium plates held in a vise | Low top speed and (older units) little power: light cuts, slow | **Small aluminium plates** (stand, wrist and motor plates) |
| **ShopSabre 23** | CNC router; Ahaan says its spindle runs slow enough for aluminium | ≈ 25 × 36 in cutting area, ≈ 5 in gantry clearance (launch article; some units 30 × 40 in) [5] S | Larger plates; fast in wood and plastic | A router frame flexes more than a mill: shallow aluminium cuts, good workholding | Aluminium plates too big for the BenchMill (none so far); a second option for the plates above |
| **ShopSabre RC8** | Large CNC router for wood | ≈ 51 × 97 in (a 5 × 10 ft class machine) [6] S | Sheet goods | Not for metal | **The wooden stand base** and any display board or carry case |

The build volumes in the brief (S5 330 × 240 × 300, X1E 256 × 256 × 256, Form 3 145 × 145 × 185 mm) are confirmed from the makers' spec sheets; they have not been measured on the school's own machines. Nothing in the hand is near these limits; the forearm (≈ 230 mm long) fits both FDM printers standing on end.

## 2. What the parts have to survive (E unless stated)

| Part family | Steady load? | Heat | Key number |
|---|---|---|---|
| Finger and thumb links, palm, thumb carrier | Yes, while holding (15–25 N tendon pull for a 0.5 kg bottle, `01`) | Room or body temperature | Pin bearing stress < 5 MPa by design (rule 3) |
| Drive spools | Yes | Sit on the motor shaft, next to the warm gearbox | **Cord pressure on the core p = T ÷ (r × w):** 20 N on the 3.27 mm core with the braid flattened to 0.8 mm gives ≈ 8 MPa; 40 N on the 2.77 mm core with a round 0.47 mm braid gives ≈ 31 MPa. **The highest steady stress on any plastic part in the design** |
| Motor holders (drive module) | Light | **Touch the motors** | Holding at ≤ 25 % of stall (≈ 0.17 A, winding ≈ 9 Ω) makes ≈ 0.26 W per motor; repeated grips at 0.4–0.67 A make 1.4–4 W in bursts. T11 allows motors up to 70 °C, so a part touching a motor can reach 50–70 °C |
| Wrist plate | Yes | Room | Each 2 × 4 mm sheath end presses on ≈ 9.4 mm²: 40 N gives ≈ 4.2 MPa, 20 N ≈ 2.1 MPa. Close to the 5 MPa limit at peak |
| Stand plate | Yes, all the time | Room | Arm ≈ 0.6 kg with its centre ≈ 0.2 m out, plus a 0.5 kg bottle ≈ 0.35 m out: ≈ 3 N·m at the mount when the arm is horizontal |
| Forearm shell | Light | Warm near the drives | Bending stress in a Ø75 mm, 2.5 mm tube at 3 N·m ≈ 0.25 MPa: tiny |
| Pads | Squeezed, not structural | Room | Grip friction matters, not strength |

## 3. Filament plastics compared (FDM)

### 3.1 Data-sheet properties (maker's lab: solid bars, 100 % infill, best case)

| | PLA (Bambu PLA Basic) [7] | PETG (Bambu PETG Basic) [8] | ABS (Bambu) [9] | ASA (Bambu) [10] | PC (Bambu) [11] | TPU 95A (Bambu) [12] |
|---|---|---|---|---|---|---|
| Density, g/cm³ | 1.24 V | 1.25 V | 1.05 V | 1.05 V | ≈ 1.2 (typical, not from the sheet) | 1.20 V |
| HDT at 0.45 MPa | **57 °C** V | **69 °C** V | 87 °C V | **100 °C** V | not found; PC is usually > 110 °C (unchecked) | n/a |
| Tensile strength along / across layers, MPa | 39 / 35 V | 48 / 39 V | 41 / 32 V | 52 / 35 V | 62 / 56 S | 29.6 / 23.2 V |
| Across ÷ along | 0.90 | 0.81 | 0.78 | 0.67 | 0.90 | 0.78 |
| Stiffness (Young's modulus along layers), MPa | 2680 V | 1460 V | 3800 V (looks inconsistent with its 1880 MPa bending modulus) | 2450 V | n/a | 9.2 V |
| Impact, unnotched / notched / across layers, kJ/m² | 26.6 / 7.9 / 13.8 V | **52.7 / 21.6 / 13.6** V | 39.3 / 21.5 / 7.4 V | 41.0 / 19.6 / 4.9 V | n/a | 125 / – / 89 V |
| Drying before printing | – | 65 °C, 8 h V | 80 °C, 8 h V | 80 °C, 8 h V | per sheet | 70 °C, 8 h V |
| Chamber | – | 35–50 °C V | 45–60 °C V | 45–60 °C V | heated | 25–45 °C V |

How to read it:
- **Layer adhesion.** These across-layer numbers come from solid, annealed lab bars. Other tests found PLA much weaker across layers (73 % and even 9 % of the along-layer strength; literature file takeaway 6). So keep designing with **across = 30–50 % of along** (rule 17) for every material until our own bars are tested. Relative to each other, PETG keeps its layers together well, and ASA and ABS worst (ASA's across-layer impact strength is a third of PETG's).
- **Toughness.** PETG absorbs about twice the impact energy of PLA, and almost three times with a notch [7][8] V. That matters for fingers that get knocked, and for lugs that get a steel pin pressed through them.
- **Heat.** PLA starts to soften at 57 °C, PETG at 69 °C, ASA at 100 °C.

### 3.2 Creep (the deciding property for parts under steady load)
One study tested six printed plastics the same way (UltiMaker filaments, 0.4 mm nozzle, 0.2 mm layers, standard Type IV bars, 3 h under load) [13] V, read off its graphs (±10 %). Stretch after 3 h, in µm (the bars' working length is about 25–33 mm):

| Material | 25 °C, 10 MPa | 25 °C, 20 MPa | 40 °C, 10 MPa | 40 °C, 20 MPa | 60 °C, 10 MPa | 60 °C, 20 MPa |
|---|---|---|---|---|---|---|
| PLA | 70 | 290 | 130 | 1830 | **broke** after ≈ 25 min | **broke** in ≈ 1–2 min |
| Tough PLA | 34 | 128 | 85 | 425 | **broke** in ≈ 8 min | **broke** in ≈ 1 min |
| ABS | 27 | 118 | 63 | 260 | 590 | **broke** in ≈ 3 min |
| CPE (UltiMaker's PETG-family copolyester) | **11** | **85** | **60** | **255** | 450 | broke after ≈ 33 min |
| **PC** | **3** | **12** | **18** | **25** | **95** | **205, no damage** |
| Nylon | 1200 | 3300 | 2250 | 6000 | 2950 | > 8000 (off the gauge), no break |

What it means for Odin:
- **PETG-type plastic creeps 2–7× less than PLA in every condition tested** (6× at 25 °C and 10 MPa, 7× at 40 °C and 20 MPa), and lasted ≈ 20× longer before breaking at 60 °C and 20 MPa. The tested material was UltiMaker CPE, which is a copolyester close to PETG but not the same product, so treat the PETG figures as likely, not proven (S); our own hanging-weight test settles it (§8).
- **PC barely creeps even at 60 °C and 20 MPa.** It's the right plastic for the spool cores (8–31 MPa, warm) and for anything touching a motor.
- **Nylon is tough but creeps 40–100× more than CPE at room temperature.** It's wrong for any part under steady load (spool, hook, pin lug), despite its reputation for wear parts.
- ABS behaves like PETG at 25–40 °C but broke fastest of the "heat-resistant" plastics at 60 °C and 20 MPa. ASA wasn't tested; it's chemically close to ABS (S).

### 3.3 Verdict per plastic

| Plastic | Strength | Layer adhesion | Creep | Heat | Printability (X1E / S5) | Cost (E) | Verdict |
|---|---|---|---|---|---|---|---|
| **PLA** | Good, stiffest | Good in lab bars, poor in real parts | Worst of the rigid ones | 57 °C | Easiest, most accurate | ≈ $15–25/kg | **Fixtures and shape checks only** |
| Tough PLA | Similar, tougher | Good | 2× better than PLA | Same as PLA | Easy; the S5 ships with a spool [1] V | ≈ $25–35/kg | Fallback if PETG isn't available |
| **PETG** | Good | Very good | Good | 69 °C | Easy on both. Strings a little; glue stick on the X1E's smooth PEI plate as a release layer [8] V | ≈ $15–25/kg | **Baseline for the hand** |
| ASA / ABS | Good | Weakest across layers | Like PETG to 40 °C | 87–100 °C | Needs the X1E's warm chamber and filter; warps on big flat parts | ≈ $20–30/kg | Hot-zone fallback if there's no PC; light (1.05 g/cm³) |
| **PC** | Strongest | Very good (S) | **By far the best** | Highest | X1E only in practice (hot nozzle, warm chamber); warps on big flat parts; hygroscopic | ≈ $25–40/kg | **Spools and motor holders** |
| Nylon | Tough | Good | **Worst** | Good | Must be bone dry; warps | ≈ $30–50/kg | **Not used** |
| **TPU 95A** | Rubbery | Good along layers, weak across | Relaxes 20–40 % when held bent (literature takeaway 4) | – | Prints slowly (< 80 mm/s [12] V); on the X1E feed it from the external spool, not the AMS (S); the S5 supports TPU 95A [1] V | ≈ $25–40/kg | **Pads** |

Carbon-fibre filaments are off the table (no carbon fibre at school). Glass-filled grades (PETG-GF, PA6-GF) would be allowed only if the school says glass fibre is fine; they aren't needed.

## 4. The resin printer (Form 3)
**Strengths:** 25–300 µm layers and a fine laser spot, so small holes, keys and thin walls come out sharp and smooth; parts are nearly equally strong in every direction (S).

**Limits:**
- **Brittle:** standard resins (Grey, Clear, White) snap rather than bend (S). The toughest common option, Tough 2000, reaches 46 MPa and 48 % elongation after post-cure, notched impact 40 J/m (V1 data sheet) [15] S; the newer V2 softens at 57 °C under 1.8 MPa [15] S.
- **Creep and heat:** resins are cross-linked plastics with low softening points (most 40–70 °C) (S). They slowly deform under a steady load, more so when warm.
- **UV ageing:** sunlight keeps curing the surface, so parts yellow and get more brittle over months (S).
- **Process:** wash in alcohol (IPA), then UV post-cure. Without post-cure Tough 2000 reaches only 29 of its 46 MPa [15] S. Gloves are needed (uncured resin irritates skin), and the room needs ventilation.
- **Cost:** retail ≈ $79–229 per litre depending on the resin [16] S. A 5 cm³ part with supports uses ≈ 7–8 mL, ≈ $0.6–1.8 plus alcohol and tank wear, against ≈ $0.10–0.15 in PETG (E).
- **Cartridges:** the Form 3 takes Form 2/3 resin cartridges; Form 4 cartridges are a different design (S: check the label before buying).

| Use | Resin? | Why |
|---|---|---|
| Drill guides and assembly jigs (e.g. a block that holds a link square while its pin holes are drilled) | **Yes**, Grey or Tough | Accurate, light loads |
| Moulds for cast silicone pads, if TPU pads don't grip well enough | **Yes** | Smooth mould faces; silicone pads (Shore 20–30A) grip better than TPU 95A (E) |
| Cosmetic covers, nail caps, the mode-switch guard ring | **Yes** | Fine detail, no steady load |
| A one-off precision fit test, e.g. the thumb socket key | Possible | Removes print error from the test; the real part stays FDM |
| Joints, spools, tendon hooks, the thumb carrier, anything warm or in sunlight | **No** | Brittle, creeps, ages |
| Tendon guides (e.g. Durable resin) | **No** | PTFE liners and steel pins already do this better (rule 11) |

## 5. Machined aluminium

### 5.1 Which parts are worth machining

| Part | Machine it? | Why | How |
|---|---|---|---|
| **Stand plate** (elbow-end mount; study 10 §9 sizes it at 60 × 50 × 6 mm) | **Yes, first** | Carries the whole arm's moment all the time (≈ 3 N·m, §2; study 10 gets 2.8 N·m). A thick printed cap with a captured nut can do it, but aluminium can't creep or droop, gives a real tapped 1/4"-20 tripod thread, and is the simplest possible first machining job | 6061-T6, 1/4 in (6.35 mm) plate; outline, 4 screw holes to the forearm end cap, tapped 1/4"-20 centre hole. BenchMill 6000 (fits easily) or ShopSabre 23, machined by the shop teacher (§5.3) |
| **Wrist plate** | **Later** (Stage 3) | Steady sheath-end loads near the 5 MPa limit (§2), tapped M3 threads for the hand mount and tension adjusters. Its layout will change several times first | Print v0 in PETG with heat-set inserts; machine 1/8–3/16 in 6061 once frozen |
| **Motor face plates and bearing plates** of the drive cartridge (study 10 §7) | **Later** (after T0, and after a printed version has passed the Stage 2 fit checks) | Hold the gearbox faces and 683ZZ bearings exactly in line, spread motor heat, and take the M1.6 screw load that study 10 puts at ≈ 3.9 MPa next to the gearbox | ≈ 3 mm (1/8 in) 6061; Ø5.2 boss holes, Ø1.8 screw holes, bearing bores; drilling and an outline only. BenchMill 6000 or ShopSabre 23 |
| Spools | **No** (on these machines) | A spool is round and needs a **lathe**. If the school has one, a turned aluminium or brass spool with an M2/M3 set screw on the shaft flat is the long-term fix | Print in PC; inspect for grooves after T5 |
| Knuckle lugs and forks | **No** | 3-D shapes, small features, several setups; printed PETG lugs already stay under 5 MPa. If holes wear oval, press in thin brass sleeves (bought tube), no machining | Print |
| Knuckle pins | **No** | Ground dowel pins are cheap and better than anything a mill could make | Buy (§6) |

### 5.2 Tooling and time, honestly (E unless stated)
The shop teacher chooses the tools, settings and cutter paths (§5.3). This section is background, so the team designs parts the shop can make.
- **CAM:** Fusion 360's Manufacture workspace makes the cutter paths. Each machine needs its own post-processor; ShopSabre routers are commonly sold with WinCNC controllers [6] S; the BenchMill runs Intelitek's own control software (not checked).
- **Cutters:** 1/8 in and 1/4 in carbide end mills made for aluminium (2-flute or single-flute), a centre drill, tap drills (2.5 mm for M3, 3.3 mm for M4, #7 ≈ 5.1 mm for 1/4"-20, standard sizes), M3, M4 and 1/4"-20 taps with a tap handle. Which of these the shop has is still to check (§9). Cutting lubricant or an air blast to stop chips welding to the cutter.
- **Workholding:** a machine vise on the BenchMill; on the ShopSabre, screw the plate to the spoilboard outside the part, or leave tabs.
- **Speed:** the BenchMill tops out at 5000 rpm [4] S, so cuts are light and slow; a router frame flexes, so cuts are shallow there too. Plan on the shop's own aluminium settings; don't trust generic feeds.
- **Time:** the teacher's first plate may need a test cut in wood or plastic first. After that a simple plate is ≈ 30–60 min of machining plus deburring and hand tapping. Plan for the teacher's lead time, not just the machining time.
- **Design rules for machined plates** (rule 19f): 2.5D only; inside corners at least the cutter radius (1.6 mm for a 1/8 in end mill); no walls thinner than ≈ 1.5 mm; thickness = the stock on hand. US stock is imperial (1/8, 3/16, 1/4 in = 3.175, 4.763, 6.35 mm); online metric plate is 3/4/5/6 mm. Caliper it.
- **Safety:** the shop teacher's rules apply to anyone in the shop: eye protection, no gloves near the spindle, chips are sharp. A machine is never left running unattended.

### 5.3 Who machines, and what the team hands over
**The shop teacher machines our files; the team does not run the CNC machines** (Ahaan, 2026-11-23). The teacher makes the cutter paths (CAM) and runs the machine, so the team's job is a part that is easy to machine (rule 19f) and a clear, complete hand-over. For **each machined part** the team gives the teacher:
1. **A Fusion model** of the part: a Fusion design in the Odinv1 project, built from the part's build123d script and `params/` (the STEP export goes with it).
2. **A dimensioned drawing** (PDF, plus a printed copy) that states:
   - **material and alloy** (6061-T6 unless the school's stock is different) and **stock thickness** (the calipered plate, `AL_STOCK_T`);
   - **outline size** and every **inside-corner radius** (≥ 1.6 mm, `CNC_MIN_INSIDE_R`);
   - **every hole:** position, diameter, through or blind, and whether it is a clearance hole or **tapped**. Tapped holes give the **thread** (M3, M4 or 1/4"-20) and the tap-drill size (2.5 mm for M3, 3.3 mm for M4, #7 ≈ 5.1 mm for 1/4"-20);
   - **pockets** with their depths, and the **tolerances** that matter (e.g. bearing bores), with everything else at the shop's normal tolerance;
   - edges deburred (sharp burrs filed off), the **quantity**, and the part name and date.
3. **Questions to settle with the teacher before the first part:** the file type they want (Fusion design, STEP, or a DXF, a flat 2D outline file), how much lead time they need, and whether the team may watch or help with deburring and hand tapping.

## 6. Recommendation per part family

| Part family | Machine | Material | Orientation / process | Why |
|---|---|---|---|---|
| **Finger and thumb links** (`cad/finger_v1`) | X1E | **PETG** | On their backs, no supports, as exported; 0.2 mm layers, 4 walls, 40 % gyroid infill; drill the pin holes after printing | 2× the toughness, 2–7× less creep and 12 °C more heat margin than PLA; pressed pins don't crack the lugs. The support-free shapes don't change |
| **Palm** (Phase 2) | X1E | **PETG** | Designed support-free (rule 18a), printed back down. If one feature truly can't be, S5 with PETG + Breakaway | Same as the links; one material for the whole hand |
| **Thumb carrier** | X1E | **PETG** | Peg down with a brim (the rig's carriers already print this way) | Same. The real carrier's click-stop seat may later need a steel or brass insert if the detent ball wears it |
| **Knuckle pins** | Bought | **Steel dowel pins** Ø3 (hardened and ground, or 304 stainless) | Caliper on arrival (T0); drill holes to suit | Unchanged (D-014) |
| **Drive spools** (`cad/drive_v0`) | X1E | **PC** (ASA if no PC; PETG only for short tests) | Upright, hub end down, as exported; 0.12–0.16 mm layers for a clean cone and D-bore; 100 % infill (they're tiny) | 8–31 MPa of cord pressure next to a warm gearbox; PC is the only plastic that barely creeps there [13] V. A metal spool needs a lathe |
| **Motor holders / drive block / drive cartridge** | X1E | **PC** (ASA if no PC) | Flat on the bed, brim on (PC warps); 4 walls, 40 % infill | Touch motors that may reach 50–70 °C; PETG (HDT 69 °C) is too close. Later aluminium face and bearing plates (§5, study 10 §7) |
| **Forearm shell** (layout and print poses by study 10) | X1E or S5 (each 230 mm half fits either) | **PETG** (ASA if T11 shows > 50 °C near the drives; ASA is also 16 % lighter) | Test-print one half standing on end first (Ahaan, 2026-11-23); flat, outer face down with 45° chamfers, is the fallback. Both are support-free, and on end is fine because the shell stress is only ≈ 0.25 MPa (§2) | Light load, mild heat, big part: PETG prints big parts without warping |
| **Wrist plate** | X1E now; BenchMill later | **PETG** v0 with heat-set inserts; **6061 aluminium** once frozen | Flat on the bed | Sheath-end stress near 5 MPa and tapped threads |
| **Stand plate** | BenchMill 6000 (or ShopSabre 23), machined by the shop teacher | **6061-T6 aluminium**, 1/4 in (alloy and thickness of the school's stock still to check) | 2.5D plate, tapped 1/4"-20; Fusion model + dimensioned drawing (§5.3) | Constant load; easiest first CNC part |
| **Stand base** | ShopSabre RC8 | Plywood or MDF | Routed sheet | Big, cheap, no precision |
| **Fingertip and palm pads** | X1E (direct drive, external spool) or S5 | **TPU 95A** | Pad face up, slow, 100 % infill for a firm feel or 3 walls + 20 % gyroid for softer; glued over the touch sensor (flexible CA or contact cement) | Unchanged. If grip is poor in T7/T8, cast silicone pads in Form 3 moulds |
| **Return cords** | Bought | Round elastic cord | No printing | Unchanged (D-014). No PLA, PETG or nylon living hinges: they fail after 163–857 folds (literature takeaway 3) |
| **Flexures** | – | None in the design | If one is ever needed: TPU, printed flat, bending along its layers | Literature takeaways 2–5 |
| **Clearance coupon** | X1E | **PETG** first, then once in **PC** | Flat, as exported | Clearances depend on machine and material (rule 16a) |
| **Finger test base** | X1E | PETG (same plate as the links) | As exported | Printed together with the finger |
| **Thumb rig palm block** | **S5** | **PLA (or Tough PLA) + PVA supports** | Back down; PVA under the knuckle forks and cut-outs, dissolved in water. Fallback: tree supports from the build plate in one material on either printer | Geometry test, so PLA is fine; PVA leaves clean forks with nothing to pick out. The S5 ships with Tough PLA and PVA in the box [1] V |
| **Thumb rig carriers and links** | X1E | PETG | As exported | Same parts as the real thumb |
| **Shape checks, jigs** | Any | PLA (FDM) or resin | – | Material doesn't matter |

**In short: four materials.** PETG (hand), PC (drive), TPU 95A (pads), PLA (fixtures), plus PVA for the S5 and 6061 plate for two or three CNC parts.

## 7. Print settings baseline

| | X1E + PETG | X1E + PC | X1E + TPU 95A | S5 (PLA + PVA, or PETG + Breakaway) |
|---|---|---|---|---|
| Nozzle | 0.4 mm hardened steel (standard) | same | same | AA 0.4 (build) + BB 0.4 (support) |
| Layer | 0.2 mm (0.12–0.16 for small precise parts) | 0.12–0.2 mm | 0.2 mm | 0.2 mm |
| Walls / infill | 4 walls, 40 % gyroid (links); 3 walls, 20 % (coupon) | 4 walls; spools 100 % | see §6 | 4 walls, 30 % |
| Temperatures | Nozzle 240–270, bed 65–75 °C [8] V | Bambu's PC profile | Nozzle 220–240, bed 30–35 °C [12] V | Cura's UltiMaker profiles |
| Plate | Glue stick on the smooth PEI plate (or textured PEI) [8] V | Glue, brim | Glue [12] V | Glass plate; adhesion as Cura's profile asks |
| Chamber | Door closed is fine (35–50 °C) [8] V | Door closed, chamber heated | 25–45 °C [12] V | No heated chamber |
| Drying | 65 °C, 8 h if the spool has been open [8] V | Dry first (very hygroscopic) | 70 °C, 8 h [12] V | Keep PVA sealed with desiccant |
| Slicer | Bambu Studio; **don't scale; X-Y hole and contour compensation at 0**; write down the elephant-foot setting | same | same | Cura; horizontal expansion 0 |

`params/` holds `NOZZLE = 0.4`, `LAYER = 0.2` and `CLEAR_FOR = ("X1E", "PETG")`: the clearances are re-measured on that pair.

## 8. Tests this adds or changes
- **T1 (coupon):** print on the X1E in PETG first; then once in PC for the spools and drive block. Results go into `research/print-tolerances.md`, one section per printer + material. A PLA coupon is only needed if a fit-critical part is printed in PLA.
- **Creep check (new, cheap):** hang 2 kg from a printed PETG and a PLA strip (same shape, ≈ 10 MPa) for a week at room temperature; measure the stretch with calipers. Confirms §3.2 for our filament.
- **Layer-strength bars (U5 of the literature file):** print three bars flat and three upright in PETG; break them with a luggage scale and lever.
- **T5:** after 1,000 and 10,000 cycles, look at the spool core for grooves and check the D-bore for play.
- **T11 (heat):** with D-025 accepted, the pass line is "PETG parts < 50 °C; PC/ASA parts touching motors < 70 °C; motors < 70 °C" (study 09). The firmware's motor-area thermistor limit stays at ≈ 45 °C (`07`) until T11 has measured the real temperatures; then it may rise to ≈ 55 °C.

## 9. Ahaan's answers, and what is still to check (2026-11-23)
**Decided:**
1. **D-025 is accepted as proposed.** It replaces D-004 ("PLA and TPU only"): PETG on the X1E for the hand, PC for the spools and the drive frame, a 6061 stand plate, TPU 95A pads, PLA for fixtures, and the Form 3 for jigs and moulds only.
2. **Also accepted:** the thumb rig's palm block printed on the S5 in PLA + PVA; TPU pads printed on the X1E; the stand plate machined first, and the other plates once their printed layouts are proven.
3. **CNC:** the shop teacher machines the team's files. The team hands over a Fusion model and a dimensioned drawing for each machined part (§5.3).

**School stock:**
- **Filament:** the school has **PETG, PC or ASA, and TPU**.
- **Aluminium:** the school has aluminium plate, but its alloy and thicknesses are not known yet.

**Fumes:** Ahaan thinks printing PC and ASA is fine on the enclosed, filtered printers. Confirm with the teacher before the first PC print.

**Still to check at school** (one list; also `notes/OPEN_QUESTIONS.md` Q13):
1. The aluminium's alloy (6061 assumed) and plate thicknesses (calipered, for `AL_STOCK_T`).
2. The TPU filament's diameter (the X1E needs 1.75 mm).
3. Which Form 3 resins are in stock, and whether there is a Form Wash and Form Cure.
4. End mills, and taps for 1/4"-20, M3 and M4.
5. Whether there is a lathe (for metal spools later).
6. Whether the X1E has an AMS.
7. The school's rule on PC/ASA fumes.
8. Worth a look at the same time: PLA and PVA in 2.85 mm for the S5 (the palm block needs both; the S5 normally ships with PVA).

## 10. Sources
1. UltiMaker S5 specification sheet v1.03. https://cdn.shopify.com/s/files/1/0603/6609/files/Ultimaker_S5_specification_sheet_v1.03.pdf (V)
2. Bambu Lab X1E technical specification (reseller copy of Bambu's sheet) https://3dprintergear.com.au/assets/brochures/BL_X1E.pdf (V); MIT TJR Lab equipment page https://tjr-lab.mit.edu/hardware-assembly/fabrication/equipment-bambu-labs-x1e/ (V)
3. Formlabs Form 3 brochure (HKUST copy), via search summary. https://mdmf.hkust.edu.hk/sites/mdmf1.prod01.ust.hk/files/Form%203%20Brochure%20-%20Formlabs.pdf (S)
4. Intelitek BenchMill detailed specifications (UNA copy), via search summary https://una.edu/engineering-industrial-professions/docs/Detailed%20Specifications%20-%20BenchMill%20CNC.pdf (S); used-machine listing, BenchMill 6000, 1/3 hp, 5000 rpm https://surplusrecord.com/listing/intelitek-benchmill-6000-5-7-x16-table-10-24-long-travel-6-cross-travel-1-3-hp-5000-rpm-530844 (S)
5. Woodshop News, ShopSabre 23 launch https://www.woodshopnews.com/news/industrial-cnc-router-meets-table-top-market (S); used listing https://surplusrecord.com/listing/shop-sabre-23-cnc-router-51-x-36-x-8-table-1103037/ (S)
6. ShopSabre RC8 dealer listings, e.g. https://surplusrecord.com/listing/shopsabre-rc8-cnc-router-5-x10-vacuum-table-97-x-51-y-9-z-3-25-hp-1500-ipm-wincnc-control-vcarve-pro-2020-1117187/ (S)
7. Bambu PLA Basic technical data sheet. https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf (V)
8. Bambu PETG Basic technical data sheet V2.0 (Additive-X copy). https://www.additive-x.com/shop/mpattachments/file/viewonline/id/580/product_id/2330 (V)
9. Bambu ABS technical data sheet V2.0 (Additive-X copy). https://www.additive-x.com/shop/mpattachments/file/viewonline/id/566/product_id/2315 (V)
10. Bambu ASA technical data sheet V2.0 (Additive-X copy). https://www.additive-x.com/shop/mpattachments/file/viewonline/id/612/product_id/2399 (V)
11. Bambu PC technical data sheet V2.0, tensile values via search summary only (S)
12. Bambu TPU 95A technical data sheet V3.0. https://cdn.shopify.com/s/files/1/0645/5876/0155/files/Bambu_TPU_95A_Technical_Data_Sheet.pdf (V)
13. Dogan, "Short-term creep behaviour of different polymers used in additive manufacturing under different thermal and loading conditions", Strojniški vestnik 68(7-8):451–460, 2022, doi:10.5545/sv-jme.2022.191 (literature file [18]; now read in full: PLA, Tough PLA, ABS, CPE, PC, nylon). (V, graphs)
14. UltiMaker support pages on PVA and Breakaway compatibility, via search summary https://support.ultimaker.com/articles/Knowledge/1667410778895 (S)
15. Formlabs Tough 2000 data sheets (V1 2020, V2), via search summary https://www.protolabs.com/media/cmbndoxz/formlabs-tough-2000.pdf (S)
16. Formlabs resin retail prices (MatterHackers listings), via search summary https://www.matterhackers.com/store/c/formlabs (S)
17. `research/mechanics_materials_literature.md`: PLA and TPU data, inserts, living-hinge fatigue (takeaways 2–9).
