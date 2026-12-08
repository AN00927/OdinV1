"""Shared helpers for the real-part mirrors (study/real_history/<cad folder>/<cad folder>.py).

A mirror rebuilds a REAL part (cad/<folder>/<script>.py, build123d) natively in Fusion with a readable, fully
parametric timeline. build123d + params/ stay the source of truth; a mirror is re-run after each change of its part.
Brief: notes/briefs/2026-12-01_real-part-mirrors.md. The study hand's helpers (study/simple_hand/fusion/_common.py:
parameters, constrained sketches, extrudes, groups, saving, report) are used as they are; this module adds what every
mirror needs on top:

- Constants of the build123d scripts, READ at run time (load()): the scripts' module-level assignments are evaluated
  here without build123d (Fusion's Python has none). cad() turns one into a Fusion user parameter tagged [CAD]: a plain
  number as it is, a computed value as a Fusion expression that is checked against the source's own value (the run
  stops if the source changed). check_same() checks a params/ parameter against the script's alias of it. param_key()
  adds an entry of a params/ dict with the [TAG] of its own line.
- Checks that the source's list of cuts did not change: check_keys() (the keys of a tool dict, as in
  knuckle_block_v1.block_tools()) and check_fingerprint() (the calls and inline numbers of a build function, in source
  order: any edit to that function stops the run until the mirror is checked against it).
- Designs in nested Fusion folders, Odinv1 / real_history / <cad folder> / <part> (in_folder(), build()), moving or
  renaming a data file (move_design()), closing everything and reopening a design cold (cold_check()).
- measure() (Fusion's own volume, box, round faces, optional STEP export), shots() (renders), and sketch helpers for
  the real parts' common shapes (teardrop holes, rectangles dimensioned from the origin, edges found by position,
  chamfers).

Runs inside Fusion. Imported in plain Python (no adsk), only the source readers work (to print a fingerprint:
python -I -c "import sys; sys.path.insert(0, 'study/real_history'); import _mirror; print(_mirror.fingerprint(...))").
"""

import ast
import contextlib
import math
import os
import re
import sys
import time
import types

REPO = r"c:\Users\Ahaan\OdinV1\OdinV1"
HERE = os.path.join(REPO, "study", "real_history")
RENDERS = os.path.join(HERE, "renders")
ROOT_FOLDER = "real_history"                 # Odinv1 / real_history / <cad folder> / <design>
SQ2 = math.sqrt(2.0)

try:
    import adsk.core
    import adsk.fusion

    import _common as C
    P = C.P
except ImportError:                          # plain Python: source readers only
    adsk = None
    C = None
    if os.path.join(REPO, "params") not in sys.path:
        sys.path.insert(0, os.path.join(REPO, "params"))
    import odin_params as P  # noqa: E402


def cad_path(folder, script):
    return os.path.join(REPO, "cad", folder, script)


# ------------------------------------------------------------------ constants read from the build123d scripts
SRC = {}         # label (script file name) -> {name: value} of its module-level constants


def read_constants(path, ns, functions=False):
    """Evaluate the module-level assignments of a build123d script that need no build123d (numbers, tuples, sums of
    params). Lines that fail (geometry, file paths) are skipped. functions=True also defines the script's functions
    first, so that a constant computed by a plain-math function (coupler_v2's RING_XY = ring_centre()) is read too."""
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)) or (functions and isinstance(node, ast.FunctionDef)):
            try:
                exec(compile(ast.Module([node], []), path, "exec"), ns)
            except Exception:
                pass
    return ns


def load(specs, keep=False):
    """Read every script of specs = [(label, path, {alias: earlier label}, functions)], in order, into SRC. An alias
    gives a later script the earlier one's upper-case constants under that name (knuckle_block_v1.py reads
    finger_v2's as F.LINER_L). keep=True adds to what SRC already holds (a mirror that re-uses another mirror's
    builder loads that one's sources first)."""
    if not keep:
        SRC.clear()
    for label, path, deps, functions in specs:
        ns = {"P": P, "math": math}
        for alias, dep in deps.items():
            ns[alias] = types.SimpleNamespace(**{k: v for k, v in SRC[dep].items() if k.isupper()})
        SRC[label] = read_constants(path, ns, functions)
    return SRC


def src_value(src):
    file, name, *idx = src
    value = SRC[file][name]
    for i in idx:
        value = value[i]
    return value, f"{name}{''.join(f'[{i}]' for i in idx)}"


