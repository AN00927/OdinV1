"""Battery cradle v1: holds two loose 18650 cells side by side in the forearm, with spring + button contacts (D-026).

PROVISIONAL (Phase 3). A printed PETG part that sits in the forearm's dorsal half behind the firewall, under the
battery hatch. Two cells lie side by side along the forearm; cell 1 has its + at the rear and cell 2 its - at the rear, so
the pack's + and - are both at the rear end and the two front contacts are linked (that link is the BMS's middle tap).
Four plate-type contacts (2 spring, 2 button) slide into slots in the end walls from above. The cells drop in from above.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/battery_cradle_v1/battery_cradle_v1.py
Importing this file builds nothing. Running it builds the cradle, runs the checks, writes export/ and cradle_report.txt.
Add --print-step to also write export/cradle_print.step (the print-pose STEP that the printability check needs).

Frame: the hand frame (D-024): +X toward the little finger, +Y toward the fingertips, +Z dorsal. The cradle's front
face is at y = P.CRADLE_Y[0] (-102, toward the wrist), its rear face at y = P.CRADLE_Y[1] (-180). The code measures
positions along the cradle with s = distance from the front face (s 0 .. 78); y = P.CRADLE_Y[0] - s.
Every shared size is read from params/odin_params.py (the "battery cradle, Phase 3" block). Contact sizes are DEFAULT
(typical listing values): caliper the bought parts and edit them there, then re-run.
"""

import math
import os
import sys

from build123d import (Axis, Box, Color, Compound, Cylinder, Face, Pos, Rot, Solid, Vector, Wire, chamfer, export_step,
                       export_stl, extrude)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
sys.path.insert(0, os.path.join(_repo, "cad", "coupler_v1"))
import odin_params as P  # noqa: E402
import coupler_v1 as CV  # noqa: E402  (td_rod: teardrop hole helper; importing it builds nothing)

# ------------------------------------------------------------------ sizes from params
Y0 = P.CRADLE_Y[0]                      # front face (toward the firewall)
L = P.CRADLE_LEN                        # 78.0
ZC = P.CRADLE_AXIS_Z                    # cell axis height
Z0 = P.CRADLE_BOTTOM_Z                  # underside
WALL = P.MIN_WALL                       # 1.6
PITCH = P.CELL_PITCH
BORE_R = P.CELL_BORE_D / 2
XC = (-PITCH / 2, PITCH / 2)            # cell 1 (-x), cell 2 (+x)
RIB = PITCH - P.CELL_BORE_D             # rib between the cells
X_OUT = PITCH / 2 + BORE_R + WALL       # outer half-width (21.4)
CELL_D, CELL_LMAX, _ = P.CELL_18650["d"], P.CELL_18650["L"], P.CELL_18650["contact"]
CELL_LMIN = P.CELL_L_RANGE[0]
NIP_D, NIP_H = P.CELL_NIPPLE
PL = P.CONTACT_PLATE
SPR = P.CONTACT_SPRING
BTN = P.CONTACT_BUTTON
EW = P.CRADLE_END_WALL                  # 5.2 end wall
PF = P.CRADLE_PLATE_FRONT               # plate's cell-side face, from the end face (3.4)

# ------------------------------------------------------------------ local design choices (this part only)
SLOT_T = PL["t"] + 0.2                  # plate slot thickness (plate + 0.2)
SLOT_W = PL["w"] + 0.4                  # plate slot width (plate + 0.4)
SLIT_T = 2.0                            # wire slit thickness: the 0.4 tab + a wire of up to about Ø1.4 behind it (24 AWG silicone)
SLIT_W = PL["tab_w"] + 0.9              # 4.4
WIN_R = 5.3                             # window (spring / button / nipple pass through the lip), Ø10.6
WALL_UP = 4.0                           # outer long walls rise this far above the cell axis ("a bit over the centre")
END_UP = 8.5                            # rib and end walls rise this far above the axis (contacts are 7 up: recessed 1.5)
GROOVE_D = 1.6                          # underside wire grooves, depth (the bridge over them is flat: no supports)
GROOVE_THIN_D = 1.2                     # the middle-tap and thermistor grooves carry thin signal wires (<= Ø1.1)
TAB_T = 3.0                             # mounting tab thickness
TAB_HOLE = P.SCREW_CLEAR["M3"]          # 3.4
TAB_X_OUT = 3.3                         # tab hole centre to the tab's outer edge (hole r 1.7 + 1.6 wall)
NTC_X = 4.4                             # thermistor pocket / lead hole / lead groove, x (cell 2 side, between the rib and the ribbon groove)
NTC_POCKET_S = (34.0, 37.5)             # pocket along s: bead Ø3 + 0.5 + leads
NTC_HOLE_S = (35.2, 37.5)               # lead hole: its rear wall is the pocket's rear wall (no ceiling, no thin web)
Z_WALL = ZC + WALL_UP
Z_TOP = ZC + END_UP
EF = 0.4                                # elephant-foot chamfer on the bottom edges

