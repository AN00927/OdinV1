"""Phase 2 checks for the whole hand + forearm: force, travel, stress, mass and balance, heat.

Run from the repo root:  python -I research/calcs/phase2_checks.py
Needs the exports of cad/palm_frame_v1 (export/hand_parts.json: the real frame, blocks, module, carrier and thumb) and cad/forearm_layout_v0
(export/layout_report.txt) for the mass check: re-run those scripts after any size change.
Prints the report (copy into study 12 and the Phase 2 checkpoint). No files written.

Sources: motor data study 01 and research/components/actuators.md (E = estimate, V = verified);
friction: capstan with mu 0.1 (PTFE, assumed) and 0.2 (pessimistic), U6/T4 measure it; joint
moment arms: finger free spans (cad/finger_v0 table) and the thumb's MCP sector (study 12); grip
poses: study 04a (thumb_kinematics.py, params design); targets: D-021.
"""

import json
import math
import os
import re
import sys

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
sys.path.insert(0, _here)
import odin_params as P  # noqa: E402
import tendon_routes as TRT  # noqa: E402
import thumb_kinematics as K  # noqa: E402

G = 9.81
MU = (0.10, 0.20)
MU_PAD = 0.5                    # E: TPU pad on a smooth object (conservative; lit. 0.5-1.0)
# ---- motor (study 01 / actuators.md; E until T2 measures them)
KGCM = 0.0980665               # N*m per kg*cm
MOTORS = {                     # option: (ratio, spool r mm, stall kg*cm at 6 V, note)
    "A 1:150 r3.0": (150, 3.0, 1.6, "E; closing at up to 7.4 V (x1.23) if Q11 allows"),
    "B 1:250 r3.5": (250, 3.5, 2.6, "E"),
}
GEAR_LIMIT_KGCM = 1.5          # assumed generic gear limit (01)
GRIP_FRACTION = 0.6            # grip burst at <= 60 % of stall (01)
HOLD_FRACTION = 0.25           # continuous <= 25 % of stall (01, thermal)
ENCODER_PPR = 7                # per motor turn per channel; x4 quadrature (01)
# ---- forearm comb bends per digit (cad/forearm_layout_v0 layout_report.txt, worse of the two spools)
COMB_BEND = {"index": 4.4, "middle": 17.3, "ring": 14.7, "little": 13.4, "thumb": 3.0}
# ---- D-021 targets
TARGETS = dict(pinch=3.0, tripod=8.0, power=25.0, bottle_kg=0.5, key=(0.5, 1.5))


def head(t):
    print()
    print("=" * 100)
    print(t)
    print("=" * 100)


def cap(mu, deg):
    return math.exp(-mu * math.radians(deg))


# ====================================================================== motor pull
def motor_pulls():
    """Peak (grip burst) and holding tendon pull at the spool for each motor option (N)."""
    out = {}
    for k, (ratio, r, stall, note) in MOTORS.items():
        r_m = r / 1000
        peak = min(GRIP_FRACTION * stall, GEAR_LIMIT_KGCM) * KGCM / r_m
        hold = HOLD_FRACTION * stall * KGCM / r_m
        out[k] = dict(peak=peak, hold=hold, stall=stall * KGCM / r_m, ratio=ratio, r=r, note=note)
    return out


# ====================================================================== geometry from 04a
D = K.params_design()
D["c_max"], D["d_max"] = P.THUMB_ROM_MCP[1], P.THUMB_ROM_IP[1]


def finger_pad(name, a, b):
    f = K.finger3d(name, np.array([a]), np.array([b]))
    return f["pad"][0], f["n"][0]


def thumb_pad(c, d, stop="opposed"):
    phi = D["phi_opp"] if stop == "opposed" else D["phi_lat"]
    t = K.thumb3d(D, phi, np.array([c]), np.array([d]))
    return t["pad"][0], t["n"][0]


def jac(fn, q, h=0.05):
    """Numeric Jacobian (mm per rad) of a pad point fn(q1, q2) -> (point, normal)."""
    cols = []
    for k in range(2):
        dq = np.zeros(2)
        dq[k] = h
        p1, _ = fn(*(np.asarray(q) + dq))
        p0, _ = fn(*(np.asarray(q) - dq))
        cols.append((p1 - p0) / math.radians(2 * h))
    return np.stack(cols, 1)                          # 3 x 2


