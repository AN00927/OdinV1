"""Study hand: fit and clash check of the study thumb on the study palm frame (job 4), inside Fusion.

Runs through the connector like the part scripts. It copies every body of the saved designs palm_frame,
thumb_module, thumb_carrier, thumb_proximal and thumb_distal as temporary bodies (nothing is saved or changed), adds
the real index knuckle block (cad/palm_frame_v1/export/knuckle_block_index.step, at the index knuckle), poses the
carrier and the thumb links, and measures every overlap with Fusion's own Boolean.

Poses: the carrier turns about the swing axis by dphi from the opposed click-stop (dphi = THUMB_DETENT_SWING at the
lateral stop, +dphi turns right-handed about u = thumb_v1 swing_loc); the links sit in the fork frame (thumb_geom),
MCP and IP bend palm-ward by c and d degrees (finger_v2 pose).

    check()            the clash table for the standard poses
    scene(dphi, c, d)  an UNSAVED scratch design with every part at that pose (for screenshots); close it unsaved
"""

import math
import os
import sys

import adsk.core
import adsk.fusion

import _common as C
import thumb_geom as TG

DESIGNS = ("palm_frame", "thumb_module", "thumb_carrier", "thumb_proximal", "thumb_distal")
BLOCK_STEP = os.path.join(C.REPO, "cad", "palm_frame_v1", "export", "knuckle_block_index.step")
B = sys.__dict__.setdefault("_thumb_check_bodies", {})     # survives module reloads


def _tm():
    return adsk.fusion.TemporaryBRepManager.get()


def collect(force=False):
    """Temporary copies of every body of the five designs, plus the real index block (block frame)."""
    if B and not force:
        return B
    B.clear()
    tm = _tm()
    for name in DESIGNS:
        C.open_existing(name)
        for comp_name, b in C.all_bodies():
            key = f"{name}: {b.name}"
            while key in B:
                key += "'"
            B[key] = tm.copy(b)
    a = C.app()
    for _ in range(20):                          # close by re-querying: a close invalidates other handles
        docs = [d for d in a.documents if d.dataFile is not None]
        if not docs:
            break
        docs[0].close(False)
    imp = a.importManager
    doc = imp.importToNewDocument(imp.createSTEPImportOptions(BLOCK_STEP))
    des = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    bodies = [o.bRepBodies.item(i) for o in [des.rootComponent] + list(des.rootComponent.allOccurrences)
              for i in range(o.bRepBodies.count)]
    B["index block (real)"] = tm.copy(bodies[0])
    doc.close(False)
    pin = [float(c) for c in (C.P.RADIAL * 1.5 * C.P.FINGER_PITCH, C.P.MCP_Y + C.P.MCP_Y_OFFSETS["index"],
                              C.P.MCP_PIN_DORSAL_OFFSET)]             # tendon_routes.mcp_pin("index")
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(*(c / 10 for c in pin))
    tm.transform(B["index block (real)"], m)
    print(f"collected {len(B)} bodies")
    return B


# ------------------------------------------------------------------ matrices (Fusion units: cm)
def _P(p):
    return adsk.core.Point3D.create(*(c / 10 for c in p))


def _V(v):
    return adsk.core.Vector3D.create(*v)


def _chain(*ms):
    """Product ms[0] * ms[1] * ... (the last one is applied first)."""
    out = ms[-1].copy()
    for m in reversed(ms[:-1]):
        out.transformBy(m)
    return out


def _rot(deg, axis, origin):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(deg), _V(axis), _P(origin))
    return m


def _frame(o, x, y, z):
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(_P(o), _V(x), _V(y), _V(z))
    return m


def _move(dx, dy, dz):
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(dx / 10, dy / 10, dz / 10)
    return m


def placements(dphi, c, d):
    """{group: matrix} for the moving groups at swing dphi (deg from opposed), MCP c, IP d."""
    g = TG.axes()
    swing = _rot(dphi, g["u"], g["P0"])
    fl = _frame(g["mcp"], g["fx"], g["fy"], g["fz"])
    rx = _rot(-c, (1, 0, 0), (0, 0, 0))
    ry = _rot(-d, (1, 0, 0), (0, 0, 0))
    pip = _move(0, C.P.THUMB_L_PROX, -(C.P.FINGER_D_PIP / 2 - C.P.PIP_PIN_DORSAL_OFFSET
                                     - (C.P.FINGER_D_BASE / 2 - C.P.MCP_PIN_DORSAL_OFFSET)))
    return {"thumb_carrier": swing, "thumb_proximal": _chain(swing, fl, rx),
            "thumb_distal": _chain(swing, fl, rx, pip, ry)}


def posed(dphi, c, d):
    tm = _tm()
    pl = placements(dphi, c, d)
    out = {}
    for k, b in B.items():
        design = k.split(":")[0]
        if design in pl:
            nb = tm.copy(b)
            tm.transform(nb, pl[design])
            out[k] = nb
        else:
            out[k] = b
    return out


