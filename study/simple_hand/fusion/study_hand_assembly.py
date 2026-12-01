"""Study hand: the assembly (pilot: the middle finger on its knuckle block, with working joints).

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design
`study_hand_assembly` in Odinv1/study_hand. The parts are LINKED in from their own study_hand designs
(re-run a part's script and the assembly picks up the new version), placed in the hand frame and
joined with joints you can drag.

Frame = the hand frame (D-024, params/README.md): origin on the wrist plane, +X toward the little
finger, +Y distal (toward the fingertips), +Z dorsal (back of the hand). Fusion is Y-up, so the Front
view looks at the back of the hand with the fingers pointing up the screen.

How a finger goes in (add_finger):
  1. the knuckle position comes from parameters: <DIGIT>_MCP_X = RADIAL * slot * FINGER_PITCH,
     <DIGIT>_MCP_Y = MCP_Y + MCP_Y_OFFSETS[digit], z = MCP_PIN_DORSAL_OFFSET (user parameters, so they
     show in Change Parameters; the script reads them to place the parts);
  2. the knuckle block (finger frame: MCP pin on its X axis) is linked in, shifted to that point, and
     grounded (pinned);
  3. the proximal link (same finger frame) and the distal link (its own frame, at the PIP pin) are
     linked in where they sit when the finger is straight; their bought parts are set to "ground to
     parent" so they ride with their link;
  4. as-built revolute joints: "MCP joint" (block <-> proximal, on the dowel's axis) and "PIP joint"
     (proximal <-> distal, on the PIP pin's axis), limits FINGER_ROM_MCP / FINGER_ROM_PIP. A positive
     angle bends the finger toward the palm (-Z).
Placement is not live in Fusion: a grounded block doesn't follow a parameter edit (a parameter-driven
joint origin + rigid joint was tried; the block followed it but the as-built joints left the links
behind). Change params/ and re-run the script instead.
Every finger is a pure shift of the same finger frame (no splay), as in the real hand
(research/calcs/tendon_routes.py mcp_pin, cad/palm_layout_v0 block_loc). Job 7 adds the other
fingers (call add_finger for each digit), the palm frame, thumb, wrist end, couplers and forearm.
"""

import math

import adsk.core
import adsk.fusion

import _common as C
from _common import group, local, mm, param

F = adsk.fusion
NAME = "study_hand_assembly"
DIGITS = ("index", "middle", "ring", "little")
# knuckle x position in finger pitches toward the thumb (research/calcs/tendon_routes.py SLOT)
SLOT = {"index": 1.5, "middle": 0.5, "ring": -0.5, "little": -1.5}
PARTS = ("knuckle_block", "knuckle_block_index", "finger_proximal", "finger_distal")
PILOT_DIGITS = ("middle",)


def _parameters():
    param("RADIAL", unit="")
    for n in ("FINGER_PITCH", "MCP_Y", "MCP_PIN_DORSAL_OFFSET", "FINGER_L_PROX", "FINGER_D_BASE",
              "FINGER_D_PIP", "PIP_PIN_DORSAL_OFFSET"):
        param(n)
    for k in ("index", "middle", "ring", "pinky"):
        param("MCP_Y_OFFSETS", key=k)
    param("FINGER_ROM_MCP", key=1, as_name="FINGER_ROM_MCP_MAX", unit="deg")
    param("FINGER_ROM_PIP", key=1, as_name="FINGER_ROM_PIP_MAX", unit="deg")
    local("PIP_PIN_DROP", "FINGER_D_PIP / 2 - PIP_PIN_DORSAL_OFFSET - (FINGER_D_BASE / 2 - MCP_PIN_DORSAL_OFFSET)",
          "the PIP pin sits this far palm-side of the MCP pin, so the backs of both links are flush "
          "(finger_v2.py Z_PIP)")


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


