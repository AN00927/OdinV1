"""Mirror of the thumb's thenar module halves (cad/thumb_v1) in Fusion: designs `thenar_module_a` and `thenar_module_b`.

build123d (cad/thumb_v1/thumb_v1.py + cad/palm_layout_v0 + research/calcs/tendon_routes.py + params/) stays the source of
truth; this rebuilds the same two printed halves in Fusion with a readable timeline (Odinv1 / real_history / thumb_v1 /
<design>, a new version each run).

The source builds ONE module, make_module(tr) = module_outer() (the boss minus the flat trim, plus the two mount ears)
minus every cut of module_tools(tr), and splits it with split_halves() along palm_layout_v0.split_plane(tr): the plane
through the pivot P0 that holds the swing axis and the thumb sheath's line, normal NS. Half A (`m & upper`) is the +NS
side. The mirror does the same: the whole module, then a Split Body at the split plane and a Remove of the other half.
Both designs run the same builder and differ only in the half kept.

The STEP files (cad/thumb_v1/export/thenar_module_a.step, _b.step) are in the HAND frame (the thumb at the opposed stop).
Every feature of the module is about the swing axis, so the mirror draws it in the SWING-AXIS frame AX (the pivot P0 at
the origin, Z = the swing axis u, X = DS toward the palm face), where its sizes are plain dimensions, and its last group
moves the body into the hand frame (thumb_frame.place), as the carrier's spigot piece does. Directions off the origin
planes (the split plane, the mount screws, the stop screw, the lock pin, the trim) are construction planes through the
Z axis at a parameter angle (psi), so the whole timeline follows its parameters.

Values the source computes outside params/ (no build123d or numpy in Fusion's Python):
- tendon_routes.thumb_route() (the thumb sheath's last heading socket_dir, a search: a 5 deg grid of headings, then a
  1 deg grid round the best, each scored by an arc-straight-arc solve (csc(), Newton)), and from it NS = the split
  plane's normal (palm_layout_v0.split_plane) and idler 1's centre and wrap (idler1_geometry, idler_turn). Ported below as
  plain maths, step for step (route()), checked offline against the source (see the README), and guarded by hashes of
  every function it follows (TRT_HASHES, PL_HASHES).
- They become [CAD] parameters "computed by the mirror" (NS_PSI, the split plane's angle; IDLER1_WRAP, the tendon's
  turn over idler 1): after a change in params/ (THUMB_*, WRIST_*, SHEATH_*, COMB_*), re-run the mirror. Everything
  else (the tendon's point q on the axis, the sheath tip, idler 1's centre) is a sketch dimension from those.
The run stops if any source function or assignment it follows changes (SOURCE_HASHES, FV_HASHES, PL_HASHES, TRT_HASHES,
thumb_frame.FRAME_SOURCES) or if module_tools() gains or loses a cut.

Bought parts left out: the 683ZZ bearing, its Ø3 axle, the Ø2 peg and lock pin, the M2 join screws, the M3 stop screw and
its nut, the M3 mount screws, the ball plunger, the Hall sensor.

Run inside Fusion with the loader in study/real_history/README.md: mirror_all.run(["thumb_v1/thenar_module_a"]).
In plain Python (python -I study/real_history/thumb_v1/thumb_module.py) it prints the ported route's numbers.
"""

import math
import os
import sys

if __name__ == "__main__":                       # plain Python: make the package imports work
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import _mirror as M  # noqa: E402
from thumb_v1 import thumb_frame as TF  # noqa: E402
from thumb_v1.thumb_frame import vadd, vcross, vdot, vunit  # noqa: E402

try:
    import adsk.core
    import adsk.fusion

    import _common as C
    from _common import Sketch, group, mm, param
    from _mirror import cad, check_same
    from thumb_v1 import thumb_carrier as TC
except ImportError:                    # plain Python: only the route maths (route(), module_values()) work
    adsk = C = TC = None

FOLDER = "thumb_v1"
DESIGNS = ("thenar_module_a", "thenar_module_b")
TV = "thumb_v1.py"
FV = "finger_v2.py"
TV_SRC = M.cad_path("thumb_v1", TV)
FV_SRC = M.cad_path("finger_v2", FV)
PL_SRC = M.cad_path("palm_layout_v0", "palm_layout_v0.py")
TRT_SRC = M.REPO + r"\research\calcs\tendon_routes.py"
P = M.P
SQ2 = math.sqrt(2.0)

# module_tools(), in its order. f-string keys count as stem + 0, 1, ... (_mirror.tool_keys)
TOOL_KEYS = ("socket", "collar_groove", "arc_groove", "stop_screw", "stop_screw_u", "nut_spot", "lock_pin", "hall_pocket",
             "hall_leads", "hall_wire", "hall_wire_b", "plunger", "idler_pocket", "idler_roof_0", "idler_roof_1", "axle",
             "tendon_bore", "free_tendon", "join_screw_0", "join_screw_1", "join_peg_0", "mount_0", "mount_1")
FSTRING_COUNTS = {"idler_roof_": 2, "join_screw_": 2, "join_peg_": 1, "mount_": 2}

# Short hashes (_mirror.source_hash) of the code this mirror follows. If one changes the run stops: check the mirror against
# the new code, then store the new hash (python -I study/real_history/thumb_v1/thumb_module.py --hashes prints them).
SOURCE_HASHES = {
    # build functions
    "module_outer": "2412c161367d", "trim_plane": "0e63dad1371a", "trim_cut": "e46449bfec0c", "ear": "76f747940d2b",
    "mount_frame": "bcb93778f118", "mount_hole": "66a166161fdc", "stop_screw_axis": "3f9d3b5e978f",
    "module_tools": "7b68bb3e7475", "make_module": "e0c615c72168", "split_halves": "3d83fcf8e23b", "ax_cyl": "537304af860f",
    "ax_revolve": "0c4af8d9e789", "ann_sector": "65e3b79e521a", "rod_up": "5ccbf106b304", "rod": "c76379b34708",
    "lp": "ca10819db66f", "ld": "8d58dfea052c", "deg_at": "fbf0ed425743", "V": "da5c8bd6eab8", "Thumb.__init__": "e0841547e322",
    # assignments with formulas or computed values
    "U": "1223b3c71457", "P0": "f15122868857", "AX": "3f586c40264b", "NS": "cdb4032c098a", "_ns_ax": "ed76a04473cf",
    "TRIM": "96fc5ac59f53", "STOP_SCREW_D": "acb9171adc4f", "NUT_SPOT_R": "f1bb3c787598", "LOCK_PIN_D": "34b07599f7f6",
    "LOCK_PIN_PSI": "dfb4c7139b41", "LOCK_PIN_T": "6e46bc6569ab", "HALL": "e3ff56853561", "HALL_POCKET": "fb1589b72f71",
    "HALL_R0": "1da74283f7a9", "WIRE_W": "ff40710fbce4", "PLUNGER_HOLE_D": "b84ed150fd33", "IDLER_AXLE": "99b5cb68fe82",
    "JOIN_SCREWS": "318c5212fa07", "JOIN_PILOT": "affa9a861be0", "JOIN_SEAT": "cf7e8b835282", "JOIN_PEGS": "658c640420e0",
    "MOUNT_SCREWS": "a074ba70b34a", "EAR": "3811a7b4725c", "MOUNT_PSI": "8ef4eda01936", "SOCKET_R": "1834ca5b069a",
    "T_FACE": "5412d52b8ed2", "BOSS_R": "d04cef5ea0e9", "T_SPIGOT": "f0f2a42a5c5c", "COLLAR_R": "90c37b6c6ffe",
    "SPIGOT_R": "447e15f445aa", "T_COLLAR_END": "d081a1e72e66", "T_COLLAR_CONE": "e81d4c8d1629", "COLLAR_CYL": "268f68e84f68",
    "A_PLAY": "91cd5402a780", "COLLAR_A": "a66a261b262b", "COLLAR_GROOVE_A": "87e7ea1b0d10", "GROOVE_GAP": "69c0f12a1271",
    "NOTCH_OFF": "19ef79451f9e", "PLUNGER_PSI": "bca392996d6f", "PLUNGER_R": "0ee631f2ff1b", "HALL_PSI": "a8b6ea6b56ba",
    "SWING": "cd83de3c875d", "GROOVE_R": "30ad683b8971", "T_GROOVE": "1a06b50c2232", "STOP_SCREW_R": "457321a9d8e8",
    "STOP_SCREW_PSI": "9805f07f0642", "STOP_SCREW_T": "bc164a6c8c29", "STOP_SCREW_TIP": "ff2f0567222e", "TAB_W": "5ea9a1b2e876",
    "TAB_LEAD": "56fcd305c098", "TAB_A0": "091169ebca22", "TAB_A1": "7fdb9024c61a", "LAT_STOP_A": "b8c08c342b83",
    "GROOVE_A": "3b83ab7e5882", "HUB_R": "b61eabb2e263", "PEG_D": "5fa1ac55d366",
}
FV_HASHES = {"rod": "7315870d21ed", "_td_edges": "cb4631943f72", "TD_CAP": "3f54997eabc6"}          # finger_v2.py
PL_HASHES = {"split_plane": "5894f1225b7a", "idler1_geometry": "985a10d5f4b1", "U": "abec7a7b2776", "P0": "df810268f89b"}
TRT_HASHES = {"thumb_route": "858b6bcc014f", "csc": "0219aeb3d248", "_arc_chord": "8d9235f766a3", "_dir": "24b3c1f5a677",
              "wrist_dir": "f925b9ecd9fa", "thumb_axis": "3521f00d1138", "axis_point": "ae97d4549462",
              "idler_turn": "4c95325736b1", "unit": "2eff46ae4689", "angle": "1d6a92656de3"}     # research/calcs/tendon_routes.py


def hash_list():
    out = {(TV_SRC, n): h for n, h in SOURCE_HASHES.items()}
    out.update({(FV_SRC, n): h for n, h in FV_HASHES.items()})
    out.update({(PL_SRC, n): h for n, h in PL_HASHES.items()})
    out.update({(TRT_SRC, n): h for n, h in TRT_HASHES.items()})
    return out


# ================================================================== plain maths (no Fusion): the thumb sheath's route
def _unit(v):
    """tendon_routes.unit()."""
    n = math.sqrt(vdot(v, v))
    return tuple(c / n for c in v)


def _angle(a, b):
    """tendon_routes.angle() (deg)."""
    return math.degrees(math.acos(max(-1.0, min(1.0, vdot(_unit(a), _unit(b))))))


def _norm(v):
    return math.sqrt(vdot(v, v))


def _scale(v, k):
    return tuple(k * c for c in v)


def _arc_chord(a, b, R):
    """tendon_routes._arc_chord(): arc of radius R turning heading a into heading b: (chord, turn rad, normal)."""
    cth = max(-1.0, min(1.0, vdot(a, b)))
    th = math.acos(cth)
    if th < 1e-9:
        return (0.0, 0.0, 0.0), 0.0, None
    m = _unit(vadd(b, a, -cth))
    return vadd(_scale(a, R * math.sin(th)), m, R * (1 - math.cos(th))), th, m


def _dir(az, el):
    return (math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el))


