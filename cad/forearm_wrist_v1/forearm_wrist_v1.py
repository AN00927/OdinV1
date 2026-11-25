"""Forearm wrist end v1: the collar and the lid of the forearm's service bay (Phase 3).

PROVISIONAL (Phase 3, brief notes/briefs/2026-11-25_wrist-end-and-cradle.md). Two printed PETG parts:
  collar = the wrist bulkhead (full section, y 0 .. -5) + the service bay's floor and side walls up to
           z = FOREARM_SPLIT_Z (y -5 .. WRIST_BAY_END), with the hand's 4 wrist screws, 2 dowels, 5 tendon holes,
           the harness opening, the hand-connector arms, harness clips, the lid's screw tabs and the tray joint holes;
  lid    = the bay's top half-shell (z >= FOREARM_SPLIT_Z, y -5 .. WRIST_BAY_END) with the mode switch + LED board.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/forearm_wrist_v1/forearm_wrist_v1.py
Importing this file builds nothing; the checks and exports run only when it is run as a script.
Exports to cad/forearm_wrist_v1/export/: collar.step, lid.step (hand frame), collar_print.stl, lid_print.stl
(print poses), envelopes.step (bought parts and harness, display/checks only), assembly_with_hand.step
(collar + lid + the real palm frame + envelopes), wrist_report.txt.

Frame: hand frame D-024 (params/README.md). +X toward the little finger, +Y distal, +Z dorsal; the forearm
runs from y = 0 (wrist plane) toward -Y. Thumb side = -X = P.RADIAL.
Print poses: both parts stand on their front face (collar: the wrist face y = 0; lid: its front edge y = -5),
so the print's up direction is -Y. Horizontal holes are teardrops with the roof toward -Y (rule 18a).
"""

import math
import os
import sys

from build123d import (Box, Compound, Plane, Polygon, Pos, RectangleRounded, Rot, Solid, Text, Vector, Wire,
                       chamfer, export_step, export_stl, extrude, import_step, loft, make_face)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
sys.path.insert(0, os.path.join(_repo, "cad", "coupler_v1"))
import odin_params as P  # noqa: E402
import coupler_v1 as CP  # noqa: E402  (teardrop outline td_edges(); nothing is built on import)

RADIAL = P.RADIAL
DIGITS = ("thumb", "index", "middle", "ring", "little")
LABEL = {"thumb": "T", "index": "I", "middle": "M", "ring": "R", "little": "L"}

# ============================================================== from params/ =============
Y0, YB = P.COLLAR_LOFT_Y            # 0, -47: the one ruled loft of the outside
BH = P.WRIST_BULKHEAD_T             # 5: bulkhead y 0 .. -5
WALL = P.SHELL_WALL                 # 2.5
ZS = P.FOREARM_SPLIT_Z              # 2: collar below, lid above (behind the bulkhead)
FRAC = P.FOREARM_CORNER_FRAC
HOLE_D = P.BULKHEAD_TENDON_HOLE_D   # 2.2
SHEATH_D = P.PTFE_LARGE_OD          # 4.0: the sheath's end bears on the annulus 2.2 .. 4.0
M3_CLEAR, M2_CLEAR = P.SCREW_CLEAR["M3"], P.SCREW_CLEAR["M2"]
M2_PILOT = P.SCREW_PILOT["M2"]
INS_D, INS_L = P.INSERT_HOLE["M3"]  # 4.0 x 5.5
CSK_D = P.CSK_HEAD_D["M3"]          # 6.0
DOWEL_HOLE = P.PIN_D + P.CLEAR_PIN_RUNNING   # 3.2: locating fit in the collar (pressed in the frame)
CPL_R = P.COUPLER_W / 2
CPL_Y0 = -(BH + 0.5)                # -5.5: coupler's open stop, 0.5 behind the bay face
CPL_Y1 = CPL_Y0 - P.COUPLER_STACK - P.TENDON_TRAVEL   # -43.0: stack's comb end at full travel
HO_X, HO_Z, HO_W, HO_H = P.WRIST_HARNESS_OPENING
PLUG = P.HAND_PLUG
HC = P.HAND_CONNECTOR
SW = P.MODE_SWITCH

