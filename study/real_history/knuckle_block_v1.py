"""Real-part history test: the REAL knuckle block (cad/knuckle_block_v1) rebuilt natively in Fusion.

A "mirror" script: build123d (cad/knuckle_block_v1/knuckle_block_v1.py + params/) stays the source of truth
and keeps the checks; this script rebuilds the same part in Fusion with a readable timeline, so Ahaan can
see how it is made. Re-run it after any change to the part. It writes the design `knuckle_block_v1` in
Odinv1 / real_history (a new version each run; the data file is never deleted).

Every cut of the build123d part (block_tools() there) is one Fusion feature here, named after it, so the
two can be read side by side. Nothing is simplified: teardrop holes, the shelf notch, the flexion relief,
the cord groove, the countersunk anchor seat with its drill point, the wire slot, cross hole and tunnel.

Where the numbers come from (no hand-copied values):
- params/odin_params.py values: user parameters with the same name (via _common.param).
- Constants that live only in the build123d scripts (finger_v2.py, knuckle_block_v1.py) are READ from
  those files: their top-level assignments are evaluated here (Fusion's Python has no build123d, so the
  modules can't be imported, but plain number lines can). A plain number becomes a parameter with that
  value; a value the source computes is written as a Fusion expression of other parameters (so the
  relation shows) and checked against the source's own value: if the source changes its formula, the
  run stops with a message instead of drifting silently.
- Tag [CAD] in a parameter comment = a constant of the build123d script, not of params/.

Frame = the real STEP's frame (cad/knuckle_block_v1/export/knuckle_block.step): MCP pin = X axis through
the origin, the finger points +Y, +Z = back of the hand.

Run inside Fusion through the connector with the loader in study/real_history/README.md (build()).
"""

import ast
import math
import os
import sys
import time
import types

import adsk.core
import adsk.fusion

import _common as C
from _common import Sketch, group, mm, param

NAME = "knuckle_block_v1"
FOLDER = "real_history"
HERE = os.path.join(C.REPO, "study", "real_history")
RENDERS = os.path.join(HERE, "renders")
FINGER_SRC = os.path.join(C.REPO, "cad", "finger_v2", "finger_v2.py")
BLOCK_SRC = os.path.join(C.REPO, "cad", "knuckle_block_v1", "knuckle_block_v1.py")
SQ2 = math.sqrt(2.0)


# ------------------------------------------------------------------ constants read from the build123d scripts
def _constants(path, ns):
    """Evaluate the module-level assignments of a build123d script that need no build123d (numbers, tuples,
    sums of params). Lines that fail (geometry, file paths) are skipped."""
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            try:
                exec(compile(ast.Module([node], []), path, "exec"), ns)
            except Exception:
                pass
    return ns


def sources():
    fin = _constants(FINGER_SRC, {"P": C.P, "math": math})
    fns = types.SimpleNamespace(**{k: v for k, v in fin.items() if k.isupper()})
    blk = _constants(BLOCK_SRC, {"P": C.P, "math": math, "F": fns})
    return {"finger_v2.py": fin, "knuckle_block_v1.py": blk}


SRC = {}

# The cuts of block_tools() in knuckle_block_v1.py that this mirror makes (each feature name ends in [key]).
COVERED = {"notch", "relief", "fork_slot", "pin", "channel", "liner", "socket", "cord_groove", "anchor",
           "wire_slot", "wire_cross", "wire_tunnel", "insert_0", "insert_1"}


def check_tool_list():
    """Stop if block_tools() in the build123d script has a cut this mirror doesn't make (or lost one)."""
    with open(BLOCK_SRC, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "block_tools"][0]
    keys = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Dict):
            keys |= {k.value for k in node.keys if isinstance(k, ast.Constant)}
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == "t":
            sl = node.slice
            if isinstance(sl, ast.Constant):
                keys.add(sl.value)
            elif isinstance(sl, ast.JoinedStr):            # t[f"insert_{i}"]: one per BLOCK_INSERTS entry
                stem = "".join(v.value for v in sl.values if isinstance(v, ast.Constant))
                keys |= {f"{stem}{i}" for i in range(len(SRC["knuckle_block_v1.py"]["BLOCK_INSERTS"]))}
    if keys != COVERED:
        raise ValueError(f"block_tools() cuts changed: new {sorted(keys - COVERED)}, gone {sorted(COVERED - keys)}; "
                         "update this mirror")


