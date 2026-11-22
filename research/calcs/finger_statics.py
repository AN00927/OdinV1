"""Finger statics, tendon travel and tendon friction for the Phase 1 trade studies.

Run from the repo root:  python -I research/calcs/finger_statics.py
Output: printed tables (copy into research/trade-studies/*.md). No files written.

Everything here is a first-pass planar (2-D) model for comparing concepts, not a
final sizing. Inputs marked ASSUMED are placeholders until Phase 2 fixes them.

Model
-----
* A finger is a planar chain of rigid links joined by revolute (pin-like) joints.
* One flexor tendon runs along the palm side. At joint i it sits a fixed distance
  r_i (the moment arm) from the joint axis, so tendon tension T makes joint
  torque tau_i = T * r_i (minus any return-spring torque).
* External contact forces F act on the links. Static balance: tau = J^T F, where
  J is the contact Jacobian. With N free joints and one point contact (normal +
  friction = 2 unknowns), the problem is only determinate when N = 2. With N = 3
  and one fingertip contact it is over-determined: the finger cannot balance and
  keeps moving (usually the last joint curls or snaps straight) until a joint stop
  is reached. That is the main argument for a fixed (pre-curled) DIP joint.
* Friction along the tendon path uses the capstan equation
  T_out = T_in * exp(-mu * theta), theta = total wrap angle in radians.
"""

import math

import numpy as np

DEG = math.pi / 180


# ---------------------------------------------------------------- kinematics
def chain_points(lengths, angles_deg, base=(0.0, 0.0), base_angle_deg=0.0):
    """Joint positions of a planar chain. Angles are flexion (positive = curl
    toward the palm, which is -y here; the finger points along +x when straight)."""
    pts = [np.array(base, dtype=float)]
    heading = base_angle_deg * DEG
    for L, a in zip(lengths, angles_deg):
        heading -= a * DEG
        pts.append(pts[-1] + L * np.array([math.cos(heading), math.sin(heading)]))
    return pts, heading


def jacobian_at(joints, point):
    """2xN planar Jacobian of a contact point w.r.t. joint rotations (flexion = -z)."""
    cols = []
    for j in joints:
        d = point - j
        # rotation about -z (flexion): v = (-z) x d = (d_y, -d_x)
        cols.append([d[1], -d[0]])
    return np.array(cols).T  # shape (2, N)


def tip_pinch(lengths, angles_deg, r_mm, T, spring_Nmm=None, mu=0.6):
    """Fingertip pinch with a 2-joint finger (MCP, PIP; distal unit rigid).

    Contact at the end of the last link, normal pointing perpendicular to that
    link toward the palm side. Returns the contact force the finger can push
    with (normal, tangential) and whether the tangential part fits in the
    friction cone (|Ft| <= mu*Fn)."""
    pts, heading = chain_points(lengths, angles_deg)
    joints, tip = pts[:-1], pts[-1]
    J = jacobian_at(joints, tip)
    tau = np.array([T * r for r in r_mm])
    if spring_Nmm is not None:
        tau = tau - np.array(spring_Nmm)
    # Force the finger applies ON the object: tau = J^T F
    F = np.linalg.solve(J.T, tau)
    # Decompose relative to the pad: normal is the link's palm-side normal
    t_hat = np.array([math.cos(heading), math.sin(heading)])   # along the link
    n_hat = np.array([math.sin(heading), -math.cos(heading)])  # palm side
    Fn, Ft = F @ n_hat, F @ t_hat
    return Fn, Ft, abs(Ft) <= mu * Fn


def tip_force_lever_only(lengths, angles_deg, r_mcp, T):
    """Pessimistic estimate used in the earlier spec: F = T*r_MCP / d, where d is
    the distance from the MCP to the tip (straight-line)."""
    pts, _ = chain_points(lengths, angles_deg)
    d = np.linalg.norm(pts[-1] - pts[0])
    return T * r_mcp / d, d


# ---------------------------------------------------------------- tendon travel
def tendon_excursion(r_mm, rom_deg):
    return sum(r * a * DEG for r, a in zip(r_mm, rom_deg))