def _bb_hit(a, b):
    p, q = a.boundingBox, b.boundingBox
    return not (p.minPoint.x > q.maxPoint.x or q.minPoint.x > p.maxPoint.x or p.minPoint.y > q.maxPoint.y or
                q.minPoint.y > p.maxPoint.y or p.minPoint.z > q.maxPoint.z or q.minPoint.z > p.maxPoint.z)


def overlap(a, b):
    """(volume mm3, centre mm) of a & b, or (0, None)."""
    if not _bb_hit(a, b):
        return 0.0, None
    tm = _tm()
    t = tm.copy(a)
    ok = tm.booleanOperation(t, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    if not ok or t.volume * 1000 < 1e-3:
        return 0.0, None
    c = t.boundingBox
    return t.volume * 1000, ((c.minPoint.x + c.maxPoint.x) * 5, (c.minPoint.y + c.maxPoint.y) * 5,
                             (c.minPoint.z + c.maxPoint.z) * 5)


def _where(p):
    """A point as (t along the swing axis, r from it) and in the fork frame at opposed."""
    g = TG.axes()
    d = C.vadd(p, g["P0"], -1.0)
    t = C.vdot(d, g["u"])
    r = math.sqrt(max(C.vdot(d, d) - t * t, 0.0))
    f = TG.to_fork(g, p)
    return f"t {t:.1f} r {r:.1f} | fork ({f[0]:.1f}, {f[1]:.1f}, {f[2]:.1f})"


# (name, swing as a fraction of THUMB_DETENT_SWING: 0 = opposed, 1 = lateral, MCP, IP); pinch and key from
# cad/thumb_rig_v0 POSES (the poses cad/thumb_v1 exports as assembly_pinch / assembly_key_lateral)
POSES = (("opposed, open", 0.0, 0, 0), ("opposed, pinch", 0.0, 14.0, 0.9), ("opposed, full bend", 0.0, 60, 80),
         ("lateral, open", 1.0, 0, 0), ("lateral, key", 1.0, 60.0, 72.0), ("lateral, full bend", 1.0, 60, 80),
         ("swing 1/4, open", 0.25, 0, 0), ("swing 1/2, open", 0.5, 0, 0), ("swing 3/4, open", 0.75, 0, 0))


def check(poses=POSES):
    collect()
    sw = C.P.THUMB_DETENT_SWING
    moving = ("thumb_carrier", "thumb_proximal", "thumb_distal")
    results = {}
    for name, frac, c, d in poses:
        dphi = frac * sw
        bodies = posed(dphi, c, d)
        keys = list(bodies)
        hits = []
        for i, ka in enumerate(keys):
            for kb in keys[i + 1:]:
                da, db = ka.split(":")[0], kb.split(":")[0]
                if da == db and da in ("palm_frame", "thumb_module"):
                    continue                     # a part and its own bought parts, not moved: checked when built
                if da in ("palm_frame", "index block (real)") and db in ("palm_frame", "index block (real)"):
                    continue                     # frame vs block: job 3
                if not (da in moving or db in moving or "thumb_module" in (da, db)):
                    continue
                v, ctr = overlap(bodies[ka], bodies[kb])
                if v > 0:
                    hits.append((v, ka, kb, ctr))
        results[name] = hits
        print(f"\n[{name}] swing {dphi:.1f} deg, MCP {c}, IP {d}: {len(hits)} overlaps")
        for v, ka, kb, ctr in sorted(hits, key=lambda h: -h[0]):
            print(f"   {v:8.2f} mm3  {ka}  x  {kb}   at {_where(ctr)}")
    return results


def scene(dphi=0.0, c=0.0, d=0.0, title="thumb_scratch"):
    """An unsaved scratch design with every collected body at a pose, for screenshots. Never saved."""
    collect()
    a = C.app()
    doc = a.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    sys._study_hand_unsaved = doc.name
    des = adsk.fusion.Design.cast(a.activeProduct)
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    rt = des.rootComponent
    bf = rt.features.baseFeatures.add()
    bf.startEdit()
    for k, b in posed(dphi, c, d).items():
        nb = rt.bRepBodies.add(b, bf)
        nb.name = k
    bf.finishEdit()
    for i in range(rt.bRepBodies.count):
        b = rt.bRepBodies.item(i)
        if b.name.startswith("palm_frame: PTFE") or b.name.startswith("palm_frame: Palm"):
            b.opacity = 0.35 if b.name.startswith("palm_frame: Palm") else 1.0
        if not (b.name.startswith("palm_frame: Palm") or b.name.startswith("index block") or
                b.name.split(": ")[-1] in ("Thenar module", "Carrier", "Proximal link", "Distal link")):
            C.appearance(b)
    print(f"scene: {rt.bRepBodies.count} bodies, swing {dphi}, MCP {c}, IP {d} (unsaved: {doc.name})")
    return doc
