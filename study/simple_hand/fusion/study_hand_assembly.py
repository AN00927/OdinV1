"""Study hand: the assembly (the hand: palm frame, four fingers and the thumb, with working joints).

Runs inside Fusion through the connector (loader in study/simple_hand/README.md; import and reload `thumb_geom`
after `_common`). Builds the design `study_hand_assembly` in Odinv1/study_hand. The parts are LINKED in from their
own study_hand designs (re-run a part's script and the assembly picks up the new version), placed in the hand frame
and joined with joints you can drag.

Frame = the hand frame (D-024, params/README.md): origin on the wrist plane, +X toward the little finger, +Y distal
(toward the fingertips), +Z dorsal (back of the hand). Fusion is Y-up, so the Front view looks at the back of the
hand with the fingers pointing up the screen.

What goes in, and how:
  * Palm (group "Palm"): `palm_frame` at the origin (its design is drawn in the hand frame), grounded. Each knuckle
    block (finger frame: MCP pin on its X axis) is shifted to its knuckle and held to the frame by an as-built RIGID
    joint (it is screwed to the frame's shelf). The knuckle position comes from parameters:
    <DIGIT>_MCP_X = RADIAL * slot * FINGER_PITCH, <DIGIT>_MCP_Y = MCP_Y + MCP_Y_OFFSETS[digit],
    z = MCP_PIN_DORSAL_OFFSET. Every finger is a pure shift of the same finger frame (no splay), as in the real hand
    (research/calcs/tendon_routes.py mcp_pin, cad/palm_layout_v0 block_loc).
  * Each finger (group "<Digit> finger"): the proximal link (finger frame, at the knuckle) and the distal link (its
    own frame, at the PIP pin), where they sit when the finger is straight; as-built revolute joints "<Digit> MCP"
    (block <-> proximal, on the dowel's axis) and "<Digit> PIP" (proximal <-> distal, on the PIP pin's axis), limits
    0 .. FINGER_ROM_MCP / FINGER_ROM_PIP. A positive angle bends the finger toward the palm (-Z).
  * The thumb (group "Thumb"), from thumb_geom (params thumb_frame()):
      - `thumb_module` (hand frame) at the origin, rigid joint to the frame;
      - `thumb_carrier` (hand frame, drawn at the OPPOSED stop) at the origin, as-built revolute "Thumb swing" on
        the swing axis (P0, u): the joint sits on the carrier spigot's circular edge, whose normal is u. Limits 0
        (opposed) .. THUMB_DETENT_SWING (lateral, +125.3 deg, right-handed about u, as thumb_v1 swing_loc);
      - `thumb_proximal` (finger frame) placed by the fork frame (origin = thumb MCP pin, X along the pin, Y along
        the open thumb, Z its back), revolute "Thumb MCP" on the carrier's pin hole, 0 .. THUMB_ROM_MCP;
      - `thumb_distal` at (0, THUMB_L_PROX, -PIP_PIN_DROP) in the fork frame, revolute "Thumb IP" on the proximal's
        IP pin hole, 0 .. THUMB_ROM_IP. Positive angles bend toward the palm side of the thumb (its -Z).
  * Optional demo: a motion link per finger, MCP -> PIP 1:1, SUPPRESSED (the real finger is underactuated: one
    tendon bends both joints and the split depends on the load).
Placement is not live in Fusion: the parts don't follow a parameter edit. Change params/ and re-run the script.

  * The wrist end (group "Wrist end"): `wrist_collar` at the origin (hand frame), rigid to the frame (it is screwed to
    it); `wrist_lid` at the origin, rigid to the collar.
  * The couplers (group "Couplers"): 5 x `coupler` at `coupler_check.matrix(digit)` and 4 x `coupler_tab` at
    `coupler_check.tab_matrix(digit)` (none for the index), every coupler rigid to the collar at travel 0 (the open
    stop) and each tab rigid to its coupler. The coupler design's own frame is the tendon line, so it is turned and
    tilted per digit (coupler.md).
  * The forearm (group "Forearm (layout only, provisional)"): `forearm_layout` at the origin (hand frame), rigid to
    the collar. It is a layout of blocks, not a real design.

Each occurrence carries an attribute ("study", "role") = "frame", "block:<digit>", "prox:<digit>", "dist:<digit>",
"thumb:module", "thumb:carrier", "thumb:prox", "thumb:dist", "collar", "lid", "forearm", "coupler:<digit>" and
"tab:<digit>", which the checks below use.
"""

import math

import adsk.core
import adsk.fusion

import _common as C
import coupler_check as CK
import thumb_geom as TG
from _common import group, local, mm, param

F = adsk.fusion
NAME = "study_hand_assembly"
DIGITS = ("index", "middle", "ring", "little")
# knuckle x position in finger pitches toward the thumb (research/calcs/tendon_routes.py SLOT)
SLOT = {"index": 1.5, "middle": 0.5, "ring": -0.5, "little": -1.5}
PARTS = ("palm_frame", "knuckle_block", "knuckle_block_index", "finger_proximal", "finger_distal",
         "thumb_module", "thumb_carrier", "thumb_proximal", "thumb_distal",
         "wrist_collar", "wrist_lid", "coupler", "coupler_tab", "forearm_layout")
