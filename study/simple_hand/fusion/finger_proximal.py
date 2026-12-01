"""Study hand: the finger's proximal link (knuckle MCP -> middle joint PIP), simplified.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design
`finger_proximal` in Odinv1/study_hand with a short, grouped, fully constrained timeline: ONE side-profile
sketch draws the link body, the MCP tongue (heel stop and all) and both pin holes; ONE top-view sketch
draws the fork slot and the clamp screw hole; ONE line makes the tendon channel; one fillet.
Real part: cad/finger_v2 (make_proximal). Study sheet: study/simple_hand/finger_proximal.md.

Frame = the real part's export frame (cad/finger_v2/export/proximal.step): MCP pin axis = X axis
through the origin, the finger points +Y, +Z = back of the finger. Fusion is Y-up, so the Front view
looks at the back of the finger with the finger pointing up the screen.

build("thumb") builds the thumb's first link, design `thumb_proximal` (real part: cad/thumb_v1 make_proximal,
study sheet study/simple_hand/thumb.md), with the same steps: THUMB_L_PROX long, two cord clamps (the MCP cord's
off the centre line at THUMB_MCP_CORD_X, the IP cord's on it) and a slot through the MCP tongue for the free pulley
(the tongue becomes two cheeks). Same frame, with the MCP pin on the carrier's fork (the thumb's fork frame); the
thumb's joints are called MCP and IP. build() with no argument builds the finger link exactly as before.
"""

import _common as C
from _common import Sketch, group, local, mm, param

NAME = "finger_proximal"
UP = (0, 0, 1)
VARIANTS = {
    "finger": dict(name="finger_proximal", L="FINGER_L_PROX"),
    "thumb": dict(name="thumb_proximal", L="THUMB_L_PROX"),
}
V = dict(VARIANTS["finger"], key="finger")       # the variant being built (set by build())


def _t(text):
    """Feature names: the thumb's middle joint is its IP joint (the finger's PIP)."""
    return text if V["key"] == "finger" else text.replace("PIP", "IP")


