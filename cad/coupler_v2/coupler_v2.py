"""Coupler v2: the tendon coupler with a pull-tab pin, for the tool-free mechanical release (Phase 3).

PROVISIONAL (brief notes/briefs/2026-11-26_mechanical-release.md, job R1). Same printed clevis as coupler_v1 (both tendon
loops drop into a slot open on top; a steel Ø2 pin goes through both), but the pin is longer (Ø2 x 6) and carries a
printed PC pull tab on its outer end. To release a finger: hook the tab's ring and pull it STROKE (3.0 mm) along the pin.
The pin's tip leaves the slot, both loops are free, and the coupler lifts out with the pin still held in its near wall.
x5 in the forearm's wrist bay, x1 on the Stage 1 rig.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/coupler_v2/coupler_v2.py
Exports to cad/coupler_v2/export/: coupler.step (body, coupler frame), pin_tab.step (pin + tab at home), tab.step,
pin.step, coupler_with_loops.step (body + pin + tab + both loops), coupler_pulled.step (pin + tab pulled), and the print
STLs coupler_print.stl (standing on its bottom, slot up) and tab_print.stl (flat). Importing builds nothing.

Coupler frame (as coupler_v1): pin axis = X through the origin; tendon line along Y through the origin; +Y = hand side
(finger loop and its crimp), -Y = comb side (drive loop and its knot); +Z = the slot's open side. The tab is built on the
-X side (side -1); side +1 is its mirror image, which is the same printed tab flipped over (it is symmetric about z = 0).
The bay placement (tendon lines from params, roll and side per digit from COUPLER_DIGITS) is in frame(); it repeats
forearm_wrist_v1.tendon_line() so that forearm_wrist_v1 can import this file without a circular import (bay_check.py
asserts the two agree).
"""

import math
import os
import sys

from build123d import (Axis, Box, Compound, Line, Location, Plane, Polygon, Pos, Rectangle, Rot, Solid, ThreePointArc, Torus,
                       Vector, Wire, Circle, chamfer, export_step, export_stl, extrude, fillet, make_face, make_hull, mirror)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
import odin_params as P  # noqa: E402

CP = P.COUPLER_PULL
DIGITS = ("thumb", "index", "middle", "ring", "little")

# ------------------------------------------------------------------ sizes
L = P.COUPLER_L                       # 5.0 along the tendon
W = P.COUPLER_W                       # 4.0 across
PIN_D, PIN_L = CP["pin"]              # Ø2 x 6
NEAR_HOLE, FAR_HOLE, TAB_HOLE = CP["near_hole"], CP["far_hole"], CP["tab_hole"]
STROKE = CP["stroke"]
SLOT_W = 1.4                          # both loops side by side: 2 x 0.47 = 0.94 wide
WALL_T = (W - SLOT_W) / 2             # 1.3 each side
FLOOR_T = 0.8                         # slot floor
LOOP_T = 2 * P.TENDON_D               # a doubled 0.47 loop under the pin (both loops stacked, worst case)
LOOP_GAP = 0.13                       # ... still clear of the floor. coupler_v1 had 0.6 here; reviewed for v2 (brief option 2):
                                      # under tension the strands hug the pin, so the floor only has to clear them, and at
                                      # assembly two strands lying stacked on the floor (top 0.94 up) still leave the pin's
                                      # path 0.13 clear; a single strand on the floor leaves 0.6. Body 0.47 lower than v1
TOP_WALL = 0.8                        # wall above the pin holes' teardrop roofs
TD_CAP = 1.15                         # teardrop roofs cut flat at 1.15 x radius (rule 18a)
PIN_Z = FLOOR_T + LOOP_T + LOOP_GAP + PIN_D / 2         # 2.87: pin centre above the body's bottom (v1: 3.34)
ROOF = TD_CAP * PIN_D / 2                               # 1.15: both holes' roofs end here above the pin centre
H = PIN_Z + ROOF + TOP_WALL                              # 4.82 (v1: 5.29)
Z0 = -PIN_Z
CORNER_R, TOP_R, BOT_C, SLOT_C = 0.8, 0.4, 0.4, 0.2     # as v1
BOT_BEVEL = 1.3                       # 45 deg bevel along both bottom long edges (leg, mm): index and middle meet body to body
                                      # near the comb; this keeps them >= 0.5 apart at +-10 deg roll. It leaves >= 0.33 under the
                                      # far hole's mouth (no load path: the pin bears along the tendon)
