"""Thumb test rig v0: a palm block with the index and middle knuckles and a keyed thumb socket,
plus swappable thumb "pose carriers", to test study 04a's thumb geometry with printed parts.

PROVISIONAL TEST PIECE (Phase 2). Not the final palm or thumb.
Purpose (U13): 04a found a thumb design that passes pinch, tripod and key grip, but only by margins
smaller than the model error. This rig answers, with real parts, whether the pads actually meet:
  * pinch  (opposed carrier, index closed by its tendon, middle curled)
  * tripod (opposed carrier, index + middle closed together)
  * key    (lateral carrier, index curled, thumb pressed onto the side of the index)
and how far off the thumb can be before a grip fails (carriers with the opposed click-stop 2 deg
either side of the 04a value).

How it works: each carrier is a rigid part with ONE thumb pose built in (pivot, axis, carrier bend,
twist, fork angle and click-stop angle from params, via params.thumb_frame()). Its D-shaped spigot
keys into the palm block's socket on the swing axis, so the pose is exactly the CAD pose. Swapping
carriers changes the pose. The thumb links are the finger_v1 links (support-free) at the thumb's
lengths; the thumb has no tendon in v0 and is posed by hand (drill its tongue holes to 3.0 mm so the
joints hold where you put them). Index and middle are ordinary finger_v1 fingers with tendons and
cords. Every fork stops its tongue's heel at the slot wall (finger_v1 hyperextension stop).

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/thumb_rig_v0/thumb_rig_v0.py
Exports to cad/thumb_rig_v0/export/: STEP per part in the hand frame, STL per part in print
orientation, and STEP assemblies of each test pose. Prints the CAD checks (overlaps, pad gaps).

Frame: the hand frame of params (D-024): +X toward the little finger, +Y toward the fingertips,
+Z back of the hand; the thumb side is -X.
"""

import math
import os
import sys

from build123d import (Align, Box, Compound, Cone, Cylinder, Location, Plane, Pos, Rot, Solid, Vector,
                       export_step, export_stl)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
sys.path.insert(0, os.path.join(_repo, "cad", "finger_v1"))
import odin_params as P  # noqa: E402
import finger_v1 as F  # noqa: E402

RAD = P.RADIAL


def V(t):
    return Vector(*t)


# ------------------------------------------------------------------ fingers in the hand frame
Z_PIN = 0.0 + P.MCP_PIN_DORSAL_OFFSET          # straight-finger centreline on the palm mid-plane (04a)
SLOT = {"index": 1.5, "middle": 0.5}            # finger slots toward the thumb side (04a FINGER_SLOT)
FINGERS = {nm: V((RAD * s * P.FINGER_PITCH, P.MCP_Y + P.MCP_Y_OFFSETS[nm], Z_PIN)) for nm, s in SLOT.items()}

# ------------------------------------------------------------------ palm block extent
X_RAD = RAD * P.PALM_WIDTH / 2                  # thumb-side edge of the 04a palm box (-42.25)
X_ULN = 1.0                                     # 3.15 mm of wall beyond the middle finger's lugs
Y_BACK = 32.0                                   # block stops here (the wrist end isn't needed)
Y_END = P.MCP_Y                                 # distal end of the palm box (91.8)
Z_PALM, Z_BACK = -P.PALM_THICKNESS / 2, P.PALM_THICKNESS / 2
PIN_BOSS_R = 4.0                                # material round the pin holes where the box ends

# ------------------------------------------------------------------ thumb socket and carriers
U = V(P.thumb_frame("opposed")["u"])            # swing axis (the same at every click-stop)
P0 = V(P.THUMB_PIVOT)
S_IF = 2.5                                      # hub/boss contact plane this far behind P0: the knuckle lugs
                                                # clear it by 1.7 mm (at 1.5 the palm's clearance cut came within
                                                # 0.14 mm of the boss face and the solid went invalid)
PI = P0 - U * S_IF
SPIGOT_R, SPIGOT_FLAT, SPIGOT_L = 4.0, 3.0, 11.0   # D-shaped key: Ø8, flat 3.0 from the axis
SOCKET_CLR = 0.15                               # per side (DEFAULT; tune from the coupon's slot fits)
SOCKET_DEPTH = 12.0
BOSS_R, BOSS_L = 9.5, 14.0
HUB_R, HUB_L = 8.0, 10.0                        # carrier body: a cylinder round the axis, trimmed
SEAT_R = HUB_R                                  # 45 deg conical seat: hub r 8 at the boss face -> spigot r 4,
SEAT_H = SEAT_R - SPIGOT_R                      # 4 mm deep; centres the carrier and prints without supports
SCREW_PILOT_D = 2.5                             # M3 self-tapping set screw onto the spigot's flat
ENVELOPE_GROW = 0.6                             # clearance cut into the palm round every carrier