def _parameters():
    L = V["L"]
    for n in (L, "FINGER_W_BASE", "FINGER_D_BASE", "FINGER_D_PIP", "MCP_PIN_DORSAL_OFFSET",
              "PIP_PIN_DORSAL_OFFSET", "KNUCKLE_LUG_T", "LUG_SIDE_GAP", "PIN_D", "CLEAR_PIN_RUNNING",
              "CLEAR_PIN_PRESS", "R_MCP", "R_PIP", "TENDON_D", "TENDON_HOLE_EXTRA"):
        param(n)
    param("SCREW_PILOT", key="M2")
    param("CSK_HEAD_D", key="M2")
    # how the link's own sizes follow from the params
    local("Z_BACK", "FINGER_D_BASE / 2 - MCP_PIN_DORSAL_OFFSET",
          "back face height above the MCP pin axis (the pin sits MCP_PIN_DORSAL_OFFSET toward the back)")
    local("Z_PALM", "FINGER_D_BASE / 2 + MCP_PIN_DORSAL_OFFSET", "palm face depth below the MCP pin axis")
    local("PIP_PIN_DROP", "FINGER_D_PIP / 2 - PIP_PIN_DORSAL_OFFSET - Z_BACK",
          "the PIP pin sits this far palm-side of the MCP pin, so the backs of both links are flush "
          "(finger_v2.py Z_PIP)")
    local("R_LUG_BASE", "6.5 mm", "finger_v2.py R_LUG_BASE: round end of the knuckle block's fork lugs")
    local("BODY_START", "R_LUG_BASE + 0.5 mm",
          "the full-width body starts 0.5 mm clear of the knuckle block's lugs (finger_v2.py y0)")
    local("R_LUG", "6 mm", "finger_v2.py R_LUG_PROX: round end of this link's PIP fork lugs")
    local("R_TONGUE", "4.6 mm", "finger_v2.py R_TONGUE1: round palm-side end of the MCP tongue")
    local("R_TONGUE_NEXT", "4.5 mm",
          "finger_v2.py R_TONGUE2: round end of the distal's tongue; sets this fork slot's back wall")
    local("SLOT_BACK", "1 mm", "finger_v2.py: a fork slot's back wall is this far behind the tongue's round end")
    local("HEEL_GAP", "0.15 mm",
          "finger_v2.py: heel stop face this far in front of the slot wall when straight (stops ~2 deg past straight)")
    local("HEEL_Y", "R_TONGUE + SLOT_BACK - HEEL_GAP", "heel stop face, this far behind the MCP pin")
    local("TONGUE_W", "FINGER_W_BASE - 2 * KNUCKLE_LUG_T - 2 * LUG_SIDE_GAP",
          "tongue width: base width minus two fork lugs and two side gaps")
    local("SLOT_W", "TONGUE_W + 2 * LUG_SIDE_GAP", "fork slot width: the next tongue plus a side gap each side")
    local("RELIEF_Y", f"{L} - (FINGER_D_PIP / 2 + PIP_PIN_DORSAL_OFFSET + 0.7 mm)",
          "the palm side steps up from here forward so the distal's palm corner clears when the PIP bends "
          "(finger_v2.py relief_pip_y); two lines in the side profile, not a feature")
    local("CUT_RUNOUT", "1 mm", "cuts run 1 mm past the face they open onto, so they cut cleanly")
    local("TENDON_CH", "TENDON_D + TENDON_HOLE_EXTRA + 0.3 mm",
          "tendon channel: coupon hole size + 0.3 mm for a long channel (finger_v2.py CH)")
    if V["key"] == "finger":
        local("Y_CLAMP", "12.5 mm", "finger_v2.py Y_CLAMP_PROX: cord clamp screw this far in front of the "
              "MCP pin (MCP cord 34.5 mm free, research/calcs/return_cords.py)")
    else:
        local("Y_CLAMP", "10.6 mm", "thumb_v1.py Y_CLAMP_MCP: the MCP cord's clamp screw this far in front of the "
              "MCP pin, on the cord's lane THUMB_MCP_CORD_X off the centre line")
    local("PILOT_BELOW_TIP", "1 mm", "finger_v2.py: the pilot hole runs 1 mm past the screw tip")
    local("CORD_SCREW_L", "6 mm", "M2 x 6 clamp screw, overall length; until measured (T0)", tag="DEFAULT")
    local("M2_D", "2 mm", "M2 thread outside diameter; until measured (T0)", tag="DEFAULT")
    local("M2_HEAD_H", "1.3 mm", "M2 button head height (ISO 7380, about); until measured (T0)", tag="DEFAULT")
    local("PIP_PIN_L", "16 mm", "steel PIP pin 3 x 16 (cad/finger_v2 README, bought parts); until measured (T0)",
          tag="DEFAULT")
    local("EDGE_R", "2 mm", "finger_v2.py EDGE_R: palm-side long edges rounded")
    if V["key"] == "thumb":
        param("THUMB_MCP_CORD_X")
        param("THUMB_PULLEY", key="w", as_name="PULLEY_W")
        param("THUMB_PULLEY", key="r_rim", as_name="PULLEY_RIM_R")
        local("Y_CLAMP_IP", "15.55 mm", "thumb_v1.py Y_CLAMP_IP: the IP cord's clamp screw, on the centre line")
        local("PULLEY_SLOT_D", "2 * (PULLEY_RIM_R + 0.3 mm)", "slot for the free pulley through the MCP tongue "
              "(pulley rim + 0.3, thumb_v1 PULLEY_SLOT_R)")
        local("PULLEY_SLOT_W", "PULLEY_W + 0.4 mm", "pulley slot width: the pulley + 0.2 a side; the tongue becomes "
              "two cheeks")


