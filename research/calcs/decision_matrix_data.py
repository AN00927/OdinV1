"""Scores for the Phase 1 decision matrices (used by decision_matrix.py).

Every score is 1 (poor) .. 5 (excellent) with a one-line reason. Reasons point to
the trade-study file or calculation that backs them. Keep scores honest: if a
score is a judgement call rather than a measured fact, the reason says so.
"""


def register(add):
    register_sensing(add)
    register_electronics(add)
    register_placement(add)
    register_actuator(add)
    _register_mech(add)
    register_forearm(add)


def _register_mech(add):
    # ------------------------------------------------------------------ 03
    add(
        "segments",
        "Finger: how many joints bend",
        ["Customer needs", "Performance", "Product life", "Durability & maintenance",
         "Cost", "Buildability & schedule risk", "Aesthetics"],
        ["3 free joints", "2 joints + fixed tip", "3 joints, tip coupled", "1 motion: MCP-PIP linked"],
        {
            "3 free joints": {
                "Customer needs": (2, "pinch and key pressing unstable (finger keeps curling)"),
                "Performance": (2, "tip contact not statically determinate (calc §2)"),
                "Product life": (3, "12 joints to wear"),
                "Durability & maintenance": (3, "more guides, more parts"),
                "Cost": (4, "a few more pins"),
                "Buildability & schedule risk": (3, "needs joint stops tuned by trial"),
                "Aesthetics": (5, "matches the concept art"),
            },
            "2 joints + fixed tip": {
                "Customer needs": (4, "stable pinch and key press; still wraps a bottle"),
                "Performance": (4, "tip force = T·r_PIP/L, predictable (calc §2)"),
                "Product life": (4, "8 joints"),
                "Durability & maintenance": (5, "fewest parts"),
                "Cost": (5, "fewest pins"),
                "Buildability & schedule risk": (5, "simplest to build and tune"),
                "Aesthetics": (3, "3-segment look kept with a styled crease"),
            },
            "3 joints, tip coupled": {
                "Customer needs": (5, "human-like curl and stable pinch"),
                "Performance": (5, "determinate, natural curl"),
                "Product life": (3, "linkage wear"),
                "Durability & maintenance": (2, "linkage per finger"),
                "Cost": (4, "extra pins and links"),
                "Buildability & schedule risk": (2, "small linkages are hard to print and tune"),
                "Aesthetics": (5, "matches the concept art"),
            },
            "1 motion: MCP-PIP linked": {
                "Customer needs": (4, "repeatable fingertip path (good for keys) but no wrap-around"),
                "Performance": (5, "deterministic; used by i-Limb, bebionic and the low-cost Tact hand"),
                "Product life": (4, "link pins wear"),
                "Durability & maintenance": (3, "extra link and two pins per finger"),
                "Cost": (4, "extra pins"),
                "Buildability & schedule risk": (3, "linkage geometry to design; no spring tuning"),
                "Aesthetics": (3, "2-segment look with a styled tip"),
            },
        },
    )

    add(
        "joints",
        "Finger: joint type",
        ["Safety", "Performance", "Product life", "Durability & maintenance", "Size & weight",
         "Cost", "Buildability & schedule risk"],
        ["Steel pin joint", "TPU flexure", "Rolling contact"],
        {
            "Steel pin joint": {
                "Safety": (4, "knuckle gaps covered by the TPU skin"),
                "Performance": (5, "fixed pivot keeps the designed moment arm; stiff sideways"),
                "Product life": (4, "≈ 5 µm wear per 100k cycles (est.); keep PLA bearing stress < 5 MPa → Ø3 mm pins"),
                "Durability & maintenance": (5, "swap a pin or a phalanx in minutes"),
                "Size & weight": (4, "Ø3 mm pins fit a 15 mm finger (Ø2 mm if space forces it)"),
                "Cost": (5, "≈ $2 for a pack of pins"),
                "Buildability & schedule risk": (5, "PLA only, no tuning by trial"),
            },
            "TPU flexure": {
                "Safety": (5, "soft and forgiving"),
                "Performance": (2, "pivot drifts; floppy sideways; buckles under tip load"),
                "Product life": (2, "folding fatigue fine unloaded, but held bent it loses 29–38 % of its return force; a plain strip buckles at ≈ 27 N tendon load"),
                "Durability & maintenance": (2, "broken flexure = reprint, re-join two materials"),
                "Size & weight": (4, "compact"),
                "Cost": (5, "filament only"),
                "Buildability & schedule risk": (2, "thickness tuned by repeated TPU prints"),
            },
            "Rolling contact": {
                "Safety": (3, "pinch points; straps can fail"),
                "Performance": (4, "low friction, but harder to model"),
                "Product life": (3, "strap fatigue"),
                "Durability & maintenance": (3, "re-strap"),
                "Size & weight": (3, "needs side guides"),
                "Cost": (4, "filament + strap material"),
                "Buildability & schedule risk": (2, "precise curved faces + strap tensioning"),
            },
        },
    )

    add(
        "return",
        "Finger: how it opens (return spring)",
        ["Performance", "Product life", "Durability & maintenance", "Size & weight", "Cost",
         "Buildability & schedule risk"],
        ["Elastic cord", "Torsion springs", "TPU band", "Extensor tendon"],
        {
            "Elastic cord": {
                "Performance": (4, "long cord → low strain, near-constant force"),
                "Product life": (3, "rubber ages; replace yearly"),
                "Durability & maintenance": (5, "re-tension or replace in minutes"),
                "Size & weight": (5, "1–1.5 mm dorsal channel"),
                "Cost": (5, "≈ $3 for metres"),
                "Buildability & schedule risk": (5, "proven in e-NABLE / Flexy-Hand designs"),
            },
            "Torsion springs": {
                "Performance": (4, "force rises with angle"),
                "Product life": (4, "good if not over-bent"),
                "Durability & maintenance": (3, "tiny parts to swap"),
                "Size & weight": (3, "takes 4–5 mm of knuckle width"),
                "Cost": (4, "assortment box"),
                "Buildability & schedule risk": (3, "fiddly assembly"),
            },
            "TPU band": {
                "Performance": (2, "short band → ≈ 47 % strain; force fades"),
                "Product life": (2, "fatigue + relaxation"),
                "Durability & maintenance": (3, "reprint"),
                "Size & weight": (4, "thin"),
                "Cost": (5, "filament"),
                "Buildability & schedule risk": (3, "tuning by trial"),
            },
            "Extensor tendon": {
                "Performance": (5, "opens actively; no spring force to beat"),
                "Product life": (4, "line wear"),
                "Durability & maintenance": (3, "two tendons to keep tensioned"),
                "Size & weight": (4, "second tendon path"),
                "Cost": (5, "line only"),
                "Buildability & schedule risk": (2, "needs equal moment arms front/back or slack appears"),
            },
        },
    )

    # ------------------------------------------------------------------ 04
    add(
        "thumb",
        "Thumb: how it swings into position",
        ["Safety", "Customer needs", "Performance", "Durability & maintenance", "Size & weight",
         "Cost", "Buildability & schedule risk", "Ergonomics"],
        ["Passive, 2 detents + sensor", "Powered rotation", "Fixed opposed"],
        {
            "Passive, 2 detents + sensor": {
                "Safety": (4, "no extra motor"),
                "Customer needs": (4, "pinch, tripod and key grip"),
                "Performance": (4, "firmware knows the position (Hall sensor)"),
                "Durability & maintenance": (4, "detent may wear; reprintable"),
                "Size & weight": (4, "pivot + detent only in the thenar"),
                "Cost": (5, "≈ $1"),
                "Buildability & schedule risk": (4, "hollow pivot + detent to design"),
                "Ergonomics": (3, "user moves it with the sound hand"),
            },
            "Powered rotation": {
                "Safety": (3, "extra moving part near the palm"),
                "Customer needs": (5, "automatic grip changes"),
                "Performance": (4, "same grips, faster switching"),
                "Durability & maintenance": (2, "motor + wiring in the thenar"),
                "Size & weight": (2, "6th drive"),
                "Cost": (2, "+$5–10 plus a driver channel"),
                "Buildability & schedule risk": (1, "hardest packaging problem in the hand"),
                "Ergonomics": (5, "no manual step"),
            },
            "Fixed opposed": {
                "Safety": (4, "simple"),
                "Customer needs": (2, "no key/lateral grip"),
                "Performance": (3, "pinch and tripod only"),
                "Durability & maintenance": (5, "nothing to wear"),
                "Size & weight": (5, "smallest"),
                "Cost": (5, "free"),
                "Buildability & schedule risk": (5, "simplest"),
                "Ergonomics": (4, "nothing to set"),
            },
        },
    )


