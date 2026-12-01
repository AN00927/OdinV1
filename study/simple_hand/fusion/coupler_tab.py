"""Study hand: the coupler's pull tab (a small flat printed plate with a ring hole and a pin bore), simplified.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design `coupler_tab` in
Odinv1/study_hand. Real part: cad/coupler_v2 (coupler_v2.py: make_tab; STEP tab.step). Study sheet:
study/simple_hand/coupler.md (it covers both the coupler and its tab).

Frame = the COUPLER's frame (cad/coupler_v2), so the tab sits at home next to its coupler with no move: the pin axis
is the X axis through the origin, the tendon line is the Y axis (+Y = the hand side), +Z = the side the slot opens
toward. The tab is on the -X side, its inner face on the body's side face (x = -2), the ring toward the hand (+Y).
Each digit's tab sits differently (which side of the coupler, which way the ring points): the assembly turns this one
design about the pin axis and the tendon line (coupler_check.tab_matrix(digit)); index has no tab at all.

Two sketches make it: the plate outline with the ring hole (XY plane), and the bore circle (YZ plane).
"""

import _common as C
from _common import Sketch, group, has_radii, local, mm, param, param_in

NAME = "coupler_tab"
TAB_LOOK = ("Plastic - Matte (Red)", "Plastic - Glossy (Red)")


def _parameters():
    for n in ("COUPLER_W", "PIN_SMALL_D", "CLEAR_PIN_PRESS"):
        param(n)
    # COUPLER_PULL (params/odin_params.py): the tab's sizes, each tagged on its own line inside the dict
    param_in("COUPLER_PULL", ("pin", 1), "COUPLER_PIN_L", "PROVISIONAL",
             "steel dowel O2 x 6 (stock length): 4.0 through the body + 2.0 in the tab")
    param_in("COUPLER_PULL", "tab_t", "TAB_T", "PROVISIONAL",
             "tab thickness, centred on the pin axis (within the body's height)")
    param_in("COUPLER_PULL", "tab_hole_d", "TAB_RING_D", "PROVISIONAL",
             "ring hole for a fingernail, pen tip or bent paper clip")
    param_in("COUPLER_PULL", "tab_rim", "TAB_RIM", "PROVISIONAL", "ring rim round the ring hole")
    param_in("COUPLER_PULL", "tab_grip", "TAB_GRIP", "PROVISIONAL",
             "pin length inside the tab's boss (the bore depth); the boss face is the pin's home stop")
    param_in("COUPLER_PULL", "tab_front", "TAB_FRONT", "PROVISIONAL",
             "tab's hand-side edge, 0.5 behind the stack front (y 7.5), so 1.0 from the bay face at the open stop")
    param_in("COUPLER_PULL", ("tab_ring_xy", 0), "TAB_RING_X", "DERIVED",
             "ring hole centre, x: 0.8 wall to the bore, clear of the body")
    param_in("COUPLER_PULL", ("tab_ring_xy", 1), "TAB_RING_Y", "DERIVED", "ring hole centre, y")
    local("TAB_BORE_WALL", "0.8 mm", "coupler_v2.py TAB_BORE_WALL: tab wall round the pin bore")
    local("TAB_BORE_D", "PIN_SMALL_D + CLEAR_PIN_PRESS", "tab bore: drill O2.0, the pin is pressed in and glued",
          tag="DEFAULT")
    local("TAB_OUT_X", "TAB_RING_X - (TAB_RING_D / 2 + TAB_RIM)", "the tab's outer edge: the ring's outside")
    local("TAB_BOSS_HALF", "TAB_BORE_D / 2 + TAB_BORE_WALL", "half the tab's width round the pin (bore + its wall)")


def build():
    des = C.open_or_create(NAME)
    rt = C.root()
    xy, yz = rt.xYConstructionPlane, rt.yZConstructionPlane
    _parameters()
    w2 = mm("COUPLER_W") / 2
    if abs(mm("COUPLER_PIN_L") - mm("COUPLER_W") - mm("TAB_GRIP")) > 1e-6:
        raise RuntimeError("pin length != body width + the pin's length inside the tab")

    # 1 -------------------------------------------------------------- the plate
    with group("Tab plate: a flat rectangle with the Ø4.5 ring hole, 3.6 thick, on the coupler's near side"):
        s = Sketch(xy, "SK Tab: plate outline and ring hole")
        pts, _ = s.rect((mm("TAB_OUT_X"), -mm("TAB_BOSS_HALF"), 0), (-w2, mm("TAB_FRONT"), 0))
        s.at(pts[0], "x", "TAB_OUT_X")
        s.at(pts[0], "y", "-TAB_BOSS_HALF")
        s.at(pts[2], "x", "-COUPLER_W / 2")
        s.at(pts[2], "y", "TAB_FRONT")
        c = s.point((mm("TAB_RING_X"), mm("TAB_RING_Y"), 0))
        s.at(c, "x", "TAB_RING_X")
        s.at(c, "y", "TAB_RING_Y")
        s.circle(c, "TAB_RING_D")
        s.done()
        f = C.extrude_sym(s.profiles(lambda pr: pr.profileLoops.count == 2), "TAB_T", "new",
                          "Tab plate (rectangle with the ring hole, 3.6 thick)")
        tab = f.bodies.item(0)
        tab.name = "Pull tab (printed, glued on the pin)"
        C.appearance(tab, TAB_LOOK)

    # 2 -------------------------------------------------------------- the pin bore
    with group("Pin bore: Ø2.0, 2.0 deep into the tab's inner face, where the pin's end is glued in"):
        s = Sketch(yz, "SK Pin bore (circle on the pin axis)")
        s.circle(s.o, "TAB_BORE_D")
        s.done()
        C.extrude_span(s.profiles(has_radii("TAB_BORE_D")), "-COUPLER_W / 2 - TAB_GRIP", "-COUPLER_W / 2", "cut",
                       "Pin bore in the tab (Ø2.0, 2.0 deep: the pin bottoms in it)", "x", bodies=[tab])

    C.own_count()
    C.finish(f"Study hand: {NAME} simplified (study/simple_hand/fusion/coupler_tab.py)")
    return des


def shots():
    w, h = C.fit_size()
    for v in ("front", "right", "iso", "top", "iso_bottom"):
        C.screenshot(f"{NAME}_{v}.png", v, w, h)


def measure():
    """Interface numbers: bounding box, cylinders (ring hole, bore), side faces."""
    for comp_name, b in C.all_bodies():
        bb = b.boundingBox
        print(f"{comp_name or 'root'} / {b.name}: x {bb.minPoint.x * 10:.3f}..{bb.maxPoint.x * 10:.3f} "
              f"y {bb.minPoint.y * 10:.3f}..{bb.maxPoint.y * 10:.3f} z {bb.minPoint.z * 10:.3f}..{bb.maxPoint.z * 10:.3f} "
              f"vol {b.volume * 1000:.2f}")
        for cyl in C.cylinders(b):
            print("    cylinder d, axis, point:", cyl)
        for xf in C.x_faces(b):
            print("    side face x, y0, y1, z0, z1:", xf)
