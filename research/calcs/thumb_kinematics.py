"""Thumb kinematic feasibility study for Odin Pro V1 (PROVISIONAL, before the Phase 1 checkpoint).

Run from the repo root:
    python -I research/calcs/thumb_kinematics.py             # stored designs: tables, sensitivity, figures (~1-2 min)
    python -I research/calcs/thumb_kinematics.py --check     # only the CAD check and the params design's margins (~5 s)
    python -I research/calcs/thumb_kinematics.py --search    # also redo the global searches (~40 min, 8 cores)
    python -I research/calcs/thumb_kinematics.py --pf-multistart   # re-search PF from the known designs (~30 min)
    python -I research/calcs/thumb_kinematics.py --stick-model     # the first 04a stick model (old numbers)

Prints the tables used in research/trade-studies/04a-thumb-kinematics.md and writes
    research/figures/thumb_pinch.png, thumb_tripod.png, thumb_lateral.png,
    research/figures/thumb_feasibility_map.png, thumb_joint_regions.png

The question
------------
Where should the thumb's swing pivot sit, which way should it point, and at what
click-stop (detent) angles, so that the flexing thumb meets the fingers in pinch,
tripod and lateral (key) grips and is out of the way when open? (Method: 04-thumb.md.)

Model (every simplification is listed and explained in 04a, "Method")
-----
* All sizes and the coordinate frame come from params/odin_params.py (D-024): origin at the
  wrist-plane centre, +X toward the little finger (ulnar), +Y toward the fingertips, +Z back of
  the hand. Right-handed; the thumb side is -X, written with P.RADIAL (= -1) throughout.
  Angles (alpha, elev, beta, psi, c0, phi) are defined by the anatomy, not by the sign of X, so
  they keep their values if the hand is mirrored; positions and vectors are in the params frame.
* Palm = box PALM_WIDTH x MCP_Y x PALM_THICKNESS (x -42.25..42.25, y 0..91.8, z -13..13).
* Finger = planar chain that bends toward -Z about axes parallel to X, built exactly like the CAD
  links of cad/finger_v1 (design rule 25): MCP pin MCP_PIN_DORSAL_OFFSET above the proximal
  link's mid-depth line, proximal link FINGER_L_PROX, PIP pin placed so the backs of the two links
  are flush (0.8 mm palm-ward of the MCP pin), distal unit with its mid-depth line
  PIP_PIN_DORSAL_OFFSET below the PIP pin: middle section FINGER_L_MID (depth FINGER_D_PIP), then
  the tip FINGER_L_TIP (depth FINGER_D_TIP, back flush with the middle section) turned by the fixed
  FINGER_DIP_FIXED about the crease. The straight finger's proximal mid-depth line lies on the palm
  mid-plane (z = 0). Pad = point on the tip's palm face 6 mm back from the tip end
  (finger_v1.pad_point; the sensor pocket is at 8 mm); its normal is the tip's palm-side normal.
  The thumb uses the same links: proximal L1, a straight distal unit of a 16 mm middle section
  plus a tip (cad/thumb_rig_v0). `--stick-model` switches back to the first 04a stick model (PIP
  pin 1.4 mm palm-ward, tip centred on the middle section's line, averaged capsule radii).
  MCP angle a and PIP angle b are left FREE inside their range: the study reports
  which (a, b) each grip needs, and Phase 2 tunes the return springs so the finger's
  free closing path passes through that region.
* Thumb = a swing pivot at P0 with axis u (2 angles: splay alpha from +Y toward the thumb side,
  tilt elev toward the palm side -Z). A rigid "carrier" of length L0 leaves the pivot
  at angle beta to the axis and holds the thumb MCP knuckle (L0 = 0, beta = 0 is the
  simplest case: the knuckle sits on the pivot and the thumb points along the axis).
  Turning the carrier by phi about u (detents phi_lat and phi_opp) swings the thumb.
  The thumb is a 2-link chain (L1, L2; starting from the brief's 30/28 mm) with MCP angle c and IP
  angle d, using the finger knuckle design; psi twists its bending plane about its
  own length. Thumb pad: palm-side surface 6 mm from the tip, with its normal.
* Links are capsules (cylinders with round ends) for clearance checks, one per link section, on
  that section's mid-depth line with radius = half its depth (the sections are square, so this
  matches the palm, back and side faces). Contact must happen >= 5 deg before any joint stop.
* Inner searches use 2.5 deg joint grids, then a 0.5 deg local refinement for the
  reported numbers (so grid results are good to roughly +-0.5 mm).

Pass criteria (provisional): see the CRITERIA block below and 04a.
"""

import argparse
import math
import os
import sys
import time
from dataclasses import dataclass

# One maths thread per process: the search runs many worker processes, and multi-threaded BLAS
# reserves memory per thread in each of them (it ran a 16 GB laptop out of memory). Must be set
# before numpy is imported.
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402
from scipy.optimize import differential_evolution, minimize
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "params"))
import odin_params as P  # noqa: E402

FIG_DIR = os.path.join(REPO, "research", "figures")

# =========================================================================== model choices
FINGER_SLOT = {"index": 1.5, "middle": 0.5, "ring": -0.5, "pinky": -1.5}   # slots toward the thumb side:
RADIAL = P.RADIAL           # x = RADIAL * slot * FINGER_PITCH; the thumb side is -X (D-024)
Z_FINGER = 0.0              # straight finger's proximal mid-depth line on the palm mid-plane (palm: z = -13..+13)
PAD_BACK = 6.0              # pad point 6 mm back from the tip end, on the tip's palm face (all grip checks)
POCKET_BACK = 8.0           # touch-sensor pocket centre, 8 mm back (finger_v1.pad_point; reported, not scored)
THUMB_L_MID = 18.0          # thumb distal unit: middle section, IP pin -> crease (cad/thumb_rig_v0 THUMB_L_MID);
                            # the rest of L2 is the tip section
THUMB_DIP = 0.0             # thumb tip curl (deg, palm-ward about its crease, like the finger's fixed DIP);
                            # 0 = straight, as cad/thumb_rig_v0 builds it. Used only to test a curled thumb tip.
R_CARRIER = P.THUMB_W / 2
# Link geometry: "finger_v1" (the CAD links, default) or "stick" (first 04a model, --stick-model).
# Read from the environment so the search's worker processes use the same one.
GEOMETRY = os.environ.get("THUMB_GEOMETRY", "finger_v1")


def _link_geometry():
    """Section geometry of the finger and thumb links, from params. Sets the module values
    T_PIP      PIP (thumb IP) pin, mm palm-ward of the MCP pin when the digit is straight
    PAD_DEPTH  tip palm face, mm palm-ward of the distal unit's mid-depth line
    TIP_SHIFT  tip section's mid-depth line, mm toward the back from the distal unit's line
    R_FINGER   capsule radii (proximal, middle section, tip); R_THUMB the same for the thumb
    THUMB_LA   thumb middle-section length (0 = the whole distal unit is one tip capsule)
    W_MID      width of the index middle section (key-grip side face at W_MID / 2)"""
    global T_PIP, PAD_DEPTH, TIP_SHIFT, R_FINGER, R_THUMB, THUMB_LA, W_MID
    d1, d2, d3 = P.FINGER_D_BASE, P.FINGER_D_PIP, P.FINGER_D_TIP
    o1, o2 = P.MCP_PIN_DORSAL_OFFSET, P.PIP_PIN_DORSAL_OFFSET
    if GEOMETRY == "stick":
        T_PIP = o1 - o2                                  # 1.4: both links on one centreline
        PAD_DEPTH, TIP_SHIFT = d3 / 2, 0.0               # 6.35: tip centred on the middle section's line
        R_FINGER = ((d1 + d2) / 4, (d2 + d3) / 4, d3 / 2)   # 7.3, 6.7, 6.35 (averaged sections)
        R_THUMB = (P.THUMB_W / 2, None, P.FINGER_W_TIP / 2)  # 7.6, -, 6.35
        THUMB_LA = 0.0
        flen = P.FINGER_L_PROX + P.FINGER_L_MID + P.FINGER_L_TIP
        W_MID = P.FINGER_W_BASE - (P.FINGER_W_BASE - P.FINGER_W_TIP) * (P.FINGER_L_PROX + P.FINGER_L_MID / 2) / flen
    else:                                                # cad/finger_v1 (the same pins and pads as finger_v0)
        T_PIP = o1 - d1 / 2 + d2 / 2 - o2                # 0.8: backs of the two links flush (finger_v1 Z_PIP)
        PAD_DEPTH = d3 - d2 / 2                          # 5.7: tip back flush with the middle section's back
        TIP_SHIFT = (d2 - d3) / 2                        # 0.65
        R_FINGER = (d1 / 2, d2 / 2, d3 / 2)              # 7.6, 7.0, 6.35 (square sections: depth = width)
        R_THUMB = R_FINGER
        THUMB_LA = THUMB_L_MID
        W_MID = d2                                       # finger_v1 middle section: W2 = D2 = 14.0


_link_geometry()
KNUCKLE_EXCL = 10.0         # first 10 mm past the thumb MCP pin = knuckle, housed in the thenar shell
STOP_MARGIN = 5.0           # contact must happen >= 5 deg before a joint stop
GRID_STEP = 2.5             # inner joint-angle grid (deg)
PALM_FACE_Z = -P.PALM_THICKNESS / 2
BOX_LO = np.array([-P.PALM_WIDTH / 2, 0.0, -P.PALM_THICKNESS / 2])
BOX_HI = np.array([P.PALM_WIDTH / 2, P.MCP_Y, P.PALM_THICKNESS / 2])
FINGER_LEN = P.FINGER_L_PROX + P.FINGER_L_MID + P.FINGER_L_TIP

# =========================================================================== CRITERIA (provisional)
TOL_PINCH, TOL_TRIPOD, TOL_LATERAL = 3.0, 4.0, 3.0    # pad distance limits (mm), from the brief
ANGLE_MIN = 140.0           # pad normals at least 140 deg apart (180 = facing exactly); pinch (brief), also
                            # applied to tripod and lateral (added: a pad must face what it presses on)
CLEAR_OPEN = 10.0           # open thumb to open index, surface to surface (brief)
LEVEL_MAX = 6.0             # tripod, added: index and middle pads level within 6 mm ...
PAIR_ANGLE_MAX = 30.0       # ... and facing the same way within 30 deg
SIDE_BAND, SIDE_END = 4.0, 2.0   # lateral: usable side face = +-4 mm across, 2 mm clear of each joint
LATERAL_AB = (60.0, 90.0)   # lateral: index curled, MCP and PIP both 60-90 deg (brief)
FLAT_MAX = 10.0             # F1 (added): open thumb in the lateral detent <= 10 mm below the palm face
EXPOSE_MIN = 3.0            # F2 (added): pinch/tripod contact >= 3 mm below the lowest curled finger

NAMES = ["px", "py", "pz", "alpha", "elev", "beta", "psi", "L0", "c0", "phi_lat", "phi_opp", "L1", "L2", "th_i", "th_t"]
UNITS = {"px": "mm", "py": "mm", "pz": "mm", "alpha": "deg", "elev": "deg", "beta": "deg", "psi": "deg",
         "L0": "mm", "c0": "deg", "phi_lat": "deg", "phi_opp": "deg", "L1": "mm", "L2": "mm", "th_i": "deg",
         "th_t": "deg"}
# The study starts from the brief's thumb lengths (params before 04a). They stay fixed here so the
# scenarios are repeatable now that params holds the 04a result (THUMB_L_PROX 24.6, THUMB_L_DIST 30.1).
BRIEF_L1, BRIEF_L2 = 30.0, 28.0
DEFAULTS = dict(beta=0.0, psi=0.0, L0=0.0, c0=0.0, L1=BRIEF_L1, L2=BRIEF_L2,
                c_max=P.THUMB_ROM_MCP[1], d_max=P.THUMB_ROM_IP[1],     # thumb joint stops (deg)
                th_i=45.0, th_t=45.0)                                  # closing-path shapes (path model only)
# Angles that go all the way round (psi, phi) get a range wider than 360 deg so that a best value
# near +-180 is not cut in two by the search limits.
def _xr(a, b):
    """An x range given as distances toward the thumb side, as a sorted (lo, hi) pair."""
    return tuple(sorted((RADIAL * a, RADIAL * b)))


BOUNDS = dict(px=_xr(15.0, P.PALM_WIDTH / 2), py=(15.0, 55.0), pz=(PALM_FACE_Z, 0.0),
              alpha=(-60.0, 120.0), elev=(-40.0, 89.0), beta=(0.0, 120.0), psi=(-270.0, 270.0),
              L0=(0.0, 25.0), c0=(-60.0, 60.0), phi_lat=(-270.0, 270.0), phi_opp=(-270.0, 270.0),
              L1=(0.8 * BRIEF_L1, 1.2 * BRIEF_L1), L2=(0.8 * BRIEF_L2, 1.2 * BRIEF_L2),
              th_i=(0.0, 90.0), th_t=(0.0, 90.0))
# One-at-a-time "tolerance" for the worst-case check: the design should still pass if any single
# value is off by this much. Positions and lengths +-1 mm and printed angles +-2 deg (print and
# assembly error, ESTIMATED); closing-path shape +-5 deg (spring tuning, ESTIMATED).
ROBUST_STEP = dict(px=1.0, py=1.0, pz=1.0, alpha=2.0, elev=2.0, beta=2.0, psi=2.0, L0=1.0, c0=2.0,
                   phi_lat=2.0, phi_opp=2.0, L1=1.0, L2=1.0, th_i=5.0, th_t=5.0)


@dataclass
class Spec:
    """Which checks count toward pass/fail, and how the joints may move."""
    flat: bool = True        # F1
    exposed: bool = True     # F2
    path: bool = False       # True: each digit closes along one path (th_i, th_t); False: joints free (brief)


_A = ["px", "py", "pz", "alpha", "elev", "phi_lat", "phi_opp"]
_D = ["px", "py", "pz", "alpha", "elev", "beta", "psi", "L0", "c0", "phi_lat", "phi_opp"]
SCENARIOS = {
    # key: label, free = values the search may change, spec = checks, bounds / fixed = overrides
    "A": dict(label="Brief's model (knuckle on the pivot, thumb along the axis), brief's 4 checks only",
              free=_A, spec=Spec(False, False)),
    "A+": dict(label="Brief's model, all checks (adds F1 flat, F2 exposed)", free=_A, spec=Spec(True, True)),
    "A+L": dict(label="Brief's model, all checks, thumb lengths free +-20 %", free=_A + ["L1", "L2"],
                spec=Spec(True, True)),
    "A80": dict(label="Brief's model, brief's 4 checks only, pivot allowed up to y = 80 mm", free=_A,
                spec=Spec(False, False), bounds=dict(py=(15.0, 80.0))),
    "A+80": dict(label="Brief's model, all checks, pivot allowed up to y = 80 mm", free=_A, spec=Spec(True, True),
                 bounds=dict(py=(15.0, 80.0))),
    "B": dict(label="Bent base (beta, psi free), knuckle still on the pivot, all checks",
              free=["px", "py", "pz", "alpha", "elev", "beta", "psi", "phi_lat", "phi_opp"], spec=Spec(True, True)),
    "C": dict(label="Bent carrier (beta, psi, carrier length L0 free), all checks",
              free=["px", "py", "pz", "alpha", "elev", "beta", "psi", "L0", "phi_lat", "phi_opp"], spec=Spec(True, True)),
    "D": dict(label="Bent carrier + knuckle fork angle c0, all checks", free=_D, spec=Spec(True, True)),
    "E": dict(label="As D, thumb lengths free +-20 %", free=_D + ["L1", "L2"], spec=Spec(True, True)),
    "P": dict(label="Path-consistent: as E, but each digit closes along ONE path (shapes th_i, th_t free)",
              free=_D + ["L1", "L2", "th_i", "th_t"], spec=Spec(True, True, True)),
    "P90": dict(label="As P, thumb MCP allowed to bend 90 deg (params: 60)", free=_D + ["L1", "L2", "th_i", "th_t"],
                spec=Spec(True, True, True), fixed=dict(c_max=90.0)),
    "PF": dict(label="As P, index closes MCP-first (th_i 0-15 deg, as the tendon + elastic cord naturally do)",
               free=_D + ["L1", "L2", "th_i", "th_t"], spec=Spec(True, True, True), bounds=dict(th_i=(0.0, 15.0))),
    "PF90": dict(label="As PF, thumb MCP allowed to bend 90 deg (params: 60)", free=_D + ["L1", "L2", "th_i", "th_t"],
                 spec=Spec(True, True, True), bounds=dict(th_i=(0.0, 15.0)), fixed=dict(c_max=90.0)),
    "PF70": dict(label="As PF, pivot allowed up to y = 70 mm", free=_D + ["L1", "L2", "th_i", "th_t"],
                 spec=Spec(True, True, True), bounds=dict(th_i=(0.0, 15.0), py=(15.0, 70.0))),
    "PnoF1": dict(label="As P, without F1 (open thumb in the lateral stop may sit low)",
                  free=_D + ["L1", "L2", "th_i", "th_t"], spec=Spec(False, True, True)),
    "R": dict(label="Path-consistent, all checks; thumb MCP to 90 deg, pivot up to y = 70, fork angle -90..60",
              free=_D + ["L1", "L2", "th_i", "th_t"], spec=Spec(True, True, True),
              bounds=dict(py=(15.0, 70.0), c0=(-90.0, 60.0)), fixed=dict(c_max=90.0)),
}
RECOMMENDED = "PF"
# Extra scenarios for --pf-multistart only (not part of the default report)
EXTRA_SCENARIOS = {
    "PF22": dict(label="As PF, thumb first link allowed down to 22 mm (PF: 24)", free=_D + ["L1", "L2", "th_i", "th_t"],
                 spec=Spec(True, True, True), bounds=dict(th_i=(0.0, 15.0), L1=(22.0, 1.2 * BRIEF_L1))),
}


def scen(key):
    """(label, free values, spec, bounds, fixed values) for a scenario."""
    s = SCENARIOS[key] if key in SCENARIOS else EXTRA_SCENARIOS[key]
    return s["label"], s["free"], s["spec"], {**BOUNDS, **s.get("bounds", {})}, dict(s.get("fixed", {}))


