"""Mirror of the REAL stand plate (cad/stand_plate_v1) in Fusion: design `stand_plate`.

build123d (cad/stand_plate_v1/stand_plate_v1.py + params/) stays the source of truth; this rebuilds the same aluminium
plate in Fusion with a readable timeline (Odinv1 / real_history / stand_plate_v1 / stand_plate, a new version each run).
- stand_plate = build_plate(): the datum corner of the tripod face is the origin, x along the 60 mm side, y along the 50 mm
  side, z out of the tripod face (the plate fills z = -T .. 0), as cad/stand_plate_v1/export/stand_plate.step.
The 4 M4 flat-head screws (build_screw) are bought parts: left out.

Every step of build_plate() is one Fusion feature, in the same order, named in plain words and ending in the build123d step in
brackets. The source cuts each hole with a cylinder and two cones (cone_z); in Fusion each hole is a real Hole feature plus a
chamfer on its other edge, which gives the same surfaces (the cone of a 90 deg countersink, the 45 deg edge break).

Numbers: params/ values keep their names and tags; the constants of stand_plate_v1.py that are not in params/ (the plate
centre, the countersink depth, the tap chamfer depth) are [CAD] parameters written as the source's formulas and checked
against its own values. The run stops if build_plate() or any assignment it uses changes (SOURCE_HASHES).

Run inside Fusion with the loader in study/real_history/README.md: mirror_all.run(["stand_plate_v1"]).
"""

import _common as C
import _mirror as M
import adsk.core
import adsk.fusion
from _common import Sketch, group, mm, param
from _mirror import cad, check_same, rect

FOLDER = "stand_plate_v1"
DESIGNS = ("stand_plate",)
SRC_FILE = M.cad_path("stand_plate_v1", "stand_plate_v1.py")
SP = "stand_plate_v1.py"

# Short hashes of the code of every function / assignment of cad/stand_plate_v1/stand_plate_v1.py this mirror follows
# (_mirror.source_hash). If one changes the run stops: check the mirror against the new code, then store the new hash.
SOURCE_HASHES = {
    "build_plate": "03b87fcd0af3", "cone_z": "1d74fe1e9f2a",
    # the one-line size assignments (W, H, T = P.STAND_PLATE_W ...): a renamed params/ value changes the hash
    "W": "25a673c1e802", "CR": "ee2ee52706b9", "EB": "cc86bb90a057", "SQ": "1535ed86062d", "M4_D": "1eff6e656790",
    "CSK_D": "6a2b5d652739", "CSK_HALF": "ceeff3aab6ac", "TAP_D": "c86e44e40b06", "TAP_CH_D": "7591616b8aab",
    "OVER": "36be3bb7f724", "BOLTS": "83ba4bf31f7f", "CSK_DEPTH": "85172e4120b1", "TAP_CH_DEPTH": "fdc76a065693",
    "CX": "114887782bf7",
}


def sources():
    """Read stand_plate_v1.py's constants and stop if the code this mirror follows changed."""
    M.load([(SP, SRC_FILE, {}, False)])
    M.check_sources({(SRC_FILE, n): h for n, h in SOURCE_HASHES.items()})