COUPLER_DIGITS = CK.DIGITS                # thumb, index, middle, ring, little
PILOT_DIGITS = ("middle",)
SWING = "Thumb swing (opposed ↔ lateral)"
ATTR = "study"


def _parameters():
    param("RADIAL", unit="")
    for n in ("FINGER_PITCH", "MCP_Y", "MCP_PIN_DORSAL_OFFSET", "FINGER_L_PROX", "FINGER_D_BASE",
              "FINGER_D_PIP", "PIP_PIN_DORSAL_OFFSET", "THUMB_L_PROX", "TENDON_TRAVEL"):
        param(n)
    for k in ("index", "middle", "ring", "pinky"):
        param("MCP_Y_OFFSETS", key=k)
    param("FINGER_ROM_MCP", key=1, as_name="FINGER_ROM_MCP_MAX", unit="deg")
    param("FINGER_ROM_PIP", key=1, as_name="FINGER_ROM_PIP_MAX", unit="deg")
    param("THUMB_ROM_MCP", key=1, as_name="THUMB_ROM_MCP_MAX", unit="deg")
    param("THUMB_ROM_IP", key=1, as_name="THUMB_ROM_IP_MAX", unit="deg")
    param("THUMB_DETENT_SWING", unit="deg")
    local("PIP_PIN_DROP", "FINGER_D_PIP / 2 - PIP_PIN_DORSAL_OFFSET - (FINGER_D_BASE / 2 - MCP_PIN_DORSAL_OFFSET)",
          "the PIP pin sits this far palm-side of the MCP pin, so the backs of both links are flush "
          "(finger_v2.py Z_PIP); the thumb's IP pin the same")


def _key(digit):
    return "pinky" if digit == "little" else digit


def mcp_exprs(digit):
    """Hand-frame position of a digit's MCP pin centre as three parameter names (added on first use)."""
    D = digit.upper()
    local(f"{D}_MCP_X", f"RADIAL * {SLOT[digit]} * FINGER_PITCH",
          f"{digit} knuckle: {abs(SLOT[digit])} finger pitch{'es' if abs(SLOT[digit]) > 1 else ''} toward the "
          f"{'thumb' if SLOT[digit] > 0 else 'little finger'} from the centre line (tendon_routes.py mcp_pin)")
    local(f"{D}_MCP_Y", f"MCP_Y + MCP_Y_OFFSETS_{_key(digit)}",
          f"{digit} knuckle: MCP_Y plus its step on the knuckle arc")
    return f"{D}_MCP_X", f"{D}_MCP_Y", "MCP_PIN_DORSAL_OFFSET"


def mcp_point(digit):
    return tuple(mm(e) for e in mcp_exprs(digit))


# ------------------------------------------------------------------ placing parts
def _files():
    folder = C.S["folder"]
    out = {}
    for n in PARTS:
        df = C._find(folder.dataFiles, n)
        if df is None:
            raise RuntimeError(f"study_hand/{n} not found: build it first")
        out[n] = df
    return out


def _shift(x, y, z):
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(x / 10, y / 10, z / 10)
    return m


def _P(p):
    return adsk.core.Point3D.create(*(c / 10 for c in p))


def _V(v):
    return adsk.core.Vector3D.create(*v)


def _frame(o, x, y, z):
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(_P(o), _V(x), _V(y), _V(z))
    return m


def insert(data_file, where, role):
    """Link a study_hand design in as a component at `where` (an (x, y, z) shift in mm, or a Matrix3D)."""
    m = where if isinstance(where, adsk.core.Matrix3D) else _shift(*where)
    occ = C.root().occurrences.addByInsert(data_file, m, True)
    # Opening the old assembly loads the part versions it last used; the insert reuses them. Refresh to
    # the latest versions (the toolbar's "out of date" refresh).
    if not C.S["doc"].isUpToDate:
        C.S["doc"].updateAllReferences()
    v = occ.component.parentDesign.parentDocument.dataFile
    if v.versionNumber != v.latestVersionNumber:
        raise RuntimeError(f"{occ.name}: linked version {v.versionNumber}, latest {v.latestVersionNumber}")
    # A linked part's bought parts (pins, screws, inserts) must be "ground to parent" in the PART's design
    # (_common.finish does it), or they stay behind when the part moves. Setting it here doesn't stick.
    for i in range(occ.childOccurrences.count):
        if not occ.childOccurrences.item(i).isGroundToParent:
            raise RuntimeError(f"{occ.name}: bought part {occ.childOccurrences.item(i).name} is not ground to "
                               "parent; re-run that part's script")
    occ.attributes.add(ATTR, "role", role)
    # (Fusion keeps its own "Component Insert <design>:n" name on the insert's timeline row: setting it is ignored)
    return occ


def _rename(tl_obj, name):
    try:
        tl_obj.name = name
    except Exception as exc:                 # a name is cosmetic: report it, don't stop the build
        print(f"  note: could not name timeline item {tl_obj.name!r}: {exc}")


