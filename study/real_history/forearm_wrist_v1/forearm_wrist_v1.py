"""Mirror of the REAL forearm wrist end (cad/forearm_wrist_v1) in Fusion: designs `collar` and `lid`.

build123d (cad/forearm_wrist_v1/forearm_wrist_v1.py + params/) stays the source of truth; this rebuilds the same printed
PETG parts in Fusion with a readable timeline (Odinv1 / real_history / forearm_wrist_v1 / collar or lid, a new version each
run).
- collar = build_collar() (export/collar.step): the wrist bulkhead (y 0 .. -5) and the service bay's floor and side walls up
  to z = FOREARM_SPLIT_Z, with the lid's screw tabs, the tray's joint pads, the connector arms, harness clips, the five
  tendon holes, the hand's wrist screws and dowels, the harness opening, the engraved T I M R L and the tick scale.
- lid = build_lid() (export/lid.step): the bay's top half-shell (z >= FOREARM_SPLIT_Z, y -5 .. -47), the same loft shell cut at
  the split, with the wall pads round the lid screw, the two board rails, the board's two M2 pilots, the lid screw's
  countersunk holes and the mode switch and LED holes.
  Hand frame (D-024): +X toward the little finger, +Y distal, +Z dorsal; the forearm runs from y = 0 toward -Y.
The screws, dowels, inserts, sheaths, couplers, the connector board, the switch, the LED and the switch board are bought parts
or other parts: left out.

The outside is ONE ruled loft between two rounded-rectangle sections (y 0 and y -47, corner radius = FRAC x thickness).
Every size of a section is linear in y, so a ruled loft between ANY two sections of the same inset lies on the same
surface: the source uses that for the inner wall, the tab band and the trim. The loft helpers below (loft_parameters,
section, loft, loft_y) are used by both designs as they are (the lid's shell, pad band and rail trim are such lofts).

Every step of build_collar() is one Fusion feature (or a few, where one build123d Boolean needs a helper body), in the same
order, named in plain words and ending in the build123d step in brackets. Numbers: params/ values keep their names and tags;
constants of forearm_wrist_v1.py (and the teardrop cap it takes from coupler_v1.py) are READ from it ([CAD]); computed values
are Fusion expressions checked against the source's value; the inline numbers of the build functions are [CAD] parameters
naming where they come from. The run stops if any function or assignment this mirror follows changes (SOURCE_HASHES).

Run inside Fusion with the loader in study/real_history/README.md: mirror_all.run(["forearm_wrist_v1"]).
"""

import math
import os
import sys

if __name__ == "__main__":                    # plain Python: python -I study/real_history/forearm_wrist_v1/forearm_wrist_v1.py
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _mirror as M  # noqa: E402

try:                                  # inside Fusion
    import adsk.core
    import adsk.fusion

    import _common as C
    from _common import Sketch, group, mm, param
    from _mirror import cad, check_same, place_points, polygon
except ImportError:                   # plain Python: only the source hashes (python -I ... --hashes)
    adsk = C = None

FOLDER = "forearm_wrist_v1"
DESIGNS = ("collar", "lid")
FW_FILE = M.cad_path("forearm_wrist_v1", "forearm_wrist_v1.py")
CV1_FILE = M.cad_path("coupler_v1", "coupler_v1.py")
FW = "forearm_wrist_v1.py"
CV1 = "coupler_v1.py"
DIGITS = ("thumb", "index", "middle", "ring", "little")
TRACE = False                         # scratch(trace=True): print Fusion's volume after every feature

# Short hashes of the code of every function / assignment this mirror follows (_mirror.source_hash: comments and spacing
# don't count, any other change does). If one changes the run stops: check the mirror against the new code, then store
# the new hash the message prints. (python -I study/real_history/forearm_wrist_v1/forearm_wrist_v1.py --hashes)
SOURCE_HASHES = {
    "_station": "575c49a7ff08", "wt": "36d98561f401", "inner_half": "06595886f212", "sec": "9788ea6021a8",
    "loft_y": "bcbf14949518", "box": "f6b439720564", "rod": "b720a273faff", "cone": "bfd6b861b598",
    "td_rod": "7372359496cb", "prism_yz": "36da28851827", "tendon_line": "97dd82418f77", "point_at_y": "10003d5cdf8e",
    "side_band": "77590d1225aa", "lid_tabs": "ff7f8afc5654", "tab_insert_holes": "459da772acd3",
    "joint_pads": "4c4bdbe3ff79", "csk_holes_x": "924a41471c48", "arms": "685341a20ecf", "arm_pilots": "51b3c74db55b",
    "floor_z": "cc010a29a96e", "bayface_clips": "97f9cc5847e7", "floor_clips": "84b51c7f19bf",
    "labels": "c4967c3ccbd1", "tick_scale": "01f49648d4b4", "build_collar": "ec096474cacf", "RADIAL": "47412d8e6625",
    "Y0": "f9a2b8f618ab", "BH": "a514be0f98b2", "WALL": "e34c64f66963", "ZS": "89af9f9e0a10", "FRAC": "213773c72a81",
    "HOLE_D": "dbf2f15cddb4", "M3_CLEAR": "ea53da0f2a12", "M2_PILOT": "0b0088a07f54", "INS_D": "39ffc6603128",
    "CSK_D": "75f85066d753", "DOWEL_HOLE": "f2de7c681703", "HO_X": "1bb661c51aaa", "HC": "821fd0e6b731",
    "EF_CHAMFER": "148e1c8b4abb", "HOLE_CHAMFER": "1c65a5b6d69b", "LID_GAP": "2951de24121b", "PAD": "5b2e770943bd",
    "TG": "3cbfc670cb6e", "TAB_T": "d6474aec5d55", "TAB_Z": "883814f42c93", "FRONT_TAB_Y": "be1d18fc947a",
    "ARM_W": "ba28970b9562", "ARM_X_IN": "8d2cdc784a8a", "ARM_PILOT_DEPTH": "27a395f90175", "FH_X": "e737c855db1f",
    "FH_T": "6acfdd147094", "CLIP_T": "3860f0bd2aac", "CLIP_LIP": "386f74275d7a", "CLIP_Z_BAYFACE": "f4bf168f9413",
    "CLIP_Y_FLOOR": "ad1a83c6e6c4", "TD_UP": "bfec6129a240", "TD_CAP": "27d056e931d2", "W_0": "319487e09bb9",
    "W_B": "8735f7caa4d8", "LABEL": "b3e855ff63b3", "DIGITS": "e278bc0e1f53",
}
CV1_HASHES = {"td_edges": "3e382f901e15", "TD_CAP": "3f54997eabc6"}   # coupler_v1.py
# The same for the lid (job 6b): every function and value build_lid() reaches. Kept apart from the collar's, so a change to
# code only one of them uses stops only that design.
LID_SOURCE_HASHES = {
    "_station": "575c49a7ff08", "wt": "36d98561f401", "inner_half": "06595886f212", "sec": "9788ea6021a8",
    "loft_y": "bcbf14949518", "box": "f6b439720564", "rod": "b720a273faff", "cone": "bfd6b861b598",
    "td_rod": "7372359496cb", "prism_yz": "36da28851827", "lid_pads": "5ea3d95532e2", "csk_holes_x": "924a41471c48",
    "board_top_z": "c931795c219a", "build_lid": "9ea95f4f0c40", "Y0": "f9a2b8f618ab", "BH": "a514be0f98b2",
    "WALL": "e34c64f66963", "ZS": "89af9f9e0a10", "FRAC": "213773c72a81", "M3_CLEAR": "ea53da0f2a12",
    "M2_PILOT": "0b0088a07f54", "CSK_D": "75f85066d753", "PAD": "5b2e770943bd", "TAB_Z": "883814f42c93",
    "FRONT_TAB_Y": "be1d18fc947a", "TD_UP": "bfec6129a240", "TD_CAP": "27d056e931d2", "W_0": "319487e09bb9",
    "W_B": "8735f7caa4d8", "RAIL_X": "e04946f11c63", "RAIL_W": "395e597d1fab", "RAIL_Y": "c5c066a5fbe4",
    "SB_SCREWS": "7070b50781c9", "SW_GAP": "813d44f74487", "SW": "2004a8d6590b", "SW_HOLE": "10104ec4265a",
    "LED_D": "c6129d6f83cc", "LED_HOLE": "fc0e9ce61246",
}   # (python -I study/real_history/forearm_wrist_v1/forearm_wrist_v1.py --hashes prints them)
LID_HASHED = ("_station", "wt", "inner_half", "sec", "loft_y", "box", "rod", "cone", "td_rod", "prism_yz", "lid_pads",
              "csk_holes_x", "board_top_z", "build_lid",
              # module-level values
              "Y0", "BH", "WALL", "ZS", "FRAC", "M3_CLEAR", "M2_PILOT", "CSK_D", "PAD", "TAB_Z", "FRONT_TAB_Y", "TD_UP",
              "TD_CAP", "W_0", "W_B", "RAIL_X", "RAIL_W", "RAIL_Y", "SB_SCREWS", "SW_GAP", "SW", "SW_HOLE", "LED_D",
              "LED_HOLE")
HASHED = ("_station", "wt", "inner_half", "sec", "loft_y", "box", "rod", "cone", "td_rod", "prism_yz", "tendon_line",
          "point_at_y", "side_band", "lid_tabs", "tab_insert_holes", "joint_pads", "csk_holes_x", "arms", "arm_pilots",
          "floor_z", "bayface_clips", "floor_clips", "labels", "tick_scale", "build_collar",
          # module-level values
          "RADIAL", "Y0", "BH", "WALL", "ZS", "FRAC", "HOLE_D", "M3_CLEAR", "M2_PILOT", "INS_D", "CSK_D", "DOWEL_HOLE",
          "HO_X", "HC", "EF_CHAMFER", "HOLE_CHAMFER", "LID_GAP", "PAD", "TG", "TAB_T", "TAB_Z", "FRONT_TAB_Y", "ARM_W",
          "ARM_X_IN", "ARM_PILOT_DEPTH", "FH_X", "FH_T", "CLIP_T", "CLIP_LIP", "CLIP_Z_BAYFACE", "CLIP_Y_FLOOR", "TD_UP",
          "TD_CAP", "W_0", "W_B", "LABEL", "DIGITS")


def hashes():
    """Every hash this mirror stores, as the source gives it now (plain Python): the collar's, coupler_v1's, the lid's."""
    return ({n: M.source_hash(FW_FILE, n) for n in HASHED}, {n: M.source_hash(CV1_FILE, n) for n in CV1_HASHES},
            {n: M.source_hash(FW_FILE, n) for n in LID_HASHED})