# ------------------------------------------------------------------ parameters
def _parameters():
    for n in ("STAND_PLATE_W", "STAND_PLATE_H", "STAND_PLATE_T", "STAND_PLATE_CORNER_R", "STAND_EDGE_BREAK",
              "STAND_BOLT_SQUARE", "STAND_M4_CLEAR", "STAND_TAP_DRILL", "STAND_TAP_CHAMFER_D"):
        param(n)
    param("STAND_CSK", key="d")
    param("STAND_CSK", key="angle", unit="deg")
    for fname, src in (("STAND_PLATE_W", "W"), ("STAND_PLATE_H", "H"), ("STAND_PLATE_T", "T"),
                       ("STAND_PLATE_CORNER_R", "CR"), ("STAND_EDGE_BREAK", "EB"), ("STAND_BOLT_SQUARE", "SQ"),
                       ("STAND_M4_CLEAR", "M4_D"), ("STAND_CSK_d", "CSK_D"), ("STAND_TAP_DRILL", "TAP_D"),
                       ("STAND_TAP_CHAMFER_D", "TAP_CH_D")):
        check_same(fname, (SP, src))
    M.check_value("half of the countersink angle (rad)", C.ev("STAND_CSK_angle / 2", "deg"), (SP, "CSK_HALF"))
    cad("CX", (SP, "CX"), "plate centre across the 60 mm side (also the tapped hole)", "STAND_PLATE_W / 2")
    cad("CY", (SP, "CY"), "plate centre along the 50 mm side (also the tapped hole)", "STAND_PLATE_H / 2")
    cad("CSK_DEPTH", (SP, "CSK_DEPTH"), "depth of the M4 countersink: (cone radius at the face - hole radius) / tan(half "
        "angle)", "(STAND_CSK_d / 2 - STAND_M4_CLEAR / 2) / tan(STAND_CSK_angle / 2)")
    cad("TAP_CH_DEPTH", (SP, "TAP_CH_DEPTH"), "the 90 deg chamfer on each end of the tapped hole: (chamfer radius - drill "
        "radius), the same across and down", "STAND_TAP_CHAMFER_D / 2 - STAND_TAP_DRILL / 2")
    # the four M4 holes' centres, as the source's BOLTS list gives them (sx in -1, 1 then sy in -1, 1)
    for k, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        M.check_value(f"M4 hole {k} x", mm(f"CX {'+' if sx > 0 else '-'} STAND_BOLT_SQUARE / 2"), (SP, "BOLTS", k, 0))
        M.check_value(f"M4 hole {k} y", mm(f"CY {'+' if sy > 0 else '-'} STAND_BOLT_SQUARE / 2"), (SP, "BOLTS", k, 1))


# ------------------------------------------------------------------ the plate
def _hole(points, d_expr, name, csk=False):
    """A through Hole feature from sketch points (against the sketch normal: down into the plate from the tripod face)."""
    holes = C.root().features.holeFeatures
    if csk:
        inp = holes.createCountersinkInput(C.VI(d_expr), C.VI("STAND_CSK_d"), C.VI("STAND_CSK_angle"))
    else:
        inp = holes.createSimpleInput(C.VI(d_expr))
    col = adsk.core.ObjectCollection.create()
    for p in points:
        col.add(p)
    inp.setPositionBySketchPoints(col)
    inp.setAllExtent(adsk.fusion.ExtentDirections.PositiveExtentDirection)   # the hole's own direction: into the plate
    f = holes.add(inp)
    f.name = name
    return f


