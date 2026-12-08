"""Mirror of the REAL battery cradle (cad/battery_cradle_v1) in Fusion: design `cradle`.

build123d (cad/battery_cradle_v1/battery_cradle_v1.py + params/) stays the source of truth; this rebuilds the same printed
PETG cradle in Fusion with a readable timeline (Odinv1 / real_history / battery_cradle_v1 / cradle, a new version each run).
- cradle = build_full() (what main() exports as export/cradle.step): build_cradle(with_marks=True), i.e. the block with every
  cut and the raised polarity marks, then the engraved + / - on the two end faces. Hand frame (D-024): +X toward the little
  finger, +Y toward the fingertips, +Z dorsal; the front face is at y = CRADLE_Y[0], the rear face 78 mm behind it.
The two 18650 cells and the four plate contacts (cells.step, contacts.step) are bought parts: left out.

Every step of the build123d functions is one Fusion feature, in the same order and named in plain words ending in the
build123d key in brackets (outer, tabs, bore_cell*, ribbon_cell*, slot_*, slit_*, window_*, groove_*, ntc_*, tab_hole_*, the
marks and the engraved faces). The two cells' twin cuts share one sketch and one feature where the source cuts them with the
same span. Sizes are measured from the front face as in the source (s = distance behind it; y = CRADLE_Y_FRONT - s).

Numbers: params/ values keep their names and tags; constants of battery_cradle_v1.py (and the one teardrop cap it takes from
coupler_v1.py) are READ from it ([CAD]); computed values are Fusion expressions checked against the source's value; the few
inline numbers of the build functions are [CAD] parameters naming where they come from. The run stops if any function or
assignment this mirror follows changes (SOURCE_HASHES).

One thing the source does that looks unintended, and the mirror reproduces because the STEP has it: arrow() builds its head
as a face extruded along the face's own normal, and the normal flips with the winding. On cell 2's outer wall (head toward the
front) the head is raised 0.4 mm; on cell 1's (head toward the rear) it is extruded DOWN into the wall, so that arrow is only
a bar. The mirror has the raised head on cell 2's arrow and none on cell 1's.

Run inside Fusion with the loader in study/real_history/README.md: mirror_all.run(["battery_cradle_v1"]).
"""

import _common as C
import _mirror as M
import adsk.core
import adsk.fusion
from _common import Sketch, group, mm, param
from _mirror import cad, check_same, place_points, polygon

FOLDER = "battery_cradle_v1"
DESIGNS = ("cradle",)
CB_FILE = M.cad_path("battery_cradle_v1", "battery_cradle_v1.py")
CV1_FILE = M.cad_path("coupler_v1", "coupler_v1.py")
CB = "battery_cradle_v1.py"
CV1 = "coupler_v1.py"
TRACE = False                       # scratch(trace=True): print Fusion's volume after every feature

# Short hashes of the code of every function / assignment this mirror follows (_mirror.source_hash: comments and spacing
# don't count, any other change does). If one changes the run stops: check the mirror against the new code, then store
# the new hash the message prints.
SOURCE_HASHES = {
    "build_cradle": "da6c112dd116", "cutters": "760482b56e0c", "tabs": "c26eada82f13", "marks": "6299658ed238",
    "arrow": "cdd23b4f7d87", "plus_mark": "dc3b8fc572b5", "minus_mark": "5623c5d599de",
    "engraved_faces": "3ef1780a3a32", "build_full": "cc5583cf4f37", "sbox": "1537305a4efa", "scyl": "8f011695440e",
    "prism_x": "ac9ac827953d", "prism_y": "68fc2196beeb", "at_end": "c68e432a4c12", "window": "84ee16fed79e",
    "yy": "51f241dec3c1",
    # the local design choices and the aliases of params/ values
    "SLOT_T": "1b71a592251d", "SLOT_W": "d17d692143c3", "SLIT_T": "d9d9f5d97b47", "SLIT_W": "3107acf1306d",
    "WIN_R": "a36213e4e640", "WALL_UP": "63248b7423eb", "END_UP": "e93b86f41074", "GROOVE_D": "5c4de719c644",
    "GROOVE_THIN_D": "8c517d3e9277", "TAB_T": "c66b5353e510", "TAB_HOLE": "868a65c1c109", "TAB_X_OUT": "888dc08e056d",
    "NTC_X": "3f7fb54fa3c7", "NTC_POCKET_S": "f128143e0aa8", "NTC_HOLE_S": "897b1f1bde06", "Z_WALL": "ef9417fb0684",
    "Z_TOP": "b91ddaa6f810", "EF": "28c1d369f327", "Y0": "807eb5062237", "L": "202d545fdfb6", "ZC": "33ce70587193",
    "Z0": "a06dec67b3f6", "WALL": "5987b63f1e3b", "PITCH": "111d224e581a", "BORE_R": "7c271e3820b6",
    "XC": "966a0d8f9a89", "RIB": "8c6d5b311c4a", "X_OUT": "de6d788d59ab", "PL": "a6040dbaa4a6", "EW": "925632dd776b",
}
CV1_HASHES = {"td_edges": "3e382f901e15", "td_rod": "eaff11675141", "TD_CAP": "3f54997eabc6"}   # coupler_v1.py