def sources(design="collar"):
    """Read the build123d scripts' constants (forearm_wrist_v1.py with its plain-math functions, for W_0 = _station(Y0)) and
    stop if the code this design follows changed (design = "collar" or "lid": each has its own list of hashes)."""
    M.load([(CV1, CV1_FILE, {}, False), (FW, FW_FILE, {"CP": CV1}, True)])
    mine, names = (LID_SOURCE_HASHES, LID_HASHED) if design == "lid" else (SOURCE_HASHES, HASHED)
    if mine:
        want = {(FW_FILE, n): h for n, h in mine.items()}
        want.update({(CV1_FILE, n): h for n, h in CV1_HASHES.items()})
        M.check_sources(want)
        missing = set(names) - set(mine)
        if missing:
            raise ValueError(f"no stored hash for {sorted(missing)}")


def _src():
    return M.SRC[FW]


def _inline(name, value, why, unit="mm"):
    """A number written inline in a build function of forearm_wrist_v1.py: a [CAD] parameter naming where it is from."""
    return C.local(name, f"{float(value)!r} {unit}" if unit else repr(float(value)), why, unit=unit, tag="CAD")


def _derived(name, expr, why, src=None, unit="mm"):
    """A value forearm_wrist_v1.py computes: a [CAD] parameter written as the formula; src = (file, name[, i]) to check it
    against the source's own value."""
    if src is not None:
        return cad(name, src, why, expr, unit=unit)
    return C.local(name, expr, why, unit=unit, tag="CAD")


def _agree(what, got, want, tol=1e-6):
    if abs(got - float(want)) > tol:
        raise ValueError(f"{what} = {got:.6f} but the source gives {float(want):.6f}: update this mirror")


def _t(label):
    if TRACE:
        print(f"  volume after {label}: {M.fusion_volume():.5f}")


# ================================================================== the loft helpers (shared with the lid, job 6b)
def _segment(y):
    """Index i of the FOREARM_STATIONS pair (i, i + 1) that _station(y) interpolates in (stations sorted front to back)."""
    st = sorted(M.P.FOREARM_STATIONS, key=lambda s: -s[0])
    order = sorted(range(len(M.P.FOREARM_STATIONS)), key=lambda i: -M.P.FOREARM_STATIONS[i][0])
    for k in range(len(st) - 1):
        if st[k + 1][0] <= y <= st[k][0]:
            return order[k], order[k + 1]
    raise ValueError(y)


def loft_parameters():
    """The shell's two loft sections: LOFT_Y0 / LOFT_YB (params COLLAR_LOFT_Y), their outer width and thickness W_0, T_0,
    W_B, T_B (interpolated between the FOREARM_STATIONS that bracket them, as the source's _station()), and the corner
    fraction. Expressions checked against the source's W_0, T_0, W_B, T_B."""
    param("COLLAR_LOFT_Y", key=0, as_name="LOFT_Y0")
    param("COLLAR_LOFT_Y", key=1, as_name="LOFT_YB")
    check_same("LOFT_Y0", (FW, "Y0"))
    check_same("LOFT_YB", (FW, "YB"))
    param("FOREARM_CORNER_FRAC", unit="")
    check_same("FOREARM_CORNER_FRAC", (FW, "FRAC"), unit="")
    for tag, yname, (wn, tn) in (("0", "LOFT_Y0", ("W_0", "T_0")), ("B", "LOFT_YB", ("W_B", "T_B"))):
        i, j = _segment(mm(yname))
        for k in (i, j):
            for idx, q in enumerate("YWT"):
                param("FOREARM_STATIONS", key=(k, idx), as_name=f"ST{k}_{q}")
        f = f"(ST{i}_Y - {yname}) / (ST{i}_Y - ST{j}_Y)"
        _derived(wn, f"ST{i}_W + {f} * (ST{j}_W - ST{i}_W)", f"outer width of the loft section at {yname} (_station(): "
                 f"linear between FOREARM_STATIONS {i} and {j})", (FW, wn))
        _derived(tn, f"ST{i}_T + {f} * (ST{j}_T - ST{i}_T)", f"outer thickness of the loft section at {yname} (_station())",
                 (FW, tn))


def W(y):
    """Outer width of the ruled loft at y (an expression; wt(): linear between the two sections, extrapolated beyond)."""
    if y == "LOFT_Y0":
        return "W_0"
    if y == "LOFT_YB":
        return "W_B"
    return f"(W_0 + (({y}) - LOFT_Y0) / (LOFT_YB - LOFT_Y0) * (W_B - W_0))"


def T(y):
    """Outer thickness of the ruled loft at y (wt())."""
    if y == "LOFT_Y0":
        return "T_0"
    if y == "LOFT_YB":
        return "T_B"
    return f"(T_0 + (({y}) - LOFT_Y0) / (LOFT_YB - LOFT_Y0) * (T_B - T_0))"


def half_in(y, inset="SHELL_WALL"):
    """inner_half(y, inset)[0]: half the width at y, inset (an expression)."""
    return f"({W(y)} / 2 - {inset})"


def floor_in(y, inset="SHELL_WALL"):
    """inner_half(y, inset)[1]: half the thickness at y, inset."""
    return f"({T(y)} / 2 - {inset})"


def _wrap(e):
    e = str(e).strip()
    return e if all(c.isalnum() or c == "_" for c in e) else f"({e})"


PLANES = {}                           # y expression -> its construction plane (one plane per y in a build)


def _plane(y):
    """The construction plane square to Y at y (an expression), made once per build and re-used."""
    key = " ".join(str(y).split())
    if key not in PLANES or not PLANES[key].isValid:
        PLANES[key] = C.plane_at("y", y, f"Plane y {mm(y):g}")
    return PLANES[key]


def section(y, inset=None, name=None):
    """sec(y, inset): the rounded rectangle of the loft at y (an expression), inset by `inset` (an expression or None),
    in a sketch on a plane square to Y at y. Width W(y) - 2 inset, thickness T(y) - 2 inset, corner radius
    FRAC x T(y) - inset (so the corners stay concentric with the outer ones). Returns the Sketch."""
    w, t = W(y), T(y)
    if inset:
        w, t, r = f"{w} - 2 * {_wrap(inset)}", f"{t} - 2 * {_wrap(inset)}", f"FOREARM_CORNER_FRAC * {t} - {_wrap(inset)}"
    else:
        r = f"FOREARM_CORNER_FRAC * {t}"
    yv = mm(y)
    label = f"y {yv:g}" + (f", inset {mm(inset):g}" if inset else "")
    s = Sketch(_plane(y), name or f"SK Section {label} [sec]")
    s.rounded_rect(("x", "z"), yv, w, t, r)
    s.done()
    return s


def loft(s0, s1, op, name, bodies=None):
    """Ruled loft between two section sketches (each one profile). Two sections and free ends: Fusion's loft is straight
    between them (checked against build123d's ruled loft, job 6a). Tangent edges are kept, so the flat sides stay planes
    and the corners cones, one face each as in the source. bodies = the bodies a cut / intersect may touch."""
    lf = C.root().features.loftFeatures
    inp = lf.createInput(C.OPS[op])
    inp.loftSections.add(s0.sk.profiles.item(0))
    inp.loftSections.add(s1.sk.profiles.item(0))
    inp.isSolid = True
    inp.isClosed = False
    inp.isTangentEdgesMerged = False
    if bodies:
        inp.participantBodies = list(bodies)
    f = lf.add(inp)
    f.name = name
    _t(name)
    return f


def loft_y(y0, y1, inset, op, name, bodies=None, sections=None):
    """loft_y(y0, y1, inset) of the source: the two sections and the loft. sections = (s0, s1) already drawn (the trim
    re-uses the outer loft's). Returns (feature, s0, s1)."""
    s0, s1 = sections or (section(y0, inset), section(y1, inset))
    return loft(s0, s1, op, name, bodies), s0, s1


# ================================================================== small sketch and feature helpers
def _teardrop(s, a, b, center, d_expr, roof=-1, cap=None, angle="TD_ANGLE"):
    """Teardrop hole outline in Sketch s on an origin plane holding model axes a and b: a circle of diameter d_expr with
    its 45 deg point toward roof * b (roof -1: toward -b), cut flat `cap` from the centre (default TD_CAP x radius), as
    coupler_v1.td_edges() (forearm_wrist_v1.td_rod: the roof toward the print's up direction TD_UP = -Y). center =
    (a_expr, b_expr): placed with place_points(). Same constraints as _mirror.teardrop: radius, 2 tangencies, 2 x 45 deg,
    the cap's distance from the centre."""
    r_expr = f"({d_expr}) / 2"
    r = mm(r_expr)
    cap = cap or f"TD_CAP * {r_expr}"
    a0, b0 = mm(center[0]), mm(center[1])
    u = 1 if roof > 0 else -1
    sd, hc = r / M.SQ2, mm(cap)
    w = r * M.SQ2 - hc
    third = [c for c in "xyz" if c not in (a, b)][0]

    def P(av, bv):
        q = {third: 0.0, a: av, b: bv}
        return (q["x"], q["y"], q["z"])
    right, left = s.point(P(a0 + sd, b0 + u * sd)), s.point(P(a0 - sd, b0 + u * sd))
    arc = s.arc3(right, P(a0, b0 - u * r), left)
    lo, hi = sorted([arc.startSketchPoint, arc.endSketchPoint], key=lambda p: s._coord(p, a))
    L, R = s.point(P(a0 - w, b0 + u * hc)), s.point(P(a0 + w, b0 + u * hc))
    l1 = s.line(lo, L)
    cap_line = s.line(L, R)
    l3 = s.line(R, hi)
    s.tangent(arc, l1)
    s.tangent(arc, l3)
    s.radius(arc, r_expr)
    s.angle(cap_line, l1, angle, P(a0 - w - 0.3, b0 + u * (hc - 0.3)))
    s.angle(cap_line, l3, angle, P(a0 + w + 0.3, b0 + u * (hc - 0.3)))
    s.offset(cap_line, arc.centerSketchPoint, cap)
    place_points(s, [(arc.centerSketchPoint, {a: center[0], b: center[1]})])
    return arc


def _near(target, tol=0.05):
    """Profile filter: the profile's centroid lies within tol of the model point target (mm, only the coordinates given:
    {axis: value})."""
    def ok(pr):
        c = dict(zip("xyz", C.profile_centroid(pr)))
        return all(abs(c[k] - v) < tol for k, v in target.items())
    return ok


