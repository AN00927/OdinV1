"""Forearm wrist end v1: the collar and the lid of the forearm's service bay (Phase 3).

PROVISIONAL (Phase 3, brief notes/briefs/2026-11-25_wrist-end-and-cradle.md). Two printed PETG parts:
  collar = the wrist bulkhead (full section, y 0 .. -5) + the service bay's floor and side walls up to
           z = FOREARM_SPLIT_Z (y -5 .. WRIST_BAY_END), with the hand's 4 wrist screws, 2 dowels, 5 tendon holes,
           the harness opening, the hand-connector arms, harness clips, the tray joint holes, two hinge knuckles with a stop
           shelf on the +X side and three magnet pockets on the -X side;
  lid    = the bay's top half-shell (z >= FOREARM_SPLIT_Z, y -5.3 .. WRIST_BAY_END) with the mode switch + LED board, one
           hinge knuckle (+X, LID_HINGE), three magnet pockets (-X, LID_MAGNETS) and a fingernail notch: no tools to open.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/forearm_wrist_v1/forearm_wrist_v1.py [--full]
Without --full: checks 1-4 (check 3 with the real couplers of cad/coupler_v2), about 3.5 minutes. --full adds 10 (the lid's
swing), 11 (the switch lead), 5 (tool lines, lid open), 6 (walls), 8 (stresses) and 9 (mass). Checks 10, 11 and 5 read
cad/coupler_v2/export/bay_keepout.step (gitignored: regenerate with coupler_v2/bay_check.py --keepout).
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
EF_CHAMFER = 0.4        # elephant-foot chamfer on the wrist face's outer edge (bed side)
HOLE_CHAMFER = 0.4      # bay-side chamfer of the tendon holes (as the Stage 1 rig)
PAD = P.CSK_PAD         # wall thickened inside under every countersunk screw (1.6+ left under each cone)
TG = P.TRAY_TONGUE      # the tray's tongues (not built here): the collar's joint pads cover their area
# lid hinge and magnet catch (job R2; params LID_HINGE, LID_MAGNETS, LID_FRONT_GAP)
LH, LM = P.LID_HINGE, P.LID_MAGNETS
XH, ZH = LH["axis_xz"]                # hinge axis, parallel to Y
KR = LH["r"]                          # barrel radius 2.7
RELIEF_R = KR + LH["gap_r"]           # 3.0: the other part is cut back this far round each knuckle
GU = LH["gap_u"]                      # 0.45 between knuckles along the axis (45 deg cone ends)
LID_Y0 = -BH - P.LID_FRONT_GAP        # -5.3: the lid's front edge
OPEN = LH["open_deg"]                 # 105
SHELF_R = 4.8                         # stop shelf's outer radius about the axis (then trimmed to <= 3.0 proud of the shell)
SHELF_Z0 = 0.8                        # stop shelf's underside: 0.5 above the +X joint countersink's head path (top z 0.3)
MAG_D, MAG_L = LM["magnet"]
MAG_DEPTH = LM["recess"] + MAG_L + LM["glue"]    # 2.2: pocket depth below the split face
BOSS_H = MAG_DEPTH + LM["floor"]      # 3.0: each magnet boss's height from the split line
NOTCH_Y = (-10.0, -15.5)              # fingernail notch on the lid's -X lower edge (y, front .. back of its full depth)
NOTCH_D, NOTCH_H = 0.85, 1.2          # notch depth into the wall (leaves 1.6 of the 2.5 wall) and its flat part's height
PIN_PUSH_D = 1.5                      # push-out hole through the front collar knuckle's tip (pin stop + removal)
LEAD_R = 1.0                          # switch lead (4 x 28 AWG, twisted) envelope radius (DEFAULT)
PLUG4_X, PLUG4_Y, PLUG4_T = (6.0, 15.0), (-24.0, -34.0), 4.5   # the lead's PH pair on a right-angle header under the lid board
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


def prism_xy(pts, z0, z1):
    """Prism from a polygon in the (x, y) plane, from z0 to z1 (+Z), whatever way round the points go."""
    area2 = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    pts = list(pts) if area2 > 0 else list(reversed(pts))
    return Pos(0, 0, z0) * extrude(Plane.XY * Polygon(*pts, align=None), amount=z1 - z0)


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


# ---------------------------------------------------------------- hinge (LID_HINGE): knuckles, reliefs, stop shelf, pin
def _axis_pt(y):
    return Vector(XH, y, ZH)


def cone_region(apex_y, r_max):
    """{rho <= r_max and y + rho <= apex_y}: a 45 deg cone round the hinge axis with its apex at apex_y, opening toward -Y,
    continued as a cylinder (rho = distance from the hinge axis)."""
    h = r_max + 1.0                                  # cone made 1 mm too big, then trimmed to r_max: no seam at r_max
    c = Solid.make_cone(h, 0.0, h, Plane(origin=_axis_pt(apex_y - h), z_dir=(0, 1, 0)))
    c = c + rod(h, _axis_pt(apex_y - h + 0.5), _axis_pt(-200.0))
    return c & rod(r_max, _axis_pt(apex_y + 1.0), _axis_pt(-199.0))


def slice_region(front, back, r):
    """Knuckle-shaped region round the hinge axis: rho <= r and back <= y + rho <= front (both ends 45 deg cones: the front
    one convex, the back one hollow, so each knuckle prints standing with -Y up without support), cut off at the bay end."""
    reg = cone_region(front, r)
    if back > YB + 1e-6:
        reg = reg - cone_region(back, r + 1.0)
    return reg & box(-100, 100, 10.0, YB, -100, 100)


def knuckles(part):
    return [slice_region(f, b, KR) for p_, f, b in LH["knuckles"] if p_ == part]


def reliefs(of_part):
    """Cuts in the other part round `of_part`'s knuckles (radial gap gap_r, axial gap gap_u)."""
    out = []
    for p_, f, b in LH["knuckles"]:
        if p_ == of_part:
            reg = cone_region(f + GU, RELIEF_R)
            if b > YB + 1e-6:
                reg = reg - cone_region(b - GU, RELIEF_R + 1.0)
            out.append(reg)
    return out


