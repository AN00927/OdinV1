"""Forearm wrist end v1: the collar and the lid of the forearm's service bay (Phase 3).

PROVISIONAL (Phase 3, brief notes/briefs/2026-11-25_wrist-end-and-cradle.md). Two printed PETG parts:
  collar = the wrist bulkhead (full section, y 0 .. -5) + the service bay's floor and side walls up to
           z = FOREARM_SPLIT_Z (y -5 .. WRIST_BAY_END), with the hand's 4 wrist screws, 2 dowels, 5 tendon holes,
           the harness opening, the hand-connector arms, harness clips, the lid's screw tabs and the tray joint holes;
           its bay carries the five real couplers of cad/coupler_v2 (pull tabs on four, a flush pin on index);
  lid    = the bay's top half-shell (z >= FOREARM_SPLIT_Z, y -5 .. WRIST_BAY_END) with the mode switch + LED board.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/forearm_wrist_v1/forearm_wrist_v1.py [--full]
Without --full: checks 1-4 (check 3 with the real couplers of cad/coupler_v2), about 5 minutes.
--full adds checks 5 (tool lines), 6 (walls), 8 (stresses) and 9 (mass), several minutes more (job W2).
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

from build123d import (Box, Compound, GeomType, Plane, Polygon, Pos, RectangleRounded, Rot, Solid, Text, Vector, Wire,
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
EF_CHAMFER = P.EF_CHAMFER   # 0.4 elephant-foot chamfer on the wrist face's outer edge (bed side); the frame's
                            # wrist face has the same one (params), so the two edges meet
HOLE_CHAMFER = 0.4      # bay-side chamfer of the tendon holes (as the Stage 1 rig)
LID_GAP = 0.15          # lid's pad to the collar's tabs
PAD = P.CSK_PAD         # wall thickened inside under every countersunk screw (1.6+ left under each cone)
TG = P.TRAY_TONGUE      # the tray's tongues (not built here): the collar's joint pads cover their area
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
# lid board (mode switch + LED + 4-pin PH pair underneath)
SB_X, SB_Y = (-11.0, 15.0), (-21.0, -35.0)
RAIL_X = (-8.0, 12.0)   # two rails under the lid's ceiling carry the board (M2 self-tapping screws)
RAIL_W = 5.0
RAIL_Y = (-19.0, -36.0)
SB_SCREWS = ((-8.0, -26.0), (12.0, -32.0))   # (x, y) of the two M2 pilots; 3.0 from the board's side edges, 5.0 from its front edge and 3.0 from its back edge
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
    """Prism from a polygon in the (y, z) plane, from x0 to x1 (+X), whatever way round the points go. The extrusion runs
    along the face's normal, which is -X for a clockwise polygon in (y, z), so a clockwise list is reversed first."""
    area2 = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    pts = list(pts) if area2 > 0 else list(reversed(pts))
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
    band = side_band(WALL + PAD + LID_GAP, TAB_T)
    return band & box(-40, 40, FRONT_TAB_Y[0], FRONT_TAB_Y[1], TAB_Z[0] - 0.01, TAB_Z[1])


def tab_insert_holes():
    holes = []
    for y, z in P.LID_SCREWS:
        hw, _, _ = inner_half(y)
        for sx in (-1, 1):
            xo = sx * (hw - PAD - LID_GAP + 0.6)
            xi = sx * (hw - PAD - LID_GAP - TAB_T - 0.6)
            holes.append(td_rod(INS_D / 2, (xo, y, z), (xi, y, z)))
    return holes


def lid_pads():
    """The lid's wall thickened inside by PAD over the tabs (y -5 .. back of the tab, z 2 .. tab top): 1.6+ under the
    countersinks. It grows from the lid's front edge, so it prints standing."""
    band = loft_y(-BH, YB, WALL - 0.05) - loft_y(-BH + 1, YB - 1, WALL + PAD)
    return band & box(-40, 40, -BH, FRONT_TAB_Y[1], ZS, TAB_Z[1])


def joint_pads():
    """The collar's side walls thickened inside by PAD over the tray tongues' area (1.6+ under the joint countersinks),
    with a 45 deg front end (it faces the bed in the standing print)."""
    y0, y1 = TG["y"]
    z0, z1 = TG["z"]
    xin = lambda y: inner_half(y)[0]                            # noqa: E731
    out = []
    for sx in (-1, 1):
        pts = [(sx * (xin(y0) + 0.05), y0), (sx * (xin(y0 - PAD) - PAD), y0 - PAD), (sx * (xin(y1) - PAD), y1),
               (sx * (xin(y1) + 0.05), y1)]
        out.append(Pos(0, 0, z0) * extrude(Plane.XY * Polygon(*pts, align=None), amount=z1 - z0, dir=(0, 0, 1)))
        # dir: the mirrored outline (sx -1) winds the other way, so its own normal pointed down (z -25 .. -12)
    return out


def csk_holes_x(points, inset_from_outer=0.0, through=WALL + PAD + 1.0):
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
            wedge = Pos(0, 0, zc - 1.0) * extrude(Plane.XY * Polygon(*pts, align=None), amount=2.0, dir=(0, 0, 1))
            # dir: the sx +1 triangle winds the other way, so its own normal put the lip under the post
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
    for k in range(1, 6):          # stops in front of the joint pads (y -32)
        y = -BH - 5.0 * k
        hw, _, _ = inner_half(y)
        z0 = -4.5 if k % 2 == 0 else -3.0
        out.append(box(hw - 0.5, hw + 0.4, y - 0.3, y + 0.3, z0, 0.0))
    return out


def build_collar():
    outer = loft_y(Y0, YB)
    # elephant-foot chamfer: an exact cut (the outline inset EF_CHAMFER at y 0, ruled to the loft's own section at
    # y -EF_CHAMFER), as on the frame's side of the joint; OCC's chamfer on the loft's side faces varied 0.09-0.53
    keep = loft([sec(Y0, EF_CHAMFER), sec(Y0 - EF_CHAMFER)], ruled=True)
    outer = outer - (box(-60, 60, Y0 + 1.0, Y0 - EF_CHAMFER, -40, 40) - keep)
    inner = loft_y(-BH, YB - 1.0, WALL)
    c = outer - inner
    c -= box(-60, 60, -BH, YB - 5, ZS, 60)                     # the lid's half above the split, behind the bulkhead
    c += lid_tabs()
    for jp in joint_pads():
        c += jp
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
    lid += lid_pads()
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
    """Ø4 stand-ins of the couplers' swept travel (coupler_v1 era; kept for reference, the checks use real_coupler())."""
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
    # lid board: switch, LED, 4-pin PH pair underneath (the switch lead)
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


