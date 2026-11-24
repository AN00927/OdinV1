"""Finger v2: the finger to print from now on. finger_v1's links with one return cord per joint.

PROVISIONAL (Phase 3). The outer shape, pins, tendon path, PTFE liners, heels (hyperextension stops),
pad pocket, tip outline and edges are exactly finger_v1's, so study 04a and the palm checks still hold.
Only the return cords changed (D-033: the index must close MCP-first with the PIP lagging, which needs
a cord per joint with a tuned stiffness ratio, research/calcs/return_cords.py):
  * MCP lane: a CORD_W x CORD_DEPTH groove on the proximal's back, from over its tongue heel to the
    proximal clamp. The MCP cord runs from the knuckle block's M3 anchor to this clamp.
  * Proximal clamp: an M2 countersunk screw (P.CORD_SCREW) on the centreline, Y_CLAMP_PROX in front
    of the MCP pin. Its 90 deg head pinches the cord in a conical seat (the seat is also a 45 deg roof
    when the link prints on its back). The MCP cord ends here and the PIP cord starts here.
  * PIP lane: a CORD_W_PIP-wide groove (two strands side by side) from that clamp to the PIP fork
    slot, over the distal tongue's heel, along the distal's back to the distal clamp.
  * Distal clamp: M2 countersunk, Y_CLAMP_DIST past the PIP pin: the PIP cord's adjustable end.
  * finger_v1's distal cord through-hole, its palm-side knot counterbore and the sideways groove jog
    are gone. No test base: cad/knuckle_block_v1 is the base.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/finger_v2/finger_v2.py
Exports to cad/finger_v2/export/: STEP per link (finger frame), STL per link in its print pose, STEP
assemblies with knuckle_block_v1 at 0 / 45 / 90 deg. Prints the CAD checks (validity, the proof that
only the cord features changed, clamp walls, joint range against the block, stop angles).
Importing this module builds nothing; the checks run only as a script.

Frame (as finger_v1): MCP pin axis = X axis through the origin; finger points +Y; +Z = back of
the finger (dorsal); palm side = -Z.
"""

import math
import os
import sys

from build123d import (Align, Axis, Box, Compound, Cone, Cylinder, Line, Plane, Pos, Rot, Solid,
                       ThreePointArc, Vector, Wire, chamfer, export_step, export_stl, extrude, fillet,
                       make_face)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
import odin_params as P  # noqa: E402

# ------------------------------------------------------------------ unchanged from finger_v0
W1 = P.FINGER_W_BASE                       # proximal width 15.2
D1 = P.FINGER_D_BASE                       # proximal depth 15.2
W2 = D2 = P.FINGER_D_PIP                   # distal unit section at the PIP, 14.0
W3 = D3 = P.FINGER_D_TIP                   # tip section, 12.7
LUG = P.KNUCKLE_LUG_T                      # 4.0
GAP = P.LUG_SIDE_GAP                       # 0.2 per side
TONGUE_W = W1 - 2 * LUG - 2 * GAP          # 6.8
SLOT_W = TONGUE_W + 2 * GAP                # 7.2
PIN_RUN = P.PIN_D + P.CLEAR_PIN_RUNNING    # hole in a tongue (turns on the pin)
PIN_PRESS = P.PIN_D + P.CLEAR_PIN_PRESS    # hole in fork lugs (pin held)
CH = P.TENDON_D + P.TENDON_HOLE_EXTRA + 0.3   # tendon channel ≈ 1.4
LINER_D = P.PTFE_SMALL_OD + P.CLEAR_TUBE_PRESS  # counterbore for 1 × 2 mm PTFE liner stubs
LINER_L = 3.0
CORD_W, CORD_DEPTH = P.RETURN_CORD_D + 0.4, P.RETURN_CORD_D + 0.2   # open groove on the back

Z_MID1 = -P.MCP_PIN_DORSAL_OFFSET                     # -2.1
Z_TOP = Z_MID1 + D1 / 2                               # back face: +5.5
Z_BOT1 = Z_MID1 - D1 / 2                              # palm face at the MCP: -9.7
Z_PIP = Z_TOP - (D2 / 2 - P.PIP_PIN_DORSAL_OFFSET)    # -0.8 (backs flush)
Y_PIP = P.FINGER_L_PROX                               # 25.4
R_TONGUE1, R_TONGUE2 = 4.6, 4.5                       # tongue end radii (MCP, PIP)
R_LUG_BASE, R_LUG_PROX = 6.5, 6.0                     # fork-lug end radii (base/palm, proximal)
Z_TENDON_MCP = -P.R_MCP                               # -7.5
Z_TENDON_PIP = Z_PIP - P.R_PIP                        # -6.3
RELIEF_MCP_Y = -(D1 / 2 + P.MCP_PIN_DORSAL_OFFSET + 0.9)   # -10.6
RELIEF_Z_MCP = -(R_LUG_BASE - 0.1)                    # rule 10a: 0.1 mm above the lug circle