def delta_out(y):
    """How far the shell's outer +X face is outboard of the hinge axis at y (negative: the axis is outside the shell)."""
    return wt(y)[0] / 2 - XH


def stop_shelf():
    """Stop shelf on the rear collar knuckle, outside the shell: its top is the plane the lid's outer +X face reaches at the
    open angle, so the lid comes to rest on it. Rotating the lid's face (x' = delta(y), hinge-relative) by OPEN about +Y gives
    n . p' = delta(y) with n = (cos OPEN, 0, -sin OPEN); the shelf is n . p' >= delta(y). delta is linear in y, so this is one
    plane. Only the part outside the shell, <= 3 mm proud, above SHELF_Z0, within the rear knuckle's span."""
    th = math.radians(OPEN)
    n = Vector(math.cos(th), 0, -math.sin(th))
    d1 = (delta_out(-30.0) - delta_out(-50.0)) / 20.0                     # d delta / dy
    grad = Vector(n.X, -d1, n.Z)                                          # gradient of f = n.p' - delta(y)
    y0 = -40.0
    p0 = Vector(XH, y0, ZH) + Vector(n.X, 0, n.Z) * delta_out(y0)         # a point on the plane (n.n = 1)
    half = Plane(origin=p0, z_dir=grad.normalized()) * Pos(0, 0, 50) * Box(300, 300, 100)
    _, f2, _ = [k for k in LH["knuckles"] if k[0] == "collar"][-1]
    reg = slice_region(f2, YB - 5, SHELF_R)
    sh = half & reg & box(XH - 5, XH + 10, -30, YB, SHELF_Z0, ZH + 5)
    sh = sh - loft_y(10, YB - 5)                                          # outside the shell only
    return sh & loft_y(10, YB - 5, -3.0)                                  # at most 3.0 proud of the shell


def hinge_bores():
    """Pin bores along the axis. The pin goes in from the collar's back end face: running (Ø2.2) through the rear collar
    knuckle C2 and the lid knuckle L1, snug (Ø2.0) in the front collar knuckle C1, where it stops on a step to a Ø1.5
    push-out hole through C1's tip. (Snug at the front so C1 can be drilled with the 2.0 drill through C2's 2.2 hole.)
    Returns (snug, run, (pin back end y, pin front end y)); `run` runs from behind the bay end to C1's back."""
    (_, f1, b1), (_, fl, bl), (_, f2, b2) = LH["knuckles"]
    L = LH["pin"][1]
    y_end = YB + LH["pin_recess"]                       # pin's back end, 0.3 inside the end face
    y_tip = y_end + L                                   # its front end, inside the front collar knuckle
    rs, rr = LH["snug_hole"] / 2, LH["run_hole"] / 2
    run = rod(rr, _axis_pt(YB - 1.0), _axis_pt(b1 + 0.2))                          # C2, the gaps, L1 (C1 starts at b1 - rho)
    snug = rod(rs, _axis_pt(b1 - 1.5), _axis_pt(y_tip + 0.3))
    snug += Solid.make_cone(rs, 0.0, rs, Plane(origin=_axis_pt(y_tip + 0.3), z_dir=(0, 1, 0)))   # 90 deg drill-point end
    snug += rod(PIN_PUSH_D / 2, _axis_pt(y_tip), _axis_pt(f1 + 1.0))   # push-out hole through C1's tip: the pin stops on
    return snug, run, (y_end, y_tip)                                    # its step; a paper clip pushes it out backward


def hinge_pin():
    _, _, (y_end, y_tip) = hinge_bores()
    return rod(LH["pin"][0] / 2, _axis_pt(y_end), _axis_pt(y_tip))


def rotate_lid(s, deg):
    """A lid-attached shape turned `deg` open about the hinge axis (+Y, right hand: the -X edge rises and goes over to +X)."""
    return Pos(XH, 0, ZH) * Rot(0, deg, 0) * Pos(-XH, 0, -ZH) * s


# ---------------------------------------------------------------- magnet catch (LID_MAGNETS) and fingernail notch
def _mag_x(y):
    return -(inner_half(y)[0] + LM["x_in"])        # -X side: centre 0.2 outward of the inner wall face


def boss_outline():
    """Plan outline (x, y) of the magnet bosses on the -X side: round each pocket (boss_r), a 45 deg front end that grows
    from the wall (support-free standing), a round back end. d = depth inward from the inner wall face (toward +X)."""
    R = LM["boss_r"]
    ys = LM["ys"]
    c = -LM["x_in"]                                  # circle centres' depth (-0.2: inside the wall)
    yw = ys[0] + c + R * math.sqrt(2)                # where the 45 deg front line meets the wall face
    pts = [(-1.2, yw + 1.2)]                         # start inside the wall
    for i in range(46):                              # front circle from 45 deg (tangent to the 45 deg line) to 0 deg
        a = math.radians(45 - i)
        pts.append((c + R * math.cos(a), ys[0] + R * math.sin(a)))
    for i in range(1, 91):                           # back circle from 0 to -90 deg
        a = math.radians(-i)
        pts.append((c + R * math.cos(a), ys[-1] + R * math.sin(a)))
    pts.append((-1.2, ys[-1] - R))
    return [(-inner_half(y)[0] + d, y) for d, y in pts]