def _cone_cut(profs, start, length, axis, sign, name, bodies=None, taper="-45 deg"):
    """Cut a 45 deg cone: the circles of an origin-plane sketch, moved to model coordinate `start` along `axis` and extruded
    `length` toward sign * axis with a narrowing 45 deg taper (the source's cone(r0, r1, p0, p1) with r0 - r1 = length)."""
    toward = tuple(sign * (k == axis) for k in "xyz")
    agrees = C._agrees(profs, {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis])
    ext = C.root().features.extrudeFeatures
    inp = ext.createInput(profs, C.OPS["cut"])
    inp.startExtent = adsk.fusion.OffsetStartDefinition.create(C.VI(start if agrees else C.negate(start)))
    d = (adsk.fusion.ExtentDirections.PositiveExtentDirection if C._agrees(profs, toward)
         else adsk.fusion.ExtentDirections.NegativeExtentDirection)
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(C.VI(length)), d, C.VI(taper))
    if bodies:
        inp.participantBodies = list(bodies)
    f = ext.add(inp)
    f.name = name
    _t(name)
    return f


def _span(profs, lo, hi, op, name, axis, bodies=None):
    f = C.extrude_span(profs, lo, hi, op, name, axis, bodies=bodies)
    _t(name)
    return f


def _xyz2(a, b, av, bv):
    third = [c for c in "xyz" if c not in (a, b)][0]
    q = {third: 0.0, a: av, b: bv}
    return (q["x"], q["y"], q["z"])


def _rect(s, a, b, a0, a1, b0, b1):
    """Axis-aligned rectangle a0..a1 x b0..b1 (expressions) in an origin-plane sketch: polygon() (each coordinate once)."""
    return polygon(s, (a, b), [(a0, b0), (a1, b0), (a1, b1), (a0, b1)])


def _neg(e):
    return C.negate(e)


def _coords(name, values, prefix, keys=("X", "Z")):
    """Parameters for a params/ tuple of points (WRIST_SCREWS, ...): <prefix><i>_X, <prefix><i>_Z. Returns
    [(expr_0, expr_1), ...]."""
    return [tuple(param(name, key=(i, j), as_name=f"{prefix}{i + 1}_{q}") for j, q in enumerate(keys))
            for i in range(len(values))]


_JIT = [0]


def _free_point(s, xyz, coords):
    """A free sketch point (a hole's centre), dimensioned from the origin along each axis in coords {axis: expr}. Fusion's
    solver refuses a distance dimension to a point drawn at exactly (or within about 0.00001 mm of) a coordinate that
    other points already share, or at a mirror-image position ("over constrained", tested 2026-12-08), although the
    dimensions are independent. So the point is drawn a little off (k x 0.001 mm, different for each point), each
    dimension is added at the drawn size and then given its expression, which moves the point exactly where the
    expression says (checked)."""
    _JIT[0] = _JIT[0] % 8 + 1
    k = _JIT[0]
    axes = list(coords)
    q = list(xyz)
    for n, a in enumerate(axes):
        q["xyz".index(a)] += k * (1.0e-3 if n == 0 else 0.6e-3)
    p = s.point(tuple(q))
    for a in axes:
        v = mm(coords[a])
        if abs(v) < 1e-9:
            other = [b for b in "xyz" if b != a and s._in_plane(b)][0]
            s.align(p, s.o, other)
            continue
        d = s.dm.addDistanceDimension(s.o, p, s._orient(a), s._text(s.o, p))
        d.parameter.expression = coords[a] if v > 0 else C.negate(coords[a])
    for a in axes:
        got = s._coord(p, a) - s._coord(s.o, a)
        if abs(got - mm(coords[a])) > 1e-6:
            raise ValueError(f"{s.name}: point at {a} = {got:.6f}, but {coords[a]} = {mm(coords[a]):.6f}")
    return p


# ================================================================== parameters of the collar
def _parameters():
    loft_parameters()
    for n in ("WRIST_BULKHEAD_T", "SHELL_WALL", "FOREARM_SPLIT_Z", "EF_CHAMFER", "BULKHEAD_TENDON_HOLE_D", "CSK_PAD",
              "PIN_D", "CLEAR_PIN_RUNNING"):
        param(n)
    for fname, src in (("WRIST_BULKHEAD_T", "BH"), ("SHELL_WALL", "WALL"), ("FOREARM_SPLIT_Z", "ZS"),
                       ("EF_CHAMFER", "EF_CHAMFER"), ("BULKHEAD_TENDON_HOLE_D", "HOLE_D"), ("CSK_PAD", "PAD")):
        check_same(fname, (FW, src))
    param("SCREW_CLEAR", key="M3")
    param("SCREW_PILOT", key="M2")
    param("INSERT_HOLE", key=("M3", 0), as_name="INSERT_HOLE_D")
    param("CSK_HEAD_D", key="M3")
    check_same("SCREW_CLEAR_M3", (FW, "M3_CLEAR"))
    check_same("SCREW_PILOT_M2", (FW, "M2_PILOT"))
    check_same("INSERT_HOLE_D", (FW, "INS_D"))
    check_same("CSK_HEAD_D_M3", (FW, "CSK_D"))
    for k, nm in enumerate(("HARNESS_X", "HARNESS_Z", "HARNESS_W", "HARNESS_H")):
        param("WRIST_HARNESS_OPENING", key=k, as_name=nm)
    param("HAND_CONNECTOR", key="y_board", as_name="HC_Y_BOARD")
    param("HAND_CONNECTOR", key=("z", 0), as_name="HC_Z0")
    param("HAND_CONNECTOR", key=("z", 1), as_name="HC_Z1")
    for q in ("y", "z"):
        for k in (0, 1):
            param("TRAY_TONGUE", key=(q, k), as_name=f"TONGUE_{q.upper()}{k}")
    for d in DIGITS:
        D = d.upper()
        for k, q in enumerate("XZ"):
            param("WRIST_TENDON_XZ", key=(d, k), as_name=f"WRIST_{D}_{q}")
            param("COMB_TENDON_XZ", key=(d, k), as_name=f"COMB_{D}_{q}")
    # the local design choices of forearm_wrist_v1.py
    cad("HOLE_CHAMFER", (FW, "HOLE_CHAMFER"), "bay-side 45 deg chamfer of the tendon holes (as the Stage 1 rig)")
    cad("LID_GAP", (FW, "LID_GAP"), "lid's pad to the collar's tabs")
    cad("TAB_T", (FW, "TAB_T"), "lid-screw tab thickness (x), inward from the lid's inner face")
    cad("TAB_Z0", (FW, "TAB_Z", 0), "tab bottom = the split", "FOREARM_SPLIT_Z")
    cad("TAB_Z1", (FW, "TAB_Z", 1), "tab top (keeps 0.5 under the upper wrist screws' washers, z >= 11)")
    cad("FRONT_TAB_Y0", (FW, "FRONT_TAB_Y", 0), "the tabs start 0.1 inside the bulkhead (they grow from its back face)",
        "-WRIST_BULKHEAD_T + 0.1 mm")
    cad("FRONT_TAB_Y1", (FW, "FRONT_TAB_Y", 1), "back end of the tabs")
    cad("ARM_W", (FW, "ARM_W"), "connector arm width (x): 1.6 wall round the M2 pilot")
    cad("ARM_X_IN", (FW, "ARM_X_IN"), "the arms' inner faces line up with the harness opening's sides", "HARNESS_W / 2")
    cad("ARM_PILOT_DEPTH", (FW, "ARM_PILOT_DEPTH"), "M2 pilot depth in the arms, from the board face")
    cad("FH_X0", (FW, "FH_X", 0), "forearm harness band, thumb-side edge (x), on the bay face and the floor")
    cad("FH_X1", (FW, "FH_X", 1), "forearm harness band, little-finger-side edge (x)")
    cad("FH_T", (FW, "FH_T"), "forearm harness band thickness (12 x 28 AWG folded to 8 x 1.5)")
    cad("CLIP_T", (FW, "CLIP_T"), "clip post thickness")
    cad("CLIP_LIP", (FW, "CLIP_LIP"), "clip lip, 45 deg, as wide as it is deep")
    cad("CLIP_Z1", (FW, "CLIP_Z_BAYFACE", 0), "upper bay-face clips: post centre z")
    cad("CLIP_Z2", (FW, "CLIP_Z_BAYFACE", 1), "lower bay-face clips: post centre z")
    cad("CLIP_Y1", (FW, "CLIP_Y_FLOOR", 0), "front floor clips: y of the post's front")
    cad("CLIP_Y2", (FW, "CLIP_Y_FLOOR", 1), "back floor clips: y of the post's front")
    cad("DOWEL_HOLE", (FW, "DOWEL_HOLE"), "dowel hole in the collar: locating fit (pressed in the frame)",
        "PIN_D + CLEAR_PIN_RUNNING")
    C.local("TD_ANGLE", "45 deg", "coupler_v1.py td_edges(): the teardrop roof's sides at 45 deg, tangent to the hole",
            unit="deg", tag="CAD")
    cad("TD_CAP", (FW, "TD_CAP"), "teardrop roofs cut flat at TD_CAP x radius (coupler_v1.TD_CAP, rule 18a)", unit="")
    # inline numbers of the build functions (the hashes stop the run if any of them changes)
    _inline("CUT_X", 60.0, "build_collar(): the cutting boxes reach x -/+60 (beyond the part)")
    _inline("CUT_Z", 40.0, "build_collar(): the elephant-foot cutter reaches z -/+40")
    _inline("CUT_TOP", 60.0, "build_collar(): the lid-half cut reaches z 60")
    _inline("EF_RUN", 1.0, "build_collar(): the elephant-foot cutter starts 1.0 in front of the wrist face")
    _inline("INNER_RUN", 1.0, "build_collar(): the inner loft runs to YB - 1.0 (past the back end)")
    _inline("LID_CUT_RUN", 5.0, "build_collar(): the lid-half cut runs to YB - 5")
    _inline("HOLE_RUN", 1.0, "build_collar(): the holes through the bulkhead run 1.0 past both faces")
    _inline("CHAMFER_LEAD", 0.6, "build_collar(): the tendon-hole chamfer cone starts 0.6 behind the bay face")
    _inline("CHAMFER_RUN", 0.1, "build_collar(): and runs 0.1 past the hole's radius")
    _inline("BAND_START_OUT", 0.2, "side_band(): its outer loft starts 0.2 inside the bulkhead (-BH + 0.2)")
    _inline("BAND_RUN_OUT", 1.0, "side_band(): and runs to YB - 1.0")
    _inline("BAND_START_IN", 0.3, "side_band(): its inner loft starts at -BH + 0.3")
    _inline("BAND_RUN_IN", 2.0, "side_band(): and runs to YB - 2.0")
    _inline("TAB_BOX_X", 40.0, "lid_tabs(): the box that cuts the tabs from the band spans x -/+40")
    _inline("TAB_Z_RUN", 0.01, "lid_tabs(): the tab box starts 0.01 below the split")
    _inline("INSERT_RUN", 0.6, "tab_insert_holes(): the insert hole runs 0.6 past both tab faces")
    _inline("PAD_OVERLAP", 0.05, "joint_pads(): the pad reaches 0.05 into the wall so they fuse")
    _inline("CSK_RUN_OUT", 0.5, "csk_holes_x(): the clearance hole starts 0.5 outside the outer face")
    _inline("CSK_PAST", 1.0, "csk_holes_x(): through = WALL + PAD + 1.0 (the hole runs 1.0 past the pad)")
    _inline("CSK_CONE_OUT", 0.3, "csk_holes_x(): the countersink cone starts 0.3 outside the outer face")
    _inline("CSK_CONE_RUN", 0.1, "csk_holes_x(): and ends 0.1 past the clearance hole's radius")
    _inline("ARM_RUN", 0.1, "arms(): the arms start 0.1 inside the bulkhead (-BH + 0.1)")
    _inline("PILOT_RUN", 0.5, "arm_pilots(): the pilots start 0.5 in front of the board face")
    _inline("CLIP_RUN", 0.1, "bayface_clips(): the posts start 0.1 inside the bulkhead (-BH + 0.1)")
    _inline("CLIP_HALF_H", 1.0, "bayface_clips(): the posts are 2.0 tall (zc -/+ 1.0); the wedges are extruded 2.0")
    _inline("CLIP_OVERLAP", 0.05, "bayface_clips(): the wedge overlaps the post by 0.05 so they fuse")
    _inline("BAND_LIFT", 0.15, "floor_clips(): the band lies 0.15 above the floor")
    _inline("LIP_CLEAR", 0.2, "floor_clips(): the lip is 0.2 above the band")
    _inline("CLIP_FOOT", 2.0, "floor_clips(): the post is H + 2.0 long")
    _inline("CLIP_SINK", 0.5, "floor_clips(): the post reaches 0.5 into the floor (it slopes down toward -Y)")
    _inline("TICK_PITCH", 5.0, "tick_scale(): a tick every 5 mm from the bay face")
    _inline("TICK_SHORT", -3.0, "tick_scale(): odd ticks run from z -3.0 ...")
    _inline("TICK_LONG", -4.5, "tick_scale(): even ticks (10, 20 mm) from z -4.5 ...")
    _inline("TICK_TOP", 0.0, "tick_scale(): ... up to z 0")
    _inline("TICK_IN", 0.5, "tick_scale(): the tick cutter starts 0.5 inside the bay")
    _inline("TICK_DEPTH", 0.4, "tick_scale(): ticks 0.4 deep into the wall")
    _inline("TICK_HALF_W", 0.3, "tick_scale(): ticks 0.6 wide")
    _inline("LABEL_SIZE", 3.0, "labels(): Text(..., font_size=3.0): the font's em size (Arial, build123d's default font)")
    _inline("LABEL_DEPTH", 0.4, "labels(): engraved 0.4 deep")
    for d, (x, z) in LABEL_POS.items():
        _inline(f"LABEL_{d.upper()}_X", x, f"labels(): {d}'s letter centre x")
        _inline(f"LABEL_{d.upper()}_Z", z, f"labels(): {d}'s letter centre z")
    # computed values, as formulas
    _derived("I_TAB", "SHELL_WALL + CSK_PAD + LID_GAP", "lid_tabs(): side_band(WALL + PAD + LID_GAP, TAB_T): the tabs "
             "start this far inside the outer surface")
    _derived("CSK_H", "(CSK_HEAD_D_M3 - SCREW_CLEAR_M3) / 2", "csk_holes_x(): h, the countersink's depth")
    _derived("CLIP_H", "BAND_LIFT + FH_T + LIP_CLEAR + CLIP_LIP", "floor_clips(): H = top - floor, the post's 45 deg rise")
    _derived("CLIP_L", "CLIP_H + CLIP_FOOT", "floor_clips(): L = H + 2.0, the post's length along y")
    for k in (1, 2):
        y = f"CLIP_Y{k}"
        _derived(f"CLIP{k}_FLOOR", f"-{floor_in(y)}", f"floor_clips(): floor_z(y) at clip {k} (the floor's height there)")
        _derived(f"CLIP{k}_BASE", f"-{floor_in(f'{y} - CLIP_L')} - CLIP_SINK", f"floor_clips(): zb of clip {k}: the floor "
                 "at the post's back end, less CLIP_SINK")
    # the LABEL numbers in params form: Fusion's text height is the capitals' height, build123d's font_size the em size
    _inline("ARIAL_EM", 2048.0, "Arial's font units per em (its own metrics): the label sizes below are in these units",
            unit="")
    _inline("ARIAL_CAP", 1466.0, "Arial's capital height in font units (so at font_size 3.0 the capitals are 2.1475 tall)",
            unit="")
    _derived("LABEL_CAP", "LABEL_SIZE * ARIAL_CAP / ARIAL_EM", "the capitals' height at LABEL_SIZE (Fusion's text height)")
    _inline("ARIAL_MID", 56.5, "build123d centres a text line on the font's line box: the capitals' middle sits 56.5 font "
            "units above the given point (measured on the source's letters, the same for all)", unit="")
    _derived("LABEL_RISE", "LABEL_SIZE * ARIAL_MID / ARIAL_EM", "the capitals' middle above the label point")
    for d, units in LABEL_SHIFT.items():
        _inline(f"ARIAL_SHIFT_{d.upper()}", units, f"build123d centres the letter on its advance width, Fusion on its "
                "outline: the outline's middle sits this many font units right of the label point (measured on the "
                "source's letter)", unit="")
    _derived("LABEL_BOX", "2 * LABEL_SIZE", "mirror only: the frame each Fusion text is centred in before it is exploded "
             "(any size that holds the letter)")
    _check_values()


