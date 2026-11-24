"""Per-joint return cords: what stiffness and pre-tension each joint's elastic cord needs (study 13, D-033).

Run from the repo root:  python -I research/calcs/return_cords.py
Prints the closing path (MCP vs PIP angle) for a set of cord choices, and the ratios that put the index
through study 04a's pinch pose. No files written.

Why: study 04a's thumb only pinches if the index closes MCP-first with the PIP lagging: pinch pose
MCP 80 / PIP 11 deg, tripod 90 / 13.6 (thumb_kinematics.py --check). One shared cord closes the MCP
fully before the PIP moves (rule 33), which fails the pinch. With one cord per joint each joint
settles on its own:

    tendon torque  T * r(angle)  =  cord torque  a * (F0 + k * stretch),   stretch = integral of a d(angle)

T = tendon tension, r = tendon moment arm (free spans, tendon_routes.FREE_SPAN), a = cord's arm over
the back of the joint, F0 = cord pre-tension with the finger straight, k = cord stiffness (N/mm) =
n_strands * E*A / free length. Friction, the finger's weight and the heel stops are ignored (C).

Cord stiffness E*A (force per 100 % stretch) of the real elastic cord is UNKNOWN until it is hung with
weights (test sheet, cord calibration), so everything here is a RATIO to the MCP cord. Free lengths come
from cad/finger_v2 + cad/knuckle_block_v1 (clamp screw to clamp screw).
"""

import math
import os
import sys

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
sys.path.insert(0, _here)
import odin_params as P  # noqa: E402
import tendon_routes as TRT  # noqa: E402

# cord arms over the back of each joint (pin -> cord centre), finger_v1/v2 geometry: groove floor 1.2 mm
# below the back face, 1 mm cord. The heels lift the cord by up to ~1 mm once the joint bends (finger_v1
# README; E): modelled as a ramp over the first 20 deg.
A_MCP0 = 5.5 - (P.RETURN_CORD_D + 0.2) + P.RETURN_CORD_D / 2     # 4.8
A_PIP0 = 6.3 - (P.RETURN_CORD_D + 0.2) + P.RETURN_CORD_D / 2     # 5.6 (both backs are 6.3 above the PIP pin)
HEEL_LIFT, HEEL_RAMP = 1.0, 20.0

# free cord lengths, clamp to clamp (cad/finger_v2, cad/knuckle_block_v1): MCP cord from the block's M3
# anchor (22 mm behind the MCP pin) to the proximal's M2 clamp (12.5 in front); PIP cord from that clamp
# to the distal's M2 clamp (11.5 past the PIP pin, which is 25.4 from the MCP pin)
L_MCP = 22.0 + 12.5
L_PIP = (P.FINGER_L_PROX - 12.5) + 11.5

PINCH = (80.2, 11.3)        # index pose at the pinch (04a --check, params design)
TRIPOD = (90.0, 13.6)


def arm_cord(a0, ang):
    return a0 + HEEL_LIFT * min(ang / HEEL_RAMP, 1.0)


def stretch(a0, ang, n=60):
    x = np.linspace(0.0, ang, n)
    return float(np.trapezoid([arm_cord(a0, v) for v in x], np.radians(x)))


ANG = np.arange(0.0, 90.01, 0.25)
_TAB = {}


def _tables(joint):
    """Per-angle tendon arm, cord arm and cord stretch (computed once)."""
    if joint not in _TAB:
        a0 = A_MCP0 if joint == "mcp" else A_PIP0
        arm = np.array([arm_cord(a0, v) for v in ANG])
        st = np.concatenate([[0.0], np.cumsum(0.5 * (arm[1:] + arm[:-1]) * np.radians(np.diff(ANG)))])
        _TAB[joint] = (np.array([TRT.free_arm(joint, v) for v in ANG]), arm, st)
    return _TAB[joint]


def joint_angle(T, joint, F0, k):
    """Quasi-static angle of one joint at tendon tension T: the first angle where the cord's torque
    catches up with the tendon's (90 = against its stop)."""
    r, a, st = _tables(joint)
    ok = np.nonzero(T * r <= a * (F0 + k * st))[0]
    return float(ANG[ok[0]]) if len(ok) else 90.0


def path(F0m, km, F0p, kp, T_max=6.0, n=1201):
    out = []
    for T in np.linspace(0.0, T_max, n):
        out.append((T, joint_angle(T, "mcp", F0m, km), joint_angle(T, "pip", F0p, kp)))
    return out


def pip_at(path_pts, mcp):
    """PIP angle when the MCP first reaches `mcp` deg on a path (None if it never does)."""
    for T, m, p in path_pts:
        if m >= mcp:
            return p, T
    return None, None


