"""Builds the Stage 1 bench test sheet from ONE content list, in three files:

    docs/Odin_Pro_V1_Stage1_Test_Sheet.docx   printable team copy
    research/bench/stage1_test_sheet.md       the same sheet for the repo
    research/bench/stage1_results.md          blank results template (same record tables)

Run from the repo root:
    uv run --no-project --python 3.12 --with python-docx python docs/build_stage1_test_sheet.py

The results template is written only if it does not exist yet, so a filled-in copy is never overwritten.
Add --force-results to rewrite it anyway (this wipes any numbers in it).

Edit the text HERE, not in the .md or .docx. Numbers that come from the design are read from
params/odin_params.py (imported as P); the pass numbers are quoted from
research/trade-studies/09-build-stages-and-tests.md; serial commands from firmware/bench_stage1/bench_stage1.ino.
"""

import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "params"))

import odin_params as P  # noqa: E402
import docx_helpers as DH  # noqa: E402
from docx.shared import Pt  # noqa: E402
from docx_helpers import (UNSURE_FILL, _box, bullets, heading, new_document, numbered, para,  # noqa: E402
                          plain_terms, save, table, unsure_box)

# ------------------------------------------------------------------ values from params (checked here)
TRAVEL = P.TENDON_TRAVEL                                   # 25.5 mm, full close
BAY = -P.WRIST_BAY_END - P.WRIST_BULKHEAD_T                # 42 mm, comb face to bulkhead rear face
STACK = P.COUPLER_STACK                                    # 12 mm: finger crimp 5 + body 5 + drive knot 2
OPEN_GAP = 0.5                                             # mm, the rig's "open" mark (brief)
MARK_OPEN, MARK_CLOSED, MARK_COMB = OPEN_GAP, OPEN_GAP + TRAVEL, BAY - STACK
SPARE_AT_FIST = MARK_COMB - MARK_CLOSED                    # 4.0 mm
BRAID_STRETCH = 0.8                                        # mm at 40 N, estimate (U17)
assert (TRAVEL, BAY, STACK, P.COUPLER_MARGIN) == (25.5, 42.0, 12.0, 4.5)
assert P.RETURN_CORD_D_OPTIONS == (0.6, 0.8, 1.0, 1.2) and P.CORD_SCREW == "M2"
assert P.BULKHEAD_TENDON_HOLE_D == 2.2 and P.SHEATH_BEND_R_MIN == 25.0

COUNTS_PER_TURN = {"A (about 1:150)": 4 * 7 * 150, "B (about 1:250)": 4 * 7 * 250}    # 4200, 7000 (firmware README)
SPOOL_R = {"A (about 1:150)": 3.0, "B (about 1:250)": 3.5}
MM_PER_COUNT = {k: 2 * math.pi * SPOOL_R[k] / COUNTS_PER_TURN[k] for k in SPOOL_R}
HOME_COUNTS = {k: TRAVEL / (2 * math.pi * SPOOL_R[k]) * COUNTS_PER_TURN[k] for k in SPOOL_R}
CREEP_COUNTS = {k: 0.5 / MM_PER_COUNT[k] for k in SPOOL_R}
KA, KB = list(SPOOL_R)
assert round(HOME_COUNTS[KA], -2) == 5700 and round(HOME_COUNTS[KB], -2) == 8100        # firmware README examples

SHEATH_BEND = 42.56            # degrees, the index palm route (tendon_routes.finger_route("index"))
COMB_BEND = 4.4                # degrees, the index's forearm comb bend (phase2_checks COMB_BEND)
PATH_DEG = SHEATH_BEND + COMB_BEND
FINGER_BENT_DEG = 180.0        # 90 + 90 at the two joints (estimate: tendon turns by the joint angles)
TH_PATH = math.radians(PATH_DEG)
TH_FULL = math.radians(PATH_DEG + FINGER_BENT_DEG)
MU_MAX_FULL = math.log(1 / 0.70) / TH_FULL

N20_NOTES = [   # (params key, plain name, what to measure)
    ("body_w", "Motor body width", "across the widest side"),
    ("body_h", "Motor body height", "across the narrow side"),
    ("gearbox_len", "Gearbox length", "the metal gearbox, along the shaft"),
    ("motor_len", "Motor can length", "the round can behind the gearbox"),
    ("encoder_len", "Encoder length", "the board and magnet disc at the back"),
    ("shaft_d", "Shaft diameter", "round part"),
    ("shaft_flat", "Shaft across the flat", "the D-shaped flat"),
    ("shaft_len", "Shaft length", "sticking out of the gearbox face"),
    ("face_screw_pitch", "Face screw spacing", "centre to centre of the two gearbox-face screw holes"),
    ("encoder_w", "Encoder board width", ""),
    ("encoder_h", "Encoder board height", ""),
    ("cable_exit", "Room behind the encoder", "for the plug and the wire bend"),
]

# ------------------------------------------------------------------ content model
DOC = []     # list of block tuples; rendered to .docx and .md


def H(level, text):
    DOC.append(("h", level, text))


def Pp(text, only=None):
    DOC.append(("p", text, only))


def B(items):
    DOC.append(("b", items))


def N(items):
    DOC.append(("n", items))


def TB(header, rows, widths=None, size=9.0):
    DOC.append(("t", header, rows, widths, size))


def PLAIN(text):
    DOC.append(("plain", text))


def UNSURE(text):
    DOC.append(("unsure", text))


def SAFETY(text):
    DOC.append(("safety", text))


def PB():
    DOC.append(("pb",))


def TEST(tid, title):
    DOC.append(("test", tid, title))


def REC(caption, header, rows, widths=None, size=8.5):
    """A record table to fill in. It also goes into the results template."""
    DOC.append(("rec", caption, header, rows, widths, size))


def blank(n, ncols, first=None):
    rows = []
    for i in range(n):
        r = [""] * ncols
        if first:
            r[0] = first.format(i + 1)
        rows.append(r)
    return rows


def f1(v):
    return f"{v:.1f}"


# =============================================================================================== TEXT
H(0, "Odin Pro V1 Stage 1 bench test sheet")
Pp("One finger, one motor drive and one printed rig. For each test: what it answers, what to set up, the steps, what to write down, "
   "the number that counts as a pass, and where the result goes.")
Pp("Written 2026-11-24. The rig is built (`cad/stage1_rig_v0/README.md`; its scale marks and pad heights are used below). The bench firmware compiles but has not run on real hardware. "
   "Both are flagged where they matter. Numbers marked **E** are estimates, **C** are calculated, **✱** were confirmed at the Phase 2 checkpoint.", only="md")

PLAIN("We have built a single finger with its motor on a printed bench rig. Before we build the whole hand, we measure the things "
      "we could only guess so far: how strong and fast the motor is, whether it holds a grip with the power off, how much "
      "friction the cord path has, how far the cord must travel, and how the finger curls as it closes. "
      "Every test has a number to hit, set before we run it, so we can show the review panel what was measured and not just what "
      "was built. This sheet is the step-by-step plan. The tests run in the order given, because later tests use "
      "results from earlier ones.")

H(1, "1. How to use this sheet")
B([
    "**Work in the order of section 5.** The first eight tests need no motor, so you can start as soon as the rig and finger are printed.",
    "**Write everything down as you go** in the record tables in each test. Photograph the setup of every test once. "
    "The same tables are in the results file, `research/bench/stage1_results.md`, for typing up afterwards.",
    "**A pass number is decided in advance.** If a test misses it, that is a result, not a failure: write the number down, "
    "say what you think caused it, and tell Ahaan. Do not adjust the pass number afterwards.",
    "**Where a number is not known yet we say so** and name the test that measures it. Values from the design files are labelled: "
    "measured, calculated (C), estimated (E) or default (not measured yet).",
    "**Forces:** a kitchen scale reads grams. Multiply by 0.00981 to get newtons (100 g is 0.98 N; 1 kg is 9.81 N). "
    "A luggage scale reads kilograms: multiply by 9.81.",
    "**Change one thing at a time**, and write down what you changed.",
    "**Stop and ask** if anything cracks, slips, smells hot, or behaves differently from what this sheet says.",
])

H(1, "2. Terms")
GLOSS = [
    ("Tendon", "The braided fishing line (PE8 braid, about 0.47 mm) that pulls the finger closed. The drive winds it up; the finger's elastic cords pull it back open."),
    ("Spool", "The small reel on the motor shaft that winds the tendon. Spool A has a 3.0 mm winding radius (for the 1:150 gearing), spool B 3.5 mm (for 1:250)."),
    ("Gear ratio, e.g. 1:250", "The motor shaft turns 250 times for each turn of the output. More ratio means more pull and less speed."),
    ("Encoder and counts", "A magnet and two sensors on the motor's back that send pulses as it turns. The firmware counts them. One turn of the output is 4 × 7 × the ratio counts (7 pulses per motor turn, counted on both edges of both channels). The count goes up as the tendon is wound in (closing)."),
    ("Duty", "How much of the time the motor is switched on, from 0 to 1 (written as a decimal). Duty 0.5 is half the supply voltage on average. The firmware limits the average motor voltage to 6.0 V by default (`cap`)."),
    ("Stall", "The motor is pushing but not turning. Current is highest, and the small gearbox can strip. The firmware's stall guard switches the motor off (coast) if it is driven above duty 0.15 and stays stopped for 0.3 s. The command `guard <ms>` lengthens that time (100 to 3000 ms) so a held load can be read; a reset puts it back to 300 ms."),
    ("Brake and coast", "Brake shorts the motor's wires, so it resists being turned. Coast leaves them open, so it spins freely. Command `s` brakes, `c` coasts."),
    ("Back-drive", "The load turning the motor backwards. A gearbox that back-drives lets a held grip slowly open when the power is off."),
    ("Homing", "The firmware closes the finger slowly until the stall guard trips (the fully closed position), then opens by the known travel. That sets the open and closed counts every time, and takes up any slack the braid has gained."),
    ("Sheath", "The thin PTFE (slippery plastic) tube, 4 mm outside and 2 mm inside, that the tendon slides in on its way from the forearm to the knuckle."),
    ("Comb post", "The small printed post on the rig, with a short PTFE tube in it, where the tendon leaves the drive. It stands where the forearm's comb plate will be."),
    ("Bulkhead post", "The printed wall at the wrist end of the rig. The sheath stops against its front face. The tendon passes through a 2.2 mm hole in it."),
    ("Coupler", "A 5 mm printed clevis (a small fork) with a steel pin. The finger's crimped tendon loop and the drive tendon's knotted loop both go round the pin, so the hand can be unhooked by moving the pin 3 mm. With the finger's crimp sleeve (5 mm) and the drive's knot (2 mm) it is a 12 mm rigid stack that slides along the rig's mm scale."),
    ("Pull tab", "A small flat printed plate with a ring hole, glued on the end of the coupler's pin (thumb, middle, ring and little couplers). Pulling it 3 mm along the pin frees both tendon loops. Index's coupler has no tab: its flush pin is pushed 3 mm with a 1.5 mm hex key."),
    ("Roll", "How far the coupler is turned about its own tendon line, like a bead turning on a string. 0° is slot up."),
    ("Crimped loop, crimp sleeve", "The finger tendon ends in a loop held by a small metal sleeve squeezed with crimping pliers. Where you crimp it sets the tendon's length (there are no tension adjusters). The drive's tendon ends in a knotted loop instead; only the finger end is crimped."),
    ("Return cord", "Elastic beading cord that opens the finger again. There is one per joint: the knuckle (MCP) cord runs from the knuckle block to the first finger link, the middle-joint (PIP) cord from that link to the fingertip link."),
    ("MCP, PIP", "The knuckle joint and the middle joint of the finger. The fingertip joint is fixed."),
    ("Pre-tension", "How much a cord is already stretched when the finger is straight. In this sheet it is the length of extra cord you pull through the clamp past the 'just taut' point, in mm."),
    ("Stiffness, E·A", "How hard a cord pulls back for a given stretch. E·A is the force (in newtons) the cord would pull at 100 % stretch, if it stayed linear; it is the number that does not depend on the cord's length."),
    ("Strain", "Stretch as a fraction of the original length: 5 mm extra on 50 mm is 0.10, or 10 %."),
    ("Path efficiency (η)", "The share of the pull that arrives at the other end of the path. 70 % means 30 % is lost to friction."),
    ("Raise-and-lower method", "Pull a hanging weight up slowly and read the force; then let it down slowly and read the force again. Friction makes the first higher and the second lower than the weight, so the pair gives the friction and cancels errors in the weight or scale."),
    ("Pass number", "The result a test must reach, decided before we ran it (from the build-stages study, 09)."),
    ("Kitchen scale, luggage scale", "The kitchen scale reads to 1 g and is used for small forces under the fingertip. The luggage scale (hook scale) reads to about 0.05 kg and is used for tendon pulls up to 40 N."),
]
DOC.append(("gloss", GLOSS))

