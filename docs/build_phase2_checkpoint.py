"""Builds docs/Odin_Pro_V1_Phase2_Checkpoint.docx (team-facing Phase 2 checkpoint).

Run from the repo root:
    uv run --no-project --python 3.12 --with python-docx python docs/build_phase2_checkpoint.py

Shared sizes are read from params/odin_params.py (imported as P) so the document matches the
parameters. The check results (CHECKS below, and the tables in section 3) are copied from the output of
    python -I research/calcs/phase2_checks.py
    cad/palm_layout_v0/export/layout_report.txt, cad/forearm_layout_v0/export/layout_report.txt
    python -I research/calcs/thumb_kinematics.py --check
all run on 2026-11-24. Re-run those and update the numbers here if a size changes.
Edit the text here, not in Word.

Figures come from the cad/*/renders folders. Each render has a lot of white space, so FIGURE_BOX holds
the pixel box of the drawn part in each 800 x 600 picture (found once with PIL); the builder crops to it
inside Word (the files are not changed).
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "params"))

import odin_params as P  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt  # noqa: E402
from docx_helpers import (_add_runs, bullets, decision_box, heading, new_document, para,  # noqa: E402
                          plain_terms, save, table, unsure_box)

# ---------------------------------------------------------------- numbers from the check runs (2026-11-24)
CHECKS = dict(
    mass_total=812, mass_hand=219, mass_forearm=593, mass_limit=1000,
    pinch_burst=(5.4, 4.3), pinch_hold=(2.5, 1.9),
    tripod=(11.1, 8.5), power=(54, 52), power_hold=(24.5, 23.6),
    key_burst=(8.5, 6.6), key_hold=(3.9, 3.0),
    travel_finger=25.5, travel_thumb=17.7, travel_thumb_key=16.6,
    bay_room=25.5, braid_stretch=0.8,
    thumb_margin=0.010,
)
C = CHECKS

# sanity checks so the text cannot drift away from params
assert P.FINGER_L_PROX == 25.4 and P.R_MCP == 7.5 and P.R_PIP == 5.5
assert abs(P.TENDON_TRAVEL - C["bay_room"]) < 1e-9
assert round(P.THUMB_PHI_OPPOSED, 1) == 38.1 and round(P.THUMB_L_PROX, 1) == 24.7


def g(v):
    """Number as short text (25.4 -> '25.4', 20.0 -> '20')."""
    return f"{v:g}"


def d1(v):
    """One decimal place, with a proper minus sign (for the thumb angles)."""
    return f"{v:.1f}".replace("-", "−")


# ---------------------------------------------------------------- figure helpers
FIGURE_BOX = {   # (left, top, right, bottom) in pixels of the drawn part in the 800 x 600 render
    "cad/finger_v1/renders/finger_0deg_iso.png": (151, 137, 632, 468),
    "cad/finger_v1/renders/finger_90deg_side.png": (204, 135, 600, 447),
    "cad/thumb_rig_v0/renders/pinch_iso.png": (257, 31, 619, 498),
    "cad/thumb_rig_v0/renders/key_iso.png": (217, 76, 654, 443),
    "cad/palm_layout_v0/renders/open_opposed_from_palm.png": (201, 190, 643, 429),
    "cad/palm_layout_v0/renders/pinch.png": (183, 137, 610, 448),
    "cad/palm_layout_v0/renders/key_grip.png": (194, 185, 632, 403),
    "cad/palm_layout_v0/renders/frame_sheaths_module.png": (187, 145, 596, 527),
    "cad/palm_layout_v0/renders/knuckle_block.png": (248, 115, 600, 461),
    "cad/palm_layout_v0/renders/frame_print_pose_radial.png": (282, 84, 518, 520),
    "cad/forearm_layout_v0/renders/layout_iso.png": (175, 134, 651, 486),
    "cad/forearm_layout_v0/renders/layout_iso_open.png": (194, 173, 671, 515),
    "cad/drive_v0/renders/drive_iso.png": (128, 153, 645, 573),
}
IMG_W, IMG_H = 800, 600
FIG = [0]


def _img(name):
    path = os.path.join(ROOT, *name.split("/"))
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    return path


def _crop_window(name, aspect, margin=14):
    """Window (x0, y0, w, h) of the given width/height ratio that holds the drawn part."""
    left, top, right, bottom = FIGURE_BOX[name]
    left, top, right, bottom = left - margin, top - margin, right + margin, bottom + margin
    bw, bh = right - left, bottom - top
    if bw / bh > aspect:
        w, h = bw, bw / aspect
    else:
        h, w = bh, bh * aspect
    assert w <= IMG_W + 1 and h <= IMG_H + 1, (name, w, h)
    x0 = min(max((left + right) / 2 - w / 2, 0), IMG_W - w)
    y0 = min(max((top + bottom) / 2 - h / 2, 0), IMG_H - h)
    return x0, y0, w, h


def _no_split(table_obj, header=False):
    """Keep each row on one page; optionally repeat the first row at the top of each page."""
    for i, row in enumerate(table_obj.rows):
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if header and i == 0:
            trpr.append(OxmlElement("w:tblHeader"))
    return table_obj


def figure_row(doc, items, width_in, aspect):
    """Pictures side by side, cropped to the same shape. items = [(path in the repo, caption), ...]."""
    t = doc.add_table(rows=2, cols=len(items))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (name, caption) in enumerate(items):
        FIG[0] += 1
        x0, y0, w, h = _crop_window(name, aspect)
        p = t.cell(0, i).paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_after = Pt(2)
        shape = p.add_run().add_picture(_img(name), width=Inches(width_in), height=Inches(width_in / aspect))
        blip_fill = shape._inline.graphic.graphicData.pic.blipFill
        src = OxmlElement("a:srcRect")
        for key, val in (("l", x0 / IMG_W), ("t", y0 / IMG_H), ("r", 1 - (x0 + w) / IMG_W),
                         ("b", 1 - (y0 + h) / IMG_H)):
            src.set(key, str(int(round(val * 100000))))
        blip_fill.find(qn("a:blip")).addnext(src)
        c = t.cell(1, i).paragraphs[0]
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraph_format.space_after = Pt(4)
        r = c.add_run(f"Figure {FIG[0]}. {caption}")
        r.italic = True
        r.font.size = Pt(9)
    _no_split(t)
    doc.add_paragraph()


def tbl(doc, header, rows, widths_in, font_size=9.5, together=False):
    """Table that repeats its header row, keeps rows whole and keeps the header with the first row.
    together=True keeps the whole table on one page (small tables)."""
    t = table(doc, header, rows, widths_in=widths_in, font_size=font_size)
    _no_split(t, header=True)
    for i, row in enumerate(t.rows):
        blank_tail = i > 0 and all(not c.text.strip() for c in row.cells[1:])    # a label row
        if i < 2 or blank_tail or (together and i < len(t.rows) - 1):
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True
    return t


def steps(doc, items):
    """Numbered list with its own numbers (so each list starts at 1)."""
    for i, text in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(0.3))
        _add_runs(p, f"{i}.\t{text}")


def PT(doc, text):
    return _no_split(plain_terms(doc, text))


def UN(doc, text):
    return _no_split(unsure_box(doc, text))


def DB(doc, text):
    return _no_split(decision_box(doc, text))


MEAS, CALC, PROV, DEF = "Measured", "Calculated", "Provisional", "Default"

doc = new_document(
    "Odin Pro V1 — Phase 2 Checkpoint: Sizes, Layout and Checks",
    "Every part of the hand and forearm, sized and checked, and the decisions needed before we build",
    "Odin Pro V1 team: Ahaan, Dom, Vivek, Jan · 24 November 2026 · Status: for Ahaan's checkpoint review",
)

for sec in doc.sections:
    sec.left_margin = sec.right_margin = Inches(0.8)
    sec.top_margin = sec.bottom_margin = Inches(0.7)

# =============================================================== 1. summary
heading(doc, "1. Summary")
PT(
    doc,
    "Phase 2 turns the choices we made in Phase 1 into sizes. This document shows each part of the hand and "
    "forearm, the sizes we chose, and the checks we ran. We drew every part in CAD (computer-aided design, a 3D "
    "drawing on the computer) and moved the fingers and thumb through their full range to see whether anything "
    "collides. We also calculated the forces, the stresses (how hard the plastic is squeezed), the weight and the "
    "heat. Forces are in newtons (N). One newton is about the weight of a small apple (100 g). Almost everything "
    "passes. A few passes are thin, and some sizes are still our best current choice (we call these "
    "“provisional”). We mark them clearly. Section 4 says which test settles each one. Section 5 lists the five "
    "decisions we need from Ahaan before Phase 3, when we draw the real parts.",
)
para(doc, "**The headline numbers:**")
tbl(doc, ["Measure", "Target", "Result", "Verdict"], [
    ["Whole device weight", "≤ 1 kg",
     f"≈ {C['mass_total']} g (hand ≈ {C['mass_hand']} g + forearm ≈ {C['mass_forearm']} g; bought parts estimated)",
     "Pass"],
    ["Fingertip pinch (thumb and index)", "≥ 3 N",
     f"{C['pinch_burst'][1]}–{C['pinch_burst'][0]} N at full motor pull", "Pass"],
    ["Tripod grip (thumb, index and middle)", "≥ 8 N",
     f"{C['tripod'][1]}–{C['tripod'][0]} N at full motor pull", "Pass (thin at the rougher friction value)"],
    ["Power grip (whole hand)", "≥ 25 N", f"≈ {C['power'][1]}–{C['power'][0]} N at full motor pull", "Pass (rough)"],
    ["Thumb geometry margin", "≥ 0", f"+{C['thumb_margin']:.3f}", "Pass, by less than the model's error"],
], widths_in=[2.2, 0.8, 2.7, 1.3], together=True)
para(doc, "“Full motor pull” is a short burst of 40 N on the tendon. Each range covers two friction values we "
     "have not measured yet. Section 3 explains both.", italic=True, size=9.5)
para(doc, "**What Phase 2 settled:**")
bullets(doc, [
    "**Finger.** One design, used four times (index, middle, ring, little). Two bending joints on steel pins "
    "(the symbol Ø means diameter, so Ø3 mm is 3 mm across), and a fingertip fixed in a slight curl. It prints "
    "lying on its back, with no support material.",
    "**Thumb geometry.** Where the thumb swivels, where it clicks into place, and how long its two links are. "
    "A computer search found a thumb that can pinch (thumb against the index fingertip), grip with three "
    "fingertips (the tripod grip) and do the key grip (pressing a key or card against the side of the curled "
    "index finger). It passes by a very small margin.",
    "**Palm and wrist joint.** The palm is a frame, four knuckle blocks (one per finger) and a bolt-on thumb "
    "base. Five tubes run through the frame, each holding a tendon (the cord that pulls a finger closed). The hand "
    "bolts to the forearm with four screws from inside the forearm.",
    "**Forearm.** 230 mm long. Five motors lie across the arm in two layers, in one removable frame. The "
    "battery cells sit on top and the circuit boards underneath. At its widest point behind the wrist, the "
    "forearm is 4 mm wider and 3 mm thicker than Ahaan's own forearm.",
    "**Materials and machines.** PETG (a tough, easy-to-print plastic) on the Bambu X1E printer for the hand and "
    "shell, polycarbonate (PC, a plastic that hardly softens when warm) for the spools (the small reels that wind "
    "the tendons) and the motor frame, rubbery TPU for the fingertip pads, and aluminium plates machined by the "
    "shop teacher.",
    "**Checks.** Every CAD check of the chosen design passes. A forearm of exactly human size did not fit the "
    "motors, which is why ours swells a little behind the wrist. The calculated force, travel, stress, weight and "
    "heat checks pass, with the exceptions listed in section 3.",
])
UN(
    doc,
    "The thumb passes only by a margin smaller than the error of our computer model (a margin of 0.010 on a scale "
    "where 0 means “just passes”). If any one value is off by its tolerance, the model says it fails. So the "
    "printed thumb rig (a test piece with a real index and middle finger and swappable thumb carriers) decides the "
    "final thumb angles, not the model. Also, the pinch force with the motors only holding (not at full pull) "
    "is below the 3 N target. Section 3 explains both.",
)

# =============================================================== 2. modules
heading(doc, "2. The modules")
PT(
    doc,
    "The hand and forearm are built from five groups of parts: the finger, the thumb, the palm with its wrist "
    "joint, the drives and forearm, and the materials they are made of. Each subsection has a picture and a table "
    "of its key sizes. Every size carries a label. **Measured** means we measured it on a real person or part. "
    "**Calculated** means we worked it out from other values. **Provisional** means it is our best current choice "
    "and a test will confirm or change it. **Default** means a typical value we use until we measure our own part. "
    "All lengths are in millimetres (mm). We name directions the way a hand does: the thumb side, the "
    "little-finger side, the back of the hand and the palm side. Names such as T4 are bench tests from the team's "
    "build-stages plan. Section 4 lists them.",
)

# ---------------------------------------------------------------- 2.1 finger
heading(doc, "2.1 Finger", 2)
PT(
    doc,
    "One finger design is used for the index, middle, ring and little fingers. Each finger has a knuckle joint "
    "where it meets the palm (the MCP joint) and a middle joint (the PIP joint). Each turns on a steel pin, like a "
    "door hinge. The part beyond the middle joint is fixed in a slight curl, as on most commercial hands. One "
    "braided cord, the tendon, runs along the palm side and pulls the finger closed when a motor winds it in. A "
    "stretchy cord on the back opens the finger again. The finger prints lying on its back, so it needs no support "
    "material.",
)
figure_row(doc, [
    ("cad/finger_v1/renders/finger_0deg_iso.png", "The finger straight. The block at the back stands in for the "
     "palm during bench tests."),
    ("cad/finger_v1/renders/finger_90deg_side.png", "The same finger fully closed (both joints at 90°)."),
], width_in=2.6, aspect=1.5)
para(doc, "Files: cad/finger_v1 · study 03 (finger mechanism) · the finger block of params/odin_params.py.",
     italic=True, size=9.5)
tbl(doc, ["Size", "Value", "Status", "Note"], [
    ["Segment lengths along the straight finger",
     f"{g(P.FINGER_L_PROX)} / {g(P.FINGER_L_MID)} / {g(P.FINGER_L_TIP)} mm", PROV,
     "Knuckle pin to middle-joint pin, then to the start of the fixed curl, then to the fingertip end. Based on "
     f"Ahaan's measured finger segment ({g(P.REF_SEGMENT)} mm)."],
    ["Fixed curl of the tip", f"{g(P.FINGER_DIP_FIXED)}°", PROV, "About what commercial hands use."],
    ["Width and depth", f"Width {g(P.FINGER_W_BASE)} at the knuckle to {g(P.FINGER_W_TIP)} at the tip. Depth "
     f"(palm side to back) {g(P.FINGER_D_BASE)} / {g(P.FINGER_D_PIP)} / {g(P.FINGER_D_TIP)} mm", PROV,
     "From Ahaan's measured finger. Depth is given at the knuckle, middle joint and tip."],
    ["Joint range", "0° to 90° at each joint", PROV,
     "The parts run into each other at about 95°. In CAD there is no overlap anywhere in 0–90°."],
    ["Pins", f"Ø{g(P.PIN_D)} mm steel (3 mm across)", PROV,
     "Hole 3.0 mm where the pin is held, 3.2 mm where the joint turns (defaults until the test coupon). The holes "
     "print teardrop-shaped and are drilled round."],
    ["Tendon lever arm (moment arm): knuckle / middle joint", f"{g(P.R_MCP)} / {g(P.R_PIP)} mm", CALC,
     "How far the tendon runs from the pin. Joint turning force = tendon pull × this distance."],
    ["Fingertip end corner radius", f"{g(P.FINGERTIP_END_R)} mm", PROV,
     "Rounded so the thumb and index flat touching surfaces (the pads) meet before their corners do."],
    ["Tendon and return cord", f"Ø{g(P.TENDON_D)} mm braid, Ø{g(P.RETURN_CORD_D)} mm elastic cord", DEF,
     "Braided fishing line in the tendon. Caliper the real cord on arrival (T0)."],
    ["Tendon travel for a full close", f"{g(P.TENDON_TRAVEL)} mm", CALC,
     f"The motor is sized for this. The finger geometry needs {C['travel_finger']} mm at 90°/90°."],
    ["Tendon pull: peak at the motor / reaching the finger",
     f"{g(P.TENDON_PULL_PEAK)} N / {g(P.TENDON_PULL_FINGER)} N", PROV,
     "A short squeeze. Friction takes about a quarter on the way."],
], widths_in=[1.9, 1.5, 0.9, 2.4])

# ---------------------------------------------------------------- 2.2 thumb
heading(doc, "2.2 Thumb", 2)
PT(
    doc,
    "The thumb sits on a swivel near the thumb-side edge of the palm. It clicks between two positions. In the "
    "lateral position it lies beside the palm, for pressing a key or holding a card. In the opposed position it "
    "faces the fingers, for pinching and holding with three fingertips. A short bent arm, the carrier, joins the "
    "swivel to the thumb's knuckle. A computer search tried tens of thousands of swivel positions and angles. It "
    "kept a design that can touch the index fingertip (pinch), the index and middle fingertips together (tripod "
    "grip) and the side of the curled index finger (key grip), with the open thumb clear of the other fingers.",
)
figure_row(doc, [
    ("cad/thumb_rig_v0/renders/pinch_iso.png", "Thumb rig: the thumb (opposed stop) meeting the index fingertip "
     "in a pinch."),
    ("cad/thumb_rig_v0/renders/key_iso.png", "Thumb rig: the thumb (lateral stop) pressing on the side of the "
     "curled index finger, the key grip."),
], width_in=2.5, aspect=1.25)
para(doc, "Files: cad/thumb_rig_v0 · study 04a (thumb kinematics) · the thumb block of params/odin_params.py.",
     italic=True, size=9.5)
para(doc, "In the table, the range in brackets is how far that one value can move, with all the others held, "
     "before the model fails. A narrow range means the value must be exact. The closing path is the order and rate "
     "in which a digit's two joints bend when its tendon pulls with nothing in the way.")
tbl(doc, ["Size", "Value (range that still passes)", "Status"], [
    ["Swivel (pivot) position",
     "41.9 mm toward the thumb side of the wrist centre (41.6–42.4), 54.5 mm along the hand from the wrist "
     "(54.1–55.5), 7.5 mm toward the palm side of mid-thickness (7.1–8.1)", PROV],
    ["Swing axis (the line the thumb swings about)",
     f"Turned {d1(P.THUMB_SPLAY)}° from the hand's length toward the thumb side (21.1–21.9°) and tilted "
     f"{d1(P.THUMB_TILT)}° toward the palm (26.1–26.8°)", PROV],
    ["Carrier",
     f"{d1(P.THUMB_CARRIER_L)} mm long (6.0–6.7), bent {d1(P.THUMB_CARRIER_BEND)}° from the swing axis "
     "(16.6–19.0°)", PROV],
    ["Thumb knuckle mounting",
     f"Bending-plane twist {d1(P.THUMB_PLANE_TWIST)}° (−195.3 to −194.0°), fork angle {d1(P.THUMB_FORK_ANGLE)}° "
     "(−59.4 to −54.8°); angles as defined in study 04a", PROV],
    ["Lateral click-stop", f"{d1(P.THUMB_PHI_LATERAL)}° round the swing axis (158.0–167.4°)", PROV],
    ["Opposed click-stop",
     f"{d1(P.THUMB_PHI_OPPOSED)}° round the swing axis (37.5–38.5°, so it is built adjustable by about ±2°)", PROV],
    ["Swing from stop to stop", f"{d1(P.THUMB_DETENT_SWING)}°, the short way (the other way hits the palm)", CALC],
    ["Thumb link lengths",
     f"Knuckle pin to tip-joint pin {d1(P.THUMB_L_PROX)} mm (24.1–25.4); tip-joint pin to the end "
     f"{d1(P.THUMB_L_DIST)} mm (30.3–32.1)", PROV],
    ["Thumb joint range", f"Knuckle 0–{g(P.THUMB_ROM_MCP[1])}°, tip joint 0–{g(P.THUMB_ROM_IP[1])}°", PROV],
    ["Closing path: index / thumb",
     f"Index middle joint moves at 0.13 × the knuckle's rate (path angle {d1(P.INDEX_CLOSE_PATH_THETA)}°, "
     f"passes 6.5–8.5°). Thumb tip joint at 0.07 × the knuckle's rate (path angle "
     f"{d1(P.THUMB_CLOSE_PATH_THETA)}°, passes 0–5.7°)", PROV],
    ["Margin score", "+0.010 overall (pinch +0.01, tripod +0.09, key grip +0.03)", CALC],
], widths_in=[1.8, 4.2, 0.9])
UN(
    doc,
    "We do not know yet whether the printed thumb really pinches. The margin (+0.010) is smaller than the error of "
    "the model, which draws each link as a rounded stick, treats the palm as a box and ignores play in the joints. "
    "If one value is off by its tolerance, the model gives −0.31 (a clear fail). So the thumb rig is the real test. "
    "It has four swappable carriers, and the real thumb has an adjustable opposed stop. If no carrier pinches "
    "well, the fallback is a thumb fixed in opposition. It pinches and grips with three fingertips but cannot do "
    "the key grip.",
)

# ---------------------------------------------------------------- 2.3 palm and wrist
heading(doc, "2.3 Palm and wrist joint", 2)
PT(
    doc,
    "The palm is the part between the wrist and the knuckles. It holds the four finger knuckles and the thumb's "
    "swivel, guides five tendons from the wrist to their fingers, carries the fingertip-sensor wires, and bolts to "
    "the forearm. We build it from separate pieces. A **frame** bolts to the forearm and tapers from the thick "
    "wrist into the thinner palm. **Four knuckle blocks**, one per finger, screw onto its front. A bolt-on "
    "**thumb base** (the thenar module) holds the thumb's swivel. Each finger hangs on its own block. That is the "
    "same block the finger is tested on at the bench, so a finger comes off with two screws. Ahaan chose this "
    "layout on 24 November (decision D-029).",
)
figure_row(doc, [
    ("cad/palm_layout_v0/renders/open_opposed_from_palm.png", "The palm seen from the wrist end, the thumb in "
     "the opposed position."),
    ("cad/palm_layout_v0/renders/pinch.png", "A pinch: the thumb meets the index fingertip."),
    ("cad/palm_layout_v0/renders/key_grip.png", "The key grip: the thumb presses on the side of the curled "
     "index finger."),
], width_in=2.15, aspect=1.5)
figure_row(doc, [
    ("cad/palm_layout_v0/renders/frame_sheaths_module.png", "The palm frame with the five sheath tubes in red."),
    ("cad/palm_layout_v0/renders/knuckle_block.png", "One knuckle block. The finger's joint plate sits between "
     "the two outer plates, and a steel pin goes through all three."),
    ("cad/palm_layout_v0/renders/frame_print_pose_radial.png", "The frame as it is printed: standing on its "
     "wrist face."),
], width_in=2.15, aspect=1.0)
para(doc, "Files: cad/palm_layout_v0 · study 12 (palm and wrist) · the palm block of params/odin_params.py. "
     "This is a layout model, not print-ready parts. The real parts are drawn in Phase 3 from these positions.",
     italic=True, size=9.5)
tbl(doc, ["Size", "Value", "Status"], [
    ["Palm width and thickness", f"{g(P.PALM_WIDTH)} × {g(P.PALM_THICKNESS)} mm", PROV],
    ["Wrist end of the frame", f"{g(P.WRIST_OUTER_W)} × {g(P.WRIST_OUTER_T)} mm", MEAS],
    ["Frame shape", "Tapers from the wrist size to 77.7 × 26 mm by 35 mm along the hand. Printed standing on its "
     "wrist face, so the curved tunnels come out round", PROV],
    ["Finger spacing", f"{g(P.FINGER_PITCH)} mm between knuckle pins", PROV],
    ["Knuckle line", f"Middle finger {g(P.MCP_Y)} mm from the wrist; index and ring "
     f"{g(-P.MCP_Y_OFFSETS['index'])} mm nearer, little finger {g(-P.MCP_Y_OFFSETS['pinky'])} mm nearer", PROV],
    ["Knuckle block", f"{g(P.BLOCK_W)} mm wide, back face {g(P.BLOCK_BACK)} mm behind the knuckle pin, two "
     f"{P.BLOCK_SCREW} screws, printed on its back", PROV],
    ["Sheath (tendon tube)", f"2 × 4 mm PTFE tube in a {g(P.SHEATH_TUNNEL_D)} mm tunnel; smallest bend radius "
     f"{g(P.SHEATH_BEND_R_MIN)} mm; {g(P.SHEATH_LEAD)} mm straight at each end; {g(P.BLOCK_SOCKET_DEPTH)} mm deep "
     "socket in the block", PROV],
    ["Wrist screws", "Four M3 screws (3 mm screws) at the corners of a 47 × 29 mm rectangle (47 mm across the "
     "wrist), from inside the forearm into heat-set inserts (brass threaded sleeves melted into the plastic) in the "
     "hand's wrist face", PROV],
    ["Wrist dowels", "Two Ø3 mm locating pins (dowels), 20 mm apart, near the palm side", PROV],
    ["Wire harness slot", "16 × 3.5 mm, on the back-of-hand side, so the wires reach the knuckle blocks without "
     "crossing the tendon tubes", PROV],
    ["Printed palm weight", "≈ 115 g (frame ≈ 70, four blocks ≈ 37, thumb base and carrier ≈ 9)", CALC],
], widths_in=[1.8, 4.2, 0.9])

para(doc, "**How the tendons fan out.** Each tendon tube starts where its tendon crosses the wrist, curves "
     "gently (the least turning allowed by the 25 mm bend radius) and ends in its knuckle block. The tube takes "
     "the push and the tendon takes the pull, like a bicycle brake cable. The last column shows the share of the "
     "motor's pull that reaches the first joint, after the forearm and palm tubes and, for the thumb, its extra "
     "turns. We show two friction values because we have not measured the real friction yet. Friction is "
     "described by a number, μ (the Greek letter mu). A value of 0.1 is smooth and 0.2 is rougher.")
tbl(doc, ["Digit", "Tube length (mm)", "Total bend (°)", "Through the tube (μ 0.1 / 0.2)",
          "Motor to first joint (μ 0.1 / 0.2)"], [
    ["Index", "59.2", "42.6", "92.8 / 86.2 %", "92.1 / 84.9 %"],
    ["Middle", "59.7", "43.0", "92.8 / 86.1 %", "90.0 / 81.0 %"],
    ["Ring", "55.9", "13.2", "97.7 / 95.5 %", "95.3 / 90.7 %"],
    ["Little", "52.0", "37.8", "93.6 / 87.7 %", "91.5 / 83.6 %"],
    ["Thumb (to its stop in the frame)", "23.7", "42.0", "92.9 / 86.4 %", "86.0 / 74.6 %"],
], widths_in=[1.7, 1.1, 1.0, 1.6, 1.6])
UN(
    doc,
    "The smallest bend radius of the tube (25 mm) comes from seller listings that give 13–20 mm for 2 × 4 mm "
    "PTFE tube. We chose 1.25 times the largest. The real friction (μ) of braid in PTFE has no published value. "
    "Test T4 measures both.",
)

para(doc, "**The thumb tendon route, in words.** The thumb's tendon must run along the thumb's swing axis, so "
     "swinging the thumb does not pull on it. The route (decision D-031, proposed for this checkpoint) is:")
steps(doc, [
    "A tube from the wrist, with a 42° bend, ends at its stop in the palm frame.",
    "12 mm of free tendon runs from the tube's tip to a small ball bearing (an idler, a 683ZZ bearing) in the "
    "thumb base. It turns the tendon 44° onto the swing axis, 19 mm behind the swivel.",
    "The tendon runs along the swing axis through the hollow swivel into the carrier. Swinging the thumb now "
    "only twists the tendon. It does not change its length.",
    "It leaves the axis 4 mm behind the swivel, over the flared mouth of a PTFE liner (a 37° turn).",
    f"It winds onto a curved track, the sector, on the thumb's first link. The sector has a {g(P.THUMB_SECTOR_R)} mm "
    "radius and is centred on the thumb's knuckle pin.",
    "It runs on through the first link and the tip joint to its anchor in the thumb tip.",
])
para(doc, "**Why the sector.** The thumb's knuckle pin sits only 1.9 mm from the swing axis. A tendon coming "
     "straight off the axis would pass 1.9 mm from the pin, so it would have almost no lever. The sector gives a "
     "constant 7.5 mm lever arm, the same as a finger's. Of the motor's pull, 86 % (μ 0.1) or 75 % (μ 0.2) reaches "
     "the thumb knuckle. The thumb needs 17.7 mm of tendon travel for its full range (knuckle 7.9 mm, tip joint "
     "9.8 mm).")
para(doc, "**Thumb click-stops (decision D-030, chosen by Ahaan).** Both ends of the swing are hard stops. The "
     "opposed stop is an M3 set screw (a screw with no head) that moves the stop about 3° per turn, so the "
     "rig's ±2° can be dialled in and locked with a nut. An M4 ball plunger (a spring-loaded ball) with a strong "
     "spring (12–22 N) clicks into a notch at each stop and presses the carrier onto its stop. A small magnet in "
     "the carrier and a Hall sensor (a chip that senses a magnet) in the thumb base tell the program which stop "
     "the thumb is at. The first hand is locked in opposition with a pin. A hard pinch pushes the thumb toward "
     "the lateral stop with 13–51 N·mm of twisting force (calculated; a newton-millimetre is a force times a "
     "distance). The strong plunger should hold about 75–140 N·mm (estimate), so even against the worst case "
     "(51 N·mm) the margin is about 1.5 to 2.7 times. The rig checks it.")

# ---------------------------------------------------------------- 2.4 drives and forearm
heading(doc, "2.4 Drives and forearm", 2)
PT(
    doc,
    "The forearm is a hollow, slightly squared tube, 230 mm from the wrist to the stand mount. It holds all the "
    "motors, the battery and the electronics, so the hand itself has none. From the wrist back it has four zones. "
    "First, a service bay, where each motor's cord hooks onto the finger's cord (a coupler) and a screw sets "
    "its tightness (a tension adjuster). Second, the five motors lying across the forearm in one removable frame, "
    "the cartridge. Third, the two battery cells on top under a hatch, with the circuit boards beneath them. "
    "Fourth, an end cap with the stand mount. At its widest point behind the wrist, the forearm is 4 mm wider and "
    "3 mm thicker than Ahaan's own arm, because one motor drive is 59 mm long and lies across the arm. Ahaan "
    "allowed up to 10 mm.",
)
tbl(doc, ["Zone", "Distance from the wrist (mm)", "What is there"], [
    ["Wrist bulkhead", "0 to 5", "The forearm half of the wrist joint: four screw holes, five tube holes and a slot "
     "for the hand's wire harness."],
    ["Wrist service bay", "5 to 47", "Five tension adjusters, five couplers (each moves 25.5 mm) and the hand's "
     "12-pin wire connector. The mode switch and its light sit in the cover above."],
    ["Drive cartridge", "47 to 96", "The five drives, 15 mm apart, in two layers with a 12 mm tendon lane "
     "between them."],
    ["Firewall", "97 to 100", "A wall between the warm motors and the battery cells."],
    ["Battery and boards", "102 to 214", "Two 18650 cells on top under a hatch. The power board and logic board "
     "underneath. At the back: the battery protection board (BMS), a fuse, a power switch the program can turn off "
     "(soft-power module), the power button, a USB-C socket and a socket for the muscle-sensor cuff (the armband "
     "the sensors sit on)."],
    ["End cap", "218 to 230", "The stand mount: four M4 inserts on a 30 mm square, plus 1/4-20 inserts "
     "(camera-tripod thread)."],
], widths_in=[1.5, 1.4, 4.0])
figure_row(doc, [
    ("cad/forearm_layout_v0/renders/layout_iso.png", "The forearm with its covers on. The wrist end is at the "
     "lower right."),
    ("cad/forearm_layout_v0/renders/layout_iso_open.png", "Covers off, seen from the elbow end: end cap, "
     "battery cells, and the motor section."),
    ("cad/drive_v0/renders/drive_iso.png", "One drive: a motor (green), its tendon spool (red) and the bearing "
     "plate that carries the spool's far end."),
], width_in=2.15, aspect=1.3)
para(doc, "Files: cad/drive_v0 · cad/forearm_layout_v0 · study 10 (forearm packaging) · the forearm block of "
     "params/odin_params.py. This is a layout model, not print-ready parts.", italic=True, size=9.5)
para(doc, "**Which motor drives which digit.** The index (back-of-arm layer) and thumb (palm-side layer) motors "
     "work hardest in a pinch, so they are nearest the wrist, 56.5 mm from it. The ring (back-of-arm) and middle "
     "(palm-side) motors are 71.5 mm from the wrist, and the little-finger motor (back-of-arm) is 86.5 mm.")
tbl(doc, ["Size", "Value", "Status"], [
    ["Length, wrist to stand face", f"{g(P.FOREARM_LENGTH)} mm (Ahaan, 22 November)", PROV],
    ["Outer width × thickness", f"Wrist end {g(P.FOREARM_STATIONS[0][1])} × {g(P.FOREARM_STATIONS[0][2])} mm. "
     f"Halfway (115 mm from the wrist) {g(P.FOREARM_STATIONS[2][1])} × {g(P.FOREARM_STATIONS[2][2])} mm. Elbow end "
     f"(stand face) {g(P.FOREARM_STATIONS[3][1])} × {g(P.FOREARM_STATIONS[3][2])} mm. All three widths are "
     "measured, and so is the wrist thickness. The other two thicknesses are assumed to be 0.80 and 0.85 × "
     "the width", "Part assumed"],
    ["Swelling over the motors (45 mm from the wrist)",
     f"{g(P.FOREARM_STATIONS[1][1])} × {g(P.FOREARM_STATIONS[1][2])} mm, which is 4.0 mm wider and 3.0 mm "
     "thicker than a human forearm there", PROV],
    ["Shell", f"{g(P.SHELL_WALL)} mm walls; a palm-side tray and back-of-arm covers split just above mid-height",
     PROV],
    ["Motor spacing and layers", f"{g(P.DRIVE_PITCH)} mm apart along the arm; two layers {g(2 * P.DRIVE_LAYER_Z)} mm "
     "apart, leaving a 12 mm tendon lane", PROV],
    ["One drive, end to end", "59.1 mm (gearbox, motor, encoder and a 6 mm allowance for the plug)", DEF],
    ["Motor", f"Generic “N20” gear motor with a turn-counting sensor (encoder): {g(P.N20['body_w'])} × "
     f"{g(P.N20['body_h'])} mm section, Ø{g(P.N20['shaft_d'])} mm shaft", DEF],
    ["Spool radius", f"{g(P.SPOOL_R_OPTIONS[0])} mm (about 1:150 gearing, faster) or {g(P.SPOOL_R_OPTIONS[1])} mm "
     "(about 1:250, stronger)", PROV],
    ["Tendon pull at the spool (until test T2)", "Design pull 40 N for short bursts. Motor stall pull "
     "(the most it can pull) about 52 N (1:150 gearing) or 73 N (1:250). Holding at 25 % of stall: about 13 N or "
     "18 N", "Estimate"],
    ["Battery", f"Two 18650 cells (a standard rechargeable lithium-ion cell, Ø{g(P.CELL_18650['d'])} × "
     f"{g(P.CELL_18650['L'])} mm), removable, in a printed cradle with contacts rated at 5 A or more (D-026)", DEF],
    ["Stand mount", "1/4-20 thread plus four M4 holes on a 30 mm square. The aluminium plate is 60 × 50 × 6.35 mm. "
     "Hand pointing up is designed and tested first", PROV],
], widths_in=[1.9, 3.9, 1.1])
UN(
    doc,
    "No motor has been measured yet, so every drive size here is a typical value (Default). The biggest unknown is "
    "the plug on the motor's encoder. If it points backward, each drive grows by about 6 mm, and the forearm needs "
    "that much more width. We also assumed the forearm's thickness halfway and near the elbow. The team still has "
    "to measure it (question Q14). At the motor section the drives do not fit inside a forearm of Ahaan's exact "
    "size. That is why the forearm swells there.",
)

# ---------------------------------------------------------------- 2.5 materials
heading(doc, "2.5 Materials and machines", 2)
PT(
    doc,
    "The school has two good filament printers, a resin printer and three CNC machines (computer-driven "
    "cutters). Ahaan accepted this plan on 23 November (decision D-025). We print the real hand in PETG, a "
    "plastic that prints as easily as PLA (the common beginner's plastic) but is about twice as tough, stretches "
    "slowly under a steady load much less (“creep”), and softens at a higher temperature. Parts next to the "
    "motors use polycarbonate (PC), which hardly creeps when warm. Fingertip pads use TPU, a rubbery plastic. The "
    "only metal parts we machine are flat aluminium plates, and the shop teacher cuts those from our drawings.",
)
x1e = P.PRINTERS["X1E"]["build"]
s5 = P.PRINTERS["S5"]["build"]
tbl(doc, ["Part family", "Material", "Machine", "Why"], [
    ["Finger and thumb links, thumb carrier", P.MATERIAL["links"] + " (printed on their backs, no supports)",
     f"Bambu X1E (build volume {g(x1e[0])} × {g(x1e[1])} × {g(x1e[2])} mm)",
     "About twice as tough as PLA, much less creep, and 12 °C more heat margin."],
    ["Palm frame, knuckle blocks, thumb base", P.MATERIAL["palm"], "X1E",
     "Same material as the links, so the whole hand is one plastic."],
    ["Tendon spools and the motor frame (cartridge)", f"{P.MATERIAL['spool']} (ASA, a heat-resistant plastic, if "
     "the school has no PC)", "X1E, with its heated chamber",
     "The cord presses hard on the spool (up to about 31 MPa, megapascals, a unit of pressure) next to a warm "
     "gearbox. PC is the only common plastic that barely creeps there. The motors can reach 50–70 °C."],
    ["Forearm shell, end cap, firewall, battery cradle", P.MATERIAL["forearm_shell"],
     f"X1E, or Ultimaker S5 ({g(s5[0])} × {g(s5[1])} × {g(s5[2])} mm)",
     "Big and lightly loaded. Each 230 mm half fits either printer. We test-print one half standing on end first."],
    ["Fingertip and palm pads", "TPU 95A (a firm rubber)", "X1E", "Grip. Glued over the touch sensor."],
    ["Knuckle pins", "Bought Ø3 mm steel dowel pins", "None", "Exact size, hard, and easy to replace."],
    ["Stand plate", "6061 aluminium, 1/4 in (6.35 mm); the school's alloy is still to be checked",
     "BenchMill 6000 mill (or ShopSabre 23), run by the shop teacher",
     "It carries a constant load. Threads cut in metal do not creep. A flat plate is the easiest part to machine."],
    ["Wrist plate and motor plates", "PETG or PC first, then aluminium once the layout is proven", "X1E, then the "
     "mill", "Print first to prove the layout, then machine."],
    ["Test fixtures and the thumb rig's palm block", "PLA (with PVA, a support material that dissolves in water, "
     "for the palm block)", "X1E; the S5 for the palm block", "Geometry tests only, so the material does not "
     "matter."],
    ["Jigs, moulds, covers", "Resin", "Formlabs Form 3", "Never for parts under steady load."],
    ["Stand base", "Plywood or MDF", "ShopSabre RC8 router", "Big, cheap, no precision."],
], widths_in=[1.6, 1.7, 1.5, 2.1])
para(doc, "Still to check at school (question Q13): the aluminium's alloy and thickness, the TPU filament's "
     "diameter (the X1E needs 1.75 mm), whether PC and ASA may be printed in the classroom, and which taps and end "
     "mills we have.")

# =============================================================== 3. checks
heading(doc, "3. The checks")
PT(
    doc,
    "We checked the design two ways. CAD checks move the drawn parts through their full range and measure gaps and "
    "wall thicknesses. Calculation checks work out forces, stresses, weight and heat. We do not know the real "
    "friction of the tendon yet, so we calculate each force twice: with smooth friction (μ 0.1) and rougher "
    "friction (μ 0.2). The motors also pull at two levels. “Full pull” is a short burst of 40 N at the spool. "
    "“Holding” is the motor's steady current limit, about 25 % of its stall pull (about 18 N). Motor strength is an "
    "estimate until the motors are measured. Most checks pass. The table is honest about the ones that pass "
    "thinly or do not pass.",
)
tbl(doc, ["Check", "Result", "Target", "Pass?"], [
    ["**CAD checks**", "", "", ""],
    ["Finger motion: each finger, 0–90° at both joints (15° steps), against its own block, the neighbouring blocks, "
     "the frame and the thumb base",
     "No overlap at any step. A full fist (90°/90°) sinks the fingertip 1.9 mm into the palm face, so the palm "
     "stops the fist at about 90°/87°", "No overlap", "Yes"],
    ["Thumb at both click-stops (opposed stop at −2°, 0° and +2°), knuckle 0–60°, tip joint 0–80°, and swinging "
     "from stop to stop (27 steps), against the palm", "No overlap", "No overlap", "Yes"],
    ["Grip poses (pinch, tripod, key grip, open thumb at each stop) against the palm", "The palm touches "
     "nothing", "No overlap", "Yes"],
    ["Wall round each of the five tendon-tube tunnels", "Every tunnel keeps at least 1.6 mm of plastic. The "
     "thinnest wall between two channels is 2.0 mm (index and thumb tubes). Inside the thumb base the thinnest is "
     "1.8 mm", "At least 1.6 mm (four print lines of 0.4 mm)", "Yes"],
    ["Tendon-tube bend radius", "All five routes bend with a radius of at least 25 mm; total bend 13–43°",
     "At least 25 mm", "Yes (25 mm is itself an assumption, test T4)"],
    ["Support-free printing", "Finger parts, knuckle blocks and the frame (standing on its wrist face): no "
     "support. Thumb-base halves: about 150 mm² of surface at 40° (just under the 45° limit) to turn into a flat "
     "cut. Small leftovers: the thumb tube's stop face (14 mm²) and slivers under 0.5 mm²",
     "No supports", "Yes, with small fixes in Phase 3"],
    ["Forearm: human-sized envelope", "Does not fit at the motor section. The cartridge touches the shell and "
     "the motor leads have no room", "Everything fits", "No. Fixed by the 4 mm / 3 mm swelling (limit +10 mm)"],
    ["Forearm: with the swelling (study 10 §5)", "Shell clearances: cartridge 2.06 mm, motor ends 2.5 mm, motor "
     "leads 1.55 mm, power board 1.4 mm, cells 1.75 mm. No two parts overlap. The closest pair is the motor "
     "leads against the cartridge (0.3 mm, by design)", "Greater than 0 mm; no overlap", "Yes (tight)"],
    ["Tendons passing the motors in the tendon lane", "The ring tendon passes 0.7 mm under the index motor with "
     "the 3.0 mm spool (1.0 mm with the 3.5 mm spool). The other four clear every motor by 1.2 mm or more",
     "Greater than 0 mm", "Yes (thin)"],
    ["Thumb geometry margin (model check)", "+0.010 (pinch +0.01, tripod +0.09, key grip +0.03). One value off by "
     "its tolerance: −0.31. In the thumb rig CAD the fingertips clear each other by only 0.14 mm in pinch and "
     "0.32 mm in tripod", "0 or more", "Yes, by less than the model's error"],
    ["**Phase 2 calculation checks**", "", "", ""],
    ["Pinch force at full pull", f"{C['pinch_burst'][0]} N (μ 0.1), {C['pinch_burst'][1]} N (μ 0.2)", "≥ 3 N", "Yes"],
    ["Pinch force with the motors only holding", f"{C['pinch_hold'][0]} N (μ 0.1), {C['pinch_hold'][1]} N (μ 0.2)",
     "≥ 3 N", "No. It relies on the gearbox holding without power (test T3)"],
    ["Thumb holding that pinch", "Needs 21 N (μ 0.1) or 26 N (μ 0.2) of pull. Has 40 N at full pull and about "
     "18 N holding", "Thumb must not give way", "Yes at full pull; gives way slightly when only holding"],
    ["Tripod grip force at full pull", f"{C['tripod'][0]} N (μ 0.1), {C['tripod'][1]} N (μ 0.2)", "≥ 8 N",
     "Yes (thin at μ 0.2)"],
    ["Power grip at full pull / holding", f"≈ {C['power'][0]} N (μ 0.1), ≈ {C['power'][1]} N (μ 0.2) / about "
     f"{g(C['power_hold'][1])}–{g(C['power_hold'][0])} N holding. A rough number: it depends on where the object "
     "touches", "≥ 25 N (stretch goal 45 N)", "Yes at full pull; holding is just under 25 N"],
    ["Hold a 0.5 kg bottle", "Needs at least 20 N of squeeze (a rubber pad's grip, with a safety factor of 2). The "
     "hand gives that at full pull and about 24 N holding", "At least 20 N", "Yes"],
    ["Key press", f"{C['key_burst'][1]}–{C['key_burst'][0]} N available at full pull, "
     f"{C['key_hold'][1]}–{C['key_hold'][0]} N holding; the program limits it", "0.5–1.5 N", "Yes"],
    ["Tendon travel", f"Finger {C['travel_finger']} mm, thumb {C['travel_thumb']} mm (key grip "
     f"{C['travel_thumb_key']} mm). The forearm's couplers have {C['bay_room']} mm of room, and the braid "
     f"stretches about {C['braid_stretch']} mm at 40 N (estimate)", "Room at least equal to the travel",
     "No. No margin before the braid stretches (decision 5b)"],
    ["Stress in printed parts (steady)", "Finger joint plate on its pin 1.96 MPa; knuckle block plates 1.11; thumb "
     "carrier plates 1.67; thumb idler axle 1.66; tube end on its socket floor 4.24 (the closest to the limit). All "
     "at the 40 N full pull", "≤ 5 MPa", "Yes"],
    ["Wrist joint under a 0.5 kg load at the fingertips (forearm horizontal)", "0.89 N·m, which is 15 N on each "
     "upper screw. The frame takes 0.29 MPa across its layers", "Insert pull-out about 1000 N or more; frame "
     "limit 2.0 MPa", "Yes"],
    ["Stand plate (forearm horizontal)", "2.84 N·m, which is 47 N on each upper M4 insert. The aluminium plate "
     "sees 8.5 MPa", "Aluminium yields at about 240 MPa", "Yes"],
    ["Weight and balance", f"≈ {C['mass_total']} g (hand ≈ {C['mass_hand']} g, forearm ≈ {C['mass_forearm']} g). "
     "The balance point is 162 mm in front of the stand face. The device's own weight puts 1.29 N·m on the stand "
     "face (plus 1.55 N·m while holding the bottle)", "≤ 1000 g", "Yes (about 188 g to spare)"],
    ["Heat near the motors and drivers", "The motors touch only the PC cartridge (and later aluminium plates). "
     "The PETG shell is at least 2.5 mm away. Each motor driver (the small board that switches power to a motor) "
     "gives off about 0.08 W. The hand has no heat sources",
     "No PETG part touches a motor (PETG limit 54 °C loaded; motors up to about 70 °C)", "Yes by layout; test T11 "
     "measures it"],
], widths_in=[1.9, 2.8, 1.1, 1.2], font_size=9)
para(doc, "**What the thin and failed rows mean.**")
bullets(doc, [
    "**Holding a pinch without full power.** At the motors' steady current the pinch is 1.9–2.5 N, below the 3 N "
    "target. The hand only keeps a 3 N pinch if the gearbox holds the load without power. Test T3 measures that. "
    "If it does not hold, the program must keep a small steady electric current flowing (a holding current), and "
    "test T11 checks the heat.",
    "**Forces compared with commercial hands.** All our force targets sit below those of commercial hands "
    "(published measurements: power grip 62–77 N, tripod 11–78 N). Odin V1 is a light-duty prototype for "
    "fine-motor tasks such as typing and buttons, and our stretch goal for power grip is 45 N (decision D-021).",
])

# =============================================================== 4. provisional
heading(doc, "4. What is still provisional, and which test settles it")
PT(
    doc,
    "Every value in this document that is not measured is a best current choice. This table lists the ones that "
    "matter most, why each matters, and the test that settles it. The test numbers (T0 to T13) come from the "
    "build-stages plan (study 09). “Thumb rig”, “finger_v1 hand-pull tests” (pulling the tendon by hand and "
    "measuring) and “coupon” are test pieces already designed.",
)
tbl(doc, ["Value or assumption", "Why it matters", "How we settle it"], [
    ["Motor sizes, especially the encoder plug direction; motor strength and gearbox limit (stall pull, 1.5 kg·cm "
     "assumed)", "Sets the forearm width over the drive section, and every force in section 3",
     "T0 (calipers on arrival) and T2 (hanging weights on the spool)"],
    ["Print clearances: pin holes, tube press-fits, heat-set insert holes (M3 hole Ø4.0 × 5.5 mm)", "Joints must "
     "turn freely, and pins and inserts must stay put", "T1 clearance coupon (X1E in PETG first, then PC)"],
    ["Tendon-tube bend radius (25 mm) and tendon friction (μ 0.1–0.2)", "A kinked or dragging tube loses pull, and "
     "every force number depends on the friction", "T4: bend a tube round a 25 mm can; pull through the full path "
     "with a luggage scale"],
    ["Holding a grip without power", "The holding pinch (1.9–2.5 N) is below target without it", "T3"],
    ["Thumb opposed stop angle and every other thumb value (margin +0.010), and where the tip joint rests "
     "(best about 0.5° bent at the pinch)", "Decides whether the thumb pinches",
     "The thumb rig; the set screw adjusts ±2°; then the Phase 3 thumb link"],
    ["Index closing path (6.5–8.5°) and the return springs", "The thumb design needs the index to close this way",
     "finger_v1 hand-pull tests: film the closing path"],
    ["Click-stop holding force (estimated 75–140 N·mm; a pinch needs up to 51)", "The thumb must stay opposed "
     "under a hard pinch", "Thumb rig; the lock pin is the fallback"],
    ["Coupler travel (no margin) and braid stretch (≈ 0.8 mm, estimate)", "A coupler parked against the comb "
     "(the plate in front of the motors) stalls the motor", "T5, and mark the tendon under 40 N in T2"],
    ["Whether the finger curls the same way each time", "Repeatable grips; the one-motion linked finger is the "
     "fallback", "T5: 20 closes, fingertip spread within ±2 mm"],
    ["Forearm thickness halfway and near the elbow (assumed 0.80 / 0.85 × the width)", "The battery and board bay "
     "could be tight on a thinner arm", "Ahaan measures it (Q14)"],
    ["Heat near the motors (45 °C program limit, maybe 55 °C later); battery contacts (rated 5 A or more)",
     "PETG parts must not soften; the contacts must not drop voltage under load", "T11 (heat), T10 (contacts)"],
    ["Sensor wire tails: fingertip pads and the thumb's Hall sensor, and a way across the swing joint",
     "The wire channels in the blocks and frame are placeholders", "When the real sensors arrive; Phase 3"],
    ["Weights of bought parts and infill estimates (hand ≈ 219 g)", "The 1 kg target has about 188 g of room",
     "T0: weigh the parts; weigh the printed ones"],
    ["Bought-part prices and the real cart total", "The $350 budget", "Ahaan builds the cart (Q9, Q10)"],
    ["School checks (aluminium alloy and thickness, PC fumes, TPU diameter, taps and end mills)",
     "Decide what we can print and machine", "At school (Q13)"],
], widths_in=[2.6, 2.3, 2.0])

# =============================================================== 5. decisions
heading(doc, "5. Decisions for Ahaan before Phase 3")
PT(
    doc,
    "Five items need Ahaan's decision. For each we give the options and our recommendation. Item a is the "
    "checkpoint itself. Items b, c and d change what we draw in Phase 3. Item e changes what we order.",
)

heading(doc, "5a. Accept the Phase 2 checkpoint", 3)
para(doc, "Phase 3 starts from the sizes in this document. Accepting them does not make them final. Provisional "
     "values stay provisional until their tests (section 4). Ahaan has already chosen the palm layout (D-029) "
     "and the thumb click-stops (D-030) on 24 November. The thumb tendon route (D-031, section 2.3) is still "
     "proposed.")
bullets(doc, [
    "**Option 1:** accept the dimension set and D-031 as they stand.",
    "**Option 2:** accept the dimension set, but change the thumb tendon route first.",
    "**Option 3:** hold the checkpoint until the coupon, the finger bench tests and the thumb rig are printed and "
    "tested.",
])
DB(doc, "We recommend **option 1, accept.** The thumb rig and the bench tests can change a value later, and "
   "this document records which values are provisional. Waiting for the tests would delay the Stage 1 rig (one "
   "finger and one drive on a test block), which is the next thing to build.")

heading(doc, "5b. Coupler travel margin", 3)
para(doc, "The forearm's service bay gives each coupler 25.5 mm of travel. A finger needs exactly 25.5 mm to "
     "close fully (from the finger's CAD). The braid may also stretch about 0.8 mm under a 40 N pull (an "
     "estimate). So the finger could need about 26.3 mm against 25.5 mm of room. A coupler that runs out of room "
     "at a full fist would stall its motor.")
bullets(doc, [
    "**Option 1 (recommended):** in Phase 3, design the tendon coupler 3 mm shorter (5 mm instead of 8 mm). It "
    "gives about 3 mm more room, and nothing in the forearm moves.",
    "**Option 2:** make the service bay 3 mm longer. The drive cartridge and everything behind it move 3 mm toward "
    "the elbow. This uses most of the 4 mm of spare length at the back of the forearm.",
    "**Option 3:** wait for test T5 to measure the real travel and stretch.",
])
DB(doc, "We recommend **option 1.** It costs only a shorter coupler, and every forearm part stays where it is. "
   "We can still lengthen the bay later if T5 shows we need more.")

heading(doc, "5c. Finger return springs", 3)
para(doc, "One stretchy return cord over both finger joints makes the finger close knuckle-first. The knuckle "
     "bends almost all the way before the middle joint moves. The thumb design (study 04a) needs the index's "
     "middle joint to move at about 0.13 times the knuckle's rate (a closing path of 6.5–8.5°). With "
     "knuckle-first closing the pinch check fails (−0.12 on the margin scale).")
bullets(doc, [
    "**Option 1 (recommended):** use a separate return cord for each joint. The middle-joint cord should be "
    "about 5 to 6 times stiffer per unit of tendon lever than the knuckle's. Tune it on the finger_v1 bench "
    "tests: film the closing path and compare it with study 04a.",
    "**Option 2:** keep one shared cord and re-solve the thumb for a knuckle-first index. That is a 30–40 minute "
    "computer search. It may not find a passing thumb.",
    "**Option 3:** use the linked, one-motion finger that moves both joints along a fixed path (the fallback in "
    "decision D-014). The closing path then comes from the linkage, but the finger has more parts.",
])
DB(doc, "We recommend **option 1.** It keeps the current finger and thumb, and the bench tests give the "
   "stiffness ratio. If the tests cannot reach the closing path, options 2 and 3 are still open.")

heading(doc, "5d. Thumb tip-joint rest stop", 3)
para(doc, "With one return cord, the thumb's knuckle bends fully before its tip joint moves, so at the pinch the tip "
     "joint sits wherever its rest stop holds it. The thumb model (study 04a) scores the pinch at −0.006 with the tip "
     "joint straight, +0.019 to +0.024 with it 0.2–0.5° bent, and +0.010 at 0.9° bent (the stored design). A finger-"
     "style stop rests 2° past straight, which is outside what the model covers and probably worse. Half a degree "
     "is far below what a printer can hold (about 0.04 mm at the stop), so the stop has to be tunable.")
bullets(doc, [
    "**Option 1 (recommended):** give the thumb's tip joint a tunable rest stop (a tiny set screw or a swappable "
    "shim) in the Phase 3 thumb link, and set it on the thumb rig so the tip joint sits about 0.5° bent at the pinch.",
    "**Option 2:** a fixed stop at straight. Simpler, but the model then scores the pinch just below passing "
    "(−0.006).",
])
DB(doc, "We recommend **option 1.** It adds one small screw to one part, and the rig sets it.")

heading(doc, "5e. Add the palm's bought parts to the early-December order", 3)
para(doc, "The palm and thumb base need parts that are not on the parts list yet: strong M4 ball plungers "
     "(12–22 N springs), Ø3 × 18 mm steel dowel pins, small magnets (Ø3 × 2 mm), M3 countersunk screws, extra M3 "
     "heat-set inserts, an M3 set screw and nut, a Ø2 mm lock pin, and one more 683ZZ bearing. They are now in the "
     "parts list, which puts the base order at about $244–459, most likely about $351: about $1 over the $350 cap "
     "at the middle of the price ranges. The real cart decides.")
bullets(doc, [
    "**Option 1 (recommended):** add them to the early-December order.",
    "**Option 2:** order them later. They are cheap, but AliExpress shipping slows around Chinese New Year "
    "(6 February 2027), so a later order may arrive late.",
])
DB(doc, "We recommend **option 1.** The parts are small and cheap, and the thumb rig and Stage 1 tests need "
   "some of them.")

# =============================================================== 6. next
heading(doc, "6. What happens next")
PT(
    doc,
    "Phase 3 is the real part drawing. We start with the smallest working piece (one finger and one drive) so "
    "tests can begin as soon as the parts arrive.",
)
steps(doc, [
    "**Print the clearance coupon first** (T1, on the X1E in PETG). Its results set the hole and fit sizes for "
    "every other part.",
    "**Stage 1 rig:** one finger on its knuckle block, plus one drive. Tests T2 to T5 run on it.",
    "**Then the hand and the forearm:** the four fingers and knuckle blocks, the palm frame, the thumb and its "
    "base (with the thumb rig tests), then the shell, the cartridge and the electronics.",
    "**Order in early December** to beat the Chinese New Year slowdown (6 February 2027). Ahaan builds the cart "
    "(Q9) and says who orders and pays (Q10).",
    "**Team measurements:** Ahaan measures the forearm thickness (Q14), and the team checks the school's stock "
    "and machines (Q13).",
])

# =============================================================== 7. glossary
heading(doc, "7. Glossary")
TERMS = [
    ("18650 cell", "A standard rechargeable lithium-ion battery cell, about 18 mm across and 65 mm long."),
    ("Adjuster (tension adjuster)", "A hollow screw a tendon tube's end rests against. Turning it tightens or loosens "
     "the tendon, like a bicycle brake-cable adjuster."),
    ("ASA", "A tough, heat-resistant plastic, a cousin of ABS. Our fallback if the school has no PC."),
    ("Ball plunger / detent", "A spring-loaded ball in a screw body. It clicks into a notch (the detent) to hold a "
     "part in place."),
    ("Bulkhead", "The wall at the front of the forearm that the hand bolts to."),
    ("CAD", "Computer-aided design: drawing parts in 3D on a computer."),
    ("CNC machine (mill, router)", "A computer-driven cutter. A mill cuts metal, a router cuts wood and plastic."),
    ("Capstan friction, μ (friction coefficient)", "A cord loses pull when it slides round a curve. The loss depends "
     "on the total turn angle and on μ, a number for how rough the contact is."),
    ("Carrier (thumb)", "The short bent arm between the thumb's swivel and its knuckle."),
    ("Cartridge", "The frame that holds all five drives and lifts out of the forearm in one piece."),
    ("Centre of mass (balance point)", "The point where the device would balance on a knife edge."),
    ("Click-stop", "One of the thumb's two positions: lateral (beside the palm) or opposed (facing the fingers)."),
    ("Closing path", "The order and rate in which a finger's two joints bend when its tendon pulls freely."),
    ("Comb", "A plate at the front of the cartridge with a hole for each tendon."),
    ("Coupler", "The hook where the motor's cord joins the finger's cord, so the hand can come off."),
    ("Coupon (clearance coupon)", "A small printed plate of test holes and slots, to find which sizes fit our pins, "
     "tubes, screws and inserts."),
    ("Creep", "Slow, permanent stretching of a plastic under a steady load. It is faster when the plastic is warm."),
    ("D-, Q- and T-numbers", "Entries in the team's notes: D = a decision (D-031), Q = a question (Q14), T = a bench "
     "test (T3)."),
    ("Dowel pin", "A small, hard steel pin that lines up two parts, or acts as a hinge pin."),
    ("Drive", "One motor with its spool and bearing."),
    ("Encoder", "A magnet and sensor on the motor that count its turns, so the program knows how far the finger has "
     "moved."),
    ("Firewall", "A wall between the warm motors and the battery cells."),
    ("Fork and tongue", "The two halves of a hinge: the fork is two outer plates, and the tongue is the centre plate "
     "that sits between them. A pin goes through all three."),
    ("Frame (palm frame)", "The main palm part. It bolts to the forearm and carries the knuckle blocks and thumb base."),
    ("Gear ratio (1:150, 1:250)", "How many times the motor spins for one turn of its output. A higher ratio gives "
     "more force but less speed."),
    ("Hall sensor", "A small chip that senses a magnet. It tells the program which click-stop the thumb is at."),
    ("Harness", "A bundle of wires, here the flat 12-wire cable between the forearm and the hand."),
    ("Heat-set insert", "A brass threaded sleeve melted into a printed hole, so a screw grips metal instead of "
     "plastic."),
    ("Idler", "A small ball bearing a tendon runs over at a turn, with almost no friction."),
    ("Infill", "How much of a printed part's inside is plastic (the rest is a lattice of air). It changes weight and "
     "strength."),
    ("Jig, mould", "A printed holder that positions parts while we work, or a hollow shape we cast a rubber part in."),
    ("Knuckle block", "The palm piece that carries one finger's knuckle pin, tendon guide and the end of its tube."),
    ("Liner (PTFE liner)", "A short PTFE sleeve lining a hole or curve, so the tendon slides smoothly."),
    ("Margin score", "How far the thumb passes: 1 is comfortable, 0 is just passing, and below 0 is a fail."),
    ("MCP, PIP, IP", "Joints: MCP is a finger's knuckle, PIP its middle joint, and IP the thumb's tip joint."),
    ("Motor driver", "The small circuit board that switches electric power to a motor."),
    ("Motor leads", "The thin wires that run from a motor to the circuit board."),
    ("Moment arm (lever arm)", "How far a tendon runs from a joint's pin. Turning force (torque) = tendon pull × "
     "moment arm."),
    ("MPa (megapascal)", "A unit of stress, how hard a material is squeezed. We keep steady stress in printed "
     "plastic at or below 5 MPa."),
    ("Pinch, tripod, key grip", "Pinch: thumb against the index fingertip. Tripod: thumb against the index and middle "
     "fingertips. Key grip: thumb pressing on the side of the curled index finger."),
    ("N, N·mm, N·m", "Newton: a unit of force (about the weight of a 100 g apple). N·mm and N·m are twisting forces: "
     "force × distance."),
    ("N20 gear motor", "A small gear motor in a standard size, about 12 × 10 mm in cross-section."),
    ("PC (polycarbonate)", "A tough plastic that barely creeps when warm. It needs a heated, enclosed printer."),
    ("PETG", "A tough, easy-to-print plastic. It creeps less than PLA and softens at a higher temperature."),
    ("PLA", "The easiest printing plastic. It is brittle and softens at about 55–60 °C, so we use it only for "
     "fixtures and test pieces."),
    ("Provisional", "Our best current value. A test or a measurement will confirm or change it."),
    ("PTFE", "A very slippery plastic (the one in non-stick pans). Our tendon tubes and liners are PTFE."),
    ("PVA", "A support material for 3D printing that dissolves in water."),
    ("Return cord", "The stretchy cord on the back of a finger that opens it again."),
    ("Sector", "A curved track on the thumb's first link, centred on the knuckle pin. The tendon winds onto it for a "
     "steady lever arm."),
    ("Shell", "The printed outer skin of the forearm."),
    ("Service bay", "The first 47 mm of the forearm behind the wrist, where the couplers and adjusters are."),
    ("Set screw", "A screw with no head. Here it adjusts the thumb's opposed stop."),
    ("Sheath (tendon tube)", "The slippery 2 × 4 mm PTFE tube a tendon slides in. Its ends rest on stops: the tube "
     "takes the push and the tendon the pull."),
    ("Spool", "The small reel on the motor shaft that winds the tendon in."),
    ("Stage 1 rig", "The first test setup: one finger on its knuckle block, plus one drive."),
    ("Stall; stall pull, full pull, holding pull", "A motor pushing hard but not turning is stalled, and its current "
     "and heat are highest. Stall pull is the most the motor can pull. Full pull is the 40 N burst we design for. "
     "Holding pull is its steady pull at the current limit (about 25 % of stall)."),
    ("Support-free printing", "Shaping a part so no surface faces down steeply (steeper than 45° is fine), so it needs "
     "no throw-away supports."),
    ("Swivel, swing axis", "The thumb's pivot, and the line it swings about between the two click-stops."),
    ("Teardrop hole", "A round hole with a pointed 45° top that prints without support. We drill it round "
     "afterwards."),
    ("Tendon lane", "The 12 mm gap between the two layers of motors, where the rear motors' tendons pass the front "
     "motors."),
    ("Tendon", "The braided cord (fishing line) that pulls a finger closed when its motor winds it in."),
    ("Thumb rig", "A printed test piece with a real index and middle finger and swappable thumb carriers, used to "
     "test the thumb geometry."),
    ("Thenar module (thumb base)", "The bolt-on part of the palm that holds the thumb's swivel, the idler and the "
     "click-stop parts."),
    ("TPU", "A rubbery 3D-printing plastic. We use it for the fingertip and palm pads."),
]
TERMS.sort(key=lambda kv: kv[0].lower().replace(",", "").replace("(", ""))
tbl(doc, ["Term", "What it means"], TERMS, widths_in=[1.75, 5.15], font_size=8.5)

# tighten spacing a little: body paragraphs and the one-cell boxes (tables keep their own tight spacing)
for p in doc.paragraphs:
    if p.style.name.startswith("Heading"):
        continue
    if not p.text.strip() and not p._p.xpath(".//w:drawing"):      # the empty spacer after a table or box
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        p.paragraph_format.line_spacing = Pt(7)
        continue
    if p.paragraph_format.space_after is None:
        p.paragraph_format.space_after = Pt(3) if p.style.name.startswith("List") else Pt(6)
    p.paragraph_format.line_spacing = 1.08
for t in doc.tables:
    if len(t.rows) == 1 and len(t.columns) == 1:
        for p in t.cell(0, 0).paragraphs:
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.05

doc.core_properties.title = "Odin Pro V1 Phase 2 Checkpoint: Sizes, Layout and Checks"
doc.core_properties.author = "Odin Pro V1 team"
out = os.path.join(ROOT, "docs", "Odin_Pro_V1_Phase2_Checkpoint.docx")
save(doc, out)
print("wrote", out, "- figures:", FIG[0])