def sources():
    """Read the build123d scripts' constants and stop if the code this mirror follows changed."""
    M.load([(CB, CB_FILE, {}, False), (CV1, CV1_FILE, {}, False)])
    want = {(CB_FILE, n): h for n, h in SOURCE_HASHES.items()}
    want.update({(CV1_FILE, n): h for n, h in CV1_HASHES.items()})
    M.check_sources(want)


# ------------------------------------------------------------------ parameters
def _inline(name, value, why, unit="mm"):
    """A number written inline in a build function of battery_cradle_v1.py: a [CAD] parameter naming where it is from."""
    return C.local(name, f"{float(value)!r} {unit}" if unit else repr(float(value)), why, unit=unit, tag="CAD")


def _parameters():
    for n in ("CRADLE_LEN", "CRADLE_AXIS_Z", "CRADLE_BOTTOM_Z", "MIN_WALL", "CELL_PITCH", "CELL_BORE_D",
              "CRADLE_END_WALL"):
        param(n)
    param("CRADLE_Y", key=0, as_name="CRADLE_Y_FRONT")
    param("CELL_RIBBON_GROOVE", key=0, as_name="RIBBON_GROOVE_W")
    param("CELL_RIBBON_GROOVE", key=1, as_name="RIBBON_GROOVE_D")
    for k in ("w", "h", "t", "tab_w"):
        param("CONTACT_PLATE", key=k)
    param("SCREW_CLEAR", key="M3")
    for j, (xn, yn) in enumerate((("TAB1_X", "TAB1_Y"), ("TAB2_X", "TAB2_Y")), start=0):
        param("CRADLE_SCREWS", key=(j, 0), as_name=xn)
        param("CRADLE_SCREWS", key=(j, 1), as_name=yn)
    for fname, src in (("CRADLE_Y_FRONT", "Y0"), ("CRADLE_LEN", "L"), ("CRADLE_AXIS_Z", "ZC"),
                       ("CRADLE_BOTTOM_Z", "Z0"), ("MIN_WALL", "WALL"), ("CELL_PITCH", "PITCH"),
                       ("CRADLE_END_WALL", "EW")):
        check_same(fname, (CB, src))
    # the local design choices of battery_cradle_v1.py (plain numbers, or formulas checked against the source's value)
    cad("SLOT_T", (CB, "SLOT_T"), "plate slot thickness: plate + 0.2", "CONTACT_PLATE_t + 0.2 mm")
    cad("SLOT_W", (CB, "SLOT_W"), "plate slot width: plate + 0.4", "CONTACT_PLATE_w + 0.4 mm")
    cad("SLIT_T", (CB, "SLIT_T"), "wire slit thickness: the 0.4 tab and a wire of up to about O1.4 behind it")
    cad("SLIT_W", (CB, "SLIT_W"), "wire slit width: tab width + 0.9", "CONTACT_PLATE_tab_w + 0.9 mm")
    cad("WIN_R", (CB, "WIN_R"), "window radius (spring / button / nipple pass through the lip), diameter 10.6")
    cad("WALL_UP", (CB, "WALL_UP"), "the outer long walls rise this far above the cell axis")
    cad("END_UP", (CB, "END_UP"), "the rib and end walls rise this far above the axis (contacts are 7 up: recessed 1.5)")
    cad("GROOVE_D", (CB, "GROOVE_D"), "underside wire grooves, depth")
    cad("GROOVE_THIN_D", (CB, "GROOVE_THIN_D"), "the middle-tap and thermistor grooves carry thin signal wires")
    cad("TAB_T", (CB, "TAB_T"), "mounting tab thickness")
    cad("TAB_HOLE", (CB, "TAB_HOLE"), "M3 clearance hole in the mounting tabs", "SCREW_CLEAR_M3")
    cad("TAB_X_OUT", (CB, "TAB_X_OUT"), "tab hole centre to the tab's outer edge (hole r 1.7 + 1.6 wall)")
    cad("NTC_X", (CB, "NTC_X"), "thermistor pocket / lead hole / lead groove, x (cell 2 side, between the rib and the "
        "ribbon groove)")
    cad("NTC_POCKET_S0", (CB, "NTC_POCKET_S", 0), "thermistor pocket, from this far behind the front face")
    cad("NTC_POCKET_S1", (CB, "NTC_POCKET_S", 1), "thermistor pocket, to this far behind the front face")
    cad("NTC_HOLE_S0", (CB, "NTC_HOLE_S", 0), "lead hole, from this far behind the front face")
    cad("NTC_HOLE_S1", (CB, "NTC_HOLE_S", 1), "lead hole, to this far behind the front face (its rear wall is the pocket's)")
    cad("EF", (CB, "EF"), "elephant-foot chamfer on the bottom edges")
    # derived values the functions compute
    cad("BORE_R", (CB, "BORE_R"), "trough radius", "CELL_BORE_D / 2")
    cad("RIB", (CB, "RIB"), "rib between the two cells", "CELL_PITCH - CELL_BORE_D")
    cad("X_OUT", (CB, "X_OUT"), "outer half-width", "CELL_PITCH / 2 + BORE_R + MIN_WALL")
    cad("Z_WALL", (CB, "Z_WALL"), "top of the outer long walls", "CRADLE_AXIS_Z + WALL_UP")
    cad("Z_TOP", (CB, "Z_TOP"), "top of the end walls and the rib", "CRADLE_AXIS_Z + END_UP")
    cad("CELL_X", (CB, "XC", 1), "cell 2's axis (cell 1 is at minus this): XC = (-PITCH / 2, PITCH / 2)", "CELL_PITCH / 2")
    M.check_value("cell 1 x", -mm("CELL_X"), (CB, "XC", 0))
    C.local("WIN_D", "2 * WIN_R", "window diameter (battery_cradle_v1.py window() passes the radius WIN_R to td_rod)", tag="CAD")
    # inline numbers of the build functions (the hashes above stop the run if any of them changes)
    _inline("OVER", 1.0, "cutters run this far past the faces they cut (battery_cradle_v1.py: Z_TOP + 1, X_OUT + 1, Z0 - 1, "
            "L + 1, Cylinder height + 2)")
    _inline("TAB_IN", 0.5, "tabs(): the tab's inner edge is this far inside the long wall (X_OUT - 0.5)")
    _inline("TAB_HALF_L", 5.0, "tabs(): the tab is 10 long (s_c - 5 .. s_c + 5)")
    _inline("WIN_S0", 3.5, "window(): the window starts 3.5 behind the end face (at_end(end, 3.5, EW + 0.1))")
    _inline("WIN_RUN", 0.1, "window(): it runs 0.1 past the lip's back (EW + 0.1)")
    _inline("SLOT_DROP", 0.2, "cutters(): the plate slot's floor and the slit's roof start 0.2 below the plate's bottom "
            "(ZC - PL h / 2 - 0.2)")
    _inline("RIBBON_UP", 0.5, "cutters(): the ribbon groove reaches 0.5 above the trough's lowest point")
    _inline("TAP_GROOVE_HALF", 1.2, "cutters(): the middle-tap groove is 2.4 wide with a 45 deg roof 1.2 high")
    _inline("REAR_GROOVE_HALF", 1.3, "cutters(): the B+ / B- rear grooves are 2.6 wide (x -/+ 1.3)")
    _inline("NTC_POCKET_HALF", 1.6, "cutters(): the thermistor pocket is 3.2 wide")
    _inline("NTC_HOLE_HALF", 1.2, "cutters(): the thermistor lead hole is 2.4 wide")
    _inline("NTC_FLOOR_DROP", 9.7, "cutters(): the pocket's floor is 9.7 below the cell axis (the lead hole's top)")
    _inline("NTC_TOP_DROP", 5.0, "cutters(): the pocket's top is 5.0 below the cell axis (inside the trough)")
    _inline("NTC_GROOVE_HALF", 1.2, "cutters(): the thermistor lead groove is 2.4 wide with a 45 deg roof")
    _inline("NTC_PEAK_EXTRA", 0.6, "cutters(): the lead groove's roof peak is GROOVE_THIN_D + 0.6 above the underside")
    _inline("MARK_SIZE", 2.6, "plus_mark() / minus_mark(): the mark is 2.6 across")
    _inline("MARK_BAR", 0.8, "plus_mark() / minus_mark(): its bars are 0.8 wide")
    _inline("MARK_H", 0.4, "plus_mark() / minus_mark(): raised 0.4")
    _inline("MARK_RUN", 0.01, "plus_mark() / minus_mark(): the bars start 0.01 inside the wall (z - 0.01)")
    _inline("MARK_S", 1.5, "marks(): the end marks' centre, 1.5 from the end face")
    _inline("ARROW_S0", 30.0, "marks(): the outer-wall arrows run between s = 30 ...")
    _inline("ARROW_S1", 46.0, "marks(): ... and s = 46 (cell 1's points to the rear, cell 2's to the front)")
    _inline("ARROW_SHAFT", 0.8, "arrow(): shaft width (default)")
    _inline("ARROW_HEAD_W", 1.4, "arrow(): head width (default)")
    _inline("ARROW_HEAD_L", 2.4, "arrow(): head length (default)")
    _inline("ARROW_H", 0.4, "arrow(): raised 0.4 (default h)")
    _inline("ARROW_RUN", 0.01, "arrow(): the shaft starts 0.01 below the wall top (z - 0.01)")
    _inline("ENG_ZC_UP", 2.5, "engraved_faces(): the engraved marks' centre is 2.5 above the cell axis")
    _inline("ENG_RUN", 0.1, "engraved_faces(): the engraving cutters start 0.1 outside the end face")
    _inline("ENG_DEPTH", 0.4, "engraved_faces(): engraved 0.4 deep")
    _inline("ENG_H_HALF_X", 3.0, "engraved_faces(): the horizontal bar is 6 wide (x -/+ 3)")
    _inline("ENG_H_LOW", 0.6, "engraved_faces(): the horizontal bar's bottom is 0.6 below its centre")
    _inline("ENG_H_SHOULDER", 0.1, "engraved_faces(): its 45 deg roof starts 0.1 above the centre")
    _inline("ENG_H_TOP", 0.6, "engraved_faces(): and ends 0.6 above the centre at the end face")
    _inline("ENG_V_HALF_X", 0.6, "engraved_faces(): the vertical bar is 1.2 wide (x -/+ 0.6)")
    _inline("ENG_V_LOW", 3.0, "engraved_faces(): the vertical bar's bottom is 3.0 below the centre")
    _inline("ENG_V_SHOULDER", 2.5, "engraved_faces(): its 45 deg roof starts 2.5 above the centre")
    _inline("ENG_V_TOP", 3.0, "engraved_faces(): and ends 3.0 above the centre at the end face")
    # the values the cutters compute: written as formulas so the relation shows
    C.local("SLOT_FLOOR_Z", "CRADLE_AXIS_Z - CONTACT_PLATE_h / 2 - SLOT_DROP",
            "cutters(): zt, the plate slot's floor (the slit's roof starts there)", tag="CAD")
    C.local("ZG0", "CRADLE_BOTTOM_Z - OVER", "cutters(): zg0, the groove cutters start 1 below the underside", tag="CAD")
    C.local("ZG1", "CRADLE_BOTTOM_Z + GROOVE_D", "cutters(): zg1, the rear grooves' top", tag="CAD")
    C.local("Z_THIN", "CRADLE_BOTTOM_Z + GROOVE_THIN_D", "cutters(): zt1, where the thin grooves' 45 deg roofs start", tag="CAD")
    C.local("NTC_PEAK", "GROOVE_THIN_D + NTC_PEAK_EXTRA", "cutters(): peak, the thermistor lead groove's roof height", tag="CAD")
    C.local("ENG_ZC", "CRADLE_AXIS_Z + ENG_ZC_UP", "engraved_faces(): zc, the engraved marks' centre height", tag="CAD")
    C.local("TD_ANGLE", "45 deg", "coupler_v1.py td_edges(): the teardrop roof's sides at 45 deg, tangent to the hole",
            unit="deg", tag="CAD")
    cad("TD_CAP", (CV1, "TD_CAP"), "window teardrops: the 45 deg point is cut flat at TD_CAP x radius (window() takes "
        "coupler_v1's default cap)", unit="")