def register_sensing(add):
    # ------------------------------------------------------------------ 05
    add(
        "emg_channels",
        "Muscle sensors: how many channels",
        ["Customer needs", "Performance", "Durability & maintenance", "Cost",
         "Buildability & schedule risk", "Ergonomics"],
        ["2 channels (flexor + extensor)", "4 channels (two pairs)"],
        {
            "2 channels (flexor + extensor)": {
                "Customer needs": (4, "proportional open/close + grip patterns: the clinical standard"),
                "Performance": (4, "two strong, well-separated sites"),
                "Durability & maintenance": (4, "fewer leads and electrodes"),
                "Cost": (5, "half the sensors and electrodes"),
                "Buildability & schedule risk": (5, "simplest calibration and firmware"),
                "Ergonomics": (4, "6 electrodes to place"),
            },
            "4 channels (two pairs)": {
                "Customer needs": (4, "independent thumb only if a clean thumb site exists (unproven)"),
                "Performance": (3, "crosstalk risk between close-together forearm muscles"),
                "Durability & maintenance": (3, "twice the leads"),
                "Cost": (2, "double the sensor cost"),
                "Buildability & schedule risk": (2, "4-site calibration, crosstalk tuning"),
                "Ergonomics": (2, "12 electrodes; longer set-up"),
            },
        },
    )

    add(
        "emg_sensor",
        "Muscle sensors: which board",
        ["Safety", "Customer needs", "Performance", "Durability & maintenance", "Size & weight",
         "Cost", "Buildability & schedule risk"],
        ["A: MyoWare 2 (genuine)", "B: Muscle BioAmp", "C: AliExpress clones"],
        {
            "A: MyoWare 2 (genuine)": {
                "Safety": (5, "single 3.3 V supply, documented"),
                "Customer needs": (5, "reliable control is the whole point of the hand"),
                "Performance": (5, "hardware envelope, adjustable gain, CMRR 140 dB"),
                "Durability & maintenance": (4, "known part, re-orderable"),
                "Size & weight": (3, "37.6 × 35.9 mm"),
                "Cost": (2, "≈ $43 each"),
                "Buildability & schedule risk": (5, "electrodes snap on; many examples"),
            },
            "B: Muscle BioAmp": {
                "Safety": (5, "3.3 V, documented"),
                "Customer needs": (4, "good, needs firmware envelope"),
                "Performance": (4, "raw only; fixed gain 2420"),
                "Durability & maintenance": (4, "documented"),
                "Size & weight": (4, "47 × 14 mm"),
                "Cost": (3, "≈ $29 each"),
                "Buildability & schedule risk": (3, "stock + shipping uncertain; more firmware"),
            },
            "C: AliExpress clones": {
                "Safety": (4, "unknown build quality; avoid the ± supply type"),
                "Customer needs": (3, "may be noisy"),
                "Performance": (3, "varies by batch"),
                "Durability & maintenance": (3, "inconsistent replacements"),
                "Size & weight": (3, "similar"),
                "Cost": (5, "≈ $8–15 each"),
                "Buildability & schedule risk": (3, "test each one; may need replacing"),
            },
        },
    )

    add(
        "contact",
        "Touch and grip-force sensing",
        ["Safety", "Customer needs", "Performance", "Durability & maintenance", "Cost",
         "Buildability & schedule risk"],
        ["Motor current + fingertip pads", "Motor current only", "Fingertip pads only"],
        {
            "Motor current + fingertip pads": {
                "Safety": (5, "current limits stop crushing and stalls; pads catch light touch"),
                "Customer needs": (5, "buzz feedback scales with fingertip force"),
                "Performance": (5, "contact anywhere on the finger + tip force levels"),
                "Durability & maintenance": (3, "pad tails can break at the tip"),
                "Cost": (3, "≈ $10–20 of pads"),
                "Buildability & schedule risk": (3, "pad pocket + wiring in each finger"),
            },
            "Motor current only": {
                "Safety": (4, "stall and crush protection"),
                "Customer needs": (3, "coarse feedback only"),
                "Performance": (3, "tendon friction hides light touches"),
                "Durability & maintenance": (5, "nothing in the fingers"),
                "Cost": (5, "needed anyway"),
                "Buildability & schedule risk": (4, "firmware only"),
            },
            "Fingertip pads only": {
                "Safety": (3, "no stall protection"),
                "Customer needs": (4, "good tip feedback"),
                "Performance": (3, "misses palm and side contacts in a power grasp"),
                "Durability & maintenance": (3, "pad tails"),
                "Cost": (4, "pads only"),
                "Buildability & schedule risk": (4, "simple dividers"),
            },
        },
    )


