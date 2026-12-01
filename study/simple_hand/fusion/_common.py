"""Shared helpers for the study-hand Fusion scripts (study/simple_hand/fusion/<part>.py).

These run INSIDE Fusion, through the Fusion connector (mcp__fusion__fusion_mcp_execute, featureType
"script"). Only a short loader is pasted into the connector; it puts this folder on sys.path and
imports the part module, which imports this one (study/simple_hand/README.md has the loader).

What this module gives a part script:
- param(name): a Fusion user parameter with the SAME name and value as params/odin_params.py. Its
  comment carries the status tag parsed from that line of the source ([PROVISIONAL], [DEFAULT], ...).
- local(name, expr, why): a one-off study value as a user parameter, comment "[STUDY] <why>".
- open_or_create(name): opens the design in Odinv1 / study_hand and clears it (timeline and user
  parameters), or creates it. finish() saves it: a new version if it existed, so links stay valid.
  The data file is never deleted.
- group(name): `with group("..."):` turns every timeline item made inside into one named group.
- Sketch: a sketch with helpers that take MODEL coordinates in mm (x, y, z) and add constraints and
  dimensions driven by parameter expressions. Sketch.done() raises if the sketch isn't fully
  constrained. Every dimension is checked: its expression must give the size already drawn.
- extrude / pipe / countersunk-hole / fillet / plane / component helpers that name what they make.
- screenshot(path, view), report(), cylinders() (for the interface check).

Units: Fusion works in cm inside the API; every helper here takes mm.
"""

import contextlib
import importlib
import math
import os
import re
import sys

import adsk.core
import adsk.fusion

REPO = r"c:\Users\Ahaan\OdinV1\OdinV1"
PARAMS_DIR = os.path.join(REPO, "params")
PARAMS_FILE = os.path.join(PARAMS_DIR, "odin_params.py")
RENDERS = os.path.join(REPO, "study", "simple_hand", "renders")
PROJECT, FOLDER = "Odinv1", "study_hand"

if PARAMS_DIR not in sys.path:
    sys.path.insert(0, PARAMS_DIR)
import odin_params  # noqa: E402

importlib.reload(odin_params)
P = odin_params

S = {}      # state of the build in progress (reset by open_or_create)

F = adsk.fusion
OPS = {"new": F.FeatureOperations.NewBodyFeatureOperation,
       "join": F.FeatureOperations.JoinFeatureOperation,
       "cut": F.FeatureOperations.CutFeatureOperation,
       "intersect": F.FeatureOperations.IntersectFeatureOperation,
       "component": F.FeatureOperations.NewComponentFeatureOperation}
TOL = 1e-5  # cm or rad: a dimension expression must match the drawn size this closely


def VI(expr):
    return adsk.core.ValueInput.createByString(str(expr))


def app():
    return adsk.core.Application.get()


def design():
    return S["design"]


def root():
    return S["design"].rootComponent


# ------------------------------------------------------------------ parameters
_ASSIGN = re.compile(r"^([A-Z][A-Z0-9_]*(?:\s*,\s*[A-Z][A-Z0-9_]*)*)\s*=[^#]*#\s*\[([A-Z]+)\]\s*(.*)$")


def _source_tags():
    """name -> (tag, comment) from the assignment lines of params/odin_params.py."""
    tags = {}
    with open(PARAMS_FILE, encoding="utf-8") as f:
        for line in f:
            m = _ASSIGN.match(line.rstrip())
            if m:
                for n in m.group(1).split(","):
                    tags[n.strip()] = (m.group(2), m.group(3).strip())
    return tags


def _add_user_param(name, expr, unit, comment):
    ups = design().userParameters
    if ups.itemByName(name):
        raise ValueError(f"user parameter {name} already exists")
    p = ups.add(name, VI(expr), unit, comment[:250])
    S["params"].append(name)
    return p


def param(name, key=None, as_name=None, unit="mm"):
    """Add params/odin_params.py's `name` (or name[key] for a dict or tuple) as a user parameter.
    The Fusion name is `name`, or `name_key`, or `as_name`. Returns the Fusion parameter name."""
    value = getattr(P, name)
    if isinstance(key, tuple):              # a path into nested values, e.g. INSERT_HOLE["M3"][0]
        for k in key:
            value = value[k]
    elif key is not None:
        value = value[key]
    fname = as_name or (name if key is None else f"{name}_{key}")
    if design().userParameters.itemByName(fname):
        return fname
    if name not in S["tags"]:
        raise KeyError(f"{name}: no [TAG] comment on its line in params/odin_params.py")
    tag, note = S["tags"][name]
    what = name if key is None else f"{name}[{key!r}]"
    expr = f"{float(value)!r} {unit}" if unit else repr(float(value))
    _add_user_param(fname, expr, unit, f"[{tag}] {note} ({what}, params/odin_params.py)")
    return fname


def local(name, expr, why, unit="mm", tag="STUDY"):
    """A one-off study value (or a relation between params) as a user parameter."""
    if design().userParameters.itemByName(name):
        return name
    _add_user_param(name, expr, unit, f"[{tag}] {why}")
    return name


def ev(expr, unit="mm"):
    """Value of a parameter expression in Fusion's internal units (cm, or rad for 'deg')."""
    return design().unitsManager.evaluateExpression(str(expr), unit)


def negate(expr):
    """-expr, written simply: '-A / 2' -> 'A / 2', '-(A + B)' -> '(A + B)', else '-(expr)'."""
    e = str(expr).strip()
    if e.startswith("-"):
        depth = 0
        for ch in e[1:]:
            depth += ch == "("
            depth -= ch == ")"
            if depth == 0 and ch in "+-":
                break
        else:
            return e[1:].strip()
    return f"-({e})"


def mm(expr):
    """Value of a length expression in mm (use it to place drawn geometry where the dims say)."""
    return ev(expr, "mm") * 10.0


# ------------------------------------------------------------------ documents
def _find(collection, name):
    for i in range(collection.count):
        if collection.item(i).name == name:
            return collection.item(i)
    return None


def _study_folder():
    project = _find(app().data.dataProjects, PROJECT)
    if project is None:
        raise RuntimeError(f"Fusion project {PROJECT!r} not found")
    folder = _find(project.rootFolder.dataFolders, FOLDER)
    if folder is None:
        raise RuntimeError(f"folder {PROJECT}/{FOLDER} not found")
    return folder