# Results of the searches with the first 04a stick model (--stick-model; --search, 2026-11-22, seed 7),
# pasted here so the default run is quick and repeatable. px is the pivot's world x (thumb side = -X
# since D-024; these were found in the old mirror frame and then had px negated). "robust" = the
# recommended scenario after centring (centre_design). None = not searched yet (the script then runs
# the search).
STORED_STICK = {
    "A": {'px': -22.02, 'py': 55.0, 'pz': -12.57, 'alpha': 90.0, 'elev': 55.6, 'phi_lat': -97.9, 'phi_opp': -48.32},
    "A+": {'px': -15.00, 'py': 36.16, 'pz': -13.0, 'alpha': 21.53, 'elev': 13.05, 'phi_lat': 81.43, 'phi_opp': 81.44},
    "A+L": {'px': -15.73, 'py': 41.74, 'pz': -13.0, 'alpha': 27.73, 'elev': 14.33, 'phi_lat': 77.83, 'phi_opp': 78.35,
            'L1': 26.67, 'L2': 22.4},
    "B": {'px': -20.92, 'py': 49.45, 'pz': -13.0, 'alpha': 21.48, 'elev': 34.82, 'beta': 23.75, 'psi': 158.28,
          'phi_lat': -128.73, 'phi_opp': 147.9},
    "C": {'px': -41.71, 'py': 55.0, 'pz': -0.19, 'alpha': 8.17, 'elev': 26.44, 'beta': 46.66, 'psi': 176.22,
          'L0': 20.41, 'phi_lat': -174.71, 'phi_opp': 56.15},
    "A80": {'px': -21.81, 'py': 69.68, 'pz': -12.99, 'alpha': 119.98, 'elev': 42.29, 'phi_lat': 112.91, 'phi_opp': 69.84},
    "A+80": {'px': -42.25, 'py': 20.33, 'pz': -13.0, 'alpha': 35.53, 'elev': -9.83, 'phi_lat': 49.56, 'phi_opp': 42.59},
    "D": {'px': -41.57, 'py': 55.0, 'pz': -2.73, 'alpha': 9.48, 'elev': 25.08, 'beta': 32.28, 'psi': 178.88, 'L0': 12.87,
          'c0': -29.97, 'phi_lat': -179.97, 'phi_opp': 57.06},
    "E": {'px': -38.66, 'py': 54.85, 'pz': -4.08, 'alpha': 11.33, 'elev': 23.01, 'beta': 26.42, 'psi': 180.87, 'L0': 17.94,
          'c0': -38.23, 'phi_lat': -177.96, 'phi_opp': 58.78, 'L1': 24.48, 'L2': 29.21},
    "P": {'px': -22.97, 'py': 32.08, 'pz': -12.85, 'alpha': 13.31, 'elev': 47.64, 'beta': 20.75, 'psi': 241.12, 'L0': 10.14,
          'c0': -35.74, 'phi_lat': -73.12, 'phi_opp': -58.16, 'L1': 27.83, 'L2': 23.76, 'th_i': 80.17, 'th_t': 35.4},
    "P90": {'px': -36.33, 'py': 54.9, 'pz': -6.85, 'alpha': 30.73, 'elev': 32.22, 'beta': 19.52, 'psi': 167.12, 'L0': 10.94,
            'c0': -55.19, 'phi_lat': -191.56, 'phi_opp': 37.78, 'L1': 24.01, 'L2': 25.38, 'th_i': 8.84, 'th_t': 73.13},
    "PF": {'px': -42.25, 'py': 54.59, 'pz': -8.5, 'alpha': 22.99, 'elev': 25.43, 'beta': 15.05, 'psi': -199.67, 'L0': 5.19,
           'c0': -59.99, 'phi_lat': 155.7, 'phi_opp': 32.4, 'L1': 24.28, 'L2': 31.34, 'th_i': 2.73, 'th_t': 24.42},
    "PF90": {'px': -30.08, 'py': 55.0, 'pz': -7.77, 'alpha': 16.0, 'elev': 1.2, 'beta': 79.41, 'psi': -217.53, 'L0': 16.34,
             'c0': 28.32, 'phi_lat': 188.78, 'phi_opp': -265.1, 'L1': 29.37, 'L2': 25.6, 'th_i': 3.94, 'th_t': 53.26},
    "PF70": {'px': -24.57, 'py': 60.83, 'pz': -3.2, 'alpha': 24.03, 'elev': -5.2, 'beta': 61.27, 'psi': 127.54, 'L0': 20.97,
             'c0': 2.01, 'phi_lat': -166.5, 'phi_opp': 82.95, 'L1': 25.48, 'L2': 31.95, 'th_i': 1.91, 'th_t': 49.08},
    "PnoF1": {'px': -42.23, 'py': 54.99, 'pz': -8.61, 'alpha': 24.36, 'elev': 27.8, 'beta': 14.39, 'psi': -197.11, 'L0': 4.79,
              'c0': -59.92, 'phi_lat': 155.33, 'phi_opp': 32.81, 'L1': 24.01, 'L2': 31.5, 'th_i': 2.99, 'th_t': 24.65},
    "R": {'px': -41.14, 'py': 45.25, 'pz': -1.24, 'alpha': 20.25, 'elev': 32.96, 'beta': 13.62, 'psi': -163.85, 'L0': 22.25,
          'c0': -65.24, 'phi_lat': -163.95, 'phi_opp': 57.13, 'L1': 24.0, 'L2': 22.6, 'th_i': 2.56, 'th_t': 13.29},
    # PF centred (seeds 23 and 31 both converged here; seed 7 -0.21, seed 11 +0.05)
    "robust": {'px': -41.74, 'py': 52.85, 'pz': -9.12, 'alpha': 22.24, 'elev': 25.3, 'beta': 16.4, 'psi': -200.23,
               'L0': 5.94, 'c0': -57.85, 'phi_lat': 160.41, 'phi_opp': 31.94, 'L1': 24.55, 'L2': 30.06, 'th_i': 5.52,
               'th_t': 20.05},
}
# With the real finger geometry (default, finger_v1): PF re-searched and centred
# (--pf-multistart --seeds 1 2 3 --maxiter 300 --workers 14, 2026-11-22, 13 min; centring of all nine
# results with pick_centred, 3 min); every other scenario keeps its stick-model design, re-evaluated
# but not re-searched. The nine PF results (start a/b/c x seed 1/2/3), all passing (+0.043 to +0.070):
PF_FOUND_V1 = {
    'a1': {'px': -40.78, 'py': 52.9, 'pz': -7.91, 'alpha': 23.35, 'elev': 21.31, 'beta': 16.57, 'psi': -199.79, 'L0': 7.37,
           'c0': -59.85, 'phi_lat': 160.32, 'phi_opp': 35.09, 'L1': 24.06, 'L2': 32.87, 'th_i': 0.63, 'th_t': 0.13},
    'a2': {'px': -41.59, 'py': 53.85, 'pz': -8.46, 'alpha': 21.15, 'elev': 25.21, 'beta': 14.25, 'psi': -192.47, 'L0': 6.9,
           'c0': -59.92, 'phi_lat': 166.38, 'phi_opp': 39.64, 'L1': 24.01, 'L2': 30.38, 'th_i': 1.73, 'th_t': 1.95},
    'a3': {'px': -41.43, 'py': 53.64, 'pz': -9.51, 'alpha': 22.26, 'elev': 20.37, 'beta': 16.87, 'psi': -197.35, 'L0': 6.07,
           'c0': -59.53, 'phi_lat': 163.87, 'phi_opp': 37.17, 'L1': 24.13, 'L2': 32.25, 'th_i': 0.32, 'th_t': 1.57},
    'b1': {'px': -38.14, 'py': 52.16, 'pz': -7.43, 'alpha': 24.16, 'elev': 17.44, 'beta': 24.71, 'psi': -195.95, 'L0': 9.88,
           'c0': -49.26, 'phi_lat': 172.46, 'phi_opp': 43.3, 'L1': 24.12, 'L2': 33.01, 'th_i': 0.47, 'th_t': 4.88},
    'b2': {'px': -40.78, 'py': 53.32, 'pz': -7.56, 'alpha': 16.83, 'elev': 27.89, 'beta': 23.23, 'psi': -180.29, 'L0': 9.82,
           'c0': -46.3, 'phi_lat': 181.57, 'phi_opp': 51.46, 'L1': 24.0, 'L2': 27.45, 'th_i': 3.52, 'th_t': 6.82},
    'b3': {'px': -40.17, 'py': 53.65, 'pz': -8.3, 'alpha': 20.76, 'elev': 22.62, 'beta': 23.89, 'psi': -188.95, 'L0': 8.33,
           'c0': -48.78, 'phi_lat': 172.84, 'phi_opp': 46.37, 'L1': 24.0, 'L2': 30.16, 'th_i': 2.26, 'th_t': 1.99},
    'c1': {'px': -40.19, 'py': 53.84, 'pz': -2.06, 'alpha': 19.56, 'elev': 26.88, 'beta': 40.72, 'psi': -188.95, 'L0': 11.26,
           'c0': -25.9, 'phi_lat': 176.97, 'phi_opp': 50.45, 'L1': 24.37, 'L2': 32.79, 'th_i': 1.88, 'th_t': 0.93},
    'c2': {'px': -38.74, 'py': 52.13, 'pz': -1.78, 'alpha': 23.06, 'elev': 24.13, 'beta': 33.17, 'psi': 166.29, 'L0': 12.83,
           'c0': -35.09, 'phi_lat': -187.69, 'phi_opp': 46.36, 'L1': 24.01, 'L2': 33.38, 'th_i': 0.54, 'th_t': 8.98},
    'c3': {'px': -41.23, 'py': 54.06, 'pz': -1.78, 'alpha': 16.51, 'elev': 30.74, 'beta': 36.15, 'psi': 176.04, 'L0': 11.54,
           'c0': -28.91, 'phi_lat': 181.37, 'phi_opp': 51.57, 'L1': 24.08, 'L2': 30.49, 'th_i': 2.37, 'th_t': 0.19},
}
# a3 centred: best centred score of the nine (+0.025; a1 centred +0.015, b2 +0.023, b1 +0.021). In params
# since 2026-11-22. It fails once the real tip shapes of the touching pair count (-0.12, tip-shape check).
A3_CENTRED = {'px': -41.61, 'py': 52.5, 'pz': -9.16, 'alpha': 21.61, 'elev': 20.17, 'beta': 17.43, 'psi': -197.65,
              'L0': 6.85, 'c0': -56.87, 'phi_lat': 164.57, 'phi_opp': 36.71, 'L1': 24.69, 'L2': 32.11, 'th_i': 3.3,
              'th_t': 11.05}
# Tip-shape re-search (real shapes of the touching fingertips must not overlap): --pf-multistart --seeds 1
# --maxiter 120 --polish-iter 800 --workers 14, 2026-11-23, 33 min, from the params design (p), the eight
# other finger_v1 results and the three stick-model starts (a, b, c). Key = start/seed. NONE PASSES.
PF_TIPS_FOUND = {
    'a2/1': {'px': -42.24, 'py': 54.57, 'pz': -7.3, 'alpha': 20.69, 'elev': 26.73, 'beta': 17.05, 'psi': -194.85,
             'L0': 7.11, 'c0': -56.16, 'phi_lat': 163.9, 'phi_opp': 38.18, 'L1': 24.72, 'L2': 30.79, 'th_i': 7.6,
             'th_t': 2.99},                                                                       # -0.010
    'a1/1': {'px': -41.09, 'py': 53.07, 'pz': -6.69, 'alpha': 19.52, 'elev': 24.42, 'beta': 18.86, 'psi': -192.9,
             'L0': 8.51, 'c0': -54.7, 'phi_lat': 165.75, 'phi_opp': 42.34, 'L1': 24.71, 'L2': 32.24, 'th_i': 1.75,
             'th_t': 4.37},                                                                       # -0.031
    'c1/1': {'px': -41.37, 'py': 53.71, 'pz': -2.36, 'alpha': 18.95, 'elev': 25.7, 'beta': 39.06, 'psi': -186.87,
             'L0': 11.49, 'c0': -28.26, 'phi_lat': 182.23, 'phi_opp': 50.69, 'L1': 24.68, 'L2': 33.22, 'th_i': 1.95,
             'th_t': 6.38},                                                                       # -0.034
    'b1/1': {'px': -40.7, 'py': 50.24, 'pz': -6.11, 'alpha': 24.27, 'elev': 21.67, 'beta': 23.52, 'psi': -200.25,
             'L0': 10.0, 'c0': -50.17, 'phi_lat': 160.01, 'phi_opp': 35.8, 'L1': 24.54, 'L2': 33.59, 'th_i': 4.55,
             'th_t': 7.82},                                                                       # -0.039
    'b3/1': {'px': -42.18, 'py': 52.35, 'pz': -8.44, 'alpha': 17.59, 'elev': 23.63, 'beta': 23.81, 'psi': -180.9,
             'L0': 8.38, 'c0': -48.51, 'phi_lat': 186.31, 'phi_opp': 50.72, 'L1': 24.38, 'L2': 30.62, 'th_i': 4.92,
             'th_t': 19.18},                                                                      # -0.040
    'p/1': {'px': -41.92, 'py': 54.76, 'pz': -7.43, 'alpha': 18.1, 'elev': 23.99, 'beta': 20.73, 'psi': -191.51,
            'L0': 7.73, 'c0': -52.9, 'phi_lat': 173.91, 'phi_opp': 44.69, 'L1': 24.09, 'L2': 31.71, 'th_i': 4.09,
            'th_t': 20.43},                                                                       # -0.043
    'c2/1': {'px': -38.61, 'py': 52.64, 'pz': -0.97, 'alpha': 18.84, 'elev': 27.14, 'beta': 31.0, 'psi': 171.23,
             'L0': 13.43, 'c0': -36.88, 'phi_lat': -181.91, 'phi_opp': 50.89, 'L1': 24.5, 'L2': 32.25, 'th_i': 4.07,
             'th_t': 3.61},                                                                       # -0.044
    'b2/1': {'px': -42.04, 'py': 51.74, 'pz': -10.06, 'alpha': 14.54, 'elev': 24.48, 'beta': 19.9, 'psi': -171.2,
             'L0': 9.3, 'c0': -51.58, 'phi_lat': 192.29, 'phi_opp': 57.51, 'L1': 25.21, 'L2': 27.13, 'th_i': 6.75,
             'th_t': 10.74},                                                                      # -0.047
    'a/1': {'px': -40.78, 'py': 51.07, 'pz': -10.96, 'alpha': 19.83, 'elev': 21.82, 'beta': 15.03, 'psi': -196.65,
            'L0': 7.32, 'c0': -59.01, 'phi_lat': 165.7, 'phi_opp': 36.34, 'L1': 25.53, 'L2': 30.58, 'th_i': 5.12,
            'th_t': 4.66},                                                                        # -0.049
    'c3/1': {'px': -40.79, 'py': 53.55, 'pz': -2.4, 'alpha': 17.39, 'elev': 29.32, 'beta': 35.99, 'psi': 179.69,
             'L0': 11.27, 'c0': -30.73, 'phi_lat': 195.2, 'phi_opp': 53.42, 'L1': 24.92, 'L2': 29.64, 'th_i': 6.21,
             'th_t': 13.06},                                                                      # -0.055
    'b/1': {'px': -42.24, 'py': 53.6, 'pz': -7.42, 'alpha': 12.19, 'elev': 34.11, 'beta': 19.41, 'psi': 193.04,
            'L0': 11.96, 'c0': -49.56, 'phi_lat': 197.34, 'phi_opp': 59.25, 'L1': 24.06, 'L2': 23.46, 'th_i': 4.28,
            'th_t': 44.81},                                                                       # -0.074
    'c/1': {'px': -42.15, 'py': 51.89, 'pz': -2.37, 'alpha': 8.62, 'elev': 31.96, 'beta': 40.06, 'psi': -170.49,
            'L0': 11.2, 'c0': -28.09, 'phi_lat': 198.06, 'phi_opp': 57.86, 'L1': 26.03, 'L2': 27.49, 'th_i': 0.17,
            'th_t': 11.35},                                                                       # -0.120
}
# With a rounder palm-end corner on every fingertip (R4.5 instead of finger_v1's R3; --tip-end-r 4.5):
# a2/1 polished (Nelder-Mead, 500 steps, +0.033) then centred: +0.010, the only passing design found
# with real tip shapes. Needs the CAD change, so it is not the stored default.
TIP_R45_DESIGN = {'px': -41.9, 'py': 54.49, 'pz': -7.52, 'alpha': 21.49, 'elev': 26.32, 'beta': 17.8, 'psi': -194.71,
                  'L0': 6.3, 'c0': -57.03, 'phi_lat': 163.32, 'phi_opp': 38.06, 'L1': 24.69, 'L2': 31.17, 'th_i': 7.53,
                  'th_t': 3.8}
STORED_V1 = dict(STORED_STICK)
STORED_V1.update({
    "PF": PF_TIPS_FOUND["a2/1"],                     # best with the tip-shape check (-0.010: fails narrowly)
    "robust": PF_TIPS_FOUND["a2/1"],                 # centring cannot move a failing design (no pass range)
})


def stored():
    return STORED_STICK if GEOMETRY == "stick" else STORED_V1


# =========================================================================== geometry
def _dir_norm(h):
    c, s = np.cos(h), np.sin(h)
    return np.stack([c, s], -1), np.stack([-s, c], -1)


def chain2d(q1, q2, L1, La, Lb, fixed):
    """Planar 2-joint digit in its own (s, t) plane: s along the straight digit, t toward the
    palm side. q1, q2 = joint flexion (deg, arrays). Joint 1 pin at the origin; the proximal
    link's mid-depth line is MCP_PIN_DORSAL_OFFSET palm-ward of it, the joint-2 pin T_PIP
    palm-ward (the links' backs flush), the distal unit's mid-depth line PIP_PIN_DORSAL_OFFSET
    palm-ward of joint 2. Distal unit: middle section La straight, then the tip Lb turned by
    `fixed` deg (the finger's fixed DIP) about the crease point on the middle section's line; the
    tip's back is flush with the middle section's, so its own mid-depth line is TIP_SHIFT toward
    the back and its palm face PAD_DEPTH palm-ward (as cad/finger_v1 tip_outline / pad_point).
    Returns points and unit vectors as (..., 2) arrays."""
    off1, off2 = P.MCP_PIN_DORSAL_OFFSET, P.PIP_PIN_DORSAL_OFFSET
    q1 = np.asarray(q1, float)
    q2 = np.asarray(q2, float)
    h1 = np.radians(q1)
    h2 = h1 + np.radians(q2)
    h3 = h2 + math.radians(fixed)
    d1, p1 = _dir_norm(h1)
    d2, p2 = _dir_norm(h2)
    d3, p3 = _dir_norm(h3)
    c1 = off1 * p1                    # start of the link-1 mid-depth line (palm side of the pin)
    e1 = c1 + L1 * d1                 # its end, under the joint-2 pin
    j2 = L1 * d1 + T_PIP * p1         # joint-2 pin
    c2 = j2 + off2 * p2               # start of the distal unit's mid-depth line
    k = c2 + La * d2                  # crease (finger: fixed DIP)
    tip = k + Lb * d3                 # tip end, on the crease line
    kt = k - TIP_SHIFT * p3           # tip section's own mid-depth line, at the crease
    pad = k + (Lb - PAD_BACK) * d3 + PAD_DEPTH * p3
    pocket = k + (Lb - POCKET_BACK) * d3 + PAD_DEPTH * p3
    return dict(c1=c1, e1=e1, j2=j2, c2=c2, k=k, kt=kt, tip=tip, pad=pad, pocket=pocket, n=p3, d1=d1, d2=d2,
                p2=p2, d3=d3)


_DIRS = ("n", "d1", "d2", "p2", "d3")


def to3d(ch, origin, es, et):
    out = {}
    for key, v in ch.items():
        w = v[..., 0:1] * es + v[..., 1:2] * et
        out[key] = w if key in _DIRS else origin + w
    return out


def finger_x(name):
    return RADIAL * FINGER_SLOT[name] * P.FINGER_PITCH


def finger_y(name):
    return P.MCP_Y + P.MCP_Y_OFFSETS[name]


def finger3d(name, a, b):
    origin = np.array([finger_x(name), finger_y(name), Z_FINGER + P.MCP_PIN_DORSAL_OFFSET])
    ch = chain2d(a, b, P.FINGER_L_PROX, P.FINGER_L_MID, P.FINGER_L_TIP, P.FINGER_DIP_FIXED)
    f = to3d(ch, origin, np.array([0.0, 1.0, 0.0]), np.array([0.0, 0.0, -1.0]))
    f["a"] = np.asarray(a, float) * np.ones(f["pad"].shape[:-1])
    f["b"] = np.asarray(b, float) * np.ones(f["pad"].shape[:-1])
    f["caps"] = [(f["c1"], f["e1"], R_FINGER[0]), (f["c2"], f["k"], R_FINGER[1]),
                 _tip_cap(f, P.FINGER_L_TIP, R_FINGER[2])]
    return f


def _tip_cap(ch, Lb, r):
    """Tip capsule: on the tip section's mid-depth line, from the crease to r short of the tip end."""
    return (ch["kt"], ch["kt"] + (Lb - r) * ch["d3"], r)


def subset(f, mask):
    g = {k: (v[mask] if isinstance(v, np.ndarray) and v.ndim >= 1 else v) for k, v in f.items() if k != "caps"}
    g["caps"] = [(p[mask], q[mask], r) for p, q, r in f["caps"]]
    return g


def unit_axis(alpha, elev):
    """Swing axis: splay alpha from +Y toward the thumb side, tilt elev toward the palm side (-Z)."""
    a, e = math.radians(alpha), math.radians(elev)
    return np.array([RADIAL * math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)])


def thumb_frames(d, phi):
    """Pivot P0, knuckle MCP, axis u, thumb direction e and palm-side direction n at swing angle phi."""
    u = unit_axis(d["alpha"], d["elev"])
    r = np.array([-RADIAL, 0.0, 0.0]) + RADIAL * u[0] * u   # toward the fingers (ulnar) made square to u
    if np.linalg.norm(r) < 1e-6:
        r = np.array([0.0, 0.0, -1.0]) + u[2] * u
    r /= np.linalg.norm(r)
    w = np.cross(u, r)
    if w[2] > 0:                                          # +phi turns from "toward the fingers" toward the palm side
        w = -w
    f, b, s = math.radians(phi), math.radians(d["beta"]), math.radians(d["psi"])
    m = math.cos(f) * r + math.sin(f) * w
    e = math.cos(b) * u + math.sin(b) * m
    k1 = -math.sin(b) * u + math.cos(b) * m
    k2 = RADIAL * np.cross(e, k1)     # RADIAL keeps psi's turning sense tied to the anatomy, not the sign of X
    n = math.cos(s) * k1 + math.sin(s) * k2
    P0 = np.array([d["px"], d["py"], d["pz"]])
    return P0, P0 + d["L0"] * e, u, e, n


def box_sdf(p):
    c = (BOX_LO + BOX_HI) / 2
    h = (BOX_HI - BOX_LO) / 2
    q = np.abs(p - c) - h
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(np.max(q, axis=-1), 0)


_TS = np.linspace(0.0, 1.0, 17)


def cap_box_clear(p, q, r, s0=0.0):
    """Capsule p->q (radius r) clearance from the palm box (mm, negative = inside), ignoring the
    first s0 mm of the segment. Sampled at 17 points (error < 0.3 mm for these lengths)."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    ts = _TS.reshape((-1,) + (1,) * p.ndim)
    sd = box_sdf(p + ts * (q - p))                       # (17, ...)
    if s0 > 0:
        L = np.linalg.norm(q - p, axis=-1)
        sd = np.where(_TS.reshape((-1,) + (1,) * (p.ndim - 1)) * L < s0, np.inf, sd)
    return sd.min(axis=0) - r


def seg_seg(p1, q1, p2, q2):
    """Shortest distance between segments p1-q1 and p2-q2 (vectorised, Ericson 2005)."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a = np.sum(d1 * d1, -1)
    e = np.sum(d2 * d2, -1)
    f = np.sum(d2 * r, -1)
    c = np.sum(d1 * r, -1)
    b = np.sum(d1 * d2, -1)
    den = a * e - b * b
    s = np.where(den > 1e-9, np.clip((b * f - c * e) / np.where(den > 1e-9, den, 1.0), 0, 1), 0.0)
    t = (b * s + f) / e
    a_ = np.where(a > 1e-12, a, 1.0)                     # a zero-length segment (a point) stays finite
    s = np.where(t < 0, np.clip(-c / a_, 0, 1), np.where(t > 1, np.clip((b - c) / a_, 0, 1), s))
    t = np.clip(t, 0, 1)
    return np.linalg.norm(p1 + s[..., None] * d1 - p2 - t[..., None] * d2, axis=-1)


def cap_gap(c1, c2):
    return seg_seg(c1[0], c1[1], c2[0], c2[1]) - c1[2] - c2[2]


def caps_low_z(caps):
    return min(float(np.min(np.minimum(p[..., 2], q[..., 2]) - r)) for p, q, r in caps)


def angle_grid(lo1, hi1, lo2, hi2, step=GRID_STEP):
    A, B = np.meshgrid(np.arange(lo1, hi1 + 1e-9, step), np.arange(lo2, hi2 + 1e-9, step), indexing="ij")
    return A.ravel(), B.ravel()


# =========================================================================== thumb
_GRIDS = {}


def thumb_grid(c_max, d_max):
    """Thumb (MCP, IP) angle grid up to STOP_MARGIN short of the stops (cached)."""
    key = (round(c_max, 3), round(d_max, 3))
    if key not in _GRIDS:
        _GRIDS[key] = angle_grid(0.0, c_max - STOP_MARGIN, 0.0, d_max - STOP_MARGIN)
    return _GRIDS[key]


