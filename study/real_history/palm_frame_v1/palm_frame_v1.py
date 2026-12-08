"""Mirrors of cad/palm_frame_v1 in Fusion (Odinv1 / real_history / palm_frame_v1 / <design>).

- knuckle_block_index: the index knuckle block variant, index_block() (knuckle_block_index.py).
- frame: the palm frame, build_frame() (frame.py). In progress: the shell (job 7a of
  notes/briefs/2026-12-01_real-part-mirrors.md) and the sheath tunnels, free tendon and mouth (7b) so far; the wire
  gallery (7c) and the thumb seat and cuts (7d) follow.

mirror_all.module("palm_frame_v1") imports this file; each design's own module does the work.
"""

import importlib

FOLDER = "palm_frame_v1"
DESIGNS = ("knuckle_block_index", "frame")
MODULES = {"knuckle_block_index": "palm_frame_v1.knuckle_block_index", "frame": "palm_frame_v1.frame"}


def _mod(name):
    return importlib.reload(importlib.import_module(MODULES[name]))


def build(name):
    return _mod(name).build(name)


def open_saved(name):
    return _mod(name).open_saved(name)


def shots(name):
    return _mod(name).shots(name)