LABEL_POS = {"thumb": (-13.85, -11.6), "index": (-20.6, 8.0), "middle": (-10.0, 4.8), "ring": (11.6, -0.4),
             "little": (20.2, -7.2)}          # labels() pos, copied; checked against the source text in _check_values()
LABEL_SHIFT = {"thumb": 3.5, "index": 3.5, "middle": -1.5, "ring": 67.5, "little": 38.5}   # font units, see _parameters()


def _check_values():
    """Values the mirror writes as formulas or copies, checked against the source's own numbers."""
    import ast
    fn = M._function(FW_FILE, "labels")
    pos = next(n for n in ast.walk(fn) if isinstance(n, ast.Assign) and n.targets[0].id == "pos")
    if ast.literal_eval(pos.value) != LABEL_POS:
        raise ValueError("labels() positions changed; update LABEL_POS in this mirror")
    S = _src()
    for k, yf in enumerate(S["CLIP_Y_FLOOR"], start=1):
        fl = -S["inner_half"](yf)[1]
        top = fl + 0.15 + S["FH_T"] + 0.2 + S["CLIP_LIP"]
        H = top - fl
        _agree(f"CLIP{k}_FLOOR", mm(f"CLIP{k}_FLOOR"), fl)
        _agree("CLIP_H", mm("CLIP_H"), H)
        _agree(f"CLIP{k}_BASE", mm(f"CLIP{k}_BASE"), -S["inner_half"](yf - (H + 2.0))[1] - 0.5)
    _agree("CSK_H", mm("CSK_H"), (S["CSK_D"] - S["M3_CLEAR"]) / 2)
    _agree("I_TAB", mm("I_TAB"), S["WALL"] + S["PAD"] + S["LID_GAP"])
    for name, n in (("LID_SCREWS", 1), ("COLLAR_JOINT_SCREWS", 2), ("WRIST_SCREWS", 4), ("WRIST_DOWELS", 2)):
        if len(getattr(M.P, name)) != n:
            raise ValueError(f"params {name} has {len(getattr(M.P, name))} entries (the mirror was checked with {n}); "
                             "check the mirror's sketches")


# ================================================================== the collar (build_collar)
def _bodies_except(keep):
    rt = C.root()
    return [rt.bRepBodies.item(i) for i in range(rt.bRepBodies.count) if rt.bRepBodies.item(i) not in keep]


def tendon_point(d, y):
    """point_at_y(d, y) as expressions: the tendon line from the wrist point (y 0) to the comb point (y LOFT_YB)."""
    D = d.upper()
    f = f"({y}) / LOFT_YB"
    return (f"WRIST_{D}_X + (COMB_{D}_X - WRIST_{D}_X) * {f}", f"WRIST_{D}_Z + (COMB_{D}_Z - WRIST_{D}_Z) * {f}")