def thumb3d(d, phi, c=None, dd=None):
    """Thumb at swing angle phi for MCP angles c and IP angles dd (joint angles, 0 = open). The MCP
    fork is mounted on the carrier at c0, so the proximal link sits at c0 + c from the carrier."""
    if c is None:
        c, dd = thumb_grid(d["c_max"], d["d_max"])
    P0, mcp, u, e, n = thumb_frames(d, phi)
    La, Lb = thumb_split(d["L2"])
    ch = chain2d(np.asarray(c, float) + d["c0"], dd, d["L1"], La, Lb, THUMB_DIP)
    t = to3d(ch, mcp, e, n)
    t.update(P0=P0, mcp=mcp, u=u, e=e, nf=n, c=np.asarray(c, float), d=np.asarray(dd, float))
    # capsules [proximal, (middle section), tip]: every one after the first belongs to the distal unit
    t["caps"] = [(t["c1"], t["e1"], R_THUMB[0])]
    if THUMB_LA > 0:
        t["caps"].append((t["c2"], t["k"], R_THUMB[1]))
    t["caps"].append(_tip_cap(t, Lb, R_THUMB[2]))
    shape = t["pad"].shape
    t["carrier"] = (np.broadcast_to(P0, shape), np.broadcast_to(mcp, shape), R_CARRIER) if d["L0"] > 0.5 else None
    t["palm"] = np.minimum.reduce([cap_box_clear(*t["caps"][0], s0=KNUCKLE_EXCL)]
                                  + [cap_box_clear(*cp) for cp in t["caps"][1:]])
    return t


def thumb_split(L2):
    """Thumb distal unit: (middle-section length, tip length). The tip keeps at least its own
    radius, so very short trial lengths (sensitivity sweeps) shorten the middle section instead."""
    La = min(THUMB_LA, max(L2 - R_THUMB[2] - 0.5, 0.5)) if THUMB_LA > 0 else 0.0
    return La, L2 - La


def thumb_distal_caps():
    """Indices of the thumb's distal-unit capsules in thumb_caps_at() (the carrier comes last)."""
    return (1, 2) if THUMB_LA > 0 else (1,)


def contact_skip(finger_cap):
    """Capsule pairs left out of the collision check because they are the contact pair: the
    thumb's distal unit against the finger section it presses on (2 = tip, 1 = middle section).
    The real-shape tip check below covers that pair instead."""
    return {(i, finger_cap) for i in thumb_distal_caps()}


# =========================================================================== real tip shapes (touching pair)
# The capsules leave the contact pair out, and the pads are points, so they cannot see a fingertip
# END reaching the other pad first (the thumb rig CAD found exactly that). This models the touching
# distal units with their real shape, from cad/finger_v1 (tip_outline, make_distal), in the distal
# frame (PIP / IP pin at the origin, y along the link, z toward the back):
#   middle section: 14 x 14 box, y 6.5..l_mid, z -7.7..+6.3;
#   tip: side outline = a 12.7-deep tip, back flush at z = +6.3, turned `dip` palm-ward about the crease
#        (y = l_mid, z = -0.7); finger: back flat to l_mid + 10 then a 45 deg bevel to the end face;
#        palm-end corner rounded R3; 12.7 wide (x +-6.35).
# Each is modelled as a core shrunk by EDGE_R (2 mm) and grown back by a 2 mm ball, so every edge is
# rounded R2 (CAD: palm and end edges R2, back edges a 1 mm chamfer, which cuts about as deep) and every
# corner of the side outline R3 (CAD: R3 at the palm-end corner, where pads meet; the others sit on the
# back, away from any grip). Gap between two units = (smallest distance from the thumb's core to the
# finger's shape) - 2, with the thumb core sampled densely on its edges and every 1 mm on its faces
# (error under about 0.1 mm), and the finger's shape as an exact signed distance.
TIP_CHECK = os.environ.get("THUMB_TIP_CHECK", "1") != "0"   # --no-tip-check turns it off (comparison only)
EDGE_R = 2.0                # finger_v1 EDGE_R
TIP_END_R = float(os.environ.get("THUMB_TIP_END_R", str(P.FINGERTIP_END_R)))   # params (finger_v1 reads it too); --tip-end-r tries others
TIP_BEVEL_FROM = 10.0       # finger_v1 TIP_BEVEL_FROM
MID_Y0 = 6.5                # finger_v1: the middle section's body starts this far from the pin
TIP_GAP_SCALE = 3.0         # overlap of the touching pair, mm, that scores -1 (as the capsule gaps)


def _tip_profile(l_mid, l_tip, dip):
    """Side outline of the fingertip (y, z), distal frame, sharp-cornered, as finger_v1.tip_outline. It
    starts 3 mm inside the middle section (the tip is smaller than that section there)."""
    zm = -P.PIP_PIN_DORSAL_OFFSET
    zt = zm + P.FINGER_D_PIP / 2
    a = math.radians(dip)

    def turn(y, z):
        dy, dz = y - l_mid, z - zm
        return (l_mid + dy * math.cos(a) + dz * math.sin(a), zm - dy * math.sin(a) + dz * math.cos(a))
    zp = zt - P.FINGER_D_TIP
    p0, p1, p2 = turn(l_mid, zp), turn(l_mid + l_tip, zp), turn(l_mid + l_tip, zt)
    ys = min(p0[0], l_mid) - 3.0
    ps = (ys, p0[1] + (p1[1] - p0[1]) / (p1[0] - p0[0]) * (ys - p0[0]))
    if dip <= 0:
        return [(ys, zt), p2, p1, ps]
    ya = l_mid + TIP_BEVEL_FROM
    ey, ez = p2[0] - p1[0], p2[1] - p1[1]
    s = (zt - p1[1] - p1[0] + ya) / (ez + ey)
    return [(ys, zt), (ya, zt), (p1[0] + s * ey, p1[1] + s * ez), p1, ps]


def _offset_convex(poly, d):
    """Convex polygon moved inward by d (vertices, same order). Raises if an edge vanishes."""
    V = np.asarray(poly, float)
    n = len(V)
    area = 0.5 * sum(V[i, 0] * V[(i + 1) % n, 1] - V[(i + 1) % n, 0] * V[i, 1] for i in range(n))
    sg = 1.0 if area > 0 else -1.0
    lines = []
    for i in range(n):
        e = V[(i + 1) % n] - V[i]
        e = e / np.linalg.norm(e)
        nin = sg * np.array([-e[1], e[0]])
        lines.append((nin, float(nin @ V[i]) + d))
    W = np.array([np.linalg.solve(np.array([lines[i - 1][0], lines[i][0]]), np.array([lines[i - 1][1], lines[i][1]]))
                  for i in range(n)])
    for i in range(n):
        if np.dot(W[(i + 1) % n] - W[i], V[(i + 1) % n] - V[i]) <= 0:
            raise ValueError("tip outline too small for the edge rounding")
    return W if sg > 0 else W[::-1]          # counter-clockwise


def _sdf_poly(V, y, z):
    """Signed distance (negative inside) to a counter-clockwise convex polygon V, at points (y, z)."""
    d = np.full(np.shape(y), np.inf)
    inside = np.ones(np.shape(y), bool)
    for i in range(len(V)):
        a, b = V[i], V[(i + 1) % len(V)]
        ey, ez = b - a
        wy, wz = y - a[0], z - a[1]
        h = np.clip((wy * ey + wz * ez) / (ey * ey + ez * ez), 0.0, 1.0)
        d = np.minimum(d, np.hypot(wy - h * ey, wz - h * ez))
        inside &= (ey * wz - ez * wy) >= 0
    return np.where(inside, -d, d)


class DistalShape:
    """One distal unit's real shape: cores (middle-section box, tip prism) and their samples."""

    def __init__(self, l_mid, l_tip, dip):
        r, rho = EDGE_R, TIP_END_R - EDGE_R
        self.Q = _offset_convex(_tip_profile(l_mid, l_tip, dip), r + rho)   # tip core outline before its R1 rounding
        self.rho, self.hx = rho, P.FINGER_D_TIP / 2 - r
        zm = -P.PIP_PIN_DORSAL_OFFSET
        self.mid_c = np.array([0.0, (MID_Y0 + l_mid) / 2, zm])              # middle-section core (box)
        self.mid_h = np.array([P.FINGER_D_PIP / 2 - r, (l_mid - MID_Y0) / 2 - r, P.FINGER_D_PIP / 2 - r])
        self._pts = None

    def sdf(self, q):
        """Signed distance from points q (..., 3) to the real shape (the cores grown by EDGE_R)."""
        dd = _sdf_poly(self.Q, q[..., 1], q[..., 2]) - self.rho
        wx = np.abs(q[..., 0]) - self.hx
        tip = np.minimum(np.maximum(dd, wx), 0.0) + np.hypot(np.maximum(dd, 0.0), np.maximum(wx, 0.0))
        b = np.abs(q - self.mid_c) - self.mid_h
        mid = np.linalg.norm(np.maximum(b, 0.0), axis=-1) + np.minimum(b.max(axis=-1), 0.0)
        return np.minimum(tip, mid) - EDGE_R

    def core_points(self, step=1.0, edge_step=0.5):
        """Sample points on the cores' surfaces: every edge_step along edges, every `step` on faces."""
        if self._pts is not None:
            return self._pts
        pts = []
        # tip core: outline of Q grown by rho (straight parts + R rho arcs), swept across x
        Q, n = self.Q, len(self.Q)
        curve = []
        for i in range(n):
            a, b = Q[i], Q[(i + 1) % n]
            e = (b - a) / np.linalg.norm(b - a)
            nout = np.array([e[1], -e[0]])                    # outward for a counter-clockwise polygon
            L = np.linalg.norm(b - a)
            for t in np.linspace(0, L, max(2, int(L / edge_step) + 1)):
                curve.append(a + t * e + self.rho * nout)
            c, e2 = b, Q[(i + 2) % n] - b
            e2 = e2 / np.linalg.norm(e2)
            n2 = np.array([e2[1], -e2[0]])
            a0, a1 = math.atan2(nout[1], nout[0]), math.atan2(n2[1], n2[0])
            a1 = a1 if a1 >= a0 else a1 + 2 * math.pi       # the outward normal turns anticlockwise
            for ang in np.linspace(a0, a1, max(2, int(abs(a1 - a0) * self.rho / edge_step) + 2)):
                curve.append(c + self.rho * np.array([math.cos(ang), math.sin(ang)]))
        curve = np.array(curve)
        for x in np.linspace(-self.hx, self.hx, max(2, int(2 * self.hx / step) + 1)):
            pts.append(np.c_[np.full(len(curve), x), curve])
        lo, hi = Q.min(axis=0) - self.rho, Q.max(axis=0) + self.rho
        gy, gz = np.meshgrid(np.arange(lo[0], hi[0] + 1e-9, step), np.arange(lo[1], hi[1] + 1e-9, step), indexing="ij")
        inside = (_sdf_poly(Q, gy, gz) - self.rho) <= 0
        for x in (-self.hx, self.hx):
            pts.append(np.c_[np.full(inside.sum(), x), gy[inside], gz[inside]])
        # middle-section core: the box's six faces
        c, h = self.mid_c, self.mid_h
        for ax in range(3):
            o = [k for k in range(3) if k != ax]
            u = np.linspace(-h[o[0]], h[o[0]], max(2, int(2 * h[o[0]] / step) + 1))
            v = np.linspace(-h[o[1]], h[o[1]], max(2, int(2 * h[o[1]] / step) + 1))
            U, Vv = np.meshgrid(u, v, indexing="ij")
            for sgn in (-1, 1):
                p = np.zeros((U.size, 3))
                p[:, ax] = sgn * h[ax]
                p[:, o[0]], p[:, o[1]] = U.ravel(), Vv.ravel()
                pts.append(p + c)
        self._pts = np.vstack(pts)
        # coarse level for tip_gaps: one representative per 3 mm cube, with its group of samples and
        # the group's radius (a signed distance changes by at most 1 mm per mm, so a group can be
        # skipped when its representative is further away than the best value so far + the radius)
        keys = np.floor(self._pts / 3.0).astype(int)
        _, inv = np.unique(keys, axis=0, return_inverse=True)
        inv = inv.ravel()
        reps, groups, rad = [], [], []
        for g in range(inv.max() + 1):
            idx = np.nonzero(inv == g)[0]
            c = self._pts[idx].mean(axis=0)
            r = idx[np.argmin(np.linalg.norm(self._pts[idx] - c, axis=1))]
            reps.append(r)
            groups.append(idx)
            rad.append(np.linalg.norm(self._pts[idx] - self._pts[r], axis=1).max())
        M = max(len(g) for g in groups)
        self.rep = np.array(reps)
        self.groups = np.array([np.r_[g, np.full(M - len(g), r)] for g, r in zip(groups, reps)])
        self.rad = np.array(rad)
        return self._pts


_SHAPES = {}


def distal_shape(l_mid, l_tip, dip):
    key = (round(l_mid, 4), round(l_tip, 4), round(dip, 4))
    if key not in _SHAPES:
        if len(_SHAPES) > 64:
            _SHAPES.clear()
        _SHAPES[key] = DistalShape(*key)
    return _SHAPES[key]


def finger_shape():
    return distal_shape(P.FINGER_L_MID, P.FINGER_L_TIP, P.FINGER_DIP_FIXED)


def thumb_shape(L2):
    La, Lb = thumb_split(L2)
    return distal_shape(La, Lb, THUMB_DIP)


def _distal_frame(D, idx):
    """Origin (joint-2 pin) and axes (x across, y along the distal unit, z toward its back) of a digit's
    distal unit, for the poses idx: (k, 3) and (k, 3, 3) with the axes as rows."""
    y = D["d2"][idx]
    z = -D["p2"][idx]
    return D["j2"][idx], np.stack([np.cross(y, z), y, z], axis=1)


def tip_gaps(T, ti, F, fi, d, detail=False, chunk=64, F2=None, fi2=None):
    """Gap (mm; negative = the real shapes overlap) between the thumb's distal unit (thumb configs ti)
    and a finger's distal unit (finger poses fi), pairwise. With F2/fi2 (tripod): the smaller of the
    gaps to both fingers, in one pass. detail: also where the closest approach is, as (thumb point,
    finger point) in their own distal frames."""
    ti, fi = np.atleast_1d(ti), np.atleast_1d(fi)
    OA, RA = _distal_frame(T, ti)
    OB, RB = _distal_frame(F, fi)
    if F2 is not None:
        ob2, rb2 = _distal_frame(F2, np.atleast_1d(fi2))
        OA, RA, OB, RB = np.r_[OA, OA], np.r_[RA, RA], np.r_[OB, ob2], np.r_[RB, rb2]
        chunk = max(chunk, len(OA))
    A, B = thumb_shape(d["L2"]), finger_shape()
    pts = A.core_points()
    out = np.empty(len(OA))
    where = []
    for s in range(0, len(OA), chunk):
        oa, Ra, ob, Rb = OA[s:s + chunk], RA[s:s + chunk], OB[s:s + chunk], RB[s:s + chunk]
        R = np.einsum("kij,klj->kil", Rb, Ra)                 # thumb frame -> finger frame
        t = np.einsum("kij,kj->ki", Rb, oa - ob)
        if not detail:                                         # coarse-to-fine, exact
            sc = B.sdf(np.einsum("kil,nl->kni", R, pts[A.rep]) + t[:, None, :])
            best = sc.min(axis=1)
            kk, cc = np.nonzero(sc - A.rad[None, :] < best[:, None])
            if len(kk):
                pf = pts[A.groups[cc]]                         # (S, M, 3)
                qf = np.einsum("sil,sml->smi", R[kk], pf) + t[kk][:, None, :]
                np.minimum.at(best, kk, B.sdf(qf).min(axis=1))
            out[s:s + chunk] = best - EDGE_R
            continue
        q = np.einsum("kil,nl->kni", R, pts) + t[:, None, :]
        sd = B.sdf(q)
        j = np.argmin(sd, axis=1)
        out[s:s + chunk] = sd[np.arange(len(j)), j] - EDGE_R
        if detail:
            for k in range(len(j)):
                qk = q[k, j[k]]
                g = np.array([(B.sdf(qk + dv) - B.sdf(qk - dv)) / 2e-3 for dv in np.eye(3) * 1e-3])
                g /= np.linalg.norm(g)
                pa = pts[j[k]] - EDGE_R * (R[k].T @ g)        # thumb surface point toward the finger
                pb = qk - (sd[k, j[k]]) * g                    # finger surface point
                where.append((pa, pb))
    if F2 is not None:
        out = np.minimum(out[:len(ti)], out[len(ti):])
    return (out, where) if detail else out


def _where_on_tip(p, l_mid, l_tip, dip, back=PAD_BACK):
    """Where a surface point (distal frame) lies on a fingertip: ("pad face" / "end corner" / "side
    edge" / "middle section" / "back"), and its distance (mm) from the pad point."""
    a = math.radians(dip)
    zm = -P.PIP_PIN_DORSAL_OFFSET
    dy, dz = p[1] - l_mid, p[2] - zm
    s = dy * math.cos(a) - dz * math.sin(a)                 # along the tip from the crease
    t = dy * math.sin(a) + dz * math.cos(a)                 # toward the tip's back
    pad = np.array([0.0, l_tip - back, -PAD_DEPTH])
    dist = float(np.linalg.norm(np.array([p[0], s, t]) - pad))
    if s < 0:
        kind = "middle section"
    elif t > -PAD_DEPTH + 1.0:
        kind = "end face" if s > l_tip - 1.0 else ("side" if abs(p[0]) > P.FINGER_D_TIP / 2 - 1.0 else "back")
    elif s > l_tip - TIP_END_R:
        kind = "end corner"
    elif abs(p[0]) > P.FINGER_D_TIP / 2 - EDGE_R:
        kind = "pad face, side edge"
    else:
        kind = "pad face"
    return kind, dist


def contact_report(d, r):
    """Close the finger(s) along their path from open, thumb held at its scored pose, until the real
    tip shapes first touch. Returns per grip: first-contact finger pose, how far along the path that
    is from the scored pose (negative = before it), the pad gap there, and where each tip is touched."""
    out = {}
    th = int(round(d["th_i"]))
    step = 0.1
    a, b, _ = path_angles(th, P.FINGER_ROM_MCP[1], P.FINGER_ROM_PIP[1], step)
    La, Lb = thumb_split(d["L2"])
    for g in ("pinch", "tripod"):
        res = r[g]
        if not res.get("found"):
            continue
        T = thumb3d(d, d["phi_opp"], c=np.array([res["c"]]), dd=np.array([res["d"]]))
        names = ("index",) if g == "pinch" else ("index", "middle")
        poses = {"index": (res["a"], res["b"]), "middle": (res.get("am"), res.get("bm"))}
        gaps, fing = {}, {}
        for nm in names:                     # path index -> offset so both fingers keep their pairing
            k0 = int(np.argmin(np.hypot(a - poses[nm][0], b - poses[nm][1])))
            F = finger3d(nm, a, b)
            gaps[nm] = np.roll(tip_gaps(T, np.zeros(len(a), int), F, np.arange(len(a)), d), -k0)
            fing[nm] = (F, k0)
        # offsets relative to the scored pose, valid where every finger stays on its path
        k0s = [fing[nm][1] for nm in names]
        js = np.arange(-min(k0s), len(a) - max(k0s))
        gmin = np.min([np.roll(gaps[nm], k0)[k0 + js] for nm, k0 in zip(names, k0s)], axis=0)
        hit = np.nonzero(gmin <= 0)[0]
        if not len(hit):
            out[g] = dict(contact=False, gap=float(gmin.min()))
            continue
        j = int(js[hit[0]])
        nm = min(names, key=lambda m: np.roll(gaps[m], fing[m][1])[fing[m][1] + j])   # the finger touching
        F, k0 = fing[nm]
        _, where = tip_gaps(T, 0, F, k0 + j, d, detail=True)
        pa, pb = where[0]
        pads = [fing[m][0]["pad"][fing[m][1] + j] for m in names]
        out[g] = dict(contact=True, finger=nm, pose=(float(a[k0 + j]), float(b[k0 + j])), moved=float(j * step),
                      pad_gap=float(np.linalg.norm(T["pad"][0] - np.mean(pads, axis=0))),
                      thumb=_where_on_tip(pa, La, Lb, THUMB_DIP),
                      fingertip=_where_on_tip(pb, P.FINGER_L_MID, P.FINGER_L_TIP, P.FINGER_DIP_FIXED))
    return out


def print_contact_report(d, r):
    for g, c in contact_report(d, r).items():
        if not c["contact"]:
            print(f"  {g:7s} closing the finger(s) further from the scored pose never reaches the thumb "
                  f"(closest {c['gap']:+.1f} mm)")
            continue
        print(f"  {g:7s} first touch of the real tips closing from open: {c['finger']} at {c['pose'][0]:.1f}/"
              f"{c['pose'][1]:.1f} deg ({c['moved']:+.1f} deg of path from the scored pose), pad points then "
              f"{c['pad_gap']:.1f} mm apart; "
              f"thumb touched on its {c['thumb'][0]} ({c['thumb'][1]:.1f} mm from its pad point), {c['finger']} on its "
              f"{c['fingertip'][0]} ({c['fingertip'][1]:.1f} mm from its pad point)")


def tip_term(gap):
    """Score term of the touching pair: no penalty while the real shapes don't overlap."""
    return np.where(gap >= 0, 1.0, gap / TIP_GAP_SCALE)


def thumb_caps_at(t, idx):
    caps = [(p[idx], q[idx], r) for p, q, r in t["caps"]]
    if t["carrier"] is not None:
        caps.append((t["carrier"][0][idx], t["carrier"][1][idx], R_CARRIER))
    return caps                      # [proximal, distal, (carrier)]