def register_electronics(add):
    # ------------------------------------------------------------------ 06
    add(
        "mcu",
        "Microcontroller",
        ["Safety", "Performance", "Durability & maintenance", "Size & weight", "Cost",
         "Buildability & schedule risk"],
        ["ESP32-S3 DevKitC-1 (N8R2/N8)", "WeAct RP2350B", "Teensy 4.1", "Classic ESP32"],
        {
            "ESP32-S3 DevKitC-1 (N8R2/N8)": {
                "Safety": (5, "Bluetooth logging: no mains-powered laptop wired to the wearer"),
                "Performance": (4, "4 hardware encoder counters + 1 by interrupt; ADC OK after calibration"),
                "Durability & maintenance": (4, "common board; spares $6–9"),
                "Size & weight": (3, "≈ 63–70 × 26 mm"),
                "Cost": (5, "$6–9"),
                "Buildability & schedule risk": (4, "Arduino IDE; tight pin budget (2 spare)"),
            },
            "WeAct RP2350B": {
                "Safety": (4, "needs an add-on Bluetooth module for untethered logging"),
                "Performance": (4, "all 5 encoders in PIO hardware; 8 ADC inputs"),
                "Durability & maintenance": (4, "cheap spares"),
                "Size & weight": (4, "41 × 41 mm"),
                "Cost": (5, "$4 + $3 Bluetooth module"),
                "Buildability & schedule risk": (3, "Arduino support for this board unconfirmed"),
            },
            "Teensy 4.1": {
                "Safety": (3, "USB only: laptop tethered to the wearer unless a module is added"),
                "Performance": (5, "fast; 18 analog pins, no mux needed"),
                "Durability & maintenance": (4, "well supported"),
                "Size & weight": (4, "61 × 18 mm"),
                "Cost": (1, "$31.50, not on AliExpress"),
                "Buildability & schedule risk": (5, "plenty of pins; mature libraries"),
            },
            "Classic ESP32": {
                "Safety": (5, "Bluetooth logging"),
                "Performance": (3, "8 encoder counters but worse ADC"),
                "Durability & maintenance": (4, "common"),
                "Size & weight": (3, "≈ 52 × 28 mm"),
                "Cost": (5, "$3–5"),
                "Buildability & schedule risk": (2, "too few pins without an I/O expander"),
            },
        },
    )

    add(
        "drivers",
        "Motor drivers and per-motor current sensing",
        ["Safety", "Performance", "Durability & maintenance", "Size & weight", "Cost",
         "Buildability & schedule risk"],
        ["DRV8833 + shunt/op-amp/mux", "Pololu DRV8876 (current out + limit)",
         "DRV8833 + duty/speed estimate"],
        {
            "DRV8833 + shunt/op-amp/mux": {
                "Safety": (3, "no hardware current limit; firmware limits only"),
                "Performance": (4, "per-motor current; reading ∝ duty, marginal at 20 % duty"),
                "Durability & maintenance": (3, "≈ 30 hand-soldered analog parts"),
                "Size & weight": (3, "perfboard area"),
                "Cost": (5, "≈ $12 for 5 + sensing"),
                "Buildability & schedule risk": (2, "analog noise next to 20 kHz PWM to debug"),
            },
            "Pololu DRV8876 (current out + limit)": {
                "Safety": (5, "adjustable hardware current limit even if firmware hangs"),
                "Performance": (5, "continuous current signal, ±5 %, no ÷duty"),
                "Durability & maintenance": (4, "plug-in modules"),
                "Size & weight": (4, "15 × 18 mm each"),
                "Cost": (2, "≈ $41 + shipping, not AliExpress"),
                "Buildability & schedule risk": (5, "simplest wiring and firmware"),
            },
            "DRV8833 + duty/speed estimate": {
                "Safety": (3, "firmware limits; one bus current sensor for a total-current check"),
                "Performance": (3, "stall current = duty × V ÷ R, ±20 % with winding heat; tip pads close the loop"),
                "Durability & maintenance": (4, "few parts"),
                "Size & weight": (5, "smallest"),
                "Cost": (5, "≈ $8–10"),
                "Buildability & schedule risk": (4, "simple wiring; model tuned on the bench"),
            },
        },
    )

    add(
        "battery",
        "Battery",
        ["Safety", "Customer needs", "Performance", "Durability & maintenance", "Size & weight",
         "Cost", "Buildability & schedule risk"],
        ["2S 18650 (genuine) + BMS", "2S LiPo pouch + BMS", "5 × NiMH AA"],
        {
            "2S 18650 (genuine) + BMS": {
                "Safety": (4, "steel-cased cells resist puncture; BMS + fuse"),
                "Customer needs": (5, "light enough for a later strap-on"),
                "Performance": (5, "runs 6 V motors directly; high current"),
                "Durability & maintenance": (4, "long cell life; standard size"),
                "Size & weight": (4, "≈ 37 × 19 × 70 mm, ≈ 95 g"),
                "Cost": (3, "≈ $30–40 with spares and ground shipping"),
                "Buildability & schedule risk": (3, "pack must be welded or use tabbed cells; US vendor"),
            },
            "2S LiPo pouch + BMS": {
                "Safety": (3, "pouch can be punctured or swell; needs a charging bag"),
                "Customer needs": (5, "light"),
                "Performance": (5, "high current"),
                "Durability & maintenance": (3, "puffs with age or abuse"),
                "Size & weight": (4, "flat ≈ 70 × 35 × 15 mm"),
                "Cost": (4, "≈ $15–25 from AliExpress brand stores"),
                "Buildability & schedule risk": (4, "ready-made pack with balance lead"),
            },
            "5 × NiMH AA": {
                "Safety": (5, "safest chemistry; no BMS needed"),
                "Customer needs": (4, "heavier for a strap-on"),
                "Performance": (3, "sags at 4–5 A; 5 V rail needs a buck-boost"),
                "Durability & maintenance": (4, "swap cells"),
                "Size & weight": (2, "≈ 135 g, bulky"),
                "Cost": (4, "≈ $15–20 (charger likely at school)"),
                "Buildability & schedule risk": (4, "holder + charger"),
            },
        },
    )


