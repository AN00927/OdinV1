"""Study hand: the thenar module (the thumb's base in the palm), simplified to one block.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design
`thumb_module` in Odinv1/study_hand. Real part: cad/thumb_v1 (thenar_module_a + thenar_module_b, two clam halves).
Study sheet: study/simple_hand/thumb.md.

Frame = the real part's export frame, the HAND frame (D-024): +X little finger, +Y fingertips, +Z back of the
hand. The module sits on the thumb's swing axis (params thumb_frame(): pivot THUMB_PIVOT, turned THUMB_SPLAY toward
the thumb side and tilted THUMB_TILT toward the palm), in the study palm_frame's thumb seat.

What it keeps: the boss on the swing axis with the socket the carrier's spigot turns in (and a recess for the
spigot's retaining ring), the flat trim beside the index sheath (THUMB_MODULE_TRIM), the two ears with their M3
holes on the frame's mount-screw axes, and the tendon's path (from the frame's thumb sheath onto the swing axis).

3D points: the swing axis, the trim plane and the tendon line are placed by this script from params and locked
(Fusion can't dimension points off a sketch plane). The half section and the ears are drawn on a plane through
the swing axis and dimensioned there from the projected axis.
"""

import adsk.core

import _common as C
import thumb_geom as TG
from _common import Sketch, group, local, mm, param

NAME = "thumb_module"


def _parameters():
    TG.shared_params()
    for n in ("THUMB_BOSS_R", "THUMB_BOSS_BACK_T", "THUMB_IDLER1_T", "THUMB_FREE_TO_IDLER"):
        param(n)
    param("THUMB_MODULE_TRIM", key=0, as_name="TRIM_PSI", unit="deg")
    param("THUMB_MODULE_TRIM", key=1, as_name="TRIM_TILT", unit="deg")
    param("THUMB_MODULE_TRIM", key=2, as_name="TRIM_DIST")
    param("THENAR_MOUNT_PSI", unit="deg")
    for k in ("a", "b"):
        for i, a in enumerate("STB"):
            param("THENAR_MOUNT_SCREWS", key=(k, i), as_name=f"MOUNT_{k.upper()}_{a}")
        for i, a in enumerate(("WEB0", "WEB1")):
            param("THENAR_EAR", key=("web", k, i), as_name=f"EAR_{k.upper()}_{a}")
    for k in ("r", "t", "gap"):
        param("THENAR_EAR", key=k, as_name=f"EAR_{k.upper()}")
    param("SCREW_CLEAR", key="M3")
    param("THENAR_MOUNT_SCREW", key=1, as_name="MOUNT_SCREW_L")
    local("SOCKET_D", "THUMB_SPIGOT_D + THUMB_SPIGOT_CLEAR", "socket the carrier's spigot turns in (0.15 a side)")
    local("SOCKET_BACK_T", "THUMB_SPIGOT_BACK_T - 0.5 mm", "the socket runs 0.5 mm past the spigot's back end "
          "(thumb_v1 socket)")
    local("RECESS_D", "RING_OD + 0.4 mm", "recess round the retaining ring (0.2 a side)")
    local("RECESS_T0", "RING_T0 - THUMB_COLLAR_PLAY", "recess back face: the ring's back face minus the axial play")
    local("RECESS_T1", "RING_T0 + RING_W + THUMB_COLLAR_PLAY", "recess front face: the ring's front face plus the play")
    local("TENDON_BORE_D", "1.6 mm", "tendon bore along the swing axis and from the frame's sheath (thumb_v1 r 0.8)")
    local("EAR_WEB_IN", "1 mm", "each ear's tab starts 1 mm inside the boss surface, so it joins it (ear a's "
          "tab, behind the boss, then clears the study frame)")
    local("M3_D", "3 mm", "M3 thread outside diameter (the screws' shank); until measured (T0)", tag="DEFAULT")
    local("M3_HEAD_D", "5.5 mm", "M3 socket-head cap screw head (ISO 4762); until measured (T0)", tag="DEFAULT")
    local("M3_HEAD_H", "3 mm", "M3 socket-head cap screw head height (ISO 4762); until measured (T0)", tag="DEFAULT")
    local("M3_WASHER_D", "7 mm", "M3 washer outside diameter (DIN 125); until measured (T0)", tag="DEFAULT")
    local("M3_WASHER_ID", "3.2 mm", "M3 washer bore (DIN 125); until measured (T0)", tag="DEFAULT")
    local("M3_WASHER_T", "0.5 mm", "M3 washer thickness (DIN 125); until measured (T0)", tag="DEFAULT")


