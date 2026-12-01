"""Study hand: the thumb's carrier (the part the thumb hangs on), simplified to one piece.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design
`thumb_carrier` in Odinv1/study_hand. Real part: cad/thumb_v1 (carrier + carrier_spigot, glued and pegged).
Study sheet: study/simple_hand/thumb.md.

Frame = the real part's export frame, the HAND frame (D-024), at the OPPOSED click-stop (as carrier.step). The
carrier turns on the swing axis (params thumb_frame()); its fork holds the thumb's MCP pin.

What it keeps: the hub (THUMB_HUB_R) and the spigot (THUMB_SPIGOT_D) on the swing axis, with a groove for a
retaining ring; the MCP fork (lugs, slot for the proximal's tongue, the front and palm-side cut-away so the thumb
can bend, the pulley's slit, the pin hole); the tendon's path (along the axis to G0, then to the pulley). Bought
parts inside: the MCP pin, the pulley (a plain disc on the pin) and the retaining ring.

3D points (swing axis, MCP pin, tendon) are placed by this script from params and locked. The half section is
drawn on the plane through the swing axis and the MCP pin centre; the fork on the plane square to the MCP pin.
"""

import adsk.core

import _common as C
import thumb_geom as TG
from _common import Sketch, group, local, mm, param
from thumb_module import _rect_polygon

NAME = "thumb_carrier"
PULLEY_LOOK = ("Plastic - Matte (Black)", "Plastic - Glossy (Black)", "Plastic - Matte (White)")


def _parameters():
    TG.shared_params()
    for n in ("THUMB_HUB_R", "THUMB_HUB_GAP", "THUMB_HUB_END_T", "THUMB_G0_T", "THUMB_SECTOR_R", "THUMB_W",
              "THUMB_CARRIER_L", "THUMB_CARRIER_BEND", "THUMB_PLANE_TWIST", "THUMB_FORK_ANGLE", "THUMB_PHI_OPPOSED",
              "KNUCKLE_LUG_T", "LUG_SIDE_GAP", "PIN_D", "CLEAR_PIN_PRESS", "CLEAR_PIN_RUNNING", "PTFE_SMALL_OD",
              "CLEAR_TUBE_PRESS", "FINGER_D_BASE", "MCP_PIN_DORSAL_OFFSET"):
        param(n, unit="deg" if n in ("THUMB_CARRIER_BEND", "THUMB_PLANE_TWIST", "THUMB_FORK_ANGLE",
                                     "THUMB_PHI_OPPOSED") else "mm")
    param("THUMB_PULLEY", key="w", as_name="PULLEY_W")
    param("THUMB_PULLEY", key="r_rim", as_name="PULLEY_RIM_R")
    local("HUB_BACK_T", "THUMB_BOSS_FACE_T + THUMB_HUB_GAP", "the hub's back face runs on the module's face")
    local("GROOVE_T1", "RING_T0 + RING_W + 0.1 mm", "ring groove: the ring's width + 0.1")
    local("BORE_D", "PTFE_SMALL_OD + CLEAR_TUBE_PRESS", "liner bore along the swing axis (1 x 2 PTFE liner, "
          "finger_v2 LINER_D)")
    local("TENDON_SLOT_D", "2 mm", "the free tendon from G0 to the pulley runs in a Ø2 slot (thumb_v1 r 1.0)")
    local("R_LUG_BASE", "6.5 mm", "finger_v2.py R_LUG_BASE: round end of the fork lugs (as the knuckle block)")
    local("TONGUE_W", "THUMB_W - 2 * KNUCKLE_LUG_T - 2 * LUG_SIDE_GAP", "the proximal's tongue width")
    local("SLOT_W", "TONGUE_W + 2 * LUG_SIDE_GAP", "fork slot width: the tongue plus a side gap each side")
    local("SLOT_BACK_Y", "4.6 mm + 1 mm", "the slot's back wall (the proximal's heel stop) is 1 mm behind the "
          "tongue's R 4.6 end (finger_v2 R_TONGUE1 + SLOT_BACK)")
    local("SLOT_ROOF", "R_LUG_BASE + 1 mm", "the slot is open to here on the back side (thumb_v1 carrier)")
    local("SLOT_REACH", "14 mm", "the slot runs this far forward and palm-ward (thumb_v1 carrier)")
    local("RELIEF_Z", "R_LUG_BASE - 0.1 mm", "palm-side cut-away starts 0.1 mm inside the lug circle "
          "(finger_v2 RELIEF_Z_MCP)")
    local("RELIEF_Y", "FINGER_D_BASE / 2 + MCP_PIN_DORSAL_OFFSET + 0.9 mm", "palm-side cut-away reaches this far "
          "behind the pin, so the proximal can bend to 60 deg (finger_v2 RELIEF_MCP_Y)")
    local("CUT_REACH", "30 mm", "the cut-away runs out past the hub")
    local("SLIT_D", "2 * (PULLEY_RIM_R + 0.3 mm)", "the pulley's slit in the hub (rim + 0.3)")
    local("SLIT_W", "PULLEY_W + 0.6 mm", "the pulley's slit width (0.3 a side)")
    local("PULLEY_BORE_D", "PIN_D + CLEAR_PIN_RUNNING", "the pulley turns on the pin")
    local("MCP_PIN_L", "THUMB_W", "MCP pin as long as the fork is wide (cad/thumb_v1 README: Ø3 x 18 or 15.2); "
          "until measured (T0)", tag="DEFAULT")


