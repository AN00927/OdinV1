"""Test finger v0 — a printable finger on a small base block, for hand-pull tests.

PROVISIONAL TEST PIECE (built before the Phase 1 checkpoint). Not the final finger.
Purpose: print it right after the clearance coupon and, before any motor arrives,
pull the tendon by hand with a luggage scale to measure
  * tendon friction through the joints, with and without PTFE liner stubs (U6, T4)
  * whether the 2-joint finger curls the same way every time (U7)
  * pin fits, return-cord tension, joint stops.
Design: study 03 / D-014 (MCP + PIP steel-pin joints, DIP fixed at 20°, one palm-side
tendon, elastic return cord in a groove on the back). Every shared dimension comes
from params/odin_params.py.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/finger_v0/finger_v0.py
Exports to cad/finger_v0/export/: STEP per part in the finger frame, STL per part in print
orientation, and STEP assemblies posed at 0° / 45° / 90°. Inspect them in the build123d MCP
session with import_cad_file().

Frame (finger lying straight): MCP pin axis = X axis through the origin; the finger
points +Y; +Z = back of the finger (dorsal); palm side = -Z.

Parts:
  base_block   MCP fork + tendon exit (4 mm PTFE sheath socket) + cord anchor + clamp foot
  proximal     tongue at the MCP, fork at the PIP
  distal       tongue at the PIP, fixed 20° tip, tendon anchor, fingertip pad pocket
Print (see README for why): proximal on its back, distal on its side, base on its foot, with
tree supports from the build plate; drill the pin holes to size afterwards.
"""

import math
import os
import sys

from build123d import (Axis, Box, Compound, Cylinder, Plane, Pos, Rot, Solid, Vector, export_step,
                       export_stl, fillet)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
import odin_params as P  # noqa: E402

# ------------------------------------------------------------------ local derived values
W1 = P.FINGER_W_BASE                       # proximal width 15.2
D1 = P.FINGER_D_BASE                       # proximal depth 15.2
W2 = D2 = P.FINGER_D_PIP                   # distal unit section at the PIP, 14.0
W3 = D3 = P.FINGER_D_TIP                   # tip section, 12.7
LUG = P.KNUCKLE_LUG_T                      # 4.0
GAP = P.LUG_SIDE_GAP                       # 0.2 per side
TONGUE_W = W1 - 2 * LUG - 2 * GAP          # tongue width in a 15.2 mm fork: 6.8
PIN_RUN = P.PIN_D + P.CLEAR_PIN_RUNNING    # hole in a tongue (turns on the pin)
PIN_PRESS = P.PIN_D + P.CLEAR_PIN_PRESS    # hole in fork lugs (pin held)
CH = P.TENDON_D + P.TENDON_HOLE_EXTRA + 0.3   # tendon channel ≈ 1.4 (printed sideways, so a bit big)
LINER_D = P.PTFE_SMALL_OD + P.CLEAR_TUBE_PRESS  # counterbore for 1 × 2 mm PTFE liner stubs
LINER_L = 3.0
CORD_W, CORD_DEPTH = P.RETURN_CORD_D + 0.4, P.RETURN_CORD_D + 0.2   # open groove on the back

Z_MID1 = -P.MCP_PIN_DORSAL_OFFSET                     # proximal mid-depth: -2.1 below the MCP pin
Z_TOP = Z_MID1 + D1 / 2                               # back face (flat): +5.5
Z_BOT1 = Z_MID1 - D1 / 2                              # palm face at the MCP: -9.7
Z_PIP = Z_TOP - (D2 / 2 - P.PIP_PIN_DORSAL_OFFSET)    # PIP pin height so the backs are flush: -0.8
Y_PIP = P.FINGER_L_PROX                               # 25.4
R_TONGUE1 = 4.6                                       # MCP tongue end radius (tendon passes 2.9 below)
R_TONGUE2 = 4.5                                       # PIP tongue end radius (tendon passes 1.0 below)
R_LUG_BASE = 6.5                                      # base fork-lug end radius around the MCP pin
R_LUG_PROX = 6.0                                      # proximal fork-lug end radius around the PIP pin
Z_TENDON_MCP = -P.R_MCP                               # -7.5
Z_TENDON_PIP = Z_PIP - P.R_PIP                        # -6.3
# Flexion reliefs. A link bent 90° swings its palm face back to (its depth below the pin) behind
# the pin, so the part behind each joint must have no material there below the lug circles.
RELIEF_MCP_Y = -(D1 / 2 + P.MCP_PIN_DORSAL_OFFSET + 0.9)   # -10.6: base cut back this far
RELIEF_Z_MCP = -(R_LUG_BASE - 0.1)    # relief ceiling 0.1 mm above the lug bottom: no tangent face, and the
                                      # 2.05 mm liner counterbore round the tendon (top at -6.475) stays below it