def cad(fname, src, why, expr=None, unit="mm"):
    """User parameter for a build123d-script constant. src = (file, name[, index...]). With expr=None the value
    is the source's literal; with expr the expression must give the source's value (else the run stops)."""
    file, name, *idx = src
    value = SRC[file][name]
    for i in idx:
        value = value[i]
    where = f"{name}{''.join(f'[{i}]' for i in idx)}"
    if expr is None:
        expr = f"{float(value)!r} {unit}" if unit else repr(float(value))
    C.local(fname, expr, f"{why} (cad/.../{file} {where})", unit=unit, tag="CAD")
    got = C.ev(fname, unit) * (10.0 if unit == "mm" else 1.0)
    if abs(got - float(value)) > 1e-6:
        raise ValueError(f"parameter {fname} = {expr} gives {got:.6f}, but {file} {where} = {value}: "
                         "the build123d source changed; update this mirror")
    return fname


def check_same(fname, src, unit="mm"):
    """A params/ parameter that the build123d script also names: check they agree."""
    cad_value = SRC[src[0]][src[1]]
    got = C.ev(fname, unit) * 10.0
    if abs(got - cad_value) > 1e-6:
        raise ValueError(f"{fname} = {got} but {src[0]} {src[1]} = {cad_value}")


def _parameters():
    for n in ("BLOCK_W", "BLOCK_BACK", "BLOCK_SOCKET_DEPTH", "PALM_THICKNESS", "MCP_PIN_DORSAL_OFFSET",
              "FINGER_W_BASE", "FINGER_D_BASE", "KNUCKLE_LUG_T", "LUG_SIDE_GAP", "PIN_D", "CLEAR_PIN_PRESS",
              "R_MCP", "TENDON_D", "TENDON_HOLE_EXTRA", "PTFE_SMALL_OD", "PTFE_LARGE_OD", "CLEAR_TUBE_PRESS",
              "RETURN_CORD_D"):
        param(n)
    param("SCREW_PILOT", key="M3")
    param("CSK_HEAD_D", key="M3")
    param("INSERT_HOLE", key=("M3", 0), as_name="INSERT_HOLE_D")
    param("INSERT_HOLE", key=("M3", 1), as_name="INSERT_HOLE_L")
    check_same("INSERT_HOLE_D", ("knuckle_block_v1.py", "INSERT_D"))
    check_same("INSERT_HOLE_L", ("knuckle_block_v1.py", "INSERT_L"))
    fv, kb = "finger_v2.py", "knuckle_block_v1.py"
    local = C.local
    local("CUT_RUNOUT", "1 mm", "cuts run 1 mm past the face they open onto (the build123d tools use +-1)",
          tag="CAD")
    # finger_v2 values the block shares with the finger links
    cad("R_LUG_BASE", (fv, "R_LUG_BASE"), "round front end of the fork lugs (radius about the pin)")
    cad("R_TONGUE1", (fv, "R_TONGUE1"), "round end of the proximal link's tongue")
    cad("SLOT_BACK", (fv, "SLOT_BACK"), "fork slot wall this far behind the tongue's round end")
    cad("TONGUE_W", (fv, "TONGUE_W"), "the finger's tongue: base width minus two lugs and two side gaps",
        "FINGER_W_BASE - 2 * KNUCKLE_LUG_T - 2 * LUG_SIDE_GAP")
    cad("SLOT_W", (fv, "SLOT_W"), "fork slot width: the tongue + a side gap each side", "TONGUE_W + 2 * LUG_SIDE_GAP")
    cad("PIN_PRESS", (fv, "PIN_PRESS"), "dowel hole in the fork lugs (pin held)", "PIN_D + CLEAR_PIN_PRESS")
    cad("CH", (fv, "CH"), "tendon channel: coupon hole size + 0.3 for a long channel",
        "TENDON_D + TENDON_HOLE_EXTRA + 0.3 mm")
    cad("LINER_D", (fv, "LINER_D"), "bore for the 1 x 2 PTFE liner stub", "PTFE_SMALL_OD + CLEAR_TUBE_PRESS")
    cad("LINER_L", (fv, "LINER_L"), "liner stub length")
    cad("CORD_W", (fv, "CORD_W"), "return-cord groove width", "RETURN_CORD_D + 0.4 mm")
    cad("CORD_DEPTH", (fv, "CORD_DEPTH"), "return-cord groove depth", "RETURN_CORD_D + 0.2 mm")
    cad("Z_TOP", (fv, "Z_TOP"), "the finger's back face height at the MCP (pin frame)",
        "-MCP_PIN_DORSAL_OFFSET + FINGER_D_BASE / 2")
    cad("RELIEF_MCP_Y", (fv, "RELIEF_MCP_Y"), "flexion relief: palm side cut away from here forward",
        "-(FINGER_D_BASE / 2 + MCP_PIN_DORSAL_OFFSET + 0.9 mm)")
    cad("RELIEF_Z_MCP", (fv, "RELIEF_Z_MCP"), "flexion relief roof: 0.1 above the lug circle (rule 10a)",
        "-(R_LUG_BASE - 0.1 mm)")
    cad("TD_CAP", (fv, "TD_CAP"), "teardrop holes: the 45 deg point is cut flat at TD_CAP x radius from the axis",
        unit="")
    cad("SEAT_BELOW_FLOOR", (fv, "SEAT_BELOW_FLOOR"), "countersunk seat starts this far below the groove floor")
    cad("SEAT_EXTRA_R", (fv, "SEAT_EXTRA_R"), "seat opens to the head radius + this")
    cad("PILOT_BELOW_TIP", (fv, "PILOT_BELOW_TIP"), "pilot runs this far past the screw tip")
    # knuckle_block_v1 interface and features
    cad("Z_HI", (kb, "Z_HI"), "block back face, flush with the back of the palm",
        "PALM_THICKNESS / 2 - MCP_PIN_DORSAL_OFFSET")
    cad("Z_LO", (kb, "Z_LO"), "block palm face, flush with the palm side", "-PALM_THICKNESS / 2 - MCP_PIN_DORSAL_OFFSET")
    cad("SHELF_T", (kb, "SHELF_T"), "palm frame shelf under the block's rear")
    cad("Z_NOTCH", (kb, "Z_NOTCH"), "block underside where it sits on the shelf", "Z_LO + SHELF_T")
    cad("Y_NOTCH", (kb, "Y_NOTCH"), "shelf notch runs from the rear face to here", "-(LINER_L - RELIEF_MCP_Y) - 1 mm")
    cad("Z_T", (kb, "Z_T"), "tendon line", "-R_MCP")
    cad("SOCKET_D", (kb, "SOCKET_D"), "finger sheath socket", "PTFE_LARGE_OD + CLEAR_TUBE_PRESS")
    cad("Y_SOCKET_FLOOR", (kb, "Y_SOCKET_FLOOR"), "the sheath stops on this floor", "-BLOCK_BACK + BLOCK_SOCKET_DEPTH")
    cad("Y_ANCHOR", (kb, "Y_ANCHOR"), "MCP return-cord anchor screw (M3, vertical, from the back)")
    cad("Z_CORD", (kb, "Z_CORD"), "cord groove floor (= finger_v2's MCP lane)", "Z_TOP - CORD_DEPTH")
    cad("INSERT_X", (kb, "BLOCK_INSERTS", 1, 0), "heat-set inserts this far each side of the centre line")
    cad("INSERT_Y", (kb, "BLOCK_INSERTS", 1, 1), "heat-set inserts' y")
    if tuple(SRC[kb]["BLOCK_INSERTS"][0]) != (-SRC[kb]["BLOCK_INSERTS"][1][0], SRC[kb]["BLOCK_INSERTS"][1][1]):
        raise ValueError("BLOCK_INSERTS is no longer a mirrored pair: update this mirror")
    cad("WIRE_X", (kb, "WIRE_PORT", 0), "sensor-wire tunnel x")
    cad("WIRE_Z", (kb, "WIRE_PORT", 1), "sensor-wire tunnel height")
    cad("WIRE_D", (kb, "WIRE_PORT", 2), "sensor-wire tunnel diameter")
    cad("WIRE_Y0", (kb, "WIRE_Y0"), "the wire tunnel starts at a cross slot here")
    cad("GROOVE_FRONT", (kb, "GROOVE_FRONT"), "the cord groove runs from the anchor to here")
    cad("ANCHOR_SCREW_L", (kb, "ANCHOR_SCREW_L"), "M3 x 6 countersunk anchor screw, overall length")
    cad("ANCHOR_PILOT_R", (kb, "ANCHOR_PILOT_R"), "anchor pilot radius", "SCREW_PILOT_M3 / 2")
    cad("ANCHOR_HEAD_R", (kb, "ANCHOR_HEAD_R"), "anchor head radius", "CSK_HEAD_D_M3 / 2")
    cad("ANCHOR_SEAT_R", (kb, "ANCHOR_SEAT_R"), "seat top radius, then straight up", "ANCHOR_HEAD_R + SEAT_EXTRA_R")
    cad("Z_ANCHOR_SEAT", (kb, "Z_ANCHOR_SEAT"), "seat cone bottom (at the pilot radius)", "Z_CORD - SEAT_BELOW_FLOOR")
    cad("Z_ANCHOR_HEAD", (kb, "Z_ANCHOR_HEAD"), "head top when fully seated",
        "Z_ANCHOR_SEAT + ANCHOR_HEAD_R - ANCHOR_PILOT_R")
    cad("Z_ANCHOR_PILOT", (kb, "Z_ANCHOR_PILOT"), "straight pilot ends here, then a 45 deg drill point",
        "Z_ANCHOR_HEAD - ANCHOR_SCREW_L - PILOT_BELOW_TIP")
    # sizes written inline in block_tools() / fork_slot() / block_profile() (not module constants)
    local("BEVEL_ANGLE", "45 deg", "knuckle_block_v1.py block_profile(): 45 deg chamfer from the lug circle up to "
          "the back face, tangent to the circle (so the block prints on its back)", unit="deg", tag="CAD")
    local("SLOT_Y0", "-(R_TONGUE1 + SLOT_BACK)", "finger_v2.py fork_slot(): the slot wall (the heel stops on it)",
          tag="CAD")
    local("SLOT_LEN", "30 mm", "finger_v2.py fork_slot(): slot length forward from its wall (runs out)", tag="CAD")
    local("RELIEF_FRONT", "8 mm", "knuckle_block_v1.py block_tools() 'relief': box front (runs out)", tag="CAD")
    local("RELIEF_LOW", "-40 mm", "knuckle_block_v1.py block_tools() 'relief': box bottom (runs out)", tag="CAD")
    local("CH_INTO_SOCKET", "0.5 mm", "knuckle_block_v1.py 'channel': runs 0.5 into the socket", tag="CAD")
    local("CH_INTO_SLOT", "1 mm", "knuckle_block_v1.py 'channel': starts 1 in front of the slot wall", tag="CAD")
    local("WIRE_SLOT_INSET", "0.2 mm", "knuckle_block_v1.py 'wire_slot': 0.2 inside the cross hole's diameter",
          tag="CAD")
    local("WIRE_CROSS_RUN", "0.5 mm", "knuckle_block_v1.py 'wire_cross': runs 0.5 past x 0 into the groove",
          tag="CAD")
    local("INSERT_SINK", "0.01 mm", "knuckle_block_v1.py 'insert_i': the hole is placed 0.01 low (run-in)",
          tag="CAD")


