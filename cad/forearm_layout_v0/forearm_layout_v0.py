"""Forearm layout model v0 — where everything in the forearm goes, and does it fit?

LAYOUT MODEL, NOT PRINTABLE PARTS. PROVISIONAL: the motor sizes in params/N20 are DEFAULT
(no motor has been calipered yet, U9), and so are most bought-part sizes below. Re-run this
script after the motors (T0) and the other parts arrive and are measured.

What it does
  1. Builds the forearm shell envelope (rounded-rectangle sections lofted from the wrist plane,
     y = 0, to the stand-mount face, y = -230) in two versions:
        human  = Ahaan's measured widths (PROJECT_BRIEF §3) with ASSUMED thicknesses;
        design = P.FOREARM_STATIONS: human + a local flare over the drive bay (+4 / +3 mm, inside
                 Ahaan's "+10 mm"; layout B accepted 2026-11-23).
  2. Places simple envelopes of every forearm component (study 10's layout B, accepted by Ahaan).
     The five drives reuse cad/drive_v0's spool and motor stand-in, so a drive here is the
     same drive as on the Stage 1 rig.
  3. Checks clearances: each component to the shell wall, every component pair, and every
     tendon line to the drives it passes. Also writes cross-section tables at chosen stations.
  4. Estimates mass and centre of mass (CAD volumes for printed parts, a parts table for the rest).
  5. Exports STEP files (assembly + one file per group, for renders and for Fusion).

Run:   uv run --no-project --python 3.12 --with build123d python cad/forearm_layout_v0/forearm_layout_v0.py
       (about 1 minute; prints the report and writes export/layout_report.txt)
Frame: hand frame D-024 (params/README.md). Origin = centre of the wrist plane; +X toward the
little finger (ulnar), +Y toward the fingertips, +Z dorsal (back of the hand). The forearm runs
from y = 0 to y = -230. Thumb side = -X = P.RADIAL.

Every shared dimension (envelope, zones, drive slots, wrist crossing points, cell and encoder sizes,
materials) comes from params/odin_params.py (study 10 §13; layout B accepted by Ahaan 2026-11-23).
The constants left in this file are layout details that only this model uses. check_params() asserts
that what the script derives (bay end, drive axes, wrist crossing points) agrees with params.
Values marked DEFAULT are typical sizes of a bought part, not measured.
"""

import math
import os
import sys

from build123d import (Align, Box, Color, Compound, Cylinder, Plane, Pos, RectangleRounded, Rot,
                       Solid, Vector, export_step, loft, mirror)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
sys.path.insert(0, os.path.join(_repo, "cad", "drive_v0"))
import odin_params as P  # noqa: E402
import drive_v0 as DV  # noqa: E402  (spool + motor stand-in of the Stage 1 drive; nothing is edited)

RADIAL = P.RADIAL
N = P.N20

# ============================================================== from params/ =============
FOREARM_LENGTH = P.FOREARM_LENGTH       # 230: wrist plane -> stand-mount face (Ahaan, 2026-11-22)
# Envelope stations (y, width, thickness) = P.FOREARM_STATIONS: the design shell's outside, lofted
# straight between stations. Widths at y = 0 / -115 / -230 are Ahaan's measurements (MEASURED; the
# halfway one is placed at y = -115, half of 230). The thicknesses at -115 / -230 were NOT measured:
# params assumes 0.80 / 0.85 x width (a real forearm is flatter than round) until the team measures
# them (study 10 §14, still open). The station at FLARE_Y is the drive-bay flare; the human-sized
# envelope is the same stations without it. FLARE_W / FLARE_T (the flare's size) are derived below.
STATIONS = tuple(P.FOREARM_STATIONS)
FLARE_Y = -45.0                 # local: y of the flare station in P.FOREARM_STATIONS (checked in check_params)
HUMAN_STATIONS = [s for s in STATIONS if s[0] != FLARE_Y]
GROWTH_MAX = 10.0               # Ahaan's limit: up to about +10 mm over human size, where needed
CORNER_FRAC = P.FOREARM_CORNER_FRAC     # outer corner radius = 0.25 x local thickness ("blocky" style)
WALL = P.SHELL_WALL                     # 2.5 mm
Z_SPLIT = P.FOREARM_SPLIT_Z             # palmar tray / dorsal covers split height
COVER_SPLIT_Y = P.FIREWALL_Y[0]         # front cover (wrist + drive bay) / rear cover (battery + electronics)
                                        # meet on the firewall's front face

# ---- y stations of the zones ----
BULKHEAD_T = P.WRIST_BULKHEAD_T         # wrist bulkhead (forearm side of the wrist joint): y 0 .. -5
# No barrel adjusters (D-032, study 13): each hand sheath stops on the bulkhead's FRONT face (y = 0), round a
# tendon hole; the finger tendon's crimped loop passes back through that hole when the hand comes off. The bay
# holds the coupler's travel: rigid stack (clevis body + crimp) + tendon travel + spare (P.COUPLER_MARGIN).
COUPLER_GAP = 0.5               # local: the coupler's open position sits this far behind the bulkhead's bay face
COUPLER_SWEEP = P.COUPLER_STACK + P.TENDON_TRAVEL     # length the coupler's envelope covers: 10 + 25.5 = 35.5
BAY_END = P.WRIST_BAY_END       # = -47.0 (PROVISIONAL); check_params() rebuilds it from the parts below
HOLE_D = P.BULKHEAD_TENDON_HOLE_D                     # Ø2.2 tendon holes in the bulkhead
CART_FRONT_T = 2.0              # local: cartridge front plate (tendon comb)
DRIVE_PITCH = P.DRIVE_PITCH             # drive spacing along Y (12 mm body + 3 mm air)
RIB_HALF = 7.0                  # local: half-depth (Y) of a drive's face / bearing rib
LAYER_Z = P.DRIVE_LAYER_Z               # dorsal layer axis z = +11, palmar z = -11 -> 12 mm tendon lane
FIREWALL = P.FIREWALL_Y                 # bulkhead between the drive bay and the battery/electronics bay
END_CAP_T = P.END_CAP_T                 # stand-mount end cap: y -218 .. -230
Y_CAP = -(FOREARM_LENGTH - END_CAP_T)   # -218: front face of the end cap
BOLT_HALF = P.STAND_BOLT_SQUARE / 2     # 4 x M4 inserts at (+-15, +-15) in the end face

