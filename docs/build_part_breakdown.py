"""Builds the part breakdown: every part of the Odin Pro V1 device in one table.

    docs/Odin_Pro_V1_Part_Breakdown.docx

Run from the repo root:
    uv run --no-project --python 3.12 --with python-docx python docs/build_part_breakdown.py

Edit the text HERE, not in the .docx. What the script reads from the repo:
  - params/odin_params.py: MATERIAL, DENSITY, AL_STOCK_T (materials, densities, plate stock)
  - cad/palm_frame_v1/export/hand_parts.json: volume, material and fill factor of each printed hand part
    (the hand's printed masses are volume x density x fill factor)
  - cad/forearm_wrist_v1/export/wrist_report.txt: the collar and lid masses (falls back to the numbers below)
Everything else (quantities, print poses, fasteners, status) lives in the ROWS table below, one place,
copied from the cad/*/README.md files. If a README changes, change the matching row here.
Part counts and the fastener totals in the summary are added up from the ROWS table, so they cannot drift
from the table.
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "params"))

import odin_params as P  # noqa: E402
from docx.enum.section import WD_ORIENT  # noqa: E402
from docx.shared import Inches  # noqa: E402
from docx_helpers import (bullets, glossary, heading, new_document, para, plain_terms, save,  # noqa: E402
                          table, unsure_box)

OUT = os.path.join(ROOT, "docs", "Odin_Pro_V1_Part_Breakdown.docx")

# ------------------------------------------------------------------ numbers read from the repo
DENS = P.DENSITY
HAND = json.load(open(os.path.join(ROOT, "cad", "palm_frame_v1", "export", "hand_parts.json"), encoding="utf-8"))


def hand_mass(*keys):
    """Printed mass in grams of the named hand parts: CAD volume x density x fill factor (E)."""
    g = 0.0
    for k in keys:
        d = HAND[k]
        mat = P.MATERIAL.get(d["material"], d["material"])
        if mat == "PTFE":
            continue
        g += d["volume_cm3"] * DENS[mat] * d["fill"]
    return g


FINGERS = ("index", "middle", "ring", "little")
M_PROX = sum(hand_mass(f + "_proximal") for f in FINGERS) / 4
M_DIST = sum(hand_mass(f + "_distal") for f in FINGERS) / 4


def wrist_masses():
    """Collar and lid masses from the wrist report; the constants are the README's numbers."""
    collar, lid = 27.3, 13.6
    try:
        txt = open(os.path.join(ROOT, "cad", "forearm_wrist_v1", "export", "wrist_report.txt"), encoding="utf-8").read()
        m = re.search(r"collar: solid [\d.]+ g;.*?= ([\d.]+) g\.\s+lid: solid [\d.]+ g, factor [\d.]+ = ([\d.]+) g", txt)
        if m:
            collar, lid = float(m.group(1)), float(m.group(2))
    except OSError:
        pass
    return collar, lid


M_COLLAR, M_LID = wrist_masses()
M_CRADLE = 23.53 * DENS["PETG"] * 0.9          # cradle README: 23.53 cm3, fill 0.9 as in the layout model (E)
M_COUPLER = 0.0472 * DENS["PC"]                # coupler_v2 README: body 47.2 mm3, solid, in PC (tabbed digits)
M_COUPLER_INDEX = 0.0480 * DENS["PC"]          # coupler_v2 report: index body (both walls Ø2.0) 48.0 mm3
M_TAB = 0.0924 * DENS["PC"]                    # coupler_v2 report: pull tab 92.4 mm3, solid, in PC
M_SPOOL = 0.55 * DENS["PC"]                    # drive_v0 README: spools 0.54 / 0.56 cm3, solid, in PC
M_PLATE = 60 * 50 * P.AL_STOCK_T[2] / 1000 * DENS["AL6061"]    # stand plate blank, before holes (E)
# forearm printed parts not designed yet: the layout model's masses, grams (cad/forearm_layout_v0/README.md, E)
LAYOUT_G = dict(tray=87, front=37, rear=31, hatch=12, endcap=29, firewall=9, cartridge=30)

# ------------------------------------------------------------------ small parts and fasteners (key: label, kind)
FAST = {
    "csk_m2_6": ("M2 × 6 countersunk screw (cord clamp)", "f"),
    "csk_m2_12": ("M2 × 12 countersunk screw (joins the thumb module halves)", "f"),
    "csk_m3_6": ("M3 × 6 countersunk screw (knuckle cord anchor)", "f"),
    "csk_m3_8": ("M3 × 8 countersunk screw (lid 2, collar-to-tray joint 4)", "f"),
    "sh_m3_blk": ("M3 socket-head screw, knuckle block to shelf (length not final, about M3 × 6)", "f"),
    "sh_m3_10": ("M3 × 10 socket-head screw (4 wrist, 2 thumb mount)", "f"),
    "sh_m3_8": ("M3 × 8 socket-head screw (battery cradle)", "f"),
    "sh_m2_6": ("M2 × 6 socket-head screw (index block's second screw)", "f"),
    "st_m2": ("M2 self-tapping screw (about M2 × 6, length not final; the two wrist-end boards)", "f"),
    "washer": ("M3 washer Ø7 × 0.5", "f"),
    "nut_m3": ("M3 nut (thumb opposed stop)", "f"),
    "set_m3": ("M3 × 12 cup-point set screw (thumb opposed stop)", "f"),
    "set_m2": ("M2 × 3 cup-point set screw (thumb tip-joint rest stop)", "f"),
    "ins_m3": ("M3 × 5 heat-set insert", "f"),
    "ins_m4": ("M4 heat-set insert (end cap, 30 mm square)", "f"),
    "d3_18": ("Ø3 × 18 steel dowel (finger knuckle pin)", "f"),
    "d3_16": ("Ø3 × 16 steel pin (finger middle-joint pin, thumb tip-joint pin)", "f"),
    "d3_mcp": ("Ø3 × 15.2 to 18 steel pin (thumb knuckle pin)", "f"),
    "d3_10": ("Ø3 × 10 steel dowel (wrist)", "f"),
    "d3_8": ("Ø3 × 8 steel dowel (thumb idler axle)", "f"),
    "d2_4": ("Ø2 × 4 steel dowel (index coupler pin, flush)", "f"),
    "d2_6": ("Ø2 × 6 steel dowel (coupler pin for a pull tab: thumb, middle, ring, little)", "f"),
    "d2_35": ("Ø2 × 3.5 steel dowel (thumb carrier peg)", "f"),
    "d2_5": ("Ø2 × 5 steel dowel (thumb module peg)", "f"),
    "d2_12": ("Ø2 × 12 steel dowel (thumb lock pin)", "f"),
    "plunger": ("M4 ball plunger, heavy spring (thumb click-stop)", "f"),
    "bearing": ("683ZZ ball bearing, 3 × 7 × 3 (thumb idler)", "s"),
    "crimp": ("Crimp sleeve, ID 1.0 × OD 1.6 × 5 long (finger tendon loop)", "s"),
    "hall": ("A3144 Hall switch (thumb position sensor)", "s"),
    "magnet": ("N35 disc magnet Ø3 × 2 (thumb position)", "s"),
    "fsr": ("Thin-film force sensor, 7.6 mm (fingertip pad)", "s"),
}