def _collar():
    rt = C.root()
    xy, xz, yz = rt.xYConstructionPlane, rt.xZConstructionPlane, rt.yZConstructionPlane
    PLANES.clear()
    _parameters()
    S = _src()
    BHn = "WRIST_BULKHEAD_T"

    with group("Outer shell: one ruled loft from the wrist section (62.5 × 43.3) to the section at y −47 (70.1 × 52.0), "
               "corners R = 0.25 × thickness  [loft_y(Y0, YB)]"):
        f, s_out0, s_outB = loft_y("LOFT_Y0", "LOFT_YB", None, "new", "Outer shell, ruled loft [loft_y(Y0, YB)]")
        body = f.bodies.item(0)
        body.name = "Collar"

    with group("Elephant-foot chamfer 0.4 round the wrist face: the shell's first 0.4 mm cut down to a ruled loft from the "
               "outline inset 0.4 at y 0 to the shell's own outline at y −0.4  [keep = loft(sec(Y0, EF), sec(Y0 - EF)); "
               "outer - (box - keep)]"):
        f, _, _ = loft_y("LOFT_Y0", "LOFT_Y0 - EF_CHAMFER", None, "new", "Keep: ruled loft inset 0.4 -> 0 [keep]",
                         sections=(section("LOFT_Y0", "EF_CHAMFER"), section("LOFT_Y0 - EF_CHAMFER")))
        keep = f.bodies.item(0)
        keep.name = "Keep (elephant foot)"
        s = Sketch(xz, "SK Elephant-foot cutter (end view)")
        _rect(s, "x", "z", "-CUT_X", "CUT_X", "-CUT_Z", "CUT_Z")
        s.done()
        f = C.extrude_span(s.profiles(), "LOFT_Y0 - EF_CHAMFER", "LOFT_Y0 + EF_RUN", "new", "Cutter box [box]", "y")
        cutter = f.bodies.item(0)
        cutter.name = "Cutter (elephant foot)"
        M.combine(cutter, [keep], "cut", "Cutter less the keep [box - keep]")
        M.combine(body, [cutter], "cut", "Elephant-foot chamfer [outer - (box - keep)]")
        _t("elephant foot")

    with group("Hollow: the inner wall, a ruled loft inset 2.5 from the bay face (y −5) to y −48, cut  "
               "[inner = loft_y(-BH, YB - 1, WALL); outer - inner]"):
        loft_y(f"-{BHn}", "LOFT_YB - INNER_RUN", "SHELL_WALL", "cut", "Inner wall, ruled loft inset 2.5, cut [inner]",
               bodies=[body])

    with group("The lid's half removed: everything above the split (z 2) behind the bulkhead  [box cut]"):
        s = Sketch(xy, "SK Lid half (top view)")
        _rect(s, "x", "y", "-CUT_X", "CUT_X", "LOFT_YB - LID_CUT_RUN", f"-{BHn}")
        s.done()
        _span(s.profiles(), "FOREARM_SPLIT_Z", "CUT_TOP", "cut", "Lid half above the split [box cut]", "z", [body])

    with group("Lid screw tabs: a 6 mm band just inside the shell (from 3.65 to 9.65 in), cut to y −4.9 .. −17, z 2 .. 10.5, "
               "joined  [lid_tabs: side_band & box]"):
        f, _, _ = loft_y(f"-{BHn} + BAND_START_OUT", "LOFT_YB - BAND_RUN_OUT", "I_TAB", "new",
                         "Band, outer side: ruled loft inset 3.65 [side_band]")
        band = f.bodies.item(0)
        band.name = "Tab band"
        loft_y(f"-{BHn} + BAND_START_IN", "LOFT_YB - BAND_RUN_IN", "I_TAB + TAB_T", "cut",
               "Band, inner side: ruled loft inset 9.65, cut [side_band]", bodies=[band])
        s = Sketch(xy, "SK Tab box (top view)")
        _rect(s, "x", "y", "-TAB_BOX_X", "TAB_BOX_X", "FRONT_TAB_Y1", "FRONT_TAB_Y0")
        s.done()
        _span(s.profiles(), "TAB_Z0 - TAB_Z_RUN", "TAB_Z1", "intersect", "Tabs: band within the box [band & box]", "z",
              [band])
        tabs = _bodies_except([body])
        M.combine(body, tabs, "join", "Join the tabs [c += lid_tabs()]")
        _t("tabs")

    with group("Joint pads: the side walls 1.0 thicker inside over the tray tongues, 45° front end  [joint_pads]"):
        s = Sketch(xy, "SK Joint pads (top view)")
        y0, y1 = "TONGUE_Y0", "TONGUE_Y1"
        for sx in (1, -1):
            e = (lambda v: v) if sx > 0 else _neg
            polygon(s, ("x", "y"), [(e(f"{half_in(y0)} + PAD_OVERLAP"), y0),
                                    (e(f"{half_in(f'{y0} - CSK_PAD')} - CSK_PAD"), f"{y0} - CSK_PAD"),
                                    (e(f"{half_in(y1)} - CSK_PAD"), y1), (e(f"{half_in(y1)} + PAD_OVERLAP"), y1)])
        s.done()
        _span(s.profiles(), "TONGUE_Z0", "TONGUE_Z1", "join", "Joint pads, z −12 .. 1 [joint_pads]", "z", [body])

    with group("Connector arms: two 4.8 wide arms on the bulkhead's back face for the connector board  [arms]"):
        s = Sketch(xz, "SK Connector arms (end view)")
        for sx in (1, -1):
            e = (lambda v: v) if sx > 0 else _neg
            _rect(s, "x", "z", e("ARM_X_IN"), e("ARM_X_IN + ARM_W"), "HC_Z0", "HC_Z1")
        s.done()
        _span(s.profiles(), "HC_Y_BOARD", f"-{BHn} + ARM_RUN", "join", "Connector arms [arms]", "y", [body])

    with group("Harness clips on the bay face: four posts either side of the harness band, each with a 45° lip  "
               "[bayface_clips]"):
        s = Sketch(xz, "SK Bay-face clip posts (end view)")
        for zc in ("CLIP_Z1", "CLIP_Z2"):
            _rect(s, "x", "z", "FH_X0 - CLIP_T", "FH_X0", f"{zc} - CLIP_HALF_H", f"{zc} + CLIP_HALF_H")
            _rect(s, "x", "z", "FH_X1", "FH_X1 + CLIP_T", f"{zc} - CLIP_HALF_H", f"{zc} + CLIP_HALF_H")
        s.done()
        _span(s.profiles(), f"-{BHn} - (FH_T + CLIP_LIP)", f"-{BHn} + CLIP_RUN", "join", "Clip posts [post]", "y", [body])
        s = Sketch(xy, "SK Bay-face clip lips (top view)")
        for xo, xl in (("FH_X0 - CLIP_OVERLAP", "FH_X0 - CLIP_OVERLAP + CLIP_LIP"),
                       ("FH_X1 + CLIP_OVERLAP", "FH_X1 + CLIP_OVERLAP - CLIP_LIP")):
            polygon(s, ("x", "y"), [(xo, f"-{BHn} - FH_T"), (xo, f"-{BHn} - (FH_T + CLIP_LIP)"),
                                    (xl, f"-{BHn} - (FH_T + CLIP_LIP)")])
        s.done()
        for zc in ("CLIP_Z1", "CLIP_Z2"):
            _span(s.profiles(), f"{zc} - CLIP_HALF_H", f"{zc} - CLIP_HALF_H + 2 * CLIP_HALF_H", "join",
                  f"Clip lips at z {mm(zc):g} [wedge]", "z", [body])

    with group("Harness clips on the floor: four posts either side of the band, 45° on the side facing the bed, each with "
               "a lip  [floor_clips]"):
        s = Sketch(yz, "SK Floor clip posts (side view)")
        for k in (1, 2):
            yf, fl, zb = f"CLIP_Y{k}", f"CLIP{k}_FLOOR", f"CLIP{k}_BASE"
            polygon(s, ("y", "z"), [(yf, zb), (yf, fl), (f"{yf} - CLIP_H", f"{fl} + CLIP_H"),
                                    (f"{yf} - CLIP_L", f"{fl} + CLIP_H"), (f"{yf} - CLIP_L", zb)])
        s.done()
        _span(s.profiles(), "FH_X0 - CLIP_T", "FH_X0", "join", "Floor clip posts, thumb side [post]", "x", [body])
        _span(s.profiles(), "FH_X1", "FH_X1 + CLIP_T", "join", "Floor clip posts, little-finger side [post]", "x", [body])
        s = Sketch(yz, "SK Floor clip lips (side view)")
        for k in (1, 2):
            yf, top = f"CLIP_Y{k}", f"CLIP{k}_FLOOR + CLIP_H"
            polygon(s, ("y", "z"), [(f"{yf} - CLIP_H + CLIP_LIP", f"{top} - CLIP_LIP"), (f"{yf} - CLIP_H", top),
                                    (f"{yf} - CLIP_L", top), (f"{yf} - CLIP_L", f"{top} - CLIP_LIP")])
        s.done()
        _span(s.profiles(), "FH_X0", "FH_X0 + CLIP_LIP", "join", "Floor clip lips, thumb side [lip]", "x", [body])
        _span(s.profiles(), "FH_X1 - CLIP_LIP", "FH_X1", "join", "Floor clip lips, little-finger side [lip]", "x", [body])

    # c & loft_y(Y0, YB): one feature, so no group of its own (the outer loft's two sketches are re-used)
    loft(s_out0, s_outB, "intersect", "Trim: nothing outside the shell [c & loft_y(Y0, YB)]", bodies=[body])

    with group("Tendon holes: Ø2.2 along each tendon's line from the wrist to the comb, the bay side chamfered 0.4 at 45° "
               "square to the bay face  [rod, cone]"):
        sw = Sketch(xz, "SK Tendon lines: wrist points (y 0)")
        sc = Sketch(_plane("LOFT_YB"), "SK Tendon lines: comb points (y −47)")
        ends = {}
        for d in DIGITS:
            D = d.upper()
            (wx, wz), (cx, cz) = M.P.WRIST_TENDON_XZ[d], M.P.COMB_TENDON_XZ[d]
            ends[d] = (_free_point(sw, (wx, 0.0, wz), {"x": f"WRIST_{D}_X", "z": f"WRIST_{D}_Z"}),
                       _free_point(sc, (cx, mm("LOFT_YB"), cz), {"x": f"COMB_{D}_X", "z": f"COMB_{D}_Z"}))
        sw.done()
        sc.done()
        # the lines join points included from the two sketches (linked, so fixed here): a line drawn from a sketch's own
        # point to an off-plane point frees that point's third coordinate, and the sketch is no longer fully constrained
        sl = Sketch(xz, "SK Tendon lines (wrist point -> comb point, both included)")
        lines = {d: sl.line3d(sl.include(a), sl.include(b)) for d, (a, b) in ends.items()}
        sl.done()
        for d in DIGITS:
            D = d.upper()
            C.local(f"TENDON_LEN_{D}", f"sqrt((COMB_{D}_X - WRIST_{D}_X) ^ 2 + LOFT_YB ^ 2 + (COMB_{D}_Z - WRIST_{D}_Z) ^ 2)",
                    f"length of {d}'s tendon line from the wrist point to the comb point (tendon_line())", tag="CAD")
            u = _u(d)
            pl = M.plane_on_path(lines[d], 0.0, f"Plane square to {d}'s tendon at the wrist")
            s = Sketch(pl, f"SK {d.capitalize()} tendon hole")
            s.circle(s.o, "BULKHEAD_TENDON_HOLE_D")
            s.done()
            ahead = f"({BHn} + HOLE_RUN) * TENDON_LEN_{D} / -LOFT_YB"
            behind = f"HOLE_RUN * TENDON_LEN_{D} / -LOFT_YB"
            _agree(f"{d} hole, length ahead of the wrist plane", mm(ahead), (S["BH"] + 1.0) / -u[1])
            _agree(f"{d} hole, length behind it", mm(behind), 1.0 / -u[1])
            C.extrude_two_toward(s.profiles(), ahead, behind, "cut", f"{d.capitalize()} tendon hole Ø2.2 [rod]", u)
            _t(f"{d} hole")
        s = Sketch(xz, "SK Tendon hole chamfers (circles at each line's crossing of the bay face)")
        for d in DIGITS:
            px, pz = tendon_point(d, f"-{BHn}")
            u, (wx, wz) = _u(d), M.P.WRIST_TENDON_XZ[d]
            _agree(f"{d} chamfer centre x", mm(px), wx + u[0] * (-S["BH"] / u[1]))      # point_at_y(d, -BH)
            _agree(f"{d} chamfer centre z", mm(pz), wz + u[2] * (-S["BH"] / u[1]))
            c = _free_point(s, (mm(px), 0.0, mm(pz)), {"x": px, "z": pz})
            s.circle(c, "BULKHEAD_TENDON_HOLE_D + 2 * (HOLE_CHAMFER + CHAMFER_LEAD)")
        s.done()
        _cone_cut(s.profiles(), f"-{BHn} - CHAMFER_LEAD", "CHAMFER_LEAD + HOLE_CHAMFER + CHAMFER_RUN", "y", 1,
                  "Tendon hole chamfers, 45° cones square to the bay face [cone]", [body])

    with group("Wrist screws: 4 × M3 clearance Ø3.4 through the bulkhead  [rod WRIST_SCREWS]"):
        s = Sketch(xz, "SK Wrist screws (end view)")
        for ex, ez in _coords("WRIST_SCREWS", M.P.WRIST_SCREWS, "WRIST_SCREW"):
            c = _free_point(s, (mm(ex), 0.0, mm(ez)), {"x": ex, "z": ez})
            s.circle(c, "SCREW_CLEAR_M3")
        s.done()
        _span(s.profiles(), f"-{BHn} - HOLE_RUN", "HOLE_RUN", "cut", "Wrist screw holes [rod]", "y", [body])

    with group("Dowel holes: 2 × Ø3.2 through the bulkhead  [rod WRIST_DOWELS]"):
        s = Sketch(xz, "SK Dowel holes (end view)")
        for ex, ez in _coords("WRIST_DOWELS", M.P.WRIST_DOWELS, "WRIST_DOWEL"):
            c = _free_point(s, (mm(ex), 0.0, mm(ez)), {"x": ex, "z": ez})
            s.circle(c, "DOWEL_HOLE")
        s.done()
        _span(s.profiles(), f"-{BHn} - HOLE_RUN", "HOLE_RUN", "cut", "Dowel holes [rod]", "y", [body])

    with group("Harness opening: 27.5 × 6 through the bulkhead for the hand's 12-pin plug  [box]"):
        s = Sketch(xz, "SK Harness opening (end view)")
        _rect(s, "x", "z", "HARNESS_X - HARNESS_W / 2", "HARNESS_X + HARNESS_W / 2", "HARNESS_Z - HARNESS_H / 2",
              "HARNESS_Z + HARNESS_H / 2")
        s.done()
        _span(s.profiles(), f"-{BHn} - HOLE_RUN", "HOLE_RUN", "cut", "Harness opening [box]", "y", [body])

    with group("Insert holes in the lid tabs: Ø4.0 teardrops along x, roof toward the print's up (−Y)  "
               "[tab_insert_holes]"):
        (ly, lz), = M.P.LID_SCREWS
        param("LID_SCREWS", key=(0, 0), as_name="LID_SCREW_Y")
        param("LID_SCREWS", key=(0, 1), as_name="LID_SCREW_Z")
        s = Sketch(yz, "SK Lid-tab insert hole (teardrop, side view)")
        _teardrop(s, "z", "y", ("LID_SCREW_Z", "LID_SCREW_Y"), "INSERT_HOLE_D", roof=-1)     # roof toward -Y
        s.done()
        hw = half_in("LID_SCREW_Y")
        xo, xi = f"{hw} - CSK_PAD - LID_GAP + INSERT_RUN", f"{hw} - CSK_PAD - LID_GAP - TAB_T - INSERT_RUN"
        _span(s.profiles(), xi, xo, "cut", "Insert hole, little-finger-side tab [td_rod]", "x", [body])
        _span(s.profiles(), _neg(xo), _neg(xi), "cut", "Insert hole, thumb-side tab [td_rod]", "x", [body])

    with group("Pilot holes in the connector arms: M2 self-tapping Ø1.6, 6 deep from the board face  [arm_pilots]"):
        s = Sketch(xz, "SK Arm pilots (end view)")
        for sx in (1, -1):
            ex = "ARM_X_IN + ARM_W / 2" if sx > 0 else "-(ARM_X_IN + ARM_W / 2)"
            c = s.point((mm(ex), 0.0, mm("(HC_Z0 + HC_Z1) / 2")))
            s.circle(c, "SCREW_PILOT_M2")
            place_points(s, [(c, {"x": ex, "z": "(HC_Z0 + HC_Z1) / 2"})])
        s.done()
        _span(s.profiles(), "HC_Y_BOARD - PILOT_RUN", "HC_Y_BOARD + ARM_PILOT_DEPTH", "cut", "Arm pilots [rod]", "y", [body])

    with group("Tray joint screws: 4 × M3 countersunk along x through the side walls, heads flush outside  "
               "[csk_holes_x(COLLAR_JOINT_SCREWS)]"):
        pts = _coords("COLLAR_JOINT_SCREWS", M.P.COLLAR_JOINT_SCREWS, "JOINT_SCREW", keys=("Y", "Z"))
        s = Sketch(yz, "SK Joint screw holes (teardrops, side view)")
        for ey, ez in pts:
            _teardrop(s, "z", "y", (ez, ey), "SCREW_CLEAR_M3", roof=-1)                      # roof toward -Y
        s.done()
        sc = Sketch(yz, "SK Joint screw countersinks (side view)")
        for ey, ez in pts:
            c = _free_point(sc, (0.0, mm(ey), mm(ez)), {"y": ey, "z": ez})
            sc.circle(c, "CSK_HEAD_D_M3 + 2 * CSK_CONE_OUT")
        sc.done()
        for k, (ey, ez) in enumerate(pts, start=1):
            xo = f"{W(ey)} / 2"
            at = _near({"y": mm(ey), "z": mm(ez)}, 1.0)
            for sx, side in ((1, "little-finger side"), (-1, "thumb side")):
                lo, hi = f"{xo} - (SHELL_WALL + CSK_PAD + CSK_PAST)", f"{xo} + CSK_RUN_OUT"
                if sx < 0:
                    lo, hi = _neg(hi), _neg(lo)
                _span(s.profiles(at), lo, hi, "cut", f"Joint screw {k} clearance hole, {side} [td_rod]", "x", [body])
                start = f"{xo} + CSK_CONE_OUT" if sx > 0 else _neg(f"{xo} + CSK_CONE_OUT")
                _cone_cut(sc.profiles(at), start, "CSK_CONE_OUT + CSK_H + CSK_CONE_RUN", "x", -sx,
                          f"Joint screw {k} countersink, {side} [cone]", [body])

    with group("Engraved T I M R L on the bay face beside each tendon hole, 0.4 deep, Arial  [labels]"):
        _labels(body)

    with group("Tick scale: 5 mm ticks on the little-finger wall's inner face, 0.4 deep  [tick_scale]"):
        s = Sketch(xy, "SK Ticks (top view)")
        for k in range(1, 6):
            y = f"-{BHn} - {k} * TICK_PITCH"
            hw = half_in(y)
            _rect(s, "x", "y", f"{hw} - TICK_IN", f"{hw} + TICK_DEPTH", f"{y} - TICK_HALF_W", f"{y} + TICK_HALF_W")
        s.done()
        ys = {k: mm(f"-{BHn} - {k} * TICK_PITCH") for k in range(1, 6)}
        for z0, ks, what in (("TICK_SHORT", (1, 3, 5), "5, 15, 25 mm"), ("TICK_LONG", (2, 4), "10, 20 mm")):
            profs = s.profiles(lambda pr: any(abs(C.profile_centroid(pr)[1] - ys[k]) < 0.1 for k in ks))
            _span(profs, z0, "TICK_TOP", "cut", f"Ticks at {what} [tick_scale]", "z", [body])
    return body