# ---- bought parts (DEFAULT, nominal; caliper on arrival) ----
CABLE_EXIT = N["cable_exit"]            # DEFAULT: room behind the encoder board for its plug + cable bend
ENC_W = max(N["body_w"], N["encoder_w"])  # a wider encoder board than motor widens the drive's keep-out (study 10 §11)
ENC_H = max(N["body_h"], N["encoder_h"])
CELL = P.CELL_18650                     # DEFAULT: d 18.5 x L 65.2 (genuine cells 18.3-18.6 x 64.8-65.2), contact
CELL_D, CELL_L, CELL_CONTACT = CELL["d"], CELL["L"], CELL["contact"]   # 4.9 per end, compressed
CELL_PITCH = 20.5               # local: cell centre spacing (1.5 mm rib between cells)
FOAM = 1.5                      # local: foam pad under the hatch
BOARD_STACK = 18.0              # local: perfboard + female headers + plug-in module + solder tails
POWER_BOARD = (50.0, 38.0)      # local, x, y: 5 x DRV8833 (18x16) + INA226 in a 2x3 grid + motor plugs (est.)
LOGIC_BOARD = (50.0, 68.0)      # local, x, y: ESP32-S3-DevKitC-1 (26 x 63-70) + mux + LDO + MP1584 + plugs (est.)
BOARD_X0 = 0.0
# Drives (P.DRIVE_SLOTS): name, digit, layer (+1 dorsal / -1 palmar), slot (0 front), spool side (+1 = +X).
# Tendon routing (study 10 §6): front drives go straight; rear drives slope through the central lane.
# Name = layer letter (D dorsal / P palmar) + slot number from the front.
DRIVES = [("%s%d" % ("D" if layer > 0 else "P", slot + 1), digit, layer, slot, s * RADIAL)
          for digit, (layer, slot, s) in P.DRIVE_SLOTS.items()]
CHANNEL_Z = {"D1": 7.5, "D2": 0.0, "D3": -5.5, "P1": -7.5, "P2": 1.0}    # local: z where each tendon
                                                                            # crosses the comb (y = BAY_END)
# Where each tendon crosses the wrist plane (y = 0), (x, z), is P.WRIST_TENDON_XZ: the interface the palm
# design starts from. The rear drives' tendons slope through the lane, so they turn 13-17 deg at the comb
# (PTFE-lined hole or polished steel pin, rule 11) toward these points, which sit near mid-thickness in
# finger order and keep the bulkhead's Ø2.2 tendon holes >= 8 mm apart (study 10 §6). A point that matches the comb hole
# (the thumb) means "straight on from the comb, no bend".
FLOOR_ITEMS = ("hand_harness", "hand_connector")   # lie on the shell floor by design: left out of "tightest"

# ---- materials and part masses (E = estimate, V = verified; sources in study 10 §10) ----
# Densities from P.DENSITY, materials from P.MATERIAL (D-025, study 11 §6): shell, end cap, firewall and
# battery cradle PETG (forearm_shell); drive cartridge PC (drive_module); aluminium option 6061.
MAT = {"shell": P.MATERIAL["forearm_shell"], "cap": P.MATERIAL["forearm_shell"],
       "firewall": P.MATERIAL["forearm_shell"], "battery_tray": P.MATERIAL["forearm_shell"],
       "cartridge": P.MATERIAL["drive_module"]}
AL_DENSITY = P.DENSITY["AL6061"]        # g/cm3, aluminium 6061 (cartridge plates, later)
FILL = {"shell": 1.0, "cap": 0.75, "firewall": 0.9, "cartridge": 0.85, "battery_tray": 0.9}   # local, E


# ============================================================== envelope =================
def _interp(stations, y):
    st = sorted(stations, key=lambda s: -s[0])          # 0 first, then more negative
    if y >= st[0][0]:
        return st[0][1], st[0][2]
    for (y0, w0, t0), (y1, w1, t1) in zip(st, st[1:]):
        if y1 <= y <= y0:
            f = (y0 - y) / (y0 - y1)
            return w0 + f * (w1 - w0), t0 + f * (t1 - t0)
    return st[-1][1], st[-1][2]


def human(y):
    return _interp(HUMAN_STATIONS, y)


def envelope(y, kind):
    """Outer width and thickness at y: "design" = P.FOREARM_STATIONS, "human" = without the flare."""
    return _interp(STATIONS, y) if kind == "design" else human(y)


# Size of the drive-bay flare: design minus human at FLARE_Y (+4.0 / +3.0 mm; it fades to 0 at the
# neighbouring stations, y = 0 and -115, because the loft is straight between stations).
FLARE_W, FLARE_T = (envelope(FLARE_Y, "design")[i] - human(FLARE_Y)[i] for i in (0, 1))


def section(y, kind, inset=0.0):
    w, t = envelope(y, kind)
    r = CORNER_FRAC * t - inset
    return Pos(0, y, 0) * Rot(90, 0, 0) * RectangleRounded(w - 2 * inset, t - 2 * inset, r)


def interior(y, kind):
    """Half-width, half-height and corner radius of the shell interior at y."""
    w, t = envelope(y, kind)
    return w / 2 - WALL, t / 2 - WALL, CORNER_FRAC * t - WALL


def loft_y(ys, kind, inset=0.0):
    return loft([section(y, kind, inset) for y in ys], ruled=True)


