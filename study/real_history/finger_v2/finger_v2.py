"""Mirror of the REAL finger links (cad/finger_v2) in Fusion: designs `proximal` and `distal`.

build123d (cad/finger_v2/finger_v2.py + params/) stays the source of truth; this rebuilds the same printed parts in
Fusion with a readable timeline (Odinv1 / real_history / finger_v2 / <design>, a new version each run).
- proximal = make_proximal(): MCP pin = the X axis through the origin (the STEP's frame), finger along +Y, +Z = the back.
- distal   = make_distal():   PIP pin = the X axis through the origin (the STEP's frame), tip along +Y, +Z = the back.
The pins, the cord clamp screws and the PTFE liners are bought parts: left out.

Every step of the build123d functions is one Fusion feature, in the same order and named in plain words ending in the
build123d step in brackets: link_box, lug_end, tongue, the keys of proximal_tools / distal_tools, and the cord tools. The
distal's fingertip (tip_outline with its chamfers and fillets) is built as its own body and joined, as the source does.
The proximal's tendon channel and liner bores lie on a line that rises 5.7 deg (a teardrop prism along it): they are drawn
on planes square to that line (_mirror.plane_on_path); the fingertip's pad pocket likewise (its axis is the pad's normal).

Numbers: params/ values keep their names and tags; constants of finger_v2.py are READ from it ([CAD]); computed values
are Fusion expressions checked against the source's value; the few inline numbers of the build functions are [CAD]
parameters naming where they come from. The run stops if any function this mirror follows changes (SOURCE_HASHES) or
if proximal_tools() / distal_tools() gain or lose a cut.

REUSE (the thumb's links, cad/thumb_v1): make_proximal(l_prox, y_clamp, skip) and make_distal(l_mid, l_tip, dip, y_clamp,
skip) take the source's arguments as Fusion EXPRESSIONS (None = the finger's own params/ value); the caller defines the
parameters the expressions name (param("THUMB_L_PROX") ...) before calling. `skip` leaves named cuts out (the keys in
PROX_CORD_KEYS / DIST_CORD_KEYS, or any key of proximal_tools / distal_tools), so a caller can replace the return-cord cuts
with its own: clamp_cut() is the cord clamp's revolve, ready to call at any y (and x). Call sources(keep=True) first when
other sources are loaded too, then call the builder inside the caller's own make() (see the README).

Run inside Fusion with the loader in study/real_history/README.md: mirror_all.run(["finger_v2"]).
"""

import contextlib
import math

import _common as C
import _mirror as M
from _common import Sketch, group, mm, param
from _mirror import cad, check_same, rect, within

FOLDER = "finger_v2"
DESIGNS = ("proximal", "distal")
SRC_FILE = M.cad_path("finger_v2", "finger_v2.py")
FV = "finger_v2.py"
SQ2 = M.SQ2

PROX_TOOL_KEYS = ("pip_slot", "mcp_pin", "pip_pin", "channel", "liner_mcp", "liner_pip", "relief")
PROX_CORD_KEYS = ("mcp_lane", "heel_groove", "pip_lane", "clamp")        # proximal_cord_tools(), in its order
DIST_TOOL_KEYS = ("pip_pin", "channel", "liner", "anchor_hole", "knot_pocket", "channel_end", "pad_pocket")
DIST_CORD_KEYS = ("lane", "heel_groove", "clamp")                       # distal_cord_tools(), in its order

# Short hashes of the code of every function / assignment of cad/finger_v2/finger_v2.py this mirror follows
# (_mirror.source_hash: comments and spacing don't count, any other change does). If one changes the run stops: check the
# mirror against the new code, then store the hash the message prints.
SOURCE_HASHES = {
    "make_proximal": "3d032a12d508", "proximal_tools": "e3d4fc9293c3", "proximal_cord_tools": "9763e1ab7806",
    "make_distal": "c98c232721c6", "distal_tools": "14f642a127ba", "distal_cord_tools": "56a18076c07e",
    "link_box": "795c2a8fb962", "lug_end": "641a5062e8dd", "tongue": "01b1246562c1", "heel_y": "7e689ebf6752",
    "heel_groove": "448e756e0573", "clamp_geometry": "c6ca81edb5d7", "clamp_cut": "3a5fcb968d62",
    "fork_slot": "3b3f32cd7076", "tip_outline": "ad76a21efe82", "pad_point": "8bc52fec8850", "_td_edges": "cb4631943f72",
    "x_teardrop": "4fb3586b10f3", "rod_td": "13ef42ebc072", "rod": "7315870d21ed", "yz_prism": "330770ee2cfe",
}


def sources(keep=False):
    """Read finger_v2.py's constants (keep=True: add to what is loaded) and stop if the code this mirror follows changed."""
    M.load([(FV, SRC_FILE, {}, False)], keep=keep)
    M.check_keys(SRC_FILE, "proximal_tools", PROX_TOOL_KEYS)
    M.check_keys(SRC_FILE, "distal_tools", DIST_TOOL_KEYS)
    M.check_sources({(SRC_FILE, n): h for n, h in SOURCE_HASHES.items()})


def _src():
    if FV not in M.SRC:
        raise RuntimeError("call finger_v2.sources() (or sources(keep=True)) before the builders")
    return M.SRC[FV]


def _inline(name, value, why, unit="mm"):
    """A number written inline in a build function of finger_v2.py: a [CAD] parameter naming where it is from."""
    return C.local(name, f"{float(value)!r} {unit}" if unit else repr(float(value)), why, unit=unit, tag="CAD")


def _derived(name, expr, why, unit="mm"):
    """A value the build functions compute: a [CAD] parameter written as the formula (its relation shows in Fusion)."""
    return C.local(name, expr, why, unit=unit, tag="CAD")


def _agree(what, got, want):
    if abs(got - float(want)) > 1e-6:
        raise ValueError(f"{what} = {got:.6f} but the source's formula gives {float(want):.6f}: update this mirror")


@contextlib.contextmanager
def _opt_group(keys, skip, name):
    """A timeline group, unless every cut in it is skipped (then nothing is drawn). Yields whether it is drawn."""
    if all(k in skip for k in keys):
        yield False
        return
    with group(name):
        yield True