# ------------------------------------------------------------------ new in v1
SLOT_BACK = 1.0         # fork slot wall this far behind the tongue's round end (as v0)
HEEL_GAP = 0.15         # heel face this far in front of the slot wall when straight: stop ≈ 2° past straight
HEEL_CHAMFER = 1.5      # 45° chamfer on the heel's top back corner: it rises ≤ 1.3 mm above the back when bent
EDGE_R = 2.0            # palm-side long edges, rounded (top side when printing); 2.0 keeps the sensor
                        # pocket and the cord-knot counterbore on the flat palm face
EDGE_C = 1.0            # back-side long edges, 45° chamfer (bed side)
TIP_BEVEL_FROM = 10.0   # fingertip back stays flat this far past the DIP crease, then bevels down at 45°
TIP_END_R = P.FINGERTIP_END_R   # 4.5: pad face to end face, rounded in the side outline so thumb and
                                # index meet pad to pad, not corner first (params; 04a tip-shape check)

# ------------------------------------------------------------------ new in v2: one return cord per joint
CORD_W_PIP = 2 * max(P.RETURN_CORD_D_OPTIONS) + 0.4   # 2.8: PIP lane, two strands of the thickest cord side by side
Y_CLAMP_PROX = 12.5     # proximal clamp screw, MCP pin frame (free MCP cord 22 + 12.5 = 34.5, return_cords.py)
Y_CLAMP_DIST = 11.5     # distal clamp screw, PIP pin frame (free PIP cord 25.4 - 12.5 + 11.5 = 24.4)
CORD_SCREW_L = 6.0      # M2 x 6 countersunk (overall length, head included)
PILOT_BELOW_TIP = 1.0   # pilot this far below the screw tip when the head is fully seated
SEAT_BELOW_FLOOR = 0.5  # the conical seat starts this far below the groove floor (at the pilot radius)
SEAT_EXTRA_R = 0.1      # seat opens to the head radius + this, then runs straight up to the back face


# ------------------------------------------------------------------ helpers
def x_cyl(radius, length, y, z, x0=0.0):
    """Cylinder along X, centred at (x0, y, z)."""
    return Pos(x0, y, z) * Rot(0, 90, 0) * Cylinder(radius, length)


def rod(radius, p0, p1):
    """Solid cylinder between two points."""
    a, b = Vector(*p0), Vector(*p1)
    d = b - a
    return Solid.make_cylinder(radius, d.length, Plane(origin=a, z_dir=d.normalized()))


TD_CAP = 1.15           # teardrop holes: the 45° point is cut flat at 1.15 × radius from the axis (a short
                        # bridge of 0.53 × radius), so holes near a surface keep their wall


def _td_edges(r, sign):
    """Outline of a flat-topped teardrop hole (local 2D): circle r, 45° roof toward local y = sign·∞."""
    s, h = r / math.sqrt(2), TD_CAP * r
    w = r * math.sqrt(2) - h                       # half-width of the flat cap
    return [Line((-s, sign * s), (-w, sign * h)), Line((-w, sign * h), (w, sign * h)),
            Line((w, sign * h), (s, sign * s)), ThreePointArc((s, sign * s), (0, -sign * r), (-s, sign * s))]


def rod_td(r, p0, p1):
    """Teardrop hole between two points, for holes that run roughly along the finger (horizontal when
    printing): circle r with a 45° point toward -Z (up when the part prints on its back)."""
    a, b = Vector(*p0), Vector(*p1)
    d = (b - a).normalized()
    xd = Vector(1, 0, 0) if d.cross(Vector(1, 0, 0)).Z < 0 else Vector(-1, 0, 0)
    pl = Plane(origin=a, x_dir=xd, z_dir=d)          # local +y = d × x_dir, which points toward -Z
    return extrude(pl * make_face(Wire(_td_edges(r, +1))), amount=(b - a).length)


def yz_prism(edges, w, x0=0.0):
    """Prism along X (total width w, centred on x0) from a closed outline in the YZ plane, given as
    build123d edges with 2D points (y, z)."""
    face = Plane.YZ * make_face(Wire(edges))
    return Pos(x0, 0, 0) * extrude(face, amount=w / 2, both=True)