# ------------------------------------------------------------------ module groups
MODS = ["Fingers", "Knuckle blocks", "Palm", "Thumb", "Wrist end", "Battery", "Forearm (not designed yet)",
        "Bought electronics and sensors", "Bench and test pieces"]
MOD_TEXT = {
    "Fingers": "Four identical fingers (index, middle, ring, little). Each has two printed links: the first link (proximal) and the fingertip link (distal). The fingertip joint is fixed at 20°.",
    "Knuckle blocks": "Each finger hangs on its own small block, which screws onto a shelf of the palm frame. The index block is a variant with one insert and one M2 screw, because the thumb swings through the space beside it.",
    "Palm": "One big printed frame: bolts to the forearm, holds the four blocks and the thumb base, and carries the tunnels for the tendon tubes and wires.",
    "Thumb": "The thumb base (the thenar module, two halves), the carrier it swings on (two glued pieces), a free pulley and the two thumb links. Taken out sideways without taking the hand apart.",
    "Wrist end": "The forearm's wrist end: the collar (the wall the hand bolts to, plus the floor and side walls of the service bay) and the lid (top of the bay, with the mode switch and the light). The five couplers live in the bay: four have a pull tab on their pin and index has a plain pin pushed out with a 1.5 mm hex key (the mechanical release).",
    "Battery": "A printed tray that holds the two 18650 cells and four spring or button contacts.",
    "Forearm (not designed yet)": "Parts that exist only as simple blocks in the layout model (`cad/forearm_layout_v0`). Their masses are the layout's estimates (E) and will change when the parts are really drawn. Two things block the design: the motors have not been measured (T0) and the forearm's thickness halfway and near the elbow has not been measured (Q14).",
    "Bought electronics and sensors": "Bought parts that are not fasteners. Counts are per device (one hand and one forearm) and leave out spares; the order quantities are in the parts list (`docs/Odin_Pro_V1_Parts_List.xlsx`). None of them are designed or printed by us, but they set the sizes of the printed parts around them.",
    "Bench and test pieces": "Pieces that test the design but are not part of the finished device. The coupon comes first of all.",
}

# status words
S_READY = "Ready to print"
S_COUPON = "Ready once the coupon is done"
S_ND = "Not designed yet: waits on T0 / Q14"


def R(mod, part, qty, n, mat, pose, takes, stage, file, status, mass=None, printed=True, scope="device"):
    """One row. n = number of pieces per device (for the tallies); mass = grams per piece (E); takes = list of
    (fastener key, count per piece) tuples to be counted, and plain strings for things that are not counted."""
    return dict(mod=mod, part=part, qty=qty, n=n, mat=mat, pose=pose, takes=takes, stage=stage, file=file,
                status=status, mass=mass, printed=printed, scope=scope)


X1E_PETG = "PETG, Bambu X1E"
X1E_PC = "PC, Bambu X1E"