# ============================================================== local details ============
EF_CHAMFER = 0.4        # elephant-foot chamfer on the wrist face's outer edge (bed side)
HOLE_CHAMFER = 0.4      # bay-side chamfer of the tendon holes (as the Stage 1 rig)
LID_GAP = 0.15          # lid's inner face to the collar's tabs
TAB_T = 6.0             # lid-screw tab thickness (x), inward from the lid's inner face
TAB_Z = (ZS, 10.5)      # tab height (keeps 0.5 under the upper wrist screws' washers, z >= 11)
FRONT_TAB_Y = (-BH + 0.1, -17.0)     # front tabs grow from the bulkhead's back face (support-free standing)
ARM_W = 4.8             # connector arm width (x): 1.6 wall round the Ø1.6 M2 pilot
ARM_X_IN = HO_W / 2     # arms' inner faces line up with the opening's sides
ARM_PILOT_DEPTH = 6.0
WASHER_D, WASHER_T = P.WRIST_WASHER
HEAD_D, HEAD_H = 5.5, 3.0            # M3 socket head (DIN 912)
# harness envelopes (DEFAULT until the real cables are made): hand side = the 16 x 3.5 flat cable of the frame's slot;
# forearm side = 12 x 28 AWG folded to 8 x 1.5, soldered to the board's back, round under the board, down the bay
# face between the middle and ring couplers, along the floor and out of the back end under the cartridge
FH_X = (-2.7, 5.3)      # forearm harness band, x range on the bay face and the floor
FH_T = 1.5
CLIP_T = 1.6            # clip post thickness
CLIP_LIP = 0.8
CLIP_Z_BAYFACE = (1.0, -13.0)        # clips on the bay face (z of the post centre)
CLIP_Y_FLOOR = (-30.0, -40.0)        # clips on the floor (y of the post's front)
# lid board (mode switch + LED + 3-pin PH pair underneath)
SB_X, SB_Y = (-11.0, 15.0), (-21.0, -35.0)
RAIL_X = (-8.0, 12.0)   # two rails under the lid's ceiling carry the board (M2 self-tapping screws)
RAIL_W = 5.0
RAIL_Y = (-19.0, -36.0)
SB_SCREWS = ((-8.0, -24.0), (12.0, -32.0))
SB_T = 1.6
SW_GAP = 1.0            # switch body top to the lid's ceiling
SW_HOLE = SW["cap_d"] + 0.5
LED_D, LED_FLANGE = 3.0, (3.8, 1.0)
LED_HOLE = LED_D + 0.1
TD_UP = Vector(0, -1, 0)             # teardrop roofs point up in both print poses (-Y)
TD_CAP = CP.TD_CAP


# ============================================================== geometry helpers =========
def _station(y):
    st = sorted(P.FOREARM_STATIONS, key=lambda s: -s[0])
    for (y0, w0, t0), (y1, w1, t1) in zip(st, st[1:]):
        if y1 <= y <= y0:
            f = (y0 - y) / (y0 - y1)
            return w0 + f * (w1 - w0), t0 + f * (t1 - t0)
    raise ValueError(y)


W_0, T_0 = _station(Y0)
W_B, T_B = _station(YB)


def wt(y):
    """Outer width and thickness of the collar's ruled loft at y (linear between the y 0 and y -47 sections;
    extrapolated beyond them for cutting tools)."""
    f = (y - Y0) / (YB - Y0)
    return W_0 + f * (W_B - W_0), T_0 + f * (T_B - T_0)


def inner_half(y, inset=WALL):
    """Half-width, half-height and corner radius of the section at y inset by `inset`."""
    w, t = wt(y)
    return w / 2 - inset, t / 2 - inset, FRAC * t - inset


def sec(y, inset=0.0):
    w, t = wt(y)
    return Pos(0, y, 0) * Rot(90, 0, 0) * RectangleRounded(w - 2 * inset, t - 2 * inset, FRAC * t - inset)


def loft_y(y0, y1, inset=0.0):
    return loft([sec(y0, inset), sec(y1, inset)], ruled=True)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def rod(r, p0, p1):
    a, b = Vector(p0), Vector(p1)
    return Solid.make_cylinder(r, (b - a).length, Plane(origin=a, z_dir=(b - a).normalized()))


def cone(r0, r1, p0, p1):
    a, b = Vector(p0), Vector(p1)
    return Solid.make_cone(r0, r1, (b - a).length, Plane(origin=a, z_dir=(b - a).normalized()))


