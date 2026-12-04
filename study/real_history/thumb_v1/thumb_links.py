"""Mirror of the thumb's links and pulley (cad/thumb_v1) in Fusion: designs `thumb_proximal`, `thumb_distal`, `thumb_pulley`.

build123d (cad/thumb_v1/thumb_v1.py + cad/finger_v2 + params/) stays the source of truth; this rebuilds the same printed
parts in Fusion with a readable timeline (Odinv1 / real_history / thumb_v1 / <design>, a new version each run).

The STEP files (cad/thumb_v1/export/thumb_proximal.step, thumb_distal.step, thumb_pulley.step) are in the HAND frame with the
thumb at its opposed stop (Thumb.at(0.0): `sl * FL * link`, sl = the identity at dphi 0, FL = thumb_fork_loc(PHI_OPP)). Each
part is drawn in its own natural frame, as finger_v2's mirrors are (MCP or PIP pin = the X axis through the origin, the thumb
along +Y, +Z its back), and the last group of every design moves the body into the hand frame (thumb_frame.py).

- thumb_proximal = make_proximal(): finger_v2's proximal at the thumb length with the finger's cord cuts left out
  (finger_v2.make_proximal(l_prox="THUMB_L_PROX", skip=PROX_CORD_KEYS)), then the thumb's own cuts, in the source's order: the
  offset MCP cord lane, its 45 deg ramp and M2 clamp, the IP lane and its clamp (proximal_cord_tools()), the pulley slot, and the
  IP rest-stop screw's pilot hole (ip_screw_cut(), a hole whose axis is tilted in all three axes).
- thumb_distal = make_distal() = finger_v2.make_distal(l_mid=L_MID, l_tip=L_TIP, dip=0.0, y_clamp=Y_CLAMP_DIST), drawn in its PIP
  pin frame, moved onto the proximal's PIP pin (pose(): Pos(0, L_PROX, Z_PIP)) and then into the hand frame.
- thumb_pulley = make_pulley(): a disc with a 90 deg V groove, revolved about the MCP pin.
The pins, the clamp screws, the IP set screw and the PTFE liners are bought parts: left out.

Numbers: params/ values keep their names and tags; constants of thumb_v1.py are READ from it ([CAD]); computed values are Fusion
expressions checked against the source's value; the few inline numbers are [CAD] parameters naming where they come from. The
run stops if any function this mirror follows changes (SOURCE_HASHES, and thumb_frame.FRAME_SOURCES for the frame) or if
proximal_cord_tools() gains or loses a cut.

Run inside Fusion with the loader in study/real_history/README.md: mirror_all.run(["thumb_v1"]).
"""

import math

import _common as C
import _mirror as M
import mirror_all
from _common import Sketch, group, mm, param
from _mirror import cad, check_same
from thumb_v1 import thumb_frame as TF

FOLDER = "thumb_v1"
DESIGNS = ("thumb_proximal", "thumb_distal", "thumb_pulley")
TV = "thumb_v1.py"
FV = "finger_v2.py"
TV_SRC = M.cad_path("thumb_v1", TV)

PROX_THUMB_KEYS = ("mcp_lane", "mcp_ramp", "ip_lane", "mcp_clamp", "ip_clamp")      # proximal_cord_tools(), in its order

# Short hashes of the code of every function / assignment of cad/thumb_v1/thumb_v1.py this mirror follows
# (_mirror.source_hash). If one changes the run stops: check the mirror against the new code, then store the new hash.
# (Plain numbers such as Y_CLAMP_MCP are checked by value instead: cad().)
SOURCE_HASHES = {
    "make_proximal": "b9213a718959", "make_distal": "d9d8c52959c5", "make_pulley": "397c95ac6372",
    "proximal_cord_tools": "414aa783f3e2", "ip_screw_axis": "db59f816bcd3", "ip_screw_cut": "ad9fc9cfedb5",
    "box": "f6b439720564", "L_PROX": "7026d55810c6", "L_MID": "9a890b872aa9", "L_TIP": "51b70267bb9b",
    "PULLEY_W": "ff15b8bab5e7", "PULLEY_RIM": "0f05c9877eac", "PULLEY_SLOT_W": "e76351b2045d",
    "PULLEY_SLOT_R": "fcf4b0097be4", "CORD_X": "f82bbf4dc8a9", "Z_CORD": "91078ee7bb76",
    "PULLEY_BORE": "97ed6a983343", "PULLEY_V_BOTTOM": "4eb6067a78e7",
}


