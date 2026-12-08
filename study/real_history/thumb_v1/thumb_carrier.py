"""Mirror of the thumb's carrier (cad/thumb_v1) in Fusion: designs `carrier` and `carrier_spigot`.

build123d (cad/thumb_v1/thumb_v1.py + cad/finger_v2 + research/calcs/tendon_routes.py + params/) stays the source of truth;
this rebuilds the same two printed pieces in Fusion with a readable timeline (Odinv1 / real_history / thumb_v1 / <design>, a
new version each run).

The STEP files (cad/thumb_v1/export/carrier.step, carrier_spigot.step) are in the HAND frame with the thumb at its opposed
stop (Thumb.at(0.0) = swing_loc(0) * part, and swing_loc(0) is the identity). Each piece is drawn in the frame that gives its
features plain dimensions, and its last group moves the body into the hand frame (thumb_frame.place):
- carrier = make_carrier(): the hub and the MCP fork. Drawn in the thumb's FORK frame FL (MCP pin = the X axis through the
  origin, the open thumb along +Y, +Z its back), like the thumb's links: the fork's lugs, cuts, pin hole, pulley slit and
  return-cord cuts are plain sketches on the origin planes. The hub, the bell mouth and the dowel holes sit on the swing
  axis, which is tilted in this frame: a sketch of locked points (from params thumb_frame()) gives the swing axis, a plane
  square to it and a plane through it, and those sketches are dimensioned from the projected axis lines.
- carrier_spigot = make_spigot(): the hub's back face (a flange glued to the carrier), the spigot, its partial retaining
  collar with the plunger's two V notches, the stop tab, the magnet pocket, the bell mouth and the dowel holes. Every
  feature is about the swing axis, so it is drawn in the SWING-AXIS frame AX (the pivot P0 at the origin, Z = the swing
  axis u, X = DS toward the palm face), with plain dimensions.
The MCP pin, the Ø2 dowels, the magnet and the PTFE liner are bought parts: left out.

Values the source computes outside params/ (no build123d or numpy in Fusion's Python):
- the swing-axis and fork frames: thumb_frame.ax_frame() / fork_frame() (plain maths on params thumb_frame(), hash-checked);
- tendon_routes.thumb_knuckle("opposed", 0.0) (G0, the pulley's tangent point tp, the turn at G0): ported below as plain
  maths (knuckle0()), hash-checked against tendon_routes.py;
- hub_surface_y() (where the cord tunnel leaves the hub): the source's own 0.02 mm search, ported line for line.
They become Fusion parameters or locked sketch points computed when the script runs ([CAD] tag, "computed by the mirror"):
after a THUMB_* change in params/, re-run the mirror. The run stops if any source function or assignment it follows
changes (SOURCE_HASHES, TRT_HASHES, thumb_frame.FRAME_SOURCES) or if cord_cuts() gains or loses a cut.

Run inside Fusion with the loader in study/real_history/README.md: mirror_all.run(["thumb_v1/carrier"]).
"""

import math

import _mirror as M
from thumb_v1 import thumb_frame as TF
from thumb_v1.thumb_frame import vadd, vcross, vdot, vunit

try:
    import adsk.core
    import adsk.fusion

    import _common as C
    from _common import Sketch, group, mm, param
    from _mirror import cad, check_same
except ImportError:                    # plain Python: only the frame and tendon maths (knuckle0, hub_surface_y) work
    adsk = C = None

FOLDER = "thumb_v1"
DESIGNS = ("carrier", "carrier_spigot")
TV = "thumb_v1.py"
FV = "finger_v2.py"
TV_SRC = M.cad_path("thumb_v1", TV)
FV_SRC = M.cad_path("finger_v2", FV)
TRT_SRC = M.REPO + r"\research\calcs\tendon_routes.py"
P = M.P
SQ2 = math.sqrt(2.0)

CORD_KEYS = ("opening", "ceiling", "tunnel", "knot")           # cord_cuts(), in its order

# Short hashes (_mirror.source_hash) of the code this mirror follows. If one changes the run stops: check the mirror against
# the new code, then store the new hash. Plain numbers are checked by value instead (cad(), check_same()).
SOURCE_HASHES = {
    # build functions
    "make_carrier": "6fb6a4473ba7", "make_spigot": "fdbc5975d0b7", "bell_cut": "9cce8ee3d1d9", "tendon_slot": "122cce5db4b6", "hub_surface_y": "51feec8a97e8", "cord_cuts": "26ae40f1fc7e",
    "peg_cut": "e6b6b64942be", "collar_solid": "4d2a0323a318", "notch_cut": "d02b3b067f74", "ann_sector": "65e3b79e521a", "ax_cyl": "537304af860f", "ax_revolve": "0c4af8d9e789", "rod_up": "5ccbf106b304",
    "rod": "c76379b34708", "box": "f6b439720564", "lp": "ca10819db66f", "ld": "8d58dfea052c", "deg_at": "fbf0ed425743",
    # assignments with formulas or computed values
    "AX": "3f586c40264b", "U": "1223b3c71457", "P0": "f15122868857", "T_HUB": "2c65eb9b6f03", "T_COLLAR_CONE": "e81d4c8d1629", "T_COLLAR_END": "d081a1e72e66", "T_TAB": "a952471d4691", "T_GROOVE": "1a06b50c2232",
    "TAB_A0": "091169ebca22", "TAB_A1": "7fdb9024c61a", "KN0": "a893af70a3ef", "TURN_G0": "ed7c88aee499", "R_WRAP": "c3afe00437f7", "T_BELL": "16517fab63bb", "BORE_R": "ad65a089032e", "LINER_WALL": "7ad63bd1ce7a",
    "NOTCH_A": "f261a978aa34", "COLLAR_A": "a66a261b262b", "MAGNET_R": "2fd3012312a0", "CORD_ZC": "146098558eef", "CORD_CEIL": "65972617d6ae", "PEG_D": "5fa1ac55d366", "MAGNET_D": "cce5dee5638c",
    "HALL_PSI": "a8b6ea6b56ba", "PLUNGER_PSI": "bca392996d6f", "SWING": "cd83de3c875d", "T_SPIGOT": "f0f2a42a5c5c", "SPIGOT_R": "447e15f445aa", "T_JOINT": "fbdbc520eb19", "T_END": "10d161807701",
    "HUB_R": "b61eabb2e263", "G0_T": "408d6afea946", "BELL_R": "d334833f4ccb", "COLLAR_R": "90c37b6c6ffe", "COLLAR_CYL": "268f68e84f68", "CORD_X": "f82bbf4dc8a9", "PULLEY_W": "ff15b8bab5e7",
    "PULLEY_RIM": "0f05c9877eac",
}
FV_HASHES = {"x_cyl": "1ab500044537"}                                       # finger_v2.py (the rest: finger_v2 mirror's own hashes)
TRT_HASHES = {"thumb_knuckle": "5420d95b6cc1", "angle": "1d6a92656de3", "unit": "2eff46ae4689"}      # research/calcs/tendon_routes.py


def hash_list():
    """Every (path, name) this mirror hashes, with the stored hash (to print new ones: see the README)."""
    out = {(TV_SRC, n): h for n, h in SOURCE_HASHES.items()}
    out.update({(FV_SRC, n): h for n, h in FV_HASHES.items()})
    out.update({(TRT_SRC, n): h for n, h in TRT_HASHES.items()})
    return out


# ================================================================== plain maths (no Fusion): frames, G0, the cord exit
def frame_in(outer, inner):
    """Frame `inner` (dict O, x, y, z in the hand frame) written in the coordinates of frame `outer`."""
    def pt(p):
        d = vadd(p, outer["O"], -1.0)
        return tuple(vdot(d, outer[a]) for a in "xyz")

    def dr(v):
        return tuple(vdot(v, outer[a]) for a in "xyz")
    return dict(O=pt(inner["O"]), x=dr(inner["x"]), y=dr(inner["y"]), z=dr(inner["z"]))


def to_local(frame, p):
    """Hand-frame point p in a frame's own coordinates."""
    d = vadd(p, frame["O"], -1.0)
    return tuple(vdot(d, frame[a]) for a in "xyz")


def knuckle0():
    """tendon_routes.thumb_knuckle("opposed", 0.0), the parts the carrier uses, as plain maths (same steps, same order):
    g0 (where the tendon leaves the swing axis), tp (where it meets the pulley) in the hand frame, and turn2 (deg, the turn
    at G0 from the axis onto the free span)."""
    tf = P.thumb_frame("opposed")
    p0, u, e, n = (tuple(tf[k]) for k in ("P0", "u", "e", "n"))
    mcp = tuple(tf["mcp"])
    pin = vunit(tf["pin"])
    R = P.THUMB_SECTOR_R
    g0 = vadd(p0, u, P.THUMB_G0_T)
    nn = vunit(vadd(n, pin, -vdot(n, pin)))
    c = vcross(nn, pin)
    ee = vunit(c) if vdot(c, e) > 0 else tuple(-x for x in vunit(c))
    v = vadd(g0, mcp, -1.0)
    g = (vdot(v, ee), vdot(v, nn))
    dist = math.hypot(*g)
    if dist <= R:
        raise ValueError(f"G0 is {dist:.2f} mm from the MCP pin, inside the sector radius {R}")
    base = math.atan2(-g[1], -g[0])
    head = base + math.asin(R / dist)
    tp_ang = head + math.pi / 2
    tp2 = (R * math.cos(tp_ang), R * math.sin(tp_ang))
    tp = vadd(vadd(mcp, ee, tp2[0]), nn, tp2[1])
    d_tp = vunit(vadd(tp, g0, -1.0))
    turn2 = math.degrees(math.acos(max(-1.0, min(1.0, vdot(vunit(u), d_tp)))))
    return dict(g0=g0, tp=tp, turn2=turn2)