def solve_for_pinch(km=0.10, F0m=0.5, target=PINCH):
    """Search PIP cord stiffness and pre-tension (as ratios to the MCP cord's) that put the index at the
    pinch pose and keep the PIP from leading early (PIP <= 0.2 x MCP up to 60 deg)."""
    best = None
    for kr in np.arange(1.0, 12.01, 0.25):
        for fr in np.arange(0.0, 3.01, 0.25):
            pts = path(F0m, km, F0m * fr, km * kr)
            p80, T80 = pip_at(pts, target[0])
            if p80 is None:
                continue
            p90, _ = pip_at(pts, 89.9)
            early = max((p / m for _, m, p in pts if 10 <= m <= 60), default=0.0)
            err = abs(p80 - target[1]) + 0.5 * abs((p90 or 0) - TRIPOD[1]) + 20 * max(0.0, early - 0.2)
            if best is None or err < best[0]:
                best = (err, kr, fr, p80, p90, T80, early)
    return best


def report():
    sys.stdout.reconfigure(encoding="utf-8")
    print("=" * 92)
    print("PER-JOINT RETURN CORDS (study 13, D-033): closing path vs study 04a's pinch pose")
    print("=" * 92)
    print(f"  cord arms (straight): MCP {A_MCP0:.1f} mm, PIP {A_PIP0:.1f} mm (+{HEEL_LIFT} mm over the heels, E)")
    print(f"  free cord lengths: MCP {L_MCP:.1f} mm, PIP {L_PIP:.1f} mm (ratio {L_MCP / L_PIP:.2f})")
    print(f"  stretch at 90 deg: MCP {stretch(A_MCP0, 90):.1f} mm ({stretch(A_MCP0, 90) / L_MCP * 100:.0f} %), "
          f"PIP {stretch(A_PIP0, 90):.1f} mm ({stretch(A_PIP0, 90) / L_PIP * 100:.0f} %)")
    print(f"  04a target: pinch MCP/PIP {PINCH[0]}/{PINCH[1]} deg, tripod {TRIPOD[0]}/{TRIPOD[1]} deg")
    print()
    km, F0m = 0.10, 0.5        # example MCP cord: 0.10 N/mm (E*A = 3.5 N for 1 strand over 34.5 mm), 0.5 N pre-tension
    print(f"  Example MCP cord k {km} N/mm, pre-tension {F0m} N (absolute values cancel; only the ratios matter)")
    print(f"  {'PIP/MCP stiffness':>18s} {'PIP/MCP pre-tension':>20s} {'PIP at MCP 80':>14s} {'PIP at MCP 90':>14s} "
          f"{'T at MCP 80':>12s}")
    for kr, fr in ((1.0, 1.0), (1.41, 1.0), (2.83, 1.0), (4.4, 1.0), (4.4, 0.0), (2.83, 0.5)):
        pts = path(F0m, km, F0m * fr, km * kr)
        p80, T80 = pip_at(pts, PINCH[0])
        p90, _ = pip_at(pts, 89.9)
        f = (lambda v: f"{v:12.1f}" if v is not None else f"{'never':>12s}")
        print(f"  {kr:18.2f} {fr:20.2f} {f(p80)}   {f(p90)}   {f(T80)} N")
    best = solve_for_pinch(km, F0m)
    if best:
        err, kr, fr, p80, p90, T80, early = best
        print()
        print(f"  BEST FIT: PIP cord {kr:.2f} x the MCP cord's stiffness, {fr:.2f} x its pre-tension -> PIP {p80:.1f} deg "
              f"at MCP 80, {p90:.1f} at MCP 90; PIP/MCP <= {early:.2f} below MCP 60; tendon {T80:.1f} N at MCP 80")
    print()
    print("  What the parts give (stiffness ratio = strands x (cord dia ratio)^2 x MCP length / PIP length):")
    for label, n, dp, dm in (("1 x 1.0 PIP, 1.0 MCP", 1, 1.0, 1.0), ("2 x 1.0 PIP, 1.0 MCP", 2, 1.0, 1.0),
                             ("1 x 1.0 PIP, 0.8 MCP", 1, 1.0, 0.8), ("2 x 1.0 PIP, 0.8 MCP", 2, 1.0, 0.8),
                             ("2 x 1.2 PIP, 1.0 MCP", 2, 1.2, 1.0), ("2 x 1.2 PIP, 0.8 MCP", 2, 1.2, 0.8),
                             ("2 x 1.0 PIP, 0.6 MCP", 2, 1.0, 0.6)):
        r = n * (dp / dm) ** 2 * L_MCP / L_PIP
        print(f"    {label:24s} -> {r:4.2f}")
    print("  Fine tuning on the bench: pre-tension at each clamp (MCP at the block's M3, PIP at the distal's M2).")
    # how much grip the cords cost at the pinch pose (tendon tension at the pinch vs the 30 N reaching the finger)
    print()
    print("  Cord cost: the tendon tension needed just to reach the pinch pose is what the cords take from the grip.")
    print(f"  With the example MCP cord it is {T80:.1f} N of the ~{P.TENDON_PULL_FINGER:.0f} N reaching the finger "
          f"({T80 / P.TENDON_PULL_FINGER * 100:.0f} %; study 03 budget 10-15 %). Scale both cords to match the measured E*A.")


if __name__ == "__main__":
    report()
