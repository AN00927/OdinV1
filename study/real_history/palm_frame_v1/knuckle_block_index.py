"""Mirror of the REAL index knuckle block (cad/palm_frame_v1 index_block()) in Fusion: design `knuckle_block_index`.

build123d (cad/palm_frame_v1/palm_frame_v1.py + palm_layout_v0 + knuckle_block_v1 + params/) stays the source of
truth; this rebuilds the same printed part in Fusion with a readable timeline (Odinv1 / real_history / palm_frame_v1 /
knuckle_block_index, a new version each run), in the frame of cad/palm_frame_v1/export/knuckle_block_index.step (the
block's own frame, as knuckle_block_v1: MCP pin = X axis, finger +Y, back of the hand +Z).

What index_block() does, and the timeline here, in the same order:
1. knuckle_block_v1's profile minus all its block_tools() except insert_0: the knuckle block mirror's own builder
   (study/real_history/knuckle_block_v1, make(skip={"insert_0"})), so its cuts are not copied here.
2. minus screw2_pilot(): the M2 second screw's pilot with a 118 deg drill point (one revolve of a half section).
3. minus the thumb's clearance cut (palm_layout_v0.thumb_clearance_cut()) and the service-loop room (service_loop()),
   moved into the block frame (block_loc("index").inverse(), a pure move by the index MCP pin's position):
   - the carrier hub (a cylinder on the swing axis, the same at every swing angle);
   - at each of the 27 swing steps from the opposed stop -2 deg to the lateral stop (swing_phis()): the carrier's
     MCP fork lugs, the sector disc and the knuckle box, all grown by ENVELOPE_GROW. The fork frame at any swing
     angle is the first step's frame turned about the swing axis, so here the first step is drawn once and turned by
     a circular pattern about the swing axis: same count and angles as the source;
   - the knuckle's 0-60 deg flexion sweep (two boxes + four corner sectors, knuckle_sweep_phi()) at the opposed stop
     -2, 0, +2 deg and at the lateral stop: drawn once, then two patterns about the swing axis;
   - the service-loop room (an annular sector round the hub). It is 2.4 mm clear of the block today, so it cuts
     nothing; it is kept so the cut stays the source's own, whatever params change.
   The tool bodies are cut from the block in one combine.

Where the numbers come from: as every mirror (study/real_history/README.md). The thumb's tilted frame (swing axis,
the fork at the first swing step) is placed by locked sketch points computed at run time from params' thumb_frame()
(as the study hand's thumb, study/simple_hand/fusion/thumb_geom.py): Fusion can't dimension points off a sketch
plane. Every sketch on the tilted planes is dimensioned from those points. The run stops if any source function or
frame this mirror follows changes (source hashes below), or if a value differs from the source's.

Run inside Fusion with the loader in study/real_history/README.md: mirror_all.run(["palm_frame_v1"]).
"""

import importlib
import math

import adsk.core

import _common as C
import _mirror as M
from _common import Sketch, group, mm, param, vadd, vcross, vdot, vunit
from _mirror import cad

FOLDER = "palm_frame_v1"
NAME = "knuckle_block_index"
REPO = M.REPO
PF_SRC = M.cad_path("palm_frame_v1", "palm_frame_v1.py")
PL_SRC = M.cad_path("palm_layout_v0", "palm_layout_v0.py")
TR_SRC = M.cad_path("thumb_rig_v0", "thumb_rig_v0.py")
TV_SRC = M.cad_path("thumb_v1", "thumb_v1.py")
F1_SRC = M.cad_path("finger_v1", "finger_v1.py")
TRT_SRC = REPO + r"\research\calcs\tendon_routes.py"
PF, PL, TR, F1, TRT = "palm_frame_v1.py", "palm_layout_v0.py", "thumb_rig_v0.py", "finger_v1.py", "tendon_routes.py"