# =========================================================================== fixed finger tables
class Hand:
    """Everything about the fingers that does not depend on the thumb (built once)."""

    def __init__(self):
        a, b = angle_grid(0.0, P.FINGER_ROM_MCP[1] - STOP_MARGIN, 0.0, P.FINGER_ROM_PIP[1] - STOP_MARGIN)
        idx = finger3d("index", a, b)
        self.index = subset(idx, cap_box_clear(*idx["caps"][2]) >= 0)       # tip must not be in the palm
        mid = finger3d("middle", a, b)
        self.middle = subset(mid, cap_box_clear(*mid["caps"][2]) >= 0)
        self.index_tree = cKDTree(self.index["pad"])
        # resting "curled" pose: furthest equal-angle curl before the fingertip touches the palm
        self.curl = {}
        for nm in FINGER_SLOT:
            for t in np.arange(90.0, 0.0, -0.5):
                if cap_box_clear(*finger3d(nm, t, t)["caps"][2]) >= 0:
                    self.curl[nm] = float(t)
                    break
        self.curled = {nm: finger3d(nm, t, t) for nm, t in self.curl.items()}
        self.open_index = finger3d("index", 0.0, 0.0)
        self.z_low_curled = min(caps_low_z(self.curled[nm]["caps"]) for nm in ("middle", "ring", "pinky"))
        # tripod: index/middle pose pairs whose pads are level and face the same way
        tree_m = cKDTree(self.middle["pad"][:, 1:])
        lists = tree_m.query_ball_point(self.index["pad"][:, 1:], r=LEVEL_MAX)
        pi = np.repeat(np.arange(len(lists)), [len(x) for x in lists])
        pm = np.concatenate([np.asarray(x, int) for x in lists])
        ni, nm_ = self.index["n"][pi], self.middle["n"][pm]
        pair_ang = np.degrees(np.arccos(np.clip(np.sum(ni * nm_, -1), -1, 1)))
        keep = pair_ang <= PAIR_ANGLE_MAX
        self.tri_i, self.tri_m = pi[keep], pm[keep]
        self.tri_M = (self.index["pad"][self.tri_i] + self.middle["pad"][self.tri_m]) / 2
        nsum = self.index["n"][self.tri_i] + self.middle["n"][self.tri_m]
        self.tri_N = nsum / np.linalg.norm(nsum, axis=-1, keepdims=True)
        self.tri_level = np.linalg.norm(self.index["pad"][self.tri_i, 1:] - self.middle["pad"][self.tri_m, 1:], axis=-1)
        self.tri_tree = cKDTree(self.tri_M)
        # lateral: curled index poses and a distance field to their radial side faces (all in the plane x = side_x)
        a, b = angle_grid(LATERAL_AB[0], LATERAL_AB[1], LATERAL_AB[0], LATERAL_AB[1], step=2.0)
        lat = finger3d("index", a, b)
        self.lat = subset(lat, cap_box_clear(*lat["caps"][2]) >= 0)
        self.side_x = finger_x("index") + RADIAL * W_MID / 2
        h = 0.5
        self.df_y0, self.df_z0, self.df_h = -10.0, -100.0, h
        ys = np.arange(self.df_y0, 160.0 + 1e-9, h)
        zs = np.arange(self.df_z0, 40.0 + 1e-9, h)
        Yg, Zg = np.meshgrid(ys, zs, indexing="ij")
        best = np.full(Yg.shape, np.inf)
        arg = np.full(Yg.shape, -1)
        for k in range(len(self.lat["a"])):
            c2, d2, p2 = self.lat["c2"][k, 1:], self.lat["d2"][k, 1:], self.lat["p2"][k, 1:]
            ry, rz = Yg - c2[0], Zg - c2[1]
            sg = ry * d2[0] + rz * d2[1]
            nu = ry * p2[0] + rz * p2[1]
            dist = np.hypot(sg - np.clip(sg, SIDE_END, P.FINGER_L_MID - SIDE_END), nu - np.clip(nu, -SIDE_BAND, SIDE_BAND))
            upd = dist < best
            best[upd], arg[upd] = dist[upd], k
        self.df, self.df_arg = best, arg
        self.df_n = np.array(Yg.shape)

    def side_distance(self, pts):
        """Distance from points to the nearest usable radial side face of a curled index, and which pose."""
        fy = (pts[:, 1] - self.df_y0) / self.df_h
        fz = (pts[:, 2] - self.df_z0) / self.df_h
        fyc = np.clip(fy, 0, self.df_n[0] - 1.0001)
        fzc = np.clip(fz, 0, self.df_n[1] - 1.0001)
        i, j = fyc.astype(int), fzc.astype(int)
        ty, tz = fyc - i, fzc - j
        F = self.df
        dyz = ((1 - ty) * (1 - tz) * F[i, j] + ty * (1 - tz) * F[i + 1, j] + (1 - ty) * tz * F[i, j + 1]
               + ty * tz * F[i + 1, j + 1]) + self.df_h * np.hypot(fy - fyc, fz - fzc)
        k = self.df_arg[np.rint(fyc).astype(int), np.rint(fzc).astype(int)]
        return np.hypot(pts[:, 0] - self.side_x, dyz), k


HAND = None


def hand():
    global HAND
    if HAND is None:
        HAND = Hand()
    return HAND


# =========================================================================== grip checks
def _min_gap(tcaps, fcaps, skip=()):
    """Smallest surface gap between thumb capsules and finger capsules (pairs in `skip` are the
    contact pair and are not checked). All capsule pairs go through one vectorised call."""
    pairs = [(i, j) for i in range(len(tcaps)) for j in range(len(fcaps)) if (i, j) not in skip]
    p1 = np.stack([tcaps[i][0] for i, _ in pairs])
    q1 = np.stack([tcaps[i][1] for i, _ in pairs])
    p2 = np.stack([fcaps[j][0] for _, j in pairs])
    q2 = np.stack([fcaps[j][1] for _, j in pairs])
    rr = np.array([tcaps[i][2] + fcaps[j][2] for i, j in pairs]).reshape((-1,) + (1,) * (p1.ndim - 2))
    return (seg_seg(p1, q1, p2, q2) - rr).min(axis=0)


def _curled_caps(H, names, n):
    out = []
    for nm in names:
        for p, q, r in H.curled[nm]["caps"]:
            out.append((np.broadcast_to(p, (n, 3)), np.broadcast_to(q, (n, 3)), r))
    return out


def _cap(x, hi=1.0):
    return np.minimum(x, hi)


TOPK = 48


def _best_with_tips(full, gap_fn):
    """Pick the best candidate once the touching pair's real-shape gap is included. full: scores of the
    candidates without it; gap_fn(indices) -> gaps. Candidates are visited best-first in small batches
    and the search stops when no unvisited one can beat the best so far (the tip term only lowers a
    score). Returns (index, score, gap)."""
    if not TIP_CHECK:
        j = int(np.argmax(full))
        return j, float(full[j]), float("nan")
    order = np.argsort(-full)
    best = (int(order[0]), -np.inf, float("nan"))
    for s, e in ((0, 16), (16, len(order))):              # few large batches: numpy overhead dominates
        idx = order[s:e]
        if len(idx) == 0 or full[idx[0]] <= best[1]:
            break
        g = gap_fn(idx)
        sc = np.minimum(full[idx], tip_term(g))
        k = int(np.argmax(sc))
        if sc[k] > best[1]:
            best = (int(idx[k]), float(sc[k]), float(g[k]))
    return best


def check_pinch(H, d, spec, T, keep_all=False):
    dd, ii = H.index_tree.query(T["pad"], k=16, distance_upper_bound=TOL_PINCH + 6.0)
    ok = np.isfinite(dd)
    if not ok.any():
        dmin = float(H.index_tree.query(T["pad"], k=1)[0].min())
        return dict(score=(TOL_PINCH - dmin) / TOL_PINCH, dist=dmin, found=False)
    tj, kk = np.nonzero(ok)
    fi = ii[tj, kk]
    dist = dd[tj, kk]
    ang = np.degrees(np.arccos(np.clip(np.sum(T["n"][tj] * H.index["n"][fi], -1), -1, 1)))
    zc = (T["pad"][tj, 2] + H.index["pad"][fi, 2]) / 2
    terms = [(TOL_PINCH - dist) / TOL_PINCH, (ang - ANGLE_MIN) / (180 - ANGLE_MIN), _cap(T["palm"][tj] / 3)]
    if spec.exposed:
        terms.append(_cap((H.z_low_curled - EXPOSE_MIN - zc) / 10))
    pre = np.minimum.reduce(terms)
    top = np.argsort(-pre)[:TOPK] if not keep_all else np.arange(len(pre))
    tc = thumb_caps_at(T, tj[top])
    fc = [(p[fi[top]], q[fi[top]], r) for p, q, r in H.index["caps"]]
    gap = np.minimum(_min_gap(tc, fc, skip=contact_skip(2)),
                     _min_gap(tc, _curled_caps(H, ("middle", "ring", "pinky"), len(top))))
    full = np.minimum(pre[top], _cap(gap / 3))
    j, score, tgap = _best_with_tips(full, lambda ix: tip_gaps(T, tj[top[ix]], H.index, fi[top[ix]], d))
    k = top[j]
    return dict(score=score, found=True, ti=int(tj[k]), fi=int(fi[k]), dist=float(dist[k]), tip_gap=tgap,
                angle=float(ang[k]), palm=float(T["palm"][tj[k]]), gap=float(gap[j]), zc=float(zc[k]),
                c=float(T["c"][tj[k]]), d=float(T["d"][tj[k]]),
                a=float(H.index["a"][fi[k]]), b=float(H.index["b"][fi[k]]),
                contact=(T["pad"][tj[k]] + H.index["pad"][fi[k]]) / 2)


def check_tripod(H, d, spec, T):
    dd, ii = H.tri_tree.query(T["pad"], k=24, distance_upper_bound=TOL_TRIPOD + 6.0)
    ok = np.isfinite(dd)
    if not ok.any():
        dmin = float(H.tri_tree.query(T["pad"], k=1)[0].min())
        return dict(score=(TOL_TRIPOD - dmin) / TOL_TRIPOD, dist=dmin, found=False)
    tj, kk = np.nonzero(ok)
    pk = ii[tj, kk]
    dist = dd[tj, kk]
    ang = np.degrees(np.arccos(np.clip(np.sum(T["n"][tj] * H.tri_N[pk], -1), -1, 1)))
    zc = (T["pad"][tj, 2] + H.tri_M[pk, 2]) / 2
    terms = [(TOL_TRIPOD - dist) / TOL_TRIPOD, (ang - ANGLE_MIN) / (180 - ANGLE_MIN),
             (LEVEL_MAX - H.tri_level[pk]) / LEVEL_MAX, _cap(T["palm"][tj] / 3)]
    if spec.exposed:
        terms.append(_cap((H.z_low_curled - EXPOSE_MIN - zc) / 10))
    pre = np.minimum.reduce(terms)
    top = np.argsort(-pre)[:TOPK]
    tc = thumb_caps_at(T, tj[top])
    fi, fm = H.tri_i[pk[top]], H.tri_m[pk[top]]
    ic = [(p[fi], q[fi], r) for p, q, r in H.index["caps"]]
    mc = [(p[fm], q[fm], r) for p, q, r in H.middle["caps"]]
    gap = np.minimum.reduce([_min_gap(tc, ic, skip=contact_skip(2)), _min_gap(tc, mc, skip=contact_skip(2)),
                             _min_gap(tc, _curled_caps(H, ("ring", "pinky"), len(top)))])
    full = np.minimum(pre[top], _cap(gap / 3))
    j, score, tgap = _best_with_tips(full, lambda ix: tip_gaps(T, tj[top[ix]], H.index, fi[ix], d,
                                                               F2=H.middle, fi2=fm[ix]))
    k = top[j]
    p = pk[k]
    return dict(score=score, found=True, ti=int(tj[k]), dist=float(dist[k]), angle=float(ang[k]), tip_gap=tgap,
                level=float(H.tri_level[p]), palm=float(T["palm"][tj[k]]), gap=float(gap[j]), zc=float(zc[k]),
                c=float(T["c"][tj[k]]), d=float(T["d"][tj[k]]),
                a=float(H.index["a"][H.tri_i[p]]), b=float(H.index["b"][H.tri_i[p]]),
                am=float(H.middle["a"][H.tri_m[p]]), bm=float(H.middle["b"][H.tri_m[p]]),
                fi=int(H.tri_i[p]), fm=int(H.tri_m[p]), contact=(T["pad"][tj[k]] + H.tri_M[p]) / 2)


def check_lateral(H, d, spec, T):
    if len(H.lat["a"]) == 0:              # closing path never reaches the curled range
        return dict(score=-1.0, dist=99.0, found=False)
    dist, kpose = H.side_distance(T["pad"])
    ang = np.degrees(np.arccos(np.clip(RADIAL * T["n"][:, 0], -1, 1)))   # thumb pad normal vs the side face's normal
    pre = np.minimum.reduce([(TOL_LATERAL - dist) / TOL_LATERAL, (ang - ANGLE_MIN) / (180 - ANGLE_MIN),
                             _cap(T["palm"] / 3)])
    top = np.argsort(-pre)[:TOPK]
    kp = kpose[top]
    tc = thumb_caps_at(T, top)
    lc = [(p[kp], q[kp], r) for p, q, r in H.lat["caps"]]
    gap = np.minimum(_min_gap(tc, lc, skip=contact_skip(1)),
                     _min_gap(tc, _curled_caps(H, ("middle", "ring", "pinky"), len(top))))
    full = np.minimum(pre[top], _cap(gap / 3))
    j, score, tgap = _best_with_tips(full, lambda ix: tip_gaps(T, top[ix], H.lat, kp[ix], d))
    t = int(top[j])
    return dict(score=score, found=True, ti=t, dist=float(dist[t]), angle=float(ang[t]), tip_gap=tgap,
                palm=float(T["palm"][t]), gap=float(gap[j]), c=float(T["c"][t]), d=float(T["d"][t]),
                a=float(H.lat["a"][kp[j]]), b=float(H.lat["b"][kp[j]]), fi=int(kp[j]), contact=T["pad"][t])


def check_open(H, d, spec, phi, lateral):
    T = thumb3d(d, phi, c=np.array([0.0]), dd=np.array([0.0]))
    tc = thumb_caps_at(T, np.array([0]))
    fc = [(p[None], q[None], r) for p, q, r in H.open_index["caps"]]
    clr = float(_min_gap(tc, fc)[0])
    zlow = caps_low_z(tc)
    terms = [_cap((clr - CLEAR_OPEN) / CLEAR_OPEN), _cap(float(T["palm"][0]) / 3)]
    if spec.flat and lateral:
        terms.append(_cap((zlow - (PALM_FACE_Z - FLAT_MAX)) / 10))
    tip = T["tip"][0]
    return dict(score=float(min(terms)), clear_index=clr, palm=float(T["palm"][0]), zlow=zlow, tip=tip,
                below_palm=PALM_FACE_Z - zlow)


# =========================================================================== closing paths (path-consistent model)
# An underactuated digit (one tendon, two joints) closes along ONE path in joint space, set by its
# tendon moment arms and return springs. Model: both joints move together with
#     joint-2 rate / joint-1 rate = tan(theta)
# until one joint reaches its stop, then the other closes alone. theta = 0: MCP closes fully first;
# theta = 90: PIP (or thumb IP) first; theta = 45: both at the same rate. Every grip must then
# happen at a point ON that path (finger: same path for pinch, tripod and the curled key-grip pose).
PATH_STEP = 1.0


def path_angles(theta, hi1, hi2, step=PATH_STEP):
    """Joint angles (q1, q2) every `step` deg along the closing path, and the distance s along it."""
    th = min(max(float(theta), 0.0), 90.0)
    if th < 1e-6:
        corner = np.array([hi1, 0.0])
    elif th > 90 - 1e-6:
        corner = np.array([0.0, hi2])
    else:
        r = math.tan(math.radians(th))
        corner = np.array([hi1, r * hi1]) if r * hi1 <= hi2 else np.array([hi2 / r, hi2])
    end = np.array([hi1, hi2])
    l1, l2 = float(np.linalg.norm(corner)), float(np.linalg.norm(end - corner))
    s1 = np.arange(0.0, l1, step)
    p1 = (s1[:, None] / l1) * corner if l1 > 1e-9 else np.zeros((0, 2))
    if l2 > 1e-9:
        s2 = np.append(np.arange(0.0, l2, step), l2)
        p2 = corner + (s2[:, None] / l2) * (end - corner)
    else:
        s2, p2 = np.array([0.0]), corner[None]
    q = np.vstack([p1, p2])
    return q[:, 0], q[:, 1], np.concatenate([s1, l1 + s2])


class PathHand:
    """The finger tables restricted to one closing path (theta_i), in the same shape the grip
    checks expect from Hand."""

    def __init__(self, H, theta, step):
        self.__dict__.update({k: v for k, v in H.__dict__.items() if not k.startswith("_")})
        self.theta = theta
        a, b, s = path_angles(theta, P.FINGER_ROM_MCP[1], P.FINGER_ROM_PIP[1], step)
        self.path_ab = (a, b)
        self.path = {}
        curl = {}
        for nm in FINGER_SLOT:
            f = finger3d(nm, a, b)
            reach = np.cumprod(cap_box_clear(*f["caps"][2]) >= 0).astype(bool)   # until the tip meets the palm
            self.path[nm] = (f, reach)
            k = int(np.nonzero(reach)[0][-1])
            curl[nm] = (float(a[k]), float(b[k]))
        self.curl_ab = curl
        self.curled = {nm: finger3d(nm, *curl[nm]) for nm in FINGER_SLOT}
        self.z_low_curled = min(caps_low_z(self.curled[nm]["caps"]) for nm in ("middle", "ring", "pinky"))
        s_end = s[self.path["index"][1]][-1]
        use_i = self.path["index"][1] & (s <= s_end - STOP_MARGIN)
        s_end_m = s[self.path["middle"][1]][-1]
        use_m = self.path["middle"][1] & (s <= s_end_m - STOP_MARGIN)
        self.index = subset(self.path["index"][0], use_i)
        self.middle = subset(self.path["middle"][0], use_m)
        self.index_tree = cKDTree(self.index["pad"])
        # tripod pairs along the path
        dyz = np.linalg.norm(self.index["pad"][:, None, 1:] - self.middle["pad"][None, :, 1:], axis=-1)
        cosn = np.einsum("ik,jk->ij", self.index["n"], self.middle["n"])
        pi, pm = np.nonzero((dyz <= LEVEL_MAX) & (cosn >= math.cos(math.radians(PAIR_ANGLE_MAX))))
        self.tri_i, self.tri_m = pi, pm
        self.tri_M = (self.index["pad"][pi] + self.middle["pad"][pm]) / 2
        nsum = self.index["n"][pi] + self.middle["n"][pm]
        self.tri_N = nsum / np.linalg.norm(nsum, axis=-1, keepdims=True) if len(pi) else np.zeros((0, 3))
        self.tri_level = dyz[pi, pm]
        self.tri_tree = cKDTree(self.tri_M) if len(pi) else None
        # key grip: points of the path with both index joints in the curled range
        f, reach = self.path["index"]
        in_box = reach & (a >= LATERAL_AB[0]) & (b >= LATERAL_AB[0]) & (a <= LATERAL_AB[1]) & (b <= LATERAL_AB[1])
        self.lat = subset(f, in_box)

    def side_distance(self, pts):
        """Exact distance from points to the usable radial side faces of the key-grip poses on the path."""
        if len(self.lat["a"]) == 0:
            return np.full(len(pts), 99.0), np.zeros(len(pts), int)
        rel = pts[:, None, :] - self.lat["c2"][None]
        sg = np.sum(rel * self.lat["d2"][None], -1)
        nu = np.sum(rel * self.lat["p2"][None], -1)
        dyz = np.hypot(sg - np.clip(sg, SIDE_END, P.FINGER_L_MID - SIDE_END), nu - np.clip(nu, -SIDE_BAND, SIDE_BAND))
        dist = np.hypot(pts[:, None, 0] - self.side_x, dyz)
        k = np.argmin(dist, axis=1)
        return dist[np.arange(len(pts)), k], k


_PATH_CACHE = {}


def path_hand(theta, step=PATH_STEP):
    key = (int(round(theta)), step)
    if key not in _PATH_CACHE:
        _PATH_CACHE[key] = PathHand(hand(), key[0], step)
    return _PATH_CACHE[key]


def thumb_path(d, phi, step=PATH_STEP):
    """Thumb poses along its closing path (theta_t), stopping STOP_MARGIN short of the closed end."""
    c, dd, s = path_angles(d["th_t"], d["c_max"], d["d_max"], step)
    use = s <= s[-1] - STOP_MARGIN
    return thumb3d(d, phi, c=c[use], dd=dd[use])


def check_tripod_path(H, d, spec, T):
    if H.tri_tree is None:
        return dict(score=-1.0, dist=99.0, found=False)
    return check_tripod(H, d, spec, T)


def full_design(x, free, fixed=None):
    d = dict(DEFAULTS)
    d.update(fixed or {})
    d.update(zip(free, x))
    return d


def evaluate(d, spec, detail=False, step=PATH_STEP):
    if spec.path:
        H = path_hand(d["th_i"], step)
        To, Tl = thumb_path(d, d["phi_opp"], step), thumb_path(d, d["phi_lat"], step)
        r = dict(pinch=check_pinch(H, d, spec, To), tripod=check_tripod_path(H, d, spec, To),
                 lateral=check_lateral(H, d, spec, Tl),
                 open_lat=check_open(H, d, spec, d["phi_lat"], True), open_opp=check_open(H, d, spec, d["phi_opp"], False))
        s = min(v["score"] for v in r.values())
        if detail:
            r["score"], r["To"], r["Tl"], r["H"] = s, To, Tl, H
            return r
        return s
    H = hand()
    To = thumb3d(d, d["phi_opp"])
    Tl = thumb3d(d, d["phi_lat"])
    r = dict(pinch=check_pinch(H, d, spec, To), tripod=check_tripod(H, d, spec, To),
             lateral=check_lateral(H, d, spec, Tl),
             open_lat=check_open(H, d, spec, d["phi_lat"], True), open_opp=check_open(H, d, spec, d["phi_opp"], False))
    s = min(v["score"] for v in r.values())
    if detail:
        r["score"] = s
        r["To"], r["Tl"] = To, Tl
        return r
    return s


class Objective:
    """Picklable objective for scipy's differential evolution (minimises -score)."""

    def __init__(self, free, spec, fixed=None):
        self.free, self.spec, self.fixed = free, spec, fixed or {}

    def __call__(self, x):
        return -evaluate(full_design(x, self.free, self.fixed), self.spec)