def finger():
    """The finger_v2 mirror module (its builders make the links' common part)."""
    return mirror_all.module("finger_v2")


def sources():
    """Read finger_v2.py's and thumb_v1.py's constants and stop if the code this mirror follows changed. Returns the
    finger_v2 mirror module."""
    fv = finger()
    fv.sources()                                     # loads finger_v2.py (clears what was loaded) and checks its hashes
    M.load([(TV, TV_SRC, {"F": FV}, False)], keep=True)
    M.check_keys(TV_SRC, "proximal_cord_tools", PROX_THUMB_KEYS)
    M.check_sources({(TV_SRC, n): h for n, h in SOURCE_HASHES.items()})
    TF.check_frame_source()
    return fv


def _inline(name, value, why, unit="mm"):
    """A number written inline in a build function of thumb_v1.py: a [CAD] parameter naming where it is from."""
    return C.local(name, f"{float(value)!r} {unit}" if unit else repr(float(value)), why, unit=unit, tag="CAD")


def _derived(name, expr, why, unit="mm"):
    """A value thumb_v1.py computes: a [CAD] parameter written as the formula (its relation shows in Fusion)."""
    return C.local(name, expr, why, unit=unit, tag="CAD")


def _agree(what, got, want):
    if abs(got - float(want)) > 1e-6:
        raise ValueError(f"{what} = {got:.6f} but the source's formula gives {float(want):.6f}: update this mirror")


# ------------------------------------------------------------------ the thumb's frames
def fork():
    return TF.fork_frame()


def _check_fork_frame():
    """The opposed stop the exports are in: the mirror's PHI_OPP is the source's."""
    _agree("THUMB_PHI_OPPOSED", C.P.THUMB_PHI_OPPOSED, M.SRC[TV]["PHI_OPP"])


def _place_group(bodies, what, extra=None):
    """The last group of a design: its body moved from its own frame into the hand frame (the STEP's frame)."""
    fr = fork()
    with group(f"Placed in the hand frame, the thumb at the opposed stop (the STEP's frame): {what}  [thumb_fork_loc, Thumb.at]"):
        if extra:
            extra()
        TF.frame_sketch(fr, "SK Thumb fork frame (locked points from thumb_frame(), hand frame)")
        TF.place(bodies, fr, f"Move {what} into the hand frame [FL]")


# ------------------------------------------------------------------ thumb_proximal
def _lengths():
    for n in ("THUMB_L_PROX", "THUMB_L_MID", "THUMB_L_DIST"):
        param(n)


def _cord_parameters():
    """proximal_cord_tools(): the thumb's own cord lane, ramp and clamp numbers."""
    S = M.SRC
    param("THUMB_MCP_CORD_X")
    check_same("THUMB_MCP_CORD_X", (TV, "CORD_X"))
    check_same("Z_CORD", (TV, "Z_CORD"))
    cad("THUMB_Y_CLAMP_MCP", (TV, "Y_CLAMP_MCP"), "thumb proximal: the MCP cord clamp (M2, on the offset cord lane)")
    cad("THUMB_Y_CLAMP_IP", (TV, "Y_CLAMP_IP"), "thumb proximal: the IP cord clamp (M2, on the centreline)")
    cad("THUMB_MCP_LANE_Y0", (TV, "MCP_LANE_Y0"), "the MCP lane starts here (a 45 deg ramp up to the back behind it)")
    _inline("RAMP_OVER", 0.3, "thumb_v1.py proximal_cord_tools(): the ramp's top edge is 0.3 above the back face, and its "
            "45 deg line is extended by the same 0.3 (ramp = [(y0, Z_CORD), (y0 - h - 0.3, Z_TOP + 0.3), ...])")
    _inline("RAMP_RUN", 0.01, "thumb_v1.py proximal_cord_tools(): the ramp's third point is 0.01 past the lane's start "
            "(y0 + 0.01): it overlaps the lane box so the two cuts meet cleanly")
    C.local("RAMP_ANGLE", "45 deg", "thumb_v1.py proximal_cord_tools(): the ramp rises as fast as it runs back (45 deg)",
            unit="deg", tag="CAD")
    # the source's assert (the IP clamp keeps MIN_WALL of material to the fork slot)
    slot_wall = mm("L_PROX") - (mm("R_TONGUE2") + mm("SLOT_BACK"))
    if slot_wall - (mm("THUMB_Y_CLAMP_IP") + mm("CLAMP_R_TOP")) < C.P.MIN_WALL:
        raise ValueError("the thumb's IP clamp is too close to the fork slot (proximal_cord_tools() asserts this)")
    _agree("L_PROX", mm("L_PROX"), S[TV]["L_PROX"])