def hub_surface_y(x, z, hub_r, y_start=-3.0):
    """thumb_v1.hub_surface_y(): fork-frame y where the line (x, ., z) leaves the hub cylinder going -y. The source's own
    search, step for step (0.02 mm steps from y_start), so the result is the source's float."""
    fl, ax = TF.fork_frame(), TF.ax_frame()
    y = y_start
    while y > -20:
        a = to_local(ax, TF.to_hand(fl, (x, y, z)))
        if math.hypot(a[0], a[1]) > hub_r:
            return y
        y -= 0.02
    return y


def upp(d, u):
    """rod_up(): the part of `up` square to the hole's direction d (both unit), and whether the hole is a teardrop."""
    w = vadd(u, d, -vdot(u, d))
    return w, math.sqrt(vdot(w, w)) >= math.sin(math.radians(45))


# ================================================================== Fusion
def finger():
    import mirror_all
    return mirror_all.module("finger_v2")


def sources():
    """Read finger_v2.py's and thumb_v1.py's constants and stop if the code this mirror follows changed."""
    fv = finger()
    fv.sources()                                     # finger_v2.py's constants and its mirror's hashes
    M.load([(TV, TV_SRC, {"F": FV}, True)], keep=True)   # functions too: TAB_A0 uses deg_at()
    M.check_keys(TV_SRC, "cord_cuts", CORD_KEYS)
    M.check_sources(hash_list())
    TF.check_frame_source()


def _inline(name, value, why, unit="mm"):
    """A number written inline in a build function of thumb_v1.py: a [CAD] parameter naming where it is from."""
    return C.local(name, f"{float(value)!r} {unit}" if unit else repr(float(value)), why, unit=unit, tag="CAD")


def _derived(name, expr, why, unit="mm"):
    """A value thumb_v1.py computes: a [CAD] parameter written as the formula (its relation shows in Fusion)."""
    return C.local(name, expr, why, unit=unit, tag="CAD")


def _computed(name, value, why, unit="mm"):
    """A value the source computes with code this mirror ports (tendon_routes, a search): a number found when the script
    runs, so re-run the mirror after a params change."""
    return C.local(name, f"{float(value)!r} {unit}", why + " (computed by the mirror from params when it runs)", unit=unit,
                   tag="CAD")


def _agree(what, got, want, tol=1e-6):
    if abs(got - float(want)) > tol:
        raise ValueError(f"{what} = {got:.6f} but the source's formula gives {float(want):.6f}: update this mirror")


def _src():
    return M.SRC[TV]


# ------------------------------------------------------------------ sketch helpers
def _lines(s, pts, closed=True):
    """Lines through sketch points with no automatic horizontal/vertical (for sketches on tilted planes)."""
    n = len(pts) if closed else len(pts) - 1
    return [s.line3d(pts[i], pts[(i + 1) % len(pts)]) for i in range(n)]


def _angle(s, l1, l2, expr, text_xyz):
    """Angle dimension = expr (or its supplement, whichever the drawing measures)."""
    return s.angle(l1, l2, expr, text_xyz)


def _polar(s, O, ref, xyz, r_expr, a_expr, a_deg, text_xyz):
    """A point at radius r_expr from O and at a_deg (signed) from the reference line through O: a construction line from
    O, its length and its angle (an angle dimension is unsigned; the drawing gives the side). Returns (point, line)."""
    p = s.point(xyz)
    ln = s.line3d(O, p)
    ln.isConstruction = True
    s.length(ln, r_expr)
    s.angle(ln, ref, a_expr if a_deg >= 0 else C.negate(a_expr), text_xyz)
    return p, ln


def _teardrop_toward(s, c, e_r, e_s, d_expr, roof_ref):
    """finger_v2._td_edges(r, +1) at centre c (model mm, a sketch point already placed), its 45 deg point toward e_r
    (unit, in the sketch plane; e_s is square to it in the plane), cut flat at TD_CAP x r. The roof's direction is held by
    the flat cap being square to roof_ref (the swing axis projected into this sketch: rod_up() points the roof along the
    part of the print's up direction square to the hole). Same constraints as _mirror.teardrop_local otherwise: radius,
    2 tangencies, 2 x TD_ANGLE, the cap's distance from the centre."""
    r_expr = f"({d_expr}) / 2"
    r = mm(r_expr)
    cap = f"TD_CAP * {r_expr}"
    sd, hc = r / SQ2, mm(cap)
    w = r * SQ2 - hc
    O = c.geometry
    o = s.sk.sketchToModelSpace(O)
    o = (o.x * 10, o.y * 10, o.z * 10)

    def Pm(a, b):
        return vadd(vadd(o, e_s, a), e_r, b)
    right, left = s.point(Pm(sd, sd)), s.point(Pm(-sd, sd))
    arc = s.arc3(right, Pm(0, -r), left)
    s.coincident(arc.centerSketchPoint, c)
    L, R = s.point(Pm(-w, hc)), s.point(Pm(w, hc))

    def near(p, q):
        return p.geometry.distanceTo(q.geometry)
    a0, a1 = arc.startSketchPoint, arc.endSketchPoint
    lo, hi = (a0, a1) if near(a0, L) < near(a1, L) else (a1, a0)
    l1 = s.line3d(lo, L)
    cap_line = s.line3d(L, R)
    l3 = s.line3d(R, hi)
    s.tangent(arc, l1)
    s.tangent(arc, l3)
    s.radius(arc, r_expr)
    s.angle(cap_line, l1, "TD_ANGLE", Pm(-w - 0.3, hc - 0.3))
    s.angle(cap_line, l3, "TD_ANGLE", Pm(w + 0.3, hc - 0.3))
    s.offset(cap_line, arc.centerSketchPoint, cap)
    s.perpendicular(cap_line, roof_ref)
    return arc


class SwingFrame:
    """The swing axis in the design's frame, from locked points: the pivot P0, P0 + 10 u and P0 + 10 DS (psi 0). Gives the
    construction axis, a plane square to the axis at P0 and a plane through the axis and DS. `ax` = the AX frame in the
    design's own coordinates (frame_in)."""

    def __init__(self, ax, what):
        rt = C.root()
        self.O, self.x, self.y, self.u = ax["O"], ax["x"], ax["y"], ax["z"]
        s = Sketch(rt.xYConstructionPlane, f"SK Swing-axis frame (locked points from thumb_frame(), {what})")
        self.pO = s.fixed_point(self.O)
        self.pU = s.fixed_point(vadd(self.O, self.u, 10.0))
        self.pDS = s.fixed_point(vadd(self.O, self.x, 10.0))
        self.l_axis = s.line3d(self.pO, self.pU)
        self.l_ds = s.line3d(self.pO, self.pDS)
        self.l_axis.isConstruction = True
        self.l_ds.isConstruction = True
        s.done()
        ai = rt.constructionAxes.createInput()
        ai.setByTwoPoints(self.pO, self.pU)
        self.axis = rt.constructionAxes.add(ai)
        self.axis.name = "Swing axis (u through the pivot P0)"
        pi = rt.constructionPlanes.createInput()
        pi.setByDistanceOnPath(self.l_axis, C.VI("0"))
        self.perp = rt.constructionPlanes.add(pi)
        self.perp.name = "Plane square to the swing axis at the pivot"
        self.through = C.plane_3pts(self.pO, self.pU, self.pDS, "Plane through the swing axis and DS (psi 0)")

    def at(self, r, psi_deg, t):
        """Model point (design frame, mm) at radius r, angle psi (deg from DS toward u x DS) and t along the axis."""
        a = math.radians(psi_deg)
        return vadd(vadd(vadd(self.O, self.x, r * math.cos(a)), self.y, r * math.sin(a)), self.u, t)

    def _along(self, entity_normal):
        return vdot((entity_normal.x, entity_normal.y, entity_normal.z), self.u) > 0

    def extrude(self, profs, t0, t1, op, name, bodies=None):
        """Extrude a sketch on the plane square to the axis at P0, from t0 to t1 along u (signed expressions)."""
        along = self._along(C.sketch_normal(profs.item(0).parentSketch))
        return C.extrude_from(profs, t0 if along else C.negate(t0), f"({t1}) - ({t0})", op, name, self.u, bodies=bodies)

    def plane_at(self, t_expr, name):
        """Plane square to the swing axis at t along it (signed expression)."""
        along = self._along(self.perp.geometry.normal)
        return C.offset_plane(self.perp, t_expr if along else C.negate(t_expr), name)

    def refs(self, s):
        """(P0, axis line, DS line) projected into sketch s."""
        return s.ref(self.pO), s.ref(self.l_axis), s.ref(self.l_ds)