def build_shell(kind):
    mid = [s[0] for s in STATIONS if Y_CAP < s[0] < -BULKHEAD_T]       # -45, -115
    outer = loft_y([0.0] + mid + [Y_CAP], kind)
    inner = loft_y([-BULKHEAD_T] + mid + [Y_CAP - 0.5], kind, inset=WALL)
    tube = outer - inner                                  # closed at the wrist (bulkhead), open at -218
    cap_outer = loft_y([Y_CAP, -FOREARM_LENGTH], kind)
    pocket = loft_y([Y_CAP + 0.1, Y_CAP - (END_CAP_T - 4.0)], kind, inset=WALL)
    cap = cap_outer - pocket                              # 4 mm end plate + side walls
    # bosses for the inserts (axial 1/4"-20 at the centre, palmar 1/4"-20, 4 x M4 for the stand plate)
    yb0, yb1 = Y_CAP, Y_CAP - 8.0
    cap += Pos(0, (yb0 + yb1) / 2, 0) * Rot(90, 0, 0) * Cylinder(9.0, yb0 - yb1)
    _, hh, _ = interior(Y_CAP - 4.0, kind)
    cap += Pos(0, Y_CAP - 6.0, -hh + 7.0) * Box(18.0, 12.0, 14.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            cap += Pos(sx * BOLT_HALF, (yb0 + yb1) / 2, sz * BOLT_HALF) * Rot(90, 0, 0) * Cylinder(4.5, yb0 - yb1)
    cap = cap & cap_outer
    return tube, cap


def cut_bulkhead_holes(tube, drives):
    """Drill the Ø2.2 tendon holes through the bulkhead (y 0 .. -5) along each tendon line; return the new tube
    and the hole solids. The sheath stops on the front face round its hole; the crimped loop passes back through."""
    holes = {}
    for d in drives:
        _, C, W, _ = tendon_path(d, SPOOL_R[1])
        holes[d["name"]] = rod(HOLE_D / 2, tuple(point_at_y(C, W, 1.0)), tuple(point_at_y(C, W, -BULKHEAD_T - 1.0)))
        tube = tube - holes[d["name"]]
    return tube, holes


def split_shell(tube):
    big = 400.0
    below = Pos(0, -150, Z_SPLIT - big / 2) * Box(big, big, big)
    palmar = tube & below
    dorsal = tube - below
    front_box = Pos(0, COVER_SPLIT_Y + big / 2, 0) * Box(big, big, big)
    front_cover = dorsal & front_box
    rear_cover = dorsal - front_box
    hatch_box = Pos(0, -141.0, 50.0) * Box(48.0, 80.0, 100.0)     # battery hatch y -101..-181, x +-24
    hatch = rear_cover & hatch_box
    rear_cover = rear_cover - hatch_box
    return palmar, front_cover, rear_cover, hatch


# ============================================================== drives ===================
SPOOL_R = P.SPOOL_R_OPTIONS
_spool_tmp, SPOOL_END = DV.make_spool(SPOOL_R[1])
PILLAR_T = P.BEARING_683["B"] + 2.0
X_ENC_REAR = -(N["gearbox_len"] + N["motor_len"] + N["encoder_len"])        # -32
X_MIN = X_ENC_REAR - CABLE_EXIT                                              # -38 (with plug)
X_PILLAR0 = SPOOL_END + DV.PILLAR_GAP                                        # 16.1
X_MAX = X_PILLAR0 + PILLAR_T                                                 # 21.1
OFF = -(X_MIN + X_MAX) / 2                                                   # centres the span: 8.45
DRIVE_SPAN = X_MAX - X_MIN                                                   # 59.1
WIND_LOCAL = DV.WIND_X                                                       # tendon line on the spool


def drive_y(slot):
    return BAY_END - CART_FRONT_T - 0.5 - RIB_HALF - slot * DRIVE_PITCH     # -56.5, -71.5, -86.5 (= P.DRIVE_Y)


def to_global(shape, side, y, z):
    """drive_v0 local frame (motor axis X at z = DV.AXIS_Z, gearbox face at x = 0) -> hand frame."""
    s = Pos(OFF, 0, -DV.AXIS_Z) * shape
    if side < 0:
        s = mirror(s, about=Plane.YZ)
    return Pos(0, y, z) * s


def x_box(x0, x1, dy, dz, z=0.0):
    return Pos((x0 + x1) / 2, 0, z + DV.AXIS_Z) * Box(x1 - x0, dy, dz)


def build_drive(name, digit, layer, slot, side):
    y, z = drive_y(slot), layer * LAYER_Z
    motor = to_global(DV.motor_dummy(), side, y, z)
    plug = to_global(x_box(X_MIN, X_ENC_REAR, N["encoder_w"], N["encoder_h"]), side, y, z)
    spool, _ = DV.make_spool(SPOOL_R[1])
    spool = to_global(spool, side, y, z)
    stub = to_global(DV.x_cyl(DV.STUB_D / 2, X_PILLAR0 + DV.BRG["B"] - (SPOOL_END - DV.STUB_SOCKET_L),
                              SPOOL_END - DV.STUB_SOCKET_L), side, y, z)
    keepout = to_global(x_box(X_MIN, 0.0, ENC_W, ENC_H), side, y, z)   # body+encoder+plug
    return dict(name=name, digit=digit, y=y, z=z, side=side, layer=layer, slot=slot, motor=motor, plug=plug,
                spool=spool, stub=stub, keepout=keepout,
                x_wind=side * (WIND_LOCAL + OFF))


def build_cartridge(drives):
    """Four plates across the drives (gearbox-face plates and bearing plates), rails, front comb, rear plate.
    The plates are flat 2D profiles: printed in PC first, then the face and bearing plates cut from
    1/8 in 6061 aluminium once the motors are measured (Ahaan 2026-11-23; study 10 §7)."""
    y0 = BAY_END - CART_FRONT_T                       # -49
    y1 = drive_y(2) - RIB_HALF - 0.5                  # -94
    zt = LAYER_Z + 6.0                                # plates reach z = +-17
    parts = []
    for sx in (-1, 1):
        for (a, b) in ((OFF, OFF + DV.FACE_T), (OFF + X_PILLAR0, OFF + X_MAX)):
            x0, x1 = sx * a, sx * b
            plate = Pos((x0 + x1) / 2, (y0 + y1) / 2, 0) * Box(abs(x1 - x0), y0 - y1, 2 * zt)
            for d in drives:                           # windows where another drive's body passes through
                if d["side"] != sx:
                    plate -= Pos(0, 0, 0) * grow(d["keepout"], 0.8)
            parts.append(plate)
    rail_z = (zt, zt + 2.0)
    for sz in (-1, 1):
        parts.append(Pos(0, (y0 + y1) / 2, sz * sum(rail_z) / 2) * Box(36.0, y0 - y1, 2.0))
    front = Pos(0, BAY_END - CART_FRONT_T / 2, 0) * Box(2 * (OFF + X_MAX), CART_FRONT_T, 24.0)
    rear = Pos(0, y1 - 1.0, 0) * Box(2 * (OFF + X_MAX), 2.0, 24.0)
    for d in drives:                                    # comb holes (lined in Phase 3) where the tendons cross
        _, C, _, _ = tendon_path(d, SPOOL_R[1])
        front -= Pos(C.X, BAY_END - 1.0, C.Z) * Rot(90, 0, 0) * Cylinder(1.6, 4.0)
    parts += [front, rear]
    cart = parts[0]
    for p in parts[1:]:
        cart = cart + p
    return cart


def grow(shape, d):
    """Bounding box of a shape grown by d on every side (keep-out boxes are boxes anyway)."""
    bb = shape.bounding_box()
    return Pos(bb.center()) * Box(bb.size.X + 2 * d, bb.size.Y + 2 * d, bb.size.Z + 2 * d)


def tangent_point(yc, zc, r, yt, zt, layer):
    """Where a tendon leaves a spool (circle centre (yc, zc), radius r) toward target (yt, zt)."""
    dy, dz = yt - yc, zt - zc
    L = math.hypot(dy, dz)
    phi, alpha = math.atan2(dz, dy), math.acos(r / L)
    pts = [(yc + r * math.cos(phi + s * alpha), zc + r * math.sin(phi + s * alpha)) for s in (-1, 1)]
    # dorsal spools pay out from their lower side (toward the lane), palmar ones from their upper side
    return min(pts, key=lambda p: p[1]) if layer > 0 else max(pts, key=lambda p: p[1])


def rod(r, p0, p1):
    a, b = Vector(*p0), Vector(*p1)
    return Solid.make_cylinder(r, (b - a).length, Plane(origin=a, z_dir=(b - a).normalized()))


def tendon_path(d, r_spool):
    """Spool tangent point T, comb point C (y = BAY_END) and the point W where the tendon crosses the wrist
    plane (y = 0, through the bulkhead's tendon hole), plus the bend at C."""
    zc = CHANNEL_Z[d["name"]]
    ty, tz = tangent_point(d["y"], d["z"], r_spool, BAY_END, zc, d["layer"])
    T = Vector(d["x_wind"], ty, tz)
    C = Vector(d["x_wind"], BAY_END, zc)
    w = P.WRIST_TENDON_XZ[d["digit"]]
    straight = abs(w[0] - d["x_wind"]) < 0.01 and abs(w[1] - zc) < 0.01      # straight on from the comb
    W = Vector(d["x_wind"], 0.0, zc) if straight else Vector(w[0], 0.0, w[1])
    u1, u2 = (C - T).normalized(), (W - C).normalized()
    bend = math.degrees(math.acos(max(-1.0, min(1.0, u1.dot(u2)))))
    return T, C, W, bend


def point_at_y(p, q, y):
    """Point on the line p->q (extended) at the given y."""
    f = (y - p.Y) / (q.Y - p.Y)
    return p + (q - p) * f


def tendon_lines(drives, r_spool):
    out = {}
    for d in drives:
        T, C, W, bend = tendon_path(d, r_spool)
        out[d["name"]] = (rod(0.3, tuple(T), tuple(C)), (T.Y, T.Z), bend, rod(0.3, tuple(C), tuple(W)))
    return out


# ============================================================== other components =========
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def ycyl(r, y0, y1, x=0.0, z=0.0):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, abs(y1 - y0))