def _cord_cuts(fv):
    """proximal_cord_tools(): mcp_lane, mcp_ramp, ip_lane, mcp_clamp, ip_clamp, cut from the body in the source's order."""
    rt = C.root()
    # mcp_lane: box(CORD_X -+ CORD_W / 2, y0 .. Y_CLAMP_MCP, Z_CORD .. Z_TOP + 1)
    s = Sketch(rt.xYConstructionPlane, "SK MCP lane, offset sideways (top view)")
    M.rect(s, ("x", "y"), {"x": "THUMB_MCP_CORD_X - CORD_W / 2", "y": "THUMB_MCP_LANE_Y0"},
           {"x": "THUMB_MCP_CORD_X + CORD_W / 2", "y": "THUMB_Y_CLAMP_MCP"})
    s.done()
    C.extrude_span(s.profiles(), "Z_CORD", "Z_TOP + CORD_DEPTH", "cut", "MCP lane, off the tendon plane, to the clamp [mcp_lane]", "z")
    # mcp_ramp: the 45 deg ramp up to the back at the lane's start (yz_prism, CORD_W wide about x = CORD_X)
    pl = C.plane_at("x", "THUMB_MCP_CORD_X", "Plane x = MCP cord lane")
    s = Sketch(pl, "SK MCP lane ramp (side view)")
    x, y0, zc, zt = mm("THUMB_MCP_CORD_X"), mm("THUMB_MCP_LANE_Y0"), mm("Z_CORD"), mm("Z_TOP")
    over, run = mm("RAMP_OVER"), mm("RAMP_RUN")
    A = s.point((x, y0, zc))
    B = s.point((x, y0 - (zt + over - zc), zt + over))
    D = s.point((x, y0 + run, zt + over))
    ab = s.line(A, B)
    bd = s.line(B, D)
    s.line(D, A)
    s.at(A, "y", "THUMB_MCP_LANE_Y0")
    s.at(A, "z", "Z_CORD")
    s.at(B, "z", "Z_TOP + RAMP_OVER")
    s.angle(ab, bd, "RAMP_ANGLE", (x, y0 - (zt + over - zc) + 1.5, zt + over - 0.5))
    s.dist(A, D, "y", "RAMP_RUN")
    s.done()
    C.extrude_sym(s.profiles(), "CORD_W", "cut", "MCP lane ramp: 45° up to the back behind the lane [mcp_ramp]")
    # ip_lane: box(-CORD_W_PIP / 2 .. +, Y_CLAMP_IP .. L_PROX, Z_CORD .. Z_TOP + 1)
    fv._lane("CORD_W_PIP", "THUMB_Y_CLAMP_IP", "L_PROX", "Z_TOP", "IP lane, two strands, from the clamp to the fork slot [ip_lane]")
    # the two clamps: Pos(CORD_X, 0, 0) * clamp_cut(Y_CLAMP_MCP, ...) and clamp_cut(Y_CLAMP_IP, ...)
    fv.clamp_cut("THUMB_Y_CLAMP_MCP", "Z_TOP", "MCP clamp: M2 countersunk seat, pilot, drill point [mcp_clamp]",
                 x_expr="THUMB_MCP_CORD_X")
    fv.clamp_cut("THUMB_Y_CLAMP_IP", "Z_TOP", "IP clamp: M2 countersunk seat, pilot, drill point [ip_clamp]")