def _axis_edges(occ, point, axis, radius):
    """Circular edges of an occurrence's own bodies (assembly context) with this radius (mm), centred on the line
    (point, axis) and lying square to it."""
    out = []
    for i in range(occ.bRepBodies.count):
        b = occ.bRepBodies.item(i)
        for k in range(b.edges.count):
            e = b.edges.item(k)
            g = e.geometry
            if g is None or g.curveType != adsk.core.Curve3DTypes.Circle3DCurveType or abs(g.radius * 10 - radius) > 1e-3:
                continue
            n = (g.normal.x, g.normal.y, g.normal.z)
            if abs(abs(C.vdot(n, axis)) - 1) > 1e-6:
                continue
            d = C.vadd((g.center.x * 10, g.center.y * 10, g.center.z * 10), point, -1.0)
            t = C.vdot(d, axis)
            if C.vdot(d, d) - t * t > 1e-6:
                continue
            out.append(e)
    return out


def _joint_geo(edge_occ, point, axis, radius, want):
    """Joint geometry on a pin axis whose primary (Z) axis points along `want` (the right-hand rule then gives the
    positive direction). Fusion reports the primary axis in the edge occurrence's own frame, so `want` is turned
    into that frame first (it matters for the thumb's links, which are placed turned)."""
    inv = edge_occ.transform2.copy()
    inv.invert()
    w = _V(want)
    w.transformBy(inv)
    for e in _axis_edges(edge_occ, point, axis, radius):
        geo = F.JointGeometry.createByCurve(e, F.JointKeyPointTypes.CenterKeyPoint)
        v = geo.primaryAxisVector
        if v.x * w.x + v.y * w.y + v.z * w.z > 0.999:
            return geo
    raise RuntimeError(f"no circular edge r {radius} on {edge_occ.name} at {point} with its normal along {want}")


def _axes(occ):
    _o, x, y, z = occ.transform2.getAsCoordinateSystem()
    return tuple((a.x, a.y, a.z) for a in (x, y, z))


def _limits(motion, lo_deg, hi_expr):
    lim = motion.rotationLimits
    lim.isMinimumValueEnabled = True
    lim.minimumValue = math.radians(lo_deg)
    lim.isMaximumValueEnabled = True
    lim.maximumValue = C.ev(hi_expr, "deg")


def revolute(name, moving, fixed, edge_occ, center, radius, axis, rom_max_expr):
    """As-built revolute joint on a pin axis, positive angle = flexion: the moving link's +Y turns toward its own
    -Z (palm side). `axis` = the link's +X in the hand frame; the joint axis is along -X (right-hand rule)."""
    geo = _joint_geo(edge_occ, center, axis, radius, tuple(-a for a in axis))
    inp = C.root().asBuiltJoints.createInput(moving, fixed, geo)
    inp.setAsRevoluteJointMotion(F.JointDirections.ZAxisJointDirection)
    j = C.root().asBuiltJoints.add(inp)
    j.name = name
    m = F.RevoluteJointMotion.cast(j.jointMotion)
    _x, _y, back = _axes(moving)
    m.rotationValue = math.radians(10)
    bent = C.vdot(_axes(moving)[1], back)
    m.rotationValue = 0.0
    if not bent < -0.15:                       # sin(-10 deg) = -0.17
        raise RuntimeError(f"{name}: +10 deg did not bend toward the palm side ({bent:.3f})")
    _limits(m, 0.0, rom_max_expr)
    return j


def rigid(name, moving, fixed):
    inp = C.root().asBuiltJoints.createInput(moving, fixed, None)
    inp.setAsRigidJointMotion()
    j = C.root().asBuiltJoints.add(inp)
    j.name = name
    return j


def add_block(digit, files, frame=None):
    """A knuckle block at its knuckle: rigid to the frame, or grounded when there is no frame (the pilot)."""
    blk = insert(files["knuckle_block_index" if digit == "index" else "knuckle_block"], mcp_point(digit),
                 f"block:{digit}")
    if frame is None:
        blk.isGrounded = True
    else:
        rigid(f"{digit.capitalize()} knuckle block on the frame (rigid: screwed to its shelf)", blk, frame)
    return blk


def add_finger(digit, files, blk=None):
    """One finger's two links at its knuckle, with its MCP and PIP joints (and its block, if not given)."""
    x, y, z = mcp_point(digit)
    L, drop = mm("FINGER_L_PROX"), mm("PIP_PIN_DROP")
    D = digit.capitalize()
    with group(f"{D} finger: two links, MCP + PIP joints"):
        if blk is None:
            blk = add_block(digit, files)
        prox = insert(files["finger_proximal"], (x, y, z), f"prox:{digit}")
        dist = insert(files["finger_distal"], (x, y + L, z - drop), f"dist:{digit}")
        X = (1.0, 0.0, 0.0)
        mcp = revolute(f"{D} MCP (knuckle)", prox, blk, blk, (x, y, z), mm("PIN_D_HOLE") / 2, X, "FINGER_ROM_MCP_MAX")
        pip = revolute(f"{D} PIP (middle joint)", dist, prox, prox, (x, y + L, z - drop), mm("PIN_D_HOLE") / 2, X,
                       "FINGER_ROM_PIP_MAX")
    return dict(block=blk, proximal=prox, distal=dist, mcp=mcp, pip=pip)


