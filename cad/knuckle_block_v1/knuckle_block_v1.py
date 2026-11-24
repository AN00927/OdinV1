"""Knuckle block v1: the real knuckle block (x4 in the hand, x1 on the Stage 1 rig).

PROVISIONAL (Phase 3). One finger's MCP fork, made from cad/palm_layout_v0's layout block with every
interface kept where it was (outline, shelf notch, insert positions, sheath socket position and depth,
tendon line, wire port), so the palm frame still fits. It holds:
  * the MCP fork: two lugs and a Ø3 x 18 steel dowel pressed through both (the proximal's tongue turns
    on it), the flexion relief in front of the palm face, the hyperextension stop wall for the heel;
  * the tendon channel with a 1 x 2 PTFE liner at the fork end, and the 2 x 4 PTFE finger sheath's
    socket in the rear face (the sheath stops on the socket floor);
  * the MCP return cord's adjustable end: an M3 countersunk screw on the centreline at Y_ANCHOR. The
    cord lies in a groove that matches finger_v2's MCP lane, wraps the screw and is pinched by its head
    in a 90 deg conical seat (which is also the 45 deg roof when the block prints on its back);
  * 2 x M3 heat-set inserts from the palm side (screws come up through the frame's shelf or the rig);
  * the fingertip-sensor wire port: a cross slot from the cord groove, then a tunnel to the rear face.
Fastener holes come from params (SCREW_PILOT, CSK_HEAD_D, INSERT_HOLE): DEFAULT until the coupon.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/knuckle_block_v1/knuckle_block_v1.py
Exports to cad/knuckle_block_v1/export/: knuckle_block.step (finger frame) and knuckle_block_print.stl
(on its back). Prints the checks: validity, mass, the interface table against palm_layout_v0, walls,
the sheath socket floor, and finger_v2's motion (add --no-check to skip the motion grid).
Importing this module builds nothing.

Frame: the finger frame of finger_v2 (MCP pin = X axis through the origin, finger +Y, back +Z).
"""

import math
import os
import sys

