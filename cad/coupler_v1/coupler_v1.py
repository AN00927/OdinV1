"""Coupler v1: joins a finger tendon to its drive tendon in the forearm's wrist bay (D-032).

PROVISIONAL (Phase 3). A small printed clevis (a U-shaped holder) with a steel pin across its slot.
Both tendon loops drop into the slot from above, the finger's crimped loop from the hand end and the
drive tendon's loop from the comb end, and the pin goes through both. To take the hand off, push the
pin out with a 1.5 mm hex key and lift the loops out. x5 in the forearm, x1 on the Stage 1 rig.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/coupler_v1/coupler_v1.py
Exports to cad/coupler_v1/export/: coupler.step (coupler frame), coupler_print.stl (standing on its
bottom, slot up), pin.step, coupler_with_loops.step (pin + both loops + crimp sleeves, for renders).

Coupler frame: pin axis = X axis through the origin; the tendon line runs along Y through the origin
(the pin centre is on the tendon line, because each loop's two strands leave the pin top and bottom
and meet again on the line); +Y = hand side (finger loop and its crimp), -Y = comb side (drive loop);
+Z = up = the slot's open side.
"""

import math
import os
import sys

from build123d import (Align, Axis, Box, Compound, Cylinder, Line, Plane, Pos, Rot, Solid, ThreePointArc,
                       Torus, Vector, Wire, chamfer, export_step, export_stl, extrude, fillet, make_face)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
import odin_params as P  # noqa: E402

# ------------------------------------------------------------------ sizes
L = P.COUPLER_L                       # 5.0 along the tendon
W = P.COUPLER_W                       # 4.0 across
PIN_D, PIN_L = P.COUPLER_PIN          # steel dowel Ø2 x 5
PIN_HOLE = PIN_D + P.CLEAR_PIN_PRESS  # press fit (DEFAULT until the coupon)
SLOT_W = 1.4                          # both loops side by side: 2 x 0.47 = 0.94 wide
FLOOR_T = 0.8                         # slot floor (>= 0.8 wall below the loops)
LOOP_T = 2 * P.TENDON_D               # a doubled 0.47 mm loop under the pin (both loops stacked, worst case)
LOOP_GAP = 0.6                        # ... with this much to the slot floor
TOP_WALL = 0.8                        # wall above the pin hole's teardrop roof
TD_CAP = 1.15                         # teardrop roofs cut flat at 1.15 x radius (rule 18a, as finger_v1)
PIN_Z = FLOOR_T + LOOP_T + LOOP_GAP + PIN_HOLE / 2      # pin centre above the coupler's bottom
H = PIN_Z + TD_CAP * PIN_HOLE / 2 + TOP_WALL            # body height (≈ 5.3)
Z0 = -PIN_Z                           # body bottom in the coupler frame
CORNER_R = 0.8                        # vertical corners rounded
TOP_R = 0.4                           # top outer edges rounded
BOT_C = 0.4                           # bottom edges chamfered (bed side)
SLOT_C = 0.2                          # slot's top lips chamfered: loops drop in without catching
CRIMP = P.CRIMP_SLEEVE                # finger loop crimp: on the hand side, against the body
KNOT = P.DRIVE_LOOP_KNOT              # drive tendon: knotted loop (no crimp), the knot just outside the comb-side end
STACK = CRIMP["L"] + L + KNOT         # rigid length that travels in the bay (must equal COUPLER_STACK)
LOOP_R = PIN_D / 2 + P.TENDON_D / 2   # tendon centreline radius round the pin
LOOP_X = 0.3                          # loop centrelines either side of the slot's middle (display)


# ------------------------------------------------------------------ helpers (also used by cad/stage1_rig_v0)
def td_edges(r, cap=TD_CAP):
    """Outline (local 2D) of a teardrop hole: circle r, 45 deg roof toward local +y, cut flat at cap x r."""
    s, h = r / math.sqrt(2), cap * r
    w = r * math.sqrt(2) - h
    return [Line((-s, s), (-w, h)), Line((-w, h), (w, h)), Line((w, h), (s, s)),
            ThreePointArc((s, s), (0, -r), (-s, s))]


def td_rod(r, p0, p1, cap=TD_CAP):
    """Teardrop hole between two points on a horizontal line, roof toward +Z (up when printing upright)."""
    a, b = Vector(*p0), Vector(*p1)
    d = (b - a).normalized()
    xd = Vector(0, 0, 1).cross(d)                  # local +y = d x xd = +Z
    pl = Plane(origin=a, x_dir=xd, z_dir=d)
    return extrude(pl * make_face(Wire(td_edges(r, cap))), amount=(b - a).length)


def rod(radius, p0, p1):
    a, b = Vector(*p0), Vector(*p1)
    d = b - a
    return Solid.make_cylinder(radius, d.length, Plane(origin=a, z_dir=d.normalized()))


# ------------------------------------------------------------------ parts
def make_coupler():
    b = Pos(0, 0, Z0 + H / 2) * Box(W, L, H)
    b = fillet(b.edges().filter_by(Axis.Z), CORNER_R)
    b = chamfer(b.edges().group_by(Axis.Z)[0], BOT_C)
    b = fillet(b.edges().group_by(Axis.Z)[-1], TOP_R)
    # slot: full length, open on top
    b -= Pos(0, 0, FLOOR_T + Z0 + (H - FLOOR_T + 1) / 2) * Box(SLOT_W, L + 2, H - FLOOR_T + 1)
    lips = [e for e in b.edges().filter_by(Axis.Y) if e.center().Z > Z0 + H - 0.01 and abs(e.center().X) < W / 2 - 0.5]
    b = chamfer(lips, SLOT_C)
    # pin hole across both walls: teardrop, roof up (prints standing); press fit, drill Ø2 after printing
    b -= td_rod(PIN_HOLE / 2, (-W, 0, 0), (W, 0, 0))
    return b