def _solve3(J, f):
    """x with J x = f (3 x 3, Gaussian elimination with partial pivoting, as LAPACK's dgesv does)."""
    A = [list(J[i]) + [f[i]] for i in range(3)]
    for k in range(3):
        p = max(range(k, 3), key=lambda i: abs(A[i][k]))
        if abs(A[p][k]) < 1e-300:
            raise ZeroDivisionError("singular")
        A[k], A[p] = A[p], A[k]
        for i in range(k + 1, 3):
            m = A[i][k] / A[k][k]
            for j in range(k, 4):
                A[i][j] -= m * A[k][j]
    x = [0.0, 0.0, 0.0]
    for i in (2, 1, 0):
        x[i] = (A[i][3] - sum(A[i][j] * x[j] for j in range(i + 1, 3))) / A[i][i]
    return x


def _csc(p0, d0, p3, d3, R, iters=60):
    """tendon_routes.csc(): arc - straight - arc from p0 (heading d0) to p3 (heading d3), both arcs radius R, solved by
    Newton on the straight part's heading and length. Only what thumb_route() uses: the total bend (deg), or None."""
    d0, d3 = _unit(d0), _unit(d3)
    s0 = _unit(vadd(p3, p0, -1.0))
    x = [math.atan2(s0[0], s0[1]), math.asin(s0[2]), _norm(vadd(p3, p0, -1.0))]

    def F(x):
        s = _dir(x[0], x[1])
        return vadd(vadd(vadd(vadd(p0, _arc_chord(d0, s, R)[0]), s, x[2]), _arc_chord(s, d3, R)[0]), p3, -1.0)

    for _ in range(iters):
        f = F(x)
        if _norm(f) < 1e-7:
            break
        J = [[0.0] * 3 for _ in range(3)]
        for k in range(3):
            hp, hm = list(x), list(x)
            hp[k] += 1e-6
            hm[k] -= 1e-6
            col = vadd(F(hp), F(hm), -1.0)
            for i in range(3):
                J[i][k] = col[i] / 2e-6
        try:
            dx = _solve3(J, f)
        except ZeroDivisionError:
            return None
        x = [x[i] - dx[i] for i in range(3)]
    if _norm(F(x)) > 1e-5 or x[2] < 0:
        return None
    s = _dir(x[0], x[1])
    t1 = _arc_chord(d0, s, R)[1]
    t2 = _arc_chord(s, d3, R)[1]
    return math.degrees(t1 + t2)


def route():
    """tendon_routes.thumb_route() with its defaults, the parts the module uses, as plain maths (same steps, same order):
    socket_dir (the sheath's last heading, unit), tip (the sheath tip), q (where the free tendon meets the swing axis),
    idler1_wrap (deg) and idler1_centre, all in the hand frame."""
    tf = P.thumb_frame("opposed")
    p0, u = tuple(tf["P0"]), _unit(tf["u"])
    t_q = P.THUMB_IDLER1_T
    q = vadd(p0, u, t_q)
    wx, wz = P.WRIST_TENDON_XZ["thumb"]
    w = (wx, 0.0, wz)
    cx, cz = P.COMB_TENDON_XZ["thumb"]
    d0 = _unit((wx - cx, -P.WRIST_BAY_END, wz - cz))                   # wrist_dir("thumb")
    a = vadd(w, d0, P.SHEATH_LEAD)

    def heading(az, el):
        az, el = math.radians(az), math.radians(el)
        return (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))

    def search(dirs):
        best = None
        for v in dirs:
            v = _unit(v)
            tip = vadd(q, v, -P.THUMB_FREE_TO_IDLER)
            end = vadd(tip, v, -(P.THUMB_SOCKET_DEPTH + P.SHEATH_LEAD))
            if vdot(vadd(end, a, -1.0), v) <= 0:
                continue
            bend = _csc(a, d0, end, v, P.SHEATH_BEND_R_MIN)
            if bend is None:
                continue
            key = bend + 0.1 * _angle(v, u)
            if best is None or key < best[0]:
                best = (key, v, tip)
        return best

    grid = [(az, el) for az in range(-70, 1, 5) for el in range(-20, 41, 5)]
    best = search([heading(az, el) for az, el in grid])
    v0 = best[1]
    az0, el0 = math.degrees(math.atan2(v0[0], v0[1])), math.degrees(math.asin(v0[2]))
    best = search([heading(az0 + i, el0 + j) for i in range(-5, 6) for j in range(-5, 6)])
    _, v, tip = best
    # idler_turn(v, u, D / 2 + TENDON_D / 2)
    r = P.BEARING_683["D"] / 2 + P.TENDON_D / 2
    th = math.radians(_angle(v, u))
    bis = _unit(vadd(_unit(u), _unit(v), -1.0))
    off = _scale(bis, r / math.cos(th / 2))
    return dict(socket_dir=v, tip=tip, q=q, idler1_wrap=math.degrees(th), idler1_centre=vadd(q, off))


def module_values(tr=None):
    """The route's numbers the module uses, in the swing-axis frame AX (mm, deg): NS (palm_layout_v0.split_plane's
    normal = idler1_geometry's axle = unit(socket_dir x u)) and its angle NS_PSI, idler 1's wrap and centre (W, t in the
    split plane: W = NS x u), the sheath tip and q."""
    tr = tr or route()
    u = _unit(P.thumb_frame("opposed")["u"])
    ax = TF.ax_frame()
    ns = _unit(vcross(tr["socket_dir"], u))

    def dr(v):
        return tuple(vdot(v, ax[a]) for a in "xyz")

    def pt(p):
        return dr(vadd(p, ax["O"], -1.0))
    nsl = dr(ns)
    W = vcross(nsl, (0.0, 0.0, 1.0))
    c, tip, q = pt(tr["idler1_centre"]), pt(tr["tip"]), pt(tr["q"])
    return dict(tr=tr, ns=ns, ns_ax=nsl, ns_psi=math.degrees(math.atan2(nsl[1], nsl[0])), W=W, wrap=tr["idler1_wrap"],
                c=c, c_w=vdot(c, W), c_t=c[2], c_ns=vdot(c, nsl), tip=tip, q=q, sock=dr(tr["socket_dir"]))


# ================================================================== Fusion
VOL_LOG = []           # (source tool key, Fusion volume after that step): scratch builds compare it with the source's


def sources():
    """Read finger_v2.py's and thumb_v1.py's constants; stop if the code this mirror follows changed."""
    M.load([(FV, FV_SRC, {}, False), (TV, TV_SRC, {"F": FV}, True)])
    M.check_keys(TV_SRC, "module_tools", TOOL_KEYS, fstring_counts=FSTRING_COUNTS)
    M.check_sources(hash_list())
    TF.check_frame_source()
    if set(P.THENAR_MOUNT_SCREWS) != {"a", "b"} or P.THENAR_MOUNT_SCREW[0] != "M3":
        raise ValueError("params THENAR_MOUNT_SCREWS / THENAR_MOUNT_SCREW changed shape: update this mirror")


def _src():
    return M.SRC[TV]


def _inline(name, value, why, unit="mm"):
    return TC._inline(name, value, why, unit)


def _computed(name, value, why, unit="mm"):
    return TC._computed(name, value, why, unit)


def _agree(what, got, want, tol=1e-6):
    return TC._agree(what, got, want, tol)


def _deg(expr):
    return math.degrees(C.ev(expr, "deg"))


def _rad(psi_deg):
    a = math.radians(psi_deg)
    return (math.cos(a), math.sin(a), 0.0)


def _log(key, body):
    acc = adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy
    VOL_LOG.append((key, body.getPhysicalProperties(acc).volume * 1000.0))


# ------------------------------------------------------------------ planes and sketch references about the swing axis
def axial_plane(angle_expr, psi_deg, name):
    """Construction plane through the swing axis (Z) holding the radial direction at psi (deg): the XZ plane turned about
    Z by angle_expr (a parameter expression; its sign is picked so the plane holds that direction)."""
    rt = C.root()
    want = _rad(psi_deg)
    for expr in (angle_expr, C.negate(angle_expr)):
        pi = rt.constructionPlanes.createInput()
        pi.setByAngle(rt.zConstructionAxis, C.VI(expr), rt.xZConstructionPlane)
        pl = rt.constructionPlanes.add(pi)
        n = pl.geometry.normal
        if abs(vdot((n.x, n.y, n.z), want)) < 1e-9 and abs(n.z) < 1e-9:
            pl.name = name
            return pl
        pl.deleteMe()
    raise RuntimeError(f"plane {name!r}: no angle about Z holds psi {psi_deg}")


def _normal(pl):
    n = pl.geometry.normal
    return (n.x, n.y, n.z)


def offset_toward(base, dist_expr, toward, name):
    """Plane offset from `base` by dist_expr (signed) toward the model direction `toward`."""
    sign = vdot(_normal(base), toward)
    return C.offset_plane(base, dist_expr if sign > 0 else C.negate(dist_expr), name)


def _ex(profs, start_expr, dist_expr, op, name, toward, bodies=None):
    """Extrude that starts start_expr (signed) toward `toward` from the sketch plane and runs dist_expr on that way."""
    n = C.sketch_normal(profs.item(0).parentSketch)
    agree = vdot((n.x, n.y, n.z), toward) > 0
    return C.extrude_from(profs, start_expr if agree else C.negate(start_expr), dist_expr, op, name, toward, bodies=bodies)


def _mpos(s, pt):
    g = s.sk.sketchToModelSpace(pt.geometry)
    return (g.x * 10.0, g.y * 10.0, g.z * 10.0)


def _refs(s, horiz):
    """(O, Zr, base, o): the origin and the swing axis projected into sketch s (on a plane through or parallel to the
    axis), and a construction line from O square to the axis along the in-plane direction `horiz` (REF_L long); o = O's
    model position (mm)."""
    rt = C.root()
    O = s.ref(rt.originConstructionPoint)
    Zr = s.ref(rt.zConstructionAxis)
    o = _mpos(s, O)
    B = s.point(vadd(o, horiz, mm("REF_L")))
    base = s.line3d(O, B)
    base.isConstruction = True
    s.perpendicular(base, Zr)
    s.length(base, "REF_L")
    return O, Zr, base, o


_ANG_FORMS = ("{e}", "180 deg - ({e})", "({e}) - 180 deg", "360 deg - ({e})", "({e}) - 360 deg", "-({e})", "({e}) + 180 deg",
              "-({e}) - 180 deg")


def _ang(s, l1, l2, expr, text_xyz):
    """Angle dimension between two lines = expr in whichever form the drawing measures (an angular dimension is
    unsigned and lies between 0 and 180 deg; the drawing gives the side)."""
    d = s.dm.addAngularDimension(l1, l2, s.p3(text_xyz))
    cur = d.parameter.value
    for f in _ANG_FORMS:
        e = f.format(e=expr)
        if abs(C.ev(e, "deg") - cur) < C.TOL:
            d.parameter.expression = e
            return d
    raise ValueError(f"{s.name}: angle '{expr}' = {_deg(expr):.4f} deg but the drawing measures {math.degrees(cur):.4f}")


def _seg_dist(p, a, b):
    ab = vadd(b, a, -1.0)
    t = max(0.0, min(1.0, vdot(vadd(p, a, -1.0), ab) / vdot(ab, ab)))
    return math.dist(p, vadd(a, ab, t))