H(1, "3. Safety")
SAFETY("Read this before the first test. Nothing here is dangerous if you follow it, but a snapped tendon or a dropped weight can hurt.")
B([
    "**Power the drive from a bench supply with the current limit set.** Start at 1 A and 7.4 V (the planned battery's nominal voltage). "
    "Never use the real battery on the bench.",
    "**Keep fingers, hair and sleeves away from the spool and the moving tendon** while the motor is powered. Unplug the supply before you reach in.",
    "**Wear eye protection whenever the tendon is loaded to 40 N** (about 4 kg): a braid, crimp or knot that lets go can whip back.",
    "**Hanging weights drop if the motor lets go.** The BOOT button on the board and the stall guard (once its time is up) both coast the motor, which lets a hanging weight fall. "
    "Keep the weight low, put a soft box or folded towel under it, and keep feet clear. Hold the bottle with your hand when you give the first command at each new weight.",
    "**Never stall the motor for more than a moment.** The firmware cuts the motor after 0.3 s. Lengthen that only with `guard <ms>`, only to read a held load (T2 weights, T5 scale), with duty at or below 0.6, and type `s` as soon as you have the reading. Reset the board (or type `guard 300`) afterwards.",
    "**Do not load the tendon above 40 N**, and step up to it (10, 20, 30, 40 N), never jump.",
    "**Motors warm up.** Touch the gearbox before you handle it after long runs, and stop if it is too hot to hold (about 50 °C).",
    "**If anything cracks, slips or frays, stop the test, take the load off first and then tell Ahaan.**",
])

H(1, "4. Equipment")
TB(["Item", "Used for", "Notes"], [
    ["Calipers (0.01 mm)", "T0, C1, K1", "Check against the 50 mm gauge pin or a drill bit of known size first."],
    ["Kitchen scale (1 g)", "weights, H1, T5", "The pan must be no more than 30 mm high. Also needed: a stack of books or blocks as a riser, and a printed or wooden wedge (T5)."],
    ["Luggage scale (about 0.05 kg steps), and a second scale for K2", "H1, K1, K2, U30, T4", "Must read at least 5 kg. Hook it to the tendon loop with a small S-hook. K2 needs two scales at once: one on the tendon, one on the coupler's pull tab (about 1.5 kg is enough for the tab), and a second person."],
    ["Water bottles and weights of known mass", "C1, T2, T3, T4", "Weigh every one on the kitchen scale with its cap and hook. Needed: 50, 100, 200 g (cord test); about 0.5, 1, 2, 3 kg; and 3.6 kg (35 N) and 4.1 kg (40 N)."],
    ["Bench power supply, adjustable and current-limited", "T2, T3, T5", "7.4 V, 1 A limit to start."],
    ["Multimeter", "T2", "In series with the supply to cross-check the INA226 current reading."],
    ["Laptop with the Serial Monitor", "T2, T3, T5", "115200 baud, line ending Newline. PlatformIO or the Arduino IDE (see `firmware/README.md`)."],
    ["Phone that films at 60 frames per second, and something to hold it still", "U15, T5", "Stack of books or a tripod."],
    ["Graph paper (5 mm squares) or a printed protractor sheet", "U15", "Taped behind the finger, close to it."],
    ["Pen, fine marker, masking tape, small dots of coloured tape", "all", "For the tendon marks and the angle dots."],
    ["Card shims (index cards, 0.3 mm each) and thin books", "T5", "Set the height of the kitchen scale under the fingertip."],
    ["C-clamps (2 or more)", "T2, T3, rig", "To hold the drive to the bench edge and the rig to the table."],
    ["Fishing crimping pliers, spare crimp sleeves, spare PE8 tendon (at least 2 m)", "H1, K1", "Re-crimping the tendon loop is how its length is set."],
    ["1.5 mm hex key, small screwdriver, M2 × 6 countersunk screws, tweezers, scissors", "H1, K2, U15", "In K2 the hex key pushes index's coupler pin out. Measure its legs with calipers."],
    ["A bent paper clip, dry PTFE spray (optional), a printed protractor sheet", "K2, U30", "K2: hooks the coupler's pull tab and lubricates the pin. U30: reads the coupler's roll angle from a photo."],
    ["Elastic cord in 0.6, 0.8, 1.0 and 1.2 mm", "C1, U15", "At least 1 m of each."],
    ["IR thermometer (optional)", "T5", "Motor and gearbox temperature."],
    ["Spreadsheet or the results file", "all", "Paste the Serial Monitor's CSV lines into it."],
], widths=[2.4, 1.3, 3.0])

H(1, "5. Order of work")
TB(["Step", "Test", "What it answers", "Needs the motor?"], [
    ["1", "T0 Arrival measurements", "Are the real parts the sizes the CAD assumed?", "No"],
    ["2", "C1 Cord calibration", "How stiff is each elastic cord, and can the bought sizes give the PIP/MCP stiffness ratio the design needs?", "No"],
    ["3", "H1 Hand-pull checks", "Does the finger close, stop, and return correctly when pulled by hand?", "No"],
    ["4", "K1 Coupler travel and stretch", "How far does the coupler move, how much does the braid stretch at 40 N, and is there room left?", "No"],
    ["4a", "K2 Coupler release: pull force and index's push", "How hard is it to free a finger by pulling the pin's tab, or by pushing index's pin with a 1.5 mm key, with the tendon loaded?", "No"],
    ["4b", "U30 Coupler roll", "Does a coupler keep the turn angle it was fitted at?", "No"],
    ["5", "T4 Tendon friction", "How much of the pull survives the path to the fingertip?", "No"],
    ["6", "U15 Closing path and cord tuning (by hand)", "Does the knuckle close first with the middle joint lagging, as the thumb needs? Tune the cords until it does.", "No"],
    ["7", "First power-up", "Does the firmware, the wiring and the encoder work before we load anything?", "Yes"],
    ["8", "T2 Drive characterisation", "How strong and fast are the motors, and is the gear ratio what the seller says?", "Yes (drive off the rig)"],
    ["9", "T3 Hold without power", "Does the gearbox hold a load when the power is off?", "Yes (drive off the rig)"],
    ["10", "U15 again with the motor, then T5 Single-finger grip, speed and life", "Does the real drive close the finger the same way, how hard and fast does it grip, and does it survive 10,000 cycles?", "Yes (drive on the rig)"],
], widths=[0.5, 2.0, 3.3, 1.0])

H(1, "6. Before the first test")
H(2, "6.1 What must exist")
B([
    "The **clearance coupon** has been printed (study 09, T1) and the screw, insert and pin hole sizes in `params/odin_params.py` are the coupon's results. "
    "Until then they are defaults, and the finger's M2 pilot holes and the rig's M3 holes may be tight or loose.",
    "The **rig** is printed and assembled from its README (`cad/stage1_rig_v0/README.md`). The deck, shelf, rails, comb post, coupler run with its mm scale, bulkhead post, sheath channel.",
    "The **test finger and knuckle block** are printed in PETG, with pins in, liners in, and the return cords fitted (section 12 says how they are tied).",
    "The **sheath** is cut to the length the rig README gives, and the **drive block and spools** are printed (in PC) after the motors were measured in T0.",
    "The **firmware** is flashed (`firmware/bench_stage1/`). It compiles but **has not yet run on real hardware**, so section 6.2 checks it before any load.",
])
H(2, "6.2 First power-up (do this once, with no tendon and no load)")
Pp("This is also step 7 of the order of work. Do it before T2.")
N([
    "Wire the board as in `firmware/README.md` (motor driver, encoder at **3.3 V**, INA226 current sensor). Set the supply to 7.4 V and the current limit to 1 A. Switch on.",
    "Open the Serial Monitor (115200 baud, Newline). The first line should say whether the INA226 was found and show a battery voltage near 7.4 V. If it says 'NOT found', stop and check the I2C wires (pins 8 and 9).",
    "Type `?`. You get one line of readings. Turn the spool by hand and type `?` again: the count must change. Turning the spool in the winding direction (tendon being wound in) must make the count **go up**. If it goes down, swap the encoder's A and B wires or the motor's two wires (ask Ahaan which).",
    "Type `d 0.15`. The spool should turn slowly in the winding direction. Type `s`. It stops.",
    "Press the **BOOT button** while the spool turns (`d 0.15`). The motor must coast and the monitor must print '# STOP button -> coast'. This is the emergency stop.",
    "Type `log 200`. Check the columns: `count`, `speed_cps`, `duty`, `mA_supply`, `vbat`, `fsr_mV`, `emg1_mV`, `emg2_mV`. Type `log 0` to stop.",
    "With the motor running freely at `d 0.5`, compare `mA_supply` with the multimeter (in series with the supply). They should agree within 10 %. "
    "The firmware reads the supply current, which is roughly the duty times the motor's current; T2 uses that. This relation comes from the firmware's comments and has **not been checked on hardware yet**, so this is the check.",
])
Pp("Write the result in the results file (section T2, 'first power-up'). Fix any problem before going on.")

# ----------------------------------------------------------------------------------------- T0
PB()
TEST("T0", "T0  Arrival measurements (only what Stage 1 needs)")
PLAIN("The design was drawn with typical sizes for the bought parts. Before any part is printed to fit them, we measure the real ones with calipers, and write the numbers down. "
      "It takes about an hour and prevents reprints.")
H(3, "What it answers")
B(["Are the motors the size `N20` in `params/odin_params.py` says? (the drive block is printed from these)",
   "Does the crimp sleeve pass the 2.2 mm bulkhead hole, and how long is it? (it sets the coupler's length)",
   "What are the real diameters of the elastic cords, the tendon, the sheath and the screw heads?"])
H(3, "Equipment")
Pp("Calipers, kitchen scale, a 2.2 mm drill bit (or the rig's bulkhead hole), crimping pliers, one of each part from the order.")
H(3, "Steps")
N([
    "**Label every motor** with tape before you measure (for example 150-1, 150-2, 250-1, 250-2: the seller's ratio, then a unit number). Measure at least two units of each ratio.",
    "**Motors:** fill in the first table. Defaults are the values the CAD assumed. Weigh each motor.",
    "**Crimp sleeves:** caliper 3 sleeves (inside diameter, outside diameter, length). Make one test loop with a doubled tendon in a sleeve, crimp it, and caliper the crimped part. "
    "Push the crimped loop through a 2.2 mm hole (the rig's bulkhead hole, or a hole drilled to 2.2 mm in scrap plastic): note whether the crimp passes.",
    "**Cords:** caliper each bought size at 3 places, holding the jaws just touching (the cord squashes). Measure the tendon, the sheath (outside and inside), a liner stub, an M2 countersunk screw head and an M3 one, the Ø3 and Ø2 steel pins.",
    "Photograph every motor next to the calipers.",
])
mrows = [[nm, f"{P.N20[k]:g}" if k in P.N20 else "", note, "", "", "", ""] for k, nm, note in N20_NOTES]
mrows.append(["Mass (g)", "(not in CAD)", "kitchen scale", "", "", "", ""])
mrows.append(["Rated current from the listing (A)", "(not in CAD)", "copy from the seller's page; T2 uses it as the continuous current limit", "", "", "", ""])
mrows.append(["Stall current from the listing (A), if given", "(not in CAD)", "seller's page", "", "", "", ""])
REC("T0.1 Motors (mm). Units: write the label in the header.", ["Quantity", "Default in CAD", "How", "Unit 1", "Unit 2", "Unit 3", "Unit 4"], mrows,
    widths=[1.6, 0.9, 1.9, 0.6, 0.6, 0.6, 0.6])
REC("T0.2 Crimp sleeves and loop (mm)", ["Item", "Default in CAD", "Sleeve 1", "Sleeve 2", "Sleeve 3", "Passes the 2.2 hole? (Y/N)"],
    [["Sleeve inside diameter", f"{P.CRIMP_SLEEVE['id']:g}", "", "", "", ""],
     ["Sleeve outside diameter", f"{P.CRIMP_SLEEVE['od']:g}", "", "", "", ""],
     ["Sleeve length", f"{P.CRIMP_SLEEVE['L']:g}", "", "", "", ""],
     ["Crimped loop, widest part", "(not in CAD)", "", "", "", ""]], widths=[2.0, 1.2, 0.9, 0.9, 0.9, 1.0])