def zcyl(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, abs(z1 - z0))


def xcyl(r, x0, x1, y=0.0, z=0.0):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, abs(x1 - x0))


def min_interior(y0, y1, kind, what):
    """Smallest half-height (what='h') or half-width ('w') of the interior over y1..y0."""
    vals = []
    for i in range(21):
        y = y0 + (y1 - y0) * i / 20
        hw, hh, _ = interior(y, kind)
        vals.append(hh if what == "h" else hw)
    return min(vals)


def build_components(drives, kind):
    C = {}   # name -> (shape, group, mass_g, mass_note, wall_mounted)
    for d in drives:
        _, Cp, W, _ = tendon_path(d, SPOOL_R[1])
        c0, c1 = point_at_y(Cp, W, -(BULKHEAD_T + COUPLER_GAP)), point_at_y(Cp, W, -(BULKHEAD_T + COUPLER_GAP + COUPLER_SWEEP))
        w8 = point_at_y(Cp, W, 8.0)
        # the coupler (clevis body, pin, finger crimp) travels from just behind the bulkhead toward the comb
        C[f"coupler_travel_{d['name']}"] = (rod(P.COUPLER_W / 2, tuple(c0), tuple(c1)), "interface", 0.5,
                                            "E: clevis + Ø2 x 5 pin + 2 crimps, Ø%.0f (whole sweep)" % P.COUPLER_W, False)
        # the hand's sheath ends against the bulkhead's front face (y = 0); drawn 8 mm long for reference
        C[f"sheath_{d['name']}"] = (rod(P.PTFE_LARGE_OD / 2, tuple(w8), tuple(W)), "interface", 0.0,
                                    "PTFE 2x4 sheath stub on the hand side (mass counted in the hand)", True)
    hh_c = min_interior(-20.0, -30.0, kind, "h")
    C["hand_connector"] = (box(-14.0, 14.0, -20.0, -30.0, -hh_c + 0.5, -hh_c + 6.5), "interface", 2.0,
                           "E: 12-pin JST-PH pair, lying on the bay floor", False)
    _, hh15, _ = interior(-15.0, kind)
    C["mode_switch"] = (box(-6.0, 6.0, -9.0, -21.0, hh15 - 7.0, hh15 + WALL), "panel", 1.5,
                        "E: 6x6 tactile + carrier PCB + TPU membrane", True)
    C["mode_led"] = (zcyl(1.5, hh15 - 6.0, hh15 + WALL, x=9.0, y=-15.0), "panel", 0.3, "E: 3 mm LED", True)
    # battery (dorsal, removable cells under a screw-down hatch)
    by0 = -102.0
    cav = CELL_L + 2 * CELL_CONTACT
    by1 = by0 - 1.5 - cav - 1.5
    top = min_interior(by0, by1, kind, "h") - FOAM
    zc = top - CELL_D / 2
    for i, sx in enumerate((-1, 1)):
        C[f"cell_{i + 1}"] = (ycyl(CELL_D / 2, by0 - 1.5 - CELL_CONTACT, by0 - 1.5 - CELL_CONTACT - CELL_L,
                                   sx * CELL_PITCH / 2, zc), "battery", CELL["mass"], "E: 18650 45-48 g", False)
    tray = box(-21.5, 21.5, by0, by1, zc - CELL_D / 2 - 1.5, zc)
    for sx in (-1, 1):
        tray -= ycyl(CELL_D / 2 + 0.3, by0 - 1.5, by1 + 1.5, sx * CELL_PITCH / 2, zc)
    C["battery_tray"] = (tray, "battery", None, "printed", False)
    C["battery_contacts"] = (box(-20.0, 20.0, by0 - 1.5, by0 - 1.5 - 1.0, zc - 8, zc + 8), "battery", 6.0,
                             "E: springs + buttons + leads", False)
    # boards (palmar)
    fy = -102.0
    zb0 = -min_interior(fy, -212.0, kind, "h") + 2.0
    pw, pl = POWER_BOARD
    lw, ll = LOGIC_BOARD
    C["power_board"] = (box(-pw / 2, pw / 2, fy, fy - pl, zb0, zb0 + BOARD_STACK), "electronics", 28.0,
                        "E: perfboard + 5 DRV8833 + INA226 + bulk cap + plugs", False)
    ly0 = fy - pl - 2.0
    C["logic_board"] = (box(-lw / 2, lw / 2, ly0, ly0 - ll, zb0, zb0 + BOARD_STACK), "electronics", 30.0,
                        "E: perfboard + ESP32-S3 DevKitC + mux + LDO + MP1584 + plugs", False)
    C["usb_plug_zone"] = (box(-14.0, 14.0, ly0 - ll, ly0 - ll - 6.0, zb0 + 6.0, zb0 + BOARD_STACK),
                          "electronics", 0.0, "room for a right-angle USB-C plug", False)
    # power corner (dorsal, behind the battery)
    C["bms"] = (box(-22.5, 22.5, -182.0, -196.0, 18.0, 22.0), "power", 3.0, "E: 2S BMS 45 x 15", False)
    C["fuse_holder"] = (box(-17.5, 17.5, -183.0, -196.0, 6.0, 16.0), "power", 6.0,
                        "E: inline ATM fuse holder + 7.5 A fuse", False)
    C["soft_power"] = (box(-24.0, 1.0, -201.0, -213.0, 18.0, 26.0), "power", 3.0,
                       "E: latching push-button module", False)
    _, hh205, _ = interior(-206.0, kind)
    C["power_button"] = (zcyl(7.5, hh205 - 18.0, hh205 + WALL, x=12.0, y=-206.0), "panel", 4.0,
                         "E: 12 mm panel push button (emergency stop)", True)
    hw206, _, _ = interior(-206.0, kind)
    C["emg_connector"] = (xcyl(7.5, RADIAL * (hw206 + WALL), RADIAL * (hw206 - 20.0), y=-206.0, z=4.0), "panel",
                          6.0, "E: GX12 8-pin panel socket (EMG cuff + vibration motor)", True)
    C["usb_socket"] = (box(-RADIAL * (hw206 - 14.0), -RADIAL * (hw206 + WALL), -200.0, -212.0, -2.0, 6.0), "panel",
                       8.0, "E: USB-C panel extension (socket end)", True)
    # stand mount (end cap is printed; inserts are brass; stand plate is CNC aluminium, outside the forearm)
    C["insert_axial"] = (ycyl(4.75, -FOREARM_LENGTH, -FOREARM_LENGTH + 12.7), "mount", 3.0,
                         "E: 1/4-20 heat-set insert", True)
    _, hhc, _ = interior(-224.0, kind)
    C["insert_palmar"] = (zcyl(4.75, -hhc - WALL, -hhc - WALL + 12.7, y=-224.0), "mount", 3.0,
                          "E: 1/4-20 heat-set insert", True)
    for i, (sx, sz) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        C[f"insert_m4_{i}"] = (ycyl(2.9, -FOREARM_LENGTH, -FOREARM_LENGTH + 8.0, sx * BOLT_HALF, sz * BOLT_HALF), "mount",
                               0.6, "E: M4 heat-set insert", True)
    C["stand_plate"] = (box(-30.0, 30.0, -FOREARM_LENGTH, -FOREARM_LENGTH - 6.0, -25.0, 25.0), "stand", 0.0,
                        "CNC aluminium, 60 x 50 x 6 (on the stand side; not counted in the forearm)", True)
    # wiring runs (flat ribbons): motor leads along the side walls, hand harness under the cartridge
    hw_d, hh_d, _ = interior(BAY_END, kind)
    for sx in (-1, 1):
        C[f"motor_leads_{'ulnar' if sx > 0 else 'radial'}"] = (
            box(sx * (OFF + X_MAX + 0.3), sx * (OFF + X_MAX + 1.5), BAY_END - CART_FRONT_T, FIREWALL[0],
                -4.0, 4.0), "wiring", 8.0, "E: 6-wire motor leads, flat", False)
    C["hand_harness"] = (box(-6.0, 6.0, -30.0, BAY_END, -hh_c + 0.3, -hh_c + 1.8)
                         + box(-6.0, 6.0, BAY_END, FIREWALL[0], -hh_d + 0.3, -hh_d + 1.8), "wiring", 5.0,
                         "E: 12-wire flat harness, hand connector -> logic board, under the cartridge", False)
    return C