def add_thumb(files, frame):
    """Thenar module (rigid to the frame), carrier (swing joint on the swing axis), two links (MCP + IP joints)."""
    g = TG.axes("opposed")
    fork = _frame(g["mcp"], g["fx"], g["fy"], g["fz"])
    ip_local = (0.0, mm("THUMB_L_PROX"), -mm("PIP_PIN_DROP"))
    ip = TG.fork_point(g, ip_local[1], ip_local[2])
    dist_m = _frame(ip, g["fx"], g["fy"], g["fz"])
    r_pin = mm("PIN_D_HOLE") / 2
    with group("Thumb: module (rigid), carrier (swing joint), two links (MCP + IP joints)"):
        mod = insert(files["thumb_module"], (0, 0, 0), "thumb:module")
        rigid("Thenar module on the frame (rigid: 2 screws into the seat)", mod, frame)
        car = insert(files["thumb_carrier"], (0, 0, 0), "thumb:carrier")
        # swing: on the spigot's circular edge (radius THUMB_SPIGOT_D / 2), axis +u
        geo = _joint_geo(car, g["P0"], g["u"], C.P.THUMB_SPIGOT_D / 2, g["u"])
        inp = C.root().asBuiltJoints.createInput(car, mod, geo)
        inp.setAsRevoluteJointMotion(F.JointDirections.ZAxisJointDirection)
        sw = C.root().asBuiltJoints.add(inp)
        sw.name = SWING
        m = F.RevoluteJointMotion.cast(sw.jointMotion)
        m.rotationValue = math.radians(10)
        rot = adsk.core.Matrix3D.create()
        rot.setToRotation(math.radians(10), _V(g["u"]), _P(g["P0"]))
        want = _P(g["mcp"])
        want.transformBy(rot)
        got = _P(g["mcp"])
        got.transformBy(car.transform2)
        m.rotationValue = 0.0
        if got.distanceTo(want) * 10 > 1e-3:
            raise RuntimeError(f"{SWING}: +10 deg is not a right-handed turn about u ({got.distanceTo(want) * 10:.3f} mm)")
        _limits(m, 0.0, "THUMB_DETENT_SWING")
        prox = insert(files["thumb_proximal"], fork, "thumb:prox")
        mcp = revolute("Thumb MCP (knuckle)", prox, car, car, g["mcp"], r_pin, g["fx"], "THUMB_ROM_MCP_MAX")
        dist = insert(files["thumb_distal"], dist_m, "thumb:dist")
        ipj = revolute("Thumb IP (tip joint)", dist, prox, prox, ip, r_pin, g["fx"], "THUMB_ROM_IP_MAX")
    return dict(module=mod, carrier=car, proximal=prox, distal=dist, swing=sw, mcp=mcp, ip=ipj)


def add_wrist_end(files, frame):
    """Collar at the origin, rigid to the frame (4 screws + 2 dowels); lid at the origin, rigid to the collar."""
    with group("Wrist end: collar (rigid to the frame) + lid (rigid to the collar)"):
        col = insert(files["wrist_collar"], (0, 0, 0), "collar")
        rigid("Wrist collar on the frame (rigid: 4 screws and 2 dowels)", col, frame)
        lid = insert(files["wrist_lid"], (0, 0, 0), "lid")
        rigid("Wrist lid on the collar (rigid: 2 screws)", lid, col)
    return col, lid


def slider(name, moving, fixed, line_dir, max_expr):
    """As-built slider along `line_dir` (a unit vector in the hand frame), 0 .. max_expr (travel toward +line_dir).
    A joint's slide runs along its own Z axis, and the joint made on a straight edge has its Z axis along that edge,
    so the joint sits on one of the moving part's straight edges that run along line_dir. (A custom slide direction
    given as an edge was ignored by the API: the slide ran along the pin axis.) The edge that makes +1 mm of slide
    move the part along +line_dir is used."""
    cand = []
    for i in range(moving.bRepBodies.count):
        b = moving.bRepBodies.item(i)
        for k in range(b.edges.count):
            e = b.edges.item(k)
            g = e.geometry
            if g is None or g.curveType != adsk.core.Curve3DTypes.Line3DCurveType:
                continue
            v = (g.endPoint.x - g.startPoint.x, g.endPoint.y - g.startPoint.y, g.endPoint.z - g.startPoint.z)
            n = math.sqrt(C.vdot(v, v))
            if n > 1e-9 and abs(abs(C.vdot(v, line_dir)) / n - 1) < 1e-6:
                cand.append((C.vdot(v, line_dir) / n, e))
    cand.sort(key=lambda t: -t[0])                       # edges that already run along +line_dir first
    if not cand:
        raise RuntimeError(f"{name}: no straight edge along the tendon line on {moving.name}")
    seen = []
    for sign, edge in cand:
        geo = F.JointGeometry.createByCurve(edge, F.JointKeyPointTypes.MiddleKeyPoint)
        inp = C.root().asBuiltJoints.createInput(moving, fixed, geo)
        inp.setAsSliderJointMotion(F.JointDirections.ZAxisJointDirection)
        j = C.root().asBuiltJoints.add(inp)
        m = F.SliderJointMotion.cast(j.jointMotion)
        o0 = moving.transform2.translation
        m.slideValue = 0.1                                # 1 mm
        adsk.doEvents()
        o1 = moving.transform2.translation
        step = ((o1.x - o0.x) * 10, (o1.y - o0.y) * 10, (o1.z - o0.z) * 10)
        moved = C.vdot(step, line_dir)
        m.slideValue = 0.0
        if moved > 0.99:
            break
        seen.append((round(sign, 3), tuple(round(c, 4) for c in step)))
        j.deleteMe()                                      # wrong way round: try the next edge
    else:
        raise RuntimeError(f"{name}: no edge gave a slide along +{line_dir}: {len(cand)} edges, moves {seen}")
    j.name = name
    lim = m.slideLimits
    lim.isMinimumValueEnabled = True
    lim.minimumValue = 0.0
    lim.isMaximumValueEnabled = True
    lim.maximumValue = C.ev(max_expr, "mm")
    return j