assert abs(EW - (WALL + SLIT_T + WALL)) < 1e-9, "end wall = back wall + slit + lip"
assert abs(PF - PL["t"] - (EW - WALL - SLOT_T)) < 1e-9, "plate slot sits against the back, its front face is the lip's back"
assert abs(RIB - WALL) < 1e-6, "rib is MIN_WALL"


# ------------------------------------------------------------------ small helpers
def yy(s):
    return Y0 - s


def sbox(x0, x1, s0, s1, z0, z1):
    """Box between x0..x1, s0..s1 (s along the cradle from the front face) and z0..z1."""
    return Pos((x0 + x1) / 2, yy((s0 + s1) / 2), (z0 + z1) / 2) * Box(abs(x1 - x0), abs(s1 - s0), abs(z1 - z0))


def scyl(r, s0, s1, x, z):
    """Cylinder along Y between s0 and s1."""
    return Pos(x, yy((s0 + s1) / 2), z) * Rot(90, 0, 0) * Cylinder(r, abs(s1 - s0))


def prism_x(pts_sz, x0, x1):
    """Prism along X between x0 and x1 whose cross-section (in the s-z plane) is the polygon pts_sz = [(s, z), ...]."""
    wire = Wire.make_polygon([Vector(x0, yy(sv), zv) for sv, zv in pts_sz], close=True)
    return extrude(Face(wire), amount=x1 - x0, dir=Vector(1, 0, 0))


def prism_y(pts_xz, s0, s1):
    """Prism along the cradle (s0 -> s1) whose cross-section (in the x-z plane) is the polygon pts_xz = [(x, z), ...]."""
    wire = Wire.make_polygon([Vector(xv, yy(s0), zv) for xv, zv in pts_xz], close=True)
    return extrude(Face(wire), amount=s1 - s0, dir=Vector(0, -1, 0))


def at_end(end, d0, d1):
    """s-range of a feature d0..d1 away from the front (end='front') or the rear (end='rear') face."""
    return (d0, d1) if end == "front" else (L - d1, L - d0)


def window(end, x):
    """Teardrop window along Y through a lip (prints round; roof 45 deg, flat-capped: design rule 18a)."""
    s0, s1 = at_end(end, 3.5, EW + 0.1)
    return CV.td_rod(WIN_R, (x, yy(s0), ZC), (x, yy(s1), ZC))


def arrow(x, z, s_tail, s_head, shaft=0.8, head_w=1.4, head_l=2.4, h=0.4):
    """Raised arrow lying on a horizontal face at height z, pointing from s_tail toward s_head (s increases to the rear)."""
    sg = 1.0 if s_head > s_tail else -1.0
    base = s_head - sg * head_l
    sh = sbox(x - shaft / 2, x + shaft / 2, min(s_tail, base), max(s_tail, base), z - 0.01, z + h)
    pts = [Vector(x - head_w / 2, yy(base), z), Vector(x + head_w / 2, yy(base), z), Vector(x, yy(s_head), z)]
    face = Face(Wire.make_polygon(pts, close=True))
    return sh + extrude(face, amount=h, dir=(0, 0, 1))   # always up: the face's own normal flips with the point
    # order, which put the head of an arrow pointing to -s down into the wall


def plus_mark(x, s, size=2.6, bar=0.8, h=0.4, z=Z_TOP):
    return (sbox(x - size / 2, x + size / 2, s - bar / 2, s + bar / 2, z - 0.01, z + h)
            + sbox(x - bar / 2, x + bar / 2, s - size / 2, s + size / 2, z - 0.01, z + h))