def _pulley_parameters():
    """The pulley's width and rim radius (a params dict with one tag line), checked against thumb_v1.py's PULLEY_W, PULLEY_RIM."""
    C.param_in("THUMB_PULLEY", "w", "THUMB_PULLEY_W", "PROVISIONAL", "MCP pulley width")
    C.param_in("THUMB_PULLEY", "r_rim", "THUMB_PULLEY_RIM", "PROVISIONAL", "MCP pulley rim radius")
    check_same("THUMB_PULLEY_W", (TV, "PULLEY_W"))
    check_same("THUMB_PULLEY_RIM", (TV, "PULLEY_RIM"))


def _pulley_slot():
    """make_proximal(): body -= F.x_cyl(PULLEY_SLOT_R, PULLEY_SLOT_W, 0, 0): the slot the MCP pulley turns in."""
    _pulley_parameters()
    _inline("PULLEY_SLOT_SIDE", 0.2, "thumb_v1.py: PULLEY_SLOT_W = PULLEY_W + 2 * 0.2 (0.2 of clearance on each side)")
    _inline("PULLEY_SLOT_EXTRA_R", 0.3, "thumb_v1.py: PULLEY_SLOT_R = PULLEY_RIM + 0.3")
    cad("PULLEY_SLOT_W", (TV, "PULLEY_SLOT_W"), "slot through the proximal's tongue for the pulley (width)",
        "THUMB_PULLEY_W + 2 * PULLEY_SLOT_SIDE")
    cad("PULLEY_SLOT_R", (TV, "PULLEY_SLOT_R"), "... and its radius about the MCP pin", "THUMB_PULLEY_RIM + PULLEY_SLOT_EXTRA_R")
    s = Sketch(C.root().yZConstructionPlane, "SK Pulley slot (side view)")
    s.circle(s.o, "2 * PULLEY_SLOT_R")
    s.done()
    C.extrude_sym(s.profiles(), "PULLEY_SLOT_W", "cut", "Pulley slot, R8.5 about the MCP pin [make_proximal pulley slot]")


def _ip_axis():
    """ip_screw_axis() of thumb_v1.py evaluated for the open design's values: (entry, tip) in mm, proximal frame."""
    S = M.SRC
    th = math.radians(S[TV]["IPS_SLOPE"])
    y_w = mm("L_PROX") - (mm("R_TONGUE2") + mm("SLOT_BACK"))
    z_tip = mm("Z_PIP") + S[TV]["IPS_H"] - 1.0 * math.cos(th)
    dz = mm("Z_TOP") - z_tip
    dy = dz / math.tan(th)
    tip = (S[TV]["IPS_X1"], y_w - 1.0 * math.sin(th), z_tip)
    entry = (S[TV]["IPS_X0"], y_w - dy, mm("Z_TOP"))
    return entry, tip


