"""Study hand vs the real parts: an overlay design, `study_vs_real` in Odinv1/study_hand (job 7b).

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds a design with
  * `study_hand_assembly`, LINKED in at the origin (it keeps all its joints and the open pose), and
  * a component "REAL (from Odinv1)" holding the real designs from the Odinv1 project, LINKED at the origin (inserted at
    the root and moved into the component: inserting straight into it loses the real layout's nested placements):
      palm_frame_v1 / assembly_open_opp        the real hand (open, thumb opposed)
      forearm_wrist_v1 / assembly_with_hand    the real collar and lid on the palm frame
      forearm_layout_v0 / forearm_layout_v0_assembly   the real forearm layout
    drawn see-through red (an appearance override on each real occurrence) so the study parts show through,
  no joints. Everything is in the hand frame, so nothing is moved. To switch the real parts off: click the light
  bulb next to "REAL (from Odinv1)" in the browser. To hide the study hand instead: the bulb next to its link.

`compare()` prints, per real body, its bounding box against the study part it stands for (same hand frame), and
the largest offset on any of the six box faces. Both sides are plain bounding boxes of the bodies, so rounded or
simplified edges show as small differences; a part that is really out of place shows as a big one.
"""

import adsk.core
import adsk.fusion

import _common as C
from _common import group

F = adsk.fusion
NAME = "study_vs_real"
STUDY = "study_hand_assembly"
REAL_COMP = "REAL (from Odinv1)"
REAL = (("palm_frame_v1", "assembly_open_opp"),
        ("forearm_wrist_v1", "assembly_with_hand"),
        ("forearm_layout_v0", "forearm_layout_v0_assembly"))
LOOK = ("Plastic - Translucent Glossy (Red)", "Plastic - Translucent Matte (Red)")


def _data_file(folder_name, file_name):
    project = C._find(C.app().data.dataProjects, C.PROJECT)
    folder = C._find(project.rootFolder.dataFolders, folder_name)
    if folder is None:
        raise RuntimeError(f"folder {C.PROJECT}/{folder_name} not found")
    df = C._find(folder.dataFiles, file_name)
    if df is None:
        raise RuntimeError(f"file {C.PROJECT}/{folder_name}/{file_name} not found")
    return df


def _see_through(occ):
    """Appearance override on an occurrence: a translucent red plastic from the library."""
    lib = C.app().materialLibraries.itemByName("Fusion Appearance Library")
    for name in LOOK:
        src = lib.appearances.itemByName(name)
        if src is None:
            continue
        look = C.design().appearances.itemByName(name) or C.design().appearances.addByCopy(src, name)
        occ.appearance = look
        return name
    raise RuntimeError(f"none of {LOOK} in the appearance library")


def _check_latest(occ):
    """Every linked design inside this occurrence (and the occurrence itself) at its latest version? (Document.isUpToDate
    reads False here even then, and updateAllReferences() errors, so the versions are compared one by one.)"""
    old = {}
    for o in [occ] + [x for x in occ.component.allOccurrences]:
        if o.isReferencedComponent:
            df = o.component.parentDesign.parentDocument.dataFile
            if df.versionNumber != df.latestVersionNumber:
                old[df.name] = (df.versionNumber, df.latestVersionNumber)
    if old:
        raise RuntimeError(f"{occ.name}: linked designs not at their latest version (have, latest): {old}")