CRIMP = P.CRIMP_SLEEVE
KNOT = P.DRIVE_LOOP_KNOT
STACK = CRIMP["L"] + L + KNOT                           # 12 (= COUPLER_STACK)
LOOP_R = PIN_D / 2 + P.TENDON_D / 2
LOOP_X = 0.3
KNOT_R = 1.5 * P.TENDON_D             # knot stand-in radius (about 3 strands thick, as v1)
# tab
TAB_T = CP["tab_t"]
TAB_R_HOLE = CP["tab_hole_d"] / 2
TAB_R_OUT = TAB_R_HOLE + CP["tab_rim"]
TAB_GRIP = CP["tab_grip"]
TAB_BORE_WALL = 0.8                   # tab wall round the pin bore, in the tab's plane
TAB_X0 = -W / 2                       # the tab's boss face = the body's near face (the pin's home stop)
TAB_FRONT = CP["tab_front"]
PIN_X = (TAB_X0 - TAB_GRIP, W / 2)    # pin from the tab's outer boss face to flush with the far face
HOLE_TO_BORE = 0.8                    # wall between the ring hole and the pin bore
# no-tab digits (COUPLER_DIGITS ring end 0): a plain flush pin, pushed out with a 1.5 mm hex key (as coupler_v1)
PLAIN_PIN_D, PLAIN_PIN_L = CP["plain_pin"]   # Ø2 x 4, flush with both faces of the 4.0 body
PLAIN_HOLE = CP["plain_hole"]                # both walls: drill Ø2.0 (snug / press, as coupler_v1)
PUSH = STROKE                                # push the pin this far toward its exit side: its trailing end 0.3 past the
                                             # slot, 1.0 still held in the exit wall (the same 3.0 as the pull stroke)


def ring_centre():
    """Ring hole centre (coupler frame, side -1) from the rules: front edge at TAB_FRONT; HOLE_TO_BORE to the bore; the
    ring's outside clear of the body's rounded plan corner and of the crimp sleeve."""
    yh = TAB_FRONT - TAB_R_OUT
    need_bore = TAB_R_HOLE + TAB_HOLE / 2 + HOLE_TO_BORE           # to the bore's end point (x0 - grip, 0)
    xb = TAB_X0 - TAB_GRIP - math.sqrt(max(0.0, need_bore ** 2 - yh ** 2))
    cx, cy = -W / 2 + CORNER_R, L / 2 - CORNER_R                    # body's plan corner centre (-1.2, 1.7)
    need_c = TAB_R_OUT + CORNER_R
    xc = cx - math.sqrt(max(0.0, need_c ** 2 - (yh - cy) ** 2))
    xk = -CRIMP["od"] / 2 - 0.3 - TAB_R_OUT                         # 0.3 to the crimp sleeve
    return min(xb, xc, xk), yh


RING_XY = ring_centre()
assert abs(RING_XY[0] - CP["tab_ring_xy"][0]) < 0.01 and abs(RING_XY[1] - CP["tab_ring_xy"][1]) < 0.01, \
    f"params COUPLER_PULL tab_ring_xy {CP['tab_ring_xy']} != derived {RING_XY}"
TAB_X_MIN = RING_XY[0] - TAB_R_OUT    # the tab's outer edge (side -1): -8.78


# ------------------------------------------------------------------ helpers
def td_edges(r, cap=TD_CAP):
    """Outline (local 2D) of a teardrop hole: circle r, 45 deg roof toward local +y, cut flat at cap x r."""
    s, h = r / math.sqrt(2), cap * r
    w = r * math.sqrt(2) - h
    return [Line((-s, s), (-w, h)), Line((-w, h), (w, h)), Line((w, h), (s, s)),
            ThreePointArc((s, s), (0, -r), (-s, s))]


def td_rod(r, p0, p1, up=Vector(0, 0, 1), cap=TD_CAP):
    """Teardrop hole from p0 to p1 (a horizontal line), roof toward `up`."""
    a, b = Vector(*p0), Vector(*p1)
    d = (b - a).normalized()
    pl = Plane(origin=a, x_dir=up.cross(d), z_dir=d)
    return extrude(pl * make_face(Wire(td_edges(r, cap))), amount=(b - a).length)