class OriginFrame:
    """The same interface when the design's frame IS the swing-axis frame (the spigot piece): the origin, the Z axis and
    the XZ plane."""

    def __init__(self):
        rt = C.root()
        self.O, self.x, self.y, self.u = (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
        self.axis = rt.zConstructionAxis
        self.perp = rt.xYConstructionPlane
        self.through = rt.xZConstructionPlane

    at = SwingFrame.at

    def refs(self, s):
        rt = C.root()
        return s.o, s.ref(rt.zConstructionAxis), s.ref(rt.xConstructionAxis)


# ------------------------------------------------------------------ shared by both pieces: the bell mouth, the tendon slot
def _bell_parameters(kn):
    S = _src()
    for n in ("THUMB_G0_T", "THUMB_BELL_R", "PTFE_SMALL_OD", "PTFE_SMALL_ID", "TENDON_D", "CLEAR_TUBE_PRESS",
              "THUMB_SPIGOT_BACK_T", "THUMB_SPIGOT_JOINT_T"):
        param(n)
    check_same("THUMB_G0_T", (TV, "G0_T"))
    check_same("THUMB_BELL_R", (TV, "BELL_R"))
    check_same("THUMB_SPIGOT_BACK_T", (TV, "T_SPIGOT"))
    check_same("THUMB_SPIGOT_JOINT_T", (TV, "T_JOINT"))
    cad("LINER_D", (FV, "LINER_D"), "bore for the 1 x 2 PTFE liner", "PTFE_SMALL_OD + CLEAR_TUBE_PRESS")
    cad("BORE_R", (TV, "BORE_R"), "the liner bore along the spigot", "LINER_D / 2")
    cad("LINER_WALL", (TV, "LINER_WALL"), "the liner's wall", "(PTFE_SMALL_OD - PTFE_SMALL_ID) / 2")
    cad("R_WRAP", (TV, "R_WRAP"), "tendon centreline radius where it wraps the bell", "THUMB_BELL_R + LINER_WALL + TENDON_D / 2")
    _computed("TURN_G0", kn["turn2"], "the tendon's turn at G0, from the swing axis onto the free span to the pulley "
              "(tendon_routes.thumb_knuckle('opposed', 0)['turn2'])", unit="deg")
    _derived("T_BELL", "THUMB_G0_T - R_WRAP * tan(TURN_G0 / 2)",
             "thumb_v1.py T_BELL: the bore ends and the bell starts here (the two tangents meet at G0)")
    _agree("T_BELL", mm("T_BELL"), S["G0_T"] - S["R_WRAP"] * math.tan(math.radians(kn["turn2"]) / 2))
    _inline("BELL_TOP_RUN", 0.5, "thumb_v1.py bell_cut(): the flare runs to t_top = T_JOINT + 0.5")
    _inline("BELL_BOT_RUN", 1.0, "thumb_v1.py bell_cut(): the bore starts at t_bot = T_SPIGOT - 1.0")
    C.local("BELL_ANGLE", "45 deg", "thumb_v1.py bell_cut(): the torus runs through 45 deg, then a 45 deg cone; the roof "
            "on the axis is 45 deg too (the carrier prints +u up)", unit="deg", tag="CAD")
    _derived("BELL_T_TOP", "THUMB_SPIGOT_JOINT_T + BELL_TOP_RUN", "thumb_v1.py bell_cut(): t_top")
    _derived("BELL_T_BOT", "THUMB_SPIGOT_BACK_T - BELL_BOT_RUN", "thumb_v1.py bell_cut(): t_bot")


def _bell(fr, design_what):
    """bell_cut(): one half section revolved about the swing axis: the liner bore (BORE_R) from t_bot, the torus arc
    (radius THUMB_BELL_R, tangent to the bore at T_BELL) through 45 deg, the 45 deg cone to t_top, and a 45 deg roof back
    to the axis. Points are dimensioned from the projected swing axis (radius) and the DS line through P0 (t)."""
    rt = C.root()
    r0, R = mm("BORE_R"), mm("THUMB_BELL_R")
    tb, tbot, ttop = mm("T_BELL"), mm("BELL_T_BOT"), mm("BELL_T_TOP")
    rc = r0 + R
    c45 = math.cos(math.radians(45.0))
    p_mid = (rc - R * math.cos(math.radians(22.5)), tb + R * math.sin(math.radians(22.5)))
    p45 = (rc - R * c45, tb + R * c45)
    r_top = p45[0] + (ttop - p45[1])
    s = Sketch(fr.through, f"SK Bell mouth G0 half section (plane through the swing axis{design_what})")
    O, AXR, DSR = fr.refs(s)

    def q(r, t):
        return fr.at(r, 0.0, t)
    A, B, Cc = s.point(q(0, tbot)), s.point(q(r0, tbot)), s.point(q(r0, tb))
    D, E, Fp = s.point(q(*p45)), s.point(q(r_top, ttop)), s.point(q(0, ttop + r_top))
    ab = s.line3d(A, B)
    bc = s.line3d(B, Cc)
    arc = s.arc3(Cc, q(*p_mid), D)
    de = s.line3d(D, E)
    ef = s.line3d(E, Fp)
    s.line3d(Fp, A)
    s.off(A, AXR, "0 mm")
    s.off(A, DSR, "BELL_T_BOT")
    s.off(B, AXR, "BORE_R")
    s.off(B, DSR, "BELL_T_BOT")
    s.off(Cc, AXR, "BORE_R")
    s.off(Cc, DSR, "T_BELL")
    s.tangent(arc, bc)
    s.radius(arc, "THUMB_BELL_R")
    s.tangent(arc, de)
    s.angle(de, AXR, "BELL_ANGLE", q(p45[0] + 0.5, p45[1] + 1.5))
    s.off(E, DSR, "BELL_T_TOP")
    s.off(Fp, AXR, "0 mm")
    s.angle(ef, AXR, "BELL_ANGLE", q(0.5, ttop + r_top - 1.5))
    s.done()
    del ab
    return C.revolve(s.profiles(), fr.axis, "cut", "Bell mouth G0: liner bore, R2.5 torus through 45°, 45° cone and roof "
                     "[bell_cut]")


def _slot_parameters(kn, g0, tp):
    cad("TENDON_SLOT_R", (TV, "TENDON_SLOT_R"), "slot round the tendon's free span from G0 to the pulley (radius)")
    _inline("SLOT_RUN_BACK", 0.5, "thumb_v1.py tendon_slot(): the slot starts 0.5 before G0")
    _inline("SLOT_RUN_FRONT", 1.5, "thumb_v1.py tendon_slot(): ... and ends 1.5 past the pulley's tangent point tp")
    _computed("G0_TP_LEN", math.dist(g0, tp), "length of the tendon's free span, G0 to the pulley's tangent point tp "
              "(tendon_routes.thumb_knuckle('opposed', 0))")
    _agree("G0_TP_LEN", mm("G0_TP_LEN"), math.dist(kn["g0"], kn["tp"]))


def _tendon_slot(g0, tp, what):
    """tendon_slot(): rod(TENDON_SLOT_R, g0 - 0.5 d, tp + 1.5 d), d = g0 -> tp. g0 and tp come from tendon_routes (locked
    points); the slot is a circle on a plane square to the span at G0, extruded along it."""
    rt = C.root()
    s = Sketch(rt.xYConstructionPlane, f"SK Tendon's free span G0 -> pulley (locked points from tendon_routes, {what})")
    a, b = s.fixed_point(g0), s.fixed_point(tp)
    span = s.line3d(a, b)
    s.done()
    pl = M.plane_on_path(span, 0.0, "Plane square to the free span at G0")
    s = Sketch(pl, "SK Tendon slot (circle square to the span)")
    s.circle(s.o, "2 * TENDON_SLOT_R")
    s.done()
    d = vunit(vadd(tp, g0, -1.0))
    profs = s.profiles()
    back = "-SLOT_RUN_BACK" if C._agrees(profs, d) else "SLOT_RUN_BACK"
    return C.extrude_from(profs, back, "G0_TP_LEN + SLOT_RUN_BACK + SLOT_RUN_FRONT", "cut",
                          "Tendon slot R1, G0 to the pulley [tendon_slot]", d)


def _peg_parameters():
    S = _src()
    param("PIN_SMALL_D")
    check_same("PIN_SMALL_D", (TV, "PEG_D"))
    if S["FLANGE_PEGS"][0][0] != S["FLANGE_PEGS"][1][0]:
        raise ValueError("thumb_v1.py FLANGE_PEGS: the two dowels no longer share one radius; update this mirror")
    cad("PEG_R", (TV, "FLANGE_PEGS", 0, 0), "Ø2 dowels across the flange joint: radius about the swing axis")
    cad("PEG_A0", (TV, "FLANGE_PEGS", 0, 1), "... the first dowel's angle (psi, from DS)", unit="deg")
    cad("PEG_A1", (TV, "FLANGE_PEGS", 1, 1), "... the second dowel's angle", unit="deg")
    _inline("PEG_RUN", 0.5, "thumb_v1.py peg_cut(): each dowel hole starts 0.5 outside the joint face")


def _peg_points(s, fr, t, O, DSR):
    S = _src()
    pts = []
    for (r, a), name in zip(S["FLANGE_PEGS"], ("PEG_A0", "PEG_A1")):
        pts.append(_polar(s, O, DSR, fr.at(r, a, t), "PEG_R", name, a, fr.at(r * 0.4, a / 2, t))[0])
    return pts


# ------------------------------------------------------------------ carrier
def _carrier_parameters():
    S = _src()
    for n in ("FINGER_W_BASE", "FINGER_D_BASE", "MCP_PIN_DORSAL_OFFSET", "PIN_D", "CLEAR_PIN_PRESS", "KNUCKLE_LUG_T",
              "LUG_SIDE_GAP", "RETURN_CORD_D", "THUMB_MCP_CORD_X", "THUMB_HUB_R", "THUMB_HUB_END_T"):
        param(n)
    check_same("FINGER_W_BASE", (FV, "W1"))
    check_same("THUMB_HUB_R", (TV, "HUB_R"))
    check_same("THUMB_HUB_END_T", (TV, "T_END"))
    check_same("THUMB_MCP_CORD_X", (TV, "CORD_X"))
    C.param_in("THUMB_PULLEY", "w", "THUMB_PULLEY_W", "PROVISIONAL", "MCP pulley width")
    C.param_in("THUMB_PULLEY", "r_rim", "THUMB_PULLEY_RIM", "PROVISIONAL", "MCP pulley rim radius")
    check_same("THUMB_PULLEY_W", (TV, "PULLEY_W"))
    check_same("THUMB_PULLEY_RIM", (TV, "PULLEY_RIM"))
    # finger_v2's fork numbers (the carrier's fork is the knuckle block's, as finger_v2 draws it)
    cad("R_LUG_BASE", (FV, "R_LUG_BASE"), "fork-lug end radius about the MCP pin")
    cad("R_TONGUE1", (FV, "R_TONGUE1"), "round end of the thumb proximal's MCP tongue (the slot is sized for it)")
    cad("SLOT_BACK", (FV, "SLOT_BACK"), "fork slot wall this far behind the tongue's round end")
    cad("TONGUE_W", (FV, "TONGUE_W"), "the tongue: base width minus two lugs and two side gaps",
        "FINGER_W_BASE - 2 * KNUCKLE_LUG_T - 2 * LUG_SIDE_GAP")
    cad("SLOT_W", (FV, "SLOT_W"), "fork slot width: the tongue + a side gap each side", "TONGUE_W + 2 * LUG_SIDE_GAP")
    cad("PIN_PRESS", (FV, "PIN_PRESS"), "hole in the fork lugs (pin held)", "PIN_D + CLEAR_PIN_PRESS")
    cad("Z_TOP", (FV, "Z_TOP"), "the thumb proximal's back face", "-MCP_PIN_DORSAL_OFFSET + FINGER_D_BASE / 2")
    _inline("RELIEF_MCP_CLEAR", 0.9, "finger_v2.py RELIEF_MCP_Y = -(D1 / 2 + MCP_PIN_DORSAL_OFFSET + 0.9)")
    cad("RELIEF_MCP_Y", (FV, "RELIEF_MCP_Y"), "the flexion relief starts here, behind the pin",
        "-(FINGER_D_BASE / 2 + MCP_PIN_DORSAL_OFFSET + RELIEF_MCP_CLEAR)")
    _inline("RELIEF_ABOVE_LUG", 0.1, "finger_v2.py RELIEF_Z_MCP = -(R_LUG_BASE - 0.1): 0.1 mm above the lug circle (rule 10a)")
    cad("RELIEF_Z_MCP", (FV, "RELIEF_Z_MCP"), "the flexion relief's ceiling", "-(R_LUG_BASE - RELIEF_ABOVE_LUG)")
    cad("TD_CAP", (FV, "TD_CAP"), "teardrop holes: the 45 deg point is cut flat at TD_CAP x radius from the axis", unit="")
    C.local("TD_ANGLE", "45 deg", "finger_v2.py _td_edges(): the teardrop roof's sides at 45 deg, tangent to the hole",
            unit="deg", tag="CAD")
    # make_carrier()'s inline numbers
    _inline("FRONT_CUT_L", 50.0, "make_carrier(): Pos(0, 25, 0) * Box(60, 50, 60): the cut in front of the pin, 50 long")
    _inline("FRONT_CUT_H", 60.0, "make_carrier(): ... 60 high (z -30 .. 30)")
    _inline("FRONT_CUT_W", 60.0, "make_carrier(): ... 60 wide (x -30 .. 30)")
    _inline("SIDE_CUT", 30.0, "make_carrier(): box(sx * W1 / 2, sx * 30, -30, 30, -30, 30): the hub trimmed to the fork's width")
    _inline("SLOT_CUT_FRONT", 14.0, "make_carrier(): the fork slot runs to y = 14.0")
    _inline("SLOT_CUT_DOWN", 14.0, "make_carrier(): ... from z = -14.0")
    _inline("SLOT_CUT_ABOVE", 1.0, "make_carrier(): ... up to z = R_LUG_BASE + 1.0")
    _inline("RELIEF_W_EXTRA", 1.0, "make_carrier(): the flexion relief is W1 + 1 wide")
    _inline("RELIEF_FRONT", 8.0, "make_carrier(): ... runs to y = 8.0")
    _inline("RELIEF_DOWN", 30.0, "make_carrier(): ... from z = -30.0")
    _inline("PIN_HOLE_HALF", 12.0, "make_carrier(): the MCP pin hole runs from x = -12 to 12")
    _inline("SLIT_EXTRA_R", 0.3, "make_carrier(): the pulley slit, radius PULLEY_RIM + 0.3")
    _inline("SLIT_EXTRA_W", 0.6, "make_carrier(): ... width PULLEY_W + 0.6")
    del S


def _cord_parameters(y_exit):
    S = _src()
    cad("CORD_ZC", (TV, "CORD_ZC"), "return cord's centre over the link's back, straight thumb (fork z)",
        "Z_TOP + RETURN_CORD_D / 2")
    cad("CORD_TUNNEL_Y0", (TV, "CORD_TUNNEL_Y0"), "the cord tunnel starts here (an opening in front of it)")
    _inline("CEIL_RISE", 3.0, "thumb_v1.py CORD_CEIL = CORD_ZC + 3.0: the slot ceiling is raised on the cord side")
    cad("CORD_CEIL", (TV, "CORD_CEIL"), "slot ceiling raised on the cord side (the cord rises over the heel)",
        "CORD_ZC + CEIL_RISE")
    cad("KNOT_R", (TV, "KNOT_R"), "knot pocket at the tunnel's exit (overhand knot, 1 mm cord)")
    _computed("CORD_EXIT_Y", y_exit, "where the cord tunnel's line leaves the hub (thumb_v1.py hub_surface_y(): the source's "
              "0.02 mm search, run the same way)")
    _inline("OPENING_SIDE", 0.29, "cord_cuts(): the opening starts at x = PULLEY_W / 2 + 0.29")
    _inline("OPENING_OUT", 0.9, "cord_cuts(): ... and ends at x = CORD_X + 0.9")
    _inline("OPENING_RUN", 0.01, "cord_cuts(): ... from y = CORD_TUNNEL_Y0 - 0.01 (overlaps the tunnel)")
    _inline("OPENING_FRONT_Y", -4.8, "cord_cuts(): ... to y = -4.8")
    _inline("OPENING_DOWN", 14.0, "cord_cuts(): ... from z = -14.0 (down through)")
    _inline("CEIL_Y0", -5.0, "cord_cuts(): the raised ceiling runs from y = -5.0")
    _inline("CEIL_Y1", 4.0, "cord_cuts(): ... to y = 4.0")
    _inline("TUNNEL_R", 0.7, "cord_cuts(): the tunnel, radius 0.7 (rod_up: a teardrop, roof toward the print's up)")
    _inline("TUNNEL_RUN", 2.0, "cord_cuts(): the tunnel runs 2.0 past the hub's surface")
    _inline("KNOT_SET", 0.3, "cord_cuts(): the knot cone's narrow end at y = CORD_EXIT_Y + KNOT_R + 0.3")
    _inline("KNOT_TIP_R", 0.7, "cord_cuts(): Cone(0.7, KNOT_R + 2.5, KNOT_R + 1.8): radius 0.7 at its narrow end")
    _inline("KNOT_OPEN", 2.5, "cord_cuts(): ... KNOT_R + 2.5 at its wide end")
    _inline("KNOT_DEEP", 1.8, "cord_cuts(): ... KNOT_R + 1.8 long (a 45 deg cone)")
    _derived("KNOT_Y", "CORD_EXIT_Y + KNOT_R + KNOT_SET", "cord_cuts(): yk, the knot cone's narrow end")
    _agree("CORD_ZC", mm("CORD_ZC"), S["CORD_ZC"])


def make_carrier():
    rt = C.root()
    S = _src()
    fl, axh = TF.fork_frame(), TF.ax_frame()
    ax = frame_in(fl, axh)                                  # the swing-axis frame in fork coordinates
    kn = knuckle0()
    g0, tp = to_local(fl, kn["g0"]), to_local(fl, kn["tp"])
    _carrier_parameters()
    _bell_parameters(kn)
    _slot_parameters(kn, g0, tp)
    _peg_parameters()
    _inline("PEG_DEPTH", 2.1, "peg_cut('carrier'): the hole runs 2.1 from its start (1.6 into the carrier), then a 45 deg tip")
    C.local("PEG_TIP_ANGLE", "90 deg", "peg_cut('carrier'): Cone(PEG_D / 2, 0, PEG_D / 2): a 45 deg tip (90 deg included)",
            unit="deg", tag="CAD")
    xc, zc = S["CORD_X"], S["CORD_ZC"]
    y_exit = hub_surface_y(xc, zc, S["HUB_R"])
    _cord_parameters(y_exit)
    # which way rod_up() shapes the two holes it makes: both must be teardrops
    u = ax["z"]
    up_pin, td_pin = upp((1.0, 0.0, 0.0), u)
    up_tun, td_tun = upp((0.0, -1.0, 0.0), u)
    if not (td_pin and td_tun):
        raise ValueError("rod_up() would now make the MCP pin hole or the cord tunnel round, not a teardrop: update this mirror")

    with group("Swing axis in the fork's frame: locked points from params thumb_frame()  [AX, FL]"):
        sw = SwingFrame(ax, "fork frame")

    with group("Hub: Ø16 on the swing axis, from the glued joint to its end  [ax_cyl HUB_R, T_JOINT .. T_END]"):
        s = Sketch(sw.perp, "SK Hub (circle square to the swing axis)")
        O, _, _ = sw.refs(s)
        s.circle(O, "2 * THUMB_HUB_R")
        s.done()
        f = sw.extrude(s.profiles(), "THUMB_SPIGOT_JOINT_T", "THUMB_HUB_END_T", "new", "Hub [ax_cyl HUB_R]")
        body = f.bodies.item(0)
        body.name = "Carrier"

    with group("MCP fork: lug circles R6.5, nothing else in front of the pin, the hub trimmed to the fork's width  "
               "[x_cyl R_LUG_BASE, Box - x_cyl, box]"):
        s = Sketch(rt.yZConstructionPlane, "SK Fork lugs and the cut in front of the pin (side view)")
        s.circle(s.o, "2 * R_LUG_BASE")
        M.rect(s, ("y", "z"), {"y": "0 mm", "z": "-FRONT_CUT_H / 2"}, {"y": "FRONT_CUT_L", "z": "FRONT_CUT_H / 2"})
        s.done()
        rl = mm("R_LUG_BASE")
        disc = C.profiles_inside(s, lambda p: math.hypot(p[1], p[2]) <= rl + 1e-3)
        front = C.profiles_inside(s, lambda p: math.hypot(p[1], p[2]) >= rl - 1e-3 and p[1] >= -1e-3)
        C.extrude_sym(disc, "FINGER_W_BASE", "join", "Fork lugs: R6.5 about the MCP pin, 15.2 wide [x_cyl R_LUG_BASE, W1]")
        # the source cuts Box(60, 50, 60) minus a lug cylinder W1 + 2 wide; outside x = +-W1 / 2 the next cut takes the hub
        # anyway, so cutting the box minus the lug circle 60 wide gives the same part
        C.extrude_sym(front, "FRONT_CUT_W", "cut", "Nothing in front of the pin but the lug circles [Box - x_cyl R_LUG_BASE]")
        s = Sketch(rt.xYConstructionPlane, "SK Hub trimmed to the fork's width (top view)")
        M.rect(s, ("x", "y"), {"x": "FINGER_W_BASE / 2", "y": "-SIDE_CUT"}, {"x": "SIDE_CUT", "y": "SIDE_CUT"})
        M.rect(s, ("x", "y"), {"x": "-SIDE_CUT", "y": "-SIDE_CUT"}, {"x": "-FINGER_W_BASE / 2", "y": "SIDE_CUT"})
        s.done()
        C.extrude_span(s.profiles(), "-SIDE_CUT", "SIDE_CUT", "cut", "Hub trimmed to the fork's width, both sides [box W1 / 2]",
                       "z")

    with group("Fork slot for the thumb proximal's tongue  [box SLOT_W]"):
        s = Sketch(rt.xYConstructionPlane, "SK Fork slot (top view)")
        M.rect(s, ("x", "y"), {"x": "-SLOT_W / 2", "y": "-(R_TONGUE1 + SLOT_BACK)"}, {"x": "SLOT_W / 2", "y": "SLOT_CUT_FRONT"})
        s.done()
        C.extrude_span(s.profiles(), "-SLOT_CUT_DOWN", "R_LUG_BASE + SLOT_CUT_ABOVE", "cut", "Fork slot [box SLOT_W]", "z")

    with group("Flexion relief under the pin  [box RELIEF_MCP_Y]"):
        s = Sketch(rt.xYConstructionPlane, "SK Flexion relief (top view)")
        M.rect(s, ("x", "y"), {"x": "-(FINGER_W_BASE + RELIEF_W_EXTRA) / 2", "y": "RELIEF_MCP_Y"},
               {"x": "(FINGER_W_BASE + RELIEF_W_EXTRA) / 2", "y": "RELIEF_FRONT"})
        s.done()
        C.extrude_span(s.profiles(), "-RELIEF_DOWN", "RELIEF_Z_MCP", "cut", "Flexion relief [box RELIEF_MCP_Y .. 8]", "z")

    with group("MCP pin hole Ø3 (pressed pin): teardrop, roof toward the swing axis (the carrier prints +u up)  "
               "[rod_up PIN_PRESS]"):
        s = Sketch(rt.yZConstructionPlane, "SK MCP pin hole (side view, teardrop)")
        roof = s.ref(sw.l_axis)
        e_r = vunit(up_pin)
        e_s = vcross((1.0, 0.0, 0.0), e_r)
        _teardrop_toward(s, s.o, e_r, e_s, "PIN_PRESS", roof)
        s.done()
        C.extrude_sym(s.profiles(), "2 * PIN_HOLE_HALF", "cut", "MCP pin hole, teardrop [rod_up PIN_PRESS]")

    with group("Pulley slit: R8.5, 3.0 wide, the free MCP pulley turns in it  [x_cyl PULLEY_RIM + 0.3]"):
        s = Sketch(rt.yZConstructionPlane, "SK Pulley slit (side view)")
        s.circle(s.o, "2 * (THUMB_PULLEY_RIM + SLIT_EXTRA_R)")
        s.done()
        C.extrude_sym(s.profiles(), "THUMB_PULLEY_W + SLIT_EXTRA_W", "cut", "Pulley slit [x_cyl PULLEY_RIM + 0.3]")

    with group("Bell mouth G0: the liner bore along the swing axis flared over a R2.5 torus  [bell_cut]"):
        _bell(sw, ", fork frame")

    with group("Tendon slot: the free span from G0 to the pulley, R1  [tendon_slot]"):
        _tendon_slot(g0, tp, "fork frame")

    with group("MCP return cord: opening behind the heel, raised ceiling, tunnel back through the hub (teardrop), 45° "
               "knot cone at its exit  [cord_cuts: opening, ceiling, tunnel, knot]"):
        s = Sketch(rt.xYConstructionPlane, "SK Cord opening behind the heel (top view)")
        M.rect(s, ("x", "y"), {"x": "THUMB_PULLEY_W / 2 + OPENING_SIDE", "y": "CORD_TUNNEL_Y0 - OPENING_RUN"},
               {"x": "THUMB_MCP_CORD_X + OPENING_OUT", "y": "OPENING_FRONT_Y"})
        s.done()
        C.extrude_span(s.profiles(), "-OPENING_DOWN", "CORD_CEIL", "cut", "Cord opening, down through [opening]", "z")
        s = Sketch(rt.xYConstructionPlane, "SK Raised slot ceiling on the cord side (top view)")
        M.rect(s, ("x", "y"), {"x": "THUMB_PULLEY_W / 2 + OPENING_SIDE", "y": "CEIL_Y0"}, {"x": "SLOT_W / 2", "y": "CEIL_Y1"})
        s.done()
        C.extrude_span(s.profiles(), "R_LUG_BASE", "CORD_CEIL", "cut", "Raised slot ceiling on the cord side [ceiling]", "z")
        pl = C.plane_at("y", "CORD_TUNNEL_Y0", "Plane y = the cord tunnel's start")
        s = Sketch(pl, "SK Cord tunnel (teardrop, roof toward the swing axis)")
        c = s.point((xc, S["CORD_TUNNEL_Y0"], zc))
        s.at(c, "x", "THUMB_MCP_CORD_X")
        s.at(c, "z", "CORD_ZC")
        roof = s.ref(sw.l_axis)
        e_r = vunit(up_tun)
        e_s = vcross((0.0, -1.0, 0.0), e_r)
        _teardrop_toward(s, c, e_r, e_s, "2 * TUNNEL_R", roof)
        s.done()
        C.extrude_toward(s.profiles(), "CORD_TUNNEL_Y0 - (CORD_EXIT_Y - TUNNEL_RUN)", "cut",
                         "Cord tunnel back through the hub, teardrop [tunnel]", (0, -1, 0))
        pl = C.plane_at("x", "THUMB_MCP_CORD_X", "Plane x = the MCP cord lane")
        s = Sketch(pl, "SK Knot cone half section (side view)")
        yk, kr = mm("KNOT_Y"), mm("KNOT_R")
        q1 = s.point((xc, yk, zc))
        q2 = s.point((xc, yk, zc + 0.7))
        q3 = s.point((xc, yk - (kr + 1.8), zc + kr + 2.5))
        q4 = s.point((xc, yk - (kr + 1.8), zc))
        s.line(q1, q2)
        s.line(q2, q3)
        s.line(q3, q4)
        ax_line = s.line(q4, q1)
        s.at(q1, "y", "KNOT_Y")
        s.at(q1, "z", "CORD_ZC")
        s.dist(q1, q2, "z", "KNOT_TIP_R")
        s.dist(q4, q1, "y", "KNOT_R + KNOT_DEEP")
        s.dist(q4, q3, "z", "KNOT_R + KNOT_OPEN")
        s.done()
        C.revolve(s.profiles(), ax_line, "cut", "Knot pocket: 45° cone at the tunnel's exit [knot]")

    with group("Dowel holes Ø2 across the glued joint: 1.6 deep, 45° tip (the dowels are bought)  [peg_cut('carrier')]"):
        pl = sw.plane_at("THUMB_SPIGOT_JOINT_T - PEG_RUN", "Plane square to the swing axis, 0.5 outside the joint face")
        s = Sketch(pl, "SK Dowel positions (square to the swing axis)")
        O, _, DSR = sw.refs(s)
        t = S["T_JOINT"] - 0.5
        pts = _peg_points(s, sw, t, O, DSR)
        s.done()
        holes = rt.features.holeFeatures
        inp = holes.createSimpleInput(C.VI("PIN_SMALL_D"))
        col = adsk.core.ObjectCollection.create()
        for p in pts:
            col.add(p)
        inp.setPositionBySketchPoints(col)
        inp.setDistanceExtent(C.VI("PEG_DEPTH"))
        inp.tipAngle = C.VI("PEG_TIP_ANGLE")
        # the hole's natural direction is against the sketch normal; it must run +u, into the carrier
        n = C.sketch_normal(s.sk)
        inp.isDefaultDirection = vdot((n.x, n.y, n.z), sw.u) < 0
        v0 = body.volume
        hf = holes.add(inp)
        hf.name = "Dowel holes Ø2, 45° tip [peg_cut carrier]"
        if not body.volume < v0 - 1e-6:
            raise RuntimeError("the dowel holes cut nothing: wrong direction")

    sw.axis.isLightBulbOn = False
    _place_group([body], fl, "the carrier", "FL")
    return body


# ------------------------------------------------------------------ carrier_spigot
def _spigot_parameters():
    S = _src()
    for n in ("THUMB_HUB_R", "THUMB_BOSS_FACE_T", "THUMB_HUB_GAP", "THUMB_SPIGOT_D", "THUMB_COLLAR_R", "THUMB_COLLAR_CYL"):
        param(n)
    for n in ("THUMB_PLUNGER_PSI", "THUMB_DETENT_SWING", "THUMB_HALL_PSI"):
        param(n, unit="deg")
    param("THUMB_MAGNET", key=0, as_name="MAGNET_D")
    param("THUMB_MAGNET", key=1, as_name="MAGNET_L")
    check_same("THUMB_HUB_R", (TV, "HUB_R"))
    check_same("THUMB_SPIGOT_D / 2", (TV, "SPIGOT_R"))
    check_same("THUMB_COLLAR_R", (TV, "COLLAR_R"))
    check_same("THUMB_COLLAR_CYL", (TV, "COLLAR_CYL"))
    check_same("THUMB_PLUNGER_PSI", (TV, "PLUNGER_PSI"), unit="deg")
    check_same("THUMB_DETENT_SWING", (TV, "SWING"), unit="deg")
    check_same("THUMB_HALL_PSI", (TV, "HALL_PSI"), unit="deg")
    check_same("MAGNET_D", (TV, "MAGNET_D"))
    check_same("MAGNET_L", (TV, "MAGNET_L"))
    cad("T_HUB", (TV, "T_HUB"), "the hub's back face (runs on the module face)", "THUMB_BOSS_FACE_T + THUMB_HUB_GAP")
    _inline("SPIGOT_RUN", 0.01, "make_spigot(): the spigot and the stop tab run 0.01 into the flange (to T_HUB + 0.01)")
    cad("T_COLLAR_CONE", (TV, "T_COLLAR_CONE"), "the collar's 45 deg cone starts here", "THUMB_SPIGOT_BACK_T + THUMB_COLLAR_CYL")
    cad("T_COLLAR_END", (TV, "T_COLLAR_END"), "... and meets the spigot here",
        "T_COLLAR_CONE + (THUMB_COLLAR_R - THUMB_SPIGOT_D / 2)")
    _inline("COLLAR_RUN", 0.01, "collar_solid(): the cone runs on 0.01 into the spigot (SPIGOT_R - 0.01, T_COLLAR_END + 0.01)")
    # the plunger's notches and the partial collar
    cad("NOTCH_OFF0", (TV, "NOTCH_OFF", 0), "notch centre this far beyond the opposed stop's plunger position", unit="deg")
    cad("NOTCH_OFF1", (TV, "NOTCH_OFF", 1), "... and beyond the lateral stop's", unit="deg")
    cad("NOTCH_A0", (TV, "NOTCH_A", 0), "the opposed stop's notch: hub angle at the opposed stop",
        "THUMB_PLUNGER_PSI + NOTCH_OFF0", unit="deg")
    cad("NOTCH_A1", (TV, "NOTCH_A", 1), "the lateral stop's notch", "THUMB_PLUNGER_PSI - THUMB_DETENT_SWING - NOTCH_OFF1",
        unit="deg")
    cad("NOTCH_DEPTH", (TV, "NOTCH_DEPTH"), "depth of the 90 deg V notches in the collar's back face")
    _inline("NOTCH_E", 0.3, "notch_cut(): the V's sides run on 0.3 below the collar's back face")
    C.local("NOTCH_ANGLE", "45 deg", "notch_cut(): a 90 deg V, each side 45 deg to the swing axis", unit="deg", tag="CAD")
    _inline("NOTCH_OUT", 1.0, "notch_cut(): the V prism runs out to COLLAR_R + 1")
    _inline("NOTCH_CORE_R", 2.7, "notch_cut(): prism - Cylinder(2.7, 40): the notch stops 2.7 from the axis")
    _inline("NOTCH_CORE_L", 40.0, "notch_cut(): ... that cylinder is 40 long, centred on the pivot")
    C.local("COLLAR_MARGIN", "14 deg", "thumb_v1.py COLLAR_A: the partial collar runs 14 deg past each notch", unit="deg",
            tag="CAD")
    cad("COLLAR_A0", (TV, "COLLAR_A", 0), "the partial collar starts here (hub angle)", "NOTCH_A1 - COLLAR_MARGIN", unit="deg")
    cad("COLLAR_A1", (TV, "COLLAR_A", 1), "... and ends here", "NOTCH_A0 + COLLAR_MARGIN", unit="deg")
    # the stop tab
    cad("TAB_R0", (TV, "TAB_R", 0), "stop tab: inner radius")
    cad("TAB_R1", (TV, "TAB_R", 1), "stop tab: outer radius")
    _inline("GROOVE_DEPTH", 2.6, "thumb_v1.py T_GROOVE = T_FACE - 2.6: the module's arc groove floor")
    cad("T_GROOVE", (TV, "T_GROOVE"), "the module's arc groove floor (along the swing axis)", "THUMB_BOSS_FACE_T - GROOVE_DEPTH")
    _inline("TAB_CLEAR", 0.1, "thumb_v1.py T_TAB = T_GROOVE + 0.1: the tab ends 0.1 above the groove's floor")
    cad("T_TAB", (TV, "T_TAB"), "the stop tab's end", "T_GROOVE + TAB_CLEAR")
    cad("STOP_SCREW_R", (TV, "STOP_SCREW_R"), "the opposed stop's M3 set screw is tangent to this radius")
    cad("STOP_SCREW_PSI", (TV, "STOP_SCREW_PSI"), "... at this angle", unit="deg")
    cad("STOP_SCREW_TIP", (TV, "STOP_SCREW_TIP"), "nominal tip protrusion past the groove end")
    cad("TAB_W", (TV, "TAB_W"), "tab width along the arc at STOP_SCREW_R")
    cad("TAB_LEAD", (TV, "TAB_LEAD"), "the screw tip's outer rim reaches the tab this much before its centre", unit="deg")
    cad("TAB_A0", (TV, "TAB_A0"), "the tab's opposed-side face (deg_at(mm) = mm / STOP_SCREW_R in radians)",
        "STOP_SCREW_PSI + STOP_SCREW_TIP / STOP_SCREW_R * 1 rad + TAB_LEAD", unit="deg")
    cad("TAB_A1", (TV, "TAB_A1"), "the tab's other face", "TAB_A0 + TAB_W / STOP_SCREW_R * 1 rad", unit="deg")
    # the magnet pocket
    _inline("MAGNET_RIM", 0.1, "thumb_v1.py MAGNET_R = HUB_R - MAGNET_D / 2 - 0.1 (the pocket opens on the rim)")
    cad("MAGNET_R", (TV, "MAGNET_R"), "magnet's radius in the hub face", "THUMB_HUB_R - MAGNET_D / 2 - MAGNET_RIM")
    _inline("MAGNET_CLEAR_R", 0.05, "make_spigot(): the pocket is MAGNET_D / 2 + 0.05 in radius")
    _inline("MAGNET_CLEAR_L", 0.06, "make_spigot(): ... and MAGNET_L + 0.06 deep")
    _inline("MAGNET_SET", 0.01, "make_spigot(): ... from T_HUB - 0.01")
    _inline("MAGNET_SLOT_L", 4.0, "make_spigot(): Pos(2.0, 0, 0) * Box(4.0, 2.4, ...): the slot to the rim, 4 long from the "
            "magnet's centre")
    _inline("MAGNET_SLOT_W", 2.4, "make_spigot(): ... 2.4 wide")
    _inline("PEG_SPIGOT_EXTRA", 1.0, "peg_cut('spigot'): the hole is T_JOINT - T_HUB + 1.0 long (straight through the flange)")
    if S["T_COLLAR_END"] + 0.5 > S["T_HUB"] + 0.01 + 1e-9:
        raise ValueError("collar_solid()'s own spigot cylinder now sticks out of the spigot: update this mirror")


def make_spigot():
    rt = C.root()
    S = _src()
    kn = knuckle0()
    axh = TF.ax_frame()
    g0, tp = to_local(axh, kn["g0"]), to_local(axh, kn["tp"])
    _bell_parameters(kn)
    _spigot_parameters()
    _slot_parameters(kn, g0, tp)
    _peg_parameters()
    fr = OriginFrame()

    with group("Flange and spigot: the hub's back face (glued to the carrier) and the Ø8 spigot  "
               "[ax_cyl HUB_R T_HUB .. T_JOINT, ax_cyl SPIGOT_R T_SPIGOT .. T_HUB + 0.01]"):
        s = Sketch(rt.xYConstructionPlane, "SK Flange and spigot (circles on the swing axis)")
        s.circle(s.o, "2 * THUMB_HUB_R")
        s.circle(s.o, "THUMB_SPIGOT_D")
        s.done()
        f = C.extrude_span(s.profiles(), "T_HUB", "THUMB_SPIGOT_JOINT_T", "new", "Flange [ax_cyl HUB_R]", "z")
        body = f.bodies.item(0)
        body.name = "Carrier spigot piece"
        C.extrude_span(s.profiles(C.has_radii("THUMB_SPIGOT_D")), "THUMB_SPIGOT_BACK_T", "T_HUB + SPIGOT_RUN", "join",
                       "Spigot [ax_cyl SPIGOT_R]", "z")

    with group("Retaining collar: straight, then 45° into the spigot, only over the plunger's arc  [collar_solid]"):
        s = Sketch(rt.xZConstructionPlane, "SK Collar half section (x = radius, z along the swing axis)")
        rcol, rsp = mm("THUMB_COLLAR_R"), mm("THUMB_SPIGOT_D") / 2
        t0, tc, te = mm("THUMB_SPIGOT_BACK_T"), mm("T_COLLAR_CONE"), mm("T_COLLAR_END")
        e = mm("COLLAR_RUN")
        sp, _ = s.polyline([(0, 0, t0), (rcol, 0, t0), (rcol, 0, tc), (rsp - e, 0, te + e), (0, 0, te + e)])
        s.at(sp[0], "x", "0 mm")
        s.at(sp[0], "z", "THUMB_SPIGOT_BACK_T")
        s.at(sp[1], "x", "THUMB_COLLAR_R")
        s.at(sp[2], "z", "T_COLLAR_CONE")
        s.at(sp[3], "x", "THUMB_SPIGOT_D / 2 - COLLAR_RUN")
        s.at(sp[3], "z", "T_COLLAR_END + COLLAR_RUN")
        s.done()
        rev = rt.features.revolveFeatures
        inp = rev.createInput(s.profiles(), rt.zConstructionAxis, C.OPS["join"])
        inp.setTwoSideAngleExtent(C.VI(COLLAR_SIDE[0]), C.VI(COLLAR_SIDE[1]))
        cf = rev.add(inp)
        cf.name = "Collar, COLLAR_A0 .. COLLAR_A1 about the swing axis [collar_solid: revolve & ann_sector]"
        _check_collar(body, S)

    with group("Stop tab behind the flange (it runs in the module's arc groove)  [ann_sector TAB_R, TAB_A0 .. TAB_A1]"):
        s = Sketch(rt.xYConstructionPlane, "SK Stop tab (annular sector about the swing axis)")
        X = s.ref(rt.xConstructionAxis)
        _sector(s, X, "TAB_R0", "TAB_R1", "TAB_A0", "TAB_A1", S["TAB_R"], S["TAB_A0"], S["TAB_A1"])
        s.done()
        C.extrude_span(s.profiles(), "T_TAB", "T_HUB + SPIGOT_RUN", "join", "Stop tab [ann_sector TAB_R]", "z")

    with group("Bell mouth G0: the liner bore along the swing axis flared over a R2.5 torus  [bell_cut]"):
        _bell(fr, "")

    with group("Tendon slot: the free span from G0 to the pulley, R1  [tendon_slot]"):
        _tendon_slot(g0, tp, "swing-axis frame")

    with group("Plunger notches: two 90° V grooves across the collar's back face, one past each stop  [notch_cut]"):
        tools = [_notch("NOTCH_A0", S["NOTCH_A"][0], "the opposed stop's notch"),
                 _notch("NOTCH_A1", S["NOTCH_A"][1], "the lateral stop's notch")]
        s = Sketch(rt.xYConstructionPlane, "SK Notch inner limit (circle about the swing axis)")
        s.circle(s.o, "2 * NOTCH_CORE_R")
        s.done()
        C.extrude_span(s.profiles(), "-NOTCH_CORE_L / 2", "NOTCH_CORE_L / 2", "cut",
                       "Notches stop 2.7 from the axis [notch_cut - Cylinder(2.7, 40)]", "z", bodies=tools)
        M.combine(body, tools, "cut", "Notches cut from the collar [notch_cut]")

    with group("Magnet pocket in the hub face, open to the rim (the Ø3 x 2 magnet is bought)  [make_spigot magnet]"):
        _magnet(S)

    with group("Dowel holes Ø2 straight through the flange (the dowels are bought)  [peg_cut('spigot')]"):
        s = Sketch(rt.xYConstructionPlane, "SK Dowel holes (circles about the swing axis)")
        X = s.ref(rt.xConstructionAxis)
        pts = _peg_points(s, fr, 0.0, s.o, X)
        for p in pts:
            s.circle(p, "PIN_SMALL_D")
        s.done()
        C.extrude_span(s.profiles(), "T_HUB - PEG_RUN", "THUMB_SPIGOT_JOINT_T + PEG_SPIGOT_EXTRA - PEG_RUN", "cut",
                       "Dowel holes Ø2, through [peg_cut spigot]", "z")

    _place_group([body], axh, "the spigot piece", "AX")
    return body


# the two-sided revolve's angles: (positive side, other side) about +Z; checked by _check_collar
COLLAR_SIDE = ("COLLAR_A1", "-COLLAR_A0")


def _check_collar(body, S):
    """The collar covers COLLAR_A0 .. COLLAR_A1 (not its mirror image): a point in its middle is inside the body, one
    opposite it is not."""
    a0, a1 = S["COLLAR_A"]
    r, t = (S["COLLAR_R"] + S["SPIGOT_R"]) / 2 + 0.5, S["T_SPIGOT"] + 0.2
    inside = adsk.fusion.PointContainment.PointInsidePointContainment

    def has(a):
        p = adsk.core.Point3D.create(r * math.cos(math.radians(a)) / 10, r * math.sin(math.radians(a)) / 10, t / 10)
        return body.pointContainment(p) == inside
    if not (has((a0 + a1) / 2) and has(a0 + 1) and has(a1 - 1) and not has((a0 + a1) / 2 + 180) and not has(a0 - 1)
            and not has(a1 + 1)):
        raise RuntimeError("the collar's revolve does not cover COLLAR_A0 .. COLLAR_A1: swap COLLAR_SIDE")


def _sector(s, X, r0_name, r1_name, a0_name, a1_name, radii, a0, a1):
    """ann_sector(): two arcs about the sketch origin and two radial lines, dimensioned by radius and by angle from X."""
    def at(r, a):
        return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0.0)
    r0, r1 = radii
    am = (a0 + a1) / 2
    qa0, qa1, qb0, qb1 = (s.point(at(r, a)) for r, a in ((r0, a0), (r1, a0), (r0, a1), (r1, a1)))
    inner = s.arc3(qa0, at(r0, am), qb0)
    outer = s.arc3(qa1, at(r1, am), qb1)
    la = s.line3d(qa0, qa1)
    lb = s.line3d(qb0, qb1)
    s.coincident(inner.centerSketchPoint, s.o)
    s.coincident(outer.centerSketchPoint, s.o)
    s.radius(inner, r0_name)
    s.radius(outer, r1_name)
    s.coincident(s.o, la)
    s.coincident(s.o, lb)
    s.angle(la, X, a0_name if a0 >= 0 else C.negate(a0_name), at(r0 / 2, a0 / 2))
    s.angle(lb, X, a1_name if a1 >= 0 else C.negate(a1_name), at(r0 / 2, a1 / 2))