def _plate():
    rt = C.root()
    xy = rt.xYConstructionPlane
    _parameters()
    t = mm("STAND_PLATE_T")

    with group("Plate: 60 × 50 × 6.35 block, R4 corners, 0.3 edge break on both faces  "
               "[Box, fillet CR, chamfer EB]"):
        s = Sketch(xy, "SK Plate outline (tripod face, top view)")
        rect(s, ("x", "y"), {"x": "0 mm", "y": "0 mm"}, {"x": "STAND_PLATE_W", "y": "STAND_PLATE_H"})
        s.done()
        f = C.extrude_span(s.profiles(), "-STAND_PLATE_T", "0 mm", "new", "Plate block, tripod face at z = 0 [Box]", "z")
        body = f.bodies.item(0)
        body.name = "Stand plate"
        w, h = mm("STAND_PLATE_W"), mm("STAND_PLATE_H")
        up = M.need(M.edges(body, lambda k, b: k == "line" and abs(b[0] - b[3]) < 1e-6 and abs(b[1] - b[4]) < 1e-6
                            and b[5] - b[2] > 1), 4, "upright corner edges")
        C.fillet(up, "STAND_PLATE_CORNER_R", "Corners R4 [fillet CR]")
        rim = M.need(M.edges(body, lambda k, b: abs(b[5] - b[2]) < 1e-6), 16, "outline edges of both faces")
        M.chamfer(rim, "STAND_EDGE_BREAK", "Edge break 0.3 × 45° round both faces (the outline's tangent chain) [chamfer EB]")

    with group("M4 holes: Ø4.5 through, 90° countersink Ø9.4 on the tripod face, 0.3 edge break on the end-cap face  "
               "[hole, csk, brk]"):
        s = Sketch(xy, "SK M4 hole centres (a 30 mm square about the plate centre)")
        items = []
        for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            ex = f"CX {'+' if sx > 0 else '-'} STAND_BOLT_SQUARE / 2"
            ey = f"CY {'+' if sy > 0 else '-'} STAND_BOLT_SQUARE / 2"
            items.append((s.point((mm(ex), mm(ey), 0)), {"x": ex, "y": ey}))
        pts = M.place_points(s, items)
        s.done()
        _hole(pts, "STAND_M4_CLEAR", "M4 clearance holes Ø4.5, countersunk 90° Ø9.4 on the tripod face [hole, csk]", csk=True)
        r4 = mm("STAND_M4_CLEAR") / 2
        ring = M.need(M.edges(body, lambda k, b: k in ("circle", "arc") and abs(b[2] + t) < 1e-6 and abs(b[5] + t) < 1e-6
                              and abs((b[3] - b[0]) - 2 * r4) < 1e-3), 4, "M4 hole edges on the end-cap face")
        M.chamfer(ring, "STAND_EDGE_BREAK", "Edge break 0.3 on the M4 holes, end-cap face [brk]")

    with group("Tapped hole 1/4\"-20: tap-drill hole Ø5.105 through the centre, 90° chamfer Ø6.6 on both faces  "
               "[tap drill, chamfers]"):
        s = Sketch(xy, "SK Tapped hole centre (plate centre)")
        p = s.point((mm("CX"), mm("CY"), 0))
        s.at(p, "x", "CX")
        s.at(p, "y", "CY")
        s.done()
        _hole([p], "STAND_TAP_DRILL", "Tap-drill hole Ø5.105 (#7) through [tap drill]")
        rt_ = mm("STAND_TAP_DRILL") / 2
        ends = M.need(M.edges(body, lambda k, b: k in ("circle", "arc") and abs(b[2] - b[5]) < 1e-6
                              and abs((b[3] - b[0]) - 2 * rt_) < 1e-3), 2, "tap-drill hole edges")
        M.chamfer(ends, "TAP_CH_DEPTH", "90° chamfer Ø6.6 on both ends of the tapped hole [chamfers]")


# ------------------------------------------------------------------ entry points
def build(name="stand_plate"):
    """Rebuild the design and save a new version."""
    sources()
    return M.build(FOLDER, name, _plate, "Real stand_plate_v1 build_plate() mirrored from build123d "
                                         "(study/real_history/stand_plate_v1)")


def scratch(name="stand_plate", step=None, keep_open=False):
    """Build the design in a new unsaved document (to try changes); report it, optionally export a STEP, then close it
    without saving (keep_open=True leaves it open)."""
    import time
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
    sources()
    _plate()
    problems = C.report(verbose=False)
    st = M.stats()
    print(M.line(name, st, time.perf_counter() - t0), "PROBLEMS: " + "; ".join(problems) if problems else "OK")
    M.measure(step)
    if not keep_open:
        doc.close(False)
    return st


def open_saved(name="stand_plate"):
    return M.open_saved(FOLDER, name)


VIEWS = ("iso", "front", "back", "iso_bottom")


def shots(name="stand_plate"):
    """front = the tripod face (z = 0, with the countersinks), back = the end-cap face, iso and iso_bottom."""
    M.shots(name, VIEWS)