def rod(radius, p0, p1):
    a, b = Vector(*p0), Vector(*p1)
    d = b - a
    return Solid.make_cylinder(radius, d.length, Plane(origin=a, z_dir=d.normalized()))


def _side(part, side):
    return part if side < 0 else mirror(part, Plane.YZ)


# ------------------------------------------------------------------ parts (coupler frame)
def make_coupler(side=-1, plain=False):
    """The printed body. Near wall (tab side) snug hole, far wall running hole; both teardrops, roof up (prints standing).
    The body itself is symmetric: the same print serves both sides, drilled Ø2.0 on the tab side and Ø2.2 on the other.
    plain=True: the no-tab body (index): both walls PLAIN_HOLE (snug / press) for the flush pin that a hex key pushes out."""
    b = Pos(0, 0, Z0 + H / 2) * Box(W, L, H)
    b = fillet(b.edges().filter_by(Axis.Z), CORNER_R)
    b = chamfer(b.edges().group_by(Axis.Z)[0], BOT_C)
    b = fillet(b.edges().group_by(Axis.Z)[-1], TOP_R)
    if BOT_BEVEL > 0:
        for sx in (-1, 1):
            c = BOT_BEVEL
            tri = [(sx * (W / 2 + 0.01), Z0 - 0.01), (sx * (W / 2 - c - 0.01), Z0 - 0.01), (sx * (W / 2 + 0.01), Z0 + c + 0.01)]
            pr = extrude(Plane.XZ * Polygon(*tri, align=None), amount=L + 2, both=True)
            b -= pr
    b -= Pos(0, 0, FLOOR_T + Z0 + (H - FLOOR_T + 1) / 2) * Box(SLOT_W, L + 2, H - FLOOR_T + 1)
    lips = [e for e in b.edges().filter_by(Axis.Y) if e.center().Z > Z0 + H - 0.01 and abs(e.center().X) < W / 2 - 0.5]
    b = chamfer(lips, SLOT_C)
    near, far = (PLAIN_HOLE, PLAIN_HOLE) if plain else (NEAR_HOLE, FAR_HOLE)
    b -= td_rod(near / 2, (-W, 0, 0), (-SLOT_W / 2 + 0.01, 0, 0), cap=ROOF / (near / 2))
    b -= td_rod(far / 2, (SLOT_W / 2 - 0.01, 0, 0), (W, 0, 0), cap=ROOF / (far / 2))
    return _side(b, side)


def make_pin(side=-1):
    return _side(rod(PIN_D / 2, (PIN_X[0], 0, 0), (PIN_X[1], 0, 0)), side)


def make_plain_pin(side=-1, pushed=False):
    """The no-tab digits' flush steel pin (Ø2 x 4, x -2 .. +2). pushed: moved PUSH toward its exit side `side` (+1 = +X),
    as the hex key leaves it: both loops free, the pin still held 1.0 in the exit wall."""
    return Pos(side * PUSH if pushed else 0.0, 0, 0) * rod(PLAIN_PIN_D / 2, (-PLAIN_PIN_L / 2, 0, 0), (PLAIN_PIN_L / 2, 0, 0))


def tab_outline():
    """The tab's outline in its plane (z = 0), side -1: the hull of the boss round the pin bore and the ring."""
    bw = TAB_HOLE / 2 + TAB_BORE_WALL
    boss = Pos(TAB_X0 - TAB_GRIP / 2, 0) * Rectangle(TAB_GRIP, 2 * bw)
    ring = Pos(*RING_XY) * Circle(TAB_R_OUT)
    return make_hull(boss.edges() + ring.edges())


def make_tab(side=-1, end=+1):
    """Printed PC pull tab: a flat plate TAB_T thick, centred on the pin's axis, with the ring hole and the pin bore
    (a teardrop, roof +Z: it prints flat on its -Z face; drill Ø2.0 after printing). end +1 = ring toward the hand (+Y),
    -1 = toward the comb: the same printed tab turned over about the pin's axis (it is symmetric about z = 0)."""
    t = Pos(0, 0, -TAB_T / 2) * extrude(tab_outline(), amount=TAB_T)
    t = chamfer(t.edges().group_by(Axis.Z)[0], 0.3)                          # bed side (elephant foot)
    t = chamfer(t.edges().group_by(Axis.Z)[-1], 0.3)
    t -= Pos(RING_XY[0], RING_XY[1], -TAB_T) * Solid.make_cylinder(TAB_R_HOLE, 2 * TAB_T)
    t -= td_rod(TAB_HOLE / 2, (TAB_X0 - TAB_GRIP, 0, 0), (TAB_X0 + 0.01, 0, 0))   # blind: the pin bottoms in it
    if end < 0:
        t = Rot(180, 0, 0) * t
    return _side(t, side)