def minus_mark(x, s, size=2.6, bar=0.8, h=0.4, z=Z_TOP):
    return sbox(x - size / 2, x + size / 2, s - bar / 2, s + bar / 2, z - 0.01, z + h)


# ------------------------------------------------------------------ the cradle
def cutters():
    """Every cut, by name, so the wall checks can measure between them."""
    C = {}
    s_in = (EW, L - EW)                                   # cavity between the lip faces
    for i, x in enumerate(XC):
        k = f"cell{i + 1}"
        C[f"bore_{k}"] = (scyl(BORE_R, *s_in, x, ZC)
                          + sbox(x - BORE_R, x + BORE_R, *s_in, ZC, Z_TOP + 1))
        C[f"ribbon_{k}"] = sbox(x - P.CELL_RIBBON_GROOVE[0] / 2, x + P.CELL_RIBBON_GROOVE[0] / 2, *s_in,
                                ZC - BORE_R - P.CELL_RIBBON_GROOVE[1], ZC - BORE_R + 0.5)
        for end in ("front", "rear"):
            n = f"{k}_{end}"
            C[f"slot_{n}"] = sbox(x - SLOT_W / 2, x + SLOT_W / 2, *at_end(end, WALL + SLIT_T - SLOT_T, WALL + SLIT_T),
                                  ZC - PL["h"] / 2 - 0.2, Z_TOP + 1)          # open at the top
            f = (lambda d: d) if end == "front" else (lambda d: L - d)
            zt = ZC - PL["h"] / 2 - 0.2                                       # the slot's floor
            # wire + tab passage, open at the underside; its back part has a 45 deg roof (no flat bridge)
            C[f"slit_{n}"] = prism_x([(f(WALL), Z0 - 1), (f(WALL + SLIT_T), Z0 - 1), (f(WALL + SLIT_T), zt),
                                      (f(WALL + SLIT_T - SLOT_T), zt), (f(WALL), zt - (SLIT_T - SLOT_T))],
                                     x - SLIT_W / 2, x + SLIT_W / 2)
            C[f"window_{n}"] = window(end, x)
    # underside wire grooves (open to the bed face; a flat 2 mm bridge)
    zg0, zg1 = Z0 - 1, Z0 + GROOVE_D
    # the front link groove is 2.0 wide: its roof is a 45 deg peak (a flat 2 mm ceiling is flagged as a bridge risk)
    # (its straight sides are as tall as the middle-tap groove, so the tap groove leaves it with no knife edge)
    rect = GROOVE_THIN_D
    C["groove_link"] = prism_x([(WALL, zg0), (WALL + SLIT_T, zg0), (WALL + SLIT_T, Z0 + rect),
                                (WALL + SLIT_T / 2, Z0 + rect + SLIT_T / 2), (WALL, Z0 + rect)],
                               XC[0] - SLIT_W / 2, XC[1] + SLIT_W / 2)
    zt1 = Z0 + GROOVE_THIN_D
    C["groove_tap"] = prism_y([(-1.2, zg0), (1.2, zg0), (1.2, zt1), (0.0, zt1 + 1.2), (-1.2, zt1)], WALL, L + 1)   # 45 deg roof
    for i, x in enumerate(XC):                                                # B+ (cell 1) and B- (cell 2) leave the rear
        C[f"groove_rear_cell{i + 1}"] = sbox(x - 1.3, x + 1.3, L - WALL - SLIT_T, L + 1, zg0, zg1)
    # thermistor: pocket in the trough floor beside cell 2, a lead hole down, a lead groove to the rear face
    C["ntc_pocket"] = sbox(NTC_X - 1.6, NTC_X + 1.6, *NTC_POCKET_S, ZC - 9.7, ZC - 5.0)
    C["ntc_hole"] = sbox(NTC_X - 1.2, NTC_X + 1.2, *NTC_HOLE_S, Z0 - 1, ZC - 9.7)      # top = the pocket's floor: no step
    peak = GROOVE_THIN_D + 0.6                                                         # 2.4 wide, 45 deg roof, 1.8 deep
    C["groove_ntc"] = prism_y([(NTC_X - 1.2, zg0), (NTC_X + 1.2, zg0), (NTC_X + 1.2, Z0 + peak - 1.2), (NTC_X, Z0 + peak),
                               (NTC_X - 1.2, Z0 + peak - 1.2)], NTC_HOLE_S[1], L + 1)
    # M3 holes in the mounting tabs (vertical)
    for j, (x, y) in enumerate(P.CRADLE_SCREWS):
        C[f"tab_hole_{j + 1}"] = Pos(x, y, Z0 + (TAB_T) / 2) * Cylinder(TAB_HOLE / 2, TAB_T + 2)
    return C