def robust_score(d, spec, free):
    """Worst score when any one free value is moved by its ROBUST_STEP either way (plus the design itself)."""
    s = evaluate(d, spec)
    for k in free:
        for sgn in (-1, 1):
            dd = dict(d)
            dd[k] = d[k] + sgn * ROBUST_STEP[k]
            s = min(s, evaluate(dd, spec))
    return s


# =========================================================================== refinement (reported numbers)
def refine(d, spec, r):
    """Re-check the best grid contact on a 0.5 deg local grid (all four joints) and report the
    best margin found. Collisions are included. Path model: re-run on 0.25 deg path steps."""
    if spec.path:
        rf = evaluate(d, spec, detail=True, step=0.25)
        return rf if rf["score"] >= r["score"] else r
    H = hand()
    out = {}
    fine = np.arange(-2.5, 2.51, 0.5)
    for g in ("pinch", "tripod", "lateral"):
        res = r[g]
        if not res.get("found"):
            out[g] = res
            continue
        phi = d["phi_lat"] if g == "lateral" else d["phi_opp"]
        c0, d0 = res["c"], res["d"]
        cc, dd_ = np.meshgrid(np.clip(c0 + fine, 0, d["c_max"] - STOP_MARGIN),
                              np.clip(d0 + fine, 0, d["d_max"] - STOP_MARGIN), indexing="ij")
        T = thumb3d(d, phi, c=cc.ravel(), dd=dd_.ravel())
        if g == "lateral":
            best = check_lateral(H, d, spec, T)
        else:
            a0, b0 = res["a"], res["b"]
            aa, bb = np.meshgrid(np.clip(a0 + fine, 0, 90 - STOP_MARGIN), np.clip(b0 + fine, 0, 90 - STOP_MARGIN),
                                 indexing="ij")
            if g == "pinch":
                F = finger3d("index", aa.ravel(), bb.ravel())
                okm = cap_box_clear(*F["caps"][2]) >= 0
                F = subset(F, okm)
                Hl = _LocalIndex(H, F)
                best = check_pinch(Hl, d, spec, T, keep_all=False)
            else:
                best = check_tripod(H, d, spec, T)     # tripod: thumb refined, finger pairs stay on the grid
        out[g] = best if best["score"] >= res["score"] else res
    for g in ("open_lat", "open_opp"):
        out[g] = r[g]
    out["score"] = min(out[g]["score"] for g in ("pinch", "tripod", "lateral", "open_lat", "open_opp"))
    out["To"], out["Tl"] = r["To"], r["Tl"]
    return out


class _LocalIndex:
    """Stand-in for Hand with a local fine index table (for refine)."""

    def __init__(self, H, F):
        self.__dict__.update(H.__dict__)
        self.index = F
        self.index_tree = cKDTree(F["pad"])


# =========================================================================== search
def search(key, seed=7, workers=8, maxiter=300, start=None, log=print, window=None, polish_iter=2000):
    """Global search (differential evolution) for one scenario, then a Nelder-Mead polish.
    `start`: best design known so far (dict); it joins the first population, so a scenario that
    contains an earlier one can never end up worse than it. `window`: optional narrower search
    box {value: (lo, hi)} for the differential evolution; the polish then uses the scenario's own
    limits, so the result can still leave the window."""
    label, free, spec, bnd, fixed = scen(key)
    bounds = [bnd[k] for k in free]
    de_bounds = [window.get(k, bnd[k]) if window else bnd[k] for k in free]
    obj = Objective(free, spec, fixed)
    x0 = None
    if start:
        base = full_design([], [], fixed)
        base.update(start)
        x0 = np.clip([base[k] for k in free], [b[0] for b in de_bounds], [b[1] for b in de_bounds])
    t0 = time.time()
    res = differential_evolution(obj, de_bounds, seed=seed, popsize=15, maxiter=maxiter, tol=1e-8,
                                 mutation=(0.5, 1.0), recombination=0.7, init="sobol", polish=False,
                                 workers=workers, updating="deferred", x0=x0)
    x = res.x
    nm = minimize(obj, x, method="Nelder-Mead", bounds=bounds,
                  options=dict(maxiter=polish_iter, xatol=0.02, fatol=1e-5))
    if nm.fun < res.fun:
        x = nm.x
    d = {k: round(float(v), 2) for k, v in zip(free, x)}
    log(f"[{key}] score {-obj(list(d.values())):+.3f}  ({res.nfev} evaluations, {time.time() - t0:.0f} s)  {d}")
    return d


# The three PF designs known to pass with the first 04a stick model (04a "Risks"). Only some values
# of b and c were recorded; their other values are searched over the whole PF range.
PF_STARTS = {
    "a": dict(STORED_STICK["robust"]),                 # the stored / params design
    "b": dict(L0=9.5, beta=22.9, c0=-45.2, pz=-5.6),                               # +0.037
    "c": dict(L0=12.5, beta=38.6, c0=-28.0, px=-40.9, py=53.4, pz=-4.0),         # +0.049
}
# Search box round each known value of a start (mm / deg); unknown values use the full PF range.
PF_WINDOW = dict(px=3.0, py=4.0, pz=3.0, alpha=6.0, elev=6.0, beta=6.0, psi=10.0, L0=3.0, c0=8.0,
                 phi_lat=20.0, phi_opp=8.0, L1=3.0, L2=3.0, th_i=15.0, th_t=45.0)


def pf_starts(which="tips"):
    """Start designs for pf_multistart. "stick": the three stick-model designs (a, b, c). "tips" (the
    tip-shape re-search): the params design (a3 centred, "p"), the nine finger_v1 results except a3
    raw, and a, b, c."""
    if which == "stick":
        return dict(PF_STARTS)
    out = {"p": dict(A3_CENTRED)}
    out.update({k: dict(v) for k, v in PF_FOUND_V1.items() if k != "a3"})
    out.update(PF_STARTS)
    return out


def pf_multistart(seeds=(1, 2), maxiter=200, workers=8, log=print, starts="tips", key="PF", polish_iter=2000,
                  n_centre=None, only=None):
    """Re-search scenario PF (or `key`) from each start design with a few random seeds: differential
    evolution inside a box round the start's known values, then a polish over the full range. Then
    centre the best n_centre results (all if None) and keep the best centred one."""
    label, free, spec, bnd, fixed = scen(key)
    found = {}
    for name, start in pf_starts(starts).items():
        if only and name not in only:
            continue
        window = {k: (max(bnd[k][0], v - PF_WINDOW[k]), min(bnd[k][1], v + PF_WINDOW[k]))
                  for k, v in start.items() if k in free}
        x0 = {**PF_STARTS["a"], **start}             # a partial start borrows a's other values for its seed member
        for seed in seeds:
            log(f"--- {key} from start {name}, seed {seed} (window on {', '.join(window)})")
            found[f"{name}{seed}"] = search(key, seed=seed, workers=workers, maxiter=maxiter, start=x0, log=log,
                                            window=window, polish_iter=polish_iter)
    scores = {k: evaluate(full_design([d[f] for f in free], free, fixed), spec) for k, d in found.items()}
    ranked = sorted(scores, key=lambda k: -scores[k])
    for k in ranked:
        log(f"  {k}: {scores[k]:+.3f}  {found[k]}")
    log(f"{key}_FOUND = " + repr(found))
    best, centred = pick_centred({k: found[k] for k in ranked[:n_centre]}, log=log, key=key)
    log("CENTRED = " + repr(centred))
    return found, best, centred


def pick_centred(found, cycles=10, log=print, key="PF"):
    """Centre every design in `found` ({name: design}) and keep the centred one with the best score
    (then the best worst-case score). Centring can swap between two nearby states instead of settling,
    so the centred score, not the raw one, decides."""
    label, free, spec, bnd, fixed = scen(key)
    best = None
    for name, d0 in found.items():
        c = centre_design(d0, key, cycles=cycles, log=lambda s: None)
        d = full_design([c[k] for k in free], free, fixed)
        s, rob = evaluate(d, spec), robust_score(d, spec, free)
        log(f"  {name} centred: score {s:+.3f}, worst case {rob:+.3f}  {c}")
        if best is None or (s, rob) > best[1:3]:
            best = (name, s, rob, c)
    log(f"  chosen: {best[0]} centred (score {best[1]:+.3f}, worst case {best[2]:+.3f})")
    return best[0], best[3]


SEARCH_SEEDS = {"A80": "A", "A+L": "A+", "A+80": "A+", "C": "B", "D": "C", "E": "D", "P": "E", "P90": "P",
                "PF": "P", "PF90": "PF", "PF70": "PF", "PnoF1": "PF", "R": "PF"}


def run_searches(log=print, workers=8):
    out = {}
    for key in SCENARIOS:
        out[key] = search(key, log=log, workers=workers, start=out.get(SEARCH_SEEDS.get(key)))
    out["robust"] = centre_design(out[RECOMMENDED], RECOMMENDED, log=log)
    log("STORED = " + repr(out))
    return out


def centre_design(d0, key, cycles=4, log=print):
    """Robust choice: move each free value to the middle of its own pass range (the others held),
    cycling through the values until nothing moves by more than a quarter of its tolerance step.
    Ranges are clipped to the allowed search region, so the pivot stays in the palm."""
    label, free, spec, bnd, fixed = scen(key)
    d = full_design([d0[k] for k in free], free, fixed)
    t0 = time.time()
    for cyc in range(cycles):
        moved = 0.0
        for k in free:
            (lo, _), (hi, _) = pass_interval(d, spec, k)
            lo, hi = max(lo, bnd[k][0]), min(hi, bnd[k][1])
            new = round((lo + hi) / 2, 2)
            moved = max(moved, abs(new - d[k]) / ROBUST_STEP[k])
            d[k] = new
        log(f"[{key} centring] cycle {cyc + 1}: largest move {moved:.2f} tolerance steps; score "
            f"{evaluate(d, spec):+.3f}, worst-case score {robust_score(d, spec, free):+.3f}")
        if moved < 0.25:
            break
    log(f"[{key} centred] {time.time() - t0:.0f} s  {d}")
    return {k: d[k] for k in free}


# =========================================================================== sensitivity
SWEEP_STEP = dict(px=1.0, py=1.0, pz=1.0, alpha=2.0, elev=2.0, beta=2.0, psi=2.0, L0=1.0, c0=2.0,
                  phi_lat=2.0, phi_opp=2.0, L1=1.0, L2=1.0, th_i=2.0, th_t=2.0)
SWEEP_LIMIT = dict(px=_xr(0.0, 75.0), py=(-10.0, 95.0), pz=(-50.0, 13.0), alpha=(-120.0, 200.0),
                   elev=(-90.0, 90.0), beta=(0.0, 160.0), psi=(-300.0, 300.0), L0=(0.0, 45.0), c0=(-90.0, 120.0),
                   phi_lat=(-400.0, 400.0), phi_opp=(-400.0, 400.0), L1=(10.0, 50.0), L2=(10.0, 50.0),
                   th_i=(0.0, 90.0), th_t=(0.0, 90.0))


def pass_interval(d, spec, k):
    """Range of one value (others fixed) over which the design still passes (score >= 0).
    Steps out from the chosen value, then bisects the edge to 1/32 of a step."""
    ends = []
    for sgn in (-1, 1):
        lim = SWEEP_LIMIT[k][0 if sgn < 0 else 1]
        v, fail = d[k], None
        while True:
            v2 = v + sgn * SWEEP_STEP[k]
            if (v2 - lim) * sgn > 0:
                break
            dd = dict(d)
            dd[k] = v2
            if evaluate(dd, spec) < 0:
                fail = v2
                break
            v = v2
        if fail is None:
            ends.append((v, True))            # still passing at the sweep limit
            continue
        lo, hi = v, fail
        for _ in range(5):
            mid = (lo + hi) / 2
            dd = dict(d)
            dd[k] = mid
            if evaluate(dd, spec) >= 0:
                lo = mid
            else:
                hi = mid
        ends.append((lo, False))
    return ends[0], ends[1]


def _map_row(args):
    d, spec, kx, ky, xs, yv = args
    row = []
    for xv in xs:
        dd = dict(d)
        dd[kx], dd[ky] = xv, yv
        r = evaluate(dd, spec, detail=True)
        row.append([r["score"], r["pinch"]["score"], r["tripod"]["score"], r["lateral"]["score"],
                    min(r["open_lat"]["score"], r["open_opp"]["score"])])
    return row


def margin_map(d, spec, kx, ky, xs, ys, workers=8):
    """Score (and each grip's own score) over a 2-D slice of the pivot position, others fixed."""
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(d, spec, kx, ky, xs, yv) for yv in ys]
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            rows = list(ex.map(_map_row, jobs))
    else:
        rows = [_map_row(j) for j in jobs]
    return np.array(rows)          # (ny, nx, 5)


# =========================================================================== joint-space regions
def _region_from_pairs(H, d, spec, T, tj, fi, which):
    """Full margin (with collisions) for candidate (thumb config, finger pose) pairs."""
    if which == "pinch":
        dist = np.linalg.norm(T["pad"][tj] - H.index["pad"][fi], axis=-1)
        ang = np.degrees(np.arccos(np.clip(np.sum(T["n"][tj] * H.index["n"][fi], -1), -1, 1)))
        zc = (T["pad"][tj, 2] + H.index["pad"][fi, 2]) / 2
        terms = [(TOL_PINCH - dist) / TOL_PINCH, (ang - ANGLE_MIN) / (180 - ANGLE_MIN), _cap(T["palm"][tj] / 3)]
        if spec.exposed:
            terms.append(_cap((H.z_low_curled - EXPOSE_MIN - zc) / 10))
        pre = np.minimum.reduce(terms)
        keep = pre >= 0
        out = np.full(len(tj), -1.0)
        if keep.any():
            k = np.nonzero(keep)[0]
            tc = thumb_caps_at(T, tj[k])
            fc = [(p[fi[k]], q[fi[k]], r) for p, q, r in H.index["caps"]]
            gap = np.minimum(_min_gap(tc, fc, skip=contact_skip(2)),
                             _min_gap(tc, _curled_caps(H, ("middle", "ring", "pinky"), len(k))))
            out[k] = np.minimum(pre[k], _cap(gap / 3))
            if TIP_CHECK:
                out[k] = np.minimum(out[k], tip_term(tip_gaps(T, tj[k], H.index, fi[k], d)))
        return out
    raise ValueError(which)


def joint_regions(d, spec, along_path=False, step=0.5):
    """For the chosen design: best margin for every finger pose (a, b) and every thumb pose (c, d),
    per grip, over the free-joint grids; or, with along_path, only over the poses on the two closing
    paths (step deg apart). Returns per-pose margins plus the pose angles."""
    if along_path:
        H = path_hand(d["th_i"], step)
        To, Tl = thumb_path(d, d["phi_opp"], step), thumb_path(d, d["phi_lat"], step)
    else:
        H = hand()
        To, Tl = thumb3d(d, d["phi_opp"]), thumb3d(d, d["phi_lat"])
    nt = len(To["c"])
    out = {}
    # ---- pinch: every thumb config x every index pose
    nf = len(H.index["a"])
    tj, fi = np.meshgrid(np.arange(nt), np.arange(nf), indexing="ij")
    tj, fi = tj.ravel(), fi.ravel()
    near = np.linalg.norm(To["pad"][tj] - H.index["pad"][fi], axis=-1) <= TOL_PINCH
    tj, fi = tj[near], fi[near]
    m = _region_from_pairs(H, d, spec, To, tj, fi, "pinch")
    out["pinch_f"] = _reduce(m, fi, nf)
    out["pinch_t"] = _reduce(m, tj, nt)
    # ---- tripod: thumb configs x level index/middle pairs within the tolerance
    lists = H.tri_tree.query_ball_point(To["pad"], r=TOL_TRIPOD) if H.tri_tree is not None else [[]] * nt
    tj = np.repeat(np.arange(nt), [len(x) for x in lists])
    pk = np.concatenate([np.asarray(x, int) for x in lists]) if len(tj) else np.zeros(0, int)
    mt = np.full(len(tj), -1.0)
    if len(tj):
        dist = np.linalg.norm(To["pad"][tj] - H.tri_M[pk], axis=-1)
        ang = np.degrees(np.arccos(np.clip(np.sum(To["n"][tj] * H.tri_N[pk], -1), -1, 1)))
        zc = (To["pad"][tj, 2] + H.tri_M[pk, 2]) / 2
        terms = [(TOL_TRIPOD - dist) / TOL_TRIPOD, (ang - ANGLE_MIN) / (180 - ANGLE_MIN),
                 (LEVEL_MAX - H.tri_level[pk]) / LEVEL_MAX, _cap(To["palm"][tj] / 3)]
        if spec.exposed:
            terms.append(_cap((H.z_low_curled - EXPOSE_MIN - zc) / 10))
        pre = np.minimum.reduce(terms)
        k = np.nonzero(pre >= 0)[0]
        if len(k):
            tc = thumb_caps_at(To, tj[k])
            fi_, fm_ = H.tri_i[pk[k]], H.tri_m[pk[k]]
            ic = [(p[fi_], q[fi_], r) for p, q, r in H.index["caps"]]
            mc = [(p[fm_], q[fm_], r) for p, q, r in H.middle["caps"]]
            gap = np.minimum.reduce([_min_gap(tc, ic, skip=contact_skip(2)), _min_gap(tc, mc, skip=contact_skip(2)),
                                     _min_gap(tc, _curled_caps(H, ("ring", "pinky"), len(k)))])
            mt[k] = np.minimum(pre[k], _cap(gap / 3))
            if TIP_CHECK:
                mt[k] = np.minimum(mt[k], tip_term(tip_gaps(To, tj[k], H.index, fi_, d, F2=H.middle, fi2=fm_)))
    out["tripod_f"] = _reduce(mt, H.tri_i[pk] if len(tj) else pk, nf)
    out["tripod_m"] = _reduce(mt, H.tri_m[pk] if len(tj) else pk, len(H.middle["a"]))
    out["tripod_t"] = _reduce(mt, tj, nt)
    # ---- lateral: every thumb config x every curled index pose (exact face distance)
    nl = len(H.lat["a"])
    tj, kl = np.meshgrid(np.arange(nt), np.arange(nl), indexing="ij")
    tj, kl = tj.ravel(), kl.ravel()
    pad = Tl["pad"][tj]
    c2, d2, p2 = H.lat["c2"][kl], H.lat["d2"][kl], H.lat["p2"][kl]
    rel = pad - c2
    sg, nu = np.sum(rel * d2, -1), np.sum(rel * p2, -1)
    dyz = np.hypot(sg - np.clip(sg, SIDE_END, P.FINGER_L_MID - SIDE_END), nu - np.clip(nu, -SIDE_BAND, SIDE_BAND))
    dist = np.hypot(pad[:, 0] - H.side_x, dyz)
    ang = np.degrees(np.arccos(np.clip(RADIAL * Tl["n"][tj, 0], -1, 1)))   # pad normal vs the side face's normal
    pre = np.minimum.reduce([(TOL_LATERAL - dist) / TOL_LATERAL, (ang - ANGLE_MIN) / (180 - ANGLE_MIN),
                             _cap(Tl["palm"][tj] / 3)])
    ml = np.full(len(tj), -1.0)
    k = np.nonzero(pre >= 0)[0]
    if len(k):
        tc = thumb_caps_at(Tl, tj[k])
        lc = [(p[kl[k]], q[kl[k]], r) for p, q, r in H.lat["caps"]]
        gap = np.minimum(_min_gap(tc, lc, skip=contact_skip(1)),
                         _min_gap(tc, _curled_caps(H, ("middle", "ring", "pinky"), len(k))))
        ml[k] = np.minimum(pre[k], _cap(gap / 3))
        if TIP_CHECK:
            ml[k] = np.minimum(ml[k], tip_term(tip_gaps(Tl, tj[k], H.lat, kl[k], d)))
    out["lateral_f"] = _reduce(ml, kl, nl)
    out["lateral_t"] = _reduce(ml, tj, nt)
    out["index_ab"] = (H.index["a"], H.index["b"])
    out["middle_ab"] = (H.middle["a"], H.middle["b"])
    out["lat_ab"] = (H.lat["a"], H.lat["b"])
    out["thumb_cd"] = (To["c"], To["d"])
    return out


def _reduce(m, idx, n):
    out = np.full(n, -1.0)
    if len(m):
        np.maximum.at(out, idx, m)
    return out


def _lookup(ab, vals, a, b, step):
    """Margin at (a, b) from scattered grid values (nearest grid node); -1 if not on the grid."""
    key = {(round(x / step), round(y / step)): v for x, y, v in zip(ab[0], ab[1], vals)}
    return np.array([key.get((round(x / step), round(y / step)), -1.0) for x, y in zip(a, b)])


def paths(kind, hi1, hi2, n=181):
    """Candidate free-closing paths in joint space, from open (0, 0) to both stops.
    'first1': joint 1 closes to its stop, then joint 2; 'first2': the reverse;
    ('ratio', r): both together with joint2 = r * joint1 until one stop, then the other."""
    t = np.linspace(0.0, 1.0, n)
    if isinstance(kind, tuple) and kind[0] == "theta":
        a, b, _ = path_angles(kind[1], hi1, hi2, 0.5)
        return a, b
    if kind == "first1":
        a = np.concatenate([t * hi1, np.full(n, hi1)])
        b = np.concatenate([np.zeros(n), t * hi2])
    elif kind == "first2":
        a = np.concatenate([np.zeros(n), t * hi1])
        b = np.concatenate([t * hi2, np.full(n, hi2)])
    else:
        r = kind[1]
        s = np.linspace(0.0, max(hi1, hi2 / max(r, 1e-6)) * 1.0, 3 * n)
        a = np.minimum(s, hi1)
        b = np.minimum(r * s, hi2)
        # after joint 1 stops, joint 2 continues; after joint 2 stops, joint 1 continues
        a = np.concatenate([a, np.full(n, hi1)])
        b = np.concatenate([b, np.linspace(b[-1], hi2, n)])
    return a, b


def path_hits(region_ab, vals, step, kind, hi1, hi2):
    a, b = paths(kind, hi1, hi2)
    snap_a, snap_b = np.round(a / step) * step, np.round(b / step) * step
    v = _lookup(region_ab, vals, snap_a, snap_b, step)
    ok = v >= 0
    if not ok.any():
        return None
    return float(a[ok][0]), float(b[ok][0]), float(v.max())