# Source hashes (_mirror.source_hash: the code of each function or assignment, comments and spacing aside) of
# everything this mirror follows. If one changes the run stops: check the mirror against it, then paste the new hash.
SOURCES = {
    (PF_SRC, "index_block"): "97aba42a9fc3",
    (PF_SRC, "screw2_pilot"): "108f9dcc7ae1",
    (PF_SRC, "service_loop"): "2dd410cdebcf",
    (PF_SRC, "LOOP_PSI"): "97d50b082196",
    (PF_SRC, "INDEX_NO_INSERT"): "4c0ca5620da3",
    (PL_SRC, "thumb_clearance_cut"): "ff206ae126c6",
    (PL_SRC, "carrier_envelope"): "942bf7ce80d3",
    (PL_SRC, "knuckle_box"): "4ac4cb022fb7",
    (PL_SRC, "knuckle_sweep_phi"): "947e3f54076c",
    (PL_SRC, "swing_phis"): "ed8daae43492",
    (PL_SRC, "thumb_fork_loc"): "9b4fab8e724e",
    (PL_SRC, "ax_cyl"): "537304af860f",
    (PL_SRC, "block_loc"): "07ce49f321fc",
    (PL_SRC, "U"): "abec7a7b2776",
    (PL_SRC, "P0"): "df810268f89b",
    (PL_SRC, "DS"): "f6180956bcfe",
    (PL_SRC, "AX"): "6be65780af06",
    (PL_SRC, "PHI"): "01549ccb16aa",
    (TR_SRC, "_sector_x"): "65122452ab85",
    (TR_SRC, "perp"): "5627a930f0f5",
    (TR_SRC, "U"): "abec7a7b2776",
    (TR_SRC, "DS"): "76fae458d28e",
    (TV_SRC, "ann_sector"): "65e3b79e521a",
    (TV_SRC, "AX"): "3f586c40264b",
    (F1_SRC, "x_cyl"): "1ab500044537",
    (TRT_SRC, "mcp_pin"): "d460c5af3968",
}


def _kb():
    """The knuckle block mirror (its builder makes step 1)."""
    return importlib.reload(importlib.import_module("knuckle_block_v1.knuckle_block_v1"))


def sources():
    """Read the build123d constants (the knuckle block's first, through its own sources(), which also checks its cut
    list) and stop if anything this mirror follows changed."""
    kb = _kb()
    kb.sources()
    M.load([(F1, F1_SRC, {}, False), (TR, TR_SRC, {}, False), (TRT, TRT_SRC, {}, False),
            (PL, PL_SRC, {"F": F1, "TR": TR, "TRT": TRT}, True), (PF, PF_SRC, {"PL": PL, "TR": TR}, False)], keep=True)
    M.check_sources(SOURCES)
    if M.SRC[PF]["INDEX_NO_INSERT"] != 0:
        raise ValueError("palm_frame_v1.INDEX_NO_INSERT is no longer 0 (insert_0): update this mirror")
    return kb


# ------------------------------------------------------------------ the thumb's frame (plain maths on params)
def frame():
    """Swing axis, psi-0 direction and the fork frame at the first swing step, in the BLOCK frame (mm): the source's
    thumb_fork_loc(phi0) and AX, moved by block_loc('index').inverse()."""
    P = C.P
    phis = M.SRC[PL]["swing_phis"]()
    slot = M.SRC[TRT]["SLOT"]["index"]
    pin = (P.RADIAL * slot * P.FINGER_PITCH, P.MCP_Y + P.MCP_Y_OFFSETS["index"], P.MCP_PIN_DORSAL_OFFSET)
    tf = P.thumb_frame(phi=phis[0])
    u = vunit(P.thumb_frame("opposed")["u"])                 # PL.U (the same at every swing angle)
    if max(abs(a - b) for a, b in zip(u, vunit(tf["u"]))) > 1e-12:
        raise ValueError("thumb_frame()'s swing axis now depends on phi: update this mirror")
    zdn = (0.0, 0.0, -1.0)
    ds = vunit(vadd(zdn, u, -vdot(zdn, u)))                  # TR.DS = perp(-Z, U): AX's x (psi 0)
    fx = vunit(tf["pin"])
    fz = vunit(vcross(fx, tf["open_dir"]))                   # Plane(x_dir=pin, z_dir=pin x open_dir)
    fy = vcross(fz, fx)

    def b(p):                                                # hand frame -> block frame
        return vadd(p, pin, -1.0)
    return dict(phis=phis, pin=pin, u=u, ds=ds, dy=vcross(u, ds), P0=b(P.THUMB_PIVOT), M0=b(tf["mcp"]),
                fx=fx, fy=fy, fz=fz)