def td_rod(r, p0, p1, up=TD_UP, cap=TD_CAP):
    """Teardrop hole from p0 to p1, roof toward `up` (the print's up direction), flat cap at cap x r."""
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    pl = Plane(origin=a, x_dir=up.cross(d), z_dir=d)        # local +y = d x (up x d) = up
    return extrude(pl * make_face(Wire(CP.td_edges(r, cap))), amount=(b - a).length)


def prism_yz(pts, x0, x1):
    """Prism from a polygon in the (y, z) plane, from x0 to x1."""
    face = Plane.YZ * Polygon(*pts, align=None)
    return Pos(x0, 0, 0) * extrude(face, amount=x1 - x0)


def tendon_line(d):
    """(wrist point at y 0, unit direction toward the comb) for a digit: straight comb -> wrist (brief section 1)."""
    wx, wz = P.WRIST_TENDON_XZ[d]
    cx, cz = P.COMB_TENDON_XZ[d]
    a, b = Vector(wx, 0, wz), Vector(cx, YB, cz)
    return a, (b - a).normalized()


def point_at_y(d, y):
    a, u = tendon_line(d)
    return a + u * (y / u.Y)


# ============================================================== parts ====================
def side_band(inset0, t):
    """Band of material just inside the shell: from `inset0` to `inset0 + t` inside the outer surface."""
    return loft_y(-BH + 0.2, YB - 1.0, inset0) - loft_y(-BH + 0.3, YB - 2.0, inset0 + t)


def lid_tabs():
    """Two tabs, one each side, above the split inside the lid's side walls: each takes a lid screw's insert. They grow
    from the bulkhead's back face, so they print standing without support. (Tabs further back would float: below
    them are only the bay, the lower wrist screws' L-key swing plane at y ~ -24 and the tray's tongues.)"""
    band = side_band(WALL + LID_GAP, TAB_T)
    return band & box(-40, 40, FRONT_TAB_Y[0], FRONT_TAB_Y[1], TAB_Z[0] - 0.01, TAB_Z[1])


def tab_insert_holes():
    holes = []
    for y, z in P.LID_SCREWS:
        hw, _, _ = inner_half(y)
        for sx in (-1, 1):
            xo = sx * (hw - LID_GAP + 0.6)
            xi = sx * (hw - LID_GAP - TAB_T - 0.6)
            holes.append(td_rod(INS_D / 2, (xo, y, z), (xi, y, z)))
    return holes


def csk_holes_x(points, inset_from_outer=0.0, through=WALL + 1.0):
    """Countersunk M3 clearance holes along X through a side wall, head flush with the outside (cone faces the bed
    at 45 deg in the print). points = (y, z)."""
    cut = []
    for y, z in points:
        w, _ = wt(y)
        xo = w / 2 - inset_from_outer
        for sx in (-1, 1):
            cut.append(td_rod(M3_CLEAR / 2, (sx * (xo + 0.5), y, z), (sx * (xo - through), y, z)))
            h = (CSK_D - M3_CLEAR) / 2
            cut.append(cone(CSK_D / 2 + 0.3, M3_CLEAR / 2 - 0.1, (sx * (xo + 0.3), y, z), (sx * (xo - h - 0.1), y, z)))
    return cut


def arms():
    """Two arms on the bulkhead's back face carrying the connector board (M2 self-tapping screws along +Y)."""
    z0, z1 = HC["z"]
    out = []
    for sx in (-1, 1):
        out.append(box(sx * ARM_X_IN, sx * (ARM_X_IN + ARM_W), -BH + 0.1, HC["y_board"], z0, z1))
    return out


def arm_pilots():
    z0, z1 = HC["z"]
    xc = ARM_X_IN + ARM_W / 2
    return [rod(M2_PILOT / 2, (sx * xc, HC["y_board"] - 0.5, (z0 + z1) / 2),
                (sx * xc, HC["y_board"] + ARM_PILOT_DEPTH, (z0 + z1) / 2)) for sx in (-1, 1)]


def floor_z(y):
    return -inner_half(y)[1]


