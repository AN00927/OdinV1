"""Study hand: the finger's proximal link (knuckle MCP -> middle joint PIP), simplified.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design
`finger_proximal` in Odinv1/study_hand with a short, grouped, fully constrained timeline.
Real part: cad/finger_v2 (make_proximal). Study sheet: study/simple_hand/finger_proximal.md.

Frame = the real part's export frame (cad/finger_v2/export/proximal.step): MCP pin axis = X axis
through the origin, the finger points +Y, +Z = back of the finger. Fusion is Y-up, so the Front view
looks at the back of the finger with the finger pointing up the screen.
"""

import _common as C
from _common import Sketch, group, local, mm, param

NAME = "finger_proximal"


def _parameters():
    for n in ("FINGER_L_PROX", "FINGER_W_BASE", "FINGER_D_BASE", "FINGER_D_PIP", "MCP_PIN_DORSAL_OFFSET",
              "PIP_PIN_DORSAL_OFFSET", "KNUCKLE_LUG_T", "LUG_SIDE_GAP", "PIN_D", "CLEAR_PIN_RUNNING",
              "CLEAR_PIN_PRESS", "R_MCP", "R_PIP", "TENDON_D", "TENDON_HOLE_EXTRA", "RETURN_CORD_D"):
        param(n)
    param("RETURN_CORD_D_OPTIONS", key=-1, as_name="RETURN_CORD_D_MAX")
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
    local("RELIEF_Y", "FINGER_L_PROX - (FINGER_D_PIP / 2 + PIP_PIN_DORSAL_OFFSET + 0.7 mm)",
          "flexion relief: the palm side is cut away from here forward so the distal clears when the "
          "PIP bends (finger_v2.py relief_pip_y)")
    local("CUT_RUNOUT", "1 mm", "cuts run 1 mm past the face they open onto, so they cut cleanly")
    local("TENDON_CH", "TENDON_D + TENDON_HOLE_EXTRA + 0.3 mm",
          "tendon channel: coupon hole size + 0.3 mm for a long channel (finger_v2.py CH)")
    local("CORD_W", "RETURN_CORD_D + 0.4 mm", "MCP cord lane width: one cord + 0.4 mm (finger_v2.py)")
    local("CORD_W_PIP", "2 * RETURN_CORD_D_MAX + 0.4 mm",
          "PIP cord lane width: two strands of the thickest cord side by side (finger_v2.py)")
    local("CORD_DEPTH", "RETURN_CORD_D + 0.2 mm", "cord lane depth (finger_v2.py)")
    local("Y_CLAMP", "12.5 mm", "finger_v2.py Y_CLAMP_PROX: cord clamp screw this far in front of the "
          "MCP pin (MCP cord 34.5 mm free, research/calcs/return_cords.py)")
    local("PILOT_BELOW_TIP", "1 mm", "finger_v2.py: the pilot hole runs 1 mm past the screw tip")
    local("CORD_SCREW_L", "6 mm", "M2 x 6 countersunk clamp screw, overall length; until measured (T0)",
          tag="DEFAULT")
    local("M2_D", "2 mm", "M2 thread outside diameter; until measured (T0)", tag="DEFAULT")
    local("PIP_PIN_L", "16 mm", "steel PIP pin 3 x 16 (cad/finger_v2 README, bought parts); until measured (T0)",
          tag="DEFAULT")
    local("EDGE_R", "2 mm", "finger_v2.py EDGE_R: palm-side long edges rounded")