def cad(fname, src, why, expr=None, unit="mm"):
    """User parameter for a build123d-script constant. src = (file, name[, index...]). With expr=None the value is the
    source's literal; with expr the expression must give the source's value (else the run stops)."""
    value, where = src_value(src)
    file = src[0]
    if expr is None:
        expr = f"{float(value)!r} {unit}" if unit else repr(float(value))
    C.local(fname, expr, f"{why} (cad/.../{file} {where})", unit=unit, tag="CAD")
    got = _value(fname, unit)
    if abs(got - float(value)) > 1e-6:
        raise ValueError(f"parameter {fname} = {expr} gives {got:.6f}, but {file} {where} = {value}: "
                         "the build123d source changed; update this mirror")
    return fname


def _value(expr, unit):
    """A parameter expression's value in the unit of the source's numbers: mm, degrees, or unitless."""
    v = C.ev(expr, unit)
    return v * 10.0 if unit == "mm" else math.degrees(v) if unit == "deg" else v


def check_same(fname, src, unit="mm"):
    """A Fusion parameter (from params/ or an expression) that the build123d script also names: check they agree."""
    value, where = src_value(src)
    got = _value(fname, unit)
    if abs(got - float(value)) > 1e-6:
        raise ValueError(f"{fname} = {got} but {src[0]} {where} = {value}: the source changed; update this mirror")


def check_value(what, got, src):
    """A number the mirror computed or measured (mm) must equal the source's (e.g. a sketch point a rule placed)."""
    value, where = src_value(src)
    if abs(got - float(value)) > 1e-6:
        raise ValueError(f"{what} = {got:.6f} but {src[0]} {where} = {value}: the source changed; update this mirror")


def _dict_entry_line(dict_name, key):
    """(tag, note) from the line `    key=...  # [TAG] note` inside `DICT_NAME = dict(` in params/odin_params.py."""
    with open(os.path.join(REPO, "params", "odin_params.py"), encoding="utf-8") as f:
        lines = f.read().splitlines()
    start = next(i for i, ln in enumerate(lines) if re.match(rf"^{dict_name}\s*=\s*dict\(", ln))
    for ln in lines[start + 1:]:
        if re.match(r"^\S", ln):
            break
        m = re.match(rf"^\s+{key}\s*=.*#\s*\[([A-Z]+)\]\s*(.*)$", ln)
        if m:
            return m.group(1), m.group(2).strip()
    raise KeyError(f"{dict_name}[{key!r}]: no line with a [TAG] comment in params/odin_params.py")


def param_key(dict_name, key, as_name, index=None, unit="mm"):
    """User parameter from an entry of a params/ dict (e.g. COUPLER_PULL['tab_t']), tagged like its own line.
    index picks one value of a tuple entry (COUPLER_PULL['pin'][1])."""
    tag, note = _dict_entry_line(dict_name, key)
    path = key if index is None else (key, index)
    return C.param_in(dict_name, path, as_name, tag, note[:200], unit=unit)


# ------------------------------------------------------------------ has the source's list of cuts changed?
def _function(path, func):
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    fns = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == func]
    if not fns:
        raise ValueError(f"{os.path.basename(path)}: function {func}() not found; update this mirror")
    return fns[0]


def tool_keys(path, func, var="t", fstring_counts=None):
    """The keys of the tool dict a build function fills: dict-literal keys and var["..."] subscripts. An f-string key
    var[f"insert_{i}"] counts fstring_counts["insert_"] times (insert_0, insert_1, ...)."""
    keys = set()
    for node in ast.walk(_function(path, func)):
        if isinstance(node, ast.Dict):
            keys |= {k.value for k in node.keys if isinstance(k, ast.Constant)}
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == var:
            sl = node.slice
            if isinstance(sl, ast.Constant):
                keys.add(sl.value)
            elif isinstance(sl, ast.JoinedStr):
                stem = "".join(v.value for v in sl.values if isinstance(v, ast.Constant))
                keys |= {f"{stem}{i}" for i in range((fstring_counts or {}).get(stem, 0))}
    return keys


def check_keys(path, func, covered, var="t", fstring_counts=None):
    """Stop if the build function's tool dict has a cut this mirror doesn't make (or lost one)."""
    keys = tool_keys(path, func, var, fstring_counts)
    if keys != set(covered):
        raise ValueError(f"{func}() cuts changed: new {sorted(keys - set(covered))}, gone {sorted(set(covered) - keys)}; "
                         "update this mirror")