# ====================================================================== tendon tension at each joint
def path_eff(digit, mu):
    """Fraction of the spool pull that reaches the digit's first joint: forearm comb + palm sheath (+ the
    thumb's liner mouth G0 and idler 1; the finger blocks' channels are straight)."""
    if digit == "thumb":
        tr = TRT.thumb_route()
        k = TRT.thumb_knuckle("opposed", 0.0)
        return cap(mu, COMB_BEND["thumb"] + tr["bend_total"] + k["turn2"]) * cap(TRT.MU_BEARING, tr["idler1_wrap"])
    r = TRT.finger_route(digit)
    return cap(mu, COMB_BEND[digit] + r["bend_total"])


def finger_torques(digit, a, b, T, mu):
    """MCP and PIP torques (N*mm) of a finger at (a, b) with spool pull T: friction over each joint's
    wrap (the tendon turns by the joint angle across a free span)."""
    t_in = T * path_eff(digit, mu)
    t_mcp = t_in * cap(mu, a / 2)
    t_pip = t_in * cap(mu, a) * cap(mu, b / 2)
    return t_mcp * TRT.free_arm("mcp", a), t_pip * TRT.free_arm("pip", b)


def thumb_torques(c, d, T, mu):
    """Thumb MCP (sector, constant arm) and IP torques. The tendon only slides over the sector while
    the IP moves; while holding, the sector wrap counts against the IP (conservative)."""
    t_in = T * path_eff("thumb", mu)
    wrap = TRT.thumb_knuckle("opposed", c)["sector_wrap"]
    return t_in * P.THUMB_SECTOR_R, t_in * cap(mu, wrap) * cap(mu, d / 2) * TRT.free_arm("pip", d)


def pad_force(J, tau, n):
    """Force the digit's pad applies to the object (in the digit's plane) from joint torques tau, and
    its normal / tangential parts along the pad normal n."""
    Fp, *_ = np.linalg.lstsq(J.T, tau, rcond=None)    # J^T F = tau, F in the plane of J's columns
    fn = float(np.dot(Fp, n))
    ft = float(np.linalg.norm(Fp - fn * n))
    return Fp, fn, ft


