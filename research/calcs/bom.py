"""Costed parts list (bill of materials) for Odin Pro V1 — single source for the
parts-list tables in research/trade-studies/08-parts-list.md and the order
spreadsheet docs/Odin_Pro_V1_Parts_List.xlsx.

Run from the repo root:
    python -I research/calcs/bom.py            # print totals + markdown tables
    uv run --no-project --python 3.12 --with openpyxl python research/calcs/bom.py --xlsx

Prices are USD per unit before shipping/tax unless the line is a shipping line.
`lo`/`hi` give the realistic range. `conf`: V = verified from a source in
research/components/*.md, S = a price seen in a web listing or search result (the
note says which; usually a non-AliExpress shop, so treat it as a guide), E = estimate
(AliExpress listings could not be checked live; Ahaan confirms listings before ordering).

Columns:
  cat     category
  item    what to buy
  search  what to type into AliExpress/Temu (or the exact part number)
  qty     quantity (includes spares where marked)
  lo, hi  unit price range, USD
  src     supplier
  stage   build stage that first needs it (0 = coupon/calibration, 1 = one finger,
          2 = full hand on stand, 3 = forearm + battery, 4 = strap-on)
  conf    V / S / E
  plan    "base"   = the first order (every configuration)
          "emg_up" = upgrade bought only if test T6 shows the budget EMG sensors fail
          "drv_up" = upgrade bought only if test T5 shows duty-based force control is not good enough
          "alt"    = an alternative to a base line (not added to totals)
          "opt"    = optional, only if the school lacks it (not added to totals)
          "mat"    = printing material, only if the school doesn't stock it; filament is outside
                     the $200-350 parts budget (D-002), so not added to totals (study 11, D-025)
Purchase rule: buy quality where an upgrade would be slow (AliExpress, 2-4 weeks);
buy cheap where a fast upgrade exists (US vendors, ~1 week) and let a test decide.
  note    why / what to check
"""

import sys