def add_couplers(files, col, sliders=True):
    """5 couplers at coupler_check.matrix(digit) and 4 pull tabs at tab_matrix(digit) (none for the index). Each coupler
    is joined to the collar by an as-built SLIDER along its tendon line (0 = the open stop, up to TENDON_TRAVEL toward
    the comb), or rigid (sliders=False); each tab is rigid to its coupler."""
    out = {}
    with group("Couplers: 5 couplers + 4 pull tabs (sliders along the tendons, 0 = open stop)" if sliders
               else "Couplers: 5 couplers + 4 pull tabs (rigid at travel 0)"):
        for d in COUPLER_DIGITS:
            D = d.capitalize()
            cp = insert(files["coupler"], CK.matrix(d), f"coupler:{d}")
            if sliders:
                _a, u = CK.tendon_line(d)                  # toward the comb
                slider(f"{D} coupler travel (slides along its tendon, 0 = open stop)", cp, col, u, "TENDON_TRAVEL")
            else:
                rigid(f"{D} coupler on the collar (rigid, at the open stop: travel 0)", cp, col)
            tab = None
            tm_ = CK.tab_matrix(d)
            if tm_ is not None:
                tab = insert(files["coupler_tab"], tm_, f"tab:{d}")
                rigid(f"{D} pull tab on its coupler (rigid)", tab, cp)
            out[d] = dict(coupler=cp, tab=tab)
    return out


def add_forearm(files, col):
    """The forearm layout at the origin (hand frame), rigid to the collar (it starts at y -47, the collar's end)."""
    with group("Forearm (layout only, provisional): rigid to the collar"):
        fa = insert(files["forearm_layout"], (0, 0, 0), "forearm")
        rigid("Forearm layout on the collar (rigid; provisional layout)", fa, col)
    return fa


def motion_links(fingers):
    """Demo: MCP -> PIP 1:1 per finger, made SUPPRESSED (off). Unsuppress one to see a 'fixed' coupling."""
    out = []
    for d, f in fingers.items():
        inp = C.root().motionLinks.createInput(f["mcp"], f["pip"])
        inp.valueOne = adsk.core.ValueInput.createByString("90 deg")
        inp.valueTwo = adsk.core.ValueInput.createByString("90 deg")
        ml = C.root().motionLinks.add(inp)
        ml.name = f"{d.capitalize()} demo: MCP drives PIP 1:1 (off; the real finger is underactuated)"
        ml.isSuppressed = True
        out.append(ml)
    return out


def build(digits=DIGITS, thumb=True, links=True, wrist=True, name=NAME):
    C.open_or_create(name)
    _parameters()
    param("PIN_D")
    param("CLEAR_PIN_PRESS")
    local("PIN_D_HOLE", "PIN_D + CLEAR_PIN_PRESS", "the pressed-pin holes the joints sit on (block lugs, "
          "the links' PIP / IP lugs, the carrier's fork)")
    C.save("Study hand assembly: saved before linking the parts in")      # addByInsert needs a saved host
    files = _files()
    with group("Palm: frame (grounded) + knuckle blocks (rigid joints)"):
        frame = insert(files["palm_frame"], (0, 0, 0), "frame")
        frame.isGrounded = True
        tl = C.design().timeline
        _rename(tl.item(tl.count - 1), "Ground the palm frame (fixed in space: everything hangs off it)")
        blocks = {d: add_block(d, files, frame) for d in digits}
    fingers = {d: add_finger(d, files, blocks[d]) for d in digits}
    th = add_thumb(files, frame) if thumb else None
    if wrist:
        col, lid = add_wrist_end(files, frame)
        C.S["couplers"] = add_couplers(files, col)
        C.S["forearm"] = add_forearm(files, col)
    if links:
        mls = motion_links(fingers)
        tl = C.design().timeline
        idx = [ml.timelineObject.index for ml in mls]
        if len(idx) > 1:
            g = tl.timelineGroups.add(min(idx), max(idx))
            g.name = "Demo motion links (suppressed)"
            C.S["groups"].append(g.name)
    C.S["fingers"], C.S["thumb"] = fingers, th
    C.finish("Study hand assembly (whole hand + wrist end, couplers, forearm layout) rebuilt from "
             "study/simple_hand/fusion/study_hand_assembly.py", verbose=False)
    return fingers, th