# ------------------------------------------------------------------ teardrop holes
def _xyz(h, hv, zv, third=0.0):
    q = {"x": third, "y": third, "z": zv}
    q[h] = hv
    return (q["x"], q["y"], q["z"])


def teardrop(s, h, center, d_expr, at=None):
    """Teardrop hole outline in sketch s (in a plane holding model axis h ('x' or 'y') and z): a circle of
    diameter d_expr with its 45 deg point toward -Z, cut flat at TD_CAP x radius (finger_v2._td_edges).
    center = (h, z) in mm. at = (h_expr, z_expr) dimensions the centre from the origin; or a sketch point to
    make it coincide with. Fully constrained: radius, 2 tangencies, 2 x 45 deg, the cap's distance."""
    r_expr = f"({d_expr}) / 2"
    r = mm(r_expr)
    h0, z0 = center
    sd, hc = r / SQ2, C.ev("TD_CAP", "") * r
    w = r * SQ2 - hc
    right, left = s.point(_xyz(h, h0 + sd, z0 - sd)), s.point(_xyz(h, h0 - sd, z0 - sd))
    arc = s.arc3(right, _xyz(h, h0, z0 + r), left)
    ends = sorted([arc.startSketchPoint, arc.endSketchPoint], key=lambda p: s._coord(p, h))
    lo, hi = ends
    L, R = s.point(_xyz(h, h0 - w, z0 - hc)), s.point(_xyz(h, h0 + w, z0 - hc))
    l1 = s.line(lo, L)
    cap = s.line(L, R)
    l3 = s.line(R, hi)
    s.tangent(arc, l1)
    s.tangent(arc, l3)
    s.radius(arc, r_expr)
    s.angle(cap, l1, "BEVEL_ANGLE", _xyz(h, h0 - w - 0.3, z0 - hc + 0.3))
    s.angle(cap, l3, "BEVEL_ANGLE", _xyz(h, h0 + w + 0.3, z0 - hc + 0.3))
    s.offset(cap, arc.centerSketchPoint, f"TD_CAP * {r_expr}")
    c = arc.centerSketchPoint
    if isinstance(at, tuple):
        s.at(c, h, at[0])
        s.at(c, "z", at[1])
    elif at is not None:
        s.coincident(c, at)
    return arc