def _in_poly(q, poly, tol=1e-3):
    """2D point in polygon (or within tol of its edges)."""
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if _seg_dist((q[0], q[1], 0.0), (a[0], a[1], 0.0), (b[0], b[1], 0.0)) <= tol:
            return True
    inside = False
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > q[1]) != (y2 > q[1]) and q[0] < x1 + (q[1] - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def _rect_on(s, M_, dir_line, e_w, e_h, w_expr, h_expr):
    """Rectangle whose near edge has its midpoint at sketch point M_ and runs parallel to dir_line (direction e_w,
    model), w_expr wide, h_expr high away from it along e_h."""
    m = _mpos(s, M_)
    w, h = mm(w_expr), mm(h_expr)
    A = vadd(m, e_w, -w / 2)
    B = vadd(m, e_w, w / 2)
    pa, pb, pc, pd = (s.point(x) for x in (A, B, vadd(B, e_h, h), vadd(A, e_h, h)))
    near, side1, far, side2 = TC._lines(s, [pa, pb, pc, pd])
    s.gc.addMidPoint(M_, near)
    s.parallel(near, dir_line)
    s.length(near, w_expr)
    s.perpendicular(side1, near)
    s.perpendicular(side2, near)
    s.parallel(far, near)
    s.offset(far, M_, h_expr)


def _radial_rect(s, O, rline, er, et, r0_expr, r1_expr, w_expr):
    """Rectangle in a sketch square to Z: radial from r0 to r1 along the construction line rline (direction er from O),
    w wide, symmetric about rline. Returns its outline (model mm, 4 corners)."""
    r0 = mm(r0_expr)
    o = _mpos(s, O)
    M_ = s.point(vadd(o, er, r0))
    s.coincident(M_, rline)
    s.dist(O, M_, None, r0_expr)
    m = _mpos(s, M_)
    w, h = mm(w_expr), mm(f"({r1_expr}) - ({r0_expr})")
    A, B = vadd(m, et, -w / 2), vadd(m, et, w / 2)
    Cc, D = vadd(B, er, h), vadd(A, er, h)
    pa, pb, pc, pd = (s.point(x) for x in (A, B, Cc, D))
    near, side1, far, side2 = TC._lines(s, [pa, pb, pc, pd])
    s.gc.addMidPoint(M_, near)
    s.perpendicular(near, rline)
    s.length(near, w_expr)
    s.perpendicular(side1, near)
    s.perpendicular(side2, near)
    s.parallel(far, near)
    s.offset(far, M_, f"({r1_expr}) - ({r0_expr})")
    return [A, B, Cc, D]


def _polar_line(s, O, X, psi_expr, psi_deg, text_r=3.0):
    """Construction line from O at angle psi from the X axis line X, REF_L long."""
    o = _mpos(s, O)
    p = s.point(vadd(o, _rad(psi_deg), mm("REF_L")))
    ln = s.line3d(O, p)
    ln.isConstruction = True
    s.length(ln, "REF_L")
    _ang(s, ln, X, psi_expr, vadd(o, _rad(psi_deg / 2), text_r))
    return ln


def _local_xy(origin, e1, e2):
    def f(p):
        d = vadd(p, origin, -1.0)
        return vdot(d, e1), vdot(d, e2)
    return f


def _check_revolve_cut(body, a0, a1, r, t, what):
    """A revolve cut from a0 to a1 (deg, about Z): a point in the middle of the arc is cut away, points just outside it
    and opposite it are not."""
    inside = adsk.fusion.PointContainment.PointInsidePointContainment

    def has(a):
        p = adsk.core.Point3D.create(r * math.cos(math.radians(a)) / 10, r * math.sin(math.radians(a)) / 10, t / 10)
        return body.pointContainment(p) == inside
    if has((a0 + a1) / 2) or not has(a0 - 3) or not has(a1 + 3) or not has((a0 + a1) / 2 + 180):
        raise RuntimeError(f"{what}: the revolve does not cut {a0:.2f} .. {a1:.2f} deg; swap its two angles")


def _sector(s, X, r0_name, r1_name, a0_name, a1_name):
    """ann_sector() in a sketch square to Z: two arcs about the origin and two radial lines, the first at a0 from the X
    axis, the second (a1 - a0) from the first (so a1 may be past 180 deg)."""
    r0, r1, a0, a1 = mm(r0_name), mm(r1_name), _deg(a0_name), _deg(a1_name)

    def at(r, a):
        return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0.0)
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
    _ang(s, la, X, a0_name, at(r0 / 2, a0 / 2))
    _ang(s, lb, la, f"{a1_name} - {a0_name}", at(r0 * 0.7, am))


