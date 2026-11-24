"""Finger v1: the test finger redesigned to print with NO supports (design rule 18).

PROVISIONAL (Phase 2). Same working geometry as finger_v0 (pin positions, tendon path, moment arms,
pad position and facing, link lengths), so finger_v0's hand-pull results carry over and study 04a can
use either. What changed, all for support-free printing with each part lying on its back:
  * Hyperextension stop: a "heel" on the back of each tongue, behind the pin, stops against the
    fork's slot wall just past straight. finger_v0 used a bar across the fork slot instead, which
    forced the tongue to hang below the back plane.
  * Tongues are flush with the link's back, so they sit on the bed.
  * Fork-lug ends: circle about the pin with a 45° chamfer up to the back plane.
  * Pin holes are teardrops (45° point toward the palm side, which is "up" when printing).
  * Fingertip: back flat, then a 45° nail bevel; the palm side keeps finger_v0's 20° curl, so the
    pad sits exactly where it did.
  * Back-side long edges chamfered instead of rounded (they sit on the bed).
  * Test base: same idea, plus full-depth clamp wings; mount it with the finger palm-UP.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/finger_v1/finger_v1.py
Exports to cad/finger_v1/export/: STEP per part (finger frame), STL per part in print orientation,
STEP assemblies at 0 / 45 / 90 deg. Prints the CAD checks (validity, joint range, stop angle).

Frame (as finger_v0): MCP pin axis = X axis through the origin; finger points +Y; +Z = back of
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
BASE_L = 40.0           # test base: length behind the MCP pin
FOOT_W, FOOT_L = 44.0, 16.0   # test base: clamp wings at the back end
FOOT_EXTRA = 3.0        # wings reach this far below the finger's palm face: wall under the 4 mm sheath socket
CORD_HOLE_D = 1.6       # return-cord through-hole: wider than the 1.4 groove, so no knife-edge lips where they meet
CORD_XC = 3.5           # ... beside the tendon channel (2.0 mm wall, rule 10)
CORD_KNOT_R = 1.35      # its knot counterbore on the palm face (stays on the flat)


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


def heel_groove(r, z_back):
    """Where the return-cord groove crosses a heel, cut it down to the bottom of the heel chamfer, so
    no thin 45° wedge is left between the chamfer and the groove floor."""
    hy = heel_y(r)
    y0, y1, z0 = hy - 1.0, hy + HEEL_CHAMFER + 0.5, z_back - HEEL_CHAMFER
    return Pos(0, (y0 + y1) / 2, (z0 + z_back + 1) / 2) * Box(CORD_W, y1 - y0, z_back + 1 - z0)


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
def make_proximal(l_prox=None):
    """Proximal link. l_prox = MCP pin -> PIP pin (default FINGER_L_PROX; the thumb uses THUMB_L_PROX)."""
    y_pip = P.FINGER_L_PROX if l_prox is None else l_prox
    relief_pip_y = y_pip - (D2 / 2 + P.PIP_PIN_DORSAL_OFFSET + 0.7)
    y0 = R_LUG_BASE + 0.5                            # body starts clear of the base lugs (7.0)
    body = link_box(W1, y_pip - y0, D1, y0, Z_MID1)
    body += Pos(0, y_pip, Z_PIP) * lug_end(R_LUG_PROX, Z_TOP - Z_PIP, W1)
    body -= Pos(0, y_pip, Z_PIP) * fork_slot(R_TONGUE2)
    body += tongue(R_TONGUE1, y0 + 2.0, Z_TOP)
    body -= x_teardrop(PIN_RUN / 2, 40, 0, 0)                # MCP: turns on the pin
    body -= x_teardrop(PIN_PRESS / 2, 40, y_pip, Z_PIP)      # PIP: pin held in the lugs
    # tendon channel along the palm side, with liner counterbores at both ends. Mouths where v0 has
    # them; v1 tilts the liner bores onto the channel's line, so the tendon runs dead straight
    # (v0's level liners kinked it 6° at each end and left a 0.08 mm sliver)
    y_exit = relief_pip_y
    a, b = (y0 - 1, Z_TENDON_MCP), (y_exit + 1, Z_TENDON_PIP)

    def on_line(y):
        return (0, y, a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]))
    body -= rod_td(CH / 2, on_line(a[0]), on_line(b[0]))
    body -= rod_td(LINER_D / 2, on_line(a[0]), on_line(y0 + LINER_L))
    body -= rod_td(LINER_D / 2, on_line(y_exit - LINER_L), on_line(b[0]))
    # flexion relief under the PIP; ceiling 0.1 mm above the lug circle (rule 10a)
    z_cut = Z_PIP - (R_LUG_PROX - 0.1)
    body -= Pos(0, (relief_pip_y + y_pip + 8) / 2, (z_cut - 30) / 2) * Box(
        W1 + 1.0, y_pip + 8 - relief_pip_y, 30 + z_cut)
    # return-cord groove along the back, over the heel to the PIP slot
    y_a = heel_y(R_TONGUE1) - 1.0
    body -= Pos(0, (y_a + y_pip) / 2, Z_TOP) * Box(CORD_W, y_pip - y_a, 2 * CORD_DEPTH)
    body -= heel_groove(R_TONGUE1, Z_TOP)
    return body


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


def make_distal(l_mid=None, l_tip=None, dip=None):
    """Distal unit. l_mid = PIP pin -> DIP crease, l_tip = crease -> tip end, dip = fixed tip curl (deg).
    Defaults: FINGER_L_MID, FINGER_L_TIP, FINGER_DIP_FIXED. The thumb uses a straight unit (dip 0)."""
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
    body -= x_teardrop(PIN_RUN / 2, 40, 0, 0)               # PIP: turns on the pin
    # tendon: enters under the tongue, runs along the palm side, anchors near the DIP (as v0)
    z_t = -P.R_PIP
    y_anchor = l_mid - 4.0
    body -= rod_td(CH / 2, (0, y0 - 1, z_t), (0, y_anchor, z_t))
    # liner bore starts at the body: 1 mm further out it would nick the tongue's underside by 0.025 mm
    body -= rod_td(LINER_D / 2, (0, y0, z_t), (0, y0 + LINER_L, z_t))
    body -= rod(CH / 2, (0, y_anchor, z_t), (0, y_anchor, z_top2 + 1))       # up to the back
    # knot pocket (glue): 45° cone from Ø4.4 at the back face, so it prints without a flat ceiling
    body -= Pos(0, y_anchor, z_top2 - 1.5) * Cone(0.6, 2.6, 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= Pos(0, y_anchor, z_t - CH / 2) * Cone(0.0, CH / 2, CH / 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # return-cord groove on the back (now also over the tongue and heel), jogging sideways to a
    # through-hole beside the tendon channel; the knot sits in a counterbore on the palm face (as v0)
    yc, xc = l_mid - 9.0, CORD_XC
    # keep ≥ 0.8 mm (2 perimeters) round the cord hole's knot counterbore and between the groove's
    # sideways jog and the tendon knot pocket (Ø4.4 at the back); a short l_mid fails here, not silently
    assert yc - CORD_KNOT_R >= y0 + 0.8, f"l_mid {l_mid} too short for the cord hole"
    assert (y_anchor - 2.2) - (yc + CORD_W / 2) >= 0.8, f"l_mid {l_mid}: cord jog too close to the knot pocket"
    ya = heel_y(R_TONGUE2) - 1.0
    body -= Pos(0, (ya + yc) / 2, z_top2) * Box(CORD_W, yc - ya, 2 * CORD_DEPTH)
    body -= heel_groove(R_TONGUE2, z_top2)
    body -= Pos((xc - CORD_W / 2) / 2, yc, z_top2) * Box(xc + CORD_W / 2, CORD_W, 2 * CORD_DEPTH)
    z_palm2 = z_mid2 - D2 / 2
    body -= rod(CORD_HOLE_D / 2, (xc, yc, z_top2 + 1), (xc, yc, z_palm2 - 1))
    body -= Pos(xc, yc, z_palm2) * Cylinder(CORD_KNOT_R, 4.0)                # knot counterbore, 2 mm deep
    # fingertip pad pocket on the palm face of the tip, 8 mm from the end (as v0)
    (py, pz), _ = pad_point(l_mid, l_tip, dip)
    body -= Pos(0, py, pz) * Rot(-dip, 0, 0) * Cylinder(P.FSR_POCKET_D / 2, 2 * P.FSR_POCKET_DEPTH)
    return body


# ------------------------------------------------------------------ test base (fixture)
def make_base():
    blk = link_box(W1, BASE_L, D1, -BASE_L, Z_MID1)
    blk += lug_end(R_LUG_BASE, Z_TOP, W1)
    blk += Pos(0, -BASE_L + FOOT_L / 2, Z_MID1 - FOOT_EXTRA / 2) * Box(FOOT_W, FOOT_L, D1 + FOOT_EXTRA)  # clamp wings
    blk -= fork_slot(R_TONGUE1)
    blk -= x_teardrop(PIN_PRESS / 2, 40, 0, 0)                               # MCP pin held here
    for x in (-(FOOT_W / 2 - 6.0), FOOT_W / 2 - 6.0):                         # 2 × M3 clearance, vertical
        blk -= Pos(x, -BASE_L + FOOT_L / 2, Z_MID1) * Cylinder(1.7, D1 + 2 * FOOT_EXTRA + 2)
    # tendon: straight back to a 4 mm PTFE sheath socket in the rear face (as v0)
    slot_y0 = -(R_TONGUE1 + SLOT_BACK)
    blk -= rod_td(CH / 2, (0, slot_y0 + 1, Z_TENDON_MCP), (0, -BASE_L - 1, Z_TENDON_MCP))
    blk -= rod_td(LINER_D / 2, (0, RELIEF_MCP_Y, Z_TENDON_MCP), (0, RELIEF_MCP_Y - LINER_L, Z_TENDON_MCP))
    sheath_d = P.PTFE_LARGE_OD + P.CLEAR_TUBE_PRESS
    blk -= y_teardrop(sheath_d / 2, -BASE_L - 1, -BASE_L + 12, 0, Z_TENDON_MCP)
    # return cord: groove along the whole back, out of the rear face, wrapped round an M3 screw
    # driven into the rear face (pilot along Y, teardrop)
    blk -= Pos(0, (slot_y0 - BASE_L) / 2, Z_TOP) * Box(CORD_W, slot_y0 + BASE_L + 2, 2 * CORD_DEPTH)
    blk -= y_teardrop(2.5 / 2, -BASE_L - 1, -BASE_L + 10, 0, Z_TOP - 4.5)
    # flexion relief under the MCP (palm side; top when printing)
    z_cut = RELIEF_Z_MCP
    blk -= Pos(0, (RELIEF_MCP_Y + 8) / 2, (z_cut - 30) / 2) * Box(W1 + 1.0, 8 - RELIEF_MCP_Y, 30 + z_cut)
    return blk


# ------------------------------------------------------------------ assembly, checks, export
def pose(proximal, distal, a_mcp, a_pip, y_pip=None):
    """Place the links with the MCP flexed a_mcp° and the PIP a_pip° (palm-ward; negative =
    hyperextension). y_pip = the proximal link's pin spacing (default FINGER_L_PROX)."""
    y_pip = Y_PIP if y_pip is None else y_pip
    prox = Rot(-a_mcp, 0, 0) * proximal
    dist = Rot(-a_mcp, 0, 0) * Pos(0, y_pip, Z_PIP) * Rot(-a_pip, 0, 0) * distal
    return prox, dist