def poly_edges(pts):
    """Closed polyline through 2D points, as edges."""
    return [Line(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]


def x_teardrop(r, length, y, z, x0=0.0):
    """Hole along X: circle r with a 45° point toward -Z (up when the part prints on its back)."""
    return Pos(0, y, z) * yz_prism(_td_edges(r, -1), length, x0)


def y_teardrop(r, y0, y1, x, z):
    """Hole along Y from y0 to y1: circle r with a 45° point toward -Z."""
    prof = Plane.XZ * make_face(Wire(_td_edges(r, -1)))
    # Plane.XZ normal is -Y; extrude away from y = 0 then place
    lo, hi = sorted((y0, y1))
    solid = extrude(prof, amount=hi - lo)            # occupies y in [-(hi-lo), 0]
    return Pos(x, hi, z) * solid


def lug_end(r, z_back, w):
    """Fork-lug end about a pin at the origin: circle r round the front and palm side, and a 45°
    chamfer from the circle up to the back plane z_back (prints on its back without support). It
    overlaps the link body by 1 mm behind the pin (y < 0)."""
    t = r / math.sqrt(2)
    assert z_back > t, "back plane must be above the 45° tangent point"
    e = [Line((-1.0, z_back), (2 * t - z_back, z_back)),
         Line((2 * t - z_back, z_back), (t, t)),
         ThreePointArc((t, t), (r, 0), (0, -r)),
         Line((0, -r), (-1.0, -r)),
         Line((-1.0, -r), (-1.0, z_back))]
    end = yz_prism(e, w)
    # back edges chamfered like the link body's, so the two meet without a wedge
    return chamfer([k for k in end.edges().filter_by(Axis.Y) if k.center().Z > z_back - 0.01], EDGE_C)


def heel_y(r_tongue):
    """Back face of a tongue's heel (pin frame)."""
    return -(r_tongue + SLOT_BACK - HEEL_GAP)


def tongue(r, y_end, z_back):
    """Joint tongue about a pin at the origin, as one outline: round palm-side end (radius r), back
    face flush with the link's back (z_back) all the way to a heel behind the pin. The heel's back
    face stops against the fork's slot wall just past straight (hyperextension stop)."""
    hy, c = heel_y(r), HEEL_CHAMFER
    k = r / math.sqrt(2)
    e = [Line((y_end, -r), (0, -r)),
         ThreePointArc((0, -r), (-k, -k), (-r, 0)),
         Line((-r, 0), (hy, 0)),
         Line((hy, 0), (hy, z_back - c)),
         Line((hy, z_back - c), (hy + c, z_back)),
         Line((hy + c, z_back), (y_end, z_back)),
         Line((y_end, z_back), (y_end, -r))]
    return yz_prism(e, TONGUE_W)


def heel_groove(r, z_back, w=CORD_W):
    """Where a return-cord groove (width w) crosses a heel, cut it down to the bottom of the heel
    chamfer, so no thin 45° wedge is left between the chamfer and the groove floor."""
    hy = heel_y(r)
    y0, y1, z0 = hy - 1.0, hy + HEEL_CHAMFER + 0.5, z_back - HEEL_CHAMFER
    return Pos(0, (y0 + y1) / 2, (z0 + z_back + 1) / 2) * Box(w, y1 - y0, z_back + 1 - z0)


def clamp_geometry(z_floor):
    """Heights of a cord clamp whose groove floor is at z_floor: an M2 countersunk screw (P.CORD_SCREW)
    on the link's centreline, driven in from the back. Returns a dict of radii and heights."""
    r_p = P.SCREW_PILOT[P.CORD_SCREW] / 2                # 0.8: self-tapping pilot
    r_h = P.CSK_HEAD_D[P.CORD_SCREW] / 2                 # 1.9: 90° head
    r_top = r_h + SEAT_EXTRA_R                           # 2.0: seat's top
    z_seat = z_floor - SEAT_BELOW_FLOOR                  # cone bottom, at the pilot radius
    z_cone_top = z_seat + (r_top - r_p)                  # 45°: the cone rises as fast as it widens
    z_head = z_seat + (r_h - r_p)                        # head top when fully seated (no cord under it)
    z_tip = z_head - CORD_SCREW_L
    z_pilot = z_tip - PILOT_BELOW_TIP                    # end of the pilot's straight part
    return dict(r_p=r_p, r_h=r_h, r_top=r_top, z_seat=z_seat, z_cone_top=z_cone_top, z_head=z_head,
                z_tip=z_tip, z_pilot=z_pilot, z_point=z_pilot - r_p)


def clamp_cut(y, z_floor, z_back):
    """Cord clamp cut at (0, y): 90° conical seat from the pilot radius 0.5 below the groove floor up to
    the head radius + 0.1, straight up through the back face, and the pilot below it ending in a 45°
    drill point. Printing on its back, the seat cone and the drill point are 45° roofs (no support)."""
    g = clamp_geometry(z_floor)
    a = (Align.CENTER, Align.CENTER, Align.MIN)
    e = 0.01                # each cone runs on 0.01 mm at exactly 45°, so it meets the next cut at the same
                            # radius (no sub-layer ledge where they join)
    h = g["z_cone_top"] - g["z_seat"]
    cut = Pos(0, y, g["z_seat"]) * Cone(g["r_p"], g["r_top"] + e, h + e, align=a)
    cut += Pos(0, y, g["z_cone_top"]) * Cylinder(g["r_top"], z_back + 1 - g["z_cone_top"], align=a)
    cut += Pos(0, y, g["z_pilot"]) * Cylinder(g["r_p"], g["z_seat"] - g["z_pilot"] + e, align=a)
    cut += Pos(0, y, g["z_point"]) * Cone(0.0, g["r_p"] + e, g["r_p"] + e, align=a)
    return cut


def fork_slot(r_tongue, length=30.0, height=60.0):
    """Fork slot (pin frame): from the slot wall forward, right through the part top to bottom."""
    y0 = -(r_tongue + SLOT_BACK)
    return Pos(0, y0 + length / 2, 0) * Box(SLOT_W, length, height)


def link_box(w, length, d, y0, zc):
    """Link body x ∈ ±w/2, y ∈ [y0, y0+length], z = zc ± d/2: palm-side long edges rounded, back-side
    long edges chamfered 45° (they sit on the bed)."""
    b = Pos(0, y0 + length / 2, zc) * Box(w, length, d)
    b = fillet(b.edges().filter_by(Axis.Y).sort_by(Axis.Z)[:2], EDGE_R)
    return chamfer(b.edges().filter_by(Axis.Y).sort_by(Axis.Z)[-2:], EDGE_C)


# ------------------------------------------------------------------ proximal link
def make_proximal(l_prox=None, y_clamp=None):
    """Proximal link. l_prox = MCP pin -> PIP pin (default FINGER_L_PROX; the thumb uses THUMB_L_PROX).
    y_clamp = cord clamp position (default Y_CLAMP_PROX)."""
    y_pip = P.FINGER_L_PROX if l_prox is None else l_prox
    y0 = R_LUG_BASE + 0.5                            # body starts clear of the base lugs (7.0)
    t = proximal_tools(l_prox)
    body = link_box(W1, y_pip - y0, D1, y0, Z_MID1)
    body += Pos(0, y_pip, Z_PIP) * lug_end(R_LUG_PROX, Z_TOP - Z_PIP, W1)
    body -= t["pip_slot"]
    body += tongue(R_TONGUE1, y0 + 2.0, Z_TOP)
    for k in ("mcp_pin", "pip_pin", "channel", "liner_mcp", "liner_pip", "relief"):
        body -= t[k]
    for tool in proximal_cord_tools(l_prox, y_clamp):
        body -= tool
    return body


def proximal_tools(l_prox=None):
    """The proximal's cuts other than the return cord (MCP pin frame), by name, exactly as finger_v1."""
    y_pip = P.FINGER_L_PROX if l_prox is None else l_prox
    relief_pip_y = y_pip - (D2 / 2 + P.PIP_PIN_DORSAL_OFFSET + 0.7)
    y0 = R_LUG_BASE + 0.5
    t = {"pip_slot": Pos(0, y_pip, Z_PIP) * fork_slot(R_TONGUE2),
         "mcp_pin": x_teardrop(PIN_RUN / 2, 40, 0, 0),               # MCP: turns on the pin
         "pip_pin": x_teardrop(PIN_PRESS / 2, 40, y_pip, Z_PIP)}     # PIP: pin held in the lugs
    # tendon channel along the palm side, with liner counterbores at both ends; the liner bores lie on
    # the channel's line, so the tendon runs dead straight
    y_exit = relief_pip_y
    a, b = (y0 - 1, Z_TENDON_MCP), (y_exit + 1, Z_TENDON_PIP)

    def on_line(y):
        return (0, y, a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]))
    t["channel"] = rod_td(CH / 2, on_line(a[0]), on_line(b[0]))
    t["liner_mcp"] = rod_td(LINER_D / 2, on_line(a[0]), on_line(y0 + LINER_L))
    t["liner_pip"] = rod_td(LINER_D / 2, on_line(y_exit - LINER_L), on_line(b[0]))
    # flexion relief under the PIP; ceiling 0.1 mm above the lug circle (rule 10a)
    z_cut = Z_PIP - (R_LUG_PROX - 0.1)
    t["relief"] = Pos(0, (relief_pip_y + y_pip + 8) / 2, (z_cut - 30) / 2) * Box(
        W1 + 1.0, y_pip + 8 - relief_pip_y, 30 + z_cut)
    return t


