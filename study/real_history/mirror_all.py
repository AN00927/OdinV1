"""Re-run the real-part mirrors in Fusion: every one, or a named list. One line per design.

Paste the loader from study/real_history/README.md into the Fusion connector; it calls run(...):
    run()                                   every mirror in MIRRORS
    run(["coupler_v2"])                     every design of one mirror (cad folder)
    run(["coupler_v2/tab", "knuckle_block_v1"])   one design, plus a whole mirror
Each design is rebuilt, checked (every timeline item healthy, every sketch fully constrained), saved as a new version
and closed. With cold=True (default) every design is then reopened cold, with nothing else open, and checked again
(brief §2). Every document is closed at the end.

A mirror is study/real_history/<cad folder>/<cad folder>.py with FOLDER, DESIGNS and build(name) (see _mirror.py).
"""

import importlib
import sys
import time

import _mirror as M

MIRRORS = ["knuckle_block_v1", "coupler_v2", "palm_frame_v1", "finger_v2", "thumb_v1", "battery_cradle_v1", "stand_plate_v1",
           "forearm_wrist_v1"]   # add each new mirror (cad folder name) here


def module(folder):
    """Import (and reload) study/real_history/<folder>/<folder>.py as the module <folder>.<folder>."""
    stale = sys.modules.get(folder)
    if stale is not None and not hasattr(stale, "__path__"):   # an old top-level module of that name (before the move)
        del sys.modules[folder]
    mod = importlib.import_module(f"{folder}.{folder}")
    return importlib.reload(mod)


def _targets(names):
    out = []
    for n in names or MIRRORS:
        folder, _, design = n.partition("/")
        mod = module(folder)
        out += [(folder, mod, d) for d in ([design] if design else mod.DESIGNS)]
    return out


def run(names=None, cold=True):
    t0 = time.perf_counter()
    M.close_all()
    rows = []
    for folder, mod, design in _targets(names):
        st = mod.build(design)
        rows.append((folder, design, st))
    problems = []
    if cold:
        for folder, design, st in rows:
            p, cst = M.cold_check(folder, design)
            if p or abs(cst["volume"] - st["volume"]) > 1e-3:      # mm3: the §2 bar; Fusion's figure for the lofted
                # collar moves ~0.0003 between sessions (brief Outcome, job 6a)
                problems.append(f"{folder}/{design}: {p or 'volume changed on reopening'}")
        M.close_all()
    print("\nmirrors rebuilt:")
    for folder, design, st in rows:
        print("  " + M.line(f"{folder}/{design}", st, st["seconds"]))
    print(f"total {time.perf_counter() - t0:.1f} s; cold check: "
          f"{'not run' if not cold else 'all OK' if not problems else 'PROBLEMS: ' + '; '.join(problems)}")
    if problems:
        raise RuntimeError("cold check failed: " + "; ".join(problems))
    return rows