def bayface_clips():
    """Open clips on the bay face either side of the forearm harness band: posts along -Y with a 45 deg lip."""
    out = []
    h = FH_T + CLIP_LIP
    for zc in CLIP_Z_BAYFACE:
        for sx, xe in ((-1, FH_X[0]), (1, FH_X[1])):
            xa, xb = (xe - CLIP_T, xe) if sx < 0 else (xe, xe + CLIP_T)
            post = box(xa, xb, -BH + 0.1, -BH - h, zc - 1.0, zc + 1.0)
            # lip: a 45 deg wedge over the band (its band side faces +Y, so it slopes: no flat overhang)
            xo = xe + sx * 0.05                                  # the wedge overlaps the post by 0.05 so they fuse
            xl = xo - sx * CLIP_LIP                              # 45 deg: as wide as it is deep
            pts = [(xo, -BH - FH_T), (xo, -BH - h), (xl, -BH - h)]
            wedge = Pos(0, 0, zc - 1.0) * extrude(Plane.XY * Polygon(*pts, align=None), amount=2.0)
            out += [post, wedge]
    return out


def floor_clips():
    """Open clips on the floor either side of the band: posts along +Z, 45 deg on their +Y side (faces the bed)."""
    out = []
    for yf in CLIP_Y_FLOOR:
        fl = floor_z(yf)
        top = fl + 0.15 + FH_T + 0.2 + CLIP_LIP       # band 0.15 above the floor, lip 0.2 above the band
        H = top - fl
        L = H + 2.0
        zb = floor_z(yf - L) - 0.5                     # into the floor (it slopes down toward -Y)
        for sx, xe in ((-1, FH_X[0]), (1, FH_X[1])):
            xa, xb = (xe - CLIP_T, xe) if sx < 0 else (xe, xe + CLIP_T)
            post = prism_yz([(yf, zb), (yf, fl), (yf - H, top), (yf - L, top), (yf - L, zb)], xa, xb)
            xl = xe - sx * CLIP_LIP
            lip = prism_yz([(yf - H + CLIP_LIP, top - CLIP_LIP), (yf - H, top), (yf - L, top),
                            (yf - L, top - CLIP_LIP)], min(xe, xl), max(xe, xl))
            out += [post, lip]
    return out


