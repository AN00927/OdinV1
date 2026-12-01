"""Study hand: the wrist collar (the forearm's end that the hand bolts to), simplified to about 11 features of its own.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design `wrist_collar`
in Odinv1/study_hand. Real part: cad/forearm_wrist_v1 (collar.step). Study sheet: study/simple_hand/wrist_end.md.
wrist_lid.py imports this module for the shared outside (outside_params(), outside()).

Frame = the real part's export frame, the HAND frame (D-024): origin on the wrist plane, +X toward the little
finger, +Y distal (toward the fingertips), +Z dorsal (back of the hand). The forearm runs from y = 0 toward -Y:
the bulkhead is y 0 .. -5, the service bay y -5 .. -47. Fusion is Y-up: the Front view looks at the lid (the back
of the forearm) with the hand above the top of the screen.

What it keeps exact (from params/odin_params.py): the outside (one straight loft from the wrist section to the
y -47 section, 2.5 walls), the wrist face that meets the palm frame (outline, 4 screw holes on the frame's inserts,
2 dowel holes, the plug opening, 5 tendon holes on the frame's 5 entry points), the split line z 2 (the collar
is everything below it behind the bulkhead: a U channel), the two lid-screw tabs with their insert holes on the
lid screws' axis, and the 4 tray joint screw holes. The tendon holes run straight along Y here (the real ones lean
along each tendon's line to the comb; the comb points are drawn in the bay-end sketch).
"""

import adsk.core

import _common as C
from _common import Sketch, group, has_radii, local, mm, param

NAME = "wrist_collar"
DIGITS = ("thumb", "index", "middle", "ring", "little")
BRASS = ("Brass - Satin", "Brass - Polished", "Brass")


# ------------------------------------------------------------------ parameters
def outside_params():
    """Parameters of the outside loft (shared with wrist_lid)."""
    for n in ("WRIST_OUTER_W", "WRIST_OUTER_T", "FOREARM_CORNER_FRAC", "SHELL_WALL", "WRIST_BULKHEAD_T",
              "WRIST_BAY_END", "FOREARM_SPLIT_Z"):
        param(n, unit="" if n == "FOREARM_CORNER_FRAC" else "mm")
    for i, (a, b) in enumerate((("ST1_Y", "ST1_W"), ("ST2_Y", "ST2_W"))):
        st = i + 1                                         # stations (-45, 70.1, 51.8) and (-115, 71.7, 57.4)
        param("FOREARM_STATIONS", key=(st, 0), as_name=a)
        param("FOREARM_STATIONS", key=(st, 1), as_name=b)
        param("FOREARM_STATIONS", key=(st, 2), as_name=f"ST{st}_T")
    local("WRIST_R", "FOREARM_CORNER_FRAC * WRIST_OUTER_T", "wrist outline corner radius (the forearm's rule)")
    local("BAY_END_F", "(ST1_Y - WRIST_BAY_END) / (ST1_Y - ST2_Y)",
          "the bay end (y -47) lies this fraction of the way from the -45 station to the -115 one", unit="")
    local("BAY_END_W", "ST1_W + (ST2_W - ST1_W) * BAY_END_F", "outside width at the bay end (y -47): straight "
          "between the forearm stations")
    local("BAY_END_T", "ST1_T + (ST2_T - ST1_T) * BAY_END_F", "outside thickness at the bay end (y -47)")
    local("BAY_END_R", "FOREARM_CORNER_FRAC * BAY_END_T", "bay-end outline corner radius (the forearm's rule)")
    local("FLARE", "(BAY_END_W - WRIST_OUTER_W) / -WRIST_BAY_END", "the outside widens this much per mm toward "
          "the elbow (the loft is straight)", unit="")
    local("CUT_RUNOUT", "1 mm", "cuts run 1 mm past the face they open onto, so they cut cleanly")
    local("ABOVE", "40 mm", "a height past every face of the part (for the cuts' far edges)")


