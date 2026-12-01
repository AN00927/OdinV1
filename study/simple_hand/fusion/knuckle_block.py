"""Study hand: the knuckle block (one per finger; it holds the finger's knuckle hinge), simplified.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design
`knuckle_block` in Odinv1/study_hand, or with build("index") the index finger's variant
`knuckle_block_index` (one M3 insert on the little-finger side, an M2 pilot in place of the thumb-side
insert). Real parts: cad/knuckle_block_v1 (make_block) and cad/palm_frame_v1 (index_block).
Study sheet: study/simple_hand/knuckle_block.md.

Three sketches on the origin planes make the whole block: ONE side profile (outline with lug end, knuckle
bevel, flexion step and shelf notch, plus the dowel circle), ONE top view (fork slot, insert holes, anchor
screw hole) and ONE rear view (sheath socket, tendon channel, wire port). Features that start and end at
other heights use extrude_span, so there are no offset planes.

Frame = the real part's export frame (cad/knuckle_block_v1/export/knuckle_block.step), the same
finger frame as the finger links: MCP pin = X axis through the origin, the finger points +Y,
+Z = back of the hand. The block sits behind the pin (y from -BLOCK_BACK to the lug circle).
"""

import _common as C
from _common import Sketch, group, has_radii, local, mm, param

NAMES = {None: "knuckle_block", "index": "knuckle_block_index"}


def _parameters(variant):
    for n in ("BLOCK_W", "BLOCK_BACK", "BLOCK_SOCKET_DEPTH", "PALM_THICKNESS", "MCP_PIN_DORSAL_OFFSET",
              "FINGER_D_BASE", "FINGER_W_BASE", "KNUCKLE_LUG_T", "PIN_D", "CLEAR_PIN_PRESS", "R_MCP",
              "TENDON_D", "TENDON_HOLE_EXTRA", "PTFE_LARGE_OD", "PTFE_LARGE_ID", "CLEAR_TUBE_PRESS"):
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
          "flexion step: the palm side is cut away from this far behind the pin forward, so the finger's "
          "palm corner has room at 90 deg (finger_v2.py RELIEF_MCP_Y); two lines in the side profile")
    local("NOTCH_FRONT", "RELIEF_BACK + 4 mm",
          "shelf notch runs from the rear face to this far behind the pin: relief wall + 3 mm liner + 1 mm "
          "(knuckle_block_v1.py Y_NOTCH)")
    local("R_LUG_BASE", "6.5 mm", "finger_v2.py R_LUG_BASE: round front end of the fork lugs, round the pin")
    local("BEVEL_ANGLE", "45 deg", "knuckle bevel from the lug circle up to the back face (real part: so it "
          "prints on its back)", unit="deg")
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
    local("M3_HEAD_H", "1.7 mm", "M3 button head height (ISO 7380, about); until measured (T0)", tag="DEFAULT")
    # return cord anchor
    local("ANCHOR_BACK", "22 mm", "knuckle_block_v1.py Y_ANCHOR: cord anchor screw this far behind the pin")
    local("ANCHOR_SCREW_L", "6 mm", "M3 x 6 anchor screw, overall length; until measured (T0)", tag="DEFAULT")
    local("PILOT_BELOW_TIP", "1 mm", "finger_v2.py: the pilot hole runs 1 mm past the screw tip")