def fork_at(phi):
    """MCP pin centre and pin axis (block frame) at swing angle phi, straight from thumb_frame() (pattern check)."""
    P = C.P
    fr = frame()
    tf = P.thumb_frame(phi=phi)
    return vadd(tf["mcp"], fr["pin"], -1.0), vunit(tf["pin"])


# ------------------------------------------------------------------ parameters
def _check(fname, value, what, unit="mm"):
    got = M._value(fname, unit)
    if abs(got - value) > 1e-6:
        raise ValueError(f"{fname} = {got:.6f} but the source's {what} = {value:.6f}: update this mirror")


def _parameters(fr):
    S = M.SRC
    g = S[TR]["ENVELOPE_GROW"]
    for n in ("THUMB_SECTOR_R", "THUMB_HUB_R", "THUMB_BOSS_FACE_T", "THUMB_HUB_END_T", "HUB_SERVICE_LOOP"):
        param(n)
    for n in ("THUMB_PHI_OPPOSED", "THUMB_PHI_LATERAL"):
        param(n, unit="deg")
    param("THUMB_ROM_MCP", key=1, as_name="THUMB_MCP_FLEX_MAX", unit="deg")
    param("INDEX_BLOCK_SCREW2", key=0, as_name="SCREW2_X")
    param("INDEX_BLOCK_SCREW2", key=1, as_name="SCREW2_Y")
    param("SCREW_PILOT", key="M2")
    local = C.local
    # the M2 pilot (palm_frame_v1.py screw2_pilot)
    cad("M2_PILOT_LEN", (PF, "M2_PILOT_LEN"), "M2 pilot: straight this far up from the notch face")
    cad("M2_POINT_ANGLE", (PF, "M2_POINT_ANGLE"), "M2 pilot's drill point (included angle)", unit="deg")
    local("M2_RUNIN", "0.01 mm", "palm_frame_v1.py screw2_pilot(): the pilot starts 0.01 below the notch face", tag="CAD")
    # the thumb's clearance cut (palm_layout_v0.py / thumb_rig_v0.py)
    cad("ENVELOPE_GROW", (TR, "ENVELOPE_GROW"), "clearance cut into the palm round every thumb part")
    cad("SWING_STEP", (PL, "SWING_STEP"), "the carrier's swing is cut in steps of at most this", unit="deg")
    cad("SWING_ADJ", (PL, "ADJ"), "the opposed stop is adjustable +-this (set screw)", unit="deg")
    cad("SECTOR_DISC_R", (PL, "SECTOR_DISC_R"), "tendon sector disc on the thumb's first link (groove flanks)",
        "THUMB_SECTOR_R + 1 mm")
    local("KNUCKLE_REACH", "18 mm", "palm_layout_v0.py knuckle_box() / knuckle_sweep_phi(): the thumb link's first "
          "18 mm (reach=18.0 default)", tag="CAD")
    local("HUB_GAP", "0.3 mm", "palm_layout_v0.py carrier_envelope() / palm_frame_v1.py service_loop(): the hub "
          "starts 0.3 off the thenar module's face", tag="CAD")
    local("LOOP_INSET", "0.01 mm", "palm_frame_v1.py service_loop(): starts 0.01 inside the hub clearance", tag="CAD")
    cad("LOOP_PSI0", (PF, "LOOP_PSI", 0), "service-loop room: from this angle round the swing axis (psi)", unit="deg")
    cad("LOOP_PSI1", (PF, "LOOP_PSI", 1), "service-loop room: to this angle (the hub's open side)", unit="deg")
    local("LUG_CUT_R", "R_LUG_BASE + ENVELOPE_GROW", "carrier envelope: the fork lugs' round ends, grown", tag="CAD")
    _check("LUG_CUT_R", S[F1]["R_LUG_BASE"] + g, "finger_v1 R_LUG_BASE + ENVELOPE_GROW")
    local("LUG_CUT_W", "FINGER_W_BASE + 2 * ENVELOPE_GROW", "carrier envelope: lugs' and knuckle's width, grown",
          tag="CAD")
    _check("LUG_CUT_W", S[F1]["W1"] + 2 * g, "finger_v1 W1 + 2 ENVELOPE_GROW")
    local("DISC_CUT_R", "SECTOR_DISC_R + ENVELOPE_GROW", "carrier envelope: sector disc, grown", tag="CAD")
    local("DISC_CUT_W", "TONGUE_W + 2 * ENVELOPE_GROW", "carrier envelope: sector disc's width (the tongue), grown",
          tag="CAD")
    _check("DISC_CUT_W", S[F1]["TONGUE_W"] + 2 * g, "finger_v1 TONGUE_W + 2 ENVELOPE_GROW")
    local("KN_Z0", "-MCP_PIN_DORSAL_OFFSET - FINGER_D_BASE / 2 - ENVELOPE_GROW", "knuckle box: palm side of the "
          "thumb's first link, grown (Z_MID1 - D1 / 2 - g)", tag="CAD")
    _check("KN_Z0", S[F1]["Z_MID1"] - S[F1]["D1"] / 2 - g, "finger_v1 Z_MID1 - D1/2 - ENVELOPE_GROW")
    local("KN_Z1", "Z_TOP + ENVELOPE_GROW", "knuckle box: back of the thumb's first link, grown", tag="CAD")
    _check("KN_Z1", S[F1]["Z_TOP"] + g, "finger_v1 Z_TOP + ENVELOPE_GROW")
    local("HUB_CUT_R", "THUMB_HUB_R + ENVELOPE_GROW", "carrier hub, grown", tag="CAD")
    _check("HUB_CUT_R", S[PL]["HUB_R"] + g, "palm_layout_v0 HUB_R + ENVELOPE_GROW")
    local("HUB_T0", "THUMB_BOSS_FACE_T + HUB_GAP - ENVELOPE_GROW", "hub clearance starts here along the swing axis",
          tag="CAD")
    local("HUB_T1", "THUMB_HUB_END_T + ENVELOPE_GROW", "hub clearance ends here along the swing axis", tag="CAD")
    local("LOOP_R0", "HUB_CUT_R - LOOP_INSET", "service-loop room: inner radius", tag="CAD")
    local("LOOP_R1", "HUB_CUT_R + HUB_SERVICE_LOOP", "service-loop room: outer radius", tag="CAD")
    local("SWING_LO", "THUMB_PHI_OPPOSED - SWING_ADJ", "first swing step: the opposed stop at its -2 deg setting",
          unit="deg", tag="CAD")
    local("SWING_SPAN", "THUMB_PHI_LATERAL - SWING_LO", "the carrier swings this far, stop to stop", unit="deg",
          tag="CAD")
    local("SWING_STEPS", "ceil(SWING_SPAN / SWING_STEP)", "palm_layout_v0.py swing_phis(): equal steps of at most "
          "SWING_STEP (the swing is cut at SWING_STEPS + 1 angles)", unit="", tag="CAD")
    phis = fr["phis"]
    _check("SWING_LO", phis[0], "swing_phis()[0]", "deg")
    _check("SWING_SPAN", phis[-1] - phis[0], "swing_phis() span", "deg")
    _check("SWING_STEPS", len(phis) - 1, "len(swing_phis()) - 1", "")
    for a, b in zip(phis, phis[1:]):
        if abs((b - a) - (phis[-1] - phis[0]) / (len(phis) - 1)) > 1e-9:
            raise ValueError("swing_phis() are no longer equally spaced: update this mirror")


