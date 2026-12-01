"""Study hand: where the five couplers and their four tabs sit in the wrist bay, and do they clear it (job 6), inside Fusion.

Runs through the connector like the part scripts (import and reload _common first). Nothing saved is changed:
the saved designs wrist_collar, wrist_lid, coupler and coupler_tab are copied as temporary bodies, placed the way the
assembly inserts them (5 x coupler + 4 x coupler_tab), and the clearances are measured in an UNSAVED scratch design
(close it without saving).

    frame(digit, travel=0.0)       the pin centre and roll of cad/coupler_v2 frame() in the hand frame, mm (travel = mm
                                   along the tendon line from the open stop)
    coupler_frame / matrix(digit, travel=0.0)
                                   where the `coupler` design goes: frame(), turned half a turn about its slot axis for
                                   thumb and index (tab / pin exit on +X); matrix() is a Fusion Matrix3D (cm), for
                                   occurrences.addByInsert
    tab_matrix(digit, travel=0.0)  placement of the `coupler_tab` design for that digit: None for index (no tab); for
                                   thumb, middle, ring and little the real tab side and ring end (COUPLER_DIGITS)
    scene()                        the scratch design: collar, lid, five couplers, four tabs
    report()                       overlaps and the smallest gap of every coupler to the collar, the lid and the others
"""

import math
import sys

import adsk.core
import adsk.fusion

import _common as C

P = C.P
DIGITS = ("thumb", "index", "middle", "ring", "little")
B = sys.__dict__.setdefault("_coupler_check_bodies", {})      # survives module reloads


# ------------------------------------------------------------------ the placement (the real frame(): coupler_v2.py)
def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _unit(a):
    n = math.sqrt(sum(x * x for x in a))
    return tuple(x / n for x in a)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def tendon_line(d):
    """(wrist point at y 0, unit direction toward the comb): the straight line from the wrist crossing to the comb."""
    wx, wz = P.WRIST_TENDON_XZ[d]
    cx, cz = P.COMB_TENDON_XZ[d]
    a, b = (wx, 0.0, wz), (cx, P.WRIST_BAY_END, cz)
    return a, _unit(_sub(b, a))


def frame(d, travel=0.0, roll_extra=0.0):
    """The coupler design's axes in the hand frame: (origin, xc, yc, zc), mm. The origin is the pin centre after
    `travel` mm along the tendon line from the open stop (stack front 0.5 behind the bay face)."""
    a, u = tendon_line(d)
    y_front = -(P.WRIST_BULKHEAD_T + 0.5)
    pf = tuple(a[i] + u[i] * (y_front / u[1]) for i in range(3))
    k = travel + P.CRIMP_SLEEVE["L"] + P.COUPLER_L / 2                  # stack front -> pin centre, plus the travel
    origin = tuple(pf[i] + u[i] * k for i in range(3))
    yc = tuple(-c for c in u)
    z0 = _unit((-yc[0] * yc[2], -yc[1] * yc[2], 1.0 - yc[2] * yc[2]))   # up, square to the line
    x0 = _cross(yc, z0)
    r = math.radians(P.COUPLER_DIGITS[d][0] + roll_extra)
    zc = tuple(z0[i] * math.cos(r) + x0[i] * math.sin(r) for i in range(3))
    xc = tuple(x0[i] * math.cos(r) - z0[i] * math.sin(r) for i in range(3))
    return origin, xc, yc, zc


def _matrix(o, xc, yc, zc):
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(adsk.core.Point3D.create(o[0] / 10, o[1] / 10, o[2] / 10),
                              adsk.core.Vector3D.create(*xc), adsk.core.Vector3D.create(*yc),
                              adsk.core.Vector3D.create(*zc))
    return m


def coupler_frame(d, travel=0.0):
    """Where the `coupler` design goes for digit d: frame(), turned half a turn about its own slot axis (x and y
    reversed) for the digits whose tab (index: pin exit) is on the +X side, so the pin sticks out on that side. The body
    is the same either way (it is symmetric; the snug hole ends up in the tab's wall)."""
    o, xc, yc, zc = frame(d, travel)
    if P.COUPLER_DIGITS[d][1] > 0:
        xc, yc = tuple(-c for c in xc), tuple(-c for c in yc)
    return o, xc, yc, zc


def matrix(d, travel=0.0):
    """Matrix3D (cm) placing the `coupler` design at digit d (see coupler_frame)."""
    return _matrix(*coupler_frame(d, travel))


def tab_signs(d):
    """How the tab design (tab on -X, ring toward +Y: the coupler frame) is turned for digit d, as the signs (sx, sy, sz)
    of a half turn: tab on +X = a half turn about the tendon line (-1, 1, -1); ring toward the comb = a half turn about
    the pin axis (1, -1, -1); both = (-1, -1, 1). None for a digit with no tab (index)."""
    _, side, end = P.COUPLER_DIGITS[d]
    if end == 0:
        return None
    sx = sy = sz = 1
    if side > 0:
        sx, sz = -sx, -sz
    if end < 0:
        sy, sz = -sy, -sz
    return sx, sy, sz


