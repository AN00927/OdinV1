"""Builds the assembly and tendon-tensioning procedure:

    docs/Odin_Pro_V1_Assembly_Procedure.docx

Run from the repo root:
    uv run --no-project --python 3.12 --with python-docx python docs/build_assembly_procedure.py

Edit the text HERE, not in the .docx. The procedure is copied from the assembly and service sections of the part READMEs
(cad/finger_v2, knuckle_block_v1, palm_frame_v1, thumb_v1, coupler_v2, forearm_wrist_v1, battery_cradle_v1, coupon),
the bench test sheet (research/bench/stage1_test_sheet.md), decisions D-030 to D-038 and design rules 12, 34, 35, 44 and 45.
If a README changes, change the matching step here. Part names follow docs/build_part_breakdown.py; the full parts table
is in docs/Odin_Pro_V1_Part_Breakdown.docx and is not repeated here.

A few numbers are read from params/odin_params.py so they cannot drift (travel, margin, coupler stack, hole defaults).
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "params"))

import odin_params as P  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches  # noqa: E402
from docx_helpers import (_add_runs, tidy_table, _set_cell_text, _shade, bullets, figure, glossary, heading,  # noqa: E402
                          new_document, para, plain_terms, save, table, unsure_box)

OUT = os.path.join(ROOT, "docs", "Odin_Pro_V1_Assembly_Procedure.docx")

# ------------------------------------------------------------------ numbers read from params/
TRAVEL = P.TENDON_TRAVEL                      # 25.5 mm of tendon travel for a finger
MARGIN = P.COUPLER_MARGIN                     # 4.5 mm spare travel in the wrist bay
STACK = P.COUPLER_STACK                       # 12 mm: crimp sleeve 5 + coupler 5 + drive knot 2
OPEN_GAP = 0.5                                # open stop: 0.5 mm behind the bulkhead's rear face (collar script CPL_Y0)
CLOSED_AT = OPEN_GAP + TRAVEL                 # 26.0 mm on the scale
COMB_LIMIT = -P.WRIST_BAY_END - P.WRIST_BULKHEAD_T - STACK   # 30.0 mm on the scale
SPARE_AT_CLOSED = COMB_LIMIT - CLOSED_AT      # 4.0 mm
SPARE_AFTER_STRETCH = SPARE_AT_CLOSED - 0.8   # about 3.2 mm after 0.8 mm of braid stretch at 40 N (E)
assert abs(SPARE_AT_CLOSED - 4.0) < 1e-9 and abs(COMB_LIMIT - 30.0) < 1e-9 and abs(MARGIN - 4.5) < 1e-9, \
    "the travel numbers in the text no longer match params/odin_params.py: update the text"
PIN_PRESS = P.PIN_D + P.CLEAR_PIN_PRESS       # 3.0
PIN_RUN = P.PIN_D + P.CLEAR_PIN_RUNNING       # 3.2
INS_D, INS_L = P.INSERT_HOLE["M3"]            # 4.0 x 5.5
PILOT_M2, PILOT_M3 = P.SCREW_PILOT["M2"], P.SCREW_PILOT["M3"]
CSK_M2, CSK_M3 = P.CSK_HEAD_D["M2"], P.CSK_HEAD_D["M3"]
BULKHEAD_HOLE = P.BULKHEAD_TENDON_HOLE_D      # 2.2
CD = P.COUPLER_DIGITS                         # per digit: (roll, tab side, ring end); ring end 0 = no tab (index)
assert CD["index"][2] == 0 and all(CD[d][2] != 0 for d in ("thumb", "middle", "ring", "little")), \
    "the text below says index has no pull tab and the other four do: update it"
assert P.COUPLER_PULL["pin"][1] == 6.0 and P.COUPLER_PULL["plain_pin"][1] == 4.0 and P.COUPLER_PULL["stroke"] == 3.0, \
    "the text below says Ø2 x 6 tabbed pins, a Ø2 x 4 index pin and a 3 mm stroke: update it"
assert tuple(P.COUPLER_RELEASE_ORDER) == ("index", "ring", "middle", "little", "thumb"), "update the release order in the text"


def rend(folder, name):
    p = os.path.join(ROOT, "cad", folder, "renders", name)
    assert os.path.exists(p), p
    return p


# ------------------------------------------------------------------ step cards
CARD_LABEL_FILL = "F2F2F2"
CARD_TITLE_FILL = "BDD7EE"


def card(doc, title, rows, size=9.5):
    """One step as a two-column table: a shaded title row, then (label, content) rows.
    content is a string or a list of strings (one paragraph each)."""
    t = doc.add_table(rows=1, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    head = t.rows[0].cells[0].merge(t.rows[0].cells[1])
    _set_cell_text(head, title, bold=True, size=11)
    _shade(head, CARD_TITLE_FILL)
    for label, content in rows:
        cells = t.add_row().cells
        _set_cell_text(cells[0], label, bold=True, size=size)
        _shade(cells[0], CARD_LABEL_FILL)
        items = content if isinstance(content, list) else [content]
        _set_cell_text(cells[1], items[0], size=size)
        for extra in items[1:]:
            p = cells[1].add_paragraph()
            _add_runs(p, extra, size=size)
    t.autofit = False
    for row in t.rows[1:]:
        row.cells[0].width = Inches(1.05)
        row.cells[1].width = Inches(5.65)
    tidy_table(t, repeat=False)   # short rows stay whole; the title row never sits alone at a page bottom
    doc.add_paragraph()
    return t


def build():
    doc = new_document(
        "Odin Pro V1: Assembly and Tendon-Tensioning Procedure",
        "How to build and set up the hand and the forearm's wrist end, and how to service them",
        "Made by docs/build_assembly_procedure.py from the part READMEs in cad/, the bench test sheet and the decision log. "
        "DEFAULT = a typical value nobody has measured yet. E = an estimate. Nothing has been printed or assembled yet: "
        "every step is written from the CAD and marked where it has not been tried.")

    # ================================================================== 1. before you start
    heading(doc, "1. Before you start", 1)
    plain_terms(doc,
                "This document tells you how to build the hand and the wrist end of the forearm, how to set each finger's "
                "tendon to the right length, and how to take things apart again. Each step says what to do, how to do it, "
                "how to check that it worked, and the mistake to avoid. Nothing has been printed yet, so the steps come from "
                "the CAD drawings. A tag at the top of a step tells you what must be finished first. The key idea for the "
                "tendons: there are no adjuster screws. Each finger's tendon length is set once, by squeezing a small metal "
                "sleeve (a crimp) at the right spot. After that, the motor's start-up routine (homing) takes up small "
                "stretches by itself.")

    heading(doc, "How each step is laid out", 2)
    para(doc, "Every step is one small table. The rows are:")
    bullets(doc, [
        "**Needs first:** what must be done or measured before this step, written as tags (below).",
        "**Parts and tools:** what to have on the bench. The full parts table is in `docs/Odin_Pro_V1_Part_Breakdown.docx`; "
        "this document only lists what the step itself uses.",
        "**What:** the aim of the step in one or two sentences.",
        "**How:** the sub-steps, numbered 1.1, 1.2 and so on, so other steps can point to them.",
        "**Check:** a test you can do to confirm it worked.",
        "**Pitfall:** the mistake most likely to spoil the step.",
    ])
    table(doc, ["Tag", "Meaning"], [
        ["[COUPON]", "Wait until the print-tolerance coupon (test T1) has been printed and measured. Every hole size in the CAD is a DEFAULT until then."],
        ["[T0]", "Needs a caliper reading of a bought part first (test T0), for example the crimp sleeves, the contacts or the plug."],
        ["[BENCH: C1 / H1 / K1 / U15]", "Needs a result from the Stage 1 bench tests in `research/bench/stage1_test_sheet.md`: C1 cord calibration, H1 hand-pull checks, K1 coupler travel and stretch, U15 closing path and cord tuning."],
        ["[DRIVE]", "Needs the motor drive. The forearm's drive cartridge is not designed yet (section 5), so until it exists this step can only be rehearsed by pulling the tendon by hand with a luggage scale."],
        ["[NOT RUN]", "Needs firmware that compiles but has not yet run on hardware."],
        ["DEFAULT, E", "DEFAULT is a typical value nobody has measured. E is an estimate. Both are replaced when we measure."],
    ], widths_in=[1.6, 5.1], font_size=9)

    heading(doc, "What has to happen in what order", 2)
    table(doc, ["Gate", "What", "Why it comes first", "Where"], [
        ["A", "Print and measure the coupon: Bambu X1E in PETG first, then in PC (for the couplers, the spools and the thumb pulley).",
         "It decides every pin, screw, insert and tube hole. Until then they are DEFAULT.", "`cad/coupon/README.md`, `research/print-tolerances.md`"],
        ["B", "Caliper the bought parts when they arrive (T0): crimp sleeves, pins, motors, contacts, plug, switch.",
         "The crimp sleeve must pass the Ø%.1f mm bulkhead hole. The contacts set the cradle's slots." % BULKHEAD_HOLE, "Stage 1 test sheet, T0"],
        ["C", "Stage 1 bench with one finger on the rig: C1 (cords), H1 (hand-pull, and the first practice crimps), K1 (coupler travel and stretch), U15 (closing path).",
         "They choose the return cords, prove the crimped loop and the travel margin, and give you practice before you crimp on the hand.", "Stage 1 test sheet; `cad/stage1_rig_v0/README.md`"],
        ["D", "The whole hand and the wrist end: Steps 1 to 10 below.", "Steps 1 to 6 need gate A. Step 7 should be practised on the rig (gate C) first. Steps 9 and 10 need a drive.", "This document"],
        ["E", "The rest of the forearm: drive cartridge, tray, covers, hatch, end cap.", "Not designed yet (section 5).", "section 5"],
    ], widths_in=[0.5, 2.6, 2.3, 1.3], font_size=9)

    # ================================================================== 2. tools and consumables
    heading(doc, "2. Tools and consumables", 1)
    plain_terms(doc,
                "These are the tools and small bought parts you need on the bench. Most are ordinary workshop items. Three "
                "are specific to this build: a soldering iron with insert tips (to melt the brass inserts into the plastic), "
                "fishing crimping pliers (to make the tendon loops), and a luggage scale (to pull the tendons by hand and read the force).")
    heading(doc, "Tools", 2)
    table(doc, ["Tool", "Used for", "Note"], [
        ["Calipers, 0.01 mm", "T0 measuring; checking pins, sleeves, holes", "Drill-bit shanks also work as round gauges (coupon README)."],
        ["Drill bits 2.0, 2.2, 2.4, 3.0, 3.2, 3.3, 3.4 and 4.5 mm, in a pin vise or hand drill", "Step 1: opening holes round; cleaning holes",
         "Turn by hand, slowly. A power drill heats and softens PETG."],
        ["M4 hand tap and a 3.3 mm drill", "Step 1, 4: the thumb module's ball-plunger hole", "Whether the school has one is open (Q13). Fallback: a 3.5 mm hole that the plunger threads for itself (thumb README, unverified)."],
        ["Soldering iron with a temperature control and insert tips", "Steps 1, 5: heat-set inserts. S5: battery wires", "Use a second small iron and flux for wires. Keep the iron off printed parts: PETG softens at about 70 to 80 °C."],
        ["Hex keys 1.5, 2.0 and 2.5 mm (and 0.9 mm, E)",
         "2.5: M3 socket-head screws (wrist, thumb mount, blocks). 2.0: M3 countersunk (lid, joint). 1.5: index's coupler pin, M3 set screw, M2 screws. Keep the 1.5 mm key with the hand",
         "Sizes are the standard ones for each screw type; check them on the real screws. The M2 × 3 set screw takes a 0.9 mm key (E)."],
        ["5.5 mm nut driver", "Step 4: the thumb's stop nut", "palm_frame_v1 README"],
        ["Fishing crimping pliers", "Step 7, S3: tendon loops", "Must fit a sleeve of ID 1.0, OD 1.6, 5 mm long (DEFAULT; caliper first, T0)."],
        ["Sharp braid scissors or a fresh blade, a flat cutting mat", "Cutting tendon and cords; cutting the PTFE sheath square", "PE braid blunts ordinary scissors quickly."],
        ["Fine tweezers, small flat-nose pliers, a 2.5 mm punch (a drill shank will do)", "Pins and dowels in and out", "Support the part under the pin when you press or push."],
        ["Luggage scale reading to at least 100 N (10 kg), and a kitchen scale", "Step 1 insert pull test, Step 7 and Step 10 hand pulls, K1", "K1 needs 40 N (4.1 kg) with eye protection."],
        ["Multimeter", "Step 5 continuity, Step 9 supply current, S5 battery voltage", ""],
        ["Steel ruler and a 0.5 mm spacer (a feeler gauge or a thin card)", "Step 7: finding the open position", ""],
        ["Phone camera on a stand (60 frames per second), graph paper, coloured tape dots, a free frame-by-frame video player", "Step 10: filming the closing path", "As in test U15."],
        ["Bench power supply with a current limit", "Step 9: first drive runs", "Start low (see Step 9)."],
        ["2-bay lithium-ion charger (charges each cell on its own)", "S6", "Whether the school has one, and whether it allows lithium cells (Q1, Q7), is still open."],
        ["A bent paper clip or a pen tip", "S7: hooking the coupler pull tabs", "Or a fingernail. Not needed for building."],
        ["Eye protection", "Any pull above a few newtons; soldering", ""],
        ["Clamp or vice with soft jaws", "Holding printed parts without crushing them", ""],
    ], widths_in=[2.0, 2.4, 2.3], font_size=8.5)

    heading(doc, "Consumables and bought parts, by what they are for", 2)
    para(doc, "Counts are for one hand plus the wrist end, without spares. Order spares of everything small. "
         "Each part's own README has the full list; the Part Breakdown adds them up.", size=10)
    table(doc, ["For", "What (counts in brackets)"], [
        ["Inserts and fasteners",
         "M3 × 5 heat-set inserts (15: 6 in the frame, 7 in the blocks, 2 in the collar). "
         "M3 × 10 socket-head screws (6: 4 wrist, 2 thumb mount) with Ø7 washers (6). "
         "M3 socket-head screws for the block shelves (7; length not final, about M3 × 6). M2 × 6 socket-head screw (1, index block). "
         "M2 × 6 countersunk cord clamps (11: 8 on the fingers, 3 on the thumb). M3 × 6 countersunk cord anchors (4, one per knuckle block). "
         "M2 × 12 countersunk (2, thumb module halves). M3 × 8 countersunk (2, lid; they stay: the lid is screwed on). M2 self-tapping screws, about M2 × 6 (4, the two wrist-end boards)."],
        ["Pins", "Ø3 × 18 knuckle dowels (4). Ø3 × 16 finger middle-joint pins (4). Ø3 × 10 wrist dowels (2). "
         "The thumb's Ø3 pins: axle Ø3 × 8 (1), knuckle pin (1), tip pin (1; see the note after step 4). Coupler pins: Ø2 × 6 (4: thumb, middle, ring, little) and Ø2 × 4 (1: index). "
         "Thumb Ø2 × 3.5 (2), Ø2 × 5 (1) and Ø2 × 12 lock pin (1)."],
        ["Tendons", "PE braid 0.47 mm for 5 tendons (60 cm of spare is in the order; use some for practice crimps). "
         "Crimp sleeves ID 1.0, OD 1.6, 5 mm long (5 plus many for practice)."],
        ["Sheaths and liners", "2 × 4 mm PTFE tube for the five sheaths, route lengths about 59.2 (index), 59.7 (middle), 55.9 (ring), 52.0 (little) and 23.7 mm (thumb) from the layout model "
         "(E; check against a thread laid in the real tunnel). 1 × 2 mm PTFE liner stubs, 3 mm long: 4 per finger (2 in the first link, 1 in the fingertip link, 1 in the block), 16 in all, plus the thumb's."],
        ["Return cords", "Round elastic (beading) cord in 0.6, 0.8, 1.0 and 1.2 mm. Per finger about 10 cm for the knuckle cord and 15 cm for the middle-joint cord (2 strands). "
         "Starting choice: 0.8 mm knuckle cord, 2 × 1.0 mm middle-joint cord."],
        ["Thumb", "M4 ball plunger (heavy spring), M3 × 12 cup-point set screw and M3 nut, M2 × 3 cup-point set screw, 683ZZ bearing, A3144 Hall switch, N35 disc magnet Ø3 × 2 (one of each)."],
        ["Wrist end electronics", "12-pin JST PH header and a 37 × 7.5 mm perfboard; forearm harness of 12 × 28 AWG wire; sealed 6 × 6 tactile switch, 8 mm or more overall height; 3 mm bicolour LED; 26 × 14 mm perfboard; 4-pin PH pair with lead (one set)."],
        ["Battery", "4 plate contacts rated 5 A or more (2 spring, 2 button; buy at least 6); silicone wire 24 AWG (or thin-wall 22 AWG, 1.4 mm or less across), red and black; thin 26 to 28 AWG wire for the middle tap; "
         "10 k NTC bead; two 5 mm ribbons about 150 mm long; 2 × M3 × 8 screws with washers; two genuine unprotected flat-top 18650 cells (and two spares), one model, one batch."],
        ["Glue and tape", "Epoxy (thumb carrier), a drop of cyanoacrylate (tendon knots, and the four pull tabs on their pins), optional dry PTFE spray (the coupler pins), hot-melt or cyanoacrylate (battery plates), Kapton tape, heat-shrink tube, thermal epoxy (thermistor)."],
    ], widths_in=[1.4, 5.3], font_size=8.5)

    # ================================================================== 3. build steps
    heading(doc, "3. Build steps", 1)
    plain_terms(doc,
                "The hand is built from the smallest pieces up. First you prepare the printed parts (holes, inserts). Then you build "
                "a finger on its knuckle block, screw four blocks onto the palm, and build the thumb into its seat. Next you "
                "build the wrist end, bolt the hand onto it, and only then set the tendon lengths, because the length is set by "
                "where the loop is crimped. Last come the couplers, the start-up routine (homing) and the tuning of the "
                "elastic return cords.")
    table(doc, ["Step", "What", "Needs first"], [
        ["1", "Holes and heat-set inserts", "[COUPON] [T0]"],
        ["2", "A finger on its block: pins, liners, return cords", "Step 1. Final cord choice: [BENCH: C1, U15]"],
        ["3", "The palm frame: blocks on shelves, sheaths and tendons, wires", "Steps 1, 2"],
        ["4", "The thumb module into its seat", "Steps 1 to 3. Opposed angle: [BENCH: thumb rig, U13]"],
        ["5", "The wrist end: inserts, connector board, switch board", "Step 1 [T0 for the plug and switch]"],
        ["6", "The hand onto the collar", "Steps 3 to 5"],
        ["7", "Crimping each finger tendon's loop at the open mark", "Step 6. Practise first: [BENCH: H1, K1] [T0]"],
        ["8", "The couplers and their pins", "Step 7. Drive side: [DRIVE]"],
        ["9", "Firmware homing", "Step 8. [DRIVE] [NOT RUN] [BENCH: T2, K1]"],
        ["10", "Tuning the return cords' closing path", "Step 9. [DRIVE] [BENCH: C1, U15]"],
    ], widths_in=[0.5, 3.5, 2.7], font_size=9)

    # ---------------------------------------------------------------- Step 1
    heading(doc, "Step 1: Holes and heat-set inserts", 2)
    para(doc, "The printer makes holes a little too small and outer edges a little too big. The coupon tells you by how much. "
         "Until it is printed, every hole size below is a DEFAULT in `params/odin_params.py`.", size=10)
    heading(doc, "What the coupon decides", 3)
    table(doc, ["Coupon row", "Tested with", "What it decides", "DEFAULT now"], [
        ["A", "2 mm steel pin; 2 mm PTFE tube", "Coupler pin hole; the thumb's Ø2 pegs and lock pin; the 3 mm PTFE liner stubs", "Ø%.1f press fit" % P.PIN_SMALL_D],
        ["B", "3 mm steel pin", "Every Ø3 pin and dowel: finger and thumb joints, wrist dowels, thumb axle", "Ø%.1f press fit (lugs), Ø%.1f running fit (tongues)" % (PIN_PRESS, PIN_RUN)],
        ["C", "N20 motor shaft", "Spool-to-motor fit (later; needs the motors)", "not used in this document"],
        ["D", "4 mm PTFE tube", "Sheath sockets in the blocks and the tunnels in the frame", "socket Ø4.05; frame tunnels Ø4.4"],
        ["E", "Tendon braid", "Tendon channels; the bulkhead tendon holes", "bulkhead Ø%.1f" % BULKHEAD_HOLE],
        ["F", "M2 and M3 screws into plain plastic", "Pilot holes the screw threads for itself: cord clamps, cord anchors, index block's M2, board screws, switch-board rails", "M2 pilot Ø%.1f; M3 pilot Ø%.1f" % (PILOT_M2, PILOT_M3)],
        ["G", "M2 and M3 heat-set inserts", "Insert holes in the frame, the blocks and the collar's lid tabs", "Ø%.1f × %.1f deep (M3 × 5 insert)" % (INS_D, INS_L)],
        ["H", "Two loose 4 mm tabs in slots", "The gap between a finger's tongue and its fork", "set in `params/`"],
        ["I", "Horizontal holes, same pins and tubes", "How much worse sideways (teardrop) holes are", "decides which teardrop holes are drilled round"],
    ], widths_in=[0.8, 1.6, 2.7, 1.6], font_size=8.5)
    para(doc, "The countersunk head sizes (M2 Ø%.1f, M3 Ø%.1f) come from the real screw heads (T0), not from the coupon. "
         "If any coupon result differs from the DEFAULT, change it in `params/`, run the part's script again and reprint "
         "(do not widen holes by guess). A part printed before the change may need reprinting. "
         "Print the real parts with the same slicer settings as the coupon." % (CSK_M2, CSK_M3), size=10)

    card(doc, "Step 1. Holes and heat-set inserts", [
        ("Needs first", "[COUPON] [T0]. The coupon printed in PETG and measured. Bought pins, screws and inserts calipered."),
        ("Parts and tools", "Drill bits and pin vise; M4 tap; soldering iron with insert tips; the 15 M3 × 5 heat-set inserts; a spare M3 screw; luggage scale."),
        ("What", "Clean every printed part, open the holes that must be round, and press the 15 heat-set inserts in: 6 in the frame, 7 in the blocks and 2 in the collar."),
        ("How", [
            "1.1 **Read the coupon.** Compare each result with the table above. If a value changed, update `params/`, rerun the script, reprint. Do not carry on with the DEFAULT sizes if the coupon says otherwise.",
            "1.2 **Clean up.** Scrape off the elephant foot (the squashed first layer) along the bed edge, pull off strings and brims. "
            "The collar's 0.4 mm chamfer round its bed edge is deliberate: leave it.",
            "1.3 **Open the holes** (table below). Hold the part in soft jaws and turn the drill by hand. Drill a teardrop hole round straight through both lugs together. Try the pin: it should need firm thumb pressure (press fit) or turn and slide freely (running fit). Do not drill M2 or M3 pilot holes: the screw threads itself.",
            "1.4 **Press the inserts.** Set the iron to the insert seller's temperature for PETG. If none is given, start near the filament's printing temperature (the literature advice is printing temperature plus 10 °C; E) and write down what worked. "
            "Put the insert on its hole, square to the surface, and press in slowly and straight until it is flush with the surface. Let it cool, do not touch it for about half a minute. Flush means: blocks, the notch face; frame, the surface it was pressed into; collar lid tabs, the tab's outer face (the side the screw arrives from; press from the bay side).",
            "1.5 **Run an M3 screw in and out** of every insert by hand.",
        ]),
        ("Check", [
            "Each insert is flush, straight, and the screw runs in smoothly with no plastic in the thread.",
            "Pull-test the frame's 6 inserts and the collar's 2 (the four that lie on their side in the print matter most: the 2 thumb-mount inserts and the 2 lid-tab inserts): screw in an M3 screw, hook the luggage scale and pull to about 100 N. "
            "Nothing moves. (The test is a suggestion, E: the largest load the calculations expect on one mount screw is 106 N.)",
        ]),
        ("Pitfall", "A crooked insert will not take its screw, and a pushed-in-too-deep one leaves no thread at the surface. A very hot iron melts the thin wall: the "
         "wall between a block's insert and its side face is only 1.6 mm. Do not press an insert into a part that already has glue, pins or cords in it. "
         "If the coupon says the insert hole must be bigger than Ø%.1f, the blocks' side walls drop under the 1.6 mm rule and the insert positions must move (a design change, not a bench fix)." % INS_D),
    ])
    heading(doc, "Hole preparation, part by part", 3)
    table(doc, ["Part", "Do", "Do not"], [
        ["Finger first link (proximal)", "Pin holes: Ø%.1f in the two PIP lugs (press), Ø%.1f in the tongue (running)." % (PIN_PRESS, PIN_RUN), "Drill the M2 clamp pilot."],
        ["Finger fingertip link (distal)", "Ø%.1f tongue holes round." % PIN_RUN, "Drill the M2 clamp pilot."],
        ["Knuckle blocks (4, with the index variant)", "Dowel's teardrop hole through both lugs: round to Ø%.1f." % PIN_PRESS, "Drill the M3 anchor pilot; the index block's M2 pilot."],
        ["Palm frame", "Ø3.0 × 7 dowel holes in the wrist face: ream if tight. Check that a 2 × 4 mm sheath slides into every Ø4.4 tunnel by hand; if it binds, run a 4.5 mm drill through.", "Anything else: the shelf holes are clearance holes."],
        ["Thenar module half A", "Ø3 axle hole and Ø2 peg hole round. Tap the plunger hole M4 (3.3 mm drill) from the rear.", ""],
        ["Thumb carrier", "Ø3 pin hole through both lugs to Ø%.1f." % PIN_PRESS, ""],
        ["Thumb pulley (PC)", "Bore to Ø3.2.", ""],
        ["Thumb links", "As the finger links.", ""],
        ["Collar", "Pass a tendon sleeve through each of the five Ø%.1f tendon holes (if one binds, run a 2.2 to 2.4 mm drill along it). Dowel holes Ø3.2: ream if tight. Run an M3 screw through the four wrist holes and the six countersunk holes (a 3.4 mm drill if small)." % BULKHEAD_HOLE, "The M2 pilots of the connector arms and the switch-board rails."],
        ["Lid", "Check that the two lid screws pass.", "The M2 pilots in the rails."],
        ["Coupler", "Pin hole to Ø2.0.", ""],
        ["Battery cradle", "Scrape any elephant-foot ridge. Drop a spare plate (14 × 14 × 0.4 mm shim) into each slot: light finger pressure. Run a Ø3.4 drill through the tab holes only if small.", "Widen the slots without measuring a real contact first."],
    ], widths_in=[1.6, 3.7, 1.4], font_size=8.5)

    # ---------------------------------------------------------------- Step 2
    heading(doc, "Step 2: A finger on its block", 2)
    card(doc, "Step 2. A finger on its block (pins, liners, return cords)", [
        ("Needs first", "Step 1. [COUPON] rows A, B, F. Final cord sizes and pre-tension: [BENCH: C1, U15]; the starting choice below is good enough to build."),
        ("Parts and tools", "Per finger: first link, fingertip link, knuckle block; Ø3 × 18 knuckle dowel; Ø3 × 16 middle-joint pin; 4 PTFE liner stubs; 2 × M2 × 6 countersunk (cord clamps); 1 × M3 × 6 countersunk (cord anchor); "
         "knuckle cord 0.8 mm (about 10 cm) and middle-joint cord 2 × 1.0 mm (about 15 cm); a pen. Hex keys 1.5 and 2.0 mm, punch."),
        ("What", "Join the two links and the block with their pins, fit the liners, and tie the two elastic return cords with their clamp screws. Do this for each of the four fingers, on the bench, before the block goes on the palm."),
        ("How", [
            "2.1 **Liners.** Push the 3 mm PTFE stubs into their pockets: 1 in the block's channel mouth at the fork end, 2 in the first link, 1 in the fingertip link. Flush, with no lip that could catch the tendon.",
            "2.2 **Middle joint.** Put the fingertip link's tongue into the first link's fork and press in the Ø3 × 16 pin from outside the lugs.",
            "2.3 **Knuckle joint.** Put the first link's tongue into the block's fork and press the Ø3 × 18 dowel through both lugs and the tongue. It ends 0.6 mm inside each side face.",
            "2.4 **Knuckle cord (one strand).** Wrap one end once round the shank of the block's M3 screw under its head, clockwise so tightening pulls the cord in, and tighten. "
            "Lay the cord forward in the block's groove and the first link's knuckle lane, over the heel. Wrap it round the first link's M2 screw shank, pull it just taut, tighten.",
            "2.5 **Middle-joint cord.** Two strands: loop the middle of a cord round the first link's M2 screw (together with the knuckle cord's end), lay both ends side by side in the 2.8 mm lane over the fingertip link's heel, clamp both under the fingertip link's M2 screw. "
            "One strand is also possible (it is softer).",
            "2.6 **Set the pre-tension.** Starting point: both cords just taut with the finger straight on its stops (no stretch, no slack). Mark each cord with a pen at each clamp edge so you can see later whether it slipped. "
            "To change a cord's pre-tension later: loosen the screw, pull the cord through, tighten. The knuckle cord's adjustable end is the block's M3 screw; the middle-joint cord's is the fingertip link's M2 screw.",
        ]),
        ("Check", [
            "Both joints swing smoothly from straight to 90° with no catch (the CAD joints clear each other to 90° and meet at about 95°, the natural limit).",
            "Push the fingertip gently backwards: each joint stops firmly about 2 to 2.5° past straight, on its heel (test H1, step 1).",
            "Bend the finger to about 45° and let go: it springs back to straight against its heels. No cord has jumped out of its lane and no pen mark has moved.",
        ]),
        ("Pitfall", "Pressing a pin in from the wrong side, or forcing a pin that is too tight: lugs split. If a pin needs more than firm thumb pressure, re-measure the hole, do not hammer. "
         "Over-tightening a clamp screw can cut the cord or split the thin back wall (the wall under the fingertip link's clamp is only 2.0 mm). Use M2 × 6 screws exactly: the head sits 0.6 mm below the surface and the pilot runs 1.0 mm past the tip, so a longer screw bottoms out. "
         "Whether a countersunk head grips elastic cord without slipping is not tested yet: if it slips, add a turn round the shank."),
    ])
    figure(doc, rend("finger_v2", "back_lanes_screws.png"), width_in=2.4,
           caption="Figure 1. The back of a finger: knuckle block (blue), first link (red) and fingertip link (green). "
                   "The cord lanes and the three cord screws are on this side.")

    # ---------------------------------------------------------------- Step 3
    heading(doc, "Step 3: The palm frame", 2)
    card(doc, "Step 3. The palm frame: blocks on shelves, sheaths and tendons, wires", [
        ("Needs first", "Steps 1 and 2. [COUPON] rows D, F, G."),
        ("Parts and tools", "Palm frame; 4 finger-and-block units; 7 M3 screws for the shelves (about M3 × 6, length not final); 1 M2 × 6 socket-head screw (index block); "
         "5 pieces of 2 × 4 mm PTFE sheath; PE braid tendon (a long piece per finger, 60 cm spare); a stiffened tendon tip (a drop of cyanoacrylate on the last 5 mm) or a needle threader; hex keys 2.5 and 1.5 mm; cutting blade."),
        ("What", "Screw each block onto its shelf, seat the five sheaths in their tunnels, thread the four finger tendons, and lay the frame's wire paths."),
        ("How", [
            "3.1 **Blocks.** Lay each block on its shelf from the palm side (its rear notch sits on the shelf). Screw it down from the palm side: "
            "the middle, ring and little blocks take 2 × M3 each, up into the two inserts. "
            "The **index block takes 1 × M3 and the M2 × 6**: the M3 at its remaining insert, and the M2 through the shelf's Ø2.4 hole (counterbored from the palm face) self-tapping into the block's pilot on the thumb side. Snug, not tight.",
            "3.2 **Sheaths.** Cut each sheath with a clean cut square to its axis at the block end. Route lengths are about 59.2 (index), 59.7 (middle), 55.9 (ring), 52.0 (little) and 23.7 mm (thumb) (E). "
            "Slide each sheath in from the wrist face until it stops on the block socket's floor (the thumb's sheath stops on its stop face in the frame). "
            "At the wrist face, trim the sheath flush with the face, cut at the angle of the face, so the sheath's whole ring will bear on the collar's bulkhead later (the method is untried: cut a hair long, seat it, then slice flush).",
            "3.3 **Tendons.** Tie a figure-8 knot in one end of a long tendon. Feed the other end into the hole near the fingertip joint from the back, so the knot sits in the cone pocket on the back of the fingertip link. "
            "Push the free end through the fingertip link, the first link and the block, then through the sheath and out of the frame's wrist face. Put a drop of glue on the knot. Do the same for the other fingers. "
            "(The thumb's tendon is threaded in step 4.) Leave at least 100 mm (E) of tendon sticking out of each wrist-face sheath.",
            "3.4 **Wires.** The frame has a wire channel (the gallery) from the harness slot to a port at each block, and a thin Hall channel for the thumb switch. "
            "Thread a pull wire through each branch before anything else is in the way; leave it in place. Label every wire at both ends. "
            "How a fingertip-sensor wire runs along the finger itself is not designed yet (the finger README has no sensor wiring), so only the thumb's Hall wires are threaded in step 4.",
        ]),
        ("Check", [
            "Every block sits flat on its shelf, does not rock, and its finger swings 0° to 90° without touching a neighbour or the palm.",
            "Every sheath is seated against its stop and flush with the wrist face.",
            "Pull each tendon back and forth by hand: it slides smoothly, with no catch, and does not feel gritty. Let it go: the finger springs back open.",
        ]),
        ("Pitfall", "Using a longer block screw than the insert can take: an M3 × 8 reaches the bottom of the hole, an M3 × 6 leaves about 4.3 mm of thread (calculated, E). "
         "A slanted cut on the sheath's block end halves the area it bears on (4.2 MPa at the 40 N peak with a square cut, against a limit of 5 MPa). "
         "Pulling the tendon through a sheath with a frayed tip: stiffen the tip first."),
    ])
    figure(doc, rend("palm_frame_v1", "frame_palm_side.png"), width_in=3.0,
           caption="Figure 2. The palm frame from the palm side. The four shelves at the front each carry a knuckle block; the screw holes in them take the block screws.")

    # ---------------------------------------------------------------- Step 4
    heading(doc, "Step 4: The thumb", 2)
    card(doc, "Step 4. The thumb module into its seat", [
        ("Needs first", "Steps 1 to 3. [COUPON] rows A, B, F (and the Ø8.3 carrier socket fit). The opposed angle: [BENCH: thumb rig, U13]. The M4 tap (step 1)."),
        ("Parts and tools", "Thenar module halves A and B; carrier and spigot piece; thumb pulley (PC); thumb links; 683ZZ bearing; Ø3 × 8 axle; Ø2 × 5 peg; M4 ball plunger; A3144 Hall switch; N35 magnet Ø3 × 2; "
         "Ø2 × 3.5 pegs × 2; Ø2 × 12 lock pin; M3 × 12 set screw and nut; M2 × 3 set screw; 2 × M2 × 12 and 3 × M2 × 6 countersunk screws; 2 × M3 × 10 socket-head with washers; 1 × 2 mm PTFE liner (about 8 mm and 3 mm); epoxy; sandpaper; thumb tendon; elastic cords."),
        ("What", "Build the thumb (links, pulley, carrier, module), then lay the module into its cradle on the thumb side of the frame and fix it with two screws."),
        ("How", [
            "4.1 **Links.** Fit the thumb's first-link tongue (two cheeks) and the **pulley between the cheeks** into the carrier's fork. Press the Ø3 knuckle pin through both carrier lugs, the cheeks and the pulley (in from outside the lugs). Fit the fingertip link with its pin.",
            "4.2 **Tendon.** Push the 1 × 2 mm liner into the spigot's bore and flare its end onto the bell mouth (a warm cone, or four small slits). Thread the thumb tendon from the tip anchor through the first link, round the pulley's groove, through the carrier's slot and down the spigot's liner.",
            "4.3 **Carrier pieces.** Scuff both faces, then glue the spigot piece to the carrier's back face with epoxy and the two Ø2 × 3.5 pegs. "
            "Before gluing the magnet, hold it near the wired A3144: the switch turns on only when a south pole faces the switch's printed face. Glue the magnet in its pocket with that face outward, then check again.",
            "4.4 **Module.** Press the Ø3 × 8 axle and the bearing into half A (long end in A) and the Ø2 × 5 peg into half A. Screw the ball plunger into half A's rear hole until its ball stands about 0.2 mm out of the groove's back wall, before the module goes into the frame. "
            "Fit the A3144 in its pocket in half A's face with its leads through the slot. Lay the carrier's collar in half A's groove, lead the tendon over the bearing and out of the rear channel, and close half B. Fit the 2 × M2 × 12 joining screws from half B.",
            "4.5 **Stops and cords.** Turn the M3 set screw in from the module's palm-radial face to set the opposed stop (about 4.9° per turn, E from CAD); start with it at its middle setting, which is the design angle, and lock it with its nut. "
            "Fit the thumb's cords (the knuckle cord's knot sits in the carrier's cone at the back of the hub, then its own M2 clamp on the first link; the tip-joint cord runs from the first link's clamp to the fingertip link's clamp) and set the tip-joint rest stop: the M2 set screw, about 1.8° per turn, starting about 0.5 mm in. "
            "For the first build, push the Ø2 × 12 lock pin in from the thumb side: it holds the thumb in opposition.",
            "4.6 **Into the frame.** Lay the module into its cradle from the thumb side. The thumb tendon goes through the frame's free-tendon hole (and its sheath, which you seat now) and the Hall wires go into the Hall channel (use the pull wire). "
            "Fit the two M3 × 10 screws with a Ø7 washer each, through the ears into the frame's inserts. Snug is enough.",
        ]),
        ("Check", [
            "The module does not rock when you push it by hand. The two screws pull it into the cradle and the ears do not touch the frame (0.4 mm gap).",
            "Without the lock pin, the thumb swings stop to stop, with a click at each end (the plunger). With the magnet at the opposed stop, the Hall switch turns on; at the lateral stop it is off.",
            "The thumb bends at both joints with the fingers in place and touches nothing (CAD: zero overlap in every pose except the key grip's 0.2 mm³ tip-on-index contact, which is the grip itself).",
            "The thumb tendon is free over its 12 mm between the sheath and the first pulley and does not kink on the hole's chamfer.",
        ]),
        ("Pitfall", "A magnet glued the wrong way round: the Hall switch never turns on. Tightening the mount screws hard: PETG under a screw head relaxes, so tighten to snug and **check them again after a week**. "
         "Epoxy on a moving face. The glued carrier joint is the weak point of the thumb: check it after the first grip tests and, if it creeps, a screw through the flange is the fix (thumb README). "
         "The plunger set too deep: the thumb sticks; too shallow: no click."),
    ])
    unsure_box(doc, "The opposed stop's turn rate is about 4.9° per turn of the set screw (measured in CAD). "
               "Trust that number until the thumb rig shows otherwise.")
    figure(doc, rend("thumb_v1", "module_halves_open.png"), width_in=3.3,
           caption="Figure 3. The thumb base (thenar module), opened: the two halves close round the carrier like a clam shell.")
    figure(doc, rend("palm_frame_v1", "module_in_seat_screws.png"), width_in=3.3,
           caption="Figure 4. The thumb base in its seat on the thumb side of the frame, with its two mount screws (drawn for the picture only).")

    # ---------------------------------------------------------------- Step 5
    heading(doc, "Step 5: The wrist end", 2)
    card(doc, "Step 5. The wrist end: collar inserts, connector board, switch board", [
        ("Needs first", "Step 1. [T0] for the plug, header, switch and LED sizes (all DEFAULT in the CAD). [COUPON] rows F, G."),
        ("Parts and tools", "Collar and lid; 2 M3 inserts (pressed in step 1); 2 × M3 × 8 countersunk screws; 12-pin PH header and a 37 × 7.5 mm perfboard; forearm harness (12 × 28 AWG); 4 × M2 self-tapping screws; "
         "26 × 14 mm perfboard with the 6 × 6 tactile switch and the 3 mm bicolour LED; 4-pin PH pair with lead; soldering iron; multimeter."),
        ("What", "Prepare the collar and lid: test-fit the lid, build the connector board with the forearm harness, and build the switch board that sits under the lid."),
        ("How", [
            "5.1 **Lid test fit.** With the two lid-tab inserts in, lay the lid on the bare collar's wall tops and fit its two M3 × 8 countersunk screws (hex key 2.0 mm) from the outside. Take them out again.",
            "5.2 **Connector board.** Solder the 12-pin header to the 37 × 7.5 mm perfboard, with the header's pin 1 marked. Solder the 12 harness wires to the board's back. "
            "Screw the board to its two arms on the bay face with 2 × M2 self-tapping screws (length about M2 × 6, not final), header facing the bulkhead. "
            "Lay the harness down the bay face between the middle and ring coupler places, then along the floor in the clips, and out of the back end of the collar (it will run under the future drive cartridge).",
            "5.3 **Switch board.** On the 26 × 14 mm perfboard (26 mm is across the forearm), solder the switch and the LED so that, with the board under the lid's roof, the switch is at x −1, y −28 and the LED at x +6, y −28 (hand frame). "
            "Drill two M2 clearance holes (Ø%.1f mm) in the board: the first 3.0 mm from the thumb-side edge and 5.0 mm from the edge that faces the bulkhead; the second 23.0 mm from the thumb-side edge (3.0 from the other side edge) and 11.0 mm from the bulkhead-facing edge. "
            "Screw the board to the two rails under the lid's roof with 2 × M2 self-tapping screws (the screw cuts its own thread in the Ø%.1f pilot; do not drill it). Fit the 4-pin PH pair under the board for the switch lead." % (P.SCREW_CLEAR["M2"], PILOT_M2),
            "5.4 **Switch lead.** Run a flying lead from the connector board to the lid's 4-pin PH pair. Plug the lead in only when the lid goes on; unplug it before the lid comes off.",
        ]),
        ("Check", [
            "With a multimeter on continuity: every one of the 12 header pins connects to its harness wire and to nothing else.",
            "The connector board stands across the bay at about y −16.5 with the header facing the bulkhead. The hand's plug will mate with it, its near end 4 mm behind the bay face.",
            "The switch clicks when you press its cap through the lid, and the LED shows through its hole.",
        ]),
        ("Pitfall", "Soldering on the printed part: the iron softens PETG. Solder the boards off the collar. Pinching wires in the clips. "
         "The perfboard's two directions: the board's long side (26 mm) runs across the forearm. The connector arms' M2 pilot walls are exactly 1.6 mm, so do not over-tighten the M2 screws. "
         "The 4 mm unplug room is a guess (DEFAULT) that must be checked with a real PH plug and header pair."),
    ])
    figure(doc, rend("forearm_wrist_v1", "lid_off_real_couplers.png"), width_in=3.6,
           caption="Figure 5. The collar's service bay with the lid off, seen from behind and above. The green parts are couplers at the open stop, "
                   "the red blocks are stand-ins for the connector board and its header and for the harness.")

    # ---------------------------------------------------------------- Step 6
    heading(doc, "Step 6: The hand onto the collar", 2)
    card(doc, "Step 6. The hand onto the collar", [
        ("Needs first", "Steps 3 to 5 (and 4, so that the thumb tendon is in place)."),
        ("Parts and tools", "2 × Ø3 × 10 dowels; 4 × M3 × 10 socket-head screws; 4 × M3 washers Ø7 × 0.5; hex key 2.5 mm."),
        ("What", "Press the dowels into the hand, pass the five tendons and the hand's plug through the collar, bolt the hand on and plug it in."),
        ("How", [
            "6.1 **Dowels.** Press the two Ø3 × 10 dowels 6 mm into the frame's wrist-face holes. 4 mm stays out and will sit in the collar's holes.",
            "6.2 **Tendons and plug.** Feed each tendon's free end back through its own Ø%.1f mm hole in the bulkhead. The letters T, I, M, R, L engraved on the bay face show which hole is which (thumb, index, middle, ring, little). "
            "Pass the hand's 12-pin plug through the harness opening (27.5 × 6 mm) at the same time. "
            "On later builds, when the loops are already crimped, park the couplers at the open stop first and pass the crimped loops through instead." % BULKHEAD_HOLE,
            "6.3 **Hand on.** Offer the hand to the collar: dowels first. Fit the four M3 × 10 screws, each with a washer, from the bay side into the frame's inserts. Tighten to snug (about 0.09 N·m). "
            "At this stage there are no couplers in the way. The upper two screws have a key swing of 266°, the lower two 99° (key pointing straight up is free).",
            "6.4 **Plug.** Push the hand's plug onto the header on the connector board. Mated, the plug runs from y −9 to y −15 (it is 6 mm long), which leaves 4 mm of room between the bay face and the plug for pulling it off again. Grip it top and bottom: the board's arms are only 0.8 mm from its sides.",
        ]),
        ("Check", [
            "The hand's wrist face meets the collar all round. The collar's first layer may stand 0.2 to 0.4 mm proud at the joint (the frame has no chamfer): scrape it if it holds the faces apart.",
            "The dowels slide in with light resistance and the screws pull the faces together snug. The hand does not rock.",
            "Every tendon is in the hole whose letter matches its finger, and slides freely when pulled. The plug is square on the header with slack in the harness.",
        ]),
        ("Pitfall", "Leaving out the washers: with them, the pressure under each screw head stays at or below 5 MPa up to about 147 N of preload, without them only up to 73 N. "
         "Tightening hard: it loads the inserts and PETG relaxes, so snug, then re-check after a week. Crossing two tendons: the wrong finger will close later. "
         "Trapping the harness between the faces."),
    ])

    # ---------------------------------------------------------------- Step 7
    heading(doc, "Step 7: Setting the tendon length", 2)
    para(doc, "There are no adjuster screws, because a sheath that lies in fixed tunnels cannot change the tendon's tension by moving its end "
         "(design rule 34, decision D-032). The length of each finger tendon is set by **where its end loop is crimped**. "
         "Think of the loop as a short fixed handle on the end of the tendon. The open position is %.1f mm behind the bulkhead's rear face, "
         "the closed position about %.1f mm, and the stack (crimp sleeve 5 + coupler 5 + drive knot 2 = %.0f mm) must not pass the comb limit at %.0f mm. "
         "That leaves %.1f mm of spare travel in the bay (%.1f mm at full close; about %.1f mm after the braid stretches 0.8 mm at 40 N, E)."
         % (OPEN_GAP, CLOSED_AT, STACK, COMB_LIMIT, MARGIN, SPARE_AT_CLOSED, SPARE_AFTER_STRETCH), size=10)
    card(doc, "Step 7. Crimping each finger tendon's loop at the open mark", [
        ("Needs first", "Step 6. [BENCH: H1, K1] practise the crimp on the rig first, and have the crimped loop pass its 40 N hold test (U19). [T0] caliper the crimp sleeves and check that a crimped sleeve passes a Ø%.1f mm hole." % BULKHEAD_HOLE),
        ("Parts and tools", "Crimp sleeves (ID 1.0, OD 1.6, 5 mm long), several per tendon for practice; fishing crimping pliers; 0.5 mm spacer; Ø2 mm rod or the coupler's Ø2 pin; sharp scissors; calipers. Work in pairs."),
        ("What", "With the finger straight, make the end of each tendon into a small crimped loop whose sleeve sits exactly at the open position."),
        ("How", [
            "7.1 **Set up.** The hand is bolted on. The finger lies straight on its heel stops and its cords are just taut. The sheath is seated and the tendon sticks at least 100 mm (E) out of its bulkhead hole. "
            "Hold the 0.5 mm spacer flat against the bay face next to the tendon hole.",
            "7.2 **Make the eye.** Slide a sleeve onto the tendon's free end. Pass the end round the Ø2 mm rod and back through the sleeve, so that it comes out of the sleeve's front end beside the tendon that comes from the hand. This makes a small eye just big enough for the coupler's Ø2 pin. "
            "Keep the rod in the eye while you work: it holds the eye's size.",
            "7.3 **Position.** One person holds the rod and pulls the eye gently away from the hand until the slack is gone and no more: the finger must stay straight on its stops. "
            "The other slides the sleeve until its **front end** (the end nearest the bulkhead) touches the spacer, and pulls the tail through so the eye is snug.",
            "7.4 **Crimp.** Squeeze the sleeve with the crimping pliers, along its length. The number of squeezes and how hard is not fixed yet (E): practise on the rig. Cut the short tail off close to the sleeve.",
            "7.5 **Repeat** for all five tendons (the thumb tendon moves only about 17.7 mm in total; its open position is the same).",
        ]),
        ("Check", [
            "The sleeve's front end is %.1f mm behind the bay face (spacer or calipers), the finger is still straight on its stops, and the tendon is just taut. "
            "Push the finger a little closed and let go: it springs back to straight." % OPEN_GAP,
            "The crimp does not slip when you pull on the loop firmly by hand. (The real hold test, 40 N for 60 s, is done once on the rig in K1.)",
            "A practice sleeve, crimped the same way, passes through a Ø%.1f mm test hole." % BULKHEAD_HOLE,
        ]),
        ("Pitfall", "Too tight: the finger sits slightly curled at the open stop and the drive can never open it fully. Too loose: every millimetre of slack uses a millimetre of the %.1f mm spare travel, "
         "and the finger may not close fully. If in doubt, err on a hair of slack (0.5 mm or less), never tight. "
         "A sleeve that does not pass the bulkhead hole after crimping (a crimp flattens it wider): the hand cannot be taken off later. "
         "Cutting the tendon too short to try again: if it is short, a new tendon is needed (see S3)." % MARGIN),
    ])
    unsure_box(doc, "The collar's tick scale does not show the open position. Its ticks are on the little-finger side wall, 5 mm apart, from 10 to 30 mm behind the bay face (zero is the bay face, the same zero as the Stage 1 rig's scale). "
               "The open stop is only 0.5 mm behind the bay face, so there is no tick for it: use the spacer or calipers. At full close, the sleeve's front end should read about 26 mm, between the 25 and 30 ticks, "
               "and at least 1 mm short of the 30 mm tick (the comb limit; K1's pass number). "
               "The crimped loop, the sleeve size, the loop's size and the way a crimp is made are DEFAULT or untried until T0, H1 and K1 are done. "
               "The drive loop's knot (2 mm or less) can slip in PE braid: tie a few and test them at 40 N on the rig.")
    figure(doc, rend("coupler_v2", "coupler_home_and_pulled.png"), width_in=4.4,
           caption="Figure 6. A tabbed coupler with its Ø2 pin: home (left) and with the tab pulled 3 mm so that both loops are free (right). The finger tendon's crimped loop sits on one side of the slot, the drive tendon's knotted loop on the other.")

    # ---------------------------------------------------------------- Step 8
    heading(doc, "Step 8: Couplers", 2)
    para(doc, "Four of the five couplers (thumb, middle, ring, little) carry a **pull tab**: a small flat plastic plate with a ring hole, glued on the outer end of the steel pin. "
         "Pulling the tab 3 mm along the pin takes the pin's tip out of the slot, so both tendon loops come free (service job S7). "
         "**Index has no tab:** a tab would run into the lid's thumb-side screw tab, so index has a plain Ø2 × 4 pin that ends flush with both sides and is pushed out with a 1.5 mm hex key. "
         "Each coupler hangs between its two tendons and can turn about its tendon line (its **roll**). It is fitted at its own roll angle so that the tabs miss each other and the bay's other parts.", size=10)
    table(doc, ["Digit", "Pin", "Roll", "Tab (or push) side", "Ring toward"], [
        ["Index", "Ø2 × 4, flush, no tab", "%d°" % CD["index"][0], "pushed toward the little finger by the key, which comes in from the thumb side", "no tab"],
        ["Middle", "Ø2 × 6 + tab", "%d°" % CD["middle"][0], "toward the thumb side (outward), tipped 30° down", "the comb"],
        ["Thumb", "Ø2 × 6 + tab", "%d°" % CD["thumb"][0], "toward the little finger (inward), tipped 15° up", "the hand"],
        ["Ring", "Ø2 × 6 + tab", "%d°" % CD["ring"][0], "toward the little finger, tipped 45° up (the slot is turned down past the side)", "the comb"],
        ["Little", "Ø2 × 6 + tab", "%d°" % CD["little"][0], "toward the thumb side (inward), tipped 15° down", "the comb"],
    ], widths_in=[0.8, 1.4, 0.6, 3.0, 0.9], font_size=8.5)
    para(doc, "Roll is measured about the tendon line, looking toward the hand: 0° has the slot open toward the back of the hand and +90° has it open toward the little finger. "
         "The layout was checked with every coupler at its roll plus or minus 10°, so it does not need a perfect angle. The tendons give no restoring force against roll, only the braid's own twist does (test U30).", size=10)
    card(doc, "Step 8. The couplers and their pins", [
        ("Needs first", "Step 7. [DRIVE] for the drive tendons; until the cartridge exists, rehearse with a hand-pulled drive tendon (luggage scale), as in H1. [T0] for the pin and coupler fit. [COUPON] rows F and G for the pin holes."),
        ("Parts and tools", "5 couplers (PC; the body is the same for every digit, but index's has both holes drilled Ø2.0); 4 PC pull tabs; 4 steel Ø2 × 6 pins and 1 steel Ø2 × 4 pin; a drive tendon with a knotted loop for each; thin cyanoacrylate; "
         "optional dry PTFE spray; drill bits 2.0 and 2.2 mm; a 1.5 mm hex key; a flat-ended punch."),
        ("What", "Join each finger tendon's crimped loop to its drive tendon with a coupler and its pin, and set each coupler's roll."),
        ("How", [
            "8.1 **Drill the pin holes** (they are printed small). Tabbed couplers: the wall on the tab's side (the near wall) Ø2.0 (a snug fit, so the pin cannot walk out when the tendons are slack), the other wall (the far wall) Ø2.2 (running). Mark which wall is which for each digit. Index: both walls Ø2.0. All DEFAULT until the coupon. "
            "The tab's bore is Ø2.0 and blind (it does not go all the way through).",
            "8.2 **Tabs.** Press each Ø2 × 6 pin into a tab's bore until it bottoms, with a drop of thin cyanoacrylate. 4.0 mm of pin stays free. Keep glue off the part of the pin that will slide in the coupler. A very light film of dry PTFE spray on the pin helps (optional).",
            "8.3 **Drive loop.** Tie a double overhand loop or a perfection loop in the drive tendon's end. The knot may be at most 2 mm long (DEFAULT), and its loop sized so that the knot sits just outside the coupler's comb-side end.",
            "8.4 **Park** the coupler at the open stop, so that the sleeve's front end is at %.1f mm." % OPEN_GAP,
            "8.5 **Drop in the loops.** The slot is open on top. The finger tendon's loop goes in from the hand side and the drive tendon's loop from the comb side. "
            "Tabbed couplers: turn the coupler to its roll (the table above; a card with lines drawn at the angles helps), put its tab on the right side, and slide the pin in from the tab's side through both loops until the tab's face meets the body. The far tip ends flush with the far face. "
            "Index: slot up (roll %d°), press the Ø2 × 4 pin in from the little-finger side until it is flush on both sides." % CD["index"][0],
            "8.6 Fit all five couplers. The stack is 12 mm long and each coupler is 4 mm wide. In the CAD, neighbouring couplers stay at least 0.68 mm apart (0.94 mm while one is being freed) over every pair of positions, and every coupler is at least 1.12 mm from the fixed parts at rest.",
        ]),
        ("Check", [
            "The loops lie side by side in the slot. The coupler slides freely along its run and touches no wall, neighbour, tab or harness. Slide each coupler its full run by hand and watch the tabs.",
            "Pull one tab 3 mm: both loops fall free and the pin stays in the near wall. Push it home again. (Do not do this with the finger loaded until K2 has measured the force.)",
            "With the finger straight, the sleeve's front end reads %.1f mm. With the tendon pulled by hand until the finger is fully closed, it reads about %.1f mm, at least 1 mm short of the comb limit (%.0f mm)." % (OPEN_GAP, CLOSED_AT, COMB_LIMIT),
        ]),
        ("Pitfall", "A pin pushed in from the wrong side (the tab must be on the side the table says, or it hits a neighbour). A coupler turned the wrong way up, or at the wrong roll: its tab meets the next coupler or the harness. "
         "A drive knot longer than 2 mm uses the spare travel. A far-wall hole drilled Ø2.0 (the pin will not slide) or a near-wall hole drilled Ø2.2 (the pin walks out). "
         "With the couplers anywhere except at the open stop, the lower wrist screws' hex key swing is only 31 to 32°: always park the couplers at the open stop, or free them and lift them out, before touching those screws."),
    ])
    unsure_box(doc, "The comb-side rings of middle, ring and little cost 1.4 to 2.6 mm of the 4.0 mm spare travel at full close (little leaves about 0.5 mm after braid stretch) unless the future drive cartridge's comb plate gets a shallow pocket behind each of those three tabs. "
               "Keep an eye on little's reading at full close. The pull force, index's push, the roll and every fit are unverified (K2, U29, U30, U31).")

    # ---------------------------------------------------------------- Step 9
    heading(doc, "Step 9: Homing", 2)
    para(doc, "Homing is the start-up routine that finds each finger's closed and open positions. A tendon can only pull a finger closed, so the program cannot feel the open position. "
         "It can feel the closed one, so each finger closes slowly until it stops, the program records that count, and it sets the open count as the closed count minus the measured travel (study 07). "
         "It never unwinds past open. Because the program does this at each start-up, small tendon stretches and creep are taken up automatically, using the spare travel in the bay.", size=10)
    card(doc, "Step 9. Firmware homing", [
        ("Needs first", "Step 8. [DRIVE]: the drive cartridge is not designed yet (section 5). [NOT RUN]: the hand firmware compiles but has not yet run on hardware. [BENCH: T2, K1]: the counts per turn and the travel in counts."),
        ("Parts and tools", "The ESP32 board, motor drivers and encoders wired as in the firmware README; bench supply with a current limit; multimeter; the open-position spacer; a means to read the coupler positions (the collar's tick scale)."),
        ("What", "Run homing on each finger, in turn, and confirm that the coupler travels from the open stop to about %.0f mm and stops short of the comb limit." % CLOSED_AT),
        ("How", [
            "9.1 **Before the first power-up of a new board:** no tendon connected and no load. The bench sheet (section 6.2) lists the checks: the encoder counts up in the winding direction, the emergency stop works (the BOOT button on the bench firmware), the supply current agrees with the multimeter. "
            "Start with the supply's current limit low (study 06 says about 0.3 A for any new board; the Stage 1 sheet uses 1 A).",
            "9.2 **Hand clear.** Lid off, the hand on a stand with nothing in its grip and your fingers out of the way. Check that every tendon is just taut at the open stop.",
            "9.3 **Run homing on one finger.** It closes slowly (low duty), stops when the encoder speed falls (detected within 0.3 s, gear torque 1.5 kg·cm or less), stores the closed count and sets the open count to the closed count minus the travel. "
            "On the bench firmware the command is \"home <counts>\", for example \"home 8100\" for spool B with the 1:250 motor (25.5 mm ÷ (2π × 3.5 mm) × 7,000 counts per turn); use your measured counts per turn.",
            "9.4 **Read the positions** on the tick scale: open at the open stop, closed about %.0f mm. Then repeat for the other fingers and the thumb." % CLOSED_AT,
            "9.5 **Repeat 20 times** with the fingers started from random positions (power off and on). Write down the open and closed counts each time.",
            "9.6 **Close the bay.** Plug the switch lead into the lid, lay the lid on the wall tops and fit its two M3 × 8 countersunk screws from the outside.",
        ]),
        ("Check", [
            "After homing, each finger lies straight at the open count and the tendon is not slack. No finger unwinds past open.",
            "The open count repeats within about ±30 counts over the 20 power cycles (a starting aim, DEFAULT; at about 0.003 mm of tendon per count that is ±0.1 mm. Document 2's bring-up checklist will give the final number).",
            "At full close the sleeve's front end is at about %.0f mm and at least 1 mm short of the comb limit." % CLOSED_AT,
        ]),
        ("Pitfall", "Homing with an object or your hand in the grip: the finger stops early, the program takes that as 'closed', and the open count is wrong. "
         "Driving the motor at a high duty against the stall can damage the gears: keep to the low-duty homing, and on the bench firmware keep the duty at 0.6 or below. "
         "If the closed reading creeps up toward the comb limit over weeks, the spare travel is being used up: see S3."),
    ])

    # ---------------------------------------------------------------- Step 10
    heading(doc, "Step 10: Tuning the return cords", 2)
    para(doc, "The thumb pinches against the index finger. It only meets it if the index closes **knuckle first, with the middle joint following slowly**: about 11° at the middle joint (PIP) when the knuckle (MCP) reaches 80°. "
         "Each joint has its own elastic cord, so the pair of cords sets the order. The middle-joint cord needs to be about 3 to 7 times stiffer than the knuckle cord (design rule 35, decision D-033). "
         "The real cords' stiffness is not known until test C1.", size=10)
    card(doc, "Step 10. Tuning the closing path (return cords)", [
        ("Needs first", "Step 9. [DRIVE]. [BENCH: C1] to know which cord sizes can give a stiffness ratio of 3 to 7. [BENCH: U15] first on the rig, where the starting cords and the method are tried; here the result is checked on the real hand."),
        ("Parts and tools", "Cords in 0.6, 0.8, 1.0 and 1.2 mm; camera at 60 frames per second on a stand about 300 mm away; graph paper taped behind the finger; coloured tape dots; frame-by-frame video player; luggage scale; pen; hex keys."),
        ("What", "Film the index finger closing slowly, read its two joint angles frame by frame, and adjust the cords until it follows the path the thumb needs."),
        ("How", [
            "10.1 **Targets.** PIP between 9.5° and 13° when the MCP reaches 80°. PIP at most 0.2 × MCP for every MCP angle below 60°. Note the PIP at MCP 90° as well (about 13.6° in the thumb's tripod pose).",
            "10.2 **Mark the finger.** Tape dots on the MCP pin end, the PIP pin end, the fingertip joint's crease (21.6 mm along from the PIP pin on the back of the fingertip link) and the fingertip pad. Camera square to the plane the finger bends in.",
            "10.3 **Film 3 runs.** Pull the tendon slowly with the luggage scale (about 10 s from straight to closed, no jerks), or later run the drive at a low duty. Step through one run about every 5 frames and read both angles. Plot PIP against MCP.",
            "10.4 **Change one thing, film again.** Use this table:",
            "     PIP too high at MCP 80° (middle joint closes early): add PIP pre-tension, 1 mm at a time at the fingertip link's clamp; or use a stiffer PIP cord (add a strand or go thicker), or a softer MCP cord.",
            "     PIP too low at MCP 80°: less PIP pre-tension, or a softer PIP cord, or a stiffer MCP cord.",
            "     PIP above 0.2 × MCP early: more PIP pre-tension (it acts most at small angles).",
            "     The finger does not return fully to straight: check the clamps and the lanes for rubbing; add a little pre-tension to both cords.",
            "10.5 **Finish.** Stop when both targets are met on three runs in a row. Record the final cord sizes and the pre-tensions, tighten the clamps and mark each cord with a pen at its clamp. "
            "Start the other three fingers with the same cords, film each once, and send the table to the design team so study 04a's pinch and tripod can be re-checked with the real path (U20).",
        ]),
        ("Check", [
            "Both targets met on three runs in a row. After the runs, no cord has slipped (the pen marks at the clamps have not moved) and none is out of its lane.",
            "With the thumb opposed, hand-pull the index and thumb tendons together slowly: the index fingertip and the thumb tip meet at about index 80° / 11° and thumb 14° / 1° (study 04a's pinch pose).",
        ]),
        ("Pitfall", "Changing two things at once, so you do not know which one worked. A cord rubbing in its lane makes the closing path jerky: free it before you judge the cords. "
         "If no cord combination reaches the targets, stop and report it: the design options are a torsion spring at the middle joint, or one shared cord with a re-solved thumb (Q17)."),
    ])

    # ================================================================== 4. service
    heading(doc, "4. Service", 1)
    plain_terms(doc,
                "These are the jobs you will do again and again: taking the hand off, taking the thumb base out, renewing a stretched tendon, "
                "changing a finger, changing the battery cells and charging them. Each is the build in reverse, with a few extra cautions. "
                "Always open the hand and switch it off first. Pulling a coupler's tab, or pushing index's pin, frees that finger completely, so do it on a gripping or powered hand only in an emergency (S7), and then with care.")
    unsure_box(doc, "Power loss while gripping. If the drives cannot be turned backwards by the load (test T3), a hand that loses power while gripping stays closed. The firmware opens the hand before the battery cuts out, but not for a sudden loss. "
               "The mechanical release (S7) frees every finger by hand: 2 lid screws out, the switch lead unplugged, the lid off, then the couplers one by one. It is designed but not built or tested, and it is several actions, not one.")

    card(doc, "S1. Removing the hand", [
        ("When", "To work on the palm or the collar, or to send the hand away."),
        ("Parts and tools", "Hex keys 2.5 mm, 1.5 mm and 2.0 mm; tweezers."),
        ("Steps", [
            "S1.1 **Park index.** With the hand powered and all five fingers open, send `arm`, then `goto 1 0.27` (index to 7 of its 25.5 mm of travel, about a quarter closed; the thumb is digit 0, index digit 1). This is an existing command, so the firmware does not change. "
            "Index's hex key reaches its pin only from 5 mm of travel on: at the open stop the pin lines up with the lid screw's insert. Then switch the hand off. The other four digits stay at their open stops. [NOT RUN]",
            "S1.2 Unplug the switch lead from the lid's board, take out the two lid screws (2.0 mm key) and lift the lid off.",
            "S1.3 **Free the couplers** in the order index, ring, middle, little, thumb, exactly as in S7 (steps S7.3 and S7.4: index, push its pin 3 mm with the 1.5 mm key; the others, pull the tab 3 mm). Lift each coupler out and put it aside in order, with its pin and tab. "
            "With the couplers out, the lower wrist screws' key swing is free (it is only 31 to 32° with a coupler in the bay away from its open stop).",
            "S1.4 Pull the hand's plug off the header, straight back along the hand's axis, by hand or with tweezers, gripping it top and bottom.",
            "S1.5 Undo the four wrist screws with the 2.5 mm key and pull the hand straight off. The dowels slide out and the crimped loops pull back through their holes.",
        ]),
        ("Check", "All five loops came through their holes without catching, the plug is clear of the opening, and nobody pulled a tendon at an angle."),
        ("Pitfall", "Skipping the index parking: the key then cannot reach index's pin, and index's coupler stays hooked on its tendon (free the other four; its finger is nearly open anyway). Pulling at an angle: the dowels bind. A loop that catches in its hole: stop, back the hand up, find the loop with a light, and do not force it. If a loop will not pass, the hole needs a 2.2 to 2.4 mm drill."),
        ("Put it back", "Do step 6 again, with the loops already crimped (they pass back through their holes), then re-hook the couplers (S8) and fit the lid (step 9.6). The tendon lengths do not change, so no re-crimp is needed. Run homing (step 9)."),
    ])

    card(doc, "S2. Taking out the thumb module", [
        ("When", "To work on the thumb base, the carrier, the plunger or the Hall switch."),
        ("Parts and tools", "Hex key 2.5 mm (mount screws), 1.5 mm (stop screw), 5.5 mm driver (stop nut)."),
        ("Steps", [
            "S2.1 Open the hand and switch it off. Lid off. In the wrist bay, pull the thumb coupler's tab 3 mm (S7.4) so the thumb tendon goes slack, and lift the coupler out.",
            "S2.2 Undo the two M3 mount screws from the thumb side with the 2.5 mm key (both are in reach with the hand assembled).",
            "S2.3 Lift the module out sideways, tilted slightly toward the wrist and the back of the hand, for 25 mm or more. The thumb tendon and the Hall wires stay attached (the tether). The tendon just bends out of its hole in the frame. "
            "The module only comes out in a direction within about 5° of this one.",
            "S2.4 To put it back, reverse the steps. Check that the tendon did not kink on the hole's chamfer. Fit the screws snug and check them again after a week.",
        ]),
        ("Check", "The module sits in its cradle and does not rock; the thumb swings stop to stop with its click; the Hall switch works at the opposed stop; the thumb tendon is slack-free after the thumb coupler is re-hooked (S8; run homing)."),
        ("Pitfall", "Lifting in the wrong direction, or pulling on the tether. Taking the module away from the hand entirely (not just lifting it out) means cutting the thumb tendon's crimped loop and unplugging or unsoldering the Hall wires: plan a new tendon (S3) whenever the thumb base itself needs repair. "
         "The opposed stop's set screw, its nut and the lock pin can be reached with the module in place, so setting the stop needs no removal."),
    ])

    card(doc, "S3. Re-crimping after creep (renewing a finger's tendon)", [
        ("When", "The firmware's homing reports the tendon's creep: a warning from 2.5 mm, and at 3.2 mm it parks that digit open and disables it (fault F_CREEP, Document 2 section 4). Without the firmware, the collar's tick scale shows the same thing: at full close the sleeve's front end is within about 1 mm of the comb limit (30 mm) or beyond. "
         "Also whenever a finger's tendon has to be replaced for any other reason (a finger swap, a frayed tendon, a cut loop)."),
        ("Parts and tools", "A new piece of PE braid (60 cm of spare is in the order), new crimp sleeves, crimping pliers, glue, cutting tools; steps 3.3, 7 and 8 again."),
        ("Steps", [
            "S3.1 Open the hand, switch it off, take the lid off (S1.2), free that finger's coupler (S7: pull its tab, or for index push its pin) and lift it out.",
            "S3.2 Cut the old tendon just behind its sleeve. At the fingertip, cut the knot out of the cone pocket on the back of the fingertip link. Pull the old tendon out of the hand through the sheath.",
            "S3.3 Thread the new tendon as in step 3.3 (knot in the pocket, through the finger, the block and the sheath, out of the bulkhead hole).",
            "S3.4 Crimp the new loop at the open mark as in step 7, re-hook the coupler (S8), and run homing (step 9).",
        ]),
        ("Check", "As steps 7 and 8: sleeve's front end at the open mark with the finger straight; about 26 mm at full close; at least 1 mm short of the comb limit."),
        ("Pitfall", "Cutting the old loop off and trying to crimp a new one on the same piece of tendon: see the box below."),
    ])
    unsure_box(doc, "The design notes say 'cut the loop off and crimp again' (D-032). A crimped loop uses about 10 mm of the tendon's end, and the creep to be taken up is only a few millimetres, "
               "so cutting the loop off and crimping the same tendon again would leave it too short. Unless the first loop is made with a long spare tail (there is no room for one in the bay), the tendon has to be renewed "
               "as in S3. Test K1 (stretch, creep, U17) will show how much creep there really is. If PE braid creeps as little as expected, this job will be rare. "
               "A team decision is open: accept 'renew the tendon' as the re-crimp procedure, or add a way to leave spare tendon at the fingertip.")

    card(doc, "S4. Swapping a finger", [
        ("When", "A broken link or a worn joint. The knuckle block can stay on the palm."),
        ("Parts and tools", "A new finger (both links), a new tendon (S3), new PTFE liner stubs, new cords, Ø2.5 punch, hex keys, pliers."),
        ("Steps", [
            "S4.1 Release the tendon: S3.1 and S3.2. The tendon comes out through the sheath.",
            "S4.2 Take the cord ends off their screws. Loosen the cord clamps and slip the cords out.",
            "S4.3 Push the Ø3 × 18 knuckle dowel out with the punch (it is recessed 0.6 mm in each side face), and lift the finger off the block.",
            "S4.4 Fit the new finger on the block: step 2 (liners, pins, cords). Thread a new tendon, crimp, couple and home: steps 3.3, 7, 8, 9.",
            "S4.5 Run step 10's film check on the new finger (and use the cords the other fingers use).",
        ]),
        ("Check", "As step 2 and the checks of steps 7 to 9."),
        ("Pitfall", "Reusing the old liner stubs or cords: they are cheap, and a stretched cord changes the closing path. If the block itself is damaged, unscrew it from the shelf (2 screws; the index block also has the M2) and fit a new one: its sheath socket and screws are step 3.1."),
    ])

    heading(doc, "S5. The battery: cells in and out, wiring the cradle", 2)
    card(doc, "S5a. Wiring the cradle's contacts (once, before the first cells go in)", [
        ("When", "Building the cradle. Do all soldering before the plates go into the cradle: PETG softens at about 70 to 80 °C and an iron will melt a slot."),
        ("Parts and tools", "4 plate contacts, rated 5 A or more: 2 spring (for the cells' negative ends) and 2 button (for the positive ends); silicone wire (red and black, 24 AWG or thin-wall 22 AWG, 1.4 mm or less across); thin tap wire; 10 k NTC bead; Kapton tape; hot-melt or cyanoacrylate; calipers; multimeter. "
         "[T0] caliper the contacts first: every contact size in the CAD is a DEFAULT."),
        ("Steps", [
            "S5a.1 Solder a wire to each plate's solder tab, on the face that will point **away** from the cell, so the wire lies behind the tab. Keep the solder blob flat (under 1 mm).",
            "S5a.2 **Rear plates** (the pack's two main wires): cell 1's rear contact is a **button**, wired **red = B+**, leaving by the thumb-side rear notch. Cell 2's rear contact is a **spring**, wired **black = B−**, leaving by the little-finger-side rear notch. Leave about 80 mm of free wire behind the cradle.",
            "S5a.3 **Front plates and the middle tap:** cell 1's front contact is a **spring**, cell 2's a **button**. Join them with **one continuous wire** about 30 mm long (it carries the full current). Bare a 3 mm spot in its middle and solder the thin middle-tap wire to it. Cover the joint with Kapton tape or hot-melt.",
            "S5a.4 Thread the tabs and wires down through the slits from above, then lower each plate into its slot with the spring or button facing the cell. A small dab of hot-melt or cyanoacrylate in the top corners of each slot stops a plate sliding out. Keep glue off the spring.",
            "S5a.5 Turn the cradle over. Lay the wires flat in the underside grooves (the tray below is only 1.2 mm away) and hold them with a dab of hot-melt or a strip of Kapton tape across each groove. The thermistor bead goes in its pocket on the cell-2 side, standing about 0.5 mm proud so it touches the cell, with its leads in the narrow groove.",
        ]),
        ("Check", "Before any cell goes in, with the multimeter: no short between B+ and B−. Each plate's wire connects to its own plate only. The red wire ends at cell 1's rear button, the black at cell 2's rear spring."),
        ("Pitfall", "A wire too thick for the 2.0 mm slit behind the tab (a thicker wire needs a wider slit and costs spring travel). Soldering on a plate that is already in the cradle. A solder blob over 1 mm. Never solder to a bare cell."),
    ])
    card(doc, "S5b. Cells in and out", [
        ("When", "Every time the battery is changed. The cradle sits in the forearm behind the firewall; the hatch and the tray it fixes to are not designed yet (section 5), so for now work on the cradle on the bench."),
        ("Parts and tools", "Two ribbons, 5 mm wide; no tools."),
        ("Steps", [
            "S5b.1 Lay a ribbon in each ribbon groove with its ends hanging out past the cell.",
            "S5b.2 **In:** hold the cell with its + end (the small raised button) toward the cradle's + mark. Push the cell about 1 mm toward its spring end, lower it into its bore and let go. "
            "Cell 1 (thumb side) has + at the **rear**; cell 2 (little-finger side) has + at the **front**, so the two cells point opposite ways. Fold the ribbon ends over the top of the cell.",
            "S5b.3 **Out:** push the cell toward its spring end with a finger, lift the ribbon, lift the cell straight up. Nothing to unscrew.",
        ]),
        ("Check", "Each cell sits flat in its bore. Measure the pack at B+ and B−: about 7.4 V for two charged cells (6.0 to 8.4 V). Measure the middle tap to B−: about half. The firmware refuses to run below 6.0 V, "
         "which also catches a cell put in backwards (a backwards cell still fits the shape)."),
        ("Pitfall", "A cell dropped in backwards. Cells that are not a matched pair (see S6). Protected cells (a circuit board on the top end) are too long: buy unprotected, flat-top cells only."),
    ])
    figure(doc, rend("battery_cradle_v1", "cradle_iso_cells.png"), width_in=3.3,
           caption="Figure 7. The battery cradle with two cells and the four contacts. Cells drop in from above and lift out on a ribbon.")

    card(doc, "S6. Charging", [
        ("When", "After use, outside the hand."),
        ("Parts and tools", "A 2-bay lithium-ion charger that charges each cell on its own; a non-flammable surface. School rules decide who may charge and where (Q7 is still open)."),
        ("Steps", [
            "S6.1 Take the two cells out of the cradle (S5b). Charge them **as a matched pair**: the same two cells every time, from the same batch, in the two bays of the charger, so the pair stays balanced.",
            "S6.2 Stay with the charger. Take a cell out and stop if it gets hot, swells or smells. Charge to the charger's end of charge (4.2 V per cell is the usual lithium-ion value; check the charger's label).",
            "S6.3 Put the cells back as in S5b. Do not charge in the hand: there is no charging circuit in the forearm. The USB-C socket is for programming, and the XT30 connector is for the bench supply.",
        ]),
        ("Check", "Both cells read about the same voltage when they go back in."),
        ("Pitfall", "Never charge the whole pack on a one-cell (TP4056) charger. Buy only genuine cells (Samsung 25R/30Q or Molicel P28A), all of one model and one batch. Never leave a charger running unattended."),
    ])

    heading(doc, "S7 and S8: the mechanical release", 2)
    para(doc, "These two jobs are the hand's emergency release and the way back from it (decision D-038). If a drive does not let go when power is lost (test T3), the hand stays closed on whatever it holds. "
         "S7 frees every finger by hand. It is several actions, not one: unscrew the lid, unplug its lead, then free up to five small parts. Both jobs are designed but not yet tried on real parts.", size=10)
    card(doc, "S7. Emergency release (power lost while gripping)", [
        ("When", "Power is lost while the hand grips something that must be let go, and the hand does not open by itself. Not for routine work: for taking the hand off use S1."),
        ("Parts and tools", "A 2.0 mm hex key (the lid screws), a 1.5 mm hex key (index's pin), and something to hook a 4.5 mm ring: a fingernail, a pen tip or a bent paper clip. Eye protection is sensible: tendons under load can spring."),
        ("Steps", [
            "S7.1 Switch the hand off if it is still on. Take out the lid's 2 countersunk screws with the 2.0 mm key, lift the lid a little, unplug the switch lead (the 4-pin plug on the lid's board) and lift the lid off. Nothing else needs to move first.",
            "S7.2 Look at the five couplers from above. Each is a small block with a pin; four have a flat tab with a ring beside them.",
            "S7.3 **Index first** (the key push). Put the 1.5 mm key's short leg into index's pin hole from the thumb side, behind the lid's thumb-side screw tab, with the long leg leaning up and out over the side wall. Push the pin 3 mm toward the little finger (until the key's bend is about 10 mm from the body). "
            "The finger opens and the pin stays in the coupler. Lift the coupler out. "
            "If index is within about 5 mm of its open stop the key cannot get in: leave index (its finger is nearly open anyway) and carry on with the other four.",
            "S7.4 **Then ring, middle, little, thumb, in that order.** For each: hook the ring hole of its tab (a fingernail, pen tip or paper clip) and pull it 3 mm along the pin, in the direction the Step 8 table gives for that digit, until it stops loosening. The finger opens. Lift the coupler out on its pin and put it aside.",
            "S7.5 If a pull or push is too hard (it may be at a hard grip): push that finger a little further closed by hand to slacken its tendon, then try again.",
            "S7.6 Check that every finger has opened and that nothing is still held. Then re-hook (S8) before powering up.",
        ]),
        ("Check", "All five fingers are open and every coupler is out of the bay or loose in it. Nothing was cut."),
        ("Pitfall", "Pulling a tab sideways instead of along its pin. Pushing index's pin all the way through (4 mm): it falls into the bay. Push 3 mm only."),
    ])
    unsure_box(doc, "**Reach, from the CAD:** a straight Ø3 probe from above (lid off) reaches the four tab rings at 199 of 204 positions (4 rings at 51 positions each). The 5 failures are the ring at its open stop and the thumb within 3.2 mm of its open stop, "
               "where those fingers are nearly open anyway. The roll is free, so a coupler can also be nudged round with the probe first. Index's key works from 5 mm of index travel on, at every roll, up to full close. "
               "**Not verified:** the pull force (4 to 36 N plus the pin's grip is an estimate: test K2), index's push force, the real hex key's leg lengths (45 and 14 mm assumed), "
               "whether a hand can aim the key by feel, and every fit (coupon rows F and G).")
    card(doc, "S8. Re-hooking after a release", [
        ("When", "After S7 or S1: put the couplers back so the hand can be powered up again."),
        ("Parts and tools", "The couplers, pins and tabs from S7; tweezers; the 1.5 mm key."),
        ("Steps", [
            "S8.1 Check each tendon: the drive tendon's knotted loop and the finger tendon's crimped loop are undamaged, and the finger tendon's crimp sleeve is at its open mark (finger straight, sleeve front end %.1f mm behind the bay face). When a finger was opened by its return cords, its crimped loop moved toward the hand: draw it back to the open mark with tweezers." % OPEN_GAP,
            "S8.2 For each digit, put the coupler back at the open stop, lay both loops in the slot (the finger loop from the hand side, the drive loop from the comb side), turn the coupler to its roll (Step 8 table) and push the pin home. Tabbed digits: slide the pin in from the tab's side until the tab's face meets the body. Index: slot up, press the Ø2 × 4 pin in from the little-finger side until it is flush on both sides.",
            "S8.3 Check that each coupler slides its full run, and that no tab touches a neighbour or the harness.",
            "S8.4 Plug the switch lead into the lid's board, lay the lid on the wall tops and fit its 2 countersunk screws (2.0 mm key).",
            "S8.5 Power up and run homing (step 9). The drives measure the stretch again.",
        ]),
        ("Check", "Every finger closes and opens fully; the sleeves read about %.0f mm at full close; the lid is tight." % CLOSED_AT),
        ("Pitfall", "A pin that does not go home (the tab's face stands off the body): a loop is caught in the slot, so start that digit again. A loop left outside the slot lets the finger spring open at its first load. A coupler left at a wrong roll: its tab may rub the next one."),
    ])

    # ================================================================== 5. forearm beyond the wrist
    heading(doc, "5. The forearm beyond the wrist end (not designed yet)", 1)
    plain_terms(doc,
                "The forearm behind the wrist end is only a layout so far. Its parts exist as simple blocks, and no assembly steps can be written until they are really drawn. "
                "This section says what will go there and what the finished parts must match, and then stops.")
    para(doc, "Two things block the design: the motors have not been measured (T0), and the forearm's thickness halfway and near the elbow has not been measured (Q14). The parts, from the layout model (`cad/forearm_layout_v0`):", size=10)
    table(doc, ["Part", "What it will do", "What it must match"], [
        ["Palmar tray (the forearm's palm-side shell)", "Carries the drive cartridge, the cradle and the boards.", "Two tongues, 6 mm thick, that reach forward into the collar, with their inserts lined up with the collar's 4 joint screws (M3 × 8 countersunk, along X, 4.35 mm into M3 × 5 inserts). Two M3 insert bosses under the cradle's tabs. Room under the cradle for wires."],
        ["Drive cartridge", "A frame (PC first) holding the five N20 drives, each with its spool and bearing, and the comb (the plate that has one hole per tendon).", "The comb at the back of the bay (y −47). Drive tendons end in a knotted loop at each coupler. The couplers' stack reaches y −43 at full travel."],
        ["Front cover, rear cover, drive cover", "Close the shell. The drive cover also carries the vents above the motors.", "The shell outline (the collar's end section, 70.15 × 51.96 mm)."],
        ["Firewall and battery hatch", "Separate the cells from the motors. The hatch carries the foam that holds the cells down.", "The cradle (cells' axes 14.93 mm above the wrist plane)."],
        ["End cap", "Carries 4 M4 inserts on a 30 mm square for the stand plate, plus fallback tripod inserts.", "The stand plate (a machined aluminium plate, designed separately)."],
        ["Boards and wiring", "ESP32, motor drivers, power board (BMS, fuse, soft-power), connectors, USB-C socket.", "The harness that leaves the bay on the floor, about 8 mm wide and 1.5 mm thick."],
    ], widths_in=[1.6, 2.4, 2.7], font_size=8.5)
    para(doc, "Until then, the steps in this document stop at the wrist end. Steps 7 to 10 are written for a drive; before the cartridge exists, rehearse them with a hand-pulled drive tendon, and use the Stage 1 rig for the real drive tests.", size=10)

    # ================================================================== 6. unverified
    heading(doc, "6. What is not known yet", 1)
    unsure_box(doc, "Nothing in this document has been done on real parts. Every hole size is a DEFAULT until the coupon (T1) is measured. Every bought-part size is a typical value until it is calipered (T0). "
               "The steps below are the ones most likely to change when the first parts are built.")
    bullets(doc, [
        "**Screw lengths:** the block screws (about M3 × 6) and the board screws (about M2 × 6) are calculated, not tried.",
        "**Inserts in horizontal (teardrop) holes** (the frame's 2 thumb-mount inserts, the collar's 2 lid-tab inserts): untested (open question U23). Pull-test them.",
        "**The mechanical release (S7, S8):** the pull force of a tab and the push force of index's pin with the tendon loaded (K2, U29, U31); whether a coupler keeps its roll (U30); every pin fit; the hex key's leg lengths; that index's key can be aimed by feel; that the drives hold without power at all (T3).",
        "**The crimped loop:** the sleeve size and crimped width (T0), whether a loop passes the Ø2.2 hole, the number of squeezes, the 40 N hold (U19), and how the loop is made. All DEFAULT or untried until H1 and K1.",
        "**The drive loop's knot** (2 mm or less) can slip in PE braid. Test it at 40 N on the rig.",
        "**Re-crimping:** the procedure in S3 renews the tendon because there is not enough tendon to crimp again. A team decision is open (see S3).",
        "**Return cords:** the real cords' stiffness (C1), whether a countersunk screw grips elastic cord, and the closing path (U15).",
        "**The open mark:** the collar has no tick at the open stop. Use a spacer or calipers.",
        "**Hand-flush trimming of the sheaths** at the wrist face is a method, untried.",
        "**Thumb:** the opposed angle (thumb rig, U13), the turn rates of the two set screws (CAD numbers), the bell flare method for the liner, the glued carrier joint, and the M4 thread in PETG.",
        "**Homing:** the hand firmware compiles but has not run on hardware. The ±30 count aim is a starting value.",
        "**The wrist end:** the 4 mm unplug room, the plug and header sizes, the L-key swings (the keys' sizes are from memory of the standard), and the lower wrist screws' reachability with the couplers away from the open stop.",
        "**The battery:** every contact size, the wire fit in the 2.0 mm slit, the spring force, and whether the school allows lithium cells (Q7).",
        "**Sheath lengths** (E): from the layout model. Check them against a thread laid in the real tunnels.",
    ])

    heading(doc, "Where the steps come from", 2)
    bullets(doc, [
        "Fingers and blocks: `cad/finger_v2/README.md`, `cad/knuckle_block_v1/README.md`, decision D-033, design rule 35.",
        "Palm and thumb: `cad/palm_frame_v1/README.md` (assembly order, thumb service, the index block), `cad/thumb_v1/README.md` (assembly, how to set things), decisions D-030, D-034, D-035.",
        "Tendons and couplers: `cad/coupler_v2/README.md`, decisions D-032 and D-038, design rules 12, 34, 44 and 45, `research/trade-studies/13-stage1-hardware.md`.",
        "Wrist end: `cad/forearm_wrist_v1/README.md` (assembly, removing the hand), decision D-036.",
        "Battery: `cad/battery_cradle_v1/README.md`, decisions D-026 and D-037, `research/trade-studies/06-electronics-power.md` (safety rules).",
        "Coupon: `cad/coupon/README.md`, `research/print-tolerances.md`.",
        "Bench steps: `research/bench/stage1_test_sheet.md` (T0, C1, H1, K1, U15; the first power-up).",
        "Homing: `research/trade-studies/07-control-changes.md` and `firmware/README.md`.",
        "The full parts table: `docs/Odin_Pro_V1_Part_Breakdown.docx`.",
    ])

    # ================================================================== glossary
    heading(doc, "Glossary", 1)
    glossary(doc, [
        ("MCP, PIP, DIP", "The knuckle, the middle joint and the fingertip joint. The fingertip joint is fixed at about 20°, so each finger bends at two joints."),
        ("Tendon", "The thin braided cord (PE braid, 0.47 mm) that pulls a finger closed."),
        ("Sheath, liner", "The sheath is the 2 × 4 mm PTFE tube the tendon slides in, like a bicycle brake cable. A liner is a short piece of 1 × 2 mm PTFE tube inside a printed channel so the tendon slides on PTFE."),
        ("Crimp sleeve, crimped loop", "A short metal tube squeezed with crimping pliers to close a loop in the tendon's end."),
        ("Eye", "The small loop at the end of the tendon that the coupler's pin goes through."),
        ("Pull tab, roll", "A pull tab is a small flat plate with a ring hole glued on the end of a coupler's pin: pulling it 3 mm frees both tendon loops. Roll is how far a coupler is turned about its own tendon line, like a bead turning on a string."),
        ("Coupler, comb, bulkhead", "The coupler is a tiny printed U-shaped holder with a steel pin that joins a finger tendon to its drive tendon. The comb is the row of five tendon points at the back of the bay. The bulkhead is the 5 mm plate at the wrist that the hand bolts to."),
        ("Service bay, collar, lid", "The bay is the open space behind the bulkhead where the couplers sit. The collar is the printed wall (the bulkhead) plus the bay's floor and sides. The lid covers the top of the bay."),
        ("Open stop, closed, comb limit", "The open stop is the coupler's position with the finger straight (0.5 mm behind the bulkhead). Closed is about 26 mm behind it. The comb limit (30 mm) is where the coupler stack would touch the comb."),
        ("Spare travel", "The room left in the bay after the finger's travel (%.1f mm). It absorbs tendon stretch and creep." % MARGIN),
        ("Creep", "Slow stretching of a cord or plastic part under a steady load."),
        ("Homing", "The start-up routine that closes each finger until it stops, records that position and sets the open position from it."),
        ("Stall, counts", "A stall is a motor stopped by its load. Counts are the encoder's pulses: about 0.003 mm of tendon per count."),
        ("Return cord, pre-tension, clamp screw", "Round elastic cord on the back of a finger that opens it again. Pre-tension is how hard it pulls with the finger straight. A clamp screw is the small countersunk screw whose head pinches the cord."),
        ("Closing path", "The pairs of knuckle and middle-joint angles the finger passes through as it closes."),
        ("Heat-set insert", "A small threaded brass sleeve pressed into a printed hole with a hot soldering iron. It gives the plastic a strong metal thread."),
        ("Dowel, press fit, running fit", "A dowel is a smooth steel pin. In a press fit the pin is held still. In a running fit a joint turns freely on it."),
        ("Pilot hole, self-tapping screw", "A pilot hole is slightly narrower than the screw, which cuts its own thread in the plastic."),
        ("Countersunk screw", "A screw with a cone-shaped head that sits flush in a cone-shaped seat."),
        ("Teardrop hole", "A round hole with a pointed top so it prints on its side without support. It can be drilled round afterwards."),
        ("Elephant foot", "The squashed first printed layer that makes a part a little too wide at the bed."),
        ("Thenar module, carrier, spigot", "The thumb's base, printed in two halves; the part the thumb hangs on; and the shaft the carrier turns on."),
        ("Ball plunger, Hall switch", "A spring-loaded ball that clicks into a notch at each thumb stop; a small sensor (A3144) that switches on when a magnet is close."),
        ("Tether", "The thumb's tendon and wires, which keep the module connected to the hand when it is lifted out."),
        ("Snug", "Tightened until the screw stops turning easily, no further. PETG under a screw head relaxes if it is tightened hard."),
        ("Matched pair, BMS, NTC", "A matched pair is two cells kept together. The BMS is the small board that protects the cells. An NTC is a temperature sensor whose resistance falls as it warms."),
        ("DEFAULT, E", "DEFAULT is a typical value nobody has measured yet. E is an estimate. Both are replaced when we measure."),
        ("T0, T1, C1, H1, K1, U15", "Bench tests from the Stage 1 test sheet: T0 measuring bought parts, T1 the coupon, C1 cord calibration, H1 hand-pull checks, K1 coupler travel and stretch, U15 closing path."),
    ])
    return doc


def strip_ticks(doc):
    """The helpers do not render `code` marks, so the file names in the source text lose their backticks here."""
    for t in doc.element.body.iter(qn("w:t")):
        if t.text and "`" in t.text:
            t.text = t.text.replace("`", "")


if __name__ == "__main__":
    d = build()
    strip_ticks(d)
    save(d, OUT)
    print("wrote", OUT)
