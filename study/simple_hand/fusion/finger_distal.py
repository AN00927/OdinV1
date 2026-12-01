"""Study hand: the finger's distal link (middle joint PIP -> fingertip), simplified.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design
`finger_distal` in Odinv1/study_hand with a short, grouped, fully constrained timeline: ONE side-profile
sketch draws the middle section, the tip bent at the fixed DIP angle and the PIP tongue (heel stop and pin
hole included); one line makes the tendon channel; one top-view sketch holds the anchor and clamp holes;
two fillets finish it: the fingertip end, then the palm-side long edges (R2 as the real part: the middle
section's two and the tip's two pad edges, which the thumb meets in a pinch).
Real part: cad/finger_v2 (make_distal). Study sheet: study/simple_hand/finger_distal.md.

Frame = the real part's export frame (cad/finger_v2/export/distal.step, which sits at its OWN origin):
PIP pin axis = X axis through the origin, the finger points +Y, +Z = back of the finger. In the
assembly this link is placed at the proximal's PIP pin (FINGER_L_PROX along, PIP_PIN_DROP palm-ward).

build("thumb") builds the thumb's tip link, design `thumb_distal` (real part: cad/thumb_v1 make_distal =
finger_v2's distal with l_mid THUMB_L_MID, l_tip THUMB_L_DIST - THUMB_L_MID, dip 0, clamp 7 mm past the IP pin;
study sheet study/simple_hand/thumb.md), with the same steps. The thumb's tip is straight (no fixed curl), so the
tip outline is a plain box with no bevel. Same frame, at its own origin on the IP pin. build() with no argument
builds the finger link exactly as before.
"""

import math

import _common as C
from _common import Sketch, group, local, mm, param

NAME = "finger_distal"
UP = (0, 0, 1)
VARIANTS = {
    "finger": dict(name="finger_distal", LM="FINGER_L_MID", LT="FINGER_L_TIP", LT_PARAM="FINGER_L_TIP", edges=True),
    "thumb": dict(name="thumb_distal", LM="THUMB_L_MID", LT="L_TIP", LT_PARAM="THUMB_L_DIST", edges=False),
}
V = dict(VARIANTS["finger"], key="finger")       # the variant being built (set by build())


def _t(text):
    """Feature names: the thumb's joint here is its IP joint (the finger's PIP)."""
    return text if V["key"] == "finger" else text.replace("PIP", "IP")


