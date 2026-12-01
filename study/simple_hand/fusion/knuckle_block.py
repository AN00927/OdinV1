"""Study hand: the knuckle block (one per finger; it holds the finger's knuckle hinge), simplified.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design
`knuckle_block` in Odinv1/study_hand, or with build("index") the index finger's variant
`knuckle_block_index` (one M3 insert on the little-finger side, an M2 pilot in place of the thumb-side
insert). Real parts: cad/knuckle_block_v1 (make_block) and cad/palm_frame_v1 (index_block).
Study sheet: study/simple_hand/knuckle_block.md.

Frame = the real part's export frame (cad/knuckle_block_v1/export/knuckle_block.step), the same
finger frame as the finger links: MCP pin = X axis through the origin, the finger points +Y,
+Z = back of the hand. The block sits behind the pin (y from -BLOCK_BACK to the lug circle).
"""

import _common as C
from _common import Sketch, group, has_radii, local, mm, param

NAMES = {None: "knuckle_block", "index": "knuckle_block_index"}
UP, AHEAD = (0, 0, 1), (0, 1, 0)


def _parameters(variant):
    for n in ("BLOCK_W", "BLOCK_BACK", "BLOCK_SOCKET_DEPTH", "PALM_THICKNESS", "MCP_PIN_DORSAL_OFFSET",
              "FINGER_D_BASE", "FINGER_W_BASE", "KNUCKLE_LUG_T", "PIN_D", "CLEAR_PIN_PRESS", "R_MCP",
              "TENDON_D", "TENDON_HOLE_EXTRA", "PTFE_LARGE_OD", "PTFE_LARGE_ID", "CLEAR_TUBE_PRESS",
              "RETURN_CORD_D"):
        param(n)
    param("SCREW_PILOT", key="M3")
    param("CSK_HEAD_D", key="M3")
    param("INSERT_HOLE", key=("M3", 0), as_name="INSERT_HOLE_D")
    param("INSERT_HOLE", key=("M3", 1), as_name="INSERT_HOLE_L")
    if variant == "index":
        param("INDEX_BLOCK_SCREW2", key=0, as_name="INDEX_SCREW2_X")
        param("INDEX_BLOCK_SCREW2", key=1, as_name="INDEX_SCREW2_Y")
        param("SCREW_PILOT", key="M2")
        local("M2_PILOT_L", "6 mm", "palm_frame_v1.py M2_PILOT_LEN: the M2's pilot runs 6 mm up from the shelf face")
    # outline
    local("Z_HI", "PALM_THICKNESS / 2 - MCP_PIN_DORSAL_OFFSET",
          "back face above the MCP pin: flush with the back of the palm (the pin sits MCP_PIN_DORSAL_OFFSET "
          "above the palm's mid-plane)")
    local("Z_LO", "-PALM_THICKNESS / 2 - MCP_PIN_DORSAL_OFFSET", "palm face, flush with the palm side of the palm")
    local("SHELF_T", "3.5 mm", "palm_layout_v0.py SHELF_T: the palm frame's shelf under the block's rear is this thick")
    local("Z_NOTCH", "Z_LO + SHELF_T", "underside of the block's rear, where it sits on the shelf")
    local("RELIEF_BACK", "FINGER_D_BASE / 2 + MCP_PIN_DORSAL_OFFSET + 0.9 mm",
          "flexion relief: the palm side is cut away from this far behind the pin forward, so the finger's "
          "palm corner has room at 90 deg (finger_v2.py RELIEF_MCP_Y)")
    local("NOTCH_FRONT", "RELIEF_BACK + 4 mm",
          "shelf notch runs from the rear face to this far behind the pin: relief wall + 3 mm liner + 1 mm "
          "(knuckle_block_v1.py Y_NOTCH)")
    local("R_LUG_BASE", "6.5 mm", "finger_v2.py R_LUG_BASE: round front end of the fork lugs, round the pin")
    local("BEVEL_ANGLE", "45 deg", "knuckle bevel from the lug circle up to the back face (real part: so it "
          "prints on its back; kept here because the cord runs over it)", unit="deg")
    # MCP joint
    local("R_TONGUE", "4.6 mm", "finger_v2.py R_TONGUE1: round end of the proximal link's tongue")
    local("SLOT_BACK", "1 mm", "finger_v2.py: the fork slot's back wall is this far behind the tongue's round end")
    local("SLOT_WALL", "R_TONGUE + SLOT_BACK", "fork slot back wall, this far behind the pin (the finger's heel stops on it)")
    local("SLOT_W", "FINGER_W_BASE - 2 * KNUCKLE_LUG_T",
          "fork slot width: the finger's base width minus the two lugs (= its tongue + a side gap each side)")
    local("CUT_RUNOUT", "1 mm", "cuts run 1 mm past the face they open onto, so they cut cleanly")
    local("DOWEL_L", "18 mm", "steel dowel 3 x 18 (cad/knuckle_block_v1 README, bought parts); until measured (T0)",
          tag="DEFAULT")
    # tendon path
    local("TENDON_CH", "TENDON_D + TENDON_HOLE_EXTRA + 0.3 mm",
          "tendon channel: coupon hole size + 0.3 mm for a long channel (finger_v2.py CH)")
    local("SOCKET_D", "PTFE_LARGE_OD + CLEAR_TUBE_PRESS", "sheath socket: the 4 mm sheath + its press clearance")
    local("SHEATH_STUB", "10 mm", "how much of the sheath is drawn behind the block (the rest runs through the "
          "palm frame's tunnel to the wrist)")
    local("WIRE_X", "6.5 mm", "knuckle_block_v1.py WIRE_PORT: sensor-wire tunnel, this far toward the little finger")
    local("WIRE_Z", "6.5 mm", "knuckle_block_v1.py WIRE_PORT: wire tunnel height above the pin")
    local("WIRE_D", "2.5 mm", "knuckle_block_v1.py WIRE_PORT: wire tunnel diameter")
    local("WIRE_FRONT", "9 mm", "knuckle_block_v1.py WIRE_Y0: the wire tunnel ends this far behind the pin")
    # shelf screws
    local("INSERT_X", "6 mm", "knuckle_block_v1.py BLOCK_INSERTS: inserts this far each side of the centre line")
    local("INSERT_BACK", "23 mm", "knuckle_block_v1.py BLOCK_INSERTS: inserts this far behind the pin")
    local("INSERT_L", "5 mm", "M3 x 5 heat-set insert length; until measured (T0)", tag="DEFAULT")
    local("M3_D", "3 mm", "M3 thread outside diameter; until measured (T0)", tag="DEFAULT")
    # return cord
    local("CORD_W", "RETURN_CORD_D + 0.4 mm", "cord groove width: one cord + 0.4 mm (finger_v2.py CORD_W)")
    local("CORD_FLOOR", "FINGER_D_BASE / 2 - MCP_PIN_DORSAL_OFFSET - (RETURN_CORD_D + 0.2 mm)",
          "groove floor height = the proximal's MCP cord lane floor, so the cord runs straight onto the finger")
    local("ANCHOR_BACK", "22 mm", "knuckle_block_v1.py Y_ANCHOR: cord anchor screw this far behind the pin")
    local("SEAT_BELOW_FLOOR", "0.5 mm", "finger_v2.py: the cone seat starts this far below the groove floor")
    local("SEAT_D", "CSK_HEAD_D_M3 + 0.2 mm", "cone seat top: the M3 head + 0.2 mm, then straight up to the back")
    local("SEAT_Z", "CORD_FLOOR - SEAT_BELOW_FLOOR", "bottom of the cone seat (at the pilot's diameter)")
    local("SEAT_TOP_Z", "SEAT_Z + (SEAT_D - SCREW_PILOT_M3) / 2", "top of the 45 deg cone seat")
    local("ANCHOR_SCREW_L", "6 mm", "M3 x 6 countersunk anchor screw, overall length; until measured (T0)",
          tag="DEFAULT")
    local("PILOT_BELOW_TIP", "1 mm", "finger_v2.py: the pilot hole runs 1 mm past the screw tip")
    local("ANCHOR_HEAD_Z", "SEAT_Z + (CSK_HEAD_D_M3 - SCREW_PILOT_M3) / 2",
          "top of the screw head when it is fully seated (no cord under it)")
    local("PILOT_END_Z", "ANCHOR_HEAD_Z - ANCHOR_SCREW_L - PILOT_BELOW_TIP", "the straight pilot ends here, "
          "then a 45 deg drill point")