# ------------------------------------------------------------------ poses
def _design():
    return F.Design.cast(C.app().activeProduct)


def _rt():
    return _design().rootComponent


def _motion(name):
    j = _rt().asBuiltJoints.itemByName(name)
    if j is None:
        raise KeyError(name)
    return F.RevoluteJointMotion.cast(j.jointMotion)


def joints(digit="middle"):
    D = digit.capitalize()
    return [_motion(f"{D} MCP (knuckle)"), _motion(f"{D} PIP (middle joint)")]


def pose(mcp_deg, pip_deg, digit="middle"):
    m, p = joints(digit)
    m.rotationValue = math.radians(mcp_deg)
    p.rotationValue = math.radians(pip_deg)
    adsk.doEvents()


def coupler_travel(digit, mm_):
    """Slide a coupler (and its tab) mm_ along its tendon from the open stop (0 .. TENDON_TRAVEL = 25.5)."""
    j = _rt().asBuiltJoints.itemByName(f"{digit.capitalize()} coupler travel (slides along its tendon, 0 = open stop)")
    if j is None:
        raise KeyError(digit)
    F.SliderJointMotion.cast(j.jointMotion).slideValue = mm_ / 10.0
    adsk.doEvents()


def thumb_pose(swing_deg, mcp_deg, ip_deg):
    _motion(SWING).rotationValue = math.radians(swing_deg)
    _motion("Thumb MCP (knuckle)").rotationValue = math.radians(mcp_deg)
    _motion("Thumb IP (tip joint)").rotationValue = math.radians(ip_deg)
    adsk.doEvents()


# (name, {digit: (MCP, PIP)}, thumb (swing as a fraction of THUMB_DETENT_SWING, MCP, IP)).
# pinch / key: cad/thumb_rig_v0 POSES, as cad/palm_frame_v1 assemblies() poses them (ring and little as middle).
CURLED = (90.0, 85.0)
POSES = {
    "open": ({d: (0, 0) for d in DIGITS}, (0.0, 0, 0)),
    "closed": ({d: (90, 90) for d in DIGITS}, (0.0, 0, 0)),
    "fist_90_85": ({d: CURLED for d in DIGITS}, (0.0, 0, 0)),
    "closed_lateral": ({d: (90, 90) for d in DIGITS}, (1.0, 0, 0)),
    "pinch": (dict(index=(80.2, 11.3), middle=CURLED, ring=CURLED, little=CURLED), (0.0, 14.0, 0.9)),
    "key": (dict(index=(90.0, 60.6), middle=CURLED, ring=CURLED, little=CURLED), (1.0, 60.0, 72.0)),
    "swing_1/4": ({d: (0, 0) for d in DIGITS}, (0.25, 0, 0)),
    "swing_1/2": ({d: (0, 0) for d in DIGITS}, (0.5, 0, 0)),
    "swing_3/4": ({d: (0, 0) for d in DIGITS}, (0.75, 0, 0)),
}


def set_pose(name):
    for dg in COUPLER_DIGITS:                            # every pose has the couplers at their open stop
        coupler_travel(dg, 0.0)
    fingers, (frac, c, d) = POSES[name]
    for dg, (a, b) in fingers.items():
        pose(a, b, dg)
    thumb_pose(frac * C.P.THUMB_DETENT_SWING, c, d)


# ------------------------------------------------------------------ checks
def roles():
    """{role: occurrence} from the ("study", "role") attributes."""
    out = {}
    for a in _design().findAttributes(ATTR, "role"):
        occ = F.Occurrence.cast(a.parent)
        if occ is not None:
            out[a.value] = occ
    return out


def bodies_of(occ):
    """Every body of an occurrence and its bought parts (assembly context)."""
    out = [occ.bRepBodies.item(i) for i in range(occ.bRepBodies.count)]
    for i in range(occ.childOccurrences.count):
        out += bodies_of(occ.childOccurrences.item(i))
    return out


def _label(body):
    """'<role> / <bought part> : <body>' (role from the top occurrence's attribute, e.g. dist:index)."""
    ctx = body.assemblyContext
    path = []
    while ctx is not None:
        a = ctx.attributes.itemByName(ATTR, "role") if ctx.assemblyContext is None else None
        path.append(a.value if a else ctx.component.name)
        ctx = ctx.assemblyContext
    return " / ".join(reversed(path)) + " : " + body.name


def _top(body):
    ctx = body.assemblyContext
    while ctx is not None and ctx.assemblyContext is not None:
        ctx = ctx.assemblyContext
    return ctx