# ------------------------------------------------------------------ parameters
def _link_parameters():
    """What both links use: the section, joint, teardrop, tendon-bore and cord numbers."""
    for n in ("FINGER_W_BASE", "FINGER_D_PIP", "KNUCKLE_LUG_T", "LUG_SIDE_GAP", "PIN_D", "CLEAR_PIN_RUNNING", "TENDON_D",
              "TENDON_HOLE_EXTRA", "PTFE_SMALL_OD", "CLEAR_TUBE_PRESS", "RETURN_CORD_D", "PIP_PIN_DORSAL_OFFSET", "R_PIP"):
        param(n)
    param("RETURN_CORD_D_OPTIONS", key=(3,), as_name="RETURN_CORD_D_MAX")
    if max(C.P.RETURN_CORD_D_OPTIONS) != C.P.RETURN_CORD_D_OPTIONS[3]:
        raise ValueError("RETURN_CORD_D_OPTIONS no longer has its largest value last: update this mirror")
    check_same("FINGER_W_BASE", (FV, "W1"))
    check_same("FINGER_D_PIP", (FV, "W2"))
    check_same("FINGER_D_PIP", (FV, "D2"))
    C.local("TD_ANGLE", "45 deg", "finger_v2.py _td_edges(): the teardrop roof's sides at 45 deg, tangent to the hole",
            unit="deg", tag="CAD")
    C.local("BEVEL_ANGLE", "45 deg", "finger_v2.py lug_end(): the 45 deg chamfer from the lug circle up to the back plane "
            "(tangent to the circle); tip_outline(): the 45 deg back bevel", unit="deg", tag="CAD")
    cad("TD_CAP", (FV, "TD_CAP"), "teardrop holes: the 45 deg point is cut flat at TD_CAP x radius from the axis", unit="")
    for name, why in (("R_TONGUE2", "round end of the distal's tongue (the proximal's fork slot is sized for it)"),
                      ("R_LUG_PROX", "fork-lug end radius about the PIP pin (the proximal's lugs; the distal's body starts "
                                     "clear of it)"),
                      ("SLOT_BACK", "fork slot wall this far behind the tongue's round end"),
                      ("HEEL_GAP", "heel face this far in front of the slot wall when straight"),
                      ("HEEL_CHAMFER", "45 deg chamfer on the heel's top back corner"),
                      ("EDGE_R", "palm-side long edges rounded"), ("EDGE_C", "back-side long edges chamfered 45 deg"),
                      ("LINER_L", "PTFE liner stub length")):
        cad(name, (FV, name), why)
    cad("TONGUE_W", (FV, "TONGUE_W"), "the tongue: base width minus two lugs and two side gaps",
        "FINGER_W_BASE - 2 * KNUCKLE_LUG_T - 2 * LUG_SIDE_GAP")
    cad("PIN_RUN", (FV, "PIN_RUN"), "hole in a tongue (turns on the pin)", "PIN_D + CLEAR_PIN_RUNNING")
    cad("CH", (FV, "CH"), "tendon channel: coupon hole size + 0.3 for a long channel",
        "TENDON_D + TENDON_HOLE_EXTRA + 0.3 mm")
    cad("LINER_D", (FV, "LINER_D"), "bore for the 1 x 2 PTFE liner stub", "PTFE_SMALL_OD + CLEAR_TUBE_PRESS")
    cad("CORD_DEPTH", (FV, "CORD_DEPTH"), "return-cord groove depth", "RETURN_CORD_D + 0.2 mm")
    cad("CORD_W_PIP", (FV, "CORD_W_PIP"), "PIP lane: two strands of the thickest cord side by side",
        "2 * RETURN_CORD_D_MAX + 0.4 mm")
    _inline("BODY_CLEAR", 0.5, "finger_v2.py make_proximal() / make_distal(): the body starts this far past the lug "
            "radius it sits behind (y0 = R_LUG + 0.5)")
    _inline("TONGUE_RUN", 2.0, "finger_v2.py make_proximal() / make_distal(): the tongue runs 2.0 into the body "
            "(tongue(r, y0 + 2.0, ...))")
    _inline("CLAMP_TOP_RUN", 1.0, "finger_v2.py clamp_cut(): the seat's straight bore runs 1 above the back face")
    _inline("CLAMP_RUN_E", 0.01, "finger_v2.py clamp_cut(): each cone runs on 0.01 mm at exactly 45 deg, so it meets the next "
            "cut at the same radius")
    _inline("CORD_RUN", 1.0, "finger_v2.py proximal_cord_tools() / distal_cord_tools(): a lane starts 1 behind the heel "
            "(y_a = heel_y - 1)")
    _inline("HEEL_GROOVE_BACK", 1.0, "finger_v2.py heel_groove(): the groove starts 1 behind the heel's back face")
    _inline("HEEL_GROOVE_FRONT", 0.5, "finger_v2.py heel_groove(): ... and ends 0.5 past the chamfer")
    _inline("HEEL_GROOVE_TOP", 1.0, "finger_v2.py heel_groove(): ... and runs 1 above the back face")
    _clamp_parameters()


def _clamp_parameters():
    """finger_v2.clamp_geometry(): the M2 countersunk clamp's radii (the heights follow from the groove floor Z_CORD)."""
    cad("SEAT_BELOW_FLOOR", (FV, "SEAT_BELOW_FLOOR"), "the conical seat starts this far below the groove floor")
    cad("SEAT_EXTRA_R", (FV, "SEAT_EXTRA_R"), "the seat opens to the head radius + this")
    cad("PILOT_BELOW_TIP", (FV, "PILOT_BELOW_TIP"), "pilot this far below the screw tip when the head is fully seated")
    cad("CORD_SCREW_L", (FV, "CORD_SCREW_L"), "M2 x 6 countersunk clamp screw, overall length")
    screw = C.P.CORD_SCREW
    param("SCREW_PILOT", key=screw)
    param("CSK_HEAD_D", key=screw)
    _derived("CLAMP_R_P", f"SCREW_PILOT_{screw} / 2", "finger_v2.py clamp_geometry(): self-tapping pilot radius")
    _derived("CLAMP_R_H", f"CSK_HEAD_D_{screw} / 2", "finger_v2.py clamp_geometry(): 90 deg head radius")
    _derived("CLAMP_R_TOP", "CLAMP_R_H + SEAT_EXTRA_R", "finger_v2.py clamp_geometry(): the seat's top radius")


def _clamp_heights():
    """The clamp's heights from the groove floor (clamp_geometry()): needs the parameter Z_CORD."""
    _derived("Z_CLAMP_SEAT", "Z_CORD - SEAT_BELOW_FLOOR", "finger_v2.py clamp_geometry(): the cone's bottom, at the pilot radius")
    _derived("Z_CLAMP_CONE_TOP", "Z_CLAMP_SEAT + (CLAMP_R_TOP - CLAMP_R_P)",
             "finger_v2.py clamp_geometry(): the 45 deg cone rises as fast as it widens")
    _derived("Z_CLAMP_HEAD", "Z_CLAMP_SEAT + (CLAMP_R_H - CLAMP_R_P)",
             "finger_v2.py clamp_geometry(): the head's top when fully seated (no cord under it)")
    _derived("Z_CLAMP_TIP", "Z_CLAMP_HEAD - CORD_SCREW_L", "finger_v2.py clamp_geometry(): the screw's tip")
    _derived("Z_CLAMP_PILOT", "Z_CLAMP_TIP - PILOT_BELOW_TIP", "finger_v2.py clamp_geometry(): end of the pilot's straight part")
    _derived("Z_CLAMP_POINT", "Z_CLAMP_PILOT - CLAMP_R_P", "finger_v2.py clamp_geometry(): the drill point's tip (45 deg)")