def open_or_create(name):
    """Open design `name` in Odinv1/study_hand and clear it for a rebuild, or create it.
    Other open documents: study_hand ones are closed (saved ones only), anything else stops the run."""
    a = app()
    folder = _study_folder()
    data_file = _find(folder.dataFiles, name)
    # one Fusion document at a time
    for _ in range(50):
        others = [d for d in a.documents
                  if not (data_file and d.dataFile and d.dataFile.id == data_file.id)]
        if not others:
            break
        d = others[0]
        if d.dataFile is None and d.name == getattr(sys, "_study_hand_unsaved", None):
            d.close(False)      # left open by a study-hand run that failed before its first save
            continue
        in_study = d.dataFile is not None and d.dataFile.parentFolder.id == folder.id
        if not in_study or d.isModified:
            raise RuntimeError(f"document {d.name!r} is open (modified={d.isModified}); close it first")
        d.close(False)          # handles go stale after a close: re-query a.documents
    doc = None
    if data_file is not None:
        for d in a.documents:
            if d.dataFile and d.dataFile.id == data_file.id:
                doc = d
        if doc is None:
            doc = a.documents.open(data_file, True)
        doc.activate()
        des = F.Design.cast(a.activeProduct)
        tl = des.timeline
        tl.markerPosition = 0
        tl.deleteAllAfterMarker()
        ups = des.userParameters
        for _ in range(20):                       # parameters may refer to each other: newest first
            if ups.count == 0:
                break
            before = ups.count
            for i in reversed(range(ups.count)):
                ups.item(i).deleteMe()
            if ups.count == before:
                raise RuntimeError("could not delete the old user parameters")
        is_new = False
    else:
        doc = a.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        sys._study_hand_unsaved = doc.name
        des = F.Design.cast(a.activeProduct)
        is_new = True
    des.designType = F.DesignTypes.ParametricDesignType
    des.fusionUnitsManager.distanceDisplayUnits = F.DistanceUnits.MillimeterDistanceUnits
    S.clear()
    S.update(name=name, doc=doc, design=des, folder=folder, is_new=is_new, tags=_source_tags(),
             params=[], sketches=[], groups=[])
    print(f"{name}: {'created' if is_new else 'opened and cleared'}")
    return des


def open_existing(name):
    """Open design `name` from Odinv1/study_hand just to look at it (screenshots, measuring): nothing is
    cleared or rebuilt. Other study_hand documents are closed WITHOUT saving (pose changes in an assembly are
    not worth a version); a document from anywhere else stops the run."""
    a = app()
    folder = _study_folder()
    data_file = _find(folder.dataFiles, name)
    if data_file is None:
        raise RuntimeError(f"study_hand/{name} not found")
    for _ in range(50):
        others = [d for d in a.documents if not (d.dataFile and d.dataFile.id == data_file.id)]
        if not others:
            break
        d = others[0]
        if d.dataFile is None or d.dataFile.parentFolder.id != folder.id:
            raise RuntimeError(f"document {d.name!r} is open and not a study_hand design; close it first")
        d.close(False)
    doc = None
    for d in a.documents:
        if d.dataFile and d.dataFile.id == data_file.id:
            doc = d
    if doc is None:
        doc = a.documents.open(data_file, True)
    doc.activate()
    S.clear()
    S.update(name=name, doc=doc, design=F.Design.cast(a.activeProduct), folder=folder, is_new=False)
    return doc


def save(description):
    if S["is_new"]:
        S["doc"].saveAs(S["name"], S["folder"], description, "")
        S["is_new"] = False
    else:
        S["doc"].save(description)
    print(f"{S['name']}: saved ({description})")


def _linked(occ):
    """True if the occurrence is a linked design or sits inside one."""
    while occ is not None:
        if occ.isReferencedComponent:
            return True
        occ = occ.assemblyContext
    return False


def finish(description, verbose=True):
    """Hide sketches and planes, report, check, save a version. verbose=False leaves the per-body volume lines out
    of the report (the whole-hand assembly has over a hundred bodies)."""
    for sk in S["sketches"]:
        sk.isVisible = False
    # Bought parts ride with their part: "ground to parent" (Fusion does it only for the first component
    # made, so a screw made later stayed behind when its link moved in the assembly).
    for occ in root().allOccurrences:
        if not _linked(occ) and not occ.isGroundToParent:
            occ.isGroundToParent = True
    for comp in [root()] + [o.component for o in root().allOccurrences if not _linked(o)]:
        for i in range(comp.constructionPlanes.count):   # (linked parts are read-only here: skipped)
            comp.constructionPlanes.item(i).isLightBulbOn = False
    problems = report(verbose)
    if problems:
        raise RuntimeError("build has problems, not saved: " + "; ".join(problems))
    save(description)


def close():
    S["doc"].close(False)


# ------------------------------------------------------------------ timeline groups
@contextlib.contextmanager
def group(name):
    tl = design().timeline
    start = tl.count
    yield
    end = tl.count - 1
    if end < start:
        raise RuntimeError(f"group {name!r} is empty")
    if end == start:            # Fusion needs 2+ items for a group: a lone feature keeps its own name
        print(f"  note: '{name}' is one feature ({tl.item(start).name!r}), left ungrouped")
        S["groups"].append(name + " (one feature)")
        return
    g = tl.timelineGroups.add(start, end)
    g.name = name
    S["groups"].append(name)