def _u(d):
    """Unit direction of d's tendon line, wrist -> comb (model), as tendon_line() gives it (plain maths)."""
    wx, wz = M.P.WRIST_TENDON_XZ[d]
    cx, cz = M.P.COMB_TENDON_XZ[d]
    v = (cx - wx, M.P.COLLAR_LOFT_Y[1], cz - wz)
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _labels(body):
    """labels(): T I M R L on the bay face (y -BH), cut LABEL_DEPTH into the bulkhead. Each letter is a Fusion sketch text
    in Arial (build123d's default font), its capitals LABEL_CAP tall (= font_size 3.0), centred where the source's letter
    outline is centred (the label point + LABEL_RISE up + its ARIAL_SHIFT across). Fusion can't call a sketch that holds
    live text fully constrained (tested: even with every corner of the text frame fixed), so the texts are exploded into
    their outline curves and every point is locked: re-run the mirror after a label change, as for the thumb's locked
    points. The letters' counters (the hole in R) stay uncut, as in the source's Text face."""
    pl = _plane("-WRIST_BULKHEAD_T")
    s = Sketch(pl, "SK Labels T I M R L (bay face; Arial text exploded and locked)")
    P3 = adsk.core.Point3D.create
    y = mm("-WRIST_BULKHEAD_T")
    h = mm("LABEL_BOX") / 2
    flip = s.p3((0, y, 1)).y < s.p3((0, y, 0)).y            # the letters stand with +Z up, read from the bay
    for d in DIGITS:
        D = d.upper()
        cx, cz = mm(f"LABEL_{D}_X + LABEL_SIZE * ARIAL_SHIFT_{D} / ARIAL_EM"), mm(f"LABEL_{D}_Z + LABEL_RISE")
        c0, c1 = s.p3((cx - h, y, cz - h)), s.p3((cx + h, y, cz + h))
        inp = s.sk.sketchTexts.createInput3(f"'{_src()['LABEL'][d]}'", C.VI("LABEL_CAP"))
        inp.fontName = "Arial"
        inp.setAsMultiLine(P3(min(c0.x, c1.x), min(c0.y, c1.y), 0), P3(max(c0.x, c1.x), max(c0.y, c1.y), 0),
                           adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                           adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        inp.isVerticalFlip = flip
        t = s.sk.sketchTexts.add(inp)
        if t.fontName != "Arial":
            raise RuntimeError(f"Fusion has no Arial (got {t.fontName!r}); the labels need build123d's default font")
        t.explode()
    for k in range(s.sk.sketchPoints.count):
        p = s.sk.sketchPoints.item(k)
        if not p.isFullyConstrained:
            p.isFixed = True
    s.done()
    boxes = []
    for k in range(s.sk.profiles.count):
        pr = s.sk.profiles.item(k)
        bb = pr.boundingBox
        boxes.append((pr, (bb.minPoint.x, bb.minPoint.y, bb.maxPoint.x, bb.maxPoint.y)))

    def inside(a, b):
        return a != b and b[0] <= a[0] and b[1] <= a[1] and a[2] <= b[2] and a[3] <= b[3]
    letters = adsk.core.ObjectCollection.create()
    for pr, bb in boxes:
        if not any(inside(bb, other) for _, other in boxes):        # a counter lies inside its letter's box
            letters.add(pr)
    if letters.count != len(DIGITS):
        raise RuntimeError(f"expected {len(DIGITS)} letter profiles, found {letters.count}")
    ext = C.root().features.extrudeFeatures
    inp = ext.createInput(letters, C.OPS["cut"])
    d = (adsk.fusion.ExtentDirections.PositiveExtentDirection if C.sketch_normal(s.sk).y > 0
         else adsk.fusion.ExtentDirections.NegativeExtentDirection)
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(C.VI("LABEL_DEPTH")), d)
    inp.participantBodies = [body]
    f = ext.add(inp)
    f.name = "Engraved letters, 0.4 deep [labels]"
    _t("labels")
    return f


