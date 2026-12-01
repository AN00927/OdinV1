"""Study hand: the finger's distal link (middle joint PIP -> fingertip), simplified.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design
`finger_distal` in Odinv1/study_hand with a short, grouped, fully constrained timeline.
Real part: cad/finger_v2 (make_distal). Study sheet: study/simple_hand/finger_distal.md.

Frame = the real part's export frame (cad/finger_v2/export/distal.step, which sits at its OWN origin):
PIP pin axis = X axis through the origin, the finger points +Y, +Z = back of the finger. In the
assembly this link is placed at the proximal's PIP pin (FINGER_L_PROX along, PIP_PIN_DROP palm-ward).
"""

import math

import _common as C
from _common import Sketch, group, local, mm, param

NAME = "finger_distal"


def _parameters():
    for n in ("FINGER_L_MID", "FINGER_L_TIP", "FINGERTIP_END_R", "FINGER_W_BASE", "FINGER_W_TIP",
              "FINGER_D_PIP", "FINGER_D_TIP", "PIP_PIN_DORSAL_OFFSET", "KNUCKLE_LUG_T", "LUG_SIDE_GAP",
              "PIN_D", "CLEAR_PIN_RUNNING", "R_PIP", "TENDON_D", "TENDON_HOLE_EXTRA", "RETURN_CORD_D"):
        param(n)
    param("FINGER_DIP_FIXED", unit="deg")
    param("RETURN_CORD_D_OPTIONS", key=-1, as_name="RETURN_CORD_D_MAX")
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
    local("TIP_BEVEL_FROM", "10 mm", "finger_v2.py: the fingertip's back stays flat this far past the DIP crease")
    local("TIP_BEVEL_ANGLE", "45 deg", "finger_v2.py: then bevels down at 45 deg to the end", unit="deg")
    local("TIP_PAD_OFFSET", "FINGER_D_TIP - FINGER_D_PIP / 2",
          "the tip's pad face lies this far palm-side of the bent tip's centre line (tip FINGER_D_TIP deep, "
          "back flush with the middle section at the crease)")
    local("CUT_RUNOUT", "1 mm", "cuts run 1 mm past the face they open onto, so they cut cleanly")
    local("TENDON_CH", "TENDON_D + TENDON_HOLE_EXTRA + 0.3 mm",
          "tendon channel: coupon hole size + 0.3 mm for a long channel (finger_v2.py CH)")
    local("ANCHOR_Y", "FINGER_L_MID - 4 mm", "finger_v2.py: the tendon turns up to the back 4 mm before the DIP crease")
    local("KNOT_POCKET_D", "4.2 mm", "finger_v2.py: 45 deg cone pocket for the tendon's knot, 4.2 mm across at the back")
    local("CORD_W_PIP", "2 * RETURN_CORD_D_MAX + 0.4 mm",
          "PIP cord lane width: two strands of the thickest cord side by side (finger_v2.py)")
    local("CORD_DEPTH", "RETURN_CORD_D + 0.2 mm", "cord lane depth (finger_v2.py)")
    local("Y_CLAMP", "11.5 mm", "finger_v2.py Y_CLAMP_DIST: cord clamp screw this far past the PIP pin "
          "(PIP cord 24.4 mm free, research/calcs/return_cords.py)")
    local("PILOT_BELOW_TIP", "1 mm", "finger_v2.py: the pilot hole runs 1 mm past the screw tip")
    local("CORD_SCREW_L", "6 mm", "M2 x 6 countersunk clamp screw, overall length; until measured (T0)",
          tag="DEFAULT")
    local("M2_D", "2 mm", "M2 thread outside diameter; until measured (T0)", tag="DEFAULT")
    local("EDGE_R", "2 mm", "finger_v2.py EDGE_R: palm-side long edges rounded")