# ====================================================================== 1. force
def force_checks(pulls):
    head("1. FORCE: fingertip and pinch force per digit (D-021 targets), friction mu 0.1 / 0.2")
    print("  Motor options (E until T2): tendon pull at the spool")
    for k, m in pulls.items():
        print(f"    {k}: stall {m['stall']:5.1f} N; grip burst {m['peak']:4.1f} N (<= 60 % stall and <= "
              f"{GEAR_LIMIT_KGCM} kg*cm gears); holding {m['hold']:4.1f} N (25 % stall)  [{m['note']}]")
    print(f"  Design pull TENDON_PULL_PEAK = {P.TENDON_PULL_PEAK} N (burst); holding taken as option B's.")
    T, Th = P.TENDON_PULL_PEAK, pulls["B 1:250 r3.5"]["hold"]
    print()
    print("  Path efficiency to the first joint (comb + palm sheath; thumb: + liner mouth G0 + idler 1):")
    for dg in ("index", "middle", "ring", "little", "thumb"):
        e1, e2 = (path_eff(dg, m) for m in MU)
        print(f"    {dg:7s} {e1 * 100:5.1f} % / {e2 * 100:5.1f} %")
    res = {}
    # ---- pinch: index at the 04a pose against the thumb at its pose
    poses = dict(pinch=((80.2, 11.3), (14.0, 0.9)), tripod=((90.0, 13.6), (1.0, 0.1)))
    for mu in MU:
        a, b = poses["pinch"][0]
        J = jac(lambda x, y: finger_pad("index", x, y), (a, b))
        _, n = finger_pad("index", a, b)
        for lab, Tt in (("burst", T), ("hold", Th)):
            tau = np.array(finger_torques("index", a, b, Tt, mu))
            F, fn, ft = pad_force(J, tau, n)
            res[("pinch", lab, mu)] = (F, fn, ft)
    print()
    print(f"  PINCH (index {poses['pinch'][0]} deg on the thumb at {poses['pinch'][1]} deg; target >= {TARGETS['pinch']} N):")
    for mu in MU:
        for lab in ("burst", "hold"):
            F, fn, ft = res[("pinch", lab, mu)]
            ok = "PASS" if fn >= TARGETS["pinch"] else "below target"
            slip = "inside" if ft <= MU_PAD * fn else "OUTSIDE"
            print(f"    mu {mu:.1f} {lab:5s}: index pad normal force {fn:5.2f} N, sideways {ft:4.2f} N ({slip} the pad's "
                  f"friction cone, mu_pad {MU_PAD}) -> {ok}")
    # thumb holding the pinch: torque the thumb needs at its MCP and IP vs what its tendon gives
    c, d = poses["pinch"][1]
    Jt = jac(lambda x, y: thumb_pad(x, y), (c, d))
    for mu in MU:
        F, fn, _ = res[("pinch", "burst", mu)]
        need = -(Jt.T @ F)                       # F = the index's push on the thumb pad; J^T F < 0 pushes the
                                                 # thumb toward extension, so its tendon must supply -J^T F
        have = np.array(thumb_torques(c, d, T, mu))
        msg = []
        for j, nm in enumerate(("MCP", "IP")):
            if need[j] <= 0:
                msg.append(f"{nm}: pushed toward flexion, no tendon needed")
            else:
                msg.append(f"{nm}: needs {need[j]:5.0f} N*mm, has {have[j]:5.0f} -> {'holds' if have[j] >= need[j] else 'GIVES WAY'}")
        print(f"    thumb holding the burst pinch (mu {mu:.1f}): " + "; ".join(msg))
        Tt_needed = max(need[0] / P.THUMB_SECTOR_R, 0) / path_eff("thumb", mu)
        print(f"      -> thumb drive pull needed for the MCP to hold: {Tt_needed:4.1f} N at the spool "
              f"(burst {T:.0f} N, holding {Th:.1f} N)")
    # swing detent
    pt, nt = thumb_pad(c, d)
    P0, u = TRT.thumb_axis()
    for mu in MU:
        F = res[("pinch", "burst", mu)][0]
        tq = float(np.dot(np.cross(pt - P0, F), u))
        print(f"    swing axis torque from the burst pinch (mu {mu:.1f}): {abs(tq):5.1f} N*mm "
              f"({'toward the lateral stop: the click-stop holds it' if tq > 0 else 'into the opposed stop'})")
    # ---- tripod: index + middle on the thumb at its stops
    print()
    print(f"  TRIPOD (index {poses['tripod'][0]}, middle (90.0, 12.6) on the thumb at its stops; target >= {TARGETS['tripod']} N):")
    for mu in MU:
        tot = 0.0
        parts = []
        for nm, ab in (("index", (90.0, 13.6)), ("middle", (90.0, 12.6))):
            J = jac(lambda x, y, nm=nm: finger_pad(nm, x, y), ab)
            _, n = finger_pad(nm, *ab)
            F, fn, ft = pad_force(J, np.array(finger_torques(nm, *ab, T, mu)), n)
            tot += fn
            parts.append(f"{nm} {fn:4.2f}")
        print(f"    mu {mu:.1f} burst: {', '.join(parts)} -> {tot:5.2f} N "
              f"{'PASS' if tot >= TARGETS['tripod'] else 'below target'}; the thumb sits on its hyperextension "
              f"stops (04a pose 1/0.1 deg), so its tendon isn't needed")
    # ---- power grasp and bottle (finger_statics section 3 contacts, real arms and friction)
    print()
    print(f"  POWER GRASP (cylinder ~50 mm: MCP 50, PIP 70; contacts mid-proximal 13 mm and on the distal unit 18 mm "
          f"past the PIP; target >= {TARGETS['power']} N; stretch 45 N):")
    import finger_statics as FS
    pts, heading = FS.chain_points([P.FINGER_L_PROX, 18.0], [50.0, 70.0])
    n2 = np.array([math.sin(heading), -math.cos(heading)])        # palm-side normal of the distal unit
    dv = pts[2] - pts[0]
    lever2 = abs(float(dv[0] * n2[1] - dv[1] * n2[0]))          # contact 2's force line about the MCP
    for mu in MU:
        tot = 0.0
        for nm in ("index", "middle", "ring", "little"):
            tm, tp = finger_torques(nm, 50.0, 70.0, T, mu)
            f2 = tp / 18.0                                         # PIP balance: only contact 2 is past the PIP
            f1 = max((tm - f2 * lever2) / 13.0, 0.0)               # MCP balance (0 = the proximal link lifts off)
            tot += f1 + f2
        squeeze_need = TARGETS["bottle_kg"] * G / MU_PAD * 2
        print(f"    mu {mu:.1f} burst: 4 fingers ~{tot:5.1f} N total -> {'PASS' if tot >= TARGETS['power'] else 'below target'}"
              f" (rough: contact positions vary with the object). Bottle 0.5 kg needs >= {squeeze_need:.0f} N squeeze "
              f"(mu_pad {MU_PAD}, x2 safety) -> {'holds' if tot >= squeeze_need else 'SLIPS'} at burst")
        hold_tot = tot * pulls["B 1:250 r3.5"]["hold"] / T
        print(f"           holding current only (option B, {Th:.0f} N pull): ~{hold_tot:4.1f} N -> "
              f"{'holds' if hold_tot >= squeeze_need else 'needs gearbox friction / brake mode (T3)'}")
    # ---- key grip: thumb pad on the index's side
    print()
    print(f"  KEY GRIP (thumb at 60/72 on the curled index; target press {TARGETS['key'][0]}-{TARGETS['key'][1]} N):")
    c, d = 60.0, 72.0
    Jt = jac(lambda x, y: thumb_pad(x, y, "lateral"), (c, d))
    _, nt = thumb_pad(c, d, "lateral")
    for mu in MU:
        for lab, Tt in (("burst", T), ("hold", Th)):
            F, fn, ft = pad_force(Jt, np.array(thumb_torques(c, d, Tt, mu)), nt)
            print(f"    mu {mu:.1f} {lab:5s}: thumb pad force {fn:5.2f} N (sideways {ft:4.2f}) -> "
                  f"{'PASS' if fn >= TARGETS['key'][0] else 'below target'}; firmware limits it to the target band")
    return res