def _prox_parameters(l_prox, y_clamp, skip=()):
    S = _src()
    for n in ("FINGER_D_BASE", "MCP_PIN_DORSAL_OFFSET", "R_MCP", "CLEAR_PIN_PRESS"):
        param(n)
    check_same("FINGER_D_BASE", (FV, "D1"))
    cad("R_LUG_BASE", (FV, "R_LUG_BASE"), "fork-lug end radius of the base (the knuckle block's lugs): the body starts "
        "clear of it")
    cad("R_TONGUE1", (FV, "R_TONGUE1"), "round end of the MCP tongue")
    cad("PIN_PRESS", (FV, "PIN_PRESS"), "hole in fork lugs (pin held)", "PIN_D + CLEAR_PIN_PRESS")
    cad("SLOT_W", (FV, "SLOT_W"), "fork slot width: the tongue + a side gap each side", "TONGUE_W + 2 * LUG_SIDE_GAP")
    cad("CORD_W", (FV, "CORD_W"), "MCP return-cord groove width", "RETURN_CORD_D + 0.4 mm")
    if l_prox is None:
        param("FINGER_L_PROX")
        _derived("L_PROX", "FINGER_L_PROX", "make_proximal(l_prox=None): MCP pin to PIP pin = FINGER_L_PROX")
        _agree("L_PROX", mm("L_PROX"), S["Y_PIP"])
    else:
        _derived("L_PROX", l_prox, "make_proximal(l_prox): MCP pin to PIP pin, given by the caller")
    uses_clamp_y = bool({"mcp_lane", "pip_lane", "clamp"} - set(skip))
    if uses_clamp_y:
        if y_clamp is None:
            cad("Y_CLAMP", (FV, "Y_CLAMP_PROX"), "proximal clamp screw, in front of the MCP pin")
        else:
            _derived("Y_CLAMP", y_clamp, "make_proximal(y_clamp): the proximal clamp screw, given by the caller")
    cad("Z_MID1", (FV, "Z_MID1"), "mid height of the section at the MCP", "-MCP_PIN_DORSAL_OFFSET")
    cad("Z_TOP", (FV, "Z_TOP"), "the back face", "Z_MID1 + FINGER_D_BASE / 2")
    cad("Z_PIP", (FV, "Z_PIP"), "PIP pin height (the two backs flush)", "Z_TOP - (FINGER_D_PIP / 2 - PIP_PIN_DORSAL_OFFSET)")
    cad("Z_TENDON_MCP", (FV, "Z_TENDON_MCP"), "tendon line height at the MCP", "-R_MCP")
    cad("Z_TENDON_PIP", (FV, "Z_TENDON_PIP"), "tendon line height at the PIP", "Z_PIP - R_PIP")
    _derived("Z_CORD", "Z_TOP - CORD_DEPTH", "finger_v2.py proximal_cord_tools(): the groove floor, clamp_geometry(Z_TOP - CORD_DEPTH)")
    _clamp_heights()
    _derived("Y0", "R_LUG_BASE + BODY_CLEAR", "finger_v2.py make_proximal(): y0, where the body starts (clear of the base lugs)")
    _derived("TONGUE_END_Y", "Y0 + TONGUE_RUN", "finger_v2.py make_proximal(): the tongue's end, tongue(r, y0 + 2.0, ...)")
    _derived("HEEL_Y1", "-(R_TONGUE1 + SLOT_BACK - HEEL_GAP)", "finger_v2.py heel_y(R_TONGUE1): the heel's back face")
    _agree("HEEL_Y1", mm("HEEL_Y1"), -(S["R_TONGUE1"] + S["SLOT_BACK"] - S["HEEL_GAP"]))
    _inline("LUG_BACK", 1.0, "finger_v2.py lug_end(): the lug end overlaps the link body by 1 mm behind the pin")
    _inline("CH_RUN_BACK", 1.0, "finger_v2.py proximal_tools(): the channel starts 1 behind the body's start (y0 - 1)")
    _inline("CH_RUN_FRONT", 1.0, "finger_v2.py proximal_tools(): the channel ends 1 past the relief's edge (y_exit + 1)")
    _inline("EXIT_CLEAR", 0.7, "finger_v2.py proximal_tools(): relief_pip_y = y_pip - (D2 / 2 + PIP dorsal offset + 0.7)")
    _derived("Y_EXIT", "L_PROX - (FINGER_D_PIP / 2 + PIP_PIN_DORSAL_OFFSET + EXIT_CLEAR)",
             "finger_v2.py proximal_tools(): relief_pip_y, where the palm side drops away under the PIP (the channel "
             "leaves here)")
    _derived("CH_A_Y", "Y0 - CH_RUN_BACK", "finger_v2.py proximal_tools(): the tendon line's start, a = (y0 - 1, Z_TENDON_MCP)")
    _derived("CH_B_Y", "Y_EXIT + CH_RUN_FRONT", "finger_v2.py proximal_tools(): the tendon line's end, b = (y_exit + 1, "
             "Z_TENDON_PIP)")
    _derived("CH_ANGLE", "atan((Z_TENDON_PIP - Z_TENDON_MCP) / (CH_B_Y - CH_A_Y))",
             "finger_v2.py proximal_tools(): the tendon line rises by this angle from the MCP to the PIP (the channel and "
             "both liner bores lie on it)", unit="deg")
    _derived("CH_LEN", "sqrt((CH_B_Y - CH_A_Y) * (CH_B_Y - CH_A_Y) + (Z_TENDON_PIP - Z_TENDON_MCP) * "
             "(Z_TENDON_PIP - Z_TENDON_MCP))", "finger_v2.py proximal_tools(): the channel's length, a to b")
    _derived("LINER_MCP_LEN", "(LINER_L + CH_RUN_BACK) / cos(CH_ANGLE)",
             "finger_v2.py proximal_tools(): the MCP liner bore, from a to the point y0 + LINER_L on the line")
    _derived("LINER_PIP_LEN", "(LINER_L + CH_RUN_FRONT) / cos(CH_ANGLE)",
             "finger_v2.py proximal_tools(): the PIP liner bore, from the point y_exit - LINER_L on the line to b")
    _inline("SLOT_LEN", 30.0, "finger_v2.py fork_slot(): slot length forward of its wall (runs out)")
    _inline("RELIEF_FRONT", 8.0, "finger_v2.py proximal_tools(): the relief box ends 8 past the PIP pin")
    _inline("RELIEF_LOW", -30.0, "finger_v2.py proximal_tools(): the relief box's bottom (runs out)")
    _inline("RELIEF_ABOVE_LUG", 0.1, "finger_v2.py proximal_tools(): the relief's ceiling 0.1 mm above the lug circle (rule 10a)")
    _inline("RELIEF_W_EXTRA", 1.0, "finger_v2.py proximal_tools(): the relief box is the link's width + 1")
    _derived("Z_RELIEF", "Z_PIP - (R_LUG_PROX - RELIEF_ABOVE_LUG)", "finger_v2.py proximal_tools(): z_cut, the relief's ceiling")
    _derived("CORD_Y_A", "HEEL_Y1 - CORD_RUN", "finger_v2.py proximal_cord_tools(): y_a, where the MCP lane starts")
    # the source's own asserts and formulas
    if uses_clamp_y:
        r_top = mm("CLAMP_R_TOP")
        if mm("L_PROX") - (mm("R_TONGUE2") + mm("SLOT_BACK")) - (mm("Y_CLAMP") + r_top) < C.P.MIN_WALL:
            raise ValueError("the proximal clamp is too close to the PIP fork slot (proximal_cord_tools() asserts this)")
        if mm("Y_CLAMP") - r_top - mm("PIN_RUN") / 2 < C.P.MIN_WALL:
            raise ValueError("the proximal clamp is too close to the MCP pin (proximal_cord_tools() asserts this)")
    _agree("Y_EXIT", mm("Y_EXIT"), mm("L_PROX") - (S["D2"] / 2 + C.P.PIP_PIN_DORSAL_OFFSET + 0.7))
    _agree("Z_RELIEF", mm("Z_RELIEF"), mm("Z_PIP") - (S["R_LUG_PROX"] - 0.1))
    _agree("Z_CORD", mm("Z_CORD"), mm("Z_TOP") - S["CORD_DEPTH"])


# ------------------------------------------------------------------ pieces shared by the two links
def _tongue(tongue_r, heel_name, y_end, z_back, name):
    """tongue(r, y_end, z_back): the joint tongue about a pin at the origin as one outline (round palm-side end, back flush
    all the way to a heel behind the pin), TONGUE_W wide, joined to the body. heel_name = the parameter holding heel_y(r)."""
    rt = C.root()
    s = Sketch(rt.yZConstructionPlane, "SK Tongue outline (side view)")
    r = mm(tongue_r)
    k = r / SQ2
    hy, c = mm(heel_name), mm("HEEL_CHAMFER")
    ye, zb = mm(y_end), mm(z_back)
    T1, T2, T3, T4 = s.point((0, ye, -r)), s.point((0, 0, -r)), s.point((0, -r, 0)), s.point((0, hy, 0))
    T5, T6, T7 = s.point((0, hy, zb - c)), s.point((0, hy + c, zb)), s.point((0, ye, zb))
    l12 = s.line(T1, T2)
    arc = s.arc3(T2, (0, -k, -k), T3)
    s.line(T3, T4)
    s.line(T4, T5)
    s.line(T5, T6)
    s.line(T6, T7)
    s.line(T7, T1)
    s.coincident(arc.centerSketchPoint, s.o)
    s.radius(arc, tongue_r)
    s.tangent(arc, l12)
    s.at(T3, "z", "0 mm")
    s.at(T4, "y", heel_name)
    s.at(T5, "z", f"{z_back} - HEEL_CHAMFER")
    s.at(T6, "y", f"{heel_name} + HEEL_CHAMFER")
    s.at(T6, "z", z_back)
    s.at(T7, "y", y_end)
    s.done()
    return C.extrude_sym(s.profiles(), "TONGUE_W", "join", name)