def _parameters():
    outside_params()
    param("SCREW_CLEAR", key="M3")
    param("PIN_D")
    param("CLEAR_PIN_RUNNING")
    param("BULKHEAD_TENDON_HOLE_D")
    param("WRIST_SCREWS", key=(1, 0), as_name="WRIST_SCREW_X")      # (x, z) = (+-23.5, +-14.5): symmetric
    param("WRIST_SCREWS", key=(1, 1), as_name="WRIST_SCREW_Z")
    param("WRIST_DOWELS", key=(1, 0), as_name="WRIST_DOWEL_X")      # (+-10, -16)
    param("WRIST_DOWELS", key=(1, 1), as_name="WRIST_DOWEL_Z")
    for i, a in enumerate(("X", "Z", "W", "H")):
        param("WRIST_HARNESS_OPENING", key=i, as_name=f"OPENING_{a}")
    for d in DIGITS:
        param("WRIST_TENDON_XZ", key=(d, 0), as_name=f"{d.upper()}_WRIST_X")
        param("WRIST_TENDON_XZ", key=(d, 1), as_name=f"{d.upper()}_WRIST_Z")
        param("COMB_TENDON_XZ", key=(d, 0), as_name=f"{d.upper()}_COMB_X")
        param("COMB_TENDON_XZ", key=(d, 1), as_name=f"{d.upper()}_COMB_Z")
    local("DOWEL_HOLE_D", "PIN_D + CLEAR_PIN_RUNNING", "dowel hole: a locating fit on the Ø3 dowel (pressed in the frame)")
    # lid-screw tabs (forearm_wrist_v1.py lid_tabs: TAB_T, TAB_Z, FRONT_TAB_Y, LID_GAP)
    param("LID_SCREWS", key=(0, 0), as_name="LID_SCREW_Y")
    param("LID_SCREWS", key=(0, 1), as_name="LID_SCREW_Z")
    param("INSERT_HOLE", key=("M3", 0), as_name="INSERT_HOLE_D")
    local("LID_IN_X", "(WRIST_OUTER_W + FLARE * WRIST_BULKHEAD_T) / 2 - SHELL_WALL",
          "the lid's inner wall at the bay face (y -5), from the centre line")
    local("LID_GAP", "0.15 mm", "forearm_wrist_v1.py LID_GAP: the tab stops this short of the lid's wall")
    local("TAB_T", "6 mm", "forearm_wrist_v1.py TAB_T: tab thickness across the forearm")
    local("TAB_X_OUT", "LID_IN_X - LID_GAP", "tab's outer face (the real tab is 1 mm further in, under the lid's pad)")
    local("TAB_X_IN", "TAB_X_OUT - TAB_T", "tab's inner face")
    local("TAB_BACK", "17 mm", "forearm_wrist_v1.py FRONT_TAB_Y: the tabs run from the bay face back to y -17")
    local("TAB_TOP", "10.5 mm", "forearm_wrist_v1.py TAB_Z: tab top, 0.5 under the upper wrist screws' washers")
    # tray joint (the future tray's tongues carry the inserts; the collar has the holes)
    for i in range(2):
        param("COLLAR_JOINT_SCREWS", key=(i, 0), as_name=f"JOINT_{i + 1}_Y")
        param("COLLAR_JOINT_SCREWS", key=(i, 1), as_name=f"JOINT_{i + 1}_Z")
    # bought parts
    param("WRIST_SCREW", key=1, as_name="WRIST_SCREW_L")
    param("WRIST_WASHER", key=0, as_name="WRIST_WASHER_D")
    param("WRIST_WASHER", key=1, as_name="WRIST_WASHER_T")
    local("M3_D", "3 mm", "M3 thread outside diameter (the inserts' bore, the screws' shank); until measured (T0)",
          tag="DEFAULT")
    local("M3_HEAD_D", "5.5 mm", "M3 socket-head cap screw head (ISO 4762); until measured (T0)", tag="DEFAULT")
    local("M3_HEAD_H", "3 mm", "M3 socket-head cap screw head height (ISO 4762); until measured (T0)", tag="DEFAULT")
    local("INSERT_L", "5 mm", "M3 x 5 heat-set insert length; until measured (T0)", tag="DEFAULT")