def fingerprint(path, func):
    """'calls | numbers' of a function, in source order: the names of every call it makes (Box, fillet, chamfer,
    edges, filter_by, td_rod ...) and every number written in it. A mirror stores it; any edit to the function
    (a new cut, another edge choice, a changed inline size) changes it."""
    calls, nums = [], []
    for node in ast.walk(_function(path, func)):
        if isinstance(node, ast.Call):
            f = node.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else "?"
            calls.append((node.lineno, node.col_offset, name))
        elif (isinstance(node, ast.Constant) and isinstance(node.value, (int, float))
              and not isinstance(node.value, bool)):
            nums.append((node.lineno, node.col_offset, repr(node.value)))
    return " ".join(n for *_, n in sorted(calls)) + " | " + " ".join(n for *_, n in sorted(nums))


def assignment(path, name):
    """Source text of the module-level assignment to `name` (comments and spacing dropped)."""
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return ast.unparse(node)
    raise ValueError(f"{os.path.basename(path)}: no module-level assignment to {name}; update this mirror")


def check_assignments(path, want):
    """Stop if a module-level assignment a mirror relies on (a frame or axis built from other values, which
    fingerprints of functions don't cover) has changed. want = {name: its source text as assignment() gives it}."""
    for name, text in want.items():
        got = assignment(path, name)
        if got != text:
            raise ValueError(f"{os.path.basename(path)} {name} changed; check this mirror against it:\n  was {text}\n"
                             f"  now {got}")


def source_hash(path, name):
    """Short hash of a function's or module-level assignment's code (ast.unparse: comments and spacing don't count,
    every name, attribute and number does). Stricter than fingerprint(), which keeps calls and numbers only: use it
    where a renamed parameter (P.THUMB_HUB_END_T -> another) would change the shape."""
    import hashlib
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    if "." in name:                      # a method: "Class.method" (added for thumb_v1's Thumb.at)
        cls, meth = name.split(".", 1)
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name == cls:
                for sub in node.body:
                    if isinstance(sub, ast.FunctionDef) and sub.name == meth:
                        return hashlib.sha1(ast.unparse(sub).encode("utf-8")).hexdigest()[:12]
        raise ValueError(f"{os.path.basename(path)}: {name} not found; update this mirror")
    for node in tree.body:
        if ((isinstance(node, ast.FunctionDef) and node.name == name) or
                (isinstance(node, ast.Assign) and any(name in {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}
                                                      for t in node.targets))):
            return hashlib.sha1(ast.unparse(node).encode("utf-8")).hexdigest()[:12]
    raise ValueError(f"{os.path.basename(path)}: {name} not found; update this mirror")


def check_sources(want):
    """want = {(path, name): source_hash}: stop if any of those functions or assignments changed."""
    changed = [(p, n, h, source_hash(p, n)) for (p, n), h in want.items() if source_hash(p, n) != h]
    if changed:
        raise ValueError("the build123d source changed: " + "; ".join(
            f"{os.path.basename(p)} {n} (was {h}, now {g})" for p, n, h, g in changed) +
            ". Check this mirror against it, then store the new hash.")


def check_fingerprint(path, func, want):
    got = fingerprint(path, func)
    if got != want:
        raise ValueError(f"{os.path.basename(path)} {func}() changed; check this mirror against it, then store its new "
                         f"fingerprint:\n  was {want}\n  now {got}")


# ------------------------------------------------------------------ Fusion folders and documents
def _project():
    p = C._find(C.app().data.dataProjects, C.PROJECT)
    if p is None:
        raise RuntimeError(f"Fusion project {C.PROJECT!r} not found")
    return p


def folder(parts, create=True):
    """The DataFolder Odinv1 / parts[0] / parts[1] / ..., made where missing (create=True)."""
    f = _project().rootFolder
    for name in parts:
        sub = C._find(f.dataFolders, name)
        if sub is None:
            if not create:
                return None
            sub = f.dataFolders.add(name)
            print(f"created folder {'/'.join(parts[:parts.index(name) + 1])}")
        f = sub
    return f


@contextlib.contextmanager
def in_folder(cad_folder):
    """_common's document helpers (open_or_create, open_existing, finish) work in Odinv1/real_history/<cad_folder>
    while inside this block (_common itself is unchanged: its folder lookup is swapped for the block)."""
    target = folder([ROOT_FOLDER, cad_folder])
    old = C._study_folder
    C._study_folder = lambda: target
    try:
        yield target
    finally:
        C._study_folder = old


