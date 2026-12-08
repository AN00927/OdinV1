---
name: fusion-sync
description: Sync the cad/ export STEP files to the Fusion project Odinv1 with tools/fusion_sync.py through the Fusion connector. Use when a part is done and its exports need to reach Fusion, or when asked to sync to Fusion.
---

# Syncing exports to Fusion (Odinv1)

- Sync with `tools/fusion_sync.py`: paste its text, with its settings edited, into the Fusion connector (`mcp__fusion__fusion_mcp_execute`, featureType `script`) while Fusion is open.
- Missing files are uploaded. Files listed in `UPDATE` get a new version: the design is opened visibly, its bodies are replaced, and it is saved.
- Fusion imports into the *active* document, so close other open Fusion documents first.
- The Fusion files are plain bodies; the build123d scripts and `params/` stay the source of truth.
- **A part with a mirror** (a Fusion design with full history, `study/real_history/<cad folder>/`; the list is `MIRRORS` in `study/real_history/mirror_all.py`): when its build123d script changes, re-run its mirror in the same commit.
  - The mirror stops by itself ("the build123d source changed") if its code no longer matches; update it to follow.
  - Then check it against the new STEP (`study/real_history/README.md`, "How to check").
  - One design per connector call; a long design may need `cold=False` and then `_mirror.cold_check(...)`.