def proximal_cord_tools(l_prox=None, y_clamp=None):
    """The proximal's return-cord cuts (MCP pin frame): MCP lane from over the tongue heel to the clamp,
    the clamp, and the PIP lane from the clamp forward to the PIP fork slot."""
    y_pip = P.FINGER_L_PROX if l_prox is None else l_prox
    yc = Y_CLAMP_PROX if y_clamp is None else y_clamp
    g = clamp_geometry(Z_TOP - CORD_DEPTH)
    slot_wall = y_pip - (R_TONGUE2 + SLOT_BACK)
    assert slot_wall - (yc + g["r_top"]) >= P.MIN_WALL, f"proximal clamp at {yc} too close to the PIP fork slot"
    assert yc - g["r_top"] - PIN_RUN / 2 >= P.MIN_WALL, f"proximal clamp at {yc} too close to the MCP pin"
    y_a = heel_y(R_TONGUE1) - 1.0
    mcp_lane = Pos(0, (y_a + yc) / 2, Z_TOP) * Box(CORD_W, yc - y_a, 2 * CORD_DEPTH)
    pip_lane = Pos(0, (yc + y_pip) / 2, Z_TOP) * Box(CORD_W_PIP, y_pip - yc, 2 * CORD_DEPTH)
    return [mcp_lane, heel_groove(R_TONGUE1, Z_TOP), pip_lane, clamp_cut(yc, Z_TOP - CORD_DEPTH, Z_TOP)]


