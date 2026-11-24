"""Drive test block v0 — one N20 gearmotor + spool for the Stage 1 one-finger rig.

PROVISIONAL TEST PIECE (built before the Phase 1 checkpoint and before any motor has been
measured). Motor sizes are the nominal GA12-N20 values in params/ (status DEFAULT): caliper
the real motors on arrival (T0), update params/N20, re-run this script, then print.

What it holds:
  * one N20 gearmotor in a cradle, gearbox face screwed to a face plate (2 × M1.6)
  * a printed spool pressed onto the 3 mm D-shaft; its outer end carries a Ø3 steel stub axle
    that turns in a 683ZZ bearing in a pillar, so the motor shaft only gives torque
    (DESIGN_RULES 13: the N20 shaft takes only 0.25–0.5 kgf of side load)
  * a 2 × 4 mm PTFE sheath socket on the line the tendon leaves the spool, so the sheath can
    run to cad/finger_v0's base block (a stand-in for the path through the wrist)
Two spools: spool_A (r = 3.0 mm at the tendon centreline, for the ≈1:150 motor) and
spool_B (r = 3.5 mm, for the ≈1:250 motor) — study 01.

Run:   uv run --no-project --python 3.12 --with build123d python cad/drive_v0/drive_v0.py
Frame: motor axis = X (gearbox face at x = 0, shaft toward +X); +Z up; base bottom at z = 0.
"""

import os
import sys

from build123d import (Align, Box, Compound, Cone, Cylinder, Plane, Pos, Rot, Solid, Vector,
                       export_step, export_stl)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
import odin_params as P  # noqa: E402

N = P.N20
BRG = P.BEARING_683
CL = 0.3                                   # cradle clearance around the motor body (per side)
BASE_T = 4.0
AXIS_Z = BASE_T + N["body_h"] / 2 + 4.0    # motor axis height: keeps the spool flanges well clear of the base
FACE_T = 2.5                               # face plate thickness (x = 0 .. 2.5)
SHAFT_END = N["shaft_len"]                 # shaft tip at x = 10
SPOOL_X0 = FACE_T + 0.5                    # spool starts 0.5 mm clear of the face plate
FLANGE_D, FLANGE_T = 11.0, 1.2              # Ø11: the 45° print cone then leaves a real cylinder to wind on
WIND_W = 5.0                               # flange-to-flange width; ≥ 2.3 mm of it is cylindrical
HUB_D = 7.0
STUB_D = P.PIN_D                           # Ø3 steel dowel = stub axle in the 683ZZ
STUB_SOCKET_L = 4.0
PILLAR_GAP = 1.0                           # spool hub end -> bearing pillar
WIND_X = SPOOL_X0 + FLANGE_T + 1.2         # tendon line: on the cylindrical part of both spools
BASE_W, BASE_YC = 44.0, 4.0                # base plate: y from BASE_YC - 22 to BASE_YC + 22
BASE_HOLE_INSET = 3.0 + P.SCREW_CLEAR["M3"] / 2   # 4 x M3 clearance holes: hole edge 3 mm from the base edges
HANG_SLOT_W = 4.0                          # hanging slot through the base under the winding (T2/T3)
HANG_SLOT_EXTRA = 2.5                      # ... from -(r + 2.5) to +(r + 2.5), r = the larger spool radius


def x_cyl(r, length, x0, y=0.0, z=AXIS_Z):
    """Cylinder along X from x0 to x0+length."""
    return Pos(x0, y, z) * Rot(0, 90, 0) * Cylinder(r, length, align=(Align.CENTER, Align.CENTER, Align.MIN))


def rod(radius, p0, p1):
    a, b = Vector(*p0), Vector(*p1)
    d = b - a
    return Solid.make_cylinder(radius, d.length, Plane(origin=a, z_dir=d.normalized()))


def d_bore(length, x0, offset=0.0):
    """3 mm D-shaft cutter along X (flat at the top), grown by `offset` (coupon row C)."""
    d = N["shaft_d"] + offset
    flat_from_centre = (N["shaft_flat"] + offset) - d / 2
    c = x_cyl(d / 2, length, x0)
    keep = Pos(x0 + length / 2, 0, AXIS_Z - d / 2 + (flat_from_centre + d / 2) / 2) * Box(
        length + 0.2, d + 1, flat_from_centre + d / 2)
    return c & keep