def clamp_cut(y_expr, z_back_expr, name, x_expr=None):
    """clamp_cut(y, z_floor, z_back) of finger_v2.py: the M2 countersunk clamp's cut at (x, y), one revolve of a fully
    dimensioned half section of the source's union of four solids: the pilot's drill point (45 deg), the straight pilot, the
    90 deg conical seat and the straight bore up through the back face. The source runs each cone on by e = 0.01 mm at
    exactly 45 deg so it meets the next cut at the same radius; that leaves a 0.01 mm step where the drill point meets the
    pilot and where the seat meets the bore, and the half section has them too (so the part is exact, not nearly).
    Two timeline items (sketch, revolve). Needs the parameters of _clamp_parameters() and _clamp_heights() (Z_CORD = the
    groove floor), CLAMP_TOP_RUN and CLAMP_RUN_E. x_expr = the clamp's x (default 0: the centreline)."""
    rt = C.root()
    plane = rt.yZConstructionPlane if x_expr is None else C.plane_at("x", x_expr, "Plane through the clamp's axis")
    s = Sketch(plane, "SK Clamp half section (revolved about the screw axis)")
    xc = 0.0 if x_expr is None else mm(x_expr)
    ya, rp, rs, e = mm(y_expr), mm("CLAMP_R_P"), mm("CLAMP_R_TOP"), mm("CLAMP_RUN_E")
    zp, zs, zt = mm("Z_CLAMP_PILOT"), mm("Z_CLAMP_SEAT"), mm(f"{z_back_expr} + CLAMP_TOP_RUN")
    zc = mm("Z_CLAMP_CONE_TOP")
    p0 = s.point((xc, ya, zp - rp))                    # the drill point's tip, on the screw axis
    p1 = s.point((xc, ya + rp + e, zp + e))            # the drill-point cone's top rim (it runs on by e)
    p2 = s.point((xc, ya + rp, zp + e))                # step in to the pilot radius
    p3 = s.point((xc, ya + rp, zs))                    # the straight pilot ends where the seat cone starts
    p4 = s.point((xc, ya + rs + e, zc + e))            # the seat cone's top rim (it runs on by e)
    p5 = s.point((xc, ya + rs, zc + e))                # step in to the bore radius
    p6 = s.point((xc, ya + rs, zt))
    p7 = s.point((xc, ya, zt))
    for a, b in ((p0, p1), (p1, p2), (p2, p3), (p3, p4), (p4, p5), (p5, p6), (p6, p7)):
        s.line(a, b)
    axis = s.line(p7, p0)
    s.at(p0, "y", y_expr)
    s.at(p0, "z", "Z_CLAMP_POINT")
    s.dist(p0, p1, "y", "CLAMP_R_P + CLAMP_RUN_E")
    s.at(p1, "z", "Z_CLAMP_PILOT + CLAMP_RUN_E")
    s.dist(p0, p2, "y", "CLAMP_R_P")
    s.at(p3, "z", "Z_CLAMP_SEAT")
    s.dist(p0, p4, "y", "CLAMP_R_TOP + CLAMP_RUN_E")
    s.at(p4, "z", "Z_CLAMP_CONE_TOP + CLAMP_RUN_E")
    s.dist(p0, p5, "y", "CLAMP_R_TOP")
    s.at(p6, "z", f"{z_back_expr} + CLAMP_TOP_RUN")
    s.done()
    return C.revolve(s.profiles(), axis, "cut", name)


def _y_edges_at(body, z, n, what):
    """The n straight edges of `body` that run along Y in the plane z (the long edges of a link box)."""
    return M.need(M.edges(body, lambda k, b: k == "line" and abs(b[2] - z) < 1e-3 and abs(b[5] - z) < 1e-3
                          and b[4] - b[1] > 1 and b[3] - b[0] < 1e-6), n, what)


def _link_box(width_expr, z_lo_expr, z_hi_expr, y_lo_expr, y_hi_expr, body_name):
    """link_box(w, length, d, y0, zc): the box, palm-side long edges rounded EDGE_R, back-side long edges chamfered EDGE_C.
    Four items. Returns the body."""
    s = Sketch(C.root().xZConstructionPlane, "SK Link section (end view)")
    rect(s, ("x", "z"), {"x": f"-({width_expr}) / 2", "z": z_lo_expr}, {"x": f"({width_expr}) / 2", "z": z_hi_expr})
    s.done()
    f = C.extrude_span(s.profiles(), y_lo_expr, y_hi_expr, "new", "Link box [link_box]", "y")
    body = f.bodies.item(0)
    body.name = body_name
    C.fillet(_y_edges_at(body, mm(z_lo_expr), 2, "palm-side long edges"), "EDGE_R", "Palm edges R2 [link_box fillet EDGE_R]")
    M.chamfer(_y_edges_at(body, mm(z_hi_expr), 2, "back-side long edges"), "EDGE_C",
              "Back edges chamfer 1 [link_box chamfer EDGE_C]")
    return body


def _lane(half_w_expr, y_lo_expr, y_hi_expr, z_back_expr, name):
    """A cord groove: a box CORD_DEPTH deep below the back face (it runs out above), half_w either side of the centreline."""
    s = Sketch(C.root().xYConstructionPlane, "SK " + name.split(" [")[0] + " (top view)")
    rect(s, ("x", "y"), {"x": f"-({half_w_expr}) / 2", "y": y_lo_expr}, {"x": f"({half_w_expr}) / 2", "y": y_hi_expr})
    s.done()
    return C.extrude_span(s.profiles(), f"{z_back_expr} - CORD_DEPTH", f"{z_back_expr} + CORD_DEPTH", "cut", name, "z")


def _heel_groove(heel_name, z_back_expr, width_expr, name):
    """heel_groove(): where a lane crosses a heel, cut down to the bottom of the heel chamfer."""
    s = Sketch(C.root().yZConstructionPlane, "SK Heel groove (side view)")
    rect(s, ("y", "z"), {"y": f"{heel_name} - HEEL_GROOVE_BACK", "z": f"{z_back_expr} - HEEL_CHAMFER"},
         {"y": f"{heel_name} + HEEL_CHAMFER + HEEL_GROOVE_FRONT", "z": f"{z_back_expr} + HEEL_GROOVE_TOP"})
    s.done()
    return C.extrude_sym(s.profiles(), width_expr, "cut", name)


