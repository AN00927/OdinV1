"""Builds Document 1, the CAD and hardware design specification for the Odin Pro V1 hand:

    docs/Odin_Pro_V1_CAD_Hardware_Design_Spec.docx

Run from the repo root:
    uv run --no-project --python 3.12 --with python-docx python docs/build_document1.py

Edit the text HERE, not in the .docx. What this script reads from the repo, so it cannot drift:
  - params/odin_params.py (every shared dimension, tagged MEASURED / DERIVED / PROVISIONAL / DEFAULT)
  - docs/build_document3.py (the pin map, the mux channels and the constants: the same tables as Document 3)
  - docs/build_part_breakdown.py (the parts table: fastener and mass tallies)
  - research/calcs/bom.py (the costed parts list)
  - research/document1_audit.md (the physical audit, parsed into the appendix: edit the audit, re-run this script)
  - cad/*/renders and docs/figures (the figures; a missing picture is skipped with a note on the console)
Numbers that come from a calculation script (research/calcs/phase2_checks.py) or a README are written in the text
below and marked E (estimate) or DEFAULT where they are not verified.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_document3 as D3  # noqa: E402  (also puts tools/ and params/ on the path)
import build_part_breakdown as PB  # noqa: E402
import odin_params as P  # noqa: E402
from docx.enum.section import WD_ORIENT, WD_SECTION  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches  # noqa: E402
from docx_helpers import repeat_header as _repeat_header  # noqa: E402
from docx_helpers import (_shade, bullets, decision_box, figure, glossary, heading, new_document, para,  # noqa: E402
                          plain_terms, save, table, unsure_box)

ROOT = D3.ROOT
sys.path.insert(0, os.path.join(ROOT, "research", "calcs"))
import bom  # noqa: E402

OUT = os.path.join(ROOT, "docs", "Odin_Pro_V1_CAD_Hardware_Design_Spec.docx")
AUDIT = os.path.join(ROOT, "research", "document1_audit.md")
CV = D3.cv
FIGS_USED = []


def sec(doc, n, title, plain):
    heading(doc, f"{n}  {title}", 1)
    plain_terms(doc, plain)


def fig(doc, rel, caption, w=5.0):
    path = os.path.join(ROOT, *rel.split("/"))
    if not os.path.exists(path):
        print("MISSING FIGURE", rel)
        return
    figure(doc, path, width_in=w, caption=caption)
    FIGS_USED.append(rel)


def money(lo, hi):
    return f"${lo:,.0f} to ${hi:,.0f}"


# ------------------------------------------------------------------ the physical audit, parsed
def parse_audit():
    """Parse research/document1_audit.md. Returns (groups, rows, j_lines).
    groups: list of dict(level, title, rows, text) in file order (only sections that hold audit rows or prose)."""
    groups, cur = [], None
    for ln in open(AUDIT, encoding="utf-8").read().splitlines():
        m = re.match(r"^(#{2,3}) (.*)$", ln)
        if m:
            cur = dict(level=len(m.group(1)), title=m.group(2).strip(), rows=[], text=[])
            groups.append(cur)
            continue
        if cur is None:
            continue
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if cells[0] == "#" or set(cells[0]) <= set("-: "):
                continue
            if len(cells) == 6:
                cur["rows"].append([c.replace("`", "") for c in cells])
        elif ln.strip() and ln.strip() != "---":
            cur["text"].append(ln.replace("`", ""))
    rows = [r for g in groups for r in g["rows"]]
    return groups, rows


STATUS_FILL = {"kept": "E3F1E3", "changed": "E8F0FA", "unknown": "FFF0D6", "removed": "ECECEC"}


def repeat_header(tbl):
    # table() in docx_helpers already repeats the header row; this stays so the appendix call is safe.
    _repeat_header(tbl)


def appendix(doc):
    groups, rows = parse_audit()
    counts = {k: 0 for k in STATUS_FILL}
    by_sec = {}
    for r in rows:
        counts[r[2]] = counts.get(r[2], 0) + 1
        letter = re.match(r"[A-Z]", r[0]).group(0)
        by_sec.setdefault(letter, dict.fromkeys(STATUS_FILL, 0))[r[2]] += 1
    total = len(rows)

    # new landscape section
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = s.page_height, s.page_width
    s.left_margin = s.right_margin = Inches(0.6)
    s.top_margin = s.bottom_margin = Inches(0.7)

    heading(doc, "Appendix A  The physical audit: every dimension and part of the team's first specification", 1)
    plain_terms(doc,
                "The team wrote a first hardware specification (called Rev1 here) before the design work began. This appendix checks every dimension, "
                "part choice and specification line in it against the hardware as it stands now. Each row says whether the line was kept, changed, is "
                "still unknown, or was removed; what the current value is; where that value lives in the project files; and the reason in one line. "
                "It is the only part of this document that compares the design with the first specification. The rest of the document stands on its own.")
    para(doc, "How to read a row. **Kept**: the number or idea survived. **Changed**: we chose something else, and the reason is in the row. "
              "**Unknown**: the current value is only a starting guess until the named measurement or test is done, or no value could be found. "
              "**Removed**: the part or line no longer exists (mostly the powered wrist, decision D-001). "
              "Values tagged PROVISIONAL or DEFAULT in `params/` are not verified. Test names (T0 to T13) are explained in section 0.1; Q and U numbers are open questions and unknowns (section 14).".replace("`", ""),
         size=10)
    table(doc, ["Status", "Rows", "Share"],
          [[k, counts[k], f"{100 * counts[k] / total:.0f} %"] for k in ("kept", "changed", "unknown", "removed")] + [["all", total, "100 %"]],
          widths_in=[1.5, 1.0, 1.0], font_size=9)
    secnames = {"A": "A modes", "B": "B overview and envelope", "C": "C actuation", "D": "D components", "E": "E sub-assemblies",
                "F": "F power, safety, pins, mux", "G": "G mass", "H": "H tests", "I": "I flags and references"}
    table(doc, ["Section", "Kept", "Changed", "Unknown", "Removed"],
          [[secnames.get(k, k)] + [by_sec[k][s_] for s_ in ("kept", "changed", "unknown", "removed")] for k in sorted(by_sec)],
          widths_in=[3.0, 0.9, 0.9, 0.9, 0.9], font_size=9)
    para(doc, "What stands out: most rows changed, because the budget, the fixed wrist and the motors in the forearm changed most numbers. "
              "Almost every current value is PROVISIONAL or DEFAULT, so these are decisions, not measurements. The biggest groups still waiting on a test are "
              "the motors' real size, speed, stall and gear strength (T0, T2, U9); grip force and holding (T3, T5, T7); muscle-signal quality (T6); "
              "the printed fits (T1 coupon, U23, U28); and the bought connector, contact and pad sizes (U25 to U27).", size=10)

    widths = [0.45, 2.2, 0.7, 2.7, 1.6, 2.15]
    header = ["#", "First specification: item and value", "Status", "Current value", "Where it lives now", "Reason"]
    for g in groups:
        t = g["title"]
        if t in ("In plain terms", "Summary count") or t.startswith("J."):
            continue
        if not (g["rows"] or re.match(r"^[A-I]\. ", t) or t.startswith("References")):
            continue
        heading(doc, re.sub(r"^(?=[A-I]\. )", "", t), 2 if g["level"] == 2 else 3)
        for line in g["text"]:
            para(doc, line, size=10, italic=True)
        if g["rows"]:
            tbl = table(doc, header, g["rows"], widths_in=widths, font_size=7.5)
            repeat_header(tbl)
            for i, r in enumerate(g["rows"], start=1):
                _shade(tbl.rows[i].cells[2], STATUS_FILL.get(r[2], "FFFFFF"))

    # section J
    for g in groups:
        if g["title"].startswith("J."):
            heading(doc, g["title"].replace("(for the main session)", "").strip(), 2)
            for line in g["text"]:
                s_ = line.strip().replace(" I could not find", " could not be found").replace(" Worth one sentence in Document 1 so a reader is not confused.", "")
                if s_.startswith("- "):
                    bullets(doc, [s_[2:]])
                elif s_.startswith("**") and s_.endswith("**"):
                    para(doc, s_, size=10)
                else:
                    para(doc, s_, size=10)
    return total, counts


# ------------------------------------------------------------------ 0 how to read
STATUS_WORDS = [
    ("MEASURED", "Measured on a real person or a real part."),
    ("DERIVED", "Worked out from other values by a calculation or from the CAD model."),
    ("PROVISIONAL", "Chosen, and good enough to design with, but waiting to be confirmed."),
    ("DEFAULT", "A typical value used until our own test or measurement replaces it. Not verified."),
    ("E", "An estimate (a quick calculation or a guess with a stated basis)."),
    ("V", "Verified from a data sheet or a published source."),
]
TESTS = [
    ("T0", "Arrival check: caliper and weigh every bought part when it arrives."),
    ("T1", "The print-tolerance coupon: a small test plate that shows which hole size fits which pin or screw."),
    ("T2", "Drive characterisation: speed, current and pull of each motor."),
    ("T3", "Hold without power: does a gripping drive keep its position (creep at most 0.5 mm in 60 s)?"),
    ("T4", "Tendon friction through the whole path."),
    ("T5", "One finger: fingertip force, close time, 1,000 then 10,000 cycles."),
    ("T6", "Muscle-signal quality (contraction at least 3 times rest, also with the motors running)."),
    ("T7", "Whole-hand grip: tripod, power grasp, a 0.5 kg bottle for 60 s."),
    ("T8", "Task tests (Box and Block, typing, small objects)."),
    ("T9", "Mode-switch false-trigger test."),
    ("T10", "Power and rails with all five motors at their limit."),
    ("T11", "Heat: printed parts under 50 degrees C, motors under 70 degrees C."),
    ("T12", "Runtime: a scripted day-in-the-life until the low-battery cut-off (target at least 4 h)."),
    ("T13", "Safety checks, including what happens when power is lost."),
    ("C1, K1, U15", "Bench checks on the Stage 1 rig: C1 elastic-cord stiffness, K1 coupler travel, U15 the finger's closing path."),
    ("Q and U numbers", "Q = an open question for the team. U = an unknown that needs a measurement. Both are listed in section 14."),
]


def sec0(doc):
    heading(doc, "0  How to read this document", 1)
    plain_terms(doc, "This is the specification of the hardware: what the hand, wrist and forearm are made of, how they fit together, and the numbers behind them. "
                     "Every number says how sure we are of it. Nothing has been printed or run yet, so almost every number is a design value, not a measurement. "
                     "Wherever a number is not verified, the text says which test will settle it.")
    heading(doc, "0.1  Status words and test names", 2)
    table(doc, ["Word", "Meaning"], STATUS_WORDS, widths_in=[1.4, 5.3])
    table(doc, ["Test", "What it is"], TESTS, widths_in=[1.4, 5.3], font_size=9)
    para(doc, "The tests are described in full in the build-stage plan (study 09) and the Stage 1 test sheet. The decisions (D-001 to D-037) are in the project's decision log. "
              "Every printed part has its own folder in cad/ with a README, and every shared dimension lives in one file, params/odin_params.py.", size=10)
    heading(doc, "0.2  Companion documents", 2)
    bullets(doc, [
        "**Part Breakdown:** every part in one table (material, print pose, fasteners, build stage, status). Section 11 here summarises its fastener counts.",
        "**Assembly and Tendon-Tensioning Procedure:** how to build, set up and service the hand and the wrist end.",
        "**Control Pseudocode and Rationale (Document 2)** and **Complete Pseudocode (Document 3):** the program. Document 3 holds the pin map and every constant. Section 9 here shows the same pin map.",
        "**Stage 1 Test Sheet:** the first bench tests (T0 to T5 on one finger and one drive).",
    ])


# ------------------------------------------------------------------ 1 overview
def sec1(doc):
    sec(doc, 1, "Overview and requirements",
        "Odin Pro V1 is a prosthetic hand that opens and closes when its wearer tightens muscles in the forearm. Five small motors, housed in the forearm, pull "
        "thin cords (tendons) that bend the four fingers and the thumb. Elastic cords open them again. The first version sits on a stand at the elbow end "
        "so a teammate can wear the muscle sensors and run it. A strap-on version comes later, only if there is time. "
        "The hand has two modes: General (the whole hand closes together) and Fine (preset small-object grips).")
    heading(doc, "1.1  What the device is", 2)
    bullets(doc, [
        "**A right hand** (D-006), life-size, built from the team's own measured hand (palm 84.5 mm wide, 26 mm thick, fingers 76 mm long from the reference finger).",
        "**A fixed wrist** (D-001). The hand bolts to the forearm with four screws and two dowels (a dowel is a smooth steel pin that fixes a position). "
        "There is no wrist rotation in V1. That saves a motor, a gear set, a bearing and a twisting bundle of about 30 wires.",
        "**Five motors in the forearm, none in the hand** (D-013, D-027). The hand is light (about 219 g, E), has no heat source, and only about 12 wires cross the wrist.",
        "**Tendon-driven.** Each digit (a finger or the thumb) has one braided tendon. A motor winds it onto a spool and the digit closes. "
        "The tendon runs in a thin tube of PTFE (a very slippery plastic) called a sheath, so it can bend through the palm.",
        "**Two free joints per finger** (the knuckle and the middle joint), with a fixed fingertip joint. The thumb has two joints plus a swing between two click-stops.",
        "**Printed in the school's plastics.** Almost every part is PETG (a tough printing plastic) on the school's Bambu X1E printer (D-025). Two aluminium plates are machined by the shop teacher.",
        "**Two muscle sensors** (EMG sensors, which read the small electrical signal a muscle makes when it tightens; one on the closing muscles, the flexors, and one on the opening muscles, the extensors), a mode switch on the forearm, fingertip pads, a thumb-position sensor, and a small vibration motor for touch feedback.",
    ])
    heading(doc, "1.2  The two modes", 2)
    table(doc, ["Mode", "What the hand does", "Why"],
          [("General", "All five digits follow the closing muscle together. The thumb's position (opposed to the fingers, or lateral beside the index) decides the shape: a pinch-like grasp or a key-like grasp. "
                       "Smoothing is slower (100 ms) for steadiness; the grip ceiling is higher.",
            "Everyday holding: a bottle, a handle, a ball."),
           ("Fine", "A preset pattern is chosen with the mode switch: Pinch, Tripod, Key or Point. Only the digits the pattern needs move. A pinch is index and thumb tip to tip, a tripod adds the middle finger, a key grip holds a flat object between the thumb and the side of the index, and Point extends the index. Smoothing is fast (30 ms), gain is higher (1.35), and the fingertip force is limited to about 2 N.",
            "Small, delicate jobs: a coin, a pen, a key, a button."),
           ]
          , widths_in=[0.9, 4.2, 1.6], font_size=9)
    para(doc, "The control program is in Documents 2 and 3. This document covers the hardware the program runs.", size=10)
    heading(doc, "1.3  Requirements and where we stand", 2)
    para(doc, "The targets were set by the team and kept honest about being light-duty (D-021). They sit below commercial hands (power grasp 62 to 77 N, tripod 11 to 78 N, Belter 2013) "
              "because V1 is a low-cost prototype for fine tasks. \"Calculated\" means a statics calculation on the CAD geometry, not a measurement. No target has been proven on a real hand.", size=10)
    req = [
        ("Pinch force (index and thumb)", "at least 3 N", "4.3 to 5.4 N on a short burst; only 1.9 to 2.5 N on the holding current alone (below target)", "T5, T7; T3 for the hold"),
        ("Tripod force", "at least 8 N", "8.5 to 11 N (burst)", "T7"),
        ("Power grasp (cylinder about 50 mm)", "at least 25 N; stretch goal 45 N", "about 52 to 54 N burst; about 24 N on the holding current (rough)", "T7"),
        ("Hold a 0.5 kg bottle", "60 s", "holds at burst; holds on holding current (calculated)", "T7"),
        ("Key press", "0.5 to 1.5 N", "the key grip could give 6.6 to 8.5 N, so the firmware limits it", "T8"),
        ("Full close time", "about 0.7 to 1.0 s", "about 0.92 s at 7.4 V, about 1.16 s at 6 V (option B, E)", "T5 (at most 1.0 s); Q11"),
        ("Delay from muscle to motion", "100 to 125 ms", "about 114 ms in General, 79 ms in Fine (E)", "bring-up B12 (Document 2)"),
        ("Total mass", "at most 1,000 g; hand at most 450 g", "about 812 g device, about 219 g hand (E)", "weigh the printed parts"),
        ("Parts budget", "$200 to $350, filament excluded (D-002)", "estimate " + money(*bom.totals({"base"})) + " (see section 12)", "Q9: the real cart"),
        ("Runtime on the stand", "at least 4 h", "about 6 h at a 3 W average (E)", "T12"),
        ("Printable on school machines", "X1E first; no carbon fibre", "all parts designed to print without supports", "T1 coupon"),
        ("Safety", "top-ranked criterion", "see section 13; the mechanical release for a power loss is designed (section 13.2) but not yet built or tested", "T13"),
    ]
    table(doc, ["Requirement", "Target", "Where we stand (calculated or estimated)", "Settled by"], req, widths_in=[1.5, 1.35, 2.7, 1.15], font_size=8.5)
    heading(doc, "1.4  Frame, units and conventions", 2)
    bullets(doc, [
        "**Hand frame** (D-024): the origin is the centre of the wrist plane. **+X points toward the little finger, +Y toward the fingertips, +Z toward the back of the hand.** "
        "The thumb side is therefore negative X. Seen from the back of the hand with the fingers pointing up, +X is to the right. A left hand would be the mirror image about the YZ plane.",
        "**Forearm positions** are measured backwards from the wrist plane: y = 0 at the wrist, y = -230 at the stand face.",
        "**Units** are millimetres, newtons, grams and degrees unless stated. Hole sizes, clearances and screw seats are in params/odin_params.py, tagged as above.",
    ])
    fig(doc, "docs/figures/system_block_diagram.png",
        "The whole system: the muscle sensors and the program on the microcontroller, the five drives, the hand, and the power chain.", w=6.0)


# ------------------------------------------------------------------ 2 the hand
def sec2(doc):
    sec(doc, 2, "The hand: fingers, knuckle blocks, palm frame and thumb",
        "The hand is four identical fingers, each hanging on its own small block, one big printed palm frame that holds the blocks, and a thumb that swings between two stops. "
        "A finger bends at two hinges. The tendon on the palm side closes it. Elastic cords on the back open it. "
        "The frame has tunnels for the five tendon tubes and a channel for the sensor wires. "
        "All the hand's parts are designed in CAD and checked against each other. None is printed yet.")
    heading(doc, "2.1  The hand in numbers", 2)
    rows = [
        ("Palm (from the measured hand)", f"width {P.PALM_WIDTH} mm, thickness {P.PALM_THICKNESS} mm; the frame is 77.7 x 77.0 x 43.3 mm overall and 62.5 x 43.3 mm at the wrist", "PROVISIONAL (from the measured palm)"),
        ("Finger link lengths", f"{P.FINGER_L_PROX} + {P.FINGER_L_MID} + {P.FINGER_L_TIP} = 68.6 mm from the knuckle pin to the tip", "PROVISIONAL; the measured finger is 76.2 mm"),
        ("Finger section", f"{P.FINGER_W_BASE} mm wide at the base tapering to {P.FINGER_W_TIP} mm at the tip", "PROVISIONAL (reference finger MEASURED)"),
        ("Joints", f"knuckle (MCP) and middle joint (PIP), each 0 to 90 degrees, on {P.PIN_D:.0f} mm steel pins; the fingertip joint (DIP) is fixed at {P.FINGER_DIP_FIXED:.0f} degrees", "design choice (D-014)"),
        ("Tendon arms (lever of the tendon about each joint)", f"MCP {P.R_MCP} mm, PIP {P.R_PIP} mm", "DERIVED (statics calculation)"),
        ("Backward stops", "the knuckle can bend 2.5 degrees past straight, the middle joint 2.0 degrees", "DERIVED (CAD)"),
        ("Tendon", f"PE8 braid, {P.TENDON_D} mm, about 100 lb rating; travel {P.TENDON_TRAVEL} mm for a finger, 17.7 mm for the thumb", "DEFAULT (caliper in T0); travel DERIVED"),
        ("Return cords", "one per joint; start with 2 strands of 1.0 mm at the middle joint and 0.8 mm at the knuckle", "PROVISIONAL; stiffness measured in C1 and U15"),
        ("Fingertip", f"end corners rounded R{P.FINGERTIP_END_R}; a pocket {P.FSR_POCKET_D} mm wide and {P.FSR_POCKET_DEPTH} mm deep for the pad sensor", "pocket DERIVED/DEFAULT"),
        ("Thumb", f"links {P.THUMB_L_PROX} + {P.THUMB_L_DIST} mm; opposed stop at {P.THUMB_PHI_OPPOSED} degrees (adjustable); knuckle 0 to 60 degrees, tip joint 0 to 80 degrees", "PROVISIONAL; the printed rig settles the opposed angle (U13)"),
    ]
    table(doc, ["Item", "Value", "Status"], rows, widths_in=[1.6, 3.6, 1.5], font_size=8.5)
    fig(doc, "cad/palm_frame_v1/renders/hand_open_opposed.png", "The whole hand, open, with the thumb opposed (the real frame, blocks, fingers and thumb in CAD).", w=4.6)

    heading(doc, "2.2  Fingers", 2)
    para(doc, "Each finger has two printed links: the first link (proximal) and the fingertip link (distal). The first link hinges on the knuckle block at the MCP (the knuckle joint). "
              "The fingertip link hinges on the first link at the PIP (the middle joint). A third, fixed bend of 20 degrees at the fingertip joint keeps the three-segment look of a real finger. "
              "Why only two free joints: with three free joints the finger keeps curling past the object, and two joints give a fingertip contact that is statically determinate (D-014).")
    bullets(doc, [
        "**Pins.** Hinge pins are hardened steel dowels. Ø3 x 18 mm at the knuckle (belongs to the block) and Ø3 x 16 mm at the middle joint. "
        "The pin is pressed into the lugs (3.0 mm hole) and runs free in the tongue (3.2 mm hole). Printed plastic never rubs on the tendon: every bend the tendon slides over has a 1 x 2 mm PTFE liner or a steel pin (design rule 11).",
        "**Tendon path.** The tendon enters at the block's rear socket, runs through a channel in the block, the first link and the fingertip link, and ends in a figure-8 knot in a cone-shaped pocket on the back of the fingertip, with a drop of glue.",
        "**Return cords.** Each joint has its own elastic cord. A cord lies in a groove (a lane) on the back of the link and is pinched under a small countersunk M2 screw (a screw with a cone-shaped head that sits flush). "
        "Loosening the screw, pulling the cord tighter and re-tightening sets how hard the cord pulls (its pre-tension). "
        "The middle-joint cord has to be about 3 to 7 times stiffer than the knuckle cord so the finger closes knuckle first and the middle joint follows slowly (about 11 degrees of middle joint when the knuckle reaches 80 degrees). "
        "That blend is what the thumb's pinch needs (D-033; research/calcs/return_cords.py).",
        "**Print.** Both links print on their backs, exactly as exported, with no supports (heel stops, which are the backs of the tongues resting on the slot walls so a joint cannot bend backwards, flat-topped teardrop holes and 45-degree chamfers do the job). "
        "The pin holes are drilled round afterwards. Mass: first link 5.5 g, fingertip link 8.7 g if solid; the printed hand is lighter because the infill (how full of plastic the inside of a print is) is partial (E).",
        "**Checks done in CAD:** zero overlap from 0 to 90 degrees at both joints; every wall at least 1.6 mm (the smallest is 2.0 mm round the distal clamp); the stress where the sheath presses on its seat is 4.2 MPa at the 40 N burst. MPa (megapascals) is force per area; 5 MPa is the limit the team allows for a steady load in printed plastic.",
    ])
    fig(doc, "cad/finger_v2/renders/back_links_lanes.png", "The two finger links from the back, showing the cord lanes and the small clamp screws.", w=4.2)
    unsure_box(doc, "Not verified: the M2 pilot and countersunk seat sizes are DEFAULT until the coupon (T1, rows F and G). Whether a countersunk head grips elastic cord without slipping or cutting it is a bench question. "
                    "The cord stiffness (C1, U18) and the finger's real closing path (U15, U20) are unknown until the Stage 1 rig runs. The fingertip sensor's wire route along the finger is not designed yet.")

    heading(doc, "2.3  Knuckle blocks", 2)
    para(doc, "Each finger hangs on its own small block (cad/knuckle_block_v1), because four hinge forks in one part would make the middle pins impossible to insert (design rule 27). "
              "A block is 19.2 mm wide and reaches 28 mm behind the knuckle pin. It has: the hinge fork with its Ø3 dowel; the tendon channel that ends in a socket where the PTFE sheath rests; "
              "a groove and a countersunk M3 screw that anchor the knuckle's return cord; a wire port for the fingertip sensor; and two M3 heat-set inserts "
              "(small threaded brass sleeves pushed into hot plastic with a soldering iron) that take the two screws holding the block down onto a shelf of the palm frame. "
              "A finger and its block swap as one unit.")
    bullets(doc, [
        "There are four in the hand and one on the Stage 1 rig. The **index block** is a variant: it loses the insert next to the thumb (the thumb swings through that space) and takes an M2 x 6 screw on the thumb side instead. "
        "The worst-case holding check (a 20 N knock sideways) gives 77 N on the M3 and 46 N on the M2, against limits of 100 N and 60 N.",
        "Prints on its back with no supports. About 6 to 9 g each in PETG depending on the infill (E).",
        "The sheath pushes on the socket floor with 4.2 MPa at the 40 N burst (1.1 MPa when holding), under the 5 MPa sustained limit. The push runs along the layers, the strong direction.",
    ])
    fig(doc, "cad/knuckle_block_v1/renders/block_iso.png", "A knuckle block: hinge fork at the front, tendon socket at the rear, cord groove and anchor screw on the back.", w=3.4)

    heading(doc, "2.4  Palm frame", 2)
    para(doc, "The palm is one printed frame (cad/palm_frame_v1, 69.6 g). At the wrist it is the same size as the forearm (62.5 x 43.3 mm) and it tapers into a 26 mm thick palm. It has five jobs:")
    numbered_items = [
        "It bolts to the forearm with four M3 screws and two dowels (section 4).",
        "It carries the four knuckle blocks on shelves at its front edge.",
        "It holds the thumb's base (the thenar module) in a cradle on the thumb side. Two M3 x 10 screws through two small ears hold the module, and it lifts out sideways without taking the hand apart.",
        "Five curved tunnels (arc, straight, arc, at a radius of 25 mm) guide the five sheaths from the wrist to the four blocks and the thumb. Each sheath end rests against a stop, so the tube takes the push and the tendon the pull, like a bicycle brake cable.",
        "A wire channel (the gallery) carries the sensor wires from a slot at the wrist to each block and the thumb base: 12 wires in all (5 pads plus a common, the thumb's 3-wire Hall sensor, 3 spares). The wires end in a 12-pin JST-PH plug.",
    ]
    for i, t in enumerate(numbered_items, 1):
        para(doc, f"{i}. {t}", size=10.5)
    bullets(doc, [
        "**Printing.** The frame prints standing on its wrist face with no supports. Its tunnel walls are at least 1.6 mm everywhere except one accepted patch (the index tunnel is 0.99 to 1.05 mm from the thumb's hub clearance).",
        "**Hardware.** 13 M3 heat-set inserts per hand: 7 for the block screws (the index block has one), 2 for the thumb mount and 4 for the wrist screws (counted in the Part Breakdown).",
        "**Checks, all with the real parts:** fingers 0 to 90 degrees, 0 mm3 of overlap; the thumb at both stops, plus or minus 2 degrees and through its swing, 0 mm3; a 25 mm removal path for the thumb module, 0 mm3; all seven screw-driver lines are clear.",
        "**How it looks:** one thumb ear stands about 5 mm above the back of the hand and the thumb base is about 12 mm longer toward the wrist. Ahaan accepted this for V1 (Q19) and will judge it again on the printed part.",
    ])
    fig(doc, "cad/palm_frame_v1/renders/frame_palm_side.png", "The palm frame from the palm side: shelves for the blocks, the thumb cradle, and the sheath tunnels.", w=4.2)
    unsure_box(doc, "Not verified (U23, U24): heat-set inserts in horizontal teardrop holes (the thumb mount's two inserts); the index block's M2 thread formed in PETG and its short, high bearing stress in a sideways knock (about 47 MPa against about 50 MPa yield); "
                    "and the wire gallery, which is a reservation until the real fingertip sensor's tail size is known.")

    heading(doc, "2.5  Thumb", 2)
    para(doc, "The thumb swings between two positions on a short axle, lateral (lying beside the index, for a key grip) and opposed (facing the fingertips, for pinch and tripod), and bends at two joints. "
              "One tendon bends both joints. The sound hand sets the position, like a finger setting a dial. A position sensor tells the electronics which stop it is on (D-015, D-030, D-034).")
    bullets(doc, [
        "**Thenar module** (the thumb's base): two printed halves that close round the swinging part like a clam shell. Each half has an ear for an M3 x 10 screw into the frame. "
        "Inside, the tendon runs over a 683ZZ ball bearing (3 x 7 x 3 mm) onto the swing axis, so swinging does not change the tendon's length.",
        "**Carrier:** the part the thumb hangs on. It turns on a short shaft held in by a partial ring trapped in a groove. Two printed pieces, joined with epoxy and two Ø2 pegs.",
        "**Free pulley on the knuckle pin:** the tendon winds on a printed PC pulley (7.5 mm radius, the same lever as a finger) so it never slides on plastic.",
        "**Click-stops:** hard stops at both ends of the swing. The lateral stop is printed. The opposed stop is an M3 set screw (a headless screw), about 4.9 degrees per turn, locked with a nut, so the angle can be dialled in. "
        "An M4 ball plunger with a strong spring (12 to 22 N) clicks into a notch at each stop and holds the thumb against it. "
        "A magnet in the carrier and an A3144 Hall switch (a sensor that switches on when a magnet is near) in the module report the position. A Ø2 lock pin fixes the thumb in opposition for the first build.",
        "**Tip joint rest stop:** an M2 set screw, about 1.8 degrees per turn, sets where the tip joint rests.",
        "**Checks:** all motion 0 mm3 (both stops, opposed plus or minus 2 degrees, knuckle -2 to 60 degrees, tip 0 to 80 degrees, the whole swing); tendon arm 7.50 mm; tendon travel 7.9 mm (knuckle) plus 9.8 mm (tip) = 17.7 mm. "
        "The plunger is estimated to hold 63 to 115 N-mm against the 51 N-mm that a pinch needs. Module mass about 16.7 g with its links.",
        "**A note on angles.** The swing between the two stops is 125.3 degrees (`THUMB_DETENT_SWING`), measured about the tilted swing axis. "
        "It is not directly comparable with an older rough figure of about 65 degrees for opposition, which was measured another way.".replace("`", ""),
    ])
    fig(doc, "cad/thumb_v1/renders/frame_opposed.png", "The thumb in its module, in the palm frame, at the opposed stop.", w=4.2)
    unsure_box(doc, "The margin for the thumb to reach the fingertips is +0.010 mm in the CAD model, far inside the model's own error (U13). The printed thumb rig decides the opposed angle; if no carrier pinches, the fallback is a fixed opposed thumb. "
                    "Also unverified: the plunger holding the thumb in opposition (U16), the A3144 and magnet sizes and the Hall element's place in its package (U21), M4 threads in PETG, and the glued carrier joint under grip loads (U22).")


# ------------------------------------------------------------------ 3 tendons
def sec3(doc):
    sec(doc, 3, "Tendons, sheaths and couplers",
        "Each digit is pulled by one braided tendon. It leaves a motor spool, joins the finger's tendon at a small coupler in the forearm, goes through a hole in the wrist wall, "
        "runs in a thin PTFE tube through the palm and ends at the fingertip. The coupler lets the hand come off the forearm without cutting anything. "
        "Tendons stretch and slowly lengthen (creep). The motors take that up automatically at start-up, within a small spare length. When the spare is used up, a new tendon is fitted.")
    heading(doc, "3.1  The route, end to end", 2)
    table(doc, ["Stage", "What it is", "Key numbers"],
          [("Drive end", "Tendon wound on the motor's spool (Ø11 flanges, 3.0 or 3.5 mm radius). It is anchored through a Ø1.2 mm cross-hole in the spool core with a knot and at least 3 wraps before loading, and ends in a knotted loop at the coupler.", "knot at most 2 mm long (`DRIVE_LOOP_KNOT`, DEFAULT)".replace("`", "")),
           ("Coupler", "A 4 x 5 x 4.82 mm printed clevis (a U-shaped holder, PC) with a steel Ø2 pin through the finger's crimped loop and the drive's knotted loop. Thumb, middle, ring and little have a pull tab on the pin (Ø2 x 6, pull it 3 mm to free both loops); index has a plain flush Ø2 x 4 pin that a 1.5 mm hex key pushes out 3 mm.", "stack 12 mm: crimp 5 + body 5 + knot 2"),
           ("Wrist wall (bulkhead)", "Five Ø2.2 mm holes. Each hand sheath stops against the bulkhead's front face round its hole. The finger tendon's crimped loop (a loop folded back inside a small metal tube) passes back through the hole when the hand comes off.", "crimp sleeve ID 1.0 / OD 1.6 / 5 long (DEFAULT, T0)"),
           ("Sheath", "2 x 4 mm PTFE tube (inside 2 mm, outside 4 mm) from the bulkhead through the frame's tunnels to a socket in each knuckle block. The thumb sheath ends in the frame, followed by 12 mm of free tendon to the thumb's bearing.", "smallest bend radius 25 mm (assumed, U14)"),
           ("In the finger", "Block channel, first link, fingertip link; 1 x 2 mm PTFE liner stubs at the joints.", "tendon hole = tendon dia + 0.6 mm (DEFAULT, T1)"),
           ("Fingertip", "Figure-8 knot in a cone pocket, with a drop of glue.", "")],
          widths_in=[1.2, 4.0, 1.5], font_size=8.5)
    heading(doc, "3.2  Loads and travel", 2)
    bullets(doc, [
        f"**Travel:** a finger needs {P.TENDON_TRAVEL} mm of tendon for a full close (DERIVED from the CAD; 20.4 mm with constant-radius guides). The thumb needs 17.7 mm.",
        f"**Pull:** the design burst is {P.TENDON_PULL_PEAK:.0f} N at the spool ({P.TENDON_PULL_FINGER:.0f} N at the finger after path losses), both PROVISIONAL. "
        "On the holding current the pull is about 13 N (gearing A) or 18 N (gearing B).",
        "**Path efficiency** from the motor to the first joint is calculated at about 85 to 95 % for the fingers and 75 to 86 % for the thumb (E). T4 measures the real number.",
        "**Friction:** the braid on printed plastic has no published coefficient (0.05 to 0.3 assumed, U6). That is why every sliding bend has a liner or a steel pin.",
    ])
    heading(doc, "3.3  Tension, creep and renewing a tendon (D-032)", 2)
    para(doc, "There are no barrel adjusters (the threaded sleeves on a bicycle brake cable). A sheath lying in fixed tunnels can only slide along its own path, so moving its end stop cannot change the tendon's tension. "
              "Instead, each finger tendon is crimped at an \"open\" mark with the finger straight and a 0.5 mm spacer at the coupler. The bay then has:")
    table(doc, ["Item", "Length"],
          [("Bay length from the bulkhead to the comb (the motor frame's front plate)", "47 - 5 = 42 mm"),
           ("Rigid coupler stack (finger crimp + body + drive knot)", f"{P.COUPLER_STACK:.0f} mm"),
           ("Travel a finger needs", f"{P.TENDON_TRAVEL} mm"),
           ("Spare travel (`COUPLER_MARGIN`)".replace("`", ""), f"{P.COUPLER_MARGIN} mm; about 3.7 mm after the estimated 0.8 mm braid stretch (U17)"),
           ("Creep warning / limit in the program", f"{CV('CREEP_WARN_MM')} / {CV('CREEP_LIMIT_MM')} (after stretch and the 0.5 mm open stop)")],
          widths_in=[4.4, 2.3], font_size=9)
    bullets(doc, [
        "**Homing** (the start-up routine that finds each digit's closed and open positions) takes up creep within the spare travel.",
        "**When the spare runs out, fit a new tendon** crimped at the open mark. Cutting off the old loop and crimping again does not work: a crimped loop uses about 10 mm of tendon, far more than the few millimetres of creep. "
        "If renewals turn out to be frequent on the bench, an adjustable fingertip anchor (an M2 wrap-and-clamp) is the planned fix.",
        "**Taking the hand off** needs no cutting. First park index at about 7 mm of tendon travel (see section 3.4), then take the bay lid off (2 screws and the switch lead), free each coupler (section 3.4), unplug the 12-pin connector and remove the four wrist screws. The hand comes away with its sheaths and tendons.",
    ])
    fig(doc, "cad/coupler_v2/renders/coupler_home_and_pulled.png", "A tabbed coupler with its steel pin and both tendon loops: home (left) and pulled 3 mm so both loops are free (right).", w=4.6)
    unsure_box(doc, "Not verified: the real crimp sleeve size and whether a crimped loop holds 40 N (U19, T0 and the rig); whether the drive's knotted loop slips in PE braid at 40 N; "
                    "the braid stretch at 40 N (U17); the spool anchor's strength (T5); how much a 2 x 4 sheath drags when bent to 25 mm (U14, T4); and the coupler's 1.3 mm side walls, which are under the 1.6 mm wall rule because its width is fixed by the bay. "
                    "The coupler body carries almost no load: both loops pull the pin with equal force in opposite directions.")
    heading(doc, "3.4  The coupler's release: how a finger is freed by hand (D-038)", 2)
    para(doc, "If power is lost while the hand grips and the drives do not let go (test T3), the user can free every finger by hand. The five couplers sit side by side in the wrist bay. "
              "Each has a steel pin that both tendon loops hang on. Pulling or pushing that pin 3 mm sideways takes the pin's tip out of the slot, so both loops come free and the finger's return cords open it.", size=10.5)
    table(doc, ["Digit", "Pin", "How it is freed", "Why"],
          [("Thumb, middle, ring, little", "Steel Ø2 x 6, glued into a printed PC pull tab with a Ø4.5 ring", "Hook the ring with a fingernail, a pen tip or a bent paper clip and pull it 3 mm along the pin. The pin stays held in the coupler's near wall.", "The tab lies flat in the plane of the pin, within the body's height, so it costs no room across the bay. Each coupler is fitted at its own roll (its turn about its tendon line) so that the tabs miss each other and the bay's other parts."),
           ("Index", "Plain steel Ø2 x 4, flush with both faces, no tab", "Push the pin 3 mm toward the little finger with a 1.5 mm hex key from the thumb side. The pin stays in the coupler.", "Index's tab would run 1.8 mm into the lid's thumb-side screw tab. The lid keeps its 2 screws, so index has no tab.")],
          widths_in=[1.2, 1.5, 2.3, 1.7], font_size=8.5)
    bullets(doc, [
        "**Order:** index, ring, middle, little, thumb (`COUPLER_RELEASE_ORDER`). Index goes first because its key path does not depend on the other couplers, and left in place it would block middle's ring at 9 of 51 positions. Each coupler is then lifted out.".replace("`", ""),
        "**Steps:** take out the lid's 2 screws (2.0 mm hex key), unplug the switch lead, lift the lid off, free the couplers in order, lift each one out. Afterwards put the loops back, push the pins home, fit the lid and run homing.",
        "**Index's key reaches its pin only from 5 mm of index travel on.** At the open stop the pin lines up with the lid screw's insert and the key's short leg cannot get in. For a planned hand removal, park index at about 7 mm of travel first: with the hand powered, send the arm command and then goto for index at 0.27 (7 of 25.5 mm, an existing command, so no firmware change). In an emergency a gripping index is normally closed further than 5 mm; if it is within 5 mm of open, that finger is nearly open anyway, so free the other four.",
        "**Pull force (estimate, unverified):** each loop wraps the pin about 180 degrees, so the friction along the pin is about pi x mu x T for the two loops (T the tendon tension, mu about 0.1 to 0.2). At 10 to 40 N that is 4 to 36 N plus the near wall's snug grip. A fingernail manages perhaps 5 to 10 N, so it may be hard at a hard grip. Easing the tension first (push the finger a little further closed by hand) or a polished pin with dry PTFE lube helps. Bench test K2 measures it (U29); it also measures index's push (U31).",
        "**Roll:** the two tendons pull along one line through the pin's centre, so tension gives no stiffness against the coupler turning about that line. Only the braid's twist holds it. The layout keeps its clearances for the design roll plus or minus 10 degrees and has 20 to 25 degrees of room at its tightest. The rig tests roll first, before any roll guides are designed (U30).",
        "**Checks (CAD, real shapes, every pair of positions on a 17 x 17 grid):** coupler to coupler at least 0.68 mm at rest and 0.94 mm while one is pulled; to fixed parts at least 1.12 mm at rest (index's key push has 0.65 mm to the connector board); index 4.50 mm from the lid's thumb-side screw tab; access from the open top (lid off) to the four rings at 199 of 204 positions, the 5 failures being the ring and thumb within 3.2 mm of their open stops, where those fingers are nearly open anyway.",
        "**Spare travel:** the comb-side rings of middle, ring and little come 1.4 to 2.6 mm from the comb at full close, so their spare travel falls from 4.0 mm to 1.4 to 2.6 mm unless the future comb plate gets a shallow pocket behind each tab.",
    ])
    unsure_box(doc, "Not verified: the pull and push forces (K2); roll (U30); every fit (the near wall's snug Ø2.0 hole, the far wall's running Ø2.2 hole, the tab's Ø2.0 bore, index's two Ø2.0 walls are DEFAULT until coupon rows F and G); the 1.5 mm key's leg lengths (45 and 14 mm, from memory) and whether a hand can aim it by feel; the harness size used in the clearance checks (a DEFAULT envelope). "
                    "The release works only if the drives let a finger open once its pin is out: that is the return cords' job, and test T3 shows whether the drives hold without power.")


# ------------------------------------------------------------------ 4 wrist
def sec4(doc):
    sec(doc, 4, "The wrist joint",
        "The wrist is fixed: the hand is bolted to the forearm. Four screws and two dowels hold it, five small holes let the tendons through, and a slot lets the hand's plug pass through. "
        "It was designed to come apart: undo four screws, unhook five pins, unplug one connector. The forearm's wrist end (the collar) is the only forearm part that touches the real hand, so it is designed and checked against the real palm frame now.")
    heading(doc, "4.1  The joint, part by part", 2)
    table(doc, ["Item", "What it is", "Status"],
          [("Joint face", f"The hand's wrist face (62.5 x 43.3 mm) meets the collar's 5 mm bulkhead (the end wall). Both wrist faces carry the same 0.4 mm first-layer chamfer round their outer edge, and the two outlines meet within 0.02 mm in CAD.", "DERIVED"),
           ("Screws", "4 x M3 x 10 socket-head screws with Ø7 washers, from the bay through the bulkhead into the hand's M3 heat-set inserts (4.5 mm of thread engagement). A hex key swings 99 degrees at the worst screw (60 needed).", "PROVISIONAL"),
           ("Dowels", "2 x Ø3 x 10 steel dowels at x = plus and minus 10, z = -16, pressed 6 mm into the hand and sliding 4 mm into the collar. They locate the hand.", "PROVISIONAL"),
           ("Tendon holes", f"Five Ø{P.BULKHEAD_TENDON_HOLE_D} mm holes on the straight lines from the motor frame's comb to the wrist, so the tendon does not bend at the wall. Each sheath end sits wholly on solid face.", "PROVISIONAL"),
           ("Harness opening", "A 27.5 x 6 mm slot so the hand's 12-pin JST-PH plug (about 25.9 x 4.5 mm, DEFAULT) passes through when the hand comes off. The hand's face covers the rest of it.", "DEFAULT until the plug is calipered (U25)"),
           ("Hand connector", "A 12-pin PH header on a small board standing across the bay at y = -16.5, just behind the opening. The plug mates with no clips; there are 4 mm of room in front to pull it off.", "DEFAULT"),
           ("Joint load", "Forearm horizontal, a 0.5 kg object at the fingertips (150 mm) plus the hand: 0.89 N-m, about 15 N on each upper M3 screw (insert pull-out is over 1,000 N). The frame at the end of the taper sees 0.29 MPa. The sheath end sees 4.56 MPa at the 40 N burst.", "E")],
          widths_in=[1.2, 4.2, 1.3], font_size=8.5)
    fig(doc, "cad/forearm_wrist_v1/renders/hand_frame_on_collar_lid_on.png", "The real hand frame on the forearm's collar, with the bay lid on.", w=4.4)
    unsure_box(doc, "Not verified: heat-set inserts in teardrop holes (U23); countersunk M3 screws into those inserts through the 1 mm padded walls (U28); the connector's real sizes and the 4 mm unplug room (U25). "
                    "No wrist rotation exists, so a later version that adds one would redesign this joint and the harness.")


# ------------------------------------------------------------------ 5 forearm
def sec5(doc):
    sec(doc, 5, "The forearm layout and the parts built so far",
        "The forearm is a 230 mm printed shell shaped like a human forearm. From the wrist back it holds: a service bay (couplers and the hand's connector), the five motor drives side by side, "
        "the two battery cells, and the circuit boards, ending in a cap that bolts to a stand. "
        "Two parts of it are fully designed and checked now: the wrist end (a collar and a lid) and the battery cradle. "
        "The rest (the main tray, covers, hatch, motor frame, firewall, end cap) is a layout with simple blocks, because it waits on measuring the real motors (T0) and the forearm's thickness (Q14).")
    heading(doc, "5.1  Envelope and stand", 2)
    bullets(doc, [
        f"**Length {P.FOREARM_LENGTH:.0f} mm** from the wrist plane to the stand face. Outer sections (width x thickness, mm): 62.5 x 43.3 at the wrist, 70.1 x 51.8 at y = -45, 71.7 x 57.4 at y = -115, 78.2 x 66.5 at the stand end (PROVISIONAL; the last two thicknesses are assumed, Q14).",
        "**The drive bay is 4 mm wider and 3 mm thicker than a human forearm** at y = -45 (the team allowed up to 10 mm), fading to human size at the wrist and at y = -115. The wrist stays at its measured 62.5 mm.",
        "**Stand.** V1 bolts to a stand at the elbow end (D-005): an aluminium plate, machined by the shop teacher from a Fusion model and a dimensioned drawing (60 x 50 mm, 6061, thickness DEFAULT 6.35 mm until the stock is calipered, Q13), "
        "takes four M4 screws on a 30 mm square into inserts in the end cap and has a 1/4-20 UNC tapped hole for a tripod head. The plate is its own part (cad/stand_plate_v1): a 60 x 50 mm rectangle with 4 mm corner radii, the M4 holes countersunk on the tripod face so that face stays flat, and the tapped hole through the centre. Its model, a DXF and a dimensioned drawing are ready for the shop teacher; the stock thickness (Q13) and the end cap's insert positions are still unverified. The first stand pose is hand pointing up.",
    ])
    heading(doc, "5.2  Layout B, zone by zone", 2)
    table(doc, ["Zone", "y (mm)", "What is there", "State"],
          [("Wrist bulkhead", "0 to -5", "Forearm half of the wrist joint (section 4), printed as part of the collar.", "Built (collar)"),
           ("Wrist service bay", "-5 to -47", "Five couplers, each sliding over 37.5 mm; the hand connector on its small board; in the lid, the mode switch and LED at y = -28.", "Built (collar + lid)"),
           ("Drive cartridge", "-47 to -96", "Front comb plate; five drives 15 mm apart: three on the back side (index, ring, little), two on the palm side (thumb, middle); a 12 mm tendon lane between; rear plate.", "Layout only (PC frame)"),
           ("Firewall", "-97 to -100", "A wall with a wiring slot that joins the two cover halves.", "Layout only"),
           ("Battery", "-102 to -180", "Two 18650 cells side by side in the cradle on the back side, under a screw-down hatch with foam.", "Cradle built; hatch layout only"),
           ("Boards", "-102 to -210", "Power board (-102 to -140) and logic board (-142 to -210) on the palm side, under the battery.", "Layout only"),
           ("Power corner", "-182 to -214", "BMS (the cell protection board), fuse, soft-power module; the power button on top at y = -206; a USB-C socket (little-finger side) and the 8-pin GX12 cuff connector (thumb side) at y = -206.", "Layout only"),
           ("End cap", "-218 to -230", "Stand mount: 4 x M4 heat-set inserts on a 30 mm square, plus 1/4-20 fallback inserts.", "Layout only")],
          widths_in=[1.2, 0.8, 3.6, 1.1], font_size=8.5)
    fig(doc, "cad/forearm_layout_v0/renders/layout_iso_open.png", "The forearm layout with the covers off, seen from the elbow end. The wrist end is at the front.", w=4.6)
    para(doc, "**Why this layout (D-027).** It is the only one of three that fits five 59 mm drives with their plugs and keeps the tendons serviceable. It scored 126 against 104 and 109, and no weight change flips the winner. "
              "The alternatives were drives at the wrist (they do not fit and bulge where a wrist is slimmest) and drives lying lengthwise (longer tendon runs, harder to service). "
              "In the layout model every part clears the shell by at least 1.4 mm in the design envelope, and no two parts overlap. In a purely human-sized envelope the drive bay does not fit.", size=10.5)
    heading(doc, "5.3  Built: the wrist end (collar and lid), D-036", 2)
    bullets(doc, [
        "**Collar** (PETG, printed standing on its wrist face, no supports): the 5 mm bulkhead plus the service bay's floor and side walls up to the shell's split line (z = 2), from y = 0 to -47. One smooth ruled loft shapes the outside from the wrist outline to the 70.15 x 51.96 mm section at y = -47.",
        "**Lid:** the bay's top half-shell, held by 2 x M3 x 8 countersunk screws through its sides into inserts in tabs on the bulkhead. It carries the mode switch and a bicolour LED on a small board with a 4-pin plug (signal, red, green, ground), so the lid comes off. The lid has screws, not a hinge, on purpose (section 13.2): taking it off is the first step of the mechanical release (section 3.4).",
        "**Joint to the future tray:** 4 x M3 x 8 countersunk screws go sideways through the collar's side walls into inserts in two tongues of the tray that reach forward to y = -32. Every countersunk screw has a 1 mm inner pad so at least 1.6 mm of wall is left under the cone.",
        "**Checks:** every wall at least 1.6 mm; the real couplers (body, pin and tab) at open, mid and full travel and at the design roll plus or minus 10 degrees clear the collar and the lid; the plug has 0.75 mm of room all round; collar and lid together weigh 40.9 g (E, with fill factors).",
    ])
    fig(doc, "cad/forearm_wrist_v1/renders/lid_off_real_couplers.png", "The wrist bay with the lid off, seen from behind and above: couplers (green) at the open stop, and stand-ins (red) for the connector board and the harness.", w=4.6)
    heading(doc, "5.4  Built: the battery cradle (D-037)", 2)
    para(doc, "The cradle is described with the battery in section 7.3. It is a single PETG part, 42.8 x 78 x 20.6 mm, about 26.5 g, that fits the layout's shell with 1.86 mm to spare. "
              "Two M3 x 8 screws through diagonal tabs go into insert bosses on the future tray.")
    heading(doc, "5.5  Not designed yet, and what it must match", 2)
    lay = PB.LAYOUT_G
    table(doc, ["Part", "Layout mass (E)", "What it must match"],
          [("Palm-side tray", f"{lay['tray']} g", "Starts at the collar's y = -47 section; two tongues reaching to y = -32 carrying 4 inserts at `COLLAR_JOINT_SCREWS`; 2 boss inserts at `CRADLE_SCREWS` with tops at z 3.23; at least 1.2 mm of room under the cradle for its wires.".replace("`", "")),
           ("Front cover (drive cover)", f"{lay['front']} g", "Its front edge butts onto the lid's back edge at y = -47; vent slots over the motor cans."),
           ("Rear cover", f"{lay['rear']} g", "Power button, USB-C socket and the 8-pin cuff connector at y = -206."),
           ("Battery hatch", f"{lay['hatch']} g", "Screw-down; 1.5 mm foam (`CRADLE_FOAM`) presses the cells down.".replace("`", "")),
           ("Firewall", f"{lay['firewall']} g", "Joins the cover halves; has a wiring slot."),
           ("Drive cartridge (PC)", f"{lay['cartridge']} g", "Waits on the calipered motors (T0). Aluminium face and bearing plates may follow once the layout is proven."),
           ("End cap", f"{lay['endcap']} g", "4 x M4 inserts on a 30 mm square, and 1/4-20 fallback inserts, for the stand plate."),
           ]
          , widths_in=[1.5, 1.0, 4.2], font_size=8.5)
    para(doc, "Do not add these layout masses to the built masses in section 12: the layout's tray and front cover include the first 47 mm, which the real collar and lid replace.", size=10, italic=True)
    unsure_box(doc, "Not known: the motors' real size and whether their encoder plug points backward (if it does, each drive grows about 6 mm, T0); the forearm's thickness halfway and near the elbow (Q14); the vent slots' heat effect (T11); "
                    "the stand plate's stock thickness (Q13). A sealed battery hatch is not specified anywhere: the drive bay is vented, and the repository says nothing about sealing the battery.")


# ------------------------------------------------------------------ 6 actuators
def sec6(doc):
    sec(doc, 6, "Actuators and drives",
        "Each digit has its own small motor in the forearm. The motor turns a spool that winds the tendon. A sensor on the motor (an encoder) counts how far it has turned, so the program knows where the digit is. "
        "The team bought no motor yet: the motor sizes in the design are typical values from seller listings, so the drive block and the forearm layout are provisional until the real motors are measured.")
    heading(doc, "6.1  The motor and its gearing", 2)
    bullets(doc, [
        "**Motor (D-012):** a generic 6 V N20 metal-gear motor with a Hall encoder (a magnetic sensor that gives pulses as the shaft turns), one per digit, 12 x 10 mm in section, about 32 mm long (motor 15, gearbox 9, encoder 8) and about 15 g; a whole drive with its spool and bearing is about 59 mm long (all DEFAULT, T0). "
        "It was chosen because it is the cheapest, smallest and has the most precedent in open-source hands. The Pololu HPCB motor is the upgrade for any digit that falls short.",
        "**Two gearings are bought, 5 of each, and Stage 1 picks one:** option A, about 1:150 (about 100 rpm, 2.0 kg-cm of stall torque, spool radius 3.0 mm) and option B, about 1:250 (about 60 rpm, 3.2 kg-cm, spool radius 3.5 mm). "
        "These are listing figures, plus or minus 30 % (U9). T2 measures each unit.",
        "**Tendon pull at the spool (calculated, E).** Stall means the motor is driven but cannot turn. option A stall 52.3 N, burst 31.4 N, holding 13.1 N; option B stall 72.8 N, burst 42.0 N, holding 18.2 N. The design burst is 40 N, taken from option B. "
        "The burst is limited to 60 % of stall and 1.5 kg-cm at the gears. The holding value is 25 % of stall.",
        "**Speed:** about 0.92 s for a full close at 7.4 V and 1.16 s at 6 V (option B). Closing at 7.4 V would be faster but wears the brushes faster; the choice is open (Q11, decided by T5).",
        "**Counting:** an encoder gives 7 pulses per motor turn, 28 counts counting both edges of both channels. Option A gives about 4.5 micrometres of tendon per count and about 5,700 counts for a full close. Option B gives about 3.1 micrometres and about 8,100 counts. The real ratio is measured in T2.",
    ])
    heading(doc, "6.2  The drive: spool, bearing and frame", 2)
    bullets(doc, [
        "**Spool (cad/drive_v0):** printed in PC, flanges Ø11 with a 45-degree cone so it prints upright with no supports. The tendon presses on the core at 8 to 31 MPa next to a warm gearbox, and PC is the only common filament that barely creeps there (D-025).",
        "**The motor shaft carries no tendon load** (design rule 13). A Ø3 steel stub axle pressed into the spool's outer end turns in a 683ZZ bearing in the frame. The motor shaft only gives torque. The D-shaped bore presses on the 3 mm shaft; its fit is set by the coupon.",
        f"**Five drives lie across the forearm** in one removable frame, {P.DRIVE_PITCH:.0f} mm apart along the arm: three on the back side (index, ring, little) and two on the palm side (thumb, middle), with a 12 mm tendon lane between them. "
        "The thumb and index, the pinch pair, take the front drives and the straightest tendon paths. The frame is PC first; aluminium face and bearing plates follow once the motors are measured.",
        "**Stage 1 test block (cad/drive_v0):** one motor and spool on a printed block with four base screw holes and a hanging slot, used on the Stage 1 rig (cad/stage1_rig_v0) for T2 to T5. It waits for calipered motors before printing.",
    ])
    table(doc, ["Drive", "Digit", "Axis y, z (mm)", "Tendon crosses the wrist at x, z (mm)"],
          [("D1", "index", "-56.5, +11", "-16.0, +8.0"), ("P1", "thumb", "-56.5, -11", "-13.85, -7.5"),
           ("P2", "middle", "-71.5, -11", "-5.0, +6.0"), ("D2", "ring", "-71.5, +11", "+8.0, -4.0"), ("D3", "little", "-86.5, +11", "+16.0, -10.0")],
          widths_in=[0.8, 1.0, 1.9, 3.0], font_size=9)
    heading(doc, "6.3  Force without current sensing, and holding", 2)
    para(doc, "The cheap DRV8833 motor-driver boards have no useful current output. The program works out grip force from the duty (the fraction of time the driver is on) at stall: "
              "when a finger has stopped against an object, the motor's back-voltage is zero, so current = duty x battery voltage / winding resistance. "
              f"The winding resistance is {CV('R_WINDING_OHM')} and the stall current {CV('STALL_CURRENT_A')} (both listing values, measured in T2). The accuracy is about plus or minus 20 % as the winding warms (U10). "
              "The fingertip pads close the loop in Fine mode. One INA226 chip measures the total current and the battery voltage.")
    bullets(doc, [
        f"**Current limits (starting values):** grip {CV('GRIP_I_GENERAL_A')} (cap 0.40 A) for at most {CV('GRIP_BOOST_S')}, then hold {CV('HOLD_I_GENERAL_A')}; Fine mode grip {CV('GRIP_I_FINE_A')}. Total current budget {CV('I_TOTAL_MAX_A')}, hard stop {CV('I_TOTAL_HARD_A')}, fuse 7.5 A.",
        "**Holding is not self-locking.** A generic N20 gearbox may back-drive (the load turning the motor backwards). T3 measures it: a 35 N hanging weight, power off, then motor shorted, 60 s, creep at most 0.5 mm of tendon. "
        "Until then the holding method (current or brake) is undecided, and a sustained pinch on 25 % current alone gives only 1.9 to 2.5 N against the 3 N target.",
        "**Gearbox strength:** no published limit exists for generic N20 gearboxes. 1.5 kg-cm is an assumption (U9) and the firmware keeps below it. Two spares are stepped to failure on the bench.",
        "**Upgrade paths, each gated by a test:** the DRV8876 driver (adjustable hardware current limit and a current signal, about $49 for five) if T5 shows force cannot be held within 25 % of target; the Pololu HPCB motor for any digit that falls short; a worm-gear motor was judged 2 to 3 times slower and not adopted.",
    ])
    unsure_box(doc, "Not verified: every motor figure (size, speed, stall, ratio, gear strength, the encoder working at 3.3 V, the plug type) is a listing value until T0 and T2. The tendon anchor on the spool and the drive loop's knot are untested (T5). "
                    "Brush wear is a stated risk of the cheap motor. The motor-area temperature (45 degrees C firmware limit until T11) is untested.")


# ------------------------------------------------------------------ 7 electronics and power
def sec7(doc):
    sec(doc, 7, "Electronics, power and the battery",
        "A small microcontroller board (an ESP32-S3) is the brain. One small driver board per motor switches the motor power. Two rechargeable 18650 cells (the size used in many torches) in series power everything, "
        "through a protection board, a fuse and a push-button power switch that the brain can also turn off. Two small converters make 5 V and a clean 3.3 V for the sensors. "
        "The cells come out of the forearm and are charged in an outside charger.")
    heading(doc, "7.1  The boards", 2)
    table(doc, ["Part", "What it does", "Status"],
          [("ESP32-S3-DevKitC-1 clone, N8R2 or N8 (one spare)", "The brain: 240 MHz, two cores, 4 hardware pulse counters (the fifth encoder by interrupt), 10 analog inputs that work with the radio on, native USB, Bluetooth Low Energy for wireless logging. "
            "Buy the N8R2 or N8 variant, not N16R8, which loses GPIO 35 to 37. Its ADC (the part that reads a voltage) ends near 2.9 V, so sensor outputs are kept under 2.8 V. All 3.3 V logic.", "chosen (D-018); variant on arrival"),
           ("5 x DRV8833 boards (7 bought)", "One motor driver per motor, both bridges in parallel, 20 kHz PWM (fast on-off switching that sets the average voltage), no current sensing. A 470 microfarad capacitor on the motor supply and 100 nF across each motor; motor leads twisted.", "chosen; DRV8876 is the upgrade (T5)"),
           ("INA226", "Reads total motor current (0.1 ohm shunt, address 0x40) and battery voltage over I2C (a two-wire link between chips).", "chosen"),
           ("CD74HC4067 mux (multiplexer)", "A 16-channel selector that lets one analog pin read the fingertip pads, the battery voltage, temperatures, the rails and the thumb Hall switch in turn.", "chosen; channels in section 9"),
           ("MP1584 buck module (2 bought)", "Makes 5.0 V for the ESP32's 5 V pin, the vibration motor and the 3.3 V regulator; trimmer set with a meter and glued. Load at most about 0.6 A (calculated).", "chosen"),
           ("Low-noise 3.3 V regulator (AP2112K-3.3 or LP5907 class)", "Powers only the EMG sensors, the pad dividers, the mux's analog side and the thumb Hall sensor (the 3V3_SENSE rail), fed through a ferrite bead.", "chosen"),
           ("Soft-power module (latching push-button, MCU OFF input)", "A button that latches the supply on, and that the brain can switch off. A rocker switch is the fallback. Its listing says 9 V or more, above a 2S pack's 8.4 V maximum, so it needs a bench check on 6 to 8.4 V (bring-up B1).", "UNVERIFIED"),
           ("BMS (2S balancing, 10 A class) and 7.5 A blade fuse", "The BMS (battery management system) cuts the supply for over-charge, over-discharge and short circuit. Real cut-off thresholds vary between listings (2.5 to 3.0 V per cell), so they are tested on arrival.", "UNVERIFIED (T0, B13)"),
           ("Perfboard with plug-in headers", "V1 wiring: the brain, drivers and mux plug in and can be swapped. JST-PH leads, an XT30 for the bench supply labelled 2S ONLY, silicone wire (20 AWG main, 22 to 24 AWG drivers, 26 to 28 AWG motors, 28 to 30 AWG signals).", "chosen"),
           ],
          widths_in=[1.9, 3.7, 1.1], font_size=8.5)
    heading(doc, "7.2  The power chain and its protection", 2)
    table(doc, ["Rail", "From", "Feeds", "Limit"],
          [("Battery, 6.0 to 8.4 V (7.2 V nominal)", "2 cells in series", "Motors (through the 7.5 A fuse and the soft-power module); the two converters", f"warn {CV('BATT_WARN_V')}, cut {CV('BATT_CUT_V')}, collapse {CV('BATT_COLLAPSE_V')}; total current {CV('I_TOTAL_MAX_A')}"),
           ("Motor supply", "Battery", "5 DRV8833 boards; INA226 in the supply line", "motor voltage average at most 6.0 V by duty = V_command / V_battery (71 % at 8.4 V)"),
           ("5 V", "MP1584", "ESP32 5 V pin, vibration motor, 3.3 V regulator", "about 0.6 A (calculated); monitored on mux channel 13"),
           ("3.3 V logic", "ESP32 board", "Encoders, mux logic, I2C", "all inputs 3.3 V only"),
           ("3V3_SENSE", "Low-noise regulator", "EMG sensors, pad dividers, mux analog side, thumb Hall", "within 5 % (T10); monitored on mux channel 12; star ground")],
          widths_in=[1.5, 1.1, 2.3, 1.8], font_size=8.5)
    para(doc, "**Protection layers**, working separately: the BMS, the fuse, the program's battery and current limits, the soft-power switch, the motor duty caps and stall rule, and the 100 ms watchdog (a timer that resets the board if the program stops checking in; the driver inputs then fall low and every motor coasts). "
              "The DRV8833's own over-current trip (2 to 3.3 A) is far above what these motors draw, so the gearbox protection is the program's job until a DRV8876 is fitted.", size=10.5)
    heading(doc, "7.3  The battery and the cradle (D-019, D-026, D-037)", 2)
    bullets(doc, [
        "**Cells:** two genuine flat-top 18650 cells (Samsung 25R or 30Q, or Molicel P28A) from a US specialist, not AliExpress, where fake cells are common (D-020). Each is 18.5 mm across and 64.8 to 65.2 mm long, about 46 g (DEFAULT). "
        "A 2S pack is 8.4 V full, 7.2 V nominal, about 6.0 V empty, about 18 to 22 Wh. About 6 h at a 3 W average (E); the target is at least 4 h (T12).",
        "**Removable cells in a printed cradle** (cad/battery_cradle_v1, PETG, 42.8 x 78 x 20.6 mm, about 26.5 g, printed on its bottom with no supports). The cells drop in from above, 20.6 mm apart with a solid 1.6 mm rib between them. "
        "Ribbon pull-tabs under each cell let them lift out by hand. A pocket holds a 10 k NTC thermistor (a small temperature-sensing bead) against one cell.",
        "**Contacts:** plate-type spring and button contacts slide into slots in the end walls, 71.2 mm face to face. Cell 1's plus is at the rear and cell 2's minus is at the rear, so both pack terminals leave at the rear, near the BMS. "
        "The front contacts are joined by a link wire that is also the BMS's middle tap. The contacts must be rated at least 5 A. Four contact parts per pack.",
        "**Safety features of the cradle:** every plate sits behind a 1.6 mm wall with a round window, so a dropped tool cannot bridge plus and minus; moulded polarity marks; unprotected flat-top cells only (a protected cell is longer and will not fit).",
        "**Checks:** cells at 64.8, 65.0 and 65.2 mm overlap the cradle by 0 mm3; the spring force is 4.6 to 5.2 N with 1.5 mm left before it is solid (DEFAULT sizes); at a 3 g bump the contact force stays at least 3.9 N; walls at least 1.6 mm.",
        "**Charging is outside the hand:** a 2-bay Li-ion charger charges each cell separately, so the pair stays matched. Supervised, on a fire-safe surface. Never a 1S charger on a 2S pack. The USB-C socket is for programming, not charging. The bench supply (current-limited) powers Stages 1 and 2.",
    ])
    fig(doc, "cad/battery_cradle_v1/renders/cradle_iso_cells.png", "The battery cradle with its two cells, the plate contacts at the ends and the pull-tab grooves.", w=4.0)
    unsure_box(doc, "Not verified: the school's rule on Li-ion cells (Q7, still open: the pair cannot be used until it is answered); the contacts' real plate, spring and button sizes (U26); whether thin-wall 22 AWG wire fits the 2 mm slits and carries 4.5 A without heating (U27); "
                    "the BMS's real thresholds; the soft-power module's input range; the runtime (T12). A rule that cells are charged only between 0 and 45 degrees C is not written anywhere in the files yet: add it to the charger's use instructions.")


# ------------------------------------------------------------------ 8 sensors
def sec8(doc):
    sec(doc, 8, "Sensors",
        "The hand senses in six ways: two muscle sensors on the wearer's forearm decide what to do; a small pad in each fingertip tells touch from no touch; each motor's encoder says where its digit is; "
        "a Hall switch says which way the thumb is set; thermistors and a current chip watch for heat and overload; and a mode switch with an LED lets the wearer choose and see the mode. "
        "A tiny vibration motor gives touch feedback. Pins are named by their GPIO number (a numbered pin on the microcontroller).")
    table(doc, ["Sensor", "Part and where", "What it reads", "Connection", "Status"],
          [("Muscle (EMG) sensors, 2", "Budget single-supply envelope boards on the flexor and extensor muscles; Ag/AgCl foam electrodes; a twisted shielded 3-wire cable to the forearm's 8-pin GX12 socket", "A smoothed 'how hard is the muscle working' signal, sampled every 5 ms (200 Hz)", "GPIO 1 (flexor), GPIO 2 (extensor), kept under 2.8 V", "T6 decides; 2 x MyoWare 2 if the budget boards fail (at least 3:1 rest-to-contraction, also with motors running)"),
           ("Fingertip pads, 5 (6 bought)", "Thin-film 7.6 mm round force sensor (RP-C7.6-ST class, 0.3 mm thick, about 0.3 to 15 N) in the pocket on each fingertip's pad", "Touching, light or firm; about 10 % hysteresis and drift, so not calibrated newtons", "Mux channels 0 to 4; 10 k divider, 100 nF; 6-point calibration per pad", "Sizes DEFAULT (T0); the wire route along the finger is not designed"),
           ("Motor encoders, 5", "The N20's Hall encoder on each motor", "Position (counts) and speed", "GPIO pairs 11/12, 13/14, 15/16, 17/18, 21/47; 3.3 V", "Working at 3.3 V unverified (U9)"),
           ("Current and battery monitor", "INA226, 0.1 ohm shunt", "Total motor current and battery voltage", "I2C on GPIO 8 and 9", "chosen"),
           ("Thumb position", "A3144 Hall switch in the thenar module, N35 magnet Ø3 x 2 in the carrier", "Low = magnet near = thumb at the opposed stop", "Mux channel 15; 10 k pull-up to 3V3_SENSE", "UNVERIFIED (U21): switching point and supply"),
           ("Thermistors, 2", "10 k NTC beads: one against a battery cell, one near the drive cartridge", "Cell temperature (cut at 55 degrees C) and motor-area temperature (45 degrees C until T11)", "Mux channels 11 and 14", "T11"),
           ("Rail monitors, 2", "Dividers on 3V3_SENSE and 5 V", "Corrects readings if a rail moves; flags a rail fault", "Mux channels 12 and 13", "chosen"),
           ("Mode switch and LED", "6 x 6 mm sealed tactile switch (body height at least 8 mm so it stands about 1 mm proud of the lid) and a 3 mm bicolour LED, on a small board in the bay lid; 4-pin plug", "Mode changes and status (green, red, blink patterns)", "Switch GPIO 44; LED red GPIO 5, green GPIO 48", "LED polarity open; false-trigger test T9"),
           ("Vibration feedback", "1027 coin vibration motor (an ERM, a spinning weight) on a logic-level MOSFET, mounted in the cuff against skin at least 30 mm from any electrode", "Output: a pulse on contact, then a rate that rises with force", "GPIO 43", "chosen; the program ignores the muscle signal during a buzz plus 30 ms")],
          widths_in=[1.0, 1.9, 1.5, 1.2, 1.1], font_size=7.5)
    para(doc, "**How the hand feels contact.** In three layers: the fingertip pad, the motor current (duty at stall), and the digit slowing down while still driven. Published hands use the same layers. "
              "**The two muscle sites** are the clinical standard (flexors close, extensors open). An optional thumb-only muscle channel exists in the code, off by default; whether a clean thumb-only site exists waits on the first EMG session (U8). "
              "The wearer's electrodes are never connected to a mains-powered laptop: logging is over Bluetooth.", size=10.5)
    unsure_box(doc, "Not verified: whether the cheap muscle boards pass T6; the pads' real sizes and tails (T0); the ESP32-S3's ADC noise with Bluetooth on and motors switching (U11); "
                    "the mode switch's membrane and guard ring, which study 05 describes but the lid's CAD does not model (T9 decides the guard design); the LED part and its polarity.")


# ------------------------------------------------------------------ 9 pin map
def sec9(doc):
    sec(doc, 9, "The pin map",
        "Every pin of the ESP32-S3 board and what is wired to it, and what each of the 16 channels of the multiplexer reads. These are the same tables as in Document 3 (the complete pseudocode), so the hardware and the program cannot disagree. "
        "All 36 pins are used. The last column shows where the Stage 1 bench firmware used a pin differently, so a board wired for the bench is not wired for the hand.")
    heading(doc, "9.1  ESP32-S3 pins", 2)
    table(doc, ["Function", "Program name", "GPIO", "How it is used", "Wired to", "Stage 1 bench firmware"],
          [[r[0], D3.PIN_NAMES[r[0]], r[1], r[2], r[3], r[4]] for r in D3.PINS], widths_in=[1.35, 1.3, 0.5, 1.35, 1.4, 0.8], font_size=7.5)
    bullets(doc, D3.PIN_NOTES)
    heading(doc, "9.2  Multiplexer channels (CD74HC4067)", 2)
    table(doc, ["Channel", "What it reads", "Circuit", "Program name"], D3.MUX_CHANNELS, widths_in=[0.8, 2.5, 2.6, 0.8], font_size=8)
    para(doc, D3.MUX_NOTE, size=10)
    para(doc, "**Between the hand and the forearm** only these electrical connections cross the wrist (the 12-pin plug): five pad signals plus a common, the thumb's Hall switch (3 wires) and three spares. "
              "The motors, drivers, boards and battery are all in the forearm.", size=10.5)


# ------------------------------------------------------------------ 10 materials
def sec10(doc):
    sec(doc, 10, "Materials and printing",
        "Almost every part is printed in PETG on the school's Bambu X1E printer. Polycarbonate (PC) is used next to the warm motors and for the thumb pulley. A rubbery plastic (TPU) is for fingertip pads, and PLA (an easy plastic that softens when warm) is only for test fixtures. "
        "Only flat plates are machined from aluminium. Hinge pins are bought steel. Every part was designed to print without support material, in the pose given in its folder.")
    table(doc, ["Use", "Material", "Printer or process", "Why"],
          [("Fingers, thumb links, knuckle blocks, palm frame, thumb carrier and module, forearm collar and lid, battery cradle, forearm shell", "PETG", "Bambu X1E, 0.4 mm nozzle, 0.2 mm layers, 4 walls, 40 % gyroid infill (the pattern inside the print)", "About twice as tough as PLA and creeps 2 to 7 times less; softens at about 70 degrees C"),
           ("Spools, drive frame, couplers (forearm), thumb pulley", "PC (ASA if there is no PC)", "X1E, door closed, glue stick, brim, filament dried first", "The only common filament that barely creeps at 60 degrees C and 20 MPa; the thumb pulley bore takes about 9 MPa at the burst"),
           ("Fingertip and palm pads", "TPU 95A", "X1E (silicone moulds on the Form 3 only if TPU grips poorly)", "Soft grip; the school prints TPU. Pad thickness not yet set"),
           ("Fixtures and geometry test pieces only", "PLA", "X1E or S5", "Easy; creeps and softens, so never for a load-bearing part"),
           ("Thumb rig palm block (test piece)", "PLA with PVA supports", "Ultimaker S5 (dual nozzle)", "The one part that needs supports"),
           ("Stand plate (later, the motor plate and a wrist plate)", "6061 aluminium", "Machined by the shop teacher on the school's CNC from our Fusion file and drawing", "Flat 2.5D plates are the only parts worth machining; stock thickness to be calipered (Q13)"),
           ("Hinge pins, dowels, set screws, fasteners", "Steel (bought)", "Bought", "Hardened steel dowels never wear into the printed holes")],
          widths_in=[2.2, 0.9, 1.9, 1.7], font_size=8.5)
    heading(doc, "10.1  Design rules that came out of the CAD", 2)
    bullets(doc, [
        f"**Walls at least {P.MIN_WALL} mm** everywhere, and steady stress in printed parts at most {P.SUSTAINED_STRESS_MAX} MPa (across the layers, 0.4 times that). The highest calculated peak is 4.2 MPa; the 20 N knock on a fingertip gives about 15 MPa at a block lug root, short-term and along the layers.",
        "**Support-free printing:** heel stops, flat-topped teardrop holes (round holes with a pointed top, drilled round afterwards where it matters), 45-degree chamfers, coaxial liner bores. The palm frame and the collar print standing on their wrist faces. "
        "Screw seats never face the bed.",
        "**Holes are drilled after printing** where they carry a pin: 3.0 mm for a press fit, 3.2 mm for a running fit (the coupon sets the real clearances).",
        "**Heat:** no PETG part may touch a motor can. PETG's loaded limit is about 54 degrees C; the motor cans may reach about 70 degrees C in T11. The layout keeps PETG at least 2.5 mm away with vents above the cans.",
        "**Heat-set inserts versus printed threads** is decided with the coupon (T1, rows F and G). Until then the design uses M3 inserts in the load paths and self-tapping M2 screws.",
    ])
    unsure_box(doc, f"Every hole size is a DEFAULT until the coupon is printed on the X1E in PETG (then in PC, and the TPU strip). Clearances are currently {P.CLEAR_PIN_RUNNING} mm for a running pin fit and {P.CLEAR_PIN_PRESS} mm for a press fit. "
                    "Still to check at school (Q13): the aluminium's alloy and thickness, the TPU diameter (the X1E needs 1.75 mm), taps and end mills, whether the X1E has an AMS, and the school's rule on PC or ASA fumes.")


# ------------------------------------------------------------------ 11 fasteners
def sec11(doc):
    sec(doc, 11, "Fasteners",
        "The design uses a short list of screws: mostly M3 in heat-set inserts, M2 where space is tight, and Ø3 steel dowels as hinge pins. This section gives the totals for the parts designed so far. "
        "The Part Breakdown lists which part takes which fastener, and the parts list has the order quantities.")
    th = PB.tally(PB.rows_in(PB.HAND_MODS), "f")
    tw = PB.tally(PB.rows_in(PB.WB_MODS), "f")
    tf = PB.tally(PB.rows_in((PB.FUT,)), "f")
    keys = [k for k in PB.FAST if PB.FAST[k][1] == "f" and (th.get(k) or tw.get(k) or tf.get(k))]
    rows = [[PB.FAST[k][0], th.get(k, "-"), tw.get(k, "-"), (th.get(k, 0) + tw.get(k, 0)) or "-", tf.get(k, "-")] for k in keys]
    table(doc, ["Type", "Hand", "Wrist end + battery", "Total designed", "Future forearm"], rows, widths_in=[3.4, 0.7, 1.1, 0.8, 0.7], font_size=8.5)
    ths, tws = PB.tally(PB.rows_in(PB.HAND_MODS), "s"), PB.tally(PB.rows_in(PB.WB_MODS), "s")
    ks = [k for k in PB.FAST if PB.FAST[k][1] == "s" and (ths.get(k) or tws.get(k))]
    para(doc, "Other small bought parts that sit on printed parts:", size=10)
    table(doc, ["Part", "Hand", "Wrist end + battery"], [[PB.FAST[k][0], ths.get(k, "-"), tws.get(k, "-")] for k in ks], widths_in=[4.5, 1.0, 1.2], font_size=8.5)
    bullets(doc, [
        "**Counts are per device, without spares.** The parts list orders more (spare inserts, screws, sleeves, cells). The M3 block-screw length (about M3 x 6) and the M2 self-tapping length for the two wrist-end boards are not final.",
        "**Cords and tubes without a count yet:** elastic cord in 0.6, 0.8, 1.0 and 1.2 mm reels (to tune the return cords); PE braid tendon 0.47 mm; 2 x 4 mm PTFE sheath cut to length from the palm routes; 1 x 2 mm PTFE liner stubs.",
        "**Tools:** fishing crimping pliers, hex keys 1.5, 2.0 and 2.5 mm, a soldering iron for the inserts, an M4 hand tap (3.3 mm drill) for the thumb plunger if the school has none.",
        "**Countersunk screws in thin walls** need a 1 mm inner pad under the cone so at least 1.6 mm of wall is left (design rule 41).",
    ])
    unsure_box(doc, "The heat-set inserts, the countersunk seats and the screws that cut their own thread are all DEFAULT sizes until the coupon (T1) and the first assembled parts (U23, U24, U28) have confirmed them.")


# ------------------------------------------------------------------ 12 mass and budget
def block_mass_rows():
    def mass_of(rows_):
        return sum((r["mass"] or 0) * r["n"] for r in rows_ if r["printed"] and r["scope"] == "device")
    m = {k: mass_of(PB.rows_in((k,))) for k in ("Fingers", "Knuckle blocks", "Palm", "Thumb")}
    return m


def sec12(doc):
    sec(doc, 12, "Mass and budget",
        "The whole device is calculated to weigh about 812 g, under the 1,000 g limit, and the hand alone about 219 g. These are estimates from the CAD volumes: nothing has been weighed. "
        "The parts list comes to roughly $260 to $500 depending on the real prices and shipping, so it straddles the $350 cap. The team's cart (Q9) will decide.")
    heading(doc, "12.1  Mass", 2)
    m = block_mass_rows()
    m_hand = sum(m.values())
    table(doc, ["Group", "Mass (g)", "Basis"],
          [("Hand: printed parts (fingers, blocks, frame, thumb)", f"{m_hand:.0f}", "CAD volume x density x fill factor (E); fingers {:.0f}, blocks {:.0f}, frame {:.0f}, thumb {:.0f}".format(m['Fingers'], m['Knuckle blocks'], m['Palm'], m['Thumb'])),
           ("Hand total with pins, inserts, screws, pads, sensors, cords, sheaths", "about 219", "E; the hand has no motors"),
           ("Forearm: printed parts", "251", "E (layout model; the cradle is 16 g of this and is really about 26.5 g)"),
           ("Forearm: motors and spools", "84", "5 x 15 g motors plus spools, stub axles, bearings (E)"),
           ("Forearm: battery", "98", "2 cells at about 46 g plus contacts (E)"),
           ("Forearm: electronics", "70", "boards, BMS, fuse, soft-power module (E)"),
           ("Forearm: panel parts, tendon hardware, wiring, inserts, fasteners", "81", "E"),
           ("Forearm total", "about 583, plus about 10 for the real cradle", "E"),
           ("**Whole device**", "**about 812**", "E: about 802 from the full model, plus about 10 g for the real battery cradle")],
          widths_in=[3.0, 1.1, 2.6], font_size=8.5)
    bullets(doc, [
        f"**Printed parts built so far:** hand {m_hand:.0f} g, collar {PB.M_COLLAR:.1f} g, lid {PB.M_LID:.1f} g, cradle {PB.M_CRADLE:.1f} g (E). The rest of the forearm's printed parts are layout estimates and are not added here.",
        "**Balance:** the centre of mass of the device is about 161 mm in front of the stand face. With the forearm horizontal, its own weight gives a 1.27 N-m moment at the stand, plus 1.55 N-m with the 0.5 kg bottle. "
        "The stand plate, calculated at 8.4 MPa bending against about 240 MPa yield, and the plate's M4 inserts at about 47 N each, are fine.",
        "**Ways to save weight if needed:** walls at 2.0 mm instead of 2.5 mm (about 30 g less, needs a stiffness check); vented covers (10 to 15 g); smaller end-cap pockets.",
    ])
    heading(doc, "12.2  Budget", 2)
    lo, hi = bom.totals({"base"})
    cats = bom.by_cat({"base"})
    table(doc, ["Category", "Low", "High"], [[c, f"${v[0]:,.0f}", f"${v[1]:,.0f}"] for c, v in cats.items()] + [["**Base order**", f"**${lo:,.0f}**", f"**${hi:,.0f}**"]],
          widths_in=[3.0, 1.2, 1.2], font_size=9)
    cfg = [[name, money(*bom.totals(plans))] for name, plans in bom.CONFIGS.items()]
    table(doc, ["Order", "Estimate"], cfg, widths_in=[3.4, 2.4], font_size=9)
    bullets(doc, [
        "**The budget is $200 to $350 for parts, filament excluded** (D-002). The middle of the estimate is about $" + f"{(lo + hi) / 2:,.0f}" + ", above the cap; the low end is below it. "
        "Prices are estimates until the team builds the real cart with shipping and import charges (Q9, U12). The AliExpress items are the part most likely to change.",
        "**Test-gated upgrades are extra:** genuine MyoWare 2 sensors (about $94) if T6 fails, and the DRV8876 drivers (about $49) if T5 fails. They are bought only if the test says so.",
        "**Outside the budget:** printing material if the school stocks none, and optional tools (a charger if the school has none, brass tube, the aluminium plate and taps).",
        "**Order early December** to beat the Chinese New Year slowdown (6 February 2027). Battery cells come from a US specialist in March.",
    ])
    unsure_box(doc, "The parts list is a set of estimates (E). Real prices, shipping, who orders and pays (Q10) and what the school already owns (Q1) are all still open.")


# ------------------------------------------------------------------ 13 safety
def sec13(doc):
    sec(doc, 13, "Safety",
        "Safety is the team's top-ranked design criterion. The hazards are: moving fingers that could pinch, a hand that stays closed if power is lost, lithium cells, motors that overheat, "
        "and electrical connection to a person. Most are handled by layers: if one fails the next catches it. The mechanical way to open the hand if power is lost while it grips is designed (section 13.2) but not yet built or tested.")
    heading(doc, "13.1  Hazards and what handles them", 2)
    table(doc, ["Hazard", "What handles it", "Status"],
          [("Pinching between fingers, thumb and palm", "Force limits in the program (about 2 N in Fine, 6 N in General at the fingertip) and the gearbox ceiling; closed-knuckle gaps are checked in T13 (no exposed gap over 3 mm)", "T13 not run"),
           ("Over-squeeze or stalled gearbox", "Duty caps, stall detection in 0.3 s, per-digit current limits, 4.5 A total budget, 5.5 A hard stop", "firmware, not run on hardware"),
           ("Hung program", "100 ms watchdog: the board resets and every motor coasts", "firmware"),
           ("Battery abuse (short, over-discharge, over-charge)", "Genuine cells only; BMS; 7.5 A fuse; recessed cradle contacts with polarity marks; cut at 6.4 V, collapse at 5.9 V; charging outside the hand, supervised, never a 1S charger on a 2S pack, no 3S packs", "BMS thresholds to verify"),
           ("Hot cells or motors", "Cell NTC cut at 55 degrees C; motor-area limit 45 degrees C until T11; PETG kept off the motor cans", "T11"),
           ("First power-up of any new board", "Bench supply limited to about 0.3 A", "procedure"),
           ("Electrodes on a person", "Log over Bluetooth, never from a mains-powered laptop; the muscle cable carries only the processed 3.3 V signal; the hand runs on a 2S battery, never mains", "procedure"),
           ("Emergency stop", "The soft-power button on the rear cover must stay reachable during demos. Pressing it cuts the supply at once; the program cannot park the digits first", "design item"),
           ("Low battery while gripping", "Warning at 6.8 V; a 60 s grace to put the object down; then the hand opens itself (the default, to confirm) and powers off; below 5.9 V for 2 s it powers off without letting go", "T13")],
          widths_in=[1.7, 3.8, 1.2], font_size=8.5)
    heading(doc, "13.2  The mechanical release if power fails while gripping (D-038)", 2)
    para(doc, "If a drive cannot be turned backwards by the load, a hand that loses power while gripping stays closed (T13, Document 2 section 20, item 1). The firmware opens the hand before the battery cuts out, "
              "but it cannot do that for a sudden loss (a loose cell, a blown fuse, the BMS cutting out, the soft-power button) or for a collapsing battery. "
              "So the user must be able to free every finger by hand, with no power. This is designed, but not yet built or tested.", size=10.5)
    bullets(doc, [
        "**The release:** take out the lid's 2 screws with a 2.0 mm hex key, unplug the switch lead, lift the lid off. Then free the couplers in the order index, ring, middle, little, thumb: pull each pull tab 3 mm (index: push its pin 3 mm with a 1.5 mm hex key). Each finger opens on its return cords. Details and checks are in section 3.4.",
        "**It is several actions, not one.** Ahaan chose this over a sliding drive frame on a lever and over spool clutches, which need the real motors (T0) first, because it can be built now in the existing parts. Tools are fine for V1.",
        "**Why the lid has screws and no hinge:** a hinged lid with a magnet catch was worked out and rejected. Its stop at about 105 degrees sat 3.5 mm from the hinge axis while the lid's far edge is 67 mm from it, so a push at the edge is multiplied about 19 times at the stop; about 2 N at the edge could break it, and no stop that fitted the bay was strong enough. The 2-screw lid stays (design rule 46).",
        "**Ruled out:** letting the bulkhead's sheath stop slide toward the hand. A sheath lying in fixed tunnels can only slide along its own path, so that cannot slacken a tendon (design rule 34).",
    ])
    unsure_box(doc, "**Unverified until the bench.** Does a drive hold without power (T3)? How hard is a pull tab or index's push with the tendon loaded (K2)? Does a coupler keep its roll (U30)? "
                    "The release as an emergency action is slow (screws, lead, lid, up to five couplers), so it is not a substitute for the firmware opening the hand first. The team should decide, before the hand is used with a person, whether this is enough or whether a one-action release is needed after T3.")
    heading(doc, "13.3  Scope", 2)
    para(doc, "V1 is shown on a stand with a teammate wearing the sensors. A wearable version, and any testing on someone with limb loss, are not covered here. Testing with an amputee would need clinical supervision; "
              "that rule is not yet written in the project files and should be added before any such plan is made.", size=10.5)


# ------------------------------------------------------------------ 14 unverified
def sec14(doc):
    sec(doc, 14, "What is still unverified",
        "Nothing in this document has been tested on a real hand. This section collects what we do not know, in groups, with the test or measurement that settles each. "
        "The U numbers are the project's list of unknowns, and the Q numbers are open questions for the team.")
    groups, rows = parse_audit()
    cnt = {k: sum(1 for r in rows if r[2] == k) for k in STATUS_FILL}
    para(doc, f"In the physical audit (Appendix A), {cnt['unknown']} of {len(rows)} rows are \"unknown\" and {cnt['changed']} are \"changed\". Almost every current value is PROVISIONAL or DEFAULT in params/odin_params.py, "
              "which means a design value, not a measurement.", size=10.5)
    heading(doc, "14.1  Unknowns, by group", 2)
    table(doc, ["Group", "What is not known", "How we find out"],
          [("Bought parts", "Real size, speed, stall, ratio and gear strength of the motors; encoder at 3.3 V; plug types; pad, magnet, plunger, connector and contact sizes; real BMS thresholds; the soft-power module's input range (U1, U9, U21, U25, U26)", "T0 arrival check and T2 on every unit; step-load two spare gearboxes to failure; bench-test the BMS and module on a variable supply"),
           ("Printed fits", "Every hole, pin, insert and screw-seat size (DEFAULT); heat-set inserts in teardrop holes; countersunk screws through padded walls; M4 threads in PETG; the glued thumb carrier (U2, U22, U23, U24, U28)", "T1 coupon on the X1E in PETG, then PC and TPU; first assembled parts; pull and knock tests"),
           ("Tendons and couplers", "Crimp sleeve size and 40 N holding; the drive loop knot; braid stretch; friction of braid on plastic and PTFE; the sheath's smallest bend radius; the spool anchor; the coupler pin's pull and push forces and its roll (U6, U14, U17, U19, U29, U30, U31)", "Stage 1 rig: K1 coupler travel, K2 pull and push forces, T4 friction, T5; hang weights; a 25 mm can bend test"),
           ("Finger and thumb motion", "Elastic cord stiffness and the finger's real closing path; whether the thumb carrier pinches (margin +0.010 mm); whether the plunger holds opposition; whether the 2-joint finger curls the same each time (U7, U13, U15, U16, U18, U20)", "C1 cord calibration, U15 film and tune, the printed thumb rig, T5 repeat 20 closes"),
           ("Force and holding", "Accuracy of duty-based force (about plus or minus 20 %); whether a gearbox holds a grip with power off; whether pinch reaches 3 N on the holding current (U3, U10)", "T3, T5, T7"),
           ("Muscle sensing", "Whether the cheap boards give at least 3:1; whether a clean thumb-only site exists; ADC noise with Bluetooth on (U5, U8, U11)", "T6 and the first EMG session"),
           ("Forearm", "Thickness halfway to the elbow and near it (assumed 0.80 and 0.85 x width); whether the encoder plug points backward; heat in the drive bay; the stand pose (Q14, T11)", "Ahaan's measurements at 11.5 and 23 cm from the wrist crease; T0; T11"),
           ("Power", "School rule on Li-ion (Q7); runtime; the 7.4 V closing question (Q11); who orders and pays (Q10); the real cart total (Q9)", "School check; T5; T12; the team's cart"),
           ("Safety", "The mechanical release as built: pull and push forces, roll, the fits, the key's reach (section 13.2: U29, U30, U31); whether the drives hold without power (T3); that the hand opens itself at the end of the low-battery grace; false triggers of the mode switch (T9)", "K2 and the rig; T3; T13; T9"),
           ("Weights", "Every mass is a CAD volume times an estimated fill factor", "Weigh the printed parts")],
          widths_in=[1.1, 3.4, 2.2], font_size=8.5)
    heading(doc, "14.2  Items the project's files do not settle", 2)
    para(doc, "These came out of the audit (Appendix A, section J). None was filled in with a guess.", size=10.5)
    bullets(doc, [
        "**Rounded entry and exit edges (fillets) of at least 3 mm** where the tendon enters a part: no such rule is stated. Design rules 11 and 14 (a liner or a steel pin at every bend) do the same job. Settled when the first finger runs on the rig (T4).",
        "**Pad thickness** and whether the pads cover the sensor pockets: only the material is decided. Settled at the first hand build.",
        "**The sensor backing and force puck**, and the wire route along each finger: not designed; waits on the real sensor's tail size (T0).",
        "**Back-feed protection** when USB and the 5 V rail are both connected on the ESP32 board: nothing in the files says whether the board needs a protection diode or a cut link between its USB and 5 V pins. Check the real board's schematic before first power-up.",
        "**How the five DRV8833 boards' nSLEEP pins are tied:** the pin map has no spare pin and no text says. Decide at the first bring-up (B2).",
        "**The 0 to 45 degrees C charging rule:** not in a firmware or documentation line now. Add it to the charger's instructions.",
        "**A sealed battery hatch:** the drive bay is vented; nothing says the battery hatch is sealed.",
        "**The mode switch's membrane and guard ring:** described in study 05, not modelled in the lid. Decided by T9.",
        "**Clinical supervision before amputee testing:** see section 13.3.",
    ])


# @@MORE_SECTIONS@@


GLOSSARY1 = [
    ("2S, 18650", "Two cells in series (8.4 V full, 7.2 V nominal, about 6.0 V empty). An 18650 is a cylindrical lithium-ion cell 18 mm across and 65 mm long, the size used in many torches."),
    ("Back-drive", "The load turning the motor backwards. A gearbox that resists back-driving holds its position with the power off."),
    ("BMS", "Battery management system: the protection board that cuts the supply for over-charge, over-discharge and short circuit, and balances the two cells."),
    ("Bulkhead", "The 5 mm end wall of the forearm collar. The hand bolts to it, and the tendon holes pass through it."),
    ("Carrier (thumb)", "The part the thumb hangs on. It turns between two click-stops."),
    ("Collar, lid", "The collar is the printed forearm part the hand bolts to: the bulkhead plus the floor and walls of the service bay. The lid is the bay's top half-shell and carries the mode switch and LED."),
    ("Comb", "The motor frame's front plate, with one hole for each tendon."),
    ("Coupler (clevis)", "A tiny printed U-shaped holder with a steel pin that joins a finger's tendon to its drive tendon."),
    ("Pull tab", "A small flat printed plate glued on the end of a coupler's pin, with a ring hole to hook. Pulling it 3 mm slides the pin out of the slot and frees both tendon loops."),
    ("Roll (of a coupler)", "How far a coupler is turned about its own tendon line, like a bead turning on a string. Each coupler is fitted at its own roll so that the tabs miss each other."),
    ("Coupon", "A small test plate with holes of many sizes, printed first to learn which hole size fits which pin or screw."),
    ("Countersunk screw", "A screw with a cone-shaped head that sits flush in a cone-shaped seat. Here it also pinches elastic cords."),
    ("Creep", "The slow lengthening of a tendon, or the slow sagging of plastic, under a steady load."),
    ("Crimp sleeve, crimped loop", "A short metal tube squeezed with pliers round a tendon folded back on itself, making a loop in the tendon's end."),
    ("DEFAULT, PROVISIONAL, MEASURED, DERIVED, E, V", "Status tags for numbers: a typical value nobody has measured (DEFAULT); chosen but to be confirmed (PROVISIONAL); measured on a real part or person (MEASURED); calculated from other values (DERIVED); an estimate (E); verified from a source (V)."),
    ("Digit", "A finger or the thumb. Digit 0 is the thumb, then index, middle, ring, little."),
    ("Dowel", "A smooth hardened steel pin. In the fingers it is the hinge pin; at the wrist it fixes the hand's position."),
    ("Drive", "One motor with its spool and bearing. The forearm holds five."),
    ("Duty, PWM", "Switching a motor on and off very fast. The fraction of time on is the duty, and it sets the average voltage."),
    ("EMG, muscle site", "EMG is the small electrical signal a muscle makes when it tightens. A site is one spot on the forearm where a sensor reads one muscle group."),
    ("Encoder, count", "A sensor on a motor that sends pulses as it turns. Each pulse counted is one count."),
    ("ERM", "Eccentric rotating mass: a coin-sized vibration motor (a spinning weight), as in a phone."),
    ("ESP32-S3", "The microcontroller board that runs the program. It has two processor cores, Bluetooth and a USB port."),
    ("Frame (palm frame)", "The one big printed piece that is the palm: it bolts to the forearm and holds the blocks and the thumb base."),
    ("FSR (pad)", "Force-sensing resistor: a thin pad in each fingertip whose resistance falls when it is pressed."),
    ("Gallery", "The palm frame's channel for sensor wires."),
    ("General mode, Fine mode", "General closes the whole hand together. Fine uses a preset pattern (pinch, tripod, key, point) for small tasks."),
    ("Hall switch (A3144)", "A small sensor that switches when a magnet is near. The thumb's module has one that tells whether the thumb is at the opposed stop."),
    ("Heat-set insert", "A small threaded brass sleeve pushed into a printed hole with a hot soldering iron. It gives the plastic a strong metal thread."),
    ("Homing", "The start-up routine that finds each digit's closed and open positions."),
    ("I2C", "A two-wire connection between chips. Here it links the INA226 to the ESP32."),
    ("INA226", "A chip that measures the total motor current and the battery voltage."),
    ("Knuckle block", "The small printed piece that carries one finger's knuckle hinge and the end of its sheath."),
    ("Lateral, opposed (thumb)", "Opposed: the thumb faces the fingertips, as for a pinch. Lateral: the thumb lies along the side of the index finger, as for holding a key."),
    ("MCP, PIP, DIP", "The knuckle joint, the middle joint and the fingertip joint of a finger. The DIP is fixed at 20 degrees here."),
    ("Mux (multiplexer)", "A switch chip that lets one analog pin read many slow signals in turn."),
    ("N20 motor", "A small gearmotor 12 mm across, the size used in many small robots."),
    ("PC, PETG, PLA, TPU", "Plastics for printing. PETG: tough, softens at about 70 degrees C (most parts). PC (polycarbonate): stays strong when warm (spools, drive frame). PLA: easy but soft when warm (fixtures only). TPU: rubbery (pads)."),
    ("Pre-tension", "How hard a return cord pulls when the finger is straight."),
    ("Proximal, distal", "The first link of a finger (knuckle to middle joint) and the fingertip link."),
    ("PTFE", "A very slippery plastic. The sheaths and liners are made of it."),
    ("Return cord", "Elastic cord on the back of a finger that opens it again when the tendon lets go."),
    ("Sheath", "The thin PTFE tube a tendon slides in, like a bicycle brake cable's outer housing."),
    ("Soft-power module", "The push-button power switch that the board can also turn off through an OFF input."),
    ("Spool", "The small drum on a motor that winds the tendon."),
    ("Stall", "A motor that is driven but cannot turn. A long stall can overheat the motor or damage its gears."),
    ("Teardrop hole", "A round hole with a pointed 45-degree top so it prints on its side without support. It is drilled round afterwards where it matters."),
    ("Tendon", "The braided cord that pulls a digit closed."),
    ("Thenar module", "The thumb's base, printed in two halves that close round the swinging part. It lifts out sideways for service."),
    ("Watchdog", "A timer that resets the board if the program stops checking in."),
]


def build():
    doc = new_document("Odin Pro V1: CAD and Hardware Design Specification",
                       "The hardware as designed: the hand, the wrist, the forearm, the drives, the electronics, and the numbers behind them",
                       "Companion to the Part Breakdown, the Assembly Procedure, and the Control Pseudocode and Complete Pseudocode (Documents 2 and 3). "
                       "Dimensions come from params/odin_params.py and the part files in cad/. Nothing has been printed or run on hardware yet. "
                       "E = estimate. DEFAULT = a typical value nobody has measured yet.")
    sec0(doc)
    for fn in SECTIONS:
        fn(doc)
    sec_glossary(doc)
    total, counts = appendix(doc)
    return doc, total, counts


SECTIONS = [sec1, sec2, sec3, sec4, sec5, sec6, sec7, sec8, sec9, sec10, sec11, sec12, sec13, sec14]


def sec_glossary(doc):
    heading(doc, "Glossary", 1)
    plain_terms(doc, "The terms used in this document, in alphabetical order. Each one is also explained where it first appears.")
    glossary(doc, sorted(GLOSSARY1, key=lambda x: x[0].lower()))


def main():
    doc, total, counts = build()
    save(doc, OUT)
    print("wrote", OUT, "- audit rows:", total, counts, "- figures:", len(FIGS_USED))
    for f in FIGS_USED:
        print("  fig", f)


if __name__ == "__main__":
    main()