REC("T0.3 Cords and other small parts (mm)", ["Item", "Default in CAD", "Measured (3 places)", "Notes"],
    [[f"Elastic cord, bought as {d:g} mm", f"{d:g}", "", ""] for d in P.RETURN_CORD_D_OPTIONS] +
    [["Tendon (PE8 braid)", f"{P.TENDON_D:g}", "", ""],
     ["Sheath outside / inside", f"{P.PTFE_LARGE_OD:g} / {P.PTFE_LARGE_ID:g}", "", ""],
     ["Liner stub outside / inside", f"{P.PTFE_SMALL_OD:g} / {P.PTFE_SMALL_ID:g}", "", ""],
     ["M2 countersunk head diameter", f"{P.CSK_HEAD_D['M2']:g}", "", ""],
     ["M3 countersunk head diameter", f"{P.CSK_HEAD_D['M3']:g}", "", ""],
     ["Coupler pin (diameter, length)", f"{P.COUPLER_PIN[0]:g} x {P.COUPLER_PIN[1]:g}", "", ""],
     ["Knuckle and joint pins", f"{P.PIN_D:g}", "", ""]], widths=[2.4, 1.2, 1.6, 1.6])
H(3, "Pass number (study 09)")
Pp("**Every CAD-critical dimension recorded.**")
H(3, "Where the result goes")
B(["Motor sizes: `N20` in `params/odin_params.py`, then re-run `cad/drive_v0` (`uv run --no-project --python 3.12 --with build123d python cad/drive_v0/drive_v0.py`) **before printing the drive block**. Closes part of U1 and U9 (the gear ratio is checked in T2). Ahaan makes the change.",
   "Crimp sleeve: `CRIMP_SLEEVE` in `params/odin_params.py`. The coupler stack (finger crimp 5 mm + body 5 mm + drive knot 2 mm = 12 mm) and the 4.5 mm spare travel depend on it. If the sleeve does not pass the 2.2 mm hole, tell Ahaan before anything is crimped. Closes the size part of U19; the 40 N holding part is in K1.",
   "Cord diameters: `RETURN_CORD_D_OPTIONS`. The MCP groove takes a cord up to 1.0 mm and the PIP groove two strands up to 1.2 mm each; a cord that is thicker than its label does not fit.",
   "Also write the numbers in `research/parts-measured.md` (study 09, T0)."])

# ----------------------------------------------------------------------------------------- C1
PB()
TEST("C1", "C1  Cord calibration")
PLAIN("The finger only closes the way the thumb needs if the middle-joint cord is 3 to 7 times stiffer than the knuckle cord. "
      "We have not measured any elastic cord yet, so we hang small weights on each bought size and see how far it stretches. "
      "From that we work out each cord's stiffness and check whether the cords we bought can give the right ratio.")
H(3, "What it answers")
B(["The stiffness (E·A) of each cord size, and how much it relaxes or keeps its stretch afterwards (U18).",
   "Whether some combination of the bought cords gives a PIP/MCP stiffness ratio of 3 to 7."])
H(3, "Equipment")
Pp("A piece of each cord size, about 200 mm; a clamp or hook to hang from; two small bulldog clips and a hook (or paper clips); weights that make **50, 100 and 200 g in total including the clip**; "
   "kitchen scale; ruler or calipers; fine marker; a phone to photograph the marks beside a ruler.")
H(3, "Setup")
Pp("Lay the cord on the table with no tension. Mark two dots **exactly 50 mm apart** in its middle. Clip the top of the cord above the upper dot "
   "and hang the lower clip with the hook below the lower dot. Weigh the lower clip with its hook: this is the 'clip only' load. "
   "Keep both dots well clear of the clips.")
H(3, "Steps (do each of the four sizes, two pieces of each if you have time)")
N([
    "Hang the clip only. Wait 30 s. Measure the distance between the dots (to 0.1 mm; a photo beside a ruler read afterwards on screen works well).",
    "Add weights so the total, with the clip, is 50 g, then 100 g, then 200 g. Weigh the real total each time on the kitchen scale and write it down. Wait 30 s each time, then measure the dot distance.",
    "Leave the 200 g load on for 2 more minutes. Measure again: the difference is creep.",
    "Take weights off in the reverse order (200, 100, 50, clip only), waiting 30 s and measuring each time. The unloading numbers show the lag of the rubber (hysteresis).",
    "Take everything off. Wait 5 minutes. Measure the dot distance with no load. A distance above 50 mm means the cord kept some stretch.",
    "**If a cord stretches to more than 75 mm (50 % strain) or the dots reach a clip, stop at the lighter weights** and write down the load you stopped at. The finger will stretch the cords by about 26 % (MCP) and 42 % (PIP) at full close (`research/calcs/return_cords.py`), so the lighter loads are enough to show the trend.",
    "Optional: with a piece pinned to the pan of the kitchen scale, raise the top clamp until the dots are 63 mm apart (26 %) and 71 mm apart (42 %) and read the scale (it shows a negative number when pulled up; use the size of it). "
    "That gives the cord's real pull at the strains the finger uses, which is better than extending from the light loads.",
])
Pp("**Calculations** (per cord size, using the dot distance L and the true load m in grams):")
B(["force F = m × 0.00981 N, strain = (L − 50) ÷ 50.",
   "E·A = F ÷ strain, in newtons. If the strain-force line is not straight, take the slope between two loads (for example 50 g to 200 g) instead of one point.",
   f"Stiffness of a finger cord = E·A ÷ its free length: MCP cord free length 34.5 mm, PIP cord 24.4 mm (`return_cords.py`). A PIP cord made of two strands is twice as stiff as one.",
   "**PIP/MCP stiffness ratio** = strands × (E·A of the PIP cord size ÷ 24.4) ÷ (E·A of the MCP cord size ÷ 34.5). The design needs **3 to 7**."])
Pp("For reference, if all the cords stretched the same way (stiffness goes with cord diameter squared), the parts would give these ratios (`return_cords.py`; your C1 numbers replace this): "
   "2 × 1.0 mm PIP with 0.8 mm MCP: 4.4. 1 × 1.0 with 0.8: 2.2. 2 × 1.2 with 0.8: 6.4. 2 × 1.0 with 0.6: 7.9. 2 × 1.2 with 1.0: 4.1. 2 × 1.0 with 1.0: 2.8.")
rows = []
for d in P.RETURN_CORD_D_OPTIONS:
    for lab in ("clip only", "50 g", "100 g", "200 g", "200 g after 2 min", "load off, after 5 min"):
        rows.append([f"{d:g}", lab, "", "", "", ""])
REC("C1.1 Dot distance (mm). The distance with no load is 50.0 by construction.",
    ["Cord (mm)", "Load", "True total load (g)", "Dot distance, loading (mm)", "Dot distance, unloading (mm)", "Notes"], rows,
    widths=[0.6, 1.4, 1.0, 1.3, 1.3, 1.1], size=8)
REC("C1.2 Results per cord size", ["Cord (mm)", "E·A (N)", "Stiffness at 34.5 mm (N/mm)", "Stiffness at 24.4 mm (N/mm)", "Kept stretch after 5 min (mm)", "Dots at 26 % / 42 % force (N), if done"],
    [[f"{d:g}", "", "", "", "", ""] for d in P.RETURN_CORD_D_OPTIONS], widths=[0.6, 0.9, 1.3, 1.3, 1.3, 1.3])
H(3, "Pass number")
Pp("None in study 09 (this test is new). The result is the E·A numbers. The check is that at least one combination of the bought cords gives a PIP/MCP ratio of 3 to 7. "
   "If none does, tell Ahaan; a different cord size will need to be ordered.")
H(3, "Where the result goes")
B(["Closes **U18**. Ahaan puts the measured E·A values into `research/calcs/return_cords.py`, which then gives the real starting cords and the real cost of the cords to the grip.",
   "The cost to grip in the current model (0.9 N of the 30 N reaching the finger, 3 %) assumes an example stiffness of 0.1 N/mm; C1 replaces that assumption.",
   "Decides which cord sizes are bought for the real hand (parts list)."])

# ----------------------------------------------------------------------------------------- H1
PB()
TEST("H1", "H1  Hand-pull checks on the finger")
PLAIN("Before any motor, we pull the tendon by hand with a luggage scale and look at what the finger does. "
      "These checks catch a joint that sticks, a stop that is too soft, a cord that jumps out of its groove or a tendon that is the wrong length, "
      "so the motor tests do not have to find them.")
H(3, "What it answers")
B(["Does the finger close fully, open fully and stop on its heels at straight?",
   "How much force does it take to close it against the cords and the friction (the 'free close force')?",
   "Does the tendon travel match the 25.5 mm the CAD predicts?",
   "Does it return to the same place each time (U7)?"])
H(3, "Equipment")
Pp("The rig with the knuckle block, finger, sheath, bulkhead post and coupler run assembled (no drive); luggage scale with an S-hook; pen; ruler; protractor or phone photos against graph paper; spare tendon and crimp sleeves.")
H(3, "Setup: set the tendon length")
N([
    "Screw the knuckle block to the rig's shelf (2 × M3). Fit the finger. Tie the cords as in the finger's README: **MCP cord** from the block's M3 anchor to the proximal link's M2 screw; "
    "**PIP cord** from that screw to the distal link's M2 screw, as 1 or 2 strands (for 2 strands, loop the cord round the proximal screw and put both ends under the distal screw).",
    "**Starting cords: 2 × 1.0 mm PIP and 0.8 mm MCP** (ratio 4.4 by the parts; C1 may change this). "
    "Tighten each cord until it is **just taut with the finger straight on its stops**, no more.",
    "Thread the finger's tendon from the fingertip through the finger, the block, the sheath and the bulkhead's 2.2 mm hole. "
    "The tendon's length is set by where you crimp its end loop (there are no adjusters). With the finger straight on its stops and the coupler on the rig's **open mark** "
    f"(its **O** mark, {OPEN_GAP:g} mm from the bulkhead), pull the tendon just taut and crimp the loop so the **front end of the crimp sleeve** sits on that mark. Only the finger end is crimped; the drive's tendon ends in a knotted loop. "
    "If it is too long or short, cut it off and crimp again; 60 cm of spare tendon is in the order.",
    "Put the coupler on the loop with its pin. Hook the luggage scale to the coupler's other side. Pull **in line with the rig's axis**, slowly, about 2 mm per second.",
])
H(3, "Steps")
N([
    "**Stops and return.** Without pulling, push the fingertip gently backwards (towards hyperextension). Each joint should stop firmly about 2 to 2.5° past straight, on its heel. Photograph it. "
    "Check by eye that no cord has jumped out of its groove and no clamp screw has moved.",
    "**Free close force.** Mark the tendon with a pen where it leaves the bulkhead hole. Pull slowly until the finger is fully closed (stop when the fingertip touches its own palm side or the deck edge; do not pull harder). "
    "Read the scale every 5 mm of tendon travel (0, 5, 10, 15, 20, 25.5). Write the force at each. Write the peak force.",
    "**Travel.** Measure how far the pen mark moved from open to fully closed. CAD predicts about 25.5 mm (C).",
    "**Return.** Let the tendon go slowly. The finger must open to straight, against its heels. Write the angle it stops at if not.",
    "**Repeatability (U7).** Close and open slowly 20 times, pulling the tendon to the same pen mark each time. Each time, read where the fingertip ends: "
    "hold a ruler on a fixed card beside the tip and note the position to the nearest 0.5 mm.",
    "**Friction at the fingertip.** With the finger straight and horizontal, hang a 200 g bottle from the fingertip pad. Pull the tendon until it just lifts the bottle (write the force); "
    "then ease off until it just starts to sink (write the force). The gap between the two is friction. (If you also have a finger without its PTFE liners, repeat to see their effect.)",
    "**Cord check.** After the 20 cycles, look at the cord clamps and the cords: mark the cord at each clamp edge with a pen before you start, and check whether the pen marks have moved.",
])
REC("H1.1 Pull force and travel", ["Tendon travel (mm)", "0", "5", "10", "15", "20", "25.5", "Peak"],
    [["Force (N)", "", "", "", "", "", "", ""], ["Notes (finger angles, noises)", "", "", "", "", "", "", ""]],
    widths=[1.6, 0.6, 0.6, 0.6, 0.6, 0.6, 0.6, 0.7])