# ============================================================== checks ===================
def clearance(a, b):
    ba, bb = a.bounding_box(), b.bounding_box()
    gap = max(ba.min.X - bb.max.X, bb.min.X - ba.max.X, ba.min.Y - bb.max.Y, bb.min.Y - ba.max.Y,
              ba.min.Z - bb.max.Z, bb.min.Z - ba.max.Z)
    if gap > 6.0:
        return gap, 0.0
    inter = a & b
    vol = sum(s.volume for s in inter.solids()) if inter is not None else 0.0
    if vol > 1e-3:
        return 0.0, vol
    return a.distance_to(b), 0.0


def slab(y, t=0.6):
    return Pos(0, y, 0) * Box(300.0, t, 300.0)


def run_checks(kind, shell_parts, cart, drives, comps, tendons_by_r, out):
    tube = shell_parts["tube"]
    allowed_wall = {n for n, c in comps.items() if c[4]}
    items = {}
    for d in drives:
        items[f"drive_{d['name']}"] = d["motor"] + d["plug"]
        items[f"spool_{d['name']}"] = d["spool"]
    items["cartridge"] = cart
    for n, c in comps.items():
        if n != "stand_plate":
            items[n] = c[0]
    # 1. shell
    rows = []
    for n, s in items.items():
        if n in allowed_wall:
            continue
        g, v = clearance(s, tube)
        rows.append((g, v, n))
    rows.sort()
    out.append(f"\n[{kind}] Clearance to the shell wall (smallest first; wall-mounted parts skipped):")
    for g, v, n in rows[:14]:
        out.append(f"   {n:24s} {'OVERLAP %.2f mm3' % v if v else '%.2f mm' % g}")
    res = {"shell_min": rows[0]}
    if kind != "design":
        return res
    # 2. component pairs (design envelope only; the layout inside doesn't change)
    skip = [("drive_", "cartridge"), ("spool_", "cartridge"), ("cell_", "battery_tray"), ("cell_", "battery_contacts"),
            ("battery_contacts", "battery_tray"), ("insert_", "insert_"), ("usb_plug_zone", "logic_board"),
            ("hand_connector", "hand_harness")]

    def skipped(a, b):
        for p, q in skip:
            if (a.startswith(p) and b.startswith(q)) or (a.startswith(q) and b.startswith(p)):
                return True
        if a.startswith("drive_") and b.startswith("spool_") and a[-2:] == b[-2:]:
            return True
        return False

    names = list(items)
    pairs = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if skipped(a, b):
                continue
            g, v = clearance(items[a], items[b])
            if g < 3.0 or v:
                pairs.append((g, v, a, b))
    pairs.sort()
    out.append("\n[design] Component pairs closer than 3 mm (overlaps first):")
    for g, v, a, b in pairs:
        out.append(f"   {a:22s} - {b:22s} {'OVERLAP %.2f mm3' % v if v else '%.2f mm' % g}")
    res["pairs"] = pairs
    # 3. tendon lines vs the drives they pass (both spool radii)
    out.append("\n[design] Tendon lines (spool tangent -> comb at y = %.1f): clearance to other drives" % BAY_END)
    tmin = []
    for r, tl in tendons_by_r.items():
        for name, (line, (ty, tz), bend, _seg2) in tl.items():
            worst = (99.0, "")
            for d in drives:
                for part in ("motor", "plug", "spool"):
                    if d["name"] == name and part == "spool":
                        continue
                    g, v = clearance(line, d[part])
                    g = -v if v else g
                    if g < worst[0]:
                        worst = (g, f"{d['name']} {part}")
            for n2, (l2, *_rest) in tl.items():
                if n2 != name:
                    g, v = clearance(line, l2)
                    g = -v if v else g
                    if g < worst[0]:
                        worst = (g, f"tendon {n2}")
            # (the cartridge plates sit at |x| <= 10.95 and >= 24.55 and the rails at |z| >= 17, so a tendon at
            #  |x| = 13.85 can't touch them; the comb holes in the front plate get sized in Phase 3)
            tmin.append((worst[0], name, r))
            th = math.radians(bend)
            out.append(f"   r={r:.1f} {name} leaves the spool at (y {ty:6.1f}, z {tz:5.2f}) -> z {CHANNEL_Z[name]:5.2f}"
                       f"; nearest: {worst[1]:14s} {worst[0]:.2f} mm; bend at comb {bend:4.1f} deg "
                       f"(loss {100 * (1 - math.exp(-0.1 * th)):.1f} % at mu 0.1, "
                       f"{100 * (1 - math.exp(-0.2 * th)):.1f} % at mu 0.2)")
    res["tendon_min"] = min(tmin)
    return res