def register_placement(add):
    # ------------------------------------------------------------------ 02
    add(
        "placement",
        "Where the finger drives go",
        ["Safety", "Customer needs", "Performance", "Product life", "Durability & maintenance",
         "Size & weight", "Cost", "Buildability & schedule risk"],
        ["Palm: N20 lengthwise + 90° idlers", "Palm: right-angle worm N20s", "Forearm drive module + sheaths"],
        {
            "Palm: N20 lengthwise + 90° idlers": {
                "Safety": (3, "motor heat inside a closed PLA palm (PLA creeps at 40 °C)"),
                "Customer needs": (5, "self-contained hand fits any residual-limb length (commercial practice)"),
                "Performance": (4, "short tendon path; bearing idlers; spool size limited by the 26 mm palm"),
                "Product life": (3, "heat near load-bearing PLA"),
                "Durability & maintenance": (2, "motors buried in the palm; ≈ 30 wires cross the wrist"),
                "Size & weight": (3, "≈ 80 g more at the end of the arm; palm interior full"),
                "Cost": (4, "idler bearings"),
                "Buildability & schedule risk": (2, "4 motors + thumb pivot + idlers + pad wiring in 85 × 92 × 26 mm"),
            },
            "Palm: right-angle worm N20s": {
                "Safety": (4, "holds without current, so less heat"),
                "Customer needs": (5, "self-contained hand"),
                "Performance": (2, "worm efficiency ≈ 30–40 %: slower and more current while moving"),
                "Product life": (3, "worm wear; heat while moving"),
                "Durability & maintenance": (2, "buried in the palm"),
                "Size & weight": (2, "worm gearboxes are bulkier"),
                "Cost": (3, "worm units cost more"),
                "Buildability & schedule risk": (2, "tight packaging"),
            },
            "Forearm drive module + sheaths": {
                "Safety": (4, "heat kept away from the hand and from load-bearing PLA"),
                "Customer needs": (3, "right for the stand and a bypass rig; a long residual limb needs a palm drive (V2)"),
                "Performance": (4, "room for bearings and the best spool; straight sheaths ≈ 94 % efficient"),
                "Product life": (4, "cool motors; serviceable"),
                "Durability & maintenance": (5, "open a hatch to swap a motor; the hand detaches"),
                "Size & weight": (4, "hand ≈ 80 g lighter; forearm a little longer"),
                "Cost": (4, "a few $ of PTFE tube"),
                "Buildability & schedule risk": (5, "simple hand; drive module tested on its own in Stage 1"),
            },
        },
    )