# ------------------------------------------------------------------ sketches
class Sketch:
    """A sketch that takes model coordinates in mm. Geometry is drawn where the parameters put it,
    then constrained and dimensioned; each dimension's expression must give the drawn size."""

    def __init__(self, plane, name, comp=None):
        self.comp = comp or root()
        self.sk = self.comp.sketches.add(plane)
        self.sk.name = name
        self.name = name
        self.o = self.sk.originPoint
        self.gc = self.sk.geometricConstraints
        self.dm = self.sk.sketchDimensions
        S["sketches"].append(self.sk)

    # -- coordinates
    def p3(self, xyz):
        x, y, z = (c / 10.0 for c in xyz)
        return self.sk.modelToSketchSpace(adsk.core.Point3D.create(x, y, z))

    def point(self, xyz):
        return self.sk.sketchPoints.add(self.p3(xyz))

    def _pt(self, p):
        return self.point(p) if isinstance(p, (tuple, list)) else p

    def _orient(self, axis):
        a = self.p3((0, 0, 0))
        b = self.p3({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis])
        dx, dy = b.x - a.x, b.y - a.y
        if abs(dx) > 0.05:
            return F.DimensionOrientations.HorizontalDimensionOrientation
        if abs(dy) > 0.05:
            return F.DimensionOrientations.VerticalDimensionOrientation
        raise ValueError(f"{self.name}: model axis {axis} is normal to this sketch")

    # -- geometry
    def line(self, a, b, construction=False):
        a, b = self._pt(a), self._pt(b)
        ln = self.sk.sketchCurves.sketchLines.addByTwoPoints(a, b)
        ln.isConstruction = construction
        s, e = ln.startSketchPoint.geometry, ln.endSketchPoint.geometry
        if abs(s.y - e.y) < 1e-7:
            self.gc.addHorizontal(ln)
        elif abs(s.x - e.x) < 1e-7:
            self.gc.addVertical(ln)
        return ln

    def polyline(self, pts, closed=True):
        """Lines through model points (mm); axis-aligned ones get H/V constraints.
        Returns (sketch points, lines)."""
        sp = [self._pt(p) for p in pts]
        n = len(sp) if closed else len(sp) - 1
        lines = [self.line(sp[i], sp[(i + 1) % len(sp)]) for i in range(n)]
        sp = [lines[0].startSketchPoint] + [ln.endSketchPoint for ln in lines[: len(sp) - 1]]
        return sp, lines

    def rect(self, c0, c1):
        """Axis-aligned rectangle from two opposite corners (model mm, in the sketch plane)."""
        var = [i for i in range(3) if abs(c0[i] - c1[i]) > 1e-9]
        if len(var) != 2:
            raise ValueError(f"{self.name}: rectangle corners must differ in two axes")
        i, j = var
        a = list(c0)
        b = list(c0)
        b[j] = c1[j]
        d = list(c0)
        d[i] = c1[i]
        return self.polyline([tuple(a), tuple(b), tuple(c1), tuple(d)])

    def arc3(self, start, mid_xyz, end):
        """Arc through a start point, a point on it, and an end point."""
        return self.sk.sketchCurves.sketchArcs.addByThreePoints(self._pt(start), self.p3(mid_xyz),
                                                                self._pt(end))

    def circle(self, center, d_expr):
        c = self.sk.sketchCurves.sketchCircles.addByCenterRadius(self._pt(center), mm(d_expr) / 20.0)
        self.diameter(c, d_expr)
        return c

    # -- constraints
    def coincident(self, p, entity):
        return self.gc.addCoincident(p, entity)

    def align(self, a, b, axis):
        """Points a and b lie on a line parallel to model axis `axis`."""
        if self._orient(axis) == F.DimensionOrientations.HorizontalDimensionOrientation:
            return self.gc.addHorizontalPoints(a, b)
        return self.gc.addVerticalPoints(a, b)

    def perpendicular(self, l1, l2):
        return self.gc.addPerpendicular(l1, l2)

    def parallel(self, l1, l2):
        return self.gc.addParallel(l1, l2)

    def tangent(self, c1, c2):
        return self.gc.addTangent(c1, c2)

    # -- dimensions (every one driven by an expression)
    def _set(self, d, expr, unit="mm", allow_supplement=False):
        par = d.parameter
        cur, want = par.value, ev(expr, unit)
        if abs(cur - want) > TOL:
            if allow_supplement and abs(cur - (math.pi - want)) < TOL:
                expr = f"180 deg - ({expr})"
            else:
                raise ValueError(f"{self.name}: dimension '{expr}' = {want:.6f} but the drawn geometry "
                                 f"measures {cur:.6f} (cm / rad)")
        par.expression = str(expr)
        return d

    def _text(self, a, b, off=0.25):
        pa, pb = a.geometry, b.geometry
        return adsk.core.Point3D.create((pa.x + pb.x) / 2 + off, (pa.y + pb.y) / 2 + off, 0)

    def dist(self, a, b, axis, expr):
        """Distance between two sketch points along model axis 'x'/'y'/'z' (None = straight)."""
        orient = (F.DimensionOrientations.AlignedDimensionOrientation if axis is None
                  else self._orient(axis))
        return self._set(self.dm.addDistanceDimension(a, b, orient, self._text(a, b)), expr)

    def length(self, ln, expr):
        return self.dist(ln.startSketchPoint, ln.endSketchPoint, None, expr)

    def diameter(self, c, expr):
        g = c.centerSketchPoint.geometry
        t = adsk.core.Point3D.create(g.x + c.radius * 1.5, g.y + c.radius * 1.5, 0)
        return self._set(self.dm.addDiameterDimension(c, t), expr)

    def radius(self, arc, expr):
        g = arc.centerSketchPoint.geometry
        t = adsk.core.Point3D.create(g.x + arc.radius, g.y + arc.radius, 0)
        return self._set(self.dm.addRadialDimension(arc, t), expr)

    def angle(self, l1, l2, expr, text_xyz):
        d = self.dm.addAngularDimension(l1, l2, self.p3(text_xyz))
        return self._set(d, expr, "deg", allow_supplement=True)

    def offset(self, ln, entity, expr):
        """Perpendicular distance from a line to a parallel line or a point."""
        g = ln.startSketchPoint.geometry
        t = adsk.core.Point3D.create(g.x + 0.3, g.y + 0.3, 0)
        return self._set(self.dm.addOffsetDimension(ln, entity, t), expr)

    def at(self, pt, axis, expr, ref=None):
        """Fix pt's model coordinate along `axis` (relative to ref, default the sketch origin) to the
        SIGNED value of expr: a distance dimension for a non-zero value, an alignment for zero."""
        ref = ref or self.o
        v = mm(expr)
        drawn = self._coord(pt, axis) - self._coord(ref, axis)
        if abs(v - drawn) > 1e-4:
            raise ValueError(f"{self.name}: '{expr}' = {v:.4f} mm but the point is drawn at {drawn:.4f} mm")
        if abs(v) < 1e-6:
            other = [a for a in "xyz" if a != axis and self._in_plane(a)][0]
            return self.align(pt, ref, other)
        if v < 0:
            expr = negate(expr)
        return self.dist(ref, pt, axis, expr)

    def _coord(self, pt, axis):
        g = self.sk.sketchToModelSpace(pt.geometry)
        return {"x": g.x, "y": g.y, "z": g.z}[axis] * 10.0

    def _in_plane(self, axis):
        try:
            self._orient(axis)
            return True
        except ValueError:
            return False

    # -- points in space (job 3)
    def fixed_point(self, xyz):
        """A sketch point at model xyz (mm), anywhere in space, locked (isFixed). For 3D geometry the script
        places from params, which a Fusion sketch can't dimension (points off the sketch plane)."""
        p = self.point(xyz)
        p.isFixed = True
        return p

    def include(self, entity):
        """Bring a point or curve of another sketch into this one unprojected (Include 3D Geometry): it stays
        linked to its source, so it is a fixed reference here."""
        return self.sk.include(entity).item(0)

    def line3d(self, a, b):
        """A straight line between two existing sketch points that may lie off the sketch plane (no H/V)."""
        return self.sk.sketchCurves.sketchLines.addByTwoPoints(self._pt(a), self._pt(b))

    def arc3d(self, a, mid_xyz, b):
        """Arc in space through sketch points a and b and the model point mid_xyz (a fixed mid point is added
        on it, so the arc is fully defined)."""
        arc = self.sk.sketchCurves.sketchArcs.addByThreePoints(self._pt(a), self.p3(mid_xyz), self._pt(b))
        m = self.fixed_point(mid_xyz)
        self.coincident(m, arc)
        return arc

    def rounded_rect(self, plane_axes, fixed, w_expr, h_expr, r_expr):
        """Rounded rectangle centred on the model origin's projection: plane_axes = the two model axes it spans
        (e.g. ("x", "z")), fixed = the third coordinate (mm). Width w along the first axis, height h along the
        second, corner radius r. 4 lines + 4 tangent arcs, equal radii, one radius dimension, 4 position
        dimensions. Returns the lines (bottom, right, top, left)."""
        ia, ib = ("xyz".index(plane_axes[0]), "xyz".index(plane_axes[1]))
        w, h, r = mm(w_expr) / 2, mm(h_expr) / 2, mm(r_expr)

        def pt(u, v):
            q = [0.0, 0.0, 0.0]
            q["xyz".index([c for c in "xyz" if c not in plane_axes][0])] = fixed
            q[ia], q[ib] = u, v
            return tuple(q)
        pts = [pt(-w + r, -h), pt(w - r, -h), pt(w, -h + r), pt(w, h - r), pt(w - r, h), pt(-w + r, h), pt(-w, h - r),
               pt(-w, -h + r)]
        sp = [self.point(p) for p in pts]
        lines = [self.line(sp[0], sp[1]), self.line(sp[2], sp[3]), self.line(sp[4], sp[5]), self.line(sp[6], sp[7])]
        c = r * (1 - 0.7071067811865476)
        mids = [pt(w - c, -h + c), pt(w - c, h - c), pt(-w + c, h - c), pt(-w + c, -h + c)]
        arcs = []
        for k in range(4):
            a = self.arc3(lines[k].endSketchPoint, mids[k], lines[(k + 1) % 4].startSketchPoint)
            self.tangent(a, lines[k])
            self.tangent(a, lines[(k + 1) % 4])
            arcs.append(a)
        for a in arcs[1:]:
            self.gc.addEqual(arcs[0], a)
        self.radius(arcs[0], r_expr)
        A, B = plane_axes
        self.at(lines[3].startSketchPoint, A, f"-({w_expr}) / 2")
        self.at(lines[1].startSketchPoint, A, f"({w_expr}) / 2")
        self.at(lines[0].startSketchPoint, B, f"-({h_expr}) / 2")
        self.at(lines[2].startSketchPoint, B, f"({h_expr}) / 2")
        return lines

    # -- profiles and checks
    def profiles(self, which=None):
        """ObjectCollection of profiles: all, or those for which which(profile) is true."""
        col = adsk.core.ObjectCollection.create()
        for i in range(self.sk.profiles.count):
            pr = self.sk.profiles.item(i)
            if which is None or which(pr):
                col.add(pr)
        if col.count == 0:
            raise RuntimeError(f"{self.name}: no matching profile")
        return col

    def done(self):
        if not self.sk.isFullyConstrained:
            raise RuntimeError(f"sketch {self.name!r} is not fully constrained")
        return self