def build():
    des = C.open_or_create(NAME)
    rt = C.root()
    yz, xy = rt.yZConstructionPlane, rt.xYConstructionPlane
    _parameters()

    Lm, Lt = mm("FINGER_L_MID"), mm("FINGER_L_TIP")
    zb, zp, y0 = mm("Z_BACK"), -mm("Z_PALM"), mm("BODY_START")
    po, run = mm("PIP_PIN_DORSAL_OFFSET"), mm("CUT_RUNOUT")
    k = 0.7071067811865476

    # 1 -------------------------------------------------------------- body
    with group("Body: middle section"):
        s = Sketch(yz, "SK Middle section side profile")
        pts, _ = s.rect((0, y0, zp), (0, Lm, zb))
        s.at(pts[0], "y", "BODY_START")
        s.at(pts[0], "z", "-Z_PALM")
        s.at(pts[2], "y", "FINGER_L_MID")
        s.at(pts[2], "z", "Z_BACK")
        s.done()
        f = C.extrude_sym(s.profiles(), "MID_W", "new", "Middle section")
        f.bodies.item(0).name = "Distal link"

    # 2 -------------------------------------------------------------- fingertip
    with group("Fingertip: tip bent at the fixed DIP angle"):
        s = Sketch(yz, "SK Fingertip side profile")
        a = C.ev("FINGER_DIP_FIXED", "deg")              # radians
        u = (math.cos(a), -math.sin(a))                   # along the bent tip
        w = (-math.sin(a), -math.cos(a))                  # palm-ward, square to the tip
        bev = C.ev("TIP_BEVEL_ANGLE", "deg")
        h = mm("TIP_PAD_OFFSET")
        Pc = (Lm, -po)                                    # the DIP crease axis
        T = (Pc[0] + Lt * u[0], Pc[1] + Lt * u[1])        # end of the tip's centre line
        A = (Lm, zb)
        B = (Lm + mm("TIP_BEVEL_FROM"), zb)
        d = (math.cos(bev), -math.sin(bev))
        t = (Lt - ((B[0] - Pc[0]) * u[0] + (B[1] - Pc[1]) * u[1])) / (d[0] * u[0] + d[1] * u[1])
        Cp = (B[0] + t * d[0], B[1] + t * d[1])           # bevel meets the end face
        D = (T[0] + h * w[0], T[1] + h * w[1])            # end face meets the pad face
        tE = (Lm - (Pc[0] + h * w[0])) / u[0]
        E = (Pc[0] + h * w[0] + tE * u[0], Pc[1] + h * w[1] + tE * u[1])   # pad face meets the crease line
        pc = s.point((0, *Pc))
        pt = s.point((0, *T))
        axis = s.line(pc, pt, construction=True)          # the tip's centre line, turned FINGER_DIP_FIXED
        pA, pB, pC, pD, pE = (s.point((0, *q)) for q in (A, B, Cp, D, E))
        ab = s.line(pA, pB)
        bc = s.line(pB, pC)
        cd = s.line(pC, pD)
        de = s.line(pD, pE)
        s.line(pE, pA)
        s.at(pc, "y", "FINGER_L_MID")
        s.at(pc, "z", "-PIP_PIN_DORSAL_OFFSET")
        s.align(pA, pc, "z")
        s.dist(pc, pA, "z", "FINGER_D_PIP / 2")
        s.length(ab, "TIP_BEVEL_FROM")
        s.angle(ab, bc, "TIP_BEVEL_ANGLE", (0, B[0] + 3, B[1] - 1))
        s.length(axis, "FINGER_L_TIP")
        s.angle(ab, axis, "FINGER_DIP_FIXED", (0, Pc[0] + 8, Pc[1] - 1.5))
        s.perpendicular(cd, axis)
        s.coincident(pt, cd)
        s.parallel(de, axis)
        s.offset(axis, de, "TIP_PAD_OFFSET")
        s.done()
        C.extrude_sym(s.profiles(), "FINGER_W_TIP", "join", "Fingertip")

    # 3 -------------------------------------------------------------- PIP joint
    with group("PIP joint: tongue, heel stop and pin hole"):
        s = Sketch(yz, "SK PIP tongue + pin hole")
        r, hy = mm("R_TONGUE"), -mm("HEEL_Y")
        T1, T2, T3, T4, T5, T6 = (s.point(p) for p in ((0, hy, zb), (0, y0, zb), (0, y0, -r), (0, 0, -r),
                                                       (0, -r, 0), (0, hy, 0)))
        s.line(T1, T2)
        s.line(T2, T3)
        t34 = s.line(T3, T4)
        arc = s.arc3(T4, (0, -r * k, -r * k), T5)
        s.line(T5, T6)
        s.line(T6, T1)                                   # the heel stop face
        s.coincident(arc.centerSketchPoint, s.o)
        s.tangent(arc, t34)
        s.align(T5, s.o, "y")
        s.radius(arc, "R_TONGUE")
        s.at(T6, "y", "-HEEL_Y")
        s.at(T1, "z", "Z_BACK")
        s.at(T2, "y", "BODY_START")
        s.circle(s.o, "PIN_D + CLEAR_PIN_RUNNING")
        s.done()
        C.extrude_sym(s.profiles(), "TONGUE_W", "join", "PIP tongue")       # solid first, then the hole
        C.extrude_through(s.profiles(lambda pr: pr.profileLoops.count == 1), "cut",
                          "PIP pin hole (turns on the pin)")

    # 4 -------------------------------------------------------------- tendon
    with group("Tendon path: palm-side channel, anchor hole and knot pocket"):
        s = Sketch(yz, "SK Tendon line")
        pa = s.point((0, y0 - run, -mm("R_PIP")))
        pb = s.point((0, mm("ANCHOR_Y"), -mm("R_PIP")))
        ln = s.line(pa, pb)
        s.at(pa, "y", "BODY_START - CUT_RUNOUT")
        s.at(pa, "z", "-R_PIP")
        s.at(pb, "y", "ANCHOR_Y")
        s.done()
        C.pipe(ln, "TENDON_CH", "cut", "Tendon channel")
        back = C.offset_plane(xy, "Z_BACK", "Back of the finger (Z_BACK)")
        s = Sketch(back, "SK Tendon anchor point")
        ap = s.point((0, mm("ANCHOR_Y"), zb))
        s.at(ap, "x", "0 mm")
        s.at(ap, "y", "ANCHOR_Y")
        s.done()
        C.countersunk_hole(ap, "TENDON_CH", "KNOT_POCKET_D", "Z_BACK + R_PIP",
                           "Tendon anchor hole + knot pocket (tendon knotted on the back)")

    # 5 -------------------------------------------------------------- return cord
    with group("Return cord: back lane and clamp screw hole"):
        s = Sketch(back, "SK Cord lane + clamp point")
        cwp, yc, ya = mm("CORD_W_PIP"), mm("Y_CLAMP"), -(mm("HEEL_Y") + run)
        pts, _ = s.rect((-cwp / 2, ya, zb), (cwp / 2, yc, zb))
        s.at(pts[0], "x", "-CORD_W_PIP / 2")
        s.at(pts[0], "y", "-(HEEL_Y + CUT_RUNOUT)")
        s.at(pts[2], "x", "CORD_W_PIP / 2")
        s.at(pts[2], "y", "Y_CLAMP")
        cp = s.point((0, yc, zb))
        s.at(cp, "x", "0 mm")
        s.at(cp, "y", "Y_CLAMP")
        s.done()
        C.extrude_dist(s.profiles(), "CORD_DEPTH", "cut", "PIP cord lane (2 strands)", negative=True)
        C.countersunk_hole(cp, "SCREW_PILOT_M2", "CSK_HEAD_D_M2", "CORD_SCREW_L + PILOT_BELOW_TIP",
                           "Cord clamp hole (M2 countersunk, self-tapping pilot)")

    # 6 -------------------------------------------------------------- finish
    with group("Finish: round the palm-side edges and the fingertip end"):
        body = rt.bRepBodies.itemByName("Distal link")
        w2 = mm("MID_W") / 2
        edges = C.edges_where(body, lambda p, q: C.near(p[2], zp) and C.near(q[2], zp) and
                              C.near(abs(p[0]), w2) and C.near(p[0], q[0]) and abs(p[1] - q[1]) > 1)
        if len(edges) != 2:
            raise RuntimeError(f"expected 2 palm-side long edges, found {len(edges)}")
        C.fillet(edges, "EDGE_R", "Palm-side edges rounded")
        body = rt.bRepBodies.itemByName("Distal link")
        tip = C.edges_where(body, lambda p, q: C.near(p[1], D[0]) and C.near(q[1], D[0]) and
                            C.near(p[2], D[1]) and C.near(q[2], D[1]))
        if len(tip) != 1:
            raise RuntimeError(f"expected 1 fingertip end edge, found {len(tip)}")
        C.fillet(tip, "FINGERTIP_END_R", "Fingertip end rounded (pad meets pad first)")

    # 7 -------------------------------------------------------------- bought parts
    with group("Bought part: M2 cord clamp screw"):
        C.countersunk_screw("M2 × 6 countersunk (distal cord clamp)", "Y_CLAMP", "Z_BACK",
                            "CSK_HEAD_D_M2", "M2_D", "CORD_SCREW_L")

    C.finish("Study hand: distal link rebuilt from study/simple_hand/fusion/finger_distal.py")
    return des


def shots():
    for v in ("front", "right", "iso", "back"):
        C.screenshot(f"{NAME}_{v}.png", v)


def measure():
    """Interface check: cylinders (holes) and side faces of the link body."""
    for comp_name, b in C.all_bodies():
        if comp_name is None:
            for cyl in C.cylinders(b):
                print("  cylinder d, axis, point:", cyl)
            for xf in C.x_faces(b):
                print("  side face x, y0, y1, z0, z1:", xf)