RELIEF_PIP_Y = Y_PIP - (D2 / 2 + P.PIP_PIN_DORSAL_OFFSET + 0.7)   # 17.0: proximal cut back to here


def x_cyl(radius, length, y, z, x0=0.0):
    """Cylinder along X, centred at (x0, y, z)."""
    return Pos(x0, y, z) * Rot(0, 90, 0) * Cylinder(radius, length)


def rod(radius, p0, p1):
    """Solid cylinder between two points."""
    a, b = Vector(*p0), Vector(*p1)
    d = b - a
    return Solid.make_cylinder(radius, d.length, Plane(origin=a, z_dir=d.normalized()))


def rounded_box(w, length, d, y0, zc, r):
    """Box x∈±w/2, y∈[y0, y0+length], centred on z=zc, long (Y) edges rounded."""
    b = Pos(0, y0 + length / 2, zc) * Box(w, length, d)
    return fillet(b.edges().filter_by(Axis.Y), r)


def tongue(width, radius, y_end):
    """Joint tongue in the pin frame: rounded end (radius) about the pin at the origin, joined
    to a slab that reaches y_end inside the link body."""
    slab = Pos(0, y_end / 2, 0) * Box(width, y_end, 2 * radius)
    return slab + x_cyl(radius, width, 0, 0)


def stop_bridge(slot_y0, y_end, z0, z1, width):
    """Hyperextension stop: a bar across the fork slot, on the back side above the tongue."""
    return Pos(0, (slot_y0 + y_end) / 2, (z0 + z1) / 2) * Box(width, y_end - slot_y0, z1 - z0)


# ------------------------------------------------------------------ proximal link
def make_proximal(l_prox=None):
    """Proximal link. l_prox = MCP pin -> PIP pin (default FINGER_L_PROX; the thumb uses THUMB_L_PROX)."""
    y_pip = P.FINGER_L_PROX if l_prox is None else l_prox
    relief_pip_y = y_pip - (D2 / 2 + P.PIP_PIN_DORSAL_OFFSET + 0.7)
    y0 = R_LUG_BASE + 0.5                            # body starts clear of the base lugs (7.0)
    body = rounded_box(W1, y_pip - y0, D1, y0, Z_MID1, 2.5)
    body += x_cyl(R_LUG_PROX, W1, y_pip, Z_PIP)       # rounded fork end around the PIP pin
    slot_y0 = y_pip - (R_TONGUE2 + 1.0)
    body -= Pos(0, slot_y0 + 10, 0) * Box(TONGUE_W + 2 * GAP, 20, 40)
    body += stop_bridge(slot_y0, y_pip + R_LUG_PROX - 0.6, Z_PIP + R_TONGUE2 + 0.2, Z_TOP,
                        TONGUE_W + 2 * GAP + 0.2)
    body += tongue(TONGUE_W, R_TONGUE1, y0 + 2.0)
    body -= x_cyl(PIN_RUN / 2, 40, 0, 0)               # MCP: turns on the pin
    body -= x_cyl(PIN_PRESS / 2, 40, y_pip, Z_PIP)     # PIP: pin held in the lugs
    # tendon channel along the palm side, with liner counterbores at both ends
    y_exit = relief_pip_y
    body -= rod(CH / 2, (0, y0 - 1, Z_TENDON_MCP), (0, y_exit + 1, Z_TENDON_PIP))
    body -= rod(LINER_D / 2, (0, y0 - 1, Z_TENDON_MCP), (0, y0 + LINER_L, Z_TENDON_MCP))
    body -= rod(LINER_D / 2, (0, y_exit - LINER_L, Z_TENDON_PIP), (0, y_exit + 1, Z_TENDON_PIP))
    # flexion relief under the PIP (the bent distal unit swings in here)
    z_cut = Z_PIP - R_LUG_PROX
    body -= Pos(0, (relief_pip_y + y_pip + 8) / 2, (z_cut - 30) / 2) * Box(
        W1 + 1.0, y_pip + 8 - relief_pip_y, 30 + z_cut)
    # return-cord groove along the back
    y_end = y_pip + R_LUG_PROX
    body -= Pos(0, (y0 + y_end) / 2, Z_TOP) * Box(CORD_W, y_end - y0 + 2, 2 * CORD_DEPTH)
    return body