def build(name=NAME):
    des = C.open_or_create(name)
    C.save("Study vs real: saved before linking the designs in")          # addByInsert needs a saved host
    ident = adsk.core.Matrix3D.create()
    study = C._find(C.S["folder"].dataFiles, STUDY)
    if study is None:
        raise RuntimeError(f"study_hand/{STUDY} not found: build it first")
    with group("Study hand (linked, at the origin)"):
        s_occ = C.root().occurrences.addByInsert(study, ident, True)
        s_occ.attributes.add("study", "role", "study")
        _check_latest(s_occ)
    with group("REAL (from Odinv1): the real designs, linked, see-through red, at the origin"):
        holder = C.root().occurrences.addNewComponent(ident)
        holder.component.name = REAL_COMP
        holder.attributes.add("study", "role", "real")
        for folder_name, file_name in REAL:
            # Insert at the root and then move into the component: inserting straight into the component drops the
            # placement of the design's own nested parts (the real layout's cells and boards piled up at the origin).
            occ = C.root().occurrences.addByInsert(_data_file(folder_name, file_name), ident, True)
            _check_latest(occ)
            occ = occ.moveToComponent(holder)
            occ.attributes.add("study", "role", f"real:{file_name}")
            look = _see_through(occ)
            print(f"  {folder_name}/{file_name}: v{occ.component.parentDesign.parentDocument.dataFile.versionNumber}, "
                  f"appearance {look}")
    C.finish("Study vs real: the study hand and the real designs from Odinv1, overlaid in the hand frame",
             verbose=False)
    return des


# ------------------------------------------------------------------ the comparison
def _top_role(occ):
    """The ("study", "role") of the top-level occurrence (the study hand, or one real design) an occurrence sits in."""
    chain = []
    while occ is not None:
        chain.append(occ)
        occ = occ.assemblyContext
    for o in reversed(chain):                # outermost first
        for holder in (o, o.nativeObject or o):    # (the real designs' roles sit on the proxy inside the REAL component)
            a = holder.attributes.itemByName("study", "role")
            if a is not None and a.value != "real":
                return a.value
    return None


def _all_bodies():
    """{role: [(label, body)]}: every body of the study hand and of each real design, as proxies in the root's
    context (so their boxes are in the hand frame however deep they are nested)."""
    out = {}
    for occ in C.root().allOccurrences:
        if occ.bRepBodies.count == 0:
            continue
        role = _top_role(occ)
        if role is None:
            continue
        path = []
        o = occ
        while o is not None:
            path.append(o.name)
            o = o.assemblyContext
        for i in range(occ.bRepBodies.count):
            b = occ.bRepBodies.item(i)
            out.setdefault(role, []).append((" / ".join(reversed(path)) + f" / {b.name}", b))
    return out


def _box(body):
    """Tight box of a body in the hand frame [x0, y0, z0, x1, y1, z1] mm: the oriented bounding box along the hand's X
    and Y axes (BRepBody.boundingBox is only an outer estimate: it is loose for turned parts and for STEP surfaces)."""
    ob = C.app().measureManager.getOrientedBoundingBox(body, adsk.core.Vector3D.create(1, 0, 0),
                                                       adsk.core.Vector3D.create(0, 1, 0))
    c = ob.centerPoint
    h = (ob.length / 2, ob.width / 2, ob.height / 2)
    ctr = (c.x, c.y, c.z)
    return [round((ctr[i] - h[i]) * 10, 3) for i in range(3)] + [round((ctr[i] + h[i]) * 10, 3) for i in range(3)]


def dump(role=None):
    """Print every body of the real designs (and the study hand) with its tight box: x0 y0 z0 x1 y1 z1 mm."""
    for r, items in sorted(_all_bodies().items()):
        if role and r != role:
            continue
        print(r)
        for label, b in items:
            print(f"   {label}: vol {b.volume * 1000:.1f}  box {_box(b)}")


def _centre(box):
    return [(box[i] + box[i + 3]) / 2 for i in range(3)]