def build():
    des = C.open_or_create(NAME)
    rt = C.root()
    _parameters()
    g = TG.axes()
    P0, u, sd, d = g["P0"], g["u"], g["sd"], g["d"]
    T = g["T"]
    n, foot, t1, t2 = TG.trim(g)
    tip, q, h = TG.tunnel_tip(g)
    ax2 = C.Frame2(P0, u, sd)                          # the axial plane: (t along u, s along sd)

    # 1 -------------------------------------------------------------- 3D layout from params
    with group("Swing axis and 3D points from params (locked), the plane through the axis"):
        s = Sketch(rt.xYConstructionPlane, "SK 3D: swing axis, trim plane points, tendon line, mount screws "
                   "(from params, locked)")
        p0 = s.fixed_point(P0)
        pa = s.fixed_point(T(mm("THUMB_BOSS_BACK_T")))
        ps = s.fixed_point(ax2.pt(0.0, 10.0))
        axis = s.line3d(pa, p0)
        sdl = s.line3d(p0, ps)
        tr = [s.fixed_point(foot), s.fixed_point(vadd(foot, t1, 10.0)), s.fixed_point(vadd(foot, t2, 10.0))]
        tendon = s.line3d(s.fixed_point(tip), s.fixed_point(vadd(q, h, 1.0)))
        screws = {}
        for k in ("a", "b"):
            sk_, tk, bk = C.P.THENAR_MOUNT_SCREWS[k]
            top = vadd(vadd(T(tk), sd, sk_), d, bk + C.P.THENAR_EAR["gap"] + C.P.THENAR_EAR["t"])
            pt_top = s.fixed_point(top)
            seat = vadd(top, d, mm("M3_WASHER_T"))           # the screw head sits on the washer
            pt_seat = s.fixed_point(seat)
            screws[k] = (s.line3d(pt_top, pt_seat),
                         s.line3d(pt_seat, s.fixed_point(vadd(seat, d, mm("M3_HEAD_H")))),
                         s.line3d(pt_seat, s.fixed_point(vadd(seat, d, -mm("MOUNT_SCREW_L")))))
        s.done()
        sk3 = s
        axial = C.plane_3pts(pa, p0, ps, "Plane through the swing axis (square to the mount screws)")

    # 2 -------------------------------------------------------------- boss: one half section revolved
    with group("Boss: half section with the socket, ring recess and tendon bore, revolved round the swing axis"):
        s = Sketch(axial, "SK Half section: boss, socket, ring recess, tendon bore")
        ar, sr = s.ref(axis), s.ref(sdl)
        R = ("THUMB_BOSS_R", "SOCKET_D / 2", "RECESS_D / 2", "TENDON_BORE_D / 2")
        pts_ts = [("THUMB_BOSS_BACK_T", "0 mm"), ("THUMB_BOSS_BACK_T", R[0]), ("THUMB_BOSS_FACE_T", R[0]),
                  ("THUMB_BOSS_FACE_T", R[1]), ("RECESS_T1", R[1]), ("RECESS_T1", R[2]), ("RECESS_T0", R[2]),
                  ("RECESS_T0", R[1]), ("SOCKET_BACK_T", R[1]), ("SOCKET_BACK_T", R[3]), ("THUMB_IDLER1_T", R[3]),
                  ("THUMB_IDLER1_T", "0 mm")]
        _rect_polygon(s, ax2, pts_ts, ar, sr)
        s.done()
        f = C.revolve(s.profiles(), ar, "new", "Boss (revolved round the swing axis)")
        body = f.bodies.item(0)
        body.name = "Thenar module"

    # 3 -------------------------------------------------------------- flat trim
    with group("Flat trim beside the index sheath (THUMB_MODULE_TRIM)"):
        trim_pl = C.plane_3pts(tr[0], tr[1], tr[2], "Trim plane (THUMB_MODULE_TRIM, from params)")
        dtrim = mm("TRIM_DIST")
        C.split_remove(body, trim_pl, lambda c: C.vdot(C.vadd(c, P0, -1.0), n) > dtrim,
                       "Split the boss at the trim plane", "Remove the sliver beside the index sheath")
        body = rt.bRepBodies.item(0)
        body.name = "Thenar module"

    # 4 -------------------------------------------------------------- ears
    with group("Ears: 2 tabs with their M3 holes, on the frame's mount-screw axes"):
        s = Sketch(axial, "SK Ears: 2 tabs + M3 holes (drawn on the plane through the swing axis)")
        ar, sr = s.ref(axis), s.ref(sdl)
        outlines = {}
        for k in ("a", "b"):
            K = k.upper()
            sk_ = mm(f"MOUNT_{K}_S")
            sg = 1.0 if sk_ > 0 else -1.0
            sgn = "" if sg > 0 else "-"
            t_lo = f"MOUNT_{K}_T - EAR_R" if mm(f"MOUNT_{K}_T - EAR_R") < mm(f"EAR_{K}_WEB0") else f"EAR_{K}_WEB0"
            t_hi = f"MOUNT_{K}_T + EAR_R" if mm(f"MOUNT_{K}_T + EAR_R") > mm(f"EAR_{K}_WEB1") else f"EAR_{K}_WEB1"
            s_in = f"{sgn}(THUMB_BOSS_R - EAR_WEB_IN)"
            s_out = f"MOUNT_{K}_S + EAR_R" if sg > 0 else f"MOUNT_{K}_S - EAR_R"
            _rect_polygon(s, ax2, [(t_lo, s_in), (t_hi, s_in), (t_hi, s_out), (t_lo, s_out)], ar, sr)
            c = s.point(ax2.pt(mm(f"MOUNT_{K}_T"), sk_))
            s.place(c, sr, f"MOUNT_{K}_T", ar, f"MOUNT_{K}_S")
            s.circle(c, "SCREW_CLEAR_M3")
            outlines[k] = (mm(t_lo), mm(t_hi), min(mm(s_in), mm(s_out)), max(mm(s_in), mm(s_out)))
        s.done()
        for k in ("a", "b"):
            K = k.upper()
            lo_t, hi_t, lo_s, hi_s = outlines[k]

            def inside(p, lo_t=lo_t, hi_t=hi_t, lo_s=lo_s, hi_s=hi_s):
                tt, ss = ax2.local(p)
                return lo_t - 1e-3 <= tt <= hi_t + 1e-3 and lo_s - 1e-3 <= ss <= hi_s + 1e-3
            profs = C.profiles_inside(s, inside)
            keep = adsk.core.ObjectCollection.create()
            for i in range(profs.count):
                if profs.item(i).profileLoops.count == 2:          # the tab with its hole left open
                    keep.add(profs.item(i))
            if keep.count != 1:
                raise RuntimeError(f"ear {k}: expected one tab profile, found {keep.count}")
            start = f"MOUNT_{K}_B + EAR_GAP"
            C.extrude_from(keep, start if C._agrees(keep, d) else C.negate(start), "EAR_T", "join",
                           f"Ear {k} (half {K}'s ear in the real part; {mm('EAR_T'):g} thick, "
                           f"{mm('EAR_GAP'):g} above the frame's floor)", d, bodies=[rt.bRepBodies.item(0)])

    # 5 -------------------------------------------------------------- tendon
    C.pipe_path([tendon], "TENDON_BORE_D", "cut", "Tendon path: from the frame's thumb sheath onto the swing axis "
                "(idler 1 at THUMB_IDLER1_T)", bodies=[rt.bRepBodies.item(0)])

    # 6 -------------------------------------------------------------- bought parts
    with group("Bought parts: 2 M3 × 10 socket-head screws + washers (ears into the frame's inserts)"):
        comp = C.component("M3 × 10 socket-head (×2, ears into the frame's inserts)")
        for k in ("a", "b"):
            ws, hd, sh = screws[k]
            f = C.pipe_path([hd], "M3_HEAD_D", "new", f"Head {k}", comp=comp)
            C.pipe_path([sh], "M3_D", "join", f"Shank {k}", comp=comp, bodies=[f.bodies.item(0)])
        for i in range(comp.bRepBodies.count):
            comp.bRepBodies.item(i).name = f"M3 × 10 socket-head ({i + 1})"
            C.appearance(comp.bRepBodies.item(i))
        comp = C.component("Washer M3 (×2, under the mount screws)")
        for k in ("a", "b"):
            f = C.pipe_path([screws[k][0]], "M3_WASHER_D", "new", f"Washer {k}", comp=comp,
                            wall_expr="(M3_WASHER_D - M3_WASHER_ID) / 2")
            f.bodies.item(0).name = f"Washer M3 (ear {k})"
            C.appearance(f.bodies.item(0))

    rt.bRepBodies.item(0).name = "Thenar module"
    C.own_count()
    C.finish(f"Study hand: {NAME} built from study/simple_hand/fusion/thumb_module.py")
    return des