def _ip_screw_parameters():
    """ip_screw_axis() / ip_screw_cut(): the IP rest-stop screw's pilot hole, as Fusion parameters (checked against the
    source's formula)."""
    cad("THUMB_IPS_X0", (TV, "IPS_X0"), "IP rest-stop screw: its axis x at the link's back face")
    cad("THUMB_IPS_X1", (TV, "IPS_X1"), "... and at the IP fork slot's wall")
    cad("THUMB_IPS_H", (TV, "IPS_H"), "the screw tip's contact height above the IP pin (on the distal's heel face)")
    cad("THUMB_IPS_SLOPE", (TV, "IPS_SLOPE"), "the axis's slope below the link's back plane, seen from the side", unit="deg")
    _inline("IPS_R", 1.0, "thumb_v1.py ip_screw_axis(): r = 1.0, the M2 radius that places the screw's rim point on the slot wall")
    _inline("IPS_RUN_BACK", 1.0, "thumb_v1.py ip_screw_cut(): the hole starts 1.0 before the entry point (above the back face)")
    _inline("IPS_RUN_FRONT", 0.5, "thumb_v1.py ip_screw_cut(): ... and runs 0.5 past the tip, into the open fork slot")
    _derived("IPS_Y_WALL", "L_PROX - (R_TONGUE2 + SLOT_BACK)", "thumb_v1.py ip_screw_axis(): y_w, the IP fork slot's wall")
    _derived("IPS_TIP_Z", "Z_PIP + THUMB_IPS_H - IPS_R * cos(THUMB_IPS_SLOPE)", "thumb_v1.py ip_screw_axis(): z_tip")
    _derived("IPS_TIP_Y", "IPS_Y_WALL - IPS_R * sin(THUMB_IPS_SLOPE)", "thumb_v1.py ip_screw_axis(): the tip's y")
    _derived("IPS_ENTRY_Y", "IPS_Y_WALL - (Z_TOP - IPS_TIP_Z) / tan(THUMB_IPS_SLOPE)",
             "thumb_v1.py ip_screw_axis(): the entry point's y (the axis runs back from the tip at the slope)")
    _derived("IPS_LEN", "sqrt((THUMB_IPS_X1 - THUMB_IPS_X0) * (THUMB_IPS_X1 - THUMB_IPS_X0) + (IPS_TIP_Y - IPS_ENTRY_Y) * "
             "(IPS_TIP_Y - IPS_ENTRY_Y) + (IPS_TIP_Z - Z_TOP) * (IPS_TIP_Z - Z_TOP))",
             "thumb_v1.py ip_screw_axis(): the distance from the entry point to the tip")
    param("SCREW_PILOT", key="M2")
    entry, tip = _ip_axis()
    _agree("IPS_ENTRY_Y", mm("IPS_ENTRY_Y"), entry[1])
    _agree("IPS_TIP_Y", mm("IPS_TIP_Y"), tip[1])
    _agree("IPS_TIP_Z", mm("IPS_TIP_Z"), tip[2])
    _agree("IPS_LEN", mm("IPS_LEN"), math.dist(entry, tip))
    return entry, tip


def _ip_screw_cut():
    """ip_screw_cut(): rod(M2 pilot radius, entry - d, tip + 0.5 d), the axis tilted in all three directions. Parametric:
    the axis's top view (x, y of the two ends), a plane square to the top view and through it (vertical), the axis in that
    plane (its two heights), a plane square to the axis at the entry point, the pilot circle, and an extrude along the axis."""
    rt = C.root()
    entry, tip = _ip_screw_parameters()
    # top view of the axis
    s = Sketch(rt.xYConstructionPlane, "SK IP screw axis (top view)")
    e0 = s.point((entry[0], entry[1], 0.0))
    t0 = s.point((tip[0], tip[1], 0.0))
    top = s.line(e0, t0, construction=True)
    s.at(e0, "x", "THUMB_IPS_X0")
    s.at(e0, "y", "IPS_ENTRY_Y")
    s.at(t0, "x", "THUMB_IPS_X1")
    s.at(t0, "y", "IPS_TIP_Y")
    s.done()
    # the vertical plane through that line
    inp = rt.constructionPlanes.createInput()
    inp.setByAngle(top, C.VI("90 deg"), rt.xYConstructionPlane)
    vp = rt.constructionPlanes.add(inp)
    vp.name = "Plane through the IP screw axis, square to the top view"
    # the axis itself: its two ends stand above the top-view ends (perpendicular to the line there), at the back face and at the tip's height
    s = Sketch(vp, "SK IP screw axis (in the vertical plane)")
    base = s.ref(top)
    ze, zt = s.point(entry), s.point(tip)
    foot_e, foot_t = s.point((entry[0], entry[1], 0.0)), s.point((tip[0], tip[1], 0.0))
    s.coincident(foot_e, base.startSketchPoint)       # (a line that shares the projected point itself loses it when the
    s.coincident(foot_t, base.endSketchPoint)         # sketch is recomputed after a parameter change: a coincident keeps it)
    lines = s.sk.sketchCurves.sketchLines
    up_e = lines.addByTwoPoints(foot_e, ze)
    up_t = lines.addByTwoPoints(foot_t, zt)
    up_e.isConstruction = True
    up_t.isConstruction = True
    axis = lines.addByTwoPoints(ze, zt)
    s.perpendicular(up_e, base)
    s.perpendicular(up_t, base)
    s.length(up_e, "Z_TOP")
    s.length(up_t, "IPS_TIP_Z")
    s.done()
    pl = M.plane_on_path(axis, 0.0, "Plane square to the IP screw axis at its entry point")
    s = Sketch(pl, "SK IP screw pilot (circle square to the axis)")
    s.circle(s.o, "SCREW_PILOT_M2")
    s.done()
    n = math.dist(entry, tip)
    d = tuple((b - a) / n for a, b in zip(entry, tip))
    profs = s.profiles()
    back = "-IPS_RUN_BACK" if C._agrees(profs, d) else "IPS_RUN_BACK"
    C.extrude_from(profs, back, "IPS_LEN + IPS_RUN_BACK + IPS_RUN_FRONT", "cut",
                   "IP rest-stop screw pilot Ø1.6, tilted [ip_screw_cut]", d)