from build123d import Align, Box, Cone, Cylinder, GeomType, Line, Pos, ThreePointArc, export_step, export_stl

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
for _sub in ("params", os.path.join("cad", "finger_v2")):
    _p = os.path.join(_repo, _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import odin_params as P  # noqa: E402
import finger_v2 as F  # noqa: E402

# ------------------------------------------------------------------ interface (identical to palm_layout_v0)
ZP = P.MCP_PIN_DORSAL_OFFSET                     # pin height in the hand frame (+2.1)
Z_LO = -P.PALM_THICKNESS / 2 - ZP                # block palm face, block frame (-15.1)
Z_HI = P.PALM_THICKNESS / 2 - ZP                 # block back face (+10.9)
BW, BB = P.BLOCK_W, P.BLOCK_BACK
SHELF_T = 3.5                                    # frame shelf under the block's rear (palm side)
Z_NOTCH = Z_LO + SHELF_T                         # block underside where it sits on the shelf (-11.6)
Y_NOTCH = -(F.LINER_L - F.RELIEF_MCP_Y) - 1.0    # notch runs from the rear face to here (-14.6)
Z_T = -P.R_MCP                                   # tendon line (block frame, -7.5)
SOCKET_D = P.PTFE_LARGE_OD + P.CLEAR_TUBE_PRESS  # 4.05: finger sheath socket
Y_SOCKET_FLOOR = -BB + P.BLOCK_SOCKET_DEPTH      # -18: the sheath stops on this floor
Y_ANCHOR = -22.0                                 # MCP return-cord anchor screw (M3, vertical, from the back)
Z_CORD = F.Z_TOP - F.CORD_DEPTH                  # cord groove floor (4.3), = finger_v2's MCP lane
INSERT_D, INSERT_L = P.INSERT_HOLE[P.BLOCK_SCREW]   # M3 heat-set insert hole (DEFAULT until the coupon)
BLOCK_INSERTS = ((-6.0, -23.0), (6.0, -23.0))    # (x, y): from the palm side, through the shelf
WIRE_PORT = (6.5, 6.5, 2.5)                      # (x, z, dia): sensor-wire tunnel to the rear face (its floor
                                                 # sits 0.95 above the cord groove's, no knife-edge step)
WIRE_Y0 = -9.0                                   # it starts at a cross slot from the cord groove
GROOVE_FRONT = 7.0                               # the cord groove runs from the anchor to here (over the lugs' bevel)

# ------------------------------------------------------------------ anchor screw (new in v1: sizes from params)
ANCHOR_SCREW = "M3"
ANCHOR_SCREW_L = 6.0                             # M3 x 6 countersunk (overall length, head included)
ANCHOR_PILOT_R = P.SCREW_PILOT[ANCHOR_SCREW] / 2              # 1.25
ANCHOR_HEAD_R = P.CSK_HEAD_D[ANCHOR_SCREW] / 2                # 3.0
ANCHOR_SEAT_R = ANCHOR_HEAD_R + F.SEAT_EXTRA_R               # 3.1: seat top, then straight up to the back face
Z_ANCHOR_SEAT = Z_CORD - F.SEAT_BELOW_FLOOR                  # 3.8: cone bottom, at the pilot radius
Z_ANCHOR_HEAD = Z_ANCHOR_SEAT + ANCHOR_HEAD_R - ANCHOR_PILOT_R   # head top when fully seated (no cord)
Z_ANCHOR_PILOT = Z_ANCHOR_HEAD - ANCHOR_SCREW_L - F.PILOT_BELOW_TIP   # straight pilot ends here, then a 45° point

DOWEL_L = 18.0                                   # Ø3 x 18 knuckle dowel, pressed through both lugs (block width 19.2)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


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


def block_tools():
    """Every cut of the block by name (finger frame). make_block() subtracts them all; the checks
    measure walls between them."""
    a = (Align.CENTER, Align.CENTER, Align.MIN)
    slot_y0 = -(F.R_TONGUE1 + F.SLOT_BACK)
    t = {
        "notch": box(-BW, BW, -BB - 1, Y_NOTCH, Z_LO - 1, Z_NOTCH),                    # sits on the frame shelf
        "relief": Pos(0, (F.RELIEF_MCP_Y + 8) / 2, (F.RELIEF_Z_MCP - 40) / 2) * Box(
            BW + 2, 8 - F.RELIEF_MCP_Y, 40 + F.RELIEF_Z_MCP),
        "fork_slot": F.fork_slot(F.R_TONGUE1),
        "pin": F.x_teardrop(F.PIN_PRESS / 2, 40, 0, 0),                                 # Ø3 dowel, pressed in both lugs
        "channel": F.rod_td(F.CH / 2, (0, slot_y0 + 1, Z_T), (0, Y_SOCKET_FLOOR - 0.5, Z_T)),
        "liner": F.rod_td(F.LINER_D / 2, (0, F.RELIEF_MCP_Y, Z_T), (0, F.RELIEF_MCP_Y - F.LINER_L, Z_T)),
        "socket": F.y_teardrop(SOCKET_D / 2, -BB - 1, Y_SOCKET_FLOOR, 0, Z_T),       # finger sheath stops on its floor
        # MCP return cord: open groove on the back from the slot to the anchor screw (finger_v2's MCP lane:
        # same width, same floor height); the cord wraps the screw
        "cord_groove": box(-F.CORD_W / 2, F.CORD_W / 2, Y_ANCHOR, GROOVE_FRONT, Z_CORD, Z_HI + 1),
    }
    # anchor: M3 countersunk; its 90 deg head pinches the cord in a conical seat, which is also a 45 deg
    # roof when the block prints on its back (a flat counterbore floor would need support)
    h = ANCHOR_SEAT_R - ANCHOR_PILOT_R
    e = 0.01                                   # cones run on 0.01 at 45°: no sub-layer ledge where cuts join
    anchor = Pos(0, Y_ANCHOR, Z_ANCHOR_SEAT) * Cone(ANCHOR_PILOT_R, ANCHOR_SEAT_R + e, h + e, align=a)
    anchor += Pos(0, Y_ANCHOR, Z_ANCHOR_SEAT + h) * Cylinder(ANCHOR_SEAT_R, Z_HI + 1 - Z_ANCHOR_SEAT - h, align=a)
    anchor += Pos(0, Y_ANCHOR, Z_ANCHOR_PILOT) * Cylinder(ANCHOR_PILOT_R, Z_ANCHOR_SEAT - Z_ANCHOR_PILOT + e, align=a)
    anchor += Pos(0, Y_ANCHOR, Z_ANCHOR_PILOT - ANCHOR_PILOT_R) * Cone(0.0, ANCHOR_PILOT_R + e, ANCHOR_PILOT_R + e, align=a)
    t["anchor"] = anchor
    # sensor wire: cross slot from the cord groove (teardrop floor, 45 deg roof when printing), then a
    # tunnel to the rear face (the frame's gallery)
    wx, wz, wd = WIRE_PORT
    t["wire_slot"] = box(0, wx + wd / 2 - 0.2, WIRE_Y0 - wd / 2 + 0.2, WIRE_Y0 + wd / 2 - 0.2, wz, Z_HI + 1)
    t["wire_cross"] = F.x_teardrop(wd / 2, wx + 0.5, WIRE_Y0, wz, x0=(wx - 0.5) / 2)
    t["wire_tunnel"] = F.y_teardrop(wd / 2, -BB - 1, WIRE_Y0, wx, wz)
    for i, (x, y) in enumerate(BLOCK_INSERTS):                                     # M3 inserts, from the palm side
        t[f"insert_{i}"] = Pos(x, y, Z_NOTCH + INSERT_L / 2 - 0.01) * Cylinder(INSERT_D / 2, INSERT_L)
    return t


def make_block():
    """One knuckle block in the finger frame (MCP pin = X axis through the origin, finger +Y, back +Z)."""
    b = block_profile()
    for tool in block_tools().values():
        b -= tool
    return b


def print_pose(part):
    """On its back (back face on the bed), like the finger links."""
    return F.print_pose(part)


# ------------------------------------------------------------------ checks
def interface_table(block):
    """Interface numbers against palm_layout_v0 (imported here only: it is heavy to build, light to import)."""
    sys.path.insert(0, os.path.join(_repo, "cad", "palm_layout_v0"))
    import palm_layout_v0 as PL
    names = ("ZP", "Z_LO", "Z_HI", "BW", "BB", "SHELF_T", "Z_NOTCH", "Y_NOTCH", "Z_T", "SOCKET_D",
             "Y_SOCKET_FLOOR", "Y_ANCHOR", "Z_CORD", "INSERT_D", "INSERT_L", "BLOCK_INSERTS", "WIRE_PORT", "WIRE_Y0")
    print(f"  {'value':16s} {'palm_layout_v0':>22s} {'knuckle_block_v1':>22s}")
    same = True
    for n in names:
        a, b = getattr(PL, n), globals()[n]
        ok = (a == b) if isinstance(a, tuple) else abs(a - b) < 1e-9
        same &= ok
        print(f"  {n:16s} {str(a if isinstance(a, tuple) else round(a, 3)):>22s} "
              f"{str(b if isinstance(b, tuple) else round(b, 3)):>22s}  {'same' if ok else 'DIFFERENT'}")
    print(f"  finger helpers: CH {PL.F.CH:.3f}/{F.CH:.3f}, LINER_D {PL.F.LINER_D}/{F.LINER_D}, CORD_W "
          f"{PL.F.CORD_W}/{F.CORD_W}, R_LUG_BASE {PL.F.R_LUG_BASE}/{F.R_LUG_BASE}, PIN_PRESS {PL.F.PIN_PRESS}/{F.PIN_PRESS}")
    old = PL.make_block()
    d_old, d_new = old - block, block - old
    bbs = [d.bounding_box() for d in (d_old, d_new) if d.volume > 1e-4]
    print(f"  volume v0 {old.volume:.1f}, v1 {block.volume:.1f} mm³; only in v0 {d_old.volume:.2f}, "
          f"only in v1 {d_new.volume:.2f} mm³")
    for nm, d in (("only in v0", d_old), ("only in v1", d_new)):
        if d.volume > 1e-4:
            bb = d.bounding_box()
            print(f"    {nm}: x {bb.min.X:.2f}..{bb.max.X:.2f}, y {bb.min.Y:.2f}..{bb.max.Y:.2f}, "
                  f"z {bb.min.Z:.2f}..{bb.max.Z:.2f}")
    return same


def outside_of(y0=-BB - 5, z0=Z_LO - 5, z1=Z_HI + 5):
    """The space outside the block's outer form (profile minus notch, relief and fork slot), limited to
    y > y0 and z0 < z < z1: for measuring a cavity's wall to the outside away from the face it opens on."""
    t = block_tools()
    outer = block_profile() - t["notch"] - t["relief"] - t["fork_slot"]
    big = box(-BW, BW, y0, 15, z0, z1)
    return big - outer


def check_walls():
    t = block_tools()
    pairs = [("insert_0", "socket"), ("insert_1", "socket"), ("insert_0", "anchor"), ("insert_1", "anchor"),
             ("anchor", "socket"), ("anchor", "channel"), ("anchor", "wire_tunnel"), ("anchor", "wire_slot"),
             ("wire_tunnel", "cord_groove"), ("wire_slot", "anchor"), ("wire_tunnel", "socket"),
             ("insert_1", "wire_tunnel"), ("channel", "wire_tunnel")]
    for a, b in pairs:
        d = t[a].distance_to(t[b])
        print(f"  {a:12s} to {b:12s} {d:5.2f} mm{'' if d >= P.MIN_WALL - 1e-6 else '   < MIN_WALL'}")
    # walls to the outside, leaving out the face each cavity is meant to open on
    for k, region, opens in (("socket", dict(y0=-BB + 0.5), "rear face"), ("wire_tunnel", dict(y0=-BB + 0.5), "rear face"),
                             ("insert_0", dict(z0=Z_NOTCH + 0.5), "palm side"), ("insert_1", dict(z0=Z_NOTCH + 0.5), "palm side"),
                             ("anchor", dict(z1=Z_HI - 0.5), "back face")):
        d = t[k].distance_to(outside_of(**region))
        print(f"  {k:12s} to outside     {d:5.2f} mm (opens on the {opens}){'' if d >= P.MIN_WALL - 1e-6 else '   < MIN_WALL'}")
    print(f"  anchor: groove floor {Z_CORD:.2f}, seat cone {Z_ANCHOR_SEAT:.2f} (Ø{2 * ANCHOR_PILOT_R:.2f}) to "
          f"{Z_ANCHOR_SEAT + ANCHOR_SEAT_R - ANCHOR_PILOT_R:.2f} (Ø{2 * ANCHOR_SEAT_R:.1f}), head top seated "
          f"{Z_ANCHOR_HEAD:.2f}, M3 x {ANCHOR_SCREW_L:.0f} tip {Z_ANCHOR_HEAD - ANCHOR_SCREW_L:.2f}, pilot to "
          f"{Z_ANCHOR_PILOT:.2f} + point to {Z_ANCHOR_PILOT - ANCHOR_PILOT_R:.2f}")


def check_socket_floor(block, force=None):
    """Area of the sheath socket's floor (CAD face) and the sheath end's bearing stress on it."""
    force = P.TENDON_PULL_PEAK if force is None else force
    faces = [f for f in block.faces() if f.geom_type == GeomType.PLANE and abs(f.center().Y - Y_SOCKET_FLOOR) < 0.3
             and abs(f.normal_at().Y) > 0.99 and abs(f.center().Z - Z_T) < 1.0]
    area = sum(f.area for f in faces)
    ring = math.pi / 4 * (P.PTFE_LARGE_OD ** 2 - P.PTFE_LARGE_ID ** 2)        # the sheath's own end ring
    print(f"  socket floor annulus (CAD face, Ø{SOCKET_D} teardrop minus the Ø{F.CH:.2f} channel): {area:.2f} mm²")
    print(f"  sheath end ring {P.PTFE_LARGE_OD} x {P.PTFE_LARGE_ID}: {ring:.2f} mm², all on the floor (channel "
          f"r {F.CH / 2:.2f} + teardrop cap {F.TD_CAP * F.CH / 2:.2f} < sheath bore r {P.PTFE_LARGE_ID / 2})")
    print(f"  bearing stress at {force:.0f} N: {force / ring:.2f} MPa on the sheath ring "
          f"({force / area:.2f} MPa spread over the floor); holding (0.25 x): {0.25 * force / ring:.2f} MPa "
          f"(sustained limit {P.SUSTAINED_STRESS_MAX})")
    return area


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    block = make_block()
    bb = block.bounding_box()
    rho = P.DENSITY[P.MATERIAL["palm"]]
    print(f"knuckle block: volume {block.volume / 1000:.3f} cm3, valid {block.is_valid}, solids "
          f"{len(block.solids())}, bbox x {bb.min.X:.2f}..{bb.max.X:.2f}, y {bb.min.Y:.2f}..{bb.max.Y:.2f}, "
          f"z {bb.min.Z:.2f}..{bb.max.Z:.2f}")
    for fill in (0.45, 0.7):
        print(f"  mass {P.MATERIAL['palm']} at fill {fill:.2f}: {block.volume / 1000 * rho * fill:.1f} g "
              f"(solid {block.volume / 1000 * rho:.1f} g)")
    print(f"  dowel Ø{P.PIN_D} x {DOWEL_L:.0f} in a {BW} wide block: {(BW - DOWEL_L) / 2:.1f} mm short of each side face")
    export_step(block, os.path.join(out, "knuckle_block.step"))
    export_stl(print_pose(block), os.path.join(out, "knuckle_block_print.stl"))
    print("Interface against palm_layout_v0:")
    interface_table(block)
    print(f"Walls (MIN_WALL {P.MIN_WALL}):")
    check_walls()
    print("Sheath socket floor:")
    check_socket_floor(block)
    if "--no-check" not in sys.argv:
        print("finger_v2 motion against the block:")
        F.check_motion(block, F.make_proximal(), F.make_distal())
    print("exported to", out)