# ------------------------------------------------------------------ distal unit (PIP frame)
def make_distal(l_mid=None, l_tip=None, dip=None):
    """Distal unit. l_mid = PIP pin -> DIP crease, l_tip = crease -> tip end, dip = fixed tip curl (deg).
    Defaults: FINGER_L_MID, FINGER_L_TIP, FINGER_DIP_FIXED. The thumb uses a straight unit (dip 0)."""
    l_mid = P.FINGER_L_MID if l_mid is None else l_mid
    l_tip = P.FINGER_L_TIP if l_tip is None else l_tip
    dip = P.FINGER_DIP_FIXED if dip is None else dip
    y0 = R_LUG_PROX + 0.5                             # body starts clear of the proximal lugs (6.5)
    z_mid2 = -P.PIP_PIN_DORSAL_OFFSET                 # -0.7
    z_top2 = z_mid2 + D2 / 2                          # +6.3
    mid = rounded_box(W2, l_mid - y0, D2, y0, z_mid2, 2.5)
    # tip: own box with a rounded end, back face flush, rotated palm-ward about the DIP crease
    tip = rounded_box(W3, l_tip, D3, 0, 0, 2.5)
    end_edges = tip.edges().group_by(Axis.Y)[-1]
    tip = fillet(end_edges, 3.0)
    z_tip_c = z_top2 - D3 / 2
    dip_y, dip_z = l_mid, z_mid2
    tip = Pos(0, l_mid, z_tip_c) * tip
    tip = Pos(0, dip_y, dip_z) * Rot(-dip, 0, 0) * Pos(0, -dip_y, -dip_z) * tip
    knuckle = x_cyl(D3 / 2 + 0.3, W3, dip_y, dip_z + 0.3)   # fills the bend on the back
    body = mid + tip + knuckle
    body += tongue(TONGUE_W, R_TONGUE2, y0 + 2.0)
    body -= x_cyl(PIN_RUN / 2, 40, 0, 0)               # PIP: turns on the pin
    # tendon: enters under the tongue, runs along the palm side, anchors near the DIP
    z_t = -P.R_PIP
    y_anchor = l_mid - 4.0
    body -= rod(CH / 2, (0, y0 - 1, z_t), (0, y_anchor, z_t))
    body -= rod(LINER_D / 2, (0, y0 - 1, z_t), (0, y0 + LINER_L, z_t))
    body -= rod(CH / 2, (0, y_anchor, z_t), (0, y_anchor, z_top2 + 1))       # up to the back
    body -= Pos(0, y_anchor, z_top2) * Cylinder(2.2, 3.0)                    # knot pocket (glue)
    # return-cord groove on the back, jogging sideways to a straight through-hole beside the
    # tendon channel (2.2 mm wall between them); the knot sits in a counterbore on the palm face
    yc = l_mid - 9.0
    xc = 3.6
    body -= Pos(0, (y0 + yc) / 2 - 1, z_top2) * Box(CORD_W, yc - y0 + 2, 2 * CORD_DEPTH)
    body -= Pos(xc / 2, yc, z_top2) * Box(xc + CORD_W, CORD_W, 2 * CORD_DEPTH)
    z_palm2 = z_mid2 - D2 / 2
    body -= rod(CH / 2, (xc, yc, z_top2 + 1), (xc, yc, z_palm2 - 1))
    body -= Pos(xc, yc, z_palm2) * Cylinder(2.0, 4.0)                        # knot counterbore, 2 mm deep
    # fingertip pad pocket on the palm face of the tip, 8 mm from the end
    s = math.radians(dip)
    along = l_tip - 8.0
    palm_off = (z_tip_c - D3 / 2) - dip_z
    pad_y = dip_y + along * math.cos(s) + palm_off * math.sin(s)
    pad_z = dip_z - along * math.sin(s) + palm_off * math.cos(s)
    body -= Pos(0, pad_y, pad_z) * Rot(-dip, 0, 0) * Cylinder(
        P.FSR_POCKET_D / 2, 2 * P.FSR_POCKET_DEPTH)
    return body