def _notch(a_name, a, what):
    """notch_cut(a): a 90 deg V (apex NOTCH_DEPTH above the collar's back face, sides running on NOTCH_E below it) on the
    plane through the swing axis square to the radial direction at a, extruded out along that radial direction to
    COLLAR_R + 1, as a tool body."""
    rt = C.root()
    S = _src()
    radial = (math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0)
    tang = (-radial[1], radial[0], 0.0)
    pi = rt.constructionPlanes.createInput()
    expr = a_name
    pi.setByAngle(rt.zConstructionAxis, C.VI(expr), rt.yZConstructionPlane)
    pl = rt.constructionPlanes.add(pi)
    nv = pl.geometry.normal
    if abs(abs(vdot((nv.x, nv.y, nv.z), radial)) - 1) > 1e-9:
        pl.deleteMe()
        pi = rt.constructionPlanes.createInput()
        expr = C.negate(a_name)
        pi.setByAngle(rt.zConstructionAxis, C.VI(expr), rt.yZConstructionPlane)
        pl = rt.constructionPlanes.add(pi)
        nv = pl.geometry.normal
        if abs(abs(vdot((nv.x, nv.y, nv.z), radial)) - 1) > 1e-9:
            raise RuntimeError(f"notch plane at {a_name}: not square to the radial direction")
    pl.name = f"Plane through the swing axis, square to {a_name} ({what})"
    s = Sketch(pl, f"SK Notch V at {a_name} ({what})")
    O = s.ref(rt.originConstructionPoint)
    Z = s.ref(rt.zConstructionAxis)
    h, e, t = S["NOTCH_DEPTH"], 0.3, S["T_SPIGOT"]
    apex = s.point((0.0, 0.0, t + h))
    b1 = s.point(vadd((0.0, 0.0, t - e), tang, h + e))
    b2 = s.point(vadd((0.0, 0.0, t - e), tang, -(h + e)))
    l1, base, l2 = _lines(s, [apex, b1, b2])
    s.coincident(apex, Z)
    s.dist(O, apex, None, "-(THUMB_SPIGOT_BACK_T + NOTCH_DEPTH)")
    s.perpendicular(base, Z)
    s.offset(base, apex, "NOTCH_DEPTH + NOTCH_E")
    s.angle(l1, Z, "NOTCH_ANGLE", vadd((0.0, 0.0, t + h - 0.6), tang, 0.3))
    s.angle(l2, Z, "NOTCH_ANGLE", vadd((0.0, 0.0, t + h - 0.6), tang, -0.3))
    s.done()
    f = C.extrude_toward(s.profiles(), "THUMB_COLLAR_R + NOTCH_OUT", "new", f"Notch V at {a_name} (tool) [notch_cut]", radial)
    b = f.bodies.item(0)
    b.name = f"Notch at {a_name} (tool)"
    return b