# regions for the clash check: each finger with the frame and its neighbours' blocks; the thumb with the frame and
# the index and middle fingers; the wrist end, the couplers and the forearm (they don't move with the poses)
COUPLER_ROLES = tuple(f"coupler:{d}" for d in COUPLER_DIGITS) + tuple(f"tab:{d}" for d in COUPLER_DIGITS if d != "index")
REGIONS = {
    "index": ("frame", "block:index", "prox:index", "dist:index", "block:middle", "thumb:module"),
    "middle": ("frame", "block:middle", "prox:middle", "dist:middle", "block:index", "block:ring"),
    "ring": ("frame", "block:ring", "prox:ring", "dist:ring", "block:middle", "block:little"),
    "little": ("frame", "block:little", "prox:little", "dist:little", "block:ring"),
    "thumb": ("frame", "thumb:module", "thumb:carrier", "thumb:prox", "thumb:dist", "block:index", "prox:index",
              "dist:index", "prox:middle", "dist:middle", "block:middle"),
    "wrist": ("frame", "collar", "lid"),
    "couplers": ("collar", "lid") + COUPLER_ROLES,
    "forearm": ("collar", "lid", "forearm"),
}
# the whole assembly in one interference run (about 125 bodies, 1-2 s)
REGIONS["whole"] = (("frame",) + tuple(f"{k}:{d}" for k in ("block", "prox", "dist") for d in DIGITS) +
                    ("thumb:module", "thumb:carrier", "thumb:prox", "thumb:dist", "collar", "lid", "forearm") +
                    COUPLER_ROLES)
HAND_REGIONS = ("index", "middle", "ring", "little", "thumb")
STATIC_REGIONS = ("wrist", "couplers", "forearm")


def clash(pose_name=None, regions=None, brief=False):
    """Fusion interference analysis per region at a pose (from POSES, or the current one). Returns
    {(a, b): (volume, same_part)} over the regions given (default: the five hand regions; STATIC_REGIONS =
    wrist end, couplers, forearm; "whole" = every part at once; a pair found twice is listed once)."""
    if pose_name:
        set_pose(pose_name)
    des, R = _design(), roles()
    found = {}
    for reg in (regions or HAND_REGIONS):
        col = adsk.core.ObjectCollection.create()
        for role in REGIONS[reg]:
            if role in R:
                for b in bodies_of(R[role]):
                    col.add(b)
        inp = des.createInterferenceInput(col)
        inp.areCoincidentFacesIncluded = False
        res = des.analyzeInterference(inp)
        cands = [col.item(i) for i in range(col.count)]
        for i in range(res.count):
            r = res.item(i)
            # the results come back as native bodies (no assembly path): find the proxies by name + where the
            # overlap is
            bb = r.interferenceBody.boundingBox
            ctr = adsk.core.Point3D.create((bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.y + bb.maxPoint.y) / 2,
                                           (bb.minPoint.z + bb.maxPoint.z) / 2)
            pair = []
            for ent in (r.entityOne, r.entityTwo):
                hits = [c for c in cands if c.nativeObject == ent and c.boundingBox.contains(ctr)]
                if len(hits) > 1:
                    inside = [c for c in hits if c.pointContainment(ctr) !=
                              F.PointContainment.PointOutsidePointContainment]
                    hits = inside or hits
                pair.append(hits[0] if hits else ent)
            a, b = _label(pair[0]), _label(pair[1])
            key = tuple(sorted((a, b)))
            same = _top(pair[0]) is not None and _top(pair[0]) == _top(pair[1])
            found[key] = (round(r.interferenceBody.volume * 1000, 2), same)
    own = sorted((v, a, b) for (a, b), (v, same) in found.items() if same)
    if brief:
        print(f"pose {pose_name or '(current)'}: {len(found)} interference(s); {len(own)} inside one part "
              f"(screw shank in its own pilot: {sum(v for v, a, b in own):.2f} mm3 in all)")
    else:
        print(f"pose {pose_name or '(current)'}: {len(found)} interference(s); {len(own)} inside one part "
              f"(screw shank in its own pilot): " + ", ".join(f"{a.split(' ')[0]} {v}" for v, a, b in own))
    for (a, b), (v, same) in sorted(found.items(), key=lambda kv: -kv[1][0]):
        if not same:
            print(f"  {v:8.2f} mm3  {a}  <->  {b}")
    return found


def tip_gap():
    """Smallest distance between the thumb's distal link and the index's distal link (mm; 0 if they touch)."""
    R = roles()
    mm_ = C.app().measureManager
    a = R["thumb:dist"].bRepBodies.item(0)
    b = R["dist:index"].bRepBodies.item(0)
    r = mm_.measureMinimumDistance(a, b)
    tm = F.TemporaryBRepManager.get()
    t = tm.copy(a)
    ok = tm.booleanOperation(t, tm.copy(b), F.BooleanTypes.IntersectionBooleanType)
    ov = t.volume * 1000 if ok else 0.0
    if ov > 0:
        bb = t.boundingBox
        print(f"  overlap box x {bb.minPoint.x * 10:.2f}..{bb.maxPoint.x * 10:.2f}, y {bb.minPoint.y * 10:.2f}.."
              f"{bb.maxPoint.y * 10:.2f}, z {bb.minPoint.z * 10:.2f}..{bb.maxPoint.z * 10:.2f}")
    p, q = r.positionOne, r.positionTwo
    print(f"tip gap thumb distal <-> index distal: {r.value * 10:.3f} mm, overlap {ov:.3f} mm3 "
          f"(thumb at {p.x * 10:.2f}, {p.y * 10:.2f}, {p.z * 10:.2f}; index at {q.x * 10:.2f}, {q.y * 10:.2f}, "
          f"{q.z * 10:.2f})")
    return r.value * 10, ov