def tabs():
    out = []
    for x, y in P.CRADLE_SCREWS:
        sg = 1.0 if x > 0 else -1.0
        x_in, x_out = sg * (X_OUT - 0.5), sg * (abs(x) + TAB_X_OUT)
        s_c = Y0 - y
        t = sbox(min(x_in, x_out), max(x_in, x_out), s_c - 5.0, s_c + 5.0, Z0, Z0 + TAB_T)
        bottom = t.edges().filter_by_position(Axis.Z, Z0 - 0.01, Z0 + 0.01)
        t = chamfer([e for e in bottom if abs(e.center().X) > X_OUT], EF)     # not the edge buried in the long wall
        out.append(t)
    return out


def build_cradle(with_marks=True):
    outer = sbox(-X_OUT, X_OUT, 0, L, Z0, Z_TOP)
    outer = chamfer(outer.edges().filter_by_position(Axis.Z, Z0 - 0.01, Z0 + 0.01), EF)
    for sg in (-1, 1):                                    # long wall tops come down to WALL_UP above the axis
        outer -= sbox(sg * (BORE_R + RIB / 2), sg * (X_OUT + 1), EW, L - EW, Z_WALL, Z_TOP + 1)
    for t in tabs():
        outer += t
    for name, c in cutters().items():
        outer -= c
    if with_marks:
        outer += marks()
    sol = outer.solids()
    assert len(sol) == 1, f"cradle is {len(sol)} solids"
    return sol[0]


def marks():
    """Polarity marks. Raised +/- on each end wall's top over its cell (cell 1: + rear; cell 2: + front), an arrow on
    each outer wall top pointing to that cell's + end, and big engraved +/- on the end faces (added in build_cradle)."""
    m = None

    def add(a):
        nonlocal m
        m = a if m is None else m + a
    for i, x in enumerate(XC):
        plus_end = "rear" if i == 0 else "front"
        for end in ("front", "rear"):
            s = 1.5 if end == "front" else L - 1.5
            add(plus_mark(x, s) if end == plus_end else minus_mark(x, s))
        xo = x + (-1.0 if i == 0 else 1.0) * (BORE_R + WALL / 2)           # centre of the outer wall's top
        add(arrow(xo, Z_WALL, 30, 46) if i == 0 else arrow(xo, Z_WALL, 46, 30))
    return m


def engraved_faces():
    """Large +/- engraved 0.4 deep on the two end faces (readable from the rear and the front). Each bar's top has a
    45 deg roof so the engraving prints without a bridge."""
    cuts = []
    zc = ZC + 2.5
    for i, x in enumerate(XC):
        plus_end = "rear" if i == 0 else "front"
        for end in ("front", "rear"):
            f = (lambda d: d) if end == "front" else (lambda d: L - d)       # distance from the end face -> s
            hbar = [(f(-0.1), zc - 0.6), (f(0.4), zc - 0.6), (f(0.4), zc + 0.1), (f(-0.1), zc + 0.6)]
            cuts.append(prism_x(hbar, x - 3, x + 3))
            if end == plus_end:
                vbar = [(f(-0.1), zc - 3.0), (f(0.4), zc - 3.0), (f(0.4), zc + 2.5), (f(-0.1), zc + 3.0)]
                cuts.append(prism_x(vbar, x - 0.6, x + 0.6))
    return cuts


def build_full():
    body = build_cradle(with_marks=True)
    for c in engraved_faces():
        body -= c
    sol = body.solids()
    assert len(sol) == 1
    return sol[0]


# ------------------------------------------------------------------ cells and contacts (envelopes for the checks)
def plus_end_of(i):
    return "rear" if i == 0 else "front"


def cell_extent(i, length):
    """Cell i seated against its button at the + end: (s of nipple tip, s of the - end face, + end)."""
    pe = plus_end_of(i)
    if pe == "front":
        tip = PF + BTN["h"]
        neg = tip + length
    else:
        tip = L - (PF + BTN["h"])
        neg = tip - length
    return tip, neg, pe