def close_all():
    """Close every open document (none may hold unsaved changes)."""
    a = C.app()
    for _ in range(50):
        if a.documents.count == 0:
            return
        d = a.documents.item(0)
        if d.isModified and d.dataFile is not None:
            raise RuntimeError(f"document {d.name!r} has unsaved changes; save or close it first")
        d.close(False)               # handles go stale after a close: re-query a.documents
    raise RuntimeError("could not close every document")


def move_design(src_parts, name, dst_parts, new_name=None):
    """Move data file `name` from folder src_parts to dst_parts (made if missing) and rename it (DataFile.move and
    DataFile.name keep its versions and any links to it). Nothing is deleted. Returns the data file."""
    close_all()
    src = folder(src_parts, create=False)
    df = C._find(src.dataFiles, name) if src else None
    if df is None:
        raise RuntimeError(f"{'/'.join(src_parts)}/{name} not found")
    dst = folder(dst_parts)
    if new_name and new_name != df.name:
        df.name = new_name
    if df.parentFolder.id != dst.id:
        df.move(dst)
    print(f"moved {'/'.join(src_parts)}/{name} -> {'/'.join(dst_parts)}/{df.name}")
    return df


# ------------------------------------------------------------------ build, check, measure
def timeline_items():
    """Every timeline item (groups opened), as (item, group name or None)."""
    tl = C.design().timeline
    out = []
    for i in range(tl.count):
        it = tl.item(i)
        if it.isGroup:
            g = adsk.fusion.TimelineGroup.cast(it)
            out += [(g.item(j), g.name) for j in range(g.count)]
        else:
            out.append((it, None))
    return out


def fusion_volume():
    acc = adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy
    return C.root().getPhysicalProperties(acc).volume * 1000.0


def stats():
    items = timeline_items()
    sketches = sum(1 for it, _ in items if adsk.fusion.Sketch.cast(it.entity) is not None)
    return dict(items=len(items), sketches=sketches, features=len(items) - sketches,
                groups=C.design().timeline.timelineGroups.count, params=C.design().userParameters.count,
                volume=fusion_volume(), bodies=C.root().bRepBodies.count)


def line(name, st, seconds):
    return (f"{name:16s} {st['items']:3d} items ({st['sketches']} sketches + {st['features']} features) in "
            f"{st['groups']} groups, {st['params']:3d} parameters, volume {st['volume']:.3f} mm3, {seconds:5.1f} s")


def build(cad_folder, name, make, description):
    """Rebuild design `name` in Odinv1/real_history/<cad_folder> with make() (which draws the timeline), check it
    (_common.finish: every item healthy, every sketch fully constrained), save a new version and close it.
    Returns the stats (items, sketches, features, groups, params, volume, seconds)."""
    t0 = time.perf_counter()
    with in_folder(cad_folder):
        C.open_or_create(name)
        make()
        C.finish(description, verbose=False)
        st = stats()
        C.close()
    st["seconds"] = time.perf_counter() - t0
    print(line(name, st, st["seconds"]))
    return st


def open_saved(cad_folder, name):
    """Open a saved mirror design to look at or measure it (nothing rebuilt). Other documents must be closed or in the
    same folder."""
    with in_folder(cad_folder):
        return C.open_existing(name)


def cold_check(cad_folder, name):
    """Brief §2 cold check: close every document, reopen the saved design, and check that every timeline item is
    healthy and every sketch fully constrained. Returns (problems, stats); leaves the design open."""
    close_all()
    open_saved(cad_folder, name)
    C.S.update(params=[], sketches=[], groups=[])
    problems = C.report(verbose=False)
    st = stats()
    print(f"cold check {cad_folder}/{name}: {'OK' if not problems else 'PROBLEMS ' + '; '.join(problems)}; "
          f"{st['items']} items, {st['groups']} groups, volume {st['volume']:.3f} mm3")
    return problems, st