def make_pin():
    return rod(PIN_D / 2, (-PIN_L / 2, 0, 0), (PIN_L / 2, 0, 0))


def loop(side, x, crimp_l=CRIMP["L"], knot=False):
    """Display model of one tendon loop round the pin (side +1 = runs toward +Y). The finger loop has a crimp
    sleeve starting at the body's end face; the drive loop (knot=True) a knot KNOT long there. Not printed."""
    r = P.TENDON_D / 2
    t = Rot(0, 90, 0) * Torus(LOOP_R, r)                          # ring about the X axis
    t &= Pos(0, -side * 5, 0) * Box(4, 10, 10)                    # keep the half on the far side of the pin
    y_c = side * L / 2                                            # crimp starts at the body's end
    parts = [Pos(x, 0, 0) * t]
    for zs in (1, -1):
        parts.append(rod(r, (x, 0, zs * LOOP_R), (x, y_c, zs * (CRIMP["id"] / 2 - r))))
    if knot:
        crimp_l = KNOT
        sleeve = rod(3 * r, (x, y_c, 0), (x, y_c + side * crimp_l, 0))       # knot: ≈ 3 strands thick
    else:
        sleeve = rod(CRIMP["od"] / 2, (x, y_c, 0), (x, y_c + side * crimp_l, 0)) - rod(
            CRIMP["id"] / 2, (x, y_c - side, 0), (x, y_c + side * (crimp_l + 1), 0))
    tail = rod(r, (x, y_c + side * crimp_l, 0), (x, y_c + side * (crimp_l + 6), 0))
    return Compound(parts + [sleeve, tail])


def print_pose(part):
    """Standing on its bottom, slot up: the coupler frame moved so the bottom is at z = 0."""
    return Pos(0, 0, -Z0) * part


def overlap(a, b):
    try:
        v = (a & b).volume
    except Exception:
        return 0.0
    return v if v > 1e-4 else 0.0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    c, pin = make_coupler(), make_pin()
    fl, dl = loop(+1, -LOOP_X), loop(-1, +LOOP_X, knot=True)
    bb = c.bounding_box()
    print(f"coupler: volume {c.volume:.1f} mm3, valid {c.is_valid}, solids {len(c.solids())}, "
          f"bbox {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} (W x L x H)")
    print(f"pin centre {PIN_Z:.2f} above the bottom; pin hole Ø{PIN_HOLE:.2f}, teardrop roof top "
          f"{PIN_Z + TD_CAP * PIN_HOLE / 2:.2f}; wall above it {H - PIN_Z - TD_CAP * PIN_HOLE / 2:.2f}")
    print(f"under the pin: {PIN_Z - PIN_HOLE / 2 - FLOOR_T:.2f} to the floor = doubled loop {LOOP_T:.2f} + "
          f"{PIN_Z - PIN_HOLE / 2 - FLOOR_T - LOOP_T:.2f} gap; floor {FLOOR_T:.2f}")
    print(f"side walls {(W - SLOT_W) / 2:.2f} thick (W {W} - slot {SLOT_W}); pin {PIN_L} long sticks out "
          f"{(PIN_L - W) / 2:.2f} each side")
    print(f"stack finger crimp {CRIMP['L']} + body {L} + drive knot {KNOT} = {STACK} (params COUPLER_STACK {P.COUPLER_STACK})")
    assert abs(STACK - P.COUPLER_STACK) < 1e-9
    hole = P.BULKHEAD_TENDON_HOLE_D
    print(f"crimp sleeve OD {CRIMP['od']} vs bulkhead tendon hole Ø{hole}: {(hole - CRIMP['od']) / 2:.2f} per side "
          f"(round sleeve, DEFAULT, unverified T0)")
    for t in (1.2, 1.0, 0.9):     # a crimped sleeve flattens: same perimeter, stadium of thickness t
        w = (math.pi * CRIMP["od"] - math.pi * t) / 2 + t
        print(f"   crimped flat to {t:.1f} thick -> about {w:.2f} wide ({'passes' if w < hole - 0.1 else 'TIGHT'})")
    print(f"coupler body vs the hole: smallest section {min(W, H):.1f} > Ø{hole}: it can't be pulled through")
    print(f"overlaps: body/pin {overlap(c, pin):.4f} (press fit, 0 clearance), body/finger loop "
          f"{sum(overlap(c, s) for s in fl.solids()):.4f}, body/drive loop {sum(overlap(c, s) for s in dl.solids()):.4f} mm3")
    # load: both loops pull the pin in opposite directions at 40 N each
    T = P.TENDON_PULL_PEAK
    off = 2 * LOOP_X + P.TENDON_D        # worst offset: the loops pressed against opposite walls (0.6 + 0.47)
    arm = W - (W - SLOT_W) / 2           # between the wall mid-planes
    f_wall = T * off / arm
    print(f"load: pin shear {T / (math.pi * PIN_D ** 2 / 4):.1f} MPa; loops {off:.2f} apart -> couple "
          f"{T * off:.0f} N.mm -> {f_wall:.1f} N per wall -> bearing {f_wall / (PIN_D * (W - SLOT_W) / 2):.1f} MPa "
          f"(net pull on the body ≈ 0)")
    export_step(c, os.path.join(out, "coupler.step"))
    export_stl(print_pose(c), os.path.join(out, "coupler_print.stl"))
    export_step(pin, os.path.join(out, "pin.step"))
    export_step(Compound([c, pin, fl, dl]), os.path.join(out, "coupler_with_loops.step"))
    export_step(Compound([pin, fl, dl]), os.path.join(out, "pin_and_loops.step"))
    print("exported to", out)