# ------------------------------------------------------------------ distal unit (PIP frame)
def tip_outline(l_mid, l_tip, dip):
    """Side outline of the fingertip as edges, PIP pin frame (y, z). Palm side and end as finger_v0 (a
    D3-thick tip turned `dip` palm-ward about the crease, its palm-end corner rounded TIP_END_R);
    back flat, then a 45° bevel to the end."""
    z_mid2 = -P.PIP_PIN_DORSAL_OFFSET
    z_top2 = z_mid2 + D2 / 2
    a = math.radians(dip)
    cy, cz = l_mid, z_mid2

    def turn(y, z):
        dy, dz = y - cy, z - cz
        return (cy + dy * math.cos(a) + dz * math.sin(a), cz - dy * math.sin(a) + dz * math.cos(a))

    z_palm = z_top2 - D3
    p0 = turn(l_mid, z_palm)                 # palm side at the crease
    p1 = turn(l_mid + l_tip, z_palm)         # palm-side end corner
    p2 = turn(l_mid + l_tip, z_top2)         # back end corner of finger_v0's tip
    slope = (p1[1] - p0[1]) / (p1[0] - p0[0])
    ys = min(p0[0], l_mid) - 1.0             # start 1 mm inside the middle section
    ps = (ys, p0[1] + slope * (ys - p0[0]))
    if dip <= 0:
        back, pb = [(ys, z_top2)], p2
    else:
        ya = l_mid + TIP_BEVEL_FROM
        ey, ez = p2[0] - p1[0], p2[1] - p1[1]
        s = (z_top2 - p1[1] - p1[0] + ya) / (ez + ey)    # bevel z = z_top2 - (y - ya) meets the end face
        assert 0.0 < s < 1.0, "bevel must meet the tip's end face"
        back, pb = [(ys, z_top2), (ya, z_top2)], (p1[0] + s * ey, p1[1] + s * ez)
    # round the square palm-end corner p1: tangent points along the end face and the pad face
    r = TIP_END_R

    def unit(v):
        n = math.hypot(*v)
        return (v[0] / n, v[1] / n)
    u_end, u_pad = unit((pb[0] - p1[0], pb[1] - p1[1])), unit((ps[0] - p1[0], ps[1] - p1[1]))
    t_end = (p1[0] + r * u_end[0], p1[1] + r * u_end[1])
    t_pad = (p1[0] + r * u_pad[0], p1[1] + r * u_pad[1])
    c = (p1[0] + r * (u_end[0] + u_pad[0]), p1[1] + r * (u_end[1] + u_pad[1]))      # 90° corner
    k = unit((p1[0] - c[0], p1[1] - c[1]))
    mid = (c[0] + r * k[0], c[1] + r * k[1])
    pts = back + [pb]
    edges = [Line(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    return edges + [Line(pb, t_end), ThreePointArc(t_end, mid, t_pad), Line(t_pad, ps), Line(ps, pts[0])]


def pad_point(l_mid=None, l_tip=None, dip=None, back=8.0):
    """Centre of the fingertip pad (sensor pocket) and its outward facing direction, PIP pin frame."""
    l_mid = P.FINGER_L_MID if l_mid is None else l_mid
    l_tip = P.FINGER_L_TIP if l_tip is None else l_tip
    dip = P.FINGER_DIP_FIXED if dip is None else dip
    z_mid2 = -P.PIP_PIN_DORSAL_OFFSET
    z_top2 = z_mid2 + D2 / 2
    s = math.radians(dip)
    along = l_tip - back
    palm_off = (z_top2 - D3) - z_mid2
    y = l_mid + along * math.cos(s) + palm_off * math.sin(s)
    z = z_mid2 - along * math.sin(s) + palm_off * math.cos(s)
    return (y, z), (-math.sin(s), -math.cos(s))


def make_distal(l_mid=None, l_tip=None, dip=None, y_clamp=None):
    """Distal unit. l_mid = PIP pin -> DIP crease, l_tip = crease -> tip end, dip = fixed tip curl (deg).
    Defaults: FINGER_L_MID, FINGER_L_TIP, FINGER_DIP_FIXED. The thumb uses a straight unit (dip 0).
    y_clamp = cord clamp position (default Y_CLAMP_DIST; a short l_mid needs it further back)."""
    l_mid = P.FINGER_L_MID if l_mid is None else l_mid
    l_tip = P.FINGER_L_TIP if l_tip is None else l_tip
    dip = P.FINGER_DIP_FIXED if dip is None else dip
    y0 = R_LUG_PROX + 0.5                             # body starts clear of the proximal lugs (6.5)
    z_mid2 = -P.PIP_PIN_DORSAL_OFFSET                 # -0.7
    z_top2 = z_mid2 + D2 / 2                          # +6.3
    mid = link_box(W2, l_mid - y0, D2, y0, z_mid2)
    tip = yz_prism(tip_outline(l_mid, l_tip, dip), W3)
    # round the tip's palm-side and end edges (top / near-vertical when printing); back edges stay sharp
    # back and bevel edges: 45° chamfer like the middle section (bed side); palm and end edges rounded
    def is_backish(e):
        t = e.tangent_at(0.5)
        flat = e.center().Z > z_top2 - 0.01
        bev = abs(abs(t.Y) - abs(t.Z)) < 0.01 and e.center().Z > z_mid2 - 1.0
        return flat or bev
    side = tip.edges().filter_by(Axis.X, reverse=True)
    try:
        tip = chamfer([e for e in side if is_backish(e)], EDGE_C)
        side = tip.edges().filter_by(Axis.X, reverse=True)
        tip = fillet([e for e in side if not is_backish(e) and e.center().Y > l_mid - 0.5
                      and e.center().Z < z_top2 - EDGE_C - 0.01 and not (abs(e.tangent_at(0.5).Y) > 0.99
                      and e.center().Z > z_top2 - EDGE_C - 0.5)], EDGE_R)
    except Exception as exc:          # keep going with sharp edges rather than fail the export
        print("  note: tip edge treatment skipped:", exc)
    body = mid + tip
    body += tongue(R_TONGUE2, y0 + 2.0, z_top2)
    for tool in distal_tools(l_mid, l_tip, dip).values():
        body -= tool
    for tool in distal_cord_tools(l_mid, y_clamp):
        body -= tool
    return body


def distal_tools(l_mid=None, l_tip=None, dip=None):
    """The distal's cuts other than the return cord (PIP pin frame), by name, exactly as finger_v1."""
    l_mid = P.FINGER_L_MID if l_mid is None else l_mid
    l_tip = P.FINGER_L_TIP if l_tip is None else l_tip
    dip = P.FINGER_DIP_FIXED if dip is None else dip
    y0 = R_LUG_PROX + 0.5
    z_top2 = -P.PIP_PIN_DORSAL_OFFSET + D2 / 2
    a = (Align.CENTER, Align.CENTER, Align.MIN)
    t = {"pip_pin": x_teardrop(PIN_RUN / 2, 40, 0, 0)}                  # PIP: turns on the pin
    # tendon: enters under the tongue, runs along the palm side, anchors near the DIP
    z_t = -P.R_PIP
    y_anchor = l_mid - 4.0
    t["channel"] = rod_td(CH / 2, (0, y0 - 1, z_t), (0, y_anchor, z_t))
    # liner bore starts at the body: 1 mm further out it would nick the tongue's underside by 0.025 mm
    t["liner"] = rod_td(LINER_D / 2, (0, y0, z_t), (0, y0 + LINER_L, z_t))
    t["anchor_hole"] = rod(CH / 2, (0, y_anchor, z_t), (0, y_anchor, z_top2 + 1))       # up to the back
    # knot pocket (glue): 45° cone from Ø4.2 at the back face, so it prints without a flat ceiling
    t["knot_pocket"] = Pos(0, y_anchor, z_top2 - 1.5) * Cone(0.6, 2.6, 2.0, align=a)
    t["channel_end"] = Pos(0, y_anchor, z_t - CH / 2) * Cone(0.0, CH / 2, CH / 2, align=a)
    # fingertip pad pocket on the palm face of the tip, 8 mm from the end
    (py, pz), _ = pad_point(l_mid, l_tip, dip)
    t["pad_pocket"] = Pos(0, py, pz) * Rot(-dip, 0, 0) * Cylinder(P.FSR_POCKET_D / 2, 2 * P.FSR_POCKET_DEPTH)
    return t


KNOT_R_BACK = 0.6 + (2.6 - 0.6) * 1.5 / 2.0        # 2.1: the tendon knot pocket's radius at the back face


def distal_cord_tools(l_mid=None, y_clamp=None):
    """The distal's return-cord cuts (PIP pin frame): the PIP lane (CORD_W_PIP wide) from over the
    tongue heel to the clamp, and the clamp. A short l_mid (the thumb) fails here, not silently: pass a
    y_clamp further back."""
    l_mid = P.FINGER_L_MID if l_mid is None else l_mid
    yc = Y_CLAMP_DIST if y_clamp is None else y_clamp
    z_top2 = -P.PIP_PIN_DORSAL_OFFSET + D2 / 2
    g = clamp_geometry(z_top2 - CORD_DEPTH)
    y_anchor = l_mid - 4.0                               # the tendon's knot pocket (make_distal)
    assert (y_anchor - KNOT_R_BACK) - (yc + g["r_top"]) >= P.MIN_WALL, (
        f"l_mid {l_mid}: distal clamp at {yc} too close to the tendon knot pocket; "
        f"use y_clamp <= {y_anchor - KNOT_R_BACK - P.MIN_WALL - g['r_top']:.2f}")
    assert yc - g["r_top"] - PIN_RUN / 2 >= P.MIN_WALL, f"distal clamp at {yc} too close to the PIP pin"
    ya = heel_y(R_TONGUE2) - 1.0
    lane = Pos(0, (ya + yc) / 2, z_top2) * Box(CORD_W_PIP, yc - ya, 2 * CORD_DEPTH)
    return [lane, heel_groove(R_TONGUE2, z_top2, CORD_W_PIP), clamp_cut(yc, z_top2 - CORD_DEPTH, z_top2)]


# ------------------------------------------------------------------ assembly, checks, export
def pose(proximal, distal, a_mcp, a_pip, y_pip=None):
    """Place the links with the MCP flexed a_mcp° and the PIP a_pip° (palm-ward; negative =
    hyperextension). y_pip = the proximal link's pin spacing (default FINGER_L_PROX)."""
    y_pip = Y_PIP if y_pip is None else y_pip
    prox = Rot(-a_mcp, 0, 0) * proximal
    dist = Rot(-a_mcp, 0, 0) * Pos(0, y_pip, Z_PIP) * Rot(-a_pip, 0, 0) * distal
    return prox, dist


def print_pose(part):
    """Every link prints on its back (dorsal face on the bed): rotate and drop onto z = 0."""
    part = Rot(180, 0, 0) * part
    bb = part.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part


def overlap(a, b):
    v = (a & b).volume
    return v if v > 1e-6 else 0.0


def check_motion(block, proximal, distal, step=10):
    """Clash volumes over the joint range against the knuckle block, and the hyperextension stop
    angle at each joint. Returns the worst clash (mm³, pose)."""
    worst = (0.0, None)
    for a in range(0, 91, step):
        for b in range(0, 91, step):
            pr, di = pose(proximal, distal, a, b)
            v = overlap(block, pr) + overlap(pr, di) + overlap(block, di)
            if v > worst[0]:
                worst = (v, (a, b))
    print(f"  flexion 0-90° ({step}° grid, both joints) with the knuckle block: worst clash "
          f"{worst[0]:.3f} mm³ at {worst[1]}")
    for name, fn in (("MCP", lambda h: overlap(block, pose(proximal, distal, -h, 0)[0])),
                     ("PIP", lambda h: overlap(*pose(proximal, distal, 0, -h)))):
        hits = [h for h in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0) if fn(h) > 0]
        print(f"  {name} hyperextension stop: first contact at {hits[0] if hits else '>4'}° past straight")
    for a in (90, 95, 100):
        pr, di = pose(proximal, distal, a, a)
        print(f"  both joints {a}°: block/prox {overlap(block, pr):.2f}, prox/dist {overlap(pr, di):.2f}, "
              f"block/dist {overlap(block, di):.2f} mm³")
    return worst


def _v1_cord_tools():
    """finger_v1's return-cord cuts (copied from cad/finger_v1 for the proof below): one groove along
    each link's back, the distal's sideways jog, through-hole and palm-side knot counterbore."""
    y_a = heel_y(R_TONGUE1) - 1.0
    prox = [Pos(0, (y_a + Y_PIP) / 2, Z_TOP) * Box(CORD_W, Y_PIP - y_a, 2 * CORD_DEPTH),
            heel_groove(R_TONGUE1, Z_TOP)]
    z_mid2 = -P.PIP_PIN_DORSAL_OFFSET
    z_top2, z_palm2 = z_mid2 + D2 / 2, z_mid2 - D2 / 2
    yc, xc, ya = P.FINGER_L_MID - 9.0, 3.5, heel_y(R_TONGUE2) - 1.0
    dist = [Pos(0, (ya + yc) / 2, z_top2) * Box(CORD_W, yc - ya, 2 * CORD_DEPTH), heel_groove(R_TONGUE2, z_top2),
            Pos((xc - CORD_W / 2) / 2, yc, z_top2) * Box(xc + CORD_W / 2, CORD_W, 2 * CORD_DEPTH),
            rod(1.6 / 2, (xc, yc, z_top2 + 1), (xc, yc, z_palm2 - 1)),
            Pos(xc, yc, z_palm2) * Cylinder(1.35, 4.0)]
    return prox, dist


def check_same_as_v1(proximal, distal):
    """Prove that only the cord features differ from finger_v1: everything in (v1 XOR v2) lies inside
    v1's or v2's cord cuts."""
    sys.path.insert(0, os.path.join(_repo, "cad", "finger_v1"))
    import finger_v1 as F1
    t1p, t1d = _v1_cord_tools()
    rows = (("proximal", F1.make_proximal(), proximal, t1p + proximal_cord_tools()),
            ("distal", F1.make_distal(), distal, t1d + distal_cord_tools()))
    for name, v1, v2, tools in rows:
        rest = []
        for d in (v1 - v2, v2 - v1):
            for t in tools:
                if d.volume < 1e-9:
                    break
                d = d - t
            rest.append(d.volume if d.volume > 1e-9 else 0.0)
        print(f"  {name}: v1 {v1.volume:8.2f} mm³, v2 {v2.volume:8.2f} mm³ (diff {v2.volume - v1.volume:+.2f}); "
              f"left outside the cord cuts: v1-only {rest[0]:.4f}, v2-only {rest[1]:.4f} mm³")
    print(f"  pad_point v1 {F1.pad_point()}, v2 {pad_point()}: {'same' if F1.pad_point() == pad_point() else 'DIFFERENT'}")


def check_walls():
    """Smallest wall between each clamp (pilot + seat + drill point) and the link's other features."""
    def report(link, clamp, lanes, tools, z_back):
        # measure inside the link only: the cuts run on above the back face, where there is no wall
        keep = Pos(0, 0, z_back - 50) * Box(100, 200, 100)
        clamp, lanes = clamp & keep, [l & keep for l in lanes]
        tools = {k: t & keep for k, t in tools.items()}
        rows = sorted((clamp.distance_to(t), "clamp", k) for k, t in tools.items())
        rows += sorted((min(l.distance_to(t) for l in lanes), "lanes", k) for k, t in tools.items()
                       if k not in ("pip_slot",))
        for d, what, k in rows:
            flag = "" if d >= P.MIN_WALL - 1e-6 else "   < MIN_WALL"
            print(f"  {link:8s} {what} to {k:12s} {d:5.2f} mm{flag}")
    tp = proximal_cord_tools()
    report("proximal", tp[3], tp[:3], proximal_tools(), Z_TOP)
    td = distal_cord_tools()
    report("distal", td[2], td[:2], distal_tools(), -P.PIP_PIN_DORSAL_OFFSET + D2 / 2)
    for link, zf in (("proximal", Z_TOP - CORD_DEPTH), ("distal", -P.PIP_PIN_DORSAL_OFFSET + D2 / 2 - CORD_DEPTH)):
        g = clamp_geometry(zf)
        print(f"  {link} clamp: groove floor {zf:.2f}, seat cone {g['z_seat']:.2f} (Ø{2 * g['r_p']:.1f}) to "
              f"{g['z_cone_top']:.2f} (Ø{2 * g['r_top']:.1f}), head top seated {g['z_head']:.2f}, M2 x "
              f"{CORD_SCREW_L:.0f} tip {g['z_tip']:.2f}, pilot to {g['z_pilot']:.2f} + point to {g['z_point']:.2f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, os.path.join(_repo, "cad", "knuckle_block_v1"))
    import knuckle_block_v1 as KB
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    proximal, distal = make_proximal(), make_distal()
    block = KB.make_block()
    rho = P.DENSITY[P.MATERIAL["links"]]
    for name, shape in (("proximal", proximal), ("distal", distal)):
        bb = shape.bounding_box().size
        print(f"{name:9s} volume {shape.volume / 1000:6.3f} cm3 ({shape.volume / 1000 * rho:4.1f} g solid "
              f"{P.MATERIAL['links']}), valid {shape.is_valid}, solids {len(shape.solids())}, "
              f"bbox {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f}")
        export_step(shape, os.path.join(out, f"{name}.step"))
        export_stl(print_pose(shape), os.path.join(out, f"{name}_print.stl"))
    (py, pz), n = pad_point()
    print(f"pad centre (PIP frame) y {py:.2f}, z {pz:.2f}; facing ({n[0]:.3f}, {n[1]:.3f})")
    print("Only the cord features differ from finger_v1:")
    check_same_as_v1(proximal, distal)
    print("Walls round the cord clamps and lanes (MIN_WALL %.1f):" % P.MIN_WALL)
    check_walls()
    l_mcp = Y_CLAMP_PROX - KB.Y_ANCHOR
    l_pip = (Y_PIP - Y_CLAMP_PROX) + Y_CLAMP_DIST
    print(f"Free cord lengths, finger straight, clamp to clamp: MCP {l_mcp:.1f} mm (block M3 at y {KB.Y_ANCHOR} "
          f"-> proximal M2 at {Y_CLAMP_PROX}), PIP {l_pip:.1f} mm (proximal M2 -> distal M2 {Y_CLAMP_DIST} past the PIP)")
    g = clamp_geometry(-P.PIP_PIN_DORSAL_OFFSET + D2 / 2 - CORD_DEPTH)
    y_hi = (18.0 - 4.0 - KNOT_R_BACK) - P.MIN_WALL - g["r_top"]
    print(f"Thumb distal (l_mid 18, thumb_rig_v0): the clamp must sit at y_clamp {P.MIN_WALL + g['r_top'] + PIN_RUN / 2:.2f}"
          f" - {y_hi:.2f}")
    if "--no-check" not in sys.argv:
        print("Joint range:")
        check_motion(block, proximal, distal)
    for a in (0, 45, 90):
        pr, di = pose(proximal, distal, a, a)
        export_step(Compound([block, pr, di]), os.path.join(out, f"assembly_{a}deg.step"))
    print("exported to", out)