def magnet_bosses():
    """(collar boss, lid boss): the same plan outline, BOSS_H below / above the split line, trimmed to the shell."""
    pts = boss_outline()
    cb = prism_xy(pts, ZS - BOSS_H, ZS)
    lb = prism_xy(pts, ZS, ZS + BOSS_H)
    sh = loft_y(Y0, YB)
    return cb & sh, lb & sh


def magnet_pockets():
    """(collar pockets, lid pockets): teardrops along Z (roof toward the print's up, -Y), MAG_DEPTH deep from the split face."""
    r = LM["pocket_d"] / 2
    cp = [td_rod(r, (_mag_x(y), y, ZS + 0.5), (_mag_x(y), y, ZS - MAG_DEPTH)) for y in LM["ys"]]
    lp = [td_rod(r, (_mag_x(y), y, ZS - 0.5), (_mag_x(y), y, ZS + MAG_DEPTH)) for y in LM["ys"]]
    return cp, lp


def magnets():
    """The six magnets (closed lid): faces `recess` below / above the split line."""
    out = []
    for y in LM["ys"]:
        x = _mag_x(y)
        out.append(rod(MAG_D / 2, (x, y, ZS - LM["recess"]), (x, y, ZS - LM["recess"] - MAG_L)))
        out.append(rod(MAG_D / 2, (x, y, ZS + LM["recess"]), (x, y, ZS + LM["recess"] + MAG_L)))
    return out


