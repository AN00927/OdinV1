"""Mirror of the REAL tendon coupler (cad/coupler_v2) in Fusion: designs `coupler`, `coupler_index` and `tab`.

build123d (cad/coupler_v2/coupler_v2.py + params/) stays the source of truth; this rebuilds the same printed parts
in Fusion with a readable timeline (Odinv1 / real_history / coupler_v2 / <design>, a new version each run).
- coupler       = make_coupler(-1): the body for the pull-tab digits (near wall Ø2.0 snug, far wall Ø2.2 running),
                  as cad/coupler_v2/export/coupler.step.
- coupler_index = make_coupler(+1, plain=True): index's body, both walls Ø2.0 for the flush pin a hex key pushes out
                  (coupler_index.step; the body is symmetric, so the source's mirror image is the same shape).
- tab           = make_tab(-1): the printed PC pull tab (tab.step).
The steel pins are bought parts: left out.

Frame = the coupler frame of the STEPs: pin axis = X through the origin, tendon line = Y (+Y = hand side), +Z = the
slot's open side; the tab sits on -X.

Every step of the build123d functions is one Fusion feature here, in the same order, named in plain words and ending
in the build123d step in brackets. Numbers: params/ values keep their names and tags; constants of coupler_v2.py are
read from it at run time ([CAD]); computed ones are Fusion expressions checked against the source's value; the few
inline numbers of the build functions are [CAD] parameters naming where they come from, and the run stops if any of
those functions changes (fingerprints below).

Run inside Fusion with the loader in study/real_history/README.md: mirror_all.run(["coupler_v2"]).
"""

import math

import _common as C
import _mirror as M
from _common import Sketch, group, mm, param
from _mirror import cad, check_same, rect

FOLDER = "coupler_v2"
DESIGNS = ("coupler", "coupler_index", "tab")
SRC_FILE = M.cad_path("coupler_v2", "coupler_v2.py")
CV = "coupler_v2.py"

# 'calls | numbers' of the build functions this mirror follows (_mirror.fingerprint). If one changes, the run stops:
# check the mirror against the new function, then paste its new fingerprint here.
FINGERPRINTS = {
    "make_coupler": "Pos Box fillet edges filter_by chamfer edges group_by fillet edges group_by extrude Polygon Pos Box "
                    "edges filter_by center abs center chamfer td_rod td_rod _side | 1 0 0 2 0 1 0 1 1 2 0.01 0.01 2 "
                    "0.01 0.01 2 0.01 0.01 2 0 0 1 2 2 1 0.01 2 0.5 2 0 0 2 0.01 0 0 2 2 2 0.01 0 0 0 0 2",
    "td_edges": "sqrt sqrt Line Line Line ThreePointArc | 2 2 0",
    "td_rod": "Vector Vector Vector normalized Plane cross extrude make_face Wire td_edges | 0 0 1",
    "tab_outline": "Pos Rectangle Pos Circle make_hull edges edges | 2 2 0 2",
    "make_tab": "Pos extrude tab_outline chamfer edges group_by chamfer edges group_by Pos make_cylinder td_rod Rot "
                "_side | 1 1 0 0 2 0 0.3 1 0.3 0 1 2 2 0 0 0.01 0 0 0 180 0 0",
}


def sources():
    """Read coupler_v2.py's constants (with its plain-math functions, for RING_XY = ring_centre()) and stop if a build
    function changed."""
    M.load([(CV, SRC_FILE, {}, True)])
    for fn, fp in FINGERPRINTS.items():
        M.check_fingerprint(SRC_FILE, fn, fp)


# ------------------------------------------------------------------ parameters
def _shared():
    """45 deg teardrop roofs (coupler_v2.td_edges) and their flat cap."""
    C.local("TD_ANGLE", "45 deg", "coupler_v2.py td_edges(): the teardrop roof's sides at 45 deg, tangent to the hole",
            unit="deg", tag="CAD")
    cad("TD_CAP", (CV, "TD_CAP"), "teardrop roofs cut flat at TD_CAP x radius above the axis (rule 18a)", unit="")