# ================================================================== the lid (build_lid), job 6b
def _lid_parameters():
    loft_parameters()
    for n in ("WRIST_BULKHEAD_T", "SHELL_WALL", "FOREARM_SPLIT_Z", "CSK_PAD"):
        param(n)
    for fname, src in (("WRIST_BULKHEAD_T", "BH"), ("SHELL_WALL", "WALL"), ("FOREARM_SPLIT_Z", "ZS"), ("CSK_PAD", "PAD")):
        check_same(fname, (FW, src))
    param("SCREW_CLEAR", key="M3")
    param("SCREW_PILOT", key="M2")
    param("CSK_HEAD_D", key="M3")
    check_same("SCREW_CLEAR_M3", (FW, "M3_CLEAR"))
    check_same("SCREW_PILOT_M2", (FW, "M2_PILOT"))
    check_same("CSK_HEAD_D_M3", (FW, "CSK_D"))
    param("LID_SCREWS", key=(0, 0), as_name="LID_SCREW_Y")
    param("LID_SCREWS", key=(0, 1), as_name="LID_SCREW_Z")
    for k, q in enumerate("XY"):
        param("MODE_SWITCH_XY", key=k, as_name=f"SWITCH_{q}")
        param("MODE_LED_XY", key=k, as_name=f"LED_{q}")
    param("MODE_SWITCH", key="body_h", as_name="SWITCH_BODY_H")
    param("MODE_SWITCH", key="cap_d", as_name="SWITCH_CAP_D")
    # the local design choices of forearm_wrist_v1.py that the lid uses
    cad("TAB_Z1", (FW, "TAB_Z", 1), "tab top (keeps 0.5 under the upper wrist screws' washers); the lid's pads reach to here")
    cad("FRONT_TAB_Y1", (FW, "FRONT_TAB_Y", 1), "back end of the collar's tabs; the lid's pads reach to here")
    cad("RAIL_X0", (FW, "RAIL_X", 0), "rail 1's centre x: two rails under the lid's ceiling carry the switch board")
    cad("RAIL_X1", (FW, "RAIL_X", 1), "rail 2's centre x")
    cad("RAIL_W", (FW, "RAIL_W"), "rail width (x)")
    cad("RAIL_Y0", (FW, "RAIL_Y", 0), "rail's front end (y), where its 45 deg front meets the ceiling")
    cad("RAIL_Y1", (FW, "RAIL_Y", 1), "rail's back end (y)")
    for k in (0, 1):
        cad(f"SB_SCREW{k + 1}_X", (FW, "SB_SCREWS", k, 0), f"board screw {k + 1}: x of its M2 pilot (3.0 from the board's side edge)")
        cad(f"SB_SCREW{k + 1}_Y", (FW, "SB_SCREWS", k, 1), f"board screw {k + 1}: y of its M2 pilot")
    cad("SW_GAP", (FW, "SW_GAP"), "switch body top to the lid's ceiling")
    cad("LED_D", (FW, "LED_D"), "3 mm LED")
    C.local("TD_ANGLE", "45 deg", "coupler_v1.py td_edges(): the teardrop roof's sides at 45 deg, tangent to the hole",
            unit="deg", tag="CAD")
    cad("TD_CAP", (FW, "TD_CAP"), "teardrop roofs cut flat at TD_CAP x radius (coupler_v1.TD_CAP, rule 18a)", unit="")
    # inline numbers of build_lid() and the helpers it calls (the hashes stop the run if any of them changes)
    _inline("CUT_X", 60.0, "build_lid(): the box that keeps the upper half spans x -/+60 (beyond the part)")
    _inline("CUT_TOP", 60.0, "build_lid(): ... and reaches z 60")
    _inline("LID_INNER_FRONT", 1.0, "build_lid(), lid_pads(): the inner loft starts 1.0 in front of the lid's front end (-BH + 1)")
    _inline("LID_INNER_BACK", 1.0, "build_lid(), lid_pads(): ... and runs 1.0 past its back end (YB - 1)")
    _inline("LID_PAD_UNDER", 0.05, "lid_pads(): the pad band starts 0.05 inside the wall's inner face (inset WALL - 0.05) so they fuse")
    _inline("LID_PAD_BOX_X", 40.0, "lid_pads(): the box that cuts the pads from the band spans x -/+40")
    _inline("RAIL_TOP", 40.0, "build_lid(): the rail's outline runs up to z 40, past the roof; the outer loft trims it")
    _inline("PILOT_BELOW", 0.01, "build_lid(): the board screws' pilots start 0.01 below the board's top face")
    _inline("PILOT_ABOVE", 4.5, "build_lid(): ... and run 4.5 above it")
    _inline("SW_HOLE_CLEAR", 0.5, "SW_HOLE = the switch cap's diameter + 0.5")
    _inline("LED_HOLE_CLEAR", 0.1, "LED_HOLE = LED_D + 0.1")
    _inline("HOLE_OVER", 1.0, "build_lid(): the switch and LED holes run 1.0 past the lid's outer face")
    _inline("CSK_RUN_OUT", 0.5, "csk_holes_x(): the clearance hole starts 0.5 outside the outer face")
    _inline("CSK_PAST", 1.0, "csk_holes_x(): through = WALL + PAD + 1.0 (the hole runs 1.0 past the pad)")
    _inline("CSK_CONE_OUT", 0.3, "csk_holes_x(): the countersink cone starts 0.3 outside the outer face")
    _inline("CSK_CONE_RUN", 0.1, "csk_holes_x(): and ends 0.1 past the clearance hole's radius")
    # computed values, as formulas
    cad("SW_HOLE", (FW, "SW_HOLE"), "the switch's hole in the lid (cap diameter + clearance)", "SWITCH_CAP_D + SW_HOLE_CLEAR")
    cad("LED_HOLE", (FW, "LED_HOLE"), "the LED's hole in the lid", "LED_D + LED_HOLE_CLEAR")
    _derived("CSK_H", "(CSK_HEAD_D_M3 - SCREW_CLEAR_M3) / 2", "csk_holes_x(): h, the countersink's depth")
    _derived("BOARD_TOP_Z", f"{floor_in('SWITCH_Y')} - SW_GAP - SWITCH_BODY_H", "board_top_z(): the switch board's top face: the "
             "switch body's top sits SW_GAP under the lid's ceiling at the switch")
    _derived("RAIL_C0", floor_in("RAIL_Y0"), "build_lid(): the ceiling's height at the rail's front end (inner_half)")
    _derived("RAIL_YB", "RAIL_Y0 - (RAIL_C0 - BOARD_TOP_Z)", "build_lid(): where the rail's 45 deg front end meets the board's "
             "top face")
    _check_lid_values()


def _check_lid_values():
    """Values the lid's mirror writes as formulas, checked against the source's own numbers."""
    S = _src()
    zb = S["board_top_z"]()
    _agree("BOARD_TOP_Z", mm("BOARD_TOP_Z"), zb)
    ry0 = S["RAIL_Y"][0]
    c0 = S["inner_half"](ry0)[1]
    _agree("RAIL_C0", mm("RAIL_C0"), c0)
    _agree("RAIL_YB", mm("RAIL_YB"), ry0 - (c0 - zb))
    _agree("CSK_H", mm("CSK_H"), (S["CSK_D"] - S["M3_CLEAR"]) / 2)
    for name, got, n in (("LID_SCREWS", len(M.P.LID_SCREWS), 1), ("SB_SCREWS", len(S["SB_SCREWS"]), 2),
                         ("RAIL_X", len(S["RAIL_X"]), 2)):
        if got != n:
            raise ValueError(f"{name} has {got} entries (the mirror was checked with {n}); check the mirror's sketches")