ROWS = [
    # ---------------------------------------------------------------- fingers (cad/finger_v2)
    R("Fingers", "Proximal link (first link)", "4 (index, middle, ring, little)", 4, X1E_PETG,
      "On its back, as exported. No supports. Drill the pin holes round: 3.0 in the lugs (press fit), 3.2 in the tongues.",
      [("csk_m2_6", 1), ("d3_16", 1), "2 PTFE liner stubs 1 × 2 mm, 3 mm long", "return cords (elastic, 0.8 to 1.0 mm)", "tendon (PE braid 0.47 mm)"],
      "1 (one on the rig), 2 (all four)", "cad/finger_v2/export/proximal_print.stl", S_COUPON, mass=M_PROX),
    R("Fingers", "Distal link (fingertip link)", "4", 4, X1E_PETG,
      "On its back, as exported. No supports. Drill the Ø3.2 tongue holes round.",
      [("csk_m2_6", 1), ("fsr", 1), "1 PTFE liner stub 1 × 2 mm, 3 mm long", "tendon knot in the cone pocket (glue drop)"],
      "1, 2", "cad/finger_v2/export/distal_print.stl", S_COUPON, mass=M_DIST),
    R("Fingers", "Fingertip and palm pads (TPU)", "not set", 0, "TPU 95A, Bambu X1E (school stock, 1.75 mm to be checked)",
      "not drawn yet", [], "2", "none", "Not designed yet (the pocket for the force sensor is already in the distal link)",
      mass=None, printed=False),
    # ---------------------------------------------------------------- knuckle blocks
    R("Knuckle blocks", "Knuckle block, plain", "3 (middle, ring, little)", 3, X1E_PETG,
      "On its back, as exported. No supports. Drill the dowel's teardrop hole round to 3.0.",
      [("ins_m3", 2), ("sh_m3_blk", 2), ("d3_18", 1), ("csk_m3_6", 1), "1 PTFE liner stub 1 × 2 mm, 3 mm long", "2 × 4 mm PTFE sheath into the rear socket (cut square)", "return cord (MCP)"],
      "1 (one on the rig), 2", "cad/knuckle_block_v1/export/knuckle_block_print.stl", S_COUPON,
      mass=hand_mass("block_middle")),
    R("Knuckle blocks", "Knuckle block, index variant", "1", 1, X1E_PETG,
      "On its back, as exported. No supports. The thumb-side insert is left out; the M2 pilot is not drilled (the screw cuts its own thread).",
      [("ins_m3", 1), ("sh_m3_blk", 1), ("sh_m2_6", 1), ("d3_18", 1), ("csk_m3_6", 1), "1 PTFE liner stub 1 × 2 mm", "2 × 4 mm PTFE sheath", "return cord (MCP)"],
      "2", "cad/palm_frame_v1/export/knuckle_block_index_print.stl", S_COUPON, mass=hand_mass("block_index")),
    # ---------------------------------------------------------------- palm
    R("Palm", "Palm frame", "1", 1, X1E_PETG,
      "Standing on its wrist face (77.0 mm tall). No supports. Dowel holes Ø3.0 x 7: ream if tight. Nothing else is drilled or tapped.",
      [("ins_m3", 6), ("d3_10", 2), "5 × 2 × 4 mm PTFE sheaths into the tunnels (4 fingers + thumb)", "12-pin hand plug and harness through the harness slot", "(the 4 wrist screws are counted with the collar)"],
      "2", "cad/palm_frame_v1/export/frame_print.stl", S_COUPON, mass=hand_mass("frame")),
    # ---------------------------------------------------------------- thumb
    R("Thumb", "Thenar module, half A", "1", 1, X1E_PETG,
      "Lying on its split face. No supports. Drill the Ø3 axle hole and the Ø2 peg hole round; tap the plunger hole M4 (3.3 drill) from the rear.",
      [("d3_8", 1), ("bearing", 1), ("d2_5", 1), ("plunger", 1), ("hall", 1), ("sh_m3_10", 1), ("washer", 1)],
      "2", "cad/thumb_v1/export/thenar_module_a_print.stl", S_COUPON, mass=hand_mass("thenar_module_a")),
    R("Thumb", "Thenar module, half B", "1", 1, X1E_PETG,
      "Lying on its split face. No supports.",
      [("csk_m2_12", 2), ("sh_m3_10", 1), ("washer", 1)],
      "2", "cad/thumb_v1/export/thenar_module_b_print.stl", S_COUPON, mass=hand_mass("thenar_module_b")),
    R("Thumb", "Thumb module settings (shared by both halves)", "1 set", 1, "bought",
      "not printed", [("set_m3", 1), ("nut_m3", 1), ("set_m2", 1), ("d2_12", 1), "(the README does not say which half takes the set screws)"],
      "2", "cad/thumb_v1/README.md", "Bought parts (new purchases: plunger and set screws)", printed=False),
    R("Thumb", "Thumb carrier", "1", 1, X1E_PETG,
      "On its flat back face (the glued joint), knuckle up. No supports. Drill the Ø3 pin hole through both lugs to 3.0.",
      [("d3_mcp", 1), "tendon through the carrier's slot", "MCP return cord (knot in the cone at the hub's back)"],
      "2", "cad/thumb_v1/export/carrier_print.stl", S_COUPON, mass=hand_mass("carrier")),
    R("Thumb", "Carrier spigot piece", "1", 1, X1E_PETG,
      "Standing on its flange's joint face, spigot up. No supports. Glued to the carrier with epoxy.",
      [("d2_35", 2), ("magnet", 1), "1 × 2 mm PTFE liner, about 8 mm, flared onto the bell mouth"],
      "2", "cad/thumb_v1/export/carrier_spigot_print.stl", S_COUPON, mass=hand_mass("carrier_spigot")),
    R("Thumb", "Thumb pulley", "1", 1, X1E_PC, "Flat. No supports. Drill the bore to Ø3.2. PC because the bore takes about 9 MPa at the 40 N burst.",
      [], "2", "cad/thumb_v1/export/thumb_pulley_print.stl", S_COUPON, mass=hand_mass("thumb_pulley")),
    R("Thumb", "Thumb proximal link", "1", 1, X1E_PETG,
      "On its back, as the finger links. No supports. Pin holes as finger_v2 (3.2 in the tongues, 3.0 in the lugs).",
      [("csk_m2_6", 2), ("d3_16", 1), "3 mm PTFE liner stub", "elastic cords (1.0 mm MCP, 2 strands IP)"],
      "2", "cad/thumb_v1/export/thumb_proximal_print.stl", S_COUPON, mass=hand_mass("thumb_proximal")),
    R("Thumb", "Thumb distal link", "1", 1, X1E_PETG,
      "On its back. No supports.",
      [("csk_m2_6", 1), ("fsr", 1)],
      "2", "cad/thumb_v1/export/thumb_distal_print.stl", S_COUPON, mass=hand_mass("thumb_distal")),
    # ---------------------------------------------------------------- wrist end
    R("Wrist end", "Collar (bulkhead + bay floor and walls)", "1", 1, X1E_PETG,
      "Standing on its wrist face (47.0 mm tall). No supports. The 0.4 mm chamfer round the bed edge is deliberate. Ream the two Ø3.2 dowel holes if tight.",
      [("ins_m3", 2), ("sh_m3_10", 4), ("washer", 4), ("csk_m3_8", 4), ("st_m2", 2), "12-pin PH header on a 37 × 7.5 perfboard (the hand's plug mates with it)", "forearm harness (12 × 28 AWG)", "(the collar's 4 joint screws go into the tray's inserts)"],
      "3 (test-fit on the printed palm frame earlier)", "cad/forearm_wrist_v1/export/collar_print.stl", S_COUPON, mass=M_COLLAR),
    R("Wrist end", "Lid (top half of the bay)", "1", 1, X1E_PETG,
      "Standing on its front edge (42.0 mm tall). No supports.",
      [("csk_m3_8", 2), ("st_m2", 2), "6 × 6 sealed tactile switch (8 mm overall)", "3 mm bicolour LED", "26 × 14 perfboard and a 4-pin PH pair"],
      "3", "cad/forearm_wrist_v1/export/lid_print.stl", S_COUPON, mass=M_LID),
    R("Wrist end", "Tendon coupler body (thumb, middle, ring, little)", "4 (one per digit); 1 more on the Stage 1 rig", 4, X1E_PC,
      "Standing on its bottom, slot up, brim on, 0.12 mm layers, 100 % infill. No supports. Drill the near wall (the tab's side) Ø2.0 and the far wall Ø2.2; mark which is which for each digit. Print several on one brim (the bevelled foot is only 6 mm²). (PETG is fine for the rig's coupler.)",
      [("d2_6", 1), ("crimp", 1), "drive tendon's loop is a knot (no part)", "thin cyanoacrylate for the tab"],
      "1 (rig), 3", "cad/coupler_v2/export/coupler_print.stl", S_COUPON, mass=M_COUPLER),
    R("Wrist end", "Coupler pull tab (the pin's tab)", "4 (one per tabbed digit); 1 more on the Stage 1 rig", 4, X1E_PC,
      "Lying flat, brim recommended (21 mm² footprint). No supports; one 0.5 mm bridge. Drill the Ø2.0 bore (blind, 2.0 deep). The pin is pressed in with a drop of cyanoacrylate.",
      ["the coupler's Ø2 × 6 pin (counted with the body)"],
      "1 (rig), 3", "cad/coupler_v2/export/tab_print.stl", S_COUPON, mass=M_TAB),
    R("Wrist end", "Index coupler body (no tab)", "1; the rig uses a tabbed body", 1, X1E_PC,
      "As the other bodies: on its bottom, slot up, brim on. Drill both walls Ø2.0 (snug or press fit). The pin is a plain Ø2 × 4, flush with both faces, pushed out 3 mm with a 1.5 mm hex key from the thumb side.",
      [("d2_4", 1), ("crimp", 1), "drive tendon's loop is a knot (no part)"],
      "3", "cad/coupler_v2/export/coupler_index_print.stl", S_COUPON, mass=M_COUPLER_INDEX),
    # ---------------------------------------------------------------- battery
    R("Battery", "Battery cradle (2 × 18650)", "1", 1, X1E_PETG,
      "Standing on its bottom, as exported. No supports, no brim. 0.12 to 0.2 mm layers, 4 perimeters, 20 to 25 % infill. Slicer hole compensation at 0.",
      [("sh_m3_8", 2), ("washer", 2), "2 × spring contact + 2 × button contact (at least 5 A, solder tab)", "silicone wire 24 AWG, thin tap wire, 10 k thermistor bead", "2 ribbons for pulling cells out", "(the 2 M3 inserts it screws into belong to the future tray)"],
      "3", "cad/battery_cradle_v1/export/cradle_print.stl", "Ready once the coupon is done and the contacts are bought and calipered", mass=M_CRADLE),
    # ---------------------------------------------------------------- forearm, not designed
    R("Forearm (not designed yet)", "Palmar tray (the forearm's palm-side shell)", "1", 1, X1E_PETG,
      "not drawn yet. It must carry two tongues (6 mm thick) that reach into the collar, and two bosses under the cradle's tabs.",
      [("ins_m3", 4), ("ins_m3", 2)], "3", "cad/forearm_layout_v0/export/shell_palmar_tray.step (layout block only)", S_ND, mass=LAYOUT_G["tray"]),
    R("Forearm (not designed yet)", "Front cover", "1", 1, X1E_PETG, "not drawn yet", [], "3",
      "cad/forearm_layout_v0/export/shell_front_cover.step (layout block only)", S_ND, mass=LAYOUT_G["front"]),
    R("Forearm (not designed yet)", "Rear cover", "1", 1, X1E_PETG, "not drawn yet", [], "3",
      "cad/forearm_layout_v0/export/shell_rear_cover.step (layout block only)", S_ND, mass=LAYOUT_G["rear"]),
    R("Forearm (not designed yet)", "Battery hatch (with foam)", "1", 1, X1E_PETG, "not drawn yet", [], "3",
      "cad/forearm_layout_v0/export/battery_hatch.step (layout block only)", S_ND, mass=LAYOUT_G["hatch"]),
    R("Forearm (not designed yet)", "Firewall (between the drive bay and the battery)", "1", 1, X1E_PETG, "not drawn yet", [], "3",
      "cad/forearm_layout_v0 (layout block only)", S_ND, mass=LAYOUT_G["firewall"]),
    R("Forearm (not designed yet)", "End cap", "1", 1, X1E_PETG,
      "not drawn yet. 4 inserts on a 30 mm square (`STAND_BOLT_SQUARE`), plus 1/4\"-20 tripod inserts in its end face and palmar face as a fallback without the plate (study 10 §9).",
      [("ins_m4", 4), "2 × 1/4\"-20 threaded inserts (fallback tripod mounts)"], "3", "cad/forearm_layout_v0/export/end_cap.step (layout block only)", S_ND, mass=LAYOUT_G["endcap"]),
    R("Forearm (not designed yet)", "Drive cartridge (frame holding the five drives, with the comb)", "1", 1, X1E_PC,
      "not drawn yet. PC first; aluminium plates (about 63 g) once the motors are measured.",
      ["5 drives (motor, spool, bearing)"], "3", "cad/forearm_layout_v0/export/drive_cartridge.step (layout block only)", S_ND, mass=LAYOUT_G["cartridge"]),
    R("Forearm (not designed yet)", "Drive spool (size A r3.0 for 1:150 motors, B r3.5 for 1:250)", "5", 5, X1E_PC,
      "Upright, hub end down; 0.12 to 0.16 mm layers, 100 % infill. No supports. (The spool exists as a design in `cad/drive_v0`; which size and motor ratio wait on test T2.)",
      ["Ø3 × 8 stub axle pressed in the spool's end", "1 × 683ZZ bearing per drive (pillar in the cartridge)"],
      "1 (rig), 3", "cad/drive_v0/export/spool_B_r3.5_print.stl", "Design exists; waits on T0 (motor) and T2 (size)", mass=M_SPOOL),
    R("Forearm (not designed yet)", "Stand plate (6061 aluminium, machined by the shop teacher)", "1", 1, "6061-T6 aluminium plate, machined (not printed)",
      "2.5D plate, 60 × 50 mm. 4 × M4 countersunk holes on the 30 mm square, one 1/4\"-20 tapped hole in the centre.",
      ["4 × M4 × 12 flat-head screws into the end cap's M4 inserts (M4 × 14 if the stock is 8 mm)", "tripod or stand head (Q14b)"], "3",
      "cad/stand_plate_v1/export/stand_plate.step (drawing: stand_plate_drawing.pdf; DXF: stand_plate.dxf)",
      "Designed: model, drawing and DXF ready for the shop teacher; stock thickness (Q13) and the end cap's insert positions still to check", mass=M_PLATE, printed=False),
    # ---------------------------------------------------------------- bought electronics (counts per device, no spares)
    R("Bought electronics and sensors", "N20 gearmotor with Hall encoder", "5 (one per digit)", 0, "bought",
      "not printed", ["sits in the drive cartridge; 2 × M1.6 × 4 screws each on the gearbox face"], "1", "research/calcs/bom.py", "On the parts list; size not measured (T0)", printed=False),
    R("Bought electronics and sensors", "ESP32-S3 DevKit", "1", 0, "bought", "not printed", [], "1", "research/calcs/bom.py", "On the parts list", printed=False),
    R("Bought electronics and sensors", "DRV8833 motor driver module", "5 (one per motor)", 0, "bought", "not printed", [], "1", "research/calcs/bom.py", "On the parts list", printed=False),
    R("Bought electronics and sensors", "INA226 current and voltage sensor", "1", 0, "bought", "not printed", [], "1", "research/calcs/bom.py", "On the parts list", printed=False),
    R("Bought electronics and sensors", "CD74HC4067 mux (reads the fingertip force sensors)", "1", 0, "bought", "not printed", [], "2", "research/calcs/bom.py", "On the parts list", printed=False),
    R("Bought electronics and sensors", "EMG muscle-sensor modules and electrodes", "2 sites", 0, "bought", "not printed", ["sensor cuff, snap electrodes"], "1", "research/calcs/bom.py", "On the parts list (T6 decides if they are good enough)", printed=False),
    R("Bought electronics and sensors", "Thin-film force sensors, 7.6 mm", "5 (one per fingertip; E)", 0, "bought", "not printed", ["glued in the pad pockets"], "2", "research/calcs/bom.py", "On the parts list (6 bought)", printed=False),
    R("Bought electronics and sensors", "Vibration motor (haptic feedback)", "1", 0, "bought", "not printed", [], "2", "research/calcs/bom.py", "On the parts list", printed=False),
    R("Bought electronics and sensors", "18650 cells (unprotected, flat-top)", "2", 0, "bought", "not printed", ["drop into the battery cradle"], "3", "research/calcs/bom.py", "On the parts list (4 bought: 2 spare)", printed=False),
    R("Bought electronics and sensors", "2S battery protection board (BMS), fuse, soft-power module, NTC thermistor", "1 each", 0, "bought", "not printed", ["behind the cells, forearm (layout)"], "3", "research/calcs/bom.py", "On the parts list", printed=False),
    R("Bought electronics and sensors", "Power button, USB-C socket, 8-pin GX12 cuff socket", "1 each", 0, "bought", "not printed", ["near the elbow end, y -206 (layout)"], "3", "research/calcs/bom.py", "On the parts list", printed=False),
    # ---------------------------------------------------------------- bench and test pieces (not part of the device)
    R("Bench and test pieces", "Print-tolerance coupon: plate", "1 (print in PETG first, then PC)", 0, "PETG first, then PC, Bambu X1E",
      "Flat, block at the back, as exported. No supports. 0.2 mm layers, 3 walls, 20 % infill. Do not scale it; slicer hole compensation at 0. About 1 hour, 20 to 25 g (estimate).",
      ["test items: 2 and 3 mm pins, 2 and 4 mm PTFE, M2 and M3 screws, M3 inserts, braid"], "0 (T1)", "cad/coupon/export/coupon_plate.stl", S_READY, scope="bench"),
    R("Bench and test pieces", "Print-tolerance coupon: loose tabs (row H)", "2", 0, "PETG, Bambu X1E", "One lying flat, one standing, as exported. No supports.", [], "0 (T1)",
      "cad/coupon/export/coupon_tabs.stl", S_READY, scope="bench"),
    R("Bench and test pieces", "Drive test block (holds one N20 motor)", "1", 0, "PC, Bambu X1E",
      "Lying on its base, brim on, door closed, dry the PC first. 0.2 mm layers, 4 walls, 40 % infill. No supports. Ream the Ø5.2 boss hole and Ø1.8 screw holes.",
      ["4 × M3 × 10 screws to the deck", "683ZZ bearing", "Ø3 × 8 stub axle", "2 × M1.6 × 4 screws", "2 zip ties"], "1", "cad/drive_v0/export/drive_block_print.stl", "Ready once the coupon (PC) is done and one motor is measured (T0)", scope="bench"),
    R("Bench and test pieces", "Drive spools A and B (test both)", "1 each", 0, "PC, Bambu X1E", "Upright, hub end down. 0.12 to 0.16 mm layers, 100 % infill. No supports.",
      ["Ø3 × 8 stub axle each"], "1", "cad/drive_v0/export/spool_A_r3.0_print.stl, spool_B_r3.5_print.stl", "Ready once the coupon (PC, row C) is done and one motor is measured (T0)", scope="bench"),
    R("Bench and test pieces", "Stage 1 rig deck", "1", 0, "PETG preferred (PLA works), Bambu X1E",
      "On its bottom, as exported (70.3 × 184.6 mm). No supports. 0.2 mm layers, 4 walls, 25 to 40 % infill. Drill the comb bore Ø2.05 and the bulkhead hole Ø2.2 round.",
      ["4 × M3 × 10 (drive), 2 × M3 × 8 countersunk (block), 6 × M3 × 12 countersunk (rails)", "1 × 2 mm PTFE liner stub, 4 long", "2 × 4 mm PTFE sheath, 75.2 mm"], "1", "cad/stage1_rig_v0/export/deck_print.stl", S_COUPON, scope="bench"),
    R("Bench and test pieces", "Stage 1 rig rails (left, right)", "2", 0, "PLA (fixtures only), Bambu X1E", "On their foot, as exported. 3 walls, 15 % infill. No supports.",
      ["C-clamps, kitchen scale (pan 30 mm tall or less)"], "1", "cad/stage1_rig_v0/export/rail_left_print.stl, rail_right_print.stl", S_READY, scope="bench"),
    R("Bench and test pieces", "Rig's finger, knuckle block and coupler", "1 each", 0, "PETG, Bambu X1E", "As the hand's parts (finger_v2 links, knuckle_block_v1, a tabbed coupler_v2 with its tab and a Ø2 × 6 pin).",
      [], "1", "see Fingers, Knuckle blocks, Wrist end", S_COUPON, scope="bench"),
    R("Bench and test pieces", "Thumb test rig: palm block", "1", 0, "PLA (geometry test), Ultimaker S5 with PVA supports",
      "Back (flat side with the tab) down. Needs supports under the forks; soluble PVA on the S5 is best, tree supports otherwise. About 35 to 40 g (E).",
      ["2 × Ø3 × 20 pins (index and middle knuckles)", "3 × M3 × 8 to 10 screws", "C-clamp"], "2 (question U13)", "cad/thumb_rig_v0/export/palm_block_print.stl", "Ready once the coupon is done (it tests the thumb geometry, so the real thumb may replace it)", scope="bench"),
    R("Bench and test pieces", "Thumb test rig: carriers (opposed 38.1°, opposed -2° and +2°, lateral)", "4", 0, "PETG, Bambu X1E", "Peg down, brim on. No supports.",
      [], "2", "cad/thumb_rig_v0/export/carrier_*_print.stl", S_COUPON, scope="bench"),
    R("Bench and test pieces", "Thumb test rig: thumb links, plus 2 finger_v1 fingers (index, middle)", "2 + 4", 0, "PETG, Bambu X1E", "On their backs. No supports.",
      ["4 × Ø3 × 16 pins"], "2", "cad/thumb_rig_v0/export/thumb_*_print.stl, cad/finger_v1/export/*_print.stl", S_COUPON, scope="bench"),
    R("Bench and test pieces", "Older test pieces and layout models (not printed any more)", "-", 0, "none",
      "`cad/finger_v0` (needs supports; replaced by finger_v1 and then finger_v2), `cad/palm_layout_v0` and `cad/forearm_layout_v0` (layout models, not printable)",
      [], "-", "cad/finger_v0, cad/palm_layout_v0, cad/forearm_layout_v0", "Kept for reference only", printed=False, scope="bench"),
]