def _parameters():
    LM = V["LM"]
    bent = V["key"] == "finger"
    for n in (LM, V["LT_PARAM"], "FINGERTIP_END_R", "FINGER_W_BASE", "FINGER_W_TIP",
              "FINGER_D_PIP", "FINGER_D_TIP", "PIP_PIN_DORSAL_OFFSET", "KNUCKLE_LUG_T", "LUG_SIDE_GAP",
              "PIN_D", "CLEAR_PIN_RUNNING", "R_PIP", "TENDON_D", "TENDON_HOLE_EXTRA"):
        param(n)
    if bent:
        param("FINGER_DIP_FIXED", unit="deg")
    else:
        local("L_TIP", "THUMB_L_DIST - THUMB_L_MID", "the tip: from the crease to the end (thumb_v1 L_TIP)")
    param("SCREW_PILOT", key="M2")
    param("CSK_HEAD_D", key="M2")
    local("Z_BACK", "FINGER_D_PIP / 2 - PIP_PIN_DORSAL_OFFSET",
          "back face height above the PIP pin axis (the pin sits PIP_PIN_DORSAL_OFFSET toward the back)")
    local("Z_PALM", "FINGER_D_PIP / 2 + PIP_PIN_DORSAL_OFFSET", "palm face depth below the PIP pin axis")
    local("MID_W", "FINGER_D_PIP",
          "the middle section is square: as wide as it is deep at the PIP (finger_v2.py W2 = D2)")
    local("R_LUG_PREV", "6 mm", "finger_v2.py R_LUG_PROX: round end of the proximal's PIP fork lugs")
    local("BODY_START", "R_LUG_PREV + 0.5 mm",
          "the full-width body starts 0.5 mm clear of the proximal's lugs (finger_v2.py y0)")
    local("R_TONGUE", "4.5 mm", "finger_v2.py R_TONGUE2: round palm-side end of the PIP tongue")
    local("SLOT_BACK", "1 mm", "finger_v2.py: the proximal's slot back wall is this far behind the tongue's round end")
    local("HEEL_GAP", "0.15 mm",
          "finger_v2.py: heel stop face this far in front of the slot wall when straight (stops ~2 deg past straight)")
    local("HEEL_Y", "R_TONGUE + SLOT_BACK - HEEL_GAP", "heel stop face, this far behind the PIP pin")
    local("TONGUE_W", "FINGER_W_BASE - 2 * KNUCKLE_LUG_T - 2 * LUG_SIDE_GAP",
          "tongue width: the proximal's width minus its two fork lugs and two side gaps")
    if bent:
        local("TIP_BEVEL_FROM", "10 mm", "finger_v2.py: the fingertip's back stays flat this far past the DIP crease")
        local("TIP_BEVEL_ANGLE", "45 deg", "finger_v2.py: then bevels down at 45 deg to the end", unit="deg")
    local("TIP_PAD_OFFSET", "FINGER_D_TIP - FINGER_D_PIP / 2",
          "the tip's pad face lies this far palm-side of the bent tip's centre line (tip FINGER_D_TIP deep, "
          "back flush with the middle section at the crease)")
    if V["edges"]:
        local("EDGE_R", "2 mm", "finger_v2.py EDGE_R: the palm-side long edges (middle section and the tip's pad) rounded")
    local("CUT_RUNOUT", "1 mm", "cuts run 1 mm past the face they open onto, so they cut cleanly")
    local("TENDON_CH", "TENDON_D + TENDON_HOLE_EXTRA + 0.3 mm",
          "tendon channel: coupon hole size + 0.3 mm for a long channel (finger_v2.py CH)")
    local("ANCHOR_Y", f"{LM} - 4 mm", "finger_v2.py: the tendon turns up to the back 4 mm before the DIP crease")
    if bent:
        local("Y_CLAMP", "11.5 mm", "finger_v2.py Y_CLAMP_DIST: cord clamp screw this far past the PIP pin "
              "(PIP cord 24.4 mm free, research/calcs/return_cords.py)")
    else:
        local("Y_CLAMP", "7 mm", "thumb_v1.py Y_CLAMP_DIST: the IP cord's clamp screw this far past the IP pin "
              "(finger_v2 allows 5.2-8.3 at l_mid 18)")
    local("PILOT_BELOW_TIP", "1 mm", "finger_v2.py: the pilot hole runs 1 mm past the screw tip")
    local("CORD_SCREW_L", "6 mm", "M2 x 6 clamp screw, overall length; until measured (T0)", tag="DEFAULT")
    local("M2_D", "2 mm", "M2 thread outside diameter; until measured (T0)", tag="DEFAULT")
    local("M2_HEAD_H", "1.3 mm", "M2 button head height (ISO 7380, about); until measured (T0)", tag="DEFAULT")