def round_faces(body):
    """Cylinders, cones and tori of a body: (kind, size(s) mm/deg, axis dir, origin) rounded, sorted."""
    S = adsk.core.SurfaceTypes
    out = []
    for i in range(body.faces.count):
        g = body.faces.item(i).geometry
        t = g.surfaceType
        if t == S.CylinderSurfaceType:
            out.append(("cyl d", round(g.radius * 20, 4), g.axis, g.origin))
        elif t == S.ConeSurfaceType:
            out.append(("cone half-angle", round(math.degrees(g.halfAngle), 4), g.axis, g.origin))
        elif t == S.TorusSurfaceType:
            out.append(("torus R/r", (round(g.majorRadius * 10, 4), round(g.minorRadius * 10, 4)), g.axis, g.origin))
    return sorted({(k, s, (round(a.x, 3), round(a.y, 3), round(a.z, 3)), (round(o.x * 10, 3), round(o.y * 10, 3),
                                                                           round(o.z * 10, 3)))
                   for k, s, a, o in out}, key=str)


def measure(step_path=None, faces=True):
    """Fusion's own volume (very high accuracy), each body's box and face count, its round faces; optional STEP
    export of the root component (for compare_step.py)."""
    print(f"volume (Fusion, very high accuracy) {fusion_volume():.4f} mm3")
    for i in range(C.root().bRepBodies.count):
        body = C.root().bRepBodies.item(i)
        bb = body.boundingBox
        print(f"body {body.name!r}: volume {body.volume * 1000:.4f} mm3, faces {body.faces.count}, "
              f"box x {bb.minPoint.x * 10:.4f}..{bb.maxPoint.x * 10:.4f}, y {bb.minPoint.y * 10:.4f}..{bb.maxPoint.y * 10:.4f}, "
              f"z {bb.minPoint.z * 10:.4f}..{bb.maxPoint.z * 10:.4f}")
        if faces:
            for rf in round_faces(body):
                print("   ", rf)
    if step_path:
        em = C.design().exportManager
        em.execute(em.createSTEPExportOptions(step_path, C.root()))
        print("STEP", step_path)


def shots(part, views=("iso", "front", "right", "iso_bottom")):
    """Renders of the open design: study/real_history/renders/<part>_<view>.png, shaped like the Fusion window."""
    os.makedirs(RENDERS, exist_ok=True)
    w, h = C.fit_size()
    for v in views:
        C.screenshot(os.path.join(RENDERS, f"{part}_{v}.png"), v, w, h)


# ------------------------------------------------------------------ sketch helpers for the real parts
def _xyz(h, hv, zv, third=0.0):
    q = {"x": third, "y": third, "z": zv}
    q[h] = hv
    return (q["x"], q["y"], q["z"])


def teardrop(s, h, center, d_expr, at=None, roof=-1, cap=None, angle="TD_ANGLE"):
    """Teardrop hole outline in Sketch s, in a plane holding model axis h ('x' or 'y') and z: a circle of diameter
    d_expr with a 45 deg point toward roof * Z (roof -1: toward -Z, +1: toward +Z), cut flat `cap` from the centre
    (a length expression; default TD_CAP x radius, as finger_v2._td_edges / coupler_v2.td_edges). center = (h, z) mm.
    at = (h_expr, z_expr) dimensions the centre from the origin, or a sketch point to make it coincide with.
    angle = the parameter holding 45 deg. Fully constrained: radius, 2 tangencies, 2 x 45 deg, the cap's distance."""
    r_expr = f"({d_expr}) / 2"
    r = C.mm(r_expr)
    cap = cap or f"TD_CAP * {r_expr}"
    h0, z0 = center
    u = 1 if roof > 0 else -1
    sd, hc = r / SQ2, C.mm(cap)
    w = r * SQ2 - hc
    if w <= 0:
        raise ValueError(f"teardrop {d_expr}: the cap {cap} is above the 45 deg point")
    right, left = s.point(_xyz(h, h0 + sd, z0 + u * sd)), s.point(_xyz(h, h0 - sd, z0 + u * sd))
    arc = s.arc3(right, _xyz(h, h0, z0 - u * r), left)
    lo, hi = sorted([arc.startSketchPoint, arc.endSketchPoint], key=lambda p: s._coord(p, h))
    L, R = s.point(_xyz(h, h0 - w, z0 + u * hc)), s.point(_xyz(h, h0 + w, z0 + u * hc))
    l1 = s.line(lo, L)
    cap_line = s.line(L, R)
    l3 = s.line(R, hi)
    s.tangent(arc, l1)
    s.tangent(arc, l3)
    s.radius(arc, r_expr)
    s.angle(cap_line, l1, angle, _xyz(h, h0 - w - 0.3, z0 + u * (hc - 0.3)))
    s.angle(cap_line, l3, angle, _xyz(h, h0 + w + 0.3, z0 + u * (hc - 0.3)))
    s.offset(cap_line, arc.centerSketchPoint, cap)
    c = arc.centerSketchPoint
    if isinstance(at, tuple):
        s.at(c, h, at[0])
        s.at(c, "z", at[1])
    elif at is not None:
        s.coincident(c, at)
    return arc