def _outer_r(pr):
    """Radius (mm) of the arc in a profile's outer loop (a teardrop region is bounded outside by its arc)."""
    for i in range(pr.profileLoops.count):
        lp = pr.profileLoops.item(i)
        if lp.isOuter:
            rs = [lp.profileCurves.item(j).geometry.radius * 10.0 for j in range(lp.profileCurves.count)
                  if lp.profileCurves.item(j).geometry.curveType == adsk.core.Curve3DTypes.Arc3DCurveType]
            return max(rs) if rs else float("inf")
    return float("inf")


def within(d_expr):
    """Profile filter: the profile lies inside the teardrop of diameter d_expr (nested teardrops)."""
    lim = mm(f"({d_expr}) / 2") + 1e-4
    return lambda pr: _outer_r(pr) <= lim


def rect(s, axes, lo, hi):
    """Axis-aligned rectangle between model coordinates lo and hi (dicts axis -> expression), fully
    dimensioned from the origin. axes = the two model axes of the sketch plane."""
    a, b = axes
    third = [c for c in "xyz" if c not in axes][0]

    def p(u, v):
        q = {third: 0.0, a: u, b: v}
        return (q["x"], q["y"], q["z"])
    c0 = p(mm(lo[a]), mm(lo[b]))
    c1 = p(mm(hi[a]), mm(hi[b]))
    pts, _ = s.rect(c0, c1)
    s.at(pts[0], a, lo[a])
    s.at(pts[0], b, lo[b])
    s.at(pts[2], a, hi[a])
    s.at(pts[2], b, hi[b])
    return pts