def perp(v, axis):
    return (v - axis * v.dot(axis)).normalized()


DS = perp(V((0.0, 0.0, -1.0)), U)               # screw direction (toward the palm face) = flat normal
SOCKET_LOC = Location(Plane(origin=PI, x_dir=DS, z_dir=-U))   # local +Z runs into the palm along the axis

VARIANTS = {                                    # name: (click-stop, extra swing angle deg)
    "opp": ("opposed", 0.0),
    "opp_m2": ("opposed", -2.0),
    "opp_p2": ("opposed", +2.0),
    "lat": ("lateral", 0.0),
}

# thumb links: finger_v1 links at the thumb's lengths; the distal unit is straight (04a: no DIP)
THUMB_L_MID = 18.0                              # 14 mm section this long: room for the tendon knot pocket, cord
                                                # hole and their counterbores with ≥ 0.8 mm walls (16 left 0.2 mm);
                                                # the tip is straight, so the pad position doesn't depend on it
THUMB_L_TIP = P.THUMB_L_DIST - THUMB_L_MID      # 14.1, so pin -> tip end = THUMB_L_DIST


def fork_location(stop, dphi=0.0):
    """Thumb MCP fork frame (finger_v1 convention: pin axis X, open thumb +Y, back of the thumb +Z)."""
    phi = (P.THUMB_PHI_OPPOSED if stop == "opposed" else P.THUMB_PHI_LATERAL) + dphi
    tf = P.thumb_frame(stop, phi=phi)
    x, y = V(tf["pin"]), V(tf["open_dir"])
    return Location(Plane(origin=V(tf["mcp"]), x_dir=x, z_dir=x.cross(y))), tf


def d_solid(r, flat, length, z0=0.0):
    """D-shaped prism along local Z from z0: circle radius r with a flat at x = flat."""
    c = Pos(0, 0, z0) * Cylinder(r, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return c - Pos(flat + r, 0, z0 + length / 2) * Box(2 * r, 4 * r, length + 2)


def axis_cyl(r, z0, z1):
    """Cylinder on the swing axis between socket-local z0 and z1 (z > 0 = into the palm)."""
    return SOCKET_LOC * (Pos(0, 0, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)))