# ------------------------------------------------------------------ the proximal link (make_proximal)
def make_proximal(l_prox=None, y_clamp=None, skip=(), body_name="Proximal v2"):
    """Draw the proximal link's timeline in the open design (MCP pin frame). l_prox = MCP pin -> PIP pin and y_clamp = the
    cord clamp's y, both Fusion expressions or None (the finger's own: FINGER_L_PROX, Y_CLAMP_PROX), as in
    finger_v2.make_proximal(). skip = cut keys left out (PROX_TOOL_KEYS or PROX_CORD_KEYS): the thumb replaces the cord cuts.
    Returns the body."""
    skip = set(skip)
    bad = skip - set(PROX_TOOL_KEYS) - set(PROX_CORD_KEYS)
    if bad:
        raise ValueError(f"make_proximal(skip=...): unknown keys {sorted(bad)}")
    _src()
    rt = C.root()
    yz = rt.yZConstructionPlane
    _link_parameters()
    _prox_parameters(l_prox, y_clamp, skip)
    y_pip, zpip, ztop = mm("L_PROX"), mm("Z_PIP"), mm("Z_TOP")

    # 1 ------------------------------------------------------------------ link body
    with group("Link body: 15.2 square section from the base lugs to the PIP pin, palm edges R2, back edges chamfered 1  "
               "[link_box]"):
        body = _link_box("FINGER_W_BASE", "Z_MID1 - FINGER_D_BASE / 2", "Z_TOP", "Y0", "L_PROX", body_name)

    # 2 ------------------------------------------------------------------ PIP fork lug
    with group("Fork lug at the PIP: round front and palm side, 45° up to the back (prints on its back), back edges "
               "chamfered like the body's  [lug_end]"):
        s = Sketch(yz, "SK Fork lug outline (side view)")
        r = mm("R_LUG_PROX")
        t = r / SQ2
        zb = ztop - zpip
        A = s.point((0, y_pip - mm("LUG_BACK"), ztop))
        B = s.point((0, y_pip + 2 * t - zb, ztop))
        D = s.point((0, y_pip, zpip - r))
        E = s.point((0, y_pip - mm("LUG_BACK"), zpip - r))
        arc = s.arc3(D, (0, y_pip + r, zpip), (0, y_pip + t, zpip + t))
        end = arc.endSketchPoint
        top = s.line(A, B)
        bevel = s.line(B, end)
        bottom = s.line(D, E)
        s.line(E, A)
        s.at(arc.centerSketchPoint, "y", "L_PROX")
        s.at(arc.centerSketchPoint, "z", "Z_PIP")
        s.radius(arc, "R_LUG_PROX")
        s.tangent(arc, bevel)
        s.tangent(arc, bottom)
        s.angle(top, bevel, "BEVEL_ANGLE", (0, y_pip + 2 * t - zb + 1.0, ztop - 0.3))
        s.at(A, "y", "L_PROX - LUG_BACK")
        s.at(A, "z", "Z_TOP")
        s.done()
        f = C.extrude_sym(s.profiles(), "FINGER_W_BASE", "new", "Fork lug (its own body) [lug_end]")
        lug = f.bodies.item(0)
        lug.name = "Fork lug (tool)"
        M.chamfer(_y_edges_at(lug, ztop, 2, "the lug's back edges"), "EDGE_C", "Lug back edges chamfer 1 [lug_end chamfer EDGE_C]")
        M.combine(body, [lug], "join", "Join the lug to the body [lug_end]")

    # 3 ------------------------------------------------------------------ PIP fork slot
    with _opt_group(("pip_slot",), skip, "PIP fork slot: where the distal's tongue turns  [pip_slot]"):
        s = Sketch(rt.xYConstructionPlane, "SK PIP fork slot (top view)")
        rect(s, ("x", "y"), {"x": "-SLOT_W / 2", "y": "L_PROX - (R_TONGUE2 + SLOT_BACK)"},
             {"x": "SLOT_W / 2", "y": "L_PROX - (R_TONGUE2 + SLOT_BACK) + SLOT_LEN"})
        s.done()
        C.extrude_through(s.profiles(), "cut", "PIP fork slot, through the part [pip_slot]")

    # 4 ------------------------------------------------------------------ MCP tongue
    with group("MCP tongue: round palm-side end, back flush, heel behind the pin that stops against the knuckle block's "
               "slot wall  [tongue]"):
        _tongue("R_TONGUE1", "HEEL_Y1", "TONGUE_END_Y", "Z_TOP", "MCP tongue [tongue]")

    # 5 ------------------------------------------------------------------ pin holes
    with _opt_group(("mcp_pin", "pip_pin"), skip, "Pin holes: teardrops, roof toward the palm (the link prints on its back)  "
                                                  "[mcp_pin, pip_pin]"):
        if "mcp_pin" not in skip:
            s = Sketch(yz, "SK MCP pin hole (teardrop, side view)")
            M.teardrop(s, "y", (0.0, 0.0), "PIN_RUN", at=s.o, roof=-1)
            s.done()
            C.extrude_through(s.profiles(), "cut", "MCP pin hole Ø3.2, turns on the pin [mcp_pin]")
        if "pip_pin" not in skip:
            s = Sketch(yz, "SK PIP pin hole (teardrop, side view)")
            M.teardrop(s, "y", (y_pip, zpip), "PIN_PRESS", at=("L_PROX", "Z_PIP"), roof=-1)
            s.done()
            C.extrude_through(s.profiles(), "cut", "PIP pin hole Ø3.0, pin held in the lugs [pip_pin]")

    # 6 ------------------------------------------------------------------ tendon channel and liner bores (tilted)
    rise = math.degrees(C.ev("CH_ANGLE", "deg"))
    with _opt_group(("channel", "liner_mcp", "liner_pip"), skip,
                    f"Tendon channel and liner bores: teardrops along the tendon line (it rises {rise:.1f}° from MCP to PIP)  "
                    "[channel, liner_mcp, liner_pip]"):
        s = Sketch(yz, "SK Tendon line (side view)")
        A = s.point((0, mm("CH_A_Y"), mm("Z_TENDON_MCP")))
        B = s.point((0, mm("CH_B_Y"), mm("Z_TENDON_PIP")))
        line = s.line(A, B, construction=True)
        s.at(A, "y", "CH_A_Y")
        s.at(A, "z", "Z_TENDON_MCP")
        s.at(B, "y", "CH_B_Y")
        s.at(B, "z", "Z_TENDON_PIP")
        s.done()
        th = C.ev("CH_ANGLE", "deg")
        d = (0.0, math.cos(th), math.sin(th))                 # the line's direction, a -> b
        if "channel" not in skip or "liner_mcp" not in skip:
            pl = M.plane_on_path(line, 0.0, "Plane square to the tendon line at its MCP end")
            s = Sketch(pl, "SK Tendon channel and MCP liner bore (teardrops square to the line)")
            M.teardrop_local(s, "LINER_D")
            M.teardrop_local(s, "CH")
            s.done()
            if "channel" not in skip:
                C.extrude_toward(s.profiles(within("CH")), "CH_LEN", "cut", "Tendon channel, MCP to PIP [channel]", d)
            if "liner_mcp" not in skip:
                C.extrude_toward(s.profiles(within("LINER_D")), "LINER_MCP_LEN", "cut",
                                 "MCP liner bore (PTFE stub) [liner_mcp]", d)
        if "liner_pip" not in skip:
            pl = M.plane_on_path(line, 1.0, "Plane square to the tendon line at its PIP end")
            s = Sketch(pl, "SK PIP liner bore (teardrop square to the line)")
            M.teardrop_local(s, "LINER_D")
            s.done()
            C.extrude_toward(s.profiles(), "LINER_PIP_LEN", "cut", "PIP liner bore (PTFE stub) [liner_pip]",
                             (0.0, -d[1], -d[2]))

    # 7 ------------------------------------------------------------------ flexion relief
    with _opt_group(("relief",), skip, "Flexion relief under the PIP: palm side cut away, ceiling 0.1 above the lug circle  "
                                       "[relief]"):
        s = Sketch(yz, "SK Flexion relief (side view)")
        rect(s, ("y", "z"), {"y": "Y_EXIT", "z": "RELIEF_LOW"}, {"y": "L_PROX + RELIEF_FRONT", "z": "Z_RELIEF"})
        s.done()
        C.extrude_sym(s.profiles(), "FINGER_W_BASE + RELIEF_W_EXTRA", "cut", "Flexion relief [relief]")

    # 8 ------------------------------------------------------------------ return cord
    with _opt_group(PROX_CORD_KEYS, skip, "Return cord: MCP lane over the tongue heel to the clamp, PIP lane on to the fork "
                                          "slot, the M2 countersunk clamp  [mcp_lane, heel_groove, pip_lane, clamp]"):
        if "mcp_lane" not in skip:
            _lane("CORD_W", "CORD_Y_A", "Y_CLAMP", "Z_TOP", "MCP lane, from over the tongue heel to the clamp [mcp_lane]")
        if "heel_groove" not in skip:
            _heel_groove("HEEL_Y1", "Z_TOP", "CORD_W", "Heel groove: the lane cut down to the heel chamfer [heel_groove]")
        if "pip_lane" not in skip:
            _lane("CORD_W_PIP", "Y_CLAMP", "L_PROX", "Z_TOP", "PIP lane, two strands, from the clamp to the fork slot [pip_lane]")
        if "clamp" not in skip:
            clamp_cut("Y_CLAMP", "Z_TOP", "Clamp: M2 countersunk seat, pilot, drill point [clamp]")

    C.own_count(verbose=False)
    return body


