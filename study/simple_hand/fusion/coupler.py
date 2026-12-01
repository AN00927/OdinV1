"""Study hand: the tendon coupler body with its steel pin (a small printed U-shaped holder), simplified.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design `coupler` in
Odinv1/study_hand. Real part: cad/coupler_v2 (coupler_v2.py: make_coupler, make_pin; STEPs coupler.step, pin.step).
The pull tab on the pin's end is its own small design, `coupler_tab` (coupler_tab.py), because each digit's tab sits
on a different side and ring end. Study sheet: study/simple_hand/coupler.md.

Frame = the real part's export frame (the coupler frame of cad/coupler_v2): the pin axis is the X axis through the
origin, the tendon line is the Y axis through the origin (+Y = the hand side: the finger tendon's loop, -Y = the
drive side), +Z = the side the slot opens toward. The pin is the tabbed digits' pin, x -4 .. +2 (the tab goes on its
-X end). Index's coupler has no tab (a plain flush pin, 4 mm long): the sheet says so, the design is the tabbed one.
In the bay each coupler sits at its own pin centre and roll (coupler_check.py).

The U cross-section is ONE sketch on the XZ plane (bevelled bottom corners, 1.4 slot open on top) extruded 5 mm
along the tendon; ONE sketch on the YZ plane holds both pin-hole circles (Ø2.0 near wall, Ø2.2 far wall) and also
makes the steel pin.
"""

import _common as C
from _common import Sketch, group, has_radii, local, mm, param, param_in

NAME = "coupler"
STEEL = ("Steel - Satin", "Steel")


def _parameters():
    for n in ("COUPLER_L", "COUPLER_W", "PIN_SMALL_D", "CLEAR_PIN_RUNNING", "TENDON_D"):
        param(n)
    # COUPLER_PULL (params/odin_params.py): the pull-tab pin's length, tagged on its own line inside the dict
    param_in("COUPLER_PULL", ("pin", 1), "COUPLER_PIN_L", "PROVISIONAL",
             "steel dowel O2 x 6 (stock length): 4.0 through the body + 2.0 in the tab")
    # values only the real script holds (cad/coupler_v2/coupler_v2.py)
    local("SLOT_W", "1.4 mm", "coupler_v2.py SLOT_W: both loops side by side need 0.94; open on top")
    local("FLOOR_T", "0.8 mm", "coupler_v2.py FLOOR_T: the slot's floor")
    local("LOOP_GAP", "0.13 mm", "coupler_v2.py LOOP_GAP: two stacked strands on the floor still clear the pin by this")
    local("TD_CAP", "1.15", "coupler_v2.py TD_CAP: the real holes' teardrop roof ends 1.15 x radius above the axis "
          "(so the body can print standing); here the holes are round", unit="")
    local("TOP_WALL", "0.8 mm", "coupler_v2.py TOP_WALL: wall above the holes' roofs")
    local("BOT_BEVEL", "1.3 mm", "coupler_v2.py BOT_BEVEL: 45 deg bevel along both bottom long edges (leg), keeps "
          "index and middle apart near the comb")
    local("CORNER_R", "0.8 mm", "coupler_v2.py CORNER_R: the four upright corners of the plan")
    local("CUT_RUNOUT", "1 mm", "cuts run 1 mm past the face they open onto, so they cut cleanly")
    # the body's heights (the pin axis is z = 0)
    local("PIN_Z", "FLOOR_T + 2 * TENDON_D + LOOP_GAP + PIN_SMALL_D / 2",
          "pin centre above the body's bottom: floor + two stacked strands + gap + the pin's radius")
    local("PIN_ROOF", "TD_CAP * PIN_SMALL_D / 2", "how far above the pin axis the real hole's roof reaches")
    local("COUPLER_H", "PIN_Z + PIN_ROOF + TOP_WALL", "body height: the real body's, with its teardrop roofs")
    local("Z_BOTTOM", "-PIN_Z", "underside of the body, below the pin axis")
    local("Z_BEVEL", "BOT_BEVEL - PIN_Z", "where each bottom bevel meets the side wall")
    local("Z_FLOOR", "FLOOR_T - PIN_Z", "the slot's floor")
    local("Z_TOP", "COUPLER_H - PIN_Z", "top of the walls")
    # holes
    local("NEAR_HOLE_D", "PIN_SMALL_D", "near wall (the tab's side): drill O2.0, snug: holds the pin when the "
          "tendons are slack", tag="DEFAULT")
    local("FAR_HOLE_D", "PIN_SMALL_D + CLEAR_PIN_RUNNING", "far wall: drill O2.2, running fit, the pin slides out "
          "easily", tag="DEFAULT")