def _body_parameters(plain):
    for n in ("COUPLER_L", "COUPLER_W", "PIN_SMALL_D", "CLEAR_PIN_RUNNING", "CLEAR_PIN_PRESS", "TENDON_D"):
        param(n)
    check_same("COUPLER_L", (CV, "L"))
    check_same("COUPLER_W", (CV, "W"))
    _shared()
    cad("PIN_D", (CV, "PIN_D"), "pin diameter (COUPLER_PULL pin)", "PIN_SMALL_D")
    cad("SLOT_W", (CV, "SLOT_W"), "loop slot: both loops side by side (2 x 0.47 = 0.94 wide)")
    cad("FLOOR_T", (CV, "FLOOR_T"), "slot floor")
    cad("LOOP_T", (CV, "LOOP_T"), "a doubled loop under the pin (both loops stacked, worst case)", "2 * TENDON_D")
    cad("LOOP_GAP", (CV, "LOOP_GAP"), "two stacked strands on the floor still clear the pin by this")
    cad("TOP_WALL", (CV, "TOP_WALL"), "wall above the pin holes' teardrop roofs")
    cad("PIN_Z", (CV, "PIN_Z"), "pin centre above the body's bottom", "FLOOR_T + LOOP_T + LOOP_GAP + PIN_D / 2")
    cad("PIN_ROOF", (CV, "ROOF"), "both holes' roofs end this far above the pin centre", "TD_CAP * PIN_D / 2")
    cad("BODY_H", (CV, "H"), "body height", "PIN_Z + PIN_ROOF + TOP_WALL")
    cad("Z_BOTTOM", (CV, "Z0"), "body bottom (the pin axis is z 0)", "-PIN_Z")
    C.local("Z_TOP", "Z_BOTTOM + BODY_H", "top of the body (make_coupler's Box: Z0 .. Z0 + H)", tag="CAD")
    cad("CORNER_R", (CV, "CORNER_R"), "upright corners of the plan, rounded")
    cad("BOT_C", (CV, "BOT_C"), "chamfer round the bottom edges")
    cad("TOP_R", (CV, "TOP_R"), "round on the top edges")
    cad("SLOT_C", (CV, "SLOT_C"), "chamfer on the slot's top lips")
    cad("BOT_BEVEL", (CV, "BOT_BEVEL"), "45 deg bevel along both bottom long edges (leg): index and middle meet body to "
        "body near the comb")
    C.local("BEVEL_RUN", "0.01 mm", "coupler_v2.py make_coupler(): the bevel triangles run 0.01 past the faces they "
            "cut (the bevel line itself is exact)", tag="CAD")
    C.local("SLOT_RUN", "1 mm", "coupler_v2.py make_coupler(): the slot box runs 1 above the top", tag="CAD")
    C.local("HOLE_RUN", "0.01 mm", "coupler_v2.py make_coupler(): each hole rod runs 0.01 into the slot", tag="CAD")
    if plain:
        cad("PLAIN_HOLE", (CV, "PLAIN_HOLE"), "no-tab body (index): both walls drilled Ø2.0, snug / press",
            "PIN_SMALL_D + CLEAR_PIN_PRESS")
    else:
        cad("NEAR_HOLE", (CV, "NEAR_HOLE"), "near wall (tab side): drill Ø2.0, snug", "PIN_SMALL_D")
        cad("FAR_HOLE", (CV, "FAR_HOLE"), "far wall: drill Ø2.2, running fit", "PIN_SMALL_D + CLEAR_PIN_RUNNING")


def _tab_parameters():
    for n in ("COUPLER_W", "PIN_SMALL_D", "CLEAR_PIN_PRESS"):
        param(n)
    M.param_key("COUPLER_PULL", "tab_t", "TAB_T")
    M.param_key("COUPLER_PULL", "tab_hole_d", "RING_HOLE_D")
    M.param_key("COUPLER_PULL", "tab_rim", "RING_RIM")
    M.param_key("COUPLER_PULL", "tab_grip", "TAB_GRIP")
    M.param_key("COUPLER_PULL", "tab_front", "TAB_FRONT")
    for fname, src in (("TAB_T", "TAB_T"), ("TAB_GRIP", "TAB_GRIP"), ("TAB_FRONT", "TAB_FRONT")):
        check_same(fname, (CV, src))
    _shared()
    cad("TAB_BORE_D", (CV, "TAB_HOLE"), "tab bore: drill Ø2.0, pin pressed in and glued (COUPLER_PULL tab_hole)",
        "PIN_SMALL_D + CLEAR_PIN_PRESS")
    cad("TAB_R_OUT", (CV, "TAB_R_OUT"), "ring's outer radius", "RING_HOLE_D / 2 + RING_RIM")
    cad("TAB_BORE_WALL", (CV, "TAB_BORE_WALL"), "tab wall round the pin bore, in the tab's plane")
    cad("TAB_X0", (CV, "TAB_X0"), "the tab's boss face = the body's near face (the pin's home stop)", "-COUPLER_W / 2")
    cad("HOLE_TO_BORE", (CV, "HOLE_TO_BORE"), "wall between the ring hole and the pin bore")
    cad("RING_Y", (CV, "RING_XY", 1), "ring centre y: its front edge at TAB_FRONT", "TAB_FRONT - TAB_R_OUT")
    C.local("BOSS_HALF", "TAB_BORE_D / 2 + TAB_BORE_WALL", "coupler_v2.py tab_outline(): the boss round the pin bore is "
            "this far each side of the pin axis (bw)", tag="CAD")
    C.local("RING_TO_BORE", "RING_HOLE_D / 2 + TAB_BORE_D / 2 + HOLE_TO_BORE", "coupler_v2.py ring_centre(): the ring "
            "centre is this far from the bore's end point (need_bore; of its three rules this one sets the ring's x)",
            tag="CAD")
    C.local("TAB_CHAMFER", "0.3 mm", "coupler_v2.py make_tab(): 0.3 chamfers round the bed side (elephant foot) and "
            "the top", tag="CAD")
    C.local("BORE_RUN", "0.01 mm", "coupler_v2.py make_tab(): the bore runs 0.01 out of the boss face", tag="CAD")