def _outer_r(pr):
    """Radius (mm) of the arc in a profile's outer loop (a teardrop region is bounded outside by its arc)."""
    for i in range(pr.profileLoops.count):
        lp = pr.profileLoops.item(i)
        if lp.isOuter:
            rs = [lp.profileCurves.item(j).geometry.radius * 10.0 for j in range(lp.profileCurves.count)
                  if lp.profileCurves.item(j).geometry.curveType == adsk.core.Curve3DTypes.Arc3DCurveType]
            return max(rs) if rs else float("inf")
    return float("inf")


def within(d_expr):
    """Profile filter: the profile lies inside the teardrop of diameter d_expr (nested teardrops)."""
    lim = C.mm(f"({d_expr}) / 2") + 1e-4
    return lambda pr: _outer_r(pr) <= lim


def rect(s, axes, lo, hi):
    """Axis-aligned rectangle between model coordinates lo and hi (dicts axis -> expression), fully dimensioned from
    the origin. axes = the two model axes of the sketch plane. Returns the 4 corner points (lo corner first)."""
    a, b = axes
    third = [c for c in "xyz" if c not in axes][0]

    def p(u, v):
        q = {third: 0.0, a: u, b: v}
        return (q["x"], q["y"], q["z"])
    pts, _ = s.rect(p(C.mm(lo[a]), C.mm(lo[b])), p(C.mm(hi[a]), C.mm(hi[b])))
    s.at(pts[0], a, lo[a])
    s.at(pts[0], b, lo[b])
    s.at(pts[2], a, hi[a])
    s.at(pts[2], b, hi[b])
    return pts


def edges(body, test):
    """Edges of `body` for which test(kind, box) is true: kind 'line', 'arc', 'circle' or 'other'; box = (x0, y0, z0,
    x1, y1, z1) in mm. Used to pick the edges a build123d script fillets or chamfers by position."""
    T = adsk.core.Curve3DTypes
    kinds = {T.Line3DCurveType: "line", T.Arc3DCurveType: "arc", T.Circle3DCurveType: "circle"}
    out = []
    for i in range(body.edges.count):
        e = body.edges.item(i)
        bb = e.boundingBox
        box = (bb.minPoint.x * 10, bb.minPoint.y * 10, bb.minPoint.z * 10,
               bb.maxPoint.x * 10, bb.maxPoint.y * 10, bb.maxPoint.z * 10)
        if test(kinds.get(e.geometry.curveType, "other"), box):
            out.append(e)
    return out


def at_z(z, tol=1e-4):
    """Edge test: the edge lies in the plane z (mm)."""
    return lambda kind, b: abs(b[2] - z) < tol and abs(b[5] - z) < tol


def need(found, n, what):
    if len(found) != n:
        raise RuntimeError(f"expected {n} {what}, found {len(found)}: the shape differs from the source")
    return found


def chamfer(edge_list, dist_expr, name, tangent=True, comp=None):
    """Equal-distance chamfer on the edges (tangent=True also takes the edges tangent to them, as OCC's chamfer
    does along a smooth chain)."""
    feats = (comp or C.root()).features.chamferFeatures
    col = adsk.core.ObjectCollection.create()
    for e in edge_list:
        col.add(e)
    if hasattr(feats, "createInput2"):
        inp = feats.createInput2()
        inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col, C.VI(dist_expr), tangent)
    else:
        inp = feats.createInput(col, tangent)
        inp.setToEqualDistance(C.VI(dist_expr))
    f = feats.add(inp)
    f.name = name
    return f