def make_cell(i, length=CELL_LMAX):
    tip, neg, pe = cell_extent(i, length)
    x = XC[i]
    sg = 1.0 if pe == "front" else -1.0                   # direction from the + end toward the - end (in s)
    body = scyl(CELL_D / 2, tip + sg * NIP_H, neg, x, ZC)
    nip = scyl(NIP_D / 2, tip, tip + sg * (NIP_H + 0.01), x, ZC)
    return body + nip


def make_contacts(i, length=CELL_LMAX):
    """Plates, spring and button for cell i: (list of solids, spring height used)."""
    x = XC[i]
    tip, neg, pe = cell_extent(i, length)
    out = []
    plus_end, minus_end = pe, ("rear" if pe == "front" else "front")
    for end in ("front", "rear"):
        # the plate: cell-side face PF from the end face, PL['t'] thick, PL['w'] x PL['h'], tab hanging down
        s_face = PF if end == "front" else L - PF
        sg = 1.0 if end == "front" else -1.0              # from the cell-side face back toward the end face is -sg
        plate = sbox(x - PL["w"] / 2, x + PL["w"] / 2, *sorted((s_face, s_face - sg * PL["t"])), ZC - PL["h"] / 2,
                     ZC + PL["h"] / 2)
        tab = sbox(x - PL["tab_w"] / 2, x + PL["tab_w"] / 2, *sorted((s_face, s_face - sg * PL["t"])),
                   ZC - PL["h"] / 2 - PL["tab_l"], ZC - PL["h"] / 2 + 0.01)
        out += [plate, tab]
        if end == plus_end:
            out.append(scyl(BTN["d"] / 2, s_face, s_face + sg * BTN["h"], x, ZC))
        else:
            h = abs(neg - s_face)
            out.append(scyl(SPR["d"] / 2, s_face, s_face + sg * h, x, ZC))
    spring_h = abs(neg - (PF if minus_end == "front" else L - PF))
    return out, spring_h


def overlap(a, b):
    try:
        v = (a & b).volume
    except Exception:
        return 0.0
    return v if v > 1e-4 else 0.0