def fingernail_notch():
    """Cut in the lid's -X lower edge (outside): NOTCH_D deep, a flat NOTCH_H high then 45 deg back to the face; its back end
    runs out at 45 deg (it faces the bed in the standing print)."""
    def prof(y, d):
        xo = -wt(y)[0] / 2
        pts = [(xo - 0.6, ZS - 0.3), (xo + d, ZS - 0.3), (xo + d, ZS + NOTCH_H), (xo - 0.6, ZS + NOTCH_H + d + 0.6)]
        return Plane(origin=(0, y, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * Polygon(*pts, align=None)
    y0, y1 = NOTCH_Y
    return loft([prof(y0 + 0.5, NOTCH_D), prof(y1, NOTCH_D), prof(y1 - 1.5 * NOTCH_D, 0.05)], ruled=True)


def hinge_parts():
    """{name: solid} of the hinge and catch features, for the clearance checks (bay_geom) and renders."""
    cb, lb = magnet_bosses()
    F = {}
    for i, k in enumerate(knuckles("collar")):
        F[f"collar knuckle C{i + 1}"] = k
    F["collar stop shelf"] = stop_shelf()
    for i, k in enumerate(knuckles("lid")):
        F[f"lid knuckle L{i + 1}"] = k
    F["collar magnet boss"] = cb
    F["lid magnet boss"] = lb
    return F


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
        out.append(Pos(0, 0, z0) * extrude(Plane.XY * Polygon(*pts, align=None), amount=z1 - z0))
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
    for k in range(1, 6):          # stops in front of the joint pads (y -32)
        y = -BH - 5.0 * k
        hw, _, _ = inner_half(y)
        z0 = -4.5 if k % 2 == 0 else -3.0
        out.append(box(hw - 0.5, hw + 0.4, y - 0.3, y + 0.3, z0, 0.0))
    # the "open" tick: the couplers' open stop, 0.5 behind the bay face (a short one, z -1.5 .. 0, 0.4 wide)
    y = CPL_Y0
    hw, _, _ = inner_half(y)
    out.append(box(hw - 0.5, hw + 0.4, y - 0.2, y + 0.2, -1.5, 0.0))
    return out


def build_collar():
    outer = loft_y(Y0, YB)
    outer = chamfer(outer.faces().sort_by_distance(Vector(0, 10, 0))[0].edges(), EF_CHAMFER)
    inner = loft_y(-BH, YB - 1.0, WALL)
    c = outer - inner
    c -= box(-60, 60, -BH, YB - 5, ZS, 60)                     # the lid's half above the split, behind the bulkhead
    for jp in joint_pads():
        c += jp
    for a in arms():
        c += a
    for cl in bayface_clips() + floor_clips():
        c += cl
    c = c & loft_y(Y0, YB)                                       # nothing outside the shell
    # hinge (+X): the two collar knuckles and the stop shelf stand outside the shell; the lid knuckle's relief
    for k in knuckles("collar") + [stop_shelf()]:
        c += k
    for r in reliefs("lid"):
        c -= r
    c += magnet_bosses()[0]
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
    for h in arm_pilots():
        c -= h
    snug, run, _ = hinge_bores()
    c -= snug
    c -= run
    for h in magnet_pockets()[0]:
        c -= h
    for h in csk_holes_x(P.COLLAR_JOINT_SCREWS):
        c -= h
    for t in labels() + tick_scale():
        c -= t
    if not c.is_valid:            # the coincident 45 deg cone faces of the knuckles and reliefs can leave a tolerance fault
        c = c.fix()
    return c


def build_lid():
    shell = loft_y(-BH, YB) - loft_y(-BH + 1, YB - 1, WALL)
    lid = shell & box(-60, 60, LID_Y0, YB, ZS, 60)             # front edge LID_FRONT_GAP behind the bulkhead
    lid += magnet_bosses()[1]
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
    for k in knuckles("lid"):
        lid += k
    for r in reliefs("collar"):
        lid -= r
    _, run, _ = hinge_bores()
    lid -= run
    for h in magnet_pockets()[1]:
        lid -= h
    lid -= fingernail_notch()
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
    # under the board: the switch's and LED's soldered tails (3 mm) and the switch lead's 4-pin PH pair on a right-angle
    # (side-entry) header, lying flat with its wires out toward +X (DEFAULT sizes: PH 4-pin housing 9.9 x 4.5 x 6)
    E["switch_tails_and_plug"] = box(-3.0, 9.0, SB_Y[0] - 1.0, SB_Y[1] + 2.0, zb - SB_T - 3.0, zb - SB_T) +         box(PLUG4_X[0], PLUG4_X[1], PLUG4_Y[0], PLUG4_Y[1], zb - SB_T - PLUG4_T, zb - SB_T)
    # switch lead (4-pin PH pair under the lid board <-> the connector board), routed past the hinge's front end
    L = lead_points()
    E["switch_lead_collar"] = polyline_rods(L["collar"])
    E["switch_lead_lid"] = polyline_rods(L["lid"])
    E["switch_lead_span"] = lead_span(0.0)
    return E


def lead_points():
    """The switch lead's path (DEFAULT routing): soldered to the connector board's back (E), down to a tie point on the
    collar's +X inner wall (A, hot glue or a stick-on clip), a free span to a tie point on the lid's +X inner wall (B), along
    the lid's wall (Q) and across to the plug (P). A and B lie in front of the hinge's front knuckle, close to the axis, so
    the span changes length little as the lid swings. Collar part E-A, lid part B-Q-P (moves with the lid)."""
    xa = inner_half(-19.5)[0] - LEAD_R - 0.1
    xb = inner_half(-12.0)[0] - LEAD_R - 0.05
    yq = (PLUG4_Y[0] + PLUG4_Y[1]) / 2
    xq = inner_half(yq)[0] - LEAD_R - 0.05
    zp = board_top_z() - SB_T - PLUG4_T / 2                  # the plug's wire exit height
    yb = HC["y_board"] - HC["board"][2] - LEAD_R - 0.1
    # collar part: from the board's back over the +X upper wrist screw's key line (z 14.5 +- 1.44), under the lid's inner
    # corner, down the +X wall at x 27.0 (clear of ring's tab, x <= 24.1, and of the lid part on the wall), to the tie A
    return {"collar": [(17.0, yb, 17.3), (25.0, yb, 17.3), (27.0, yb, 14.5), (27.0, yb, 2.2), (xa, -19.5, 1.0)],
            "lid": [(xb, -12.0, 3.2), (xq, yq, zp), (PLUG4_X[1] + LEAD_R, yq, zp)]}


def polyline_rods(pts, r=LEAD_R):
    out = None
    for a, b in zip(pts, pts[1:]):
        seg = rod(r, a, b) + Solid.make_sphere(r).moved(Pos(*b))
        out = seg if out is None else out + seg
    return out


def lead_span(deg):
    """The free span A (collar) -> B (lid, turned `deg` open), straight."""
    L = lead_points()
    a = Vector(*L["collar"][-1])
    b = rotate_lid(Pos(*L["lid"][0]) * Solid.make_sphere(0.01), deg).center()
    return rod(LEAD_R, a, b)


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
    return Pos(0, 0, LID_Y0) * Rot(-90, 0, 0) * s              # front edge (y LID_Y0 = -5.3) on the bed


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
    # ---- 3. the real couplers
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


# ============================================================== real couplers, keep-out, lid swing (job R2) =====
LID_ENV = ("switch_board", "switch", "led", "switch_tails_and_plug", "switch_lead_lid")   # envelopes that move with the lid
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


_KO = {}


def keepout():
    """cad/coupler_v2/export/bay_keepout.step: {label: solid}; labels '<digit> <piece> swept' and '<digit> ring access path'
    (bay_check.py --keepout). The hulls err up to 0.4 mm on the large side."""
    if not _KO:
        path = os.path.join(_repo, "cad", "coupler_v2", "export", "bay_keepout.step")
        ko = import_step(path)
        sols = ko.solids()
        labels = [getattr(s_, "label", "") for s_ in sols]
        if not all(labels):                      # fall back on the export order (bay_check.export_keepout)
            labels = []
            for d in ("thumb", "index", "middle", "ring", "little"):
                labels += [f"{d} {k} swept" for k in ("body", "pin", "tab", "crimp", "knot")] + [f"{d} ring access path"]
        _KO.update(dict(zip(labels, sols)))
    return _KO


def lid_group(lid, env):
    return {"lid": lid, **{k: env[k] for k in LID_ENV}}


def check_real_couplers(collar, lid, env, say):
    """Check 3: the real couplers (coupler_v2: body, pin, tab, crimp, knot) at the open stop, mid and full travel, design roll
    and +-10 deg, against the collar, the closed lid, the hinge and catch parts and the envelopes (OCC distances)."""
    C2 = c2()
    say("\n3. The real couplers (coupler_v2, COUPLER_DIGITS) against the fixed parts: open stop, mid and full travel, design "
        "roll and +-10 deg (OCC; need >= 1.0 at rest; the crimp's 0.5 to the bay face at the open stop is by design)")
    back = collar & box(-60, 60, -BH - 0.45, YB - 5, -60, 60)
    things = {"collar behind the bay face": back, "lid (closed)": lid}
    things.update({k: v for k, v in hinge_parts().items()})
    things["magnets"] = Compound(magnets())
    things["hinge pin"] = hinge_pin()
    things.update({k: v for k, v in env.items() if k != "switch_lead_span"})
    things["switch lead span (lid shut)"] = env["switch_lead_span"]
    worst = {}
    for d in DIGITS:
        tm = C2.travel_max(d)
        for s in (0.0, tm / 2, tm):
            for dr in (-10.0, 0.0, 10.0):
                C = real_coupler(d, s, dr)
                cb = C.bounding_box()
                for n, t in things.items():
                    tb = t.bounding_box()
                    lb = max(tb.min.X - cb.max.X, cb.min.X - tb.max.X, tb.min.Y - cb.max.Y, cb.min.Y - tb.max.Y,
                             tb.min.Z - cb.max.Z, cb.min.Z - tb.max.Z)
                    if lb > 6.0:                         # far apart: keep only the bounding-box bound
                        if n not in worst or lb < worst[n][0]:
                            worst[n] = (lb, d, s, dr, True)
                        continue
                    g = gap(C, t)
                    if n not in worst or g < worst[n][0]:
                        worst[n] = (g, d, s, dr, False)
    for n, (g, d, s, dr, bound) in sorted(worst.items(), key=lambda kv: kv[1][0]):
        if bound:
            say(f"   {n:30s} more than {g:5.1f} mm from every coupler (bounding boxes)")
            continue
        say(f"   {n:30s} nearest {d:6s} {g:7.3f} mm (travel {s:5.2f}, roll {dr:+.0f}) "
            f"{'' if g >= 1.0 or n.startswith('collar behind') else '<- under 1.0'}")
    say("   pairs (design roll, travel open / mid / full each): bay_check.py checks every pair on a 17 x 17 x 3 x 3 grid")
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
    say("   closest pairs on that coarse grid: " + ", ".join(f"{a}/{b} {g:.2f}" for g, a, b in pairs[:3]))


def check_swing(collar, lid, frame, env, say):
    """Check 10: the lid (with its board, switch, LED, plug and lead) turned open in 5 deg steps to the stop."""
    say(f"\n10. Lid swing about the hinge axis (x {XH}, z {ZH}, parallel to Y), 0 .. {OPEN:.0f} deg in 5 deg steps "
        "(overlaps in mm3; 0 = clear)")
    G = lid_group(lid, env)
    fixed = {"collar": collar, "hand frame": frame}
    fixed.update({k: env[k] for k in LIDOFF_ENV})
    fixed["switch_lead_collar"] = env["switch_lead_collar"]
    KO = keepout()
    hulls = {k: v for k, v in KO.items() if "swept" in k}
    acc = {k: v for k, v in KO.items() if "access" in k}
    hull_all = Compound(list(hulls.values()))
    angles = [5.0 * i for i in range(int(OPEN // 5) + 1)]
    if angles[-1] < OPEN:
        angles.append(OPEN)
    F_all = Compound([sd for fs in list(fixed.values()) + [hull_all] for sd in fs.solids()])
    G_all = Compound([sd for gs in G.values() for sd in gs.solids()])
    hits = []
    for a in angles:
        v = overlap(rotate_lid(G_all, a), F_all)
        if v > 0:                                    # break it down
            for gn, gs in G.items():
                for fn, fs in list(fixed.items()) + [("coupler keep-out hulls", hull_all)]:
                    vv = overlap(rotate_lid(gs, a), fs)
                    if vv > 0:
                        hits.append((a, gn, fn, vv))
    for a, gn, fn, vv in hits:
        say(f"   at {a:5.1f} deg: {gn} overlaps {fn} by {vv:.4f} mm3")
    say(f"   {len(angles)} steps 0 .. {OPEN:.0f} deg: the lid, its board, switch, LED, plug and lead against the collar, the hand "
        f"frame, the connector board, header, plug, harnesses, the collar part of the lead and the coupler keep-out hulls: "
        f"{'no overlap at any step' if not hits else str(len(hits)) + ' overlaps (above)'}")
    # where the stop comes in: the lid's first touch on the collar
    for a in (OPEN - 1.0, OPEN, OPEN + 0.5, OPEN + 1.0):
        say(f"   lid vs collar at {a:.1f} deg: overlap {overlap(rotate_lid(lid, a), collar):.4f} mm3 "
            f"(stop shelf alone {overlap(rotate_lid(lid, a), stop_shelf()):.4f})")
    # running gaps at a few angles
    for a in (0.0, 30.0, 60.0, 90.0, 100.0):
        lr = rotate_lid(lid, a)
        gc = lr.distance_to(collar)
        gk = min(rotate_lid(G[k], a).distance_to(hull_all) for k in G)
        gf = lr.distance_to(frame)
        say(f"   at {a:3.0f} deg: lid to collar {gc:.3f} mm (the knuckles' running gaps); lid parts to the coupler keep-out "
            f"{gk:.2f}; lid to the hand frame {gf:.2f}")
    # open lid vs the access paths
    lo = {n: rotate_lid(s_, OPEN) for n, s_ in G.items()}
    for an, asol in acc.items():
        ov = max(overlap(s_, asol) for s_ in lo.values())
        dd = min(s_.distance_to(asol) for s_ in lo.values())
        say(f"   open lid ({OPEN:.0f} deg) vs {an}: overlap {ov:.4f} mm3, gap {dd:.2f} mm")
    # proud heights of the hinge (barrels and shelf) above the shell's outer +X face
    out_face = Compound([f for f in loft_y(Y0, YB).faces() if f.normal_at().X > 0.9])
    rows = []
    for n, p_ in hinge_parts().items():
        if "magnet" in n:
            continue
        bb = p_.bounding_box()
        prouds = []
        for i in range(41):
            y = bb.max.Y - (bb.max.Y - bb.min.Y) * i / 40
            sl = p_ & box(0, 60, y + 0.05, y - 0.05, -60, 60)
            if vol(sl) > 1e-4:
                prouds.append((sl.bounding_box().max.X - wt(y)[0] / 2, y))
        if prouds:
            rows.append((max(prouds), n))
    for (pr, y), n in sorted(rows, reverse=True):
        say(f"   {n}: stands up to {pr:.2f} mm proud of the shell's outer +X face (at y {y:.1f}; aim <= 3.0)")
    del out_face


def check_lead(collar, lid, env, say):
    """Check 11: the switch lead's free span A (collar) -> B (lid) over the swing: length change, hits, couplers."""
    say("\n11. Switch lead (4-pin PH pair under the lid board <-> the connector board), DEFAULT routing past the hinge's front")
    L = lead_points()
    a = Vector(*L["collar"][-1])
    b0 = Vector(*L["lid"][0])
    lens = []
    for i in range(int(OPEN // 5) + 2):
        ang = min(5.0 * i, OPEN)
        b = rotate_lid(Pos(*b0) * Solid.make_sphere(0.01), ang).center()
        lens.append(((a - b).length, ang))
    # opened, the span bends over the collar's inner wall-top edge and the lid's inner lower edge: path length upper bound
    ym = (a.Y + b0.Y) / 2
    ec = Vector(inner_half(ym)[0], ym, ZS)
    wl = []
    for (ls, ang) in lens:
        el = rotate_lid(Pos(*ec) * Solid.make_sphere(0.01), ang).center()
        b = rotate_lid(Pos(*b0) * Solid.make_sphere(0.01), ang).center()
        wl.append((max(ls, (a - ec).length + (ec - el).length + (el - b).length), ang))
    l0 = lens[0][0]
    lmax = max(wl)
    say(f"   free span A {tuple(round(v, 1) for v in a)} (tie on the collar) -> B {tuple(round(v, 1) for v in b0)} (tie on the "
        f"lid): {l0:.1f} mm shut; opened it bends over the collar's inner wall-top edge and the lid's inner lower edge (both "
        f"blunt); path over both edges at most {lmax[0]:.1f} mm at {lmax[1]:.0f} deg (+{lmax[0] - l0:.1f}). Cut the span "
        f"{lmax[0] + 3.0:.0f} mm between the ties (+3 mm spare), so it hangs as a loose loop inside the bay when shut")
    KO = keepout()
    hull_all = Compound([v for k, v in KO.items() if "swept" in k])
    for ang in (0.0, 45.0, 90.0, OPEN):
        sp = lead_span(ang)
        lr = rotate_lid(lid, ang)
        say(f"   straight span at {ang:3.0f} deg (a stand-in: where it overlaps the collar or lid, the real lead bends over their "
            f"edges): overlap collar {overlap(sp, collar):.3f}, lid {overlap(sp, lr):.3f} mm3; to the coupler keep-out "
            f"{sp.distance_to(hull_all):.2f} mm")
    say(f"   collar part E-A to the coupler keep-out {env['switch_lead_collar'].distance_to(hull_all):.2f} mm, lid part B-Q-P (shut) "
        f"{env['switch_lead_lid'].distance_to(hull_all):.2f} mm (need >= 1.0; the keep-out hulls err up to 0.4 large; "
        "bay_check.py gives the exact numbers)")
    hs = Compound(list(hinge_parts().values()))
    say(f"   lead to the hinge (knuckles, shelf), shut: collar part {env['switch_lead_collar'].distance_to(hs):.2f}, span "
        f"{env['switch_lead_span'].distance_to(hs):.2f}, lid part {env['switch_lead_lid'].distance_to(hs):.2f} mm")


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
    say(f"\n5. Tool lines (lid attached and open at {OPEN:.0f} deg, with its board, plug and lead; couplers unhooked unless stated)")
    base = {"collar": collar, "frame": frame}
    base.update({k: env[k] for k in LIDOFF_ENV})
    base["switch_lead_collar"] = env["switch_lead_collar"]
    base["switch_lead_span (open)"] = lead_span(OPEN)
    for n, s_ in lid_group(lid, env).items():
        base[f"{n} (open)"] = rotate_lid(s_, OPEN)
    KO = keepout()
    withc = dict(base)
    for d in DIGITS:
        withc[f"coupler {d} (swept)"] = Compound([v for k, v in KO.items() if k.startswith(d) and "swept" in k])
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
        say(f"      with the real couplers parked at the open stop (design roll): {_arc_text(r1)}")
        if z < 0:
            r2 = key_swing(H, (0, 1, 0), (0, 0, 1), (1, 0, 0), af, withc)
            say(f"      with the couplers anywhere in their travel (coupler_v2 keep-out hulls, +-10 deg roll, pulled or not): "
                f"{_arc_text(r2)}")
        if r["arcs"]:
            wd = r["arcs"][0]["width"]
            say(f"      -> widest free arc {wd:.0f} deg (limit >= 60): {'PASS' if wd >= 60 and not r['short_hits'] else 'FAIL'}")
    for ins in (1.3, 3.0):
        for (x, z), name in screw_names().items():
            if z < 0 and x < 0:
                r = key_swing((x, HEAD_TOP_Y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0), af, base, ins=ins)
                if r["arcs"]:
                    say(f"   sensitivity: {name} screw, key tip {ins} mm in the socket (bend at y {r['C'].Y:.2f}): widest arc "
                        f"{r['arcs'][0]['a']:+.0f} .. {r['arcs'][0]['b']:+.0f} deg = {r['arcs'][0]['width']:.0f} deg")
    # tray-joint screws: along X from the outside, past the hinge barrels and the stop shelf (+X side)
    say("   Tray-joint screws (4 x M3 countersunk, ISO 10642: 2.0 mm key, long leg 50, short leg 16): straight along X from "
        "the outside; the M3 head (Ø6) must pass too: the nearest hinge part to its path is given.")
    full_obs = dict(base)
    hp = Compound(list(hinge_parts().values()))
    for (y, z) in P.COLLAR_JOINT_SCREWS:
        for sx in (-1, 1):
            xo = wt(y)[0] / 2
            H = (sx * xo, y, z)
            line_o, line_who = ray_free((sx * (xo + 0.5), y, z), (sx, 0, 0), 1.16, full_obs, length=120.0)
            head_path = rod(CSK_D / 2, (sx * (xo + 0.05), y, z), (sx * (xo + 60), y, z))
            hd = head_path.distance_to(hp)
            far = rod(0.05, (sx * (xo + 10), y, z), (sx * (xo + 100), y, z))
            d_hand = min(far.distance_to(o) for n, o in full_obs.items() if n != "collar")
            r = key_swing(H, (-sx, 0, 0), (0, 0, 1), (0, 1, 0), 2.0, full_obs, step=10.0)
            side = "thumb side (-X)" if sx < 0 else "little side (+X)"
            say(f"   joint screw y {y:+.1f} z {z:+.1f}, {side}: free line outward {line_o:.0f}+ mm (blocked by {line_who or 'nothing'} "
                f"within 120 mm); the Ø{CSK_D:.0f} head's path to the nearest hinge part {hd:.2f} mm; a handle 10 mm off the wall "
                f"clears the hand, the open lid and the envelopes by {d_hand:.1f} mm; L-key swing in the Y-Z plane: {_arc_text(r)}; "
                f"short leg hits {r['short_hits'] or 'nothing'}")
    say("   (the thumb and fingers are not in this model: the frame alone is the hand here)")
    # connector
    say("   Hand connector (12-pin PH pair): pull the plug along +Y by hand or tweezers, lid open.")
    pz0, pz1 = HO_Z - PLUG["t"] / 2, HO_Z + PLUG["t"] / 2
    plug = env["hand_plug_mated"]
    near = sorted((gap(plug, o), n) for n, o in (("collar (arms, walls)", collar), ("forearm harness", env["forearm_harness"]),
                                                 ("connector board screws", env["board_screw_r"]),
                                                 ("open lid", base["lid (open)"]),
                                                 ("switch lead", env["switch_lead_collar"])))
    say(f"      room in front of the mated plug: to the bay face {abs(HC['y_plug']) - BH:.1f} mm, and on through the opening "
        f"to the hand's wrist face {abs(HC['y_plug']):.1f} mm (the opening is {HO_W} x {HO_H}, the plug {PLUG['w']} x {PLUG['t']}); "
        f"needed: about {HC['unplug']} mm (DEFAULT, check on a real PH pair)")
    up, uw = ray_free((0.0, HC["y_plug"] - PLUG["L"] / 2, pz1), (0, 0, 1), 3.0, base, length=60.0)
    say("      plug to nearest parts: " + ", ".join(f"{n} {g:.2f}" for g, n in near)
        + f"; straight up from the plug's top a Ø6 path (fingers, tweezers) is free for {up:.0f} mm ({uw or 'nothing in the way'})")
    arm_gap = min(gap(plug, a) for a in arms())
    say(f"      sides: the two connector arms are {arm_gap:.2f} mm from the plug (too tight to pinch it from the sides; grip it "
        f"top and bottom)")
    say("   Coupler pull tabs: the access paths for the release (a Ø3 probe into each ring) are checked by "
        "cad/coupler_v2/bay_check.py; check 10 shows the open lid clear of them.")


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
    # ---- hinge and magnet catch
    rel = reliefs("lid")[0]
    add("lid knuckle's relief in the collar to the tick-scale grooves", rel, Compound(tick_scale()))
    add("lid knuckle's relief in the collar to the +X joint countersink (y -42)", rel, voids[(0, 1)][0])
    snug, run, _ = hinge_bores()
    add("hinge pin's bore in the rear collar knuckle to the +X joint countersink (y -42)", run, voids[(0, 1)][0])
    rows.append((KR - LH["run_hole"] / 2, "hinge knuckles round the running bore (by design: barrel R 2.7, bore Ø2.2)",
                 (XH, -30.0, ZH)))
    cp, lp = magnet_pockets()
    inner_lat_l = lat(loft_y(-BH, YB - 1.0, WALL))
    for tag, pk in (("collar", cp), ("lid", lp)):
        for i, h in enumerate(pk):
            add(f"{tag} magnet pocket y {LM['ys'][i]:.1f} to the outside (skin)", h & outer, outer_lat)
        for i in range(len(pk) - 1):
            add(f"{tag} magnet pockets y {LM['ys'][i]:.1f} / {LM['ys'][i + 1]:.1f}: web between them", pk[i], pk[i + 1])
    rows.append((LM["floor"], "magnet pocket floors (by design)", (_mag_x(-24.7), -24.7, ZS)))
    rows.append((LM["boss_r"] - LM["pocket_d"] / 2, "magnet bosses round their pockets (by design)", (_mag_x(-24.7), -24.7, ZS)))
    nt = fingernail_notch()
    add("fingernail notch to the lid's inner face", nt, inner_lat_l)
    add("fingernail notch to the nearest lid magnet pocket", nt, lp[0])
    # ---- connector arms: M2 pilots
    for a, p in zip(arms(), arm_pilots()):
        add(f"connector arm x {p.center().X:+.1f}: M2 pilot to the arm's sides", p, Compound([f for f in a.faces()
            if abs(f.normal_at().Y) < 0.5]))
    # ---- lid
    louter = loft_y(-BH, YB)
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


def check_stress(collar, say, lid=None):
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
    # e) the lid: switch press, magnets, hinge pin, stop shelf
    Awall = 2 * WALL * (abs(YB) - BH)
    say(f"   e) Pressing the mode switch (about 3 N, down) pushes the lid onto the collar's wall tops ({Awall:.0f} mm2 at most, "
        f"{3 / Awall:.3f} MPa) and the hinge pin; the magnets carry nothing. The switch board hangs under the lid on 2 M2 "
        f"screws: 1.5 N each (self-tapping M2 in PETG ~ 150..300 N, E).")
    n_m = len(LM["ys"])
    say(f"      Magnet catch: {n_m} pairs x {LM['hold_pair_N']:.2f} N (research/calcs/magnet_pull.py, gap 0.3 = 2 x "
        f"{LM['recess']} recess; E +-20 %) = {n_m * LM['hold_pair_N']:.1f} N. With the gap 0.1 .. 0.5 (print, glue): "
        f"{n_m * 1.32:.1f} .. {n_m * 2.29:.1f} N. Needed to stay shut: lid weight ~0.13 N; a 3 g bump ~0.4 N at the lid's "
        f"centre, ~0.2 N at the magnets. Opening with one finger at the notch: about the magnets' pull (they sit near the "
        f"-X edge), aim 3..8 N.")
    say(f"      Hinge pin (Ø{LH['pin'][0]:.0f} steel) carries the lid's weight and the opening pull: < 10 N, bending in "
        f"0.45 mm gaps, negligible.")
    sh = stop_shelf()
    bb = sh.bounding_box()
    t_out = bb.max.Z - SHELF_Z0
    Ls = bb.max.Y - bb.min.Y
    r_c = 3.5                                                # contact ~3..4 mm from the axis
    m_lid = (lid.volume if lid is not None else 10600.0) * P.DENSITY["PETG"] / 1e6 * 9.81
    say(f"      Stop shelf: {Ls:.1f} mm long, {SHELF_Z0} .. {bb.max.Z:.2f} high (<= {t_out:.1f} thick), the lid's outer face lands "
        f"on it ~{r_c:.1f} mm from the axis. Holding the open lid in the horizontal pose: the lid's weight {m_lid:.2f} N at "
        f"~35 mm from the axis -> ~{m_lid * 35 / r_c:.1f} N on the shelf. A push on the open lid's free edge (~60 mm out) "
        f"is multiplied ~{60 / r_c:.0f} x; with the shelf as a {Ls:.0f} mm wide, ~1.2 mm thick cantilever ~1.5 mm long "
        f"(30 MPa allowed, along the layers): ~{30 * Ls * 1.2 ** 2 / 6 / 1.5:.0f} N at the shelf = "
        f"~{30 * Ls * 1.2 ** 2 / 6 / 1.5 * r_c / 60:.1f} N at the lid's edge (E). Don't push the open lid further.")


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
    check_swing(collar, lid, frame, env, say)
    check_lead(collar, lid, env, say)
    check_tool_lines(collar, lid, frame, env, cpl, say)
    check_walls(collar, lid, say)
    augura_flags(say)
    check_stress(collar, say, lid)
    check_mass(collar, lid, say)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    collar = build_collar()
    lid = build_lid()
    env = envelopes()
    cpl = {d: real_coupler(d, 0.0) for d in DIGITS}        # the real couplers at the open stop (display)
    frame = import_step(os.path.join(_repo, "cad", "palm_frame_v1", "export", "frame.step"))
    export_step(collar, os.path.join(out, "collar.step"))
    export_step(lid, os.path.join(out, "lid.step"))
    export_stl(to_print_collar(collar), os.path.join(out, "collar_print.stl"))
    export_stl(to_print_lid(lid), os.path.join(out, "lid_print.stl"))
    if "--print-step" in sys.argv:
        export_step(to_print_collar(collar), os.path.join(out, "collar_print.step"))
        export_step(to_print_lid(lid), os.path.join(out, "lid_print.step"))
    envs = list(env.values()) + list(cpl.values()) + list(sheaths().values()) + magnets() + [hinge_pin()]
    export_step(Compound(envs), os.path.join(out, "envelopes.step"))
    export_step(Compound([collar, lid, frame] + envs), os.path.join(out, "assembly_with_hand.step"))
    run_checks(collar, lid, frame, env, cpl, out, full="--full" in sys.argv)
    print("exported to", out)


if __name__ == "__main__":
    main()