def station_table(kind, tube, items, stations, out):
    out.append(f"\n[{kind}] Cross-sections (outer W x T; human W x T; tightest internal part at the station)")
    for y in stations:
        w, t = envelope(y, kind)
        wh, th = human(y)
        sl = slab(y)
        sh = tube & sl
        best = (99.0, "-")
        inside = []
        for n, s in items.items():
            bb = s.bounding_box()
            if n in FLOOR_ITEMS or not (bb.min.Y - 0.3 <= y <= bb.max.Y + 0.3):
                continue
            piece = s & sl
            if piece is None or not piece.solids():
                continue
            inside.append(n)
            g, v = clearance(piece, sh)
            g = -v if v else g
            if g < best[0]:
                best = (g, n)
        out.append(f"   y {y:7.1f}: {w:5.1f} x {t:4.1f} (human {wh:5.1f} x {th:4.1f}, +{w - wh:3.1f}/+{t - th:3.1f})"
                   f"  tightest: {best[1]} {best[0]:.2f} mm  [{len(inside)} parts]")


# ============================================================== mass ======================
def mass_report(shell_parts, cart, drives, comps, out):
    rows = []   # (name, mass g, y of centre of mass, note)

    def add_printed(name, shape, key, note="CAD volume"):
        v = sum(s.volume for s in shape.solids()) / 1000.0
        c = shape.center()
        mat, fill = MAT[key], FILL[key]
        density = P.DENSITY[mat]
        rows.append((name, v * density * fill, c.Y, c.Z, f"{note}: {v:.1f} cm3 x {mat} {density} x {fill}"))
    for n in ("palmar_tray", "front_cover", "rear_cover", "battery_hatch"):
        add_printed(n, shell_parts[n], "shell")
    add_printed("end_cap", shell_parts["cap"], "cap")
    add_printed("firewall", shell_parts["firewall"], "firewall")
    add_printed(f"drive_cartridge ({MAT['cartridge']})", cart, "cartridge")
    v_cart = sum(s.volume for s in cart.solids()) / 1000.0
    cart_density = P.DENSITY[MAT["cartridge"]]
    for d in drives:
        c = d["motor"].center()
        rows.append((f"motor_{d['name']}", 15.0, c.Y, c.Z, "V: N20 + encoder 15 g (SparkFun datasheet)"))
        rows.append((f"spool+stub+683_{d['name']}", 1.8, d["y"], d["z"], "E: spool 0.7 + pin 0.45 + 683 0.6"))
    for n, (s, g, m, note, _) in comps.items():
        if n == "stand_plate":
            continue
        if n == "battery_tray":
            add_printed(n, s, "battery_tray")
            continue
        if m:
            c = s.center()
            rows.append((n, m, c.Y, c.Z, note))
    rows.append(("fasteners", 15.0, -110.0, 0.0, "E: 16 x M3 inserts + screws spread along the shell"))
    rows.append(("wiring (other)", 12.0, -150.0, 0.0, "E: power leads, switch/LED lead, board links"))
    total = sum(r[1] for r in rows)
    ycg = sum(r[1] * r[2] for r in rows) / total
    zcg = sum(r[1] * r[3] for r in rows) / total
    out.append("\nMass estimate (forearm only; hand and stand plate excluded)")
    groups = {}
    for n, m, y, z, note in rows:
        key = ("printed" if ("CAD volume" in note) else
               "motors+spools" if n.startswith(("motor_D", "motor_P", "spool+")) else
               "battery" if n.startswith(("cell_", "battery_")) else
               "electronics" if n in ("power_board", "logic_board", "bms", "fuse_holder", "soft_power") else
               "panel+interface+wiring+fasteners")
        groups[key] = groups.get(key, 0.0) + m
    for k, v in groups.items():
        out.append(f"   {k:34s} {v:6.0f} g")
    for n, m, y, z, note in rows:
        if "CAD volume" in note:
            out.append(f"      printed: {n:24s} {m:5.0f} g  at y {y:7.1f}  ({note})")
    out.append(f"   {'TOTAL forearm':34s} {total:6.0f} g;  centre of mass y = {ycg:6.1f} mm, z = {zcg:5.1f} mm")
    cart_al = v_cart * AL_DENSITY * 0.8
    out.append(f"   (cartridge plates in aluminium instead of {MAT['cartridge']}: {cart_al:.0f} g instead of "
               f"{v_cart * cart_density * FILL['cartridge']:.0f} g; 0.8 = pockets)")
    hand_m, hand_y = 200.0, 75.0
    tot2 = total + hand_m
    y2 = (total * ycg + hand_m * hand_y) / tot2
    out.append(f"   with the hand (E: {hand_m:.0f} g at y = +{hand_y:.0f}): {tot2:.0f} g, centre of mass y = {y2:.1f} mm "
               f"({y2 + FOREARM_LENGTH:.0f} mm in front of the stand face)")
    m_stand = tot2 / 1000 * 9.81 * (y2 + FOREARM_LENGTH) / 1000
    m_bottle = 0.5 * 9.81 * (hand_y + 10 + FOREARM_LENGTH) / 1000
    out.append(f"   moment at the stand face, forearm horizontal: {m_stand:.2f} N·m "
               f"(+ {m_bottle:.2f} N·m holding a 0.5 kg bottle)")
    return rows, total, ycg, tot2, y2