# ------------------------------------------------------------------ main (checks + exports)
def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = []

    def say(s=""):
        out.append(s)
        print(s)

    exp = os.path.join(_here, "export")
    os.makedirs(exp, exist_ok=True)
    say("battery_cradle_v1: two 18650 cells side by side, plate contacts, PETG (hand frame, D-024)")
    cut = cutters()
    cradle = build_full()
    bb = cradle.bounding_box()
    say(f"\n1. Validity\n   one solid: {len(cradle.solids()) == 1}, valid: {cradle.is_valid}, volume {cradle.volume:.0f} mm3")
    say(f"   bbox x {bb.min.X:.2f} .. {bb.max.X:.2f} ({bb.size.X:.2f}), y {bb.min.Y:.2f} .. {bb.max.Y:.2f} ({bb.size.Y:.2f}),"
        f" z {bb.min.Z:.2f} .. {bb.max.Z:.2f} ({bb.size.Z:.2f})")
    say(f"   fits the X1E (256 mm cube) in its print pose: {max(bb.size.X, bb.size.Y, bb.size.Z) < 256}")
    assert cradle.is_valid and abs(bb.min.Y - P.CRADLE_Y[1]) < 0.01 and abs(bb.max.Y - Y0) < 0.01

    # ---- cells, contacts against the cradle
    say("\n2. Cells and contacts against the cradle (overlap volumes, mm3)")
    worst = 0.0
    for length in (CELL_LMIN, 65.0, CELL_LMAX):
        row = []
        for i in (0, 1):
            cell = make_cell(i, length)
            parts, sh = make_contacts(i, length)
            ov_c = overlap(cell, cradle)
            ov_p = sum(overlap(p, cradle) for p in parts)
            worst = max(worst, ov_c, ov_p)
            row.append(f"cell {i + 1}: cell {ov_c:.4f}, contacts {ov_p:.4f}, spring height {sh:.2f}")
        say(f"   L = {length:.1f}:  " + ";  ".join(row))
    say(f"   worst overlap {worst:.4f} mm3 (target 0)")

    # ---- spring working range
    f2f = P.CONTACT_FACE_TO_FACE
    say("\n3. Spring working range (DEFAULT contact sizes; caliper the bought parts)")
    say(f"   plate face to plate face {f2f:.1f} = cradle {L:.1f} - 2 x {PF} (the layout model's 75.0 had no recess)")
    for length in (CELL_LMIN, CELL_LMAX):
        h = f2f - length - BTN["h"]
        comp = SPR["free"] - h
        say(f"   cell {length:.1f}: spring height {h:.2f} (free {SPR['free']:.1f}, solid {SPR['solid']:.1f}), compression "
            f"{comp:.2f}, force {SPR['k'] * comp:.1f} N, margin to solid {h - SPR['solid']:.2f}")
    h_hi, h_lo = f2f - CELL_LMIN - BTN["h"], f2f - CELL_LMAX - BTN["h"]
    say(f"   with +-0.3 slot position/print tolerance: height {h_lo - 0.3:.2f} .. {h_hi + 0.3:.2f}, force "
        f"{SPR['k'] * (SPR['free'] - h_hi - 0.3):.1f} .. {SPR['k'] * (SPR['free'] - h_lo + 0.3):.1f} N")
    lip_face = EW
    say(f"   cell + end plane (nipple {NIP_H}) vs the lip face: {PF + BTN['h'] + NIP_H - lip_face:.2f} mm in front of it; "
        f"- end at solid spring: {PF + SPR['solid'] - lip_face:.2f} mm in front of the lip face")
    travel = h_lo - SPR["solid"]
    need = EW - (PF + BTN["h"])
    say(f"   drop-in / lift-out: the + end's nipple tip sits {need:.2f} mm behind the lip face (it pokes into the window), so the "
        f"cell is pushed toward its spring end by more than that, lowered, and released. The spring gives {travel:.1f} mm of travel "
        f"before it is solid (L {CELL_LMAX}; {h_hi - SPR['solid']:.1f} at L {CELL_LMIN}), leaving {travel - need:.1f} mm of clearance")

    # ---- walls
    say("\n4. Walls (by construction, then measured between the cuts)")
    rows = [("rib between the bores", RIB), ("outer wall (bore to outside)", X_OUT - PITCH / 2 - BORE_R),
            ("lip in front of the plate slot", EW - (WALL + SLIT_T)), ("back wall behind the wire slit", WALL),
            ("floor under the ribbon groove", (ZC - BORE_R - P.CELL_RIBBON_GROOVE[1]) - Z0),
            ("tab: hole edge to the outer edge", TAB_X_OUT - TAB_HOLE / 2), ("tab thickness", TAB_T)]
    for n, v in rows:
        say(f"   {n:38s} {v:.2f}  {'ok' if v >= WALL - 1e-6 else 'UNDER 1.6'}")

    def gap(a, b):
        return cut[a].distance_to(cut[b])
    pairs = [("slit_cell2_front", "window_cell2_front"), ("slot_cell1_front", "slot_cell2_front"),
             ("slit_cell1_front", "slit_cell2_front"), ("slit_cell2_front", "groove_tap"),
             ("ntc_pocket", "ribbon_cell2"), ("ntc_pocket", "bore_cell1"), ("groove_ntc", "groove_tap"),
             ("groove_ntc", "groove_rear_cell2"), ("window_cell1_front", "window_cell2_front"),
             ("window_cell2_front", "ribbon_cell2"), ("slit_cell1_front", "ribbon_cell1"),
             ("tab_hole_1", "bore_cell2"), ("tab_hole_2", "bore_cell1"), ("slot_cell2_front", "bore_cell2"),
             ("groove_tap", "ntc_pocket"), ("groove_rear_cell2", "groove_ntc"), ("ntc_hole", "groove_tap"),
             ("ntc_hole", "ribbon_cell2")]
    for a, b in pairs:
        d = gap(a, b)
        say(f"   gap {a} - {b}: {d:.2f} mm {'(they meet by design)' if d < 1e-6 else ('ok' if d >= WALL - 1e-6 else 'UNDER 1.6')}")
    say(f"   raised marks / engraved marks are cosmetic (engraving 0.4 deep into a solid end wall 3.0 thick)")
    say(f"   NTC pocket floor to the underside = {(ZC - 9.7) - Z0:.2f}; the lead hole's rear wall is the pocket's rear wall")

    # ---- mass
    dens = P.DENSITY[P.MATERIAL["forearm_shell"]]
    v = cradle.volume / 1000.0
    say(f"\n5. Mass: {v:.1f} cm3 x PETG {dens} = {v * dens:.1f} g solid; layout model 14.6 cm3 x {dens} x 0.9 = 16.4 g")
    for fill in (0.9, 0.6, 0.45):
        say(f"   fill {fill}: {v * dens * fill:.1f} g")
    shell_v = min(cradle.area * WALL * 0.8, cradle.volume) / 1000.0
    est = (shell_v + 0.15 * (v - shell_v)) * dens
    say(f"   slicer-style estimate (E; the part is nearly all 1.6 mm walls): 4 perimeters (surface {cradle.area / 100:.0f} cm2 x 1.6 x 0.8 = {shell_v:.1f} cm3) + 15 % "
        f"infill in the rest = {est:.1f} g")

    # ---- fit in the forearm layout
    say("\n6. Fit in the forearm (forearm_layout_v0 design shell, battery position)")
    from build123d import import_step
    lay = os.path.join(_repo, "cad", "forearm_layout_v0", "export")
    shells = []
    for n in ("shell_palmar_tray", "shell_front_cover", "shell_rear_cover", "battery_hatch", "end_cap"):
        shells += list(import_step(os.path.join(lay, n + ".step")).solids())
    shell = Compound(shells)
    d_shell = cradle.distance_to(shell)
    say(f"   cradle to shell (tray, covers, hatch, firewall, end cap): {d_shell:.2f} mm (target >= 1.5)")
    ov = overlap(cradle, shell)
    say(f"   overlap with the shell: {ov:.4f} mm3")
    cells_both = Compound([make_cell(0), make_cell(1)])
    say(f"   cells (L {CELL_LMAX}) to shell: {cells_both.distance_to(shell):.2f} mm (layout says 1.75 with the 1.5 foam)")
    for n in ("power", "electronics", "battery"):
        try:
            other = import_step(os.path.join(lay, n + ".step"))
            if n == "battery":
                continue
            say(f"   cradle to layout '{n}' group: {cradle.distance_to(other):.2f} mm")
        except Exception as e:  # pragma: no cover
            say(f"   (could not read {n}: {e})")
    fw_y = P.FIREWALL_Y[1]
    say(f"   front face y {Y0:.1f} vs the firewall's rear face y {fw_y:.1f}: {fw_y - Y0:.1f} mm")
    say(f"   top of the marks z {bb.max.Z:.2f}; cell tops z {ZC + CELL_D / 2:.2f}; shell ceiling {25.68:.2f} at the front "
        f"-> {25.68 - bb.max.Z:.2f} mm; underside z {Z0:.2f} vs the tray top z {P.FOREARM_SPLIT_Z:.1f}: {Z0 - P.FOREARM_SPLIT_Z:.2f} mm")

    # ---- hand calculation: contact force and retention at 3 g
    m = P.CELL_18650["mass"] / 1000.0
    g = 9.81
    a3 = 3 * g
    F_in = m * a3
    h_nom = f2f - 65.0 - BTN["h"]
    F_sp = SPR["k"] * (SPR["free"] - (f2f - CELL_LMAX - BTN["h"]))
    say("\n7. Contact force and retention at 3 g (hand calculation, E; spring rate and free height are DEFAULT)")
    say(f"   cell {m * 1000:.0f} g: weight {m * g:.2f} N; at 3 g the inertial force is {F_in:.2f} N")
    say(f"   spring force at the longest cell (compression {SPR['free'] - (f2f - CELL_LMAX - BTN['h']):.1f} mm x {SPR['k']} N/mm):"
        f" {F_sp:.1f} N; at the shortest {SPR['k'] * (SPR['free'] - (f2f - CELL_LMIN - BTN['h'])):.1f} N")
    say(f"   along the cell: a 3 g jolt toward the spring end makes the cell lean on the spring by {F_in:.2f} N: the button contact "
        f"force falls from {F_sp:.1f} to {F_sp - F_in:.1f} N (still > 0, margin x{F_sp / F_in:.1f}); a jolt the other way adds {F_in:.2f} N, "
        f"the spring compresses {F_in / SPR['k']:.2f} mm further: height {f2f - CELL_LMAX - BTN['h'] - F_in / SPR['k']:.2f} vs solid "
        f"{SPR['solid']:.1f} -> no bottoming")
    say(f"   up: the hatch foam (1.5 mm, ~5 kPa when pressed, DEFAULT) on the cell's 18.5 x 65 projected area presses with about "
        f"{5e-3 * 18.5 * 65:.1f} N, against {F_in:.2f} N of lift at 3 g: margin x{5e-3 * 18.5 * 65 / F_in:.1f}. The contacts are on the "
        f"cell axis and the plates are +-{PL['h'] / 2:.0f} tall, so a cell that lifts 1 mm keeps both contacts")
    say(f"   sideways: the bore is {P.CELL_BORE_D - CELL_D:.2f} mm wider than the cell, so a 3 g sideways bump moves it at most "
        f"that far and the walls stop it; the contacts' faces stay on the cell's end faces (cell end Ø{CELL_D} vs spring Ø{SPR['d']:.0f})")
    say("   contact resistance: 2-5 N on a plated end face is typically 5-20 mohm per joint (E): at 4.5 A, 0.1-0.4 V over 4 joints "
        "(measure in T10)")
    say("   screws: cradle + cells ~ 130 g at 3 g = 3.8 N spread over 2 M3 screws: trivial")

    # ---- exports
    say("\n8. Exports")
    export_step(cradle, os.path.join(exp, "cradle.step"))
    export_stl(Pos(0, 141.0, -Z0) * cradle, os.path.join(exp, "cradle_print.stl"))
    cells = Compound([make_cell(0), make_cell(1)])
    cells.label = "cells"
    cells.color = Color(0.85, 0.30, 0.30)
    contacts = []
    for i in (0, 1):
        contacts += make_contacts(i)[0]
    con = Compound(contacts)
    con.label = "contacts"
    con.color = Color(0.90, 0.75, 0.25)
    cr = Compound([cradle])
    cr.label = "cradle"
    cr.color = Color(0.55, 0.60, 0.70)
    export_step(cells, os.path.join(exp, "cells.step"))
    export_step(con, os.path.join(exp, "contacts.step"))
    export_step(Compound(children=[cr, cells, con]), os.path.join(exp, "assembly_with_cells.step"))
    say("   cradle.step (hand frame, layout position), cradle_print.stl (print pose, bottom on z = 0), cells.step, "
        "contacts.step, assembly_with_cells.step")
    if "--print-step" in sys.argv:        # only for the printability check in the MCP session (augura needs a STEP)
        export_step(Pos(0, 141.0, -Z0) * cradle, os.path.join(exp, "cradle_print.step"))
        say("   cradle_print.step written (--print-step); delete it after the check")
    say("\n9. Printability (augura via analyze_printability in the MCP session, on cradle_print.step written with --print-step; "
        "result pasted here, run 2026-11-25; support angle 45 deg, nozzle 0.4, build volume 256^3)")
    say("   print pose: bottom (z = 3.23 in the hand frame) on the bed, +Z up; bbox 57.6 x 78.0 x 20.6, volume 23 530 mm3")
    say("   overhangs / supports needed: NONE. 6 info findings, all flat bridges of 1.6 mm span: 2 x 4.2 mm2 (the rear B+ / B- "
        "grooves' flat ceiling behind the rear slits, z 1.6 above the bed) and 4 x 4.5 mm2 (the flat caps of the window teardrops, "
        "z 17.8). No tip-over, brim or bed-fit finding.")
    say("   everything else that could bridge has a 45 deg roof: the window teardrops (rule 18a), the slits' back part, the front link "
        "groove, the middle-tap groove and the thermistor lead groove")
    say("   2 warnings, both from cosmetic features, not structure: 'smallest vertical feature 0.4 mm' (the elephant-foot chamfer and "
        "the 0.4 high raised marks; fine at 0.12-0.2 mm layers) and 'wall as thin as 0.40 mm' (without the raised/engraved polarity "
        "marks the cradle has no thin-wall finding; with them the thinnest is the arrowheads' tips and the engraving's edges)")
    say("   (augura finds an earlier version's flat 2.0-2.4 mm groove ceilings 'need support' and a 0.11 mm sliver where two groove "
        "roofs crossed: both removed by the 45 deg roofs and by making the link groove's straight sides as tall as the tap groove)")
    with open(os.path.join(exp, "cradle_report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
