"""Study hand: the wrist lid (the service bay's top half-shell), simplified to about 10 features of its own.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md; import and reload wrist_collar
before this module: the outside is shared). Builds the design `wrist_lid` in Odinv1/study_hand. Real part:
cad/forearm_wrist_v1 (lid.step). Study sheet: study/simple_hand/wrist_end.md.

Frame = the hand frame (D-024), like the real lid.step: +X toward the little finger, +Y toward the fingertips,
+Z the back of the hand. The lid is the same outside loft as the collar, shelled to 2.5 walls, kept only behind the
bulkhead (y -5 .. -47) and above the split line (z 2). Two M3 screws along X hold it to the collar's tabs; the
mode switch and its light are two plain holes in the roof.
"""

import _common as C
import wrist_collar as WC
from _common import Sketch, group, has_radii, local, mm, param

NAME = "wrist_lid"


def _parameters():
    WC.outside_params()
    param("SCREW_CLEAR", key="M3")
    param("CSK_HEAD_D", key="M3")
    param("LID_SCREWS", key=(0, 0), as_name="LID_SCREW_Y")
    param("LID_SCREWS", key=(0, 1), as_name="LID_SCREW_Z")
    param("LID_SCREW", key=1, as_name="LID_SCREW_L")
    param("MODE_SWITCH_XY", key=0, as_name="SWITCH_X")
    param("MODE_SWITCH_XY", key=1, as_name="SWITCH_Y")
    param("MODE_LED_XY", key=0, as_name="LED_X")
    param("MODE_LED_XY", key=1, as_name="LED_Y")
    param("MODE_SWITCH", key="cap_d", as_name="SWITCH_CAP_D")
    local("SWITCH_HOLE_D", "SWITCH_CAP_D + 0.5 mm", "forearm_wrist_v1.py SW_HOLE: the switch's button + 0.25 a side")
    local("LED_HOLE_D", "3.1 mm", "forearm_wrist_v1.py LED_HOLE: 3 mm LED + 0.1; until measured (T0)", tag="DEFAULT")
    local("M3_D", "3 mm", "M3 thread outside diameter (the screws' shank); until measured (T0)", tag="DEFAULT")
    local("M3_HEAD_H", "1.7 mm", "M3 button head height (ISO 7380, about); until measured (T0)", tag="DEFAULT")
    local("SEAT_X", "(WRIST_OUTER_W + FLARE * (CSK_HEAD_D_M3 / 2 - LID_SCREW_Y)) / 2",
          "lid screw head seat: the lid's outside at the head's rear edge (the outside flares toward -Y, so the head "
          "touches there and clears the rest)")