# ------------------------------------------------------------------ the distal link (make_distal)
def _dist_parameters(l_mid, l_tip, dip, y_clamp, skip=()):
    S = _src()
    for n in ("FINGER_D_TIP", "FSR_POCKET_D", "FSR_POCKET_DEPTH", "FINGERTIP_END_R"):
        param(n)
    check_same("FINGER_D_TIP", (FV, "W3"))
    check_same("FINGER_D_TIP", (FV, "D3"))
    check_same("FINGERTIP_END_R", (FV, "TIP_END_R"))
    cad("TIP_BEVEL_FROM", (FV, "TIP_BEVEL_FROM"), "fingertip back stays flat this far past the DIP crease, then bevels down "
        "at 45 deg")
    for fname, arg, pname, what, unit in (("L_MID", l_mid, "FINGER_L_MID", "PIP pin to the DIP crease", "mm"),
                                          ("L_TIP", l_tip, "FINGER_L_TIP", "DIP crease to the tip's end", "mm"),
                                          ("TIP_DIP", dip, "FINGER_DIP_FIXED", "the tip's fixed curl, palm-ward about the "
                                           "crease", "deg")):
        if arg is None:
            param(pname, unit=unit)
            _derived(fname, pname, f"make_distal({fname.lower()}=None): {what} = {pname}", unit=unit)
        else:
            _derived(fname, arg, f"make_distal({fname.lower()}): {what}, given by the caller", unit=unit)
    if C.ev("TIP_DIP", "deg") < 0:
        raise ValueError("make_distal(dip < 0): tip_outline() has no branch for a negative curl")
    uses_clamp_y = bool({"lane", "clamp"} - set(skip))
    if uses_clamp_y:
        if y_clamp is None:
            cad("Y_CLAMP", (FV, "Y_CLAMP_DIST"), "distal clamp screw, past the PIP pin")
        else:
            _derived("Y_CLAMP", y_clamp, "make_distal(y_clamp): the distal clamp screw, given by the caller")
    _derived("Z_MID2", "-PIP_PIN_DORSAL_OFFSET", "finger_v2.py make_distal(): the distal's mid height at the PIP")
    _derived("Z_TOP2", "Z_MID2 + FINGER_D_PIP / 2", "finger_v2.py make_distal(): the back face")
    _derived("Z_PALM", "Z_TOP2 - FINGER_D_TIP", "finger_v2.py tip_outline(): the tip's palm face before it is turned")
    _derived("Z_T", "-R_PIP", "finger_v2.py distal_tools(): z_t, the tendon line")
    _derived("Z_CORD", "Z_TOP2 - CORD_DEPTH",
             "finger_v2.py distal_cord_tools(): the groove floor, clamp_geometry(z_top2 - CORD_DEPTH)")
    _clamp_heights()
    _derived("Y0", "R_LUG_PROX + BODY_CLEAR",
             "finger_v2.py make_distal(): y0, where the body starts (clear of the proximal's lugs)")
    _derived("TONGUE_END_Y", "Y0 + TONGUE_RUN", "finger_v2.py make_distal(): the tongue's end, tongue(r, y0 + 2.0, ...)")
    _derived("HEEL_Y2", "-(R_TONGUE2 + SLOT_BACK - HEEL_GAP)", "finger_v2.py heel_y(R_TONGUE2): the heel's back face")
    _agree("HEEL_Y2", mm("HEEL_Y2"), -(S["R_TONGUE2"] + S["SLOT_BACK"] - S["HEEL_GAP"]))
    _derived("CORD_Y_A", "HEEL_Y2 - CORD_RUN", "finger_v2.py distal_cord_tools(): ya, where the lane starts")
    _inline("CH_RUN_BACK", 1.0, "finger_v2.py distal_tools(): the channel starts 1 behind the body's start (y0 - 1)")
    _inline("ANCHOR_BACK", 4.0,
            "finger_v2.py distal_tools(): the tendon's anchor sits 4 behind the crease (y_anchor = l_mid - 4)")
    _derived("Y_ANCHOR", "L_MID - ANCHOR_BACK",
             "finger_v2.py distal_tools(): y_anchor, the tendon's anchor hole and knot pocket")
    _inline("ANCHOR_TOP_RUN", 1.0, "finger_v2.py distal_tools(): the anchor hole runs 1 above the back face")
    _inline("KNOT_DEPTH", 1.5, "finger_v2.py distal_tools(): the knot pocket's cone starts 1.5 below the back face")
    _inline("KNOT_R0", 0.6, "finger_v2.py distal_tools(): the knot pocket cone's radius at its bottom")
    _inline("KNOT_R1", 2.6, "finger_v2.py distal_tools(): ... and at its top (45 deg: it grows as fast as it rises)")
    _inline("KNOT_H", 2.0, "finger_v2.py distal_tools(): the knot pocket cone's height")
    _derived("KNOT_R_BACK", "KNOT_R0 + (KNOT_R1 - KNOT_R0) * KNOT_DEPTH / KNOT_H",
             "finger_v2.py KNOT_R_BACK: the knot pocket's radius at the back face")
    _agree("KNOT_R_BACK", mm("KNOT_R_BACK"), S["KNOT_R_BACK"])
    _inline("TIP_REAR_RUN", 1.0, "finger_v2.py tip_outline(): the tip starts 1 mm inside the middle section (ys)")
    _inline("PAD_BACK", 8.0, "finger_v2.py pad_point(back=8.0): the pad's centre this far from the tip's end")
    _inline("PAD_AXIS_L", 3.0, "this mirror: length of the construction line along the pad's normal that carries the "
            "pocket's sketch plane (any length)")
    # tip_outline(): where the tip's palm face starts, turned `dip` about the crease
    _derived("TIP_P0_Y", "L_MID + (Z_PALM - Z_MID2) * sin(TIP_DIP)",
             "finger_v2.py tip_outline(): p0, the palm face's start at the crease, turned about it (y)")
    _derived("TIP_P0_Z", "Z_MID2 + (Z_PALM - Z_MID2) * cos(TIP_DIP)", "finger_v2.py tip_outline(): p0 (z)")
    _derived("TIP_YS", "min(TIP_P0_Y; L_MID) - TIP_REAR_RUN", "finger_v2.py tip_outline(): ys, the outline's rear end")
    _derived("PAD_ALONG", "L_TIP - PAD_BACK",
             "finger_v2.py pad_point(): the pad's centre, along the palm face from the crease")
    _derived("PAD_PALM_OFF", "Z_PALM - Z_MID2", "finger_v2.py pad_point(): the palm face's offset from the mid height")
    _derived("PAD_Y", "L_MID + PAD_ALONG * cos(TIP_DIP) + PAD_PALM_OFF * sin(TIP_DIP)",
             "finger_v2.py pad_point(): the pad's centre (y), the sensor pocket's centre")
    _derived("PAD_Z", "Z_MID2 - PAD_ALONG * sin(TIP_DIP) + PAD_PALM_OFF * cos(TIP_DIP)", "finger_v2.py pad_point(): (z)")
    s_ = C.ev("TIP_DIP", "deg")
    along, off = mm("L_TIP") - 8.0, mm("Z_PALM") - mm("Z_MID2")
    _agree("PAD_Y", mm("PAD_Y"), mm("L_MID") + along * math.cos(s_) + off * math.sin(s_))
    _agree("PAD_Z", mm("PAD_Z"), mm("Z_MID2") - along * math.sin(s_) + off * math.cos(s_))
    # the source's asserts
    if uses_clamp_y:
        g_top = mm("CLAMP_R_TOP")
        if mm("Y_ANCHOR") - mm("KNOT_R_BACK") - (mm("Y_CLAMP") + g_top) < C.P.MIN_WALL:
            raise ValueError("the distal clamp is too close to the tendon knot pocket (distal_cord_tools() asserts this): "
                             "give make_distal a smaller y_clamp")
        if mm("Y_CLAMP") - g_top - mm("PIN_RUN") / 2 < C.P.MIN_WALL:
            raise ValueError("the distal clamp is too close to the PIP pin (distal_cord_tools() asserts this)")
    if l_mid is None:
        _agree("Z_CORD", mm("Z_CORD"), mm("Z_TOP2") - S["CORD_DEPTH"])


