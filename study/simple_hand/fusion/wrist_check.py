"""Study hand: fit and clash check of the study wrist collar and lid on the study palm frame (job 5), inside Fusion.

Runs through the connector like the part scripts (import and reload _common first). Nothing is saved or changed:
every body of the saved designs palm_frame, wrist_collar and wrist_lid is copied as a temporary body (all three use
the hand frame, so they need no moving), and each overlap is measured with Fusion's own Boolean.

    check()            every overlap between the three designs (and inside the collar and the lid)
    export_steps(dir)  the two study designs as STEP files (hand frame, mm) for the build123d interface check
    scene()            an UNSAVED scratch design with every body, for screenshots; close it unsaved
    shots(doc)         screenshots of the scene into study/simple_hand/renders/wrist_end_on_frame_<view>.png
"""

import os
import sys

import adsk.core
import adsk.fusion

import _common as C

DESIGNS = ("palm_frame", "wrist_collar", "wrist_lid")
B = sys.__dict__.setdefault("_wrist_check_bodies", {})     # survives module reloads


def _tm():
    return adsk.fusion.TemporaryBRepManager.get()


def _close_all():
    a = C.app()
    for _ in range(20):                          # close by re-querying: a close invalidates other handles
        docs = [d for d in a.documents if d.dataFile is not None]
        if not docs:
            break
        docs[0].close(False)


def collect(force=False):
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
    _close_all()
    print(f"collected {len(B)} bodies")
    return B


def export_steps(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for name in DESIGNS[1:]:
        C.open_existing(name)
        des = C.design()
        em = des.exportManager
        path = os.path.join(out_dir, f"study_{name}.step")
        em.execute(em.createSTEPExportOptions(path, des.rootComponent))
        print("exported", path)
    _close_all()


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


def check():
    collect()
    keys = list(B)
    hits = []
    n = 0
    for i, ka in enumerate(keys):
        for kb in keys[i + 1:]:
            da, db = ka.split(":")[0], kb.split(":")[0]
            if da == db == "palm_frame":
                continue                         # the frame and its own bought parts: job 3
            n += 1
            v, ctr = overlap(B[ka], B[kb])
            if v > 0:
                hits.append((v, ka, kb, ctr))
    print(f"{n} pairs checked, {len(hits)} overlaps")
    for v, ka, kb, ctr in sorted(hits, key=lambda h: -h[0]):
        print(f"   {v:9.3f} mm3  {ka}  x  {kb}   at ({ctr[0]:.2f}, {ctr[1]:.2f}, {ctr[2]:.2f})")
    return hits


def scene(title="wrist_scratch"):
    """An unsaved scratch design with every collected body, for screenshots. Never saved."""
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
    for i, k in enumerate(keys):          # names set inside the base feature edit don't stick: set them after
        rt.bRepBodies.item(i).name = k
    looks = {"wrist_collar: Collar": ("Plastic - Glossy (Blue)", "Plastic - Matte (Blue)", "ABS (Blue)"),
             "wrist_lid: Lid": ("Plastic - Glossy (Grey)", "Plastic - Matte (Grey)", "Plastic - Glossy (Gray)")}
    for i in range(rt.bRepBodies.count):
        b = rt.bRepBodies.item(i)
        if b.name in looks:
            C.appearance(b, looks[b.name])
        elif b.name.startswith("palm_frame: PTFE"):
            C.appearance(b, ("Plastic - Matte (White)", "Plastic - Glossy (White)"))
        elif b.name != "palm_frame: Palm frame":
            C.appearance(b)
    print(f"scene: {rt.bRepBodies.count} bodies (unsaved: {doc.name})")
    return doc


def shots():
    """Lid on: iso, side, iso from below; lid off: iso and the bay seen from behind (scene() first)."""
    for v, nm in (("iso", "iso"), ("right", "side"), ("iso_bottom", "iso_bottom")):
        C.screenshot(f"wrist_end_on_frame_{nm}.png", v)
    rt = C.root()
    for i in range(rt.bRepBodies.count):
        b = rt.bRepBodies.item(i)
        if b.name.startswith("wrist_lid"):
            b.isLightBulbOn = False
    for v, nm in (("iso", "lid_off_iso"), ("bottom", "lid_off_bay")):
        C.screenshot(f"wrist_end_on_frame_{nm}.png", v)