# ------------------------------------------------------------------ the build
def _folder():
    project = C._find(C.app().data.dataProjects, C.PROJECT)
    if C._find(project.rootFolder.dataFolders, FOLDER) is None:
        project.rootFolder.dataFolders.add(FOLDER)
        print(f"created folder {C.PROJECT}/{FOLDER}")


def build():
    t0 = time.perf_counter()
    SRC.clear()
    SRC.update(sources())
    check_tool_list()
    _folder()
    old = C.FOLDER
    C.FOLDER = FOLDER                    # _common's document helpers then work in real_history
    try:
        des = C.open_or_create(NAME)
        _build()
        C.finish("Real knuckle_block_v1 mirrored from build123d (study/real_history/knuckle_block_v1.py)")
    finally:
        C.FOLDER = old
    print(f"build time {time.perf_counter() - t0:.1f} s")
    return des


def _build():
    rt = C.root()
    yz, xy, xz = rt.yZConstructionPlane, rt.xYConstructionPlane, rt.xZConstructionPlane
    _parameters()
    r = mm("R_LUG_BASE")
    t = r / SQ2
    zhi, zlo, bb = mm("Z_HI"), mm("Z_LO"), mm("BLOCK_BACK")

    # 1 ------------------------------------------------------------------ body
    with group("Body: side profile (box behind the pin, lug circle, 45° knuckle bevel)  [block_profile]"):
        s = Sketch(yz, "SK Side profile")
        A, B, Cc, D = (s.point(p) for p in ((0, -bb, zhi), (0, -bb, zlo), (0, 0, zlo), (0, 0, -r)))
        I = s.point((0, 2 * t - zhi, zhi))
        s.line(A, B)
        s.line(B, Cc)
        cd = s.line(Cc, D)
        arc = s.arc3(D, (0, r, 0), (0, t, t))
        end = arc.endSketchPoint if s._coord(arc.endSketchPoint, "z") > 0 else arc.startSketchPoint
        hi = s.line(end, I)
        ia = s.line(I, A)
        s.coincident(arc.centerSketchPoint, s.o)
        s.tangent(arc, hi)
        s.radius(arc, "R_LUG_BASE")
        s.angle(hi, ia, "BEVEL_ANGLE", (0, 2 * t - zhi - 3, zhi - 1))
        s.at(A, "y", "-BLOCK_BACK")
        s.at(A, "z", "Z_HI")
        s.at(B, "z", "Z_LO")
        s.at(Cc, "y", "0 mm")
        s.done()
        f = C.extrude_sym(s.profiles(), "BLOCK_W", "new", "Block body [block_profile]")
        f.bodies.item(0).name = "Knuckle block v1"

    # 2 ------------------------------------------------------------------ outer form cuts
    with group("Seat on the frame shelf: notch under the rear  [notch]"):
        s = Sketch(yz, "SK Shelf notch")
        rect(s, ("y", "z"), {"y": "-BLOCK_BACK - CUT_RUNOUT", "z": "Z_LO - CUT_RUNOUT"},
             {"y": "Y_NOTCH", "z": "Z_NOTCH"})
        s.done()
        C.extrude_through(s.profiles(), "cut", "Shelf notch [notch]")
    with group("Flexion relief: room for the finger's palm corner at 90°  [relief]"):
        s = Sketch(yz, "SK Flexion relief")
        rect(s, ("y", "z"), {"y": "RELIEF_MCP_Y", "z": "RELIEF_LOW"}, {"y": "RELIEF_FRONT", "z": "RELIEF_Z_MCP"})
        s.done()
        C.extrude_through(s.profiles(), "cut", "Flexion relief [relief]")

    # 3 ------------------------------------------------------------------ MCP joint
    with group("MCP joint: fork slot + Ø3 dowel hole (teardrop)  [fork_slot, pin]"):
        s = Sketch(xy, "SK Fork slot (top view)")
        rect(s, ("x", "y"), {"x": "-SLOT_W / 2", "y": "SLOT_Y0"}, {"x": "SLOT_W / 2", "y": "SLOT_Y0 + SLOT_LEN"})
        s.done()
        C.extrude_through(s.profiles(), "cut", "Fork slot (the finger's tongue turns in it) [fork_slot]")
        s = Sketch(yz, "SK Dowel hole (teardrop)")
        teardrop(s, "y", (0.0, 0.0), "PIN_PRESS", at=s.o)
        s.done()
        C.extrude_through(s.profiles(), "cut", "Dowel hole Ø3, pressed in both lugs [pin]")

    # 4 ------------------------------------------------------------------ tendon path
    with group("Tendon path: sheath socket, liner bore, tendon channel (teardrops on the tendon line)  "
               "[socket, liner, channel]"):
        s = Sketch(xz, "SK Tendon path (rear view): socket, liner, channel")
        zt = mm("Z_T")
        a1 = teardrop(s, "x", (0.0, zt), "SOCKET_D", at=("0 mm", "Z_T"))
        teardrop(s, "x", (0.0, zt), "LINER_D", at=a1.centerSketchPoint)
        teardrop(s, "x", (0.0, zt), "CH", at=a1.centerSketchPoint)
        s.done()
        C.extrude_span(s.profiles(within("SOCKET_D")), "-BLOCK_BACK - CUT_RUNOUT", "Y_SOCKET_FLOOR", "cut",
                       "Sheath socket Ø4.05 (the sheath stops on its floor) [socket]", "y")
        C.extrude_span(s.profiles(within("LINER_D")), "RELIEF_MCP_Y - LINER_L", "RELIEF_MCP_Y", "cut",
                       "PTFE liner bore [liner]", "y")
        C.extrude_span(s.profiles(within("CH")), "Y_SOCKET_FLOOR - CH_INTO_SOCKET", "SLOT_Y0 + CH_INTO_SLOT", "cut",
                       "Tendon channel [channel]", "y")

    # 5 ------------------------------------------------------------------ return cord anchor
    with group("Return-cord anchor: cord groove + M3 countersunk seat, pilot and drill point  "
               "[cord_groove, anchor]"):
        s = Sketch(xy, "SK Cord groove (top view)")
        rect(s, ("x", "y"), {"x": "-CORD_W / 2", "y": "Y_ANCHOR"}, {"x": "CORD_W / 2", "y": "GROOVE_FRONT"})
        s.done()
        C.extrude_span(s.profiles(), "Z_CORD", "Z_HI + CUT_RUNOUT", "cut", "Cord groove [cord_groove]", "z")
        s = Sketch(yz, "SK Anchor half section (revolved about the screw axis)")
        ya, rp, rs = mm("Y_ANCHOR"), mm("ANCHOR_PILOT_R"), mm("ANCHOR_SEAT_R")
        zp, zs, ztop = mm("Z_ANCHOR_PILOT"), mm("Z_ANCHOR_SEAT"), mm("Z_HI + CUT_RUNOUT")
        pa = s.point((0, ya, zp - rp))
        pb = s.point((0, ya + rp, zp))
        pc = s.point((0, ya + rp, zs))
        pd = s.point((0, ya + rs, zs + rs - rp))
        pe = s.point((0, ya + rs, ztop))
        pg = s.point((0, ya, ztop))
        s.line(pa, pb)
        s.line(pb, pc)
        s.line(pc, pd)
        s.line(pd, pe)
        s.line(pe, pg)
        axis = s.line(pg, pa)
        s.at(pa, "y", "Y_ANCHOR")
        s.at(pa, "z", "Z_ANCHOR_PILOT - ANCHOR_PILOT_R")
        s.dist(pa, pb, "y", "ANCHOR_PILOT_R")
        s.at(pb, "z", "Z_ANCHOR_PILOT")
        s.at(pc, "z", "Z_ANCHOR_SEAT")
        s.dist(pa, pd, "y", "ANCHOR_SEAT_R")
        s.dist(pc, pd, "z", "ANCHOR_SEAT_R - ANCHOR_PILOT_R")
        s.at(pe, "z", "Z_HI + CUT_RUNOUT")
        s.done()
        C.revolve(s.profiles(), axis, "cut", "Anchor: M3 countersunk seat, pilot, drill point [anchor]")

    # 6 ------------------------------------------------------------------ sensor wire port
    with group("Sensor wire port: cross slot from the groove, cross hole, tunnel to the rear face  "
               "[wire_slot, wire_cross, wire_tunnel]"):
        s = Sketch(xy, "SK Wire slot (top view)")
        rect(s, ("x", "y"), {"x": "0 mm", "y": "WIRE_Y0 - WIRE_D / 2 + WIRE_SLOT_INSET"},
             {"x": "WIRE_X + WIRE_D / 2 - WIRE_SLOT_INSET", "y": "WIRE_Y0 + WIRE_D / 2 - WIRE_SLOT_INSET"})
        s.done()
        C.extrude_span(s.profiles(), "WIRE_Z", "Z_HI + CUT_RUNOUT", "cut", "Wire slot [wire_slot]", "z")
        s = Sketch(yz, "SK Wire cross hole (teardrop, side view)")
        teardrop(s, "y", (mm("WIRE_Y0"), mm("WIRE_Z")), "WIRE_D", at=("WIRE_Y0", "WIRE_Z"))
        s.done()
        C.extrude_span(s.profiles(), "-WIRE_CROSS_RUN", "WIRE_X", "cut", "Wire cross hole [wire_cross]", "x")
        s = Sketch(xz, "SK Wire tunnel (teardrop, rear view)")
        teardrop(s, "x", (mm("WIRE_X"), mm("WIRE_Z")), "WIRE_D", at=("WIRE_X", "WIRE_Z"))
        s.done()
        C.extrude_span(s.profiles(), "-BLOCK_BACK - CUT_RUNOUT", "WIRE_Y0", "cut",
                       "Wire tunnel to the rear face [wire_tunnel]", "y")

    # 7 ------------------------------------------------------------------ shelf screws
    with group("Shelf screws: 2 × M3 heat-set insert holes from the notch face  [insert_0, insert_1]"):
        s = Sketch(xy, "SK Insert holes (top view)")
        x, y = mm("INSERT_X"), mm("INSERT_Y")
        p0, p1 = s.point((-x, y, 0)), s.point((x, y, 0))
        s.at(p0, "x", "-INSERT_X")
        s.at(p0, "y", "INSERT_Y")
        s.at(p1, "x", "INSERT_X")
        s.align(p0, p1, "x")
        s.circle(p0, "INSERT_HOLE_D")
        s.circle(p1, "INSERT_HOLE_D")
        s.done()
        C.extrude_span(s.profiles(), "Z_NOTCH - INSERT_SINK", "Z_NOTCH + INSERT_HOLE_L - INSERT_SINK", "cut",
                       "Insert holes M3 [insert_0, insert_1]", "z")

    C.own_count()