def build(variant="finger"):
    V.clear()
    V.update(VARIANTS[variant], key=variant)
    LP = V["L"]
    thumb = variant == "thumb"
    des = C.open_or_create(V["name"])
    rt = C.root()
    yz, xy = rt.yZConstructionPlane, rt.xYConstructionPlane
    _parameters()

    L, zb, zp = mm(LP), mm("Z_BACK"), -mm("Z_PALM")
    y0, yr, rl = mm("BODY_START"), mm("RELIEF_Y"), mm("R_LUG")
    zpip = -mm("PIP_PIN_DROP")
    run = mm("CUT_RUNOUT")
    r, hy = mm("R_TONGUE"), -mm("HEEL_Y")
    k = 0.7071067811865476

    def cy(pr):
        return C.profile_centroid(pr)[1]

    # 1 -------------------------------------------------------------- one side profile: body + tongue + holes
    with group("Body and MCP tongue: one side profile"):
        s = Sketch(yz, "SK Side profile: body, MCP tongue, both pin holes")
        pin = s.point((0, L, zpip))                      # the PIP pin axis
        s.at(pin, "y", LP)
        s.at(pin, "z", "-PIP_PIN_DROP")
        A, B, Cc, D = (s.point(p) for p in ((0, y0, zp), (0, yr, zp), (0, yr, zpip - rl), (0, L, zpip - rl)))
        E, Fp, G = (s.point(p) for p in ((0, L + rl, zpip), (0, L + rl, zb), (0, y0, zb)))
        T3, T1 = s.point((0, y0, -r)), s.point((0, hy, zb))
        T4, T5, T6 = (s.point(p) for p in ((0, 0, -r), (0, -r, 0), (0, hy, 0)))
        # the body outline (the PIP end is a round arc about the PIP pin)
        s.line(A, B)
        s.line(B, Cc)
        cd = s.line(Cc, D)
        arc = s.arc3(D, (0, L + rl * k, zpip - rl * k), E)
        ef = s.line(E, Fp)
        s.line(Fp, G)
        s.line(G, T3)                                    # the body's rear edge, split where the tongue meets it
        s.line(T3, A)
        s.coincident(arc.centerSketchPoint, pin)
        s.tangent(arc, cd)
        s.tangent(arc, ef)
        s.radius(arc, "R_LUG")
        s.at(A, "y", "BODY_START")
        s.at(A, "z", "-Z_PALM")
        s.at(G, "z", "Z_BACK")
        s.at(B, "y", "RELIEF_Y")
        # the MCP tongue outline (it shares the edge G-T3 with the body); its last line is the heel stop face
        s.line(T1, G)
        t34 = s.line(T3, T4)
        arc2 = s.arc3(T4, (0, -r * k, -r * k), T5)
        s.line(T5, T6)
        s.line(T6, T1)
        s.coincident(arc2.centerSketchPoint, s.o)
        s.tangent(arc2, t34)
        s.align(T5, s.o, "y")
        s.radius(arc2, "R_TONGUE")
        s.at(T6, "y", "-HEEL_Y")
        # the two pin holes
        s.circle(s.o, "PIN_D + CLEAR_PIN_RUNNING")       # MCP: the pin turns in the tongue
        s.circle(pin, "PIN_D + CLEAR_PIN_PRESS")         # PIP: the pin is pressed into the fork lugs
        s.done()
        f = C.extrude_sym(s.profiles(lambda pr: pr.profileLoops.count == 2 and cy(pr) > y0), "FINGER_W_BASE",
                          "new", _t("Link body (with the PIP pin hole)"))
        f.bodies.item(0).name = "Proximal link"
        C.extrude_sym(s.profiles(lambda pr: pr.profileLoops.count == 2 and cy(pr) < y0), "TONGUE_W", "join",
                      "MCP tongue (with its pin hole and heel stop)")

    # 2 -------------------------------------------------------------- one top view: fork slot + clamp hole
    with group("PIP fork slot and clamp screw hole: one top view" if not thumb
               else "IP fork slot and the two clamp screw holes: one top view"):
        s = Sketch(xy, "SK Top view: fork slot, clamp screw hole" if not thumb
                   else "SK Top view: fork slot, 2 clamp screw holes")
        sw = mm("SLOT_W")
        ys = L - mm("R_TONGUE_NEXT") - mm("SLOT_BACK")
        pts, _ = s.rect((-sw / 2, ys, 0), (sw / 2, L + rl + run, 0))
        s.at(pts[0], "x", "-SLOT_W / 2")
        s.at(pts[2], "x", "SLOT_W / 2")
        s.at(pts[0], "y", f"{LP} - R_TONGUE_NEXT - SLOT_BACK")
        s.at(pts[2], "y", f"{LP} + R_LUG + CUT_RUNOUT")
        clamps = [("0 mm", "Y_CLAMP")] if not thumb else [("THUMB_MCP_CORD_X", "Y_CLAMP"), ("0 mm", "Y_CLAMP_IP")]
        for x_expr, y_expr in clamps:
            cp = s.point((mm(x_expr), mm(y_expr), 0))
            s.at(cp, "x", x_expr)
            s.at(cp, "y", y_expr)
            s.circle(cp, "SCREW_PILOT_M2")
        s.done()
        C.extrude_through(s.profiles(lambda pr: not C.profile_radii(pr)), "cut", _t("PIP fork slot"))
        C.extrude_two_toward(s.profiles(C.has_radii("SCREW_PILOT_M2")), "Z_BACK + CUT_RUNOUT",
                             "CORD_SCREW_L + PILOT_BELOW_TIP - Z_BACK", "cut",
                             "Clamp screw hole (M2, plain pilot from the back)" if not thumb
                             else "Clamp screw holes: MCP cord (off the centre line) and IP cord (M2, plain pilots "
                             "from the back)", UP)

    if thumb:   # ------------------------------------------------ the pulley's slot through the MCP tongue
        with group("Pulley slot: the MCP tongue split into two cheeks"):
            s = Sketch(yz, "SK Pulley slot (round the MCP pin)")
            s.circle(s.o, "PULLEY_SLOT_D")
            s.done()
            C.extrude_sym(s.profiles(C.has_radii("PULLEY_SLOT_D")), "PULLEY_SLOT_W", "cut",
                          "Pulley slot (the pulley turns free on the MCP pin between the cheeks)")

    # 3 -------------------------------------------------------------- tendon
    with group("Tendon path: palm-side channel at the moment arms"):
        s = Sketch(yz, "SK Tendon line")
        pp = s.sk.project(pin).item(0)
        a = s.point((0, y0 - run, -mm("R_MCP")))
        b = s.point((0, yr + run, zpip - mm("R_PIP")))
        ln = s.line(a, b)
        s.at(a, "y", "BODY_START - CUT_RUNOUT")
        s.at(a, "z", "-R_MCP")
        s.at(b, "y", "RELIEF_Y + CUT_RUNOUT")
        s.at(b, "z", "-R_PIP", ref=pp)
        s.done()
        C.pipe(ln, "TENDON_CH", "cut", "Tendon channel")

    # 4 -------------------------------------------------------------- the one fillet
    w2 = mm("FINGER_W_BASE") / 2
    body = rt.bRepBodies.itemByName("Proximal link")      # fresh handle after the cuts
    edges = C.edges_where(body, lambda p, q: C.near(p[2], zp) and C.near(q[2], zp) and
                          C.near(abs(p[0]), w2) and C.near(p[0], q[0]) and abs(p[1] - q[1]) > 1)
    if len(edges) != 2:
        raise RuntimeError(f"expected 2 palm-side long edges, found {len(edges)}")
    C.fillet(edges, "EDGE_R", "Palm-side edges rounded")

    # 5 -------------------------------------------------------------- bought parts
    with group(_t("Bought part: PIP pin, pressed into this link's fork")):
        C.pin_x(_t("Pin Ø3 × 16 (PIP)"), LP, "-PIP_PIN_DROP", "PIN_D", "PIP_PIN_L")
    if not thumb:
        with group("Bought part: M2 cord clamp screw"):
            C.button_screw("M2 × 6 button head (proximal cord clamp)", "Y_CLAMP", "Z_BACK",
                           "CSK_HEAD_D_M2", "M2_HEAD_H", "M2_D", "CORD_SCREW_L")
    else:
        with group("Bought parts: 2 M2 cord clamp screws"):
            C.button_screw_xy("M2 × 6 button head (MCP cord clamp)", "THUMB_MCP_CORD_X", "Y_CLAMP", "Z_BACK",
                              "CSK_HEAD_D_M2", "M2_HEAD_H", "M2_D", "CORD_SCREW_L")
            C.button_screw("M2 × 6 button head (IP cord clamp)", "Y_CLAMP_IP", "Z_BACK",
                           "CSK_HEAD_D_M2", "M2_HEAD_H", "M2_D", "CORD_SCREW_L")

    C.own_count()
    C.finish("Study hand: proximal link simplified (study/simple_hand/fusion/finger_proximal.py)" if not thumb
             else "Study hand: thumb proximal link (study/simple_hand/fusion/finger_proximal.py, build('thumb'))")
    return des


def shots(name=NAME):
    for v in ("front", "right", "iso", "back"):
        C.screenshot(f"{name}_{v}.png", v)


def measure():
    """Interface check: cylinders (holes, pins) and side faces of the link body."""
    for comp_name, b in C.all_bodies():
        if comp_name is None:
            for cyl in C.cylinders(b):
                print("  cylinder d, axis, point:", cyl)
            for xf in C.x_faces(b):
                print("  side face x, y0, y1, z0, z1:", xf)