def tab_frame(d, travel=0.0):
    sg = tab_signs(d)
    if sg is None:
        return None
    o, xc, yc, zc = frame(d, travel)
    return o, tuple(sg[0] * c for c in xc), tuple(sg[1] * c for c in yc), tuple(sg[2] * c for c in zc)


def tab_matrix(d, travel=0.0):
    """Matrix3D (cm) placing the `coupler_tab` design at digit d, or None for index (it has no tab)."""
    f = tab_frame(d, travel)
    return None if f is None else _matrix(*f)


def print_frames():
    for d in DIGITS:
        o, xc, yc, zc = coupler_frame(d)
        tf = tab_frame(d)
        print(f"{d:7s} coupler: origin ({o[0]:.4f}, {o[1]:.4f}, {o[2]:.4f})  roll {P.COUPLER_DIGITS[d][0]:+.0f}  "
              f"x ({xc[0]:.6f}, {xc[1]:.6f}, {xc[2]:.6f})  y ({yc[0]:.6f}, {yc[1]:.6f}, {yc[2]:.6f})  "
              f"z ({zc[0]:.6f}, {zc[1]:.6f}, {zc[2]:.6f})")
        if tf is None:
            print(f"        tab: none")
        else:
            _, tx, ty, tz = tf
            print(f"        tab: same origin  x ({tx[0]:.6f}, {tx[1]:.6f}, {tx[2]:.6f})  y ({ty[0]:.6f}, {ty[1]:.6f}, "
                  f"{ty[2]:.6f})  z ({tz[0]:.6f}, {tz[1]:.6f}, {tz[2]:.6f})")


# ------------------------------------------------------------------ bodies
def _tm():
    return adsk.fusion.TemporaryBRepManager.get()


def _close_all():
    a = C.app()
    for _ in range(20):
        docs = [d for d in a.documents if d.dataFile is not None]
        if not docs:
            break
        docs[0].close(False)


def collect(force=False):
    """Temporary copies of the collar, the lid, the coupler's body and pin and the tab (hand frame / coupler frame)."""
    if B and not force:
        return B
    B.clear()
    tm = _tm()
    for name in ("wrist_collar", "wrist_lid", "coupler", "coupler_tab"):
        C.open_existing(name)
        for comp_name, b in C.all_bodies():
            key = f"{name}: {b.name}"
            while key in B:
                key += "'"
            B[key] = tm.copy(b)
    _close_all()
    print(f"collected {len(B)} bodies: {list(B)}")
    return B


def _moved(body, m):
    t = _tm().copy(body)
    _tm().transform(t, m)
    return t


def build_bodies():
    """{key: temporary body in the hand frame}: the collar and lid, and what the assembly inserts: five `coupler`
    (body + pin) at matrix(digit) and four `coupler_tab` at tab_matrix(digit) (none for index)."""
    collect()
    out = {}
    for k in B:
        if k.startswith("wrist_collar: "):
            out["collar: " + k[len("wrist_collar: "):]] = B[k]
        elif k.startswith("wrist_lid: "):
            out["lid: " + k[len("wrist_lid: "):]] = B[k]
    body = B["coupler: Coupler body"]
    pin = B["coupler: Steel pin Ø2 × 6 (tendon loops)"]
    tab = B["coupler_tab: Pull tab (printed, glued on the pin)"]
    for d in DIGITS:
        m = matrix(d)
        out[f"{d} body"] = _moved(body, m)
        out[f"{d} pin"] = _moved(pin, m)
        tm_ = tab_matrix(d)
        if tm_ is not None:
            out[f"{d} tab"] = _moved(tab, tm_)
    return out


# ------------------------------------------------------------------ overlaps (temporary bodies)
def _bb_hit(a, b):
    p, q = a.boundingBox, b.boundingBox
    return not (p.minPoint.x > q.maxPoint.x or q.minPoint.x > p.maxPoint.x or p.minPoint.y > q.maxPoint.y or
                q.minPoint.y > p.maxPoint.y or p.minPoint.z > q.maxPoint.z or q.minPoint.z > p.maxPoint.z)