def _tip_points():
    """tip_outline() of finger_v2.py, evaluated for the open design's values: the points the outline sketch is drawn
    through (mm, (y, z) in the PIP pin frame). The sketch's dimensions are parameter expressions; each is checked against
    the point drawn here."""
    l_mid, l_tip = mm("L_MID"), mm("L_TIP")
    a = C.ev("TIP_DIP", "deg")
    z_mid2, z_top2 = mm("Z_MID2"), mm("Z_TOP2")
    r = mm("FINGERTIP_END_R")
    cy, cz = l_mid, z_mid2

    def turn(y, z):
        dy, dz = y - cy, z - cz
        return (cy + dy * math.cos(a) + dz * math.sin(a), cz - dy * math.sin(a) + dz * math.cos(a))

    z_palm = z_top2 - mm("FINGER_D_TIP")
    p0, p1, p2 = turn(l_mid, z_palm), turn(l_mid + l_tip, z_palm), turn(l_mid + l_tip, z_top2)
    slope = (p1[1] - p0[1]) / (p1[0] - p0[0])
    ys = min(p0[0], l_mid) - mm("TIP_REAR_RUN")
    ps = (ys, p0[1] + slope * (ys - p0[0]))
    ya = l_mid + mm("TIP_BEVEL_FROM")
    if a <= 0:
        pb = p2
    else:
        ey, ez = p2[0] - p1[0], p2[1] - p1[1]
        s = (z_top2 - p1[1] - p1[0] + ya) / (ez + ey)
        pb = (p1[0] + s * ey, p1[1] + s * ez)

    def unit(v):
        n = math.hypot(*v)
        return (v[0] / n, v[1] / n)

    u_end, u_pad = unit((pb[0] - p1[0], pb[1] - p1[1])), unit((ps[0] - p1[0], ps[1] - p1[1]))
    t_end = (p1[0] + r * u_end[0], p1[1] + r * u_end[1])
    t_pad = (p1[0] + r * u_pad[0], p1[1] + r * u_pad[1])
    c = (p1[0] + r * (u_end[0] + u_pad[0]), p1[1] + r * (u_end[1] + u_pad[1]))
    k = unit((p1[0] - c[0], p1[1] - c[1]))
    mid = (c[0] + r * k[0], c[1] + r * k[1])
    return dict(a=a, p0=p0, ys=ys, ya=ya, ps=ps, pb=pb, t_end=t_end, t_pad=t_pad, mid=mid)


def _tip_body(rt):
    """tip_outline() + yz_prism + the edge treatment of make_distal(): the fingertip as its own body, back and bevel edges
    chamfered EDGE_C, palm and end edges rounded EDGE_R. Returns the body (not yet joined to the middle section)."""
    yz = rt.yZConstructionPlane
    g = _tip_points()
    bevel = g["a"] > 0
    z_top2 = mm("Z_TOP2")
    s = Sketch(yz, "SK Fingertip outline (side view)")
    B0 = s.point((0, g["ys"], z_top2))
    PB, TE, TP, PS = (s.point((0,) + g[k]) for k in ("pb", "t_end", "t_pad", "ps"))
    if bevel:
        B1 = s.point((0, g["ya"], z_top2))
        back = s.line(B0, B1)
        bev = s.line(B1, PB)
    else:
        back = s.line(B0, PB)
    end = s.line(PB, TE)
    arc = s.arc3(TE, (0,) + g["mid"], TP)
    pad = s.line(TP, PS)
    s.line(PS, B0)
    s.at(B0, "z", "Z_TOP2")
    s.at(B0, "y", "TIP_YS")
    s.radius(arc, "FINGERTIP_END_R")
    s.tangent(arc, end)
    s.tangent(arc, pad)
    P0 = s.point((0,) + g["p0"])
    s.at(P0, "y", "TIP_P0_Y")
    s.at(P0, "z", "TIP_P0_Z")
    s.coincident(P0, pad)
    s.dist(P0, TP, None, "L_TIP - FINGERTIP_END_R")
    if bevel:
        s.at(B1, "y", "L_MID + TIP_BEVEL_FROM")
        s.angle(back, bev, "BEVEL_ANGLE", (0, g["ya"] + 1.5, z_top2 - 0.5))
        s.perpendicular(end, pad)
        s.angle(back, pad, "TIP_DIP", (0, mm("L_MID") + 8.0, 0.0))
    s.done()
    f = C.extrude_sym(s.profiles(), "FINGER_D_TIP", "new", "Fingertip (its own body) [tip_outline, yz_prism]")
    tip = f.bodies.item(0)
    tip.name = "Fingertip (tool)"
    half, edge_c = mm("FINGER_D_TIP") / 2, mm("EDGE_C")
    l_mid = mm("L_MID")

    def side(b):            # on one of the two side faces of the tip
        return abs(abs(b[0]) - half) < 1e-3 and abs(b[3] - b[0]) < 1e-6

    def deg45(b):           # a straight edge running at 45 deg in the YZ plane (the back bevel)
        return b[4] - b[1] > 1 and abs((b[4] - b[1]) - (b[5] - b[2])) < 1e-3

    flat = M.edges(tip, lambda k, b: k == "line" and side(b) and abs(b[2] - z_top2) < 1e-3 and abs(b[5] - z_top2) < 1e-3
                   and b[4] - b[1] > 1)
    bev_e = M.edges(tip, lambda k, b: k == "line" and side(b) and deg45(b)) if bevel else []
    M.chamfer(M.need(flat + bev_e, 4 if bevel else 2, "back and bevel edges of the tip's side faces"), "EDGE_C",
              "Back and bevel edges chamfer 1 [make_distal chamfer EDGE_C]")

    def palm_end(k, b):     # the side-face edges of the palm face, the rounded end and the end face, and the chamfer's end
        cy_, cz_ = (b[1] + b[4]) / 2, (b[2] + b[5]) / 2
        if cy_ <= l_mid - 0.5 or cz_ >= z_top2 - edge_c - 0.01:
            return False
        if k == "arc":
            return side(b)
        if k != "line":
            return False
        if side(b):
            return not deg45(b)
        return abs((b[3] - b[0]) - edge_c) < 1e-3 and abs(b[1] - b[4]) > 0.05          # the chamfer's end on the end face

    C.fillet(M.need(M.edges(tip, palm_end), 8 if bevel else 6, "palm, end and chamfer-end edges of the tip"), "EDGE_R",
             "Palm and end edges R2 [make_distal fillet EDGE_R]", tangent=True)
    return tip