def build(variant=None):
    name = NAMES[variant]
    des = C.open_or_create(name)
    rt = C.root()
    yz, xy, xz = rt.yZConstructionPlane, rt.xYConstructionPlane, rt.xZConstructionPlane
    _parameters(variant)

    bb, zhi, zlo, zn = mm("BLOCK_BACK"), mm("Z_HI"), mm("Z_LO"), mm("Z_NOTCH")
    nf, rb, r = mm("NOTCH_FRONT"), mm("RELIEF_BACK"), mm("R_LUG_BASE")
    run = mm("CUT_RUNOUT")
    t = r * 0.7071067811865476

    # 1 -------------------------------------------------------------- one side profile
    with group("Body: one side profile (lug end, knuckle bevel, flexion step, shelf notch, dowel hole)"):
        side = Sketch(yz, "SK Side profile + dowel circle")
        s = side
        A, B, Cc, D, E, Fp, G = (s.point(p) for p in ((0, -bb, zhi), (0, -bb, zn), (0, -nf, zn), (0, -nf, zlo),
                                                       (0, -rb, zlo), (0, -rb, -r), (0, 0, -r)))
        I = s.point((0, 2 * t - zhi, zhi))
        s.line(A, B)
        s.line(B, Cc)
        s.line(Cc, D)
        s.line(D, E)
        s.line(E, Fp)
        fg = s.line(Fp, G)                                 # the step's roof, tangent to the lug circle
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
        s.circle(s.o, "PIN_D + CLEAR_PIN_PRESS")           # the dowel hole, drawn inside the outline
        s.done()
        f = C.extrude_sym(s.profiles(lambda pr: pr.profileLoops.count == 2), "BLOCK_W", "new",
                          "Block body (with the dowel hole)")
        f.bodies.item(0).name = "Knuckle block"

    # 2 -------------------------------------------------------------- one top view
    two = variant != "index"
    title = ("Top view: fork slot, 2 insert holes and the anchor screw hole" if two
             else "Top view: fork slot, 1 insert hole, the M2 pilot and the anchor screw hole")
    with group(title):
        s = Sketch(xy, "SK Top view: fork slot, insert holes" + ("" if two else ", M2 pilot") + ", anchor hole")
        sw = mm("SLOT_W")
        pts, _ = s.rect((-sw / 2, -mm("SLOT_WALL"), 0), (sw / 2, r + run, 0))
        s.at(pts[0], "x", "-SLOT_W / 2")
        s.at(pts[2], "x", "SLOT_W / 2")
        s.at(pts[0], "y", "-SLOT_WALL")
        s.at(pts[2], "y", "R_LUG_BASE + CUT_RUNOUT")
        xs = ("-INSERT_X", "INSERT_X") if two else ("INSERT_X",)
        first = None
        for xe in xs:
            p = s.point((mm(xe), -mm("INSERT_BACK"), 0))
            s.at(p, "x", xe)
            if first is None:
                s.at(p, "y", "-INSERT_BACK")
                first = p
            else:       # second insert on the same line (Fusion calls a second y dimension over-constrained)
                s.align(first, p, "x")
            s.circle(p, "INSERT_HOLE_D")
            s.circle(p, "M3_D")
        if not two:
            p = s.point((mm("INDEX_SCREW2_X"), mm("INDEX_SCREW2_Y"), 0))
            s.at(p, "x", "INDEX_SCREW2_X")
            s.at(p, "y", "INDEX_SCREW2_Y")
            s.circle(p, "SCREW_PILOT_M2")
        p = s.point((0, -mm("ANCHOR_BACK"), 0))
        s.at(p, "x", "0 mm")
        s.at(p, "y", "-ANCHOR_BACK")
        s.circle(p, "SCREW_PILOT_M3")
        s.done()
        top = s
        ring, core = has_radii("M3_D", "INSERT_HOLE_D"), has_radii("M3_D")
        C.extrude_through(s.profiles(lambda pr: not C.profile_radii(pr)), "cut",
                          "Fork slot (the finger's tongue turns in it)")
        C.extrude_span(s.profiles(lambda pr: ring(pr) or core(pr)), "Z_NOTCH", "Z_NOTCH + INSERT_HOLE_L", "cut",
                       "Insert hole" + ("s" if two else "") + " (M3 heat-set, from the shelf face up)", "z")
        C.extrude_span(s.profiles(has_radii("SCREW_PILOT_M3")), "Z_HI - (ANCHOR_SCREW_L + PILOT_BELOW_TIP)",
                       "Z_HI + CUT_RUNOUT", "cut", "Anchor screw hole (M3, plain pilot from the back)", "z")
        if not two:
            C.extrude_span(s.profiles(has_radii("SCREW_PILOT_M2")), "Z_NOTCH", "Z_NOTCH + M2_PILOT_L", "cut",
                           "M2 pilot (index's second screw, self-tapping from the shelf)", "z")

    # 3 -------------------------------------------------------------- one rear view
    with group("Rear view: sheath socket, tendon channel and wire port"):
        s = Sketch(xz, "SK Rear view: socket, channel, wire port")
        c = s.point((0, 0, -mm("R_MCP")))
        s.at(c, "x", "0 mm")
        s.at(c, "z", "-R_MCP")
        s.circle(c, "SOCKET_D")
        s.circle(c, "PTFE_LARGE_ID")
        s.circle(c, "TENDON_CH")
        w = s.point((mm("WIRE_X"), 0, mm("WIRE_Z")))
        s.at(w, "x", "WIRE_X")
        s.at(w, "z", "WIRE_Z")
        s.circle(w, "WIRE_D")
        s.done()
        rear = s
        socket = (has_radii("TENDON_CH"), has_radii("TENDON_CH", "PTFE_LARGE_ID"),
                  has_radii("PTFE_LARGE_ID", "SOCKET_D"))
        C.extrude_span(s.profiles(lambda pr: any(fn(pr) for fn in socket)), "-BLOCK_BACK",
                       "-BLOCK_BACK + BLOCK_SOCKET_DEPTH", "cut", "Sheath socket (the sheath stops on its floor)", "y")
        C.extrude_through(s.profiles(has_radii("TENDON_CH")), "cut",
                          "Tendon channel (on the tendon line, from the socket floor out into the step)")
        C.extrude_span(s.profiles(has_radii("WIRE_D")), "-BLOCK_BACK", "-WIRE_FRONT", "cut",
                       "Wire port (fingertip sensor wire, plain tunnel from the rear face)", "y")

    # 3b ------------------------------------------------------------- index only: the thumb's clearance
    if not two:
        _thumb_cut(rt)

    # 4 -------------------------------------------------------------- bought parts (after every cut)
    with group("Bought part: the Ø3 dowel the finger turns on"):
        f = C.extrude_sym(side.profiles(lambda pr: pr.profileLoops.count == 1), "DOWEL_L", "component",
                          "Dowel Ø3 × 18 (MCP), from the hole circle")
        C.name_new_part(f, "Dowel Ø3 × 18 (MCP)")
    with group("Bought part: PTFE sheath end in its socket"):
        f = C.extrude_span(rear.profiles(has_radii("PTFE_LARGE_ID", "SOCKET_D")), "-BLOCK_BACK - SHEATH_STUB",
                           "-BLOCK_BACK + BLOCK_SOCKET_DEPTH", "component", "PTFE sheath end, from the socket circle", "y")
        C.name_new_part(f, "PTFE sheath 4 × 2 (end in its socket)",
                        look=("Plastic - Matte (White)", "Plastic - Glossy (White)", "Plastic - Translucent Matte (White)"))
    with group("Bought part: heat-set insert" + ("s" if two else "")):
        f = C.extrude_span(top.profiles(ring), "Z_NOTCH", "Z_NOTCH + INSERT_L", "component",
                           "Heat-set insert, from the hole ring", "z")
        C.name_new_part(f, f"Heat-set insert M3 × 5{' (×2)' if two else ''}",
                        look=("Brass - Satin", "Brass - Polished", "Brass"))
    with group("Bought part: M3 anchor screw (the cord's adjustable end)"):
        C.button_screw("M3 × 6 button head (cord anchor)", "-ANCHOR_BACK", "Z_HI", "CSK_HEAD_D_M3", "M3_HEAD_H",
                       "M3_D", "ANCHOR_SCREW_L")

    C.own_count()
    C.finish(f"Study hand: {name} simplified (study/simple_hand/fusion/knuckle_block.py)")
    return des