def build():
    des = C.open_or_create(NAME)
    rt = C.root()
    _parameters()

    # 1 -------------------------------------------------------------- outside (the collar's)
    with group("Outside: the collar's loft, wrist outline to bay-end outline"):
        _, _, body = WC.outside(None, comb=False)
        body.name = "Lid"

    # 2 -------------------------------------------------------------- half shell
    with group("Half-shell: shell to 2.5 walls, keep only the bay's top half (behind the bulkhead, above the split)"):
        WC.shell(body, WC.end_faces(body, (0.0, mm("WRIST_BAY_END"))), "Shell: 2.5 walls, both ends open")
        body = rt.bRepBodies.itemByName("Lid")
        s = Sketch(rt.yZConstructionPlane, "SK Side view: the part that is not lid (L shape), lid screw hole")
        bh, zs, yb, run, ab = (mm(n) for n in ("WRIST_BULKHEAD_T", "FOREARM_SPLIT_Z", "WRIST_BAY_END", "CUT_RUNOUT",
                                               "ABOVE"))
        pts, _ = s.polyline([(0, run, ab), (0, -bh, ab), (0, -bh, zs), (0, yb - run, zs), (0, yb - run, -ab),
                             (0, run, -ab)])
        s.at(pts[0], "y", "CUT_RUNOUT")
        s.at(pts[0], "z", "ABOVE")
        s.at(pts[1], "y", "-WRIST_BULKHEAD_T")
        s.at(pts[2], "z", "FOREARM_SPLIT_Z")
        s.at(pts[3], "y", "WRIST_BAY_END - CUT_RUNOUT")
        s.at(pts[4], "z", "-ABOVE")
        c = s.point((0, mm("LID_SCREW_Y"), mm("LID_SCREW_Z")))
        s.at(c, "y", "LID_SCREW_Y")
        s.at(c, "z", "LID_SCREW_Z")
        s.circle(c, "SCREW_CLEAR_M3")
        s.done()
        side = s
        hole = has_radii("SCREW_CLEAR_M3")
        WC.extrude_through_only(side.profiles(lambda pr: not hole(pr)), "cut",
                                "Cut away the bulkhead's length and everything under the split line", [body])
        body = rt.bRepBodies.itemByName("Lid")

    # 3 -------------------------------------------------------------- holes
    with group("Holes: 2 lid screws along X, the mode switch and its light in the roof"):
        WC.extrude_through_only(side.profiles(hole), "cut", "Lid screw holes (both side walls, on the collar tabs' "
                                "insert axis)", [body])
        s = Sketch(rt.xYConstructionPlane, "SK Top view: mode switch and LED")
        first = None
        for nm, dexp in (("SWITCH", "SWITCH_HOLE_D"), ("LED", "LED_HOLE_D")):
            p = s.point((mm(f"{nm}_X"), mm(f"{nm}_Y"), 0))
            s.at(p, "x", f"{nm}_X")
            if first is not None and abs(mm(f"{nm}_Y") - mm("SWITCH_Y")) < 1e-6:
                s.align(first, p, "x")      # same y as the switch: a second y dimension over-constrains
            else:
                s.at(p, "y", f"{nm}_Y")
            first = first or p
            s.circle(p, dexp)
        s.done()
        C.extrude_span(s.profiles(), "FOREARM_SPLIT_Z", "ABOVE", "cut", "Mode switch and LED holes (plain, through "
                       "the roof)", "z", bodies=[body])

    # 4 -------------------------------------------------------------- bought parts
    with group("Bought parts: 2 lid screws M3 × 8 (through the lid into the collar's tab inserts)"):
        comp = C.component("Lid screw M3 × 8 (×2)")
        s = Sketch(comp.yZConstructionPlane, "SK Lid screws: shank and head", comp)
        c = s.point((0, mm("LID_SCREW_Y"), mm("LID_SCREW_Z")))
        s.at(c, "y", "LID_SCREW_Y")
        s.at(c, "z", "LID_SCREW_Z")
        s.circle(c, "M3_D")
        s.circle(c, "CSK_HEAD_D_M3")
        s.done()
        disc = has_radii("M3_D")
        for sg, side_name in (("", "little-finger side"), ("-", "thumb side")):
            lo, hi = (("SEAT_X", "SEAT_X + M3_HEAD_H") if sg == "" else ("-(SEAT_X + M3_HEAD_H)", "-SEAT_X"))
            f = C.extrude_span(s.profiles(), lo, hi, "new", f"Head ({side_name}), on the lid's outside", "x", comp=comp)
            head = f.bodies.item(0)
            lo, hi = (("SEAT_X - LID_SCREW_L", "SEAT_X") if sg == "" else ("-SEAT_X", "-SEAT_X + LID_SCREW_L"))
            C.extrude_span(s.profiles(disc), lo, hi, "join", f"Shank ({side_name}), into the tab's insert", "x",
                           comp=comp, bodies=[head])
        for i in range(comp.bRepBodies.count):
            b = comp.bRepBodies.item(i)
            b.name = f"Lid screw M3 × 8 ({'little-finger side' if b.boundingBox.maxPoint.x > 0 else 'thumb side'})"
            C.appearance(b)

    C.own_count()
    C.finish(f"Study hand: {NAME} built from study/simple_hand/fusion/wrist_lid.py")
    return des


def shots():
    for v, nm in (("iso", "iso"), ("iso_bottom", "iso_bottom"), ("front", "dorsal"), ("left", "thumb_side")):
        C.screenshot(f"{NAME}_{nm}.png", v)


def measure():
    body = C.root().bRepBodies.itemByName("Lid")
    bb = body.boundingBox
    print(f"lid bbox x {bb.minPoint.x * 10:.3f}..{bb.maxPoint.x * 10:.3f} y {bb.minPoint.y * 10:.3f}.."
          f"{bb.maxPoint.y * 10:.3f} z {bb.minPoint.z * 10:.3f}..{bb.maxPoint.z * 10:.3f} vol {body.volume * 1000:.1f}")
    for cyl in C.cylinders(body):
        print("  cylinder d, axis, point:", cyl)