def labels():
    """T I M R L engraved 0.4 deep on the bay face beside each tendon hole (readable from the bay)."""
    pos = {"thumb": (-13.85, -11.6), "index": (-20.6, 8.0), "middle": (-10.0, 4.8), "ring": (11.6, -0.4),
           "little": (20.2, -7.2)}
    out = []
    for d, (x, z) in pos.items():
        pl = Plane(origin=(x, -BH, z), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        try:
            t = pl * Text(LABEL[d], font_size=3.0)
            out.append(extrude(t, amount=-0.4))
        except Exception as e:  # no font available: skip the labels
            print("labels skipped:", e)
            return []
    return out


def tick_scale():
    """5 mm ticks on the little-finger side wall's inner face, from the bay face (0) back to 35 mm (0.4 deep)."""
    out = []
    for k in range(1, 8):
        y = -BH - 5.0 * k
        hw, _, _ = inner_half(y)
        z0 = -4.5 if k % 2 == 0 else -3.0
        out.append(box(hw - 0.5, hw + 0.4, y - 0.3, y + 0.3, z0, 0.0))
    return out


def build_collar():
    outer = loft_y(Y0, YB)
    outer = chamfer(outer.faces().sort_by_distance(Vector(0, 10, 0))[0].edges(), EF_CHAMFER)
    inner = loft_y(-BH, YB - 1.0, WALL)
    c = outer - inner
    c -= box(-60, 60, -BH, YB - 5, ZS, 60)                     # the lid's half above the split, behind the bulkhead
    c += lid_tabs()
    for a in arms():
        c += a
    for cl in bayface_clips() + floor_clips():
        c += cl
    c = c & loft_y(Y0, YB)                                       # nothing outside the shell
    # wrist face holes (all along Y: vertical in the print, so they print round)
    for d in DIGITS:
        a, u = tendon_line(d)
        c -= rod(HOLE_D / 2, a - u * (1.0 / -u.Y), a + u * ((BH + 1.0) / -u.Y))
        # 45 deg chamfer, its axis square to the bay face (a cone on the tilted tendon axis left a 0.04 mm sliver);
        # the cutter starts 0.6 behind the face and runs 0.1 past the hole's radius
        pb = point_at_y(d, -BH)
        c -= cone(HOLE_D / 2 + HOLE_CHAMFER + 0.6, HOLE_D / 2 - 0.1, pb - Vector(0, 0.6, 0),
                  pb + Vector(0, HOLE_CHAMFER + 0.1, 0))
    for x, z in P.WRIST_SCREWS:
        c -= rod(M3_CLEAR / 2, (x, 1, z), (x, -BH - 1, z))
    for x, z in P.WRIST_DOWELS:
        c -= rod(DOWEL_HOLE / 2, (x, 1, z), (x, -BH - 1, z))
    c -= box(HO_X - HO_W / 2, HO_X + HO_W / 2, 1, -BH - 1, HO_Z - HO_H / 2, HO_Z + HO_H / 2)
    for h in tab_insert_holes() + arm_pilots():
        c -= h
    for h in csk_holes_x(P.COLLAR_JOINT_SCREWS):
        c -= h
    for t in labels() + tick_scale():
        c -= t
    return c


def build_lid():
    shell = loft_y(-BH, YB) - loft_y(-BH + 1, YB - 1, WALL)
    lid = shell & box(-60, 60, -BH, YB, ZS, 60)
    zb = board_top_z()
    ceil = lambda y: inner_half(y)[1]                           # noqa: E731
    for xc in RAIL_X:
        y0, y1 = RAIL_Y
        c0 = ceil(y0)
        yb = y0 - (c0 - zb)                                     # 45 deg front end (faces the bed in the print)
        rail = prism_yz([(y0, 40), (y0, c0), (yb, zb), (y1, zb), (y1, 40)], xc - RAIL_W / 2, xc + RAIL_W / 2)
        lid += rail & loft_y(-BH, YB)
    for x, y in SB_SCREWS:
        lid -= rod(M2_PILOT / 2, (x, y, zb - 0.01), (x, y, zb + 4.5))
    for h in csk_holes_x(P.LID_SCREWS):
        lid -= h
    top = lambda y: wt(y)[1] / 2                                # noqa: E731
    sx, sy = P.MODE_SWITCH_XY
    lx, ly = P.MODE_LED_XY
    lid -= td_rod(SW_HOLE / 2, (sx, sy, zb), (sx, sy, top(sy) + 1))
    lid -= td_rod(LED_HOLE / 2, (lx, ly, zb), (lx, ly, top(ly) + 1))
    return lid


def board_top_z():
    """Switch board's top face: the switch body's top sits SW_GAP under the lid's ceiling at the switch."""
    return inner_half(P.MODE_SWITCH_XY[1])[1] - SW_GAP - SW["body_h"]


# ============================================================== envelopes ================
def couplers():
    return {d: rod(CPL_R, point_at_y(d, CPL_Y0), point_at_y(d, CPL_Y1)) for d in DIGITS}


def sheaths():
    """Sheath ends in the hand (Ø4, 8 mm along the tendon line into the frame; the frame's tunnels follow it)."""
    out = {}
    for d in DIGITS:
        a, u = tendon_line(d)
        out[d] = rod(SHEATH_D / 2, a, a - u * (8.0 / -u.Y))
    return out


def envelopes():
    E = {}
    z0, z1 = HC["z"]
    yp, yb = HC["y_plug"], HC["y_board"]
    pz0, pz1 = HO_Z - PLUG["t"] / 2, HO_Z + PLUG["t"] / 2
    E["hand_plug_mated"] = box(-PLUG["w"] / 2, PLUG["w"] / 2, yp, yp - PLUG["L"], pz0, pz1)
    E["header"] = box(-13.0, 13.0, yp - PLUG["L"], yb, HO_Z - 2.5, HO_Z + 2.5)      # PH header shroud on the board (E)
    bw, bh, bt = HC["board"]
    E["connector_board"] = box(-bw / 2, bw / 2, yb, yb - bt, z0, z1)
    xc = ARM_X_IN + ARM_W / 2
    for sx in (-1, 1):
        E[f"board_screw_{'r' if sx < 0 else 'u'}"] = rod(1.9, (sx * xc, yb - bt, (z0 + z1) / 2),
                                                          (sx * xc, yb - bt - 2.0, (z0 + z1) / 2))
    hx, hz, hw, hh = P.WRIST_HARNESS_SLOT
    E["hand_harness"] = box(hx - hw / 2, hx + hw / 2, 0.0, yp, hz - hh / 2, hz + hh / 2)
    # forearm harness: soldered at the board's back, round under the board, down the bay face, along the floor
    x0, x1 = FH_X
    yback = yb - bt
    fh = box(x0, x1, yback, yback - FH_T, z0 - 2.5, z0 + 1.5)                    # wrap round the board's bottom
    fh += box(x0, x1, -BH - 0.0, yback - FH_T, z0 - 2.5, z0 - 2.5 + FH_T)        # forward under the board
    fz = floor_z(-BH - FH_T) + 0.15
    fh += box(x0, x1, -BH, -BH - FH_T, fz, z0 - 2.5 + FH_T)                      # down the bay face
    fb = floor_z(YB) + 0.15
    fh += prism_yz([(-BH, fz), (YB, fb), (YB, fb + FH_T), (-BH, fz + FH_T)], x0, x1)   # along the floor, out the back
    E["forearm_harness"] = fh
    # lid board: switch, LED, 3-pin PH pair underneath (the switch lead)
    zb = board_top_z()
    E["switch_board"] = box(SB_X[0], SB_X[1], SB_Y[0], SB_Y[1], zb - SB_T, zb)
    sx, sy = P.MODE_SWITCH_XY
    s = SW["body"] / 2
    E["switch"] = box(sx - s, sx + s, sy - s, sy + s, zb, zb + SW["body_h"]) + \
        rod(SW["cap_d"] / 2, (sx, sy, zb + SW["body_h"]), (sx, sy, zb + SW["h"]))
    lx, ly = P.MODE_LED_XY
    ceil = inner_half(ly)[1]
    E["led"] = rod(LED_D / 2, (lx, ly, zb), (lx, ly, wt(ly)[1] / 2 + 1.5)) + \
        rod(LED_FLANGE[0] / 2, (lx, ly, ceil - LED_FLANGE[1]), (lx, ly, ceil))
    E["switch_tails_and_plug"] = box(3.0, 11.0, SB_Y[0] - 1.0, SB_Y[1] + 2.0, zb - SB_T - 8.0, zb - SB_T)
    return E


# ============================================================== checks ===================
def vol(s):
    try:
        return sum(x.volume for x in (s.solids() if hasattr(s, "solids") else [s]))
    except Exception:
        return 0.0


def overlap(a, b):
    try:
        v = vol(a & b)
    except Exception:
        return float("nan")
    return v if v > 1e-4 else 0.0


def gap(a, b):
    v = overlap(a, b)
    if v > 0:
        return -v
    return a.distance_to(b)


def to_print_collar(s):
    return Rot(-90, 0, 0) * s                                  # -Y -> +Z; wrist face (y 0) on the bed


def to_print_lid(s):
    return Pos(0, 0, -BH) * Rot(-90, 0, 0) * s                 # front edge (y -5) on the bed


def section_holes(shape, y):
    """Outer wire and hole centres/sizes of a solid's section at y (faces normal to Y)."""
    sec_s = shape & box(-100, 100, y + 0.001, y - 0.001, -100, 100)
    faces = [f for f in sec_s.faces() if abs(f.normal_at().Y) > 0.99 and abs(f.center().Y - (y + 0.001)) < 1e-3]
    if not faces:
        faces = [f for f in sec_s.faces() if abs(f.normal_at().Y) > 0.99]
    f = max(faces, key=lambda f: f.area)
    holes = []
    for w in f.inner_wires():
        b = w.bounding_box()
        holes.append(((b.min.X + b.max.X) / 2, (b.min.Z + b.max.Z) / 2, b.size.X, b.size.Z))
    return f, holes


def run_checks(collar, lid, frame, env, cpl, out):
    lines = []

    def say(s=""):
        print(s)
        lines.append(s)

    say("Forearm wrist end v1: checks (W1; W2 runs the full set)")
    say(f"collar loft: y {Y0} section {W_0:.2f} x {T_0:.2f} R {FRAC * T_0:.2f}; y {YB} section {W_B:.2f} x {T_B:.2f} "
        f"R {FRAC * T_B:.2f}")
    # ---- 1. validity, bbox, printer fit
    say("\n1. Validity and size")
    for name, s, pose in (("collar", collar, to_print_collar), ("lid", lid, to_print_lid)):
        bb, pb = s.bounding_box(), pose(s).bounding_box()
        fits = all(v <= 256.0 for v in (pb.size.X, pb.size.Y, pb.size.Z))
        say(f"   {name}: valid {s.is_valid}, solids {len(s.solids())}, volume {s.volume:.0f} mm3; bbox "
            f"x {bb.min.X:.2f}..{bb.max.X:.2f}, y {bb.min.Y:.2f}..{bb.max.Y:.2f}, z {bb.min.Z:.2f}..{bb.max.Z:.2f}; "
            f"print pose {pb.size.X:.1f} x {pb.size.Y:.1f} x {pb.size.Z:.1f} (bed z min {pb.min.Z:.3f}), "
            f"fits X1E {fits}")
    say(f"   collar/lid overlap {overlap(collar, lid):.4f} mm3")
    # ---- 2. joint against the real frame
    say("\n2. Wrist joint against the real frame (cad/palm_frame_v1/export/frame.step)")
    ff, fholes = section_holes(frame, 0.01)
    sec0 = sec(0.0).faces()[0].outer_wire()
    fw = ff.outer_wire()
    dev = max(sec0.distance_to(fw.position_at(i / 400)) for i in range(400))
    say(f"   outline: frame wrist face vs the collar's loft section at y 0: max deviation {dev:.3f} mm "
        f"(the collar's edge also has the {EF_CHAMFER} mm elephant-foot chamfer, by design; the frame has none)")
    say(f"   collar/frame overlap {overlap(collar, frame):.4f} mm3")
    cf, choles = section_holes(collar, -0.01)
    say("   holes in the collar's wrist face vs the frame's (centre offset):")
    worst = 0.0
    for (x, z, w, h) in choles:
        best = min(fholes, key=lambda q: math.hypot(q[0] - x, q[1] - z))
        o = math.hypot(best[0] - x, best[1] - z)
        kind = "harness opening" if w > 20 else ("tendon" if w < 2.5 else ("dowel" if w < 3.3 else "screw"))
        if kind != "harness opening":
            worst = max(worst, o)
        say(f"      {kind:15s} collar ({x:7.3f}, {z:7.3f}) {w:.2f} x {h:.2f}  frame ({best[0]:7.3f}, {best[1]:7.3f}) "
            f"{best[2]:.2f} x {best[3]:.2f}  offset {o:.3f}")
    say(f"   worst coaxial offset (screws, dowels, tendons) {worst:.3f} mm (limit 0.05; tendon holes are measured at "
        f"y -0.01, the frame's tunnels at +0.01)")
    # tunnel direction in the frame vs the tendon line
    for d in DIGITS:
        a, u = tendon_line(d)
        c = []
        for y in (0.45, 2.0):
            _, hs = section_holes(frame, y)
            p = point_at_y(d, y)
            c.append(min(hs, key=lambda q: math.hypot(q[0] - p.X, q[1] - p.Z)))
        dv = Vector(c[1][0] - c[0][0], 1.55, c[1][1] - c[0][1]).normalized()
        ang = math.degrees(math.acos(min(1.0, abs(dv.dot(u)))))
        say(f"   {d:6s} frame tunnel axis (y 0.45 -> 2.0) vs comb -> wrist line: {ang:.2f} deg")
    ring_left = 0.0
    for d in DIGITS:
        a, u = tendon_line(d)
        ring = rod(SHEATH_D / 2, a, a + Vector(0, -0.05, 0)) - rod(HOLE_D / 2, a - u * (1 / -u.Y), a + u * (1 / -u.Y))
        ring_left = max(ring_left, vol(ring - collar) / 0.05)
    say(f"   sheath ends (Ø{SHEATH_D} annulus round each Ø{HOLE_D} hole) not on solid bulkhead face: {ring_left:.4f} mm2 "
        f"(worst digit)")
    # openings in the collar's front face not covered by the frame's solid face
    t = 0.02
    slab_c = box(-40, 40, 0.0, -t, -30, 30)
    openings = (slab_c & loft_y(Y0, YB)) - collar
    frame_slab = Pos(0, -t, 0) * (frame & box(-40, 40, 0.0, t, -30, 30))
    unc = openings - frame_slab
    say("   openings in the bulkhead's front face not covered by the frame's solid face: each uncovered patch must lie")
    say("   inside the frame's own hole at the same place (its slot, a tunnel, an insert or dowel hole):")
    for sld in unc.solids():
        cc, a = sld.center(), sld.volume / t
        if a < 1.0:
            say(f"      sliver {a:.2f} mm2 round the outline (the frame tapers from its face; a 0.02 mm slab artefact)")
            continue
        q = min(fholes, key=lambda q: math.hypot(q[0] - cc.X, q[1] - cc.Z))
        fa = q[2] * q[3] if q[2] > 10 else math.pi * q[2] * q[3] / 4
        bb = sld.bounding_box()
        inside = (bb.min.X >= q[0] - q[2] / 2 - 0.01 and bb.max.X <= q[0] + q[2] / 2 + 0.01
                  and bb.min.Z >= q[1] - q[3] / 2 - 0.01 and bb.max.Z <= q[1] + q[3] / 2 + 0.01)
        say(f"      at ({cc.X:6.2f}, {cc.Z:6.2f}): uncovered {a:6.2f} mm2, inside the frame's {q[2]:.2f} x {q[3]:.2f} "
            f"hole there ({fa:.2f} mm2): {inside}")
    # ---- 3. coupler envelopes
    say("\n3. Coupler envelopes (Ø%.1f, y %.1f .. %.1f)" % (P.COUPLER_W, CPL_Y0, CPL_Y1))
    back = collar & box(-60, 60, -BH - 0.45, YB - 5, -60, 60)
    allc = list(cpl.values())
    things = {"collar (whole)": collar, "collar behind the bay face": back, "lid": lid}
    things.update(env)
    for name, s in things.items():
        g = min((gap(c, s), d) for d, c in cpl.items())
        say(f"   {name:28s} nearest {g[1]:6s} {g[0]:7.3f} mm")
    pairs = []
    for i, a in enumerate(DIGITS):
        for b in DIGITS[i + 1:]:
            pairs.append((cpl[a].distance_to(cpl[b]), a, b))
    pairs.sort()
    say("   coupler to coupler (closest pairs): " + ", ".join(f"{a}/{b} {g:.2f}" for g, a, b in pairs[:3]))
    del allc
    # ---- 4. plug path
    say("\n4. Plug path: the hand's 12-pin plug pulled from its mated place out through the harness opening")
    pz0, pz1 = HO_Z - PLUG["t"] / 2, HO_Z + PLUG["t"] / 2
    sweep = box(-PLUG["w"] / 2, PLUG["w"] / 2, HC["y_plug"] - PLUG["L"], 6.0, pz0, pz1)
    say(f"   plug {PLUG['w']} x {PLUG['t']} through the opening {HO_W} x {HO_H}: {(HO_W - PLUG['w']) / 2:.2f} / "
        f"{(HO_H - PLUG['t']) / 2:.2f} mm per side; swept plug to the collar {gap(sweep, collar):.3f} mm (>= 0.5)")
    say(f"   unplug room: mated plug's front end at y {HC['y_plug']}, bay face y {-BH}: {abs(HC['y_plug']) - BH:.1f} mm "
        f"(= {HC['unplug']} needed, DEFAULT)")
    # ---- extra numbers for W2
    say("\nOther numbers (for W2)")
    for name, s in (("collar", collar), ("lid", lid)):
        say(f"   {name} volume {s.volume / 1000:.2f} cm3 -> {s.volume / 1000 * P.DENSITY['PETG']:.1f} g solid PETG")
    for k in ("index", "middle"):
        p = point_at_y(k, 0)
        say(f"   {k} sheath at ({p.X:.2f}, {p.Z:.2f})")
    with open(os.path.join(out, "wrist_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    collar = build_collar()
    lid = build_lid()
    env = envelopes()
    cpl = couplers()
    frame = import_step(os.path.join(_repo, "cad", "palm_frame_v1", "export", "frame.step"))
    export_step(collar, os.path.join(out, "collar.step"))
    export_step(lid, os.path.join(out, "lid.step"))
    export_stl(to_print_collar(collar), os.path.join(out, "collar_print.stl"))
    export_stl(to_print_lid(lid), os.path.join(out, "lid_print.stl"))
    if "--print-step" in sys.argv:
        export_step(to_print_collar(collar), os.path.join(out, "collar_print.step"))
        export_step(to_print_lid(lid), os.path.join(out, "lid_print.step"))
    envs = list(env.values()) + list(cpl.values()) + list(sheaths().values())
    export_step(Compound(envs), os.path.join(out, "envelopes.step"))
    export_step(Compound([collar, lid, frame] + envs), os.path.join(out, "assembly_with_hand.step"))
    run_checks(collar, lid, frame, env, cpl, out)
    print("exported to", out)


if __name__ == "__main__":
    main()