def _magnet(S):
    """make_spigot(): the magnet's pocket (a cylinder from T_HUB - 0.01, MAGNET_L + 0.06 deep) and its slot to the hub's rim
    (Pos(mpos) * Rot(0, 0, HALL_PSI) * Pos(2, 0, 0) * Box(4, 2.4, 2 (MAGNET_L + 0.06)))."""
    rt = C.root()
    s = Sketch(rt.xYConstructionPlane, "SK Magnet pocket and its slot to the rim (top view)")
    X = s.ref(rt.xConstructionAxis)
    a = math.radians(S["HALL_PSI"])
    radial = (math.cos(a), math.sin(a), 0.0)
    tang = (-radial[1], radial[0], 0.0)
    mr = S["MAGNET_R"]
    cxyz = vadd((0.0, 0.0, 0.0), radial, mr)
    c, radial_line = _polar(s, s.o, X, cxyz, "MAGNET_R", "THUMB_HALL_PSI", S["HALL_PSI"], vadd((0, 0, 0), (math.cos(a / 2), math.sin(a / 2), 0), 3.0))
    rc = mm("MAGNET_D") / 2 + mm("MAGNET_CLEAR_R")
    s.circle(c, "MAGNET_D + 2 * MAGNET_CLEAR_R")
    wl, ww = mm("MAGNET_SLOT_L"), mm("MAGNET_SLOT_W") / 2
    p1 = s.point(vadd(cxyz, tang, -ww))
    p2 = s.point(vadd(cxyz, tang, ww))
    p3 = s.point(vadd(vadd(cxyz, tang, ww), radial, wl))
    p4 = s.point(vadd(vadd(cxyz, tang, -ww), radial, wl))
    near, side2, far, side1 = _lines(s, [p1, p2, p3, p4])
    s.gc.addMidPoint(c, near)
    s.perpendicular(near, radial_line)
    s.length(near, "MAGNET_SLOT_W")
    s.perpendicular(side1, near)
    s.perpendicular(side2, near)
    s.parallel(far, near)
    s.offset(far, c, "MAGNET_SLOT_L")
    s.done()

    def in_circle(p):
        return math.dist(p[:2], cxyz[:2]) <= rc + 1e-3

    def in_rect(p):
        d = (p[0] - cxyz[0], p[1] - cxyz[1])
        a_, b_ = d[0] * radial[0] + d[1] * radial[1], d[0] * tang[0] + d[1] * tang[1]
        return -1e-3 <= a_ <= wl + 1e-3 and abs(b_) <= ww + 1e-3
    C.extrude_span(C.profiles_inside(s, in_circle), "T_HUB - MAGNET_SET", "T_HUB - MAGNET_SET + MAGNET_L + MAGNET_CLEAR_L",
                   "cut", "Magnet pocket Ø3.1 x 2.06 [make_spigot magnet]", "z")
    C.extrude_span(C.profiles_inside(s, in_rect), "T_HUB - MAGNET_SET - (MAGNET_L + MAGNET_CLEAR_L)",
                   "T_HUB - MAGNET_SET + MAGNET_L + MAGNET_CLEAR_L", "cut",
                   "Magnet slot to the rim, 2.4 wide [make_spigot magnet box]", "z")