# ============================================================== params check ==============
def check_params(drives):
    """Stop if what this script derives disagrees with params/ (params is the source of truth)."""
    from_parts = -(BULKHEAD_T + P.COUPLER_STACK + P.TENDON_TRAVEL + P.COUPLER_MARGIN)
    assert abs(BAY_END - P.WRIST_BAY_END) < 1e-9 and abs(from_parts - P.WRIST_BAY_END) < 1e-9, (
        "service bay end = bulkhead + coupler stack + travel + margin", BAY_END, from_parts, P.WRIST_BAY_END)
    assert P.COUPLER_MARGIN > COUPLER_GAP + 0.8, ("not enough spare coupler travel", P.COUPLER_MARGIN)   # 0.8 = stretch at 40 N (E)
    assert len(P.DRIVE_Y) == 1 + max(d["slot"] for d in drives)
    for i, y in enumerate(P.DRIVE_Y):
        assert abs(drive_y(i) - y) < 1e-9, ("drive axis", i, drive_y(i), y)
    st = STATIONS
    assert st[0][0] == 0.0 and abs(st[-1][0] + FOREARM_LENGTH) < 1e-9, ("stations must span the forearm", st)
    assert (st[0][1], st[0][2]) == (P.WRIST_OUTER_W, P.WRIST_OUTER_T), ("wrist station", st[0])
    assert any(s[0] == FLARE_Y for s in st) and 0.0 < FLARE_W <= GROWTH_MAX, ("flare station", FLARE_Y, FLARE_W)
    refs = (P.REF_WRIST_WIDTH, P.REF_FOREARM_DIA_MID, P.REF_FOREARM_DIA_ELBOW)   # human widths = MEASURED
    assert len(HUMAN_STATIONS) == 3 and all(abs(s[1] - r) <= 0.05 for s, r in zip(HUMAN_STATIONS, refs)), \
        ("human stations vs REF_* widths", HUMAN_STATIONS, refs)
    for d in drives:                         # each tendon crosses the wrist plane where params says
        _, C, W, _ = tendon_path(d, SPOOL_R[1])
        wx, wz = P.WRIST_TENDON_XZ[d["digit"]]
        assert abs(W.X - wx) < 0.01 and abs(W.Z - wz) < 0.01, ("wrist crossing", d["name"], W, (wx, wz))
        cx, cz = P.COMB_TENDON_XZ[d["digit"]]   # the palm's sheath headings start from these (study 12)
        assert abs(C.X - cx) < 0.01 and abs(C.Z - cz) < 0.01, ("comb crossing", d["name"], C, (cx, cz))