def profile_area(pr):
    return pr.areaProperties(adsk.fusion.CalculationAccuracy.MediumCalculationAccuracy).area


# ------------------------------------------------------------------ features
def _feats(comp=None):
    return (comp or root()).features


def _through_all():
    cls = getattr(F, "ThroughAllExtentDefinition", None) or getattr(F, "AllExtentDefinition")
    return cls.create()


def extrude_sym(profs, width_expr, op, name, comp=None):
    """Extrude symmetric about the sketch plane, full width = width_expr."""
    ext = _feats(comp).extrudeFeatures
    inp = ext.createInput(profs, OPS[op])
    inp.setSymmetricExtent(VI(width_expr), True)
    f = ext.add(inp)
    f.name = name
    return f


def extrude_through(profs, op, name, comp=None):
    """Extrude (usually cut) through everything on both sides of the sketch plane."""
    ext = _feats(comp).extrudeFeatures
    inp = ext.createInput(profs, OPS[op])
    inp.setTwoSidesExtent(_through_all(), _through_all())
    f = ext.add(inp)
    f.name = name
    return f


def extrude_dist(profs, dist_expr, op, name, negative=False, comp=None):
    """Extrude one side by dist_expr, along the sketch normal (negative=True: against it)."""
    ext = _feats(comp).extrudeFeatures
    inp = ext.createInput(profs, OPS[op])
    d = (F.ExtentDirections.NegativeExtentDirection if negative
         else F.ExtentDirections.PositiveExtentDirection)
    inp.setOneSideExtent(F.DistanceExtentDefinition.create(VI(dist_expr)), d)
    f = ext.add(inp)
    f.name = name
    return f


def revolve(profs, axis_line, op, name, comp=None):
    rev = _feats(comp).revolveFeatures
    inp = rev.createInput(profs, axis_line, OPS[op])
    inp.setAngleExtent(False, VI("360 deg"))
    f = rev.add(inp)
    f.name = name
    return f


def pipe(path_curve, d_expr, op, name, comp=None):
    """Round pipe of diameter d_expr along a sketch curve (a solid rod, or a round channel when cut)."""
    feats = _feats(comp)
    inp = feats.pipeFeatures.createInput(feats.createPath(path_curve, False), OPS[op])
    inp.sectionSize = VI(d_expr)
    inp.isHollow = False
    f = feats.pipeFeatures.add(inp)
    f.name = name
    return f


def countersunk_hole(sketch_point, d_expr, csk_d_expr, depth_expr, name, angle="90 deg", comp=None):
    """Hole feature from a sketch point, drilled against the sketch normal, with a countersink."""
    holes = _feats(comp).holeFeatures
    inp = holes.createCountersinkInput(VI(d_expr), VI(csk_d_expr), VI(angle))
    inp.setPositionBySketchPoint(sketch_point)
    inp.setDistanceExtent(VI(depth_expr))
    f = holes.add(inp)
    f.name = name
    return f