# ------------------------------------------------------------------ the outside (shared with wrist_lid)
def outside(wrist_holes, comb=True):
    """Wrist-face sketch (y = 0), the bay-end plane + sketch (y = WRIST_BAY_END, with the 5 comb points), one loft
    between their outlines. wrist_holes(s) draws the holes into the wrist sketch; comb=False leaves out the comb points. Returns (wrist sketch, its outline
    profile, the loft body)."""
    rt = C.root()
    s = Sketch(rt.xZConstructionPlane, "SK Wrist face: outline" + (", holes" if wrist_holes else ""))
    s.rounded_rect(("x", "z"), 0.0, "WRIST_OUTER_W", "WRIST_OUTER_T", "WRIST_R")
    if wrist_holes:
        wrist_holes(s)
    s.done()
    wrist = s
    outline = max((s.sk.profiles.item(i) for i in range(s.sk.profiles.count)), key=lambda pr: pr.profileLoops.count)

    pl = C.plane_at("y", "WRIST_BAY_END", "Plane: bay end (y = WRIST_BAY_END)")
    yb = mm("WRIST_BAY_END")
    s = Sketch(pl, "SK Bay end: outline" + (" + the 5 comb points (where the drive takes each tendon)" if comb else ""))
    s.rounded_rect(("x", "z"), yb, "BAY_END_W", "BAY_END_T", "BAY_END_R")
    for d in (DIGITS if comb else ()):
        D = d.upper()
        p = s.point((mm(f"{D}_COMB_X"), yb, mm(f"{D}_COMB_Z")))
        s.at(p, "x", f"{D}_COMB_X")
        s.at(p, "z", f"{D}_COMB_Z")
    s.done()
    end = max((s.sk.profiles.item(i) for i in range(s.sk.profiles.count)), key=lambda pr: C.profile_area(pr))
    f = C.loft_join([outline, end], "new", "Outside: loft from the wrist outline to the bay-end outline")
    return wrist, outline, f.bodies.item(0)


def end_faces(body, ys):
    """The flat faces of body square to Y at the given y values (mm)."""
    out = []
    for i in range(body.faces.count):
        fc = body.faces.item(i)
        g = fc.geometry
        b = fc.boundingBox
        if g.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType and abs(abs(g.normal.y) - 1) < 1e-6:
            if any(C.near(b.minPoint.y * 10, y) and C.near(b.maxPoint.y * 10, y) for y in ys):
                out.append(fc)
    if len(out) != len(ys):
        raise RuntimeError(f"expected {len(ys)} end faces, found {len(out)}")
    return out


def shell(body, faces, name):
    feats = C.root().features
    col = adsk.core.ObjectCollection.create()
    for fc in faces:
        col.add(fc)
    inp = feats.shellFeatures.createInput(col, False)
    inp.insideThickness = C.VI("SHELL_WALL")
    f = feats.shellFeatures.add(inp)
    f.name = name
    return f


def extrude_through_only(profs, op, name, bodies):
    """Cut (or extrude) symmetric about the sketch plane, 2 x ABOVE long (wider than the part), touching only
    `bodies`. (A two-sided 'through all' cut from the centre plane left the collar's side walls standing.)"""
    ext = C.root().features.extrudeFeatures
    inp = ext.createInput(profs, C.OPS[op])
    inp.setSymmetricExtent(C.VI("2 * ABOVE"), True)
    inp.participantBodies = list(bodies)
    f = ext.add(inp)
    f.name = name
    return f