def build(variant=None):
    name = NAMES[variant]
    des = C.open_or_create(name)
    rt = C.root()
    yz, xy = rt.yZConstructionPlane, rt.xYConstructionPlane
    _parameters(variant)

    bb, zhi, zlo, zn = mm("BLOCK_BACK"), mm("Z_HI"), mm("Z_LO"), mm("Z_NOTCH")
    nf, rb, r = mm("NOTCH_FRONT"), mm("RELIEF_BACK"), mm("R_LUG_BASE")
    run = mm("CUT_RUNOUT")
    t = r * 0.7071067811865476

    # 1 -------------------------------------------------------------- body
    with group("Body: side profile (lug end, knuckle bevel, flexion relief, shelf notch)"):
        s = Sketch(yz, "SK Block side profile + dowel hole")
        A, B, Cc, D, E, Fp, G = (s.point(p) for p in ((0, -bb, zhi), (0, -bb, zn), (0, -nf, zn), (0, -nf, zlo),
                                                       (0, -rb, zlo), (0, -rb, -r), (0, 0, -r)))
        I = s.point((0, 2 * t - zhi, zhi))
        s.line(A, B)
        s.line(B, Cc)
        s.line(Cc, D)
        s.line(D, E)
        s.line(E, Fp)
        fg = s.line(Fp, G)                                 # relief roof, tangent to the lug circle
        arc = s.arc3(G, (0, r, 0), (0, t, t))
        hi = s.line(arc.endSketchPoint, I)                 # knuckle bevel
        ia = s.line(I, A)                                  # back face
        s.coincident(arc.centerSketchPoint, s.o)
        s.tangent(arc, fg)
        s.tangent(arc, hi)
        s.radius(arc, "R_LUG_BASE")
        s.angle(hi, ia, "BEVEL_ANGLE", (0, 2 * t - zhi - 3, zhi - 1))
        s.at(A, "y", "-BLOCK_BACK")
        s.at(A, "z", "Z_HI")
        s.at(B, "z", "Z_NOTCH")
        s.at(Cc, "y", "-NOTCH_FRONT")
        s.at(D, "z", "Z_LO")
        s.at(E, "y", "-RELIEF_BACK")
        s.circle(s.o, "PIN_D + CLEAR_PIN_PRESS")
        s.done()
        body_sketch = s
        f = C.extrude_sym(s.profiles(), "BLOCK_W", "new", "Block body")      # solid first, the hole later
        f.bodies.item(0).name = "Knuckle block"

    # 2 -------------------------------------------------------------- MCP joint
    with group("MCP joint: fork slot, dowel hole and the Ø3 dowel"):
        s = Sketch(xy, "SK Fork slot (top view)")
        sw = mm("SLOT_W")
        pts, _ = s.rect((-sw / 2, -mm("SLOT_WALL"), 0), (sw / 2, r + run, 0))
        s.at(pts[0], "x", "-SLOT_W / 2")
        s.at(pts[2], "x", "SLOT_W / 2")
        s.at(pts[0], "y", "-SLOT_WALL")
        s.at(pts[2], "y", "R_LUG_BASE + CUT_RUNOUT")
        s.done()
        C.extrude_through(s.profiles(), "cut", "Fork slot (the finger's tongue turns in it)")
        hole = body_sketch.profiles(lambda pr: pr.profileLoops.count == 1)
        C.extrude_through(hole, "cut", "Dowel hole (dowel pressed in both lugs)")
        f = C.extrude_sym(body_sketch.profiles(lambda pr: pr.profileLoops.count == 1), "DOWEL_L", "component",
                          "Dowel Ø3 × 18 (MCP), from the hole circle")
        C.name_new_part(f, "Dowel Ø3 × 18 (MCP)")

    # 3 -------------------------------------------------------------- tendon path
    with group("Tendon path: rear sheath socket, tendon channel and the sheath end"):
        rear = C.plane_at("y", "-BLOCK_BACK", "Rear face (-BLOCK_BACK)")
        s = Sketch(rear, "SK Rear face: socket, channel, wire port")
        c = s.point((0, -bb, -mm("R_MCP")))
        s.at(c, "x", "0 mm")
        s.at(c, "z", "-R_MCP")
        s.circle(c, "SOCKET_D")
        s.circle(c, "PTFE_LARGE_ID")
        s.circle(c, "TENDON_CH")
        w = s.point((mm("WIRE_X"), -bb, mm("WIRE_Z")))
        s.at(w, "x", "WIRE_X")
        s.at(w, "z", "WIRE_Z")
        s.circle(w, "WIRE_D")
        s.done()
        socket = (has_radii("TENDON_CH"), has_radii("TENDON_CH", "PTFE_LARGE_ID"),
                  has_radii("PTFE_LARGE_ID", "SOCKET_D"))
        C.extrude_toward(s.profiles(lambda pr: any(fn(pr) for fn in socket)), "BLOCK_SOCKET_DEPTH", "cut",
                         "Sheath socket (the sheath stops on its floor)", AHEAD)
        C.extrude_through_toward(s.profiles(has_radii("TENDON_CH")), "cut",
                                 "Tendon channel (on the tendon line, out into the relief)", AHEAD)
        f = C.extrude_two_toward(s.profiles(has_radii("PTFE_LARGE_ID", "SOCKET_D")), "BLOCK_SOCKET_DEPTH",
                                 "SHEATH_STUB", "component", "PTFE sheath end, from the socket circle", AHEAD)
        C.name_new_part(f, "PTFE sheath 4 × 2 (end in its socket)",
                        look=("Plastic - Matte (White)", "Plastic - Glossy (White)", "Plastic - Translucent Matte (White)"))
    rear_sketch = s

    # 4 -------------------------------------------------------------- wire port (one feature: no group)
    with group("Wire port: plain tunnel from the rear face"):
        C.extrude_toward(rear_sketch.profiles(has_radii("WIRE_D")), "BLOCK_BACK - WIRE_FRONT", "cut",
                         "Wire port (fingertip sensor wire, plain tunnel)", AHEAD)

    # 5 -------------------------------------------------------------- shelf screws
    title = ("Shelf screws: 1 insert hole + 1 insert, and the M2 pilot" if variant == "index"
             else "Shelf screws: 2 insert holes from the palm side and the 2 inserts")
    with group(title):
        shelf = C.plane_at("z", "Z_NOTCH", "Shelf face (Z_NOTCH)")
        s = Sketch(shelf, "SK Insert holes" + (" + M2 pilot" if variant == "index" else ""))
        xs = ("INSERT_X",) if variant == "index" else ("-INSERT_X", "INSERT_X")
        first = None
        for xe in xs:
            p = s.point((mm(xe), -mm("INSERT_BACK"), zn))
            s.at(p, "x", xe)
            if first is None:
                s.at(p, "y", "-INSERT_BACK")
                first = p
            else:       # second insert on the same line (Fusion calls a second y dimension over-constrained)
                s.align(first, p, "x")
            s.circle(p, "INSERT_HOLE_D")
            s.circle(p, "M3_D")
        if variant == "index":
            p = s.point((mm("INDEX_SCREW2_X"), mm("INDEX_SCREW2_Y"), zn))
            s.at(p, "x", "INDEX_SCREW2_X")
            s.at(p, "y", "INDEX_SCREW2_Y")
            s.circle(p, "SCREW_PILOT_M2")
        s.done()
        ring, core = has_radii("M3_D", "INSERT_HOLE_D"), has_radii("M3_D")
        C.extrude_toward(s.profiles(lambda pr: ring(pr) or core(pr)), "INSERT_HOLE_L", "cut",
                         "Insert hole" + ("" if variant == "index" else "s") + " (M3 heat-set)", UP)
        f = C.extrude_toward(s.profiles(ring), "INSERT_L", "component", "Heat-set insert, from the hole ring", UP)
        n = len(xs)
        C.name_new_part(f, f"Heat-set insert M3 × 5{'' if n == 1 else ' (×2)'}",
                        look=("Brass - Satin", "Brass - Polished", "Brass"))
        if variant == "index":
            C.extrude_toward(s.profiles(has_radii("SCREW_PILOT_M2")), "M2_PILOT_L", "cut",
                             "M2 pilot (index's second screw, self-tapping from the shelf)", UP)

    # 6 -------------------------------------------------------------- return cord
    with group("Return cord: back groove and anchor screw seat"):
        s = Sketch(yz, "SK Cord groove (side view)")
        pts, _ = s.rect((0, -mm("ANCHOR_BACK"), mm("CORD_FLOOR")), (0, -(mm("SLOT_WALL") - run), zhi + run))
        s.at(pts[0], "y", "-ANCHOR_BACK")
        s.at(pts[0], "z", "CORD_FLOOR")
        s.at(pts[2], "y", "-(SLOT_WALL - CUT_RUNOUT)")
        s.at(pts[2], "z", "Z_HI + CUT_RUNOUT")
        s.done()
        C.extrude_sym(s.profiles(), "CORD_W", "cut", "Cord groove (opens into the fork slot)")
        s = Sketch(yz, "SK Anchor screw seat (half section)")
        ya, pr_, sd = -mm("ANCHOR_BACK"), mm("SCREW_PILOT_M3") / 2, mm("SEAT_D") / 2
        pe = mm("PILOT_END_Z")
        T0, T1, T2, T3, T4, T5 = (s.point(p) for p in (
            (0, ya, zhi + run), (0, ya + sd, zhi + run), (0, ya + sd, mm("SEAT_TOP_Z")),
            (0, ya + pr_, mm("SEAT_Z")), (0, ya + pr_, pe), (0, ya, pe - pr_)))
        s.line(T0, T1)
        s.line(T1, T2)
        s.line(T2, T3)                                     # the 45 deg cone seat: the head pinches the cord here
        s.line(T3, T4)
        s.line(T4, T5)                                     # drill point
        axis = s.line(T5, T0)
        s.at(T0, "y", "-ANCHOR_BACK")
        s.at(T0, "z", "Z_HI + CUT_RUNOUT")
        s.dist(T0, T1, "y", "SEAT_D / 2")
        s.at(T2, "z", "SEAT_TOP_Z")
        s.dist(T0, T3, "y", "SCREW_PILOT_M3 / 2")
        s.at(T3, "z", "SEAT_Z")
        s.at(T4, "z", "PILOT_END_Z")
        s.at(T5, "z", "PILOT_END_Z - SCREW_PILOT_M3 / 2")
        s.done()
        C.revolve(s.profiles(), axis, "cut", "Anchor screw seat + pilot (M3 countersunk, self-tapping)")

    # 7 -------------------------------------------------------------- bought part
    with group("Bought part: M3 anchor screw (the cord's adjustable end)"):
        C.countersunk_screw("M3 × 6 countersunk (cord anchor)", "-ANCHOR_BACK", "ANCHOR_HEAD_Z",
                            "CSK_HEAD_D_M3", "M3_D", "ANCHOR_SCREW_L")

    C.finish(f"Study hand: {name} rebuilt from study/simple_hand/fusion/knuckle_block.py")
    return des


def shots(variant=None):
    name = NAMES[variant]
    for v in ("front", "right", "iso", "iso_bottom"):
        C.screenshot(f"{name}_{v}.png", v)


def measure():
    """Interface check: cylinders (holes, pins) and side faces of the block body, bounding boxes."""
    for comp_name, b in C.all_bodies():
        if comp_name is None:
            for cyl in C.cylinders(b):
                print("  cylinder d, axis, point:", cyl)
            for xf in C.x_faces(b):
                print("  side face x, y0, y1, z0, z1:", xf)