def fillet(edges, r_expr, name, comp=None, tangent=False):
    fil = _feats(comp).filletFeatures
    inp = fil.createInput()
    col = adsk.core.ObjectCollection.create()
    for e in edges:
        col.add(e)
    if hasattr(inp, "edgeSetInputs"):
        inp.edgeSetInputs.addConstantRadiusEdgeSet(col, VI(r_expr), tangent)
    else:
        inp.addConstantRadiusEdgeSet(col, VI(r_expr), tangent)
    f = fil.add(inp)
    f.name = name
    return f


def sketch_normal(sk):
    """The sketch plane's normal in model space (the 'positive' extrude direction)."""
    return sk.xDirection.crossProduct(sk.yDirection)


def _agrees(profs, toward):
    n = sketch_normal(profs.item(0).parentSketch)
    return n.x * toward[0] + n.y * toward[1] + n.z * toward[2] > 0


def extrude_toward(profs, dist_expr, op, name, toward, comp=None):
    """Extrude one side by dist_expr toward the model direction `toward` (e.g. (0, 1, 0) = +Y),
    whichever way the sketch plane's normal points."""
    return extrude_dist(profs, dist_expr, op, name, negative=not _agrees(profs, toward), comp=comp)


def extrude_through_toward(profs, op, name, toward, comp=None):
    """Extrude (usually cut) through everything on one side of the sketch plane, toward `toward`."""
    ext = _feats(comp).extrudeFeatures
    inp = ext.createInput(profs, OPS[op])
    d = (F.ExtentDirections.PositiveExtentDirection if _agrees(profs, toward)
         else F.ExtentDirections.NegativeExtentDirection)
    inp.setOneSideExtent(_through_all(), d)
    f = ext.add(inp)
    f.name = name
    return f


def extrude_two_toward(profs, ahead_expr, behind_expr, op, name, toward, comp=None):
    """Extrude ahead_expr toward `toward` and behind_expr the other way from the sketch plane."""
    ext = _feats(comp).extrudeFeatures
    inp = ext.createInput(profs, OPS[op])
    one, two = (ahead_expr, behind_expr) if _agrees(profs, toward) else (behind_expr, ahead_expr)
    inp.setTwoSidesExtent(F.DistanceExtentDefinition.create(VI(one)), F.DistanceExtentDefinition.create(VI(two)))
    f = ext.add(inp)
    f.name = name
    return f


def extrude_from(profs, start_expr, dist_expr, op, name, toward, comp=None, bodies=None):
    """Extrude that starts start_expr away from the sketch plane (signed, along the sketch normal) and runs
    dist_expr toward the model direction `toward`."""
    ext = _feats(comp).extrudeFeatures
    inp = ext.createInput(profs, OPS[op])
    inp.startExtent = F.OffsetStartDefinition.create(VI(start_expr))
    d = (F.ExtentDirections.PositiveExtentDirection if _agrees(profs, toward)
         else F.ExtentDirections.NegativeExtentDirection)
    inp.setOneSideExtent(F.DistanceExtentDefinition.create(VI(dist_expr)), d)
    if bodies:
        inp.participantBodies = list(bodies)
    f = ext.add(inp)
    f.name = name
    return f


def extrude_span(profs, lo_expr, hi_expr, op, name, axis, comp=None, bodies=None):
    """Extrude from model coordinate lo to hi (signed mm expressions) along `axis` ('x', 'y' or 'z'), from a
    sketch on an origin plane square to that axis, whichever way the plane's normal points. This lets one
    sketch on an origin plane serve features that start and end at other heights (no offset planes)."""
    toward = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    sk = profs.item(0).parentSketch
    if abs(getattr(sk.origin, axis)) > 1e-6:
        raise ValueError(f"extrude_span: sketch {sk.name!r} is not on an origin plane square to {axis}")
    start = lo_expr if _agrees(profs, toward) else negate(lo_expr)
    return extrude_from(profs, start, f"({hi_expr}) - ({lo_expr})", op, name, toward, comp=comp, bodies=bodies)


def pipe_path(curves, d_expr, op, name, comp=None, wall_expr=None, bodies=None):
    """Round pipe along a chain of connected sketch curves (list): a rod, a round channel when cut, or a tube
    when wall_expr is given. bodies = the only bodies a cut may touch. Curves may come from another
    component's sketch (the pipe is made in `comp`)."""
    feats = _feats(comp)
    col = adsk.core.ObjectCollection.create()
    for c in curves:
        col.add(c)
    inp = feats.pipeFeatures.createInput(feats.createPath(col, False), OPS[op])
    inp.sectionSize = VI(d_expr)
    inp.isHollow = wall_expr is not None
    if wall_expr is not None:
        inp.sectionThickness = VI(wall_expr)
    if bodies:
        inp.participantBodies = list(bodies)
    f = feats.pipeFeatures.add(inp)
    f.name = name
    return f


def loft_join(sections, op, name, comp=None):
    """Loft through sections (sketch profiles or planar faces), in order."""
    lf = _feats(comp).loftFeatures
    inp = lf.createInput(OPS[op])
    for s in sections:
        inp.loftSections.add(s)
    inp.isSolid = True
    f = lf.add(inp)
    f.name = name
    return f


def profile_centroid(pr):
    """Centroid of a sketch profile in model mm."""
    c = pr.areaProperties(adsk.fusion.CalculationAccuracy.MediumCalculationAccuracy).centroid
    w = pr.parentSketch.sketchToModelSpace(c)
    return (w.x * 10, w.y * 10, w.z * 10)


def name_new_part(feature, name, body_names=None, look=("Steel - Satin", "Steel")):
    """Name the component a 'component' (new component) feature made, and its bodies; give them a look."""
    bodies = [feature.bodies.item(i) for i in range(feature.bodies.count)]
    comp = bodies[0].parentComponent
    comp.name = name
    for i, b in enumerate(bodies):
        nb = comp.bRepBodies.item(i) if comp.bRepBodies.count == len(bodies) else b
        nb.name = (body_names[i] if body_names else name if len(bodies) == 1 else f"{name} {i + 1}")
        if look:
            appearance(nb, look)
    return comp


def profile_radii(pr):
    """Radii (mm, sorted) of the circles bounding a profile: picks out holes, rings and disks."""
    out = []
    for i in range(pr.profileLoops.count):
        lp = pr.profileLoops.item(i)
        for j in range(lp.profileCurves.count):
            g = lp.profileCurves.item(j).geometry
            if g.curveType == adsk.core.Curve3DTypes.Circle3DCurveType:
                out.append(round(g.radius * 10, 4))
    return sorted(out)


def has_radii(*exprs):
    """Profile filter: the profile is bounded by exactly these circles (diameter expressions)."""
    want = sorted(round(mm(e) / 2, 4) for e in exprs)
    return lambda pr: len(profile_radii(pr)) == len(want) and all(
        abs(a - b) < 1e-3 for a, b in zip(profile_radii(pr), want))