def compare(min_vol=100.0, flag=1.0, near=8.0, limit=40, only=None):
    """Quick bounding-box comparison of the real bodies (volume >= min_vol mm3) with the study bodies. The real
    designs are plain bodies with no part names, so a real body is matched to the study body whose axis-aligned box
    centre is within `near` mm of its own and whose volume is 0.4x to 2.5x of it (the nearest box wins). For each
    match the offset is the largest difference on any of the six box faces (mm). Prints, per real design: how many
    real bodies matched, the worst offset, every match over `flag` mm, the real bodies with no study counterpart
    nearby (parts the study leaves out), and the study bodies no real body matched (a part out of place would show
    on both lists). Both sides are boxes of the bodies in the hand frame: a rounded or simplified shape gives a
    small offset, a part out of place a big one."""
    bodies = _all_bodies()
    study = [(lab, b.volume * 1000, _box(b)) for lab, b in bodies["study"] if b.volume * 1000 >= min_vol]
    hit = set()
    for role, items in sorted(bodies.items()):
        if not role.startswith("real:") or (only and only not in role):
            continue
        matched, loose, alone, worst = 0, [], [], 0.0
        for label, b in items:
            vol = b.volume * 1000
            if vol < min_vol:
                continue
            box = _box(b)
            c = _centre(box)
            best = None
            for k, (slab, svol, sbox) in enumerate(study):
                if not 0.4 <= svol / vol <= 2.5:
                    continue
                sc = _centre(sbox)
                if max(abs(x - y) for x, y in zip(c, sc)) > near:
                    continue
                off = max(abs(x - y) for x, y in zip(box, sbox))
                if best is None or off < best[0]:
                    best = (off, k)
            short = " / ".join(x.split(":")[0] for x in label.split(" / ")[1:])
            if best is None:
                alone.append(f"{short} ({vol:.0f} mm3, centre {tuple(round(x) for x in c)})")
                continue
            matched += 1
            hit.add(best[1])
            worst = max(worst, best[0])
            if best[0] > flag:
                loose.append((best[0], f"{short} ({vol:.0f} mm3) <-> study '{study[best[1]][0].split(' / ')[-1]}'"))
        print(f"{role}: {matched} real bodies matched a study body, worst offset {worst:.3f} mm; "
              f"{len(loose)} over {flag:g} mm; {len(alone)} with no study counterpart")
        for off, txt in sorted(loose, reverse=True)[:limit]:
            print(f"    over: {off:7.3f} mm  {txt}")
        groups = {}
        for txt in alone:
            groups.setdefault(txt.split(" / ")[-3] if txt.count(" / ") >= 3 else "(top)", []).append(txt.split(" / ")[-2:])
        for g, lst in groups.items():
            print(f"    none ({len(lst)}) in {g}: " + "; ".join(f"{a} {b}" for a, b in lst[:6]) + (" ..." if len(lst) > 6 else ""))
    if only:
        return
    miss = [study[k][0].split(" / ")[-1] + f" ({study[k][1]:.0f} mm3)" for k in range(len(study)) if k not in hit]
    print(f"study bodies >= {min_vol:g} mm3 matched by no real body: {len(miss)} of {len(study)}")
    names = {}
    for txt in miss:
        n = txt.rsplit(" (", 1)[0]
        n = n.split(" (")[0] if "socket-head" in n or "Dowel" in n or "Pin" in n else n
        names[n] = names.get(n, 0) + 1
    print("    study only: " + "; ".join(f"{k} x{v}" if v > 1 else k for k, v in names.items()))


def shots():
    """Overlay pictures: the whole arm (iso, Front = the back of the hand) and the hand with the wrist end only (both
    forearm layouts switched off, so the hand and the collar fill the picture: iso, palm side, Front)."""
    import os
    C.screenshot("study_vs_real_iso.png", "iso")
    C.screenshot("study_vs_real_front.png", "front")
    hide = []
    for occ in C.root().allOccurrences:
        if occ.name.startswith("forearm_layout") and occ.isLightBulbOn:
            hide.append(occ)
    for occ in hide:
        occ.isLightBulbOn = False
    C.screenshot("study_vs_real_hand_iso.png", "iso")
    vp = C.app().activeViewport
    cam = vp.camera
    t = cam.target
    cam.eye = adsk.core.Point3D.create(t.x - 17, t.y - 15, t.z - 50)       # from the palm side
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    vp.camera = cam
    vp.fit()
    adsk.doEvents()
    vp.saveAsImageFile(os.path.join(C.RENDERS, "study_vs_real_hand_palm.png"), 1600, 1200)
    print("screenshot study_vs_real_hand_palm.png")
    for occ in hide:
        occ.isLightBulbOn = True