def build():
    des = C.open_or_create(NAME)
    rt = C.root()
    xz, yz = rt.xZConstructionPlane, rt.yZConstructionPlane
    _parameters()
    w2 = mm("COUPLER_W") / 2
    sw2 = mm("SLOT_W") / 2
    b = mm("BOT_BEVEL")
    zb, zv, zf, zt = mm("Z_BOTTOM"), mm("Z_BEVEL"), mm("Z_FLOOR"), mm("Z_TOP")

    # 1 -------------------------------------------------------------- the U body
    with group("Clevis body: the U cross-section (bevelled bottom, 1.4 loop slot) extruded 5 mm, corners rounded"):
        s = Sketch(xz, "SK End view: the U (outline with its slot)")
        pts, _ = s.polyline([(-(w2 - b), 0, zb), (w2 - b, 0, zb), (w2, 0, zv), (w2, 0, zt), (sw2, 0, zt),
                             (sw2, 0, zf), (-sw2, 0, zf), (-sw2, 0, zt), (-w2, 0, zt), (-w2, 0, zv)])
        P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 = pts
        s.at(P1, "x", "-(COUPLER_W / 2 - BOT_BEVEL)")
        s.at(P2, "x", "COUPLER_W / 2 - BOT_BEVEL")
        s.at(P3, "x", "COUPLER_W / 2")
        s.at(P5, "x", "SLOT_W / 2")
        s.at(P7, "x", "-SLOT_W / 2")
        s.at(P9, "x", "-COUPLER_W / 2")
        s.at(P1, "z", "Z_BOTTOM")
        s.at(P3, "z", "Z_BEVEL")
        s.at(P4, "z", "Z_TOP")
        s.at(P6, "z", "Z_FLOOR")
        s.align(P4, P8, "x")             # left wall top at the same height as the right one
        s.align(P3, P10, "x")            # and the left bevel ends at the same height
        s.done()
        f = C.extrude_sym(s.profiles(), "COUPLER_L", "new", "Clevis body (U profile, 5 mm along the tendon)")
        body = f.bodies.item(0)
        body.name = "Coupler body"
        edges = C.edges_where(body, lambda a, c: (abs(abs(a[0]) - w2) < 0.01 and abs(abs(a[1]) - mm("COUPLER_L") / 2) < 0.01
                                                  and abs(abs(c[0]) - w2) < 0.01 and abs(a[0] - c[0]) < 0.01
                                                  and abs(a[1] - c[1]) < 0.01 and abs(a[2] - c[2]) > 1.0))
        if len(edges) != 4:
            raise RuntimeError(f"expected 4 upright corner edges, found {len(edges)}")
        C.fillet(edges, "CORNER_R", "Round the four upright corners (R0.8)")

    # 2 -------------------------------------------------------------- pin holes
    with group("Pin holes: Ø2.0 snug in the near wall, Ø2.2 running in the far wall"):
        s = Sketch(yz, "SK Pin holes (circles on the pin axis)")
        s.circle(s.o, "NEAR_HOLE_D")
        s.circle(s.o, "FAR_HOLE_D")
        s.done()
        holes = s
        near = has_radii("NEAR_HOLE_D")
        ring = has_radii("NEAR_HOLE_D", "FAR_HOLE_D")
        C.extrude_span(s.profiles(near), "-(COUPLER_W / 2 + CUT_RUNOUT)", "0 mm", "cut",
                       "Near-wall hole Ø2.0 (snug: the tab's side)", "x", bodies=[body])
        C.extrude_span(s.profiles(lambda pr: near(pr) or ring(pr)), "0 mm", "COUPLER_W / 2 + CUT_RUNOUT", "cut",
                       "Far-wall hole Ø2.2 (running fit)", "x", bodies=[body])

    # 3 -------------------------------------------------------------- bought part
    with group("Bought part: the steel pin Ø2 × 6 the tendon loops go round"):
        f = C.extrude_span(holes.profiles(near), "COUPLER_W / 2 - COUPLER_PIN_L", "COUPLER_W / 2", "component",
                           "Steel pin Ø2 × 6, from the hole circle", "x")
        C.name_new_part(f, "Steel pin Ø2 × 6 (tendon loops)", look=STEEL)

    C.own_count()
    C.finish(f"Study hand: {NAME} simplified (study/simple_hand/fusion/coupler.py)")
    return des


def shots():
    w, h = C.fit_size()
    for v in ("front", "right", "iso", "top", "iso_bottom"):
        C.screenshot(f"{NAME}_{v}.png", v, w, h)


def measure():
    """Interface numbers: bounding boxes, cylinders (pin holes, ring hole, pin), the body's side faces."""
    for comp_name, b in C.all_bodies():
        bb = b.boundingBox
        print(f"{comp_name or 'root'} / {b.name}: x {bb.minPoint.x * 10:.3f}..{bb.maxPoint.x * 10:.3f} "
              f"y {bb.minPoint.y * 10:.3f}..{bb.maxPoint.y * 10:.3f} z {bb.minPoint.z * 10:.3f}..{bb.maxPoint.z * 10:.3f} "
              f"vol {b.volume * 1000:.2f}")
        for cyl in C.cylinders(b):
            print("    cylinder d, axis, point:", cyl)
        for xf in C.x_faces(b):
            print("    side face x, y0, y1, z0, z1:", xf)