def plane_at(axis, coord_expr, name, comp=None):
    """Construction plane square to model axis 'x'/'y'/'z' at that coordinate (signed expression),
    offset from the origin plane, whichever way that plane's normal points."""
    c = comp or root()
    base = {"x": c.yZConstructionPlane, "y": c.xZConstructionPlane, "z": c.xYConstructionPlane}[axis]
    n = base.geometry.normal
    sign = {"x": n.x, "y": n.y, "z": n.z}[axis]
    return offset_plane(base, coord_expr if sign > 0 else negate(coord_expr), name, comp=comp)


def offset_plane(base, dist_expr, name, comp=None):
    planes = (comp or root()).constructionPlanes
    inp = planes.createInput()
    inp.setByOffset(base, VI(dist_expr))
    pl = planes.add(inp)
    pl.name = name
    return pl


def component(name):
    """New empty sub-component at the origin (identity placement) for a bought part."""
    occ = root().occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    return occ.component


def pin_x(name, y_expr, z_expr, d_expr, l_expr):
    """Bought pin or dowel along X, centred on x = 0, as its own component (3 timeline items)."""
    comp = component(name)
    s = Sketch(comp.yZConstructionPlane, f"SK {name} section", comp)
    c = s.point((0, mm(y_expr), mm(z_expr)))
    s.at(c, "y", y_expr)
    s.at(c, "z", z_expr)
    s.circle(c, d_expr)
    s.done()
    f = extrude_sym(s.profiles(), l_expr, "new", "Pin body", comp=comp)
    f.bodies.item(0).name = name
    appearance(f.bodies.item(0))
    return comp


def countersunk_screw(name, y_expr, z_top_expr, head_d_expr, d_expr, l_expr):
    """Bought countersunk screw on the line x = 0, y = y_expr, pointing -Z, head top at z_top_expr:
    a 90 deg cone head and a plain shank (no thread), revolved from a half section (3 items)."""
    comp = component(name)
    s = Sketch(comp.yZConstructionPlane, f"SK {name} half section", comp)
    y, zt = mm(y_expr), mm(z_top_expr)
    rh, r, L = mm(head_d_expr) / 2, mm(d_expr) / 2, mm(l_expr)
    p1 = s.point((0, y, zt))
    p2 = s.point((0, y + rh, zt))
    p3 = s.point((0, y + r, zt - (rh - r)))
    p4 = s.point((0, y + r, zt - L))
    p5 = s.point((0, y, zt - L))
    s.line(p1, p2)
    s.line(p2, p3)
    s.line(p3, p4)
    s.line(p4, p5)
    axis = s.line(p5, p1)
    s.at(p1, "y", y_expr)
    s.at(p1, "z", z_top_expr)
    s.dist(p1, p2, "y", f"({head_d_expr}) / 2")
    s.dist(p1, p3, "z", f"(({head_d_expr}) - ({d_expr})) / 2")
    s.dist(p4, p5, "y", f"({d_expr}) / 2")
    s.dist(p1, p5, "z", l_expr)
    s.done()
    f = revolve(s.profiles(), axis, "new", "Screw body", comp=comp)
    f.bodies.item(0).name = name
    appearance(f.bodies.item(0))
    return comp


def button_screw(name, y_expr, z_seat_expr, head_d_expr, head_h_expr, d_expr, l_expr):
    """Bought screw on the line x = 0, y = y_expr, pointing -Z: a round head sitting ON the surface at
    z_seat_expr (rising head_h above it) and a plain shank l below it (no thread), revolved from a half
    section (3 items). For a part with a plain (not countersunk) hole."""
    comp = component(name)
    s = Sketch(comp.yZConstructionPlane, f"SK {name} half section", comp)
    y, zs = mm(y_expr), mm(z_seat_expr)
    rh, r, h, L = mm(head_d_expr) / 2, mm(d_expr) / 2, mm(head_h_expr), mm(l_expr)
    p1 = s.point((0, y, zs + h))
    p2 = s.point((0, y + rh, zs + h))
    p3 = s.point((0, y + rh, zs))
    p4 = s.point((0, y + r, zs))
    p5 = s.point((0, y + r, zs - L))
    p6 = s.point((0, y, zs - L))
    s.line(p1, p2)
    s.line(p2, p3)
    s.line(p3, p4)
    s.line(p4, p5)
    s.line(p5, p6)
    axis = s.line(p6, p1)
    s.at(p1, "y", y_expr)
    s.at(p1, "z", f"({z_seat_expr}) + ({head_h_expr})")
    s.dist(p1, p2, "y", f"({head_d_expr}) / 2")
    s.dist(p2, p3, "z", head_h_expr)
    s.dist(p6, p5, "y", f"({d_expr}) / 2")
    s.dist(p1, p6, "z", f"({head_h_expr}) + ({l_expr})")
    s.done()
    f = revolve(s.profiles(), axis, "new", "Screw body", comp=comp)
    f.bodies.item(0).name = name
    appearance(f.bodies.item(0))
    return comp


def appearance(body, names=("Steel - Satin", "Steel")):
    """Give a bought part a metal look, if the Fusion appearance library has one of these."""
    for li in range(app().materialLibraries.count):
        lib = app().materialLibraries.item(li)
        if "Appearance" not in lib.name:
            continue
        for n in names:
            try:                       # itemByName raises (not returns None) for a missing name
                a = lib.appearances.itemByName(n)
            except RuntimeError:
                a = None
            if a:
                body.appearance = a
                return True
    print("  note: no steel appearance found; bought parts keep the default look")
    return False


def edges_where(body, test):
    """Linear edges of `body` whose end points (mm) pass test(p0, p1)."""
    out = []
    for i in range(body.edges.count):
        e = body.edges.item(i)
        if e.geometry is None or e.geometry.curveType != adsk.core.Curve3DTypes.Line3DCurveType:
            continue
        a, b = e.startVertex.geometry, e.endVertex.geometry
        p0 = (a.x * 10, a.y * 10, a.z * 10)
        p1 = (b.x * 10, b.y * 10, b.z * 10)
        if test(p0, p1):
            out.append(e)
    return out


def near(a, b, tol=0.01):
    return abs(a - b) <= tol


# ------------------------------------------------------------------ report, screenshots, measuring
def all_bodies():
    out = [(None, root().bRepBodies.item(i)) for i in range(root().bRepBodies.count)]
    for occ in root().allOccurrences:
        for i in range(occ.bRepBodies.count):
            out.append((occ.component.name, occ.bRepBodies.item(i)))
    return out