def fit(pose_name, path=None):
    """For the fit check against cad/palm_frame_v1/export/assembly_<pose>.step: per part (role) its main body's tight
    hand-frame box (MeasureManager.getOrientedBoundingBox along X, Y) and its pin-hole cylinders (dia 3.0 / 3.2:
    axis, a point on it), mm. Written as JSON to `path` (or printed); the comparison runs outside Fusion."""
    import json
    set_pose(pose_name)
    R = roles()
    mmg = C.app().measureManager
    X, Y = adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0)
    out = {}
    for role, occ in sorted(R.items()):
        items = [(role, occ.bRepBodies.item(0))]
        if role == "thumb:carrier":                 # the pulley rides on the carrier's pin
            for b in bodies_of(occ):
                if b.name.startswith("Pulley"):
                    items.append(("thumb:pulley", b))
        for key, b in items:
            ob = mmg.getOrientedBoundingBox(b, X, Y)
            c = ob.centerPoint
            half = (ob.length / 2, ob.width / 2, ob.height / 2)
            box = [round((cc - h) * 10, 3) for cc, h in zip((c.x, c.y, c.z), half)] + \
                  [round((cc + h) * 10, 3) for cc, h in zip((c.x, c.y, c.z), half)]
            holes = [h for h in C.cylinders(b) if abs(h[0] - 3.0) < 0.01 or abs(h[0] - 3.2) < 0.01]
            out[key] = dict(box=[box[0], box[3], box[1], box[4], box[2], box[5]], vol=round(b.volume * 1000, 1),
                            holes=holes)
    set_pose("open")
    if path:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)
        print(f"fit data for {pose_name}: {len(out)} parts -> {path}")
    else:
        print(json.dumps(out))
    return out


# ------------------------------------------------------------------ pictures

def shot_from(path, eye_dir, width=1600, height=1200):
    """Screenshot looking from direction eye_dir (hand frame; Fusion is Y-up, so +Y stays up the screen)."""
    import os
    if not os.path.isabs(path):
        path = os.path.join(C.RENDERS, path)
    vp = C.app().activeViewport
    cam = vp.camera
    t = cam.target
    n = math.sqrt(sum(c * c for c in eye_dir))
    cam.eye = adsk.core.Point3D.create(t.x + 50 * eye_dir[0] / n, t.y + 50 * eye_dir[1] / n, t.z + 50 * eye_dir[2] / n)
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    cam.isFitView = True
    vp.camera = cam
    vp.fit()
    vp.refresh()
    adsk.doEvents()
    if not vp.saveAsImageFile(path, width, height):
        raise RuntimeError(f"could not save {path}")
    print("screenshot", path)


PALM_THUMB = (-1.0, -0.35, -1.0)        # from the palm side and the thumb side, a little from below
PALM_SIDE = (-0.35, -0.3, -1.0)


def shots():
    """The whole assembly open (iso, Front = the back of the hand, Right, palm side) and closed with the thumb lateral
    (iso, Right); then pinch and key from the palm and thumb side with the forearm, lid and couplers hidden (so the
    hand fills the picture). Joint glyphs off."""
    rt = _rt()
    rt.isJointsFolderLightBulbOn = False
    set_pose("open")
    C.screenshot("assembly_open_iso.png", "iso")
    C.screenshot("assembly_open_front.png", "front")
    C.screenshot("assembly_open_right.png", "right")
    shot_from("assembly_open_palm.png", PALM_SIDE)
    set_pose("closed_lateral")
    C.screenshot("assembly_closed_iso.png", "iso")
    C.screenshot("assembly_closed_right.png", "right")
    R = roles()
    wrist = [R[k] for k in ("collar", "lid", "forearm") + COUPLER_ROLES if k in R]
    for o in wrist:
        o.isLightBulbOn = False
    set_pose("pinch")
    shot_from("assembly_pinch_palm.png", PALM_THUMB)
    C.screenshot("assembly_pinch_left.png", "left")
    set_pose("key")
    shot_from("assembly_key_palm.png", PALM_THUMB)
    C.screenshot("assembly_key_left.png", "left")
    for o in wrist:
        o.isLightBulbOn = True
    set_pose("open")
    rt.isJointsFolderLightBulbOn = True


def where():
    """Positions for the interface check: each occurrence's origin and its bodies' bounding boxes."""
    for occ in _rt().occurrences:
        o = occ.transform2.translation
        print(f"  {occ.name}: origin ({o.x * 10:.3f}, {o.y * 10:.3f}, {o.z * 10:.3f})")
        for i in range(occ.bRepBodies.count):
            b = occ.bRepBodies.item(i)
            bb = b.boundingBox
            print(f"    {b.name}: x {bb.minPoint.x * 10:.2f}..{bb.maxPoint.x * 10:.2f}, "
                  f"y {bb.minPoint.y * 10:.2f}..{bb.maxPoint.y * 10:.2f}, "
                  f"z {bb.minPoint.z * 10:.2f}..{bb.maxPoint.z * 10:.2f}, vol {b.volume * 1000:.1f}")
