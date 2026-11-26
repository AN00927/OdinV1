# 08 — Costed parts list

_Phase 1.8. Written 2026-11-21. Status: **draft for the checkpoint; Ahaan confirms the listings and real prices.** Single source: `research/calcs/bom.py`. Order spreadsheet (with formulas and Ordered/Arrived/Measured columns): `docs/Odin_Pro_V1_Parts_List.xlsx`. Regenerate both with `uv run --no-project --python 3.12 --with openpyxl python research/calcs/bom.py --xlsx --md`._

## In plain terms
Everything for the first working hand costs roughly **$250–480, most likely around $365**. The range is wide because AliExpress prices couldn't be checked automatically, and shipping or import tax may apply. The middle of the range sits just above the $350 cap, so the real cart total decides whether we fit, and the money-saving steps below may be needed. We buy the cheaper version of two parts first: the muscle sensors and the motor driver boards. We test them in the first weeks, and buy the better versions from US shops (about a week's delivery) only if the cheap ones fail. Motors come from China and take weeks, so we buy extras of those now.

## Purchase rule
**Buy quality (and spares) where an upgrade would be slow; buy cheap where a fast upgrade exists, and let a test decide.**
- AliExpress takes 2–4 weeks, longer around Chinese New Year (6 Feb 2027). So the first order includes spares and both motor gearings.
- US vendors (SparkFun, Pololu, battery specialists) ship in about a week. So the premium muscle sensors and drivers are bought only if tests T6 / T5 fail.

## Totals (USD, before tax; "E" lines are estimates)
| Configuration | Range | Mid |
|---|---|---|
| **Base order** (everything needed for stages 0–3) | $253 – $481 | ≈ $367 |
| Base + genuine MyoWare 2 upgrade (if T6 fails) | $344 – $576 | ≈ $460 |
| Base + both upgrades (also DRV8876 if T5 fails) | $395 – $632 | ≈ $514 |
| Optional, only if the school lacks them (tools, 2-bay cell charger, brass tube, bus-servo hedge, aluminium plate, taps) | $72 – $148 | — |
| Printing material, only if the school stocks none (PETG, PC, TPU 95A, PVA; outside the budget, D-002; study 11) | $85 – $185 | — |

Base order by supplier and timing:
| Order | When | Range |
|---|---|---|
| AliExpress first order (stages 0–2) | **Now (early Dec 2026)** | $208 – $397 |
| AliExpress, stage 3 items (BMS, fuse, XT30, LiPo bag, thermistors, cradle contacts, GX12 pair, USB-C extension) | Same order (cheap) or January | $19 – $40 |
| Battery cells, US specialist (ground shipping) | February, for Stage 3 | $26 – $44 |

**What this means for the budget:** the middle of the base order is about $367, so it fits under $350 only if prices land in the lower half of the ranges or the school supplies some of the "skip if the school has it" items (see the next section). The upgrades only fit if the real cart comes in near the low end. **The real cart total decides it**, so building the cart is the first checkpoint task.

## Ways to save if the cart is high (in order of least harm)
1. Use school stock: wire, heat-shrink, resistor/capacitor kits, screws, tools (−$25 to −$50).
2. A 2S LiPo pouch from an AliExpress brand store instead of US 18650 cells (−$15 to −$25), if the school's battery rules allow it (`06` §4).
3. 9 motors instead of 10 (5 × 1:150 + 4 × 1:250) (−$5 to −$8).
4. Fingertip pads on thumb, index and middle only (−$5 to −$12).
5. Drop the spare ESP32 (−$6 to −$9). Not recommended: it's the cheapest insurance in the list.