# ------------------------------------------------------------------ sketch helpers on the tilted planes
def _lines(s, pts, closed=True):
    """Lines through sketch points (no automatic horizontal/vertical: these sketches are tilted)."""
    n = len(pts) if closed else len(pts) - 1
    return [s.line3d(pts[i], pts[(i + 1) % len(pts)]) for i in range(n)]


def _pick_end(arc, start):
    """The arc's end point that is not `start` (an existing sketch point)."""
    a, b = arc.startSketchPoint, arc.endSketchPoint
    g = start.geometry
    return b if a.geometry.distanceTo(g) < b.geometry.distanceTo(g) else a


def _profiles(s, inside, tol=1e-3):
    return C.profiles_inside(s, lambda p: inside(p, tol))


def body_pattern(bodies, axis, qty_expr, angle_expr, name):
    col = adsk.core.ObjectCollection.create()
    for b in bodies:
        col.add(b)
    feats = C.root().features.circularPatternFeatures
    inp = feats.createInput(col, axis)
    inp.quantity = C.VI(qty_expr)
    inp.totalAngle = C.VI(angle_expr)
    inp.isSymmetric = False
    f = feats.add(inp)
    f.name = name
    return f


# ------------------------------------------------------------------ the build
def build(name=NAME):
    kb = sources()
    return M.build(FOLDER, name, lambda: _build(kb),
                   "Real palm_frame_v1 index_block() mirrored from build123d (study/real_history/palm_frame_v1)")