def report(verbose=True):
    """Print feature count, groups, unhealthy features, unconstrained sketches, body volumes (verbose).
    Returns a list of problems (empty when all is well)."""
    tl = design().timeline
    problems, n = [], 0
    items = []
    for i in range(tl.count):          # a group counts as one top-level item: look inside it
        it = tl.item(i)
        if it.isGroup:
            g = F.TimelineGroup.cast(it)
            items += [g.item(j) for j in range(g.count)]
        else:
            items.append(it)
    for it in items:
        n += 1
        if it.healthState != F.FeatureHealthStates.HealthyFeatureHealthState:
            problems.append(f"timeline item {it.name!r}: {it.errorOrWarningMessage}")
    print(f"timeline: {n} features in {tl.timelineGroups.count} groups")
    for i in range(tl.timelineGroups.count):
        g = tl.timelineGroups.item(i)
        print(f"  group {i + 1}: {g.name} ({g.count} items)")
    comps = [root()] + [o.component for o in root().allOccurrences]
    for comp in comps:
        for i in range(comp.sketches.count):
            sk = comp.sketches.item(i)
            if not sk.isFullyConstrained:
                problems.append(f"sketch {sk.name!r} not fully constrained")
    print(f"sketches: {sum(c.sketches.count for c in comps)}, all fully constrained: "
          f"{not any('sketch' in p for p in problems)}")
    print(f"user parameters: {design().userParameters.count}")
    for comp_name, b in (all_bodies() if verbose else []):
        bb = b.boundingBox
        print(f"  body {b.name!r}{' in ' + comp_name if comp_name else ''}: {b.volume * 1000:.1f} mm3, "
              f"bbox x {bb.minPoint.x * 10:.2f}..{bb.maxPoint.x * 10:.2f}, "
              f"y {bb.minPoint.y * 10:.2f}..{bb.maxPoint.y * 10:.2f}, "
              f"z {bb.minPoint.z * 10:.2f}..{bb.maxPoint.z * 10:.2f}")
    if not verbose:
        print(f"bodies: {len(all_bodies())} (volume lines left out)")
    for p in problems:
        print("  PROBLEM:", p)
    return problems


def own_count(verbose=True):
    """Timeline items that belong to the part itself (root component), not to its bought parts' components."""
    tl = design().timeline
    names = []
    for i in range(tl.count):
        it = tl.item(i)
        items = [it] if not it.isGroup else [F.TimelineGroup.cast(it).item(j) for j in range(F.TimelineGroup.cast(it).count)]
        for x in items:
            comp = getattr(x.entity, "parentComponent", None)
            if comp is not None and comp.name == root().name:
                names.append(x.name)
    if verbose:
        print(f"own timeline items (root component): {len(names)}; total {tl.count} top-level rows")
        for nm in names:
            print("  ", nm)
    return len(names)


def cylinders(body):
    """Cylindrical faces of a body: (diameter, axis direction, a point on the axis), all in mm."""
    out = []
    for i in range(body.faces.count):
        fc = body.faces.item(i)
        g = fc.geometry
        if g.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType:
            o, ax = g.origin, g.axis
            out.append((round(g.radius * 20, 3), (round(ax.x, 3), round(ax.y, 3), round(ax.z, 3)),
                        (round(o.x * 10, 3), round(o.y * 10, 3), round(o.z * 10, 3))))
    return sorted(set(out))


def x_faces(body):
    """Flat faces facing +-X (side faces: widths of tongues, slots, links): (x, y0, y1, z0, z1) in mm."""
    out = set()
    for i in range(body.faces.count):
        fc = body.faces.item(i)
        g = fc.geometry
        if g.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType and abs(abs(g.normal.x) - 1) < 1e-6:
            bb = fc.boundingBox
            out.add(tuple(round(v * 10, 2) for v in (bb.minPoint.x, bb.minPoint.y, bb.maxPoint.y,
                                                     bb.minPoint.z, bb.maxPoint.z)))
    return sorted(out)


_VIEWS = {"front": "FrontViewOrientation", "back": "BackViewOrientation",
          "top": "TopViewOrientation", "bottom": "BottomViewOrientation",
          "left": "LeftViewOrientation", "right": "RightViewOrientation",
          "iso": "IsoTopRightViewOrientation", "iso_left": "IsoTopLeftViewOrientation",
          "iso_bottom": "IsoBottomRightViewOrientation"}