# ------------------------------------------------------------------ build
def _wrist_holes(s):
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = s.point((sx * mm("WRIST_SCREW_X"), 0, sz * mm("WRIST_SCREW_Z")))
            s.at(c, "x", ("" if sx > 0 else "-") + "WRIST_SCREW_X")
            s.at(c, "z", ("" if sz > 0 else "-") + "WRIST_SCREW_Z")
            s.circle(c, "SCREW_CLEAR_M3")
        c = s.point((sx * mm("WRIST_DOWEL_X"), 0, mm("WRIST_DOWEL_Z")))
        s.at(c, "x", ("" if sx > 0 else "-") + "WRIST_DOWEL_X")
        s.at(c, "z", "WRIST_DOWEL_Z")
        s.circle(c, "DOWEL_HOLE_D")
    hx, hz, hw, hh = (mm(n) for n in ("OPENING_X", "OPENING_Z", "OPENING_W", "OPENING_H"))
    pts, _ = s.rect((hx - hw / 2, 0, hz - hh / 2), (hx + hw / 2, 0, hz + hh / 2))
    s.at(pts[0], "x", "OPENING_X - OPENING_W / 2")
    s.at(pts[0], "z", "OPENING_Z - OPENING_H / 2")
    s.at(pts[2], "x", "OPENING_X + OPENING_W / 2")
    s.at(pts[2], "z", "OPENING_Z + OPENING_H / 2")
    for d in DIGITS:
        D = d.upper()
        p = s.point((mm(f"{D}_WRIST_X"), 0, mm(f"{D}_WRIST_Z")))
        s.at(p, "x", f"{D}_WRIST_X")
        s.at(p, "z", f"{D}_WRIST_Z")
        s.circle(p, "BULKHEAD_TENDON_HOLE_D")


