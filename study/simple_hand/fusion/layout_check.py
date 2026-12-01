"""Study hand: fit check of the forearm layout behind the study wrist collar (job 6), inside Fusion.

Runs through the connector like the part scripts (import and reload _common first). Nothing saved is changed: the
saved designs forearm_layout, wrist_collar and wrist_lid are copied as temporary bodies (all use the hand frame, so
no moving), overlaps are measured with Fusion's own Boolean, and gaps in an UNSAVED scratch design (close it unsaved).

    overlaps()   every overlap among the layout's 17 bodies, and between them and the collar and the lid
    scene()      the scratch design, for gaps and screenshots
    gaps()       the smallest gap of each layout body to the shell's inside, and of the layout to the collar
"""

import sys

import adsk.core
import adsk.fusion

import _common as C

B = sys.__dict__.setdefault("_layout_check_bodies", {})        # survives module reloads
DESIGNS = ("forearm_layout", "wrist_collar", "wrist_lid")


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
    if B and not force:
        return B
    B.clear()
    for name in DESIGNS:
        C.open_existing(name)
        for comp_name, b in C.all_bodies():
            key = f"{name}: {b.name}"
            while key in B:
                key += "'"
            B[key] = _tm().copy(b)
    _close_all()
    print(f"collected {len(B)} bodies")
    return B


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


def overlaps():
    collect()
    keys = list(B)
    hits, n = [], 0
    for i, ka in enumerate(keys):
        for kb in keys[i + 1:]:
            da, db = ka.split(":")[0], kb.split(":")[0]
            if da != "forearm_layout" and db != "forearm_layout":
                continue                              # the collar and the lid: job 5
            n += 1
            v = overlap(B[ka], B[kb])
            if v > 0:
                hits.append((v, ka, kb))
    print(f"{n} pairs checked, {len(hits)} overlaps")
    for v, ka, kb in sorted(hits, reverse=True):
        print(f"   {v:9.3f} mm3  {ka}  x  {kb}")
    return hits


def scene():
    """An UNSAVED scratch design with every collected body. Never saved."""
    collect()
    a = C.app()
    doc = a.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    sys._study_hand_unsaved = doc.name
    des = adsk.fusion.Design.cast(a.activeProduct)
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    C.S["design"] = des
    rt = des.rootComponent
    bf = rt.features.baseFeatures.add()
    bf.startEdit()
    keys = list(B)
    for k in keys:
        rt.bRepBodies.add(B[k], bf)
    bf.finishEdit()
    for i, k in enumerate(keys):
        rt.bRepBodies.item(i).name = k
    print(f"scene: {rt.bRepBodies.count} bodies (unsaved: {doc.name})")
    return doc


def _dist(a, b):
    return C.app().measureManager.measureMinimumDistance(a, b).value * 10.0


def gaps():
    """Smallest gap (mm) of every layout body to the shell body (its inside walls), and the layout's gap to the
    collar and the lid. scene() first."""
    C.S["design"] = adsk.fusion.Design.cast(C.app().activeProduct)
    rt = C.root()
    bod = {rt.bRepBodies.item(i).name: rt.bRepBodies.item(i) for i in range(rt.bRepBodies.count)}
    shell = bod["forearm_layout: Shell envelope (provisional)"]
    rows = []
    for k, b in bod.items():
        if k.startswith("forearm_layout: ") and b != shell:
            rows.append((_dist(b, shell), k[len("forearm_layout: "):]))
    for g, k in sorted(rows):
        print(f"   {k:34s} to the shell {g:6.2f}")
    for other in ("wrist_collar: Collar", "wrist_lid: Lid"):
        for k in ("forearm_layout: Shell envelope (provisional)", "forearm_layout: Drive cartridge (provisional)"):
            print(f"   {k[len('forearm_layout: '):]:34s} to {other}: {_dist(bod[k], bod[other]):.3f}")
    ob, cb = bod["forearm_layout: Shell envelope (provisional)"].boundingBox, bod["wrist_collar: Collar"].boundingBox
    print(f"   shell starts at y {ob.maxPoint.y * 10:.3f}, the collar ends at y {cb.minPoint.y * 10:.3f}")