def screenshot(path, view="iso", width=1600, height=1200):
    """Set a standard view (Fusion is Y-up: front = looking from +Z), fit, save a PNG.
    A bare file name goes to study/simple_hand/renders/."""
    if not os.path.isabs(path):
        path = os.path.join(RENDERS, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    vp = app().activeViewport
    cam = vp.camera
    cam.viewOrientation = getattr(adsk.core.ViewOrientations, _VIEWS[view])
    cam.isFitView = True
    vp.camera = cam
    vp.fit()
    vp.refresh()
    adsk.doEvents()
    if not vp.saveAsImageFile(path, width, height):
        raise RuntimeError(f"could not save {path}")
    print("screenshot", path)
    return path


# ------------------------------------------------------------------ tilted planes (job 4: the thumb)
# The thumb's parts sit on its swing axis, which is tilted in all three hand axes. Their sketches lie on
# construction planes through three locked points (from params), and every point in such a sketch is dimensioned
# from two projected reference lines (offset dimensions), not from the model axes.
def vadd(a, b, k=1.0):
    return tuple(x + k * y for x, y in zip(a, b))


def vdot(a, b):
    return sum(x * y for x, y in zip(a, b))


def vunit(a):
    n = math.sqrt(vdot(a, a))
    return tuple(x / n for x in a)


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Frame2:
    """A plane in model space: origin O and two square unit directions e1, e2 (mm). pt(a, b) = O + a e1 + b e2."""

    def __init__(self, O, e1, e2):
        self.O, self.e1 = tuple(O), vunit(e1)
        self.e2 = vunit(vadd(e2, self.e1, -vdot(e2, self.e1)))

    def pt(self, a, b):
        return vadd(vadd(self.O, self.e1, a), self.e2, b)

    def local(self, xyz):
        d = vadd(xyz, self.O, -1.0)
        return vdot(d, self.e1), vdot(d, self.e2)


def plane_3pts(a, b, c, name, comp=None):
    """Construction plane through three sketch points (or vertices)."""
    planes = (comp or root()).constructionPlanes
    inp = planes.createInput()
    if not inp.setByThreePoints(a, b, c):
        raise RuntimeError(f"plane {name!r}: the three points don't make a triangle")
    pl = planes.add(inp)
    pl.name = name
    return pl


def _ref(self, entity, construction=True):
    """Project a point or line of another sketch into this one (linked, so fixed here); lines become construction
    lines (references only, not part of any profile)."""
    e = self.sk.project(entity).item(0)
    if construction and hasattr(e, "isConstruction"):
        e.isConstruction = True
    return e


def _off(self, pt, ref_line, expr):
    """Distance from a reference line to a point = |expr| (signed expressions allowed); 0 = the point lies on it."""
    v = mm(expr)
    if abs(v) < 1e-6:
        return self.coincident(pt, ref_line)
    return self.offset(ref_line, pt, negate(expr) if v < 0 else expr)


def _place(self, pt, ref1, e1, ref2, e2):
    """Fix a point by two offset dimensions: |e1| from reference line ref1, |e2| from reference line ref2."""
    self.off(pt, ref1, e1)
    self.off(pt, ref2, e2)
    return pt


Sketch.ref = _ref
Sketch.off = _off
Sketch.place = _place


def profile_points(pr, n=4):
    """Model points (mm) along every curve bounding a profile (n + 1 per curve)."""
    sk = pr.parentSketch
    org = sk.origin
    nrm = sketch_normal(sk)
    out = []
    for i in range(pr.profileLoops.count):
        lp = pr.profileLoops.item(i)
        for j in range(lp.profileCurves.count):
            ev = lp.profileCurves.item(j).geometry.evaluator
            _, t0, t1 = ev.getParameterExtents()
            for k in range(n + 1):
                _, p = ev.getPointAtParameter(t0 + (t1 - t0) * k / n)
                on_plane = abs((p.x - org.x) * nrm.x + (p.y - org.y) * nrm.y + (p.z - org.z) * nrm.z) < 1e-6
                w = p if (on_plane and abs(p.z) > 1e-9) else sk.sketchToModelSpace(p)
                out.append((w.x * 10, w.y * 10, w.z * 10))
    return out


def profiles_inside(sketch, inside):
    """Profiles of a Sketch whose whole boundary passes inside(model point mm) (closed test, use a small
    tolerance). With overlapping outlines the profiles are the smallest regions, and each lies wholly inside or
    outside each outline, so this picks exactly the regions of one outline."""
    col = adsk.core.ObjectCollection.create()
    for i in range(sketch.sk.profiles.count):
        pr = sketch.sk.profiles.item(i)
        if all(inside(p) for p in profile_points(pr)):
            col.add(pr)
    if col.count == 0:
        raise RuntimeError(f"{sketch.name}: no profile inside the outline")
    return col


def split_remove(body, plane, drop, name_split, name_remove):
    """Split a body at a construction plane and remove the piece for which drop(centroid mm) is true."""
    feats = root().features
    inp = feats.splitBodyFeatures.createInput(body, plane, True)
    sf = feats.splitBodyFeatures.add(inp)
    sf.name = name_split
    gone = None
    for i in range(sf.bodies.count):
        b = sf.bodies.item(i)
        c = b.physicalProperties.centerOfMass
        if drop((c.x * 10, c.y * 10, c.z * 10)):
            gone = b
    if gone is None:
        raise RuntimeError(f"{name_split}: no piece to remove")
    rf = feats.removeFeatures.add(gone)
    rf.name = name_remove
    return [sf.bodies.item(i) for i in range(sf.bodies.count) if sf.bodies.item(i) != gone]


def button_screw_xy(name, x_expr, y_expr, z_seat_expr, head_d_expr, head_h_expr, d_expr, l_expr):
    """Bought screw pointing -Z at (x, y), head sitting ON the surface at z_seat (button_screw for a screw off
    the x = 0 line): one top-view sketch with the head and shank circles, two extrudes (3 items)."""
    comp = component(name)
    s = Sketch(comp.xYConstructionPlane, f"SK {name}", comp)
    p = s.point((mm(x_expr), mm(y_expr), 0))
    s.at(p, "x", x_expr)
    s.at(p, "y", y_expr)
    s.circle(p, d_expr)
    s.circle(p, head_d_expr)
    s.done()
    f = extrude_from(s.profiles(), z_seat_expr, head_h_expr, "new", "Head", (0, 0, 1), comp=comp)
    extrude_from(s.profiles(has_radii(d_expr)), z_seat_expr, l_expr, "join", "Shank", (0, 0, -1), comp=comp,
                 bodies=[f.bodies.item(0)])
    b = comp.bRepBodies.item(0)
    b.name = name
    appearance(b)
    return comp


# ------------------------------------------------------------------ job 6: dict values without their own tag line, shells in a component
def param_in(name, key, as_name, tag, note, unit="mm"):
    """A user parameter from a value inside a params dict or tuple whose own line has no [TAG] (for example the
    entries of COUPLER_PULL, tagged on their own lines inside the dict). `key` is one key or a tuple path;
    the tag and the note are given here, copied from that line of params/odin_params.py."""
    value = getattr(P, name)
    for k in (key if isinstance(key, tuple) else (key,)):
        value = value[k]
    if design().userParameters.itemByName(as_name):
        return as_name
    expr = f"{float(value)!r} {unit}" if unit else repr(float(value))
    _add_user_param(as_name, expr, unit, f"[{tag}] {note} ({name}[{key!r}], params/odin_params.py)")
    return as_name


def shell_in(body, faces, wall_expr, name, comp=None):
    """Shell `body` inward to wall_expr, removing the given planar faces (list)."""
    feats = _feats(comp)
    col = adsk.core.ObjectCollection.create()
    for fc in faces:
        col.add(fc)
    inp = feats.shellFeatures.createInput(col, False)
    inp.insideThickness = VI(wall_expr)
    f = feats.shellFeatures.add(inp)
    f.name = name
    return f


def y_end_faces(body, ys):
    """The flat faces of `body` square to Y at the given y values (mm), in the order of ys."""
    out = []
    for y in ys:
        found = []
        for i in range(body.faces.count):
            fc = body.faces.item(i)
            g = fc.geometry
            b = fc.boundingBox
            if (g.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType and abs(abs(g.normal.y) - 1) < 1e-6
                    and near(b.minPoint.y * 10, y) and near(b.maxPoint.y * 10, y)):
                found.append(fc)
        if len(found) != 1:
            raise RuntimeError(f"expected 1 end face at y {y}, found {len(found)}")
        out.append(found[0])
    return out


def fit_size(width=1600):
    """(width, height) for screenshot() with the same shape as the Fusion window: a different shape crops the picture
    (the cropped edge was seen on a small part, where the fit leaves no spare room)."""
    vp = app().activeViewport
    return width, int(round(width * vp.height / vp.width))