def make_proximal():
    fv = finger()
    _lengths()
    fv.make_proximal(l_prox="THUMB_L_PROX", skip=fv.PROX_CORD_KEYS, body_name="Thumb proximal")
    body = C.root().bRepBodies.item(0)
    _check_fork_frame()
    _cord_parameters()
    with group("Return cord: MCP lane off the tendon plane with its 45° ramp and M2 clamp, IP lane and its clamp  "
               "[mcp_lane, mcp_ramp, ip_lane, mcp_clamp, ip_clamp]"):
        _cord_cuts(fv)
    with group("Pulley slot through the tongue, R8.5 about the MCP pin  [make_proximal]"):
        _pulley_slot()
    with group("IP rest-stop screw: pilot hole through the back face onto the slot wall, tilted  [ip_screw_cut]"):
        _ip_screw_cut()
    _place_group([body], "the proximal link")
    return body


# ------------------------------------------------------------------ thumb_distal
def make_distal():
    fv = finger()
    _lengths()
    cad("THUMB_Y_CLAMP_DIST", (TV, "Y_CLAMP_DIST"), "thumb distal: the IP cord clamp (finger_v2 allows 5.2-8.3 at l_mid 18)")
    fv.make_distal(l_mid="THUMB_L_MID", l_tip="THUMB_L_DIST - THUMB_L_MID", dip="0 deg", y_clamp="THUMB_Y_CLAMP_DIST",
                   body_name="Thumb distal")
    body = C.root().bRepBodies.item(0)
    _check_fork_frame()
    S = M.SRC
    _agree("THUMB_L_MID", mm("L_MID"), S[TV]["L_MID"])
    _agree("THUMB_L_DIST - THUMB_L_MID", mm("L_TIP"), S[TV]["L_TIP"])
    _agree("THUMB_L_PROX", mm("THUMB_L_PROX"), S[TV]["L_PROX"])
    # the proximal's PIP pin height (finger_v2.Z_PIP): the distal sits Pos(0, L_PROX, Z_PIP) from the proximal's frame
    param("MCP_PIN_DORSAL_OFFSET")
    param("FINGER_D_BASE")
    cad("Z_PIP", (FV, "Z_PIP"), "the PIP pin's height in the proximal's frame (the two backs flush)",
        "-MCP_PIN_DORSAL_OFFSET + FINGER_D_BASE / 2 - (FINGER_D_PIP / 2 - PIP_PIN_DORSAL_OFFSET)")

    def onto_proximal():
        TF.translate([body], "0 mm", "THUMB_L_PROX", "Z_PIP", "Move the distal onto the proximal's PIP pin [pose Pos(0, L_PROX, Z_PIP)]")
    _place_group([body], "the distal link", extra=onto_proximal)
    return body