def print_pose(part):
    """All v1 parts print on their back (dorsal face on the bed): rotate and drop onto z = 0."""
    part = Rot(180, 0, 0) * part
    bb = part.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part


def overlap(a, b):
    v = (a & b).volume
    return v if v > 1e-6 else 0.0


def check_motion(base, proximal, distal):
    """Clash volumes over the joint range, and the hyperextension stop angle at each joint."""
    worst = (0.0, None)
    for a in range(0, 100, 10):
        for b in range(0, 100, 10):
            pr, di = pose(proximal, distal, a, b)
            v = overlap(base, pr) + overlap(pr, di) + overlap(base, di)
            if v > worst[0]:
                worst = (v, (a, b))
    print(f"  flexion 0-90° (10° grid, both joints): worst clash {worst[0]:.3f} mm³ at {worst[1]}")
    for name, fn in (("MCP", lambda h: overlap(base, pose(proximal, distal, -h, 0)[0])),
                     ("PIP", lambda h: overlap(*pose(proximal, distal, 0, -h)))):
        hits = [h for h in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0) if fn(h) > 0]
        print(f"  {name} hyperextension stop: first contact at {hits[0] if hits else '>4'}° past straight")
    for a in (90, 95, 100):
        pr, di = pose(proximal, distal, a, a)
        print(f"  both joints {a}°: base/prox {overlap(base, pr):.2f}, prox/dist {overlap(pr, di):.2f}, "
              f"base/dist {overlap(base, di):.2f} mm³")


def build_all():
    return make_base(), make_proximal(), make_distal()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    base_block, proximal, distal = build_all()
    parts = {"base_block": base_block, "proximal": proximal, "distal": distal}
    for name, shape in parts.items():
        bb = shape.bounding_box().size
        print(f"{name:11s} volume {shape.volume / 1000:6.2f} cm3, valid {shape.is_valid}, "
              f"solids {len(shape.solids())}, bbox {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f}")
        export_step(shape, os.path.join(out, f"{name}.step"))
        export_stl(print_pose(shape), os.path.join(out, f"{name}_print.stl"))
    (py, pz), n = pad_point()
    print(f"pad centre (PIP frame) y {py:.2f}, z {pz:.2f}; facing ({n[0]:.3f}, {n[1]:.3f})")
    if "--no-check" not in sys.argv:
        check_motion(base_block, proximal, distal)
    for a in (0, 45, 90):
        pr, di = pose(proximal, distal, a, a)
        export_step(Compound([base_block, pr, di]), os.path.join(out, f"assembly_{a}deg.step"))
    print("exported to", out)