def _check_ring_hole():
    """coupler_v2.py names the ring hole's radius (TAB_R_HOLE); the parameter is the diameter."""
    M.check_value("RING_HOLE_D / 2", mm("RING_HOLE_D / 2"), (CV, "TAB_R_HOLE"))


# ------------------------------------------------------------------ the body (make_coupler)
def _body(plain):
    rt = C.root()
    xy, xz, yz = rt.xYConstructionPlane, rt.xZConstructionPlane, rt.yZConstructionPlane
    _body_parameters(plain)
    w2, l2 = mm("COUPLER_W") / 2, mm("COUPLER_L") / 2
    zb, zt = mm("Z_BOTTOM"), mm("Z_TOP")

    with group("Body: 4 × 5 block, upright corners R0.8, bottom edges chamfered 0.4, top edges R0.4  "
               "[Box, fillet CORNER_R, chamfer BOT_C, fillet TOP_R]"):
        s = Sketch(xy, "SK Plan (top view)")
        rect(s, ("x", "y"), {"x": "-COUPLER_W / 2", "y": "-COUPLER_L / 2"}, {"x": "COUPLER_W / 2", "y": "COUPLER_L / 2"})
        s.done()
        f = C.extrude_span(s.profiles(), "Z_BOTTOM", "Z_TOP", "new", "Block [Box]", "z")
        body = f.bodies.item(0)
        body.name = "Coupler index" if plain else "Coupler"
        up = M.need(M.edges(body, lambda k, b: k == "line" and abs(abs(b[0]) - w2) < 1e-3 and abs(b[0] - b[3]) < 1e-6
                            and abs(abs(b[1]) - l2) < 1e-3 and abs(b[1] - b[4]) < 1e-6 and b[5] - b[2] > 1), 4,
                    "upright corner edges")
        C.fillet(up, "CORNER_R", "Upright corners R0.8 [fillet CORNER_R]")
        M.chamfer(M.need(M.edges(body, M.at_z(zb, 1e-3)), 8, "bottom edges"), "BOT_C",
                  "Bottom edges chamfer 0.4 [chamfer BOT_C]")
        C.fillet(M.need(M.edges(body, M.at_z(zt, 1e-3)), 8, "top edges"), "TOP_R", "Top edges R0.4 [fillet TOP_R]")

    with group("Bottom bevels: 45° × 1.3 along both bottom long edges (keeps index and middle apart near the comb)  "
               "[BOT_BEVEL]"):
        s = Sketch(xz, "SK Bevels (end view)")
        for sx in (-1, 1):
            out, inn = sx * (w2 + mm("BEVEL_RUN")), sx * (w2 - mm("BOT_BEVEL") - mm("BEVEL_RUN"))
            p1 = s.point((out, 0, zb - mm("BEVEL_RUN")))
            p2 = s.point((inn, 0, zb - mm("BEVEL_RUN")))
            p3 = s.point((out, 0, zb + mm("BOT_BEVEL") + mm("BEVEL_RUN")))
            s.line(p1, p2)
            s.line(p2, p3)
            s.line(p3, p1)
            sgn = "" if sx > 0 else "-"
            s.at(p1, "x", f"{sgn}(COUPLER_W / 2 + BEVEL_RUN)")
            s.at(p1, "z", "Z_BOTTOM - BEVEL_RUN")
            s.at(p2, "x", f"{sgn}(COUPLER_W / 2 - BOT_BEVEL - BEVEL_RUN)")
            s.at(p3, "z", "Z_BOTTOM + BOT_BEVEL + BEVEL_RUN")
        s.done()
        C.extrude_through(s.profiles(), "cut", "Bottom bevels 45° × 1.3 [BOT_BEVEL]")

    with group("Loop slot: 1.4 wide, open on top, its lips chamfered 0.2  [slot Box, chamfer SLOT_C]"):
        s = Sketch(xz, "SK Loop slot (end view)")
        rect(s, ("x", "z"), {"x": "-SLOT_W / 2", "z": "Z_BOTTOM + FLOOR_T"}, {"x": "SLOT_W / 2", "z": "Z_TOP + SLOT_RUN"})
        s.done()
        C.extrude_through(s.profiles(), "cut", "Loop slot (both tendon loops drop in) [slot Box]")
        sw2 = mm("SLOT_W") / 2
        lips = M.need(M.edges(body, lambda k, b: k == "line" and abs(b[2] - zt) < 1e-3 and abs(b[5] - zt) < 1e-3
                              and abs(abs(b[0]) - sw2) < 1e-3 and abs(b[0] - b[3]) < 1e-6 and b[4] - b[1] > 1), 2,
                      "slot lip edges")
        M.chamfer(lips, "SLOT_C", "Slot lips chamfer 0.2 (on round the ends, as the source's chamfer runs on along "
                  "the tangent edges) [chamfer SLOT_C]", tangent=True)

    with group("Pin holes: teardrops, roof up (the body prints standing)" +
               ("; both walls Ø2.0 for the flush pin  [td_rod near, td_rod far]" if plain else
                "; near wall Ø2.0 snug, far wall Ø2.2 running  [td_rod near, td_rod far]")):
        near_d, far_d = ("PLAIN_HOLE", "PLAIN_HOLE") if plain else ("NEAR_HOLE", "FAR_HOLE")
        s = Sketch(yz, "SK Pin hole (teardrop, side view)" if plain else "SK Near-wall hole (teardrop)")
        M.teardrop(s, "y", (0.0, 0.0), near_d, at=s.o, roof=+1, cap="PIN_ROOF")
        s.done()
        C.extrude_span(s.profiles(), "-COUPLER_W", "-SLOT_W / 2 + HOLE_RUN", "cut",
                       f"Near-wall hole Ø{mm(near_d):.1f} [td_rod near]", "x")
        if not plain:
            s = Sketch(yz, "SK Far-wall hole (teardrop)")
            M.teardrop(s, "y", (0.0, 0.0), far_d, at=s.o, roof=+1, cap="PIN_ROOF")
            s.done()
        C.extrude_span(s.profiles(), "SLOT_W / 2 - HOLE_RUN", "COUPLER_W", "cut",
                       f"Far-wall hole Ø{mm(far_d):.1f} [td_rod far]", "x")