## Full list
| Category | Item | Qty | Unit $ | Line $ | Supplier | Stage | Plan | Conf. | Note |
|---|---|---|---|---|---|---|---|---|---|
| Actuation | N20 metal-gear motor + Hall encoder, 6 V, ≈ 1:150 ("6V 100RPM") | 5 | 4.50–8.00 | 22–40 | AliExpress | 1 | base | E | Option A (speed) for study 01. 6 V winding only. All from ONE listing. Caliper + test on arrival (T0, T2). |
| Actuation | N20 metal-gear motor + Hall encoder, 6 V, ≈ 1:250 ("6V 60RPM") | 5 | 4.50–8.00 | 22–40 | AliExpress | 1 | base | E | Option B (force margin). Stage 1 picks A or B; the other set becomes spares and strip-test units. |
| Actuation | Feetech SCS2332 micro serial-bus servo (hedge test unit) | 1 | 12.00–20.00 | 12–20 | AliExpress / Feetech store | 1 | opt | E | Optional side-by-side test on the finger rig; needs a bus adapter. Informs a palm-drive V2. |
| Electronics | ESP32-S3-DevKitC-1 clone, N8R2 or N8 variant (NOT N16R8) | 2 | 6.00–9.00 | 12–18 | AliExpress | 1 | base | E | 1 spare. Check the module label on arrival (N8R2/N8). |
| Electronics | Pololu DRV8876 single brushed DC motor driver carrier (#4036) | 5 | 8.15 | 41 | Pololu | 1 | drv_up | V | Upgrade: current-sense output + adjustable hardware current limit. A spare DRV8833 covers a failure. |
| Electronics | Pololu Mini Pushbutton Power Switch LV (#2808) | 1 | 4.95 | 5 | Pololu | 3 | drv_up | V | Add to the Pololu order if the driver upgrade happens (verified OFF pin). |
| Electronics | Pololu order shipping (US) | 1 | 5.00–10.00 | 5–10 | Pololu | 1 | drv_up | E | One order for drivers + switch. |
| Electronics | DRV8833 dual H-bridge module, one per motor (bridges in parallel) | 7 | 0.80–1.50 | 6–10 | AliExpress | 1 | base | E | 5 + 2 spares. Check the chip is the 1.5 A HTSSOP version. Force from duty at stall (06 section 2). |
| Electronics | INA226 current/voltage sensor module (total motor current + battery voltage) | 2 | 1.50–3.00 | 3–6 | AliExpress | 1 | base | E | 1 + 1 spare, on the motor supply line. |
| Electronics | Latching push-button power module with MCU OFF input, plus a mini rocker switch as fallback | 1 | 1.00–3.00 | 1–3 | AliExpress | 3 | base | E | Unverified specs: needs ≥ 9 V, ≥ 3 A and an OFF input. If it fails: rocker = master switch + firmware sleep. |
| Electronics | CD74HC4067 16-channel analog mux module | 2 | 1.00–2.00 | 2–4 | AliExpress | 2 | base | E | 1 spare. |
| Electronics | MP1584 buck converter modules (pack) | 1 | 2.00–4.00 | 2–4 | AliExpress | 1 | base | E | Pack of 3–5. Set 5.0 V before connecting; glue the trimmer. |
| Electronics | Low-noise 3.3 V LDO module (AP2112K-3.3 / LP5907 class) | 2 | 1.00–2.00 | 2–4 | AliExpress | 2 | base | E | Clean supply for EMG sensors and pads. |
| Electronics | Capacitor + resistor + ferrite bead assortments | 1 | 6.00–10.00 | 6–10 | AliExpress | 1 | base | E | 470 µF bulk, 10 µF, 100 nF, 10 k / 100 k / 27 k. |
| Electronics | AO3400 N-MOSFETs + 1N5819 diodes | 1 | 1.00–2.00 | 1–2 | AliExpress | 2 | base | E | Vibration-motor driver; packs. |
| Wiring | Double-sided perfboard 5×7 cm + female header strips | 1 | 3.00–6.00 | 3–6 | AliExpress | 1 | base | E |  |
| Wiring | JST-PH 2.0 pre-crimped lead + housing kit | 1 | 5.00–10.00 | 5–10 | AliExpress | 1 | base | E | Check the motor's encoder plug (PH2.0 vs ZH1.5) on arrival. |
| Wiring | XT30 connector pairs (5) | 1 | 3.00–5.00 | 3–5 | AliExpress | 3 | base | E | Bench-supply input and battery-lead plug (D-026). Label it '2S ONLY'. |
| Wiring | GX12 8-pin aviation connector pair (panel socket + cable plug, solder cups), metal | 1 | 2.50–5.00 | 2–5 | AliExpress | 3 | base | E | EMG cuff cable to the forearm (D-026). One pair; a second pair costs about the same if you want a spare. Reference prices (not AliExpress): a 7-pin GX12 panel plug $3.32 at Elecbee; an Alibaba 8-pin listing $0.50–3.00 each at 10+ pieces. |
| Wiring | USB-C panel-mount extension, short (≈ 20–30 cm), right angle, female-to-male | 1 | 1.50–4.00 | 2–4 | AliExpress | 3 | base | E | Charge/programming port on the forearm (D-026). Many cheap ones are USB 2 only with the CC pins not wired: pick one whose listing says it carries power/CC. Pimoroni and DataPro sell comparable cables (about $5–10 in the US) if AliExpress fails. |
| Wiring | Silicone wire kit (20/22/26/28/30 AWG) | 1 | 8.00–15.00 | 8–15 | AliExpress | 1 | base | E | Skip if the school has wire. |
| Wiring | Heat-shrink kit + Kapton tape | 1 | 5.00–8.00 | 5–8 | AliExpress | 1 | base | E | Skip if the school has it. |
| Sensing | MyoWare 2 muscle sensor (SparkFun DEV-27924) | 2 | 42.95 | 86 | SparkFun | 1 | emg_up | V | Upgrade if the budget modules fail T6: genuine, hardware envelope, 3.3 V. Ships from the US in about a week. |
| Sensing | SparkFun order shipping (US) | 1 | 6.00–10.00 | 6–10 | SparkFun | 1 | emg_up | E |  |
| Sensing | Single-supply MyoWare-v1-style EMG module (budget) | 3 | 8.00–15.00 | 24–45 | AliExpress | 1 | base | E | NOT the ±supply 'v3' type, NOT AD8232. 1 spare. Test each (T6). |
| Sensing | Ag/AgCl foam snap electrodes 24–30 mm, 100 pack | 1 | 8.00–15.00 | 8–15 | AliExpress | 1 | base | E | Single-use; 3 per sensor per session. |
| Sensing | Thin-film force sensor 7.6 mm round (RP-C7.6-ST class) | 6 | 1.50–4.00 | 9–24 | AliExpress | 2 | base | E | 5 + 1 spare. |
| Sensing | Hall switch (A3144 class) + 3×2 mm neodymium magnets | 1 | 2.00–4.00 | 2–4 | AliExpress | 2 | base | E | Thumb position sensor (04). The thumb uses one A3144 and one Ø3 × 2 mm axial N35 disc magnet (south pole toward the sensor's marked face; test before gluing). |
| Sensing | 10 k NTC thermistors (pack) | 1 | 1.00–2.00 | 1–2 | AliExpress | 3 | base | E | Battery + motor-area temperature. |
| Feedback | 1027 coin vibration motor (10-pack) | 1 | 2.00–5.00 | 2–5 | AliExpress | 2 | base | E | Haptic feedback (05). |
| Feedback | 6×6 mm tactile switches (sealed) + 3 mm bi-colour LEDs | 1 | 3.00–5.00 | 3–5 | AliExpress | 2 | base | E | Mode switch + status LED. |
| Sensing | Hook-and-loop elastic strap + 2 m shielded 3-core cable | 1 | 5.00–8.00 | 5–8 | AliExpress | 1 | base | E | EMG cuff for the stand demo. |
| Power | Genuine 18650 cells (Samsung 25R/30Q or Molicel P28A), same batch, with tabs if offered | 4 | 5.00–8.00 | 20–32 | US battery vendor | 3 | base | V | 2 + 2 spares. Ground shipping only. Needs school OK for Li-ion (Q7). |
| Power | Battery shipping (ground, US) | 1 | 6.00–12.00 | 6–12 | US battery vendor | 3 | base | E | Order in February for Stage 3. |
| Power | 2S LiPo pouch 1500–2200 mAh, brand store (alternative to the 18650 cells) | 1 | 12.00–20.00 | 12–20 | AliExpress | 3 | alt | E | If 18650s are not allowed or can't be packed safely. Charge in a LiPo bag. A pouch needs a 2S balance charger (the school's, or about $8–20 for a B3-class one), so that is not in the base order. |
| Power | 2S BMS with balancing, 10 A class (HX-2S-JH20 type) | 2 | 1.00–2.00 | 2–4 | AliExpress | 3 | base | E | 1 spare. Test thresholds. |
| Power | Inline mini blade-fuse holder + 5 A / 7.5 A fuses | 1 | 2.00–4.00 | 2–4 | AliExpress | 3 | base | E |  |
| Power | LiPo-safe charging bag | 1 | 4.00–8.00 | 4–8 | AliExpress | 3 | base | E |  |
| Power | 18650 cradle contacts rated ≥ 5 A: spring contacts + button (flat) contacts, nickel-plated (≈ 10–20 pcs), or nickel-strip leaf contacts | 1 | 2.00–5.00 | 2–5 | AliExpress | 3 | base | E | Contacts for the printed 2 × 18650 cradle (D-026): 3 contacts in use (+, middle link, −) plus spares. Listings rarely state a current rating: use a thick (≥ 0.3 mm) nickel-plated or phosphor-bronze spring and check the voltage drop at 4.5 A in T10. Alternative: a bought 2 × 18650 holder ($1–3), but these are often rated only 2–3 A against our 4.5 A cap. LCSC lists MYOUNG 18650 contacts if a branded part is wanted (no current rating given). |
| Power | 2-bay Li-ion charger, each 18650 cell charged separately (e.g. XTAR / IMREN / Liitokala / CH2 class), only if the school has none | 1 | 4.00–12.00 | 4–12 | AliExpress / US dealer | 3 | opt | S | Charges the matched pair outside the hand (D-026); replaces the old 2S balance charger. Prices from search results: CH2 2-slot at rcbuying $4.16, IMREN I2 $7.00 and XTAR VC2 Plus $11.99 (US dealers). Needs separate channels, not a 'series' charger. Check Q7/Q1 first. |
| Mechanical | Ø3 mm steel dowel pins assortment (8–20 mm) | 1 | 3.00–6.00 | 3–6 | AliExpress | 0 | base | E | Finger joints (03). Palm (D-029): 4 × Ø3 × 18 (knuckle pins), Ø3 × 16, 2 wrist dowels. Thumb (study 12): Ø3 × 8 (idler axle), Ø3 × 16 (MCP pin; or cut one to 15.2 mm) and Ø3 × 16 (IP pin, as the fingers' middle joint). Check the assortment includes 8, 10, 16 and 18 mm; if not, buy a pack with those lengths or cut longer pins to size. |
| Mechanical | Ø2 mm steel dowel pins assortment | 1 | 2.00–4.00 | 2–4 | AliExpress | 0 | base | E | Small pins; coupon row A. Also the Ø2 lock pin that holds the thumb in opposition for the first build (D-030), + 5 × Ø2 × 4 coupler pins (D-032). Thumb: 2 × Ø2 × 3.5 (carrier pegs), 1 × Ø2 × 5 (module peg) and 1 × Ø2 × 12 (lock pin). If the assortment lacks a length, cut it from a longer pin. |
| Mechanical | Braided PE (UHMWPE) fishing line, PE8 (≈ 0.47 mm, ≈ 100 lb), 100 m | 1 | 5.00–10.00 | 5–10 | AliExpress | 1 | base | E | Tendons (03). |
| Mechanical | PTFE tube 2 × 4 mm, 2 m (good-quality printer feeder tube) | 1 | 3.00–6.00 | 3–6 | AliExpress | 1 | base | E | Tendon sheaths through the wrist. |
| Mechanical | PTFE tube 1 × 2 mm, 2 m | 1 | 3.00–5.00 | 3–5 | AliExpress | 1 | base | E | Liners at finger joints. |
| Mechanical | Round elastic (beading) cord 0.6 / 0.8 / 1.0 / 1.2 mm, one reel of each | 4 | 1.00–2.50 | 4–10 | AliExpress | 1 | base | E | One cord per finger joint (D-033). Four sizes so the PIP/MCP stiffness ratio (3-7) can be tuned on the bench: start 2 x 1.0 mm for the PIP and 0.8 mm for the MCP (study 13). Hang test weights on 50 mm of each size to find its real stiffness. Cord is a price estimate (E). |
| Mechanical | M2 countersunk (flat-head) screws, 6 mm and 12 mm (an assortment, or one pack of each), ≈ 50 pcs in all | 1 | 2.00–4.00 | 2–4 | AliExpress | 1 | base | E | Cord clamp screws on the finger links (D-033, `CORD_SCREW`): 2 per finger including the thumb = 10 × M2 × 6 in the hand, plus spares. The thumb itself takes 3 × M2 × 6 (cord clamps) + 2 × M2 × 12 (they join the thenar module halves). Check the pack has both the 6 and 12 mm lengths (if not, buy a second pack); countersunk, not socket-head. |
| Mechanical | Crimp sleeves 0.8–1.2 mm (aluminium/copper) assortment | 1 | 2.00–4.00 | 2–4 | AliExpress | 1 | base | E | Finger tendon end loops (about 1.0 mm hole; D-032) + the drive tendons' loops. Caliper the sleeves (T0): the loop must pass a Ø2.2 hole in the forearm's end wall. |
| Mechanical | Fishing crimping pliers (for 0.8–1.2 mm sleeves) | 1 | 4.00–8.00 | 4–8 | AliExpress | 1 | base | E | Closes the crimp sleeves (D-032) and re-crimps a stretched tendon loop. A cheap pair is enough; check the school first (Q1). |
| Mechanical | M2 / M2.5 / M3 stainless socket screws + nuts assortment | 1 | 8.00–12.00 | 8–12 | AliExpress | 1 | base | E | Socket-head screws and nuts. Palm (D-029): 8 knuckle-block screws, 4 wrist screws; the M3 nut for the thumb set screw (D-030). |
| Mechanical | M3 countersunk (flat-head) hex screws 6–12 mm assortment, and M3 hex set screws (grub screws) 4–12 mm | 2 | 1.50–3.00 | 3–6 | AliExpress | 2 | base | E | 2 packs. Countersunk: the 4 knuckle-block MCP cord anchors + the thumb's (D-033). Set screw: the thumb's opposed stop needs one M3 × 12 cup-point set screw + one M3 nut (about 4.9° per turn, locked with the nut; D-030). The set-screw range includes 12 mm: check the pack has an M3 × 12 (the nut comes from the M2 / M2.5 / M3 assortment). Socket-head screws do not cover either. Other lengths are PROVISIONAL until the palm parts are drawn. |
| Mechanical | M2 hex set screws (grub screws), cup-point, M2 × 3 and/or M2 × 4, small pack | 1 | 1.00–2.50 | 1–2 | AliExpress | 2 | base | E | The thumb's tip-joint (IP) rest stop: one M2 × 3 (an M2 × 4 also fits), about 1.8° per turn. Cup-point, not flat. A pack of 20-50 is plenty (price is an estimate). |
| Mechanical | M1.6 × 4 mm screws (N20 gearbox face), pack | 1 | 1.00–2.00 | 1–2 | AliExpress | 1 | base | E | Many N20 listings include them; check before ordering (cad/drive_v0). |
| Mechanical | Brass heat-set inserts M2 + M3 assortment | 1 | 4.00–6.00 | 4–6 | AliExpress | 1 | base | E | Coupon row G picks the hole size. Palm (D-029) needs ≈ 19 M3: 4 wrist + 8 knuckle blocks + 2 thumb base + 5 cord anchors. Check the pack has ≈ 25 M3 inserts of the right length (≈ 4–5.7 mm); if not, buy an M3 pack. |
| Mechanical | Miniature ball bearings 3 × 7 × 3 mm (683ZZ), 10 pcs | 1 | 3.00–5.00 | 3–5 | AliExpress | 1 | base | E | Spool/idler support (01, 02). Palm (D-029): 5 spools + 1 thumb idler = 6, leaving 4 spares. |
| Mechanical | 1/4"-20 hex nuts or tripod-mount inserts | 1 | 1.00–3.00 | 1–3 | AliExpress | 2 | base | E | Stand mount: any camera tripod. |
| Mechanical | M4 stainless ball plungers, strong spring (≈ 12 N initial / 20+ N end force), body ≈ 10 mm | 4 | 1.50–4.90 | 6–20 | AliExpress | 2 | base | S | Thumb click-stop (D-030): 1 per thumb + spares. The thumb's hole is tapped M4 (3.3 mm drill) in PETG; the plunger body is ≈ 10 mm (TE-Co 69322 heavy, 2.5 mm ball). Fallback without a tap: a 3.5 mm pilot hole that the plunger thread-forms itself. High end: Kipp heavy-spring M4 × 9 mm plunger, $4.89 each at Zoro (search result). Low end is an estimate for a generic AliExpress plunger; those rarely state the spring force, so test the force on a scale (the end force of 20+ N is what holds opposition). Magnets for the Hall sensor are in the Hall line above. |
| Mechanical | Brass tube 3 mm OD × 2 mm ID (hollow pins for wires) | 1 | 3.00–5.00 | 3–5 | AliExpress | 2 | opt | E | Phase 2 idea (05 §4). |
| Mechanical | 6061-T6 aluminium plate offcuts: 1/4 in (≈ 6 mm) ≈ 100 × 100 mm + 1/8 in (≈ 3 mm) ≈ 150 × 100 mm | 1 | 10.00–25.00 | 10–25 | School shop stock, else AliExpress | 2 | opt | E | The school has aluminium plate (alloy and thickness to check). Stand plate first; wrist and motor plates later; the shop teacher machines them (study 11 §5). Caliper the thickness (AL_STOCK_T). |
| Mechanical | Two-part 5-minute epoxy, small syringe or tube (≈ 25 mL) | 1 | 4.00–8.00 | 4–8 | School stock, else hardware store / AliExpress | 2 | opt | E | Glues the thumb carrier's two printed pieces together (with two Ø2 × 3.5 pegs) and the Hall magnet; the school may already have it (check Q1). Price is an estimate. |
| Printing material | PETG filament 1.75 mm, 1 kg (Bambu X1E): the hand's structure | 1 | 15.00–25.00 | 15–25 | School stock, else Bambu store / AliExpress | 1 | mat | E | The school has PETG (Ahaan, 2026-11-23): buy only if it runs out. Coupon, finger, palm, thumb, forearm shell (D-025). |
| Printing material | PC (polycarbonate) filament 1.75 mm, 0.5–1 kg (X1E): spools + motor holders | 1 | 20.00–35.00 | 20–35 | School stock, else Bambu store / AliExpress | 1 | mat | E | The school has PC or ASA (Ahaan, 2026-11-23): check which; ASA is the fallback. Parts touching motors (rules 19b-19c), and the thumb pulley. |
| Printing material | TPU 95A filament 1.75 mm, 0.5–1 kg (X1E): fingertip and palm pads | 1 | 15.00–35.00 | 15–35 | School stock, else Bambu store / AliExpress | 2 | mat | E | The school has TPU (Ahaan, 2026-11-23): check it's 1.75 mm for the X1E, where the pads print (the S5 takes 2.85 mm). |
| Printing material | PVA soluble support filament 2.85 mm, 350–750 g (Ultimaker S5) | 1 | 35.00–90.00 | 35–90 | School stock, else UltiMaker reseller | 1 | mat | E | Only for the thumb rig's palm block; tree supports are the free fallback. The S5 ships with 750 g of PVA. |
| Tools (if needed) | Digital calipers | 1 | 8.00–20.00 | 8–20 | AliExpress | 0 | opt | E | Essential for T0/T1. |
| Tools (if needed) | Luggage scale + kitchen scale (1 g) | 1 | 12.00–20.00 | 12–20 | AliExpress | 1 | opt | E | Force tests. |
| Tools (if needed) | IR thermometer | 1 | 8.00–15.00 | 8–15 | AliExpress | 1 | opt | E | T11 heat test. |
| Tools (if needed) | M4 hand tap (taper or plug) + 3.3 mm drill bit, for the thumb's ball-plunger hole in PETG | 1 | 3.00–8.00 | 3–8 | AliExpress | 2 | opt | E | Needed only if the school has no M4 tap (open question Q13, item d); the aluminium-plate tap set below also covers it. Without a tap the plunger can thread-form itself in a 3.5 mm pilot hole. Price is an estimate. |
| Tools (if needed) | M3, M4 and 1/4"-20 taps + tap drills (2.5 mm, 3.3 mm, #7) + tap handle | 1 | 8.00–15.00 | 8–15 | AliExpress | 2 | opt | E | Threads in the aluminium plates (study 11 §5). Check what the shop has (study 11 §9) before buying. |

**Plan column:** base = first order; emg_up / drv_up = upgrades bought only if tests T6 / T5 fail; alt = alternative to a base line; opt = only if the school lacks it; mat = printing material, only if the school doesn't stock it (filament is outside the budget, D-002). None of alt, opt or mat is in the totals. **Conf.** = how sure the price is: V = verified from a listed source, S = a price seen in a web listing or search result (usually a non-AliExpress shop, so only a guide), E = estimate. Stage = the build stage that first needs it (`09`).

## Ordering checklist (for Ahaan)
1. For each line, open the search term on AliExpress, pick a listing with many orders and buyer photos, and paste the real price into the spreadsheet's "Unit $" columns. The totals update.
2. **Motors:** 6 V winding, all-metal gears, Hall encoder with cable, ≥ 10 mm D-shaft. All 5 of each ratio from **one** listing. Ask the seller for the exact ratio if it isn't listed.
3. **ESP32-S3:** the listing must say **N8R2** or **N8** (not N16R8).
4. **EMG modules:** single supply, with an envelope ("ENV"/"SIG") output. Not "±", not "AD8232".
5. **DRV8833 boards:** a photo showing the chip with a thermal pad (the 1.5 A version).
6. Check the final checkout price, including shipping and any import charges, against the total here.
7. Record order dates in the spreadsheet. On arrival, caliper and test (T0) before CAD is frozen (D-003).