def build():
    des = C.open_or_create(NAME)
    rt = C.root()
    _parameters()
    g = TG.axes()
    P0, u, m = g["P0"], g["u"], g["m"]
    T = g["T"]
    ax2 = C.Frame2(P0, u, m)                                  # carrier plane: (t along u, s toward the MCP pin)
    fk = C.Frame2(g["mcp"], g["fy"], g["fz"])                 # fork plane: (y along the open thumb, z to its back)
    G0, tp = TG.pulley_tangent(g)
    v = C.vunit(C.vadd(tp, G0, -1.0))
    W, pw = mm("MCP_PIN_L"), mm("PULLEY_W")

    # 1 -------------------------------------------------------------- 3D layout from params
    with group("Swing axis, MCP pin and tendon from params (locked), the carrier's two planes"):
        s = Sketch(rt.xYConstructionPlane, "SK 3D: swing axis, MCP pin, tendon line (from params, locked)")
        p0 = s.fixed_point(P0)
        a0 = s.fixed_point(T(mm("THUMB_SPIGOT_BACK_T")))
        a1 = s.fixed_point(T(mm("THUMB_HUB_END_T")))
        axis = s.line3d(a0, a1)
        pm = s.fixed_point(ax2.pt(0.0, 10.0))
        mline = s.line3d(p0, pm)
        mcp = s.fixed_point(g["mcp"])
        yl = s.line3d(mcp, s.fixed_point(fk.pt(10.0, 0.0)))
        zl = s.line3d(mcp, s.fixed_point(fk.pt(0.0, 10.0)))
        pin = s.line3d(s.fixed_point(C.vadd(g["mcp"], g["fx"], -W / 2)), s.fixed_point(C.vadd(g["mcp"], g["fx"], W / 2)))
        pul = s.line3d(s.fixed_point(C.vadd(g["mcp"], g["fx"], -pw / 2)), s.fixed_point(C.vadd(g["mcp"], g["fx"], pw / 2)))
        t0 = mm("RING_T0")
        ring = s.line3d(s.fixed_point(T(t0)), s.fixed_point(T(t0 + mm("RING_W"))))
        tendon = s.line3d(s.fixed_point(G0), s.fixed_point(C.vadd(tp, v, 1.5)))
        s.done()
        cplane = C.plane_3pts(a0, a1, pm, "Plane through the swing axis and the MCP pin centre")
        fplane = C.plane_3pts(mcp, yl.endSketchPoint, zl.endSketchPoint, "Plane square to the MCP pin (fork plane)")

    # 2 -------------------------------------------------------------- hub + spigot: one half section revolved
    with group("Hub and spigot: half section with the ring groove and liner bore, revolved round the swing axis"):
        s = Sketch(cplane, "SK Half section: spigot, ring groove, hub, liner bore to G0")
        ar, mr = s.ref(axis), s.ref(mline)
        sp, hb, gr, bo = "THUMB_SPIGOT_D / 2", "THUMB_HUB_R", "RING_ID / 2", "BORE_D / 2"
        _rect_polygon(s, ax2, [("THUMB_SPIGOT_BACK_T", bo), ("THUMB_SPIGOT_BACK_T", sp), ("RING_T0", sp),
                               ("RING_T0", gr), ("GROOVE_T1", gr), ("GROOVE_T1", sp), ("HUB_BACK_T", sp),
                               ("HUB_BACK_T", hb), ("THUMB_HUB_END_T", hb), ("THUMB_HUB_END_T", "0 mm"),
                               ("THUMB_G0_T", "0 mm"), ("THUMB_G0_T", bo)], ar, mr)
        s.done()
        f = C.revolve(s.profiles(), ar, "new", "Hub and spigot (revolved round the swing axis)")
        f.bodies.item(0).name = "Carrier"

    # 3 -------------------------------------------------------------- the MCP fork, one sketch
    with group("MCP fork: lugs, cut-away, slot, pulley slit, pin hole (one sketch on the fork plane)"):
        s = Sketch(fplane, "SK Fork: lugs, cut-away, tongue slot, pulley slit, pin hole")
        yr, zr = s.ref(yl), s.ref(zl)
        c = yr.startSketchPoint
        R, rz, ry, reach = mm("R_LUG_BASE"), mm("RELIEF_Z"), mm("RELIEF_Y"), mm("CUT_REACH")
        ya = (R * R - rz * rz) ** 0.5
        A, B, Tp = (s.point(fk.pt(y, z)) for y, z in ((ya, -rz), (-ya, -rz), (0.0, R)))
        arc1 = s.arc3(A, fk.pt(R, 0.0), Tp)                                                  # the lug's front
        arc2 = s.arc3(Tp, fk.pt(-R, 0.0), B)                                                 # the lug's back
        ba = s.line3d(B, A)                                                                  # the lug's flat palm side
        for a_ in (arc1, arc2):
            s.coincident(a_.centerSketchPoint, c)
        s.radius(arc1, "R_LUG_BASE")
        s.parallel(ba, yr)
        s.off(B, yr, "-RELIEF_Z")
        s.coincident(Tp, zr)
        # the cut-away: everything in front of the pin (but the lug), and the palm side behind it
        P1, P2, P3, P4, P5 = (s.point(fk.pt(y, z)) for y, z in ((0.0, reach), (reach, reach), (reach, -reach),
                                                                (-ry, -reach), (-ry, -rz)))
        s.line3d(Tp, P1)
        s.coincident(P1, zr)
        for a_, b_, ref in ((P1, P2, yr), (P2, P3, zr), (P3, P4, yr), (P4, P5, zr), (P5, B, yr)):
            s.parallel(s.line3d(a_, b_), ref)
        s.off(P1, yr, "CUT_REACH")
        s.off(P2, zr, "CUT_REACH")
        s.off(P3, yr, "-CUT_REACH")
        s.off(P4, zr, "-RELIEF_Y")
        # the slot for the proximal's tongue
        sb, sf, sr = mm("SLOT_BACK_Y"), mm("SLOT_REACH"), mm("SLOT_ROOF")
        # corners as (z, y): the helper's (t, s) with t along the fork's z
        _rect_polygon(s, C.Frame2(g["mcp"], g["fz"], g["fy"]), [("-SLOT_REACH", "-SLOT_BACK_Y"),
                                                                 ("SLOT_ROOF", "-SLOT_BACK_Y"),
                                                                 ("SLOT_ROOF", "SLOT_REACH"),
                                                                 ("-SLOT_REACH", "SLOT_REACH")], zr, yr)
        s.circle(c, "SLIT_D")
        s.circle(c, "PIN_D + CLEAR_PIN_PRESS")
        s.done()
        tol = 1e-3

        def yz(p):
            return fk.local(p)

        def in_lug(p):
            y, z = yz(p)
            return y * y + z * z <= (R + tol) ** 2 and z >= -rz - tol

        def in_cut(p):
            y, z = yz(p)
            if not (-reach - tol <= z <= reach + tol and y <= reach + tol):
                return False
            if y >= -tol:
                strictly_lug = y * y + z * z < (R - tol) ** 2 and z > -rz + tol
                return not strictly_lug
            return y >= -ry - tol and z <= -rz + tol

        def in_slot(p):
            y, z = yz(p)
            return -sb - tol <= y <= sf + tol and -sf - tol <= z <= sr + tol

        def in_circle(dia):
            r = mm(dia) / 2 + tol
            return lambda p: sum(x * x for x in yz(p)) <= r * r
        body = rt.bRepBodies.item(0)
        C.extrude_sym(C.profiles_inside(s, in_lug), "THUMB_W", "join", "Fork lugs (round ends, as wide as the thumb)")
        _through(C.profiles_inside(s, in_cut), "Cut-away in front of the pin and on the palm side (so the thumb "
                 "can bend)")
        _sym_cut(C.profiles_inside(s, in_slot), "SLOT_W", "Slot for the proximal's tongue (its back wall is the "
                 "heel stop)")
        _sym_cut(C.profiles_inside(s, in_circle("SLIT_D")), "SLIT_W", "Slit for the pulley")
        _through(C.profiles_inside(s, in_circle("PIN_D + CLEAR_PIN_PRESS")), "MCP pin hole (pin pressed in the lugs)")
        del body

    # 4 -------------------------------------------------------------- tendon
    C.pipe_path([tendon], "TENDON_SLOT_D", "cut", "Tendon path: from G0 on the swing axis to the pulley",
                bodies=[rt.bRepBodies.item(0)])

    # 5 -------------------------------------------------------------- bought parts
    with group("Bought parts: MCP pin, pulley, retaining ring"):
        comp = C.component("Pin Ø3 × 15.2 (thumb MCP)")
        f = C.pipe_path([pin], "PIN_D", "new", "Pin body", comp=comp)
        f.bodies.item(0).name = "Pin Ø3 × 15.2 (thumb MCP)"
        C.appearance(f.bodies.item(0))
        comp = C.component("Pulley Ø16.4 × 2.4 (free on the MCP pin)")
        f = C.pipe_path([pul], "2 * PULLEY_RIM_R", "new", "Pulley body (plain disc; the real one has a V groove)",
                        comp=comp, wall_expr="(2 * PULLEY_RIM_R - PULLEY_BORE_D) / 2")
        f.bodies.item(0).name = "Pulley (plain disc)"
        C.appearance(f.bodies.item(0), PULLEY_LOOK)
        comp = C.component("Retaining ring Ø13 × 1 (in the spigot's groove)")
        f = C.pipe_path([ring], "RING_OD", "new", "Ring body", comp=comp, wall_expr="(RING_OD - RING_ID) / 2")
        f.bodies.item(0).name = "Retaining ring"
        C.appearance(f.bodies.item(0))

    rt.bRepBodies.item(0).name = "Carrier"
    print(f"G0 {tuple(round(x, 3) for x in G0)}, pulley tangent {tuple(round(x, 3) for x in tp)} "
          f"(fork frame {tuple(round(x, 3) for x in TG.to_fork(g, tp))})")
    C.own_count()
    C.finish(f"Study hand: {NAME} built from study/simple_hand/fusion/thumb_carrier.py")
    return des


def _through(profs, name):
    """Cut right through the carrier, both sides of the fork plane (a symmetric cut 2 x CUT_REACH wide: Fusion's
    two-sided Through All refused these profiles)."""
    C.extrude_sym(profs, "2 * CUT_REACH", "cut", name)


def _sym_cut(profs, width, name):
    C.extrude_sym(profs, width, "cut", name)


def shots():
    for v in ("front", "iso", "iso_left", "right"):
        C.screenshot(f"{NAME}_{v}.png", v)
