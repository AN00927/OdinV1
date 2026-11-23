"""Forearm layout model v0 — where everything in the forearm goes, and does it fit?

LAYOUT MODEL, NOT PRINTABLE PARTS. PROVISIONAL: the motor sizes in params/N20 are DEFAULT
(no motor has been calipered yet, U9), and so are most bought-part sizes below. Re-run this
script after the motors (T0) and the other parts arrive and are measured.

What it does
  1. Builds the forearm shell envelope (rounded-rectangle sections lofted from the wrist plane,
     y = 0, to the stand-mount face, y = -230) in two versions:
        human  = Ahaan's measured widths (PROJECT_BRIEF §3) with ASSUMED thicknesses;
        design = human + a local flare over the drive bay (PROPOSED, inside Ahaan's "+10 mm").
  2. Places simple envelopes of every forearm component (study 10's recommended layout B).
     The five drives reuse cad/drive_v0's spool and motor stand-in, so a drive here is the
     same drive as on the Stage 1 rig.
  3. Checks clearances: each component to the shell wall, every component pair, and every
     tendon line to the drives it passes. Also writes cross-section tables at chosen stations.
  4. Estimates mass and centre of mass (CAD volumes for printed parts, a parts table for the rest).
  5. Exports STEP files (assembly + one file per group, for renders and for Fusion).

Run:   uv run --no-project --python 3.12 --with build123d python cad/forearm_layout_v0/forearm_layout_v0.py
       (about 1-2 minutes; prints the report and writes export/layout_report.txt)
Frame: hand frame D-024 (params/README.md). Origin = centre of the wrist plane; +X toward the
little finger (ulnar), +Y toward the fingertips, +Z dorsal (back of the hand). The forearm runs
from y = 0 to y = -230. Thumb side = -X = P.RADIAL.

Values marked PROPOSED below are not in params/ yet; study 10 lists the exact lines proposed for
params/odin_params.py. Values marked DEFAULT are typical sizes of a bought part, not measured.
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

# ============================================================== PROPOSED (for params/) =====
FOREARM_LENGTH = 230.0          # PROPOSED: wrist plane -> stand-mount face (Ahaan, 2026-11-22). params says 260.
# Envelope stations (y, width, thickness), human-sized. Widths: Ahaan's measurements (MEASURED).
# The halfway station is ASSUMED to sit at y = -115 (half of 230); the "near elbow" one at the stand face.
# Thicknesses at -115 / -230 were not measured: ASSUMED 0.80 / 0.85 x width (a real forearm is flatter
# than round). Ask Ahaan to measure them (study 10, open question 1).
T_RATIO_MID, T_RATIO_ELBOW = 0.80, 0.85          # ASSUMED
HUMAN_STATIONS = [
    (0.0, P.REF_WRIST_WIDTH, P.REF_WRIST_THICKNESS),
    (-115.0, P.REF_FOREARM_DIA_MID, T_RATIO_MID * P.REF_FOREARM_DIA_MID),
    (-FOREARM_LENGTH, P.REF_FOREARM_DIA_ELBOW, T_RATIO_ELBOW * P.REF_FOREARM_DIA_ELBOW),
]
FLARE_Y = -45.0                 # PROPOSED: station of the local flare over the drive bay
FLARE_W, FLARE_T = 4.0, 3.0     # PROPOSED: extra width / thickness at FLARE_Y (fades to 0 at y = 0 and -115)
GROWTH_MAX = 10.0               # Ahaan's limit: up to about +10 mm over human size, where needed
CORNER_FRAC = 0.25              # PROPOSED: outer corner radius = 0.25 x thickness ("blocky" style)
WALL = P.SHELL_WALL             # 2.5 mm (params, PROVISIONAL)
Z_SPLIT = 2.0                   # PROPOSED: palmar tray / dorsal covers split height
COVER_SPLIT_Y = -97.0           # front cover (wrist + drive bay) / rear cover (battery + electronics)

# ---- y stations of the zones (PROPOSED) ----
BULKHEAD_T = 5.0                # wrist bulkhead (forearm side of the wrist joint): y 0 .. -5
ADJ_LEN = 8.0                   # barrel adjusters (sheath stops) behind the bulkhead
COUPLER_LEN = 8.0               # DEFAULT: crimped loop + hook
BAY_END = -(BULKHEAD_T + ADJ_LEN + P.TENDON_TRAVEL + COUPLER_LEN + 0.5)   # = -47.0
CART_FRONT_T = 2.0              # cartridge front plate (tendon comb)
DRIVE_PITCH = 15.0              # PROPOSED: drive spacing along Y (12 mm body + 3 mm air)
RIB_HALF = 7.0                  # half-depth (Y) of a drive's face / bearing rib
LAYER_Z = 11.0                  # PROPOSED: dorsal layer axis z = +11, palmar z = -11 -> 12 mm tendon lane
FIREWALL = (-97.0, -100.0)      # PROPOSED: bulkhead between the drive bay and the battery/electronics bay
END_CAP_T = 12.0                # stand-mount end cap: y -218 .. -230

# ---- bought parts (DEFAULT, nominal; caliper on arrival) ----
CABLE_EXIT = 6.0                # DEFAULT: room behind the encoder board for its plug + cable bend (axial plug)
CELL_D, CELL_L = 18.5, 65.2     # DEFAULT: 18650 flat-top cell (genuine cells 18.3-18.6 x 64.8-65.2)
CELL_CONTACT = 4.9              # DEFAULT: spring + button contact per end, compressed
CELL_PITCH = 20.5               # cell centre spacing (1.5 mm rib between cells)
FOAM = 1.5                      # foam pad under the hatch
BOARD_STACK = 18.0              # perfboard + female headers + plug-in module + solder tails
POWER_BOARD = (50.0, 38.0)      # x, y: 5 x DRV8833 (18x16) + INA226 in a 2x3 grid + motor plugs (est.)
LOGIC_BOARD = (50.0, 68.0)      # x, y: ESP32-S3-DevKitC-1 (26 x 63-70) + mux + LDO + MP1584 + plugs (est.)
BOARD_X0 = 0.0
# Wrist interface: 5 channels (x, z). Each drive's tendon runs from its spool to its channel.
# Tendon routing (study 10 §6): front drives go straight; rear drives slope through the central lane.
DRIVES = [  # name, digit, layer (+1 dorsal / -1 palmar), slot (0 front), spool side (+1 = +X)
    ("D1", "index", +1, 0, RADIAL),
    ("D2", "ring", +1, 1, -RADIAL),
    ("D3", "little", +1, 2, -RADIAL),
    ("P1", "thumb", -1, 0, RADIAL),
    ("P2", "middle", -1, 1, RADIAL),
]
CHANNEL_Z = {"D1": 7.5, "D2": 0.0, "D3": -5.5, "P1": -7.5, "P2": 1.0}    # PROPOSED: z where each tendon
                                                                            # crosses the comb (y = BAY_END)
# Where each tendon crosses the wrist plane (y = 0), (x, z): the interface the palm design starts from.
# None = straight on from the comb (no bend). The rear drives' tendons slope through the lane, so they
# turn 13-17 deg at the comb (PTFE-lined hole or polished steel pin, rule 11) toward these points, which
# sit near mid-thickness in finger order and keep the Ø7 adjusters >= 8.5 mm apart (study 10 §6).
WRIST_XZ = {"D1": (RADIAL * 16.0, 8.0), "P1": None, "P2": (RADIAL * 5.0, 6.0), "D2": (-RADIAL * 8.0, -4.0),
            "D3": (-RADIAL * 16.0, -10.0)}                                  # PROPOSED
FLOOR_ITEMS = ("hand_harness", "hand_connector")   # lie on the shell floor by design: left out of "tightest"

# ---- PLA and part masses (E = estimate, V = verified; sources in study 10 §9) ----
PLA_DENSITY = 1.24              # g/cm3 [V] UltiMaker PLA TDS (mechanics_materials_literature.md)
AL_DENSITY = 2.70               # g/cm3 [V] aluminium 6061
FILL = {"shell": 1.0, "cap": 0.75, "firewall": 0.9, "cartridge": 0.85, "battery_tray": 0.9}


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


def flare(y):
    """Local flare over the drive bay: 0 at y = 0, peak at FLARE_Y, 0 again at -115."""
    if y >= 0 or y <= -115:
        return 0.0, 0.0
    f = y / FLARE_Y if y >= FLARE_Y else (y + 115.0) / (FLARE_Y + 115.0)
    return FLARE_W * f, FLARE_T * f


def envelope(y, kind):
    w, t = human(y)
    if kind == "design":
        dw, dt = flare(y)
        w, t = w + dw, t + dt
    return w, t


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
    ys_out = [0.0, FLARE_Y, -115.0, -218.0]
    outer = loft_y(ys_out, kind)
    inner = loft_y([-BULKHEAD_T, FLARE_Y, -115.0, -218.5], kind, inset=WALL)
    tube = outer - inner                                  # closed at the wrist (bulkhead), open at -218
    cap_outer = loft_y([-218.0, -FOREARM_LENGTH], kind)
    pocket = loft_y([-217.9, -218.0 - (END_CAP_T - 4.0)], kind, inset=WALL)
    cap = cap_outer - pocket                              # 4 mm end plate + side walls
    # bosses for the inserts (axial 1/4"-20 at the centre, palmar 1/4"-20, 4 x M4 for the stand plate)
    yb0, yb1 = -218.0, -226.0
    cap += Pos(0, (yb0 + yb1) / 2, 0) * Rot(90, 0, 0) * Cylinder(9.0, yb0 - yb1)
    _, hh, _ = interior(-222.0, kind)
    cap += Pos(0, -224.0, -hh + 7.0) * Box(18.0, 12.0, 14.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            cap += Pos(sx * 15.0, (yb0 + yb1) / 2, sz * 15.0) * Rot(90, 0, 0) * Cylinder(4.5, yb0 - yb1)
    cap = cap & cap_outer
    return tube, cap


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
    return BAY_END - CART_FRONT_T - 0.5 - RIB_HALF - slot * DRIVE_PITCH     # -56.5, -71.5, -86.5


def to_global(shape, side, y, z):
    """drive_v0 local frame (motor axis X at z = DV.AXIS_Z, gearbox face at x = 0) -> hand frame."""
    s = Pos(OFF, 0, -DV.AXIS_Z) * shape
    if side < 0:
        s = mirror(s, about=Plane.YZ)
    return Pos(0, y, z) * s


def x_box(x0, x1, dy, dz, z=0.0):
    return Pos((x0 + x1) / 2, 0, z + DV.AXIS_Z) * Box(x1 - x0, dy, dz)


def build_drive(name, layer, slot, side):
    y, z = drive_y(slot), layer * LAYER_Z
    motor = to_global(DV.motor_dummy(), side, y, z)
    plug = to_global(x_box(X_MIN, X_ENC_REAR, N["body_w"], N["body_h"]), side, y, z)
    spool, _ = DV.make_spool(SPOOL_R[1])
    spool = to_global(spool, side, y, z)
    stub = to_global(DV.x_cyl(DV.STUB_D / 2, X_PILLAR0 + DV.BRG["B"] - (SPOOL_END - DV.STUB_SOCKET_L),
                              SPOOL_END - DV.STUB_SOCKET_L), side, y, z)
    keepout = to_global(x_box(X_MIN, 0.0, N["body_w"], N["body_h"]), side, y, z)   # body+encoder+plug
    return dict(name=name, y=y, z=z, side=side, layer=layer, slot=slot, motor=motor, plug=plug,
                spool=spool, stub=stub, keepout=keepout,
                x_wind=side * (WIND_LOCAL + OFF))


def build_cartridge(drives):
    """Four plates across the drives (gearbox-face plates and bearing plates), rails, front comb, rear plate.
    The plates are flat 2D profiles: printable in PLA, or cut from 3 mm aluminium (study 10 §7)."""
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


Y_ADJ = -(BULKHEAD_T + ADJ_LEN)          # -13: rear face of the adjusters (where the couplers stop)


def tendon_path(d, r_spool):
    """Spool tangent point T, comb point C (y = BAY_END) and adjuster point A (y = Y_ADJ), plus the bend at C."""
    zc = CHANNEL_Z[d["name"]]
    ty, tz = tangent_point(d["y"], d["z"], r_spool, BAY_END, zc, d["layer"])
    T = Vector(d["x_wind"], ty, tz)
    C = Vector(d["x_wind"], BAY_END, zc)
    w = WRIST_XZ[d["name"]]
    W = Vector(d["x_wind"], 0.0, zc) if w is None else Vector(w[0], 0.0, w[1])
    A = point_at_y(C, W, Y_ADJ)
    u1, u2 = (C - T).normalized(), (A - C).normalized()
    bend = math.degrees(math.acos(max(-1.0, min(1.0, u1.dot(u2)))))
    return T, C, A, bend


def point_at_y(p, q, y):
    """Point on the line p->q (extended) at the given y."""
    f = (y - p.Y) / (q.Y - p.Y)
    return p + (q - p) * f


def tendon_lines(drives, r_spool):
    out = {}
    for d in drives:
        T, C, A, bend = tendon_path(d, r_spool)
        out[d["name"]] = (rod(0.3, tuple(T), tuple(C)), (T.Y, T.Z), bend, rod(0.3, tuple(C), tuple(A)))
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
        _, Cp, A, _ = tendon_path(d, SPOOL_R[1])
        A5, A8 = point_at_y(Cp, A, -BULKHEAD_T), point_at_y(Cp, A, 8.0)
        C[f"adjuster_{d['name']}"] = (rod(3.5, tuple(A5), tuple(A)), "interface", 1.5,
                                      "E: M4 hollow adjuster + nut (sheath stop)", True)
        C[f"coupler_travel_{d['name']}"] = (rod(2.5, tuple(A), tuple(Cp)), "interface", 0.5,
                                            "E: crimp + hook, Ø4 (whole travel)", False)
        C[f"sheath_{d['name']}"] = (rod(P.PTFE_LARGE_OD / 2, tuple(A8), tuple(A5)), "interface", 0.3,
                                    "E: PTFE 2x4 sheath crossing the wrist", True)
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
                                   sx * CELL_PITCH / 2, zc), "battery", 46.0, "E: 18650 45-48 g", False)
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
        C[f"insert_m4_{i}"] = (ycyl(2.9, -FOREARM_LENGTH, -FOREARM_LENGTH + 8.0, sx * 15.0, sz * 15.0), "mount",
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
    skip = [("drive_", "cartridge"), ("spool_", "cartridge"), ("adjuster_", "coupler_travel_"),
            ("adjuster_", "sheath_"), ("cell_", "battery_tray"), ("cell_", "battery_contacts"),
            ("battery_contacts", "battery_tray"), ("insert_", "insert_"), ("usb_plug_zone", "logic_board"),
            ("cartridge", "coupler_travel_"), ("coupler_travel_", "sheath_"), ("hand_connector", "hand_harness")]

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

    def add_printed(name, shape, fill, density=PLA_DENSITY, note="CAD volume"):
        v = sum(s.volume for s in shape.solids()) / 1000.0
        c = shape.center()
        rows.append((name, v * density * fill, c.Y, c.Z, f"{note}: {v:.1f} cm3 x {density} x {fill}"))
    for n in ("palmar_tray", "front_cover", "rear_cover", "battery_hatch"):
        add_printed(n, shell_parts[n], FILL["shell"])
    add_printed("end_cap", shell_parts["cap"], FILL["cap"])
    add_printed("firewall", shell_parts["firewall"], FILL["firewall"])
    add_printed("drive_cartridge (PLA)", cart, FILL["cartridge"])
    v_cart = sum(s.volume for s in cart.solids()) / 1000.0
    for d in drives:
        c = d["motor"].center()
        rows.append((f"motor_{d['name']}", 15.0, c.Y, c.Z, "V: N20 + encoder 15 g (SparkFun datasheet)"))
        rows.append((f"spool+stub+683_{d['name']}", 1.8, d["y"], d["z"], "E: spool 0.7 + pin 0.45 + 683 0.6"))
    for n, (s, g, m, note, _) in comps.items():
        if n == "stand_plate":
            continue
        if n == "battery_tray":
            add_printed(n, s, FILL["battery_tray"])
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
    out.append(f"   (cartridge plates in aluminium instead of PLA: {cart_al:.0f} g instead of "
               f"{v_cart * PLA_DENSITY * FILL['cartridge']:.0f} g; 0.8 = pockets)")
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


# ============================================================== main ======================
def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = [f"forearm_layout_v0 — provisional layout check (motor sizes DEFAULT). Drive span {DRIVE_SPAN:.1f} mm "
           f"(encoder plug {CABLE_EXIT:.0f} mm incl.), service bay ends y = {BAY_END:.1f}."]
    drives = [build_drive(n, layer, slot, side) for (n, digit, layer, slot, side) in DRIVES]
    for (n, digit, *_), d in zip(DRIVES, drives):
        d["digit"] = digit
    cart = build_cartridge(drives)
    tendons_by_r = {r: tendon_lines(drives, r) for r in SPOOL_R}
    out.append("\nDrive map (spool r = %.1f): drive, digit, axis (y, z), spool side, tendon at the wrist plane (x, z), "
               "bend at the comb" % SPOOL_R[1])
    for d in drives:
        T, Cp, A, bend = tendon_path(d, SPOOL_R[1])
        W = point_at_y(Cp, A, 0.0)
        out.append(f"   {d['name']} {d['digit']:7s} y {d['y']:6.1f} z {d['z']:+5.1f}  spool {'+X' if d['side'] > 0 else '-X'}"
                   f"  wrist ({W.X:+6.2f}, {W.Z:+6.2f})  adjuster ({A.X:+6.2f}, {A.Z:+6.2f})  bend {bend:4.1f} deg")
    results = {}
    shells = {}
    for kind in ("human", "design"):
        tube, cap = build_shell(kind)
        comps = build_components(drives, kind)
        fw = loft_y([FIREWALL[0], FIREWALL[1]], kind, inset=WALL) - box(-24.0, 24.0, FIREWALL[0] + 1,
                                                                           FIREWALL[1] - 1, -22.0, -12.0)
        shells[kind] = dict(tube=tube, cap=cap, firewall=fw, comps=comps)
        results[kind] = run_checks(kind, shells[kind], cart, drives, comps, tendons_by_r, out)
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
