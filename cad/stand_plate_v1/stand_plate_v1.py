"""Stand plate v1: the 6061 aluminium plate the shop teacher machines (D-025; study 10 section 9, study 11 section 5).

PROVISIONAL (Phase 3). A 60 x 50 mm plate, 1/4 in (6.35 mm) thick (DEFAULT until the school's stock is calipered, Q13):
  - 4 x M4 clearance holes on the 30 mm bolt square, countersunk (90 deg) on the TRIPOD face so that face stays flat. The
    flat-head screws go through the plate into M4 inserts in the future end cap;
  - one 1/4"-20 UNC hole through the centre, drilled with the #7 tap drill (5.105 mm) and tapped by hand, for a tripod;
  - a 45 deg edge break all round (deburr by hand) and R4 outside corners.
It is a 2.5D part (rule 19f): one outline and through holes, all cut from the tripod face.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/stand_plate_v1/stand_plate_v1.py
Importing this file builds nothing. Running it builds the plate, runs the checks, and writes
    export/stand_plate.step, export/stand_plate.dxf (outline and holes for CAM), export/plate_report.txt.
The dimensioned drawing (PDF + PNG) is made by stand_plate_drawing.py from the same numbers.

Part frame: origin at the DATUM CORNER of the tripod face, x along the 60 mm side, y along the 50 mm side, z out of the
tripod face (the plate fills z = -T .. 0; the face that sits on the end cap is at z = -T). Every size is read from
params/odin_params.py (the "stand plate, Phase 3" block and STAND_BOLT_SQUARE).
"""

import math
import os
import sys

from build123d import (Align, Axis, Box, Cone, Cylinder, GeomType, Pos, Solid, chamfer, export_step, fillet)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
import odin_params as P  # noqa: E402

# ------------------------------------------------------------------ sizes from params
W, H, T = P.STAND_PLATE_W, P.STAND_PLATE_H, P.STAND_PLATE_T
CR = P.STAND_PLATE_CORNER_R
EB = P.STAND_EDGE_BREAK
SQ = P.STAND_BOLT_SQUARE
M4_D = P.STAND_M4_CLEAR
CSK_D = P.STAND_CSK["d"]
CSK_HALF = math.radians(P.STAND_CSK["angle"] / 2)
TAP_D = P.STAND_TAP_DRILL
TAP_CH_D = P.STAND_TAP_CHAMFER_D
TAP_MAJOR = P.STAND_TAP_MAJOR
PITCH_1420 = 25.4 / 20                          # 1/4"-20: 1.27 mm per turn
CX, CY = W / 2, H / 2                           # plate centre (also the tapped hole)
BOLTS = [(CX + sx * SQ / 2, CY + sy * SQ / 2) for sx in (-1, 1) for sy in (-1, 1)]
CSK_DEPTH = (CSK_D / 2 - M4_D / 2) / math.tan(CSK_HALF)        # 2.45
TAP_CH_DEPTH = (TAP_CH_D / 2 - TAP_D / 2)                      # 0.7475 (90 deg)
OVER = 0.1                                      # cutters overshoot the faces by this (no coplanar faces in the cuts)