def make_spool(r_tendon, d_offset=-0.05):
    """Spool for a tendon-centreline radius r_tendon. Printed upright (outer end down)."""
    core_r = r_tendon - P.TENDON_D / 2
    x = SPOOL_X0
    s = x_cyl(FLANGE_D / 2, FLANGE_T, x)                                    # inner flange
    s += x_cyl(core_r, WIND_W, x + FLANGE_T)                                # winding core
    # outer flange with a 45° cone on its inner side (prints without support when upright)
    xo = x + FLANGE_T + WIND_W
    cone_len = FLANGE_D / 2 - core_r
    s += Pos(xo, 0, AXIS_Z) * Rot(0, 90, 0) * Cone(core_r, FLANGE_D / 2, cone_len,
                                                    align=(Align.CENTER, Align.CENTER, Align.MAX))
    s += x_cyl(FLANGE_D / 2, FLANGE_T, xo)
    x_hub = xo + FLANGE_T
    hub_len = max(SHAFT_END + 0.5 - x_hub, 0) + STUB_SOCKET_L + 0.6
    s += x_cyl(HUB_D / 2, hub_len, x_hub)
    spool_end = x_hub + hub_len
    s -= d_bore(SHAFT_END - SPOOL_X0 + 0.01, SPOOL_X0 - 0.01, d_offset)      # press onto the D-shaft
    s -= x_cyl((STUB_D + P.CLEAR_PIN_PRESS) / 2, STUB_SOCKET_L, spool_end - STUB_SOCKET_L)
    # tendon anchor: radial hole through the core at mid-winding, plus an M2 grub-screw-free
    # design: tie a knot on the far side and take >= 3 wraps before loading (Rev design rule)
    xm = WIND_X
    s -= rod(0.6, (xm, 0, AXIS_Z - core_r - 1), (xm, 0, AXIS_Z + core_r + 1))
    return s, spool_end


def base_holes(x_min, x_max):
    """(x, y) of the 4 base-corner M3 clearance holes (drive frame)."""
    y0, y1 = BASE_YC - BASE_W / 2, BASE_YC + BASE_W / 2
    i = BASE_HOLE_INSET
    return ((x_min + i, y0 + i), (x_max - i, y0 + i), (x_min + i, y1 - i), (x_max - i, y1 - i))


def make_block(spool_end):
    L0 = -(N["gearbox_len"] + N["motor_len"])            # motor can rear at x = -24
    pillar_x0 = spool_end + PILLAR_GAP
    pillar_t = BRG["B"] + 2.0
    x_min, x_max = L0 - 4.0, pillar_x0 + pillar_t
    base = Pos((x_min + x_max) / 2, BASE_YC, BASE_T / 2) * Box(x_max - x_min, BASE_W, BASE_T)
    # 4 x M3 clearance holes in the corners: the rig (cad/stage1_rig_v0) screws the drive down through them
    for hx, hy in base_holes(x_min, x_max):
        base -= Pos(hx, hy, BASE_T / 2) * Cylinder(P.SCREW_CLEAR["M3"] / 2, BASE_T + 2)
    # hanging slot under the winding: a tendon hangs straight down from either side of the spool (T2/T3)
    hs = max(P.SPOOL_R_OPTIONS) + HANG_SLOT_EXTRA
    base -= Pos(WIND_X, 0, BASE_T / 2) * Box(HANG_SLOT_W, 2 * hs, BASE_T + 2)
    # motor cradle: walls either side of the body from the can rear to the face plate
    w_in, h_in = N["body_w"] + 2 * CL, N["body_h"] + 2 * CL
    cradle = Pos(L0 / 2, 0, (BASE_T + AXIS_Z + h_in / 2) / 2) * Box(-L0, w_in + 6.0, AXIS_Z + h_in / 2 - BASE_T)
    cradle -= Pos(L0 / 2, 0, AXIS_Z) * Box(-L0 + 0.1, w_in, h_in)              # body pocket
    cradle -= Pos(L0 / 2, 0, AXIS_Z + h_in / 2) * Box(-L0 + 0.1, w_in, h_in)   # open top (drop in)
    # zip-tie slots across the cradle
    for xs in (L0 + 4.0, -6.0):
        cradle -= Pos(xs, 0, BASE_T + 1.0) * Box(3.0, w_in + 8.0, 2.0)
    # face plate with gearbox-boss hole and 2 × M1.6 clearance holes
    plate_h = AXIS_Z + 9.0
    face = Pos(FACE_T / 2, 0, plate_h / 2) * Box(FACE_T, 22.0, plate_h)
    face -= x_cyl(2.6, FACE_T + 1, -0.5)                                       # gearbox boss Ø5.2
    for yy in (-N["face_screw_pitch"] / 2, N["face_screw_pitch"] / 2):
        face -= x_cyl(0.95, FACE_T + 1, -0.5, y=yy)                            # M1.6 clearance
    # bearing pillar with a 683ZZ pocket (press) on the motor axis
    pillar = Pos(pillar_x0 + pillar_t / 2, 0, plate_h / 2) * Box(pillar_t, 18.0, plate_h)
    pillar -= x_cyl(BRG["D"] / 2 + P.CLEAR_TUBE_PRESS / 2, BRG["B"], pillar_x0)  # bearing pocket
    pillar -= x_cyl(BRG["D"] / 2 - 1.0, pillar_t + 1, pillar_x0 - 0.5)          # through hole (push-out)
    # tendon exit: tangent at the spool bottom, toward +Y, into a 4 mm PTFE sheath socket
    xm = WIND_X
    sock_y0 = 14.0
    socket = Pos(xm, sock_y0 + 6.0, (BASE_T + AXIS_Z) / 2 + 2.0) * Box(10.0, 12.0, AXIS_Z - BASE_T + 4.0)
    blk = base + cradle + face + pillar + socket
    return blk, xm, sock_y0, (x_min, x_max)


