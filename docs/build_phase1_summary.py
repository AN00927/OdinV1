"""Builds docs/Odin_Pro_V1_Phase1_Architecture.docx (team-facing Phase 1 summary).

Run from the repo root:
    python -I docs/figures/make_phase1_figures.py          # figures (needs matplotlib)
    uv run --no-project --python 3.12 --with python-docx python docs/build_phase1_summary.py

Scores and costs are read from research/calcs/ so the document always matches the
analysis. Edit the text here, not in Word.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "research", "calcs"))

import bom  # noqa: E402
import decision_matrix as dm  # noqa: E402
from docx_helpers import (bullets, decision_box, figure, glossary, heading, new_document,  # noqa: E402
                          numbered, para, plain_terms, save, table, unsure_box)

dm.load()


def scores(name, notes):
    """Option | score | one-line note, best first."""
    m = dm.MATRICES[name]
    t = dm.totals(m, dm.WEIGHTS)
    best = max(t, key=t.get)
    max_total = sum(5 * dm.WEIGHTS[c] for c in m["criteria"])
    rows = []
    for o in sorted(t, key=t.get, reverse=True):
        rows.append([("✔ " if o == best else "") + o, f"{t[o]:.0f} / {max_total}", notes.get(o, "")])
    return rows


def matrix_table(doc, name, notes):
    table(doc, ["Option", "Weighted score", "In one line"], scores(name, notes), widths_in=[2.2, 1.1, 3.4])


def money(lo, hi):
    return f"${lo:,.0f} – ${hi:,.0f}"


doc = new_document(
    "Odin Pro V1 — Architecture Decisions and Parts Plan",
    "What the hand is made of, why we chose it, and what we buy first",
    "Odin Pro V1 team: Ahaan, Dom, Vivek, Jan · 21 November 2026 · Status: proposed, for team review",
)

# ------------------------------------------------------------------ summary
heading(doc, "1. Summary")
plain_terms(doc, "Odin Pro V1 is a muscle-controlled prosthetic hand with two modes. Each finger and the "
            "thumb has its own small gear motor that pulls a cord (a tendon) to bend it, and a stretchy cord "
            "on the back straightens it again. The motors, battery and electronics live in the forearm, so the "
            "hand itself is light and simple. Two sensors on the wearer's forearm read the muscles that open and "
            "close a real hand. A button switches between General mode (strong whole-hand grip) and Fine mode "
            "(faster, gentler finger control for keys, buttons and small objects). Fingertip pads and the "
            "motors themselves sense touch, and a small buzzer tells the wearer how hard the hand is gripping.")
para(doc, "**The main choices:**")
bullets(doc, [
    "**Motors:** one generic 6 V \"N20\" gear motor with a turn-counting sensor (encoder) per digit, winding "
    "its tendon onto a small reel (spool). These cost about $5 each.",
    "**Where they go:** in a drive module in the forearm, just behind the wrist. Tendons run through smooth "
    "plastic tubes across the wrist, which does not rotate.",
    "**Fingers:** two bending joints on steel pins, with the last joint fixed at a slight curl. One design is "
    "used for all four fingers, and each can be swapped.",
    "**Thumb:** clicks between two positions (beside the index finger or facing the fingers), set by the other "
    "hand; a motor bends it. It is built first locked facing the fingers.",
    "**Muscle sensors:** two (one for closing, one for opening), as most real myoelectric hands use.",
    "**Electronics:** an ESP32-S3 microcontroller, one small driver board per motor, Bluetooth for logging test "
    "data; a 2-cell lithium-ion battery with a protection board and fuse.",
    f"**Cost:** the first order is about {money(*bom.totals({'base'}))}, most likely around $300, inside the "
    "$350 budget but with little to spare. We buy the cheaper version of two parts first and upgrade only if a "
    "test shows we need to.",
])
figure(doc, os.path.join(ROOT, "docs", "figures", "system_block_diagram.png"), 6.4,
       "Figure 1. What connects to what (concept, not to scale).")

# ------------------------------------------------------------------ glossary
heading(doc, "2. Words used in this document")
glossary(doc, [
    ("EMG (myoelectric)", "The small electrical signal a muscle makes when it tightens. Sticky electrodes on the skin pick it up; a \"myoelectric\" hand is controlled by it."),
    ("Tendon", "The pulling cord inside each finger: braided fishing line made of UHMWPE (\"Dyneema\"), which is very strong and barely stretches."),
    ("Spool", "The small reel on the motor shaft that winds the tendon in."),
    ("Gear motor, N20", "A small electric motor with a gearbox. \"N20\" is a standard size: about 12 × 10 mm in cross-section."),
    ("Gear ratio (1:250)", "The motor spins 250 times for each turn of the output shaft. A higher ratio gives more force but less speed."),
    ("Encoder", "A magnet and sensors on the motor that send pulses as it turns, so the program knows how far each finger has moved."),
    ("Stall", "A motor pushing but not turning. Current and heat are highest there, and small gearboxes can be damaged."),
    ("MCP / PIP / DIP", "The finger joints: knuckle (where the finger meets the palm), middle joint, and the joint nearest the tip."),
    ("Moment arm", "How far the tendon runs from a joint's pivot. Joint turning force (torque) = tendon pull × moment arm."),
    ("Underactuated", "Fewer motors than joints. One tendon bends two joints, and the finger's shape settles around the object by itself."),
    ("PTFE tube (sheath)", "A slippery plastic tube the tendon slides through, like a bicycle brake cable."),
    ("Microcontroller (MCU)", "The small computer that runs the control program. Ours is an ESP32-S3."),
    ("Motor driver (H-bridge)", "The switching circuit that lets the microcontroller run a motor forwards or backwards at any speed."),
    ("PWM", "Switching power on and off very fast; the fraction of \"on\" time sets the average voltage a motor sees."),
    ("Duty", "That fraction of \"on\" time, from 0 to 100 %."),
    ("FSR / fingertip pad", "A thin pad whose electrical resistance drops when pressed, used to sense touch and force."),
    ("Haptic feedback", "Information given to the wearer through touch; here, a small vibration motor."),
    ("2S Li-ion, BMS", "Two lithium-ion cells in series (7.2 V nominal), and the protection board that stops over-charging, over-draining and short circuits."),
    ("Decision matrix", "A table that scores each option against weighted criteria, so a choice can be explained and checked."),
    ("Bench test", "A measured experiment on the workbench, with a pass number decided before the test."),
])

# ------------------------------------------------------------------ method
heading(doc, "3. How we decided")
plain_terms(doc, "For every big choice we listed the realistic options, scored each from 1 (poor) to 5 (excellent) "
            "against the criteria our team ranked at the start of the project, and added up the weighted scores. "
            "Then we checked whether the winner would change if any one criterion mattered half as much or twice as "
            "much. If it wouldn't, the choice is solid. If it would, we say so and plan around it.")
table(doc, ["Criterion", "Weight", "Why this weight"], [
    ["Safety (incl. legal, ethical)", "5", "Ranked first by the team"],
    ["Customer needs", "5", "Ranked second"],
    ["Performance", "4", "Ranked third"],
    ["Buildability and schedule risk", "4", "Added: the expert advised building the simplest working version first, and we have about six months"],
    ["Product life", "3", "Ranked fourth"],
    ["Durability and maintenance", "3", "Ranked fifth"],
    ["Size and weight", "3", "Ranked sixth"],
    ["Cost", "3", "Ranked tenth by the team, raised because the budget is fixed at $200–350 and we want the lowest cost that works"],
    ["Ergonomics", "2", "Ranked eighth"],
    ["Aesthetics", "1", "Ranked seventh, but rarely decides an internal part"],
], widths_in=[2.0, 0.7, 4.0])
para(doc, "Not every criterion applies to every decision; each matrix uses the ones that do. The full matrices, "
     "with a reason for every score, are in the project repository (research/trade-studies).", italic=True, size=9.5)

# ------------------------------------------------------------------ decisions
heading(doc, "4. The decisions")

heading(doc, "4.1 Finger motors", 2)
plain_terms(doc, "Each digit gets a cheap, small gear motor with a turn counter. It winds the tendon onto a reel "
            "3–3.5 mm in radius. The reel sits on its own small bearing, so the motor shaft only has to turn it, not "
            "carry the tendon's pull.")
para(doc, "**What a finger needs:** about 35–40 N of tendon pull for a short squeeze (about 30 N reaches the "
     "finger after friction), 20–25 mm of tendon travel, and a full close in about 0.7–1 second.")
matrix_table(doc, "actuator", {
    "Generic N20 + encoder + spool": "$4–8 each; strong enough at a small reel; ±30 % variation between sellers",
    "Pololu HPCB N20 + encoder": "Twice the power and consistent, but $20–45 each",
    "Feetech bus servo (SCS2332)": "All-in-one with feedback; holds by drawing current; unverified price",
    "MG996R servo": "Strong and cheap but 55 g each, with no feedback",
    "N20 worm": "Holds without power, but too weak or slow at this size",
    "N20 lead screw": "Holds without power, but 2–4 s to close",
})
bullets(doc, [
    "**Why:** cheapest, smallest, easiest to replace, and used by other low-cost hands (X-Limb, Dextra).",
    "**Close call:** the Pololu motor would win if performance counted double or cost counted half. So it is our "
    "upgrade for any single digit that falls short in testing (for example the thumb), not for all five.",
    "**We buy two gearings, five of each:** about 1:150 (faster) and about 1:250 (stronger). The first finger test "
    "picks the winner. The other five become spares and test pieces. Motors take weeks to arrive, so spares are cheap insurance.",
])
unsure_box(doc, "Generic motor strength varies by seller (±30 %), no seller publishes the gearbox's breaking point "
           "(we assume 1.5 kg·cm), and we don't know whether the gearbox holds a grip with the power off. "
           "Tests T2 and T3 measure all three on the first finger rig. If closing is too slow at 6 V, we may let "
           "the motors run at up to 7.4 V while closing, trading some brush life for speed (a team decision).")

heading(doc, "4.2 Where the motors go", 2)
plain_terms(doc, "All five motors sit together in the forearm, just behind the wrist. Each tendon runs through its "
            "own slippery tube straight across the wrist, which doesn't rotate, into the hand. The hand has no "
            "motors in it, so it is lighter, simpler to print, and easy to take off.")
matrix_table(doc, "placement", {
    "Forearm drive module + sheaths": "Simple, light hand; easy to service; heat kept away from the hand",
    "Palm: N20 lengthwise + 90° idlers": "Self-contained hand, but very tight in a 26 mm thick palm",
    "Palm: right-angle worm N20s": "Holds without power, but slow and bulky",
})
bullets(doc, [
    "Only about 12 wires cross the wrist (fingertip pads and thumb sensor) instead of about 30.",
    "Motor heat stays away from the hand's load-bearing PLA, which starts to creep (slowly bend) above about 40 °C.",
    "**Honest limit:** a real user with a long residual limb has no room in the forearm. This layout suits our stand "
    "demo and a strap-on test rig. A later version would move small motors into the palm. The hand connects to "
    "the motors only through the tendons, so the same fingers and palm can be reused.",
])
figure(doc, os.path.join(ROOT, "docs", "figures", "forearm_layout.png"), 6.4,
       "Figure 2. Forearm layout, side view (concept; Phase 2 sets the real dimensions).")

heading(doc, "4.3 Fingers", 2)
plain_terms(doc, "Each finger has two joints that bend, the knuckle and the middle joint, on steel pins like door "
            "hinges. The tip segment is fixed at a slight curl, about 20°, as on most commercial hands. One tendon "
            "on the palm side pulls the finger closed, and an elastic cord on the back pulls it open.")
matrix_table(doc, "segments", {
    "2 joints + fixed tip": "Steady pinch and key press; still wraps around a bottle; fewest parts",
    "1 motion: MCP-PIP linked": "Same path every time; used by commercial hands; more parts. Our fallback",
    "3 joints, tip coupled": "Most human-like, but small linkages are hard to print",
    "3 free joints": "With one tendon, the fingertip can't push steadily: the finger keeps curling",
})
matrix_table(doc, "joints", {
    "Steel pin joint": "Exact pivot, stiff sideways, cheap, easy to repair",
    "TPU flexure": "Soft, but its springiness fades when held bent and it buckles under tendon load",
    "Rolling contact": "Low friction but complex to build",
})
bullets(doc, [
    "**Why a fixed tip:** with three free joints and one tendon, a fingertip push can't be balanced, so the finger "
    "keeps curling until a joint hits its stop. With two free joints the fingertip force is predictable: "
    "tendon pull × middle-joint moment arm ÷ length of the tip section. About 30 N of pull gives about 3.4 N at the "
    "fingertip.",
    "**Pins are 3 mm steel** where they fit, to keep the pressure on the printed plastic low enough that it doesn't "
    "slowly deform.",
    "**Friction matters most inside the finger.** A fully bent finger wraps its tendon through about 180°. Over "
    "bare printed plastic, half the pull could be lost, so every bend gets a PTFE liner or a polished steel pin.",
    "The three-segment look from our concept art is kept with a styled crease on the tip piece.",
])
unsure_box(doc, "How evenly the finger curls each time (test T5; if the fingertip lands more than about ±2 mm apart "
           "between closes, we switch to the linked one-motion finger), and the real friction of the tendon on "
           "printed plastic and PTFE (test T4).")

heading(doc, "4.4 Thumb", 2)
plain_terms(doc, "The thumb clicks between two positions: beside the index finger for holding a key or card, or "
            "facing the fingers for pinching. A small magnet sensor tells the program which position it is in. A "
            "motor bends it like a finger. Its tendon runs straight through the middle of the swivel, so swinging "
            "the thumb doesn't pull on the tendon.")
matrix_table(doc, "thumb", {
    "Passive, 2 detents + sensor": "Gives pinch, tripod and key grip; no extra motor",
    "Fixed opposed": "Simplest, but no key grip",
    "Powered rotation": "Automatic, but a sixth motor in the tightest part of the hand",
})
decision_box(doc, "This one is close (117 vs 115). So we design the two-position thumb but **build it first locked "
             "facing the fingers**, which is all the first full-hand tests need, and unlock it once the hand works. "
             "If time runs out, the fixed thumb is still a working V1.")

heading(doc, "4.5 Muscle sensors", 2)
plain_terms(doc, "Two sensors: one over the muscles that close a hand, one over the muscles that open it. "
            "Squeezing harder moves the hand faster or grips harder. The mode button picks General or Fine mode, "
            "and in Fine mode a long press of the button chooses the grip (pinch, tripod, key, or point for "
            "typing).")
matrix_table(doc, "emg_channels", {
    "2 channels (flexor + extensor)": "Standard for myoelectric hands; half the cost and set-up time",
    "4 channels (two pairs)": "Only helps if we find a clean thumb-only muscle site, which is uncertain",
})
matrix_table(doc, "emg_sensor", {
    "A: MyoWare 2 (genuine)": "Best signal and documentation; $43 each",
    "B: Muscle BioAmp": "Good, documented; raw output only; stock patchy",
    "C: AliExpress clones": "$8–15 each; quality varies by batch",
})
decision_box(doc, "The genuine MyoWare 2 is the best board, but the budget can't carry it alongside everything else. "
             "It ships from the US in about a week, so **we buy three budget modules first and test them in the "
             "first week (test T6)**. If they fail, we order two MyoWare 2s straight away.")

heading(doc, "4.6 Touch, feedback and the mode button", 2)
matrix_table(doc, "contact", {
    "Motor current + fingertip pads": "Feels contact anywhere and fingertip force; costs about $15",
    "Motor current only": "Free, but misses light touches",
    "Fingertip pads only": "Misses contacts along the finger; no stall protection",
})
bullets(doc, [
    "**Touch:** the motors tell us when a finger meets something (its turn counter slows while the motor is still "
    "driving), and thin 7.6 mm pads in each fingertip measure light touches and rough force.",
    "**Feedback:** a coin vibration motor (as in phones) on the wearer's arm gives one pulse on contact, then pulses "
    "faster as grip force rises. Users of prosthetic hands say feeling grip force is one of the things they miss most.",
    "**Mode button:** a sealed push button under a soft TPU cover with a raised ring around it, on the back of the "
    "forearm just above the wrist, with the status light beside it. The back of the wrist doesn't touch the desk "
    "while typing, and all the wires stay on the forearm side.",
])

heading(doc, "4.7 Electronics", 2)
matrix_table(doc, "mcu", {
    "ESP32-S3 DevKitC-1 (N8R2/N8)": "$6–9; counts 4 encoders in hardware; Bluetooth logging",
    "WeAct RP2350B": "$4; counts all 5 in hardware; needs a Bluetooth add-on",
    "Teensy 4.1": "Plenty of pins, but $31.50 and no wireless",
    "Classic ESP32": "Too few pins",
})
matrix_table(doc, "drivers", {
    "Pololu DRV8876 (current out + limit)": "Measures each motor's current; built-in safety limit; $8 each",
    "DRV8833 + duty/speed estimate": "$1 each; force worked out from the motor's known resistance",
    "DRV8833 + shunt/op-amp/mux": "Cheap, but about 30 hand-soldered parts next to noisy motor wiring",
})
decision_box(doc, "The DRV8876 is the better driver. But a stalled motor's current can be worked out from Ohm's law "
             "(current = duty × battery voltage ÷ winding resistance), accurate to about ±20 %, and the fingertip "
             "pads check the force where precision matters (Fine mode). So **we start with $1 DRV8833 boards and "
             "upgrade to DRV8876 only if test T5 shows the force control isn't good enough.**")
bullets(doc, [
    "A separate, extra-clean 3.3 V supply feeds the muscle sensors, so motor noise doesn't leak into them.",
    "While electrodes are on a person, test data goes to the laptop over Bluetooth, never through a cable from a "
    "laptop that is plugged into the wall.",
])

heading(doc, "4.8 Power", 2)
matrix_table(doc, "battery", {
    "2S 18650 (genuine) + BMS": "Tough steel-cased cells; needs a US battery shop (fakes are common online)",
    "2S LiPo pouch + BMS": "Cheaper and flat, but easier to puncture",
    "5 × NiMH AA": "Safest chemistry, but heavy and weaker",
})
bullets(doc, [
    "Stages 1 and 2 run from a current-limited bench power supply, which is safer and shows the real current draw.",
    "The battery is bought in February for stage 3. **It is essentially a tie** with a LiPo pouch, so the school's "
    "rules on lithium batteries decide it. NiMH is the fallback if lithium isn't allowed.",
    "Protection, from the battery outward: protection board, then a 7.5 A fuse, then the program's own low-battery "
    "limits, then a power switch the program can turn off. Charging is supervised, on a non-flammable surface.",
])

# ------------------------------------------------------------------ targets
heading(doc, "5. What the hand should do (targets)")
table(doc, ["Target", "Odin V1", "Commercial hands (measured)"], [
    ["Fingertip pinch", "≥ 3 N", "3–16 N per fingertip"],
    ["Tripod grip (thumb + 2 fingers)", "≥ 8 N", "11–78 N"],
    ["Power grip (whole hand)", "≥ 25 N (stretch goal 45 N)", "62–77 N"],
    ["Hold a 0.5 kg bottle", "60 s", "—"],
    ["Key press", "0.5–1.5 N", "(keyboard keys need ≈ 0.45–0.6 N)"],
    ["Full close", "≈ 0.7–1.0 s", "0.8 s is called sufficient in the research"],
    ["Mass", "≤ 1 kg total (≈ 600 g estimated)", "Hands 420–615 g"],
], widths_in=[2.2, 2.0, 2.5])
para(doc, "Our force targets are **deliberately below commercial hands**. V1 is a light-duty prototype aimed at "
     "fine-motor tasks such as typing, buttons and small objects, and most everyday pinch tasks need under 10 N. "
     "Published studies put the useful minimum for a power grip at about 45 N, so that is our stretch goal. "
     "(Commercial-hand figures: Belter et al., 2013.)")

# ------------------------------------------------------------------ budget
heading(doc, "6. Parts plan and budget")
plain_terms(doc, "**Our buying rule:** buy good quality, and spares, where replacing a part would be slow (online "
            "parts from China take 2–4 weeks, longer around Chinese New Year on 6 February 2027). Buy cheap where a "
            "better part can arrive from a US shop in about a week, and let a test decide whether to upgrade.")
rows = []
for name, plans in bom.CONFIGS.items():
    lo, hi = bom.totals(plans)
    rows.append([name, money(lo, hi), f"≈ ${0.5 * (lo + hi):,.0f}"])
table(doc, ["Configuration", "Range", "Middle"], rows, widths_in=[3.0, 2.0, 1.4])
para(doc, "The base order fits inside $350 unless prices land at the top of every range. The upgrades fit only if "
     "the real cart comes in low, or if the school supplies wire, screws, small electronic parts and tools. The "
     "real total, once the cart is built, decides. The full list, with search terms, quantities and order-tracking "
     "columns, is in the spreadsheet **Odin_Pro_V1_Parts_List.xlsx**.")
para(doc, "**If the cart is too high, save here first:** use school stock for wire, heat-shrink, screws and small "
     "components; choose a LiPo pouch instead of 18650 cells (if allowed); buy 9 motors instead of 10; put "
     "fingertip pads on the thumb, index and middle finger only.")

# ------------------------------------------------------------------ stages
heading(doc, "7. Build stages and tests")
table(doc, ["Stage", "What we build", "Window (to confirm with deadlines)"], [
    ["0", "Order parts. Print the clearance test coupon. Measure every part on arrival.", "Order by early December"],
    ["1", "One finger + one motor on a test block; separately, one muscle sensor on a teammate", "Mid Dec – mid Jan"],
    ["2", "Whole hand on a stand, with all sensors, the button and the buzzer", "Mid Jan – end Feb"],
    ["3", "Forearm shell with battery and electronics inside", "March"],
    ["4", "Strap-on test rig (only if time allows)", "April"],
], widths_in=[0.6, 4.2, 1.9])
table(doc, ["Test", "Pass when"], [
    ["T1 Clearance coupon", "We know which hole and slot sizes fit our pins, tubes, screws and inserts"],
    ["T2 Motor check", "≥ 35 N pull within the motor's safe current; gear ratio confirmed"],
    ["T3 Hold without power", "Tendon creeps ≤ 0.5 mm in 60 s under ≈ 35 N, or we hold with a little current"],
    ["T4 Tendon friction", "≥ 70 % of the pull gets through a fully bent finger"],
    ["T5 One finger", "Fingertip ≥ 3 N; closes in ≤ 1 s; 10,000 cycles without damage"],
    ["T6 Muscle signal", "Squeeze ÷ rest ≥ 3 : 1 on both sensors, also with the motors running"],
    ["T7 Whole hand", "Tripod ≥ 8 N, power ≥ 25 N, holds a 0.5 kg bottle for 60 s"],
    ["T8 Everyday tasks", "Timed: blocks test, typing, controller buttons, Lego, coins, in both modes"],
    ["T9 Button", "No accidental mode changes in 10 minutes of resting and bumping"],
    ["T10–T12 Power, heat, runtime", "No resets; plastic near the motors stays below 45 °C; ≥ 4 h of use"],
    ["T13 Safety", "No exposed pinch gaps; force limits always work; power-loss behaviour checked"],
], widths_in=[2.0, 4.7])

# ------------------------------------------------------------------ questions
heading(doc, "8. Questions for the team")
numbered(doc, [
    "Do we accept these decisions, especially motors in the forearm, fingers with a fixed curled tip, the thumb "
    "built locked first, and two muscle sensors?",
    "Does the school allow lithium-ion batteries in a student project? Is there a bench power supply and a balance charger?",
    "Can someone build the online cart from the spreadsheet and report the real total, including shipping and import charges?",
    "Is it OK to buy the battery cells from a US battery shop and, only if tests fail, the upgrade parts from "
    "SparkFun or Pololu? Who orders and pays, and by when?",
    "Should the motors run at up to 7.4 V while closing (faster, but the motors wear sooner), or stay at 6 V?",
    "What does the school already have (tools, wire, screws, calipers, scales)? What is the printer model? What are the teacher's deadlines?",
    "Is the mode button on the back of the forearm, just above the wrist, OK with everyone?",
])

# ------------------------------------------------------------------ sources
heading(doc, "9. Main sources")
bullets(doc, [
    "Belter, Segil, Dollar, Weir (2013). Mechanical design and performance specifications of anthropomorphic "
    "prosthetic hands: a review. J. Rehabil. Res. Dev. 50(5). https://www.eng.yale.edu/grablab/pubs/Belter_JRRD2013.pdf",
    "Slade, Akhtar, Nguyen, Bretl (2015). Tact: design and performance of an open-source, affordable, myoelectric "
    "prosthetic hand. IEEE EMBC. https://www.aadeelakhtar.com/s/Slade2015-EMBC-TactHand.pdf",
    "Mohammadi et al. (2020). A practical 3D-printed soft robotic prosthetic hand with multi-articulating "
    "capabilities (X-Limb). PLoS ONE. https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0232766",
    "Pololu. Micro metal gearmotors: specifications, gearbox limits and FAQ. https://www.pololu.com/category/60/micro-metal-gearmotors",
    "SparkFun. MyoWare 2 Muscle Sensor (DEV-27924). https://www.sparkfun.com/myoware-2-muscle-sensor.html",
    "Texas Instruments. DRV8833 dual H-bridge motor driver datasheet. https://www.ti.com/lit/ds/symlink/drv8833.pdf",
    "Pololu. DRV8876 single brushed DC motor driver carrier (#4036). https://www.pololu.com/product/4036",
    "Espressif. ESP32-S3 series datasheet. https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf",
    "Balderrama-Armendariz et al. (2016). Folding endurance appraisal for thermoplastic materials printed in fused "
    "deposition. SFF Symposium. https://utw10945.utweb.utexas.edu/sites/default/files/2016/188-Balderrama-Armendariz.pdf",
    "Dogan (2022). Short-term creep behaviour of polymers used in additive manufacturing. Strojniški vestnik 68(7-8). doi:10.5545/sv-jme.2022.191",
    "18650 Battery Store. How to spot fake 18650 batteries. https://www.18650batterystore.com/pages/how-to-spot-fake-18650-batteries",
])
para(doc, "Every number in this document is traced to its source, or marked as an estimate, in the project's "
     "research files.", italic=True, size=9.5)

out = os.path.join(ROOT, "docs", "Odin_Pro_V1_Phase1_Architecture.docx")
save(doc, out)
print("wrote", out)