def make_carrier(stop, dphi=0.0):
    """One pose carrier: hub on the axis + the MCP fork at the variant's pose + the D-spigot."""
    loc, _ = fork_location(stop, dphi)
    hub = axis_cyl(HUB_R, -HUB_L, 0.0)                         # outside the palm, against the boss face
    lugs = loc * F.x_cyl(F.R_LUG_BASE, F.W1, 0, 0)
    body = hub + lugs
    # in front of the pin nothing but the lug circle (the thumb link body starts 7 mm out)
    front = loc * (Pos(0, 25, 0) * Box(60, 50, 60) - F.x_cyl(F.R_LUG_BASE, F.W1 + 2, 0, 0))
    body -= front
    # tongue clearance (finger_v1 tongue: flush with the link's back, heel behind the pin): the slot
    # runs from the stop wall (R_TONGUE1 + 1 behind the pin) forward, from the palm side (the tongue's
    # lower corner swings behind the pin past ~35 deg) up past the lug circle (the heel rises to 6.8 mm
    # from the pin as the thumb bends). The wall stops the heel just past straight.
    y0, y1, z0, z1 = -(F.R_TONGUE1 + F.SLOT_BACK), 14.0, -14.0, F.R_LUG_BASE + 1.0
    body -= loc * (Pos(0, (y0 + y1) / 2, (z0 + z1) / 2) * Box(F.SLOT_W, y1 - y0, z1 - z0))
    # flexion relief under the knuckle (as finger_v0's base block)
    z_cut = F.RELIEF_Z_MCP
    body -= loc * (Pos(0, (F.RELIEF_MCP_Y + 8) / 2, (z_cut - 30) / 2) * Box(F.W1 + 1.0, 8 - F.RELIEF_MCP_Y, 30 + z_cut))
    body -= loc * F.x_cyl(F.PIN_PRESS / 2, 40, 0, 0)          # MCP pin held in the carrier lugs
    # nothing behind the boss face except the key
    body -= axis_cyl(40.0, 0.0, 60.0)
    seat = SOCKET_LOC * Cone(SEAT_R, SPIGOT_R, SEAT_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    spigot = SOCKET_LOC * d_solid(SPIGOT_R, SPIGOT_FLAT, SPIGOT_L)
    return body + seat + spigot


def _sector_x(r, a0, a1, w):
    """Solid circular sector about the X axis: radius r, polar angles a0..a1 (deg, measured from +Y
    toward +Z, a1 - a0 < 180), width w along X."""
    big = 4 * r + 10
    cyl = Rot(0, 90, 0) * Cylinder(r, w)
    keep0 = Rot(a0, 0, 0) * Pos(0, 0, big / 2) * Box(w + 2, 2 * big, big)     # CCW side of the ray at a0
    keep1 = Rot(a1, 0, 0) * Pos(0, 0, -big / 2) * Box(w + 2, 2 * big, big)    # CW side of the ray at a1
    return cyl & keep0 & keep1


def knuckle_sweep(stop, dphi=0.0, g=ENVELOPE_GROW, c_max=None, reach=18.0):
    """Exact space the thumb's proximal link needs near its knuckle (its first `reach` mm, as a
    box) while it flexes 0..c_max deg about the MCP pin: the box at both ends of the swing plus the
    sector each corner sweeps. Cut from the palm (04a assumed the thenar shell houses this zone)."""
    c_max = P.THUMB_ROM_MCP[1] if c_max is None else c_max
    loc, _ = fork_location(stop, dphi)
    z0, z1 = F.Z_MID1 - F.D1 / 2 - g, F.Z_TOP + g
    w = F.W1 + 2 * g
    blk = Pos(0, reach / 2, (z0 + z1) / 2) * Box(w, reach, z1 - z0)
    sweep = blk + Rot(-c_max, 0, 0) * blk
    for y, z in ((0.0, z1), (reach, z1), (reach, z0), (0.0, z0)):       # corners; the pin is on edge y = 0
        th = math.degrees(math.atan2(z, y))
        sweep += _sector_x(math.hypot(y, z), th - c_max, th, w)
    return loc * sweep


def carrier_envelope(stop, dphi=0.0, g=ENVELOPE_GROW):
    """Slightly grown outline of a carrier, cut out of the palm so every carrier fits."""
    loc, _ = fork_location(stop, dphi)
    return axis_cyl(HUB_R + g, -HUB_L - g, 0.0) + loc * F.x_cyl(F.R_LUG_BASE + g, F.W1 + 2 * g, 0, 0)


# ------------------------------------------------------------------ palm block
def add_fork(palm, O, face_x, end_x):
    """Finger knuckle fork (finger_v1 base-block design) at MCP pin O. The pin hole enters at the
    block face x = face_x and ends (blind) at x = end_x, inside a boss so it is closed all round.
    No bar over the slot: the finger's heel stops against the slot wall, and rises above the
    finger's back as it bends, so the slot stays open to the palm's back."""
    loc = Pos(O.X, O.Y, O.Z)
    lug = loc * F.x_cyl(F.R_LUG_BASE, F.W1, 0, 0)
    palm += lug
    lo, hi = sorted((face_x, end_x))
    palm += Pos((lo + hi) / 2, O.Y, O.Z) * Rot(0, 90, 0) * Cylinder(PIN_BOSS_R, hi - lo)
    pin_x0 = face_x + (1.0 if face_x > end_x else -1.0)       # start the hole outside the face
    slot_y0 = -(F.R_TONGUE1 + F.SLOT_BACK)
    palm -= loc * F.fork_slot(F.R_TONGUE1)
    z_cut = F.RELIEF_Z_MCP
    palm -= loc * (Pos(0, (F.RELIEF_MCP_Y + 8) / 2, (z_cut - 40) / 2) * Box(F.W1 + 1.0, 8 - F.RELIEF_MCP_Y, 40 + z_cut))
    palm -= F.rod(F.PIN_PRESS / 2, (pin_x0, O.Y, O.Z), (end_x, O.Y, O.Z))
    # tendon: straight back under the pin to a 4 mm PTFE sheath socket in the back face
    zt = O.Z - P.R_MCP
    palm -= F.rod(F.CH / 2, (O.X, O.Y + slot_y0 + 1, zt), (O.X, Y_BACK - 1, zt))
    # liner counterbore starts at the relief wall (starting 1 mm out left a 0.025 mm sliver)
    palm -= F.rod(F.LINER_D / 2, (O.X, O.Y + F.RELIEF_MCP_Y, zt), (O.X, O.Y + F.RELIEF_MCP_Y - F.LINER_L, zt))
    sheath_d = P.PTFE_LARGE_OD + P.CLEAR_TUBE_PRESS
    palm -= F.rod(sheath_d / 2, (O.X, Y_BACK - 1, zt), (O.X, Y_BACK + 12, zt))
    # return cord: groove at the height of the finger's back groove, back to an M3 anchor screw
    z_cord = O.Z + F.Z_TOP - F.CORD_DEPTH
    y_anchor = O.Y - 26.0
    palm -= Pos(O.X, (O.Y + 6.5 + y_anchor) / 2, (z_cord + Z_BACK + 1) / 2) * Box(F.CORD_W, O.Y + 6.5 - y_anchor, Z_BACK + 1 - z_cord)
    palm -= Pos(O.X, y_anchor, (z_cord + Z_BACK + 1) / 2) * Cylinder(3.6, Z_BACK + 1 - z_cord)
    palm -= Pos(O.X, y_anchor, z_cord - 4.0) * Cylinder(2.5 / 2, 8.0)
    return palm


def make_palm():
    xs = sorted((X_RAD, X_ULN))
    palm = Pos((xs[0] + xs[1]) / 2, (Y_BACK + Y_END) / 2, 0) * Box(xs[1] - xs[0], Y_END - Y_BACK, Z_BACK - Z_PALM)
    # clamp tab on the back of the hand, at the wrist end: clamp it to a desk edge
    tab_y0, tab_y1 = Y_BACK - 30.0, Y_BACK + 2.0
    tab = Pos((xs[0] + xs[1]) / 2, (tab_y0 + tab_y1) / 2, Z_BACK - 3.0) * Box(xs[1] - xs[0], tab_y1 - tab_y0, 6.0)
    for x in (xs[0] + 10.0, xs[1] - 10.0):
        tab -= Pos(x, tab_y0 + 12.0, Z_BACK - 3.0) * Cylinder(1.7, 10)
    palm += tab
    ix, mx = FINGERS["index"], FINGERS["middle"]
    # pin holes: index from the thumb-side face, middle from the little-finger face; both blind,
    # ending 1 mm apart in the web between the two forks
    web = (ix.X + mx.X) / 2
    palm = add_fork(palm, ix, X_RAD, web + 0.5 * RAD)          # index hole stops 0.5 mm short of the web centre
    palm = add_fork(palm, mx, X_ULN, web - 0.5 * RAD)          # middle hole stops 0.5 mm past it the other way
    # thumb: clear every carrier, then the boss with the keyed socket and the set-screw pilot
    for stop, dphi in VARIANTS.values():
        palm -= carrier_envelope(stop, dphi)
        palm -= knuckle_sweep(stop, dphi)
    palm += axis_cyl(BOSS_R, 0.0, BOSS_L)
    palm -= SOCKET_LOC * d_solid(SPIGOT_R + SOCKET_CLR, SPIGOT_FLAT + SOCKET_CLR, SOCKET_DEPTH + 0.01, -0.01)
    palm -= SOCKET_LOC * (Pos(0, 0, -0.5) * Cone(SEAT_R + 0.5 + SOCKET_CLR, SPIGOT_R + SOCKET_CLR, SEAT_H + 0.5,
                                                align=(Align.CENTER, Align.CENTER, Align.MIN)))
    palm -= SOCKET_LOC * (Pos(0, 0, SOCKET_DEPTH / 2) * Rot(0, 90, 0)
                          * Cylinder(SCREW_PILOT_D / 2, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return palm


# ------------------------------------------------------------------ links and poses
def thumb_links():
    return (F.make_proximal(l_prox=P.THUMB_L_PROX),
            F.make_distal(l_mid=THUMB_L_MID, l_tip=THUMB_L_TIP, dip=0.0))


def finger_links():
    return F.make_proximal(), F.make_distal()


def pad_location(l_mid, l_tip, dip, back=8.0):
    """Pad point on the palm face of the tip, `back` mm from the tip end, in the distal-unit frame
    (finger_v1.make_distal), as a Location whose -Z points out of the pad. back = 8: the sensor
    pocket centre; back = 6: the pad point 04a used."""
    z_mid2 = -P.PIP_PIN_DORSAL_OFFSET
    z_top2 = z_mid2 + F.D2 / 2
    z_tip_c = z_top2 - F.D3 / 2
    s = math.radians(dip)
    along = l_tip - back
    palm_off = (z_tip_c - F.D3 / 2) - z_mid2
    y = l_mid + along * math.cos(s) + palm_off * math.sin(s)
    z = z_mid2 - along * math.sin(s) + palm_off * math.cos(s)
    return Pos(0, y, z) * Rot(-dip, 0, 0)


def chain_pad(base_loc, a, b, y_pip, pad_loc):
    """World pad point and outward pad normal for a digit posed at (a, b)."""
    loc = base_loc * Rot(-a, 0, 0) * Pos(0, y_pip, F.Z_PIP) * Rot(-b, 0, 0) * pad_loc
    p = loc.position
    q = (loc * Pos(0, 0, -1)).position
    return p, (q - p).normalized()


def posed(base_loc, prox, dist, a, b, y_pip=None):
    pr, di = F.pose(prox, dist, a, b, y_pip=y_pip)
    return base_loc * pr, base_loc * di


# 04a poses for the params design (research/trade-studies/04a, solved with the real fingertip shapes, R4.5;
# `python -I research/calcs/thumb_kinematics.py --check` prints them): thumb (c, d), index (a, b), middle (a, b)
CURLED = (90.0, 85.0)                           # curled finger: end of its MCP-first closing path
POSES = {
    "pinch": dict(carrier="opp", thumb=(14.0, 0.9), index=(80.2, 11.3), middle=CURLED),
    "tripod": dict(carrier="opp", thumb=(1.0, 0.1), index=(90.0, 13.6), middle=(90.0, 12.6)),
    "key": dict(carrier="lat", thumb=(60.0, 72.0), index=(90.0, 60.6), middle=CURLED),
    "open_opp": dict(carrier="opp", thumb=(0.0, 0.0), index=(0.0, 0.0), middle=(0.0, 0.0)),
    "open_lat": dict(carrier="lat", thumb=(0.0, 0.0), index=(0.0, 0.0), middle=(0.0, 0.0)),
}


def overlap(a, b):
    try:
        return (a & b).volume
    except Exception:                            # empty result
        return 0.0


def print_pose(part, rot):
    part = rot * part
    bb = part.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)

    print(f"Swing pivot P0 {tuple(round(c, 2) for c in (P0.X, P0.Y, P0.Z))}, axis {tuple(round(c, 3) for c in (U.X, U.Y, U.Z))}; "
          f"boss face {tuple(round(c, 2) for c in (PI.X, PI.Y, PI.Z))}; set screw points {tuple(round(c, 3) for c in (DS.X, DS.Y, DS.Z))}")
    palm = make_palm()
    carriers = {v: make_carrier(*VARIANTS[v]) for v in VARIANTS}
    t_prox, t_dist = thumb_links()
    f_prox, f_dist = finger_links()

    parts = {"palm_block": palm, "thumb_proximal": t_prox, "thumb_distal": t_dist}
    parts.update({f"carrier_{v}": c for v, c in carriers.items()})
    for name, shape in parts.items():
        bb = shape.bounding_box().size
        print(f"{name:16s} volume {shape.volume / 1000:6.2f} cm3, valid {shape.is_valid}, "
              f"solids {len(shape.solids())}, bbox {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f}")
        export_step(shape, os.path.join(out, f"{name}.step"))

    # ---- fit checks
    print("\nSpigot in socket: overlap with the palm "
          f"{overlap(palm, carriers['opp']):.3f} mm3 (carrier 'opp', must be 0)")
    for v, c in carriers.items():
        print(f"  carrier {v:7s} vs palm: {overlap(palm, c):7.3f} mm3")

    t_pad = pad_location(THUMB_L_MID, THUMB_L_TIP, 0.0)
    f_pad = pad_location(P.FINGER_L_MID, P.FINGER_L_TIP, P.FINGER_DIP_FIXED)
    t_pad6 = pad_location(THUMB_L_MID, THUMB_L_TIP, 0.0, back=6.0)
    f_pad6 = pad_location(P.FINGER_L_MID, P.FINGER_L_TIP, P.FINGER_DIP_FIXED, back=6.0)
    print("\nPose checks (overlaps in mm3; 0 = clear):")
    for pose_name, ps in POSES.items():
        stop, dphi = VARIANTS[ps["carrier"]]
        floc, _ = fork_location(stop, dphi)
        tp, td = posed(floc, t_prox, t_dist, *ps["thumb"], y_pip=P.THUMB_L_PROX)
        bodies = {"carrier": carriers[ps["carrier"]], "thumb_prox": tp, "thumb_dist": td}
        for nm in ("index", "middle"):
            fp, fd = posed(Pos(FINGERS[nm]), f_prox, f_dist, *ps[nm])
            bodies[f"{nm}_prox"], bodies[f"{nm}_dist"] = fp, fd
        hits = []
        for k, b in bodies.items():
            if k != "carrier":
                o = overlap(palm, b)
                if o > 0.01:
                    hits.append(f"palm/{k} {o:.1f}")
        names = list(bodies)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                if a.split("_")[0] == b.split("_")[0]:
                    continue                      # links of one digit share a pin
                o = overlap(bodies[a], bodies[b])
                if o > 0.01:
                    hits.append(f"{a}/{b} {o:.1f}")
        tpt, tn = chain_pad(floc, *ps["thumb"], P.THUMB_L_PROX, t_pad)
        ipt, inn = chain_pad(Pos(FINGERS["index"]), *ps["index"], P.FINGER_L_PROX, f_pad)
        mpt, mn = chain_pad(Pos(FINGERS["middle"]), *ps["middle"], P.FINGER_L_PROX, f_pad)
        tpt6, _ = chain_pad(floc, *ps["thumb"], P.THUMB_L_PROX, t_pad6)
        ipt6, _ = chain_pad(Pos(FINGERS["index"]), *ps["index"], P.FINGER_L_PROX, f_pad6)
        mpt6, _ = chain_pad(Pos(FINGERS["middle"]), *ps["middle"], P.FINGER_L_PROX, f_pad6)
        extra = ""
        if pose_name == "pinch":
            extra = (f"sensor-pocket centres {(tpt - ipt).length:.1f} mm apart (04a pad points "
                     f"{(tpt6 - ipt6).length:.1f}; model 2.9), facing "
                     f"{math.degrees(math.acos(max(-1, min(1, tn.dot(inn))))):.0f} deg apart (model 140)")
        elif pose_name == "tripod":
            mid = (ipt + mpt) * 0.5
            nm_ = (inn + mn).normalized()
            extra = (f"thumb pocket to index/middle midpoint {(tpt - mid).length:.1f} mm (04a pad points "
                     f"{(tpt6 - (ipt6 + mpt6) * 0.5).length:.1f}; model 3.7), facing "
                     f"{math.degrees(math.acos(max(-1, min(1, tn.dot(nm_))))):.0f} deg apart (model 147)")
        elif pose_name == "key":
            side_x = FINGERS["index"].X + RAD * F.W2 / 2
            extra = (f"thumb pocket centre {abs(tpt.X - side_x):.1f} mm from the index's thumb-side face "
                     f"(04a pad point {abs(tpt6.X - side_x):.1f}; model 2.8)")
        print(f"  {pose_name:9s} {'clear' if not hits else 'HITS: ' + ', '.join(hits)}"
              f"{'; ' + extra if extra else ''}")
        if not pose_name.startswith("open"):          # the open poses are checked but not exported (2.4 MB each)
            export_step(Compound([palm] + list(bodies.values())), os.path.join(out, f"assembly_{pose_name}.step"))

    # ---- print files
    export_stl(print_pose(palm, Rot(180, 0, 0)), os.path.join(out, "palm_block_print.stl"))
    export_stl(print_pose(t_prox, Rot(180, 0, 0)), os.path.join(out, "thumb_proximal_print.stl"))
    export_stl(print_pose(t_dist, Rot(180, 0, 0)), os.path.join(out, "thumb_distal_print.stl"))   # on its back
    for v, c in carriers.items():
        # spigot axis vertical, spigot pointing down: the key prints round and true
        c_up = Location(Plane(origin=PI, x_dir=DS, z_dir=U)).inverse() * c
        export_stl(print_pose(c_up, Rot(0, 0, 0)), os.path.join(out, f"carrier_{v}_print.stl"))
    print("\nexported to", out)