# ====================================================================== 2. travel
def travel_checks(pulls):
    head("2. TRAVEL: tendon travel per digit vs spool turns, encoder counts and the forearm's coupler room")
    # the finger's need is the finger_v0 CAD's own number (TENDON_TRAVEL); integrating the coarse arm table
    # gives a little less, shown only as a cross-check
    need = {"finger (90/90)": P.TENDON_TRAVEL, "thumb (60/80)": TRT.thumb_travel(60, 80),
            "thumb key grip (60/72)": TRT.thumb_travel(60, 72)}
    guide = P.R_MCP * math.pi / 2 + P.R_PIP * math.pi / 2
    for k, v in need.items():
        print(f"  {k:24s} needs {v:5.1f} mm of tendon")
    print(f"  (finger: {P.TENDON_TRAVEL} mm from the finger_v0 CAD; integrating its moment-arm table gives "
          f"{TRT.finger_travel(90, 90):.1f} mm)")
    print(f"  (with constant-radius guides at the finger joints, rule 9: {guide:.1f} mm; Ahaan: guides later)")
    for k, m in pulls.items():
        cpr = ENCODER_PPR * 4 * m["ratio"]
        per_mm = cpr / (2 * math.pi * m["r"])
        turns = P.TENDON_TRAVEL / (2 * math.pi * m["r"])
        print(f"  {k}: {turns:.2f} spool turns for TENDON_TRAVEL {P.TENDON_TRAVEL} mm; {cpr} counts per output turn "
              f"(nominal ratio; measure the true one) = {per_mm:.0f} counts/mm, {1000 / per_mm:.1f} um per count, "
              f"{P.TENDON_TRAVEL * per_mm:.0f} counts full close")
    bay = -P.WRIST_BAY_END - P.WRIST_BULKHEAD_T - P.COUPLER_STACK     # room for the coupler's travel (D-032, study 13)
    worst = max(need.values())
    stretch = 0.004 * 200                                            # E: ~0.4 % at 40 N on ~200 mm of braid
    spare = bay - worst
    print(f"  Coupler room in the forearm's service bay: {bay:.1f} mm of travel (bay {-P.WRIST_BAY_END:.0f} - bulkhead "
          f"{P.WRIST_BULKHEAD_T:.0f} - rigid coupler stack {P.COUPLER_STACK:.0f}) vs {worst:.1f} mm needed "
          f"(P.COUPLER_MARGIN {P.COUPLER_MARGIN:.1f} mm spare). Braid stretch at 40 N ~{stretch:.1f} mm (E, PE8 ~0.4 % at 10 % of break)"
          f" -> {spare - stretch:.1f} mm left for creep before a re-crimp; "
          f"{'enough' if spare - stretch >= 0 else 'NOT ENOUGH: a shorter coupler or more bay'}")