def cone_z(z0, r0, z1, r1):
    """Solid cone frustum from z0 (radius r0) up to z1 (radius r1), axis on the origin's z line."""
    return Pos(0, 0, z0) * Cone(r0, r1, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def build_plate():
    """The plate: datum corner at the origin, tripod face at z = 0, end-cap face at z = -T."""
    plate = Box(W, H, T, align=(Align.MIN, Align.MIN, Align.MAX))
    plate = fillet(plate.edges().filter_by(Axis.Z), CR)
    flat = [e for e in plate.edges() if e.bounding_box().size.Z < 1e-6]     # outline edges of both faces
    plate = chamfer(flat, EB)

    # 4 x M4 clearance, countersunk on the tripod face (z = 0), edge break on the end-cap face (z = -T)
    r4 = M4_D / 2
    for (x, y) in BOLTS:
        hole = Pos(x, y, -T / 2) * Cylinder(r4, T + 2 * OVER)
        csk = Pos(x, y, 0) * cone_z(-CSK_DEPTH, r4, OVER, CSK_D / 2 + OVER * math.tan(CSK_HALF))
        brk = Pos(x, y, 0) * cone_z(-T - OVER, r4 + EB + OVER, -T + EB, r4)
        plate = plate - hole - csk - brk

    # 1/4"-20 tapped hole through the centre: tap-drill hole, 90 deg countersink on both ends
    rt, rc = TAP_D / 2, TAP_CH_D / 2
    plate = plate - Pos(CX, CY, -T / 2) * Cylinder(rt, T + 2 * OVER)
    plate = plate - Pos(CX, CY, 0) * cone_z(-TAP_CH_DEPTH, rt, OVER, rc + OVER)
    plate = plate - Pos(CX, CY, 0) * cone_z(-T - OVER, rc + OVER, -T + TAP_CH_DEPTH, rt)
    plate.label = "stand_plate_v1"
    return plate


def build_screw(dk=None, head_top_z=None, xy=None):
    """An M4 flat-head screw (head cone + shank), seated in the first bolt hole's countersink, for the flush check.
    dk = head diameter; head_top_z = z of the head's top (default: cones touching); xy = hole centre (default: BOLTS[0])."""
    xy = xy if xy is not None else BOLTS[0]
    dk = dk if dk is not None else P.STAND_M4_HEAD["dk"]
    k = (dk - 4.0) / 2                       # a 90 deg head cone from dk down to the 4 mm shank
    if head_top_z is None:
        head_top_z = -(CSK_D - dk) / 2 / math.tan(CSK_HALF)     # the two cones coincide
    L = P.STAND_SCREW[1]
    head = cone_z(head_top_z - k, 2.0, head_top_z, dk / 2)
    shank = Pos(0, 0, head_top_z - k) * Cylinder(2.0, L - k, align=(Align.CENTER, Align.CENTER, Align.MAX))
    return Pos(xy[0], xy[1], 0) * (head + shank)


# ------------------------------------------------------------------ 2D outline and hole data (DXF, drawing)
def outline_points():
    """Closed outline as (x, y, bulge) vertices, counter-clockwise from the datum corner side (DXF polyline)."""
    b = math.tan(math.radians(90) / 4)       # 90 deg corner arc
    return [(CR, 0, 0), (W - CR, 0, b), (W, CR, 0), (W, H - CR, b), (W - CR, H, 0), (CR, H, b), (0, H - CR, 0), (0, CR, b)]


def write_dxf(path):
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    doc.units = 4                            # millimetres
    doc.header["$MEASUREMENT"] = 1
    for name, colour in (("OUTLINE", 7), ("HOLE_M4_THRU", 3), ("HOLE_TAP_DRILL_5.105", 1), ("CSK_TRIPOD_FACE_D9.4", 5),
                         ("TAP_CHAMFER_D6.6", 6), ("DATUM", 8), ("NOTES", 8)):
        doc.layers.add(name, color=colour)
    msp = doc.modelspace()
    msp.add_lwpolyline([(x, y, 0, 0, b) for (x, y, b) in outline_points()], format="xyseb", close=True,
                       dxfattribs={"layer": "OUTLINE"})
    for (x, y) in BOLTS:
        msp.add_circle((x, y), M4_D / 2, dxfattribs={"layer": "HOLE_M4_THRU"})
        msp.add_circle((x, y), CSK_D / 2, dxfattribs={"layer": "CSK_TRIPOD_FACE_D9.4"})
    msp.add_circle((CX, CY), TAP_D / 2, dxfattribs={"layer": "HOLE_TAP_DRILL_5.105"})
    msp.add_circle((CX, CY), TAP_CH_D / 2, dxfattribs={"layer": "TAP_CHAMFER_D6.6"})
    msp.add_line((-3, 0), (3, 0), dxfattribs={"layer": "DATUM"})
    msp.add_line((0, -3), (0, 3), dxfattribs={"layer": "DATUM"})
    note = ("STAND PLATE V1, 6061-T6, THICKNESS %.2f (CALIPER THE STOCK). VIEW FROM THE TRIPOD FACE; DATUM = LOWER-LEFT "
            "CORNER (0,0). M4 holes: D%.1f thru, 90 DEG CSK D%.1f on the tripod face. Centre: 1/4-20 UNC thru, drill D%.3f (#7)."
            % (T, M4_D, CSK_D, TAP_D))
    msp.add_text(note, height=1.5, dxfattribs={"layer": "NOTES", "insert": (0, -8)})
    doc.saveas(path)


# ------------------------------------------------------------------ checks
def rrect_margin(px, pz, half_w, half_t, r):
    """Distance (mm, positive = inside) from point (px, pz) to a rounded rectangle centred on the origin."""
    qx, qz = abs(px) - (half_w - r), abs(pz) - (half_t - r)
    d = math.hypot(max(qx, 0), max(qz, 0)) + min(max(qx, qz), 0) - r
    return -d


def plate_outline_samples(n=60):
    """Points round the plate outline (plate centred on the origin), straight sides and corner arcs."""
    pts = []
    hx, hy = W / 2, H / 2
    for i in range(n + 1):
        t = i / n
        pts += [(-hx + CR + t * (W - 2 * CR), -hy), (-hx + CR + t * (W - 2 * CR), hy),
                (-hx, -hy + CR + t * (H - 2 * CR)), (hx, -hy + CR + t * (H - 2 * CR))]
        a = t * math.pi / 2
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts.append((sx * (hx - CR + CR * math.cos(a)), sy * (hy - CR + CR * math.sin(a))))
    return pts


def ctr(face):
    """Centre of a face's bounding box (a full round face's axis; Face.center() is off the axis for a face with a seam)."""
    bb = face.bounding_box()
    return ((bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2)


def run_checks(plate):
    """Returns a list of (section, text lines, ok) and a dict of numbers."""
    out = []
    num = {}

    def add(title, lines, ok):
        out.append((title, lines, ok))

    # 1. solid, size, mass
    vol = plate.volume
    mass = vol / 1000 * P.DENSITY["AL6061"]
    blank = W * H * T / 1000 * P.DENSITY["AL6061"]
    bb = plate.bounding_box()
    ok = plate.is_valid and abs(bb.size.X - W) < 1e-6 and abs(bb.size.Y - H) < 1e-6 and abs(bb.size.Z - T) < 1e-6
    add("1. Solid, size, mass", [
        "valid solid: %s; %d faces, %d edges" % (plate.is_valid, len(plate.faces()), len(plate.edges())),
        "bounding box %.3f x %.3f x %.3f mm (target %.2f x %.2f x %.3f), z from %.3f to %.3f" % (
            bb.size.X, bb.size.Y, bb.size.Z, W, H, T, bb.min.Z, bb.max.Z),
        "volume %.1f mm3; mass %.1f g at %.2f g/cm3 (6061); the plain blank is %.1f g" % (vol, mass, P.DENSITY["AL6061"], blank),
        "the plate stays on the stand: it is not counted in the device's ~800 g (study 10 section 10)"], ok)
    num["mass"] = mass

    # 2. holes read back from the model: positions, diameters, bolt square
    cyl = [f for f in plate.faces() if f.geom_type == GeomType.CYLINDER]
    m4 = sorted([(round(ctr(f)[0], 3), round(ctr(f)[1], 3), round(f.radius * 2, 3)) for f in cyl
                 if abs(f.radius - M4_D / 2) < 1e-6])
    tap = [f for f in cyl if abs(f.radius - TAP_D / 2) < 1e-6]
    xs = sorted({p[0] for p in m4})
    ys = sorted({p[1] for p in m4})
    square_x, square_y = xs[-1] - xs[0], ys[-1] - ys[0]
    centred = all(abs((xs[0] + xs[-1]) / 2 - CX) < 1e-6 and abs((ys[0] + ys[-1]) / 2 - CY) < 1e-6 for _ in [0])
    ok = (len(m4) == 4 and len(tap) == 1 and abs(square_x - P.STAND_BOLT_SQUARE) < 1e-6
          and abs(square_y - P.STAND_BOLT_SQUARE) < 1e-6 and centred)
    add("2. Holes read back from the model; bolt square", [
        "M4 clearance holes found: %d (diameter %.2f); centres from the datum corner: %s" % (
            len(m4), M4_D, ", ".join("(%.2f, %.2f)" % (p[0], p[1]) for p in m4)),
        "bolt square from the model: %.3f x %.3f mm; STAND_BOLT_SQUARE = %.1f; square centred on the plate: %s" % (
            square_x, square_y, P.STAND_BOLT_SQUARE, centred),
        "tap-drill hole found: %d, diameter %.3f (#7 = 0.201 in), centre (%.2f, %.2f)" % (
            len(tap), TAP_D, ctr(tap[0])[0], ctr(tap[0])[1])], ok)

    # 3. walls (rule 19f: >= 1.5 mm). Every hole at its WIDEST diameter (the countersink rim on the tripod face).
    rim4, rimt = CSK_D / 2, TAP_CH_D / 2
    edge_w = lambda x, y: min(x, W - x, y, H - y)
    w_edge4 = min(edge_w(x, y) - rim4 - EB for (x, y) in BOLTS)
    w_edget = edge_w(CX, CY) - rimt - EB
    w_44 = SQ - 2 * rim4                                        # neighbours along a side of the square
    w_4t = math.hypot(SQ / 2, SQ / 2) - rim4 - rimt             # bolt hole to the tapped hole
    # M4 clearance hole (not the rim) to the edge, on the end-cap face where there is no countersink
    w_edge4_cap = min(edge_w(x, y) - M4_D / 2 - EB for (x, y) in BOLTS)
    wmin = min(w_edge4, w_edget, w_44, w_4t, w_edge4_cap)
    add("3. Walls (rule 19f: at least 1.5 mm), holes at their widest, edge break taken off", [
        "countersink rim to the nearest plate edge: %.2f mm (hole centre %.1f from the edge = %.1f x the M4 diameter)" % (
            w_edge4, min(edge_w(x, y) for (x, y) in BOLTS), min(edge_w(x, y) for (x, y) in BOLTS) / 4.0),
        "M4 hole (end-cap face, no countersink) to the nearest edge: %.2f mm" % w_edge4_cap,
        "countersink rim to the next countersink along the square: %.2f mm" % w_44,
        "countersink rim to the tapped hole's chamfer: %.2f mm" % w_4t,
        "tapped hole's chamfer to the nearest edge: %.2f mm" % w_edget,
        "smallest wall %.2f mm (limit 1.5)" % wmin,
        "the countersinks are %.2f deep; %.2f mm of full-diameter hole remains below them" % (CSK_DEPTH, T - CSK_DEPTH)],
        wmin >= 1.5)
    num["wall_min"] = wmin

    # 4. machining rules
    n_conc = 0   # the outline is convex (a rounded rectangle), the holes are round: no inside corner in the outline
    add("4. Machining (rule 19f)", [
        "outline: a rectangle with R%.1f outside corners: no inside (concave) corner, so CNC_MIN_INSIDE_R = %.1f never limits it "
        "(and R%.1f is above it anyway)" % (CR, P.CNC_MIN_INSIDE_R, CR),
        "pockets: none. Every hole is round and goes straight through: drill, or mill from the tripod face; 2.5D, no flip needed "
        "except for deburring the end-cap face",
        "thickness %.3f = the calipered stock (AL_STOCK_T[2], DEFAULT)" % T], n_conc == 0 and CR >= P.CNC_MIN_INSIDE_R)

    # 5. screws sit flush or below the tripod face
    lines, ok5 = [], True
    for label, dk in (("max-size ISO 10642 head", P.STAND_M4_HEAD["dk"]), ("small head (DIN 7991-like)", 8.0)):
        screw = build_screw(dk)
        common = (plate & screw).volume
        k = (dk - 4.0) / 2
        top = -(CSK_D - dk) / 2 / math.tan(CSK_HALF)
        sbb = screw.bounding_box()
        lines.append("%s, dk %.2f: head top %.2f mm %s the tripod face; overlap with the plate %.3f mm3" % (
            label, dk, abs(top), "below" if top < 0 else "ABOVE", common))
        ok5 = ok5 and top <= 1e-9 and common < 0.5 and sbb.max.Z <= 1e-9 and dk <= CSK_D
    sb = build_screw().bounding_box()
    reach = -T - sb.min.Z                 # how far the tip is past the end-cap face
    lines += ["M4 x %.0f screw (overall length, head included): its tip reaches %.2f mm past the end-cap face of the plate; an "
              "insert of %.1f mm (assumed, top flush with the cap face) is fully engaged, i.e. %.1f x the screw diameter, and "
              "the tip is %.2f mm past the insert's end in the hole's spare depth (the cap is %.0f thick)" % (
                  P.STAND_SCREW[1], reach, P.STAND_INSERT_L, min(reach, P.STAND_INSERT_L) / 4.0,
                  max(reach - P.STAND_INSERT_L, 0), P.END_CAP_T),
              "countersink diameter %.1f vs head %.2f: the head fits with %.2f mm to spare on the diameter" % (
                  CSK_D, P.STAND_M4_HEAD["dk"], CSK_D - P.STAND_M4_HEAD["dk"])]
    add("5. M4 heads flush or below the tripod face", lines, ok5)
    num["head_below"] = -(CSK_D - P.STAND_M4_HEAD["dk"]) / 2 / math.tan(CSK_HALF)

    # 6. thread depth = plate thickness
    tap_faces = [f for f in plate.faces() if f.geom_type in (GeomType.CYLINDER, GeomType.CONE)
                 and abs(ctr(f)[0] - CX) < 1e-3 and abs(ctr(f)[1] - CY) < 1e-3 and f.bounding_box().size.X < TAP_CH_D + 0.01]
    zmin = min(f.bounding_box().min.Z for f in tap_faces)
    zmax = max(f.bounding_box().max.Z for f in tap_faces)
    through = not plate.is_inside((CX, CY, -T / 2)) and not plate.is_inside((CX, CY, -T + 0.05)) and not plate.is_inside((CX, CY, -0.05))
    full = T - 2 * TAP_CH_DEPTH
    ok6 = abs((zmax - zmin) - T) < 1e-6 and through
    add("6. Tapped hole: thread depth = plate thickness", [
        "tap-drill cylinder + the two 90 deg chamfers span z %.3f to %.3f = %.3f mm; plate thickness %.3f; open all the way through: %s" % (
            zmin, zmax, zmax - zmin, T, through),
        "1/4\"-20 UNC: pitch %.3f mm, %.2f turns through the full thickness; %.2f turns in the full-diameter part between the "
        "two chamfers (chamfer %.2f deep each end)" % (PITCH_1420, T / PITCH_1420, full / PITCH_1420, TAP_CH_DEPTH),
        "tap drill %.3f mm = #7; thread major %.2f; the chamfer dia %.1f sits just over the major (protects the first thread)" % (
            TAP_D, TAP_MAJOR, TAP_CH_D),
        "a tripod screw longer than %.2f mm comes out of the end-cap face into the cap: leave room or an insert there" % T], ok6)

    # 7. the plate against the forearm's end face
    (y_end, w_end, t_end) = P.FOREARM_STATIONS[-1]
    r_end = P.FOREARM_CORNER_FRAC * t_end
    wall = P.SHELL_WALL
    pts = plate_outline_samples()
    m_out = min(rrect_margin(x, z, w_end / 2, t_end / 2, r_end) for (x, z) in pts)
    m_in = min(rrect_margin(x, z, w_end / 2 - wall, t_end / 2 - wall, r_end - wall) for (x, z) in pts)
    m_x = w_end / 2 - W / 2
    m_z = t_end / 2 - H / 2
    bolt_in = min(rrect_margin(x - CX, y - CY, w_end / 2 - wall, t_end / 2 - wall, r_end - wall) for (x, y) in BOLTS)
    ok7 = m_in > 0
    add("7. Plate against the end face (study 10 section 9)", [
        "end section at y = %.0f: %.1f wide x %.1f thick, outer corner radius %.2f (FOREARM_STATIONS, FOREARM_CORNER_FRAC); "
        "shell wall %.1f" % (y_end, w_end, t_end, r_end, wall),
        "plate %.0f x %.0f is %.0f %% of the width and %.0f %% of the thickness" % (W, H, 100 * W / w_end, 100 * H / t_end),
        "spare each side: %.2f mm across, %.2f mm up and down (straight sides)" % (m_x, m_z),
        "worst gap, plate outline to the shell's OUTER outline (at the plate corners): %.2f mm" % m_out,
        "worst gap, plate outline to the shell's INNER outline (wall %.1f off): %.2f mm; positive means the plate fits inside it" % (
            wall, m_in),
        "the bolt holes are %.1f mm inside the shell's inner outline at worst" % bolt_in,
        "so a plain rectangle covers the middle of the end face and never overhangs it (rounded corners, R%.1f, help)" % CR], ok7)
    num["gap_outer"], num["gap_inner"] = m_out, m_in

    # 8. the 3/8"-16 question
    r38_drill = 5 / 16 * 25.4 / 2           # 5/16 in tap drill = 7.94 mm
    r38_major = 3 / 8 * 25.4 / 2
    best = None
    for (x, y) in ((CX, CY + SQ / 2), (CX, CY - SQ / 2), (CX + SQ / 2, CY), (CX - SQ / 2, CY)):
        w_e = edge_w(x, y) - r38_major - EB
        w_b = min(math.hypot(x - bx, y - by) - r38_major - rim4 for (bx, by) in BOLTS)
        w_c = math.hypot(x - CX, y - CY) - r38_major - rimt
        cand = (min(w_e, w_b, w_c), (x, y), w_e, w_b, w_c)
        if best is None or cand[0] > best[0]:
            best = cand
    add("8. 3/8\"-16 hole: considered, NOT added", [
        "it would physically fit at (%.0f, %.0f) from the datum (mid-edge of the bolt square): walls %.1f mm to the edge, %.1f to a "
        "countersink, %.1f to the 1/4\"-20 hole (limit 1.5), so the 1.5 mm wall rule is not the reason" % (
            best[1][0], best[1][1], best[2], best[3], best[4]),
        "reasons not to add it: (1) it would have to sit off the arm's axis, 15 mm to the side, so the arm would hang from a point "
        "that is not under its own line; (2) it gives only 4 turns of thread in a %.2f mm plate (the 1/4\"-20 gets 5); (3) the shop "
        "teacher's first job should need one tap, not two; (4) a bought 3/8\" female to 1/4\" male adapter screw (a few dollars, "
        "standard camera gear) puts a 3/8\" stud on the 1/4\"-20 hole; (5) the tripod is not chosen yet (Q14), and study 10 says "
        "\"and/or\"" % T,
        "if the team later finds its tripod has only a 3/8\"-16 stud and no adapter, add the hole then (tap drill 5/16 in = 7.94 mm)"],
        True)
    return out, num


def write_report(path, plate, results, num):
    lines = ["STAND PLATE v1: checks (cad/stand_plate_v1/stand_plate_v1.py, run %s)" % "now",
             "6061-T6 aluminium, %.0f x %.0f x %.3f mm (thickness DEFAULT, caliper the school's stock: Q13); all sizes from params/odin_params.py" % (W, H, T),
             "Part frame: origin at the datum corner of the tripod face; x along %.0f, y along %.0f, z out of the tripod face." % (W, H), ""]
    for title, body, ok in results:
        lines.append("%s   [%s]" % (title, "PASS" if ok else "FAIL"))
        lines += ["  - " + b for b in body]
        lines.append("")
    # estimates (marked E)
    M = 2.8                                             # N m, study 10 section 9: own weight 1.23 + 0.5 kg bottle 1.55
    zc = W * T ** 2 / 6                                 # bending section modulus of the plate across the 50 mm axis, mm3
    sec = (H - TAP_D) * T ** 2 / 6
    lines += ["9. Strength (ESTIMATE, E: not tested)",
              "  - the plate's own bending at the worst load (study 10 section 9: %.1f N m, forearm horizontal on a tilt head): "
              "crudely %.0f N mm over the plate's section through the tapped hole (%.0f mm3) = %.1f MPa, against about 240 MPa yield "
              "for 6061-T6 (the Document 1 figure is 8.4 MPa). Not the weak link; the end cap's inserts are." % (
                  M, M * 1000, sec, M * 1000 / sec),
              "  - 1/4\"-20 thread in 6061-T6: %.1f turns in the full-diameter part, thousands of newtons before stripping; "
              "a camera or arm on a tripod puts a few tens of newtons on it" % (full_turns()),
              ""]
    overall = all(ok for _, _, ok in results)
    lines.append("RESULT: %s" % ("every check passes" if overall else "AT LEAST ONE CHECK FAILS"))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return overall


def full_turns():
    return (T - 2 * TAP_CH_DEPTH) / PITCH_1420


def main():
    out_dir = os.path.join(_here, "export")
    os.makedirs(out_dir, exist_ok=True)
    plate = build_plate()
    results, num = run_checks(plate)
    export_step(plate, os.path.join(out_dir, "stand_plate.step"))
    write_dxf(os.path.join(out_dir, "stand_plate.dxf"))
    ok = write_report(os.path.join(out_dir, "plate_report.txt"), plate, results, num)
    for title, body, good in results:
        print("%s [%s]" % (title, "PASS" if good else "FAIL"))
        for b in body:
            print("    " + b)
    print("mass %.1f g; all checks %s" % (num["mass"], "PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