def vadd(a, b, k=1.0):
    return C.vadd(a, b, k)


def _rect_polygon(s, fr, pts_ts, ar, sr):
    """Closed polygon whose sides run along the swing axis or square to it, corners given as (t, s) expressions in
    the plane frame fr. Sides along the axis get a parallel constraint (or, on the axis itself, both ends
    coincident with it); every side is placed by one offset dimension."""
    vals = [(mm(t), mm(v)) for t, v in pts_ts]
    sp = [s.point(fr.pt(t, v)) for t, v in vals]
    nn = len(sp)
    for i in range(nn):
        j = (i + 1) % nn
        ln = s.line3d(sp[i], sp[j])
        (ti, si), (tj, sj) = vals[i], vals[j]
        if abs(si - sj) < 1e-9:                            # side along the axis, at s
            if abs(si) < 1e-9:
                s.coincident(sp[i], ar)
                s.coincident(sp[j], ar)
            else:
                s.parallel(ln, ar)
                s.off(sp[i], ar, pts_ts[i][1])
        else:                                              # side square to the axis, at t
            s.parallel(ln, sr)
            s.off(sp[i], sr, pts_ts[i][0])
    return sp


def shots():
    for v in ("front", "iso", "iso_left", "left"):
        C.screenshot(f"{NAME}_{v}.png", v)