# ---------------------------------------------------------------- friction
def capstan_eff(mu, wrap_deg):
    return math.exp(-mu * wrap_deg * DEG)


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print("=" * 78)
    print("1. TENDON TRAVEL (excursion) for full flexion")
    print("=" * 78)
    cases = {
        "3 free joints, r = 7/5/4 mm, ROM 90/100/80 deg (earlier spec)": ([7, 5, 4], [90, 100, 80]),
        "2 joints (DIP fixed), r = 7/5 mm, ROM 90/100 deg": ([7, 5], [90, 100]),
        "2 joints (DIP fixed), r = 6/5 mm, ROM 85/95 deg": ([6, 5], [85, 95]),
        "2 joints (DIP fixed), r = 8/6 mm, ROM 90/100 deg": ([8, 6], [90, 100]),
        "Thumb 2 joints, r = 7/5 mm, ROM 60/80 deg": ([7, 5], [60, 80]),
    }
    for name, (r, rom) in cases.items():
        print(f"  {name:66s} {tendon_excursion(r, rom):5.1f} mm")

    print()
    print("=" * 78)
    print("2. FINGERTIP PINCH FORCE vs TENDON TENSION (2-joint finger, DIP fixed)")
    print("=" * 78)
    # ASSUMED geometry: proximal link MCP->PIP 26 mm; distal unit PIP->tip pad
    # 44 mm effective (middle 22 + fixed DIP + distal pad), pre-curled so the pad
    # faces the thumb. Pinch pose: MCP 35 deg, PIP 40 deg (index meeting thumb).
    lengths = [26.0, 44.0]
    pose = [35.0, 40.0]
    for r in ([7, 5], [6, 5], [8, 6]):
        print(f"  moment arms MCP/PIP = {r[0]}/{r[1]} mm, pose MCP {pose[0]} / PIP {pose[1]} deg")
        for T in (20, 30, 40, 50):
            Fn, Ft, ok = tip_pinch(lengths, pose, r, T)
            lev, d = tip_force_lever_only(lengths, pose, r[0], T)
            print(f"    T = {T:3d} N -> tip normal {Fn:5.2f} N, tangential {Ft:+5.2f} N"
                  f" ({'holds with mu 0.6' if ok else 'SLIPS / rolls at mu 0.6'});"
                  f" lever-only estimate {lev:4.2f} N (d = {d:4.1f} mm)")
    print("  Note: tangential = force along the distal link (+ = toward the tip).")
    print("  With the DIP fixed, the normal force is set by the PIP alone:")
    print("  Fn = T * r_PIP / L_distal (it does not change with pose). The MCP sets")
    print("  the sideways push; if |Ft| > mu*Fn the pad slides. Joint springs")
    print("  subtract a little (not included).")

    print()
    print("  Sensitivity to pose (r = 7/5 mm, T = 30 N):")
    for mcp, pip in ((20, 30), (35, 40), (45, 55), (60, 60)):
        Fn, Ft, ok = tip_pinch(lengths, [mcp, pip], [7, 5], 30)
        print(f"    MCP {mcp:2d} / PIP {pip:2d} deg -> Fn {Fn:5.2f} N, Ft {Ft:+5.2f} N {'ok' if ok else 'slips'}")

    print()
    print("  Why 3 free joints is a problem: with one tip contact, tau = J^T F has")
    print("  3 equations and 2 unknowns. Least-squares residual shows the torque the")
    print("  joints cannot balance (it makes the finger keep moving):")
    L3, pose3, r3 = [26.0, 22.0, 22.0], [35.0, 30.0, 15.0], [7, 5, 4]
    pts, _ = chain_points(L3, pose3)
    J = jacobian_at(pts[:-1], pts[-1])
    tau = np.array([30 * r for r in r3])
    F, res, *_ = np.linalg.lstsq(J.T, tau, rcond=None)
    unbalanced = tau - J.T @ F
    print(f"    T = 30 N, r = 7/5/4: unbalanced joint torques (N*mm) = {np.round(unbalanced, 1)}")

    print()
    print("=" * 78)
    print("3. POWER GRASP (cylinder) - force per finger, 2 contacts")
    print("=" * 78)
    # Contacts at mid proximal link (d1 from MCP) and on the distal unit (d2 from PIP).
    for r in ([7, 5], [8, 6]):
        for T in (20, 30, 40):
            d1, d2 = 13.0, 18.0
            F2 = T * r[1] / d2            # PIP balance (contact 2 only acts past PIP)
            # MCP balance: F1*d1 + F2*(lever of contact 2 about MCP). Pose ~ MCP 50, PIP 70.
            pts, heading = chain_points([26.0, d2], [50, 70])
            n2 = np.array([math.sin(heading), -math.cos(heading)])
            dv = pts[2] - pts[0]
            lever2 = abs(dv[0] * n2[1] - dv[1] * n2[0])
            F1 = (T * r[0] - F2 * lever2) / d1
            print(f"  r {r[0]}/{r[1]} mm, T {T} N: proximal {F1:5.2f} N + distal {F2:5.2f} N"
                  f" = {F1 + F2:5.2f} N per finger -> x4 fingers = {4 * (F1 + F2):5.1f} N")
    print("  (A negative proximal force would mean the proximal link lifts off.)")
    print("  Holding a 0.5 kg bottle: weight 4.9 N; with pad friction mu = 0.5 the")
    print("  hand needs >= 9.8 N total squeeze, x2 safety = ~20 N. Target 25 N.")

    print()
    print("=" * 78)
    print("4. TENDON FRICTION along the path (capstan equation)")
    print("=" * 78)
    # mu values ASSUMED until research/mechanics_materials_literature.md confirms.
    mus = {"UHMWPE on PTFE tube (assume 0.10)": 0.10,
           "UHMWPE on smooth printed PLA (assume 0.20)": 0.20,
           "over a ball-bearing pulley (equiv. ~0.01)": 0.01}
    routes = {
        "Finger only, fully flexed (wrap ~ MCP 90 + PIP 100)": 190,
        "Palm motor, axial + 90 deg idler turn (bearing)": 0,  # idler counted separately
        "Palm motor, transverse (tangential, no turn)": 15,
        "Forearm motor, straight sheath through fixed wrist + fan-out": 35,
        "Forearm motor, sheath with one 90 deg bend": 90,
    }
    for rname, wrap in routes.items():
        effs = ", ".join(f"{capstan_eff(m, wrap) * 100:5.1f}%" for m in mus.values())
        print(f"  {rname:60s} wrap {wrap:3d} deg -> {effs}")
    print("  columns: " + " | ".join(mus.keys()))
    print("  Joint wrap is shared by every layout; only the path between the motor and")
    print("  the knuckle differs. The finger-joint guides should be smooth (PTFE sleeve")
    print("  or polished steel pin) because they carry the biggest wrap angle.")

    print()
    print("=" * 78)
    print("5. SPOOL / ACTUATOR REQUIREMENT (per finger)")
    print("=" * 78)
    for travel in (20, 25):
        for rs in (3.0, 4.0, 5.0):
            turns = travel / (2 * math.pi * rs)
            for T in (30, 40):
                torque = T * rs / 1000  # N*m
                print(f"  travel {travel} mm, spool radius {rs} mm: {turns:4.2f} turns;"
                      f" T {T} N needs {torque:5.3f} N*m = {torque / 0.0980665:4.2f} kg*cm"
                      f" at the spool (before friction)")
    print("  Close in 0.7 s => output speed = turns/0.7 s * 60 rpm.")
    for rs in (3.0, 4.0, 5.0):
        rpm = 25 / (2 * math.pi * rs) / 0.7 * 60
        print(f"    spool r {rs} mm, 25 mm in 0.7 s -> {rpm:4.0f} rpm under load")

    print()
    print("=" * 78)
    print("6. TPU FLEXURE STRAIN (uniform bending: strain = t * theta / (2 L))")
    print("=" * 78)
    for t, L, th in ((1.4, 7, 90), (1.0, 7, 90), (1.0, 10, 90), (0.8, 10, 100), (1.2, 12, 100)):
        eps = t * th * DEG / (2 * L)
        print(f"  t {t} mm, L {L} mm, bend {th} deg -> surface strain {eps * 100:4.1f} %")