# ------------------------------------------------------------------ the check that the data table is internally sound
for r in ROWS:
    assert r["mod"] in MODS, r["part"]
    for t in r["takes"]:
        if isinstance(t, tuple):
            assert t[0] in FAST, t


def takes_text(takes):
    out = []
    for t in takes:
        if isinstance(t, tuple):
            if t[1] == 0:
                continue
            out.append(f"{t[1]} × {FAST[t[0]][0]}")
        else:
            out.append(t)
    return "; ".join(out) if out else "nothing"


def tally(rows, kind):
    d = {}
    for r in rows:
        for t in r["takes"]:
            if isinstance(t, tuple) and FAST[t[0]][1] == kind:
                d[t[0]] = d.get(t[0], 0) + t[1] * r["n"]
    return d


HAND_MODS = ("Fingers", "Knuckle blocks", "Palm", "Thumb")
WB_MODS = ("Wrist end", "Battery")
FUT = "Forearm (not designed yet)"


def rows_in(mods):
    return [r for r in ROWS if r["mod"] in mods]


def build():
    doc = new_document(
        "Odin Pro V1: Part Breakdown",
        "Every part of the device in one table: what it is made of, how it prints, what it takes, and where it stands",
        "Made by docs/build_part_breakdown.py from the part files in cad/, params/odin_params.py and the parts list. "
        "E = estimate. DEFAULT = a typical value that nobody has measured yet.")
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = sec.page_height, sec.page_width
    sec.left_margin = sec.right_margin = Inches(0.6)
    sec.top_margin = sec.bottom_margin = Inches(0.7)

    plain_terms(doc, "This is the checklist of the whole device. Each row is one part: how many we need, what it is made of, "
                "how to lay it on the printer, which screws, pins and bought parts it takes, which build stage needs it, "
                "which file to print and whether it is ready. The parts are grouped by module (fingers, knuckle blocks, palm, "
                "thumb, wrist end, battery, forearm, bought electronics, bench pieces). The summary at the end counts the printed "
                "parts by material, adds up their weight and lists the screws and pins by type. Nothing has been printed yet: "
                "almost every part waits on the print-tolerance coupon, because the hole sizes are still typical values.")

    heading(doc, "How to read the table", 1)
    bullets(doc, [
        "**Material and printer.** Almost everything is PETG on the school's Bambu X1E (decision D-025). PC is used next to the "
        "warm motors and for the thumb pulley. PLA is only for fixtures. \"Bought\" means we do not print it.",
        "**Print pose.** How the part lies on the printer bed. \"As exported\" means the STL file is already turned the right way. "
        "\"No supports\" means no extra support plastic is needed (the designs were checked for that).",
        "**Takes.** The screws, pins, inserts and other bought parts that go into or onto this part, with the number per piece. "
        "Plain items (cords, tubing) are listed without a number.",
        "**Build stage** (from study 09). 0 = print and measure the coupon, 1 = one finger on a test rig, 2 = the whole hand on a stand, "
        "3 = forearm and battery, 4 = strap-on version (only if there is time; no parts of its own yet).",
        "**Status.** \"Ready to print\" = print it now. \"Ready once the coupon is done\" = the CAD is finished and checked, but its "
        "hole sizes are DEFAULT values until the coupon (test T1) is printed and measured. \"Waits on T0\" = we must measure the real "
        "bought part first. \"Not designed yet\" = only a simple block in the layout model exists.",
        "**File.** The print file (STL) from the part's `cad/` folder; the STEP file with the same name is in the same `export/` folder.",
    ])

    heading(doc, "The parts, module by module", 1)
    header = ["Part", "Qty per device", "Material and printer", "Print pose and supports", "Fasteners and bought parts it takes",
              "Build stage", "File", "Status"]
    widths = [1.25, 0.7, 0.95, 1.8, 2.3, 0.6, 1.2, 1.0]
    for m in MODS:
        heading(doc, m, 2)
        para(doc, MOD_TEXT[m], italic=True, size=10)
        rows = [[r["part"], r["qty"], r["mat"], r["pose"], takes_text(r["takes"]), r["stage"], r["file"], r["status"]]
                for r in ROWS if r["mod"] == m]
        table(doc, header, rows, widths_in=widths, font_size=8)
        if m == "Palm":
            para(doc, "The four wrist screws and their washers go through the collar into the frame's four inserts; they are counted "
                 "in the Wrist end table. The two Ø3 × 10 dowels are counted here (6 mm into the frame, 4 mm into the collar).",
                 size=9.5, italic=True)

    # ------------------------------------------------------------------ summary
    heading(doc, "Summary", 1)
    plain_terms(doc, "The counts below are added up from the table above. The hand is complete in CAD. The wrist end, the battery "
                "cradle, the couplers and the spools are designed too. The rest of the forearm is not designed yet, so its numbers "
                "are layout estimates (E) and are shown apart.")

    # printed parts by material
    heading(doc, "Printed parts by material", 2)
    def count(mods, mat_key, printed_only=True):
        n = 0
        for r in rows_in(mods):
            if r["printed"] and r["scope"] == "device" and mat_key in r["mat"]:
                n += r["n"]
        return n

    hand_petg, hand_pc = count(HAND_MODS, "PETG"), count(HAND_MODS, "PC,")
    wb_petg, wb_pc = count(WB_MODS, "PETG"), count(WB_MODS, "PC,")
    # the spools (drive_v0 design, 5 PC) sit in the forearm group, but exist as a design
    spools = [r for r in ROWS if r["part"].startswith("Drive spool")][0]
    fut_rows = [r for r in rows_in((FUT,)) if r["printed"] and not r["part"].startswith("Drive spool")]
    fut_petg = sum(r["n"] for r in fut_rows if "PETG" in r["mat"])
    fut_pc = sum(r["n"] for r in fut_rows if "PC," in r["mat"])
    rows = [
        ["PETG, Bambu X1E", hand_petg, wb_petg, fut_petg, hand_petg + wb_petg, f"{hand_petg + wb_petg + fut_petg}"],
        ["PC, Bambu X1E", hand_pc, f"{wb_pc} (couplers and tabs) + {spools['n']} (spools)", fut_pc,
         hand_pc + wb_pc + spools["n"], f"{hand_pc + wb_pc + spools['n'] + fut_pc}"],
        ["TPU 95A (pads)", "not set", "-", "-", "not set", "not set"],
        ["6061 aluminium (stand plate, machined)", "-", "-", 1, "-", "1"],
    ]
    table(doc, ["Material", "Hand (designed)", "Wrist end, battery, couplers, spools (designed)",
                "Forearm, not designed yet", "Designed so far", "Whole device"], rows,
          widths_in=[2.2, 1.2, 2.4, 1.5, 1.2, 1.2], font_size=9)
    para(doc, "Counts are printed pieces, not rows. The five spools are counted with the couplers because their design exists "
         "(`cad/drive_v0`), although which size is used waits on test T2. The bench and test pieces are not counted.", size=9.5, italic=True)

    # printed mass
    heading(doc, "Printed mass (grams, estimates)", 2)
    para(doc, "Mass = CAD volume × density × a fill factor (how full of plastic the print is; the fill factors are estimates, E). "
         "Hand numbers are read from `cad/palm_frame_v1/export/hand_parts.json` and `params/odin_params.py`.", size=10)

    def mass_of(rows_):
        return sum((r["mass"] or 0) * r["n"] for r in rows_ if r["printed"] and r["scope"] == "device")
    m_fingers = mass_of(rows_in(("Fingers",)))
    m_blocks = mass_of(rows_in(("Knuckle blocks",)))
    m_palm = mass_of(rows_in(("Palm",)))
    m_thumb = mass_of(rows_in(("Thumb",)))
    m_hand = m_fingers + m_blocks + m_palm + m_thumb
    m_wrist = M_COLLAR + M_LID
    m_coup = M_COUPLER * 4 + M_COUPLER_INDEX + M_TAB * 4
    m_spools = M_SPOOL * 5
    m_built = m_hand + m_wrist + M_CRADLE + m_coup + m_spools
    rows = [
        ["Fingers: 4 × (proximal + distal)", f"{m_fingers:.1f}"],
        ["Knuckle blocks: 3 plain + the index variant", f"{m_blocks:.1f}"],
        ["Palm frame", f"{m_palm:.1f}"],
        ["Thumb: module halves, carrier, spigot, pulley, two links", f"{m_thumb:.1f}"],
        ["**Hand, printed parts**", f"**{m_hand:.1f}**"],
        ["Wrist end: collar + lid", f"{m_wrist:.1f}  ({M_COLLAR:.1f} + {M_LID:.1f})"],
        ["Battery cradle (fill 0.9, as in the layout model)", f"{M_CRADLE:.1f}"],
        ["5 couplers and 4 pull tabs (PC)", f"{m_coup:.1f}"],
        ["5 drive spools (PC)", f"{m_spools:.1f}"],
        ["**Hand and forearm parts built so far**", f"**{m_built:.1f}**"],
    ]
    table(doc, ["Group", "Printed mass, g"], rows, widths_in=[5.0, 2.0], font_size=9.5)
    fut = LAYOUT_G
    fut_total = sum(fut.values())
    para(doc, f"Forearm parts not designed yet, layout estimates (E): tray {fut['tray']}, front cover {fut['front']}, rear cover "
         f"{fut['rear']}, battery hatch {fut['hatch']}, end cap {fut['endcap']}, firewall {fut['firewall']}, drive cartridge in PC "
         f"{fut['cartridge']} = {fut_total} g. **Do not add this to the numbers above.** The layout's tray and front cover include "
         f"the first 47 mm of the forearm, which the collar and lid now replace (the layout's share of that stretch is 42.9 g, "
         f"against {m_wrist:.1f} g for the real collar and lid). The stand plate blank (60 × 50 × {P.AL_STOCK_T[2]} mm of 6061, "
         f"before its holes; the thickness is DEFAULT until the stock is calipered, Q13) weighs about {M_PLATE:.0f} g.", size=10)

    # fasteners
    heading(doc, "Fasteners and small bought parts, by type and count", 2)
    para(doc, "Counted per device from the \"takes\" column (one hand, the wrist end and the battery cradle), without spares. "
         "The last column is what the not-yet-designed forearm will add (inserts for the tray and end cap).", size=10)
    th = tally(rows_in(HAND_MODS), "f")
    tw = tally(rows_in(WB_MODS), "f")
    tf = tally(rows_in((FUT,)), "f")
    keys = [k for k in FAST if FAST[k][1] == "f" and (th.get(k) or tw.get(k) or tf.get(k))]
    rows = [[FAST[k][0], th.get(k, "-"), tw.get(k, "-"), (th.get(k, 0) + tw.get(k, 0)) or "-", tf.get(k, "-")] for k in keys]
    table(doc, ["Type", "Hand", "Wrist end + battery", "Total designed", "Future forearm"], rows,
          widths_in=[5.0, 0.8, 1.3, 1.2, 1.2], font_size=9)
    ths, tws = tally(rows_in(HAND_MODS), "s"), tally(rows_in(WB_MODS), "s")
    ks = [k for k in FAST if FAST[k][1] == "s" and (ths.get(k) or tws.get(k))]
    rows = [[FAST[k][0], ths.get(k, "-"), tws.get(k, "-")] for k in ks]
    para(doc, "Other small bought parts that sit on printed parts (not fasteners):", size=10)
    table(doc, ["Part", "Hand", "Wrist end + battery"], rows, widths_in=[5.0, 1.0, 1.5], font_size=9)
    bullets(doc, [
        "**Cords and tubes, no count yet:** elastic cord (0.6, 0.8, 1.0, 1.2 mm reels to tune the finger return cords), PE braid tendon "
        "(0.47 mm), 2 × 4 mm PTFE sheath (4 fingers + thumb, cut lengths from the palm routes), 1 × 2 mm PTFE liner stubs "
        "(4 per finger counting the block, plus the thumb's).",
        "**Tools:** fishing crimping pliers, hex keys 1.5, 2.0 and 2.5 mm, a soldering iron for the heat-set inserts, an M4 hand tap "
        "(3.3 mm drill) for the thumb's plunger hole if the school has none. For the couplers: thin cyanoacrylate glue (the four pull tabs), optional dry PTFE spray (the pins) and a 1.5 mm hex key kept with the hand (index's pin).",
        "**Spares:** the parts list orders more than these counts (spare inserts, screws, sleeves, cells).",
    ])

    heading(doc, "What is not known yet", 1)
    unsure_box(doc, "Every hole size in every printed part is a DEFAULT until the coupon (T1) is printed and measured, and "
               "every bought-part size is a typical value until it is calipered (T0). The M3 block-screw length (about M3 × 6) and "
               "the M2 self-tapping screw length for the wrist boards are not final. The cradle's contacts must be bought and "
               "calipered before its first print. The tray, covers, hatch, end cap, firewall and cartridge wait on T0 (motor "
               "sizes) and Q14 (forearm thickness). Masses are CAD volumes times estimated fill factors (E), so the real prints "
               "will weigh differently.")

    heading(doc, "Where the numbers come from", 2)
    bullets(doc, [
        "Quantities, print poses and bought parts: the README of each part in `cad/` (finger_v2, knuckle_block_v1, palm_frame_v1, "
        "thumb_v1, forearm_wrist_v1, coupler_v2, battery_cradle_v1, drive_v0, stage1_rig_v0, thumb_rig_v0, coupon, forearm_layout_v0).",
        "Printed hand masses: `cad/palm_frame_v1/export/hand_parts.json`, with density and material from `params/odin_params.py`.",
        "Collar and lid masses: `cad/forearm_wrist_v1/export/wrist_report.txt`. Cradle, coupler and spool masses: their READMEs' volumes.",
        "Build stages and tests: `research/trade-studies/09-build-stages-and-tests.md`. Order quantities: `docs/Odin_Pro_V1_Parts_List.xlsx`.",
    ])

    heading(doc, "Glossary", 1)
    glossary(doc, [
        ("Module", "A group of parts that belong together (fingers, palm, thumb, and so on)."),
        ("Printed part / bought part", "A printed part is made on a 3D printer from our files. A bought part (screw, pin, motor) is ordered."),
        ("PETG", "The plastic most parts are printed in. Strong and slightly flexible; it softens at about 70 °C."),
        ("PC (polycarbonate)", "A harder plastic that stays strong when warm. Used next to the motors and for the thumb pulley."),
        ("PLA", "An easy plastic that softens at about 57 °C. Used only for fixtures that carry no heat or lasting load."),
        ("TPU", "A rubbery plastic, used for soft fingertip and palm pads."),
        ("X1E", "The Bambu X1E, the school's 3D printer with a heated closed chamber. Ultimaker S5 is the second printer."),
        ("Print pose", "How a part is turned on the printer bed. A good pose avoids support plastic and puts the layers along the load."),
        ("Support", "Extra plastic printed under an overhang and pulled off afterwards. We design parts so they need none."),
        ("Fill factor / infill", "How much of a part's inside is plastic. 1.0 is solid; our hollow-ish prints are 0.45 to 0.8 (an estimate, E)."),
        ("Coupon", "A small test plate with holes of many sizes. We print it first to learn which hole size fits a pin or a screw."),
        ("T0, T1 ... T13", "The numbered tests in the plan. T0 is measuring every bought part when it arrives. T1 is the coupon. T2 to T5 test one finger and one drive."),
        ("Q13, Q14", "Open questions for the team. Q13: the school's aluminium stock and tools such as taps. Q14: the forearm's thickness and the stand we will use."),
        ("Build stage", "0 = coupon and measuring, 1 = one finger on a test rig, 2 = whole hand on a stand, 3 = forearm and battery, 4 = strap-on (optional)."),
        ("DEFAULT / E", "DEFAULT is a typical value nobody has measured yet. E is an estimate. Both are replaced when we measure."),
        ("Heat-set insert", "A small threaded brass sleeve pushed into a printed hole with a hot soldering iron. It gives the plastic a strong metal thread."),
        ("Self-tapping screw", "A screw that cuts its own thread into a plain printed hole (the pilot hole)."),
        ("Countersunk screw", "A screw with a cone-shaped head that sits flush in a cone-shaped seat. Here it also pinches elastic cords."),
        ("Dowel", "A smooth steel pin. In the fingers it is the hinge pin; at the wrist it fixes the hand's position."),
        ("Knuckle block", "The small printed piece that carries one finger's knuckle hinge and the end of its tendon tube."),
        ("Palm frame", "The big printed piece that is the palm: it bolts to the forearm and holds the blocks and the thumb base."),
        ("Thenar module", "The thumb's base, printed in two halves that close round the swinging part. It lifts out sideways for service."),
        ("Carrier", "The part the thumb hangs on; it turns between two click-stops (beside the index, or facing the fingers)."),
        ("Tendon, sheath", "The tendon is the thin braided cord that pulls a finger closed. The sheath is the PTFE tube it slides in, like a bicycle brake cable."),
        ("Coupler", "A tiny printed U-shaped holder with a steel pin that joins a finger's tendon to its drive tendon in the wrist bay."),
        ("Pull tab", "A small flat printed plate with a ring hole, glued on the end of a coupler's pin. Pulling it 3 mm frees both tendon loops (the mechanical release). Index's coupler has no tab: its plain pin is pushed out with a 1.5 mm hex key."),
        ("Crimp sleeve", "A short metal tube squeezed with pliers to make a loop in the end of the finger tendon."),
        ("Collar, lid, bulkhead", "The collar is the printed wall the hand bolts to (the bulkhead) plus the bay's floor and sides. The lid covers the bay."),
        ("Cradle", "The printed tray that holds the two battery cells and their metal contacts."),
        ("Cartridge, comb", "The cartridge is the frame that holds the five motor drives. The comb is its front plate with one hole per tendon."),
        ("Return cord", "Elastic cord on the back of a finger that opens it again when the tendon lets go."),
        ("Teardrop hole", "A round hole with a pointed top so it prints on its side without support. Drilled round afterwards if it matters."),
    ])
    return doc


if __name__ == "__main__":
    d = build()
    save(d, OUT)
    # short console summary (ASCII only)
    n_rows = len(ROWS)
    n_printed = sum(1 for r in ROWS if r["printed"] and r["scope"] == "device" and r["n"])
    n_pieces = sum(r["n"] for r in ROWS if r["printed"] and r["scope"] == "device")
    print("wrote", OUT, "rows:", n_rows, "printed part types (device):", n_printed, "printed pieces:", n_pieces)