def build(variant="finger"):
    V.clear()
    V.update(VARIANTS[variant], key=variant)
    LM, LT = V["LM"], V["LT"]
    bent = variant == "finger"
    des = C.open_or_create(V["name"])
    rt = C.root()
    yz, xy = rt.yZConstructionPlane, rt.xYConstructionPlane
    _parameters()

    Lm, Lt = mm(LM), mm(LT)
    zb, zp, y0 = mm("Z_BACK"), -mm("Z_PALM"), mm("BODY_START")
    po, run = mm("PIP_PIN_DORSAL_OFFSET"), mm("CUT_RUNOUT")
    r, hy = mm("R_TONGUE"), -mm("HEEL_Y")
    k = 0.7071067811865476

    def cy(pr):
        return C.profile_centroid(pr)[1]

    # 1 -------------------------------------------------------------- one side profile
    with group("Body, bent tip and PIP tongue: one side profile" if bent
               else "Body, straight tip and IP tongue: one side profile"):
        s = Sketch(yz, "SK Side profile: middle section, bent tip, PIP tongue" if bent
                   else "SK Side profile: middle section, straight tip, IP tongue")
        if bent:
            a = C.ev("FINGER_DIP_FIXED", "deg")              # radians
            u = (math.cos(a), -math.sin(a))                   # along the bent tip
            w = (-math.sin(a), -math.cos(a))                  # palm-ward, square to the tip
            bev = C.ev("TIP_BEVEL_ANGLE", "deg")
        else:
            u, w = (1.0, 0.0), (0.0, -1.0)                    # the thumb's tip is straight
        h = mm("TIP_PAD_OFFSET")
        Pc = (Lm, -po)                                    # the DIP crease axis
        T = (Pc[0] + Lt * u[0], Pc[1] + Lt * u[1])        # end of the tip's centre line
        A = (Lm, zb)
        if bent:
            B = (Lm + mm("TIP_BEVEL_FROM"), zb)
            d = (math.cos(bev), -math.sin(bev))
            t = (Lt - ((B[0] - Pc[0]) * u[0] + (B[1] - Pc[1]) * u[1])) / (d[0] * u[0] + d[1] * u[1])
            Cp = (B[0] + t * d[0], B[1] + t * d[1])       # bevel meets the end face
        else:
            Cp = (T[0], zb)                               # the back runs flat to the end face
        D = (T[0] + h * w[0], T[1] + h * w[1])            # end face meets the pad face
        tE = (Lm - (Pc[0] + h * w[0])) / u[0]
        E = (Pc[0] + h * w[0] + tE * u[0], Pc[1] + h * w[1] + tE * u[1])   # pad face meets the crease line
        pc = s.point((0, *Pc))
        pt = s.point((0, *T))
        axis = s.line(pc, pt, construction=True)          # the tip's centre line, turned FINGER_DIP_FIXED
        if bent:
            pA, pB, pC, pD, pE = (s.point((0, *q)) for q in (A, B, Cp, D, E))
        else:
            pA, pC, pD, pE = (s.point((0, *q)) for q in (A, Cp, D, E))
        P3, P0, P1 = (s.point(p) for p in ((0, y0, zb), (0, y0, zp), (0, Lm, zp)))
        T3, T1 = s.point((0, y0, -r)), s.point((0, hy, zb))
        T4, T5, T6 = (s.point(p) for p in ((0, 0, -r), (0, -r, 0), (0, hy, 0)))
        # the middle section: a box from BODY_START to the crease (its right edge is split where the tip joins)
        s.line(P0, P1)
        s.line(P1, pE)
        s.line(pE, pA)                                    # the crease line, shared with the tip
        s.line(pA, P3)
        s.line(P3, T3)                                    # the box's front... rear edge, shared with the tongue
        s.line(T3, P0)
        # the tip
        if bent:
            ab = s.line(pA, pB)
            bc = s.line(pB, pC)
        else:
            s.line(pA, pC)                                # straight: the back runs on to the end
        cd = s.line(pC, pD)
        de = s.line(pD, pE)
        # the PIP tongue (its last line is the heel stop face)
        s.line(T1, P3)
        t34 = s.line(T3, T4)
        arc = s.arc3(T4, (0, -r * k, -r * k), T5)
        s.line(T5, T6)
        s.line(T6, T1)
        # constraints: the box
        s.at(P3, "y", "BODY_START")
        s.at(P0, "z", "-Z_PALM")
        # constraints: the tip
        s.at(pc, "y", LM)
        s.at(pc, "z", "-PIP_PIN_DORSAL_OFFSET")
        s.align(pA, pc, "z")
        s.dist(pc, pA, "z", "FINGER_D_PIP / 2")
        if bent:
            s.length(ab, "TIP_BEVEL_FROM")
            s.angle(ab, bc, "TIP_BEVEL_ANGLE", (0, B[0] + 3, B[1] - 1))
            s.length(axis, LT)
            s.angle(ab, axis, "FINGER_DIP_FIXED", (0, Pc[0] + 8, Pc[1] - 1.5))
            s.perpendicular(cd, axis)
            s.coincident(pt, cd)
            s.parallel(de, axis)
        else:                                             # straight lines already carry H/V constraints
            s.length(axis, LT)
            s.coincident(pt, cd)
        s.offset(axis, de, "TIP_PAD_OFFSET")
        # constraints: the tongue
        s.coincident(arc.centerSketchPoint, s.o)
        s.tangent(arc, t34)
        s.align(T5, s.o, "y")
        s.radius(arc, "R_TONGUE")
        s.at(T6, "y", "-HEEL_Y")
        s.circle(s.o, "PIN_D + CLEAR_PIN_RUNNING")        # PIP: the pin is fixed in the proximal; this link turns on it
        s.done()
        f = C.extrude_sym(s.profiles(lambda pr: pr.profileLoops.count == 1 and y0 < cy(pr) < Lm), "MID_W", "new",
                          "Middle section")
        f.bodies.item(0).name = "Distal link"
        C.extrude_sym(s.profiles(lambda pr: pr.profileLoops.count == 1 and cy(pr) > Lm), "FINGER_W_TIP", "join",
                      "Fingertip (bent at FINGER_DIP_FIXED)" if bent else "Thumb tip (straight, no fixed curl)")
        C.extrude_sym(s.profiles(lambda pr: pr.profileLoops.count == 2), "TONGUE_W", "join",
                      _t("PIP tongue (with its pin hole and heel stop)"))

    # 2 -------------------------------------------------------------- tendon
    with group(_t("Tendon path: palm-side channel at the PIP moment arm")):
        s = Sketch(yz, "SK Tendon line")
        pa = s.point((0, y0 - run, -mm("R_PIP")))
        pb = s.point((0, mm("ANCHOR_Y"), -mm("R_PIP")))
        ln = s.line(pa, pb)
        s.at(pa, "y", "BODY_START - CUT_RUNOUT")
        s.at(pa, "z", "-R_PIP")
        s.at(pb, "y", "ANCHOR_Y")
        s.done()
        C.pipe(ln, "TENDON_CH", "cut", "Tendon channel")

    # 3 -------------------------------------------------------------- one top view: anchor + clamp holes
    with group("Anchor and clamp screw holes: one top view"):
        s = Sketch(xy, "SK Top view: tendon anchor hole, clamp screw hole")
        for nm, d_expr in (("ANCHOR_Y", "TENDON_CH"), ("Y_CLAMP", "SCREW_PILOT_M2")):
            p = s.point((0, mm(nm), 0))
            s.at(p, "x", "0 mm")
            s.at(p, "y", nm)
            s.circle(p, d_expr)
        s.done()
        C.extrude_two_toward(s.profiles(C.has_radii("TENDON_CH")), "Z_BACK + CUT_RUNOUT", "R_PIP", "cut",
                             "Tendon anchor hole (plain, from the back down to the channel)", UP)
        C.extrude_two_toward(s.profiles(C.has_radii("SCREW_PILOT_M2")), "Z_BACK + CUT_RUNOUT",
                             "CORD_SCREW_L + PILOT_BELOW_TIP - Z_BACK", "cut",
                             "Clamp screw hole (M2, plain pilot from the back)", UP)

    # 4 -------------------------------------------------------------- the fillets
    body = rt.bRepBodies.itemByName("Distal link")
    tip = C.edges_where(body, lambda p, q: C.near(p[1], D[0]) and C.near(q[1], D[0]) and
                        C.near(p[2], D[1]) and C.near(q[2], D[1]))
    if len(tip) != 1:
        raise RuntimeError(f"expected 1 fingertip end edge, found {len(tip)}")
    C.fillet(tip, "FINGERTIP_END_R", "Fingertip end rounded (pad meets pad first)")
    if V["edges"]:
        # the pad's long edges: the middle section's two palm-side edges, and the tip's two pad edges (the
        # round at the fingertip end carries on from them as a tangent chain)
        body = rt.bRepBodies.itemByName("Distal link")
        w2, wt, tn = mm("MID_W") / 2, mm("FINGER_W_TIP") / 2, math.tan(C.ev("FINGER_DIP_FIXED", "deg"))
        edges = C.edges_where(body, lambda p, q: C.near(p[0], q[0]) and abs(p[1] - q[1]) > 1 and (
            (C.near(abs(p[0]), w2) and C.near(p[2], zp) and C.near(q[2], zp)) or
            (C.near(abs(p[0]), wt) and C.near((q[2] - p[2]) / (q[1] - p[1]), -tn, 1e-3))))
        if len(edges) != 4:
            raise RuntimeError(f"expected 4 palm-side long edges, found {len(edges)}")
        C.fillet(edges, "EDGE_R", "Palm-side long edges rounded (middle section and the tip's pad edges)",
                 tangent=True)

    # 5 -------------------------------------------------------------- bought part
    with group("Bought part: M2 cord clamp screw"):
        C.button_screw("M2 × 6 button head (distal cord clamp)", "Y_CLAMP", "Z_BACK",
                       "CSK_HEAD_D_M2", "M2_HEAD_H", "M2_D", "CORD_SCREW_L")

    C.own_count()
    C.finish("Study hand: distal link simplified (study/simple_hand/fusion/finger_distal.py)" if bent
             else "Study hand: thumb distal link (study/simple_hand/fusion/finger_distal.py, build('thumb'))")
    return des


def shots(name=NAME):
    for v in ("front", "right", "iso", "back"):
        C.screenshot(f"{name}_{v}.png", v)


def measure():
    """Interface check: cylinders (holes) and side faces of the link body."""
    for comp_name, b in C.all_bodies():
        if comp_name is None:
            for cyl in C.cylinders(b):
                print("  cylinder d, axis, point:", cyl)
            for xf in C.x_faces(b):
                print("  side face x, y0, y1, z0, z1:", xf)
