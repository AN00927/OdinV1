"""Thumb v1: the real thumb base and thumb (Phase 3).

PROVISIONAL. Turns study 12's thumb envelopes (cad/palm_layout_v0) into printable parts:
  * thenar_module_a / _b: the bolt-on thumb base, split along the plane holding the swing axis and the
    thumb sheath's line (palm_layout_v0.split_plane); each half prints flat on its split face. It holds
    the carrier's socket and the collar groove, idler 1 (683ZZ on a Ø3 axle clamped between the halves),
    the tendon's path onto the swing axis, the swing stops (printed lateral stop, M3 set-screw opposed
    stop), the M4 ball plunger (from the rear, on the collar's back face), the A3144 Hall sensor and the
    lock pin, and one mount ear per half: an M3 screw through each ear (head outside) into an insert in the
    frame pulls the module into its cradle (params "palm frame, Phase 3"; the frame is cad/palm_frame_v1).
  * carrier + carrier_spigot: the part the thumb hangs on, in two printed pieces glued and pegged together
    (one piece can't print without supports: the spigot stands on the hub's flat back face). The carrier
    is the hub and the MCP fork; the spigot piece is the hub's back face (with the stop tab and the
    magnet), the spigot, its retaining collar and the PTFE-lined bell mouth G0.
  * thumb_pulley: a free pulley on the MCP pin; the tendon winds on it at THUMB_SECTOR_R (constant arm).
  * thumb_proximal / thumb_distal: finger_v2's links at the thumb lengths, with the pulley slot, an offset
    MCP return-cord lane and clamp, and an M2 set screw as the tunable IP rest stop.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/thumb_v1/thumb_v1.py [--quick]
Importing this module builds nothing; the checks run only as a script and write export/thumb_report.txt.
Frame: hand frame of params (D-024): +X little finger, +Y fingertips, +Z back of the hand; thumb -X.
Local frames: AX (palm_layout_v0.AX: origin the pivot P0, z = swing axis u, x = toward the palm face);
the thumb fork frame (finger_v2 convention: x = MCP pin, y = open thumb, z = back of the thumb).
"""

import math
import os
import sys
import time

import numpy as np
from build123d import (Align, Axis, Box, Compound, Cone, Cylinder, Line, Location, Plane, Pos, Rot, Solid,
                       ThreePointArc, Vector, Wire, export_step, export_stl, extrude, make_face, revolve)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