def _lid():
    rt = C.root()
    xy, yz = rt.xYConstructionPlane, rt.yZConstructionPlane
    PLANES.clear()
    _JIT[0] = 0
    _lid_parameters()
    BHn = "WRIST_BULKHEAD_T"
    front, back = f"-{BHn} + LID_INNER_FRONT", "LOFT_YB - LID_INNER_BACK"

    with group("Outer shell: one ruled loft from the lid's front edge (y −5) to the back end (y −47), the collar's outside "
               "surface  [loft_y(-BH, YB)]"):
        f, s_out0, s_outB = loft_y(f"-{BHn}", "LOFT_YB", None, "new", "Outer shell, ruled loft y −5 .. −47 [loft_y(-BH, YB)]")
        lid = f.bodies.item(0)
        lid.name = "Lid"

    with group("Hollow: the inner wall, a ruled loft inset 2.5 from y −4 to y −48 (past both ends, so the shell is an open "
               "tube), cut  [loft_y(-BH + 1, YB - 1, WALL)]"):
        loft_y(front, back, "SHELL_WALL", "cut", "Inner wall, ruled loft inset 2.5, cut [loft_y(-BH + 1, YB - 1, WALL)]",
               bodies=[lid])

    with group("The half above the split kept (z 2 and up)  [shell & box]"):
        s = Sketch(xy, "SK Lid half (top view)")
        _rect(s, "x", "y", "-CUT_X", "CUT_X", "LOFT_YB", f"-{BHn}")
        s.done()
        _span(s.profiles(), "FOREARM_SPLIT_Z", "CUT_TOP", "intersect", "Keep the half above the split [shell & box]", "z", [lid])

    with group("Wall pads: the side walls 1.0 thicker inside round the lid screw (y −5 .. −17, z 2 .. 10.5), joined  "
               "[lid_pads]"):
        f, _, _ = loft_y(f"-{BHn}", "LOFT_YB", "SHELL_WALL - LID_PAD_UNDER", "new",
                         "Pad band, outer side: ruled loft inset 2.45 [lid_pads]")
        band = f.bodies.item(0)
        band.name = "Pad band"
        loft_y(front, back, "SHELL_WALL + CSK_PAD", "cut", "Pad band, inner side: ruled loft inset 3.5, cut [lid_pads]",
               bodies=[band])
        s = Sketch(xy, "SK Pad box (top view)")
        _rect(s, "x", "y", "-LID_PAD_BOX_X", "LID_PAD_BOX_X", "FRONT_TAB_Y1", f"-{BHn}")
        s.done()
        _span(s.profiles(), "FOREARM_SPLIT_Z", "TAB_Z1", "intersect", "Pads: band within the box [band & box]", "z", [band])
        pads = _bodies_except([lid])
        M.combine(lid, pads, "join", "Join the pads [lid += lid_pads()]")
        _t("pads")

    with group("Board rails: two 5 mm wide rails under the roof that carry the switch board, 45° front end, trimmed to the "
               "outer shell, joined  [prism_yz & loft_y(-BH, YB)]"):
        s = Sketch(yz, "SK Board rail (side view)")
        polygon(s, ("y", "z"), [("RAIL_Y0", "RAIL_TOP"), ("RAIL_Y0", "RAIL_C0"), ("RAIL_YB", "BOARD_TOP_Z"),
                                ("RAIL_Y1", "BOARD_TOP_Z"), ("RAIL_Y1", "RAIL_TOP")])
        s.done()
        for k in (0, 1):
            xc = f"RAIL_X{k}"
            f = _span(s.profiles(), f"{xc} - RAIL_W / 2", f"{xc} + RAIL_W / 2", "new", f"Rail {k + 1}, outline pushed along x "
                      f"[prism_yz]", "x")
            f.bodies.item(0).name = f"Rail {k + 1}"
        rails = _bodies_except([lid])
        loft(s_out0, s_outB, "intersect", "Trim the rails to the outer shell [rail & loft_y(-BH, YB)]", bodies=rails)
        rails = _bodies_except([lid])
        M.combine(lid, rails, "join", "Join the rails [lid += rail & loft_y(-BH, YB)]")
        _t("rails")

    with group("Board screws: 2 × M2 self-tapping pilots Ø1.6 up into the rails from the board's top face  [rod SB_SCREWS]"):
        s = Sketch(xy, "SK Board screw pilots (top view)")
        for k in (1, 2):
            ex, ey = f"SB_SCREW{k}_X", f"SB_SCREW{k}_Y"
            c = _free_point(s, (mm(ex), mm(ey), 0.0), {"x": ex, "y": ey})
            s.circle(c, "SCREW_PILOT_M2")
        s.done()
        _span(s.profiles(), "BOARD_TOP_Z - PILOT_BELOW", "BOARD_TOP_Z + PILOT_ABOVE", "cut", "Board screw pilots [rod]", "z", [lid])

    with group("Lid screw: M3 countersunk along x through both side walls, heads flush outside  [csk_holes_x(LID_SCREWS)]"):
        s = Sketch(yz, "SK Lid screw hole (teardrop, side view)")
        _teardrop(s, "z", "y", ("LID_SCREW_Z", "LID_SCREW_Y"), "SCREW_CLEAR_M3", roof=-1)                  # roof toward -Y
        s.done()
        sc = Sketch(yz, "SK Lid screw countersink (side view)")
        c = _free_point(sc, (0.0, mm("LID_SCREW_Y"), mm("LID_SCREW_Z")), {"y": "LID_SCREW_Y", "z": "LID_SCREW_Z"})
        sc.circle(c, "CSK_HEAD_D_M3 + 2 * CSK_CONE_OUT")
        sc.done()
        xo = f"{W('LID_SCREW_Y')} / 2"
        for sx, side in ((1, "little-finger side"), (-1, "thumb side")):
            lo, hi = f"{xo} - (SHELL_WALL + CSK_PAD + CSK_PAST)", f"{xo} + CSK_RUN_OUT"
            if sx < 0:
                lo, hi = _neg(hi), _neg(lo)
            _span(s.profiles(), lo, hi, "cut", f"Lid screw clearance hole, {side} [td_rod]", "x", [lid])
            start = f"{xo} + CSK_CONE_OUT" if sx > 0 else _neg(f"{xo} + CSK_CONE_OUT")
            _cone_cut(sc.profiles(), start, "CSK_CONE_OUT + CSK_H + CSK_CONE_RUN", "x", -sx,
                      f"Lid screw countersink, {side} [cone]", [lid])

    with group("Switch and LED holes: Ø4.0 and Ø3.1 teardrops along z, from the board's top face up through the roof, roof "
               "toward the print's up (−Y)  [td_rod]"):
        for nm, hx, hy, d in (("Switch", "SWITCH_X", "SWITCH_Y", "SW_HOLE"), ("LED", "LED_X", "LED_Y", "LED_HOLE")):
            s = Sketch(xy, f"SK {nm} hole (teardrop, top view)")
            _teardrop(s, "x", "y", (hx, hy), d, roof=-1)                                                  # roof toward -Y
            s.done()
            _span(s.profiles(), "BOARD_TOP_Z", f"{T(hy)} / 2 + HOLE_OVER", "cut", f"{nm} hole [td_rod]", "z", [lid])
    return lid


BUILDERS = {"collar": (_collar, "build_collar()"), "lid": (_lid, "build_lid()")}


def build(name="collar"):
    """Rebuild the design (collar or lid) and save a new version."""
    sources(name)
    make, what = BUILDERS[name]
    return M.build(FOLDER, name, make, f"Real forearm_wrist_v1 {what} mirrored from build123d "
                                       "(study/real_history/forearm_wrist_v1)")


def open_saved(name="collar"):
    return M.open_saved(FOLDER, name)


# ================================================================== scratch builds and the loft check
def _new_doc(name):
    a = C.app()
    M.close_all()
    doc = a.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(a.activeProduct)
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    des.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    C.S.clear()
    C.S.update(name=name, doc=doc, design=des, folder=None, is_new=True, tags=C._source_tags(), params=[], sketches=[],
               groups=[])
    return doc


def face_types(body):
    """Count of the body's faces by surface type (plane, cylinder, cone, NURBS ...)."""
    S = adsk.core.SurfaceTypes
    names = {S.PlaneSurfaceType: "plane", S.CylinderSurfaceType: "cylinder", S.ConeSurfaceType: "cone",
             S.SphereSurfaceType: "sphere", S.TorusSurfaceType: "torus", S.EllipticalCylinderSurfaceType: "ell-cyl",
             S.EllipticalConeSurfaceType: "ell-cone", S.NurbsSurfaceType: "nurbs"}
    out = {}
    for i in range(body.faces.count):
        k = names.get(body.faces.item(i).geometry.surfaceType, "other")
        out[k] = out.get(k, 0) + 1
    return out


def loft_check(step=None, keep_open=False):
    """Job 6a step 1: only the collar's main loft loft_y(Y0, YB) in an unsaved document; its faces, Fusion's volume,
    optional STEP export."""
    doc = _new_doc("loft_check")
    PLANES.clear()
    sources()
    for n in ("WRIST_BULKHEAD_T", "SHELL_WALL"):
        param(n)
    loft_parameters()
    f, s0, s1 = loft_y("LOFT_Y0", "LOFT_YB", None, "new", "Outer shell, ruled loft y 0 .. -47 [loft_y(Y0, YB)]")
    body = f.bodies.item(0)
    print("faces", body.faces.count, face_types(body))
    for i in range(body.faces.count):
        fc = body.faces.item(i)
        g = fc.geometry
        extra = ""
        if g.surfaceType == adsk.core.SurfaceTypes.ConeSurfaceType:
            extra = f" half-angle {math.degrees(g.halfAngle):.6f} origin ({g.origin.x * 10:.4f}, {g.origin.y * 10:.4f}, " \
                    f"{g.origin.z * 10:.4f}) r {g.radius * 10:.4f} axis ({g.axis.x:.5f}, {g.axis.y:.5f}, {g.axis.z:.5f})"
        print(f"  face {i}: area {fc.area * 100:.4f}{extra}")
    problems = C.report(verbose=False)
    print("problems:", problems)
    M.measure(step, faces=False)
    if not keep_open:
        doc.close(False)


def scratch(name="collar", step=None, keep_open=False, trace=False):
    """Build the design in a new unsaved document (to try changes); report it, optionally export a STEP, then close it
    without saving (keep_open=True leaves it open; trace=True prints Fusion's volume after every feature)."""
    import time
    global TRACE
    TRACE = trace
    doc = _new_doc(name)
    t0 = time.perf_counter()
    try:
        sources(name)
        BUILDERS[name][0]()
        problems = C.report(verbose=False)
        st = M.stats()
        print(M.line(name, st, time.perf_counter() - t0), "PROBLEMS: " + "; ".join(problems) if problems else "OK")
        M.measure(step)
    finally:
        TRACE = False
    if not keep_open:
        doc.close(False)
    return st


VIEWS = ("iso", "front", "right", "back")


def shots(name="collar"):
    """Collar (the lid's views are in lid_shots()): iso; front = Fusion's Front view (from +Z, the dorsal side: the open bay from above, the wrist face at the top of the
    picture); right (from +X, the little-finger side: the joint screws' countersinks, the tick scale's wall); back = the bay
    face from behind (from -Y): tendon holes and their chamfers, labels, clips, arms, tabs."""
    if name == "lid":
        return lid_shots()
    for v in VIEWS[:3]:
        M.shots(name, (v,))
    M.shot_from(name, "back", (0.15, -1.0, 0.35), up=(0.0, 0.0, 1.0))


def lid_shots(name="lid"):
    """iso; front = from +Z onto the lid's roof (the switch and LED holes); right = the little-finger side (the lid screw's
    countersink); inside = from below (-Z) into the half-shell, tilted: the wall pads, the two rails with their 45 deg
    ends and the M2 pilots, the switch and LED holes."""
    for v in ("iso", "front", "right"):
        M.shots(name, (v,))
    M.shot_from(name, "inside", (0.45, 0.35, -1.0), up=(0.0, 1.0, 0.0))


if __name__ == "__main__":
    if "--hashes" in sys.argv:
        a, b, c = hashes()
        print("SOURCE_HASHES =", a)
        print("CV1_HASHES =", b)
        print("LID_SOURCE_HASHES =", c)