def overlap(a, b):
    if not _bb_hit(a, b):
        return 0.0
    t = _tm().copy(a)
    ok = _tm().booleanOperation(t, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return 0.0 if (not ok or t.volume * 1000 < 1e-3) else t.volume * 1000


def overlaps(bodies):
    keys = list(bodies)
    hits = []
    for i, ka in enumerate(keys):
        for kb in keys[i + 1:]:
            if ka.split()[0] == kb.split()[0] and ka.split()[0] in DIGITS:
                continue                                     # a coupler's own parts: the pin sits in its holes and bore
            if ka.split(":")[0] in ("collar", "lid") and kb.split(":")[0] in ("collar", "lid"):
                continue                                     # job 5 checked the collar and the lid
            v = overlap(bodies[ka], bodies[kb])
            if v > 0:
                hits.append((v, ka, kb))
    return hits


# ------------------------------------------------------------------ the scratch design (distances need real bodies)
def scene():
    """An UNSAVED scratch design with the collar, the lid, five couplers and four tabs. Never saved."""
    bodies = build_bodies()
    B["_last"] = dict(overlaps=overlaps(bodies))
    a = C.app()
    doc = a.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    sys._study_hand_unsaved = doc.name
    des = adsk.fusion.Design.cast(a.activeProduct)
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    C.S["design"] = des
    rt = des.rootComponent
    bf = rt.features.baseFeatures.add()
    bf.startEdit()
    keys = list(bodies)
    for k in keys:
        rt.bRepBodies.add(bodies[k], bf)
    bf.finishEdit()
    for i, k in enumerate(keys):
        rt.bRepBodies.item(i).name = k
    looks = {"collar: Collar": ("Plastic - Glossy (Blue)", "Plastic - Matte (Blue)", "ABS (Blue)"),
             "lid: Lid": ("Plastic - Glossy (Grey)", "Plastic - Matte (Grey)", "Plastic - Glossy (Gray)")}
    for i in range(rt.bRepBodies.count):
        b = rt.bRepBodies.item(i)
        nm = b.name
        if nm in looks:
            C.appearance(b, looks[nm])
        elif nm.endswith(" tab"):
            C.appearance(b, ("Plastic - Matte (Red)", "Plastic - Glossy (Red)"))
        else:
            C.appearance(b)
    print(f"scene: {rt.bRepBodies.count} bodies (unsaved: {doc.name})")
    return doc


def _attach():
    """Point _common at the active design (after a reload of _common, or in a later connector call)."""
    C.S["design"] = adsk.fusion.Design.cast(C.app().activeProduct)


def _dist(a, b):
    return C.app().measureManager.measureMinimumDistance(a, b).value * 10.0


def report():
    """Overlaps (from scene()) and the smallest gap of every digit's coupler to the collar, the lid and each other
    digit's coupler, in mm. scene() first."""
    _attach()
    rt = C.root()
    bod = {rt.bRepBodies.item(i).name: rt.bRepBodies.item(i) for i in range(rt.bRepBodies.count)}
    last = B.get("_last", {})
    print(f"overlaps: {last.get('overlaps')}")
    groups = {"collar": [k for k in bod if k == "collar: Collar"],
              "collar screws/washers/inserts": [k for k in bod if k.startswith("collar: ") and k != "collar: Collar"],
              "lid": [k for k in bod if k == "lid: Lid"],
              "lid screws": [k for k in bod if k.startswith("lid: ") and k != "lid: Lid"]}
    for d in DIGITS:
        mine = [bod[k] for k in bod if k.startswith(d + " ")]
        row = []
        for gname, keys in groups.items():
            row.append(f"{gname} {min(_dist(m, bod[k]) for m in mine for k in keys):.2f}")
        for nm in ("body", "tab", "pin"):
            k = f"{d} {nm}"
            if k in bod:
                row.append(f"{nm}->collar {_dist(bod[k], bod['collar: Collar']):.2f}")
        near = []
        for e in DIGITS:
            if e != d:
                theirs = [bod[k] for k in bod if k.startswith(e + " ")]
                near.append((min(_dist(m, t) for m in mine for t in theirs), e))
        e_min = min(near)
        row.append(f"nearest coupler {e_min[1]} {e_min[0]:.2f}")
        print(f"  {d:7s} " + "; ".join(row))
    cb = bod["collar: Collar"].boundingBox
    print(f"  collar bbox x {cb.minPoint.x * 10:.2f}..{cb.maxPoint.x * 10:.2f} y {cb.minPoint.y * 10:.2f}.."
          f"{cb.maxPoint.y * 10:.2f} z {cb.minPoint.z * 10:.2f}..{cb.maxPoint.z * 10:.2f}")


def shots(tag="inserted"):
    """Screenshots of the scene from behind (iso, lid hidden), from the comb end (Bottom view looks into the bay from
    behind) and from above."""
    _attach()
    w, h = C.fit_size()
    rt = C.root()
    for i in range(rt.bRepBodies.count):
        b = rt.bRepBodies.item(i)
        if b.name.startswith("lid: "):
            b.isLightBulbOn = False
    for v, nm in (("iso_bottom", "iso_behind"), ("bottom", "comb_end"), ("front", "above")):
        C.screenshot(f"coupler_in_bay_{tag}_{nm}.png", v, w, h)