# ------------------------------------------------------------------ placing, building
def _place_group(bodies, frame, what, key):
    with group(f"Placed in the hand frame, the thumb at the opposed stop (the STEP's frame): {what}  [{key}, Thumb.at]"):
        TF.frame_sketch(frame, f"SK {'Thumb fork' if key == 'FL' else 'Swing-axis'} frame (locked points from "
                        "thumb_frame(), hand frame)")
        TF.place(bodies, frame, f"Move {what} into the hand frame [{key}]")


MAKERS = {"carrier": make_carrier, "carrier_spigot": make_spigot}
SOURCE_OF = {"carrier": "make_carrier()", "carrier_spigot": "make_spigot()"}


def build(name):
    """Rebuild one design and save a new version."""
    sources()
    return M.build(FOLDER, name, MAKERS[name],
                   f"Real thumb_v1 {SOURCE_OF[name]} mirrored from build123d (study/real_history/thumb_v1)")


def scratch(name, step=None, keep_open=False):
    """Build a design in a new unsaved document (to try changes); report it, optionally export a STEP, then close it
    without saving (keep_open=True leaves it open)."""
    import time
    a = C.app()
    M.close_all()
    doc = a.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(a.activeProduct)
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    des.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    C.S.clear()
    C.S.update(name=name, doc=doc, design=des, folder=None, is_new=True, tags=C._source_tags(), params=[], sketches=[],
               groups=[])
    t0 = time.perf_counter()
    sources()
    MAKERS[name]()
    problems = C.report(verbose=False)
    st = M.stats()
    print(M.line(name, st, time.perf_counter() - t0), "PROBLEMS: " + "; ".join(problems) if problems else "OK")
    M.measure(step)
    if not keep_open:
        doc.close(False)
    return st


def open_saved(name):
    return M.open_saved(FOLDER, name)


def shots(name):
    """carrier (views in the fork frame): iso, front (from the thumb's back, which is nearly along the swing axis: the flat
    glued joint face with the dowel holes, the bell mouth and the cord opening), right (along the MCP pin), back (the hub's
    outer end and the fork). carrier_spigot (views in the swing-axis frame): iso, front (the flange's joint face: dowel
    holes, bell mouth, magnet pocket), right (side view: flange, spigot, collar), collar (from behind: the notches and the
    stop tab)."""
    if name == "carrier":
        fr = TF.fork_frame()
        for view in ("iso", "front", "right", "back"):
            direction, up = TF.look(fr, view)
            M.shot_from(name, view, direction, up)
    else:
        ax = TF.ax_frame()
        M.shot_from(name, "iso", vadd(vadd(ax["x"], ax["y"], -1.0), ax["z"], 1.0), ax["x"])
        for view in ("front", "right"):
            direction, up = TF.look(ax, view)
            M.shot_from(name, view, direction, up)
        back = vadd(vadd(tuple(-c for c in ax["z"]), ax["x"], 0.5), ax["y"], 0.6)    # from behind the collar, a little aside
        M.shot_from(name, "collar", back, ax["x"])