# =========================================================================== what-if (finger parameters)
class patched_params:
    """Temporarily change values in params (for what-if checks); rebuilds the finger tables."""

    def __init__(self, **kw):
        self.kw, self.old = kw, {}

    def __enter__(self):
        global HAND
        for k, v in self.kw.items():
            self.old[k] = getattr(P, k)
            setattr(P, k, v)
        _derive()
        HAND = None
        _PATH_CACHE.clear()
        return self

    def __exit__(self, *exc):
        global HAND
        for k, v in self.old.items():
            setattr(P, k, v)
        _derive()
        HAND = None
        _PATH_CACHE.clear()


def _derive():
    global PALM_FACE_Z, BOX_LO, BOX_HI, FINGER_LEN
    PALM_FACE_Z = -P.PALM_THICKNESS / 2
    BOX_LO = np.array([-P.PALM_WIDTH / 2, 0.0, -P.PALM_THICKNESS / 2])
    BOX_HI = np.array([P.PALM_WIDTH / 2, P.MCP_Y, P.PALM_THICKNESS / 2])
    FINGER_LEN = P.FINGER_L_PROX + P.FINGER_L_MID + P.FINGER_L_TIP
    _link_geometry()


WHAT_IFS = [
    ("Fixed DIP curl 10 deg (instead of 20)", dict(FINGER_DIP_FIXED=10.0)),
    ("Fixed DIP curl 30 deg", dict(FINGER_DIP_FIXED=30.0)),
    ("Fingers 10 % shorter", dict(FINGER_L_PROX=P.FINGER_L_PROX * 0.9, FINGER_L_MID=P.FINGER_L_MID * 0.9,
                                  FINGER_L_TIP=P.FINGER_L_TIP * 0.9)),
    ("Fingers 10 % longer", dict(FINGER_L_PROX=P.FINGER_L_PROX * 1.1, FINGER_L_MID=P.FINGER_L_MID * 1.1,
                                 FINGER_L_TIP=P.FINGER_L_TIP * 1.1)),
    ("Knuckle line 5 mm nearer the wrist (MCP_Y - 5)", dict(MCP_Y=P.MCP_Y - 5.0)),
    ("Knuckle line 5 mm further out (MCP_Y + 5)", dict(MCP_Y=P.MCP_Y + 5.0)),
    ("Palm 4 mm thicker", dict(PALM_THICKNESS=P.PALM_THICKNESS + 4.0)),
    ("Palm 4 mm thinner", dict(PALM_THICKNESS=P.PALM_THICKNESS - 4.0)),
]


def swing_sweep(d, n=91):
    """The user turns the open thumb by hand from one click-stop to the other (hand open, firmware rule).
    For both ways round, find the smallest gap to the palm and to the open index and middle fingers."""
    H = hand()
    fingers = [finger3d(nm, 0.0, 0.0) for nm in ("index", "middle")]
    fcaps = [(p[None], q[None], r) for f in fingers for p, q, r in f["caps"]]
    a0 = d["phi_lat"]
    ccw = (d["phi_opp"] - a0) % 360.0
    out = {}
    for name, length in (("way 1", ccw), ("way 2", ccw - 360.0)):
        phis = a0 + np.linspace(0.0, length, n)
        T = [thumb3d(d, ph, c=np.array([0.0]), dd=np.array([0.0])) for ph in phis]
        palm = np.array([t["palm"][0] for t in T])
        fgap = np.array([float(_min_gap(thumb_caps_at(t, np.array([0])), fcaps)[0]) for t in T])
        out[name] = dict(turn=abs(length), palm=float(palm.min()), finger=float(fgap.min()),
                         clear=bool(palm.min() >= 0 and fgap.min() >= 0),
                         worst_phi=float(phis[np.argmin(np.minimum(palm, fgap))]))
    return out


# =========================================================================== figures
COL = dict(palm="#e8e2d8", palm_edge="#8c8579", index="#2b6cb0", middle="#2c9c8f", other="#a0aab4",
           thumb="#dd6b20", contact="#c53030", axis="#4a5568", ok="#2f855a", bad="#c53030")
XLAB = "X (mm)  + toward the little finger; thumb side on the right"
# x limits for views that look at the palm or from the fingertips: +X points left in both, so the
# thumb (at -X) is on the right, as a right hand looks from those sides
XLIM_VIEW = (-RADIAL * 50.0, RADIAL * 75.0)
VIEWS = [  # (axes kept, title, x label, y label)
    ((0, 1), "Palm view (looking at the palm, fingers up)", XLAB, "Y  toward the fingertips (mm)"),
    ((1, 2), "Side view (from the little-finger side)", "Y  toward the fingertips (mm)", "Z  toward the back of the hand (mm)"),
    ((0, 2), "End view (from the fingertips)", XLAB, "Z  toward the back of the hand (mm)"),
]


def _stadium(p, q, r, n=18):
    v = q - p
    L = float(np.hypot(*v))
    if L < 1e-6:
        th = np.linspace(0, 2 * np.pi, 2 * n)
        return np.c_[p[0] + r * np.cos(th), p[1] + r * np.sin(th)]
    u = v / L
    w = np.array([-u[1], u[0]])
    t1 = np.linspace(-np.pi / 2, np.pi / 2, n)
    t2 = np.linspace(np.pi / 2, 3 * np.pi / 2, n)
    a = q + r * (np.cos(t1)[:, None] * u + np.sin(t1)[:, None] * w)
    b = p + r * (np.cos(t2)[:, None] * u + np.sin(t2)[:, None] * w)
    return np.vstack([a, b])


def _scene(d, r, grip):
    """Everything to draw for one grip: list of (capsules, colour, fill alpha, line style, label)."""
    H = r.get("H") or hand()
    res = r[grip]
    phi = d["phi_lat"] if grip == "lateral" else d["phi_opp"]
    T = thumb3d(d, phi, c=np.array([res["c"]]), dd=np.array([res["d"]]))
    To = thumb3d(d, phi, c=np.array([0.0]), dd=np.array([0.0]))
    bodies = []
    curled = {"pinch": ("middle", "ring", "pinky"), "tripod": ("ring", "pinky"),
              "lateral": ("middle", "ring", "pinky")}[grip]
    for nm in curled:
        bodies.append(([(p[None], q[None], rr) for p, q, rr in H.curled[nm]["caps"]], COL["other"], 0.55, "-",
                       None))
    fingers = {}
    if grip == "lateral":
        fingers["index"] = finger3d("index", np.array([res["a"]]), np.array([res["b"]]))
    else:
        fingers["index"] = finger3d("index", np.array([res["a"]]), np.array([res["b"]]))
        if grip == "tripod":
            fingers["middle"] = finger3d("middle", np.array([res["am"]]), np.array([res["bm"]]))
    for nm, f in fingers.items():
        bodies.append((f["caps"], COL[nm], 0.55, "-", nm))
    bodies.append((thumb_caps_at(To, np.array([0])), COL["thumb"], 0.0, "--", "thumb, open (same detent)"))
    bodies.append((thumb_caps_at(T, np.array([0])), COL["thumb"], 0.6, "-", "thumb"))
    return T, To, fingers, bodies


def _draw_box2d(ax, i, j):
    from matplotlib.patches import Rectangle
    lo, hi = BOX_LO[[i, j]], BOX_HI[[i, j]]
    ax.add_patch(Rectangle(lo, *(hi - lo), facecolor=COL["palm"], edgecolor=COL["palm_edge"], lw=1.2, zorder=0))


def plot_grip(d, r, grip, path, headline):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon

    H = hand()
    res = r[grip]
    T, To, fingers, bodies = _scene(d, r, grip)
    fig = plt.figure(figsize=(14, 12.5))
    fig.suptitle(headline, fontsize=13, fontweight="bold", y=0.985)
    axes = [fig.add_subplot(2, 2, k + 1) for k in range(3)]
    for ax, (ij, title, xl, yl) in zip(axes, VIEWS):
        i, j = ij
        _draw_box2d(ax, i, j)
        for caps, col, alpha, ls, label in bodies:
            for p, q, rr in caps:
                poly = _stadium(p[0][[i, j]], q[0][[i, j]], rr)
                if alpha > 0:
                    ax.add_patch(Polygon(poly, closed=True, facecolor=col, alpha=alpha, edgecolor=col, lw=1.0, zorder=2))
                else:
                    ax.add_patch(Polygon(poly, closed=True, fill=False, edgecolor=col, lw=1.2, ls=ls, zorder=3))
        # pivot axis, pivot, knuckle
        P0, mcp, u = T["P0"], T["mcp"], T["u"]
        ax.plot([P0[i] - 22 * u[i], P0[i] + 22 * u[i]], [P0[j] - 22 * u[j], P0[j] + 22 * u[j]], color=COL["axis"],
                ls="-.", lw=1.2, zorder=4)
        ax.plot(P0[i], P0[j], "o", color="k", ms=6, zorder=6)
        ax.plot(mcp[i], mcp[j], "o", mfc="white", mec="k", ms=6, zorder=6)
        # pads, normals, contact
        tp, tn = T["pad"][0], T["n"][0]
        ax.annotate("", xy=(tp[i] + 10 * tn[i], tp[j] + 10 * tn[j]), xytext=(tp[i], tp[j]),
                    arrowprops=dict(arrowstyle="-|>", color=COL["thumb"], lw=1.6), zorder=7)
        for nm, f in fingers.items():
            if grip == "lateral":
                continue
            fp, fn = f["pad"][0], f["n"][0]
            ax.annotate("", xy=(fp[i] + 10 * fn[i], fp[j] + 10 * fn[j]), xytext=(fp[i], fp[j]),
                        arrowprops=dict(arrowstyle="-|>", color=COL[nm], lw=1.6), zorder=7)
        cp = res["contact"]
        ax.plot(cp[i], cp[j], "*", color=COL["contact"], ms=15, mec="k", mew=0.6, zorder=8)
        ax.set_title(title, fontsize=11)
        ax.set_xlabel(xl, fontsize=10)
        ax.set_ylabel(yl, fontsize=10)
        ax.set_aspect("equal")
        ax.grid(True, lw=0.4, alpha=0.5)
        ax.tick_params(labelsize=9)
        ax.autoscale_view()
    # common limits so the three views line up
    axes[0].set_xlim(*XLIM_VIEW)
    axes[0].set_ylim(-5, 170)
    axes[1].set_xlim(-5, 170)
    axes[1].set_ylim(-80, 25)
    axes[2].set_xlim(*XLIM_VIEW)
    axes[2].set_ylim(-80, 25)
    # 3-D view
    ax3 = fig.add_subplot(2, 2, 4, projection="3d")
    for caps, col, alpha, ls, label in bodies:
        for p, q, rr in caps:
            ax3.plot([p[0][0], q[0][0]], [p[0][1], q[0][1]], [p[0][2], q[0][2]], color=col, lw=rr * 1.6,
                     ls=ls, solid_capstyle="round", alpha=0.85 if alpha > 0 else 0.6)
    lo, hi = BOX_LO, BOX_HI
    for x0 in (lo[0], hi[0]):
        for y0 in (lo[1], hi[1]):
            ax3.plot([x0, x0], [y0, y0], [lo[2], hi[2]], color=COL["palm_edge"], lw=0.8)
        for z0 in (lo[2], hi[2]):
            ax3.plot([x0, x0], [lo[1], hi[1]], [z0, z0], color=COL["palm_edge"], lw=0.8)
    for y0 in (lo[1], hi[1]):
        for z0 in (lo[2], hi[2]):
            ax3.plot([lo[0], hi[0]], [y0, y0], [z0, z0], color=COL["palm_edge"], lw=0.8)
    cp = res["contact"]
    ax3.scatter([cp[0]], [cp[1]], [cp[2]], marker="*", s=160, color=COL["contact"], edgecolor="k", depthshade=False)
    P0 = T["P0"]
    ax3.scatter([P0[0]], [P0[1]], [P0[2]], s=30, color="k")
    ax3.set_xlim(*sorted(XLIM_VIEW))
    ax3.set_ylim(-5, 170)
    ax3.set_zlim(-80, 25)
    ax3.set_box_aspect((125, 175, 105))
    ax3.view_init(elev=-28, azim=-58)
    ax3.set_xlabel("X little-finger side", fontsize=9)
    ax3.set_ylabel("Y fingertips", fontsize=9)
    ax3.set_zlabel("Z back of hand", fontsize=9)
    ax3.tick_params(labelsize=7)
    ax3.set_title("3-D view (from below the palm)", fontsize=11)
    # legend
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    handles = [Patch(facecolor=COL["palm"], edgecolor=COL["palm_edge"], label="palm (box model)"),
               Patch(facecolor=COL["index"], alpha=0.55, label="index"),
               Patch(facecolor=COL["thumb"], alpha=0.6, label="thumb (at the grip)"),
               Line2D([], [], color=COL["thumb"], ls="--", label="thumb fully open, same click-stop"),
               Patch(facecolor=COL["other"], alpha=0.55, label="curled fingers"),
               Line2D([], [], color=COL["axis"], ls="-.", label="thumb swing axis"),
               Line2D([], [], marker="o", color="k", ls="", label="swing pivot"),
               Line2D([], [], marker="o", mfc="white", mec="k", ls="", label="thumb knuckle (MCP)"),
               Line2D([], [], marker="*", color=COL["contact"], mec="k", ls="", ms=12, label="contact point"),
               Line2D([], [], color="k", marker=">", ls="-", label="pad facing direction (10 mm)")]
    if "middle" in fingers:
        handles.insert(2, Patch(facecolor=COL["middle"], alpha=0.55, label="middle"))
    fig.legend(handles=handles, loc="lower center", ncol=5, fontsize=9.5, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def plot_maps(d, spec, maps, path, scen_label, bnd=None):
    bnd = bnd or BOUNDS
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Rectangle

    fig, axs = plt.subplots(1, 2, figsize=(15, 7.2))
    names = ["pinch", "tripod", "lateral", "open thumb clearance"]
    styles = ["-", "--", ":", "-."]
    for ax, (kx, ky, xs, ys, M, title) in zip(axs, maps):
        S = M[..., 0]
        im = ax.pcolormesh(xs, ys, np.clip(S, -1, 1), cmap="RdYlGn", vmin=-1, vmax=1, shading="auto")
        for g in range(4):
            Z = M[..., g + 1]
            if np.nanmin(Z) < 0 < np.nanmax(Z):
                ax.contour(xs, ys, Z, levels=[0], colors="k", linestyles=styles[g], linewidths=1.3)
        if np.nanmin(S) < 0 < np.nanmax(S):
            ax.contour(xs, ys, S, levels=[0], colors="k", linewidths=3.0)
        lo = (bnd[kx][0], bnd[ky][0])
        hi = (bnd[kx][1], bnd[ky][1])
        ax.add_patch(Rectangle(lo, hi[0] - lo[0], hi[1] - lo[1], fill=False, edgecolor="#1a365d", lw=2.2,
                               ls=(0, (6, 3))))
        ax.plot(d[kx], d[ky], "*", ms=20, color="white", mec="k", mew=1.2)
        ax.set_xlabel({"px": "pivot X (mm)  thumb side on the right", "py": "pivot Y  toward the fingertips (mm)",
                       "pz": "pivot Z  toward the back of the hand (mm)"}[kx], fontsize=11)
        ax.set_ylabel({"px": "pivot X (mm)  thumb side on the right", "py": "pivot Y  toward the fingertips (mm)",
                       "pz": "pivot Z  toward the back of the hand (mm)"}[ky], fontsize=11)
        ax.set_title(title, fontsize=11.5)
        ax.set_aspect("equal")
        ax.tick_params(labelsize=10)
        if kx == "px":
            if RADIAL < 0:
                ax.invert_xaxis()        # palm view: thumb side on the right
            ax.axvline(RADIAL * P.PALM_WIDTH / 2, color="#744210", lw=1.2)
            ax.text(RADIAL * (P.PALM_WIDTH / 2 + 0.5), ys[-1] - 2, "palm\nedge", fontsize=9, va="top", color="#744210")
        if ky == "pz":
            ax.axhline(PALM_FACE_Z, color="#744210", lw=1.2)
            ax.text(xs[0] + 1, PALM_FACE_Z - 0.6, "palm face", fontsize=9, va="top", color="#744210")
    cb = fig.colorbar(im, ax=axs, shrink=0.85, pad=0.02)
    cb.set_label("margin score (green = passes all checks, red = fails; 1 = full margin)", fontsize=10.5)
    handles = [Line2D([], [], color="k", lw=3, label="edge of the pass region (all checks)")]
    handles += [Line2D([], [], color="k", ls=s, lw=1.3, label=f"edge for {n} alone") for n, s in zip(names, styles)]
    handles += [Line2D([], [], color="#1a365d", lw=2.2, ls=(0, (6, 3)), label="pivot search region (inside the palm)"),
                Line2D([], [], marker="*", color="white", mec="k", ls="", ms=15, label="chosen pivot")]
    fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=10, frameon=False)
    fig.suptitle(f"Where can the thumb pivot go? Margin score with everything else fixed ({scen_label})",
                 fontsize=13, fontweight="bold")
    fig.subplots_adjust(left=0.06, right=0.86, bottom=0.2, top=0.9, wspace=0.18)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def _grid_image(ab, vals, step, lo1, hi1, lo2, hi2):
    g1 = np.arange(lo1, hi1 + 1e-9, step)
    g2 = np.arange(lo2, hi2 + 1e-9, step)
    img = np.full((len(g2), len(g1)), np.nan)
    for a, b, v in zip(ab[0], ab[1], vals):
        i, j = int(round((b - lo2) / step)), int(round((a - lo1) / step))
        if 0 <= i < len(g2) and 0 <= j < len(g1):
            img[i, j] = v
    return g1, g2, img