def _build(kb):
    rt = C.root()
    # 1 ------------------------------------------------------------------ the knuckle block without insert_0
    kb.make(skip={"insert_0"}, body_name="Knuckle block index")
    block = rt.bRepBodies.item(0)
    fr = frame()
    _parameters(fr)

    # 2 ------------------------------------------------------------------ the M2 second screw's pilot
    with group("Second screw: M2 pilot from the notch face, 118° drill point  [screw2_pilot]"):
        pl = C.plane_at("x", "SCREW2_X", "Plane x = M2 screw axis")
        s = Sketch(pl, "SK M2 pilot half section (revolved about the screw axis)")
        x2, y2, z0 = mm("SCREW2_X"), mm("SCREW2_Y"), mm("Z_NOTCH")
        r, L = mm("SCREW_PILOT_M2") / 2, mm("M2_PILOT_LEN")
        h = r / math.tan(C.ev("M2_POINT_ANGLE / 2", "deg"))      # ev(.., "deg") gives radians
        pa = s.point((x2, y2, z0 - mm("M2_RUNIN")))
        pb = s.point((x2, y2 + r, z0 - mm("M2_RUNIN")))
        pc = s.point((x2, y2 + r, z0 + L))
        pd = s.point((x2, y2, z0 + L + h))
        s.line(pa, pb)
        s.line(pb, pc)
        cone = s.line(pc, pd)
        axis = s.line(pd, pa)
        s.at(pa, "y", "SCREW2_Y")
        s.at(pa, "z", "Z_NOTCH - M2_RUNIN")
        s.dist(pa, pb, "y", "SCREW_PILOT_M2 / 2")
        s.at(pc, "z", "Z_NOTCH + M2_PILOT_LEN")
        s.angle(cone, axis, "M2_POINT_ANGLE / 2", (x2, y2 + r / 2, z0 + L + h + 1))
        s.done()
        C.revolve(s.profiles(), axis, "cut", "M2 pilot Ø1.6 × 6 + drill point [screw2_pilot]")

    # 3 ------------------------------------------------------------------ the thumb's frame
    P0, u, ds, dy = fr["P0"], fr["u"], fr["ds"], fr["dy"]
    M0, fx, fy, fz = fr["M0"], fr["fx"], fr["fy"], fr["fz"]
    with group("Thumb frame: swing axis and the thumb's MCP fork at the first swing step (opposed stop −2°), "
               "locked points from params thumb_frame()  [AX, thumb_fork_loc]"):
        s = Sketch(rt.xYConstructionPlane, "SK Thumb frame (locked points from thumb_frame(), block frame)")
        pP0 = s.fixed_point(P0)
        pU = s.fixed_point(vadd(P0, u, 10.0))
        pDS = s.fixed_point(vadd(P0, ds, 10.0))
        pM0 = s.fixed_point(M0)
        pFY = s.fixed_point(vadd(M0, fy, 10.0))
        pFZ = s.fixed_point(vadd(M0, fz, 10.0))
        l_axis = s.line3d(pP0, pU)
        l_ds = s.line3d(pP0, pDS)
        l_fy = s.line3d(pM0, pFY)
        l_fz = s.line3d(pM0, pFZ)
        for ln in (l_axis, l_ds, l_fy, l_fz):
            ln.isConstruction = True
        s.done()
        ai = rt.constructionAxes.createInput()
        ai.setByTwoPoints(pP0, pU)
        swing = rt.constructionAxes.add(ai)
        swing.name = "Swing axis (u through THUMB_PIVOT)"
        pi = rt.constructionPlanes.createInput()
        pi.setByDistanceOnPath(l_axis, C.VI("0"))
        hub_plane = rt.constructionPlanes.add(pi)
        hub_plane.name = "Plane square to the swing axis at the pivot"
        fork_plane = C.plane_3pts(pM0, pFY, pFZ, "Fork plane at the first swing step (square to the thumb's MCP pin)")

    def fork_pt(y, z):
        return vadd(vadd(M0, fy, y), fz, z)

    def fork_yz(p):
        d = vadd(p, M0, -1.0)
        return vdot(d, fy), vdot(d, fz)

    z0, z1, reach = mm("KN_Z0"), mm("KN_Z1"), mm("KNUCKLE_REACH")
    corners = [(0.0, z0), (reach, z0), (reach, z1), (0.0, z1)]
    in_rect = lambda p, t: (lambda y, z: -t <= y <= reach + t and z0 - t <= z <= z1 + t)(*fork_yz(p))

    def box_rect(s, O, Yr, Zr):
        """The knuckle box (fork frame y 0..REACH, z KN_Z0..KN_Z1): each corner dimensioned from the fork's y and z
        lines."""
        pts = [s.point(fork_pt(y, z)) for y, z in corners]
        _lines(s, pts)
        for p, (y, z) in zip(pts, corners):
            s.off(p, Zr, "KNUCKLE_REACH" if y else "0 mm")
            s.off(p, Yr, "KN_Z0" if z < 0 else "KN_Z1")
        return pts

    def refs(s):
        return s.ref(pM0), s.ref(l_fy), s.ref(l_fz)

    # 4 ------------------------------------------------------------------ hub and service loop (round the swing axis)
    nrm = C.sketch_normal  # (sketch normal = the plane's, either way along u)
    with group("Carrier hub clearance: Ø17.2 on the swing axis, the same at every swing angle  [carrier_envelope hub]"):
        s = Sketch(hub_plane, "SK Hub clearance (square to the swing axis)")
        O = s.ref(pP0)
        s.circle(O, "2 * HUB_CUT_R")
        s.done()
        n = nrm(s.sk)
        along = n.x * u[0] + n.y * u[1] + n.z * u[2] > 0
        C.extrude_from(s.profiles(), "HUB_T0" if along else C.negate("HUB_T0"), "HUB_T1 - HUB_T0", "new",
                       "Hub clearance (tool) [carrier_envelope hub]", u)
    with group("Service-loop room round the hub's open side (2.4 mm clear of the block: cuts nothing today)  "
               "[service_loop]"):
        s = Sketch(hub_plane, "SK Service-loop room (square to the swing axis)")
        O = s.ref(pP0)
        Dr = s.ref(l_ds)
        r0, r1 = mm("LOOP_R0"), mm("LOOP_R1")
        a0, a1 = (math.radians(M.SRC[PF]["LOOP_PSI"][i]) for i in (0, 1))
        am = (a0 + a1) / 2

        def at(r, a):
            return vadd(vadd(P0, ds, r * math.cos(a)), dy, r * math.sin(a))
        qa0, qa1, qb0, qb1 = (s.point(at(r, a)) for r, a in ((r0, a0), (r1, a0), (r0, a1), (r1, a1)))
        inner = s.arc3(qa0, at(r0, am), qb0)
        outer = s.arc3(qa1, at(r1, am), qb1)
        la = s.line3d(qa0, qa1)
        lb = s.line3d(qb0, qb1)
        s.coincident(inner.centerSketchPoint, O)
        s.coincident(outer.centerSketchPoint, O)
        s.radius(inner, "LOOP_R0")
        s.radius(outer, "LOOP_R1")
        s.coincident(O, la)
        s.coincident(O, lb)
        s.angle(la, Dr, "-LOOP_PSI0", at(r0 / 2, a0 / 2))
        s.angle(lb, Dr, "LOOP_PSI1 - 180 deg", at(r0 / 2, (a1 + math.pi) / 2))
        s.done()
        C.extrude_from(s.profiles(), "HUB_T0" if along else C.negate("HUB_T0"), "HUB_T1 - HUB_T0", "new",
                       "Service-loop room (tool) [service_loop]", u)

    # 5 ------------------------------------------------------------------ the carrier at every swing step
    with group("Carrier: MCP fork lugs, sector disc and knuckle box (grown 0.6), turned stop to stop in "
               "SWING_STEPS + 1 = 27 steps  [carrier_envelope, knuckle_box, swing_phis]"):
        s = Sketch(fork_plane, "SK Carrier at the first swing step (fork plane)")
        O, Yr, Zr = refs(s)
        s.circle(O, "2 * LUG_CUT_R")
        s.circle(O, "2 * DISC_CUT_R")
        box_rect(s, O, Yr, Zr)
        s.done()
        rl, rd = mm("LUG_CUT_R"), mm("DISC_CUT_R")
        dist = lambda p: math.hypot(*fork_yz(p))
        lug_box = _profiles(s, lambda p, t: dist(p) <= rl + t or in_rect(p, t))
        disc = _profiles(s, lambda p, t: dist(p) <= rd + t)
        f1 = C.extrude_sym(lug_box, "LUG_CUT_W", "new", "Fork lugs + knuckle box (tool) [x_cyl R_LUG_BASE, knuckle_box]")
        f2 = C.extrude_sym(disc, "DISC_CUT_W", "new", "Sector disc (tool) [x_cyl SECTOR_DISC_R]")
        b1, b2 = f1.bodies.item(0), f2.bodies.item(0)
        b1.name, b2.name = "Carrier lugs + knuckle box (tool)", "Carrier sector disc (tool)"
        pat = body_pattern([b1, b2], swing, "SWING_STEPS + 1", "SWING_SPAN",
                           "Carrier turned stop to stop: SWING_STEPS + 1 steps over SWING_SPAN [swing_phis]")
        _check_pattern(pat, fr["phis"][-1], rl)

    # 6 ------------------------------------------------------------------ the knuckle's flexion sweep
    with group("Knuckle flexion 0–60°: two boxes + four corner sectors, at the opposed stop −2°, 0, +2° and at "
               "the lateral stop  [knuckle_sweep_phi]"):
        s = Sketch(fork_plane, "SK Knuckle flexion sweep at the first swing step (fork plane)")
        O, Yr, Zr = refs(s)
        r0pts = box_rect(s, O, Yr, Zr)
        c = C.ev("THUMB_MCP_FLEX_MAX", "deg")                       # radians

        def rot(y, z, a):                                  # Rot(-a) about the pin axis: +y turns toward -z
            return y * math.cos(a) + z * math.sin(a), -y * math.sin(a) + z * math.cos(a)
        rpts = [s.point(fork_pt(*rot(y, z, c))) for y, z in corners]
        bot, far, top, edge0 = _lines(s, rpts)
        s.perpendicular(bot, far)
        s.perpendicular(far, top)
        s.perpendicular(top, edge0)
        s.coincident(O, edge0)
        s.angle(edge0, Zr, "THUMB_MCP_FLEX_MAX", fork_pt(*rot(0.0, 3.0, c / 2)))
        s.offset(edge0, far, "KNUCKLE_REACH")
        s.offset(bot, O, C.negate("KN_Z0"))
        s.offset(top, O, "KN_Z1")
        # each corner of the box sweeps a sector about the pin: from the turned box's corner to the box's corner
        for k, (y, z) in enumerate(corners):
            on = far if y else edge0
            arc = s.arc3(r0pts[k], fork_pt(*rot(y, z, c / 2)), fork_pt(*rot(y, z, c)))
            s.coincident(arc.centerSketchPoint, O)
            s.coincident(_pick_end(arc, r0pts[k]), on)
        s.done()
        f = C.extrude_sym(s.profiles(), "LUG_CUT_W", "new", "Flexion sweep 0–60° (tool) [knuckle_sweep_phi]")
        sw = f.bodies.item(0)
        sw.name = "Knuckle flexion sweep (tool)"
        body_pattern([sw], swing, "3", "2 * SWING_ADJ", "Flexion sweep at the opposed stop and +2° [knuckle_sweep_phi]")
        body_pattern([sw], swing, "2", "SWING_SPAN", "Flexion sweep at the lateral stop [knuckle_sweep_phi]")

    # 7 ------------------------------------------------------------------ cut
    tools = adsk.core.ObjectCollection.create()
    n_tools = 0
    for i in range(rt.bRepBodies.count):
        b = rt.bRepBodies.item(i)
        if b != block:
            tools.add(b)
            n_tools += 1
    want = 2 + 2 * len(fr["phis"]) + 4
    if n_tools != want:
        raise RuntimeError(f"expected {want} tool bodies (hub, loop, 2 x {len(fr['phis'])} carrier steps, 4 sweeps), "
                           f"found {n_tools}")
    inp = rt.features.combineFeatures.createInput(block, tools)
    inp.operation = C.OPS["cut"]
    inp.isKeepToolBodies = False
    cf = rt.features.combineFeatures.add(inp)
    cf.name = "Thumb clearance cut: every tool above cut from the block [thumb_clearance_cut, service_loop]"
    if rt.bRepBodies.count != 1:
        raise RuntimeError(f"{rt.bRepBodies.count} bodies after the cut (expected the block alone)")
    swing.isLightBulbOn = False                  # keep the axis out of the pictures (the sketches and planes are hidden)
    C.own_count(verbose=False)