def make_distal(l_mid=None, l_tip=None, dip=None, y_clamp=None, skip=(), body_name="Distal v2"):
    """Draw the distal link's timeline in the open design (PIP pin frame). l_mid = PIP pin -> DIP crease, l_tip = crease ->
    tip's end, dip = the tip's fixed curl and y_clamp = the cord clamp's y: Fusion expressions (angles with their unit) or
    None (the finger's own FINGER_L_MID, FINGER_L_TIP, FINGER_DIP_FIXED, Y_CLAMP_DIST), as in finger_v2.make_distal().
    skip = cut keys left out (DIST_TOOL_KEYS or DIST_CORD_KEYS). With dip = 0 the tip has no bevel (the thumb's straight
    unit). Returns the body."""
    skip = set(skip)
    bad = skip - set(DIST_TOOL_KEYS) - set(DIST_CORD_KEYS)
    if bad:
        raise ValueError(f"make_distal(skip=...): unknown keys {sorted(bad)}")
    _src()
    rt = C.root()
    yz, xz, xy = rt.yZConstructionPlane, rt.xZConstructionPlane, rt.xYConstructionPlane
    _link_parameters()
    _dist_parameters(l_mid, l_tip, dip, y_clamp, skip)

    # 1 ------------------------------------------------------------------ middle section
    with group("Middle section: 14 square from the proximal's lugs to the DIP crease, palm edges R2, back edges chamfered 1  "
               "[link_box]"):
        body = _link_box("FINGER_D_PIP", "Z_MID2 - FINGER_D_PIP / 2", "Z_TOP2", "Y0", "L_MID", body_name)

    # 2 ------------------------------------------------------------------ fingertip
    with group("Fingertip: side outline (curled palm-ward about the crease, rounded end, 45° back bevel), 12.7 wide, back "
               "edges chamfered, palm and end edges rounded, joined to the middle section  "
               "[tip_outline, yz_prism, chamfer, fillet]"):
        tip = _tip_body(rt)
        M.combine(body, [tip], "join", "Join the fingertip to the middle section [make_distal]")

    # 3 ------------------------------------------------------------------ tongue
    with group("PIP tongue: round palm-side end, back flush, heel behind the pin that stops against the proximal's fork slot  "
               "[tongue]"):
        _tongue("R_TONGUE2", "HEEL_Y2", "TONGUE_END_Y", "Z_TOP2", "PIP tongue [tongue]")

    # 4 ------------------------------------------------------------------ PIP pin hole
    with _opt_group(("pip_pin",), skip, "PIP pin hole: teardrop, roof toward the palm  [pip_pin]"):
        s = Sketch(yz, "SK PIP pin hole (teardrop, side view)")
        M.teardrop(s, "y", (0.0, 0.0), "PIN_RUN", at=s.o, roof=-1)
        s.done()
        C.extrude_through(s.profiles(), "cut", "PIP pin hole Ø3.2, turns on the pin [pip_pin]")

    # 5 ------------------------------------------------------------------ tendon path and anchor
    keys = ("channel", "liner", "anchor_hole", "knot_pocket", "channel_end")
    with _opt_group(keys, skip, "Tendon: channel and liner bore along the palm side (teardrops), anchor hole up to the back, "
                                "knot pocket cone, drill point  [channel, liner, anchor_hole, knot_pocket, channel_end]"):
        zt, ya = mm("Z_T"), mm("Y_ANCHOR")
        if "channel" not in skip or "liner" not in skip:
            s = Sketch(xz, "SK Tendon path (rear view): liner, channel")
            a1 = M.teardrop(s, "x", (0.0, zt), "LINER_D", at=("0 mm", "Z_T"), roof=-1)
            M.teardrop(s, "x", (0.0, zt), "CH", at=a1.centerSketchPoint, roof=-1)
            s.done()
            if "channel" not in skip:
                C.extrude_span(s.profiles(within("CH")), "Y0 - CH_RUN_BACK", "Y_ANCHOR", "cut",
                               "Tendon channel, under the tongue to the anchor [channel]", "y")
            if "liner" not in skip:
                C.extrude_span(s.profiles(within("LINER_D")), "Y0", "Y0 + LINER_L", "cut",
                               "PTFE liner bore [liner]", "y")
        if "anchor_hole" not in skip:
            s = Sketch(xy, "SK Anchor hole (top view)")
            p = s.point((0, ya, 0))
            s.at(p, "x", "0 mm")
            s.at(p, "y", "Y_ANCHOR")
            s.circle(p, "CH")
            s.done()
            C.extrude_span(s.profiles(), "Z_T", "Z_TOP2 + ANCHOR_TOP_RUN", "cut",
                           "Anchor hole, from the tendon line up through the back [anchor_hole]", "z")
        if "knot_pocket" not in skip:
            s = Sketch(yz, "SK Knot pocket half section (revolved)")
            z0 = mm("Z_TOP2 - KNOT_DEPTH")
            q0 = s.point((0, ya, z0))
            q1 = s.point((0, ya + mm("KNOT_R0"), z0))
            q2 = s.point((0, ya + mm("KNOT_R1"), z0 + mm("KNOT_H")))
            q3 = s.point((0, ya, z0 + mm("KNOT_H")))
            s.line(q0, q1)
            s.line(q1, q2)
            s.line(q2, q3)
            axis = s.line(q3, q0)
            s.at(q0, "y", "Y_ANCHOR")
            s.at(q0, "z", "Z_TOP2 - KNOT_DEPTH")
            s.dist(q0, q1, "y", "KNOT_R0")
            s.dist(q0, q2, "y", "KNOT_R1")
            s.dist(q0, q3, "z", "KNOT_H")
            s.done()
            C.revolve(s.profiles(), axis, "cut", "Knot pocket: 45° cone from the back face down (glue) [knot_pocket]")
        if "channel_end" not in skip:
            s = Sketch(yz, "SK Channel end half section (revolved)")
            r0 = s.point((0, ya, zt - mm("CH") / 2))
            r1 = s.point((0, ya + mm("CH") / 2, zt))
            r2 = s.point((0, ya, zt))
            s.line(r0, r1)
            s.line(r1, r2)
            axis = s.line(r2, r0)
            s.at(r0, "y", "Y_ANCHOR")
            s.at(r0, "z", "Z_T - CH / 2")
            s.dist(r0, r1, "y", "CH / 2")
            s.at(r1, "z", "Z_T")
            s.done()
            C.revolve(s.profiles(), axis, "cut", "Channel end: 45° drill point under the anchor hole [channel_end]")

    # 6 ------------------------------------------------------------------ fingertip pad pocket
    with _opt_group(("pad_pocket",), skip, "Fingertip pad pocket for the force sensor: a disc cut into the palm face, 8 mm "
                                           "from the end  [pad_pocket]"):
        s = Sketch(yz, "SK Pad centre and its normal (side view)")
        a = C.ev("TIP_DIP", "deg")
        py, pz, ln_ = mm("PAD_Y"), mm("PAD_Z"), mm("PAD_AXIS_L")
        P = s.point((0, py, pz))
        Q = s.point((0, py - ln_ * math.sin(a), pz - ln_ * math.cos(a)))
        line = s.line(P, Q, construction=True)            # exactly along Z when dip = 0: then it is made vertical for us
        s.at(P, "y", "PAD_Y")
        s.at(P, "z", "PAD_Z")
        if abs(a) > 1e-9:
            s.at(Q, "y", "PAD_Y - PAD_AXIS_L * sin(TIP_DIP)")
        s.at(Q, "z", "PAD_Z - PAD_AXIS_L * cos(TIP_DIP)")
        s.done()
        pl = M.plane_on_path(line, 0.0, "Plane on the pad's face at its centre (square to its normal)")
        s = Sketch(pl, "SK Pad pocket (circle on the pad's face)")
        s.circle(s.o, "FSR_POCKET_D")
        s.done()
        C.extrude_sym(s.profiles(), "2 * FSR_POCKET_DEPTH", "cut", "Pad pocket Ø8.2, 0.4 deep [pad_pocket]")

    # 7 ------------------------------------------------------------------ return cord
    with _opt_group(DIST_CORD_KEYS, skip, "Return cord: PIP lane from over the tongue heel to the clamp, the M2 countersunk "
                                          "clamp  [lane, heel_groove, clamp]"):
        if "lane" not in skip:
            _lane("CORD_W_PIP", "CORD_Y_A", "Y_CLAMP", "Z_TOP2", "PIP lane, from over the tongue heel to the clamp [lane]")
        if "heel_groove" not in skip:
            _heel_groove("HEEL_Y2", "Z_TOP2", "CORD_W_PIP", "Heel groove: the lane cut down to the heel chamfer [heel_groove]")
        if "clamp" not in skip:
            clamp_cut("Y_CLAMP", "Z_TOP2", "Clamp: M2 countersunk seat, pilot, drill point [clamp]")

    C.own_count(verbose=False)
    return body


# ------------------------------------------------------------------ entry points
MAKERS = {"proximal": lambda: make_proximal(), "distal": lambda: make_distal()}
SOURCE_OF = {"proximal": "make_proximal()", "distal": "make_distal()"}


def build(name):
    """Rebuild one design and save a new version."""
    sources()
    return M.build(FOLDER, name, MAKERS[name],
                   f"Real finger_v2 {SOURCE_OF[name]} mirrored from build123d (study/real_history/finger_v2)")


def open_saved(name):
    return M.open_saved(FOLDER, name)


# front = the back of the finger (cord lanes, clamps), right = the side (pin teardrops, heel, relief), back = the palm side
VIEWS = {"proximal": ("iso", "front", "right", "back"), "distal": ("iso", "front", "right", "back")}


def shots(name):
    M.shots(name, VIEWS[name])