# ------------------------------------------------------------------ checks, export, pictures
def open_saved():
    """Open the saved design cold (other documents closed), for checks and pictures."""
    old = C.FOLDER
    C.FOLDER = FOLDER
    try:
        return C.open_existing(NAME)
    finally:
        C.FOLDER = old


def measure(step_path=None):
    """Body volume and box (Fusion's own numbers), every cylinder; optional STEP export."""
    body = C.root().bRepBodies.item(0)
    bb = body.boundingBox
    acc = adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy
    vol = C.root().getPhysicalProperties(acc).volume
    print(f"body {body.name!r}: volume {body.volume * 1000:.3f} mm3 (very high accuracy {vol * 1000:.3f}), "
          f"faces {body.faces.count}, bbox x {bb.minPoint.x * 10:.3f}..{bb.maxPoint.x * 10:.3f}, "
          f"y {bb.minPoint.y * 10:.3f}..{bb.maxPoint.y * 10:.3f}, z {bb.minPoint.z * 10:.3f}..{bb.maxPoint.z * 10:.3f}")
    for cyl in C.cylinders(body):
        print("  cylinder d, axis, point:", cyl)
    C.report(verbose=False)
    C.own_count(verbose=False)
    if step_path:
        em = C.design().exportManager
        em.execute(em.createSTEPExportOptions(step_path, C.root()))
        print("STEP", step_path)


def shots():
    os.makedirs(RENDERS, exist_ok=True)
    for v in ("iso", "front", "right", "iso_bottom"):
        C.screenshot(os.path.join(RENDERS, f"knuckle_block_v1_{v}.png"), v)