def shot_from(part, view, direction, up=(0.0, 1.0, 0.0), width=1600):
    """A render of the open design looking along -direction (model axes; e.g. (-1, -1, -1) looks from the -X, -Y, -Z
    corner), fitted: study/real_history/renders/<part>_<view>.png. For a feature the standard views don't show."""
    os.makedirs(RENDERS, exist_ok=True)
    vp = C.app().activeViewport
    bb = C.root().bRepBodies.item(0).boundingBox
    t = adsk.core.Point3D.create(*[(getattr(bb.minPoint, a) + getattr(bb.maxPoint, a)) / 2 for a in "xyz"])
    n = math.sqrt(sum(c * c for c in direction))
    cam = vp.camera
    cam.target = t
    cam.eye = adsk.core.Point3D.create(*[getattr(t, a) + 50.0 * c / n for a, c in zip("xyz", direction)])
    cam.upVector = adsk.core.Vector3D.create(*up)
    cam.isFitView = True
    vp.camera = cam
    vp.fit()
    vp.refresh()
    adsk.doEvents()
    w, h = C.fit_size(width)
    path = os.path.join(RENDERS, f"{part}_{view}.png")
    if not vp.saveAsImageFile(path, w, h):
        raise RuntimeError(f"could not save {path}")
    print("screenshot", path)
    return path


# ------------------------------------------------------------------ added for finger_v2 (job 3): bodies combined, tilted holes
def combine(target, tools, op, name, keep_tools=False):
    """Combine feature: join (op 'join') or cut (op 'cut') the tool bodies into/from `target`. For a part the source
    builds as separate solids (a link box with its own edge treatment, a lug that is chamfered alone) and then adds or
    subtracts with +/-."""
    col = adsk.core.ObjectCollection.create()
    for t in tools:
        col.add(t)
    inp = C.root().features.combineFeatures.createInput(target, col)
    inp.operation = C.OPS[op]
    inp.isKeepToolBodies = keep_tools
    f = C.root().features.combineFeatures.add(inp)
    f.name = name
    return f


def plane_on_path(line, fraction, name):
    """Construction plane square to the sketch line `line`, `fraction` (0 = its start, 1 = its end) of the way along it.
    Its sketch origin is that point and its sketch axes are the same every time, so a hole whose axis is tilted in the
    YZ plane (finger_v2's tendon channel) is drawn on it exactly like a straight one. Fully parametric: the line's
    sketch is dimensioned."""
    path = adsk.fusion.Path.create(line, adsk.fusion.ChainedCurveOptions.noChainedCurves)
    planes = C.root().constructionPlanes
    inp = planes.createInput()
    if not inp.setByPath(path, adsk.fusion.PathDistanceTypes.ProportionalPathDistanceType, C.VI(repr(float(fraction)))):
        raise RuntimeError(f"plane {name!r}: setByPath failed")
    pl = planes.add(inp)
    pl.name = name
    return pl


def teardrop_local(s, d_expr, roof=1, cap=None, angle="TD_ANGLE"):
    """Teardrop hole centred on the sketch's own origin, drawn in the sketch's own coordinates (for a sketch on a tilted
    plane such as plane_on_path()): circle of diameter d_expr, its 45 deg point toward the sketch's +y (roof=1) or -y,
    cut flat `cap` from the centre (default TD_CAP x radius). Same constraints as teardrop(): radius, 2 tangencies,
    2 x 45 deg, the cap's distance, the centre on the origin (the cap line is horizontal in the sketch: automatic)."""
    r_expr = f"({d_expr}) / 2"
    r = C.mm(r_expr) / 10.0                                   # sketch space is cm
    cap = cap or f"TD_CAP * {r_expr}"
    u = 1 if roof > 0 else -1
    sd, hc = r / SQ2, C.mm(cap) / 10.0
    w = r * SQ2 - hc
    if w <= 0:
        raise ValueError(f"teardrop {d_expr}: the cap {cap} is above the 45 deg point")
    P3 = adsk.core.Point3D.create
    sk = s.sk
    right, left = sk.sketchPoints.add(P3(sd, u * sd, 0)), sk.sketchPoints.add(P3(-sd, u * sd, 0))
    arc = sk.sketchCurves.sketchArcs.addByThreePoints(right, P3(0, -u * r, 0), left)
    lo, hi = sorted([arc.startSketchPoint, arc.endSketchPoint], key=lambda p: p.geometry.x)
    L, R = sk.sketchPoints.add(P3(-w, u * hc, 0)), sk.sketchPoints.add(P3(w, u * hc, 0))
    l1 = s.line(lo, L)
    cap_line = s.line(L, R)
    l3 = s.line(R, hi)
    s.tangent(arc, l1)
    s.tangent(arc, l3)
    s.radius(arc, r_expr)
    s._set(s.dm.addAngularDimension(cap_line, l1, P3(-w - 0.03, u * (hc - 0.03), 0)), angle, "deg", allow_supplement=True)
    s._set(s.dm.addAngularDimension(cap_line, l3, P3(w + 0.03, u * (hc - 0.03), 0)), angle, "deg", allow_supplement=True)
    s.offset(cap_line, arc.centerSketchPoint, cap)
    s.coincident(arc.centerSketchPoint, s.o)
    return arc