def make_pin_tab(side=-1, pulled=False, end=+1):
    """[pin, tab]. end 0 = no tab: [the flush plain pin, None]; pulled = the pin pushed PUSH toward `side` by the key."""
    if end == 0:
        return [make_plain_pin(side, pulled), None]
    s = Pos(side * STROKE if pulled else 0, 0, 0)
    return [s * make_pin(side), s * make_tab(side, end)]


def stack_pieces(side=-1):
    """Crimp sleeve (hand side) and knot (comb side) stand-ins that travel with the body (simple rods, for clearances)."""
    crimp = rod(CRIMP["od"] / 2, (0, L / 2, 0), (0, L / 2 + CRIMP["L"], 0))
    knot = rod(KNOT_R, (0, -L / 2, 0), (0, -L / 2 - KNOT, 0))
    return [crimp, knot]


def loop(side, x, crimp_l=CRIMP["L"], knot=False):
    """Display model of one tendon loop round the pin (as coupler_v1). Not printed."""
    r = P.TENDON_D / 2
    t = Rot(0, 90, 0) * Torus(LOOP_R, r)
    t &= Pos(0, -side * 5, 0) * Box(4, 10, 10)
    y_c = side * L / 2
    parts = [Pos(x, 0, 0) * t]
    for zs in (1, -1):
        parts.append(rod(r, (x, 0, zs * LOOP_R), (x, y_c, zs * (CRIMP["id"] / 2 - r))))
    if knot:
        crimp_l = KNOT
        sleeve = rod(3 * r, (x, y_c, 0), (x, y_c + side * crimp_l, 0))
    else:
        sleeve = rod(CRIMP["od"] / 2, (x, y_c, 0), (x, y_c + side * crimp_l, 0)) - rod(
            CRIMP["id"] / 2, (x, y_c - side, 0), (x, y_c + side * (crimp_l + 1), 0))
    tail = rod(r, (x, y_c + side * crimp_l, 0), (x, y_c + side * (crimp_l + 6), 0))
    return Compound(parts + [sleeve, tail])


def print_pose_body(part):
    return Pos(0, 0, -Z0) * part


def print_pose_tab(part):
    return Pos(0, 0, TAB_T / 2) * part


# ------------------------------------------------------------------ placement in the wrist bay (hand frame D-024)
YB = P.COLLAR_LOFT_Y[1]                         # -47: comb plane
CPL_Y0 = -(P.WRIST_BULKHEAD_T + 0.5)            # -5.5: stack front at the open stop (as forearm_wrist_v1)
CPL_Y1 = CPL_Y0 - P.COUPLER_STACK - P.TENDON_TRAVEL   # -43: stack back at full travel + spare (as forearm_wrist_v1)
PIN_FROM_FRONT = CRIMP["L"] + L / 2             # 7.5: pin centre behind the stack front, along the line


def tendon_line(d):
    """(wrist point at y 0, unit direction toward the comb): the same straight line as forearm_wrist_v1.tendon_line()."""
    wx, wz = P.WRIST_TENDON_XZ[d]
    cx, cz = P.COMB_TENDON_XZ[d]
    a, b = Vector(wx, 0, wz), Vector(cx, YB, cz)
    return a, (b - a).normalized()


def point_at_y(d, y):
    a, u = tendon_line(d)
    return a + u * (y / u.Y)


def travel_max(d):
    """Travel along the line from the open stop until the stack back reaches y CPL_Y1 (mm)."""
    _, u = tendon_line(d)
    return (CPL_Y0 - CPL_Y1) / -u.Y - STACK


