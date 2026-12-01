"""Fusion-side script: put the repo's CAD exports into Ahaan's Fusion project "Odinv1".

NOT run with plain Python. Paste its text, with the two settings below edited, into the Fusion MCP
tool (mcp__fusion__fusion_mcp_execute, featureType "script") while Fusion is open and signed in.
It runs inside Fusion with the Fusion API.

Layout in Fusion: project Odinv1 / <cad folder name> / <STEP file stem> (one Fusion design per
exported STEP, e.g. Odinv1/finger_v1/proximal).
- A STEP with no Fusion file yet is uploaded (Fusion converts it to a design in the cloud).
- A STEP listed in UPDATE that already has a Fusion file becomes a NEW VERSION of that file: the
  design is opened (visible: Fusion imports into the active document), switched to direct modelling,
  its bodies are replaced by the new STEP, and it is saved with VERSION_NOTE. So each part keeps one
  file and its history. Close or save your own open Fusion documents first. If an update goes wrong,
  an earlier version can be restored with DataFile.promote().
The models in Fusion are plain bodies (no feature history): the parametric source of truth stays in
the build123d scripts and params/. Do assembly checks, drawings and presentation in Fusion.

Settings:
  FOLDERS  cad folder names to sync (missing STEP files in them are uploaded).
  UPDATE   "folder/stem" entries whose existing Fusion file should get a new version, e.g.
           ["thumb_rig_v0/carrier_opp"], or ["thumb_rig_v0/*"] for every file in that folder.
  SKIP     "folder/stem" patterns (fnmatch: * ? [!x]) never uploaded: large gitignored files, and
           files moved to Odinv1/_archive.
  VERSION_NOTE  version description, e.g. "04a tip-shape re-run, commit abc1234".
"""

import fnmatch
import os

import adsk.core
import adsk.fusion

REPO_CAD = r"c:\Users\Ahaan\OdinV1\OdinV1\cad"
PROJECT = "Odinv1"
# finger_v1, thumb_rig_v0, palm_layout_v0 and coupler_v1 are superseded: their Fusion files are in
# Odinv1/_archive (tidy-up approved by Ahaan, 2026-12-01), so they are no longer synced.
FOLDERS = ["drive_v0", "coupon", "forearm_layout_v0", "finger_v2", "knuckle_block_v1", "stage1_rig_v0",
           "thumb_v1", "palm_frame_v1", "forearm_wrist_v1", "battery_cradle_v1", "stand_plate_v1",
           "coupler_v2"]
UPDATE = []
SKIP = ["coupler_v2/bay_keepout",   # never uploaded: large intermediate file (gitignored)
        # archived in Odinv1/_archive (2026-12-01): check scenes, pieces already inside an assembly,
        # print-pose copies, and finger poses the study hand's joints now show
        "coupler_v2/bay_*", "forearm_wrist_v1/envelopes", "stage1_rig_v0/asm_*", "thumb_v1/*_print",
        "finger_v2/assembly_45deg", "finger_v2/assembly_90deg",
        "forearm_layout_v0/[!f]*"]     # every forearm_layout_v0 piece except forearm_layout_v0_assembly
VERSION_NOTE = "Updated from the repo"


def _find(collection, name):
    for i in range(collection.count):
        item = collection.item(i)
        if item.name == name:
            return item
    return None


def _wanted(folder, stem):
    return f"{folder}/{stem}" in UPDATE or f"{folder}/*" in UPDATE


def _replace_bodies(app, data_file, step_path):
    # Open it VISIBLE and active: importToTarget goes into the ACTIVE document, whatever target is
    # given (an invisible document once received nothing, and the import landed in another file).
    doc = app.documents.open(data_file, True)
    doc.activate()
    design = adsk.fusion.Design.cast(app.activeProduct)
    if design.designType != adsk.fusion.DesignTypes.DirectDesignType:
        design.designType = adsk.fusion.DesignTypes.DirectDesignType   # STEP-derived: no useful history
    root = design.rootComponent
    # delete one at a time from the front: the collections re-index after each delete
    for _ in range(1000):
        if root.occurrences.count == 0:
            break
        root.occurrences.item(0).deleteMe()
    for _ in range(1000):
        if root.bRepBodies.count == 0:
            break
        root.bRepBodies.item(0).deleteMe()
    if root.occurrences.count or root.bRepBodies.count:
        doc.close(False)
        raise RuntimeError(f"could not clear {data_file.name}; closed without saving")
    options = app.importManager.createSTEPImportOptions(step_path)
    app.importManager.importToTarget(options, root)
    volume = sum(b.volume for b in root.bRepBodies) + sum(
        b.volume for o in root.allOccurrences for b in o.bRepBodies)
    if volume <= 0:
        doc.close(False)
        raise RuntimeError(f"import into {data_file.name} gave no bodies; closed without saving")
    doc.save(VERSION_NOTE)
    doc.close(False)
    return volume


def run(_context: str):
    app = adsk.core.Application.get()
    project = _find(app.data.dataProjects, PROJECT)
    if project is None:
        raise RuntimeError(f"Fusion project {PROJECT!r} not found in the active hub")
    root = project.rootFolder
    for folder_name in FOLDERS:
        export = os.path.join(REPO_CAD, folder_name, "export")
        folder = _find(root.dataFolders, folder_name) or root.dataFolders.add(folder_name)
        for fn in sorted(os.listdir(export)):
            if not fn.lower().endswith(".step"):
                continue
            stem, path = fn[:-5], os.path.join(export, fn)
            if any(fnmatch.fnmatch(f"{folder_name}/{stem}", pat) for pat in SKIP):
                continue
            existing = _find(folder.dataFiles, stem)
            if existing is None:
                folder.uploadFile(path)
                print("uploaded (new)", f"{folder_name}/{stem}")
            elif _wanted(folder_name, stem):
                vol = _replace_bodies(app, existing, path)
                print("new version", f"{folder_name}/{stem}", f"({vol:.3f} cm3)")
            else:
                print("unchanged", f"{folder_name}/{stem}")