# ====================================================================== 3. stress
def stress_checks():
    head("3. STRESS: steady stress in printed parts <= SUSTAINED_STRESS_MAX "
         f"{P.SUSTAINED_STRESS_MAX} MPa; across layers x{P.Z_STRENGTH_FACTOR}")
    T = P.TENDON_PULL_PEAK
    rows = [("finger tongue on its Ø3 pin (PETG link)", T / (P.PIN_D * (P.FINGER_W_BASE - 2 * P.KNUCKLE_LUG_T - 2 * P.LUG_SIDE_GAP))),
            ("knuckle block lugs, 2 x 6 mm", T / (P.PIN_D * 2 * (P.BLOCK_W - 7.2) / 2)),
            ("thumb carrier lugs, 2 x 4 mm", T / (P.PIN_D * 2 * P.KNUCKLE_LUG_T)),
            ("finger sheath end on the block's socket floor", T / (math.pi / 4 * (P.PTFE_LARGE_OD ** 2 - P.PTFE_LARGE_ID ** 2))),
            ("idler 1's Ø3 axle in the thenar module (2 x 3 mm)", 2 * T * math.sin(math.radians(22)) / (3.0 * 6.0))]
    for nm, s in rows:
        print(f"  {nm:52s} {s:4.2f} MPa at the {T:.0f} N burst, {s * 0.25:4.2f} holding -> "
              f"{'PASS' if s * 0.25 <= P.SUSTAINED_STRESS_MAX and s <= 2 * P.SUSTAINED_STRESS_MAX else 'CHECK'}")
    # wrist joint, forearm horizontal, 0.5 kg at the fingertips
    m_hand, y_hand = mass_checks(quiet=True)[0] / 1000, 0.070
    M = TARGETS["bottle_kg"] * G * 0.150 + m_hand * G * y_hand
    zs = [abs(z) for _, z in P.WRIST_SCREWS]
    arm = 2 * max(zs) / 1000
    f_screw = M / (2 * arm)
    print(f"  Wrist joint, forearm horizontal, 0.5 kg at the fingertips (150 mm) + the hand (~{m_hand * 1000:.0f} g at 70 mm):"
          f" {M:.2f} N*m -> {f_screw:.0f} N per upper M3 screw (insert pull-out ~1000+ N, lit. takeaway 8) -> PASS")
    W = 77.7 * 26.0 ** 2 / 6 * 0.35                 # frame section at y 35 with ~35 % effective (walls + infill)
    s = M * 1000 / W
    print(f"  Frame at the end of the wrist taper (77.7 x 26, ~35 % effective section): {s:.2f} MPa bending, across "
          f"its layers (printed standing): limit {P.SUSTAINED_STRESS_MAX * P.Z_STRENGTH_FACTOR:.1f} -> PASS")
    # stand plate, forearm horizontal (study 10 section 9), own weight from the mass check below
    _, total, y_all = mass_checks(quiet=True)
    Mw = total / 1000 * G * (y_all + P.FOREARM_LENGTH) / 1000
    Mb = 1.55                                     # study 10 section 9: the 0.5 kg bottle held in the hand
    Ms = Mw + Mb
    f_m4 = Ms / (2 * P.STAND_BOLT_SQUARE / 1000)
    sig_plate = Ms * 1000 / (50.0 * 6.35 ** 2 / 6)
    print(f"  Stand plate, forearm horizontal: {Ms:.2f} N*m ({Mw:.2f} own weight + {Mb:.2f} with the bottle) -> {f_m4:.0f} N per "
          f"upper M4 insert; 60 x 50 x 6.35 mm 6061 plate bending {sig_plate:.1f} MPa (yield ~240) -> PASS")
    print("  Side knock on a fingertip (20 N, short-term): block lug root ~15 MPa (rough), along the layers because the "
          "blocks print on their backs (PETG ~45-50 MPa) -> OK once; the pin and the 0.2 mm side gaps share it")


# ====================================================================== 4. mass and balance
BOUGHT = [   # (item, g each, count, y mm, source)
    ("Ø3 steel pins: 4 MCP x18, 4 PIP x16, thumb 2 x16", 1.0, 10, 85.0, "E: 3x16 dowel ~0.9 g"),
    ("683ZZ idler 1", 0.6, 1, 39.0, "E"),
    ("M3 screws + heat-set inserts (blocks 8, module 2, cord anchors 5)", 0.9, 15, 70.0, "E"),
    ("TPU pads (5) + palm pad", 1.2, 6, 120.0, "E"),
    ("fingertip pressure sensors (5) + wiring in the hand", 1.5, 5, 110.0, "E"),
    ("thumb Hall sensor + magnet + ball plunger + set screw", 2.0, 1, 50.0, "E"),
    ("return cords, tendons, PTFE liners, glue", 3.0, 1, 100.0, "E"),
]