# ------------------------------------------------------------------ added for job 5 (battery cradle, stand plate): points and polygons placed by expressions
def _norm(expr):
    return " ".join(str(expr).split())


def place_points(s, items):
    """Fully place sketch points from model-coordinate expressions: items = [(point, {axis: expr})]. The first point with a
    given (axis, expression text) is dimensioned from the sketch origin (Sketch.at); a later point with the same expression
    text on that axis is aligned with it instead (Fusion's solver refuses a second dimension for a coordinate another point
    already has: 'over constrained'). So two holes in one column are one dimension and one alignment, and the relation shows."""
    seen = s.__dict__.setdefault("_placed", {})
    for pt, coords in items:
        for axis, expr in coords.items():
            key = (axis, _norm(expr))
            if key in seen:
                other = [a for a in "xyz" if a != axis and s._in_plane(a)][0]
                s.align(pt, seen[key], other)
            else:
                s.at(pt, axis, expr)
                seen[key] = pt
    return [p for p, _ in items]


def polygon(s, axes, vertices, name=None):
    """A closed polygon of straight lines in Sketch s, fully constrained. axes = the two model axes of the sketch plane
    (e.g. ("x", "y")); vertices = [(expr_a, expr_b), ...] in order, as Fusion expressions (mm). Lines that come out
    horizontal or vertical in the sketch get that constraint (Sketch.line does it); every coordinate class (points tied by
    those constraints) is placed once by place_points(), so a rectangle is 4 dimensions, a plus sign 8. Returns
    (points, lines)."""
    a, b = axes
    third = [c for c in "xyz" if c not in axes][0]
    horiz = a if s._orient(a) == adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation else b
    vert = b if horiz == a else a

    def xyz(ea, eb):
        q = {third: 0.0, a: C.mm(ea), b: C.mm(eb)}
        return (q["x"], q["y"], q["z"])
    pts = [s.point(xyz(ea, eb)) for ea, eb in vertices]
    n = len(pts)
    lines = [s.line(pts[i], pts[(i + 1) % n]) for i in range(n)]
    # coordinate classes: union-find over the horizontal / vertical lines the sketch tied
    parent_h, parent_v = list(range(n)), list(range(n))      # parent_h: same horizontal-axis coordinate (vertical lines); parent_v: same vertical-axis coordinate

    def find(par, i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for i in range(n):
        j = (i + 1) % n
        g0, g1 = pts[i].geometry, pts[j].geometry
        if abs(g0.y - g1.y) < 1e-7:                           # horizontal line: same vertical-axis coordinate
            parent_v[find(parent_v, i)] = find(parent_v, j)
        elif abs(g0.x - g1.x) < 1e-7:                         # vertical line: same horizontal-axis coordinate
            parent_h[find(parent_h, i)] = find(parent_h, j)
    items = []
    done_h, done_v = set(), set()
    for i in range(n):
        coords = {}
        r = find(parent_h, i)
        if r not in done_h:
            done_h.add(r)
            members = [k for k in range(n) if find(parent_h, k) == r]
            for k in members:
                if abs(C.mm(vertices[k][0 if horiz == a else 1]) - C.mm(vertices[i][0 if horiz == a else 1])) > 1e-6:
                    raise ValueError(f"polygon {name or ''}: a vertical line joins points with different coordinates")
            coords[horiz] = vertices[i][0 if horiz == a else 1]
        r = find(parent_v, i)
        if r not in done_v:
            done_v.add(r)
            members = [k for k in range(n) if find(parent_v, k) == r]
            for k in members:
                if abs(C.mm(vertices[k][0 if vert == a else 1]) - C.mm(vertices[i][0 if vert == a else 1])) > 1e-6:
                    raise ValueError(f"polygon {name or ''}: a horizontal line joins points with different coordinates")
            coords[vert] = vertices[i][0 if vert == a else 1]
        if coords:
            items.append((pts[i], coords))
    place_points(s, items)
    return pts, lines