def frame(d, s, roll_extra=0.0, roll=None):
    """Location of the coupler frame of digit d after travelling s mm along its line from the open stop (stack front at
    y CPL_Y0), rolled by its design roll (COUPLER_DIGITS, or `roll`) + roll_extra degrees about the line."""
    a, u = tendon_line(d)
    pf = point_at_y(d, CPL_Y0) + u * s
    origin = pf + u * PIN_FROM_FRONT
    yc = -u
    z0 = (Vector(0, 0, 1) - yc * yc.Z).normalized()
    x0 = yc.cross(z0)
    r = math.radians((P.COUPLER_DIGITS[d][0] if roll is None else roll) + roll_extra)
    zc = z0 * math.cos(r) + x0 * math.sin(r)
    xc = x0 * math.cos(r) - z0 * math.sin(r)
    return Location(Plane(origin=origin, x_dir=xc, z_dir=zc))


def side_of(d):
    return P.COUPLER_DIGITS[d][1]


def end_of(d):
    return P.COUPLER_DIGITS[d][2]


def has_tab(d):
    return end_of(d) != 0


def coupler_in_bay(d, s, roll_extra=0.0, pulled=False, roll=None, side=None, end=None):
    """{name: solid} of digit d's coupler (body, pin, tab, crimp, knot) in the hand frame. A no-tab digit (ring end 0) has
    no "tab" entry; pulled = its pin pushed out by the key."""
    sd = side_of(d) if side is None else side
    en = end_of(d) if end is None else end
    loc = frame(d, s, roll_extra, roll)
    pin, tab = make_pin_tab(sd, pulled, en)
    crimp, knot = stack_pieces(sd)
    out = {"body": loc * make_coupler(sd, plain=(en == 0)), "pin": loc * pin}
    if tab is not None:
        out["tab"] = loc * tab
    out.update({"crimp": loc * crimp, "knot": loc * knot})
    return out


def pull_dir_world(d, roll=None, side=None):
    loc = frame(d, 0.0, 0.0, roll)
    sd = side_of(d) if side is None else side
    v = (loc * Pos(sd, 0, 0)).position - loc.position
    return v


# ------------------------------------------------------------------ estimates (printed by main)
def pull_force_lines():
    """Axial force to pull the pin out under tendon tension T (estimate, unverified: bench test K2)."""
    out = []
    arm = W - WALL_T                                    # between the walls' mid-planes (2.7)
    for T in (10.0, 20.0, 40.0):
        for mu in (0.1, 0.2):
            loops = math.pi * mu * T                    # 2 loops x mu x (pi T / 2): each loop wraps the pin ~180 deg
            # the loops sit side by side, so the two pulls make a couple that the walls react: touching in the middle
            # 0.47 apart, worst 0.93 (pressed against opposite walls); PC on steel mu_w 0.25..0.4 (E)
            fw = [T * off / arm for off in (P.TENDON_D, SLOT_W - P.TENDON_D)]   # 0.47 .. 0.93 apart
            walls = [2 * mw * f for f, mw in zip(fw, (0.25, 0.4))]
            out.append((T, mu, loops, walls[0], walls[1]))
    return out


def tab_mass_torque():
    """Masses (g) and the whole coupler's centre of mass offset from the tendon line (mm, in the x-z plane)."""
    parts = [(make_tab(-1), P.DENSITY["PC"]), (make_pin(-1), P.DENSITY["STEEL"]), (make_coupler(-1), P.DENSITY["PC"])]
    ms = [s.volume / 1000 * rho for s, rho in parts]
    cs = [s.center() for s, _ in parts]
    m = sum(ms)
    cx = sum(mi * c.X for mi, c in zip(ms, cs)) / m
    cz = sum(mi * c.Z for mi, c in zip(ms, cs)) / m
    return ms, math.hypot(cx, cz)