def tendon_cut(blk, r_tendon, xm, sock_y0):
    z_t = AXIS_Z - r_tendon
    sheath = P.PTFE_LARGE_OD + P.CLEAR_TUBE_PRESS
    blk -= rod(sheath / 2, (xm, sock_y0 + 2.0, z_t), (xm, sock_y0 + 13.0, z_t))   # sheath socket, 11 deep
    blk -= rod(0.75, (xm, 0, z_t), (xm, sock_y0 + 2.5, z_t))                       # tendon lead-in
    return blk


def motor_dummy():
    """Grey stand-in for the motor (NOT printed), for renders and fit checks."""
    m = Pos(-(N["gearbox_len"] + N["motor_len"]) / 2, 0, AXIS_Z) * Box(
        N["gearbox_len"] + N["motor_len"], N["body_w"], N["body_h"])
    m += Pos(-(N["gearbox_len"] + N["motor_len"]) - N["encoder_len"] / 2, 0, AXIS_Z) * Box(
        N["encoder_len"], N["body_w"], N["body_h"])
    m += x_cyl(N["shaft_d"] / 2, N["shaft_len"], 0)
    return m


def build_all():
    spool_a, end_a = make_spool(P.SPOOL_R_OPTIONS[0])
    spool_b, end_b = make_spool(P.SPOOL_R_OPTIONS[1])
    spool_end = max(end_a, end_b)
    blk, xm, sock_y0, _ = make_block(spool_end)
    # one socket at the larger radius; the 3.0 mm spool's tendon enters 0.5 mm higher (fine
    # through the 1.5 mm lead-in) — a second, shimmed socket is not worth it for a test rig
    blk = tendon_cut(blk, P.SPOOL_R_OPTIONS[1], xm, sock_y0)
    stub = x_cyl(STUB_D / 2, (spool_end - (end_b - STUB_SOCKET_L)) + PILLAR_GAP + BRG["B"],
                 end_b - STUB_SOCKET_L)
    return blk, spool_a, spool_b, stub, motor_dummy()


def upright(spool):
    """Spool print pose: axis vertical, outer (hub) end down."""
    s = Rot(0, -90, 0) * spool
    bb = s.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * s


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    blk, spool_a, spool_b, stub, motor = build_all()
    for name, shp in (("drive_block", blk), ("spool_A_r3.0", spool_a), ("spool_B_r3.5", spool_b)):
        bb = shp.bounding_box().size
        print(f"{name:13s} volume {shp.volume / 1000:6.2f} cm3, valid {shp.is_valid}, solids "
              f"{len(shp.solids())}, bbox {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f}")
        export_step(shp, os.path.join(out, f"{name}.step"))
    x_min, x_max = make_block(max(make_spool(r)[1] for r in P.SPOOL_R_OPTIONS))[3]
    hs = max(P.SPOOL_R_OPTIONS) + HANG_SLOT_EXTRA
    print("base x %.1f .. %.1f, y %.1f .. %.1f; M3 clearance holes (Ø%.1f) at %s" % (
        x_min, x_max, BASE_YC - BASE_W / 2, BASE_YC + BASE_W / 2, P.SCREW_CLEAR["M3"],
        ", ".join("(%.1f, %.1f)" % h for h in base_holes(x_min, x_max))))
    print("hanging slot: x %.1f ± %.1f, y ± %.1f, through the base" % (WIND_X, HANG_SLOT_W / 2, hs))
    for name, shp in (("motor", motor), ("spool_B", spool_b), ("stub", stub)):
        v = (blk & shp).volume
        print(f"  overlap block / {name}: {v:.3f} mm3")
    export_stl(blk, os.path.join(out, "drive_block_print.stl"))
    export_stl(upright(spool_a), os.path.join(out, "spool_A_r3.0_print.stl"))
    export_stl(upright(spool_b), os.path.join(out, "spool_B_r3.5_print.stl"))
    export_step(Compound([blk, spool_b, stub, motor]), os.path.join(out, "assembly_spoolB.step"))
    export_step(motor, os.path.join(out, "motor_dummy.step"))
    export_step(stub, os.path.join(out, "stub_axle.step"))
    print("exported to", out)