# ------------------------------------------------------------------ parameters
def _parameters(mv):
    S = _src()
    for n in ("THUMB_BOSS_R", "THUMB_BOSS_BACK_T", "THUMB_BOSS_FACE_T", "THUMB_SPIGOT_D", "THUMB_SPIGOT_CLEAR",
              "THUMB_SPIGOT_BACK_T", "THUMB_COLLAR_R", "THUMB_COLLAR_CYL", "THUMB_COLLAR_PLAY", "THUMB_HUB_GAP", "THUMB_HUB_R",
              "THUMB_PLUNGER_R", "THUMB_IDLER1_T", "THUMB_FREE_TO_IDLER", "TENDON_D", "MIN_WALL", "PIN_SMALL_D"):
        param(n)
    for n in ("THUMB_PLUNGER_PSI", "THUMB_DETENT_SWING", "THUMB_HALL_PSI", "THENAR_MOUNT_PSI"):
        param(n, unit="deg")
    param("THUMB_MODULE_TRIM", key=0, as_name="TRIM_PSI", unit="deg")
    param("THUMB_MODULE_TRIM", key=1, as_name="TRIM_BETA", unit="deg")
    param("THUMB_MODULE_TRIM", key=2, as_name="TRIM_D")
    param("THUMB_LOCK_PIN", key=0, as_name="LOCK_PIN_D")
    param("THUMB_HALL", key="w", as_name="HALL_W")
    param("THUMB_HALL", key="h", as_name="HALL_H")
    param("THUMB_HALL", key="t", as_name="HALL_T")
    param("THUMB_PLUNGER", key="tap_drill", as_name="PLUNGER_TAP_D")
    param("THUMB_IDLER_AXLE", key=0, as_name="IDLER_AXLE_B")
    param("THUMB_IDLER_AXLE", key=1, as_name="IDLER_AXLE_A")
    param("BEARING_683", key="d", as_name="BEARING_BORE")
    param("BEARING_683", key="D", as_name="BEARING_OD")
    param("BEARING_683", key="B", as_name="BEARING_W")
    param("SCREW_PILOT", key="M3", as_name="M3_PILOT_D")
    param("SCREW_PILOT", key="M2", as_name="M2_PILOT_D")
    param("SCREW_CLEAR", key="M2", as_name="M2_CLEAR_D")
    param("SCREW_CLEAR", key="M3", as_name="M3_CLEAR_D")
    param("CSK_HEAD_D", key="M2", as_name="M2_CSK_HEAD_D")
    for k in ("a", "b"):
        K = k.upper()
        param("THENAR_MOUNT_SCREWS", key=(k, 0), as_name=f"MOUNT_{K}_S")
        param("THENAR_MOUNT_SCREWS", key=(k, 1), as_name=f"MOUNT_{K}_T")
        param("THENAR_MOUNT_SCREWS", key=(k, 2), as_name=f"MOUNT_{K}_B")
        param("THENAR_EAR", key=("web", k, 0), as_name=f"EAR_{K}_WEB_T0")
        param("THENAR_EAR", key=("web", k, 1), as_name=f"EAR_{K}_WEB_T1")
    param("THENAR_EAR", key="r", as_name="EAR_R")
    param("THENAR_EAR", key="t", as_name="EAR_T")
    param("THENAR_EAR", key="gap", as_name="EAR_GAP")
    check_same("THUMB_BOSS_R", (TV, "BOSS_R"))
    check_same("THUMB_BOSS_BACK_T", (TV, "T_BACK"))
    check_same("THUMB_BOSS_FACE_T", (TV, "T_FACE"))
    check_same("THUMB_SPIGOT_BACK_T", (TV, "T_SPIGOT"))
    check_same("LOCK_PIN_D", (TV, "LOCK_PIN_D"))
    check_same("M3_PILOT_D", (TV, "STOP_SCREW_D"))
    check_same("PLUNGER_TAP_D", (TV, "PLUNGER_HOLE_D"))
    check_same("IDLER_AXLE_B", (TV, "IDLER_AXLE", 0))
    check_same("IDLER_AXLE_A", (TV, "IDLER_AXLE", 1))
    check_same("PIN_SMALL_D", (TV, "PEG_D"))
    check_same("THUMB_PLUNGER_PSI", (TV, "PLUNGER_PSI"), unit="deg")
    check_same("THUMB_PLUNGER_R", (TV, "PLUNGER_R"))
    check_same("THUMB_HALL_PSI", (TV, "HALL_PSI"), unit="deg")
    check_same("THUMB_DETENT_SWING", (TV, "SWING"), unit="deg")
    check_same("THUMB_HUB_R", (TV, "HUB_R"))
    C.local("REF_L", "10 mm", "length of the construction lines that give a sketch its directions (any length)", tag="CAD")
    # computed by the mirror: the split plane's angle and idler 1's wrap (tendon_routes.thumb_route(), ported)
    _computed("NS_PSI", mv["ns_psi"], "angle (psi, AX frame) of NS, the split plane's normal = idler 1's axle: "
              "unit(socket_dir x u) from tendon_routes.thumb_route()", unit="deg")
    _computed("IDLER1_WRAP", mv["wrap"], "the tendon's turn over idler 1, from the sheath's line onto the swing axis "
              "(tendon_routes.thumb_route()['idler1_wrap'])", unit="deg")
    # the trim and the ears
    _inline("TRIM_BOX_W", 200.0, "trim_cut(): Box(200, 200, 100): the half-space beyond the trim plane, 200 wide")
    _inline("TRIM_BOX_T", 100.0, "trim_cut(): ... 100 deep")
    _inline("EAR_H", 80.0, "ear(): the ear's prism is H = 80 long along NS, centred on the split plane (one half is kept)")
    _inline("EAR_SLAB_W", 200.0, "ear(): the slab between two planes square to the screw is a Box(200, 200, t)")
    # socket, collar groove
    cad("SOCKET_R", (TV, "SOCKET_R"), "the spigot's socket", "THUMB_SPIGOT_D / 2 + THUMB_SPIGOT_CLEAR / 2")
    _inline("SOCKET_RUN_BACK", 0.5, "module_tools(): the socket starts 0.5 behind the spigot's back end")
    _inline("FACE_RUN", 0.01, "module_tools(): cuts open to the face run 0.01 past it")
    cad("T_COLLAR_CONE", (TV, "T_COLLAR_CONE"), "the collar's cone starts here", "THUMB_SPIGOT_BACK_T + THUMB_COLLAR_CYL")
    cad("T_COLLAR_END", (TV, "T_COLLAR_END"), "... and meets the spigot here",
        "T_COLLAR_CONE + (THUMB_COLLAR_R - THUMB_SPIGOT_D / 2)")
    cad("A_PLAY", (TV, "A_PLAY"), "the collar moves out this far before its cone seats", "THUMB_COLLAR_PLAY - THUMB_HUB_GAP")
    _inline("CG_RG_EXTRA", 0.2, "module_tools(): the collar groove's radius rg = COLLAR_R + 0.2")
    _inline("CG_IN", 0.01, "module_tools(): the groove's section starts at SOCKET_R - 0.01 (inside the socket)")
    _inline("CG_BACK", 0.15, "module_tools(): ... and 0.15 behind the collar's back face")
    C.local("CG_RG", "THUMB_COLLAR_R + CG_RG_EXTRA", "thumb_v1.py module_tools(): rg, the collar groove's radius", tag="CAD")
    C.local("CG_A0", "T_COLLAR_END + A_PLAY", "thumb_v1.py module_tools(): a0, where the groove's seat cone reaches the "
            "spigot's radius", tag="CAD")
    cad("NOTCH_OFF0", (TV, "NOTCH_OFF", 0), "notch centre this far beyond the opposed stop's plunger position", unit="deg")
    cad("NOTCH_OFF1", (TV, "NOTCH_OFF", 1), "... and beyond the lateral stop's", unit="deg")
    C.local("COLLAR_MARGIN", "14 deg", "thumb_v1.py COLLAR_A: the partial collar runs 14 deg past each notch", unit="deg",
            tag="CAD")
    cad("COLLAR_A0", (TV, "COLLAR_A", 0), "the carrier's partial collar starts here",
        "THUMB_PLUNGER_PSI - THUMB_DETENT_SWING - NOTCH_OFF1 - COLLAR_MARGIN", unit="deg")
    cad("COLLAR_A1", (TV, "COLLAR_A", 1), "... and ends here", "THUMB_PLUNGER_PSI + NOTCH_OFF0 + COLLAR_MARGIN", unit="deg")
    cad("GROOVE_GAP", (TV, "GROOVE_GAP"), "the collar groove runs this far past the collar's travel", unit="deg")
    C.local("CG_A_EXTRA", "2 deg", "thumb_v1.py COLLAR_GROOVE_A: COLLAR_A[0] - 2.0 - GROOVE_GAP", unit="deg", tag="CAD")
    cad("COLLAR_GROOVE_A0", (TV, "COLLAR_GROOVE_A", 0), "the collar groove starts here (psi)",
        "COLLAR_A0 - CG_A_EXTRA - GROOVE_GAP", unit="deg")
    cad("COLLAR_GROOVE_A1", (TV, "COLLAR_GROOVE_A", 1), "... and ends here", "COLLAR_A1 + THUMB_DETENT_SWING + GROOVE_GAP",
        unit="deg")
    # arc groove and the stop screw
    cad("GROOVE_R0", (TV, "GROOVE_R", 0), "the arc groove (the stop tab runs in it): inner radius")
    cad("GROOVE_R1", (TV, "GROOVE_R", 1), "... outer radius")
    _inline("GROOVE_DEPTH", 2.6, "thumb_v1.py T_GROOVE = T_FACE - 2.6")
    cad("T_GROOVE", (TV, "T_GROOVE"), "the arc groove's floor", "THUMB_BOSS_FACE_T - GROOVE_DEPTH")
    cad("STOP_SCREW_R", (TV, "STOP_SCREW_R"), "the opposed stop's M3 set screw is tangent to this radius")
    cad("STOP_SCREW_PSI", (TV, "STOP_SCREW_PSI"), "... at this angle: the groove's opposed end", unit="deg")
    _inline("STOP_SCREW_BELOW", 1.55, "thumb_v1.py STOP_SCREW_T = T_FACE - 1.55")
    cad("STOP_SCREW_T", (TV, "STOP_SCREW_T"), "the stop screw's axis (t)", "THUMB_BOSS_FACE_T - STOP_SCREW_BELOW")
    cad("STOP_SCREW_TIP", (TV, "STOP_SCREW_TIP"), "the screw tip's nominal protrusion past the groove end")
    cad("TAB_W", (TV, "TAB_W"), "the stop tab's width along the arc at STOP_SCREW_R")
    cad("TAB_LEAD", (TV, "TAB_LEAD"), "the screw tip's rim reaches the tab this much before its centre", unit="deg")
    cad("TAB_A0", (TV, "TAB_A0"), "the stop tab's opposed-side face (deg_at(mm) = mm / STOP_SCREW_R in radians)",
        "STOP_SCREW_PSI + STOP_SCREW_TIP / STOP_SCREW_R * 1 rad + TAB_LEAD", unit="deg")
    cad("TAB_A1", (TV, "TAB_A1"), "the stop tab's other face", "TAB_A0 + TAB_W / STOP_SCREW_R * 1 rad", unit="deg")
    cad("LAT_STOP_A", (TV, "LAT_STOP_A"), "the printed lateral stop face: the groove's other end",
        "TAB_A1 + THUMB_DETENT_SWING", unit="deg")
    C.local("STOP_L", "sqrt(THUMB_BOSS_R * THUMB_BOSS_R - STOP_SCREW_R * STOP_SCREW_R)", "thumb_v1.py stop_screw_axis(): L, "
            "the screw's length from the groove end to the boss surface", tag="CAD")
    _agree("STOP_L", mm("STOP_L"), math.sqrt(S["BOSS_R"] ** 2 - S["STOP_SCREW_R"] ** 2))
    _inline("STOP_RUN_BACK", 0.9, "module_tools(): the stop screw's hole starts 0.9 before the groove end")
    _inline("STOP_RUN_OUT", 2.0, "module_tools(): ... and runs 2.0 past the boss surface")
    _inline("STOP_U_ABOVE", 1.0, "module_tools(): the U above the screw runs 1.0 past the face")
    _inline("STOP_U_RUN", 1.2, "module_tools(): ... and is L + 1.2 long")
    cad("NUT_SPOT_R", (TV, "NUT_SPOT_R"), "flat spot face for the M3 lock nut")
    _inline("NUT_SPOT_SET", 0.6, "module_tools(): the spot face starts 0.6 inside the boss surface")
    _inline("NUT_SPOT_L", 10.0, "module_tools(): ... and is 10 long")
    # lock pin
    _inline("LOCK_PIN_GAP", 0.3, "thumb_v1.py LOCK_PIN_PSI = TAB_A1 + deg_at(LOCK_PIN_D / 2 + 0.3)")
    cad("LOCK_PIN_PSI", (TV, "LOCK_PIN_PSI"), "the lock pin, right behind the stop tab at the opposed stop",
        "TAB_A1 + (LOCK_PIN_D / 2 + LOCK_PIN_GAP) / STOP_SCREW_R * 1 rad", unit="deg")
    _inline("LOCK_PIN_BELOW", 1.1, "thumb_v1.py LOCK_PIN_T = T_FACE - 1.1")
    cad("LOCK_PIN_T", (TV, "LOCK_PIN_T"), "the lock pin's axis (t)", "THUMB_BOSS_FACE_T - LOCK_PIN_BELOW")
    _inline("LOCK_PIN_CLEAR", 0.05, "module_tools(): the lock pin's hole is LOCK_PIN_D / 2 + 0.05 in radius")
    _inline("LOCK_PIN_IN", 0.1, "module_tools(): ... from GROOVE_R[0] + 0.1")
    _inline("LOCK_PIN_OUT", 1.0, "module_tools(): ... to BOSS_R + 1")
    _inline("LOCK_SLOT_IN", 0.3, "module_tools(): the slot above the pin starts at HUB_R + 0.3")
    _inline("LOCK_SLOT_W", 1.4, "module_tools(): ... Box(BOSS_R, 1.4, 4.0): 1.4 wide")
    _inline("LOCK_SLOT_H", 4.0, "module_tools(): ... 4.0 high (from the pin's axis toward the face)")
    # Hall sensor
    _inline("HALL_POCKET_CLEAR", 0.2, "thumb_v1.py HALL_POCKET: the body's width and height + 0.2")
    _inline("HALL_POCKET_DEEP", 0.15, "thumb_v1.py HALL_POCKET: the body's thickness + 0.15")
    cad("HALL_TW", (TV, "HALL_POCKET", 0), "Hall pocket: tangential width", "HALL_W + HALL_POCKET_CLEAR")
    cad("HALL_RW", (TV, "HALL_POCKET", 1), "Hall pocket: radial length", "HALL_H + HALL_POCKET_CLEAR")
    cad("HALL_DEP", (TV, "HALL_POCKET", 2), "Hall pocket: depth", "HALL_T + HALL_POCKET_DEEP")
    cad("HALL_R0", (TV, "HALL_R0"), "the pocket's inner edge", "SOCKET_R + MIN_WALL")
    cad("WIRE_W", (TV, "WIRE_W"), "sensor wire slot and groove width")
    _inline("WIRE_FLOOR_IN", 2.3, "thumb_v1.py WIRE_FLOOR_R = BOSS_R - 2.3")
    cad("WIRE_FLOOR_R", (TV, "WIRE_FLOOR_R"), "the wire groove's floor radius", "THUMB_BOSS_R - WIRE_FLOOR_IN")
    _inline("LEADS_BACK", 0.5, "module_tools(): the lead slot starts 0.5 inside the pocket's outer edge")
    _inline("WIRE_GROOVE_L", 5.0, "module_tools(): the radial wire groove is 5.0 long")
    _inline("HALL_SPLIT_DEPTH", 4.6, "module_tools(): t_split = T_FACE - 4.6, where the groove turns")
    C.local("HALL_T_SPLIT", "THUMB_BOSS_FACE_T - HALL_SPLIT_DEPTH", "module_tools(): t_split", tag="CAD")
    _inline("WIRE_B_RADIAL", 6.0, "module_tools(): the wire groove behind the stop screw: one edge runs 6.0 out radially")
    _inline("WIRE_B_NS", 6.0, "module_tools(): ... the other edge 6.0 along NS")
    _inline("WIRE_B_STEP", 2.0, "module_tools(): ... then 2.0 radially")
    _inline("WIRE_B_BACK", 1.0, "module_tools(): ... from T_BACK - 1.0")
    _inline("WIRE_B_CLIP", 1.0, "module_tools(): ... kept inside BOSS_R + 1.0 (off mount ear a)")
    # plunger, idler, tendon
    _inline("PLUNGER_BACK", 1.0, "module_tools(): the plunger's hole starts 1 behind the rear face")
    _inline("PLUNGER_SHORT", 0.1, "module_tools(): ... and ends 0.1 short of the collar's back face")
    _inline("IDLER_CLEAR_R", 0.4, "module_tools(): idler pocket radius = D / 2 + 0.4")
    _inline("IDLER_CLEAR_W", 0.3, "module_tools(): idler pocket half-length = B / 2 + 0.3")
    _inline("IDLER_TOP_IN", 0.05, "module_tools(): the roof cones end at d / 2 - 0.05")
    C.local("IDLER_ROOF_ANGLE", "45 deg", "module_tools(): the roof cones' height = the difference of their radii (45 deg)",
            unit="deg", tag="CAD")
    C.local("IDLER_POCKET_R", "BEARING_OD / 2 + IDLER_CLEAR_R", "module_tools(): idler pocket radius", tag="CAD")
    C.local("IDLER_HALF", "BEARING_W / 2 + IDLER_CLEAR_W", "module_tools(): idler pocket half-length", tag="CAD")
    C.local("IDLER_TOP_R", "BEARING_BORE / 2 - IDLER_TOP_IN", "module_tools(): the roof cones' small radius", tag="CAD")
    C.local("IDLER_TURN_R", "BEARING_OD / 2 + TENDON_D / 2", "tendon_routes.thumb_route(): the tendon centre's radius on "
            "idler 1 (idler_turn r)", tag="CAD")
    _inline("TENDON_BORE_R", 0.8, "module_tools(): the tendon bore along the axis and the free tendon's hole: R0.8")
    _inline("TENDON_BORE_BACK", 1.0, "module_tools(): the bore starts 1.0 behind idler 1 (THUMB_IDLER1_T - 1.0)")
    _inline("TENDON_BORE_SHORT", 0.1, "module_tools(): ... to T_SPIGOT - 0.1")
    _inline("FREE_BACK", 0.5, "module_tools(): the free tendon's hole starts 0.5 behind the sheath tip")
    _inline("FREE_FRONT", 1.0, "module_tools(): ... and runs 1.0 past q")
    # joining the halves
    js, jp = S["JOIN_SCREWS"], S["JOIN_PEGS"]
    if len(js) != 2 or js[0][0] != js[1][0] or len(jp) != 1:
        raise ValueError("thumb_v1.py JOIN_SCREWS / JOIN_PEGS changed shape (2 screws on one s, 1 peg): update this mirror")
    cad("JOIN_S", (TV, "JOIN_SCREWS", 0, 0), "both M2 join screws: offset in the split plane from the axis, along u x NS")
    cad("JOIN_T0", (TV, "JOIN_SCREWS", 0, 1), "join screw 0: t")
    cad("JOIN_T1", (TV, "JOIN_SCREWS", 1, 1), "join screw 1: t")
    cad("JOIN_PILOT", (TV, "JOIN_PILOT"), "the M2 screw's pilot depth into half A")
    cad("JOIN_SEAT", (TV, "JOIN_SEAT"), "its countersunk head seat starts this far inside half B's surface")
    cad("JOIN_PEG_S", (TV, "JOIN_PEGS", 0, 0), "the Ø2 dowel across the split: offset in the split plane along u x NS")
    cad("JOIN_PEG_T", (TV, "JOIN_PEGS", 0, 1), "... t")
    _inline("JOIN_PEG_HALF", 2.5, "module_tools(): the peg's hole runs 2.5 each side of the split")
    _inline("JOIN_HEAD_EXTRA", 0.1, "module_tools(): head seat radius = CSK_HEAD_D / 2 + 0.1")
    _inline("JOIN_HEAD_RUN", 2.0, "module_tools(): the head's hole runs 2 past half B's surface")
    C.local("JOIN_ANGLE", "45 deg", "module_tools(): the pilot's drill point and the head's countersink are 45 deg cones "
            "(Solid.make_cone(r0, r1, r1 - r0))", unit="deg", tag="CAD")
    C.local("JOIN_N_OUT", "sqrt(THUMB_BOSS_R * THUMB_BOSS_R - JOIN_S * JOIN_S)", "module_tools(): n_out, half B's surface "
            "along -NS from the screw's point in the split plane", tag="CAD")
    _agree("JOIN_N_OUT", mm("JOIN_N_OUT"), math.sqrt(S["BOSS_R"] ** 2 - js[0][0] ** 2))
    # the clearance rod (to n_out + 1) lies inside the head's hole (r_h, to n_out + 2): it adds nothing
    if not (P.SCREW_CLEAR["M2"] / 2 < P.CSK_HEAD_D["M2"] / 2 + 0.1):
        raise ValueError("the M2 clearance hole is no longer inside the head's hole: update this mirror")
    _inline("MOUNT_RUN", 1.0, "mount_hole(): the hole runs 1.0 past the ear on both sides")