def _thumb_cut(rt):
    """Index variant: the thumb's carrier and knuckle swing past the block's rear, palm-side corner on the thumb
    side (the real variant has palm_frame_v1's thumb clearance cut taken out of it). The study uses the palm
    frame's seat cylinder (Ø SEAT_D on the swing axis, on to SEAT_END_T), continued into the block: one 3D line
    and one Pipe cut. The swing axis is the params one (thumb_frame()), moved into this block's frame (the index
    MCP pin at the origin)."""
    P = C.P
    param("THUMB_BOSS_R")
    local("SEAT_CLEAR", "0.2 mm", "as palm_frame: the seat is the module's boss grown by 0.2")
    local("SEAT_D", "2 * (THUMB_BOSS_R + SEAT_CLEAR)", "the palm frame's thumb seat cylinder (module boss + clearance)")
    local("SEAT_END_T", "20 mm", "as palm_frame: the seat cylinder runs on past the carrier hub to t 20 (the real "
          "frame's HUB_CUT_END_T), so the carrier's fork, the pulley and the thumb's first link can swing")
    tf = P.thumb_frame("opposed")
    P0, u = tf["P0"], C.vunit(tf["u"])
    m = (P.RADIAL * 1.5 * P.FINGER_PITCH, P.MCP_Y + P.MCP_Y_OFFSETS["index"], P.MCP_PIN_DORSAL_OFFSET)
    p0 = C.vadd(C.vadd(P0, m, -1.0), u, P.THUMB_BOSS_BACK_T - mm("SEAT_CLEAR"))
    p1 = C.vadd(C.vadd(P0, m, -1.0), u, mm("SEAT_END_T"))
    with group("Thumb clearance: the frame's seat cylinder continued into the block (swing axis from params)"):
        s = Sketch(rt.xYConstructionPlane, "SK 3D line: the thumb's swing axis (end points from params, locked)")
        ln = s.line3d(s.fixed_point(p0), s.fixed_point(p1))
        s.done()
        C.pipe_path([ln], "SEAT_D", "cut", "Thumb clearance: one cylinder on the swing axis (as the frame's seat)",
                    bodies=[rt.bRepBodies.itemByName("Knuckle block")])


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