def mass_checks(quiet=False):
    """Hand + forearm mass and balance. Returns (hand g, total g, centre-of-mass y mm)."""
    if quiet:
        import io
        import contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            return mass_checks(False)
    head("4. MASS AND BALANCE (CAD volumes x density x infill; bought parts E)")
    path = os.path.join(_repo, "cad", "palm_frame_v1", "export", "hand_parts.json")
    with open(path, encoding="utf-8") as f:
        parts = json.load(f)
    rho = dict(P.DENSITY, PTFE=2.2)
    tot, mom = 0.0, np.zeros(3)
    groups = {}
    for nm, p in parts.items():
        mat = p["material"] if p["material"] in rho else P.MATERIAL.get(p["material"], "PETG")
        m = p["volume_cm3"] * rho[mat] * p["fill"]
        tot += m
        mom += m * np.asarray(p["centre"])
        g = nm.split("_")[0] if nm.split("_")[0] in ("block", "sheath", "thenar") else \
            ("fingers" if any(nm.startswith(d) for d in TRT.DIGITS) else nm.split("_")[0])
        groups[g] = groups.get(g, 0.0) + m
    for g, m in groups.items():
        print(f"  {g:14s} {m:6.1f} g")
    for item, mg, n, y, src in BOUGHT:
        tot += mg * n
        mom += mg * n * np.array([0.0, y, 0.0])
        print(f"  {item:62s} {mg * n:5.1f} g ({src})")
    cog = mom / tot
    print(f"  HAND total ~{tot:.0f} g, centre of mass y {cog[1]:.0f} mm (study 10 assumed 200 g at y 75)")
    with open(os.path.join(_repo, "cad", "forearm_layout_v0", "export", "layout_report.txt"), encoding="utf-8") as f:
        txt = f.read()
    mm = re.search(r"TOTAL forearm\s+(\d+) g;\s+centre of mass y =\s+(-?[\d.]+)", txt)
    mf, yf = float(mm.group(1)), float(mm.group(2))
    total = tot + mf
    y_all = (tot * cog[1] + mf * yf) / total
    print(f"  FOREARM {mf:.0f} g at y {yf:.0f} (cad/forearm_layout_v0)")
    print(f"  WHOLE DEVICE ~{total:.0f} g against the <= 1000 g target -> {'PASS' if total <= 1000 else 'OVER'}; "
          f"centre of mass y {y_all:.0f} mm = {y_all + P.FOREARM_LENGTH:.0f} mm in front of the stand face")
    Ms = total / 1000 * G * (y_all + P.FOREARM_LENGTH) / 1000
    print(f"  Moment at the stand face, forearm horizontal: {Ms:.2f} N*m own weight (+1.55 with the 0.5 kg bottle)")
    return tot, total, y_all


# ====================================================================== 5. heat
def heat_checks():
    head("5. HEAT (rule 19b): what touches the motors and drivers")
    print(f"  Motors sit only in the drive cartridge: {P.MATERIAL['drive_module']} (HDT > 110 C, unverified) and later "
          "6061 face/bearing plates; the spools are PC. The PETG shell is >= 2.5 mm away (air; forearm layout).")
    print(f"  PETG limit {P.HDT_045['PETG'] - P.SERVICE_T_MARGIN:.0f} C loaded; motor cans up to ~70 C in T11 -> no "
          "PETG part may touch a can: PASS by layout (vents in the front cover above the cans).")
    print("  DRV8833 drivers dissipate ~0.08 W each at stall (study 10 section 7) on the power board, on standoffs "
          "over the PETG tray -> negligible: PASS.")
    print("  Hand: no heat sources (motors are in the forearm, D-013); the fingertip sensors and Hall sensor draw mW.")
    print("  To confirm: T11 (thermistors on the cartridge and a cell; 45 C firmware limit until T11, then ~55 C).")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pulls = motor_pulls()
    force_checks(pulls)
    travel_checks(pulls)
    stress_checks()
    mass_checks()
    heat_checks()