# ------------------------------------------------------------------ expressions in the cradle's own measure
def Y(s):
    """Model y of the point s behind the front face (an expression of mm): y = CRADLE_Y_FRONT - s."""
    return "CRADLE_Y_FRONT" if s is None else f"CRADLE_Y_FRONT - ({s})"


def _at_end(end, d):
    """s of a point d from the end face: d at the front, CRADLE_LEN - d at the rear (battery_cradle_v1.py f())."""
    return d if end == "front" else f"CRADLE_LEN - ({d})"


def _neg(e):
    return f"-({e})"


def _t(label):
    if TRACE:
        print(f"  volume after {label}: {M.fusion_volume():.5f}")


def _cut_y(sk, lo, hi, name):
    f = C.extrude_span(sk.profiles(), lo, hi, "cut", name, "y")
    _t(name)
    return f


# ------------------------------------------------------------------ the cradle
def _trough(s, cx_expr):
    """One cell's trough in an end-view sketch (x, z): half a circle of radius BORE_R below the axis and straight sides up to
    Z_TOP + OVER (the source's cylinder + box). Fully constrained: radius, the centre's x and z, the ends level with the
    centre, the top's height."""
    r, zc, zt, cx = mm("BORE_R"), mm("CRADLE_AXIS_Z"), mm("Z_TOP + OVER"), mm(cx_expr)
    a, b = s.point((cx - r, 0, zc)), s.point((cx + r, 0, zc))
    arc = s.arc3(a, (cx, 0, zc - r), b)
    c1, c2 = s.point((cx - r, 0, zt)), s.point((cx + r, 0, zt))
    start, end = arc.startSketchPoint, arc.endSketchPoint
    if s._coord(start, "x") > s._coord(end, "x"):
        start, end = end, start
    s.line(start, c1)
    s.line(c1, c2)
    s.line(c2, end)
    s.radius(arc, "BORE_R")
    place_points(s, [(arc.centerSketchPoint, {"x": cx_expr, "z": "CRADLE_AXIS_Z"}), (c1, {"z": "Z_TOP + OVER"})])
    s.align(start, arc.centerSketchPoint, "x")
    s.align(end, arc.centerSketchPoint, "x")


