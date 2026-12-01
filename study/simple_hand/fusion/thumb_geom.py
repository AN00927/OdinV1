"""Study hand: the thumb's 3D layout from params, in plain Python (shared by thumb_module.py and thumb_carrier.py).

Everything here is computed from params/odin_params.py (thumb_frame() and the THUMB_* / THENAR_* values) in the
HAND frame (D-024: +X little finger, +Y fingertips, +Z back of the hand), in mm. Fusion can't dimension these
points from a sketch plane (they lie off it), so the part scripts place them as locked sketch points; change
params/ and re-run to move them.

Words used (as cad/thumb_v1):
- swing axis u: the axis the carrier turns on, through the pivot P0; t = mm along it from P0 (negative = into the
  palm).
- psi: angle round the swing axis (0 = toward the palm face, +90 = toward the thumb side), at the opposed stop.
- the fork frame (= the finger links' frame): origin on the thumb's MCP pin, x along the pin, y along the open
  thumb, z toward the back of the thumb.
"""

import math

import _common as C
from _common import vadd, vcross, vdot, vunit


def axes(stop="opposed"):
    """P0, u, the psi directions, the mount-screw directions and the fork frame at a click-stop."""
    P = C.P
    tf = P.thumb_frame(stop)
    P0, u = tf["P0"], vunit(tf["u"])
    zdn = (0.0, 0.0, -1.0)
    ds = vunit(vadd(zdn, u, -vdot(zdn, u)))          # psi 0: toward the palm face (thumb_rig_v0 DS)
    yax = vcross(u, ds)                              # psi 90: toward the thumb side

    def ax(psi):
        a = math.radians(psi)
        return vadd(tuple(math.cos(a) * c for c in ds), yax, math.sin(a))
    g = {"P0": P0, "u": u, "ds": ds, "yax": yax, "ax": ax}
    g["d"] = ax(P.THENAR_MOUNT_PSI)                  # mount screws: from the insert toward the head
    g["sd"] = ax(P.THENAR_MOUNT_PSI - 90.0)          # in the axial plane, square to the screws
    g["T"] = lambda t: vadd(P0, u, t)                # point on the swing axis at t
    # fork frame (thumb MCP pin), as cad/palm_layout_v0 thumb_fork_loc
    g["mcp"] = tf["mcp"]
    g["fx"] = vunit(tf["pin"])
    g["fy"] = vunit(tf["open_dir"])
    g["fz"] = vcross(g["fx"], g["fy"])
    g["e"] = vunit(tf["e"])
    g["m"] = vunit(vadd(g["e"], u, -vdot(g["e"], u)))   # square to u, toward the MCP pin (the carrier's own plane)
    return g


def fork_point(g, y, z, x=0.0):
    """Hand-frame point at fork-frame (x, y, z)."""
    return vadd(vadd(vadd(g["mcp"], g["fx"], x), g["fy"], y), g["fz"], z)


def to_fork(g, p):
    d = vadd(p, g["mcp"], -1.0)
    return vdot(d, g["fx"]), vdot(d, g["fy"]), vdot(d, g["fz"])


def trim(g):
    """THUMB_MODULE_TRIM as a plane: (unit normal, foot point, two in-plane directions), hand frame."""
    ps, b, dist = C.P.THUMB_MODULE_TRIM
    ps, b = math.radians(ps), math.radians(b)
    n = vadd(vadd(tuple(math.cos(ps) * math.cos(b) * c for c in g["ds"]),
                  g["yax"], math.sin(ps) * math.cos(b)), g["u"], math.sin(b))
    foot = vadd(g["P0"], n, dist)
    t1 = vunit(vadd(g["u"], n, -vdot(g["u"], n)))
    return n, foot, t1, vcross(n, t1)


def tunnel_tip(g):
    """The thumb sheath's stop in the frame (tip) and the free tendon's direction from it to idler 1 (q, on the
    swing axis at THUMB_IDLER1_T): the same construction as study palm_frame.thumb_points()."""
    P = C.P
    wx, wz = P.WRIST_TENDON_XZ["thumb"]
    W = (wx, 0.0, wz)
    q = g["T"](P.THUMB_IDLER1_T)
    Y = (0.0, 1.0, 0.0)
    rel = vadd(q, W, -1.0)
    lat = vadd(rel, Y, -rel[1])
    e2 = vunit(lat)
    L, R = P.SHEATH_LEAD, P.SHEATH_BEND_R_MIN
    a, b = rel[1] - L, math.sqrt(vdot(lat, lat)) - R
    th = math.atan2(b, a) + math.asin(R / math.hypot(a, b))
    h = vadd(tuple(math.cos(th) * c for c in Y), e2, math.sin(th))
    return vadd(q, h, -P.THUMB_FREE_TO_IDLER), q, h


def pulley_tangent(g):
    """G0 (the tendon leaves the swing axis, THUMB_G0_T) and the point where the tendon meets the pulley's groove
    circle (radius THUMB_SECTOR_R round the MCP pin, in the fork's x = 0 plane), hand frame."""
    P = C.P
    G0 = g["T"](P.THUMB_G0_T)
    _, gy, gz = to_fork(g, G0)
    R = P.THUMB_SECTOR_R
    D = math.hypot(gy, gz)
    a = math.atan2(gz, gy) + math.acos(R / D)        # the tangent on the far (back) side of the pulley
    return G0, fork_point(g, R * math.cos(a), R * math.sin(a))


def shared_params():
    """User parameters the module and the carrier both use (same names and values in both designs)."""
    param, local = C.param, C.local
    for n in ("THUMB_SPIGOT_D", "THUMB_SPIGOT_CLEAR", "THUMB_SPIGOT_BACK_T", "THUMB_BOSS_FACE_T",
              "THUMB_COLLAR_R", "THUMB_COLLAR_PLAY", "THUMB_SPLAY", "THUMB_TILT"):
        param(n, unit="deg" if n in ("THUMB_SPLAY", "THUMB_TILT") else "mm")
    for i, a in enumerate("XYZ"):
        param("THUMB_PIVOT", key=i, as_name=f"THUMB_PIVOT_{a}")
    local("RING_OD", "2 * THUMB_COLLAR_R", "retaining ring outside diameter = the real partial collar's (R 6.5)")
    local("RING_ID", "THUMB_SPIGOT_D - 1.4 mm", "retaining ring bore = the spigot's groove (0.7 deep); "
          "a bought ring (e-clip style) until one is chosen (T0)", tag="DEFAULT")
    local("RING_W", "1 mm", "retaining ring thickness; until one is chosen (T0)", tag="DEFAULT")
    local("RING_INSET", "0.5 mm", "the ring's groove starts this far in from the spigot's back end")
    local("RING_T0", "THUMB_SPIGOT_BACK_T + RING_INSET", "the ring's back face (t along the swing axis)")