# ------------------------------------------------------------------ base block (test fixture)
def make_base():
    length = 40.0
    blk = rounded_box(W1, length, D1, -length, Z_MID1, 2.0)
    blk += x_cyl(R_LUG_BASE, W1, 0, 0)                 # rounded fork-lug ends around the MCP pin
    slot_y0 = -(R_TONGUE1 + 1.0)
    blk -= Pos(0, slot_y0 + 10, 0) * Box(TONGUE_W + 2 * GAP, 20, 40)
    blk += stop_bridge(slot_y0, R_LUG_BASE - 0.5, R_TONGUE1 + 0.2, Z_TOP, TONGUE_W + 2 * GAP + 0.2)
    blk -= x_cyl(PIN_PRESS / 2, 40, 0, 0)              # MCP pin held in the base lugs
    # tendon: straight back to a 4 mm PTFE sheath socket in the rear face
    blk -= rod(CH / 2, (0, slot_y0 + 1, Z_TENDON_MCP), (0, -length - 1, Z_TENDON_MCP))
    # liner counterbore starts at the relief wall (starting 1 mm out left a 0.025 mm sliver in the relief ceiling)
    blk -= rod(LINER_D / 2, (0, RELIEF_MCP_Y, Z_TENDON_MCP), (0, RELIEF_MCP_Y - LINER_L, Z_TENDON_MCP))
    sheath_d = P.PTFE_LARGE_OD + P.CLEAR_TUBE_PRESS
    blk -= rod(sheath_d / 2, (0, -length - 1, Z_TENDON_MCP), (0, -length + 12, Z_TENDON_MCP))
    # return-cord groove on top, ending at an M3 anchor screw near the back
    blk -= Pos(0, (slot_y0 - length + 8) / 2, Z_TOP) * Box(CORD_W, slot_y0 + length - 8 + 2,
                                                          2 * CORD_DEPTH)
    blk -= Pos(0, -length + 6, Z_TOP - 6) * Cylinder(2.5 / 2, 12.5)          # M3 self-tap pilot
    # clamp foot on the palm side: 50 × 30 × 4 mm with two M3 clearance holes
    foot = Pos(0, -length + 15, Z_BOT1 - 2.0) * Box(50, 30, 4)
    foot -= Pos(-18, -length + 15, Z_BOT1 - 2.0) * Cylinder(1.7, 10)
    foot -= Pos(18, -length + 15, Z_BOT1 - 2.0) * Cylinder(1.7, 10)
    blk += foot
    # flexion relief under the MCP (the bent proximal link swings in here)
    z_cut = RELIEF_Z_MCP
    blk -= Pos(0, (RELIEF_MCP_Y + 8) / 2, (z_cut - 30) / 2) * Box(W1 + 1.0, 8 - RELIEF_MCP_Y, 30 + z_cut)
    return blk


def pose(proximal, distal, a_mcp, a_pip, y_pip=None):
    """Place the links with the MCP flexed a_mcp° and the PIP a_pip° (palm-ward). y_pip = the
    proximal link's pin spacing (default FINGER_L_PROX)."""
    y_pip = Y_PIP if y_pip is None else y_pip
    prox = Rot(-a_mcp, 0, 0) * proximal
    dist = Rot(-a_mcp, 0, 0) * Pos(0, y_pip, Z_PIP) * Rot(-a_pip, 0, 0) * distal
    return prox, dist


def print_pose(part, kind):
    """Rotate a part into its print orientation and drop it onto the bed (z = 0)."""
    if kind == "side":            # pin axes vertical, layers along the finger
        part = Rot(0, 90, 0) * part
    elif kind == "back":          # back (dorsal) face on the bed: fewest supports for the proximal
        part = Rot(180, 0, 0) * part
    bb = part.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part


def build_all():
    base_block = make_base()
    proximal = make_proximal()
    distal = make_distal()
    posed = {a: pose(proximal, distal, a, a) for a in (0, 45, 90)}
    return base_block, proximal, distal, posed


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    base_block, proximal, distal, posed = build_all()
    # Print orientations chosen from the printability check (README): proximal on its back,
    # distal on its side, base on its foot; tree supports touching the build plate only.
    parts = {"base_block": (base_block, "flat"), "proximal": (proximal, "back"),
             "distal": (distal, "side")}
    for name, (shape, kind) in parts.items():
        bb = shape.bounding_box().size
        print(f"{name:11s} volume {shape.volume / 1000:6.2f} cm3, valid {shape.is_valid}, "
              f"solids {len(shape.solids())}, bbox {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f}")
        export_step(shape, os.path.join(out, f"{name}.step"))
        export_stl(print_pose(shape, kind), os.path.join(out, f"{name}_print.stl"))
    for a, (pr, di) in posed.items():
        export_step(Compound([base_block, pr, di]), os.path.join(out, f"assembly_{a}deg.step"))
    print("exported to", out)