BOM = [
    # ------------------------------------------------------------ actuation
    # (filled from research/trade-studies/01-actuator.md)
    dict(cat="Actuation", item="N20 metal-gear motor + Hall encoder, 6 V, ≈ 1:150 (\"6V 100RPM\")",
         search="N20 gear motor encoder 6V 100RPM metal gear", qty=5, lo=4.5, hi=8.0,
         src="AliExpress", stage=1, conf="E", plan="base",
         note="Option A (speed) for study 01. 6 V winding only. All from ONE listing. Caliper + test on arrival (T0, T2)."),
    dict(cat="Actuation", item="N20 metal-gear motor + Hall encoder, 6 V, ≈ 1:250 (\"6V 60RPM\")",
         search="N20 gear motor encoder 6V 60RPM metal gear", qty=5, lo=4.5, hi=8.0,
         src="AliExpress", stage=1, conf="E", plan="base",
         note="Option B (force margin). Stage 1 picks A or B; the other set becomes spares and strip-test units."),
    dict(cat="Actuation", item="Feetech SCS2332 micro serial-bus servo (hedge test unit)",
         search="Feetech SCS2332", qty=1, lo=12, hi=20, src="AliExpress / Feetech store", stage=1, conf="E",
         plan="opt", note="Optional side-by-side test on the finger rig; needs a bus adapter. Informs a palm-drive V2."),
    # ------------------------------------------------------------ electronics
    dict(cat="Electronics", item="ESP32-S3-DevKitC-1 clone, N8R2 or N8 variant (NOT N16R8)",
         search="ESP32-S3-DevKitC-1 N8R2", qty=2, lo=6, hi=9, src="AliExpress", stage=1, conf="E",
         plan="base", note="1 spare. Check the module label on arrival (N8R2/N8)."),
    dict(cat="Electronics", item="Pololu DRV8876 single brushed DC motor driver carrier (#4036)",
         search="Pololu #4036", qty=5, lo=8.15, hi=8.15, src="Pololu", stage=1, conf="V", plan="drv_up",
         note="Upgrade: current-sense output + adjustable hardware current limit. A spare DRV8833 covers a failure."),
    dict(cat="Electronics", item="Pololu Mini Pushbutton Power Switch LV (#2808)",
         search="Pololu #2808", qty=1, lo=4.95, hi=4.95, src="Pololu", stage=3, conf="V", plan="drv_up",
         note="Add to the Pololu order if the driver upgrade happens (verified OFF pin)."),
    dict(cat="Electronics", item="Pololu order shipping (US)", search="—", qty=1, lo=5, hi=10,
         src="Pololu", stage=1, conf="E", plan="drv_up", note="One order for drivers + switch."),
    dict(cat="Electronics", item="DRV8833 dual H-bridge module, one per motor (bridges in parallel)", search="DRV8833 motor driver module",
         qty=7, lo=0.8, hi=1.5, src="AliExpress", stage=1, conf="E", plan="base",
         note="5 + 2 spares. Check the chip is the 1.5 A HTSSOP version. Force from duty at stall (06 section 2)."),
    dict(cat="Electronics", item="INA226 current/voltage sensor module (total motor current + battery voltage)",
         search="INA226 module", qty=2, lo=1.5, hi=3, src="AliExpress", stage=1, conf="E", plan="base",
         note="1 + 1 spare, on the motor supply line."),
    dict(cat="Electronics", item="Latching push-button power module with MCU OFF input, plus a mini rocker switch as fallback",
         search="latching MOSFET switch module push button", qty=1, lo=1, hi=3, src="AliExpress", stage=3,
         conf="E", plan="base", note="Unverified specs: must be rated for ≥ 9 V input (the 2S pack reaches 8.4 V), ≥ 3 A, and have an OFF input. If it fails: rocker = master switch + firmware sleep."),
    dict(cat="Electronics", item="CD74HC4067 16-channel analog mux module", search="CD74HC4067 module",
         qty=2, lo=1, hi=2, src="AliExpress", stage=2, conf="E", plan="base", note="1 spare."),
    dict(cat="Electronics", item="MP1584 buck converter modules (pack)", search="MP1584EN buck module",
         qty=1, lo=2, hi=4, src="AliExpress", stage=1, conf="E", plan="base",
         note="Pack of 3–5. Set 5.0 V before connecting; glue the trimmer."),
    dict(cat="Electronics", item="Low-noise 3.3 V LDO module (AP2112K-3.3 / LP5907 class)",
         search="AP2112K 3.3V module", qty=2, lo=1, hi=2, src="AliExpress", stage=2, conf="E", plan="base",
         note="Clean supply for EMG sensors and pads."),
    dict(cat="Electronics", item="Capacitor + resistor + ferrite bead assortments",
         search="electrolytic capacitor kit / resistor kit / ferrite bead", qty=1, lo=6, hi=10,
         src="AliExpress", stage=1, conf="E", plan="base", note="470 µF bulk, 10 µF, 100 nF, 10 k / 100 k / 27 k."),
    dict(cat="Electronics", item="AO3400 N-MOSFETs + 1N5819 diodes", search="AO3400 / 1N5819", qty=1, lo=1, hi=2,
         src="AliExpress", stage=2, conf="E", plan="base", note="Vibration-motor driver; packs."),
    dict(cat="Wiring", item="Double-sided perfboard 5×7 cm + female header strips", search="perfboard 5x7 double sided",
         qty=1, lo=3, hi=6, src="AliExpress", stage=1, conf="E", plan="base", note=""),
    dict(cat="Wiring", item="JST-PH 2.0 pre-crimped lead + housing kit", search="JST PH 2.0 pre-crimped cable kit",
         qty=1, lo=5, hi=10, src="AliExpress", stage=1, conf="E", plan="base",
         note="Check the motor's encoder plug (PH2.0 vs ZH1.5) on arrival. Such kits usually stop at 5-6 pins, so they do not cover the hand connector (next line)."),
    dict(cat="Wiring", item="JST-PH 2.0 hand connector set: 12-pin plug housing (PHR-12) + 12 crimp contacts + 12-pin PH header, and a 4-pin PH housing + header pair",
         search="JST PHR-12 housing / B12B-PH-K header / PH2.0 12 pin connector kit; PH2.0 4 pin housing + header", qty=2, lo=1.5, hi=3,
         src="AliExpress", stage=3, conf="E", plan="base",
         note="Wrist connector (cad/forearm_wrist_v1): the hand's harness ends in the 12-pin plug (about 25.9 x 4.5 mm across, DEFAULT: caliper the bought housing, it must pass the 27.5 x 6 opening in the collar), which mates with a 12-pin PH header soldered on a small perfboard behind the bulkhead; the 4-pin PH pair joins the mode-switch board in the lid to the connector board. 2 sets = 1 + 1 spare. The perfboard line above covers both boards (37 x 7.5 mm and 26 x 14 mm). Check the 3-pin parts are in the JST kit first; the 12-pin parts are not."),
    dict(cat="Wiring", item="XT30 connector pairs (5)", search="XT30 connector", qty=1, lo=3, hi=5,
         src="AliExpress", stage=3, conf="E", plan="base", note="Bench-supply input and battery-lead plug (D-026). Label it '2S ONLY'."),
    dict(cat="Wiring", item="GX12 8-pin aviation connector pair (panel socket + cable plug, solder cups), metal",
         search="GX12 8 pin male female panel mount aviation connector", qty=1, lo=2.5, hi=5,
         src="AliExpress", stage=3, conf="E", plan="base",
         note="EMG cuff cable to the forearm (D-026). One pair; a second pair costs about the same if you want a spare. Reference prices (not AliExpress): a 7-pin GX12 panel plug $3.32 at Elecbee; an Alibaba 8-pin listing $0.50–3.00 each at 10+ pieces."),
    dict(cat="Wiring", item="USB-C panel-mount extension, short (≈ 20–30 cm), right angle, female-to-male",
         search="USB-C right angle panel mount extension cable 20cm", qty=1, lo=1.5, hi=4,
         src="AliExpress", stage=3, conf="E", plan="base",
         note="Charge/programming port on the forearm (D-026). Many cheap ones are USB 2 only with the CC pins not wired: pick one whose listing says it carries power/CC. Pimoroni and DataPro sell comparable cables (about $5–10 in the US) if AliExpress fails."),
    dict(cat="Wiring", item="Silicone wire kit (20/22/26/28/30 AWG)", search="silicone wire 26AWG kit",
         qty=1, lo=8, hi=15, src="AliExpress", stage=1, conf="E", plan="base",
         note="Skip if the school has wire. Normal silicone 22 AWG is about 1.9 mm across: too thick for the battery cradle's 2 mm slits (next line); use this kit for everything else."),
    dict(cat="Wiring", item="Thin-wall 22 AWG wire, PTFE or UL1061 insulated, red + black (2 m of each), and 24-26 AWG for the tap",
         search="22AWG PTFE wire / UL1061 22AWG hook-up wire", qty=1, lo=4, hi=8, src="AliExpress", stage=3,
         conf="E", plan="base",
         note="Battery cradle wiring (cad/battery_cradle_v1): B+, B- and the series link between the two cells' front contacts, about 4.5 A over a few cm. Must be 1.4 mm across or less, because the wire lies behind a 0.4 mm contact tab in a 2.0 mm slit. The middle tap and the thermistor leads can be 24-26 AWG (the kit above). Caliper the wire's outer diameter on arrival."),
    dict(cat="Wiring", item="Heat-shrink kit + Kapton tape", search="heat shrink tube kit", qty=1, lo=5, hi=8,
         src="AliExpress", stage=1, conf="E", plan="base", note="Skip if the school has it."),
    # ------------------------------------------------------------ sensing & feedback
    dict(cat="Sensing", item="MyoWare 2 muscle sensor (SparkFun DEV-27924)", search="SparkFun DEV-27924",
         qty=2, lo=42.95, hi=42.95, src="SparkFun", stage=1, conf="V", plan="emg_up",
         note="Upgrade if the budget modules fail T6: genuine, hardware envelope, 3.3 V. Ships from the US in about a week."),
    dict(cat="Sensing", item="SparkFun order shipping (US)", search="—", qty=1, lo=6, hi=10, src="SparkFun",
         stage=1, conf="E", plan="emg_up", note=""),
    dict(cat="Sensing", item="Single-supply MyoWare-v1-style EMG module (budget)",
         search="MyoWare muscle sensor EMG module single supply", qty=3, lo=8, hi=15, src="AliExpress", stage=1,
         conf="E", plan="base", note="NOT the ±supply 'v3' type, NOT AD8232. 1 spare. Test each (T6)."),
    dict(cat="Sensing", item="Ag/AgCl foam snap electrodes 24–30 mm, 100 pack", search="ECG electrodes snap 100pcs",
         qty=1, lo=8, hi=15, src="AliExpress", stage=1, conf="E", plan="base", note="Single-use; 3 per sensor per session."),
    dict(cat="Sensing", item="Thin-film force sensor 7.6 mm round (RP-C7.6-ST class)",
         search="RP-C7.6-ST thin film pressure sensor", qty=6, lo=1.5, hi=4, src="AliExpress", stage=2, conf="E",
         plan="base", note="5 + 1 spare."),
    dict(cat="Sensing", item="Hall switch (A3144 class) + 3×2 mm neodymium magnets",
         search="A3144 hall sensor + 3x2mm magnet", qty=1, lo=2, hi=4, src="AliExpress", stage=2, conf="E",
         plan="base", note="Thumb position sensor (04). The thumb uses one A3144 and one Ø3 × 2 mm axial N35 disc magnet (south pole toward the sensor's marked face; test before gluing)."),
    dict(cat="Sensing", item="10 k NTC thermistors (pack)", search="NTC 10K thermistor", qty=1, lo=1, hi=2,
         src="AliExpress", stage=3, conf="E", plan="base", note="Battery + motor-area temperature."),
    dict(cat="Feedback", item="1027 coin vibration motor (10-pack)", search="1027 coin vibration motor", qty=1,
         lo=2, hi=5, src="AliExpress", stage=2, conf="E", plan="base", note="Haptic feedback (05)."),
    dict(cat="Feedback", item="6×6 mm tactile switches (sealed) + 3 mm bi-colour LEDs", search="6x6 tactile switch IP67 / bicolor LED 3mm",
         qty=1, lo=3, hi=5, src="AliExpress", stage=2, conf="E", plan="base", note="Mode switch + status LED."),
    dict(cat="Sensing", item="Hook-and-loop elastic strap + 2 m shielded 3-core cable", search="velcro elastic strap / shielded cable 3 core",
         qty=1, lo=5, hi=8, src="AliExpress", stage=1, conf="E", plan="base", note="EMG cuff for the stand demo."),
    # ------------------------------------------------------------ power
    dict(cat="Power", item="Genuine 18650 cells (Samsung 25R/30Q or Molicel P28A), same batch, with tabs if offered",
         search="18650batterystore.com", qty=4, lo=5, hi=8, src="US battery vendor", stage=3, conf="V",
         plan="base", note="2 + 2 spares. Ground shipping only. Needs school OK for Li-ion (Q7). Unprotected flat-top cells only (no circuit board on the cell): a protected cell is too long for the cradle (cell length 64.8-65.2 mm, DEFAULT)."),
    dict(cat="Power", item="Battery shipping (ground, US)", search="—", qty=1, lo=6, hi=12, src="US battery vendor",
         stage=3, conf="E", plan="base", note="Order in February for Stage 3."),
    dict(cat="Power", item="2S LiPo pouch 1500–2200 mAh, brand store (alternative to the 18650 cells)", search="2S 7.4V lipo 2200mAh XT30",
         qty=1, lo=12, hi=20, src="AliExpress", stage=3, conf="E", plan="alt",
         note="If 18650s are not allowed or can't be packed safely. Charge in a LiPo bag. A pouch needs a 2S balance charger (the school's, or about $8–20 for a B3-class one), so that is not in the base order."),
    dict(cat="Power", item="2S BMS with balancing, 10 A class (HX-2S-JH20 type)", search="2S BMS balance 10A",
         qty=2, lo=1, hi=2, src="AliExpress", stage=3, conf="E", plan="base", note="1 spare. Test thresholds."),
    dict(cat="Power", item="Inline mini blade-fuse holder + 5 A / 7.5 A fuses", search="ATM mini blade fuse holder",
         qty=1, lo=2, hi=4, src="AliExpress", stage=3, conf="E", plan="base", note=""),
    dict(cat="Power", item="LiPo-safe charging bag", search="lipo safe bag", qty=1, lo=4, hi=8, src="AliExpress",
         stage=3, conf="E", plan="base", note=""),
    dict(cat="Power", item="18650 cradle contacts rated ≥ 5 A: spring contacts + button (flat) contacts, nickel-plated (≈ 10–20 pcs), or nickel-strip leaf contacts",
         search="18650 battery spring contact button contact nickel plated", qty=1, lo=2, hi=5,
         src="AliExpress", stage=3, conf="E", plan="base",
         note="Contacts for the printed 2 × 18650 cradle (D-026): 4 contact parts per pack (2 spring contacts for the cells' − ends, 2 button contacts for the + ends; the pack's + and − and the series link between the cells' front contacts are wires), so buy at least 6 in all, with spares of each type. Contact sizes in params/ are typical values (DEFAULT): caliper the bought parts and re-run cad/battery_cradle_v1 before printing. Listings rarely state a current rating: use a thick (≥ 0.3 mm) nickel-plated or phosphor-bronze spring and check the voltage drop at 4.5 A in T10. Alternative: a bought 2 × 18650 holder ($1–3), but these are often rated only 2–3 A against our 4.5 A cap. LCSC lists MYOUNG 18650 contacts if a branded part is wanted (no current rating given)."),
    dict(cat="Power", item="Ribbon, 4-5 mm wide (satin or grosgrain), ≈ 0.2 mm thick, 1 m",
         search="satin ribbon 5mm", qty=1, lo=1, hi=2, src="AliExpress", stage=3, conf="E", plan="base",
         note="Pull tabs under the two 18650 cells in the cradle (2 x about 150 mm). Fits the 5.0 mm ribbon grooves; keep it 0.2 mm thick or less."),
    dict(cat="Power", item="2-bay Li-ion charger, each 18650 cell charged separately (e.g. XTAR / IMREN / Liitokala / CH2 class), only if the school has none",
         search="2 slot 18650 smart charger independent channel", qty=1, lo=4, hi=12,
         src="AliExpress / US dealer", stage=3, conf="S", plan="opt",
         note="Charges the matched pair outside the hand (D-026); replaces the old 2S balance charger. Prices from search results: CH2 2-slot at rcbuying $4.16, IMREN I2 $7.00 and XTAR VC2 Plus $11.99 (US dealers). Needs separate channels, not a 'series' charger. Check Q7/Q1 first."),
    # ------------------------------------------------------------ mechanical
    dict(cat="Mechanical", item="Ø3 mm steel dowel pins assortment (8–20 mm)", search="3mm dowel pin assortment",
         qty=1, lo=3, hi=6, src="AliExpress", stage=0, conf="E", plan="base", note="Finger joints (03). Palm (D-029): 4 × Ø3 × 18 (knuckle pins), Ø3 × 16, 2 wrist dowels, Ø3 × 10 (6 mm into the hand's frame, 4 mm into the forearm collar). Thumb (study 12): Ø3 × 8 (idler axle), Ø3 × 16 (MCP pin; or cut one to 15.2 mm) and Ø3 × 16 (IP pin, as the fingers' middle joint). Check the assortment includes 8, 10, 16 and 18 mm; if not, buy a pack with those lengths or cut longer pins to size."),
    dict(cat="Mechanical", item="Ø2 mm steel dowel pins assortment", search="2mm dowel pin assortment", qty=1,
         lo=2, hi=4, src="AliExpress", stage=0, conf="E", plan="base", note="Small pins; coupon row A. Also the Ø2 lock pin that holds the thumb in opposition for the first build (D-030), + the coupler pins (D-032, D-038): 4 × Ø2 × 6 for the pull-tab couplers (thumb, middle, ring, little) + 1 × Ø2 × 6 for the Stage 1 rig's coupler, and 1 × Ø2 × 4 flush pin for index's coupler; a polished pin is easier to pull, so look for ground or polished dowels. Thumb: 2 × Ø2 × 3.5 (carrier pegs), 1 × Ø2 × 5 (module peg) and 1 × Ø2 × 12 (lock pin). If the assortment lacks a length, cut it from a longer pin."),
    dict(cat="Mechanical", item="Braided PE (UHMWPE) fishing line, PE8 (≈ 0.47 mm, ≈ 100 lb), 100 m",
         search="PE braided fishing line 8.0 100m", qty=1, lo=5, hi=10, src="AliExpress", stage=1, conf="E",
         plan="base", note="Tendons (03)."),
    dict(cat="Mechanical", item="PTFE tube 2 × 4 mm, 2 m (good-quality printer feeder tube)", search="PTFE tube 2x4mm 2m",
         qty=1, lo=3, hi=6, src="AliExpress", stage=1, conf="E", plan="base", note="Tendon sheaths through the wrist."),
    dict(cat="Mechanical", item="PTFE tube 1 × 2 mm, 2 m", search="PTFE tube 1x2mm", qty=1, lo=3, hi=5,
         src="AliExpress", stage=1, conf="E", plan="base", note="Liners at finger joints."),
    dict(cat="Mechanical", item="Round elastic (beading) cord 0.6 / 0.8 / 1.0 / 1.2 mm, one reel of each", search="round elastic beading cord 0.6mm 0.8mm 1mm 1.2mm",
         qty=4, lo=1, hi=2.5, src="AliExpress", stage=1, conf="E", plan="base",
         note="One cord per finger joint (D-033). Four sizes so the PIP/MCP stiffness ratio (3-7) can be tuned on the bench: start 2 x 1.0 mm for the PIP and 0.8 mm for the MCP (study 13). Hang test weights on 50 mm of each size to find its real stiffness. Cord is a price estimate (E)."),
    dict(cat="Mechanical", item="M2 countersunk (flat-head) screws, 6 mm and 12 mm (an assortment, or one pack of each), ≈ 50 pcs in all", search="M2 x 6 countersunk screw / M2 x 12 countersunk screw",
         qty=1, lo=2, hi=4, src="AliExpress", stage=1, conf="E", plan="base",
         note="Cord clamp screws on the finger links (D-033, `CORD_SCREW`): 2 per finger (8) + the thumb's 3 = 11 × M2 × 6 in the hand, plus spares. The thumb also takes 2 × M2 × 12 (they join the thenar module halves). Check the pack has both the 6 and 12 mm lengths (if not, buy a second pack); countersunk, not socket-head."),
    dict(cat="Mechanical", item="Crimp sleeves 0.8–1.2 mm (aluminium/copper) assortment", search="fishing crimp sleeves assortment",
         qty=1, lo=2, hi=4, src="AliExpress", stage=1, conf="E", plan="base", note="Finger tendon end loops (about 1.0 mm hole; D-032) + the drive tendons' loops. Caliper the sleeves (T0): the loop must pass a Ø2.2 hole in the forearm's end wall."),
    dict(cat="Mechanical", item="Fishing crimping pliers (for 0.8–1.2 mm sleeves)", search="fishing crimping pliers",
         qty=1, lo=4, hi=8, src="AliExpress", stage=1, conf="E", plan="base",
         note="Closes the crimp sleeves (D-032) and re-crimps a stretched tendon loop. A cheap pair is enough; check the school first (Q1)."),
    dict(cat="Mechanical", item="Metric hex (Allen) key set 1.5, 2.0 and 2.5 mm, L-shaped; the set's 1.5 mm key stays with the hand",
         search="hex key set 1.5 2 2.5 mm L allen key", qty=1, lo=2, hi=4, src="AliExpress", stage=1, conf="E", plan="base",
         note="2.5 mm: wrist and thumb-mount screws; 2.0 mm: the lid's and the joint's countersunk screws; 1.5 mm: set screws and index's coupler pin (the mechanical release, D-038; the key's short leg is assumed 14 mm and its long leg 45 mm, from memory of the standard: measure the bought key). The school's own keys can do the building; this set's 1.5 mm key is the one kept with the hand. Check the school's drawers first (Q1)."),
    dict(cat="Mechanical", item="Thin cyanoacrylate (CA) glue, small bottle", search="cyanoacrylate super glue thin 20g", qty=1, lo=2, hi=5,
         src="AliExpress / hardware store", stage=1, conf="E", plan="base",
         note="Presses the four coupler pins into their pull tabs (D-038), stiffens tendon tips and secures knots. The school may have it (Q1)."),
    dict(cat="Mechanical", item="Dry PTFE lubricant spray (optional)", search="dry PTFE spray lubricant", qty=1, lo=5, hi=9,
         src="Hardware store", stage=2, conf="E", plan="opt",
         note="A light film on the coupler pins lowers the pull force of the release (test K2). Only if K2 shows the pull is too hard."),
    dict(cat="Mechanical", item="M2 / M2.5 / M3 stainless socket screws + nuts assortment", search="M2 M2.5 M3 screw assortment kit",
         qty=1, lo=8, hi=12, src="AliExpress", stage=1, conf="E", plan="base",
         note="Socket-head screws and nuts. Palm frame (cad/palm_frame_v1): 7 M3 knuckle-block screws (2 each on the middle, ring and little blocks, 1 on the index block), 1 M2 × 6 socket-head screw (the index block's second screw, thumb side), 4 wrist screws, and 2 × M3 × 10 socket-head screws that hold the thenar module (with the 2 M3 washers below); the M3 nut for the thumb set screw (D-030). Forearm wrist end (cad/forearm_wrist_v1): the 4 wrist screws are M3 × 10 socket-head (each with an M3 washer, Ø7; the washer is needed above about 73 N preload); battery cradle: 2 × M3 × 8 socket-head with 2 washers; connector and switch boards: 4 × M2 × 6 self-tapping screws (2 for each board: 1.6 mm board + 4.4 mm of thread; the connector board's pilots are 6 mm deep, the switch board's 4.5 mm, so if an M2 × 6 bottoms there use an M2 × 5; pan-head or socket-head). The block screws are probably M3 × 6 (calculated, not tried: 1.7 mm of shelf under the counterbore plus 4.3 mm into the 5 mm insert; an M3 × 8 would reach the hole's bottom). Check the kit has M3 × 6, M3 × 8, M3 × 10 and M2 × 6 socket-head screws; if not, buy a pack of each."),
    dict(cat="Mechanical", item="M3 flat washers, small pack (about 20 pcs)", search="M3 flat washer stainless",
         qty=1, lo=1, hi=2, src="AliExpress", stage=2, conf="E", plan="base",
         note="8 in all: 2 under the heads of the thenar module's mount screws (cad/palm_frame_v1; the washer spreads the head's load on the printed ear), 4 under the wrist screws (Ø7 × 0.5, cad/forearm_wrist_v1) and 2 under the battery cradle's screws. Many screw kits already include M3 washers: check first."),
    dict(cat="Mechanical", item="M3 countersunk (flat-head) hex screws 6–12 mm assortment, and M3 hex set screws (grub screws) 4–12 mm",
         search="M3 countersunk screw assortment / M3 set screw grub screw kit", qty=2, lo=1.5, hi=3,
         src="AliExpress", stage=2, conf="E", plan="base",
         note="2 packs. Countersunk: the 4 knuckle-block MCP cord anchors (D-033; the thumb's MCP cord is knotted in its carrier instead), and for the forearm's wrist end 2 × M3 × 8 (lid) + 4 × M3 × 8 (collar-to-tray joint), 6 in all (ISO 10642, 2.0 mm hex key). Check the pack has M3 × 8. Set screw: the thumb's opposed stop needs one M3 × 12 cup-point set screw + one M3 nut (about 4.9° per turn, locked with the nut; D-030). The set-screw range includes 12 mm: check the pack has an M3 × 12 (the nut comes from the M2 / M2.5 / M3 assortment). Socket-head screws do not cover either. Other lengths are PROVISIONAL until the palm parts are drawn."),
    dict(cat="Mechanical", item="M2 hex set screws (grub screws), cup-point, M2 × 3 and/or M2 × 4, small pack",
         search="M2 x 3 set screw cup point / M2 x 4 grub screw", qty=1, lo=1, hi=2.5,
         src="AliExpress", stage=2, conf="E", plan="base",
         note="The thumb's tip-joint (IP) rest stop: one M2 × 3 (an M2 × 4 also fits), about 1.8° per turn. Cup-point, not flat. A pack of 20-50 is plenty (price is an estimate)."),
    dict(cat="Mechanical", item="M1.6 × 4 mm screws (N20 gearbox face), pack", search="M1.6 x 4 screw",
         qty=1, lo=1, hi=2, src="AliExpress", stage=1, conf="E", plan="base",
         note="Many N20 listings include them; check before ordering (cad/drive_v0)."),
    dict(cat="Mechanical", item="Brass heat-set inserts M2 + M3 assortment", search="heat set insert M2 M3 kit",
         qty=1, lo=4, hi=6, src="AliExpress", stage=1, conf="E", plan="base", note="Coupon row G picks the hole size. Palm frame (cad/palm_frame_v1) needs 13 M3 inserts per hand: 4 wrist + 7 knuckle blocks (2 each on the middle, ring and little blocks, 1 on the index block, whose second screw is an M2 into a printed pilot) + 2 for the thenar module's mount screws. The Stage 1 rig's block takes 2 more; the forearm collar takes 2 (the lid's tabs, cad/forearm_wrist_v1); the future palmar tray will need 4 for the collar joint (in its two tongues) and 2 for the battery cradle's screws; and a few spares; the 5 cord anchors are screws into printed pilots, not inserts. Check the pack has ≈ 26 M3 inserts of the right length (M3 × 5, ≈ 4–5.7 mm); if not, buy an M3 pack."),
    dict(cat="Mechanical", item="M4 × 12 flat-head (countersunk) hex-socket screws (ISO 10642), ≥ 10 pcs + M4 brass heat-set inserts, ≈ 10 pcs",
         search="M4x12 countersunk hex socket screw ISO 10642 / M4 heat set insert", qty=1, lo=2, hi=5, src="AliExpress", stage=3, conf="E", plan="base",
         note="Stand plate (cad/stand_plate_v1): 4 × M4 × 12 flat-head screws through the plate's countersinks into 4 M4 inserts in the end cap (≥ 5.7 mm long, flush). Use M4 × 14 if the school's stock is 8 mm. The M2/M3 assortment doesn't cover M4. Optional: a 3/8\" female to 1/4\" male tripod adapter if the stand has a 3/8\" stud."),
    dict(cat="Mechanical", item="Miniature ball bearings 3 × 7 × 3 mm (683ZZ), 10 pcs", search="683ZZ bearing",
         qty=1, lo=3, hi=5, src="AliExpress", stage=1, conf="E", plan="base", note="Spool/idler support (01, 02). Palm (D-029): 5 spools + 1 thumb idler = 6, leaving 4 spares."),
    dict(cat="Mechanical", item="1/4\"-20 hex nuts or tripod-mount inserts", search="1/4-20 nut / tripod screw insert",
         qty=1, lo=1, hi=3, src="AliExpress", stage=2, conf="E", plan="base", note="Stand mount: any camera tripod."),
    dict(cat="Mechanical", item="M4 stainless ball plungers, strong spring (≈ 12 N initial / 20+ N end force), body ≈ 10 mm",
         search="M4 ball plunger stainless steel heavy spring / TE-Co 69322", qty=4, lo=1.5, hi=4.9,
         src="AliExpress", stage=2, conf="S", plan="base",
         note="Thumb click-stop (D-030): 1 per thumb + spares. The thumb's hole is tapped M4 (3.3 mm drill) in PETG; the plunger body is ≈ 10 mm (TE-Co 69322 heavy, 2.5 mm ball). Fallback without a tap: a 3.5 mm pilot hole that the plunger thread-forms itself. High end: Kipp heavy-spring M4 × 9 mm plunger, $4.89 each at Zoro (search result). Low end is an estimate for a generic AliExpress plunger; those rarely state the spring force, so test the force on a scale (the end force of 20+ N is what holds opposition). Magnets for the Hall sensor are in the Hall line above."),
    dict(cat="Mechanical", item="Brass tube 3 mm OD × 2 mm ID (hollow pins for wires)", search="brass tube 3mm",
         qty=1, lo=3, hi=5, src="AliExpress", stage=2, conf="E", plan="opt", note="Phase 2 idea (05 §4)."),
    dict(cat="Mechanical", item="6061-T6 aluminium plate offcuts: 1/4 in (≈ 6 mm) ≈ 100 × 100 mm + 1/8 in (≈ 3 mm) ≈ 150 × 100 mm",
         search="6061 aluminum plate 6mm 100x100 / 3mm", qty=1, lo=10, hi=25, src="School shop stock, else AliExpress",
         stage=2, conf="E", plan="opt",
         note="The school has aluminium plate (alloy and thickness to check). Stand plate first; wrist and motor plates later; the shop teacher machines them (study 11 §5). Caliper the thickness (AL_STOCK_T)."),
    dict(cat="Mechanical", item="Two-part 5-minute epoxy, small syringe or tube (≈ 25 mL)", search="5 minute epoxy syringe",
         qty=1, lo=4, hi=8, src="School stock, else hardware store / AliExpress", stage=2, conf="E", plan="opt",
         note="Glues the thumb carrier's two printed pieces together (with two Ø2 × 3.5 pegs) and the Hall magnet; the school may already have it (check Q1). Price is an estimate."),
    # ------------------------------------------------------------ printing materials (study 11, D-025; outside the budget, D-002)
    dict(cat="Printing material", item="PETG filament 1.75 mm, 1 kg (Bambu X1E): the hand's structure",
         search="Bambu PETG Basic 1.75mm 1kg", qty=1, lo=15, hi=25, src="School stock, else Bambu store / AliExpress",
         stage=1, conf="E", plan="mat", note="The school has PETG (Ahaan, 2026-11-23): buy only if it runs out. Coupon, finger, palm, thumb, forearm shell (D-025)."),
    dict(cat="Printing material", item="PC (polycarbonate) filament 1.75 mm, 0.5–1 kg (X1E): spools + motor holders",
         search="Bambu PC filament 1.75mm", qty=1, lo=20, hi=35, src="School stock, else Bambu store / AliExpress",
         stage=1, conf="E", plan="mat", note="The school has PC or ASA (Ahaan, 2026-11-23): check which; ASA is the fallback. Parts touching motors (rules 19b-19c), and the thumb pulley."),
    dict(cat="Printing material", item="TPU 95A filament 1.75 mm, 0.5–1 kg (X1E): fingertip and palm pads",
         search="TPU 95A 1.75mm", qty=1, lo=15, hi=35, src="School stock, else Bambu store / AliExpress",
         stage=2, conf="E", plan="mat", note="The school has TPU (Ahaan, 2026-11-23): check it's 1.75 mm for the X1E, where the pads print (the S5 takes 2.85 mm)."),
    dict(cat="Printing material", item="PVA soluble support filament 2.85 mm, 350–750 g (Ultimaker S5)",
         search="Ultimaker PVA 2.85mm", qty=1, lo=35, hi=90, src="School stock, else UltiMaker reseller",
         stage=1, conf="E", plan="mat",
         note="Only for the thumb rig's palm block; tree supports are the free fallback. The S5 ships with 750 g of PVA."),
    # ------------------------------------------------------------ tools (only if the school lacks them)
    dict(cat="Tools (if needed)", item="Digital calipers", search="digital caliper 150mm", qty=1, lo=8, hi=20,
         src="AliExpress", stage=0, conf="E", plan="opt", note="Essential for T0/T1."),
    dict(cat="Tools (if needed)", item="Luggage scale + kitchen scale (1 g)", search="digital luggage scale / kitchen scale 0.1g",
         qty=1, lo=12, hi=20, src="AliExpress", stage=1, conf="E", plan="opt", note="Force tests."),
    dict(cat="Tools (if needed)", item="IR thermometer", search="IR thermometer gun", qty=1, lo=8, hi=15,
         src="AliExpress", stage=1, conf="E", plan="opt", note="T11 heat test."),
    dict(cat="Tools (if needed)", item="M4 hand tap (taper or plug) + 3.3 mm drill bit, for the thumb's ball-plunger hole in PETG",
         search="M4 x 0.7 hand tap + 3.3mm drill bit", qty=1, lo=3, hi=8, src="AliExpress", stage=2, conf="E", plan="opt",
         note="Needed only if the school has no M4 tap (open question Q13, item d); the aluminium-plate tap set below also covers it. Without a tap the plunger can thread-form itself in a 3.5 mm pilot hole. Price is an estimate."),
    dict(cat="Tools (if needed)", item="M3, M4 and 1/4\"-20 taps + tap drills (2.5 mm, 3.3 mm, #7) + tap handle", search="M3 M4 tap set / 1/4-20 tap",
         qty=1, lo=8, hi=15, src="AliExpress", stage=2, conf="E", plan="opt",
         note="Threads in the aluminium plates (study 11 §5). Check what the shop has (study 11 §9) before buying."),
]


