"""Mirrors of cad/thumb_v1 in Fusion (Odinv1 / real_history / thumb_v1 / <design>).

- thumb_proximal, thumb_distal, thumb_pulley: the thumb's links and the MCP pulley (thumb_links.py).
The carrier, the carrier's spigot piece and the two thenar module halves (job 4b of notes/briefs/2026-12-01_real-part-mirrors.md)
are not mirrored yet. Their STEP files are in the same hand frame; thumb_frame.py has the thumb's frames (fork_frame(),
ax_frame()) and the helpers that draw a frame as locked points and move a body into it.

mirror_all.module("thumb_v1") imports this file; each design's own module does the work.
"""

import importlib

FOLDER = "thumb_v1"
DESIGNS = ("thumb_proximal", "thumb_distal", "thumb_pulley")
MODULES = {d: "thumb_v1.thumb_links" for d in DESIGNS}


def _mod(name):
    importlib.reload(importlib.import_module("thumb_v1.thumb_frame"))      # the helpers first, so every module sees them fresh
    return importlib.reload(importlib.import_module(MODULES[name]))


def build(name):
    return _mod(name).build(name)


def open_saved(name):
    return _mod(name).open_saved(name)


def shots(name):
    return _mod(name).shots(name)
