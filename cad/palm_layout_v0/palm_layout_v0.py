"""Palm layout v0: the hand between the wrist and the knuckles (study 12).

LAYOUT MODEL (Phase 2), not print-ready parts, like cad/forearm_layout_v0. It places and checks:
  * 4 knuckle blocks, one per finger: the finger_v1 knuckle fork + flexion relief + tendon channel +
    liner + the finger sheath's socket + the return-cord anchor + a wire port. Printed on their backs
    (strong forks, rule 17), screwed from the palm side onto shelves of the frame. Identical x4.
  * the palm frame: printed standing on its wrist face, so it tapers from the 62.5 x 43.3 wrist into
    the 26 mm palm all round and its sheath tunnels print round; tunnels for the 5 sheaths, a wire
    gallery, wrist-joint inserts, dowels and the harness slot, the thenar module's seat.
  * the thenar module (bolt-on thumb base): pivot socket on the swing axis, idler 1 (683ZZ), the
    thumb sheath's socket; printed with the swing axis upright.
  * the thumb carrier (layout envelope: hub + spigot + MCP fork lugs) and the thumb links.
  * the sheaths along the routes of research/calcs/tendon_routes.py (same functions).
Checks: fingers 0-90 deg at every knuckle; the thumb at both click-stops with its knuckle sweep
0-60 deg, the open thumb swung from stop to stop, and the thumb rig's grip poses; sheath bend radii
and total bends; walls; pin bearing stress. Prints a report and writes export/layout_report.txt.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/palm_layout_v0/palm_layout_v0.py
Frame: hand frame of params (D-024): +X little finger, +Y fingertips, +Z back of the hand; thumb -X.
"""

import math
import os
import sys
import time

import numpy as np
from build123d import (Align, Box, Compound, Cone, Cylinder, Line, Location, Plane, Polyline, Pos, Rot, Solid,
                       ThreePointArc, Vector, Wire, export_step, export_stl, extrude, loft, make_face,
                       RectangleRounded, sweep, Circle, Transition)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
for sub in ("params", os.path.join("cad", "finger_v1"), os.path.join("cad", "thumb_rig_v0"),
            os.path.join("research", "calcs")):
    sys.path.insert(0, os.path.join(_repo, sub))
import odin_params as P  # noqa: E402
import finger_v1 as F  # noqa: E402
import thumb_rig_v0 as TR  # noqa: E402
import tendon_routes as TRT  # noqa: E402

RAD = P.RADIAL
DIGITS = TRT.DIGITS
OUT = []                                    # report lines


def say(s=""):
    print(s)
    OUT.append(s)


def V(t):
    return Vector(*[float(c) for c in t])


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def overlap(a, b):
    try:
        v = (a & b).volume
    except Exception:
        return 0.0
    return v if v > 1e-3 else 0.0


# ================================================================== knuckle block
ZP = P.MCP_PIN_DORSAL_OFFSET                     # pin height in the hand frame (+2.1)
Z_LO = -P.PALM_THICKNESS / 2 - ZP                # block palm face, block frame (-15.1)
Z_HI = P.PALM_THICKNESS / 2 - ZP                 # block back face (+10.9)
BW, BB = P.BLOCK_W, P.BLOCK_BACK
SHELF_T = 3.5                                    # frame shelf under the block's rear (palm side)
Z_NOTCH = Z_LO + SHELF_T                         # block underside where it sits on the shelf (-11.6)
Y_NOTCH = -(F.LINER_L - F.RELIEF_MCP_Y) - 1.0    # notch runs from the rear face to here (-14.6)
Z_T = -P.R_MCP                                   # tendon line (block frame)
SOCKET_D = P.PTFE_LARGE_OD + P.CLEAR_TUBE_PRESS
Y_SOCKET_FLOOR = -BB + P.BLOCK_SOCKET_DEPTH      # -18
Y_ANCHOR = -22.0                                 # return-cord anchor screw (M3, vertical, from the back)
Z_CORD = F.Z_TOP - F.CORD_DEPTH                  # cord level (4.3)
INSERT_D, INSERT_L = 4.0, 5.5                    # M3 heat-set insert hole (DEFAULT until the coupon)
BLOCK_INSERTS = ((-6.0, -23.0), (6.0, -23.0))    # (x, y): from the palm side, through the shelf
WIRE_PORT = (6.5, 6.5, 2.5)                      # (x, z, dia): sensor-wire tunnel to the rear face (its floor
                                                 # sits 0.95 above the cord groove's, no knife-edge step)
WIRE_Y0 = -9.0                                   # it starts at a cross slot from the cord groove


def block_profile():
    """Side outline (y, z) of a knuckle block: box behind the pin, the lug circle in front, and a 45 deg
    chamfer from the circle up to the back plane (support-free on its back, rule 18a)."""
    r = F.R_LUG_BASE
    t = r / math.sqrt(2)
    yc = 2 * t - Z_HI                                 # chamfer meets the back plane (-1.7)
    e = [Line((-BB, Z_LO), (0.0, Z_LO)), Line((0.0, Z_LO), (0.0, -r)),
         ThreePointArc((0.0, -r), (r, 0.0), (t, t)), Line((t, t), (yc, Z_HI)), Line((yc, Z_HI), (-BB, Z_HI)),
         Line((-BB, Z_HI), (-BB, Z_LO))]
    return F.yz_prism(e, BW)