def plot_regions(d, R, r, path_info, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch, Rectangle

    fig, axs = plt.subplots(2, 3, figsize=(15.5, 10.5))
    rows = [("index", [("pinch", R["index_ab"], R["pinch_f"], GRID_STEP), ("tripod", R["index_ab"], R["tripod_f"], GRID_STEP),
                       ("lateral (key)", R["lat_ab"], R["lateral_f"], 2.0)], (90, 90), ("MCP angle a (deg)", "PIP angle b (deg)")),
            ("thumb", [("pinch", R["thumb_cd"], R["pinch_t"], GRID_STEP), ("tripod", R["thumb_cd"], R["tripod_t"], GRID_STEP),
                       ("lateral (key)", R["thumb_cd"], R["lateral_t"], GRID_STEP)], (d["c_max"], d["d_max"]),
             ("thumb MCP angle c (deg)", "thumb IP angle d (deg)"))]
    cmap = plt.get_cmap("Greens").copy()
    cmap.set_bad("#f1f1f1")
    for row, (digit, panels, (h1, h2), (xl, yl)) in enumerate(rows):
        for col, (gname, ab, vals, step) in enumerate(panels):
            ax = axs[row, col]
            if len(ab[0]):
                lo1, lo2 = min(ab[0]), min(ab[1])
                g1, g2, img = _grid_image(ab, vals, step, lo1, max(ab[0]), lo2, max(ab[1]))
                show = np.where(img >= 0, img, np.nan)
                infe = np.where(np.isfinite(img) & (img < 0), 1.0, np.nan)
                ax.pcolormesh(g1, g2, infe, cmap="Greys", vmin=0, vmax=4, shading="nearest")
                ax.pcolormesh(g1, g2, show, cmap=cmap, vmin=-0.2, vmax=1.0, shading="nearest")
            ax.add_patch(Rectangle((0, 0), h1, h2, fill=False, edgecolor="k", lw=1.0))
            ax.add_patch(Rectangle((0, 0), h1 - STOP_MARGIN, h2 - STOP_MARGIN, fill=False, edgecolor="k", lw=0.8,
                                   ls=":"))
            for kind, style, lab in path_info[digit]["draw"]:
                full = isinstance(kind, tuple) and kind[0] == "theta"      # a real closing path runs to the stops
                pa, pb = paths(kind, h1 if full else h1 - STOP_MARGIN, h2 if full else h2 - STOP_MARGIN)
                ax.plot(pa, pb, style, lw=2.2 if full else 1.6, label=lab)
            key = {"pinch": "pinch", "tripod": "tripod", "lateral (key)": "lateral"}[gname]
            res = r[key]
            if digit == "index":
                ax.plot(res["a"], res["b"], "*", ms=16, color="#c53030", mec="k")
            else:
                ax.plot(res["c"], res["d"], "*", ms=16, color="#c53030", mec="k")
            ax.set_xlim(-2, h1 + 2)
            ax.set_ylim(-2, h2 + 2)
            ax.set_aspect("equal")
            ax.set_title(f"{digit.capitalize()}: {gname}", fontsize=11.5)
            ax.set_xlabel(xl, fontsize=10)
            ax.set_ylabel(yl, fontsize=10)
            ax.tick_params(labelsize=9)
    handles = [Patch(facecolor=plt.get_cmap("Greens")(0.75), label="grip works here (darker = more margin)"),
               Patch(facecolor="#d6d6d6", label="reachable pose, grip fails"),
               Line2D([], [], color="k", lw=0.8, ls=":", label="5 deg short of the joint stops"),
               Line2D([], [], marker="*", color="#c53030", mec="k", ls="", ms=13, label="pose used in the grip figures")]
    for digit in ("index", "thumb"):
        for kind, style, lab in path_info[digit]["draw"]:
            handles.append(Line2D([], [], color=style[0] if style[0] in "bgrcmyk" else "k", ls=style[1:] or "-",
                                  lw=1.6, label=f"{digit}: {lab}"))
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=9.5, frameon=False)
    fig.suptitle("PROVISIONAL  Which joint angles each grip needs (chosen design, joints treated as free).\n"
                 "Each digit closes along ONE path (black line); Phase 2 tunes the return springs to give that path",
                 fontsize=12.5, fontweight="bold")
    fig.tight_layout(rect=(0, 0.1, 1, 0.95))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def plot_compare(cases, path):
    """Side-by-side: the brief's simplest thumb vs the recommended one (pinch attempt + both open stops)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch, Polygon, Rectangle

    H = hand()
    fig, axs = plt.subplots(len(cases), 3, figsize=(16, 6.2 * len(cases)))
    views = [((0, 2), "End view at the best pinch found (from the fingertips)", XLAB, "Z  toward the back of the hand (mm)"),
             ((1, 2), "Side view at the best pinch found", "Y  toward the fingertips (mm)", "Z  toward the back of the hand (mm)"),
             ((0, 1), "Palm view: thumb fully open at both click-stops", XLAB, "Y  toward the fingertips (mm)")]
    for row, (title, d, r) in enumerate(cases):
        res = r["pinch"]
        T = thumb3d(d, d["phi_opp"], c=np.array([res["c"]]), dd=np.array([res["d"]]))
        idx = finger3d("index", np.array([res["a"]]), np.array([res["b"]]))
        opens = [(thumb3d(d, d["phi_lat"], c=np.array([0.0]), dd=np.array([0.0])), "--", "lateral stop"),
                 (thumb3d(d, d["phi_opp"], c=np.array([0.0]), dd=np.array([0.0])), "-", "opposed stop")]
        for col, ((i, j), vt, xl, yl) in enumerate(views):
            ax = axs[row, col]
            lo, hi = BOX_LO[[i, j]], BOX_HI[[i, j]]
            ax.add_patch(Rectangle(lo, *(hi - lo), facecolor=COL["palm"], edgecolor=COL["palm_edge"], lw=1.2, zorder=0))
            if col < 2:
                bodies = [(H.curled[nm]["caps"], COL["other"], None) for nm in ("middle", "ring", "pinky")]
                bodies += [(idx["caps"], COL["index"], 0), (thumb_caps_at(T, np.array([0])), COL["thumb"], 0)]
                for caps, colr, k in bodies:
                    for p, q, rr in caps:
                        p2 = (p[0] if p.ndim > 1 else p)[[i, j]]
                        q2 = (q[0] if q.ndim > 1 else q)[[i, j]]
                        ax.add_patch(Polygon(_stadium(p2, q2, rr), closed=True, facecolor=colr, alpha=0.55,
                                             edgecolor=colr, lw=1.0, zorder=2))
                for pt, nv, colr in ((T["pad"][0], T["n"][0], COL["thumb"]), (idx["pad"][0], idx["n"][0], COL["index"])):
                    ax.annotate("", xy=(pt[i] + 10 * nv[i], pt[j] + 10 * nv[j]), xytext=(pt[i], pt[j]),
                                arrowprops=dict(arrowstyle="-|>", color=colr, lw=1.6), zorder=7)
            else:
                f = H.open_index
                for nm in ("index", "middle", "ring", "pinky"):
                    ff = finger3d(nm, 0.0, 0.0)
                    for p, q, rr in ff["caps"]:
                        ax.add_patch(Polygon(_stadium(p[[i, j]], q[[i, j]], rr), closed=True,
                                             facecolor=COL["index"] if nm == "index" else COL["other"], alpha=0.45,
                                             edgecolor="none", zorder=2))
                for Tq, ls, lab in opens:
                    for p, q, rr in thumb_caps_at(Tq, np.array([0])):
                        ax.add_patch(Polygon(_stadium(p[0][[i, j]], q[0][[i, j]], rr), closed=True, fill=False,
                                             edgecolor=COL["thumb"], lw=1.6, ls=ls, zorder=3))
            P0 = T["P0"]
            ax.plot(P0[i], P0[j], "o", color="k", ms=6, zorder=6)
            ax.plot(T["mcp"][i], T["mcp"][j], "o", mfc="white", mec="k", ms=6, zorder=6)
            ax.set_xlim(*(XLIM_VIEW if i == 0 else (-5, 170)))
            ax.set_ylim(*((-80, 25) if j == 2 else (-5, 170)))
            ax.set_aspect("equal")
            ax.grid(True, lw=0.4, alpha=0.5)
            ax.set_xlabel(xl, fontsize=10)
            ax.set_ylabel(yl, fontsize=10)
            ax.tick_params(labelsize=9)
            ax.set_title(vt, fontsize=10.5)
        verdict = "PASSES" if r["score"] >= 0 else "FAILS"
        axs[row, 0].text(-0.32, 0.5, f"{title}\n{verdict} (margin {r['score']:+.2f})\npinch: pads {res['dist']:.1f} mm apart,\n"
                         f"facing within {180 - res['angle']:.0f} deg", transform=axs[row, 0].transAxes, rotation=90,
                         va="center", ha="center", fontsize=11, fontweight="bold")
    handles = [Patch(facecolor=COL["palm"], edgecolor=COL["palm_edge"], label="palm (box model)"),
               Patch(facecolor=COL["index"], alpha=0.55, label="index"),
               Patch(facecolor=COL["thumb"], alpha=0.55, label="thumb at the pinch"),
               Patch(facecolor=COL["other"], alpha=0.55, label="curled / other fingers"),
               Line2D([], [], color=COL["thumb"], ls="--", label="open thumb, lateral stop"),
               Line2D([], [], color=COL["thumb"], ls="-", label="open thumb, opposed stop"),
               Line2D([], [], marker="o", color="k", ls="", label="swing pivot"),
               Line2D([], [], marker="o", mfc="white", mec="k", ls="", label="thumb knuckle (MCP)")]
    fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=10, frameon=False)
    fig.suptitle("PROVISIONAL  Why the thumb needs a short bent carrier: the simplest thumb vs the recommended one",
                 fontsize=13, fontweight="bold")
    fig.tight_layout(rect=(0.03, 0.06, 1, 0.96))
    fig.savefig(path, dpi=120)
    plt.close(fig)


# =========================================================================== report
TENDON_FROM = np.array([RADIAL * 15.0, 0.0, 0.0])   # where the thumb tendon sheath leaves the wrist plane (assumed)
PIVOT_LEN = 12.0                            # assumed length of the hollow pivot behind P0 (bearing + detent)

RATIOS = np.round(np.exp(np.linspace(np.log(0.2), np.log(5.0), 49)), 3)


def frames_report(d):
    out = {}
    for tag, phi in (("lateral", d["phi_lat"]), ("opposed", d["phi_opp"])):
        P0, mcp, u, e, n = thumb_frames(d, phi)
        f = RADIAL * np.cross(e, n)
        T = thumb3d(d, phi, c=np.array([0.0]), dd=np.array([0.0]))
        out[tag] = dict(P0=P0, mcp=mcp, u=u, e=e, n=n, pin=f / np.linalg.norm(f), mcp_out=float(box_sdf(mcp)),
                        tip=T["tip"][0], thumb_dir=T["d1"][0])
    P0, u = out["lateral"]["P0"], out["lateral"]["u"]
    back = P0 - PIVOT_LEN * u
    inn = back - TENDON_FROM
    out["entry_bend"] = math.degrees(math.acos(np.clip(np.dot(inn / np.linalg.norm(inn), u), -1, 1)))
    out["back"] = back
    out["back_inside"] = float(box_sdf(back))
    return out


def v3(v, nd=1):
    return "(" + ", ".join(f"{x:.{nd}f}" for x in v) + ")"


def grip_line(name, g):
    if not g.get("found"):
        return f"  {name:8s} no contact found; nearest {g['dist']:.1f} mm  -> margin {g['score']:+.2f}"
    s = f"  {name:8s} margin {g['score']:+.2f}  distance {g['dist']:4.1f} mm  pad angle {g['angle']:5.1f} deg"
    if "level" in g:
        s += f"  pads level {g['level']:3.1f} mm"
    s += f"  thumb c/d {g['c']:4.1f}/{g['d']:4.1f}"
    s += f"  index a/b {g['a']:4.1f}/{g['b']:4.1f}"
    if "am" in g:
        s += f"  middle a/b {g['am']:4.1f}/{g['bm']:4.1f}"
    s += f"  link gap {g['gap']:4.1f}  palm gap {g['palm']:4.1f}"
    if np.isfinite(g.get("tip_gap", np.nan)):
        s += f"  tips {g['tip_gap']:+4.1f}"
    if "zc" in g:
        s += f"  contact z {g['zc']:5.1f}"
    return s


def ok(s):
    return "PASS" if s >= 0 else "fail"


# =========================================================================== CAD check (cad/thumb_rig_v0)
# The rig's test poses (04a section 2 joint angles: thumb (c, d), index and middle (a, b), deg) and what
# the CAD measured there with the params thumb (thumb_rig_v0.py, finger_v1 links, 2026-11-22):
# distance between the 04a pad points (6 mm from the tip end), between the sensor-pocket centres
# (8 mm), and the angle between the pad normals. Key grip: distance from the thumb pad to the plane
# of the index's thumb-side face (x only, as the rig measures it).
CAD_POSES = {
    "pinch": dict(thumb=(8.0, 3.0), index=(84.3, 8.9), middle=(90.0, 85.0)),
    "tripod": dict(thumb=(0.0, 0.0), index=(90.0, 11.5), middle=(90.0, 11.5)),
    "key": dict(thumb=(60.0, 71.1), index=(90.0, 60.2), middle=(90.0, 85.0)),
}
CAD_RESULT = {"pinch": (4.3, 4.8, 141.0), "tripod": (4.2, 5.7, 147.0), "key": (1.9, 3.1, None)}
# The thumb design the rig had when CAD_RESULT was measured (the first 04a recommendation, params until
# 2026-11-22). The check always uses it, so it stays a fixed test of this model whatever params holds.
CAD_CHECK_DESIGN = dict(px=RADIAL * 41.74, py=52.85, pz=-9.12, alpha=22.24, elev=25.3, beta=16.4,
                        psi=-200.23, L0=5.94, c0=-57.85, phi_lat=160.41, phi_opp=31.94, L1=24.6, L2=30.1,
                        th_i=5.5, th_t=20.0)


# Tip-shape check: the thumb rig CAD with the a3 design (params from 2026-11-22, second 04a result) at
# its 04a poses, and the first contact found by walking the index (and middle) back toward open, both
# joint angles scaled down together. CAD (thumb_rig_v0, finger_v1 links): the distal units overlap at
# the 04a poses; first contact 1.5 deg earlier, with these pad-point / pocket gaps (mm).
TIP_CHECK_DESIGN = dict(px=RADIAL * 41.61, py=52.50, pz=-9.16, alpha=21.61, elev=20.17, beta=17.43, psi=-197.65,
                        L0=6.85, c0=-56.87, phi_lat=164.57, phi_opp=36.71, L1=24.7, L2=32.1, th_i=3.3, th_t=11.0)
TIP_CAD = {
    "pinch": dict(thumb=(9.3, 1.8), fingers=("index",), pose=(83.9, 4.4), overlap="13.2 mm3",
                  first=(82.4, 4.3), pads=3.8, pockets=4.3),
    "tripod": dict(thumb=(0.0, 0.0), fingers=("index", "middle"), pose=(90.0, 8.2), overlap="1.1 + 4.3 mm3",
                   first=(88.5, 8.1), pads=4.1, pockets=5.5),
}


def tip_cad_check(d):
    """The real-shape gap at the rig's poses, and the first contact walking the fingers back."""
    out = {}
    for g, c in TIP_CAD.items():
        T = thumb3d(d, d["phi_opp"], c=np.array([c["thumb"][0]]), dd=np.array([c["thumb"][1]]))

        def at(f):
            Fs = {nm: finger3d(nm, np.array([c["pose"][0] * f]), np.array([c["pose"][1] * f])) for nm in c["fingers"]}
            gaps = {nm: float(tip_gaps(T, 0, F, 0, d)[0]) for nm, F in Fs.items()}
            return Fs, gaps
        Fs, gaps0 = at(1.0)
        _, where = tip_gaps(T, 0, Fs["index"], 0, d, detail=True)
        lo, hi = 0.9, 1.0                                    # bisect the scale factor at first contact
        if min(at(lo)[1].values()) < 0:
            lo = None
        else:
            for _ in range(30):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if min(at(mid)[1].values()) >= 0 else (lo, mid)
        def pads(f):
            Fs = at(f)[0]
            if g == "pinch":
                return (float(np.linalg.norm(T["pad"][0] - Fs["index"]["pad"][0])),
                        float(np.linalg.norm(T["pocket"][0] - Fs["index"]["pocket"][0])))
            return (float(np.linalg.norm(T["pad"][0] - (Fs["index"]["pad"][0] + Fs["middle"]["pad"][0]) / 2)),
                    float(np.linalg.norm(T["pocket"][0] - (Fs["index"]["pocket"][0] + Fs["middle"]["pocket"][0]) / 2)))
        res = dict(gaps=gaps0, where=where[0], cad=c)
        if lo is not None:
            res.update(first=(c["pose"][0] * lo, c["pose"][1] * lo), first_pads=pads(lo))
            # as the CAD walk: MCP back in 0.5 deg steps (PIP scaled with it), first pose with no overlap
            k = 1
            while min(at(1 - 0.5 * k / c["pose"][0])[1].values()) < 0:
                k += 1
            f = 1 - 0.5 * k / c["pose"][0]
            res.update(step=(c["pose"][0] * f, c["pose"][1] * f), step_pads=pads(f))
        out[g] = res
    return out


def print_tip_cad_check():
    global TIP_END_R
    d = dict(DEFAULTS, **TIP_CHECK_DESIGN)
    print("  Tip-shape check (real distal-unit shapes of the touching pair; design a3 as in the rig):")
    worst = 0.0
    keep, TIP_END_R = TIP_END_R, 3.0                  # the rig's fingertips when this CAD check was measured (R3)
    _SHAPES.clear()
    try:
        res = tip_cad_check(d)
    finally:
        TIP_END_R = keep
        _SHAPES.clear()
    for g, r in res.items():
        c = r["cad"]
        gl = ", ".join(f"thumb/{nm} {v:+.2f} mm" for nm, v in r["gaps"].items())
        print(f"  {g:7s} at the 04a pose (finger {c['pose'][0]}/{c['pose'][1]}): {gl} (CAD: overlap {c['overlap']})")
        if g == "pinch":
            pa, pb = r["where"]
            print(f"          closest approach: thumb distal frame (y {pa[1]:.1f}, z {pa[2]:.1f}), index distal frame "
                  f"(x {abs(pb[0]):.1f}, y {pb[1]:.1f}, z {pb[2]:.1f})  (CAD: thumb y 30.1, z -5.7; index x 4.4, y 36.1, z -11.4)")
        if "first" in r:
            (sp, sk), (fp, fk) = r["step_pads"], r["first_pads"]
            worst = max(worst, abs(sp - c["pads"]), abs(sk - c["pockets"]))
            print(f"          walking back in 0.5 deg steps (as the CAD): first clear pose {r['step'][0]:.1f}/{r['step'][1]:.1f} deg "
                  f"(CAD {c['first'][0]}/{c['first'][1]}), pad points {sp:.2f} mm (CAD {c['pads']}), pockets {sk:.2f} "
                  f"(CAD {c['pockets']})")
            print(f"          exact first contact: {r['first'][0]:.2f}/{r['first'][1]:.2f} deg, pad points {fp:.2f} mm, "
                  f"pockets {fk:.2f}")
        else:
            worst = 99.0
            print("          no first contact within 10 % of the pose")
    print(f"  Largest pad-gap difference at first contact: {worst:.2f} mm "
          f"{'-> MATCHES (within 0.3 mm)' if worst <= 0.3 else '-> DIFFERS'}")
    print()


def params_design():
    """The thumb design exactly as params holds it (THUMB_*), as a design dict for this script."""
    d = dict(DEFAULTS)
    d.update(px=P.THUMB_PIVOT[0], py=P.THUMB_PIVOT[1], pz=P.THUMB_PIVOT[2], alpha=P.THUMB_SPLAY,
             elev=P.THUMB_TILT, beta=P.THUMB_CARRIER_BEND, psi=P.THUMB_PLANE_TWIST, L0=P.THUMB_CARRIER_L,
             c0=P.THUMB_FORK_ANGLE, phi_lat=P.THUMB_PHI_LATERAL, phi_opp=P.THUMB_PHI_OPPOSED, L1=P.THUMB_L_PROX,
             L2=P.THUMB_L_DIST, th_i=P.INDEX_CLOSE_PATH_THETA, th_t=P.THUMB_CLOSE_PATH_THETA)
    return d


def _angle(n1, n2):
    return math.degrees(math.acos(float(np.clip(np.dot(n1, n2), -1.0, 1.0))))


def cad_check(d):
    """This model at the rig's poses: the numbers thumb_rig_v0 measured in CAD, plus the capsule gaps
    (thumb vs index/middle, contact pair left out; thumb vs palm box)."""
    out = {}
    for g, ps in CAD_POSES.items():
        phi = d["phi_lat"] if g == "key" else d["phi_opp"]
        T = thumb3d(d, phi, c=np.array([ps["thumb"][0]]), dd=np.array([ps["thumb"][1]]))
        I = finger3d("index", np.array([ps["index"][0]]), np.array([ps["index"][1]]))
        M = finger3d("middle", np.array([ps["middle"][0]]), np.array([ps["middle"][1]]))
        tc = thumb_caps_at(T, np.array([0]))
        cap1 = [(p, q, r) for p, q, r in I["caps"]]
        gap_i = float(_min_gap(tc, cap1, skip=contact_skip(1 if g == "key" else 2))[0])
        gap_m = float(_min_gap(tc, [(p, q, r) for p, q, r in M["caps"]],
                               skip=contact_skip(2) if g == "tripod" else ())[0])
        if g == "key":
            side_x = finger_x("index") + RADIAL * W_MID / 2
            vals = (abs(float(T["pad"][0, 0]) - side_x), abs(float(T["pocket"][0, 0]) - side_x), None)
        else:
            if g == "pinch":
                fp, fk, fn = I["pad"][0], I["pocket"][0], I["n"][0]
            else:
                fp, fk = (I["pad"][0] + M["pad"][0]) / 2, (I["pocket"][0] + M["pocket"][0]) / 2
                fn = I["n"][0] + M["n"][0]
                fn = fn / np.linalg.norm(fn)
            vals = (float(np.linalg.norm(T["pad"][0] - fp)), float(np.linalg.norm(T["pocket"][0] - fk)),
                    _angle(T["n"][0], fn))
        out[g] = dict(vals=vals, cad=CAD_RESULT[g], gap_index=gap_i, gap_middle=gap_m, palm=float(T["palm"][0]))
    return out


def print_cad_check(d):
    print("=" * 100)
    print(f"0. CAD CHECK: this model ({GEOMETRY} links) at the thumb rig's poses, with the thumb design the rig was measured with (CAD_CHECK_DESIGN) "
          f"(cad/thumb_rig_v0, finger_v1 links)")
    print("=" * 100)
    cc = cad_check(d)
    worst = 0.0
    for g, r in cc.items():
        (a, b, ang), (ca, cb, cang) = r["vals"], r["cad"]
        worst = max(worst, abs(a - ca), abs(b - cb))
        what = "pad to the index's thumb-side face" if g == "key" else (
            "pad points" if g == "pinch" else "thumb pad to the index/middle midpoint")
        s = (f"  {g:7s} {what}: model {a:4.2f} mm (CAD {ca:.1f}); sensor pockets {b:4.2f} (CAD {cb:.1f})")
        if ang is not None:
            s += f"; facing {ang:5.1f} deg apart (CAD {cang:.0f})"
        print(s)
        print(f"          capsule gaps: thumb to index {r['gap_index']:+5.1f} mm, to middle {r['gap_middle']:+5.1f} mm, "
              f"to the palm box {r['palm']:+5.1f} mm (contact pair left out; negative = overlap)")
    print(f"  Largest distance difference from the CAD: {worst:.2f} mm "
          f"{'-> MATCHES (within 0.1 mm, CAD values are rounded to 0.1)' if worst <= 0.1 else '-> DIFFERS'}")
    print()
    if GEOMETRY != "stick":
        print_tip_cad_check()
    return cc