for _sub in ("params", os.path.join("cad", "finger_v2"), os.path.join("cad", "palm_layout_v0"),
             os.path.join("cad", "thumb_rig_v0"), os.path.join("research", "calcs")):
    _p = os.path.join(_repo, _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import odin_params as P  # noqa: E402
import finger_v2 as F  # noqa: E402
import palm_layout_v0 as PL  # noqa: E402
import thumb_rig_v0 as TR  # noqa: E402
import tendon_routes as TRT  # noqa: E402

OUT = []


def say(s=""):
    print(s)
    OUT.append(s)


# ================================================================== frames
U = PL.U                                   # swing axis (hand frame)
P0 = PL.P0
AX = PL.AX                                 # local z = t along u; x = DS (toward the palm face)
PHI_OPP, PHI_LAT = P.THUMB_PHI_OPPOSED, P.THUMB_PHI_LATERAL
SWING = P.THUMB_DETENT_SWING
FL = PL.thumb_fork_loc(PHI_OPP)            # thumb fork frame at the opposed stop


def V(t):
    return Vector(*[float(c) for c in t])


def lp(loc, v):
    """Point v (Vector or tuple) moved by Location loc."""
    return (loc * Pos(*[float(c) for c in v])).position


def ld(loc, v):
    """Direction v turned by Location loc."""
    return lp(loc, v) - lp(loc, (0, 0, 0))


def swing_loc(dphi):
    """Carrier turned dphi deg about the swing axis from the opposed stop (hand frame)."""
    return AX * Rot(0, 0, dphi) * AX.inverse()


def ax_pt(r, psi, t):
    """Hand-frame point at radius r, angle psi (deg, AX frame: 0 = palm side, 90 = thumb side) and t."""
    a = math.radians(psi)
    return lp(AX, (r * math.cos(a), r * math.sin(a), t))


def to_ax(p):
    return lp(AX.inverse(), V(p))


def to_fork(p):
    return lp(FL.inverse(), V(p))


# ================================================================== helpers
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def ax_cyl(r, t0, t1):
    return AX * (Pos(0, 0, t0) * Cylinder(r, t1 - t0, align=(Align.CENTER, Align.CENTER, Align.MIN)))


def ax_cone(r0, r1, t0, t1):
    """Cone on the swing axis, radius r0 at t0 to r1 at t1 (t1 > t0)."""
    return AX * (Pos(0, 0, t0) * Cone(r0, r1, t1 - t0, align=(Align.CENTER, Align.CENTER, Align.MIN)))


def ax_revolve(pts):
    """Solid of revolution about the swing axis from a closed (r, t) outline (polyline)."""
    face = Plane.XZ * make_face(Wire([Line(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]))
    return AX * revolve(face, Axis.Z)


def ann_sector(r0, r1, a0, a1, t0, t1):
    """Annular sector about the swing axis (AX frame): radii r0..r1, angles a0..a1 deg, t0..t1."""
    def p(r, a):
        a = math.radians(a)
        return Vector(r * math.cos(a), r * math.sin(a), 0)
    am = (a0 + a1) / 2
    w = Wire([ThreePointArc(p(r1, a0), p(r1, am), p(r1, a1)), Line(p(r1, a1), p(r0, a1)),
              ThreePointArc(p(r0, a1), p(r0, am), p(r0, a0)), Line(p(r0, a0), p(r1, a0))])
    return AX * (Pos(0, 0, t0) * extrude(make_face(w), amount=t1 - t0))


def rod(r, p0, p1):
    return F.rod(r, tuple(V(p0)), tuple(V(p1)))


def rod_up(r, p0, p1, up, extend=0.0):
    """Hole from p0 to p1 (hand frame) shaped for printing with `up` as the print's +Z: a flat-capped
    teardrop (finger_v2 recipe, rule 18a) when the hole runs more than 45 deg from up, else round."""
    a, b = V(p0), V(p1)
    d = (b - a).normalized()
    a, b = a - d * extend, b + d * extend
    up = V(up).normalized()
    upp = up - d * up.dot(d)
    if upp.length < math.sin(math.radians(45)):
        return F.rod(r, tuple(a), tuple(b))
    upp = upp.normalized()
    xd = upp.cross(d)
    pl = Plane(origin=a, x_dir=xd, z_dir=d)           # local +y = d x xd = upp
    return extrude(pl * make_face(Wire(F._td_edges(r, +1))), amount=(b - a).length)


def overlap(a, b):
    try:
        v = (a & b).volume
    except Exception:
        return 0.0
    return v if v > 1e-3 else 0.0


# ================================================================== thumb base values (params block)
HUB_R = P.THUMB_HUB_R
T_FACE = P.THUMB_BOSS_FACE_T               # module face (-5.5)
T_HUB = T_FACE + P.THUMB_HUB_GAP           # carrier's back face (running on the module face)
T_END = P.THUMB_HUB_END_T                  # hub's outer end (+7.5)
T_JOINT = P.THUMB_SPIGOT_JOINT_T           # glued joint between the spigot piece's flange and the carrier
SPIGOT_R = P.THUMB_SPIGOT_D / 2
SOCKET_R = SPIGOT_R + P.THUMB_SPIGOT_CLEAR / 2
T_SPIGOT = P.THUMB_SPIGOT_BACK_T           # spigot's back end = the collar's back face
COLLAR_R = P.THUMB_COLLAR_R
COLLAR_CYL = P.THUMB_COLLAR_CYL            # straight part of the collar before its 45 deg cone
T_COLLAR_CONE = T_SPIGOT + COLLAR_CYL                      # cone starts (r COLLAR_R)
T_COLLAR_END = T_COLLAR_CONE + (COLLAR_R - SPIGOT_R)       # cone meets the spigot
COLLAR_PLAY = P.THUMB_COLLAR_PLAY          # axial play of the collar in its groove
BOSS_R, T_BACK = P.THUMB_BOSS_R, P.THUMB_BOSS_BACK_T

# stop tab and arc groove (module face): angles are AX psi at the opposed stop (dphi = 0)
TAB_R = (5.85, 7.6)
GROOVE_R = (5.75, 7.7)
T_GROOVE = T_FACE - 2.6                    # arc groove floor
T_TAB = T_GROOVE + 0.1                     # tab's end
STOP_SCREW_R = 7.0                         # opposed stop: M3 set screw tangent to this radius
STOP_SCREW_PSI = 86.0                      # ... at this angle (half A; exits on the palm-radial side at psi ~36)
STOP_SCREW_T = T_FACE - 1.55               # its axis: the thread's crest stays 0.05 below the face (the hole is a U
                                           # open to the face there; the hub's back face covers it)
STOP_SCREW_TIP = 0.6                       # nominal tip protrusion past the groove end (mm; +-0.24 = +-2 deg)
TAB_W = 2.5                                # tab width along the arc at STOP_SCREW_R


def deg_at(mm, r=STOP_SCREW_R):
    return math.degrees(mm / r)


TAB_LEAD = 0.8                             # deg: the screw tip's outer rim reaches the tab this much before its centre
TAB_A0 = STOP_SCREW_PSI + deg_at(STOP_SCREW_TIP) + TAB_LEAD   # tab's opposed-side face at dphi 0
TAB_A1 = TAB_A0 + deg_at(TAB_W)
LAT_STOP_A = TAB_A1 + SWING                                 # printed lateral stop face (module)
GROOVE_A = (STOP_SCREW_PSI, LAT_STOP_A)


# ================================================================== links (finger_v2 at the thumb lengths)
L_PROX, L_DIST = P.THUMB_L_PROX, P.THUMB_L_DIST
L_MID = P.THUMB_L_MID
L_TIP = L_DIST - L_MID
PULLEY_W = P.THUMB_PULLEY["w"]
PULLEY_RIM = P.THUMB_PULLEY["r_rim"]
PULLEY_SLOT_W = PULLEY_W + 2 * 0.2         # slot through the proximal's tongue (0.2 a side)
PULLEY_SLOT_R = PULLEY_RIM + 0.3
CORD_X = P.THUMB_MCP_CORD_X                # MCP return cord lane, sideways off the tendon plane (fork x)
Y_CLAMP_MCP = 10.6                         # thumb proximal: MCP cord clamp (M2, on the cord lane)
Y_CLAMP_IP = 15.55                         # thumb proximal: IP cord clamp (M2, centreline)
Y_CLAMP_DIST = 7.0                         # thumb distal: IP cord clamp (finger_v2 allows 5.2-8.3 at l_mid 18)
Z_CORD = F.Z_TOP - F.CORD_DEPTH            # cord groove floor (4.3)
MCP_LANE_Y0 = 8.2                          # MCP lane starts (45 deg ramp up to the back behind it)


def proximal_cord_tools():
    """Thumb proximal's return-cord cuts (MCP pin frame): the MCP lane at x = CORD_X on the link body, from a
    45 deg ramp at MCP_LANE_Y0 to its own M2 clamp at Y_CLAMP_MCP (behind the ramp the cord lies on the
    cheek's back, which stays flush with the link's back so the cheek prints on the bed), the IP lane (two
    strands, centreline) from the IP clamp at Y_CLAMP_IP to the IP fork slot, and both clamps."""
    g = F.clamp_geometry(Z_CORD)
    slot_wall = L_PROX - (F.R_TONGUE2 + F.SLOT_BACK)
    assert slot_wall - (Y_CLAMP_IP + g["r_top"]) >= P.MIN_WALL
    y0, h = MCP_LANE_Y0, F.Z_TOP - Z_CORD
    ramp = [(y0, Z_CORD), (y0 - h - 0.3, F.Z_TOP + 0.3), (y0 + 0.01, F.Z_TOP + 0.3)]
    t = {"mcp_lane": box(CORD_X - F.CORD_W / 2, CORD_X + F.CORD_W / 2, y0, Y_CLAMP_MCP, Z_CORD, F.Z_TOP + 1),
         "mcp_ramp": F.yz_prism(F.poly_edges(ramp), F.CORD_W, x0=CORD_X),
         "ip_lane": box(-F.CORD_W_PIP / 2, F.CORD_W_PIP / 2, Y_CLAMP_IP, L_PROX, Z_CORD, F.Z_TOP + 1),
         "mcp_clamp": Pos(CORD_X, 0, 0) * F.clamp_cut(Y_CLAMP_MCP, Z_CORD, F.Z_TOP),
         "ip_clamp": F.clamp_cut(Y_CLAMP_IP, Z_CORD, F.Z_TOP)}
    return t


# IP rest stop: an M2 set screw from the back of the proximal, its tip in the IP fork's slot wall
IPS_X0, IPS_X1 = 5.2, 2.6                  # screw axis x at the back face / at the slot wall
IPS_H = 3.8                                # tip contact height above the IP pin (on the distal's heel face)
IPS_SLOPE = 60.0                           # axis slope below the link's back plane (deg)


def ip_screw_axis():
    """Axis of the IP rest-stop screw (proximal frame): entry point on the back face, tip point on the
    IP slot wall, unit direction (entry -> tip)."""
    y_w = L_PROX - (F.R_TONGUE2 + F.SLOT_BACK)                 # slot wall
    z_pip = F.Z_PIP
    r = 1.0                                                     # M2 radius
    # the rim point that touches the heel first is the upper one: axis tip z = contact - r * cos(slope)
    s = math.radians(IPS_SLOPE)
    z_tip = z_pip + IPS_H - r * math.cos(s)                     # the rim's leading point touches the heel at IPS_H
    dz = F.Z_TOP - z_tip
    dy = dz / math.tan(s)
    tip = Vector(IPS_X1, y_w - r * math.sin(s), z_tip)           # screw "flush": its leading rim point on the slot wall
    entry = Vector(IPS_X0, y_w - dy, F.Z_TOP)
    return entry, tip, (tip - entry).normalized()


def ip_screw_cut():
    entry, tip, d = ip_screw_axis()
    r = P.SCREW_PILOT["M2"] / 2
    return F.rod(r, tuple(entry - d * 1.0), tuple(tip + d * 0.5))


def make_proximal():
    """Thumb proximal: finger_v2's proximal (make_proximal re-implemented: its cord tools replaced), with
    the pulley slot through the tongue, the offset MCP cord lane and clamp, and the IP rest-stop screw."""
    y_pip = L_PROX
    y0 = F.R_LUG_BASE + 0.5
    t = F.proximal_tools(L_PROX)
    body = F.link_box(F.W1, y_pip - y0, F.D1, y0, F.Z_MID1)
    body += Pos(0, y_pip, F.Z_PIP) * F.lug_end(F.R_LUG_PROX, F.Z_TOP - F.Z_PIP, F.W1)
    body -= t["pip_slot"]
    body += F.tongue(F.R_TONGUE1, y0 + 2.0, F.Z_TOP)
    for k in ("mcp_pin", "pip_pin", "channel", "liner_mcp", "liner_pip", "relief"):
        body -= t[k]
    for tool in proximal_cord_tools().values():
        body -= tool
    body -= F.x_cyl(PULLEY_SLOT_R, PULLEY_SLOT_W, 0, 0)                      # the pulley turns in this slot
    body -= ip_screw_cut()
    return body


def make_distal():
    return F.make_distal(l_mid=L_MID, l_tip=L_TIP, dip=0.0, y_clamp=Y_CLAMP_DIST)


def pose(prox, dist, c, d, pulley=None):
    pr, di = F.pose(prox, dist, c, d, y_pip=L_PROX)
    return pr, di


# ================================================================== pulley (MCP pin frame, x = pin)
PULLEY_BORE = P.PIN_D + P.CLEAR_PIN_RUNNING
PULLEY_V_BOTTOM = P.THUMB_SECTOR_R - P.TENDON_D / 2 * math.sqrt(2)     # 90 deg V: tendon centre at the sector R


def make_pulley():
    """Free pulley on the MCP pin: a disc with a 90 deg V groove whose tendon centreline radius is
    THUMB_SECTOR_R (the constant MCP arm). Prints flat (axis vertical): the 45 deg flanks need no support."""
    w, rb, rr = PULLEY_W, PULLEY_V_BOTTOM, PULLEY_RIM
    h = rr - rb                                                    # V depth to the rim
    land = w / 2 - h
    assert land > 0.1, "pulley too narrow for its V groove"
    # (r, x) outline, x along the pin
    pts = [(PULLEY_BORE / 2, -w / 2), (rr, -w / 2), (rr, -w / 2 + land), (rb, 0.0), (rr, w / 2 - land),
           (rr, w / 2), (PULLEY_BORE / 2, w / 2)]
    face = Plane.XZ * make_face(Wire([Line(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]))
    disc = revolve(face, Axis.Z)                                   # about global Z
    return Rot(0, 90, 0) * disc                                    # axis -> X (the pin)


# ================================================================== carrier (two printed pieces)
_ns_ax = PL.split_plane(TRT.thumb_route()).z_dir
NS = V(_ns_ax)                                            # split-plane normal = idler axle; half A on its + side
_nsl = ld(AX.inverse(), NS)
NS_PSI = math.degrees(math.atan2(_nsl.Y, _nsl.X))
G0_T = P.THUMB_G0_T
KN0 = TRT.thumb_knuckle("opposed", 0.0)
TURN_G0 = KN0["turn2"]
BELL_R = P.THUMB_BELL_R
LINER_WALL = (P.PTFE_SMALL_OD - P.PTFE_SMALL_ID) / 2
R_WRAP = BELL_R + LINER_WALL + P.TENDON_D / 2            # tendon centreline radius where it wraps the bell
T_BELL = G0_T - R_WRAP * math.tan(math.radians(TURN_G0) / 2)   # bore ends, bell starts (tangents meet at G0)
BORE_R = F.LINER_D / 2                                    # 1 x 2 PTFE liner along the spigot
TENDON_SLOT_R = 1.0                                       # free span G0 -> pulley: slot radius round it
PLUNGER_PSI = P.THUMB_PLUNGER_PSI                         # plunger (module, from the rear) on the collar's back face
PLUNGER_R = P.THUMB_PLUNGER_R
NOTCH_OFF = (3.0, 1.5)                                    # notch centres this far beyond each stop (deg): the ball
                                                          # rides the near flank and presses the tab onto its stop
NOTCH_A = (PLUNGER_PSI + NOTCH_OFF[0], PLUNGER_PSI - SWING - NOTCH_OFF[1])   # hub angles (dphi 0) of the notches
NOTCH_DEPTH = 0.9
COLLAR_A = (PLUNGER_PSI - SWING - NOTCH_OFF[1] - 14.0, PLUNGER_PSI + NOTCH_OFF[0] + 14.0)   # partial collar
GROOVE_GAP = 2.5                                          # collar groove runs this far (deg) past the collar's travel
COLLAR_GROOVE_A = (COLLAR_A[0] - 2.0 - GROOVE_GAP, COLLAR_A[1] + SWING + GROOVE_GAP)
A_PLAY = P.THUMB_COLLAR_PLAY - P.THUMB_HUB_GAP           # collar moves out this far before its cone seats
MAGNET_D, MAGNET_L = P.THUMB_MAGNET
MAGNET_R = HUB_R - MAGNET_D / 2 - 0.1                     # magnet radius in the hub face (its pocket opens on the rim)
HALL_PSI = P.THUMB_HALL_PSI                               # Hall sensor (module face) = magnet's hub angle at dphi 0
PEG_D = P.PIN_SMALL_D                                     # Ø2 steel dowels: flange <-> carrier
FLANGE_PEGS = ((5.4, -170.0), (5.4, 150.0))               # (r, hub angle): pegs across the flange joint


def peg_cut(piece):
    """Ø2 x 3.5 dowel holes across the flange joint: 1.6 deep with a 45 deg tip in the carrier (it prints on
    the joint face, so the hole's end is a roof), straight through the spigot piece's 2 mm flange."""
    out = None
    for r, a in FLANGE_PEGS:
        x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        if piece == "carrier":                   # 1.6 deep + a 45 deg tip
            h = AX * (Pos(x, y, T_JOINT - 0.5) * (Cylinder(PEG_D / 2, 2.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
                      + Pos(0, 0, 2.1) * Cone(PEG_D / 2, 0.0, PEG_D / 2, align=(Align.CENTER, Align.CENTER, Align.MIN))))
        else:                                    # straight through the 2 mm flange (the peg ends 0.1 below its back face)
            h = AX * (Pos(x, y, T_HUB - 0.5) * Cylinder(PEG_D / 2, T_JOINT - T_HUB + 1.0,
                                                        align=(Align.CENTER, Align.CENTER, Align.MIN)))
        out = h if out is None else out + h
    return out


def bell_cut():
    """Liner bore along the spigot, then the bell mouth G0: a torus of radius BELL_R through 45 deg, then a
    45 deg cone (prints as a 45 deg overhang). The tendon wraps the flared liner on the torus (37 deg)."""
    r0, rc = BORE_R, BORE_R + BELL_R
    a45 = math.radians(45.0)
    p_mid = (rc - BELL_R * math.cos(a45 / 2), T_BELL + BELL_R * math.sin(a45 / 2))
    p45 = (rc - BELL_R * math.cos(a45), T_BELL + BELL_R * math.sin(a45))
    t_top = T_JOINT + 0.5
    r_top = p45[0] + (t_top - p45[1])
    t_bot = T_SPIGOT - 1.0
    e = [Line((0, t_bot), (r0, t_bot)), Line((r0, t_bot), (r0, T_BELL)), ThreePointArc((r0, T_BELL), p_mid, p45),
         Line(p45, (r_top, t_top)), Line((r_top, t_top), (0, t_top + r_top)),        # 45 deg roof (carrier prints +u up)
         Line((0, t_top + r_top), (0, t_bot))]
    return AX * revolve(Plane.XZ * make_face(Wire(e)), Axis.Z)


def tendon_slot():
    """Slot for the free span from G0 to the pulley (fixed in the carrier: G0 and the pulley's tangent point
    both turn with it). Round: it runs 37 deg off the print's up direction in both pieces."""
    g0, tp = V(KN0["g0"]), V(KN0["tp"])
    d = (tp - g0).normalized()
    return F.rod(TENDON_SLOT_R, tuple(g0 - d * 0.5), tuple(tp + d * 1.5))


def hub_surface_y(x, z, y_start=-3.0):
    """Fork-frame y where the line (x, ., z) leaves the hub cylinder going -y."""
    y = y_start
    while y > -20:
        a = lp(AX.inverse(), lp(FL, (x, y, z)))
        if math.hypot(a.X, a.Y) > HUB_R:
            return y
        y -= 0.02
    return y


CORD_ZC = F.Z_TOP + P.RETURN_CORD_D / 2                   # cord centre over the link's back, straight thumb (fork z)
CORD_TUNNEL_Y0 = -8.6                                     # tunnel starts here; in front of it an opening shared
                                                          # with the pulley slit (the hub wall there would be < 0.5)
CORD_CEIL = CORD_ZC + 3.0                                 # slot ceiling raised on the cord side (cord rises
                                                          # over the heel as the MCP bends)
KNOT_R = 1.8                                              # knot pocket at the tunnel's exit (overhand knot, 1 mm cord)


def cord_cuts():
    """MCP return cord in the carrier (fork frame): opening behind the heel, a tunnel straight back through
    the hub (teardrop: the carrier prints with +u up) and a 45 deg knot cone at its exit on the hub's back."""
    x, zc = CORD_X, CORD_ZC
    y_exit = hub_surface_y(x, zc)
    opening = FL * box(PULLEY_W / 2 + 0.29, x + 0.9, CORD_TUNNEL_Y0 - 0.01, -4.8, -14.0, CORD_CEIL)   # down through:
    # no ceiling when the carrier prints (+u up); the heel stops on the other side only
    ceiling = FL * box(PULLEY_W / 2 + 0.29, F.SLOT_W / 2, -5.0, 4.0, F.R_LUG_BASE, CORD_CEIL)   # the cord rises over the
    # heel as the MCP bends (arm ~7.4 at 40 deg): the slot's ceiling is raised on the cord side
    tunnel = rod_up(0.7, lp(FL, (x, CORD_TUNNEL_Y0, zc)), lp(FL, (x, y_exit - 2.0, zc)), U)
    yk = y_exit + KNOT_R + 0.3
    knot = FL * (Pos(x, yk, zc) * Rot(90, 0, 0) * Cone(0.7, KNOT_R + 2.5, KNOT_R + 1.8,
                                                         align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return {"opening": opening, "ceiling": ceiling, "tunnel": tunnel, "knot": knot}, y_exit


def make_carrier():
    """The carrier (hub + MCP fork), hand frame at the opposed stop. Prints on its flat back face (the glued
    joint with the spigot piece, t = T_JOINT), +u up."""
    body = ax_cyl(HUB_R, T_JOINT, T_END) + FL * F.x_cyl(F.R_LUG_BASE, F.W1, 0, 0)
    body -= FL * (Pos(0, 25, 0) * Box(60, 50, 60) - F.x_cyl(F.R_LUG_BASE, F.W1 + 2, 0, 0))     # only lug circles in front
    for sx in (1, -1):                       # hub no wider than the fork (15.2): no sliver of hub round the pin's ends
        body -= FL * box(sx * F.W1 / 2, sx * 30, -30, 30, -30, 30)
    body -= FL * box(-F.SLOT_W / 2, F.SLOT_W / 2, -(F.R_TONGUE1 + F.SLOT_BACK), 14.0, -14.0, F.R_LUG_BASE + 1.0)
    body -= FL * box(-(F.W1 + 1) / 2, (F.W1 + 1) / 2, F.RELIEF_MCP_Y, 8.0, -30.0, F.RELIEF_Z_MCP)  # flexion relief
    body -= rod_up(F.PIN_PRESS / 2, lp(FL, (-12, 0, 0)), lp(FL, (12, 0, 0)), U)            # MCP pin, pressed
    body -= FL * F.x_cyl(PULLEY_RIM + 0.3, PULLEY_W + 0.6, 0, 0)                                 # pulley slit
    body -= bell_cut()
    body -= tendon_slot()
    for c in cord_cuts()[0].values():
        body -= c
    body -= peg_cut("carrier")
    return body


def collar_solid():
    pts = [(0.0, T_SPIGOT), (COLLAR_R, T_SPIGOT), (COLLAR_R, T_COLLAR_CONE), (SPIGOT_R - 0.01, T_COLLAR_END + 0.01),
           (0.0, T_COLLAR_END + 0.01)]
    full = ax_revolve(pts)
    return (full & ann_sector(0.001, COLLAR_R + 1, COLLAR_A[0], COLLAR_A[1], T_SPIGOT - 1, T_COLLAR_END + 1)) \
        + ax_cyl(SPIGOT_R, T_SPIGOT, T_COLLAR_END + 0.5)


def notch_cut(a):
    """90 deg V notch, radial, in the collar's back face at hub angle a (dphi 0)."""
    ar = math.radians(a)
    radial = Vector(math.cos(ar), math.sin(ar), 0)
    tang = Vector(-math.sin(ar), math.cos(ar), 0)
    h, e = NOTCH_DEPTH, 0.3
    pl = Plane(origin=Vector(0, 0, 0), x_dir=tang, z_dir=radial)          # local y = radial x tang = +t (axis)
    tri = [(-(h + e), T_SPIGOT - e), (h + e, T_SPIGOT - e), (0.0, T_SPIGOT + h)]
    prism = extrude(pl * make_face(Wire([Line(tri[i], tri[(i + 1) % 3]) for i in range(3)])), amount=COLLAR_R + 1)
    return AX * (prism - Cylinder(2.7, 40))


def make_spigot():
    """The spigot piece: the hub's back face (a flange glued to the carrier) with the stop tab and the magnet,
    the spigot, its partial retaining collar with the plunger's two notches, the liner bore and the bell
    mouth G0. Prints standing on the flange's joint face (spigot up)."""
    body = ax_cyl(HUB_R, T_HUB, T_JOINT) + ax_cyl(SPIGOT_R, T_SPIGOT, T_HUB + 0.01) + collar_solid()
    body += ann_sector(TAB_R[0], TAB_R[1], TAB_A0, TAB_A1, T_TAB, T_HUB + 0.01)
    body -= bell_cut()
    body -= tendon_slot()
    for a in NOTCH_A:
        body -= notch_cut(a)
    a = math.radians(HALL_PSI)
    mpos = Vector(MAGNET_R * math.cos(a), MAGNET_R * math.sin(a), T_HUB - 0.01)
    body -= AX * (Pos(mpos) * Cylinder(MAGNET_D / 2 + 0.05, MAGNET_L + 0.06, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    body -= AX * (Pos(mpos) * Rot(0, 0, HALL_PSI) * Pos(2.0, 0, 0) * Box(4.0, 2.4, 2 * (MAGNET_L + 0.06)))   # open to the rim
    body -= peg_cut("spigot")
    return body


# ================================================================== thenar module
TRIM = P.THUMB_MODULE_TRIM                                # flat trim beside the index tunnel: (psi, beta, d), AX
STOP_SCREW_D = P.SCREW_PILOT["M3"]                        # M3 set screw, self-tapping into its pilot (DEFAULT)
NUT_SPOT_R = 3.6                                          # flat spot face for the M3 lock nut (5.5 AF -> 6.35 corners)
LOCK_PIN_D = P.THUMB_LOCK_PIN[0]
LOCK_PIN_PSI = TAB_A1 + deg_at(LOCK_PIN_D / 2 + 0.3)      # lock pin centre: right behind the tab at opposed
LOCK_PIN_T = T_FACE - 1.1
HALL = P.THUMB_HALL                                       # A3144 TO-92UA body
HALL_POCKET = (HALL["w"] + 0.2, HALL["h"] + 0.2, HALL["t"] + 0.15)   # tangential, radial, depth
HALL_R0 = SOCKET_R + P.MIN_WALL                           # pocket's inner edge
WIRE_W, WIRE_FLOOR_R = 2.5, BOSS_R - 2.3                  # sensor wire: slot to the rim, then a groove along the boss
PLUNGER_HOLE_D = P.THUMB_PLUNGER["tap_drill"]
IDLER_AXLE = P.THUMB_IDLER_AXLE
JOIN_SCREWS = ((8.5, -15.0), (8.5, -22.5))               # (s, t): in the split plane, s toward psi 154 (the
                                                          # first at -15.0, not -14.5: its driver line clears ear b)
JOIN_PILOT = 4.5                                          # M2 x 12 countersunk: pilot depth into half A
JOIN_SEAT = 1.6                                           # its head seat starts this far inside half B's surface
JOIN_PEGS = ((8.4, -18.5),)                                # Ø2 x 5 dowels across the split


def trim_plane():
    ps, b = math.radians(TRIM[0]), math.radians(TRIM[1])
    n = Vector(math.cos(ps) * math.cos(b), math.sin(ps) * math.cos(b), math.sin(b))
    return n, TRIM[2]


def trim_cut(g=0.0):
    """Half-space beyond the flat trim plane (hand frame), moved out by g."""
    n, d = trim_plane()
    pl = Plane(origin=n * (d + g), z_dir=n)
    return AX * (pl * Pos(0, 0, 50) * Box(200, 200, 100))


def module_outer(g=0.0, ears=True):
    """Outer shape of the thenar module grown by g (the frame's seat uses g = 0.2), with its two mount ears."""
    m = ax_cyl(BOSS_R + g, T_BACK - g, T_FACE) - trim_cut(g)
    if ears:
        for k in MOUNT_SCREWS:
            m += ear(k, g)
    return m


# ------------------------------------------------------------------ mount ears (params "palm frame, Phase 3")
# Each half has one ear: a lug beside the boss with a Ø3.4 hole along the mount screw. An M3 cap screw goes through
# the ear (head on the outside) into an insert in the frame and pulls the module into its cradle. The ear is a
# prism along the split plane's normal NS (vertical in both halves' print poses) cut between two planes square to
# the screw; the screw is 51 deg from NS, so the head face and the bottom face are both >= 45 deg overhangs.
MOUNT_SCREWS = P.THENAR_MOUNT_SCREWS
EAR = P.THENAR_EAR
MOUNT_PSI = P.THENAR_MOUNT_PSI


def mount_frame(k):
    """(point on the frame floor on the screw axis, unit screw direction toward the head, unit s direction), hand."""
    s, t, b = MOUNT_SCREWS[k]
    a = math.radians(MOUNT_PSI)
    d = ld(AX, (math.cos(a), math.sin(a), 0.0))
    sd = ld(AX, (math.cos(a - math.pi / 2), math.sin(a - math.pi / 2), 0.0))
    return P0 + U * t + sd * s + d * b, d, sd


def ear(k, g=0.0, floor_extra=0.0):
    """Mount ear k ("a" on half A, "b" on half B) grown by g; floor_extra moves its bottom face down further (the
    frame's pocket under the ear keeps the full gap)."""
    p, d, _ = mount_frame(k)
    up = NS
    W = up.cross(U).normalized()
    r = EAR["r"] + g
    b0, b1 = EAR["gap"] - g - floor_extra, EAR["gap"] + EAR["t"] + g

    def proj(x):                                      # onto the plane through P0 square to NS
        return x - up * (x - P0).dot(up)
    c0, c1 = proj(p + d * EAR["gap"]), proj(p + d * (EAR["gap"] + EAR["t"]))     # same centres at every g
    H = 80.0

    def col(c):
        return Plane(origin=c - up * (H / 2), z_dir=up) * Cylinder(r, H, align=(Align.CENTER, Align.CENTER, Align.MIN))

    def rect(w0, w1, t0, t1):
        cw, ct = (w0 + w1) / 2, (t0 + t1) / 2
        return Plane(origin=P0 + W * cw + U * ct, x_dir=W, z_dir=up) * Box(abs(w1 - w0), t1 - t0, H)
    w0, w1 = (c0 - P0).dot(W), (c1 - P0).dot(W)
    ts = (c0 - P0).dot(U)
    prism = col(c0) + col(c1) + rect(min(w0, w1), max(w0, w1), ts - r, ts + r)
    tw0, tw1 = EAR["web"][k]
    wn = w0 if abs(w0) < abs(w1) else w1
    prism += rect(-g, wn, tw0 - g, tw1 + g) if wn > 0 else rect(wn, g, tw0 - g, tw1 + g)
    slab = Plane(origin=p + d * b0, z_dir=d) * Box(200, 200, b1 - b0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    side = Plane(origin=P0, z_dir=up if k == "a" else up * -1.0) * Box(200, 200, 100, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return prism & slab & side                        # each ear stays in its own half (its root ends inside the boss)


def mount_hole(k, r=None):
    """Clearance hole through ear k along its screw (hand frame)."""
    p, d, _ = mount_frame(k)
    r = P.SCREW_CLEAR[P.THENAR_MOUNT_SCREW[0]] / 2 if r is None else r
    return F.rod(r, tuple(p + d * (EAR["gap"] - 1.0)), tuple(p + d * (EAR["gap"] + EAR["t"] + 1.0)))


def stop_screw_axis():
    """(tangent point = groove end, unit direction toward the exit, length to the boss surface), AX local."""
    a = math.radians(STOP_SCREW_PSI)
    p = Vector(STOP_SCREW_R * math.cos(a), STOP_SCREW_R * math.sin(a), STOP_SCREW_T)
    d = Vector(math.sin(a), -math.cos(a), 0)
    return p, d, math.sqrt(BOSS_R ** 2 - STOP_SCREW_R ** 2)


def module_tools(tr):
    """Every cut of the thenar module by name (hand frame)."""
    up = NS                                                    # half A prints with +NS up (half B with -NS up)
    t = {}
    t["socket"] = ax_cyl(SOCKET_R, T_SPIGOT - 0.5, T_FACE + 0.01)
    a0 = T_COLLAR_END + A_PLAY
    rg = COLLAR_R + 0.2
    pts = [(SOCKET_R - 0.01, T_SPIGOT - 0.15), (rg, T_SPIGOT - 0.15), (rg, a0 - (rg - SPIGOT_R)),
           (SOCKET_R - 0.01, a0 - (SOCKET_R - SPIGOT_R))]
    t["collar_groove"] = ax_revolve(pts) & ann_sector(0.001, rg + 1, COLLAR_GROOVE_A[0], COLLAR_GROOVE_A[1],
                                                      T_SPIGOT - 2, T_FACE)
    t["arc_groove"] = ann_sector(GROOVE_R[0], GROOVE_R[1], GROOVE_A[0], GROOVE_A[1], T_GROOVE, T_FACE + 0.01)
    p, d, L = stop_screw_axis()
    t["stop_screw"] = rod_up(STOP_SCREW_D / 2, lp(AX, p - d * 0.9), lp(AX, p + d * (L + 2.0)), up)
    t["stop_screw_u"] = AX * (Plane(origin=p - d * 0.9, x_dir=Vector(0, 0, 1), z_dir=d)
                              * Box(-STOP_SCREW_T + T_FACE + 1.0, STOP_SCREW_D, L + 1.2,
                                    align=(Align.MIN, Align.CENTER, Align.MIN)))
    spot_c = p + d * L
    t["nut_spot"] = AX * (Plane(origin=spot_c, z_dir=d) * Pos(0, 0, -0.6) * Cylinder(
        NUT_SPOT_R, 10.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    a = math.radians(LOCK_PIN_PSI)
    rv = Vector(math.cos(a), math.sin(a), 0)
    tz = Vector(0, 0, LOCK_PIN_T)
    t["lock_pin"] = AX * (F.rod(LOCK_PIN_D / 2 + 0.05, tuple(rv * (GROOVE_R[0] + 0.1) + tz), tuple(rv * (BOSS_R + 1) + tz))
                          + Plane(origin=rv * (HUB_R + 0.3) + tz, x_dir=rv, z_dir=Vector(0, 0, 1))
                          * Box(BOSS_R, 1.4, 4.0, align=(Align.MIN, Align.CENTER, Align.MIN)))
    # Hall sensor: pocket in the face (fitted from the face), a lead slot to the rim, a wire groove back along the boss
    a = math.radians(HALL_PSI)
    hp = Plane(origin=Vector(0, 0, T_FACE + 0.01), x_dir=Vector(math.cos(a), math.sin(a), 0), z_dir=Vector(0, 0, -1))
    tw, rw, dep = HALL_POCKET
    t["hall_pocket"] = AX * (hp * Pos(HALL_R0 + rw / 2, 0, 0) * Box(rw, tw, dep, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    t["hall_leads"] = AX * (hp * Pos(HALL_R0 + rw - 0.5, 0, 0) * Box(BOSS_R, WIRE_W, dep,
                                                                     align=(Align.MIN, Align.CENTER, Align.MIN)))
    # wire groove along the boss: near the face a plain radial groove; behind the stop screw its upper side
    # wall (which would face down at 36 deg in half A's print pose) is turned to the print's vertical
    t_split = T_FACE - 4.6
    t["hall_wire"] = AX * (hp * Pos(WIRE_FLOOR_R, 0, 0) * Box(5.0, WIRE_W, T_FACE - t_split + 0.01,
                                                              align=(Align.MIN, Align.CENTER, Align.MIN)))
    er, et = Vector(math.cos(a), math.sin(a), 0), Vector(-math.sin(a), math.cos(a), 0)
    nsl = ld(AX.inverse(), NS)
    nsl = Vector(nsl.X, nsl.Y, 0).normalized()
    if et.dot(nsl) < 0:
        et = et * -1.0
    A_, B_ = er * WIRE_FLOOR_R - et * (WIRE_W / 2), er * WIRE_FLOOR_R + et * (WIRE_W / 2)
    poly = [A_, A_ + er * 6.0, B_ + nsl * 6.0 + er * 2.0, B_ + nsl * 6.0, B_]
    face = make_face(Wire([Line(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]))
    t["hall_wire_b"] = AX * (Pos(0, 0, T_BACK - 1.0) * extrude(face, amount=t_split - T_BACK + 1.0))         & ax_cyl(BOSS_R + 1.0, T_BACK - 2.0, T_FACE)            # kept off mount ear a (it cut a notch in its root)
    # plunger: tapped M4 from the rear face to the collar groove's back wall
    a = math.radians(PLUNGER_PSI)
    pp = Vector(PLUNGER_R * math.cos(a), PLUNGER_R * math.sin(a), 0)
    t["plunger"] = rod_up(PLUNGER_HOLE_D / 2, lp(AX, pp + Vector(0, 0, T_BACK - 1)), lp(AX, pp + Vector(0, 0, T_SPIGOT - 0.1)), up)
    # tendon: idler 1, its axle, the bore on the axis, the free tendon from the frame
    c, axle = PL.idler1_geometry(tr)
    c, axle = V(c), V(axle)
    B, D = P.BEARING_683["B"], P.BEARING_683["D"]
    t["idler_pocket"] = F.rod(D / 2 + 0.4, tuple(c - axle * (B / 2 + 0.3)), tuple(c + axle * (B / 2 + 0.3)))
    for sgn in (1.0, -1.0):
        base = c + axle * (sgn * (B / 2 + 0.3))
        t[f"idler_roof_{'ab'[sgn < 0]}"] = Solid.make_cone(D / 2 + 0.4, P.BEARING_683["d"] / 2 - 0.05,
                                                           D / 2 + 0.4 - P.BEARING_683["d"] / 2 + 0.05,
                                                           Plane(origin=base, z_dir=axle * sgn))
    t["axle"] = F.rod(P.BEARING_683["d"] / 2, tuple(c - axle * IDLER_AXLE[0]), tuple(c + axle * IDLER_AXLE[1]))
    t["tendon_bore"] = ax_cyl(0.8, P.THUMB_IDLER1_T - 1.0, T_SPIGOT - 0.1)
    v = V(tr["socket_dir"])
    t["free_tendon"] = F.rod(0.8, tuple(V(tr["tip"]) - v * 0.5), tuple(V(tr["q"]) + v * 1.0))
    # joining the halves: 2 x M2 countersunk from half B's outside into a pilot in half A, 2 x Ø2 dowel pegs
    S = U.cross(NS).normalized()                                 # in the split plane, square to the axis (psi 154)
    for i, (sj, tj) in enumerate(JOIN_SCREWS):
        c0 = P0 + U * tj + S * sj
        n_out = math.sqrt(BOSS_R ** 2 - sj ** 2)                 # half B's surface along -NS
        r_p, r_c, r_h = P.SCREW_PILOT["M2"] / 2, P.SCREW_CLEAR["M2"] / 2, P.CSK_HEAD_D["M2"] / 2 + 0.1
        t[f"join_screw_{i}"] = (F.rod(r_p, tuple(c0), tuple(c0 + NS * JOIN_PILOT)) + Solid.make_cone(
            r_p, 0.0, r_p, Plane(origin=c0 + NS * JOIN_PILOT, z_dir=NS))
            + F.rod(r_c, tuple(c0), tuple(c0 - NS * (n_out + 1)))
            + Solid.make_cone(r_c, r_h, r_h - r_c, Plane(origin=c0 - NS * (n_out - JOIN_SEAT), z_dir=-NS))
            + F.rod(r_h, tuple(c0 - NS * (n_out - JOIN_SEAT + r_h - r_c)), tuple(c0 - NS * (n_out + 2))))
    for i, (sj, tj) in enumerate(JOIN_PEGS):
        c0 = P0 + U * tj + S * sj
        t[f"join_peg_{i}"] = F.rod(PEG_D / 2, tuple(c0 - NS * 2.5), tuple(c0 + NS * 2.5))
    for k in MOUNT_SCREWS:                                     # mount screws into the frame (one per ear)
        t[f"mount_{k}"] = mount_hole(k)
    return t


def make_module(tr):
    m = module_outer()
    for tool in module_tools(tr).values():
        m -= tool
    return m


def split_halves(m, tr):
    pl = PL.split_plane(tr)
    upper = pl * Pos(0, 0, 60) * Box(240, 240, 120)
    return m & upper, m - upper


# ================================================================== assembly helpers
STOPS = {"opposed-2": -2.0, "opposed": 0.0, "opposed+2": 2.0, "lateral": SWING}


class Thumb:
    """Every thumb part, built once (hand frame at the opposed stop; links and pulley in the fork frame)."""

    def __init__(self):
        self.tr = TRT.thumb_route()
        self.carrier = make_carrier()
        self.spigot = make_spigot()
        self.pulley_f = make_pulley()
        self.prox_f = make_proximal()
        self.dist_f = make_distal()
        self.module = make_module(self.tr)
        self.half_a, self.half_b = split_halves(self.module, self.tr)

    def at(self, dphi=0.0, c=0.0, d=0.0):
        """Moving parts at swing dphi (from the opposed stop), MCP c, IP d (deg)."""
        sl = swing_loc(dphi)
        pr, di = F.pose(self.prox_f, self.dist_f, c, d, y_pip=L_PROX)
        return {"carrier": sl * self.carrier, "spigot": sl * self.spigot, "pulley": sl * FL * self.pulley_f,
                "proximal": sl * FL * pr, "distal": sl * FL * di}


def ip_screw_solid(protrusion):
    """The IP rest-stop set screw (M2) as a solid whose tip stands `protrusion` mm (along its axis) past the
    slot wall (proximal frame)."""
    entry, tip, d = ip_screw_axis()
    return F.rod(1.0, tuple(tip - d * 3.0 + d * protrusion), tuple(tip + d * protrusion))


def stop_screw_solid(tip_mm):
    """The opposed stop's M3 set screw, its tip tip_mm past the arc groove's end (hand frame)."""
    p, d, L = stop_screw_axis()
    tip = p - d * tip_mm
    return F.rod(1.5, tuple(lp(AX, tip)), tuple(lp(AX, tip + d * 10.0)))


# ================================================================== checks
def check_validity(T):
    say("1. Validity and key dimensions (volume, valid, solids, bbox):")
    parts = {"thenar_module_a": T.half_a, "thenar_module_b": T.half_b, "carrier": T.carrier, "carrier_spigot": T.spigot,
             "thumb_pulley": T.pulley_f, "thumb_proximal": T.prox_f, "thumb_distal": T.dist_f}
    for nm, shp in parts.items():
        bb = shp.bounding_box().size
        say(f"  {nm:16s} {shp.volume / 1000:6.3f} cm3, valid {shp.is_valid}, solids {len(shp.solids())}, "
            f"bbox {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f}")
    fl_check = PL.thumb_fork_loc(PHI_LAT)
    a, b = lp(fl_check, (0, 0, 0)), lp(swing_loc(SWING) * FL, (0, 0, 0))
    say(f"  swing check: carrier turned {SWING} deg puts the MCP pin {(a - b).length:.4f} mm from thumb_frame('lateral')")
    say(f"  hub R {HUB_R}, t {T_HUB:.2f} .. {T_END}; spigot Ø{2 * SPIGOT_R} in a Ø{2 * SOCKET_R} socket, t {T_SPIGOT} .. {T_HUB:.2f}; "
        f"collar R {COLLAR_R} (straight {COLLAR_CYL}, 45 deg cone to t {T_COLLAR_END:.2f}), partial {COLLAR_A[0]:.1f} .. "
        f"{COLLAR_A[1]:.1f} deg; boss R {BOSS_R}, t {T_BACK} .. {T_FACE}")
    say(f"  pulley: width {PULLEY_W}, rim R {PULLEY_RIM}, V bottom R {PULLEY_V_BOTTOM:.3f} (tendon centre R "
        f"{P.THUMB_SECTOR_R}), bore Ø{PULLEY_BORE}; proximal pulley slot {PULLEY_SLOT_W} wide, R {PULLEY_SLOT_R}; cheeks "
        f"{(F.TONGUE_W - PULLEY_SLOT_W) / 2:.2f} wide each")
    return parts


def motion_checks(T, poses_c=(-2, 0, 10, 20, 30, 40, 50, 60), poses_d=(0, 20, 40, 60, 80)):
    say("2. Thumb motion (overlaps in mm3; 0 = clear). Moving parts against each other and the module:")
    worst = {}
    for stop, dphi in STOPS.items():
        base = T.at(dphi)
        fixed = {"module": T.module}
        w = (0.0, "")
        for a, b in (("carrier", "module"), ("spigot", "module"), ("pulley", "module"), ("pulley", "carrier"),
                     ("pulley", "spigot"), ("carrier", "spigot")):
            sa = base[a] if a in base else fixed[a]
            sb = base[b] if b in base else fixed[b]
            v = overlap(sa, sb)
            if v > w[0]:
                w = (v, f"{a}/{b}")
        for c in poses_c:
            for d in poses_d:
                parts = T.at(dphi, c, d)
                for a, b in (("proximal", "carrier"), ("proximal", "spigot"), ("proximal", "pulley"),
                             ("distal", "proximal"), ("distal", "carrier"), ("distal", "pulley"),
                             ("proximal", "module"), ("distal", "module")):
                    sb = parts[b] if b in parts else T.module
                    v = overlap(parts[a], sb)
                    if v > w[0]:
                        w = (v, f"c{c} d{d} {a}/{b}")
        worst[stop] = w
        say(f"  {stop:10s} MCP {poses_c[0]}..{poses_c[-1]}, IP {poses_d[0]}..{poses_d[-1]}: worst {w[0]:.3f} mm3 {w[1]}")
    n = int(math.ceil((SWING + 2.0) / 5.0))
    w = (0.0, "")
    for i in range(n + 1):
        dphi = -2.0 + (SWING + 2.0) * i / n
        parts = T.at(dphi)
        for k, shp in parts.items():
            v = overlap(shp, T.module)
            if v > w[0]:
                w = (v, f"dphi {dphi:.1f} {k}")
    say(f"  open thumb swung stop to stop ({n + 1} steps of {(SWING + 2) / n:.1f} deg): worst {w[0]:.3f} mm3 {w[1]}")
    return worst


def palm_checks(T, palm):
    """Against a palm frame and index block (and the index/middle fingers in the grip poses). cad/palm_frame_v1 calls it
    with the real frame."""
    say("Thumb against the palm frame and the index knuckle block (mm3):")
    fixed = {"frame": palm["frame"], "block_index": palm["block_index"]}
    w = (0.0, "")
    for stop, dphi in STOPS.items():
        for c in (0, 20, 40, 60):
            for d in (0, 40, 80):
                for k, shp in T.at(dphi, c, d).items():
                    for nm, fx in fixed.items():
                        v = overlap(shp, fx)
                        if v > w[0]:
                            w = (v, f"{stop} c{c} d{d} {k}/{nm}")
    say(f"  both stops (opposed -2/0/+2), MCP 0-60, IP 0-80: worst {w[0]:.3f} mm3 {w[1]}")
    for k, shp in (("module_a", T.half_a), ("module_b", T.half_b)):
        say(f"  {k} vs frame: {overlap(shp, palm['frame']):.3f} mm3 (the frame's seat is cut round module_outer(0.2), ears included)")
    fp, fd = F.make_proximal(), F.make_distal()
    for pose in ("pinch", "tripod", "key"):
        ps = TR.POSES[pose]
        dphi = 0.0 if ps["carrier"].startswith("opp") else SWING
        th = T.at(dphi, *ps["thumb"])
        fingers = {}
        for nm in ("index", "middle"):
            fingers[f"{nm}_prox"], fingers[f"{nm}_dist"] = TR.posed(PL.block_loc(nm), fp, fd, *ps[nm])
        hits = []
        for k, shp in th.items():
            for nm, fx in list(fixed.items()) + list(fingers.items()):
                v = overlap(shp, fx)
                if v > 0.01:
                    hits.append(f"{k}/{nm} {v:.1f}")
        ref = []                                  # the same pose with thumb_rig_v0's links (finger_v1 at the thumb lengths)
        rp, rd = TR.thumb_links()
        rpr, rdi = TR.posed(PL.thumb_fork_loc(PHI_OPP + dphi), rp, rd, *ps["thumb"], y_pip=P.THUMB_L_PROX)
        for k, shp in (("proximal", rpr), ("distal", rdi)):
            for nm, fx in fingers.items():
                v = overlap(shp, fx)
                if v > 0.01:
                    ref.append(f"{k}/{nm} {v:.1f}")
        say(f"  {pose:7s} (thumb {ps['thumb']}): {'no contacts' if not hits else 'contacts: ' + ', '.join(hits)}"
            f"; with thumb_rig_v0's links: {'none' if not ref else ', '.join(ref)}")


def stop_checks(T):
    say("4. Stops:")
    # opposed hard stop: the set screw's tip against the tab
    res = []
    for tip in (STOP_SCREW_TIP - 0.24, STOP_SCREW_TIP, STOP_SCREW_TIP + 0.24):
        scr = stop_screw_solid(tip)
        first = None
        for k in range(0, 61):
            dphi = 3.0 - k * 0.1
            if overlap(swing_loc(dphi) * T.spigot, scr) > 0.0005:
                first = dphi
                break
        res.append((tip, first))
    per_turn = math.degrees(0.5 / STOP_SCREW_R)
    meas = (res[2][1] - res[0][1]) / (res[2][0] - res[0][0]) * 0.5 if None not in (res[0][1], res[2][1]) else float("nan")
    say("  opposed stop (M3 set screw tip vs the tab): " + ", ".join(
        f"tip {t:.2f} mm -> contact at dphi {f if f is None else round(f, 1)} deg" for t, f in res)
        + f"; {meas:.1f} deg per turn measured ({per_turn:.2f} from the 7.0 mm radius alone; M3 pitch 0.5)")
    first = None
    for k in range(0, 41):
        dphi = SWING - 1.0 + k * 0.1
        if overlap(swing_loc(dphi) * T.spigot, T.module) > 0.0005:
            first = dphi
            break
    say(f"  lateral stop (tab vs the printed groove end): contact at dphi {first if first is None else round(first - SWING, 2)}"
        f" deg from THUMB_DETENT_SWING (+ = past the lateral angle)")
    # MCP heel stop
    first = None
    for h in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0):
        parts = T.at(0.0, -h, 0.0)
        if overlap(parts["proximal"], parts["carrier"]) > 0.0005:
            first = h
            break
    say(f"  MCP hyperextension (heel on the carrier's slot wall): first contact at {first} deg past straight")
    # IP rest stop
    rows = []
    for p in (-1.0, 0.0, 0.4, 0.8, 1.2, 1.6, 2.0):
        scr = ip_screw_solid(p)
        rest = None
        for k in range(0, 141):
            d = -4.0 + k * 0.1
            pr, di = F.pose(T.prox_f, T.dist_f, 0.0, d, y_pip=L_PROX)
            if overlap(di, scr) <= 0.0005 and overlap(di, pr) <= 0.0005:
                rest = d
                break
        rows.append((p, rest))
    say("  IP rest stop (M2 set screw; tip position along the screw from flush): " + ", ".join(
        f"{p:+.1f} mm -> {r:+.1f} deg" if r is not None else f"{p:+.1f} mm -> > +10 deg" for p, r in rows))
    slope = (rows[-1][1] - rows[1][1]) / (rows[-1][0] - rows[1][0]) if rows[1][1] is not None and rows[-1][1] is not None else None
    if slope:
        say(f"    {slope * 0.4:.2f} deg per turn (M2 pitch 0.4 along the screw), 1/8 turn = {slope * 0.05:.2f} deg; screw backed "
            f"off 1 mm: the printed heel stops it at {rows[0][1]} deg")
    # plunger
    F12, F22 = P.THUMB_PLUNGER["force"]
    say(f"  plunger at psi {PLUNGER_PSI}, r {PLUNGER_R}: notches at hub angles {NOTCH_A[0]:.1f} (opposed, centre {NOTCH_OFF[0]} deg "
        f"past the stop) and {NOTCH_A[1]:.1f} (lateral, {NOTCH_OFF[1]} deg past); 90 deg V {NOTCH_DEPTH} deep")
    for mu in (0.0, 0.2):
        k = math.tan(math.radians(45.0) + math.atan(mu))
        say(f"    holding torque (mu {mu}): {F12 * PLUNGER_R * k:.0f} N*mm at {F12:.0f} N, {F22 * PLUNGER_R * k:.0f} N*mm at "
            f"{F22:.0f} N (needs >= 51, study 12 section 6)")
    # magnet and sensor
    a = math.radians(HALL_PSI)
    mag0 = lp(AX, (MAGNET_R * math.cos(a), MAGNET_R * math.sin(a), T_HUB))
    sens = lp(AX, ((HALL_R0 + HALL_POCKET[1] / 2) * math.cos(a), (HALL_R0 + HALL_POCKET[1] / 2) * math.sin(a), T_FACE - 0.15))
    mag_lat = lp(swing_loc(SWING), mag0)
    gap = T_HUB - (T_FACE - 0.15)
    say(f"  magnet (r {MAGNET_R:.2f}) over the A3144 at opposed: face gap {gap:.2f} mm (+ ~0.5 to the Hall element, DEFAULT), "
        f"offset {abs(MAGNET_R - (HALL_R0 + HALL_POCKET[1] / 2)):.2f} mm from the pocket centre; at lateral "
        f"{(mag_lat - sens).length:.1f} mm apart; at opposed +-2 deg it moves {MAGNET_R * math.radians(2):.2f} mm")


def tendon_checks(T):
    say("5. Tendon:")
    for stop in ("opposed", "lateral"):
        for c in (0.0, 30.0, 60.0):
            k = TRT.thumb_knuckle(stop, c)
            say(f"  {stop:8s} MCP {c:4.0f}: G0 turn {k['turn2']:.1f} deg, pulley wrap {k['sector_wrap']:.0f} deg, arm "
                f"{k['arm']:.2f} mm (G0 {k['g0_dist']:.1f} mm from the pin)")
    say(f"  bell: tendon wraps the flared liner at R {R_WRAP:.2f} (bell R {BELL_R} + liner wall + tendon); bore ends at t "
        f"{T_BELL:.2f}, so the straight lines meet at G0 (t {G0_T})")
    # Ø0.5 rods along each free span; each is trimmed 0.6 mm where it is meant to touch (idler, pulley groove)
    rod_r = 0.25
    tr = T.tr
    q, v, tip = V(tr["q"]), V(tr["socket_dir"]), V(tr["tip"])
    g0 = V(KN0["g0"])
    rows = []
    for stop, dphi in (("opposed", 0.0), ("lateral", SWING)):
        sl = swing_loc(dphi)
        for c in (0.0, 30.0, 60.0):
            parts = T.at(dphi, c, 0.0)
            k = TRT.thumb_knuckle("opposed", c)                       # carrier frame (opposed), then swung
            tp, ch = lp(sl, V(k["tp"])), lp(sl, V(k["ch"]))
            g0s = lp(sl, g0)
            ch_dir = ld(sl * FL, (0, math.cos(math.radians(-c)), math.sin(math.radians(-c))))
            spans = {"frame -> idler 1": (tip + v * 0.5, q - v * 0.6),
                     "idler 1 -> G0 (axis)": (q + U * 0.6, g0s),
                     "G0 -> pulley": (g0s, tp - (tp - g0s).normalized() * 0.6),
                     "pulley -> channel": (ch + ch_dir * 0.6, ch + ch_dir * 6.0)}
            for nm, (a, b) in spans.items():
                if nm.startswith(("frame", "idler")) and c > 0:
                    continue
                r = F.rod(rod_r, tuple(a), tuple(b))
                hits = []
                for pn, shp in [("module", T.module)] + list(parts.items()):
                    o = overlap(r, shp)
                    if o > 0:
                        hits.append(f"{pn} {o:.3f}")
                rows.append((stop, c, nm, hits))
    bad = [r for r in rows if r[3]]
    say(f"  Ø0.5 rod along every free span (both stops, MCP 0/30/60): {len(rows)} spans, "
        f"{'all clear' if not bad else 'HITS: ' + '; '.join(f'{s} c{c} {n}: {h}' for s, c, n, h in bad)}")
    say(f"  travel: MCP 0-60 {TRT.thumb_travel(60, 0):.1f} mm, + IP 0-80 {TRT.thumb_travel(60, 80):.1f} mm (study 12: 7.9 / 17.7; "
        "the free pulley keeps the arm at 7.5, so the numbers are unchanged)")


def cord_geometry(c):
    """MCP cord at MCP angle c (fork frame, cord plane x = CORD_X): the fixed end E (tunnel mouth) and the
    point K where it leaves the cheek's top corner. Returns E, K, arm (mm)."""
    zc = CORD_ZC
    E = (CORD_TUNNEL_Y0, zc)
    hy = F.heel_y(F.R_TONGUE1)
    a = math.radians(c)
    best = None
    # the cheek's back near the heel (link frame): the chamfer's two corners and the back plane further on
    for ky, kz in ((hy + F.HEEL_CHAMFER, F.Z_TOP), (hy, F.Z_TOP - F.HEEL_CHAMFER), (0.0, F.Z_TOP), (5.0, F.Z_TOP)):
        Ky, Kz = ky * math.cos(a) + kz * math.sin(a), -ky * math.sin(a) + kz * math.cos(a)
        dy, dz = Ky - E[0], Kz - E[1]
        L = math.hypot(dy, dz)
        ny, nz = -dz / L, dy / L                                   # normal (upward side)
        if nz < 0:
            ny, nz = -ny, -nz
        K = (Ky + ny * P.RETURN_CORD_D / 2, Kz + nz * P.RETURN_CORD_D / 2)
        elev = math.atan2(K[1] - E[1], K[0] - E[0])
        if best is None or elev > best[0]:
            best = (elev, K)
    K = best[1]
    if K[1] < zc:                                                   # contour below the straight cord: no wrap
        K = (K[0], zc)
    arm = abs(E[0] * K[1] - E[1] * K[0]) / math.hypot(K[0] - E[0], K[1] - E[1])
    return E, K, arm


def cord_checks(T):
    say("6. Return cords:")
    y_exit = cord_cuts()[1]
    knot_y = y_exit + KNOT_R + 0.3
    say(f"  MCP cord: at x {CORD_X}, lying on the cord-side cheek's back (arm {CORD_ZC:.1f} straight), straight back through "
        f"a Ø1.4 tunnel in the hub to a knot cone at y {knot_y:.1f}; adjustable end = its own M2 clamp on the proximal at "
        f"y {Y_CLAMP_MCP}. Free length (knot -> clamp, straight thumb) {Y_CLAMP_MCP - knot_y:.1f} mm")
    worst = (9.0, "")
    for c in (-2.0, 0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0):
        E, K, arm = cord_geometry(c)
        parts = T.at(0.0, c, 0.0)
        a3, b3 = lp(FL, (CORD_X, E[0] + 0.6, E[1])), lp(FL, (CORD_X, K[0], K[1]))
        rod_c = F.rod(P.RETURN_CORD_D / 2, tuple(a3), tuple(b3))
        hits = [f"{k} {overlap(rod_c, s):.3f}" for k, s in parts.items() if k != "proximal" and overlap(rod_c, s) > 0]
        dp = rod_c.distance_to(parts["pulley"])
        g0, tp = V(KN0["g0"]), V(KN0["tp"])
        dt = rod_c.distance_to(F.rod(P.TENDON_D / 2, tuple(g0), tuple(tp))) if True else 0
        if min(dp, dt) < worst[0]:
            worst = (min(dp, dt), f"c {c}")
        if c in (0.0, 60.0) or hits:
            say(f"    MCP {c:5.1f}: cord arm {arm:.2f} mm; to the pulley {dp:.2f}, to the tendon {dt:.2f} mm"
                f"{'; HITS ' + ', '.join(hits) if hits else ''}")
    say(f"    smallest gap cord -> pulley / tendon over MCP -2..60: {worst[0]:.2f} mm at {worst[1]} (brief: >= 0.4)")
    a_ip = F.D2 / 2 + P.PIP_PIN_DORSAL_OFFSET - F.CORD_DEPTH + P.RETURN_CORD_D / 2
    say(f"  IP cord: as finger_v2's PIP cord (2 strands, central lane) from the proximal's IP clamp (y {Y_CLAMP_IP}) to the "
        f"distal clamp ({Y_CLAMP_DIST} past the IP pin): free length {L_PROX - Y_CLAMP_IP + Y_CLAMP_DIST:.1f} mm, arm "
        f"{a_ip:.1f} mm at 0 deg (+ heel lift, as return_cords.py)")


def wall_report(name, tools, pairs, need=None):
    rows = []
    for a, b in pairs:
        d = tools[a].distance_to(tools[b])
        lim = need or P.MIN_WALL
        rows.append(d)
        say(f"  {name:9s} {a:14s} to {b:14s} {d:5.2f} mm{'' if d >= lim - 1e-6 else f'   < {lim}'}")
    return rows


def wall_checks(T):
    say(f"7. Walls (MIN_WALL {P.MIN_WALL}; each cavity measured only inside the part; openings that are meant to meet "
        "(socket/collar groove, pin/pulley slit, tendon slot/bell, cord opening/pulley slit) are left out):")
    inside = module_outer()
    t = {k: (v & inside) for k, v in module_tools(T.tr).items()}
    t["trim"] = trim_cut()
    t["outside"] = ax_cyl(BOSS_R + 6, T_BACK + 0.5, T_FACE - 0.5) - ax_cyl(BOSS_R, T_BACK, T_FACE)
    t["split"] = PL.split_plane(T.tr) * Box(200, 200, 0.001)
    pairs = [("hall_pocket", "socket"), ("hall_pocket", "stop_screw"), ("hall_pocket", "split"), ("hall_pocket", "trim"),
             ("stop_screw", "socket"), ("stop_screw", "split"), ("stop_screw", "hall_wire"), ("arc_groove", "socket"),
             ("arc_groove", "collar_groove"), ("arc_groove", "trim"), ("arc_groove", "outside"), ("lock_pin", "split"),
             ("lock_pin", "stop_screw"), ("lock_pin", "socket"), ("collar_groove", "trim"), ("collar_groove", "idler_pocket"),
             ("collar_groove", "outside"), ("collar_groove", "hall_wire"), ("plunger", "split"), ("plunger", "idler_pocket"),
             ("plunger", "axle"), ("plunger", "tendon_bore"), ("plunger", "outside"), ("plunger", "free_tendon"),
             ("idler_pocket", "trim"), ("idler_pocket", "outside"), ("axle", "outside"), ("axle", "trim"), ("axle", "hall_wire"),
             ("socket", "trim"), ("free_tendon", "trim"), ("hall_wire", "idler_pocket"), ("tendon_bore", "trim"),
             ("hall_wire_b", "stop_screw"), ("hall_wire_b", "collar_groove"), ("hall_wire_b", "axle"),
             ("hall_wire_b", "idler_pocket"), ("hall_wire_b", "plunger"), ("hall_wire_b", "split")]
    for i in range(len(JOIN_SCREWS)):
        pairs += [(f"join_screw_{i}", k) for k in ("collar_groove", "plunger", "idler_pocket", "arc_groove", "free_tendon")]
    for i in range(len(JOIN_PEGS)):
        pairs += [(f"join_peg_{i}", k) for k in ("collar_groove", "plunger", "idler_pocket", "outside", "free_tendon", "trim")]
    for k in MOUNT_SCREWS:                       # mount screw holes through the ears: to every cavity of the module
        t[f"mount_{k}"] = mount_hole(k)
        pairs += [(f"mount_{k}", c) for c in ("socket", "collar_groove", "arc_groove", "stop_screw", "lock_pin", "hall_pocket",
                                              "hall_wire", "hall_wire_b", "plunger", "idler_pocket", "axle", "tendon_bore",
                                              "free_tendon", "join_screw_0", "join_screw_1", "join_peg_0")]
    wall_report("module", t, pairs)
    # ear lugs: wall round the screw hole (lug radius - hole radius), and the join screws' head lines (along -NS from
    # half B's outside) must stay clear of the ears so the halves can still be screwed together
    say(f"  ears: lug wall round the Ø{P.SCREW_CLEAR['M3']} hole {EAR['r'] - P.SCREW_CLEAR['M3'] / 2:.2f} mm; "
        f"thickness under the head {EAR['t']} mm; gap to the frame floor {EAR['gap']} mm")
    S = U.cross(NS).normalized()
    for i, (sj, tj) in enumerate(JOIN_SCREWS):
        c0 = P0 + U * tj + S * sj - NS * math.sqrt(BOSS_R ** 2 - sj ** 2)      # on half B's surface
        line = F.rod(P.CSK_HEAD_D["M2"] / 2 + 0.3, tuple(c0), tuple(c0 - NS * 30.0))
        say(f"  join screw {i}: driver line (Ø{P.CSK_HEAD_D['M2'] + 0.6:.1f}, 30 mm along -NS) vs the ears: "
            f"{sum(overlap(line, ear(k)) for k in MOUNT_SCREWS):.3f} mm3")
    # carrier
    hub = ax_cyl(HUB_R, T_JOINT, T_END) + FL * F.x_cyl(F.R_LUG_BASE, F.W1, 0, 0)
    cc = cord_cuts()[0]
    tc = {"pulley_slit": FL * F.x_cyl(PULLEY_RIM + 0.3, PULLEY_W + 0.6, 0, 0), "bell": bell_cut() & hub,
          "tendon_slot": tendon_slot() & hub, "cord_tunnel": (cc["tunnel"] - cc["opening"]) & hub, "knot": cc["knot"] & hub,
          "ring": ax_cyl(HUB_R + 6, T_JOINT + 0.5, T_END - 0.5) - ax_cyl(HUB_R, T_JOINT, T_END),
          "slot": FL * box(-F.SLOT_W / 2, F.SLOT_W / 2, -(F.R_TONGUE1 + F.SLOT_BACK), 14.0, -14.0, F.R_LUG_BASE + 1.0)}
    pegs = (peg_cut("carrier") + peg_cut("spigot")).solids()
    for i, sol in enumerate(sorted(pegs, key=lambda q: q.center().X)):
        tc[f"peg_{i}"] = sol
    wall_report("carrier", tc, [("cord_tunnel", "pulley_slit"), ("cord_tunnel", "tendon_slot"), ("cord_tunnel", "slot"),
                                ("knot", "pulley_slit"), ("peg_0", "ring"), ("peg_1", "ring"), ("peg_0", "bell"),
                                ("peg_1", "bell"), ("peg_0", "slot"), ("peg_1", "slot"), ("peg_0", "pulley_slit"),
                                ("peg_1", "pulley_slit"), ("peg_0", "tendon_slot"), ("peg_1", "cord_tunnel")])
    # spigot piece
    a = math.radians(HALL_PSI)
    mpos = Vector(MAGNET_R * math.cos(a), MAGNET_R * math.sin(a), T_HUB - 0.01)
    ts = {"bell": bell_cut(), "magnet": AX * (Pos(mpos) * Cylinder(MAGNET_D / 2 + 0.05, MAGNET_L + 0.06,
                                                                   align=(Align.CENTER, Align.CENTER, Align.MIN))),
          "peg_0": tc["peg_0"], "peg_1": tc["peg_1"], "notch_0": notch_cut(NOTCH_A[0]), "notch_1": notch_cut(NOTCH_A[1])}
    wall_report("spigot", ts, [("magnet", "bell"), ("peg_0", "bell"), ("peg_1", "bell"), ("notch_0", "bell"), ("notch_1", "bell")])
    # proximal
    tp = F.proximal_tools(L_PROX)
    tp.update(proximal_cord_tools())
    tp["ip_screw"] = ip_screw_cut()
    tp["pulley_slot"] = F.x_cyl(PULLEY_SLOT_R, PULLEY_SLOT_W, 0, 0)
    keep = Pos(0, 0, F.Z_TOP - 50) * Box(100, 200, 100)              # inside the link (cuts run on above the back)
    for k in list(tp):
        tp[k] = tp[k] & keep
    say("  proximal: the IP rest-stop screw needs >= 1.2 to the IP lane, channel and liners (brief 2c):")
    wall_report("proximal", tp, [("ip_screw", "ip_lane"), ("ip_screw", "channel"), ("ip_screw", "liner_pip")], need=1.2)
    wall_report("proximal", tp, [("ip_screw", "pip_pin"), ("ip_screw", "ip_clamp"), ("mcp_clamp", "pulley_slot"),
                                 ("mcp_clamp", "ip_clamp"), ("mcp_clamp", "channel"), ("ip_clamp", "pip_slot")])


def stress_checks():
    say("8. Stress (peak at TENDON_PULL_PEAK; holding ~0.25 x; sustained limit "
        f"{P.SUSTAINED_STRESS_MAX} MPa):")
    T_ = P.TENDON_PULL_PEAK
    cheek = (F.TONGUE_W - PULLEY_SLOT_W) / 2
    s = T_ / (P.PIN_D * 2 * cheek)
    say(f"  proximal cheeks on the MCP pin (2 x {cheek:.2f} mm): {s:.2f} MPa peak, {0.25 * s:.2f} holding")
    wrap = math.radians(TRT.thumb_knuckle("opposed", 0.0)["sector_wrap"])
    Fp = 2 * T_ * math.sin(wrap / 2)
    s = Fp / (P.PIN_D * PULLEY_W)
    say(f"  pulley bore (load 2T sin(wrap/2) = {Fp:.0f} N at 111 deg wrap): {s:.1f} MPa peak, {0.25 * s:.1f} holding -> "
        f"{'over 5 MPa at the peak: print the pulley in PC' if s > P.SUSTAINED_STRESS_MAX else 'ok'}")
    s = (Fp + T_) / (P.PIN_D * 2 * P.KNUCKLE_LUG_T)
    say(f"  carrier lugs (pulley load + joint load ~ {Fp + T_:.0f} N on 2 x {P.KNUCKLE_LUG_T}): {s:.2f} MPa peak")
    arc = math.radians(COLLAR_A[1] - COLLAR_A[0])
    F22 = P.THUMB_PLUNGER["force"][1]
    cone_area = arc * (COLLAR_R + SPIGOT_R) / 2 * (COLLAR_R - SPIGOT_R) * math.sqrt(2)
    root = arc * SPIGOT_R * (COLLAR_CYL + COLLAR_R - SPIGOT_R)
    say(f"  collar against the plunger's {F22:.0f} N: cone contact {F22 / cone_area:.2f} MPa over {cone_area:.0f} mm2; root shear "
        f"{F22 / root:.2f} MPa; spigot in tension across its layers {F22 / (math.pi * (SPIGOT_R ** 2 - BORE_R ** 2)):.2f} MPa")
    M = 5.0 * 55.0
    Z = math.pi * ((2 * SPIGOT_R) ** 4 - (2 * BORE_R) ** 4) / (32 * 2 * SPIGOT_R)
    say(f"  spigot bending, 5 N at the tip on a 55 mm lever ({M:.0f} N*mm), all in the spigot: {M / Z:.1f} MPa (across its layers; "
        f"limit for a short peak ~{0.4 * 45:.0f} MPa = Z_STRENGTH_FACTOR x ~45). The hub face on the module face carries part of it")
    Fi = 2 * T_ * math.sin(math.radians(TRT.thumb_route()["idler1_wrap"]) / 2)
    L_side = IDLER_AXLE[1] - P.BEARING_683["B"] / 2 - 0.3
    say(f"  idler 1 axle, held mainly in half A ({Fi:.0f} N on {L_side:.1f} mm of Ø3; half B only caps its short end): "
        f"{Fi / (P.PIN_D * L_side):.2f} MPa")
    say(f"  stop tab ({TAB_W} x {T_HUB - T_TAB:.2f} mm face at r {STOP_SCREW_R}): 100 N*mm about the axis -> "
        f"{100 / STOP_SCREW_R / (TAB_W * (T_HUB - T_TAB)):.1f} MPa; the burst key grip could reach ~380 N*mm (8.5 N x 45 mm, "
        f"upper bound) -> {380 / STOP_SCREW_R / (TAB_W * (T_HUB - T_TAB)):.1f} MPa (short peak)")
    say("  module mount (2 x M3 through the ears into frame inserts): stresses in cad/palm_frame_v1 (frame_report.txt)")


def masses(T):
    say("12. Mass (CAD volume x density x infill, E):")
    rows = [("thenar_module_a", T.half_a, "PETG", 0.8), ("thenar_module_b", T.half_b, "PETG", 0.8),
            ("carrier", T.carrier, "PETG", 0.8), ("carrier_spigot", T.spigot, "PETG", 1.0), ("thumb_pulley", T.pulley_f, "PC", 1.0),
            ("thumb_proximal", T.prox_f, "PETG", 0.75), ("thumb_distal", T.dist_f, "PETG", 0.75)]
    tot = 0.0
    for nm, shp, mat, fill in rows:
        m = shp.volume / 1000 * P.DENSITY[mat] * fill
        tot += m
        say(f"  {nm:16s} {shp.volume / 1000:5.2f} cm3 {mat:4s} x {fill:.2f} -> {m:4.1f} g")
    say(f"  printed thumb total {tot:.1f} g (study 12: ~17 g for links + carrier + module)")
    return tot


# ================================================================== exports
def print_poses(T):
    """Every part in its print pose (+Z up, on z = 0)."""
    def drop(s):
        bb = s.bounding_box()
        return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * s
    pl_a = Plane(origin=P0, x_dir=U, z_dir=NS)
    pl_b = Plane(origin=P0, x_dir=U, z_dir=-NS)
    pj = P0 + U * T_JOINT
    pl_c = Plane(origin=pj, x_dir=ld(AX, (1, 0, 0)), z_dir=U)
    pl_s = Plane(origin=pj, x_dir=ld(AX, (1, 0, 0)), z_dir=-U)
    return {"thenar_module_a": drop(pl_a.to_local_coords(T.half_a)), "thenar_module_b": drop(pl_b.to_local_coords(T.half_b)),
            "carrier": drop(pl_c.to_local_coords(T.carrier)), "carrier_spigot": drop(pl_s.to_local_coords(T.spigot)),
            "thumb_pulley": drop(Rot(0, 90, 0) * T.pulley_f), "thumb_proximal": F.print_pose(T.prox_f),
            "thumb_distal": F.print_pose(T.dist_f)}


def exports(T, out, palm=None):
    hand = {"thenar_module_a": T.half_a, "thenar_module_b": T.half_b}
    hand.update({k: v for k, v in T.at(0.0).items() if k in ("carrier", "spigot", "pulley", "proximal", "distal")})
    names = {"spigot": "carrier_spigot", "pulley": "thumb_pulley", "proximal": "thumb_proximal", "distal": "thumb_distal"}
    for k, shp in hand.items():
        export_step(shp, os.path.join(out, f"{names.get(k, k)}.step"))
    for k, shp in print_poses(T).items():
        export_stl(shp, os.path.join(out, f"{k}_print.stl"))
        export_step(shp, os.path.join(out, f"{k}_print.step"))
    for nm, dphi, c, d in (("open_opposed", 0.0, 0.0, 0.0), ("pinch", 0.0, *TR.POSES["pinch"]["thumb"]),
                           ("key_lateral", SWING, *TR.POSES["key"]["thumb"])):
        parts = [T.half_a, T.half_b] + list(T.at(dphi, c, d).values())
        export_step(Compound(parts), os.path.join(out, f"assembly_{nm}.step"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    say("thumb_v1 - the real thumb base and thumb (Phase 3). Hand frame D-024; values from params/.")
    T = Thumb()
    check_validity(T)
    exports(T, out)
    say(f"  (exports written, {time.time() - t0:.0f} s)")
    quick = "--quick" in sys.argv
    if not quick:
        motion_checks(T)
    say("  (the thumb against the palm frame and the index block, and the grip poses: cad/palm_frame_v1)")
    stop_checks(T)
    tendon_checks(T)
    cord_checks(T)
    wall_checks(T)
    stress_checks()
    masses(T)
    say(f"done in {time.time() - t0:.0f} s")
    with open(os.path.join(out, "thumb_report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