def _cradle():
    rt = C.root()
    xy, xz, yz = rt.xYConstructionPlane, rt.xZConstructionPlane, rt.yZConstructionPlane
    _parameters()
    zb, x_out = mm("CRADLE_BOTTOM_Z"), mm("X_OUT")
    cells = (("cell1", "-CELL_X"), ("cell2", "CELL_X"))
    s_in = ("CRADLE_END_WALL", "CRADLE_LEN - CRADLE_END_WALL")          # the cavity between the lip faces
    y_in_lo, y_in_hi = Y(s_in[1]), Y(s_in[0])

    with group("Block: 42.8 wide, 78.0 long, 20.6 tall; bottom edges chamfered 0.4 (elephant foot)  [outer, chamfer EF]"):
        s = Sketch(xy, "SK Plan (top view)")
        polygon(s, ("x", "y"), [("-X_OUT", Y(None)), ("X_OUT", Y(None)), ("X_OUT", Y("CRADLE_LEN")),
                                ("-X_OUT", Y("CRADLE_LEN"))])
        s.done()
        f = C.extrude_span(s.profiles(), "CRADLE_BOTTOM_Z", "Z_TOP", "new", "Block [outer]", "z")
        body = f.bodies.item(0)
        body.name = "Battery cradle"
        _t("block")
        M.chamfer(M.need(M.edges(body, M.at_z(zb, 1e-3)), 4, "bottom edges"), "EF", "Bottom edges chamfer 0.4 [chamfer EF]")
        _t("bottom chamfer")

    with group("Outer long walls lowered to 4.0 above the cell axis  [Box cut, Z_WALL]"):
        s = Sketch(xy, "SK Long wall tops (top view)")
        for sg in (1, -1):
            e = (lambda x: x) if sg > 0 else _neg
            polygon(s, ("x", "y"), [(e("BORE_R + RIB / 2"), y_in_hi), (e("X_OUT + OVER"), y_in_hi),
                                    (e("X_OUT + OVER"), y_in_lo), (e("BORE_R + RIB / 2"), y_in_lo)])
        s.done()
        C.extrude_span(s.profiles(), "Z_WALL", "Z_TOP + OVER", "cut", "Long walls down to 4.0 above the axis [Box cut]", "z")
        _t("long wall tops")

    with group("Mounting tabs: two 10 × 3.0 plates on the long sides, bottom edges chamfered 0.4, joined to the body  "
               "[tabs]"):
        s = Sketch(xy, "SK Mounting tabs (top view)")
        for xn, yn in (("TAB1_X", "TAB1_Y"), ("TAB2_X", "TAB2_Y")):
            plus = mm(xn) > 0
            x_in = "X_OUT - TAB_IN" if plus else _neg("X_OUT - TAB_IN")
            x_far = f"{xn} + TAB_X_OUT" if plus else f"{xn} - TAB_X_OUT"
            y0, y1 = f"{yn} - TAB_HALF_L", f"{yn} + TAB_HALF_L"
            polygon(s, ("x", "y"), [(x_in, y1), (x_far, y1), (x_far, y0), (x_in, y0)])
        s.done()
        f = C.extrude_span(s.profiles(), "CRADLE_BOTTOM_Z", "CRADLE_BOTTOM_Z + TAB_T", "new",
                           "Tabs, 3.0 thick [tabs]", "z")
        tabs = [f.bodies.item(i) for i in range(f.bodies.count)]
        if len(tabs) != 2:
            raise RuntimeError(f"expected 2 tab bodies, found {len(tabs)}")
        for i, tb in enumerate(tabs):
            tb.name = f"Tab {i + 1}"
        # the bottom edges outside the long wall (not the edge buried in it), as tabs() picks them
        edges = []
        for tb in tabs:
            edges += M.need(M.edges(tb, lambda k, b: k == "line" and abs(b[2] - zb) < 1e-3 and abs(b[5] - zb) < 1e-3
                                    and abs((b[0] + b[3]) / 2) > x_out + 1e-3), 3, "tab bottom edges outside the wall")
        M.chamfer(edges, "EF", "Tab bottom edges chamfer 0.4 (the three outside the wall) [tabs, chamfer EF]")
        M.combine(body, tabs, "join", "Join the tabs to the body [outer += tabs]")
        _t("tabs")

    with group("Cell troughs: Ø19 half-round, open at the top, and a 5 wide pull-ribbon groove under each  "
               "[bore_cell1, bore_cell2, ribbon_cell1, ribbon_cell2]"):
        s = Sketch(xz, "SK Cell troughs (end view)")
        for _, cx in cells:
            _trough(s, cx)
        s.done()
        _cut_y(s, y_in_lo, y_in_hi, "Cell troughs, one per cell [bore_cell1, bore_cell2]")
        s = Sketch(xz, "SK Ribbon grooves (end view)")
        z_lo, z_hi = "CRADLE_AXIS_Z - BORE_R - RIBBON_GROOVE_D", "CRADLE_AXIS_Z - BORE_R + RIBBON_UP"
        for _, cx in cells:
            polygon(s, ("x", "z"), [(f"{cx} - RIBBON_GROOVE_W / 2", z_hi), (f"{cx} + RIBBON_GROOVE_W / 2", z_hi),
                                    (f"{cx} + RIBBON_GROOVE_W / 2", z_lo), (f"{cx} - RIBBON_GROOVE_W / 2", z_lo)])
        s.done()
        _cut_y(s, y_in_lo, y_in_hi, "Pull-ribbon grooves under each cell [ribbon_cell1, ribbon_cell2]")

    with group("Contact plate slots 14.4 × 0.6 in the end walls, open at the top  "
               "[slot_cell1_front, slot_cell1_rear, slot_cell2_front, slot_cell2_rear]"):
        s = Sketch(xy, "SK Plate slots (top view)")
        d0, d1 = "MIN_WALL + SLIT_T - SLOT_T", "MIN_WALL + SLIT_T"
        for _, cx in cells:
            for end in ("front", "rear"):
                # front: s from d0 to d1; rear: s from L - d1 to L - d0 (at_end)
                s_a, s_b = (d0, d1) if end == "front" else (_at_end(end, d1), _at_end(end, d0))
                polygon(s, ("x", "y"), [(f"{cx} - SLOT_W / 2", Y(s_a)), (f"{cx} + SLOT_W / 2", Y(s_a)),
                                        (f"{cx} + SLOT_W / 2", Y(s_b)), (f"{cx} - SLOT_W / 2", Y(s_b))])
        s.done()
        C.extrude_span(s.profiles(), "SLOT_FLOOR_Z", "Z_TOP + OVER", "cut", "Plate slots, four [slot_*]", "z")
        _t("plate slots")

    with group("Wire slits through the floor behind each plate, back part with a 45° roof  "
               "[slit_cell1_front, slit_cell1_rear, slit_cell2_front, slit_cell2_rear]"):
        s = Sketch(yz, "SK Wire slits (side view: front and rear end)")
        for end in ("front", "rear"):
            sa, sb, sc = (_at_end(end, "MIN_WALL"), _at_end(end, "MIN_WALL + SLIT_T"),
                          _at_end(end, "MIN_WALL + SLIT_T - SLOT_T"))
            polygon(s, ("y", "z"), [(Y(sa), "ZG0"), (Y(sb), "ZG0"), (Y(sb), "SLOT_FLOOR_Z"), (Y(sc), "SLOT_FLOOR_Z"),
                                    (Y(sa), "SLOT_FLOOR_Z - (SLIT_T - SLOT_T)")])
        s.done()
        for k, cx in cells:
            C.extrude_span(s.profiles(), f"{cx} - SLIT_W / 2", f"{cx} + SLIT_W / 2", "cut",
                           f"Wire slits of {k}, front and rear [slit_{k}_front, slit_{k}_rear]", "x")
        _t("wire slits")

    with group("Windows: Ø10.6 teardrops through each lip, roof up  "
               "[window_cell1_front, window_cell1_rear, window_cell2_front, window_cell2_rear]"):
        s = Sketch(xz, "SK Windows (teardrops, end view)")
        for _, cx in cells:
            arc = M.teardrop(s, "x", (mm(cx), mm("CRADLE_AXIS_Z")), "WIN_D", at=None, roof=+1, cap="TD_CAP * WIN_R")
            place_points(s, [(arc.centerSketchPoint, {"x": cx, "z": "CRADLE_AXIS_Z"})])
        s.done()
        _cut_y(s, Y("CRADLE_END_WALL + WIN_RUN"), Y("WIN_S0"), "Front windows, both cells [window_cell*_front]")
        _cut_y(s, Y("CRADLE_LEN - WIN_S0"), Y("CRADLE_LEN - (CRADLE_END_WALL + WIN_RUN)"),
               "Rear windows, both cells [window_cell*_rear]")

    with group("Underside wire grooves: link groove across the front, middle-tap groove along the cradle, B+ and B- grooves "
               "out of the rear  [groove_link, groove_tap, groove_rear_cell1, groove_rear_cell2]"):
        s = Sketch(yz, "SK Link groove (side view)")
        polygon(s, ("y", "z"), [(Y("MIN_WALL"), "ZG0"), (Y("MIN_WALL + SLIT_T"), "ZG0"),
                                (Y("MIN_WALL + SLIT_T"), "Z_THIN"), (Y("MIN_WALL + SLIT_T / 2"), "Z_THIN + SLIT_T / 2"),
                                (Y("MIN_WALL"), "Z_THIN")])
        s.done()
        C.extrude_span(s.profiles(), "-CELL_X - SLIT_W / 2", "CELL_X + SLIT_W / 2", "cut",
                       "Link groove across both cells, 45° roof [groove_link]", "x")
        _t("link groove")
        s = Sketch(xz, "SK Middle-tap groove (end view)")
        polygon(s, ("x", "z"), [("-TAP_GROOVE_HALF", "ZG0"), ("TAP_GROOVE_HALF", "ZG0"), ("TAP_GROOVE_HALF", "Z_THIN"),
                                ("0 mm", "Z_THIN + TAP_GROOVE_HALF"), ("-TAP_GROOVE_HALF", "Z_THIN")])
        s.done()
        _cut_y(s, Y("CRADLE_LEN + OVER"), Y("MIN_WALL"), "Middle-tap groove along the cradle, 45° roof [groove_tap]")
        s = Sketch(xy, "SK Rear B+ and B- grooves (top view)")
        for _, cx in cells:
            polygon(s, ("x", "y"), [(f"{cx} - REAR_GROOVE_HALF", Y("CRADLE_LEN + OVER")),
                                    (f"{cx} + REAR_GROOVE_HALF", Y("CRADLE_LEN + OVER")),
                                    (f"{cx} + REAR_GROOVE_HALF", Y("CRADLE_LEN - MIN_WALL - SLIT_T")),
                                    (f"{cx} - REAR_GROOVE_HALF", Y("CRADLE_LEN - MIN_WALL - SLIT_T"))])
        s.done()
        C.extrude_span(s.profiles(), "ZG0", "ZG1", "cut", "Rear grooves for B+ and B- [groove_rear_cell1, groove_rear_cell2]",
                       "z")
        _t("rear grooves")

    with group("Thermistor: a pocket in the trough floor beside cell 2, a lead hole down, a lead groove to the rear face  "
               "[ntc_pocket, ntc_hole, groove_ntc]"):
        s = Sketch(xy, "SK Thermistor pocket (top view)")
        polygon(s, ("x", "y"), [("NTC_X - NTC_POCKET_HALF", Y("NTC_POCKET_S0")), ("NTC_X + NTC_POCKET_HALF", Y("NTC_POCKET_S0")),
                                ("NTC_X + NTC_POCKET_HALF", Y("NTC_POCKET_S1")), ("NTC_X - NTC_POCKET_HALF", Y("NTC_POCKET_S1"))])
        s.done()
        C.extrude_span(s.profiles(), "CRADLE_AXIS_Z - NTC_FLOOR_DROP", "CRADLE_AXIS_Z - NTC_TOP_DROP", "cut",
                       "Thermistor pocket, Ø3 bead and leads [ntc_pocket]", "z")
        _t("ntc pocket")
        s = Sketch(xy, "SK Thermistor lead hole (top view)")
        polygon(s, ("x", "y"), [("NTC_X - NTC_HOLE_HALF", Y("NTC_HOLE_S0")), ("NTC_X + NTC_HOLE_HALF", Y("NTC_HOLE_S0")),
                                ("NTC_X + NTC_HOLE_HALF", Y("NTC_HOLE_S1")), ("NTC_X - NTC_HOLE_HALF", Y("NTC_HOLE_S1"))])
        s.done()
        C.extrude_span(s.profiles(), "ZG0", "CRADLE_AXIS_Z - NTC_FLOOR_DROP", "cut",
                       "Lead hole from the pocket's floor down through the underside [ntc_hole]", "z")
        _t("ntc hole")
        s = Sketch(xz, "SK Thermistor lead groove (end view)")
        zs = "CRADLE_BOTTOM_Z + NTC_PEAK - NTC_GROOVE_HALF"
        polygon(s, ("x", "z"), [("NTC_X - NTC_GROOVE_HALF", "ZG0"), ("NTC_X + NTC_GROOVE_HALF", "ZG0"),
                                ("NTC_X + NTC_GROOVE_HALF", zs), ("NTC_X", "CRADLE_BOTTOM_Z + NTC_PEAK"),
                                ("NTC_X - NTC_GROOVE_HALF", zs)])
        s.done()
        _cut_y(s, Y("CRADLE_LEN + OVER"), Y("NTC_HOLE_S1"), "Lead groove from the hole to the rear face, 45° roof [groove_ntc]")

    with group("Mounting holes: M3 clearance Ø3.4 vertically through the two tabs  [tab_hole_1, tab_hole_2]"):
        s = Sketch(xy, "SK Tab holes (top view)")
        for xn, yn in (("TAB1_X", "TAB1_Y"), ("TAB2_X", "TAB2_Y")):
            c = s.point((mm(xn), mm(yn), 0))
            s.circle(c, "TAB_HOLE")
            place_points(s, [(c, {"x": xn, "y": yn})])
        s.done()
        C.extrude_span(s.profiles(), "ZG0", "CRADLE_BOTTOM_Z + TAB_T + OVER", "cut", "Tab holes Ø3.4 [tab_hole_1, tab_hole_2]", "z")
        _t("tab holes")

    with group("Raised polarity marks on the end walls: + on cell 1's rear and cell 2's front, - at the other ends, 0.4 high  "
               "[plus_mark, minus_mark]"):
        s = Sketch(xy, "SK Raised + and - (top view)")
        a, b = "MARK_SIZE / 2", "MARK_BAR / 2"
        for i, (_, cx) in enumerate(cells):
            plus_end = "rear" if i == 0 else "front"
            for end in ("front", "rear"):
                yc = f"({Y(_at_end(end, 'MARK_S'))})"
                if end == plus_end:                                   # a plus sign: 12 corners
                    pts = [(f"{cx} - {b}", f"{yc} - {a}"), (f"{cx} + {b}", f"{yc} - {a}"), (f"{cx} + {b}", f"{yc} - {b}"),
                           (f"{cx} + {a}", f"{yc} - {b}"), (f"{cx} + {a}", f"{yc} + {b}"), (f"{cx} + {b}", f"{yc} + {b}"),
                           (f"{cx} + {b}", f"{yc} + {a}"), (f"{cx} - {b}", f"{yc} + {a}"), (f"{cx} - {b}", f"{yc} + {b}"),
                           (f"{cx} - {a}", f"{yc} + {b}"), (f"{cx} - {a}", f"{yc} - {b}"), (f"{cx} - {b}", f"{yc} - {b}")]
                else:                                                 # a minus sign: one bar across x
                    pts = [(f"{cx} - {a}", f"{yc} - {b}"), (f"{cx} + {a}", f"{yc} - {b}"), (f"{cx} + {a}", f"{yc} + {b}"),
                           (f"{cx} - {a}", f"{yc} + {b}")]
                polygon(s, ("x", "y"), pts)
        s.done()
        C.extrude_span(s.profiles(), "Z_TOP - MARK_RUN", "Z_TOP + MARK_H", "join", "Raised + and - marks [plus_mark, minus_mark]", "z")
        _t("raised marks")

    with group("Arrows on the outer wall tops pointing to each cell's + end (cell 2's has a raised head; cell 1's head is "
               "extruded into the wall in the source, so it is a bar)  [arrow]"):
        s = Sketch(xy, "SK Wall-top arrows (top view)")
        xo1 = _neg("CELL_X + BORE_R + MIN_WALL / 2")                 # cell 1: from s = 30 back to the head end at 43.6, bar only
        polygon(s, ("x", "y"), [(f"{xo1} - ARROW_SHAFT / 2", Y("ARROW_S0")), (f"{xo1} + ARROW_SHAFT / 2", Y("ARROW_S0")),
                                (f"{xo1} + ARROW_SHAFT / 2", Y("ARROW_S1 - ARROW_HEAD_L")),
                                (f"{xo1} - ARROW_SHAFT / 2", Y("ARROW_S1 - ARROW_HEAD_L"))])
        xo2 = "CELL_X + BORE_R + MIN_WALL / 2"                       # cell 2: head toward the front (s = 30), shaft to s = 46
        base = Y("ARROW_S0 + ARROW_HEAD_L")
        polygon(s, ("x", "y"), [(f"{xo2} - ARROW_SHAFT / 2", Y("ARROW_S1")), (f"{xo2} - ARROW_SHAFT / 2", base),
                                (f"{xo2} - ARROW_HEAD_W / 2", base), (f"{xo2}", Y("ARROW_S0")),
                                (f"{xo2} + ARROW_HEAD_W / 2", base), (f"{xo2} + ARROW_SHAFT / 2", base),
                                (f"{xo2} + ARROW_SHAFT / 2", Y("ARROW_S1"))])
        s.done()
        C.extrude_span(s.profiles(), "Z_WALL - ARROW_RUN", "Z_WALL + ARROW_H", "join", "Arrows on the outer walls [arrow]", "z")
        _t("arrows")

    with group("Engraved - and + on the two end faces, 0.4 deep, each bar's top with a 45° roof  [engraved_faces]"):
        ymid = mm("CRADLE_Y_FRONT - CRADLE_LEN / 2")
        s = Sketch(yz, "SK Engraved horizontal bars (side view: front and rear end)")
        for end in ("front", "rear"):
            f0, f1 = _at_end(end, "-ENG_RUN"), _at_end(end, "ENG_DEPTH")
            polygon(s, ("y", "z"), [(Y(f0), "ENG_ZC - ENG_H_LOW"), (Y(f1), "ENG_ZC - ENG_H_LOW"),
                                    (Y(f1), "ENG_ZC + ENG_H_SHOULDER"), (Y(f0), "ENG_ZC + ENG_H_TOP")])
        s.done()
        for k, cx in cells:
            C.extrude_span(s.profiles(), f"{cx} - ENG_H_HALF_X", f"{cx} + ENG_H_HALF_X", "cut",
                           f"Engraved horizontal bars on {k}, front and rear [engraved_faces]", "x")
            _t(f"hbars {k}")
        s = Sketch(yz, "SK Engraved vertical bars (side view: front and rear end)")
        for end in ("front", "rear"):
            f0, f1 = _at_end(end, "-ENG_RUN"), _at_end(end, "ENG_DEPTH")
            polygon(s, ("y", "z"), [(Y(f0), "ENG_ZC - ENG_V_LOW"), (Y(f1), "ENG_ZC - ENG_V_LOW"),
                                    (Y(f1), "ENG_ZC + ENG_V_SHOULDER"), (Y(f0), "ENG_ZC + ENG_V_TOP")])
        s.done()
        for i, (k, cx) in enumerate(cells):
            rear = i == 0                                              # cell 1's + is at the rear, cell 2's at the front
            profs = s.profiles(lambda pr: (C.profile_centroid(pr)[1] < ymid) == rear)
            C.extrude_span(profs, f"{cx} - ENG_V_HALF_X", f"{cx} + ENG_V_HALF_X", "cut",
                           f"Engraved vertical bar of {k}'s +, {'rear' if rear else 'front'} [engraved_faces]", "x")
            _t(f"vbar {k}")
    return body