def scenario_row(key, d, spec, refine_it=True):
    r = evaluate(d, spec, detail=True)
    if refine_it:
        r = refine(d, spec, r)
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--search", action="store_true", help="redo the global searches (slow)")
    ap.add_argument("--pf-multistart", action="store_true",
                    help="re-search scenario PF from the three known designs, centre the best, then stop")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2], help="random seeds for --pf-multistart")
    ap.add_argument("--maxiter", type=int, default=200, help="generations per search for --pf-multistart")
    ap.add_argument("--starts", default="tips", choices=("tips", "stick"), help="start designs for --pf-multistart")
    ap.add_argument("--scenario", default="PF", help="scenario for --pf-multistart (PF, or PF22: L1 down to 22 mm)")
    ap.add_argument("--polish-iter", type=int, default=2000, help="Nelder-Mead iterations after each search")
    ap.add_argument("--n-centre", type=int, default=3, help="centre this many of the best results")
    ap.add_argument("--only", default="", help="comma-separated start names for --pf-multistart (default: all)")
    ap.add_argument("--check", action="store_true", help="only the CAD check and the params / stored design margins")
    ap.add_argument("--stick-model", action="store_true", help="use the first 04a stick model of the links")
    ap.add_argument("--no-tip-check", action="store_true",
                    help="leave out the real-shape check of the touching fingertips (comparison only)")
    ap.add_argument("--tip-end-r", type=float, default=None,
                    help="fingertip palm-end corner radius for the tip-shape check, mm (default: params FINGERTIP_END_R)")
    ap.add_argument("--no-figures", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    global GEOMETRY, HAND, TIP_CHECK, TIP_END_R
    if args.tip_end_r is not None:
        TIP_END_R = args.tip_end_r
        os.environ["THUMB_TIP_END_R"] = str(args.tip_end_r)    # inherited by the search's worker processes
        _SHAPES.clear()
    if args.stick_model or args.no_tip_check:            # the stick model has no real tip shapes
        TIP_CHECK = False
        os.environ["THUMB_TIP_CHECK"] = "0"
    if args.stick_model:
        GEOMETRY = os.environ["THUMB_GEOMETRY"] = "stick"     # inherited by the search's worker processes
        _derive()
        HAND = None
        _PATH_CACHE.clear()
    os.makedirs(FIG_DIR, exist_ok=True)
    t_start = time.time()
    if args.check:
        print_cad_check(dict(DEFAULTS, **CAD_CHECK_DESIGN))
        spec = scen(RECOMMENDED)[2]
        pf_free, pf_fixed = scen(RECOMMENDED)[1], scen(RECOMMENDED)[4]
        for tag, d in (("params design", params_design()),
                       ("stored robust design", full_design([stored()["robust"][k] for k in pf_free], pf_free, pf_fixed)),
                       (f"rounder-tip design (in params since 2026-11-23; tips now R{TIP_END_R:g})",
                        full_design([TIP_R45_DESIGN[k] for k in pf_free], pf_free, pf_fixed))):
            r = refine(d, spec, evaluate(d, spec, detail=True))
            print(f"{tag} ({GEOMETRY} links): overall margin {r['score']:+.3f} -> {ok(r['score'])}")
            for g in ("pinch", "tripod", "lateral"):
                print(grip_line(g, r[g]))
            for g in ("open_lat", "open_opp"):
                o = r[g]
                print(f"  {g:8s} margin {o['score']:+.2f}  gap to open index {o['clear_index']:5.1f} mm  palm gap "
                      f"{o['palm']:4.1f} mm  lowest point {o['below_palm']:5.1f} mm below the palm face")
            if TIP_CHECK:
                print_contact_report(d, r)
        print(f"Done in {time.time() - t_start:.0f} s.")
        return
    if args.pf_multistart:
        pf_multistart(seeds=tuple(args.seeds), maxiter=args.maxiter, workers=args.workers, starts=args.starts,
                      key=args.scenario, polish_iter=args.polish_iter, n_centre=args.n_centre,
                      only=[x for x in args.only.split(",") if x])
        print(f"Done in {time.time() - t_start:.0f} s.")
        return
    stored_d = stored()
    stored_d = run_searches(workers=args.workers) if args.search or any(v is None for v in stored_d.values()) else stored_d
    H = hand()

    print("=" * 100)
    print("THUMB KINEMATIC FEASIBILITY (provisional). Model inputs from params/odin_params.py")
    print("=" * 100)
    print(f"  Link geometry: {GEOMETRY} "
          f"({'first 04a stick model' if GEOMETRY == 'stick' else 'the CAD links of cad/finger_v1 and cad/thumb_rig_v0'}): "
          f"PIP pin {T_PIP:.2f} mm palm-ward of the MCP pin, pad {PAD_DEPTH:.2f} mm off the distal mid-depth line, "
          f"capsule radii finger {'/'.join(f'{r:.2f}' for r in R_FINGER)}, thumb distal "
          f"{'one tip capsule' if THUMB_LA == 0 else f'{THUMB_LA:.0f} mm middle section + tip'}")
    print(f"  Index MCP pin at {v3([finger_x('index'), finger_y('index'), Z_FINGER + P.MCP_PIN_DORSAL_OFFSET])}, "
          f"finger {P.FINGER_L_PROX}/{P.FINGER_L_MID}/{P.FINGER_L_TIP} mm, fixed DIP {P.FINGER_DIP_FIXED} deg, "
          f"pitch {P.FINGER_PITCH} mm")
    print(f"  Palm box x +-{P.PALM_WIDTH / 2:.2f}, y 0..{P.MCP_Y}, z +-{P.PALM_THICKNESS / 2:.1f} mm; "
          f"thumb (brief) {BRIEF_L1}/{BRIEF_L2} mm, ROM MCP {P.THUMB_ROM_MCP}, IP {P.THUMB_ROM_IP}")
    print(f"  Curled resting pose (fingertip just touching the palm): a = b = {H.curl['middle']:.1f} deg; "
          f"lowest curled-finger surface z = {H.z_low_curled:.1f} mm")
    print(f"  Index radial side face for key grip: plane x = {H.side_x:.2f} mm")
    print()
    print("Margin score = the smallest of the normalised margins of every check: 1 = all met with full margin,")
    print("0 = just passing, below 0 = fails. Checks: pinch, tripod, lateral (key), open-thumb clearance at both")
    print("click-stops (brief); F1 flat open thumb in the lateral click-stop, F2 pinch point not hidden (added).")
    print()

    # ------------------------------------------------------------------ 1. scenarios
    print_cad_check(dict(DEFAULTS, **CAD_CHECK_DESIGN))

    print("=" * 100)
    print("1. SCENARIOS (best design found in each; grid search refined to 0.5 deg)")
    if GEOMETRY != "stick":
        print("   PF and the robust choice were re-searched with these links (--pf-multistart); the other")
        print("   scenarios show their stick-model designs, re-evaluated here but not re-searched.")
    print("=" * 100)
    rows = {}
    for key in list(SCENARIOS) + ["robust"]:
        skey = RECOMMENDED if key == "robust" else key
        label, free, spec, bnd, fixed = scen(skey)
        d = full_design([stored_d[key][k] for k in free], free, fixed)
        r = scenario_row(key, d, spec)
        rows[key] = (d, r, spec, free)
        print(f"[{key}] {label}{'  -> centred (robust choice)' if key == 'robust' else ''}")
        at_edge = [k for k in free if min(abs(d[k] - bnd[k][0]), abs(d[k] - bnd[k][1])) < 0.05 * (bnd[k][1] - bnd[k][0])
                   and k in ("px", "py", "pz", "L0", "L1", "L2")]
        if at_edge:
            print(f"  note: at (or within 5 % of) the edge of its allowed range: {', '.join(at_edge)}")
        print(f"  overall margin {r['score']:+.2f} -> {ok(r['score'])}   design: "
              + ", ".join(f"{k} {d[k]:g}" for k in free))
        for g in ("pinch", "tripod", "lateral"):
            print(grip_line(g, r[g]))
        for g, tag in (("open_lat", "open, lateral stop"), ("open_opp", "open, opposed stop")):
            o = r[g]
            print(f"  {tag:20s} margin {o['score']:+.2f}  gap to open index {o['clear_index']:5.1f} mm  "
                  f"palm gap {o['palm']:4.1f} mm  lowest point {o['below_palm']:5.1f} mm below the palm face")
        if key in ("A", "A+", "A+L", "B"):
            spec_all = Spec(True, True)
            r2 = evaluate(d, spec_all)
            print(f"  (same design judged with all checks incl. F1/F2: margin {r2:+.2f} -> {ok(r2)})")
        print()

    # ------------------------------------------------------------------ 2. chosen design
    d, r, spec, free = rows["robust"]
    print("=" * 100)
    print(f"2. CHOSEN DESIGN (scenario {RECOMMENDED}, centred = robust choice)" if r["score"] >= 0 else
          f"2. BEST DESIGN FOUND (scenario {RECOMMENDED}); IT DOES NOT PASS (margin {r['score']:+.3f})")
    print("=" * 100)
    fr = frames_report(d)
    print(f"  Swing pivot P0            {v3(fr['lateral']['P0'])} mm")
    print(f"  Swing axis u (unit)       {v3(fr['lateral']['u'], 3)}  = splay {d['alpha']:.1f} deg from +Y toward the thumb side, "
          f"tilt {d['elev']:.1f} deg toward the palm side")
    print(f"  Carrier                   length L0 = {d['L0']:.1f} mm, bent beta = {d['beta']:.1f} deg from the axis; "
          f"knuckle fork angle c0 = {d['c0']:.1f} deg; thumb bending plane twist psi = {d['psi']:.1f} deg")
    print(f"  Click-stops               lateral phi = {d['phi_lat']:.1f} deg, opposed phi = {d['phi_opp']:.1f} deg "
          f"(angles about the axis, 04a reference)")
    print(f"  Thumb lengths             MCP->IP {d['L1']:.1f} mm, IP->tip {d['L2']:.1f} mm")
    for tag in ("lateral", "opposed"):
        f = fr[tag]
        print(f"  {tag:8s} stop: knuckle (MCP) at {v3(f['mcp'])}, {f['mcp_out']:+.1f} mm from the palm box "
              f"(+ = outside); carrier points {v3(f['e'], 3)}; open thumb points {v3(f['thumb_dir'], 3)} and bends "
              f"toward {v3(f['n'], 3)}; MCP pin axis {v3(f['pin'], 3)}; open tip at {v3(f['tip'])}")
    print(f"  Pivot back end (P0 - {PIVOT_LEN:.0f} mm along u) at {v3(fr['back'])}: "
          f"{'inside' if fr['back_inside'] < 0 else 'OUTSIDE'} the palm box ({fr['back_inside']:+.1f} mm)")
    print(f"  Tendon bends: entering the pivot (from {v3(TENDON_FROM, 0)} at the wrist) {fr['entry_bend']:.0f} deg; "
          f"from the pivot into the carrier {d['beta']:.0f} deg (on the turning part, so its length never changes)")
    # params/odin_params.py holds this design (THUMB_*) and a pure-maths thumb_frame() for the CAD
    # scripts: check that it gives the same geometry as this model
    diffs = []
    for tag in ("lateral", "opposed"):
        pf, f = P.thumb_frame(tag), fr[tag]
        for k_p, k_s in (("P0", "P0"), ("u", "u"), ("e", "e"), ("mcp", "mcp"), ("n", "n"), ("pin", "pin"),
                         ("open_dir", "thumb_dir")):
            diffs.append(float(np.max(np.abs(np.array(pf[k_p]) - f[k_s]))))
    worst = max(diffs)
    print(f"  params thumb_frame() vs this model: largest difference {worst:.4f} "
          f"{'-> agree' if worst < 0.01 else '-> DIFFER: update THUMB_* in params or STORED here'}")
    sw = swing_sweep(d)
    for name, s in sw.items():
        print(f"  Swinging the open thumb between the stops, {name} ({s['turn']:.0f} deg): smallest gap to the palm "
              f"{s['palm']:.1f} mm, to the open index/middle {s['finger']:.1f} mm -> {'CLEAR' if s['clear'] else 'BLOCKED'}"
              f"{'' if s['clear'] else ' (worst at phi = ' + format(s['worst_phi'], '.0f') + ' deg)'}")
    print()
    print("  Grip results (refined):")
    for g in ("pinch", "tripod", "lateral"):
        print(grip_line(g, r[g]))
        print(f"           contact point {v3(r[g]['contact'])} mm")
    if TIP_CHECK:
        print_contact_report(d, r)
    for g, tag in (("open_lat", "open thumb, lateral stop"), ("open_opp", "open thumb, opposed stop")):
        o = r[g]
        print(f"  {tag}: gap to the open index {o['clear_index']:.1f} mm (need >= {CLEAR_OPEN:.0f}), palm gap "
              f"{o['palm']:.1f} mm, lowest point {o['below_palm']:.1f} mm below the palm face"
              f"{' (F1 limit ' + str(FLAT_MAX) + ')' if g == 'open_lat' else ''}")
    rob = robust_score(d, spec, free)
    print(f"  Worst margin if any one value is off by its tolerance ({', '.join(f'{k} +-{ROBUST_STEP[k]:g}' for k in free)}): "
          f"{rob:+.2f} -> {ok(rob)}")
    print()

    # ------------------------------------------------------------------ 3. sensitivity
    print("=" * 100)
    print("3. SENSITIVITY: range of each value that still passes all checks (others held at the chosen design)")
    print("=" * 100)
    sens = {}
    if r["score"] < 0:
        print("  The design does not pass, so it has no pass ranges. Its weakest checks (section 2) show what limits it.")
    for k in (free if r["score"] >= 0 else []):
        (lo, lo_open), (hi, hi_open) = pass_interval(d, spec, k)
        sens[k] = (lo, hi, lo_open, hi_open)
        print(f"  {k:8s} chosen {d[k]:7.1f} {UNITS[k]:3s}  passes from {lo:7.1f}{'*' if lo_open else ' '} "
              f"to {hi:7.1f}{'*' if hi_open else ' '}   room: -{d[k] - lo:5.1f} / +{hi - d[k]:5.1f}")
    print("  (* = still passing at the end of the sweep)")
    print()

    # ------------------------------------------------------------------ 4. joint regions
    print("=" * 100)
    print("4. JOINT ANGLES EACH GRIP NEEDS (chosen design)")
    print("=" * 100)
    R = joint_regions(d, spec)
    print("  a) If the joints were free (any pose inside the stops): poses where each grip works")
    for digit, regs, j1, j2 in (
            ("index", [("pinch", R["index_ab"], R["pinch_f"]), ("tripod", R["index_ab"], R["tripod_f"]),
                       ("lateral", R["lat_ab"], R["lateral_f"])], "a", "b"),
            ("thumb", [("pinch", R["thumb_cd"], R["pinch_t"]), ("tripod", R["thumb_cd"], R["tripod_t"]),
                       ("lateral", R["thumb_cd"], R["lateral_t"])], "c", "d")):
        for gname, ab, vals in regs:
            okm = vals >= 0
            if okm.any():
                print(f"     {digit} {gname:8s}: {okm.sum():4d} poses; {j1} {ab[0][okm].min():.0f}-{ab[0][okm].max():.0f}, "
                      f"{j2} {ab[1][okm].min():.0f}-{ab[1][okm].max():.0f} deg; best margin {vals.max():+.2f} at "
                      f"({ab[0][np.argmax(vals)]:.1f}, {ab[1][np.argmax(vals)]:.1f})")
            else:
                print(f"     {digit} {gname:8s}: no pose works")
    path_info = {}
    if spec.path:
        Rp = joint_regions(d, spec, along_path=True)
        Hp = path_hand(d["th_i"], 0.5)
        print("  b) Along the chosen closing paths (what the real one-tendon digits can do):")
        for digit, th, hi1, hi2, rr, regs in (
                ("index", d["th_i"], P.FINGER_ROM_MCP[1], P.FINGER_ROM_PIP[1], (P.R_MCP, P.R_PIP),
                 [("pinch", Rp["index_ab"], Rp["pinch_f"]), ("tripod", Rp["index_ab"], Rp["tripod_f"]),
                  ("lateral", Rp["lat_ab"], Rp["lateral_f"])]),
                ("thumb", d["th_t"], d["c_max"], d["d_max"], (P.R_MCP, P.R_PIP),
                 [("pinch", Rp["thumb_cd"], Rp["pinch_t"]), ("tripod", Rp["thumb_cd"], Rp["tripod_t"]),
                  ("lateral", Rp["thumb_cd"], Rp["lateral_t"])])):
            ratio = math.tan(math.radians(min(th, 89.99)))
            first = "both joints together" if 5 < th < 85 else ("MCP first" if th <= 5 else "second joint first")
            print(f"     {digit} path: theta {th:.1f} deg -> second joint moves {ratio:.2f} x as fast as the MCP "
                  f"({first}) until a stop, then the other joint finishes")
            for gname, ab, vals in regs:
                okm = vals >= 0
                if not okm.any():
                    print(f"        {gname:8s}: NOT on the path")
                    continue
                trav = np.radians(rr[0] * ab[0][okm] + rr[1] * ab[1][okm])
                k = int(np.argmax(vals))
                print(f"        {gname:8s}: works from ({ab[0][okm].min():.0f}, {ab[1][okm].min():.0f}) to "
                      f"({ab[0][okm].max():.0f}, {ab[1][okm].max():.0f}) deg along the path, tendon travel "
                      f"{trav.min():.1f}-{trav.max():.1f} mm; best margin {vals.max():+.2f} at ({ab[0][k]:.1f}, {ab[1][k]:.1f})")
        print(f"     curled resting pose on this path (fingertip meets the palm): index {Hp.curl_ab['index'][0]:.0f}/"
              f"{Hp.curl_ab['index'][1]:.0f} deg")
        path_info = {"index": dict(draw=[(("theta", d["th_i"]), "k-", f"chosen path (theta {d['th_i']:.0f})")]),
                     "thumb": dict(draw=[(("theta", d["th_t"]), "k-", f"chosen path (theta {d['th_t']:.0f})")])}
    else:
        path_info = {"index": dict(draw=[("first1", "b-", "MCP first, then PIP"), ("first2", "m--", "PIP first, then MCP")]),
                     "thumb": dict(draw=[("first1", "b-", "MCP first, then IP"), ("first2", "m--", "IP first, then MCP")])}
    print()

    # ------------------------------------------------------------------ 5. what-ifs
    print("=" * 100)
    print("5. WHAT IF other parts of the hand change? (chosen thumb design kept; pivot follows the palm face)")
    print("=" * 100)
    for label, kw in WHAT_IFS:
        dd = dict(d)
        if "PALM_THICKNESS" in kw:
            dd["pz"] = d["pz"] - (kw["PALM_THICKNESS"] - P.PALM_THICKNESS) / 2
        with patched_params(**kw):
            rr = evaluate(dd, spec, detail=True)
        worst = min(("pinch", "tripod", "lateral", "open_lat", "open_opp"), key=lambda g: rr[g]["score"])
        print(f"  {label:48s} margin {rr['score']:+.2f} -> {ok(rr['score'])}  (weakest: {worst})")
    print()

    # ------------------------------------------------------------------ 6. figures
    if not args.no_figures:
        print("=" * 100)
        print("6. FIGURES -> research/figures/")
        print("=" * 100)
        heads = {
            "pinch": "Pinch: thumb meets the index pad (opposed click-stop)",
            "tripod": "Tripod: thumb meets the index + middle pads (opposed click-stop)",
            "lateral": "Lateral (key) grip: thumb pad on the side of the curled index (lateral click-stop)",
        }
        for g in ("pinch", "tripod", "lateral"):
            res = r[g]
            extra = (f"\npad gap {res['dist']:.1f} mm, pads face each other within {180 - res['angle']:.0f} deg, "
                     f"thumb MCP/IP {res['c']:.0f}/{res['d']:.0f} deg, index MCP/PIP {res['a']:.0f}/{res['b']:.0f} deg"
                     + (f", middle {res['am']:.0f}/{res['bm']:.0f} deg" if g == "tripod" else ""))
            fn = os.path.join(FIG_DIR, f"thumb_{g}.png")
            plot_grip(d, r, g, fn, "PROVISIONAL  " + heads[g] + extra)
            print(f"  {os.path.relpath(fn, REPO)}")
        xs = np.sort(RADIAL * np.arange(10.0, 62.01, 1.0))
        ys = np.arange(5.0, 75.01, 1.0)
        M1 = margin_map(d, spec, "px", "py", xs, ys, workers=args.workers)
        zs = np.arange(-35.0, 8.01, 1.0)
        M2 = margin_map(d, spec, "py", "pz", ys, zs, workers=args.workers)
        fn = os.path.join(FIG_DIR, "thumb_feasibility_map.png")
        plot_maps(d, spec, [("px", "py", xs, ys, M1, f"Pivot X-Y (pivot Z fixed at {d['pz']:.1f} mm)"),
                            ("py", "pz", ys, zs, M2, f"Pivot Y-Z (pivot X fixed at {d['px']:.1f} mm)")],
                  fn, f"scenario {RECOMMENDED}, robust choice", bnd=scen(RECOMMENDED)[3])
        print(f"  {os.path.relpath(fn, REPO)}")
        frac1 = float(np.mean(M1[..., 0] >= 0))
        print(f"  (X-Y map: {frac1 * 100:.0f} % of the plotted area passes)")
        fn = os.path.join(FIG_DIR, "thumb_joint_regions.png")
        plot_regions(d, R, r, path_info, fn)
        print(f"  {os.path.relpath(fn, REPO)}")
        dA, rA = rows["A"][0], rows["A"][1]
        fn = os.path.join(FIG_DIR, "thumb_simple_vs_carrier.png")
        plot_compare([("Simplest thumb (brief's model, A):\nknuckle on the pivot", dA, rA),
                      ("Recommended (C): pivot + short\nbent carrier", d, r)], fn)
        print(f"  {os.path.relpath(fn, REPO)}")
        print()

    # ------------------------------------------------------------------ 7. params block
    print("=" * 100)
    print("7. PROPOSED params/ VALUES (not written to params; for review)")
    print("=" * 100)
    lat, opp = fr["lateral"], fr["opposed"]
    lines = [
        f"THUMB_PIVOT = {v3(lat['P0'])}  # [DERIVED] thumb_kinematics.py (04a): swing-pivot centre P0, mm",
        f"THUMB_AXIS = {v3(lat['u'], 3)}  # [DERIVED] swing axis, unit vector pointing out of the palm (splay {d['alpha']:.1f}, tilt {d['elev']:.1f} deg)",
        f"THUMB_CARRIER_L = {d['L0']:.1f}  # [DERIVED] pivot -> thumb MCP pin along the carrier, mm",
        f"THUMB_CARRIER_BEND = {d['beta']:.1f}  # [DERIVED] angle between the swing axis and the carrier, deg",
        f"THUMB_PLANE_TWIST = {d['psi']:.1f}  # [DERIVED] twist of the thumb's bending plane about its own length, deg (04a definition)",
        f"THUMB_DETENT_SWING = {abs(d['phi_opp'] - d['phi_lat']):.1f}  # [DERIVED] turn between the lateral and opposed click-stops, deg",
        f"THUMB_PHI_LATERAL, THUMB_PHI_OPPOSED = {d['phi_lat']:.1f}, {d['phi_opp']:.1f}  # [DERIVED] carrier angles about the axis (04a reference)",
        f"THUMB_MCP_LATERAL = {v3(lat['mcp'])}  # [DERIVED] MCP pin centre in the lateral stop, mm",
        f"THUMB_MCP_OPPOSED = {v3(opp['mcp'])}  # [DERIVED] MCP pin centre in the opposed stop, mm",
        f"THUMB_DIR_LATERAL, THUMB_BEND_LATERAL = {v3(lat['e'], 3)}, {v3(lat['n'], 3)}  # [DERIVED] open-thumb direction, pad-side direction",
        f"THUMB_DIR_OPPOSED, THUMB_BEND_OPPOSED = {v3(opp['e'], 3)}, {v3(opp['n'], 3)}  # [DERIVED]",
        f"THUMB_MCP_PIN_AXIS_LATERAL, THUMB_MCP_PIN_AXIS_OPPOSED = {v3(lat['pin'], 3)}, {v3(opp['pin'], 3)}  # [DERIVED] MCP pin direction",
    ]
    for ln in lines:
        print("  " + ln)
    print()
    print(f"Done in {time.time() - t_start:.0f} s.")


if __name__ == "__main__":
    main()