def build():
    des = C.open_or_create(NAME)
    rt = C.root()
    _parameters()

    # 1 -------------------------------------------------------------- outside
    with group("Outside: wrist outline (with its holes) lofted to the bay-end outline"):
        wrist, outline, body = outside(_wrist_holes)
        body.name = "Collar"

    # 2 -------------------------------------------------------------- walls + bulkhead
    with group("Walls and bulkhead: shell to 2.5 walls, then the 5 mm bulkhead with its holes"):
        shell(body, end_faces(body, (0.0, mm("WRIST_BAY_END"))), "Shell: 2.5 walls, both ends open")
        body = rt.bRepBodies.itemByName("Collar")
        C.extrude_span(wrist.profiles(lambda pr: pr.profileLoops.count == outline.profileLoops.count),
                       "-WRIST_BULKHEAD_T", "0 mm", "join",
                       "Bulkhead: wrist face 5 thick, with 4 screw holes, 2 dowel holes, the plug opening and "
                       "5 tendon holes", "y", bodies=[body])
        body = rt.bRepBodies.itemByName("Collar")

    # 3 -------------------------------------------------------------- the bay: a U channel
    with group("Service bay: cut away everything above the split line behind the bulkhead (U channel)"):
        s = Sketch(rt.yZConstructionPlane, "SK Side view: split line, lid-screw insert hole, tray joint screw holes")
        bh, zs, yb, run, ab = (mm(n) for n in ("WRIST_BULKHEAD_T", "FOREARM_SPLIT_Z", "WRIST_BAY_END", "CUT_RUNOUT",
                                               "ABOVE"))
        pts, _ = s.rect((0, -bh, zs), (0, yb - run, ab))
        s.at(pts[0], "y", "-WRIST_BULKHEAD_T")
        s.at(pts[0], "z", "FOREARM_SPLIT_Z")
        s.at(pts[2], "y", "WRIST_BAY_END - CUT_RUNOUT")
        s.at(pts[2], "z", "ABOVE")
        c = s.point((0, mm("LID_SCREW_Y"), mm("LID_SCREW_Z")))
        s.at(c, "y", "LID_SCREW_Y")
        s.at(c, "z", "LID_SCREW_Z")
        s.circle(c, "INSERT_HOLE_D")
        for i in (1, 2):
            c = s.point((0, mm(f"JOINT_{i}_Y"), mm(f"JOINT_{i}_Z")))
            s.at(c, "y", f"JOINT_{i}_Y")
            s.at(c, "z", f"JOINT_{i}_Z")
            s.circle(c, "SCREW_CLEAR_M3")
        s.done()
        side = s
        extrude_through_only(side.profiles(lambda pr: C.profile_centroid(pr)[2] > zs), "cut",
                             "Split: the lid's half removed (z above FOREARM_SPLIT_Z, behind the bulkhead)", [body])
        body = rt.bRepBodies.itemByName("Collar")

    # 4 -------------------------------------------------------------- lid-screw tabs + side holes
    with group("Lid-screw tabs and side holes: 2 tabs on the bay face, their insert holes, 4 tray joint holes"):
        s = Sketch(rt.xYConstructionPlane, "SK Top view: the 2 lid-screw tabs")
        first = None
        for sx in (-1, 1):
            xa, xb = (sx * mm("TAB_X_IN"), sx * mm("TAB_X_OUT"))
            pts, _ = s.rect((xa, -bh, 0), (xb, -mm("TAB_BACK"), 0))
            sg = "" if sx > 0 else "-"
            s.at(pts[0], "x", f"{sg}TAB_X_IN")
            s.at(pts[2], "x", f"{sg}TAB_X_OUT")
            if first is None:
                s.at(pts[0], "y", "-WRIST_BULKHEAD_T")
                s.at(pts[2], "y", "-TAB_BACK")
                first = pts
            else:           # same rows as the first tab (a second y dimension over-constrains)
                s.align(first[0], pts[0], "x")
                s.align(first[2], pts[2], "x")
        s.done()
        C.extrude_span(s.profiles(), "FOREARM_SPLIT_Z", "TAB_TOP", "join",
                       "Lid-screw tabs (grow from the bay face; each takes a lid screw's insert)", "z", bodies=[body])
        body = rt.bRepBodies.itemByName("Collar")
        hole = has_radii("INSERT_HOLE_D")
        joint = has_radii("SCREW_CLEAR_M3")
        extrude_through_only(side.profiles(lambda pr: pr.profileLoops.count == 1 and (hole(pr) or joint(pr))), "cut",
                             "Side holes along X: 2 insert holes through the tabs, 4 tray joint screw holes "
                             "through the side walls", [body])

    # 5 -------------------------------------------------------------- bought parts
    with group("Bought parts: 4 wrist screws M3 × 10 with washers (from the bay into the hand's inserts)"):
        comp = C.component("Wrist screw M3 × 10 socket-head + washer (×4)")
        s = Sketch(comp.xZConstructionPlane, "SK Wrist screws: shank, head, washer", comp)
        col, row = {}, {}   # in a component sketch a 2nd dimension to the same x or z over-constrains: align instead
        for sx in (-1, 1):
            for sz in (-1, 1):
                c = s.point((sx * mm("WRIST_SCREW_X"), 0, sz * mm("WRIST_SCREW_Z")))
                if sx in col:
                    s.align(col[sx], c, "z")
                else:
                    s.at(c, "x", ("" if sx > 0 else "-") + "WRIST_SCREW_X")
                    col[sx] = c
                if sz in row:
                    s.align(row[sz], c, "x")
                else:
                    s.at(c, "z", ("" if sz > 0 else "-") + "WRIST_SCREW_Z")
                    row[sz] = c
                for dexp in ("M3_D", "M3_HEAD_D", "WRIST_WASHER_D"):
                    s.circle(c, dexp)
        s.done()
        disc, ring1, ring2 = has_radii("M3_D"), has_radii("M3_D", "M3_HEAD_D"), has_radii("M3_HEAD_D", "WRIST_WASHER_D")
        f = C.extrude_span(s.profiles(lambda pr: ring1(pr) or ring2(pr)), "-(WRIST_BULKHEAD_T + WRIST_WASHER_T)",
                           "-WRIST_BULKHEAD_T", "new", "Washers (on the bay face)", "y", comp=comp)
        washers = [f.bodies.item(i) for i in range(f.bodies.count)]
        for i, b in enumerate(washers):
            b.name = f"Washer M3 7 × 0.5 ({i + 1})"
            C.appearance(b)
        f = C.extrude_span(s.profiles(lambda pr: disc(pr) or ring1(pr)),
                           "-(WRIST_BULKHEAD_T + WRIST_WASHER_T + M3_HEAD_H)", "-(WRIST_BULKHEAD_T + WRIST_WASHER_T)",
                           "new", "Heads (on the washers)", "y", comp=comp)
        heads = [f.bodies.item(i) for i in range(f.bodies.count)]
        C.extrude_span(s.profiles(disc), "-(WRIST_BULKHEAD_T + WRIST_WASHER_T)",
                       "WRIST_SCREW_L - WRIST_BULKHEAD_T - WRIST_WASHER_T", "join",
                       "Shanks (through the bulkhead into the hand's inserts)", "y", comp=comp, bodies=heads)
        k = 0
        for i in range(comp.bRepBodies.count):
            b = comp.bRepBodies.item(i)
            if not b.name.startswith("Washer"):
                k += 1
                b.name = f"Wrist screw M3 × 10 ({k})"
                C.appearance(b)
    with group("Bought parts: 2 heat-set inserts M3 × 5 in the lid-screw tabs"):
        comp = C.component("Heat-set insert M3 × 5 (×2, lid-screw tabs)")
        s = Sketch(comp.yZConstructionPlane, "SK Insert ring", comp)
        c = s.point((0, mm("LID_SCREW_Y"), mm("LID_SCREW_Z")))
        s.at(c, "y", "LID_SCREW_Y")
        s.at(c, "z", "LID_SCREW_Z")
        s.circle(c, "M3_D")
        s.circle(c, "INSERT_HOLE_D")
        s.done()
        ring = has_radii("M3_D", "INSERT_HOLE_D")
        for lo, hi, side_name in (("TAB_X_OUT - INSERT_L", "TAB_X_OUT", "little-finger side"),
                                  ("-TAB_X_OUT", "-TAB_X_OUT + INSERT_L", "thumb side")):
            f = C.extrude_span(s.profiles(ring), lo, hi, "new", f"Insert ({side_name}), flush with the tab's outer face",
                               "x", comp=comp)
            f.bodies.item(0).name = f"Insert M3 × 5 (lid tab, {side_name})"
            C.appearance(f.bodies.item(0), BRASS)

    C.own_count()
    C.finish(f"Study hand: {NAME} built from study/simple_hand/fusion/wrist_collar.py")
    return des


def shots():
    # Fusion is Y-up: Top looks along -Y (at the wrist face), Bottom along +Y (into the bay), Front from +Z (the
    # dorsal side, where the lid goes)
    for v, nm in (("iso", "iso"), ("iso_bottom", "iso_bottom"), ("top", "wrist_face"), ("bottom", "bay_side"),
                  ("front", "dorsal"), ("left", "thumb_side")):
        C.screenshot(f"{NAME}_{nm}.png", v)


def measure():
    """Collar numbers for the interface check: bbox, circles on the wrist face and the bay face, the flat faces."""
    body = C.root().bRepBodies.itemByName("Collar")
    bb = body.boundingBox
    print(f"collar bbox x {bb.minPoint.x * 10:.3f}..{bb.maxPoint.x * 10:.3f} y {bb.minPoint.y * 10:.3f}.."
          f"{bb.maxPoint.y * 10:.3f} z {bb.minPoint.z * 10:.3f}..{bb.maxPoint.z * 10:.3f} vol {body.volume * 1000:.1f}")
    for cyl in C.cylinders(body):
        print("  cylinder d, axis, point:", cyl)