def overlap(a, b):
    try:
        v = (a & b).volume
    except Exception:
        return 0.0
    return v if v > 1e-4 else 0.0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    lines = []

    def say(s=""):
        print(s)
        lines.append(s)

    c, pin, tab = make_coupler(-1), make_pin(-1), make_tab(-1)
    pp, tp = make_pin_tab(-1, pulled=True)
    fl, dl = loop(+1, -LOOP_X), loop(-1, +LOOP_X, knot=True)
    bb, tb = c.bounding_box(), tab.bounding_box()
    say("Coupler v2 (pull-tab pin): part checks (coupler frame, tab on -X)")
    say(f"body: volume {c.volume:.1f} mm3, valid {c.is_valid}, solids {len(c.solids())}, bbox {bb.size.X:.2f} x "
        f"{bb.size.Y:.2f} x {bb.size.Z:.2f} (W x L x H); pin centre {PIN_Z:.2f} above the bottom")
    say(f"under the pin: {PIN_Z - PIN_D / 2 - FLOOR_T:.2f} to the slot floor = two stacked strands {LOOP_T:.2f} + "
        f"{LOOP_GAP:.2f} (a single strand: {PIN_Z - PIN_D / 2 - FLOOR_T - P.TENDON_D:.2f}); floor {FLOOR_T:.2f}; body "
        f"{PIN_Z:.2f} below / {H - PIN_Z:.2f} above the tendon line")
    say(f"holes: near wall (tab side) Ø{NEAR_HOLE:.2f} snug, far wall Ø{FAR_HOLE:.2f} running; both teardrop roofs end "
        f"{ROOF:.2f} above the pin centre, wall above {H - PIN_Z - ROOF:.2f}; side walls {WALL_T:.2f}")
    say(f"tab: volume {tab.volume:.1f} mm3, valid {tab.is_valid}, solids {len(tab.solids())}, bbox x {tb.min.X:.2f}..{tb.max.X:.2f}, "
        f"y {tb.min.Y:.2f}..{tb.max.Y:.2f}, z {tb.min.Z:.2f}..{tb.max.Z:.2f}; ring hole Ø{2 * TAB_R_HOLE:.1f} at "
        f"({RING_XY[0]:.2f}, {RING_XY[1]:.2f}), rim {TAB_R_OUT - TAB_R_HOLE:.1f}; reaches {-(TAB_X_MIN - TAB_X0):.2f} beyond "
        f"the body's side ({-TAB_X_MIN:.2f} from the tendon line)")
    say(f"pin Ø{PIN_D} x {PIN_X[1] - PIN_X[0]:.1f} (params {PIN_L}): x {PIN_X[0]:.1f} .. {PIN_X[1]:.1f}; in the body "
        f"{W:.1f}, in the tab {TAB_GRIP:.1f}")
    assert abs((PIN_X[1] - PIN_X[0]) - PIN_L) < 1e-9
    say(f"pull stroke {STROKE:.2f} (far wall {WALL_T:.2f} + slot {SLOT_W:.2f} + 0.30): pulled, the pin's tip is at x "
        f"{PIN_X[1] - STROKE:.2f}, {-SLOT_W / 2 - (PIN_X[1] - STROKE):.2f} into the near wall from its slot face "
        f"(still held there: {WALL_T - (-SLOT_W / 2 - (PIN_X[1] - STROKE)):.2f} of the near wall's {WALL_T:.2f} left on the pin)")
    assert abs(STROKE - (WALL_T + SLOT_W + 0.3)) < 1e-6
    say(f"stack {CRIMP['L']} + {L} + {KNOT} = {STACK} (params COUPLER_STACK {P.COUPLER_STACK}); tab spans y "
        f"{tb.min.Y:.2f} .. {tb.max.Y:.2f} inside the stack's -{KNOT + L / 2:.1f} .. +{CRIMP['L'] + L / 2:.1f}")
    assert abs(STACK - P.COUPLER_STACK) < 1e-9 and tb.max.Y <= CRIMP["L"] + L / 2 + 1e-6
    say(f"overlaps (mm3): body/pin {overlap(c, pin):.4f} (snug, 0 clearance), body/tab {overlap(c, tab):.4f} (tab face on "
        f"the body face at home), tab/pin {overlap(tab, pin):.4f} (pressed), pulled tab/body {overlap(c, tp):.4f}, "
        f"body/finger loop {sum(overlap(c, s) for s in fl.solids()):.4f}, body/drive loop "
        f"{sum(overlap(c, s) for s in dl.solids()):.4f}, pulled pin/loops "
        f"{sum(overlap(pp, s) for s in list(fl.solids()) + list(dl.solids())):.4f} (0 = both loops free)")
    say(f"pulled pin's tip to the nearest loop strand: {min(pp.distance_to(s) for s in list(fl.solids()) + list(dl.solids())):.3f} mm")
    # pull force (estimate)
    say("pull force (estimate, unverified: bench test K2): loops pi*mu*T (each wraps ~180 deg) + the walls' reaction to the "
        "loops' couple (2 x mu_w x T*offset/2.7, mu_w PC/steel 0.25..0.4) + the near wall's snug grip (unknown, 1-3 N guessed)")
    for T, mu, lo, w0, w1 in pull_force_lines():
        say(f"   T {T:4.0f} N, mu {mu:.1f}: loops {lo:5.1f} N; walls {w0:4.1f} (loops centred) .. {w1:4.1f} (worst) -> "
            f"{lo + w0:5.1f} .. {lo + w1:5.1f} N + grip")
    (m_tab, m_pin, m_body), r = tab_mass_torque()
    tq = (m_tab + m_pin + m_body) / 1000 * 9.81 * r
    say(f"roll: tab {m_tab * 1000:.0f} mg PC + pin {m_pin * 1000:.0f} mg steel + body {m_body * 1000:.0f} mg PC, centre of mass "
        f"{r:.2f} mm off the tendon line -> up to {tq:.4f} N.mm about the line when gravity is across it (forearm "
        f"horizontal); 0 in the stand pose (hand up, gravity along the line). Tendon tension gives no roll stiffness "
        f"(both tendons pull along one line): see the README.")
    # the no-tab variant (index, COUPLER_DIGITS ring end 0): pushed toward +X here (index's exit side)
    cn, pn, pnp = make_coupler(+1, plain=True), make_plain_pin(+1), make_plain_pin(+1, pushed=True)
    tail = -PLAIN_PIN_L / 2 + PUSH
    loops = list(fl.solids()) + list(dl.solids())
    say(f"no-tab variant (index): the same body with both walls Ø{PLAIN_HOLE:.2f} (snug / press, as coupler_v1; volume "
        f"{cn.volume:.1f} mm3, valid {cn.is_valid}); flush steel pin Ø{PLAIN_PIN_D} x {PLAIN_PIN_L} (x -2 .. +2, no tab). "
        f"A {1.5} mm hex key pushes it {PUSH:.1f} toward its exit side: the trailing end ends at x {tail:+.2f}, {tail - SLOT_W / 2:.2f} "
        f"past the slot, so both loops are free and {W / 2 - tail:.2f} of the pin stays in the exit wall; it then stands "
        f"{PUSH:.1f} out of the exit face (pushed right through, 4.0, it falls out)")
    assert abs(tail - SLOT_W / 2 - 0.3) < 1e-6
    say(f"   overlaps (mm3): body/pin {overlap(cn, pn):.4f}, pushed pin/loops {sum(overlap(pnp, s) for s in loops):.4f} "
        f"(0 = both loops free); pushed pin's end to the nearest strand {min(pnp.distance_to(s) for s in loops):.3f} mm")
    say("   push force (estimate, unverified: as the pull above, plus the press fit in both walls instead of one snug wall; "
        "bench test K2 measures the pull, and the push should be tried on the rig the same way)")
    # exports
    export_step(cn, os.path.join(out, "coupler_index.step"))
    export_step(Compound([cn, pn, fl, dl]), os.path.join(out, "coupler_index_with_loops.step"))
    export_step(Compound([cn, pnp, fl, dl]), os.path.join(out, "coupler_index_pushed.step"))
    export_stl(print_pose_body(cn), os.path.join(out, "coupler_index_print.stl"))
    export_step(c, os.path.join(out, "coupler.step"))
    export_step(pin, os.path.join(out, "pin.step"))
    export_step(tab, os.path.join(out, "tab.step"))
    export_step(Compound([pin, tab]), os.path.join(out, "pin_tab.step"))
    export_step(Compound([c, pin, tab, fl, dl]), os.path.join(out, "coupler_with_loops.step"))
    export_step(Compound([c, pp, tp, fl, dl]), os.path.join(out, "coupler_pulled.step"))
    export_stl(print_pose_body(c), os.path.join(out, "coupler_print.stl"))
    export_stl(print_pose_tab(tab), os.path.join(out, "tab_print.stl"))
    if "--print-step" in sys.argv:
        export_step(print_pose_body(c), os.path.join(out, "coupler_print.step"))
        export_step(print_pose_tab(tab), os.path.join(out, "tab_print.step"))
    say(f"exported to {out}")
    with open(os.path.join(out, "coupler_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