def run_checks(collar, lid, frame, env, cpl, out, full=False):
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
    fw = ff.outer_wire()
    cw = section_holes(collar, -0.01)[0].outer_wire()
    dev = max(max(cw.distance_to(fw.position_at(i / 400)) for i in range(400)),
              max(fw.distance_to(cw.position_at(i / 400)) for i in range(400)))
    sec0 = sec(0.0).faces()[0].outer_wire()
    ins = [sec0.distance_to(fw.position_at(i / 400)) for i in range(400)]
    say(f"   outline at the joint line: frame at y +0.01 vs collar at y -0.01 (both inside their {EF_CHAMFER} mm "
        f"elephant-foot chamfers): max deviation {dev:.3f} mm")
    say(f"   frame's face outline inset from the collar's nominal loft section at y 0: {min(ins):.3f} .. {max(ins):.3f} mm "
        f"(= the chamfer, {EF_CHAMFER - 0.01:.2f} at y 0.01)")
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
    openings = (slab_c & loft_y(Y0, YB, EF_CHAMFER)) - collar      # inside the chamfers (both parts have one)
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
    # ---- 3. the real couplers (coupler_v2)
    check_real_couplers(collar, lid, env, say)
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
    if full:
        full_checks(collar, lid, frame, env, cpl, say)
    with open(os.path.join(out, "wrist_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


# ============================================================== real couplers (check 3, job R2b) ==========
_C2 = []


def c2():
    """coupler_v2 (the real couplers), imported on first use (it imports nothing from here)."""
    if not _C2:
        sys.path.insert(0, os.path.join(_repo, "cad", "coupler_v2"))
        import coupler_v2
        _C2.append(coupler_v2)
    return _C2[0]


def real_coupler(d, s, roll_extra=0.0, pulled=False):
    return Compound(list(c2().coupler_in_bay(d, s, roll_extra=roll_extra, pulled=pulled).values()))


def check_real_couplers(collar, lid, env, say):
    """Check 3: the real couplers (coupler_v2: body, pin, tab, crimp, knot; COUPLER_DIGITS) at the open stop, mid and full
    travel, design roll and +-10 deg, at rest and pulled by the stroke, against the collar, the lid and the envelopes (OCC
    distances; an overlap prints as minus its volume in mm3). The lid-screw tabs and the lid's pads are listed on their own.
    bay_check.py does the fine scan (17 positions, every pair)."""
    C2 = c2()
    say("\n3. The real couplers (coupler_v2, COUPLER_DIGITS) against the fixed parts: open stop, mid and full travel, design "
        "roll and +-10 deg, at rest and pulled (OCC; need >= 1.0 at rest, aim >= 0.3 pulled; a negative number is an "
        "overlap in mm3; the crimp's 0.5 to the bay face at the open stop is by design)")
    tabs, pads = lid_tabs(), lid_pads()
    back = collar & box(-60, 60, -BH - 0.45, YB - 5, -60, 60)
    back_no_tabs = back - tabs
    things = {"collar behind the bay face (no lid tabs)": back_no_tabs, "lid (no pads)": lid - pads}
    for t in tabs.solids():
        things[f"lid-screw tab {'thumb' if t.center().X < 0 else 'little'} side"] = t
    for p in pads.solids():
        things[f"lid pad {'thumb' if p.center().X < 0 else 'little'} side"] = p
    things.update(env)
    worst = {}
    for d in DIGITS:
        tm = C2.travel_max(d)
        for s in (0.0, tm / 2, tm):
            for dr in (-10.0, 0.0, 10.0):
                for pulled in (False, True):
                    C = real_coupler(d, s, dr, pulled)
                    cb = C.bounding_box()
                    for n, t in things.items():
                        tb = t.bounding_box()
                        lb = max(tb.min.X - cb.max.X, cb.min.X - tb.max.X, tb.min.Y - cb.max.Y, cb.min.Y - tb.max.Y,
                                 tb.min.Z - cb.max.Z, cb.min.Z - tb.max.Z)
                        key = (n, pulled)
                        if lb > 6.0:                         # far apart: keep only the bounding-box bound
                            if key not in worst or lb < worst[key][0]:
                                worst[key] = (lb, d, s, dr, True)
                            continue
                        g = gap(C, t)
                        if key not in worst or g < worst[key][0]:
                            worst[key] = (g, d, s, dr, False)
    for pulled in (False, True):
        need = 0.3 if pulled else 1.0
        say(f"   {'pulled by the stroke' if pulled else 'at rest'}:")
        for (n, _), (g, d, s, dr, bound) in sorted(((k, v) for k, v in worst.items() if k[1] == pulled),
                                                  key=lambda kv: kv[1][0]):
            if bound:
                say(f"      {n:40s} more than {g:5.1f} mm from every coupler (bounding boxes)")
                continue
            flag = "" if g >= need or n.startswith("collar behind") else f"<- under {need}"
            say(f"      {n:40s} nearest {d:6s} {g:8.3f} (travel {s:5.2f}, roll {dr:+.0f}) {flag}")
    pairs = []
    for i, a in enumerate(DIGITS):
        for b in DIGITS[i + 1:]:
            best = math.inf
            for sa in (0.0, C2.travel_max(a) / 2, C2.travel_max(a)):
                A = real_coupler(a, sa)
                for sb in (0.0, C2.travel_max(b) / 2, C2.travel_max(b)):
                    best = min(best, A.distance_to(real_coupler(b, sb)))
            pairs.append((best, a, b))
    pairs.sort()
    say("   pairs at design roll, open / mid / full each (bay_check.py checks every pair on a 17 x 17 x 3 x 3 grid): closest "
        + ", ".join(f"{a}/{b} {g:.2f}" for g, a, b in pairs[:3]))


# ============================================================== full checks (--full, job W2) ==
# Checks 5 (tool lines), 6 (walls), 8 (stresses, hand calculations: all E) and 9 (mass) of the brief. They need about
# 3-4 minutes, so they run only with --full. Every number lands in export/wrist_report.txt.
LIDOFF_ENV = ("hand_plug_mated", "header", "connector_board", "board_screw_r", "board_screw_u", "hand_harness",
              "forearm_harness")        # envelopes that stay in the bay with the lid off (the lid board goes with the lid)
HEX_KEY = {2.5: (56.0, 18.0), 2.0: (50.0, 16.0)}   # across flats: (long leg, short leg), ISO 2936 (from memory: check the key)
KEY_INSERT = 2.0                # how far the key's tip sits in the socket (DEFAULT; DIN 912 M3 socket depth >= 1.3)
HEAD_TOP_Y = -(BH + WASHER_T + HEAD_H)   # top of a wrist screw's head (bay side): -8.5
V_EPS = 1e-3                    # an overlap smaller than this (mm3) is a touch, not a collision


def _axis_index(v):
    c = (v.X, v.Y, v.Z)
    return max(range(3), key=lambda i: abs(c[i]))


def slab_box(c, axis, half, big=150.0):
    dims = [2 * big] * 3
    dims[axis] = 2 * half
    return Pos(c[0], c[1], c[2]) * Box(*dims)


def hit_names(shape, obs):
    return [n for n, o in obs.items() if overlap(shape, o) > V_EPS]


def key_swing(H, axis_in, e1, e2, af, obs, ins=KEY_INSERT, step=2.0):
    """Swing of an L-key (hex key) in a screw. H = the screw head's top point on the screw axis, axis_in = unit vector
    from the key's bend into the screw, e1/e2 = the plane the long leg swings in (angle 0 along e1, + toward e2).
    The key is modelled as two round legs at the hex's across-corners size: the short leg from the head to the bend,
    the long leg from the bend outward. `obs` = {name: solid}. Returns the short leg's hits and the free arcs."""
    L1, L2 = HEX_KEY[af]
    rr = af / math.cos(math.radians(30)) / 2
    H, axis_in, e1, e2 = Vector(H), Vector(axis_in), Vector(e1), Vector(e2)
    C = H + axis_in * (ins - (L2 - af / 2))            # the bend (centre lines)
    short = rod(rr, H, C)
    short_hits = hit_names(short, obs)
    ax = _axis_index(axis_in)
    slab = slab_box((C.X, C.Y, C.Z), ax, rr + 0.3)
    S = {n: o & slab for n, o in obs.items()}
    S = {n: s for n, s in S.items() if vol(s) > V_EPS}
    allS = Compound([sd for s in S.values() for sd in s.solids()]) if S else None
    long_len = L1 - af / 2

    def leg(th):
        u = e1 * math.cos(math.radians(th)) + e2 * math.sin(math.radians(th))
        return rod(rr, C, C + u * long_len)

    def blocked(th):
        return allS is not None and overlap(leg(th), allS) > V_EPS

    def culprit(th):
        l = leg(th)
        out = []
        for n, s in S.items():
            if overlap(l, s) > V_EPS:
                c = (l & s).center()
                out.append(f"{n} at ({c.X:.1f}, {c.Y:.1f}, {c.Z:.1f})")
        return out

    n = int(round(360 / step))
    flags = [blocked(i * step) for i in range(n)]
    res = dict(C=C, short_hits=short_hits, arcs=[], full=not any(flags), bend_dist=(C - H).length)
    if res["full"]:
        return res
    start = flags.index(True)
    runs, cur = [], None
    for k in range(1, n + 1):
        i = (start + k) % n
        if not flags[i]:
            cur = [i, i] if cur is None else [cur[0], i]
        elif cur is not None:
            runs.append(tuple(cur))
            cur = None
    if cur is not None:
        runs.append(tuple(cur))
    for i0, i1 in runs:
        if i1 < i0:
            i1 += n
        lo_b, lo_f = (i0 - 1) * step, i0 * step                  # blocked -> free
        hi_f, hi_b = i1 * step, (i1 + 1) * step                  # free -> blocked
        for _ in range(4):
            m = (lo_b + lo_f) / 2
            if blocked(m):
                lo_b = m
            else:
                lo_f = m
            m = (hi_f + hi_b) / 2
            if blocked(m):
                hi_b = m
            else:
                hi_f = m
        a, b = lo_f, hi_f
        shift = 360.0 * math.floor((a + 180.0) / 360.0)
        a, b = a - shift, b - shift
        res["arcs"].append(dict(a=a, b=b, width=b - a, why_a=culprit(a - 0.6), why_b=culprit(b + 0.6)))
    res["arcs"].sort(key=lambda r: -r["width"])
    return res


def _arc_text(r):
    if r["full"]:
        return "free all round (360 deg)"
    if not r["arcs"]:
        return "no free direction"
    out = []
    for arc in r["arcs"][:3]:
        if arc["width"] < 5:
            continue
        out.append(f"{arc['a']:+.0f} .. {arc['b']:+.0f} deg ({arc['width']:.0f} deg wide); stops at {arc['a']:+.0f} deg: "
                   f"{'; '.join(arc['why_a']) or '?'}; stops at {arc['b']:+.0f} deg: {'; '.join(arc['why_b']) or '?'}")
    return " | ".join(out) if out else "no free arc of 5 deg or more"


def ray_free(p, d, r, obs, length=100.0):
    """Free length along d from p for a cylinder of radius r, and the first obstacle (bbox corner nearest to p)."""
    p, d = Vector(p), Vector(d).normalized()
    cyl = rod(r, p, p + d * length)
    cb = cyl.bounding_box()
    best, who = length, None
    for n, o in obs.items():
        ob = o.bounding_box()
        if (ob.max.X < cb.min.X or ob.min.X > cb.max.X or ob.max.Y < cb.min.Y or ob.min.Y > cb.max.Y
                or ob.max.Z < cb.min.Z or ob.min.Z > cb.max.Z):
            continue
        inter = cyl & o
        if vol(inter) <= V_EPS:
            continue
        ib = inter.bounding_box()
        t = min((Vector(x, y, z) - p).dot(d) for x in (ib.min.X, ib.max.X) for y in (ib.min.Y, ib.max.Y)
                for z in (ib.min.Z, ib.max.Z))
        if t < best:
            best, who = max(t, 0.0), n
    return best, who


def screw_names():
    return {(x, z): f"{'upper' if z > 0 else 'lower'} {'thumb' if x < 0 else 'little'} side" for x, z in P.WRIST_SCREWS}


def check_tool_lines(collar, lid, frame, env, cpl, say):
    say("\n5. Tool lines (lid off; couplers taken out unless stated; the lid board is on the lid)")
    base = {"collar": collar, "frame": frame}
    base.update({k: env[k] for k in LIDOFF_ENV})
    # the real couplers (coupler_v2): parked at the open stop, and "anywhere" = each at 5 positions over its travel
    withc = dict(base)
    for d in DIGITS:
        tm = c2().travel_max(d)
        withc[f"coupler {d}"] = Compound([real_coupler(d, tm * k / 4) for k in range(5)])
    parked = dict(base)
    parked.update({f"coupler {d}": real_coupler(d, 0.0) for d in DIGITS})
    af, (L1, L2) = 2.5, HEX_KEY[2.5]
    say(f"   Wrist screws (4 x M3 socket head + washer, head top y {HEAD_TOP_Y}): 2.5 mm L-key (ISO 2936: long leg {L1:.0f}, "
        f"short leg {L2:.0f}), tip {KEY_INSERT} mm into the socket, modelled with round legs at the hex's across-corners size.")
    say("   Angle = where the long leg points in the plane across the bay (0 = straight up +Z, + toward +X = the little-finger "
        "side, -90 = toward the thumb side); the arc is the range the long leg can sweep without touching anything.")
    for (x, z), name in screw_names().items():
        H = (x, HEAD_TOP_Y, z)
        r = key_swing(H, (0, 1, 0), (0, 0, 1), (1, 0, 0), af, base)
        say(f"   {name:18s} screw ({x:+.1f}, {z:+.1f}): short leg from the head (y {HEAD_TOP_Y}) to the bend at y "
            f"{r['C'].Y:.2f}; short leg hits: {r['short_hits'] or 'nothing'}")
        say(f"      swing: {_arc_text(r)}")
        r1 = key_swing(H, (0, 1, 0), (0, 0, 1), (1, 0, 0), af, parked)
        say(f"      with the real couplers parked at the open stop (stack y {CPL_Y0:.1f} .. {CPL_Y0 - P.COUPLER_STACK:.1f}, "
            f"design roll): {_arc_text(r1)}")
        if z < 0:
            r2 = key_swing(H, (0, 1, 0), (0, 0, 1), (1, 0, 0), af, withc)
            say(f"      with the real couplers anywhere in their travel (each at 0, 1/4, 1/2, 3/4 and full travel, design "
                f"roll): {_arc_text(r2)}")
        if r["arcs"]:
            wd = r["arcs"][0]["width"]
            say(f"      -> widest free arc {wd:.0f} deg (limit >= 60): {'PASS' if wd >= 60 and not r['short_hits'] else 'FAIL'}")
    # tip-depth sensitivity of the lower screws (the bend moves with how far the key goes in)
    for ins in (1.3, 3.0):
        for (x, z), name in screw_names().items():
            if z < 0 and x < 0:
                r = key_swing((x, HEAD_TOP_Y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0), af, base, ins=ins)
                if r["arcs"]:
                    say(f"   sensitivity: {name} screw, key tip {ins} mm in the socket (bend at y {r['C'].Y:.2f}): widest arc "
                        f"{r['arcs'][0]['a']:+.0f} .. {r['arcs'][0]['b']:+.0f} deg = {r['arcs'][0]['width']:.0f} deg")
    # lid screws and tray-joint screws: along X from the outside
    say("   Lid screws (2 x M3 countersunk, ISO 10642: 2.0 mm key, long leg 50, short leg 16) and tray-joint screws "
        "(4 x M3 countersunk, the same key): straight along X from the outside.")
    full_obs = dict(base)
    full_obs["lid"] = lid
    full_obs.update({k: env[k] for k in env if k not in LIDOFF_ENV})
    for label, pts in (("lid screw", P.LID_SCREWS), ("joint screw", P.COLLAR_JOINT_SCREWS)):
        for (y, z) in pts:
            for sx in (-1, 1):
                xo = wt(y)[0] / 2
                H = (sx * xo, y, z)
                line_o, line_who = ray_free((sx * (xo + 0.5), y, z), (sx, 0, 0), 1.16, full_obs, length=120.0)
                # largest handle radius that fits round the line from 10 mm outside the wall on
                far = rod(0.05, (sx * (xo + 10), y, z), (sx * (xo + 100), y, z))
                d_wall = min(far.distance_to(o) for n, o in full_obs.items() if n in ("collar", "lid"))
                d_hand = min(far.distance_to(o) for n, o in full_obs.items() if n not in ("collar", "lid"))
                r = key_swing(H, (-sx, 0, 0), (0, 0, 1), (0, 1, 0), 2.0, full_obs, step=10.0)
                side = "thumb side (-X)" if sx < 0 else "little side (+X)"
                say(f"   {label} y {y:+.1f} z {z:+.1f}, {side}: free line outward {line_o:.0f}+ mm (blocked by {line_who or 'nothing'} "
                    f"within 120 mm); a handle held 10 mm off the wall (radius up to {d_wall:.1f}, the wall itself) clears the hand and "
                    f"envelopes by {d_hand:.1f} mm; L-key swing in the Y-Z plane: {_arc_text(r)}; short leg hits {r['short_hits'] or 'nothing'}")
    say("   (the thumb and fingers are not in this model: the frame alone is the hand here)")
    # connector
    say("   Hand connector (12-pin PH pair): pull the plug along +Y by hand or tweezers, lid off.")
    pz0, pz1 = HO_Z - PLUG["t"] / 2, HO_Z + PLUG["t"] / 2
    plug = env["hand_plug_mated"]
    near = sorted((gap(plug, o), n) for n, o in (("collar (arms, tabs, walls)", collar), ("forearm harness", env["forearm_harness"]),
                                                 ("connector board screws", env["board_screw_r"])))
    say(f"      room in front of the mated plug: to the bay face {abs(HC['y_plug']) - BH:.1f} mm, and on through the opening "
        f"to the hand's wrist face {abs(HC['y_plug']):.1f} mm (the opening is {HO_W} x {HO_H}, the plug {PLUG['w']} x {PLUG['t']}); "
        f"needed: about {HC['unplug']} mm (DEFAULT, check on a real PH pair)")
    say("      plug to nearest parts: " + ", ".join(f"{n} {g:.2f}" for g, n in near)
        + f"; plug top (z {pz1:.2f}) has nothing above it with the lid off; below it the nearest part is the forearm harness")
    arm_gap = min(gap(plug, a) for a in arms())
    say(f"      sides: the two connector arms are {arm_gap:.2f} mm from the plug (too tight to pinch it from the sides; grip it "
        f"top and bottom)")
    # coupler pins: checked in cad/coupler_v2/bay_check.py with the real couplers
    say("   Coupler pins: checked with the real couplers in cad/coupler_v2/bay_check.py (export/bay_report.txt): check 4 = a")
    say("   Ø3 probe into each pull tab's ring (thumb, middle, ring, little), check 5 = index's flush pin pushed out with a 1.5 mm")
    say("   hex key from the thumb side (lid off, the collar's lid-screw tabs in place).")


def check_walls(collar, lid, say):
    say("\n6. Walls (rule: >= %.1f mm). Each number is the distance between two voids, i.e. the wall between them." % P.MIN_WALL)
    rows = []

    def add(label, a, b):
        d, pa, pb = a.distance_to_with_closest_points(b)
        m = (pa + pb) / 2
        rows.append((d, label, (m.X, m.Y, m.Z)))

    outer = loft_y(Y0, YB)
    lat = lambda s: Compound([f for f in s.faces() if abs(f.normal_at().Y) < 0.5])    # noqa: E731
    outer_lat = lat(outer)
    inner_lat = lat(loft_y(-BH, YB - 1.0, WALL))                # noqa: F841 (kept for reference)
    pad_lat = lat(loft_y(-BH, YB - 1.0, WALL + PAD))            # the pads' inner faces (under each countersink)
    bh_box = box(-60, 60, -BH, 0, -60, 60)
    # ---- bulkhead voids (y -5 .. 0): tendon holes with their chamfers, screws, dowels, harness opening
    V = {}
    for d in DIGITS:
        a, u = tendon_line(d)
        pb = point_at_y(d, -BH)
        V[f"tendon hole {d}"] = (rod(HOLE_D / 2, a - u * (1 / -u.Y), a + u * ((BH + 1) / -u.Y)) +
                                 cone(HOLE_D / 2 + HOLE_CHAMFER + 0.6, HOLE_D / 2 - 0.1, pb - Vector(0, 0.6, 0),
                                      pb + Vector(0, HOLE_CHAMFER + 0.1, 0))) & bh_box
    for i, (x, z) in enumerate(P.WRIST_SCREWS):
        V[f"wrist screw hole {screw_names()[(x, z)]}"] = rod(M3_CLEAR / 2, (x, 1, z), (x, -BH - 1, z)) & bh_box
    for i, (x, z) in enumerate(P.WRIST_DOWELS):
        V[f"dowel hole {'thumb' if x < 0 else 'little'} side"] = rod(DOWEL_HOLE / 2, (x, 1, z), (x, -BH - 1, z)) & bh_box
    V["harness opening"] = box(HO_X - HO_W / 2, HO_X + HO_W / 2, 0, -BH, HO_Z - HO_H / 2, HO_Z + HO_H / 2)
    names = list(V)
    for i, a in enumerate(names):
        add(f"{a} to the outside", V[a], outer_lat)
        for b in names[i + 1:]:
            add(f"{a} to {b}", V[a], V[b])
    # sheath ends: the Ø4 disc on the front face against its neighbours
    for d in DIGITS:
        a, u = tendon_line(d)
        disc = rod(SHEATH_D / 2, a, a - u * (0.05 / -u.Y))
        add(f"sheath end {d} (Ø{SHEATH_D}) to the outside", disc, outer_lat)
        for n, v in V.items():
            if n != f"tendon hole {d}":
                add(f"sheath end {d} (Ø{SHEATH_D}) to {n}", disc, v)
    # ---- joint countersinks (collar) and lid countersinks
    end_faces = Compound([f for f in collar.faces() if abs(f.center().Y - YB) < 1e-3 and f.normal_at().Y < -0.99])
    top_faces = Compound([f for f in collar.faces() if abs(f.center().Z - ZS) < 1e-3 and f.normal_at().Z > 0.99])
    csk = csk_holes_x(P.COLLAR_JOINT_SCREWS)
    voids = {}
    for pi, pt in enumerate(P.COLLAR_JOINT_SCREWS):
        for k, sx in enumerate((-1, 1)):
            td_, cn_ = csk[pi * 4 + k * 2], csk[pi * 4 + k * 2 + 1]
            voids[(pi, sx)] = ((td_ + cn_) & outer, cn_ & outer)
    for (pi, sx), (v, cn_) in voids.items():
        y, z = P.COLLAR_JOINT_SCREWS[pi]
        tag = f"joint countersink y {y:.0f} z {z:+.1f} {'thumb' if sx < 0 else 'little'} side"
        add(f"{tag} to the wall top (z {ZS})", v, top_faces)
        add(f"{tag} to the back end face (y {YB})", v, end_faces)
        add(f"{tag}: seat under the cone to the pad's inner face (neck)", cn_, pad_lat)
        slab = Pos(0, YB + 0.005, 0) * Box(200, 0.01, 200)
        cut = vol(v & slab) / 0.01
        if cut > 1e-3:
            bb = (v & slab).bounding_box()
            say(f"   {tag}: breaks out through the back end face: notch {cut:.2f} mm2 in the end face, z {bb.min.Z:+.2f}..{bb.max.Z:+.2f}")
        if pi == 0:
            add(f"joint countersinks z {P.COLLAR_JOINT_SCREWS[0][1]:+.1f} and z {P.COLLAR_JOINT_SCREWS[1][1]:+.1f}, "
                f"{'thumb' if sx < 0 else 'little'} side: web between them", v, voids[(1, sx)][0])
    # ---- lid-screw tabs: insert holes (through the tab) against the tab's free faces
    tabs = lid_tabs()
    tab_top = Compound([f for f in tabs.faces() if f.normal_at().Z > 0.99 and abs(f.center().Z - TAB_Z[1]) < 0.01])
    tab_back = Compound([f for f in tabs.faces() if f.normal_at().Y < -0.99 and abs(f.center().Y - FRONT_TAB_Y[1]) < 0.01])
    for h in tab_insert_holes():
        c = h.center()
        add(f"lid-screw insert hole x {c.X:+.0f} to the tab top (z {TAB_Z[1]})", h, tab_top)
        add(f"lid-screw insert hole x {c.X:+.0f} to the tab's back edge (y {FRONT_TAB_Y[1]})", h, tab_back)
    # ---- connector arms: M2 pilots
    for a, p in zip(arms(), arm_pilots()):
        add(f"connector arm x {p.center().X:+.1f}: M2 pilot to the arm's sides", p, Compound([f for f in a.faces()
            if abs(f.normal_at().Y) < 0.5]))
    # ---- lid
    lid_bottom = Compound([f for f in lid.faces() if abs(f.center().Z - ZS) < 1e-3 and f.normal_at().Z < -0.99])
    lcsk = csk_holes_x(P.LID_SCREWS)
    louter = loft_y(-BH, YB)
    for k, sx in enumerate((-1, 1)):
        v = (lcsk[k * 2] + lcsk[k * 2 + 1]) & louter
        add(f"lid countersink {'thumb' if sx < 0 else 'little'} side to the lid's lower edge (z {ZS})", v, lid_bottom)
        add(f"lid countersink {'thumb' if sx < 0 else 'little'} side: seat under the cone to the lid's inner face (neck)",
            lcsk[k * 2 + 1] & louter, lat(loft_y(-BH + 1, YB - 1, WALL + PAD)))
    zb = board_top_z()
    sx_, sy_ = P.MODE_SWITCH_XY
    lx, ly = P.MODE_LED_XY
    swh = td_rod(SW_HOLE / 2, (sx_, sy_, zb), (sx_, sy_, wt(sy_)[1] / 2 + 1))
    ledh = td_rod(LED_HOLE / 2, (lx, ly, zb), (lx, ly, wt(ly)[1] / 2 + 1))
    add("switch hole to the LED hole", swh, ledh)
    # the rails as built in the lid: their two flat side faces (x = xc -+ RAIL_W/2), read from the lid itself
    def rail_sides(xc):
        want = (xc - RAIL_W / 2, xc + RAIL_W / 2)
        fs = [f for f in lid.faces() if f.geom_type == GeomType.PLANE and abs(abs(f.normal_at().X) - 1) < 1e-6
              and f.center().Z > zb - 0.01 and min(abs(f.center().X - w) for w in want) < 1e-3]
        return fs, want
    for xc in RAIL_X:
        fs, want = rail_sides(xc)
        xs = sorted({round(f.center().X, 3) for f in fs})
        ok = len(xs) == 2 and all(abs(a - b) < 1e-3 for a, b in zip(xs, want))
        say(f"   lid rail at x {xc:+.0f}: built side faces at x {xs} (intended {[round(w, 3) for w in want]}): "
            f"{'placed as intended' if ok else 'MISPLACED'}")
        rf = Compound(fs)
        add(f"switch hole to the rail at x {xc:+.0f}", swh & louter, rf)
        add(f"LED hole to the rail at x {xc:+.0f}", ledh & louter, rf)
    for (x, y), xc in zip(SB_SCREWS, RAIL_X):
        pil = rod(M2_PILOT / 2, (x, y, zb - 0.01), (x, y, zb + 4.5))
        rf = Compound(rail_sides(xc)[0])
        add(f"lid rail x {xc:+.0f}: M2 pilot to the rail's sides", pil, rf)
        ends = [f for f in lid.faces() if f.geom_type == GeomType.PLANE and abs(f.normal_at().X) < 0.01
                and abs(f.normal_at().Z) < 0.99 and xc - RAIL_W / 2 < f.center().X < xc + RAIL_W / 2 and f.center().Z > zb - 0.01]
        add(f"lid rail x {xc:+.0f}: M2 pilot to the rail's 45 deg front end / flat back end", pil, Compound(ends))
        add(f"lid rail x {xc:+.0f}: M2 pilot top to the lid's outside", pil,
            Compound([f for f in louter.faces() if f.normal_at().Z > 0.5]))
        ring = (rod(M2_PILOT / 2 + 0.5, (x, y, zb + 1.0), (x, y, zb + 4.0)) - rod(M2_PILOT / 2, (x, y, zb), (x, y, zb + 4.5)))
        solid_ring = vol(ring & lid) / max(vol(ring), 1e-9)
        say(f"   lid rail x {xc:+.0f}: material in a 0.5 mm ring round the pilot (z +1.0 .. +4.0 above the rail's bottom): {solid_ring * 100:.0f} % "
            f"({'in the rail' if solid_ring > 0.95 else 'NOT IN THE RAIL'})")
    # ---- by design
    rows.append((CLIP_T, "harness clip posts (by design, 4 on the bay face, 4 on the floor)", (0, 0, 0)))
    rows.append((WALL, "shell wall, collar and lid (by design)", (0, 0, 0)))
    rows.sort(key=lambda r: r[0])
    say("   the 12 smallest, with where (x, y, z of the nearest point):")
    for d, label, w in rows[:12]:
        say(f"      {d:6.3f}  {label}  at ({w[0]:+.1f}, {w[1]:+.1f}, {w[2]:+.1f})")
    below = [r for r in rows if r[0] < P.MIN_WALL - 1e-6]
    say(f"   under {P.MIN_WALL} mm: {len(below)}")
    for d, label, w in below:
        say(f"      {d:6.3f}  {label}")
    say("   (a symmetric pair gives the same number on both sides.)")
    bulk = [r for r in rows if any(k in r[1] for k in ("tendon hole", "wrist screw hole", "dowel hole", "harness opening"))
            and "sheath end" not in r[1]]
    sheath = [r for r in rows if "sheath end" in r[1]]
    say("   bulkhead holes among themselves and to the outside (y 0 .. -5, chamfers included): smallest "
        + "; ".join(f"{d:.2f} {label}" for d, label, _ in bulk[:3]))
    say("   sheath ends (the Ø%.1f disc on the front face) to their neighbours: smallest " % SHEATH_D
        + "; ".join(f"{d:.2f} {label}" for d, label, _ in sheath[:3]))
    big = [r for r in rows if r[0] >= 1.6 and "sheath end" not in r[1] and "tendon hole" not in r[1]
           and "wrist screw hole" not in r[1] and "dowel hole" not in r[1] and "harness opening" not in r[1]]
    say("   other walls over the limit, smallest first: " + "; ".join(f"{d:.2f} {label}" for d, label, _ in big[:8]))
    return rows


def check_stress(collar, say):
    say("\n8. Stresses (hand calculations, all E: estimates; PETG along its layers ~ 45 MPa, across them ~ 25-30 MPa, E ~ 2000 MPa)")
    F40, F10 = P.TENDON_PULL_PEAK, 10.0
    A = math.pi / 4 * (SHEATH_D ** 2 - HOLE_D ** 2)
    say(f"   a) Sheath end on the bulkhead's front face: annulus Ø{HOLE_D}..{SHEATH_D} = {A:.2f} mm2. {F40:.0f} N burst: "
        f"{F40 / A:.2f} MPa; {F10:.0f} N holding: {F10 / A:.2f} MPa (sustained limit 5 MPa).")
    tilt = {d: math.degrees(math.acos(abs(tendon_line(d)[1].Y))) for d in DIGITS}
    worst = max(tilt, key=tilt.get)
    al = tilt[worst]
    say(f"      The sheath leaves the hand along the tendon line, tilted up to {al:.1f} deg ({worst}) from the face's normal. A "
        f"sheath end cut flush with the face at that angle bears with F cos^2(a)/A = {F40 * math.cos(math.radians(al)) ** 2 / A:.2f} MPa. "
        f"One cut square to its axis touches along an edge first and beds in (PTFE yields at ~10 MPa): cut the ends flush.")
    # b) the bulkhead's upper part with the lid off
    b = wt(0.0)[0]
    t = BH
    Imom = b * t ** 3 / 12.0
    arms_ = {"index": P.WRIST_TENDON_XZ["index"][1] - ZS, "middle": P.WRIST_TENDON_XZ["middle"][1] - ZS}
    M = sum(F40 * a for a in arms_.values())
    sig = M * (t / 2) / Imom
    top = wt(0.0)[1] / 2
    Lc = top - ZS
    delta = sum(F40 * a ** 2 * (3 * Lc - a) / (6 * 2000.0 * Imom) for a in arms_.values())
    say(f"   b) Bulkhead above the split (z {ZS}..{top:.1f}), lid off, treated as a cantilever {b:.1f} wide x {t:.0f} thick from the "
        f"wall tops: two upper sheaths (index lever {arms_['index']:.0f} mm, middle {arms_['middle']:.0f} mm) at {F40:.0f} N: "
        f"M = {M:.0f} N.mm, I = {Imom:.0f} mm4, bending stress {sig:.2f} MPa (x3 for the sharp corner where the wall tops end: "
        f"{3 * sig:.1f} MPa), tip deflection {delta * 1000:.0f} um. Along the layers (the bulkhead is printed standing on its face). "
        f"The hand's 4 screws and 2 dowels hold the same face stiffer still.")
    # c) wrist screws
    Aw = math.pi / 4 * (WASHER_D ** 2 - M3_CLEAR ** 2)
    Ah = math.pi / 4 * (HEAD_D ** 2 - M3_CLEAR ** 2)
    say(f"   c) Wrist screws: study 12 section 7 gives 15 N per upper screw (18 N with the hand's weight); a 20 N knock at the "
        f"fingertips 150 mm out gives a bound of (20 x 150 / 29 mm) / 2 = {20 * 150 / 29 / 2:.0f} N per screw. Insert pull-out "
        f"400..1000 N (E): margin >= {400 / (20 * 150 / 29 / 2):.0f} at the bound, >= {400 / 18:.0f} at 18 N.")
    say(f"      Head pressure: washer Ø{WASHER_D} on a Ø{M3_CLEAR} hole = {Aw:.1f} mm2 -> 5 MPa at {5 * Aw:.0f} N preload; "
        f"without the washer (head Ø{HEAD_D}) {Ah:.1f} mm2 -> {5 * Ah:.0f} N. Preload by torque T = K F d (K 0.2): "
        f"{5 * Aw:.0f} N <-> {0.2 * 5 * Aw * 3.0 / 1000:.2f} N.m, i.e. 'snug', not tight. Dowels: shear of a 20 N knock on "
        f"2 dowels, bearing on the 4 mm in the collar: {20 / 2 / (P.PIN_D * 4):.2f} MPa.")
    # d) the joint at y -47
    ef = [f for f in collar.faces() if abs(f.center().Y - YB) < 1e-3 and f.normal_at().Y < -0.99]
    Aend = sum(f.area for f in ef)
    say(f"   d) Joint at y {YB}: the collar's end face (the wall ends that bear on the tray's front face) is {Aend:.0f} mm2. "
        f"All five tendons at {F40:.0f} N (a bound; the sheaths push the bulkhead toward the drives) = {5 * F40:.0f} N: "
        f"{5 * F40 / Aend:.2f} MPa in compression. The four M3 screws are not in that path.")
    M2 = 20 * (150 + abs(YB))
    Fs = M2 / 20.0 / 4
    say(f"      Bending bound (not a design case): 20 N at the fingertips {150 + abs(YB)} mm from the joint = {M2:.0f} N.mm; the "
        f"open side is held by the four countersunk screws in shear over a ~20 mm lever: {Fs:.0f} N each, bearing on the 2.5 mm "
        f"collar wall {Fs / (3.0 * WALL):.1f} MPa (PETG ~ 30 MPa).")
    # e) lid screws and the mode switch
    Awall = 2 * WALL * (abs(YB) - BH)
    say(f"   e) Pressing the mode switch (about 3 N, down): the lid is pushed onto the collar's wall tops ({Awall:.0f} mm2, "
        f"{3 / Awall:.3f} MPa), so the 2 lid screws carry 0 N (they act sideways along X and hold the lid against lifting). "
        f"The switch board hangs under the lid on 2 M2 screws: the press pulls them with 3 N / 2 = 1.5 N each (self-tapping "
        f"M2 in PETG ~ 150..300 N, E). Lifting the lid's back edge by hand (say 10 N) = 10 N on the lid screws' inserts "
        f"(400..1000 N).")


def check_mass(collar, lid, say):
    say("\n9. Mass (PETG %.2f g/cm3)" % P.DENSITY["PETG"])
    bh_v = vol(collar & box(-60, 60, 0, -BH, -60, 60))
    rest = collar.volume - bh_v
    lines_ = 4 * 0.42
    fill_bh = (2 * lines_ + 0.15 * (BH - 2 * lines_)) / BH
    rho = P.DENSITY["PETG"] / 1000.0
    mc = (bh_v * fill_bh + rest * 1.0) * rho
    ml = lid.volume * 1.0 * rho
    say(f"   Fill factor: the walls are 2.5 mm = 6 perimeter lines, so they print solid (factor 1.0); the 5 mm bulkhead has 4 "
        f"walls ({lines_:.2f} mm) on each face and 15 % infill between: {fill_bh:.2f}. palm_frame_v1's 0.45 is for chunky parts "
        f"and would under-count these thin-walled ones by about half.")
    say(f"   collar: solid {collar.volume * rho:.1f} g; bulkhead {bh_v / 1000:.2f} cm3 x {fill_bh:.2f} + rest {rest / 1000:.2f} cm3 x 1.0 "
        f"= {mc:.1f} g.  lid: solid {lid.volume * rho:.1f} g, factor 1.0 = {ml:.1f} g.  Total {mc + ml:.1f} g "
        f"(solid {(collar.volume + lid.volume) * rho:.1f} g). Heat-set inserts, screws and harness clips excluded.")
    try:
        tot = 0.0
        for nm in ("shell_palmar_tray", "shell_front_cover"):
            s = import_step(os.path.join(_repo, "cad", "forearm_layout_v0", "export", nm + ".step"))
            v = vol(s & box(-100, 100, 0, YB, -100, 100))
            tot += v
            say(f"   layout model {nm}: {v / 1000:.2f} cm3 between y 0 and {YB} = {v * rho:.1f} g at factor 1.0 (the layout's own)")
        say(f"   layout share y 0..{YB}: {tot * rho:.1f} g (tray + front cover) vs the collar + lid solid "
            f"{(collar.volume + lid.volume) * rho:.1f} g: {(collar.volume + lid.volume - tot) * rho:+.1f} g "
            f"({(collar.volume + lid.volume - tot) / tot * 100:+.0f} %). The layout's own factor is 1.0 too, so these two "
            f"compare directly; with the fill factors above the real parts weigh {mc + ml:.1f} g.")
    except Exception as e:  # layout exports missing
        say(f"   layout comparison skipped: {e}")


def augura_flags(say):
    """Where the augura flags are (found by listing the flat faces' print heights, scanning the sharp edges and the
    distances between non-touching face pairs, and re-running augura on cropped and filled copies in the MCP session;
    hand-frame coordinates). Static text: the numbers come from there."""
    say("\n7. Augura flags located (job W2b; augura gives no positions, so each was found by cropping or filling a copy)")
    say("   collar 'thin spot 0.10 mm': the engraved letters M and R on the bay face (x -10.0 and +11.6, y -4.6 .. -5.0). The")
    say("      letters are cut 0.4 deep; where two strokes meet at a sharp angle they leave a thin wedge of plastic standing")
    say("      between them (edge angles 19 deg and 34 deg at the M's top corners and bottom; 34 deg at the R). Evidence: a crop")
    say("      round the M alone and one round the R alone each show 0.10; crops round the tendon holes alone show none; with the")
    say("      five letter recesses filled in a test copy, the collar's thin spot goes from 0.10 to 0.40. The countersinks are not")
    say("      involved: the sharpest edge anywhere else is 45 deg (clip lips). Cosmetic, harmless; it does not")
    say("      touch the screws, the tendon holes or the load path. Fix if wanted: make the letters a little bolder or leave them out.")
    say("      The 0.40 that remains after the letters is the harness clip lips (hand y -6.2 .. -8.0, 45 deg lip edges). Harmless.")
    say("   collar 'smallest vertical feature 0.2 mm': two flat faces 0.2 mm apart in print height, at different places: the top of")
    say("      the tick scale's y -10 groove (print height 10.3, x +29.8) and the blind end of the connector arms' M2 pilots")
    say("      (print height 10.5, x +-16.2). The slicer puts them in neighbouring 0.2 mm layers; 0.2 mm is the planned layer height")
    say("      anyway. Harmless. (A copy cropped to hold only one of the two loses the flag.)")
    say("   lid 'smallest vertical feature 0.45 mm': the bottoms of the round switch hole (print height 21.00) and the LED hole")
    say("      (21.45); their radii differ by 0.45 (2.0 and 1.55). A crop round either hole alone loses the flag. Harmless.")
    say("   lid 'thin spot 0.39 mm' (accepted exception): still there with the rails built where they belong and the board pilots")
    say("      moved, so it is not the rails. It shows up only in a crop that holds both the switch hole and the LED hole, together")
    say("      with the 0.45 above; a crop with either hole alone, or with the LED hole cut in half, shows neither. In a ray scan the")
    say("      thinnest samples (0.45 mm) lie on the switch hole's 45 deg teardrop flanks next to the cap corners, where the flank's")
    say("      edge meets the ceiling's sloped inner surface (the roof leans 4.6 deg from the print's vertical); augura's 0.39 is")
    say("      most likely the same sliver sampled closer to the edge (unconfirmed). Check 6, which measures every wall between")
    say("      features, has nothing under 1.6 mm. The lid's two M2 board pilots are 2.53 mm (x -8, y -26, to the rail's 45 deg")
    say("      front end) and 3.20 mm (x +12, y -32, to the rail's flat back end) from the rail ends, 2.23 and 2.78 mm under the")
    say("      lid's outside. Carries no load; the slicer drops it. Exact spot not pinned.")


def full_checks(collar, lid, frame, env, cpl, say):
    check_tool_lines(collar, lid, frame, env, cpl, say)
    check_walls(collar, lid, say)
    augura_flags(say)
    check_stress(collar, say)
    check_mass(collar, lid, say)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    collar = build_collar()
    lid = build_lid()
    env = envelopes()
    cpl = {d: real_coupler(d, 0.0) for d in DIGITS}   # the real couplers at the open stop (exports and display)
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
    run_checks(collar, lid, frame, env, cpl, out, full="--full" in sys.argv)
    print("exported to", out)


if __name__ == "__main__":
    main()