REC("H1.2 Other checks", ["Check", "Result", "Expected"],
    [["Travel, open to fully closed (mm)", "", "about 25.5 (C)"],
     ["MCP heel stop, degrees past straight", "", "about 2 to 2.5"],
     ["PIP heel stop, degrees past straight", "", "about 2 to 2.5"],
     ["Angle at rest after release, MCP / PIP", "", "0 / 0"],
     ["Force to just lift 200 g (N)", "", "(none yet)"],
     ["Force at which it starts to sink (N)", "", "(none yet)"],
     ["Cord pen marks moved? Cord out of groove?", "", "no"],
     ["Anything catching (heel bumps on the cord)?", "", "no"]], widths=[3.2, 1.8, 1.6])
REC("H1.3 Repeatability: where the fingertip ends after each close (mm along the ruler)",
    ["Close", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"], [["Position", "", "", "", "", "", "", "", "", "", ""]],
    widths=[0.8] + [0.55] * 10)
REC("H1.3b closes 11 to 20", ["Close", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20"], [["Position", "", "", "", "", "", "", "", "", "", ""]],
    widths=[0.8] + [0.55] * 10)
H(3, "Pass numbers")
B(["Study 09 gives no pass number for the hand-pull checks. The checks that matter: travel about 25.5 mm; both joints stop on their heels; the finger returns to straight every time.",
   "**U7 rule:** a fingertip spread above ±2 mm over the 20 closes means the finger does not curl the same way each time, and the linked one-motion finger (design fallback D-014) must be considered. Say so to Ahaan.",
   "For the free close force there is a **reference, not a pass**: the cords plus friction should take no more than 10 to 15 % of the roughly 30 N that reaches the finger (study 03's budget), "
   "that is about 3 to 4.5 N at full close. If yours is higher, the cords are too stiff or the path is rough; find out which with T4 and C1."])
H(3, "Where the result goes")
B(["Travel: confirms `TENDON_TRAVEL` (25.5 mm) and the bay's spare room (`COUPLER_MARGIN`).",
   "Spread: closes **U7**.", "Free close force: the cost of the cords, which feeds `research/calcs/return_cords.py` and study 13.",
   "A heel catching a cord, or a cord leaving its groove: tell Ahaan; it changes the finger design."])

# ----------------------------------------------------------------------------------------- K1
PB()
TEST("K1", "K1  Coupler travel and stretch (Q16, U17)")
PLAIN("The coupler slides along the rig's scale as the finger closes. The forearm has 42 mm between the comb plate and the bulkhead. "
      "The coupler with its crimp and the drive's knot takes 12 mm of that and the finger needs 25.5 mm, which leaves 4.5 mm. The braid also stretches a little when pulled hard, "
      "which the design assumes is about 0.8 mm at 40 N but has not measured. This test reads the real numbers off the scale.")
H(3, "What it answers")
B(["Is the real tendon travel at the coupler about 25.5 mm?",
   "How much does the braid (and the crimp) stretch at 40 N? (U17)",
   "After that, how much room is left before the coupler hits the comb limit? It must still be at least 1 mm.",
   "Does a crimped loop hold 40 N? (U19)"])
H(3, "Equipment")
Pp("The rig set up as in H1; luggage scale reading to at least 4.1 kg; eye protection; calipers; phone to photograph the scale.")
H(3, "The marks on the rig's scale")
Pp("The rig's mm scale has zero at the bulkhead's rear face and three marks (from the rig README; check them on the real rig with calipers).")
TB(["Mark", "Distance from the bulkhead (mm)", "Meaning"], [
    ["Open", f"{MARK_OPEN:g}", "coupler's front end, finger straight"],
    ["Closed", f"{MARK_CLOSED:g}", f"open + {TRAVEL:g} mm of travel"],
    ["Comb limit", f"{MARK_COMB:g}", f"the {BAY:g} mm run minus the {STACK:g} mm coupler stack: the front end of the finger's crimp sleeve must not pass this"],
], widths=[1.2, 2.0, 3.4])
Pp(f"**Prediction (C):** at full close the coupler's front end is at {MARK_CLOSED:g} mm, which leaves {SPARE_AT_FIST:g} mm to the comb limit "
   f"(the design's {P.COUPLER_MARGIN:g} mm spare, less the {OPEN_GAP:g} mm open gap). With {BRAID_STRETCH:g} mm of braid stretch (E) that falls to about {SPARE_AT_FIST - BRAID_STRETCH:.1f} mm. "
   "Always read the **front end of the finger loop's crimp sleeve** (the end nearest the bulkhead) on the scale. The coupler body's front face is 5 mm further on and the pin 7.5 mm.")
UNSURE("The scale reads to about 0.5 mm, which is too coarse for a 0.8 mm stretch. For the stretch, measure with calipers from a fixed point on the rig (the bulkhead post's rear face) to the coupler's front end.")
H(3, "Steps")
N([
    "With the finger straight and the tendon just taut: read the coupler on the scale and photograph it (**open**).",
    "Pull slowly with the luggage scale until the finger is fully closed. Read the coupler position (**closed**) and the scale force. Travel = closed − open.",
    "Hold the finger at full close (a card shim under the fingertip, or its own palm side, so it cannot go further). **Put on eye protection.** Raise the pull to 10, 20, 30, then 40 N (4.1 kg), waiting 10 s at each. "
    "At each step measure the distance from the bulkhead's rear face to the coupler's front end with calipers. Stretch at 40 N = the 40 N distance minus the 10 N distance.",
    "At 40 N hold for 60 s. Measure again (creep). Look at the crimped loop: has it slipped, or has the braid pulled out? Look at the knot or clamp at the fingertip.",
    "Release the pull slowly to zero. The cords should open the finger and pull the coupler back to the open mark (within 0.5 mm). Read the scale and the calipers again. If it does not come back, tell Ahaan.",
    "Using the 40 N reading, work out the spare: comb limit mark − coupler front end at 40 N. It must be **at least 1 mm**.",
])
REC("K1.1 Coupler position and force", ["Condition", "Scale reading (mm)", "Calipers from bulkhead rear face (mm)", "Force (N)", "Notes"],
    [["Open, tendon just taut", "", "", "", ""], ["Fully closed, light pull", "", "", "", ""],
     ["10 N at closed", "", "", "10", ""], ["20 N at closed", "", "", "20", ""], ["30 N at closed", "", "", "30", ""],
     ["40 N at closed", "", "", "40", ""], ["40 N after 60 s", "", "", "40", ""], ["Released to zero", "", "", "0", ""]],
    widths=[1.7, 1.1, 1.6, 0.8, 1.4])
REC("K1.2 Derived numbers", ["Quantity", "Result", "Prediction"],
    [["Travel, open to closed (mm)", "", f"{TRAVEL:g} (C)"], ["Stretch, 10 N to 40 N (mm)", "", f"about {BRAID_STRETCH:g} (E)"],
     ["Creep in 60 s at 40 N (mm)", "", "(none yet)"], ["Spare room to the comb limit at 40 N (mm)", "", f"about {SPARE_AT_FIST - BRAID_STRETCH:.1f}"],
     ["Crimped loop held 40 N for 60 s without slipping? (Y/N)", "", "yes"]], widths=[3.4, 1.6, 1.6])
H(3, "Pass numbers")
B(["**The coupler stays at least 1 mm from the comb limit** at full close with a 40 N pull (the rig's design limit).",
   "The crimped loop and the tendon hold 40 N for 60 s with no slip or damage (U19)."])
H(3, "Where the result goes")
B(["Closes **Q16** (is the coupler's travel margin enough?) and **U17** (braid stretch). If the spare is below 1 mm, the bay or the coupler length must change; tell Ahaan.",
   "Stretch and creep: tell the firmware, which takes up creep when it homes; they set when a loop must be re-crimped.",
   "`COUPLER_MARGIN` and `TENDON_TRAVEL` in `params/odin_params.py` stay unless the measurement disagrees."])

# ----------------------------------------------------------------------------------------- K2
PB()
TEST("K2", "K2  Coupler release: pull force and index's push (U29, U31)")
PLAIN("If the power dies while the hand grips, the user frees each finger by hand: on four couplers they pull a small tab 3 mm along the coupler's steel pin, and on index they push the pin 3 mm with a 1.5 mm hex key. "
      "Both loops of tendon wrap that pin, so they grip it harder the more the tendon is pulled. The design only estimates how hard the pull is (about 4 to 36 N, plus the pin's own snug grip). "
      "This test measures it on the rig, with the tendon held at several tensions, so we know whether a person can really do it.")
H(3, "What it answers")
B(["How hard must the tab be pulled to free both loops with the tendon at 0, 10, 20 and 40 N? (U29)",
   "How much does a dry PTFE film on the pin help?",
   "Can a bare fingernail, a bent paper clip or a pen tip do it, and up to what tension?",
   "How hard is index's push with the 1.5 mm key, and can it be aimed by feel? (U31)"])
H(3, "Equipment")
Pp("The rig set up as in K1 with a **tabbed** coupler (`cad/coupler_v2`; the rig's tab is on the −X side), a Ø2 × 6 pin pressed into its tab with a drop of cyanoacrylate, "
   "and the pin holes drilled (near wall Ø2.0, far wall Ø2.2: DEFAULT until the coupon). A second coupler body printed from `coupler_index_print.stl` with **both** walls drilled Ø2.0 and a Ø2 × 4 pin. "
   "Two luggage or spring scales with S-hooks (one for the tendon, one for the tab; each reading at least 4.1 kg for the tendon and 1.5 kg for the tab); a bent paper clip; a pen; "
   "a 1.5 mm hex key (measure its two legs with the calipers and write them down); dry PTFE spray (optional); eye protection; **a second person**.")
H(3, "Safety")
Pp("**Put on eye protection and stay clear of the tendon's line.** Freeing the pin lets a loaded tendon go: the finger opens suddenly and the drive's tendon end springs back. Never load the tendon above 40 N, and step up (10, 20, 40 N).")
H(3, "Steps: the pull tab")
N([
    "Set up as in K1 steps 1 to 3: finger fully closed against a card shim so it cannot close further, the drive loop and the finger loop on the pin, the luggage scale (scale A) hooked to the drive tendon's end.",
    "**0 N first.** With the tendon slack, hook the tab's ring with scale B and pull slowly along the pin (toward −X) until the pin has moved 3 mm. Write the peak force. This is the snug grip of the near wall on its own. "
    "Push the pin back home and check it seats.",
    "**10 N.** Person A pulls scale A to 10 N and holds it steady. Person B hooks the ring with scale B and pulls slowly and steadily along the pin until both loops come free (the finger opens). "
    "Write the **peak** force on scale B (the highest reading before the pin moves) and whether the loops came free at 3 mm.",
    "Re-fit the loops and the pin. Repeat three times at 10 N, then three times at 20 N, then three times at 40 N. **Stop** if the peak goes past 50 N on scale B, and write down where you stopped.",
    "Spray a light film of dry PTFE on the pin (leave it to dry), re-fit, and repeat at 20 N and 40 N, three times each.",
    "**By hand.** Person B tries to do the pull without the scale, using a fingernail, then a bent paper clip, then a pen tip, at 10 N and at 20 N (and at 40 N if 20 N was possible). Write which methods worked and which slipped off the ring. "
    "Also hook the ring with the scale and pull as hard as you comfortably can with each method, and write the highest force you reached (this is what a person can do).",
    "**Easing the tension.** At 40 N, push the finger a little further closed by hand to slacken the tendon, then try the pull again. Write whether it is much easier.",
    "**Pulling sideways.** At 20 N, pull the tab 20° off the pin's axis once, and write whether the pin jams (this shows how careful a user must be).",
])
H(3, "Steps: index's push")
N([
    "Swap in the index-type coupler (both walls Ø2.0, the Ø2 × 4 pin, flush with both sides). Set the coupler at about 7 mm of travel (the index service position: the key reaches the pin only from 5 mm of travel on).",
    "With the tendon at 0, 10, 20 and 40 N (person A holds it), put the key's short leg into the pin's end from the thumb side (the rig's −X side) and push the pin 3 mm toward +X, until the key's bend is about 10 mm from the body. "
    "A scale cannot easily measure this push, so write **how it felt**: 1 = a light finger push, 2 = a firm thumb push, 3 = needs the palm or a tool, 4 = it will not move. Write what you pushed with.",
    "Check that the pin **stays in the coupler** after 3 mm and that both loops are free. Then push a second pin 4 mm (right through) to see that it falls out, so the team knows to stop at 3 mm.",
    "Move the coupler to 5 mm, then to the open stop (0.5 mm). Write whether the key's short leg can reach the pin on the **rig** at each (on the rig there is no lid screw tab, so it will reach: this only checks that the key's legs are the lengths the CAD assumed, 45 mm long leg and 14 mm short leg).",
    "Try to aim the key **by feel** with your eyes closed or the bay covered with a card, three times. Write how many times it went into the pin first time.",
])
REC("K2.1 Pull force (tabbed coupler), peak on scale B in newtons", ["Tendon tension (N)", "Pin", "Try 1", "Try 2", "Try 3", "Loops free at 3 mm? (Y/N)", "Notes"],
    [["0", "dry", "", "", "", "", ""],
     ["10", "dry", "", "", "", "", ""], ["20", "dry", "", "", "", "", ""], ["40", "dry", "", "", "", "", ""],
     ["20", "PTFE film", "", "", "", "", ""], ["40", "PTFE film", "", "", "", "", ""]],
    widths=[1.1, 0.9, 0.7, 0.7, 0.7, 1.2, 1.5])
REC("K2.2 What a hand can do (highest comfortable pull on the ring, in newtons)", ["Method", "At 10 N tension: worked? (Y/N)", "At 20 N: worked?", "At 40 N: worked?", "Highest force reached (N)"],
    [["Fingernail", "", "", "", ""], ["Bent paper clip", "", "", "", ""], ["Pen tip", "", "", "", ""], ["Eased first (40 N)", "", "", "", ""]],
    widths=[1.6, 1.4, 1.2, 1.2, 1.4])
REC("K2.3 Index's push with the 1.5 mm key (feel scale 1 to 4)", ["Tendon tension (N)", "Feel (1 to 4)", "Pin stayed in the coupler? (Y/N)", "Both loops free? (Y/N)", "Notes"],
    [["0", "", "", "", ""], ["10", "", "", "", ""], ["20", "", "", "", ""], ["40", "", "", "", ""]],
    widths=[1.3, 1.1, 1.6, 1.4, 1.6])
REC("K2.4 The hex key and aiming", ["Quantity", "Result", "Assumed in the CAD"],
    [["Key's long leg (mm)", "", "45"], ["Key's short leg (mm)", "", "14"], ["Pushed 4 mm: did the pin fall out? (Y/N)", "", "yes"],
     ["Aimed by feel: first-time hits out of 3", "", "(none yet)"]], widths=[3.0, 1.6, 2.0])
H(3, "Pass numbers")
B(["**Proposed, not yet confirmed by Ahaan:** at 20 N of tendon tension a bare fingernail or a bent paper clip frees the pin, with a peak pull of **10 N or less**. A fingernail is guessed to manage about 5 to 10 N, so this may need the PTFE film or easing the tension first.",
   "Index's push is **2 or lower** (a firm thumb push) at 20 N.",
   "The pin stays in the coupler after a 3 mm pull or push at every tension, and both loops come free every time.",
   "If the pull at 40 N is much more than a person can do, write the highest tension at which it works: that tension is the limit of the release (the drive's hold current also sets how hard a stalled finger pulls, see T3 and T5)."])
H(3, "Where the result goes")
B(["Closes **U29** and **U31** (the pull and push forces and the key's reach). The forces and the by-hand results go into Document 2 (B14) and the assembly procedure's emergency release (S7).",
   "If a bare pull fails at 20 N even with PTFE: a bigger ring, a longer lever tab, a polished pin or a narrower slot are the options. Tell Ahaan; it changes `cad/coupler_v2`.",
   "The measured key legs replace the 45 / 14 mm assumed in `cad/coupler_v2` (the 5 mm threshold for index's key comes from them)."])

# ----------------------------------------------------------------------------------------- U30
PB()
TEST("U30", "U30  Coupler roll")
PLAIN("A coupler hangs on two tendons that pull along one straight line, so it can turn about that line, like a bead on a string. Nothing but the braid's own twist and a little friction stops it. "
      "The forearm's layout gives each coupler its own turn angle so that the tabs miss each other, and it keeps its clearances for that angle plus or minus 10°. "
      "This test finds out whether a coupler really stays where it is put. **Run it before anyone designs guide ribs for the bay.**")
H(3, "What it answers")
B(["Does a coupler keep its angle with the rig on its side, where the tab's weight turns it? (U30)",
   "If you twist it by hand, does the braid bring it back, or does it stay?",
   "Does its angle drift as it slides along its run?"])
H(3, "Equipment")
Pp("The rig as in K2 with the tabbed coupler on its Ø2 × 6 pin; a way to tilt the rig onto its side and hold it there (clamps and a block); a printed protractor sheet or a phone with a level app; a phone to photograph the coupler square-on from the comb end; calipers.")
H(3, "Steps")
N([
    "Set the rig upright on its feet, as built, with the coupler's slot up. Hold the tendon at 5 N with scale A. Photograph the coupler square-on from the comb end with the protractor sheet behind it. Read its roll from the photo (0° = slot straight up).",
    "Tilt the rig 90° onto its side, tab down, then tab up, so the tab's weight turns the coupler (this is the forearm horizontal, the worst case). Photograph again at 5 N and at 20 N. Write the change in angle.",
    "With the rig on its side at 5 N, twist the coupler 30° by hand and let go. Write the angle after 10 s: back to where it was, part of the way, or staying put. Repeat at 20 N and at 0 N (tendon slack).",
    "Slide the coupler from the open stop to full close and back, with the rig on its side at 5 N. Photograph it at the open stop, at the middle and at full close. Write the angle at each.",
    "Close the finger and open it five times. Write whether the angle drifts from one cycle to the next.",
])
REC("U30.1 Coupler roll (degrees from slot up; write the sign as seen from the comb end)", ["Condition", "5 N tension", "20 N tension", "0 N (slack)", "Notes"],
    [["Upright, as set", "", "", "", ""], ["Rig on its side, tab down", "", "", "", ""], ["Rig on its side, tab up", "", "", "", ""],
     ["After a 30° twist, 10 s later", "", "", "", ""], ["At the open stop", "", "", "", ""], ["At the middle of travel", "", "", "", ""],
     ["At full close", "", "", "", ""], ["After 5 close and open cycles", "", "", "", ""]], widths=[2.2, 1.0, 1.0, 1.0, 1.5])
H(3, "Pass numbers")
B(["**The coupler stays within ±10° of where it was set** on its side at 5 N and along its whole run (the clearance checks in the CAD cover the design roll plus or minus 10°; the tightest coupler has about 20 to 25° before something touches).",
   "A 30° twist comes back to within 10°, or the coupler at least stays inside the 20° limit."])
H(3, "Where the result goes")
B(["Closes **U30**. If the coupler turns more than 20° or does not stay put: stop and tell Ahaan. The options are thin guide ribs in the collar for the bodies to rest on, or a two-strand drive loop (which changes the spool). Neither is designed yet, on purpose.",
   "If it holds: the roll angles in the assembly procedure (step 8) stay as they are, and Document 1's section 3.4 loses its caution."])

# ----------------------------------------------------------------------------------------- T4
PB()
TEST("T4", "T4  Tendon friction")
PLAIN("Friction in the path (the comb post, the curved sheath, the finger's joints) eats some of the motor's pull. "
      "We hang a known weight on the tendon, pull it up slowly and read the force, then lower it slowly and read the force again. "
      "The two readings give the loss, and the method does not need the weight or the scale to be exact.")
H(3, "What it answers")
B(["What fraction of the pull reaches the fingertip with the finger straight and with it fully bent? (U4)",
   "How much of the loss is the sheath alone, and does the 25 mm bend radius make it much worse than a straight sheath? (U14)",
   "What friction coefficient μ does the braid on printed plastic or PTFE have? (U6)"])
H(3, "Equipment")
Pp("The rig with the full path assembled and the drive **removed** (no spool); a 1 kg weight (a 1 litre water bottle with cap, weighed); a second weight of 2 kg; luggage scale; tape; pen; calipers.")
H(3, "The method in one paragraph")
Pp("Hang a weight W on one end of the tendon. Pull the other end with the luggage scale at a slow steady speed (about 10 mm per second). "
   "Going up the scale reads **F_raise**, which is more than W because friction adds to the weight. Going down the scale reads **F_lower**, "
   "which is less than W because friction holds the load back. Then:")
B(["**η = √(F_lower ÷ F_raise)** (path efficiency: the share of the pull that gets through in one direction)",
   "**μ = ln(F_raise ÷ F_lower) ÷ (2 × θ)**, where θ is the total angle the tendon turns through the path, in radians (ln is the natural logarithm; a calculator or spreadsheet has it)."])
H(3, "Setup")
N([
    "Fit the whole path: the tendon runs from the weight, through the finger and its liners, the knuckle block, the sheath, the bulkhead's 2.2 mm hole, past the coupler (leave it off; "
    "you are pulling the tendon directly), and the comb post's tube. Pull from the end that comes out of the comb post, along the line the spool's tendon would take "
    f"(the drive sits yawed {COMB_BEND:g}° so that its tendon reaches the comb at {COMB_BEND:g}° to the rig axis). On the rig this is the full path: comb 4.4° + sheath 42.6° + finger.",
    "Tie the weight to the tendon at the fingertip end, where it leaves the finger. Let it hang freely. "
    "If the tendon rubs on the fingertip's edge as it hangs, steer it with a smooth Ø3 pin held beside the tip and **count that extra turn** in θ (write the angle down).",
    f"Total turn θ for each path (estimates, E): comb {COMB_BEND:g}° + sheath {SHEATH_BEND:g}° = {PATH_DEG:.1f}° = {TH_PATH:.2f} rad. "
    f"Finger fully bent adds about {FINGER_BENT_DEG:g}° (90° at each joint) = {TH_FULL:.2f} rad in total. "
    "The sheath's 42.56° is the index's palm route (two 21.28° arcs of 25 mm radius). The finger's share is an estimate: the tendon turns by about the joint angles; refine it from the CAD if it matters.",
])
H(3, "Steps (repeat each path 5 times; use 1 kg, then 2 kg for the best path)")
N([
    "**Path 1: whole path, finger straight.** Raise the weight about 20 mm at a slow steady speed and read the scale while it moves (the middle of the lift, not the start). Write F_raise. Lower at the same speed, write F_lower.",
    "**Path 2: whole path, finger taped fully bent** (the rig lets the finger close to about 90/87, the same as the palm; tape it there so it cannot move). Same readings. **This is the one that has a pass number.**",
    "**Path 3: sheath alone.** Take the finger off the knuckle block and hang the weight from the tendon where it comes out of the block's socket end; same readings. (This leaves the comb post, the sheath and the block.)",
    "**Path 4: a straight sheath of the same length** laid on the bench (same tendon, same weight, 0° turn except the comb). This shows how much of Path 3's loss is the sheath's bend. (U14)",
    "**Optional, for μ (U6):** hang 1 kg over a printed PETG round bar, then over a short PTFE tube, then over a steel pin, each with the tendon turning 90° and then 180° (hold the bar still). Use the same raise-and-lower method; θ = π/2 or π.",
])
REC("T4.1 Raise and lower", ["Path", "θ (rad)", "Weight W (N)", "F_raise (N), 5 runs", "F_lower (N), 5 runs", "Mean F_raise", "Mean F_lower", "η", "μ"],
    [["1 whole path, finger straight", f"{TH_PATH:.2f}", "", "", "", "", "", "", ""],
     ["2 whole path, finger fully bent", f"{TH_FULL:.2f}", "", "", "", "", "", "", ""],
     ["3 sheath alone", "", "", "", "", "", "", "", ""],
     ["4 straight sheath", "", "", "", "", "", "", "", ""],
     ["Extra: PETG bar 90° / 180°", "1.57 / 3.14", "", "", "", "", "", "", ""],
     ["Extra: PTFE tube 90° / 180°", "1.57 / 3.14", "", "", "", "", "", "", ""],
     ["Extra: steel pin 90° / 180°", "1.57 / 3.14", "", "", "", "", "", "", ""]],
    widths=[1.5, 0.5, 0.6, 1.1, 1.1, 0.6, 0.6, 0.4, 0.4], size=8)
Pp(f"**Check on the pass number (C):** η ≥ 70 % over {TH_FULL:.2f} rad needs an average μ of no more than {MU_MAX_FULL:.2f}. The study assumed μ between 0.05 and 0.3 (U6, no published value for braid on printed plastic).")
H(3, "Pass number (study 09)")
Pp("**Path efficiency ≥ 70 %✱ fully bent.** (Path 2.)")
H(3, "Where the result goes")
B(["Closes **U4**. η at full bend sets the real force reaching the finger from the motor (the firmware's current-to-force table).",
   "μ values: **U6**. Update the friction numbers in the study and routing calculations (`research/calcs/tendon_routes.py`).",
   "Path 3 against Path 4: closes **U14**. If the 25 mm bend is much worse than a straight sheath, the rig's minimum bend radius must be re-chosen, and tell Ahaan.",
   "A fail on Path 2 with a fine Path 3: the finger's joints and liners are the problem, so look at the liners, the heel bumps and the tendon's path through the finger."])

# ----------------------------------------------------------------------------------------- U15
PB()
TEST("U15", "U15  Closing path and cord tuning")
PLAIN("The thumb is designed to meet the index finger when the index's knuckle (MCP) has closed to about 80° and its middle joint (PIP) is still only about 11°. "
      "That only happens if the finger curls knuckle-first, with the middle joint lagging. The finger's two elastic cords set the order. "
      "We film the finger closing slowly, read the two angles frame by frame, and adjust the cords until it follows the path we need. "
      "The measured path is then given back to the design so the thumb's geometry can be re-checked against what the finger really does.")
H(3, "What it answers")
B(["Does the real finger close MCP-first, as the thumb study (04a) assumes? (U15)", "Which cord sizes and pre-tensions give the right path? (D-033)",
   "How does the measured (curved) path change the thumb's pinch and tripod margins? (U20: Ahaan passes the table on for re-scoring)"])
H(3, "Targets (set by the thumb's pinch pose)")
B(["**PIP 9.5 to 13° when the MCP reaches 80°.**", "**PIP ≤ 0.2 × MCP for every MCP angle below 60°.**",
   "Also note PIP when the MCP is 90° (the tripod pose wants about 13.6°; the cord model's best fit gives about 16°)."])
H(3, "Equipment")
Pp("The rig with the finger and cords fitted (H1 setup); the luggage scale for hand-pulling; phone on a stand at 60 frames per second; graph paper or a printed protractor taped behind the finger; dots of coloured tape; "
   "a free tool for stepping through video frame by frame (for example the VLC player, or the free Tracker program) and a protractor on screenshots.")
H(3, "Setup")
N([
    "Put the camera level with the finger, at right angles to the plane the finger bends in, about 300 mm away so the whole finger fills the frame. Tape the graph paper behind the finger, as close as you can, in the same plane.",
    "Put small dots of coloured tape on: the MCP pin end, the PIP pin end, the **DIP crease** (the point 21.6 mm along from the PIP pin on the back of the distal link) and the fingertip pad point. These give the lines you read angles from.",
    "**Angles:** MCP = the angle between the proximal link (MCP pin to PIP pin) and the same line in the first frame (finger straight). "
    "PIP = how far the distal link (PIP pin to DIP crease dot) has turned relative to the proximal link, compared with the first frame.",
    "Start with both cords **just taut** (pre-tension 0) and the **starting cords: 2 × 1.0 mm PIP + 0.8 mm MCP**.",
])
H(3, "Steps")
N([
    "Film the finger from straight to fully closed while a second person pulls the tendon **slowly** with the luggage scale (about 10 s for the whole close, no jerks). A second person calls out the scale reading at the film's start, the middle and the end. Do 3 runs.",
    "Step through one run frame by frame, **about every 5 frames** (every 0.08 s at 60 fps), and read the MCP and PIP angles from the graph paper or by drawing the lines on screenshots. Write them in the path table.",
    "Plot PIP against MCP. Check the two targets. Write the PIP at MCP = 40°, 60°, 80° and 90° (read between points where needed).",
    "**Change one thing** from the tuning table below, write it in the cord log, and film again.",
    "Repeat until both targets are met on three runs in a row. **Record the final cords and pre-tensions.** Tighten the clamp screws and mark the cords at the clamps with a pen.",
    "**Later, with the motor (step 10 of the order of work, after T3):** repeat once or twice with the drive pulling at `d 0.15` (the stall guard only acts above duty 0.15). The path must match the hand-pulled path; if not, friction in the drive path is changing it.",
    "Give the final path table and the cord log to Ahaan, so study 04a's pinch and tripod can be re-scored with the real path.",
])
Pp("**How to set pre-tension.** 'Just taut' means the cord has no slack and no stretch with the finger straight on its stops. To add pre-tension, loosen the clamp screw, pull the cord end through the clamp "
   "by the amount you want (mark the cord with a pen at the clamp edge, then measure how far the mark has moved), and tighten the screw. The MCP cord's adjustable end is the **M3 screw in the knuckle block**; the PIP cord's is the **M2 screw on the fingertip link**.")
TB(["What you see", "Change this first", "Or this"], [
    ["PIP too high at MCP 80° (the middle joint closes too early)", "More PIP pre-tension (1 mm at a time at the distal clamp)", "Stiffer PIP cord (add a strand or use a thicker one), or a softer MCP cord (thinner), or less MCP pre-tension"],
    ["PIP too low at MCP 80° (middle joint closes too late)", "Less PIP pre-tension", "Softer PIP cord (one strand or thinner), or a stiffer MCP cord, or more MCP pre-tension"],
    ["PIP above 0.2 × MCP early on, below MCP 60°", "More PIP pre-tension (it acts most at small angles)", "A stiffer PIP cord"],
    ["Finger does not return fully to straight", "Check the clamps and cord friction in the grooves; add pre-tension to both cords a little", "A thicker cord; the cord must also be free to slide over the heels"],
    ["Jerky closing", "Cord rubbing in a groove or over a heel; clean and check", "Free the cord; talk to Ahaan if the groove is the cause"],
], widths=[2.3, 2.3, 2.2])
Pp("From the cord model (`research/calcs/return_cords.py`, a stiffness ratio of 4.4): a PIP pre-tension equal to the MCP's puts the PIP at about 8.8° at MCP 80°; with no PIP pre-tension it is about 19°. "
   "So a few millimetres of PIP pre-tension moves the answer a lot. These are model numbers, in example units: the real cords decide.")
REC("U15.1 Closing path (one run, about every 5 frames)", ["Frame", "MCP (°)", "PIP (°)", "PIP ÷ MCP", "Scale force (N), if read", "Frame", "MCP (°)", "PIP (°)", "PIP ÷ MCP", "Scale force (N), if read"],
    [["", "", "", "", "", "", "", "", "", ""] for _ in range(14)], widths=[0.5, 0.6, 0.6, 0.6, 0.8, 0.5, 0.6, 0.6, 0.6, 0.8], size=8)
REC("U15.2 Cord log", ["Run", "MCP cord (mm)", "MCP pre-tension (mm)", "PIP strands × size", "PIP pre-tension (mm)", "PIP at MCP 40°", "at 60°", "at 80°", "at 90°", "Targets met?"],
    [["1", "0.8", "0", "2 × 1.0", "0", "", "", "", "", ""]] + [[str(i), "", "", "", "", "", "", "", "", ""] for i in range(2, 9)],
    widths=[0.4, 0.6, 0.7, 0.8, 0.7, 0.6, 0.5, 0.5, 0.5, 0.6], size=8)
H(3, "Pass numbers")
B(["**PIP 9.5 to 13° when the MCP reaches 80°, and PIP ≤ 0.2 × MCP below MCP 60°.**"])
H(3, "Where the result goes")
B(["Final cords and pre-tensions: the finger's README and the parts list (cord sizes and counts).",
   "The path table: Ahaan gives it to the design assistant to re-score study 04a's pinch and tripod (closes **U15** and **U20**).",
   "If no cord combination reaches the targets: tell Ahaan; the design options are a torsion spring at the PIP or the shared-cord plan with a re-solved thumb (Q17)."])

# ----------------------------------------------------------------------------------------- T2
PB()
TEST("T2", "T2  Drive characterisation")
PLAIN("We find out how fast the motor really turns, how much current it draws, how strong it pulls, and whether its gear ratio is what the seller says. "
      "We do this with the drive block taken off the rig and clamped at the bench edge, so the tendon can hang straight down with a water bottle on it.")
H(3, "What it answers")
B(["Is the gear ratio right? (counts per output turn)", "No-load speed and current at the planned voltage.", "How much pull the motor makes at a given current, for each gearing and each spool (U9).",
   "Which gearing (A: 1:150 with the 3.0 mm spool, or B: 1:250 with the 3.5 mm spool) is better?"])
H(3, "Equipment")
Pp("The drive block with motor, encoder, driver board and INA226 wired as in `firmware/README.md`; spool A and spool B; bench supply at 7.4 V, 1 A limit; multimeter; weights from the kitchen-scale-weighed set; C-clamps; soft box; marker.")
H(3, "Setup")
N([
    "**Take the drive off the rig** (unscrew its 4 M3 screws). Clamp its base to the bench edge so the base's hanging slot, under the spool's winding, is **beyond the edge**. Check that a weight hung from the tendon through the slot hangs free.",
    "Fit a spool (start with spool B on the 1:250 motor, spool A on the 1:150). Tie the tendon to the spool's anchor hole with a knot on the far side and wind at least 3 turns before loading.",
    "Tie a loop at the tendon's free end for the weights. Put the soft box under the weights.",
    "Do the first power-up checks (section 6.2) if you have not already.",
])
H(3, "Steps")
N([
    "**Ratio check.** Type `z`. Turn the spool by hand exactly **5 turns** (draw a line on the flange to count). Type `?`. The count ÷ 5 is the counts per output turn. "
    f"Expected: 4 × 7 × the ratio, so about {COUNTS_PER_TURN[KA]:g} for 1:150 and {COUNTS_PER_TURN[KB]:g} for 1:250. Write both.",
    "**No-load speed and current.** With the tendon slack (a light 50 g weight on the end), type `t2 0.8 2000`. The monitor prints a CSV line every 5 ms. "
    "Read `speed_cps` once it is steady and `mA_supply`; `duty` shows the actual duty (the voltage cap may lower it). "
    "Output turns per second = speed_cps ÷ counts per output turn. The motor current is roughly `mA_supply ÷ duty` (see the note in section 6.2).",
    "**Pull against hanging weights.** Hold the weight in your hand, slack. Type `t2 0.3 1500`, and let go of the weight as the spool takes up the tendon. "
    "Start with 0.5 kg and raise the duty (0.3, 0.4, 0.5, 0.6) until the weight **rises steadily**. Read `mA_supply` while it rises steadily: that is the current for that pull. "
    "**Held readings:** type `guard 2000` first (the stall guard then waits 2 s). With the weight just held (not rising), read `mA_supply`, then type `s` at once. **Keep the duty at 0.6 or below** (the gears' design load). "
    "If the motor cannot hold the weight, the stall guard coasts it when its time is up (the monitor says '# STALL -> coast') and **the weight drops**: write down the highest duty that held it, and the peak `mA_supply`. Reset the board (or `guard 300`) when you finish.",
    "Repeat with 1, 2 and 3 kg, then 3.6 kg (35 N) and 4.1 kg (40 N) if the motor can lift them. **Do not lift more than about 25 mm per run** (check the count with `?`; the spool holds only about 1.3 turns of winding). "
    "Lower the weight back with `d -0.3` then `s`; do not let it free-fall.",
    "Repeat the whole test for each gearing and spool, and for two units of each.",
    "Cross-check one steady reading against the multimeter in series with the supply.",
])
REC("T2.1 Ratio and no-load", ["Unit", "Spool", "Counts per 5 turns", "Counts per turn", "Expected counts per turn", "Difference (%)", "Voltage (V)", "speed_cps", "Output rpm", "mA_supply", "duty", "mA ÷ duty"],
    [["", "", "", "", "", "", "", "", "", "", "", ""] for _ in range(4)], widths=[0.5, 0.5, 0.6, 0.6, 0.7, 0.6, 0.5, 0.5, 0.5, 0.5, 0.4, 0.5], size=7.5)
REC("T2.2 Pull vs current (one line per weight and duty)", ["Unit / spool", "Weight (kg)", "Pull (N) = kg × 9.81", "Duty", "Lifts? (Y/N)", "Rising speed (cps)", "mA_supply", "mA ÷ duty", "Notes"],
    [["", "", "", "", "", "", "", "", ""] for _ in range(14)], widths=[0.9, 0.6, 0.8, 0.5, 0.6, 0.7, 0.7, 0.6, 1.2], size=8)
H(3, "Pass numbers (study 09)")
Pp("**Pull ≥ 35 N✱ within the continuous current limit; counts match the ratio ±2 %.**")
Pp("The continuous current limit is **the motor's rated current from its listing, checked in T0**. Write it here once T0 is done: ____ A. Study 09 gives no other number.")
H(3, "Where the result goes")
B(["Counts per turn: the real gear ratio (**U9**). Put it into the firmware's `home` numbers and the T3 calculation.",
   "Current against pull: the firmware's current-to-force table (the grip-force limit), and the choice of gearing and spool (**U9**).",
   "No-load speed and the pull: the close time prediction (T5) and the 6.0 V against 7.4 V question (Q11).",
   "The stall load and the weights each unit lifted: the safe load limit for the gear train."])

# ----------------------------------------------------------------------------------------- T3
PB()
TEST("T3", "T3  Hold without power (back-drive)")
PLAIN("If the gearbox lets a load turn the motor backwards, a gripping hand would slowly open when the power is cut. "
      "We load the drive with about 35 N of hanging weight, cut the power, and log how far the tendon creeps in 60 s. "
      "We do it with the motor braked (wires shorted) and with it coasting (wires open).")
H(3, "What it answers")
B(["Does the chosen gearbox hold a grip with the power off? (U3)", "Is a holding current needed, which would heat the motor? (checked later in T11)"])
H(3, "Equipment")
Pp("Same as T2 (drive off the rig, clamped at the bench edge); the 3.6 kg weight (35 N, weighed); soft box; stopwatch (the firmware prints the time).")
H(3, "Setup")
Pp("As in T2. Wind the tendon so that the weight, once lifted by the motor, has at least 25 mm still to rise. Have the soft box under the weight.")
H(3, "Steps")
N([
    "Type `z`. Hold the 3.6 kg weight, slack, and type `t3 0.5 1500 60 b`. The motor pulls for 1.5 s, then **brakes**, and the monitor logs the encoder count every second for 60 s (`creep_counts`). "
    "If the weight cannot be lifted at duty 0.5, the stall guard fires and the weight drops: lower the weight (try 2.5 kg) and tell Ahaan which weight the unit lifts.",
    "Read `creep_counts` at 60 s. Convert to mm: counts × mm per count. For the nominal numbers, "
    f"spool A on 1:150 is {MM_PER_COUNT[KA]:.4f} mm per count and spool B on 1:250 is {MM_PER_COUNT[KB]:.4f} mm per count (C; use your measured counts per turn from T2). "
    f"The 0.5 mm limit is then about {CREEP_COUNTS[KA]:.0f} counts (A) or {CREEP_COUNTS[KB]:.0f} counts (B).",
    "Lower the weight to the box, wind it up again and repeat with `t3 0.5 1500 60 c` (**coasting**). The weight may sink quickly: be ready, and keep your feet clear. This shows what happens if the power is lost.",
    "Repeat for the other gearing and for two units of each.",
    "**Optional finger version of U3:** with the drive on the rig and the finger pressed on the kitchen scale (T5 setup) at a steady force, type `s` (brake). Read the scale after 0, 10, 30 and 60 s.",
])
REC("T3.1 Creep", ["Unit / spool", "Load (kg, N)", "Braked: creep_counts at 60 s", "Braked: creep (mm)", "Coasting: creep_counts at 60 s", "Coasting: creep (mm)", "Notes"],
    [["", "", "", "", "", "", ""] for _ in range(6)], widths=[0.9, 0.9, 1.1, 0.9, 1.1, 0.9, 1.0], size=8)
REC("T3.2 Optional: force on the kitchen scale after the power is cut (brake)", ["Unit", "At cut (N)", "10 s", "30 s", "60 s"],
    [["", "", "", "", ""], ["", "", "", "", ""]], widths=[1.5, 1.2, 1.2, 1.2, 1.2])
H(3, "Pass number (study 09)")
Pp("**Creep ≤ 0.5 mm of tendon in 60 s braked; otherwise firmware uses hold current (and T11 checks the heat).**")
H(3, "Where the result goes")
B(["Closes **U3**. A pass means the firmware can brake to hold a grip. A fail means it must run a hold current, and the hand's heat test (T11) needs the new number.",
   "The coasting result decides how urgent the wrist's mechanical release is (study 09's power-loss note, T13)."])

# ----------------------------------------------------------------------------------------- T5
PB()
TEST("T5", "T5  Single-finger grip, speed and life")
PLAIN("With the drive screwed onto the rig and the finger tuned, we measure the force of the fingertip on a kitchen scale, "
      "how long the finger takes to close and open, whether it curls the same way each time, and whether the parts last 1,000 and then 10,000 closes.")
H(3, "What it answers")
B(["How hard does the fingertip press, for a given motor current, at several finger poses?", "How long does a full close and a full open take? Is 6.0 V enough, or do we need 7.4 V (Q11)?",
   "Is the force predictable from the duty and the current, cold and after 5 minutes of gripping? (U10)",
   "Does the finger curl the same way every time? (U7)", "Do the cords, tendon, crimp and printed parts last 10,000 cycles?"])
H(3, "Equipment")
Pp("The complete rig: drive screwed on with 4 × M3 screws, coupler, sheath, finger; bench supply at 7.4 V, 1 A (raise carefully); kitchen scale (pan 30 mm high or less); card shims; "
   "phone (60 fps); stopwatch; IR thermometer (optional); laptop with serial logging.")
H(3, "Setup and homing")
N([
    "Screw the drive to the rig through its 4 corner holes. Join the drive tendon's knotted loop and the finger's crimped loop on the coupler pin. Check that the tendon runs through the comb post and the bulkhead hole.",
    "Place the coupler at the open mark by turning the spool by hand. Type `z`.",
    "**Set the travel counts.** Counts for 25.5 mm = 25.5 ÷ (2π × spool radius) × counts per output turn. "
    f"Nominally {HOME_COUNTS[KA]:.0f} for spool A with 1:150 (about 5700 as in the firmware README) and {HOME_COUNTS[KB]:.0f} for spool B with 1:250 (about 8100). Use your measured counts per turn from T2.",
    "**Be ready on the supply switch and the BOOT button**, with the supply limit at 1 A. Type `home <travel counts>`. The firmware closes slowly until the stall guard trips (the fully closed position), then opens by the travel counts. "
    "Watch the finger and the coupler. If the finger or coupler hits something other than its fist stop, press BOOT. After homing, write down 'closed' and 'open' counts from the monitor.",
    f"Read the coupler on the scale at the open count and at the closed count (type `goto <counts>`). It must stay at least 1 mm short of the comb limit ({MARK_COMB:g} mm). Repeat `home` three times: the open and closed counts should repeat to within a few counts.",
])
H(3, "Part A: fingertip force against current")
Pp("The rig's rails put the knuckle axis (MCP pin) 98 mm above the bench. The pad's height above the bench and the direction it faces (from the rig README, rails on the bench) are:")
TB(["MCP / PIP (°)", "Pad centre height (mm)", "Pad faces (° from straight down)", "Level pan can face it?"], [
    ["0 / 0", "86.5", "20", "yes (correct by 1 ÷ cos 20° = 1.06)"],
    ["45 / 20", "45.6", "85", "practically no (almost sideways)"],
    ["80 / 11", "40.6", "111", "no: the pad faces up and back"],
    ["90 / 14", "43.7", "124", "no: the pad faces up and back"]], widths=[1.2, 1.6, 1.8, 2.0])
Pp("**Why the setup changes with the pose.** At the flexed poses the pad faces backward, so a level scale pan touches the end of the fingertip, not the pad, and the pad sensor does not see the force. Two setups:")
B(["**(a) Near straight (MCP about 10 to 20°), scale on a riser.** Here the pad faces about 30 to 50° from straight down. Measure the pad height on the rig with a ruler (it falls between 86.5 mm at 0/0 and 52.0 mm at MCP 40°, PIP 0). "
   "Stand the scale on books or blocks so the pan's top is at that height under the pad. The scale reads only the vertical part of the force, so **correct the reading: force along the pad = reading ÷ cos(angle the pad faces from straight down)**. "
   "Write down the pose and the angle (friction on the pan is ignored: an estimate). The pad is 72.6 mm ahead of the deck front at 0/0, well past the rails' front ends.",
   "**(b) Pinch pose (80/11), scale on a wedge.** The pad faces 111° from straight down, so a flat pan below cannot be square to it. Put the scale on a printed or wooden wedge so its pan is as square to the pad as you can get, and **tare the scale while it is tilted**. "
   "Take a side photo and measure the angle left between the pan and the pad; correct the reading by 1 ÷ cos of that angle. Only a load-cell scale reads force square to its pan, so first check your scale tilted on the wedge with a known 200 g weight. "
   "At 80/11 the pad is 7.2 mm ahead of the deck front (77 mm ahead of the rails' front ends): the scale fits if its pan centre is at most about 77 mm from its back edge, or if it is narrower than the 54 mm gap between the rails.",
   "If a pose will not work with either setup, write that down and tell Ahaan; do not guess the force."])
UNSURE("The scale's reading when tilted, the riser height at MCP 10 to 20° and the wedge angle have not been measured yet. The first run on the rig gives them.")
Pp("**Holding the force long enough to read it.** The stall guard normally switches the motor off 0.3 s after it stops against the scale. Type `guard 2000` first. Keep the duty at **0.6 or below**. As soon as you have the reading, type `s`. Reset the board (or `guard 300`) afterwards.")
N([
    "Set the scale up for one pose (riser or wedge) and zero (tare) it.",
    "Home the finger and open it. Type `guard 2000`. Type `d 0.2`: the finger closes onto the scale. When the scale settles, read grams, type `?` to read `mA_supply`, then type `s`. Then `goto <open counts>` to open it.",
    "Repeat at duties 0.3, 0.4, 0.5 and 0.6 (never above 0.6).",
    "Film the scale and the finger so you can read the angles of both joints at the contact (U15 method). Write them down.",
    "Repeat at the other poses, and at the voltage caps 6.0 V and, if close time needs it (part B), 7.4 V (`cap 7.4`).",
    "**Cold against warm (U10):** do one reading at a fixed duty on a cold motor. Then run `t5 100 <open> <closed> 0.8` (or about 5 minutes of repeated grips) and read the same duty again at once. Touch or measure the gearbox temperature.",
])
REC("T5.1 Fingertip force", ["Pose MCP/PIP (°)", "Pad height (mm)", "Pad faces (°)", "Setup (riser / wedge)", "Duty", "Scale (g)", "Force along the pad (N) = g × 0.00981 ÷ cos", "mA_supply", "Real MCP / PIP at contact (°)", "Notes"],
    [["0 / 0", "86.5", "20", "", "", "", "", "", "", ""], ["10 to 20 / 0 (riser)", "measure", "", "", "", "", "", "", "", ""],
     ["45 / 20", "45.6", "85", "", "", "", "", "", "", ""], ["80 / 11 (wedge)", "40.6", "111", "", "", "", "", "", "", ""], ["90 / 14", "43.7", "124", "", "", "", "", "", "", ""]]
    + [["", "", "", "", "", "", "", "", "", ""] for _ in range(6)],
    widths=[0.8, 0.5, 0.5, 0.8, 0.4, 0.5, 1.0, 0.6, 0.8, 0.7], size=7.5)
REC("T5.2 Cold and warm (U10)", ["Condition", "Duty", "Scale (g)", "Force (N)", "mA_supply", "Gearbox temperature (°C)"],
    [["Cold", "", "", "", "", ""], ["After 5 minutes of gripping", "", "", "", "", ""]], widths=[1.8, 0.7, 0.8, 0.8, 0.9, 1.3])
H(3, "Part B: close and open time, and repeatability")
N([
    "Fingertip free, with no scale in the way. Type `t5 1 <open> <closed> 0.8`. The monitor prints `close_ms` (time to close) and `open_ms`. Do it 5 times.",
    "If `close_ms` is above 1000 ms at the default 6.0 V, repeat at `cap 7.4` and write down both, and whether the motor sounds or smells strained. This is the information for the 6.0 V against 7.4 V question (Q11).",
    "**Repeatability (U7):** run `t5 20 <open> <closed> 0.6` while the camera films the fingertip against the graph paper at the closed position. Mark the fingertip position at the end of each close from the video. "
    "(The command moves between the two counts, so the fingertip position comes only from the finger's own curl; a wandering tip means the curl is not repeatable.)",
])
REC("T5.3 Close and open time", ["Run", "Cap (V)", "Duty", "close_ms", "open_ms", "peak_mA", "Notes"],
    [[str(i), "", "", "", "", "", ""] for i in range(1, 6)] + [["Q11 test at cap 7.4", "", "", "", "", "", ""]], widths=[0.9, 0.7, 0.6, 0.8, 0.8, 0.8, 1.8])
REC("T5.4 Repeatability (U7): fingertip position at the end of each close (mm along the graph paper)",
    ["Close", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"], [["Position", "", "", "", "", "", "", "", "", "", ""]], widths=[0.8] + [0.55] * 10)
REC("T5.4b closes 11 to 20", ["Close", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20"], [["Position", "", "", "", "", "", "", "", "", "", ""]], widths=[0.8] + [0.55] * 10)
H(3, "Part C: 1,000 then 10,000 cycles")
N([
    "**Log everything.** Start the serial monitor's logging to a file before you start (in PlatformIO, `pio device monitor -b 115200 --filter log2file`; not tried here). The CSV from `t5` has one line per cycle.",
    "Type `t5 1000 <open> <closed> 0.8`. About 40 minutes (E: roughly 1 s close + 1 s open + 0.3 s of pauses per cycle). **Do not leave it unattended the first time.** Any key you type stops it. "
    "The command stops itself and prints '# T5: close failed' if the finger stalls or takes more than 4 s.",
    "Before, after 100 cycles and after 1,000, write down: coupler position at open and closed on the scale, the finger's resting angles at open (MCP/PIP), the pen marks on the cord clamps, the crimp and the knots, any cracks (look at the heels, the lugs, the cord grooves, the coupler), any fraying of the tendon, and the gearbox temperature.",
    "If 1,000 cycles went well, repeat in 10 sessions of 1,000 cycles (about 7 hours in all, E), with the same checks after each. Re-`home` before each session to take up slack.",
    "Stop at the first crack, fraying or loss of return. Write down the cycle count.",
])
REC("T5.5 Life test checks", ["Cycles done", "Failures / messages", "close_ms (first / last)", "Coupler open / closed (mm)", "Resting angle MCP / PIP (°)", "Cord marks moved?", "Cracks, fraying, other", "Gearbox (°C)"],
    [["0 (start)", "", "", "", "", "", "", ""], ["100", "", "", "", "", "", "", ""], ["1,000", "", "", "", "", "", "", ""], ["2,000", "", "", "", "", "", "", ""],
     ["3,000", "", "", "", "", "", "", ""], ["5,000", "", "", "", "", "", "", ""], ["7,000", "", "", "", "", "", "", ""], ["10,000", "", "", "", "", "", "", ""]],
    widths=[0.6, 0.9, 0.8, 0.9, 0.9, 0.7, 1.1, 0.5], size=8)
H(3, "Pass numbers (study 09)")
Pp("**Tip ≥ 3 N; close ≤ 1.0 s; no cracks, fraying or loss of return after 10,000.** Also U7: fingertip spread within ±2 mm.")
H(3, "Where the result goes")
B(["Force against current: the firmware's force limit and the grip table (**U10**); if the force changes a lot with temperature, the DRV8876 current-limited driver upgrade is considered (D-018).",
   "Close time: Q11 (6.0 or 7.4 V) and the choice of gearing. Check the real travel against the coupler's room (K1).",
   "Repeatability: closes **U7**; a spread over ±2 mm triggers the linked-finger fallback.",
   "Life test: the requirements, the cord and tendon replacement interval, and any redesign of a part that cracked."])

# ----------------------------------------------------------------------------------------- summary
H(1, "7. Where each result goes")
TB(["Result", "Test", "Goes to", "Closes"], [
    ["Motor sizes", "T0", "`N20` in `params/odin_params.py`, then re-run `cad/drive_v0`", "U1, U9"],
    ["Crimp sleeve size and whether 40 N holds", "T0, K1", "`CRIMP_SLEEVE` in params", "U19"],
    ["Cord stiffness (E·A)", "C1", "`research/calcs/return_cords.py`; parts list cord order", "U18"],
    ["Travel, spread, free close force", "H1", "`TENDON_TRAVEL`; study 13; finger README", "U7 (spread)"],
    ["Coupler margin and braid stretch", "K1", "`COUPLER_MARGIN`, `TENDON_TRAVEL`; firmware homing", "Q16, U17"],
    ["Pull force of a tab, and index's push", "K2", "Document 2 (B14); the procedure's emergency release (S7); `cad/coupler_v2` if it must change", "U29, U31"],
    ["Coupler roll", "U30", "The roll angles in the assembly procedure (step 8); roll guides only if it fails", "U30"],
    ["Friction and efficiency", "T4", "Firmware force table; `tendon_routes.py`", "U4, U6, U14"],
    ["Closing path and the final cords", "U15", "Finger README; study 04a re-score; parts list", "U15, U20"],
    ["Gear ratio, pull against current", "T2", "Firmware current-to-force table; gearing choice", "U9"],
    ["Hold without power", "T3", "Firmware hold strategy; T11 later", "U3"],
    ["Tip force, close time, cycling", "T5", "Requirements; Q11; the real hand's firmware", "U7, U10, Q11"],
], widths=[2.1, 0.7, 2.9, 1.0])
Pp("Ahaan edits `params/odin_params.py` and commits it with the reason; the team writes numbers in the results file and tells Ahaan.")

H(1, "8. What we still do not know")
UNSURE("These numbers are not known when this sheet is written. Each is measured by the test named. Do not guess them.")
TB(["Not known yet", "Measured by"], [
    ["The real motor size and gear ratio (the drive block is printed from the default sizes)", "T0, T2"],
    ["The cords' stiffness and the cost of the cords to the grip (the cord model uses an example value)", "C1"],
    ["The crimp sleeve's real size, and whether a crimped loop holds 40 N", "T0, K1"],
    ["The braid's stretch at 40 N (estimated at 0.8 mm)", "K1"],
    ["How hard a coupler's pull tab pulls out, and index's push, with the tendon loaded (estimated at 4 to 36 N plus the pin's grip)", "K2"],
    ["Whether a coupler keeps its roll angle", "U30"],
    ["The tendon friction and η at full bend", "T4"],
    ["The motor's real stall current (the continuous current limit is the listing's rated current, checked in T0)", "T0, T2"],
    ["Whether the gearbox holds a load with the power off", "T3"],
    ["The pad height above the bench at MCP 10 to 20° (for the riser)", "Measure on the rig with a ruler (T5)"],
    ["Whether the firmware runs correctly on real hardware (it compiles only)", "Section 6.2"],
    ["The final cord sizes and pre-tensions", "U15"],
], widths=[4.8, 1.9])

# =============================================================================================== RENDER: MD
TEST_TITLES = {}


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        out.append("| " + " | ".join((c if c != "" else " ") for c in r) + " |")
    return "\n".join(out)


def render_md(results=False):
    out = []
    cur_test = None
    if results:
        out += ["# Stage 1 results", "",
                "_Blank template for the Stage 1 bench tests. Copy the numbers from your paper sheet or the Serial Monitor into the tables, test by test. "
                "The procedure for each test is in `research/bench/stage1_test_sheet.md` (and the printable `docs/Odin_Pro_V1_Stage1_Test_Sheet.docx`). "
                "Do not regenerate this file once it holds numbers (the generator will not overwrite it unless told to)._", "",
                "## Run details", "",
                md_table(["Item", "Entry"], [["Date(s)", ""], ["Who ran the tests", ""], ["Bench supply voltage and current limit", ""], ["Firmware version (git commit)", ""],
                                              ["Motor units used (label, seller's ratio)", ""], ["Spool used (A 3.0 mm / B 3.5 mm)", ""], ["Cords at the start of T5", ""],
                                              ["Anything that did not go to plan", ""]]), ""]
        for blk in DOC:
            if blk[0] == "test":
                cur_test = blk[1]
                out += [f"## {blk[2]}", ""]
            elif blk[0] == "rec" and cur_test:
                _, cap, header, rows, _, _ = blk
                out += [f"**{cap}**", "", md_table(header, rows), ""]
        out += ["## T2 first power-up (section 6.2 of the test sheet)", "",
                md_table(["Check", "Result", "Notes"], [["INA226 found; battery voltage", "", ""], ["Count goes up when winding in?", "", ""], ["`d 0.15` direction correct?", "", ""],
                                                       ["BOOT button coasts the motor?", "", ""], ["`mA_supply` against multimeter (mA)", "", ""]]), "",
                "## Overall notes", "", "_Anything unexpected, and what to tell Ahaan._", ""]
        return "\n".join(out)

    for blk in DOC:
        k = blk[0]
        if k == "h":
            _, lvl, text = blk
            if lvl == 0:
                out += ["# " + text, ""]
            else:
                out += ["#" * (lvl + 1) + " " + text, ""]
        elif k == "p":
            _, text, only = blk
            if only in (None, "md"):
                out += [text, ""]
        elif k == "b":
            out += ["- " + x for x in blk[1]] + [""]
        elif k == "n":
            out += [f"{i}. {x}" for i, x in enumerate(blk[1], 1)] + [""]
        elif k == "t":
            out += [md_table(blk[1], blk[2]), ""]
        elif k == "plain":
            out += ["> **In plain terms:** " + blk[1], ""]
        elif k == "unsure":
            out += ["> **Not sure yet:** " + blk[1], ""]
        elif k == "safety":
            out += ["> **Safety:** " + blk[1], ""]
        elif k == "gloss":
            out += [md_table(["Term", "What it means"], blk[1]), ""]
        elif k == "test":
            out += ["---", "", f"## {blk[2]}", ""]
        elif k == "rec":
            _, cap, header, rows, _, _ = blk
            out += [f"**{cap}**", "", md_table(header, rows), ""]
    return "\n".join(out)


# =============================================================================================== RENDER: DOCX
def _add_runs2(paragraph, text, bold=False, size=None, italic=False):
    """Like the helper's, but also shows `text` in a monospace font."""
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        segs = part.split("`")
        for j, seg in enumerate(segs):
            if not seg:
                continue
            run = paragraph.add_run(seg)
            run.bold = bold or (i % 2 == 1)
            run.italic = italic
            if size:
                run.font.size = Pt(size)
            if j % 2 == 1:
                run.font.name = "Consolas"
    return paragraph


DH._add_runs = _add_runs2


def render_docx():
    doc = new_document("Odin Pro V1 Stage 1 bench test sheet",
                       "One finger, one drive, one rig: how to run each test, what to write down and what counts as a pass",
                       "Written 2026-11-24. The bench firmware has not yet run on real hardware; this is flagged where it matters. "
                       "E = estimate, C = calculated, ✱ = confirmed at the Phase 2 checkpoint.")
    for blk in DOC:
        k = blk[0]
        if k == "h":
            _, lvl, text = blk
            if lvl == 0:
                continue
            heading(doc, text, level=lvl)
        elif k == "p":
            _, text, only = blk
            if only in (None, "docx"):
                para(doc, text)
        elif k == "b":
            bullets(doc, blk[1])
        elif k == "n":
            numbered(doc, blk[1])
        elif k == "t":
            table(doc, blk[1], blk[2], widths_in=blk[3], font_size=blk[4])
        elif k == "plain":
            plain_terms(doc, blk[1])
        elif k == "unsure":
            unsure_box(doc, blk[1])
        elif k == "safety":
            _box(doc, "Safety:", blk[1], "FDE9E7")
        elif k == "gloss":
            DH.glossary(doc, blk[1])
        elif k == "pb":
            doc.add_page_break()
        elif k == "test":
            heading(doc, blk[2], level=1)
        elif k == "rec":
            _, cap, header, rows, widths, size = blk
            para(doc, cap, bold=True, size=9.5)
            table(doc, header, rows, widths_in=widths, font_size=size)
    return doc


# =============================================================================================== MAIN
def main():
    force = "--force-results" in sys.argv
    bench = os.path.join(ROOT, "research", "bench")
    os.makedirs(bench, exist_ok=True)

    sheet = (
        "<!-- Generated by docs/build_stage1_test_sheet.py: edit the generator, not this file. -->\n\n"
        + render_md()
        + "\n\n_Parts used: `cad/finger_v2` (finger), `cad/knuckle_block_v1`, `cad/coupler_v2`, `cad/stage1_rig_v0`, `cad/drive_v0`; firmware `firmware/bench_stage1/`._\n")
    with open(os.path.join(bench, "stage1_test_sheet.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(sheet)
    print("wrote research/bench/stage1_test_sheet.md")

    rpath = os.path.join(bench, "stage1_results.md")
    if os.path.exists(rpath) and not force:
        print("research/bench/stage1_results.md exists: left alone (use --force-results to rewrite)")
    else:
        with open(rpath, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("<!-- First written by docs/build_stage1_test_sheet.py. After that, fill it in by hand. -->\n\n" + render_md(results=True) + "\n")
        print("wrote research/bench/stage1_results.md")

    doc = render_docx()
    out = os.path.join(ROOT, "docs", "Odin_Pro_V1_Stage1_Test_Sheet.docx")
    save(doc, out)
    print("wrote", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