def _check_pattern(pat, phi_hi, r_lug):
    """The pattern turns the right way: one of its bodies has the lug cylinder on thumb_frame(phi_hi)'s MCP pin."""
    m, ax = fork_at(phi_hi)
    for i in range(pat.bodies.count):
        b = pat.bodies.item(i)
        for j in range(b.faces.count):
            g = b.faces.item(j).geometry
            if g.surfaceType != adsk.core.SurfaceTypes.CylinderSurfaceType or abs(g.radius * 10 - r_lug) > 1e-6:
                continue
            a = (g.axis.x, g.axis.y, g.axis.z)
            o = (g.origin.x * 10, g.origin.y * 10, g.origin.z * 10)
            d = vadd(o, m, -1.0)
            off = vadd(d, ax, -vdot(d, ax))
            if math.sqrt(vdot(vcross(a, ax), vcross(a, ax))) < 1e-9 and math.sqrt(vdot(off, off)) < 1e-6:
                return
    raise RuntimeError("the carrier pattern does not reach the lateral stop's MCP pin (wrong way round the axis?)")


# ------------------------------------------------------------------ checks, export, pictures
def open_saved(name=NAME):
    return M.open_saved(FOLDER, name)


def shots(name=NAME):
    """iso, front, right, and the thumb's clearance cut seen from the thumb side, the rear and the palm side."""
    M.shots(name, ("iso", "front", "right"))
    M.shot_from(name, "thumb_cut", (-1.0, -0.7, -0.8))