# ============================================================== main ======================
def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = [f"forearm_layout_v0 — provisional layout check (motor sizes DEFAULT). Drive span {DRIVE_SPAN:.1f} mm "
           f"(encoder plug {CABLE_EXIT:.0f} mm incl.), service bay ends y = {BAY_END:.1f}."]
    drives = [build_drive(*row) for row in DRIVES]
    check_params(drives)
    cart = build_cartridge(drives)
    tendons_by_r = {r: tendon_lines(drives, r) for r in SPOOL_R}
    out.append("\nDrive map (spool r = %.1f): drive, digit, axis (y, z), spool side, tendon at the wrist plane (x, z), "
               "bend at the comb" % SPOOL_R[1])
    for d in drives:
        T, Cp, W, bend = tendon_path(d, SPOOL_R[1])
        B = point_at_y(Cp, W, -BULKHEAD_T)
        out.append(f"   {d['name']} {d['digit']:7s} y {d['y']:6.1f} z {d['z']:+5.1f}  spool {'+X' if d['side'] > 0 else '-X'}"
                   f"  wrist ({W.X:+6.2f}, {W.Z:+6.2f})  bulkhead hole, bay face ({B.X:+6.2f}, {B.Z:+6.2f})  bend {bend:4.1f} deg")
    results = {}
    shells = {}
    for kind in ("human", "design"):
        tube, cap = build_shell(kind)
        tube, holes = cut_bulkhead_holes(tube, drives)
        comps = build_components(drives, kind)
        fw = loft_y([FIREWALL[0], FIREWALL[1]], kind, inset=WALL) - box(-24.0, 24.0, FIREWALL[0] + 1,
                                                                           FIREWALL[1] - 1, -22.0, -12.0)
        shells[kind] = dict(tube=tube, cap=cap, firewall=fw, comps=comps)
        results[kind] = run_checks(kind, shells[kind], cart, drives, comps, tendons_by_r, out)
        if kind == "design":
            hole_rows = sorted((clearance(holes[a], holes[b])[0], a, b) for i, a in enumerate(holes) for b in list(holes)[i + 1:])
            out.append(f"{chr(10)}[design] Bulkhead tendon holes (Ø{HOLE_D}, y 0 .. {-BULKHEAD_T:.0f}): wall between holes, smallest first")
            for g, a, b in hole_rows[:3]:
                out.append(f"   {a:3s} - {b:3s} {g:.2f} mm")
            bay = (-BULKHEAD_T - COUPLER_GAP, -BULKHEAD_T - COUPLER_GAP - COUPLER_SWEEP)
            out.append(f"   coupler envelopes (Ø{P.COUPLER_W:.0f}) span y {bay[0]:.1f} .. {bay[1]:.1f}; comb at y {BAY_END:.1f}: "
                       f"{bay[1] - BAY_END:.1f} mm left at the comb end "
                       f"(P.COUPLER_MARGIN {P.COUPLER_MARGIN:.1f} less {COUPLER_GAP} at the bulkhead end; ~0.8 is stretch at 40 N, E)")
        items = {f"drive_{d['name']}": d["motor"] + d["plug"] for d in drives}
        items.update({f"spool_{d['name']}": d["spool"] for d in drives})
        items["cartridge"] = cart
        items.update({n: c[0] for n, c in comps.items() if not c[4]})
        station_table(kind, tube, items, [-20.0, -35.0, BAY_END - 1.0, drive_y(0), drive_y(2), -140.0, -190.0,
                                          -208.0], out)
    # growth over human size, the whole length
    worst = max((envelope(y, "design")[0] - human(y)[0], y) for y in range(0, -231, -5))
    out.append(f"\nLargest growth over human size: +{worst[0]:.1f} mm width at y = {worst[1]} "
               f"(limit +{GROWTH_MAX:.0f} mm, Ahaan); thickness +{FLARE_T:.1f} mm at y = {FLARE_Y:.0f}.")
    # design parts, split
    S = shells["design"]
    palmar, front_cover, rear_cover, hatch = split_shell(S["tube"])
    S.update(palmar_tray=palmar, front_cover=front_cover, rear_cover=rear_cover, battery_hatch=hatch)
    mass_report(S, cart, drives, S["comps"], out)
    report = "\n".join(out)
    print(report)
    # ---- export ----
    exp = os.path.join(_here, "export")
    os.makedirs(exp, exist_ok=True)
    with open(os.path.join(exp, "layout_report.txt"), "w", encoding="utf-8") as f:
        f.write(report + "\n")
    colours = {"shell": (0.80, 0.82, 0.86), "cover": (0.70, 0.78, 0.90), "hatch": (0.95, 0.75, 0.30),
               "cartridge": (0.55, 0.60, 0.65), "motor": (0.35, 0.65, 0.40), "spool": (0.90, 0.40, 0.40),
               "battery": (0.85, 0.30, 0.30), "electronics": (0.20, 0.45, 0.80), "power": (0.95, 0.60, 0.15),
               "panel": (0.95, 0.85, 0.20), "interface": (0.60, 0.35, 0.75), "wiring": (0.45, 0.45, 0.45),
               "mount": (0.85, 0.70, 0.30), "stand": (0.75, 0.75, 0.78), "tendon": (0.10, 0.10, 0.10)}
    groups = {
        "shell_palmar_tray": ([palmar, S["firewall"]], "shell"),
        "shell_front_cover": ([front_cover], "cover"),
        "shell_rear_cover": ([rear_cover], "cover"),
        "battery_hatch": ([hatch], "hatch"),
        "end_cap": ([S["cap"]], "shell"),
        "drive_cartridge": ([cart], "cartridge"),
        "motors": ([d["motor"] + d["plug"] for d in drives], "motor"),
        "spools": ([d["spool"] + d["stub"] for d in drives], "spool"),
        "tendons": ([t[0] + t[3] for t in tendons_by_r[SPOOL_R[1]].values()], "tendon"),
    }
    by_group = {}
    for n, (s, g, *_rest) in S["comps"].items():
        by_group.setdefault(g, []).append(s)
    for g, shapes in by_group.items():
        groups[g] = (shapes, g)
    children = []
    for name, (shapes, col) in groups.items():
        cmp = Compound(children=[s for s in shapes])
        cmp.label = name
        cmp.color = Color(*colours[col])
        export_step(cmp, os.path.join(exp, f"{name}.step"))
        children.append(cmp)
    asm = Compound(children=children)
    asm.label = "forearm_layout_v0"
    export_step(asm, os.path.join(exp, "forearm_layout_v0_assembly.step"))
    print("exported to", exp)


if __name__ == "__main__":
    main()