def make_block():
    """One knuckle block in the finger frame (MCP pin = X axis through the origin, finger +Y, back +Z)."""
    b = block_profile()
    b -= box(-BW, BW, -BB - 1, Y_NOTCH, Z_LO - 1, Z_NOTCH)                       # sits on the frame shelf
    b -= Pos(0, (F.RELIEF_MCP_Y + 8) / 2, (F.RELIEF_Z_MCP - 40) / 2) * Box(BW + 2, 8 - F.RELIEF_MCP_Y, 40 + F.RELIEF_Z_MCP)
    b -= F.fork_slot(F.R_TONGUE1)
    b -= F.x_teardrop(F.PIN_PRESS / 2, 40, 0, 0)                                  # Ø3 dowel, pressed in both lugs
    slot_y0 = -(F.R_TONGUE1 + F.SLOT_BACK)
    b -= F.rod_td(F.CH / 2, (0, slot_y0 + 1, Z_T), (0, Y_SOCKET_FLOOR - 0.5, Z_T))
    b -= F.rod_td(F.LINER_D / 2, (0, F.RELIEF_MCP_Y, Z_T), (0, F.RELIEF_MCP_Y - F.LINER_L, Z_T))
    b -= F.y_teardrop(SOCKET_D / 2, -BB - 1, Y_SOCKET_FLOOR, 0, Z_T)               # finger sheath stops on its floor
    # return cord: open groove on the back from the slot to the anchor screw; the cord wraps the screw
    b -= box(-F.CORD_W / 2, F.CORD_W / 2, Y_ANCHOR, 7.0, Z_CORD, Z_HI + 1)
    # anchor: M3 countersunk screw; its 90 deg head clamps the cord in a conical seat, which is also a
    # 45 deg roof when the block prints on its back (a flat counterbore floor would need support)
    z_seat = Z_CORD - 0.5                                   # cone bottom (pilot radius)
    r_top = 3.6
    b -= Pos(0, Y_ANCHOR, z_seat) * Cone(1.25, r_top, r_top - 1.25, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b -= Pos(0, Y_ANCHOR, z_seat + r_top - 1.25) * Cylinder(r_top, Z_HI + 2 - z_seat - r_top + 1.25,
                                                            align=(Align.CENTER, Align.CENTER, Align.MIN))
    b -= Pos(0, Y_ANCHOR, z_seat - 7.0) * Cylinder(2.5 / 2, 7.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # sensor wire: cross slot from the cord groove (teardrop floor, 45 deg roof when printing), then a
    # tunnel to the rear face (the frame's gallery)
    wx, wz, wd = WIRE_PORT
    b -= box(0, wx + wd / 2 - 0.2, WIRE_Y0 - wd / 2 + 0.2, WIRE_Y0 + wd / 2 - 0.2, wz, Z_HI + 1)
    b -= F.x_teardrop(wd / 2, wx + 0.5, WIRE_Y0, wz, x0=(wx - 0.5) / 2)
    b -= F.y_teardrop(wd / 2, -BB - 1, WIRE_Y0, wx, wz)
    for x, y in BLOCK_INSERTS:                                                    # M3 inserts, from the palm side
        b -= Pos(x, y, Z_NOTCH + INSERT_L / 2 - 0.01) * Cylinder(INSERT_D / 2, INSERT_L)
    return b


def block_loc(d):
    return Pos(*[float(c) for c in TRT.mcp_pin(d)])


# ================================================================== finger checks
def finger_checks(blocks, others=None):
    """Each finger 0-90 deg at both joints (15 deg grid) vs its own block, the neighbouring blocks and
    any other palm parts given (frame, thenar module)."""
    prox, dist = F.make_proximal(), F.make_distal()
    others = others or {}
    worst = {}
    for d in DIGITS:
        loc = block_loc(d)
        near = [blocks[e] for e in DIGITS if abs(DIGITS.index(e) - DIGITS.index(d)) <= 1] + list(others.values())
        w = (0.0, None)
        for a in range(0, 100, 15):
            for b in range(0, 100, 15):
                if (a, b) == (90, 90):
                    continue                              # the fist: the tip meets the palm face (below)
                pr, di = F.pose(prox, dist, a, b)
                v = sum(overlap(part, loc * pr) + overlap(part, loc * di) for part in near)
                if v > w[0]:
                    w = (v, (a, b))
        fist = []
        for ab in ((90, 85), (90, 90)):
            pr, di = F.pose(prox, dist, *ab)
            fist.append(sum(overlap(part, loc * pr) + overlap(part, loc * di) for part in near))
        worst[d] = w + (fist,)
    return worst, prox, dist


# ================================================================== paths and tubes
def route_wire(r, pre=0.0, post=0.0):
    """build123d Wire along a tendon_routes route: lead line, arcs and straights, end lead.
    pre / post extend it straight beyond the start / end (mm)."""
    d0 = TRT.unit(r["d0"]) if "d0" in r else TRT.wrist_dir("thumb")
    start = np.asarray(r["start"]) - pre * d0
    edges = [Line(V(start), V(r["lead_end"]))]
    for seg in r["stats"]["segs"]:
        if seg[0] == "line":
            if np.linalg.norm(np.asarray(seg[2]) - np.asarray(seg[1])) > 1e-3:
                edges.append(Line(V(seg[1]), V(seg[2])))
        elif seg[0] == "arc":
            edges.append(ThreePointArc(V(seg[1]), V(seg[2]), V(seg[3])))
        else:
            raise ValueError("route is not arc-line-arc: " + seg[0])
    end = np.asarray(r["stats"]["segs"][-1][-1])
    tail_dir = TRT.unit(np.asarray(r["rear"] if "rear" in r else r["tip"]) - end)
    tail_end = (np.asarray(r["rear"]) if "rear" in r else np.asarray(r["tip"])) + post * tail_dir
    edges.append(Line(V(end), V(tail_end)))
    return Wire(edges), start, tail_end


def tube(wire, radius):
    """Solid round tube along a wire (sweep of a circle)."""
    t0 = wire.edges()[0]
    p, tan = t0.position_at(0), t0.tangent_at(0)
    prof = Plane(origin=p, z_dir=tan) * Circle(radius)
    return sweep(prof, path=wire, transition=Transition.ROUND)


# ================================================================== frame
Y_PALM = 35.0                    # the wrist-to-palm taper ends here
FRAME_HALF_W = 2 * P.FINGER_PITCH - (P.FINGER_PITCH - BW) / 2       # 38.85: outer faces of the outer blocks
PALM_R = 5.0                     # palm section corner radius
WRIST_R = 0.25 * P.WRIST_OUTER_T   # = the forearm's wrist section (FOREARM_CORNER_FRAC)
Y_FRONT_MAX = max(TRT.mcp_pin(d)[1] for d in DIGITS) - BB + 1.0
WRIST_INSERT_L = 6.0
GALLERY_D = 4.0
FRAME_FILL = 0.45                # E: 4 perimeters + 15 % infill on a chunky part


def frame_section(y, w, t, r):
    return Pos(0, y, 0) * Rot(90, 0, 0) * RectangleRounded(w, t, r)


def frame_outer():
    s0 = frame_section(0.0, P.WRIST_OUTER_W, P.WRIST_OUTER_T, WRIST_R)
    s1 = frame_section(Y_PALM, 2 * FRAME_HALF_W, P.PALM_THICKNESS, PALM_R)
    s2 = frame_section(Y_FRONT_MAX, 2 * FRAME_HALF_W, P.PALM_THICKNESS, PALM_R)
    body = loft([s0, s1], ruled=True) + loft([s1, s2], ruled=True)
    # stepped front: each block's x-range ends at that block's rear face
    keep = None
    for i, d in enumerate(DIGITS):
        xc = TRT.mcp_pin(d)[0]
        x0, x1 = xc - P.FINGER_PITCH / 2, xc + P.FINGER_PITCH / 2
        if i == 0:
            x0 -= 10.0
        if i == len(DIGITS) - 1:
            x1 += 10.0
        k = box(x0, x1, -1.0, TRT.mcp_pin(d)[1] - BB, -40, 40)
        keep = k if keep is None else keep + k
    return body & keep


def shelves():
    out = None
    for d in DIGITS:
        pin = TRT.mcp_pin(d)
        s = box(pin[0] - BW / 2, pin[0] + BW / 2, pin[1] - BB - 2.0, pin[1] + Y_NOTCH - 0.2,
                -P.PALM_THICKNESS / 2, -P.PALM_THICKNESS / 2 + SHELF_T)
        s &= extrude(frame_section(pin[1] - BB - 3.0, 2 * FRAME_HALF_W, P.PALM_THICKNESS, PALM_R), amount=-40.0)
        for x, y in BLOCK_INSERTS:              # M3 clearance + head counterbore from the palm face
            s -= Pos(pin[0] + x, pin[1] + y, -P.PALM_THICKNESS / 2) * Cylinder(1.7, 20)
            s -= Pos(pin[0] + x, pin[1] + y, -P.PALM_THICKNESS / 2) * Cylinder(3.0, 2 * 1.8)
        out = s if out is None else out + s
    return out


def gallery_paths():
    """Sensor-wire gallery: from the dorsal harness slot in the wrist face, along the ulnar-dorsal
    side, then a branch to each knuckle block's wire port and one to the thenar module. Centreline
    polylines (the real wire tail route waits for the sensor, STATUS open problem 8)."""
    hx, hz, _, _ = P.WRIST_HARNESS_SLOT
    a = (hx, 3.0, hz)                                   # starts inside the harness slot
    b = (12.0, 16.0, 13.0)
    c = (14.0, 34.0, 8.5)
    hub = (8.0, 48.0, 8.0)
    paths = {"trunk": [a, b, c, hub]}
    for d in DIGITS:
        pin = TRT.mcp_pin(d)
        port = (pin[0] + WIRE_PORT[0], pin[1] - BB + 1.0, pin[2] + WIRE_PORT[1])
        paths[d] = [hub, (port[0], port[1] - 8.0, port[2]), port]
    paths["thumb"] = [hub, (-12.0, 44.0, 8.0), (-24.0, 40.0, 6.0)]
    return paths


def rod_td_up(r, p0, p1, up=(0.0, 1.0, 0.0), extend=0.0):
    """Teardrop tunnel from p0 to p1 with its 45 deg point toward `up` (the print's +Z), so it prints
    without support whatever its slope; a plain round hole when it already runs within 45 deg of up."""
    a, b = np.asarray(p0, float), np.asarray(p1, float)
    d = TRT.unit(b - a)
    a, b = a - extend * d, b + extend * d
    upv = np.asarray(up, float)
    upp = upv - np.dot(upv, d) * d
    if np.linalg.norm(upp) < math.sin(math.radians(45)):
        return F.rod(r, tuple(a), tuple(b))
    upp = TRT.unit(upp)
    xd = TRT.unit(np.cross(upp, d))
    pl = Plane(origin=V(a), x_dir=V(xd), z_dir=V(d))
    k = r / math.sqrt(2)
    e = [Line((-k, k), (0.0, r * math.sqrt(2))), Line((0.0, r * math.sqrt(2)), (k, k)),
         ThreePointArc((k, k), (0.0, -r), (-k, k))]                     # pointed teardrop, 45 deg roof
    return extrude(pl * make_face(Wire(e)), amount=float(np.linalg.norm(b - a)))


def poly_tube(pts, r):
    out = None
    for p, q in zip(pts, pts[1:]):
        seg = rod_td_up(r, p, q, extend=r)
        out = seg if out is None else out + seg
    return out


# ================================================================== thumb base and carrier
U = V(P.thumb_frame("opposed")["u"])
P0 = V(P.THUMB_PIVOT)
DS = TR.DS
AX = Location(Plane(origin=P0, x_dir=DS, z_dir=U))          # local z = t along the swing axis
BOSS_R = P.THUMB_BOSS_R                                    # thenar module boss (cad/thumb_v1, params "thumb base")
BOSS_BACK_T = P.THUMB_BOSS_BACK_T
HUB_R = P.THUMB_HUB_R
SPIGOT_R, SPIGOT_BACK_T = P.THUMB_SPIGOT_D / 2, P.THUMB_SPIGOT_BACK_T
HUB_CUT_END_T = 20.0                                        # the frame's hub clearance runs out to here
SECTOR_DISC_R = P.THUMB_SECTOR_R + 1.0                      # tendon groove flanks on the sector
SOCK_ARM_R = SOCKET_D / 2 + 2.4
MODULE_SCREWS_T = (-9.0, -19.0)                             # 2 x M3 along hand Z, palm face -> frame inserts
MODULE_SCREW_OFF = 7.5


def ax_cyl(r, t0, t1):
    return AX * (Pos(0, 0, t0) * Cylinder(r, t1 - t0, align=(Align.CENTER, Align.CENTER, Align.MIN)))


def ax_teardrop(r, t0, t1, up=(0.0, 1.0, 0.0)):
    """Like ax_cyl but with a 45 deg pointed roof toward `up` (the frame's print direction +Y), so the
    frame's seat round the thenar module has no overhang when the frame prints standing."""
    upv = Vector(*up)
    upp = (upv - U * upv.dot(U)).normalized()
    xd = upp.cross(U).normalized()                       # local +y = U x xd = upp
    pl = Plane(origin=P0 + U * t0, x_dir=xd, z_dir=U)
    k = r / math.sqrt(2)
    e = [Line((-k, k), (0.0, r * math.sqrt(2))), Line((0.0, r * math.sqrt(2)), (k, k)),
         ThreePointArc((k, k), (0.0, -r), (-k, k))]
    return extrude(pl * make_face(Wire(e)), amount=t1 - t0)


def module_trim(g=0.0):
    """Half-space beyond the module's flat trim beside the index tunnel (P.THUMB_MODULE_TRIM, AX frame:
    normal angle psi, tilt toward +t, distance from P0), moved out by g."""
    psi, beta, d = P.THUMB_MODULE_TRIM
    ps, b = math.radians(psi), math.radians(beta)
    n = Vector(math.cos(ps) * math.cos(b), math.sin(ps) * math.cos(b), math.sin(b))
    return AX * (Plane(origin=n * (d + g), z_dir=n) * Pos(0, 0, 50) * Box(200, 200, 100))


def module_envelope(g=0.0, route=None, seat=False):
    """Outer shape of the thenar module (cad/thumb_v1: boss with a flat trim beside the index tunnel), grown
    by g. seat=True: the frame's seat (grown, with a 45 deg roof over the boss, which leaves a small hidden
    gap above the module)."""
    env = (ax_teardrop if seat else ax_cyl)(BOSS_R + g, BOSS_BACK_T - g, P.THUMB_BOSS_FACE_T)
    return env - module_trim(g)


def idler1_geometry(tr):
    v, u = np.asarray(tr["socket_dir"]), np.array([U.X, U.Y, U.Z])
    axle = TRT.unit(np.cross(v, u))
    return np.asarray(tr["idler1_centre"]), axle


def index_keepout(extra):
    """The index sheath passes the thenar module's ulnar side: its tunnel grown by MIN_WALL + extra."""
    w, _, _ = route_wire(TRT.finger_route("index"), pre=1.0, post=0.5)
    return tube(w, P.SHEATH_TUNNEL_D / 2 + P.MIN_WALL + extra)


def module_cavities(tr):
    """The module's bores and pockets, for its wall checks."""
    v, tip = V(tr["socket_dir"]), V(tr["tip"])
    c, axle = idler1_geometry(tr)
    B, D = P.BEARING_683["B"], P.BEARING_683["D"]
    return {"pivot socket": ax_cyl(SPIGOT_R + 0.15, SPIGOT_BACK_T - 0.5, P.THUMB_BOSS_FACE_T),
            "tendon bore": ax_cyl(F.LINER_D / 2, P.THUMB_IDLER1_T - 1.0, SPIGOT_BACK_T),
            "idler pocket": F.rod(D / 2 + 0.4, tuple(c - axle * (B / 2 + 0.3)), tuple(c + axle * (B / 2 + 0.3)))}


def make_module(tr, keepout=None):
    m = module_envelope(0.0, tr)
    if keepout is not None:
        m -= keepout
    m -= ax_cyl(SPIGOT_R + 0.15, SPIGOT_BACK_T - 0.5, P.THUMB_BOSS_FACE_T + 0.01)      # pivot socket (spigot)
    m -= ax_cyl(F.LINER_D / 2, P.THUMB_IDLER1_T - 1.0, SPIGOT_BACK_T)                  # tendon bore, PTFE liner
    v = V(tr["socket_dir"])
    tip = V(tr["tip"])
    m -= F.rod(F.CH / 2, tuple(tip - v * 0.5), tuple(V(tr["q"]) + v * 1.0))           # free tendon to idler 1
    c, axle = idler1_geometry(tr)
    B, D = P.BEARING_683["B"], P.BEARING_683["D"]
    m -= F.rod(D / 2 + 0.4, tuple(c - axle * (B / 2 + 0.3)), tuple(c + axle * (B / 2 + 0.3)))   # idler pocket
    for sgn in (1.0, -1.0):          # 45 deg cone roofs on both pocket faces (each half prints on the split face)
        base = c + sgn * axle * (B / 2 + 0.3)
        m -= Solid.make_cone(D / 2 + 0.4, P.BEARING_683["d"] / 2, D / 2 + 0.4 - P.BEARING_683["d"] / 2,
                             Plane(origin=V(base), z_dir=V(sgn * axle)))
    m -= F.rod(P.BEARING_683["d"] / 2, tuple(c - axle * 8.0), tuple(c + axle * 8.0))           # Ø3 steel axle
    # click-stop parts (keep-outs; detail in Phase 3): M4 ball plunger, Hall sensor, lock pin, parallel
    # to the axis at r 6.5 from the boss face; the opposed stop's M3 set screw and the stop tab act on
    # the hub's rim outside the module
    for ang, rr, dia, depth in ((200.0, 6.5, 3.3, 10.0), (110.0, 6.5, 4.2, 3.0), (290.0, 6.5, 2.0, 8.0)):
        a = math.radians(ang)
        m -= AX * Pos(rr * math.cos(a), rr * math.sin(a), P.THUMB_BOSS_FACE_T - depth / 2 + 0.01) * Cylinder(dia / 2, depth)
    return m


def split_plane(tr):
    """The thenar module splits in two along the plane holding the swing axis and the thumb sheath's
    socket (idler 1 sits in it too): each half prints flat on that face with every bore an open
    half-groove, and the idler's axle is clamped between the halves."""
    v, u = np.asarray(tr["socket_dir"]), np.array([U.X, U.Y, U.Z])
    return Plane(origin=P0, z_dir=V(TRT.unit(np.cross(v, u))))


def split_module(m, tr):
    pl = split_plane(tr)
    upper = pl * Pos(0, 0, 60) * Box(240, 240, 120)
    return m & upper, m - upper


def module_screws():
    """Two M3 screws along hand Z through the module (heads on the palm side) into frame inserts."""
    zv = Vector(0, 0, 1)
    wh = U.cross(zv).normalized()
    pts = []
    for t, side in zip(MODULE_SCREWS_T, (+1, -1)):
        p = P0 + U * t + wh * (side * MODULE_SCREW_OFF)
        pts.append(p)
    return pts


def thumb_fork_loc(phi):
    tf = P.thumb_frame(phi=phi)
    x, y = V(tf["pin"]), V(tf["open_dir"])
    return Location(Plane(origin=V(tf["mcp"]), x_dir=x, z_dir=x.cross(y)))


def carrier_envelope(phi, g=0.0):
    """Layout envelope of the carrier at swing angle phi: hub (round, so the same at every phi), MCP
    fork lugs, and the MCP sector disc on the thumb's first link (the tendon winds on it)."""
    loc = thumb_fork_loc(phi)
    env = ax_cyl(HUB_R + g, P.THUMB_BOSS_FACE_T + 0.3 - g, P.THUMB_HUB_END_T + g)
    env += loc * F.x_cyl(F.R_LUG_BASE + g, F.W1 + 2 * g, 0, 0)
    env += loc * F.x_cyl(SECTOR_DISC_R + g, F.TONGUE_W + 2 * g, 0, 0)
    return env


def make_carrier(phi):
    c = carrier_envelope(phi) + ax_cyl(SPIGOT_R, SPIGOT_BACK_T, P.THUMB_BOSS_FACE_T + 0.5)
    c -= ax_cyl(F.LINER_D / 2, SPIGOT_BACK_T - 1, P.THUMB_G0_T)                       # tendon on the axis
    return c


PHI = {"opposed": P.THUMB_PHI_OPPOSED, "lateral": P.THUMB_PHI_LATERAL}
SWING_STEP = 5.0
ADJ = 2.0                                                     # opposed stop adjustable +-2 deg (set screw)


def swing_phis():
    lo, hi = PHI["opposed"] - ADJ, PHI["lateral"]
    n = int(math.ceil((hi - lo) / SWING_STEP))
    return [lo + (hi - lo) * i / n for i in range(n + 1)]


def knuckle_box(phi, g, reach=18.0):
    loc = thumb_fork_loc(phi)
    z0, z1 = F.Z_MID1 - F.D1 / 2 - g, F.Z_TOP + g
    return loc * (Pos(0, reach / 2, (z0 + z1) / 2) * Box(F.W1 + 2 * g, reach, z1 - z0))


def knuckle_sweep_phi(phi, g=TR.ENVELOPE_GROW, c_max=None, reach=18.0):
    """TR.knuckle_sweep at any swing angle (rule 22): the link's first `reach` mm flexing 0..c_max."""
    c_max = P.THUMB_ROM_MCP[1] if c_max is None else c_max
    loc = thumb_fork_loc(phi)
    z0, z1 = F.Z_MID1 - F.D1 / 2 - g, F.Z_TOP + g
    w = F.W1 + 2 * g
    blk = Pos(0, reach / 2, (z0 + z1) / 2) * Box(w, reach, z1 - z0)
    sw = blk + Rot(-c_max, 0, 0) * blk
    for y, z in ((0.0, z1), (reach, z1), (reach, z0), (0.0, z0)):
        th = math.degrees(math.atan2(z, y))
        sw += TR._sector_x(math.hypot(y, z), th - c_max, th, w)
    return loc * sw


def thumb_clearance_cut():
    """Everything the thumb needs room for, grown by TR.ENVELOPE_GROW: the carrier and the open
    knuckle swept from stop to stop (incl. the opposed stop's -2 deg adjustment), and the knuckle's
    0-60 deg flexion sweep at each stop and at the opposed stop +-2 deg (rule 22)."""
    g = TR.ENVELOPE_GROW
    cut = None
    for phi in swing_phis():
        s = carrier_envelope(phi, g) + knuckle_box(phi, g)
        cut = s if cut is None else cut + s
    for phi in (PHI["opposed"] - ADJ, PHI["opposed"], PHI["opposed"] + ADJ, PHI["lateral"]):
        cut += knuckle_sweep_phi(phi)
    return cut


# ================================================================== build
def build(log=say):
    blk = make_block()
    blocks = {d: block_loc(d) * blk for d in DIGITS}
    routes = {d: TRT.finger_route(d) for d in DIGITS}
    tr = TRT.thumb_route()
    log(f"thumb route: sheath bend {tr['bend_total']:.1f} deg, idler 1 wrap {tr['idler1_wrap']:.1f} deg")
    frame = frame_outer()
    outer = frame
    frame += shelves()
    tunnels, sheaths = {}, {}
    for d, r in routes.items():
        w, _, _ = route_wire(r, pre=1.0, post=0.5)
        tunnels[d] = tube(w, P.SHEATH_TUNNEL_D / 2)
        ws, _, _ = route_wire(r, pre=8.0, post=P.BLOCK_SOCKET_DEPTH)
        sheaths[d] = tube(ws, P.PTFE_LARGE_OD / 2)
    wt, _, _ = route_wire(tr, pre=1.0, post=0.0)
    tunnels["thumb"] = tube(wt, P.SHEATH_TUNNEL_D / 2)
    sheaths["thumb"] = tube(route_wire(tr, pre=8.0, post=0.0)[0], P.PTFE_LARGE_OD / 2)
    for t in tunnels.values():
        frame -= t
    gal = gallery_paths()
    for pts in gal.values():
        frame -= poly_tube(pts, GALLERY_D / 2)
    hx, hz, hw, hh = P.WRIST_HARNESS_SLOT
    frame -= box(hx - hw / 2, hx + hw / 2, -1, 8.0, hz - hh / 2, hz + hh / 2)
    for x, z in P.WRIST_SCREWS:
        frame -= Pos(x, WRIST_INSERT_L / 2 - 0.5, z) * Rot(90, 0, 0) * Cylinder(INSERT_D / 2, WRIST_INSERT_L + 1)
    for x, z in P.WRIST_DOWELS:
        frame -= Pos(x, 3.0, z) * Rot(90, 0, 0) * Cylinder(P.PIN_D / 2, 7.0)
    v, tip = V(tr["socket_dir"]), V(tr["tip"])     # thumb sheath stops at its tunnel's end in the frame;
    frame -= F.rod(F.CH / 2, tuple(tip - v * 0.5), tuple(V(tr["q"]) + v * 1.0))   # free tendon on to idler 1
    ko = index_keepout(0.2)                         # module trimmed clear of the index tunnel's frame wall
    module = make_module(tr, ko)
    frame -= module_envelope(0.2, tr, seat=True) - index_keepout(0.0)
    for p in module_screws():                                   # M3 through the module, inserts in the frame
        frame -= Pos(p.X, p.Y, p.Z + 6.0) * Cylinder(INSERT_D / 2, 12.0)
        module -= Pos(p.X, p.Y, p.Z) * Cylinder(1.7, 60.0)
    cut = thumb_clearance_cut()
    frame -= cut
    g = TR.ENVELOPE_GROW              # the hub's clearance in the frame gets a 45 deg roof too (prints standing)
    frame -= ax_teardrop(HUB_R + g, P.THUMB_BOSS_FACE_T + 0.3 - g, HUB_CUT_END_T)   # runs out past the frame:
                                                    # no end face (it would face down at 33.5 deg)
    # thenar corner of the palm face: the thumb cuts graze it, leaving slivers; take a clean notch instead
    notch = [(46.0, -9.5), (64.0, -9.5), (64.0 - 16.5, -26.0), (46.0, -26.0)]      # (y, z): 45 deg top face
    frame -= F.yz_prism(F.poly_edges(notch), FRAME_HALF_W + 6 - 30.5, x0=(-FRAME_HALF_W - 6 - 30.5) / 2)
    module -= cut
    blocks["index"] -= cut
    carriers = {s: make_carrier(PHI[s]) for s in PHI}
    halves = split_module(module, tr)
    return dict(blocks=blocks, frame=frame, outer=outer, module=module, module_halves=halves, carriers=carriers,
                routes=routes, tr=tr, tunnels=tunnels, sheaths=sheaths, gallery=gal, cut=cut, block_shape=blk)


# ================================================================== checks
def thumb_links():
    return TR.thumb_links()


def palm_parts(B):
    parts = {"frame": B["frame"], "module": B["module"]}
    parts.update({f"block_{d}": B["blocks"][d] for d in DIGITS})
    return parts


def thumb_checks(B):
    parts = palm_parts(B)
    tp, td = thumb_links()
    say("Thumb vs the palm (overlaps in mm3, 0 = clear):")
    worst = (0.0, "")
    for stop in PHI:
        for dphi in ((-ADJ, 0.0, ADJ) if stop == "opposed" else (0.0,)):
            loc = thumb_fork_loc(PHI[stop] + dphi)
            car = make_carrier(PHI[stop] + dphi)
            for c in (0, 20, 40, 60):
                for d in (0, 40, 80):
                    pr, di = TR.posed(loc, tp, td, c, d, y_pip=P.THUMB_L_PROX)
                    for nm, part in parts.items():
                        v = overlap(part, pr) + overlap(part, di) + (overlap(part, car) if (c, d) == (0, 0) else 0)
                        if v > worst[0]:
                            worst = (v, f"{stop}{dphi:+.0f} c{c} d{d} vs {nm}")
    say(f"  both stops (opposed at -2/0/+2 deg), MCP 0-60, IP 0-80: worst {worst[0]:.2f} mm3 {worst[1]}")
    worst = (0.0, "")
    for phi in swing_phis():
        loc = thumb_fork_loc(phi)
        pr, di = TR.posed(loc, tp, td, 0, 0, y_pip=P.THUMB_L_PROX)
        car = make_carrier(phi)
        for nm, part in parts.items():
            v = overlap(part, pr) + overlap(part, di) + overlap(part, car)
            if v > worst[0]:
                worst = (v, f"phi {phi:.0f} vs {nm}")
    say(f"  open thumb swung stop to stop ({len(swing_phis())} steps): worst {worst[0]:.2f} mm3 {worst[1]}")
    # the rig's grip poses with index and middle
    fp, fd = F.make_proximal(), F.make_distal()
    for pose, ps in TR.POSES.items():
        stop = "opposed" if ps["carrier"].startswith("opp") else "lateral"
        loc = thumb_fork_loc(PHI[stop])
        bodies = dict(zip(("thumb_prox", "thumb_dist"), TR.posed(loc, tp, td, *ps["thumb"], y_pip=P.THUMB_L_PROX)))
        bodies["carrier"] = make_carrier(PHI[stop])
        for nm in ("index", "middle"):
            bodies[f"{nm}_prox"], bodies[f"{nm}_dist"] = TR.posed(block_loc(nm), fp, fd, *ps[nm])
        hits = []
        for bn, b in bodies.items():
            for pn, part in parts.items():
                if bn.startswith(pn.replace("block_", "")) and pn.startswith("block_"):
                    continue
                o = overlap(part, b)
                if o > 0.01:
                    hits.append(f"{pn}/{bn} {o:.1f}")
        say(f"  {pose:9s} grip pose vs the palm: {'clear' if not hits else 'HITS ' + ', '.join(hits)}")


def wall_checks(B):
    """Each tunnel grown by MIN_WALL must stay inside the frame's outer shape (ends trimmed)."""
    outer = B["outer"]
    say(f"Walls round the tunnels (each tunnel grown by MIN_WALL {P.MIN_WALL} must stay inside the frame):")
    for d, r in list(B["routes"].items()) + [("thumb", B["tr"])]:
        w, _, _ = route_wire(r, pre=0.0, post=0.0)
        g = tube(w, P.SHEATH_TUNNEL_D / 2 + P.MIN_WALL)
        bb = g.bounding_box()
        trim = box(-80, 80, 2.0, (bb.max.Y - 2.0) if d != "thumb" else bb.max.Y - 4.0, -60, 60)
        out_v = (g & trim).volume - ((g & trim) & outer).volume
        say(f"  {d:7s} sheath tunnel: {max(out_v, 0):.1f} mm3 of the {P.MIN_WALL} mm wall zone outside the frame")


def tunnel_vs_cuts(B, tr):
    """Each sheath tunnel grown by MIN_WALL must not reach the thumb's clearance cut or the module seat."""
    g = TR.ENVELOPE_GROW
    cuts = B["cut"] + module_envelope(0.2, tr, seat=True) + ax_teardrop(HUB_R + g, P.THUMB_BOSS_FACE_T + 0.3 - g,
                                                                          HUB_CUT_END_T)
    say(f"Sheath tunnels vs the thumb clearance cuts and the module seat (tunnel grown by MIN_WALL {P.MIN_WALL}):")
    for d, r in list(B["routes"].items()) + [("thumb", B["tr"])]:
        w, _, _ = route_wire(r, pre=0.0, post=0.0)
        gr = tube(w, P.SHEATH_TUNNEL_D / 2 + P.MIN_WALL)
        if d == "thumb":                       # its tunnel runs into the module's socket on purpose
            gr = gr - module_envelope(0.2, tr, seat=True)
        c = cuts - index_keepout(0.0) if d == "index" else cuts      # the seat leaves the index tunnel's wall
        v = overlap(gr, c)
        say(f"  {d:7s} {v:6.1f} mm3 of wall zone cut away{'' if v == 0 else '  <- thin wall'}")
    ko = index_keepout(0.2)
    say("Thenar module: smallest wall from each bore to its trimmed side (index tunnel keep-out) and to its outside:")
    for nm, cav in module_cavities(tr).items():
        d_ko = cav.distance_to(ko)
        say(f"  {nm:13s} {d_ko:5.2f} mm to the trimmed side{'' if d_ko >= P.MIN_WALL else '  < MIN_WALL'}")


def channel_gaps(B):
    """Smallest wall between any two channels (centreline sample points; tunnels, gallery)."""
    chans = {}
    for d, r in list(B["routes"].items()) + [("thumb", B["tr"])]:
        pts = np.asarray(r["stats"]["pts"])
        pts = np.vstack([r["start"], r["lead_end"], pts, r["rear"] if "rear" in r else r["tip"]])
        dense = np.vstack([np.linspace(a, b, 8) for a, b in zip(pts, pts[1:])])
        chans[f"sheath {d}"] = (dense, P.SHEATH_TUNNEL_D / 2)
    for nm, pts in B["gallery"].items():
        pts = np.asarray(pts, float)
        dense = np.vstack([np.linspace(a, b, 20) for a, b in zip(pts, pts[1:])])
        chans[f"gallery {nm}"] = (dense, GALLERY_D / 2)
    names = list(chans)
    res = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, ra = chans[names[i]]
            b, rb = chans[names[j]]
            if names[i].startswith("gallery") and names[j].startswith("gallery"):
                continue                                   # gallery branches share the hub on purpose
            dmat = np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2)
            k = np.unravel_index(np.argmin(dmat), dmat.shape)
            res.append((dmat[k] - ra - rb, names[i], names[j], a[k[0]]))
    res.sort()
    say("Walls between channels (smallest first):")
    for g, a, b, p in res[:6]:
        flag = "" if g >= P.MIN_WALL else f"  < MIN_WALL {P.MIN_WALL}"
        say(f"  {g:5.2f} mm  {a} / {b} at {np.round(p, 1)}{flag}")
    return res


# ================================================================== report helpers
def route_table(B):
    say("Sheath routes (research/calcs/tendon_routes.py): arc - straight - arc, every bend radius "
        f">= SHEATH_BEND_R_MIN {P.SHEATH_BEND_R_MIN}")
    for d, r in list(B["routes"].items()) + [("thumb", B["tr"])]:
        st = r["stats"]
        e1, e2 = (TRT.efficiency(st["bend"], mu=m) for m in TRT.MU)
        say(f"  {d:7s} {st['kind']}: length {st['length']:5.1f} mm, bends {st['bends'][0]:4.1f} + {st['bends'][1]:4.1f} "
            f"= {st['bend']:4.1f} deg, radius {st['r_min']:.0f}; sheath efficiency {e1 * 100:.1f} % (mu 0.1) / "
            f"{e2 * 100:.1f} % (mu 0.2)")


def pin_stress():
    """Bearing stress of the Ø3 MCP pin on printed PETG at the peak tendon pull (rule 3)."""
    T = P.TENDON_PULL_PEAK
    say(f"Pin bearing stress at the peak pull {T:.0f} N (pin load taken = the tendon pull; steady holding "
        f"is ~25 % of it):")
    for nm, length in (("finger tongue (turns on the pin)", F.TONGUE_W), ("block lugs (2 x)", 2 * (BW - F.SLOT_W) / 2),
                       ("thumb carrier lugs (2 x)", 2 * P.KNUCKLE_LUG_T)):
        sig = T / (P.PIN_D * length)
        say(f"  {nm:32s} {sig:4.2f} MPa peak, {0.25 * sig:4.2f} MPa holding (limit {P.SUSTAINED_STRESS_MAX})")


def masses(B):
    rho = P.DENSITY[P.MATERIAL["palm"]]
    rows = [("frame", B["frame"].volume, FRAME_FILL), ("4 knuckle blocks",
            sum(B["blocks"][d].volume for d in DIGITS), 0.7), ("thenar module", B["module"].volume, 0.8),
            ("carrier", B["carriers"]["opposed"].volume, 0.8)]
    tot = 0.0
    say(f"Mass (CAD volume x {rho} g/cm3 PETG x infill factor, E):")
    for nm, v, fill in rows:
        m = v / 1000 * rho * fill
        tot += m
        say(f"  {nm:18s} {v / 1000:6.1f} cm3 x {fill:.2f} -> {m:5.1f} g")
    say(f"  printed palm total {tot:.0f} g (fingers, thumb links, pins, sheaths, bearings, screws: see the "
        f"Phase 2 mass check)")
    return tot


def print_pose(part, rot):
    part = rot * part
    bb = part.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part


def assemblies(B, out, poses=("open_opp",)):
    """STEP assemblies (about 6 MB each): by default the open hand with the thumb opposed; with --poses
    also the lateral stop and the rig's grip poses (pinch, tripod, key). Those extra files are not kept
    in git."""
    fp, fd = F.make_proximal(), F.make_distal()
    tp, td = thumb_links()
    base = [B["frame"], B["module"]] + [B["blocks"][d] for d in DIGITS] + list(B["sheaths"].values())
    for pose, ps in TR.POSES.items():
        if pose not in poses:
            continue
        stop = "opposed" if ps["carrier"].startswith("opp") else "lateral"
        loc = thumb_fork_loc(PHI[stop])
        parts = base + [B["carriers"][stop]] + list(TR.posed(loc, tp, td, *ps["thumb"], y_pip=P.THUMB_L_PROX))
        for d in DIGITS:
            ab = ps.get(d, ps.get("middle") if d != "index" else ps["index"])
            if d in ("ring", "little"):
                ab = ps["middle"]
            parts += list(TR.posed(block_loc(d), fp, fd, *ab))
        export_step(Compound(parts), os.path.join(out, f"assembly_{pose}.step"))


def parts_table(B, out):
    """Volume and centre of every printed hand part, open hand, thumb opposed, for the Phase 2 mass check
    (research/calcs/phase2_checks.py reads export/hand_parts.json). Fill = E: infill factor."""
    import json
    fp, fd = F.make_proximal(), F.make_distal()
    tp, td = thumb_links()
    rows = {"frame": (B["frame"], "palm", FRAME_FILL)}
    for d in DIGITS:
        rows[f"block_{d}"] = (B["blocks"][d], "palm", 0.7)
        pr, di = TR.posed(block_loc(d), fp, fd, 0, 0)
        rows[f"{d}_proximal"] = (pr, "links", 0.75)
        rows[f"{d}_distal"] = (di, "links", 0.75)
    for k, h in zip("ab", B["module_halves"]):
        rows[f"thenar_module_{k}"] = (h, "palm", 0.8)
    rows["carrier"] = (B["carriers"]["opposed"], "thumb_carrier", 0.8)
    loc = thumb_fork_loc(PHI["opposed"])
    pr, di = TR.posed(loc, tp, td, 0, 0, y_pip=P.THUMB_L_PROX)
    rows["thumb_proximal"], rows["thumb_distal"] = (pr, "links", 0.75), (di, "links", 0.75)
    for d, sh in B["sheaths"].items():                       # the part inside the hand (y > 0)
        inside = sh & box(-80, 80, 0.0, 120, -60, 60)
        rows[f"sheath_{d}"] = (inside, "PTFE", 1.0)
    data = {}
    for nm, (shp, mat, fill) in rows.items():
        c = shp.center()
        data[nm] = dict(volume_cm3=round(shp.volume / 1000, 3), centre=[round(c.X, 2), round(c.Y, 2), round(c.Z, 2)],
                        material=mat, fill=fill)
    with open(os.path.join(out, "hand_parts.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


# ================================================================== main
def main():
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    say("palm_layout_v0 — provisional layout check (study 12). Hand frame D-024; values from params/.")
    B = build()
    blk = B["block_shape"]
    for nm, shp in [("knuckle block", blk), ("frame", B["frame"]), ("thenar module", B["module"]),
                    ("carrier (opposed)", B["carriers"]["opposed"])]:
        bb = shp.bounding_box().size
        say(f"{nm:18s} volume {shp.volume / 1000:6.2f} cm3, valid {shp.is_valid}, solids {len(shp.solids())}, "
            f"bbox {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f}")
    say(f"  index block after the thumb clearance cut: valid {B['blocks']['index'].is_valid}, "
        f"{(blk.volume - B['blocks']['index'].volume):.1f} mm3 removed")
    say()
    route_table(B)
    say()
    say("Fingers (overlaps in mm3, 0 = clear):")
    worst, _, _ = finger_checks(B["blocks"], {"frame": B["frame"], "module": B["module"]})
    for d, (v, ab, fist) in worst.items():
        say(f"  {d:7s} 0-90 deg at both joints (15 deg grid) vs its block, the neighbouring blocks, frame, module: "
            f"worst {v:.2f} mm3{'' if ab is None else f' at {ab}'}; fist 90/85 {fist[0]:.1f}, 90/90 {fist[1]:.1f} mm3")
    say("  (at 90/90 the fingertip reaches 1.9 mm into the palm face: the palm stops the fist at ~90/87, as 04a's "
        "curled pose 90/85-86 assumes)")
    say()
    thumb_checks(B)
    say()
    wall_checks(B)
    tunnel_vs_cuts(B, B["tr"])
    channel_gaps(B)
    say()
    pin_stress()
    say()
    masses(B)
    for nm, shp in [("knuckle_block", blk), ("frame", B["frame"])]:
        export_step(shp, os.path.join(out, f"{nm}.step"))
    for s_, c in B["carriers"].items():
        export_step(c, os.path.join(out, f"carrier_{s_}.step"))
    export_step(Compound(list(B["sheaths"].values())), os.path.join(out, "sheaths.step"))
    export_step(B["blocks"]["index"], os.path.join(out, "block_index.step"))   # the others = knuckle_block
    # print poses: frame standing on its wrist face; blocks on their backs; module with the swing axis up
    export_stl(print_pose(B["frame"], Rot(90, 0, 0)), os.path.join(out, "frame_print.stl"))         # +Y up
    export_stl(print_pose(blk, Rot(180, 0, 0)), os.path.join(out, "knuckle_block_print.stl"))
    export_stl(print_pose(B["blocks"]["index"], Rot(180, 0, 0)), os.path.join(out, "knuckle_block_index_print.stl"))
    pl = split_plane(B["tr"])
    for k, (half, rot) in enumerate(zip(B["module_halves"], (Rot(0, 0, 0), Rot(180, 0, 0)))):
        nm = f"thenar_module_{'ab'[k]}"
        export_step(half, os.path.join(out, f"{nm}.step"))
        export_stl(print_pose(pl.to_local_coords(half), rot), os.path.join(out, f"{nm}_print.stl"))
    assemblies(B, out, tuple(TR.POSES) if "--poses" in sys.argv else ("open_opp",))
    parts_table(B, out)
    say(f"done in {time.time() - t0:.0f} s")
    with open(os.path.join(out, "layout_report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