# ---------------------------------------------------------------- section 7
def section_fit(depth, pin_d, pin_clear, pin_offset, wall_pin, wall_palm, chan_d, cord_d):
    """Cross-section check at a joint (all mm). y = 0 is the finger's mid-depth,
    + toward the back (dorsal). The pin sits pin_offset dorsal of centre.
    Returns (palmar tendon moment arm, dorsal return-cord moment arm, dorsal wall over the pin)."""
    half = depth / 2.0
    pin_r = (pin_d + pin_clear) / 2.0
    wall_over_pin = half - (pin_offset + pin_r)            # material between pin hole and back surface
    tendon_y = -(half - wall_palm - chan_d / 2.0)          # tendon centre in its liner/channel
    r_palm = pin_offset - tendon_y
    r_back = (half - pin_offset) + cord_d / 2.0            # cord lying on the rounded back of the knuckle
    return r_palm, r_back, wall_over_pin


def section7():
    print()
    print("=" * 78)
    print("7. JOINT CROSS-SECTION FIT (can the moment arms fit inside the finger?)")
    print("=" * 78)
    print("  Assumed: Ø3 mm pin + 0.2 clearance; tendon in a 2 mm OD PTFE liner with 1.2 mm palm wall;")
    print("  1 mm elastic return cord over the back; need ≥ 1.6 mm (4 perimeters) of wall over the pin.")
    for name, depth in (("MCP (15.2 mm deep)", 15.2), ("PIP (14.0 mm deep)", 14.0), ("PIP (13.0 mm deep)", 13.0)):
        for off in (0.0, 1.0, 2.0, 3.0):
            rp, rb, w = section_fit(depth, 3.0, 0.2, off, 1.6, 1.2, 2.0, 1.0)
            ok = "ok" if w >= 1.6 else "WALL TOO THIN"
            print(f"  {name:20s} pin {off:3.1f} mm dorsal -> tendon arm {rp:4.1f} mm, return-cord arm {rb:4.1f} mm,"
                  f" wall over pin {w:3.1f} mm {ok}")
    print("  Targets: MCP tendon arm 7-8 mm, PIP 5-6 mm (section 2).")


if __name__ == "__main__":
    main()
    section7()