def insert(data_file, xyz):
    """Link a study_hand design in as a component, shifted to xyz (mm, hand frame)."""
    occ = C.root().occurrences.addByInsert(data_file, _shift(*xyz), True)
    # Opening the old assembly loads the part versions it last used; the insert reuses them. Refresh to
    # the latest versions (the toolbar's "out of date" refresh).
    if not C.S["doc"].isUpToDate:
        C.S["doc"].updateAllReferences()
    v = occ.component.parentDesign.parentDocument.dataFile
    if v.versionNumber != v.latestVersionNumber:
        raise RuntimeError(f"{occ.name}: linked version {v.versionNumber}, latest {v.latestVersionNumber}")
    # A linked part's bought parts (pins, screws, inserts) must be "ground to parent" in the PART's design
    # (_common.finish does it), or they stay behind when the finger bends. Setting it here doesn't stick.
    for i in range(occ.childOccurrences.count):
        if not occ.childOccurrences.item(i).isGroundToParent:
            raise RuntimeError(f"{occ.name}: bought part {occ.childOccurrences.item(i).name} is not ground to "
                               "parent; re-run that part's script")
    return occ


def _circle_edges(occ, center, radius):
    """Circular edges (assembly context) of an occurrence's own bodies with this centre and radius (mm)."""
    out = []
    for i in range(occ.bRepBodies.count):
        b = occ.bRepBodies.item(i)
        for k in range(b.edges.count):
            e = b.edges.item(k)
            g = e.geometry
            if g is None or g.curveType != adsk.core.Curve3DTypes.Circle3DCurveType or abs(g.radius * 10 - radius) > 1e-3:
                continue
            c = g.center
            if all(abs(a * 10 - b_) < 1e-3 for a, b_ in zip((c.y, c.z), center[1:])):
                out.append(e)
    return out


def _local_y_z(occ):
    """z component of the occurrence's own +Y axis in the hand frame (negative = bent toward the palm)."""
    _o, _x, y, _z = occ.transform2.getAsCoordinateSystem()
    return y.z


def revolute(name, moving, fixed, edge_occ, center, radius, rom_max_expr):
    """As-built revolute joint on a pin axis (a hole's circular edge of edge_occ), positive angle =
    flexion (the moving part's +Y turns toward -Z), limits 0 .. rom_max."""
    for e in _circle_edges(edge_occ, center, radius):
        geo = F.JointGeometry.createByCurve(e, F.JointKeyPointTypes.CenterKeyPoint)
        if geo.primaryAxisVector.x > -0.99:        # the joint Z axis (primary) along -X: right hand rule gives flexion
            continue
        inp = C.root().asBuiltJoints.createInput(moving, fixed, geo)
        inp.setAsRevoluteJointMotion(F.JointDirections.ZAxisJointDirection)
        j = C.root().asBuiltJoints.add(inp)
        j.name = name
        m = F.RevoluteJointMotion.cast(j.jointMotion)
        before = _local_y_z(moving)
        m.rotationValue = math.radians(10)
        bent = _local_y_z(moving) < before - 0.05
        m.rotationValue = 0.0
        if not bent:
            raise RuntimeError(f"{name}: +10 deg did not bend toward the palm")
        lim = m.rotationLimits
        lim.isMinimumValueEnabled = True
        lim.minimumValue = 0.0
        lim.isMaximumValueEnabled = True
        lim.maximumValue = C.ev(rom_max_expr, "deg")
        return j
    raise RuntimeError(f"{name}: no circular edge r {radius} at {center} with its axis along -X")


def add_finger(digit, files):
    """One finger (block + proximal + distal) at its knuckle, with its MCP and PIP joints."""
    exprs = mcp_exprs(digit)
    x, y, z = (mm(e) for e in exprs)
    L, drop = mm("FINGER_L_PROX"), mm("PIP_PIN_DROP")
    with group(f"Finger: {digit} (block grounded at its knuckle, two links, MCP + PIP joints)"):
        blk = insert(files["knuckle_block_index" if digit == "index" else "knuckle_block"], (x, y, z))
        blk.isGrounded = True
        prox = insert(files["finger_proximal"], (x, y, z))
        dist = insert(files["finger_distal"], (x, y + L, z - drop))
        mcp = revolute(f"MCP joint (knuckle): {digit}", prox, blk, blk, (x, y, z),
                       mm("PIN_D_HOLE") / 2, "FINGER_ROM_MCP_MAX")
        pip = revolute(f"PIP joint (middle joint): {digit}", dist, prox, prox, (x, y + L, z - drop),
                       mm("PIN_D_HOLE") / 2, "FINGER_ROM_PIP_MAX")
    return dict(block=blk, proximal=prox, distal=dist, mcp=mcp, pip=pip)