def register_actuator(add):
    # ------------------------------------------------------------------ 01
    add(
        "actuator",
        "Finger actuator",
        ["Safety", "Performance", "Product life", "Durability & maintenance", "Size & weight", "Cost",
         "Buildability & schedule risk"],
        ["Generic N20 + encoder + spool", "Pololu HPCB N20 + encoder", "Feetech bus servo (SCS2332)",
         "MG996R servo", "N20 lead screw", "N20 worm"],
        {
            "Generic N20 + encoder + spool": {
                "Safety": (4, "low voltage; not self-locking, so an unpowered hand can be opened"),
                "Performance": (3, "≈ 0.42 W at 6 V: ≈ 0.9–1.2 s close, or ≈ 0.7 s closing at 7.4 V; ±30 % between sellers"),
                "Product life": (3, "brass gears strip at stall (needs limits); brushes wear faster above 6 V"),
                "Durability & maintenance": (5, "$5 spares from many sellers, standard size"),
                "Size & weight": (5, "12 × 10 × ≈ 40 mm, 15 g"),
                "Cost": (5, "≈ $4–8 with encoder"),
                "Buildability & schedule risk": (4, "same path as X-Limb and Dextra; encoder + driver per motor"),
            },
            "Pololu HPCB N20 + encoder": {
                "Safety": (4, "as generic"),
                "Performance": (5, "1.0–1.2 W: 0.5–0.7 s at 40 N; consistent unit to unit"),
                "Product life": (4, "long-life carbon brushes; published gearbox limit"),
                "Durability & maintenance": (4, "US vendor, consistent"),
                "Size & weight": (5, "same size"),
                "Cost": (1, "≈ $20–45 each"),
                "Buildability & schedule risk": (4, "documented"),
            },
            "Feetech bus servo (SCS2332)": {
                "Safety": (4, "torque limit set inside the servo"),
                "Performance": (4, "4.5 kg·cm, fast; holds actively (0.4–0.85 A); 'load' is uncalibrated"),
                "Product life": (3, "heat while holding; gear material unverified"),
                "Durability & maintenance": (4, "one part per finger"),
                "Size & weight": (4, "32 × 12 × 27.5 mm, 20 g"),
                "Cost": (3, "≈ $12–20 + adapter + 6 V 5 A rail (prices unverified)"),
                "Buildability & schedule risk": (4, "no encoders or drivers, but a new bus and rewritten docs"),
            },
            "MG996R servo": {
                "Safety": (3, "no feedback, so force can't be limited well; 1.4 A stall"),
                "Performance": (3, "strong but no position or force feedback"),
                "Product life": (3, "clone quality varies"),
                "Durability & maintenance": (4, "cheap spares"),
                "Size & weight": (1, "55 g each, 41 × 20 × 43 mm"),
                "Cost": (5, "≈ $3–5"),
                "Buildability & schedule risk": (4, "simple PWM"),
            },
            "N20 lead screw": {
                "Safety": (3, "self-locking: the hand stays shut if power dies (needs a release)"),
                "Performance": (2, "≈ 2–4 s close with generic motors"),
                "Product life": (3, "nut wear; side-load sensitive"),
                "Durability & maintenance": (3, "guide rail parts"),
                "Size & weight": (3, "70–80 mm long each"),
                "Cost": (4, "≈ $3–6 + rail"),
                "Buildability & schedule risk": (2, "carriage and guide rail to design"),
            },
            "N20 worm": {
                "Safety": (3, "self-locking (same release issue)"),
                "Performance": (1, "too weak or too slow at N20 size"),
                "Product life": (3, "worm wear"),
                "Durability & maintenance": (4, "cheap"),
                "Size & weight": (4, "small"),
                "Cost": (4, "≈ $3–8"),
                "Buildability & schedule risk": (3, "right-angle output helps packaging"),
            },
        },
    )