# ------------------------------------------------------------------ thumb_pulley
def make_pulley():
    S = M.SRC
    rt = C.root()
    for n in ("PIN_D", "CLEAR_PIN_RUNNING", "TENDON_D", "THUMB_SECTOR_R"):
        param(n)
    _pulley_parameters()
    cad("PULLEY_BORE", (TV, "PULLEY_BORE"), "the free pulley's bore on the MCP pin", "PIN_D + CLEAR_PIN_RUNNING")
    cad("PULLEY_V_BOTTOM", (TV, "PULLEY_V_BOTTOM"), "radius of the V groove's bottom: the 90 deg V puts the tendon's centre "
        "(0.47 braid) at THUMB_SECTOR_R, the constant arm", "THUMB_SECTOR_R - TENDON_D / 2 * sqrt(2)")
    _derived("PULLEY_V_DEPTH", "THUMB_PULLEY_RIM - PULLEY_V_BOTTOM", "thumb_v1.py make_pulley(): h, the V's depth to the rim")
    _derived("PULLEY_LAND", "THUMB_PULLEY_W / 2 - PULLEY_V_DEPTH",
             "thumb_v1.py make_pulley(): the flat land each side of the V (the 45 deg flanks run from the rim to the bottom)")
    if mm("PULLEY_LAND") <= 0.1:
        raise ValueError("pulley too narrow for its V groove (make_pulley() asserts this)")
    rb, rr, rbore = mm("PULLEY_V_BOTTOM"), mm("THUMB_PULLEY_RIM"), mm("PULLEY_BORE") / 2
    w2 = mm("THUMB_PULLEY_W") / 2
    with group("Pulley: a disc with a 90° V groove, revolved about the MCP pin (the tendon winds at THUMB_SECTOR_R)  [make_pulley]"):
        s = Sketch(rt.xYConstructionPlane, "SK Pulley half section (x along the pin, y = radius)")
        h = rr - rb
        p = [s.point((-w2, rbore, 0)), s.point((-w2, rr, 0)), s.point((-h, rr, 0)), s.point((0, rb, 0)),
             s.point((h, rr, 0)), s.point((w2, rr, 0)), s.point((w2, rbore, 0))]
        for i in range(7):
            s.line(p[i], p[(i + 1) % 7])
        s.at(p[0], "x", "-THUMB_PULLEY_W / 2")
        s.at(p[0], "y", "PULLEY_BORE / 2")
        s.at(p[1], "y", "THUMB_PULLEY_RIM")
        s.at(p[2], "x", "-PULLEY_V_DEPTH")
        s.at(p[3], "x", "0 mm")
        s.at(p[3], "y", "PULLEY_V_BOTTOM")
        s.at(p[4], "x", "PULLEY_V_DEPTH")
        s.at(p[5], "x", "THUMB_PULLEY_W / 2")
        s.at(p[5], "y", "THUMB_PULLEY_RIM")
        s.done()
        C.revolve(s.profiles(), rt.xConstructionAxis, "new", "Pulley with V groove [make_pulley]")
        rt.bRepBodies.item(0).name = "Thumb pulley"
    body = rt.bRepBodies.item(0)
    _check_fork_frame()
    _place_group([body], "the pulley")
    return body


MAKERS = {"thumb_proximal": make_proximal, "thumb_distal": make_distal, "thumb_pulley": make_pulley}
SOURCE_OF = {"thumb_proximal": "make_proximal()", "thumb_distal": "make_distal()", "thumb_pulley": "make_pulley()"}


def build(name):
    """Rebuild one design and save a new version."""
    sources()
    return M.build(FOLDER, name, MAKERS[name],
                   f"Real thumb_v1 {SOURCE_OF[name]} mirrored from build123d (study/real_history/thumb_v1)")


def open_saved(name):
    return M.open_saved(FOLDER, name)


# front = the back of the thumb (cord lanes, clamps), right = the side (pin teardrops, heel); the proximal's last picture looks
# from behind the MCP end, over the back (pulley slot and the offset cord lane), the distal's from the palm side (sensor pocket),
# the pulley's from the other side
VIEWS = {"thumb_proximal": ("iso", "front", "right", "mcp_back"), "thumb_distal": ("iso", "front", "right", "back"),
         "thumb_pulley": ("iso", "front", "right", "iso_bottom")}


def shots(name):
    fr = fork()
    for view in VIEWS[name]:
        direction, up = TF.look(fr, view)
        M.shot_from(name, view, direction, up)