# ------------------------------------------------------------------ entry points
def build(name="cradle"):
    """Rebuild the design and save a new version."""
    sources()
    return M.build(FOLDER, name, _cradle, "Real battery_cradle_v1 build_full() mirrored from build123d "
                                           "(study/real_history/battery_cradle_v1)")


def scratch(name="cradle", step=None, keep_open=False, trace=False):
    """Build the design in a new unsaved document (to try changes); report it, optionally export a STEP, then close it
    without saving (keep_open=True leaves it open; trace=True prints Fusion's volume after every feature)."""
    import time
    global TRACE
    TRACE = trace
    a = C.app()
    M.close_all()
    doc = a.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(a.activeProduct)
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    des.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    C.S.clear()
    C.S.update(name=name, doc=doc, design=des, folder=None, is_new=True, tags=C._source_tags(), params=[], sketches=[],
               groups=[])
    t0 = time.perf_counter()
    try:
        sources()
        _cradle()
        problems = C.report(verbose=False)
        st = M.stats()
        print(M.line(name, st, time.perf_counter() - t0), "PROBLEMS: " + "; ".join(problems) if problems else "OK")
        M.measure(step)
    finally:
        TRACE = False
    if not keep_open:
        doc.close(False)
    return st


def open_saved(name="cradle"):
    return M.open_saved(FOLDER, name)


VIEWS = ("iso", "front", "back", "iso_bottom")


def shots(name="cradle"):
    """front = from above (+Z, Fusion's Front view, front end of the cradle at the top of the picture): troughs, slots, the
    thermistor pocket, raised marks and arrows; back = from below: the wire grooves and the tabs; iso_bottom = from the
    rear end: the engraved + and - and the rear grooves."""
    M.shots(name, VIEWS)