# ------------------------------------------------------------------ the module
def _outer(body, mv):
    """module_outer(): the boss minus the flat trim, then the two mount ears. Returns (body, split plane, mount plane)."""
    rt = C.root()
    ns, W, Z = mv["ns_ax"], vunit(mv["W"]), (0.0, 0.0, 1.0)
    TOL = 1e-3
    with group("Flat trim beside the index tunnel: everything beyond a tilted plane goes  [module_outer: trim_cut]"):
        psi, beta, d = _deg("TRIM_PSI"), math.radians(_deg("TRIM_BETA")), mm("TRIM_D")
        e = _rad(psi)
        n = vadd(_scale(e, math.cos(beta)), Z, math.sin(beta))           # trim_plane(): the normal, AX frame
        lv = vadd(_scale(e, -math.sin(beta)), Z, math.cos(beta))
        pl = axial_plane("TRIM_PSI", psi, "Plane through the swing axis at TRIM_PSI (holds the trim plane's normal)")
        s = Sketch(pl, "SK Trim: the half-space beyond the trim line (TRIM_D from the axis, tilted TRIM_BETA)")
        O = s.ref(rt.originConstructionPoint)
        Zr = s.ref(rt.zConstructionAxis)
        hw, bt = mm("TRIM_BOX_W") / 2, mm("TRIM_BOX_T")
        F = _scale(n, d)
        A, B = vadd(F, lv, -hw), vadd(F, lv, hw)
        pF = s.point(F)
        pa, pb, pc, pd = (s.point(x) for x in (A, B, vadd(B, n, bt), vadd(A, n, bt)))
        ab, bc, cd, da = TC._lines(s, [pa, pb, pc, pd])
        of = s.line3d(O, pF)
        of.isConstruction = True
        s.gc.addMidPoint(pF, ab)
        s.perpendicular(of, ab)
        s.length(of, "TRIM_D")
        _ang(s, ab, Zr, "TRIM_BETA", vadd(F, lv, 4.0))
        s.length(ab, "TRIM_BOX_W")
        s.perpendicular(bc, ab)
        s.length(bc, "TRIM_BOX_T")
        s.perpendicular(da, ab)
        s.parallel(cd, ab)
        s.done()
        C.extrude_sym(s.profiles(), "TRIM_BOX_W", "cut", "Flat trim [trim_cut]")

    with group("Mount ears: a lug round each M3 mount screw, a prism along NS cut between two planes square to the screw, "
               "each in its own half  [module_outer: ear a, ear b]"):
        split = axial_plane("NS_PSI - 90 deg", mv["ns_psi"] - 90.0, "Split plane: through the swing axis, square to NS "
                            "[split_plane]")
        mp_psi = _deg("THENAR_MOUNT_PSI")
        dvec, sdvec = _rad(mp_psi), _rad(mp_psi - 90.0)
        mp = axial_plane("THENAR_MOUNT_PSI + 90 deg", mp_psi + 90.0, "Plane through the swing axis, square to the mount "
                         "screws")
        ears = []
        for k in ("a", "b"):
            K = k.upper()
            sk_, tk_, bk_ = P.THENAR_MOUNT_SCREWS[k]
            # the source: p = P0 + U t + sd s + d b; the lug's centres c0, c1 = p + d gap, p + d (gap + t), projected
            # onto the split plane (their t is the screw's t)
            p_ax = vadd(_scale(sdvec, sk_), dvec, bk_)
            g, et = P.THENAR_EAR["gap"], P.THENAR_EAR["t"]
            w0_src, w1_src = vdot(vadd(p_ax, dvec, g), W), vdot(vadd(p_ax, dvec, g + et), W)
            dl = "(THENAR_MOUNT_PSI - NS_PSI)"
            C.local(f"EAR_{K}_W0", f"MOUNT_{K}_S * cos{dl} - (MOUNT_{K}_B + EAR_GAP) * sin{dl}",
                    f"ear({k!r}): the lug's first centre c0 = p + d gap projected onto the split plane, along W = NS x u",
                    tag="CAD")
            C.local(f"EAR_{K}_W1", f"MOUNT_{K}_S * cos{dl} - (MOUNT_{K}_B + EAR_GAP + EAR_T) * sin{dl}",
                    f"ear({k!r}): its second centre c1 = p + d (gap + t), projected", tag="CAD")
            _agree(f"EAR_{K}_W0", mm(f"EAR_{K}_W0"), w0_src)
            _agree(f"EAR_{K}_W1", mm(f"EAR_{K}_W1"), w1_src)
            w0, w1, ts, r = mm(f"EAR_{K}_W0"), mm(f"EAR_{K}_W1"), mm(f"MOUNT_{K}_T"), mm("EAR_R")
            wn_name = f"EAR_{K}_W0" if abs(w0) < abs(w1) else f"EAR_{K}_W1"
            wn = mm(wn_name)
            tw0, tw1 = mm(f"EAR_{K}_WEB_T0"), mm(f"EAR_{K}_WEB_T1")
            s = Sketch(split, f"SK Ear {k}: lug slot round the screw's two ends and its web to the axis (split plane)")
            O, Zr, base, o = _refs(s, W)
            c0 = s.point(vadd(_scale(W, w0), Z, ts))
            c1 = s.point(vadd(_scale(W, w1), Z, ts))
            for c, wname in ((c0, f"EAR_{K}_W0"), (c1, f"EAR_{K}_W1")):
                s.off(c, Zr, wname)
                s.off(c, base, f"MOUNT_{K}_T")
            q0, q1 = _mpos(s, c0), _mpos(s, c1)
            ev = vunit(vadd(q1, q0, -1.0))
            T0, T1 = s.point(vadd(q0, Z, r)), s.point(vadd(q1, Z, r))
            B1, B0 = s.point(vadd(q1, Z, -r)), s.point(vadd(q0, Z, -r))
            top = s.line3d(T0, T1)
            bot = s.line3d(B1, B0)
            a1 = s.arc3(T1, vadd(q1, ev, r), B1)
            a0 = s.arc3(B0, vadd(q0, ev, -r), T0)
            s.coincident(a1.centerSketchPoint, c1)
            s.coincident(a0.centerSketchPoint, c0)
            # the slot: lug arcs of radius EAR_R round c0 and c1, equal, joined by two lines tangent to both
            s.tangent(a0, top)
            s.tangent(a0, bot)
            s.radius(a0, "EAR_R")
            s.gc.addEqual(a0, a1)
            s.tangent(a1, top)
            s.tangent(a1, bot)
            N0, N1 = s.point(_scale(Z, tw0)), s.point(_scale(Z, tw1))
            F1, F0 = s.point(vadd(_scale(W, wn), Z, tw1)), s.point(vadd(_scale(W, wn), Z, tw0))
            l_n, l_t, l_f, l_b = TC._lines(s, [N0, N1, F1, F0])
            s.coincident(N0, Zr)
            s.coincident(N1, Zr)
            s.parallel(l_f, Zr)
            s.perpendicular(l_t, Zr)
            s.perpendicular(l_b, Zr)
            s.off(N0, base, f"EAR_{K}_WEB_T0")
            s.off(N1, base, f"EAR_{K}_WEB_T1")
            s.off(F0, Zr, wn_name)
            s.done()
            loc = _local_xy((0.0, 0.0, 0.0), W, Z)
            sa, sb = (vdot(q0, W), q0[2], 0.0), (vdot(q1, W), q1[2], 0.0)

            def in_ear(p, sa=sa, sb=sb, r=r, wn=wn, tw0=tw0, tw1=tw1):
                w_, t_ = loc(p)
                if _seg_dist((w_, t_, 0.0), sa, sb) <= r + TOL:
                    return True
                return min(0.0, wn) - TOL <= w_ <= max(0.0, wn) + TOL and tw0 - TOL <= t_ <= tw1 + TOL
            toward = ns if k == "a" else _scale(ns, -1.0)
            fe = C.extrude_toward(C.profiles_inside(s, in_ear), "EAR_H / 2", "new",
                                  f"Ear {k}: prism along NS, on its own side of the split [ear {k}: prism & side]", toward)
            eb = fe.bodies.item(0)
            eb.name = f"Ear {k} (tool)"
            ears.append((k, eb))
        s = Sketch(mp, "SK Slab square to the mount screws (EAR_SLAB_W square about the axis)")
        O, Zr, base, o = _refs(s, sdvec)
        hw = mm("EAR_SLAB_W") / 2
        pts = [vadd(vadd(o, sdvec, a_ * hw), Z, b_ * hw) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        l1, l2, l3, l4 = TC._lines(s, [s.point(x) for x in pts])
        s.perpendicular(l1, Zr)
        s.parallel(l2, Zr)
        s.perpendicular(l3, Zr)
        s.parallel(l4, Zr)
        for ln in (l1, l2, l3, l4):
            s.offset(ln, O, "EAR_SLAB_W / 2")
        s.done()
        for k, eb in ears:
            K = k.upper()
            _ex(s.profiles(), f"MOUNT_{K}_B + EAR_GAP", "EAR_T", "intersect",
                f"Ear {k}: kept between two planes square to the screw, EAR_GAP and EAR_GAP + EAR_T above the frame floor "
                f"[ear {k}: & slab]", dvec, bodies=[eb])
        M.combine(body, [eb for _, eb in ears], "join", "Ears joined to the boss [module_outer: m += ear(k)]")
    return split, mp, dvec, sdvec


def make_module(half):
    """The whole module as the source builds it (in the AX frame), then the split: keep half 'a' (+NS) or 'b'."""
    rt = C.root()
    S = _src()
    del VOL_LOG[:]
    mv = module_values()
    _parameters(mv)
    ns, W, Z = mv["ns_ax"], vunit(mv["W"]), (0.0, 0.0, 1.0)
    TOL = 1e-3
    xy = lambda p: (p[0], p[1])                                        # noqa: E731

    with group("Boss: Ø23 on the swing axis, from the rear face to the module face  [module_outer: ax_cyl BOSS_R]"):
        s = Sketch(rt.xYConstructionPlane, "SK Boss (circle on the swing axis)")
        s.circle(s.o, "2 * THUMB_BOSS_R")
        s.done()
        f = C.extrude_span(s.profiles(), "THUMB_BOSS_BACK_T", "THUMB_BOSS_FACE_T", "new", "Boss [ax_cyl BOSS_R]", "z")
        body = f.bodies.item(0)
        body.name = "Thenar module"
    split, mp, dvec, sdvec = _outer(body, mv)
    _log("outer", body)
    if "outer" in STOP_AFTER:
        return body

    with group("Socket for the carrier's spigot  [socket]"):
        s = Sketch(rt.xYConstructionPlane, "SK Socket (circle on the swing axis)")
        s.circle(s.o, "2 * SOCKET_R")
        s.done()
        C.extrude_span(s.profiles(), "THUMB_SPIGOT_BACK_T - SOCKET_RUN_BACK", "THUMB_BOSS_FACE_T + FACE_RUN", "cut",
                       "Socket [socket]", "z")
    _log("socket", body)

    with group("Collar groove: room for the carrier's collar behind the face, with the seat its cone pulls onto, over the "
               "collar's travel only  [collar_groove: ax_revolve & ann_sector]"):
        s = Sketch(rt.xZConstructionPlane, "SK Collar groove half section (x = radius, z along the swing axis)")
        r_in, rg = mm("SOCKET_R - CG_IN"), mm("CG_RG")
        tb, a0 = mm("THUMB_SPIGOT_BACK_T - CG_BACK"), mm("CG_A0")
        rs, rsock = mm("THUMB_SPIGOT_D") / 2, mm("SOCKET_R")
        sp, _ = s.polyline([(r_in, 0, tb), (rg, 0, tb), (rg, 0, a0 - (rg - rs)), (r_in, 0, a0 - (rsock - rs))])
        s.at(sp[0], "x", "SOCKET_R - CG_IN")
        s.at(sp[0], "z", "THUMB_SPIGOT_BACK_T - CG_BACK")
        s.at(sp[1], "x", "CG_RG")
        s.at(sp[2], "z", "CG_A0 - (CG_RG - THUMB_SPIGOT_D / 2)")
        s.at(sp[3], "z", "CG_A0 - (SOCKET_R - THUMB_SPIGOT_D / 2)")
        s.done()
        # the source's ann_sector (r 0.001 .. rg + 1, t T_SPIGOT - 2 .. T_FACE) holds the whole section: only its angles cut
        if not (0.001 < r_in and S["T_SPIGOT"] - 2 < tb and max(a0 - (rg - rs), a0 - (rsock - rs)) < S["T_FACE"]):
            raise ValueError("the collar groove's sector no longer holds its section: update this mirror")
        rev = rt.features.revolveFeatures
        inp = rev.createInput(s.profiles(), rt.zConstructionAxis, C.OPS["cut"])
        inp.setTwoSideAngleExtent(C.VI("COLLAR_GROOVE_A1"), C.VI("-COLLAR_GROOVE_A0"))
        rf = rev.add(inp)
        rf.name = "Collar groove, COLLAR_GROOVE_A0 .. A1 about the swing axis [collar_groove]"
        ga = S["COLLAR_GROOVE_A"]
        _check_revolve_cut(body, ga[0], ga[1], (rsock + rg) / 2, tb + 0.3, "collar groove")
    _log("collar_groove", body)

    with group("Arc groove in the face: the stop tab runs in it; its ends are the opposed stop (the screw) and the printed "
               "lateral stop  [arc_groove: ann_sector GROOVE_R, STOP_SCREW_PSI .. LAT_STOP_A]"):
        s = Sketch(rt.xYConstructionPlane, "SK Arc groove (annular sector about the swing axis)")
        X = s.ref(rt.xConstructionAxis)
        _sector(s, X, "GROOVE_R0", "GROOVE_R1", "STOP_SCREW_PSI", "LAT_STOP_A")
        s.done()
        C.extrude_span(s.profiles(), "T_GROOVE", "THUMB_BOSS_FACE_T + FACE_RUN", "cut", "Arc groove [arc_groove]", "z")
    _log("arc_groove", body)
    if "arc_groove" in STOP_AFTER:
        return body

    with group("Opposed stop: M3 set screw tangent to the groove end (teardrop, roof toward NS), the U open to the face "
               "above it, the lock nut's spot face  [stop_screw, stop_screw_u, nut_spot]"):
        a = _deg("STOP_SCREW_PSI")
        er, dv = _rad(a), _rad(a - 90.0)                       # radial; the screw's direction d (toward its exit)
        upp_v = vadd(ns, dv, -vdot(ns, dv))
        if math.sqrt(vdot(upp_v, upp_v)) < math.sin(math.radians(45)):
            raise ValueError("rod_up() would now make the stop screw's hole round: update this mirror")
        e_r = vunit(upp_v)                                     # the teardrop's roof: +-radial
        pl0 = axial_plane("STOP_SCREW_PSI", a, "Plane through the swing axis at STOP_SCREW_PSI")
        pl = offset_toward(pl0, "-STOP_RUN_BACK", dv, "Plane square to the stop screw, 0.9 before the groove end")
        s = Sketch(pl, "SK Stop screw: teardrop (roof toward NS) and the U to the face")
        O, Zr, base, o = _refs(s, er)
        R, T = mm("STOP_SCREW_R"), mm("STOP_SCREW_T")
        cpos = vadd(vadd(o, er, R), Z, T)
        c = s.point(cpos)
        s.off(c, Zr, "STOP_SCREW_R")
        s.off(c, base, "STOP_SCREW_T")
        TC._teardrop_toward(s, c, e_r, vunit(vcross(dv, e_r)), "M3_PILOT_D", base)
        hu = mm("THUMB_BOSS_FACE_T - STOP_SCREW_T + STOP_U_ABOVE")
        _rect_on(s, c, base, er, Z, "M3_PILOT_D", "THUMB_BOSS_FACE_T - STOP_SCREW_T + STOP_U_ABOVE")
        s.done()
        rr, cap = mm("M3_PILOT_D") / 2, mm("TD_CAP * M3_PILOT_D / 2")
        loc_t, loc_u = _local_xy(cpos, e_r, Z), _local_xy(cpos, er, Z)

        def in_td(p):
            x, y = loc_t(p)
            return math.hypot(x, y) <= rr + TOL or (rr / SQ2 - TOL <= x <= cap + TOL and abs(y) <= rr * SQ2 - x + TOL)

        def in_u(p):
            x, y = loc_u(p)
            return abs(x) <= rr + TOL and -TOL <= y <= hu + TOL
        C.extrude_toward(C.profiles_inside(s, in_td), "STOP_L + STOP_RUN_BACK + STOP_RUN_OUT", "cut",
                         "Stop screw hole Ø2.5, teardrop [stop_screw: rod_up]", dv)
        _log("stop_screw", body)
        C.extrude_toward(C.profiles_inside(s, in_u), "STOP_L + STOP_U_RUN", "cut",
                         "U above the screw, open to the face [stop_screw_u]", dv)
        _log("stop_screw_u", body)
        s = Sketch(pl, "SK Nut spot face (circle on the stop screw's axis)")
        O, Zr, base, o = _refs(s, er)
        c = s.point(cpos)
        s.off(c, Zr, "STOP_SCREW_R")
        s.off(c, base, "STOP_SCREW_T")
        s.circle(c, "2 * NUT_SPOT_R")
        s.done()
        _ex(s.profiles(), "STOP_RUN_BACK + STOP_L - NUT_SPOT_SET", "NUT_SPOT_L", "cut", "Nut spot face R3.6 [nut_spot]", dv)
    _log("nut_spot", body)

    with group("Lock pin: a radial Ø2 hole right behind the stop tab, and the slot above it to the face  [lock_pin]"):
        a = _deg("LOCK_PIN_PSI")
        er, et = _rad(a), _rad(a + 90.0)
        pl = axial_plane("LOCK_PIN_PSI + 90 deg", a + 90.0, "Plane through the swing axis, square to the lock pin")
        s = Sketch(pl, "SK Lock pin: its circle and the slot above it")
        O, Zr, base, o = _refs(s, et)
        cpos = vadd(o, Z, mm("LOCK_PIN_T"))
        c = s.point(cpos)
        s.coincident(c, Zr)
        s.off(c, base, "LOCK_PIN_T")
        s.circle(c, "LOCK_PIN_D + 2 * LOCK_PIN_CLEAR")
        _rect_on(s, c, base, et, Z, "LOCK_SLOT_W", "LOCK_SLOT_H")
        s.done()
        rp, wsl, hs = mm("LOCK_PIN_D + 2 * LOCK_PIN_CLEAR") / 2, mm("LOCK_SLOT_W") / 2, mm("LOCK_SLOT_H")
        loc = _local_xy(cpos, et, Z)

        def in_slot(p):
            x, y = loc(p)
            return abs(x) <= wsl + TOL and -TOL <= y <= hs + TOL
        _ex(C.profiles_inside(s, lambda p: math.hypot(*loc(p)) <= rp + TOL), "GROOVE_R0 + LOCK_PIN_IN",
            "THUMB_BOSS_R + LOCK_PIN_OUT - (GROOVE_R0 + LOCK_PIN_IN)", "cut", "Lock pin hole Ø2.1 [lock_pin: rod]", er)
        _ex(C.profiles_inside(s, in_slot), "THUMB_HUB_R + LOCK_SLOT_IN", "THUMB_BOSS_R", "cut",
            "Slot above the lock pin, 1.4 wide [lock_pin: Box]", er)
    _log("lock_pin", body)

    with group("Hall sensor: pocket in the face, the lead slot to the rim, the wire groove along the boss (one wall turned "
               "to NS behind the stop screw)  [hall_pocket, hall_leads, hall_wire, hall_wire_b]"):
        a = _deg("THUMB_HALL_PSI")
        er, et0 = _rad(a), _rad(a + 90.0)
        s = Sketch(rt.xYConstructionPlane, "SK Hall pocket and its lead slot (top view)")
        X = s.ref(rt.xConstructionAxis)
        rl = _polar_line(s, s.o, X, "THUMB_HALL_PSI", a)
        pk = _radial_rect(s, s.o, rl, er, et0, "HALL_R0", "HALL_R0 + HALL_RW", "HALL_TW")
        lds = _radial_rect(s, s.o, rl, er, et0, "HALL_R0 + HALL_RW - LEADS_BACK",
                           "HALL_R0 + HALL_RW - LEADS_BACK + THUMB_BOSS_R", "WIRE_W")
        s.done()
        C.extrude_span(C.profiles_inside(s, lambda p: _in_poly(xy(p), [xy(q) for q in pk])),
                       "THUMB_BOSS_FACE_T + FACE_RUN - HALL_DEP", "THUMB_BOSS_FACE_T + FACE_RUN", "cut",
                       "Hall pocket 3.2 x 4.2 [hall_pocket]", "z")
        _log("hall_pocket", body)
        C.extrude_span(C.profiles_inside(s, lambda p: _in_poly(xy(p), [xy(q) for q in lds])),
                       "THUMB_BOSS_FACE_T + FACE_RUN - HALL_DEP", "THUMB_BOSS_FACE_T + FACE_RUN", "cut",
                       "Lead slot to the rim [hall_leads]", "z")
        _log("hall_leads", body)
        s = Sketch(rt.xYConstructionPlane, "SK Wire groove near the face (top view)")
        X = s.ref(rt.xConstructionAxis)
        rl = _polar_line(s, s.o, X, "THUMB_HALL_PSI", a)
        _radial_rect(s, s.o, rl, er, et0, "WIRE_FLOOR_R", "WIRE_FLOOR_R + WIRE_GROOVE_L", "WIRE_W")
        s.done()
        C.extrude_span(s.profiles(), "HALL_T_SPLIT", "THUMB_BOSS_FACE_T + FACE_RUN", "cut", "Wire groove, radial [hall_wire]",
                       "z")
        _log("hall_wire", body)
        et = et0 if vdot(et0, ns) >= 0 else _scale(et0, -1.0)       # the source turns et toward NS
        rf_, ww = mm("WIRE_FLOOR_R"), mm("WIRE_W")
        A_, B_ = vadd(_scale(er, rf_), et, -ww / 2), vadd(_scale(er, rf_), et, ww / 2)
        poly = [A_, vadd(A_, er, mm("WIRE_B_RADIAL")), vadd(vadd(B_, ns, mm("WIRE_B_NS")), er, mm("WIRE_B_STEP")),
                vadd(B_, ns, mm("WIRE_B_NS")), B_]
        s = Sketch(rt.xYConstructionPlane, "SK Wire groove behind the stop screw: one wall along NS (top view)")
        X = s.ref(rt.xConstructionAxis)
        rl = _polar_line(s, s.o, X, "THUMB_HALL_PSI", a)
        nl = _polar_line(s, s.o, X, "NS_PSI", mv["ns_psi"], text_r=4.0)
        Mp = s.point(_scale(er, rf_))
        s.coincident(Mp, rl)
        s.dist(s.o, Mp, None, "WIRE_FLOOR_R")
        q = [s.point(x) for x in poly]
        l_a, l_s, l_r, l_n, l_w = TC._lines(s, q)
        s.gc.addMidPoint(Mp, l_w)
        s.perpendicular(l_w, rl)
        s.length(l_w, "WIRE_W")
        s.parallel(l_a, rl)
        s.length(l_a, "WIRE_B_RADIAL")
        s.parallel(l_n, nl)
        s.length(l_n, "WIRE_B_NS")
        s.parallel(l_r, rl)
        s.length(l_r, "WIRE_B_STEP")
        s.circle(s.o, "2 * (THUMB_BOSS_R + WIRE_B_CLIP)")
        s.done()
        rc = mm("THUMB_BOSS_R + WIRE_B_CLIP")
        if not (mm("HALL_T_SPLIT") < S["T_FACE"]):
            raise ValueError("hall_wire_b's clipping cylinder no longer spans its t range: update this mirror")
        C.extrude_span(C.profiles_inside(s, lambda p: _in_poly(xy(p), [xy(x) for x in poly])
                                         and math.hypot(p[0], p[1]) <= rc + TOL),
                       "THUMB_BOSS_BACK_T - WIRE_B_BACK", "HALL_T_SPLIT", "cut",
                       "Wire groove behind the stop screw, kept inside R12.5 [hall_wire_b: extrude & ax_cyl]", "z")
    _log("hall_wire_b", body)

    with group("Ball plunger: tapped M4 from the rear face to the collar groove (teardrop, roof toward NS)  [plunger]"):
        a = _deg("THUMB_PLUNGER_PSI")
        s = Sketch(rt.xYConstructionPlane, "SK Plunger hole (teardrop, roof toward NS)")
        X = s.ref(rt.xConstructionAxis)
        nl = _polar_line(s, s.o, X, "NS_PSI", mv["ns_psi"], text_r=4.0)
        c, _ = TC._polar(s, s.o, X, _scale(_rad(a), mm("THUMB_PLUNGER_R")), "THUMB_PLUNGER_R", "THUMB_PLUNGER_PSI", a,
                         _scale(_rad(a / 2), 2.0))
        TC._teardrop_toward(s, c, ns, vunit(vcross(Z, ns)), "PLUNGER_TAP_D", nl)
        s.done()
        C.extrude_span(s.profiles(), "THUMB_BOSS_BACK_T - PLUNGER_BACK", "THUMB_SPIGOT_BACK_T - PLUNGER_SHORT", "cut",
                       "Plunger hole Ø3.3, teardrop [plunger: rod_up]", "z")
    _log("plunger", body)
    if "plunger" in STOP_AFTER:
        return body

    with group("Tendon path: idler 1's pocket with 45° roofs and its Ø3 axle, the bore along the swing axis, the free "
               "tendon from the sheath tip  [idler_pocket, idler_roof_a, idler_roof_b, axle, tendon_bore, free_tendon]"):
        s = Sketch(split, "SK Tendon in the split plane: q on the axis, the sheath tip, idler 1's centre")
        O, Zr, base, o = _refs(s, W)
        qt = mm("THUMB_IDLER1_T")
        qp = s.point(_scale(Z, qt))
        s.coincident(qp, Zr)
        s.off(qp, base, "THUMB_IDLER1_T")
        tip_v = vunit(vadd(mv["tip"], mv["q"], -1.0))
        tip = s.point(vadd(_scale(Z, qt), tip_v, mm("THUMB_FREE_TO_IDLER")))
        ln_tip = s.line3d(tip, qp)
        s.length(ln_tip, "THUMB_FREE_TO_IDLER")
        _ang(s, ln_tip, Zr, "180 deg - IDLER1_WRAP", vadd(_scale(Z, qt - 2.0), tip_v, 1.0))
        c_v = vunit(vadd(mv["c"], mv["q"], -1.0))
        cp = s.point(vadd(_scale(Z, qt), c_v, mm("IDLER_TURN_R / cos(IDLER1_WRAP / 2)")))
        ln_c = s.line3d(qp, cp)
        s.length(ln_c, "IDLER_TURN_R / cos(IDLER1_WRAP / 2)")
        _ang(s, ln_c, Zr, "90 deg - IDLER1_WRAP / 2", vadd(_scale(Z, qt + 2.0), c_v, 1.0))
        cpos = _mpos(s, cp)
        foot = s.point(_scale(Z, cpos[2]))
        ln_f = s.line3d(cp, foot)
        s.coincident(foot, Zr)
        s.perpendicular(ln_f, Zr)
        s.done()
        cpos, tpos = _mpos(s, cp), _mpos(s, tip)
        _agree("idler 1 centre (W)", vdot(cpos, W), mv["c_w"], 1e-5)
        _agree("idler 1 centre (t)", cpos[2], mv["c_t"], 1e-5)
        _agree("sheath tip (W)", vdot(tpos, W), vdot(mv["tip"], W), 1e-5)
        _agree("sheath tip (t)", tpos[2], mv["tip"][2], 1e-5)
        # idler 1: the pocket, two 45 deg roof cones and the axle are coaxial (NS through its centre): one half section
        h0, rpk, rtop, rax = mm("IDLER_HALF"), mm("IDLER_POCKET_R"), mm("IDLER_TOP_R"), mm("BEARING_BORE") / 2
        aa, ab = mm("IDLER_AXLE_A"), mm("IDLER_AXLE_B")
        if not (rtop < rax and h0 + rpk - rax < aa and ab <= h0 + rpk - rax):
            raise ValueError("idler 1's cones and axle no longer meet as this mirror draws them: update it")
        ipl = M.plane_on_path(ln_f, 0.0, "Plane through idler 1's centre, holding NS and the swing axis")
        s = Sketch(ipl, "SK Idler 1 half section: pocket, 45° roofs, axle (revolved about the axle)")
        cr = s.ref(cp)
        Zr2 = s.ref(rt.zConstructionAxis)
        cc = _mpos(s, cr)

        def ip(a_, r_):
            return vadd(vadd(cc, ns, a_), Z, r_)
        hc = rpk - rtop
        q = [s.point(x) for x in (ip(-(h0 + hc), 0.0), ip(-(h0 + hc), rtop), ip(-h0, rpk), ip(h0, rpk),
                                  ip(h0 + rpk - rax, rax), ip(aa, rax), ip(aa, 0.0))]
        l01, l12, l23, l34, l45, l56, l60 = TC._lines(s, q)
        s.coincident(cr, l60)
        s.perpendicular(l60, Zr2)
        s.perpendicular(l01, l60)
        s.off(q[1], l60, "IDLER_TOP_R")
        _ang(s, l12, l60, "IDLER_ROOF_ANGLE", ip(-(h0 + hc / 2) - 0.6, rtop + hc / 2 + 0.3))
        s.off(q[2], l60, "IDLER_POCKET_R")
        s.off(q[2], Zr2, "IDLER_HALF")
        s.off(q[3], l60, "IDLER_POCKET_R")
        s.off(q[3], Zr2, "IDLER_HALF")
        s.off(q[4], l60, "BEARING_BORE / 2")
        _ang(s, l34, l60, "IDLER_ROOF_ANGLE", ip(h0 + (rpk - rax) / 2 + 0.6, (rpk + rax) / 2 + 0.3))
        s.off(q[5], l60, "BEARING_BORE / 2")
        s.off(q[5], Zr2, "IDLER_AXLE_A")
        s.perpendicular(l56, l60)
        s.done()
        C.revolve(s.profiles(), l60, "cut", "Idler 1: pocket R3.9, 45° roof cones each side, Ø3 axle "
                  "[idler_pocket, idler_roof_a, idler_roof_b, axle]")
        _log("axle", body)
        s = Sketch(rt.xYConstructionPlane, "SK Tendon bore (circle on the swing axis)")
        s.circle(s.o, "2 * TENDON_BORE_R")
        s.done()
        C.extrude_span(s.profiles(), "THUMB_IDLER1_T - TENDON_BORE_BACK", "THUMB_SPIGOT_BACK_T - TENDON_BORE_SHORT", "cut",
                       "Tendon bore R0.8 along the axis [tendon_bore]", "z")
        _log("tendon_bore", body)
        fpl = M.plane_on_path(ln_tip, 0.0, "Plane square to the free tendon at the sheath tip")
        s = Sketch(fpl, "SK Free tendon (circle at the sheath tip)")
        s.circle(s.ref(tip), "2 * TENDON_BORE_R")
        s.done()
        _ex(s.profiles(), "-FREE_BACK", "THUMB_FREE_TO_IDLER + FREE_BACK + FREE_FRONT", "cut",
            "Free tendon R0.8, from the sheath tip past q [free_tendon]", vunit(vadd(mv["q"], mv["tip"], -1.0)))
    _log("free_tendon", body)

    with group("Joining the halves: 2 M2 countersunk screws (pilot in half A, head seat in half B) and a Ø2 dowel peg  "
               "[join_screw_0, join_screw_1, join_peg_0]"):
        Sd = vunit(vcross(Z, ns))                                      # S = u x NS (in the split plane)
        jp0 = axial_plane("NS_PSI", mv["ns_psi"], "Plane through the swing axis holding NS")
        jpl = offset_toward(jp0, "JOIN_S", Sd, "Plane holding both join screws' axes (JOIN_S from the axis)")
        s = Sketch(jpl, "SK Join screws: half sections (pilot, 45° point, clearance, 45° countersink, head hole)")
        O, Zr, base, o = _refs(s, ns)
        rp, rcl, rh = mm("M2_PILOT_D") / 2, mm("M2_CLEAR_D") / 2, mm("M2_CSK_HEAD_D / 2 + JOIN_HEAD_EXTRA")
        no, pil, seat, run = mm("JOIN_N_OUT"), mm("JOIN_PILOT"), mm("JOIN_SEAT"), mm("JOIN_HEAD_RUN")
        axes = []
        for j in (0, 1):
            tj = mm(f"JOIN_T{j}")
            c0 = s.point(vadd(o, Z, tj))
            s.coincident(c0, Zr)
            s.off(c0, base, f"JOIN_T{j}")
            cp0 = _mpos(s, c0)

            def jq(a_, r_, cp0=cp0):
                return vadd(vadd(cp0, ns, a_), Z, r_)
            q = [s.point(x) for x in (jq(pil + rp, 0), jq(pil, rp), jq(0, rp), jq(0, rcl), jq(-(no - seat), rcl),
                                      jq(-(no - seat + rh - rcl), rh), jq(-(no + run), rh), jq(-(no + run), 0))]
            ls = TC._lines(s, q)
            axis = ls[7]
            s.coincident(c0, axis)
            s.perpendicular(axis, Zr)
            _ang(s, ls[0], axis, "JOIN_ANGLE", jq(pil + rp / 2 + 0.5, rp / 2 + 0.4))
            s.off(q[1], axis, "M2_PILOT_D / 2")
            s.off(q[1], Zr, "JOIN_PILOT")
            s.coincident(q[2], Zr)
            s.off(q[2], axis, "M2_PILOT_D / 2")
            s.coincident(q[3], Zr)
            s.off(q[3], axis, "M2_CLEAR_D / 2")
            s.off(q[4], axis, "M2_CLEAR_D / 2")
            s.off(q[4], Zr, "JOIN_N_OUT - JOIN_SEAT")
            s.off(q[5], axis, "M2_CSK_HEAD_D / 2 + JOIN_HEAD_EXTRA")
            _ang(s, ls[4], axis, "JOIN_ANGLE", jq(-(no - seat + (rh - rcl) / 2) + 0.5, (rh + rcl) / 2 + 0.5))
            s.off(q[6], axis, "M2_CSK_HEAD_D / 2 + JOIN_HEAD_EXTRA")
            s.off(q[6], Zr, "JOIN_N_OUT + JOIN_HEAD_RUN")
            s.perpendicular(ls[6], axis)
            axes.append((tj, axis))
        s.done()
        for j, (tj, axis) in enumerate(axes):
            prof = s.profiles(lambda pr, tj=tj: abs(C.profile_centroid(pr)[2] - tj) < 3.0)
            if prof.count != 1:
                raise RuntimeError(f"join screw {j}: {prof.count} profiles")
            C.revolve(prof, axis, "cut", f"Join screw {j}: M2 pilot and point in half A, clearance and countersunk head "
                      f"seat in half B [join_screw_{j}]")
            _log(f"join_screw_{j}", body)
        s = Sketch(split, "SK Join peg (circle in the split plane)")
        O, Zr, base, o = _refs(s, W)
        cpg = s.point(vadd(_scale(Sd, mm("JOIN_PEG_S")), Z, mm("JOIN_PEG_T")))
        s.off(cpg, Zr, "JOIN_PEG_S")
        s.off(cpg, base, "JOIN_PEG_T")
        s.circle(cpg, "PIN_SMALL_D")
        s.done()
        C.extrude_sym(s.profiles(), "2 * JOIN_PEG_HALF", "cut", "Join peg hole Ø2 across the split [join_peg_0]")
    _log("join_peg_0", body)

    with group("Mount screw holes Ø3.4 through the ears, along each M3 screw  [mount_a, mount_b]"):
        s = Sketch(mp, "SK Mount screw holes (circles square to the screws)")
        O, Zr, base, o = _refs(s, sdvec)
        cs = {}
        for k in ("a", "b"):
            K = k.upper()
            sk_, tk_, _ = P.THENAR_MOUNT_SCREWS[k]
            cs[k] = vadd(vadd(o, sdvec, sk_), Z, tk_)
            c = s.point(cs[k])
            s.off(c, Zr, f"MOUNT_{K}_S")
            s.off(c, base, f"MOUNT_{K}_T")
            s.circle(c, "M3_CLEAR_D")
        s.done()
        for k in ("a", "b"):
            K = k.upper()
            prof = s.profiles(lambda pr, k=k: math.dist(_on_plane(C.profile_centroid(pr), dvec), _on_plane(cs[k], dvec)) < 1.0)
            _ex(prof, f"MOUNT_{K}_B + EAR_GAP - MOUNT_RUN", "EAR_T + 2 * MOUNT_RUN", "cut",
                f"Mount screw hole, ear {k} [mount_{k}: mount_hole]", dvec)
            _log(f"mount_{k}", body)

    keep = "a" if half == "a" else "b"
    with group(f"Split at the split plane; half {keep.upper()} kept (the {'+' if keep == 'a' else '-'}NS side)  "
               f"[split_halves: m {'&' if keep == 'a' else '-'} upper]"):
        kept = C.split_remove(body, split, lambda cm: (vdot(cm, ns) < 0) == (keep == "a"),
                              "Split the module at the split plane [split_halves]",
                              f"Remove half {'B' if keep == 'a' else 'A'} [split_halves]")
        if len(kept) != 1:
            raise RuntimeError(f"the split left {len(kept)} bodies")
        body = kept[0]
        body.name = f"Thenar module half {keep.upper()}"
    _log(f"half_{keep}", body)
    if "half" in STOP_AFTER:
        return body
    for pl_ in (split, mp, ipl, fpl):
        pl_.isLightBulbOn = False
    TC._place_group([body], TF.ax_frame(), f"half {keep.upper()}", "AX")
    return body


def _on_plane(p, n):
    """p with its component along n removed."""
    return vadd(p, n, -vdot(p, n))


STOP_AFTER = set()          # scratch builds: stop after "outer", "arc_groove", "plunger" or "half" (before the Move)


def _params_for_teardrops():
    cad("TD_CAP", (FV, "TD_CAP"), "teardrop holes: the 45 deg point is cut flat at TD_CAP x radius from the axis", unit="")
    C.local("TD_ANGLE", "45 deg", "finger_v2.py _td_edges(): the teardrop roof's sides at 45 deg, tangent to the hole",
            unit="deg", tag="CAD")


def _make(half):
    def make():
        _params_for_teardrops()
        return make_module(half)
    return make


MAKERS = {"thenar_module_a": _make("a"), "thenar_module_b": _make("b")}


def build(name):
    """Rebuild one design and save a new version."""
    sources()
    STOP_AFTER.clear()
    return M.build(FOLDER, name, MAKERS[name], f"Real thumb_v1 make_module() + split_halves() (half {name[-1].upper()}) "
                   "mirrored from build123d (study/real_history/thumb_v1)")


def scratch(name, step=None, keep_open=False, stop_after=()):
    """Build a design in a new unsaved document; report it and the volume after each step, optionally export a STEP,
    then close it without saving (keep_open=True leaves it open)."""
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
    STOP_AFTER.clear()
    STOP_AFTER.update(stop_after)
    t0 = time.perf_counter()
    try:
        sources()
        MAKERS[name]()
        problems = C.report(verbose=False)
        st = M.stats()
        print(M.line(name, st, time.perf_counter() - t0), "PROBLEMS: " + "; ".join(problems) if problems else "OK")
        for k, v in VOL_LOG:
            print(f"  volume after {k:14s} {v:.5f}")
        M.measure(step, faces=False)
    finally:
        STOP_AFTER.clear()
        if not keep_open:
            doc.close(False)
    return VOL_LOG


def open_saved(name):
    return M.open_saved(FOLDER, name)


def shots(name):
    """iso, front (along the swing axis, from the module face), right (from the thumb side, psi 90), split (the flat split
    face, seen from the other half's side)."""
    ax = TF.ax_frame()
    ns = module_values()["ns"]
    inner = tuple(-c for c in ns) if name.endswith("_a") else ns       # half A's split face looks along -NS
    M.shot_from(name, "iso", vadd(vadd(ax["x"], ax["y"], 1.0), ax["z"], 1.0), ax["z"])
    M.shot_from(name, "front", ax["z"], ax["x"])
    M.shot_from(name, "right", ax["y"], ax["z"])
    M.shot_from(name, "split", vadd(inner, ax["z"], 0.35), ax["z"])


if __name__ == "__main__":
    import json
    if "--hashes" in sys.argv:
        for (path, name), _ in sorted(hash_list().items()):
            print(os.path.basename(path), name, M.source_hash(path, name))
        sys.exit()
    mv = module_values()
    out = {k: (list(v) if isinstance(v, tuple) else v) for k, v in mv.items() if k != "tr"}
    out["tr"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in mv["tr"].items()}
    print(json.dumps(out, indent=1))