def build():
    des = C.open_or_create(NAME)
    rt = C.root()
    yz, xy = rt.yZConstructionPlane, rt.xYConstructionPlane
    _parameters()

    L, zb, zp = mm("FINGER_L_PROX"), mm("Z_BACK"), -mm("Z_PALM")
    y0, yr, rl = mm("BODY_START"), mm("RELIEF_Y"), mm("R_LUG")
    zpip = -mm("PIP_PIN_DROP")
    run = mm("CUT_RUNOUT")
    k = 0.7071067811865476

    # 1 -------------------------------------------------------------- body
    with group("Body: side profile with the rounded PIP end"):
        s = Sketch(yz, "SK Body side profile")
        pin = s.point((0, L, zpip))                      # the PIP pin axis, reused by later sketches
        s.at(pin, "y", "FINGER_L_PROX")
        s.at(pin, "z", "-PIP_PIN_DROP")
        A, B, Cc, D = (s.point(p) for p in ((0, y0, zp), (0, yr, zp), (0, yr, zpip - rl), (0, L, zpip - rl)))
        E, Fp, G = (s.point(p) for p in ((0, L + rl, zpip), (0, L + rl, zb), (0, y0, zb)))
        s.line(A, B)
        s.line(B, Cc)
        cd = s.line(Cc, D)
        arc = s.arc3(D, (0, L + rl * k, zpip - rl * k), E)
        ef = s.line(E, Fp)
        s.line(Fp, G)
        s.line(G, A)
        s.coincident(arc.centerSketchPoint, pin)
        s.tangent(arc, cd)
        s.tangent(arc, ef)
        s.radius(arc, "R_LUG")
        s.at(A, "y", "BODY_START")
        s.at(A, "z", "-Z_PALM")
        s.at(G, "z", "Z_BACK")
        s.at(B, "y", "RELIEF_Y")
        s.done()
        body_sketch_pin = pin
        f = C.extrude_sym(s.profiles(), "FINGER_W_BASE", "new", "Link body")
        body = f.bodies.item(0)
        body.name = "Proximal link"

    # 2 -------------------------------------------------------------- MCP joint
    with group("MCP joint: tongue, heel stop and pin hole"):
        s = Sketch(yz, "SK MCP tongue + pin hole")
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
        hole = s.circle(s.o, "PIN_D + CLEAR_PIN_RUNNING")
        s.done()
        C.extrude_sym(s.profiles(), "TONGUE_W", "join", "MCP tongue")       # solid first, then the hole
        C.extrude_through(s.profiles(lambda pr: pr.profileLoops.count == 1), "cut",
                          "MCP pin hole (turns on the pin)")

    # 3 -------------------------------------------------------------- PIP joint
    with group("PIP joint: fork slot and pin hole"):
        s = Sketch(xy, "SK PIP fork slot (top view)")
        sw = mm("SLOT_W")
        ys = L - mm("R_TONGUE_NEXT") - mm("SLOT_BACK")
        ye = L + rl + run
        pts, lines = s.rect((-sw / 2, ys, 0), (sw / 2, ye, 0))
        s.at(pts[0], "x", "-SLOT_W / 2")
        s.at(pts[2], "x", "SLOT_W / 2")
        s.at(pts[0], "y", "FINGER_L_PROX - R_TONGUE_NEXT - SLOT_BACK")
        s.at(pts[2], "y", "FINGER_L_PROX + R_LUG + CUT_RUNOUT")
        s.done()
        C.extrude_through(s.profiles(), "cut", "PIP fork slot")
        s = Sketch(yz, "SK PIP pin hole")
        c = s.sk.project(body_sketch_pin).item(0)
        s.circle(c, "PIN_D + CLEAR_PIN_PRESS")
        s.done()
        C.extrude_through(s.profiles(), "cut", "PIP pin hole (pin pressed in)")

    # 4 -------------------------------------------------------------- tendon
    with group("Tendon path: palm-side channel at the moment arms"):
        s = Sketch(yz, "SK Tendon line")
        pp = s.sk.project(body_sketch_pin).item(0)
        a = s.point((0, y0 - run, -mm("R_MCP")))
        b = s.point((0, yr + run, zpip - mm("R_PIP")))
        ln = s.line(a, b)
        s.at(a, "y", "BODY_START - CUT_RUNOUT")
        s.at(a, "z", "-R_MCP")
        s.at(b, "y", "RELIEF_Y + CUT_RUNOUT")
        s.at(b, "z", "-R_PIP", ref=pp)
        s.done()
        C.pipe(ln, "TENDON_CH", "cut", "Tendon channel")

    # 5 -------------------------------------------------------------- return cords
    with group("Return cords: back lanes and clamp screw hole"):
        back = C.offset_plane(xy, "Z_BACK", "Back of the finger (Z_BACK)")
        s = Sketch(back, "SK Cord lanes + clamp point")
        cw, cwp, yc, ya = mm("CORD_W"), mm("CORD_W_PIP"), mm("Y_CLAMP"), -(mm("HEEL_Y") + run)
        pts, _ = s.polyline([(-cw / 2, ya, zb), (-cw / 2, yc, zb), (-cwp / 2, yc, zb), (-cwp / 2, L, zb),
                             (cwp / 2, L, zb), (cwp / 2, yc, zb), (cw / 2, yc, zb), (cw / 2, ya, zb)])
        s.at(pts[0], "x", "-CORD_W / 2")
        s.at(pts[7], "x", "CORD_W / 2")
        s.at(pts[0], "y", "-(HEEL_Y + CUT_RUNOUT)")
        s.at(pts[1], "y", "Y_CLAMP")
        s.at(pts[2], "x", "-CORD_W_PIP / 2")
        s.at(pts[4], "x", "CORD_W_PIP / 2")
        s.at(pts[3], "y", "FINGER_L_PROX")
        s.align(pts[1], pts[6], "x")
        cp = s.point((0, yc, zb))
        s.at(cp, "x", "0 mm")
        s.at(cp, "y", "Y_CLAMP")
        s.done()
        C.extrude_dist(s.profiles(), "CORD_DEPTH", "cut", "Cord lanes (MCP 1 cord, PIP 2 strands)", negative=True)
        C.countersunk_hole(cp, "SCREW_PILOT_M2", "CSK_HEAD_D_M2", "CORD_SCREW_L + PILOT_BELOW_TIP",
                           "Cord clamp hole (M2 countersunk, self-tapping pilot)")

    # 6 -------------------------------------------------------------- finish
    with group("Finish: round the palm-side edges"):
        w2 = mm("FINGER_W_BASE") / 2
        body = rt.bRepBodies.itemByName("Proximal link")      # fresh handle after the cuts
        edges = C.edges_where(body, lambda p, q: C.near(p[2], zp) and C.near(q[2], zp) and
                              C.near(abs(p[0]), w2) and C.near(p[0], q[0]) and abs(p[1] - q[1]) > 1)
        if len(edges) != 2:
            raise RuntimeError(f"expected 2 palm-side long edges, found {len(edges)}")
        C.fillet(edges, "EDGE_R", "Finish: palm-side edges rounded")

    # 7 -------------------------------------------------------------- bought parts
    with group("Bought part: PIP pin, pressed into this link's fork"):
        C.pin_x("Pin Ø3 × 16 (PIP)", "FINGER_L_PROX", "-PIP_PIN_DROP", "PIN_D", "PIP_PIN_L")
    with group("Bought part: M2 cord clamp screw"):
        C.countersunk_screw("M2 × 6 countersunk (proximal cord clamp)", "Y_CLAMP", "Z_BACK",
                            "CSK_HEAD_D_M2", "M2_D", "CORD_SCREW_L")

    C.finish("Study hand: proximal link rebuilt from study/simple_hand/fusion/finger_proximal.py")
    return des


def shots():
    for v in ("front", "right", "iso", "back"):
        C.screenshot(f"{NAME}_{v}.png", v)


def measure():
    """Interface check: cylinders (holes, pins) and the bounding box of the link body."""
    for comp_name, b in C.all_bodies():
        if comp_name is None:
            for cyl in C.cylinders(b):
                print("  cylinder d, axis, point:", cyl)
            for xf in C.x_faces(b):
                print("  side face x, y0, y1, z0, z1:", xf)