def build(digits=PILOT_DIGITS):
    des = C.open_or_create(NAME)
    _parameters()
    param("PIN_D")
    param("CLEAR_PIN_PRESS")
    local("PIN_D_HOLE", "PIN_D + CLEAR_PIN_PRESS", "the pressed-pin holes the joints sit on (block lugs, "
          "proximal's PIP lugs)")
    C.save("Study hand assembly: saved before linking the parts in")      # addByInsert needs a saved host
    files = _files()
    fingers = {d: add_finger(d, files) for d in digits}
    C.S["fingers"] = fingers
    C.finish("Study hand assembly rebuilt from study/simple_hand/fusion/study_hand_assembly.py")
    return fingers


# ------------------------------------------------------------------ checks and pictures
def _design():
    if "design" not in C.S:
        C.S["design"] = F.Design.cast(C.app().activeProduct)
    return C.S["design"]


def joints(digit="middle"):
    rt = _design().rootComponent
    out = []
    for nm in (f"MCP joint (knuckle): {digit}", f"PIP joint (middle joint): {digit}"):
        out.append(F.RevoluteJointMotion.cast(rt.asBuiltJoints.itemByName(nm).jointMotion))
    return out


def pose(mcp_deg, pip_deg, digit="middle"):
    m, p = joints(digit)
    m.rotationValue = math.radians(mcp_deg)
    p.rotationValue = math.radians(pip_deg)
    adsk.doEvents()


def _label(body):
    ctx = body.assemblyContext
    path = []
    while ctx is not None:
        path.append(ctx.component.name)
        ctx = ctx.assemblyContext
    return " / ".join(reversed(path)) + " : " + body.name


def clash(mcp_deg, pip_deg, digit="middle"):
    """Fusion interference analysis of every body in the assembly at one pose. Returns (pairs, volumes)."""
    pose(mcp_deg, pip_deg, digit)
    des = _design()
    col = adsk.core.ObjectCollection.create()
    for occ in des.rootComponent.allOccurrences:
        for i in range(occ.bRepBodies.count):
            col.add(occ.bRepBodies.item(i))
    inp = des.createInterferenceInput(col)
    inp.areCoincidentFacesIncluded = False
    res = des.analyzeInterference(inp)
    out = []
    for i in range(res.count):
        r = res.item(i)
        v = r.interferenceBody.volume * 1000
        out.append((round(v, 2), _label(r.entityOne), _label(r.entityTwo)))
    print(f"pose MCP {mcp_deg} / PIP {pip_deg}: {len(out)} interference(s) among {col.count} bodies")
    for o in sorted(out, reverse=True):
        print(f"  {o[0]:8.2f} mm3  {o[1]}  <->  {o[2]}")
    return out


def shots():
    for (a, b, tag) in ((0, 0, "open"), (90, 90, "closed")):
        pose(a, b)
        for v in ("iso", "right"):
            C.screenshot(f"assembly_{tag}_{v}.png", v)
    pose(0, 0)


def where():
    """Positions for the interface check: each occurrence's origin and the block / link bounding boxes."""
    for occ in _design().rootComponent.occurrences:
        o = occ.transform2.translation
        print(f"  {occ.name}: origin ({o.x * 10:.3f}, {o.y * 10:.3f}, {o.z * 10:.3f})")
        for i in range(occ.bRepBodies.count):
            b = occ.bRepBodies.item(i)
            bb = b.boundingBox
            print(f"    {b.name}: x {bb.minPoint.x * 10:.2f}..{bb.maxPoint.x * 10:.2f}, "
                  f"y {bb.minPoint.y * 10:.2f}..{bb.maxPoint.y * 10:.2f}, "
                  f"z {bb.minPoint.z * 10:.2f}..{bb.maxPoint.z * 10:.2f}, vol {b.volume * 1000:.1f}")