def register_forearm(add):
    # ------------------------------------------------------------------ 10 (Phase 2, provisional)
    add(
        "forearm",
        "Forearm layout (study 10, provisional: motor sizes not yet measured)",
        ["Safety", "Customer needs", "Performance", "Durability & maintenance", "Size & weight", "Cost",
         "Buildability & schedule risk", "Ergonomics", "Aesthetics"],
        ["A: drives at the wrist, bays in a row", "B: service bay, drives behind it, battery over boards",
         "C: drives lengthwise at the wrist"],
        {
            "A: drives at the wrist, bays in a row": {
                "Safety": (4, "motors and battery in separate bays; hatch for the cells"),
                "Customer needs": (3, "≈ 59 mm drive block right at the wrist: wrist ≈ 4–5 mm wider than Ahaan's"),
                "Performance": (4, "tendons leave the spools straight toward the wrist"),
                "Durability & maintenance": (3, "tendon couplers and adjusters move into the palm base: open the palm to detach the hand"),
                "Size & weight": (3, "bays in a row use ≈ 228 of 230 mm: no spare room for upgrades"),
                "Cost": (5, "same parts as B"),
                "Buildability & schedule risk": (3, "palm base must hold couplers + fan-out + thumb route"),
                "Ergonomics": (3, "USB and battery each need their own opening along the forearm"),
                "Aesthetics": (2, "bulge at the wrist, where a real forearm is slimmest"),
            },
            "B: service bay, drives behind it, battery over boards": {
                "Safety": (4, "firewall between motors and cells; drivers far from the motors"),
                "Customer needs": (4, "human-sized except a ≈ 4 mm flare over the drive bay (Ahaan allows +10)"),
                "Performance": (4, "front drives straight; rear drives slope through a 12 mm lane and turn 13–17° at the comb"),
                "Durability & maintenance": (5, "one cover opens couplers, adjusters and drives; hand detaches from the forearm side"),
                "Size & weight": (4, "fits 230 mm with spare room; heavy cells mid-forearm"),
                "Cost": (5, "same parts as A"),
                "Buildability & schedule risk": (4, "boards under the battery need a wiring plan; S5 prints each shell half in one piece"),
                "Ergonomics": (4, "battery hatch on top; USB and EMG plug near the elbow; switch above the wrist"),
                "Aesthetics": (4, "natural taper with a gentle flare behind the wrist"),
            },
            "C: drives lengthwise at the wrist": {
                "Safety": (4, "as B"),
                "Customer needs": (4, "slimmest wrist (≈ 55–60 mm possible)"),
                "Performance": (3, "a 90° bearing idler per tendon plus converging bends (≈ 5 % more loss)"),
                "Durability & maintenance": (4, "drives reachable; 5 more bearings to align"),
                "Size & weight": (4, "slim, but ≈ 66 mm long and ≈ 42 mm tall at the wrist"),
                "Cost": (4, "+5 idler bearings and pins"),
                "Buildability & schedule risk": (2, "new drive geometry the Stage 1 rig doesn't test; tendon walks across the idler"),
                "Ergonomics": (4, "as B"),
                "Aesthetics": (5, "closest to a real wrist"),
            },
        },
    )