CONFIGS = {
    "Base order": {"base"},
    "Base + genuine EMG upgrade": {"base", "emg_up"},
    "Base + both upgrades": {"base", "emg_up", "drv_up"},
}


def _in(b, plans):
    return b["plan"] in plans


def totals(plans):
    lo = hi = 0.0
    for b in BOM:
        if _in(b, plans):
            lo += b["qty"] * b["lo"]
            hi += b["qty"] * b["hi"]
    return lo, hi


def by_cat(plans):
    out = {}
    for b in BOM:
        if _in(b, plans):
            c = out.setdefault(b["cat"], [0.0, 0.0])
            c[0] += b["qty"] * b["lo"]
            c[1] += b["qty"] * b["hi"]
    return out


def markdown():
    lines = ["| Category | Item | Qty | Unit $ | Line $ | Supplier | Stage | Plan | Conf. | Note |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for b in BOM:
        u = f"{b['lo']:.2f}" if b["lo"] == b["hi"] else f"{b['lo']:.2f}–{b['hi']:.2f}"
        ln = b["qty"] * b["lo"], b["qty"] * b["hi"]
        l = f"{ln[0]:.0f}" if ln[0] == ln[1] else f"{ln[0]:.0f}–{ln[1]:.0f}"
        lines.append(f"| {b['cat']} | {b['item']} | {b['qty']} | {u} | {l} | {b['src']} | {b['stage']} | "
                     f"{b['plan']} | {b['conf']} | {b['note']} |")
    return "\n".join(lines)


def write_xlsx(path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "Parts list"
    hdr = ["Category", "Item", "What to search / part no.", "Qty", "Unit $ (low)", "Unit $ (high)",
           "Line $ (low)", "Line $ (high)", "Supplier", "Stage needed", "Plan", "Confidence", "Notes",
           "Ordered? (Y/N)", "Arrived? (date)", "Measured OK?"]
    ws.append(hdr)
    for c in range(1, len(hdr) + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="D9E2F3")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for i, b in enumerate(BOM, start=2):
        ws.append([b["cat"], b["item"], b["search"], b["qty"], b["lo"], b["hi"], None, None, b["src"],
                   b["stage"], b["plan"], b["conf"], b["note"], "", "", ""])
        ws.cell(row=i, column=7).value = f"=D{i}*E{i}"
        ws.cell(row=i, column=8).value = f"=D{i}*F{i}"
        for c in (5, 6, 7, 8):
            ws.cell(row=i, column=c).number_format = '"$"#,##0.00'
    n = len(BOM) + 1
    r = n + 2
    labels = list(CONFIGS.items())
    for j, (lab, plans) in enumerate(labels):
        row = r + j
        ws.cell(row=row, column=2).value = lab
        ws.cell(row=row, column=2).font = Font(bold=True)
        crit = "+".join(f'(K2:K{n}="{p}")' for p in sorted(plans))
        ws.cell(row=row, column=7).value = f"=SUMPRODUCT({crit},G2:G{n})"
        ws.cell(row=row, column=8).value = f"=SUMPRODUCT({crit},H2:H{n})"
        for c in (7, 8):
            ws.cell(row=row, column=c).number_format = '"$"#,##0.00'
            ws.cell(row=row, column=c).font = Font(bold=True)
    ws.cell(row=r + 4, column=2).value = ("Plan column: base = first order; emg_up / drv_up = upgrades bought only if "
                                         "tests T6 / T5 fail; alt = alternative and opt = only if the school lacks it; "
                                         "mat = printing material only if the school doesn't stock it (none of alt, opt, "
                                         "mat is in the totals; filament is outside the budget). Budget: $200–350 (D-002). "
                                         "Prices: V = verified, E = estimate; confirm listings before ordering.")
    widths = [13, 46, 34, 5, 9, 9, 9, 9, 15, 7, 7, 8, 48, 9, 11, 10]
    for c, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(c)].width = w
    for row in ws.iter_rows(min_row=2, max_row=n):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    wb.save(path)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--xlsx" in sys.argv:
        write_xlsx("docs/Odin_Pro_V1_Parts_List.xlsx")
        print("wrote docs/Odin_Pro_V1_Parts_List.xlsx")
    for name, plans in CONFIGS.items():
        lo, hi = totals(plans)
        print(f"{name:28s}: ${lo:,.0f} – ${hi:,.0f}  (mid ${0.5 * (lo + hi):,.0f})")
        if name == "Base order":
            for c, (a, b) in by_cat(plans).items():
                print(f"        {c:18s} ${a:6.0f} – ${b:6.0f}")
    print("Base order by when it's needed (stage) and supplier:")
    groups = {}
    for b in BOM:
        if b["plan"] != "base":
            continue
        key = ("AliExpress first order (stages 0-2)" if b["src"] == "AliExpress" and b["stage"] <= 2
               else "AliExpress, stage 3 items" if b["src"] == "AliExpress"
               else f"{b['src']} (stage {b['stage']})")
        g = groups.setdefault(key, [0.0, 0.0])
        g[0] += b["qty"] * b["lo"]
        g[1] += b["qty"] * b["hi"]
    for k, (a, c) in groups.items():
        print(f"        {k:40s} ${a:6.0f} – ${c:6.0f}")
    opt_lo = sum(b["qty"] * b["lo"] for b in BOM if b["plan"] == "opt")
    opt_hi = sum(b["qty"] * b["hi"] for b in BOM if b["plan"] == "opt")
    print(f"optional (tools, charger, brass tube, aluminium plate) if needed: ${opt_lo:,.0f} – ${opt_hi:,.0f}")
    mat_lo = sum(b["qty"] * b["lo"] for b in BOM if b["plan"] == "mat")
    mat_hi = sum(b["qty"] * b["hi"] for b in BOM if b["plan"] == "mat")
    print(f"printing material if the school stocks none (outside the budget, D-002): ${mat_lo:,.0f} – ${mat_hi:,.0f}")
    if "--md" in sys.argv:
        print(markdown())