# ------------------------------------------------------------------ the tab (tab_outline, make_tab)
def _tangent_points(q, c, r):
    """The two points where lines from q touch the circle (c, r) (2D, mm)."""
    dx, dy = q[0] - c[0], q[1] - c[1]
    d = math.hypot(dx, dy)
    phi, alpha = math.atan2(dy, dx), math.acos(r / d)
    return [(c[0] + r * math.cos(phi + s * alpha), c[1] + r * math.sin(phi + s * alpha)) for s in (1, -1)]


def _tab():
    rt = C.root()
    xy, yz = rt.xYConstructionPlane, rt.yZConstructionPlane
    _tab_parameters()
    _check_ring_hole()
    x0, bx, bw = mm("TAB_X0"), mm("TAB_X0 - TAB_GRIP"), mm("BOSS_HALF")
    R, ry, rtb = mm("TAB_R_OUT"), mm("RING_Y"), mm("RING_TO_BORE")
    rx = bx - math.sqrt(rtb ** 2 - ry ** 2)            # ring_centre()'s binding rule; the sketch dimensions it
    M.check_value("ring centre x", rx, (CV, "RING_XY", 0))
    c = (rx, ry)
    # The hull is: boss bottom edge, a tangent line from the boss's far bottom corner to the ring, the ring's outside,
    # a tangent line down to the boss's near top corner, the boss face. That holds while the boss's far top corner is
    # inside the ring and the other three corners are outside it.
    inside = [math.hypot(px - rx, py - ry) < R for px, py in ((bx, bw), (bx, -bw), (x0, -bw), (x0, bw))]
    if inside != [True, False, False, False]:
        raise ValueError(f"tab_outline()'s hull has another shape now (corners inside the ring: {inside}); "
                         "update this mirror")

    with group("Plate: the outline round the pin boss and the ring (hull), 3.6 thick, edges chamfered 0.3  "
               "[tab_outline, extrude, chamfer, chamfer]"):
        s = Sketch(xy, "SK Tab outline (hull of boss and ring) + ring hole")
        A, B, Cn = s.point((x0, -bw, 0)), s.point((bx, -bw, 0)), s.point((x0, bw, 0))
        E = s.point((bx, 0, 0))                          # the bore's end point, where ring_centre() measures from
        t1 = min(_tangent_points((bx, -bw), c, R), key=lambda p: p[0])
        t2 = max(_tangent_points((x0, bw), c, R), key=lambda p: p[1])
        a1, a2 = math.atan2(t1[1] - ry, t1[0] - rx), math.atan2(t2[1] - ry, t2[0] - rx)
        if a2 > a1:                                      # the arc runs clockwise from t1 over the top to t2
            a2 -= 2 * math.pi
        am = (a1 + a2) / 2
        arc = s.arc3((t1[0], t1[1], 0), (rx + R * math.cos(am), ry + R * math.sin(am), 0), (t2[0], t2[1], 0))
        ends = sorted([arc.startSketchPoint, arc.endSketchPoint], key=lambda p: s._coord(p, "x"))
        p1, p2 = ends[0], ends[1]                        # t1 is the far-left end, t2 the near end
        s.line(A, B)
        l1 = s.line(B, p1)
        l2 = s.line(p2, Cn)
        s.line(Cn, A)
        s.tangent(arc, l1)
        s.tangent(arc, l2)
        s.at(A, "x", "TAB_X0")
        s.at(A, "y", "-BOSS_HALF")
        s.dist(B, A, "x", "TAB_GRIP")
        s.at(Cn, "y", "BOSS_HALF")
        s.radius(arc, "TAB_R_OUT")
        ctr = arc.centerSketchPoint
        s.at(ctr, "y", "RING_Y")
        s.align(E, B, "y")
        s.at(E, "y", "0 mm")
        s.dist(E, ctr, None, "RING_TO_BORE")
        s.circle(ctr, "RING_HOLE_D")
        s.done()
        f = C.extrude_sym(s.profiles(), "TAB_T", "new", "Plate 3.6 thick, centred on the pin axis [extrude]")
        body = f.bodies.item(0)
        body.name = "Pull tab"
        tz = mm("TAB_T") / 2
        M.chamfer(M.need(M.edges(body, M.at_z(-tz, 1e-3)), 5, "bed-side edges"), "TAB_CHAMFER",
                  "Bed-side chamfer 0.3 (elephant foot) [chamfer]")
        M.chamfer(M.need(M.edges(body, M.at_z(tz, 1e-3)), 5, "top edges"), "TAB_CHAMFER", "Top chamfer 0.3 [chamfer]")
        plate = s

    with group("Holes: the ring hole Ø4.5 and the pin bore (teardrop, roof up; the pin bottoms in it)  "
               "[make_cylinder, td_rod]"):
        disk = plate.profiles(lambda pr: pr.profileLoops.count == 1 and C.has_radii("RING_HOLE_D")(pr))
        C.extrude_through(disk, "cut", "Ring hole Ø4.5 [make_cylinder]")
        s = Sketch(yz, "SK Pin bore (teardrop, side view)")
        M.teardrop(s, "y", (0.0, 0.0), "TAB_BORE_D", at=s.o, roof=+1)
        s.done()
        C.extrude_span(s.profiles(), "TAB_X0 - TAB_GRIP", "TAB_X0 + BORE_RUN", "cut",
                       "Pin bore Ø2.0, blind [td_rod]", "x")


# ------------------------------------------------------------------ entry points
MAKERS = {"coupler": lambda: _body(False), "coupler_index": lambda: _body(True), "tab": _tab}
SOURCE_OF = {"coupler": "make_coupler(-1)", "coupler_index": "make_coupler(+1, plain=True)", "tab": "make_tab(-1)"}


def build(name):
    """Rebuild one design and save a new version."""
    sources()
    return M.build(FOLDER, name, MAKERS[name],
                   f"Real coupler_v2 {SOURCE_OF[name]} mirrored from build123d (study/real_history/coupler_v2)")


def open_saved(name):
    return M.open_saved(FOLDER, name)


VIEWS = {"coupler": ("iso", "front", "right", "iso_bottom"), "coupler_index": ("iso", "front", "right", "iso_bottom"),
         "tab": ("iso", "front", "right", "top")}


def shots(name):
    M.shots(name, VIEWS[name])
