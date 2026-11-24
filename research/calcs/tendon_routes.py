"""Tendon routes through the palm, and the thumb's tendon path (study 12).

Run from the repo root:  python -I research/calcs/tendon_routes.py
Prints the route table (bend radius, total bend, friction per digit) and the thumb knuckle numbers.
No files written. cad/palm_layout_v0 imports the route functions, so the CAD and this report use
the same curves.

Model
-----
* Finger sheaths (2 x 4 mm PTFE) start where each tendon crosses the wrist plane
  (P.WRIST_TENDON_XZ), heading the way the forearm sends it (from its comb hole, P.COMB_TENDON_XZ),
  and end in the socket at the back of the finger's knuckle block, heading straight along the finger
  (+Y), on the line of the block's tendon channel. In between: a cubic Bezier curve, its two handle
  lengths chosen to give the smallest total bend with every bend radius >= P.SHEATH_BEND_R_MIN.
* The thumb sheath runs from the wrist to a socket in the thumb base (the "thenar module"). The
  free tendon then goes over a 683ZZ bearing idler (idler 1) onto the swing axis, along the axis
  through the hollow pivot into the carrier, leaves the axis over the flared PTFE-lined mouth of
  the carrier's bore (point G0), and winds onto a curved sector on the thumb's first link, centred
  on the knuckle (MCP) pin. The sector gives the thumb MCP a constant moment arm (its radius). The
  IP joint is the finger's PIP design. (A second bearing at G0 doesn't fit: it would overlap the
  sector.)
* Friction: capstan, T_out = T_in * exp(-mu * wrap). Sheath and liners mu 0.10 (PTFE, assumed) to
  0.20 (pessimistic); a ball-bearing idler is counted as mu 0.01 over its wrap (U6 measures mu).

All positions in the hand frame of params (D-024): +X little finger, +Y distal, +Z dorsal; mm.
"""

import math
import os
import sys

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
sys.path.insert(0, os.path.join(_repo, "params"))
import odin_params as P  # noqa: E402

DIGITS = ("index", "middle", "ring", "little")
SLOT = {"index": 1.5, "middle": 0.5, "ring": -0.5, "little": -1.5}       # toward the thumb side (04a)
MU = (0.10, 0.20)
MU_BEARING = 0.01


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def angle(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(unit(a), unit(b)))))))


# ------------------------------------------------------------------ knuckles
def mcp_pin(d):
    """MCP pin centre of finger d (hand frame)."""
    off = P.MCP_Y_OFFSETS["pinky" if d == "little" else d]
    return np.array([P.RADIAL * SLOT[d] * P.FINGER_PITCH, P.MCP_Y + off, P.MCP_PIN_DORSAL_OFFSET])


def block_socket(d):
    """Mouth of the sheath socket in the knuckle block's rear face, and the sheath tip (socket floor)."""
    pin = mcp_pin(d)
    rear = pin + np.array([0.0, -P.BLOCK_BACK, -P.R_MCP])
    return rear, rear + np.array([0.0, P.BLOCK_SOCKET_DEPTH, 0.0])


# ------------------------------------------------------------------ curves
def bezier(c, n=200):
    t = np.linspace(0.0, 1.0, n)[:, None]
    p0, p1, p2, p3 = c
    pts = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
    d1 = 3 * (1 - t) ** 2 * (p1 - p0) + 6 * (1 - t) * t * (p2 - p1) + 3 * t ** 2 * (p3 - p2)
    d2 = 6 * (1 - t) * (p2 - 2 * p1 + p0) + 6 * t * (p3 - 2 * p2 + p1)
    return pts, d1, d2


def curve_stats(c, n=400):
    """Length, smallest bend radius, total bend (deg) of a Bezier given by its control points."""
    pts, d1, d2 = bezier(c, n)
    sp = np.linalg.norm(d1, axis=1)
    kappa = np.linalg.norm(np.cross(d1, d2), axis=1) / np.maximum(sp, 1e-9) ** 3
    dt = 1.0 / (n - 1)
    ds = sp * dt
    length = float(np.sum(0.5 * (ds[1:] + ds[:-1])))
    turn = float(np.degrees(np.sum(0.5 * (kappa[1:] * ds[1:] + kappa[:-1] * ds[:-1]))))
    return dict(length=length, r_min=float(1.0 / max(kappa.max(), 1e-9)), bend=turn, pts=pts)


def best_bezier(p0, d0, p3, d3, r_min):
    """Bezier from p0 (heading d0) to p3 (arriving heading d3): the handle lengths that give the
    smallest total bend with no bend radius below r_min."""
    p0, p3 = np.asarray(p0, float), np.asarray(p3, float)
    d0, d3 = unit(d0), unit(d3)
    L = float(np.linalg.norm(p3 - p0))
    best = None
    for fa in np.linspace(0.05, 0.75, 29):
        for fb in np.linspace(0.05, 0.75, 29):
            c = (p0, p0 + fa * L * d0, p3 - fb * L * d3, p3)
            s = curve_stats(c, 120)
            ok = s["r_min"] >= r_min
            key = (0 if ok else 1, s["bend"] if ok else -s["r_min"])
            if best is None or key < best[0]:
                best = (key, c)
    c = best[1]
    return c, curve_stats(c)


def _arc_chord(a, b, R):
    """Arc of radius R turning heading a into heading b: (chord vector, turn angle rad, in-plane normal)."""
    cth = float(np.clip(np.dot(a, b), -1.0, 1.0))
    th = math.acos(cth)
    if th < 1e-9:
        return np.zeros(3), 0.0, None
    m = unit(b - cth * a)
    return R * (math.sin(th) * a + (1 - math.cos(th)) * m), th, m


def _dir(az, el):
    return np.array([math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)])


def csc(p0, d0, p3, d3, R, iters=60):
    """Arc - straight - arc from p0 (heading d0) to p3 (heading d3), both arcs radius R: the curve
    with the least total bend for that radius (3-D Dubins 'CSC' path). Solved by Newton on the
    straight part's heading and length. Returns None if it doesn't converge."""
    p0, p3, d0, d3 = (np.asarray(v, float) for v in (p0, p3, d0, d3))
    d0, d3 = unit(d0), unit(d3)
    s0 = unit(p3 - p0)
    x = np.array([math.atan2(s0[0], s0[1]), math.asin(s0[2]), float(np.linalg.norm(p3 - p0))])

    def F(x):
        s = _dir(x[0], x[1])
        return p0 + _arc_chord(d0, s, R)[0] + x[2] * s + _arc_chord(s, d3, R)[0] - p3

    for _ in range(iters):
        f = F(x)
        if np.linalg.norm(f) < 1e-7:
            break
        J = np.zeros((3, 3))
        for k in range(3):
            h = np.zeros(3)
            h[k] = 1e-6
            J[:, k] = (F(x + h) - F(x - h)) / 2e-6
        try:
            x = x - np.linalg.solve(J, f)
        except np.linalg.LinAlgError:
            return None
    if np.linalg.norm(F(x)) > 1e-5 or x[2] < 0:
        return None
    s = _dir(x[0], x[1])
    c1, t1, m1 = _arc_chord(d0, s, R)
    c2, t2, m2 = _arc_chord(s, d3, R)
    a1 = p0 + c1
    b1 = a1 + x[2] * s
    segs = []

    def arc_pts(start, a, m, th):
        if th < 1e-6:
            return None
        mid = start + R * (math.sin(th / 2) * a + (1 - math.cos(th / 2)) * m)
        return ("arc", start, mid, start + R * (math.sin(th) * a + (1 - math.cos(th)) * m))
    for seg in (arc_pts(p0, d0, m1, t1), ("line", a1, b1) if x[2] > 1e-6 else None, arc_pts(b1, s, m2, t2)):
        if seg is not None:
            segs.append(seg)
    pts = []
    for seg in segs:
        if seg[0] == "line":
            pts += [seg[1], seg[2]]
        else:
            st, a, m, th = (p0, d0, m1, t1) if seg is segs[0] and t1 > 1e-6 else (b1, s, m2, t2)
            for f in np.linspace(0, 1, 12):
                pts.append(st + R * (math.sin(f * th) * a + (1 - math.cos(f * th)) * m))
    length = R * (t1 + t2) + x[2]
    return dict(segs=segs, pts=np.array(pts), length=length, r_min=R, bend=math.degrees(t1 + t2),
                bends=(math.degrees(t1), math.degrees(t2)), straight=x[2], heading=s)


def route(p0, d0, p3, d3, R):
    """Least-bend sheath curve: CSC if it solves, else the best cubic Bezier (marked 'bezier')."""
    r = csc(p0, d0, p3, d3, R)
    if r is not None:
        r["kind"] = "csc"
        return r
    c, s = best_bezier(p0, d0, p3, d3, R)
    s.update(kind="bezier", ctrl=c, segs=[("bezier",) + tuple(c)])
    return s


# ------------------------------------------------------------------ finger sheaths
def wrist_dir(d):
    """Heading of tendon d where it crosses the wrist plane: from its forearm comb hole to the
    crossing point (study 10 section 6), so the sheath leaves the bulkhead on the same line."""
    cx, cz = P.COMB_TENDON_XZ[d]
    wx, wz = P.WRIST_TENDON_XZ[d]
    return unit([wx - cx, -P.WRIST_BAY_END, wz - cz])


def finger_route(d):
    """Sheath centreline for finger d: straight lead through the wrist face, least-bend curve
    (arc - straight - arc at the smallest allowed radius), straight into the knuckle block's socket."""
    wx, wz = P.WRIST_TENDON_XZ[d]
    w = np.array([wx, 0.0, wz])
    d0 = wrist_dir(d)
    a = w + P.SHEATH_LEAD * d0
    rear, tip = block_socket(d)
    b = rear - np.array([0.0, P.SHEATH_LEAD, 0.0])
    s = route(a, d0, b, (0, 1, 0), P.SHEATH_BEND_R_MIN)
    return dict(start=w, lead_end=a, stats=s, end=b, rear=rear, tip=tip, d0=d0, bend_total=s["bend"])


# ------------------------------------------------------------------ thumb
def thumb_axis():
    tf = P.thumb_frame("opposed")
    return np.array(tf["P0"]), unit(tf["u"])


def axis_point(t):
    p0, u = thumb_axis()
    return p0 + t * u


def idler_turn(d_in, d_out, r):
    """A tendon turned from heading d_in to d_out round a bearing whose tendon-centre radius is r:
    returns the wrap (deg) and the offset from the corner point of the two lines to the bearing
    centre (along the inside bisector)."""
    th = math.radians(angle(d_in, d_out))
    bis = unit(unit(d_out) - unit(d_in))          # points to the inside of the bend
    return math.degrees(th), bis * (r / math.cos(th / 2))


def thumb_route(t_q=None, n_dir=None):
    """Thumb sheath: wrist -> socket in the thenar module, aimed at idler 1 on the swing axis.
    t_q = where the free tendon meets the axis (mm along u from the pivot P0, negative = into the
    palm); the sheath's last heading n_dir is searched to give the smallest sheath bend."""
    t_q = P.THUMB_IDLER1_T if t_q is None else t_q
    q = axis_point(t_q)
    _, u = thumb_axis()
    wx, wz = P.WRIST_TENDON_XZ["thumb"]
    w = np.array([wx, 0.0, wz])
    d0 = wrist_dir("thumb")
    a = w + P.SHEATH_LEAD * d0
    def heading(az, el):
        a, e = math.radians(az), math.radians(el)
        return np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])

    def search(dirs):
        best = None
        for v in dirs:
            v = unit(v)
            tip = q - P.THUMB_FREE_TO_IDLER * v              # sheath tip (socket floor)
            end = tip - (P.THUMB_SOCKET_DEPTH + P.SHEATH_LEAD) * v
            if np.dot(end - a, v) <= 0:
                continue
            s = csc(a, d0, end, v, P.SHEATH_BEND_R_MIN)
            if s is None:
                continue
            key = s["bend"] + 0.1 * angle(v, u)               # sliding bend first; idler bend nearly free
            if best is None or key < best[0]:
                best = (key, v, s, tip, end)
        return best

    if n_dir is not None:
        best = search([n_dir])
    else:                                                     # heading: coarse 5 deg grid, then 1 deg round the best
        grid = [(az, el) for az in range(-70, 1, 5) for el in range(-20, 41, 5)]
        best = search([heading(az, el) for az, el in grid])
        v0 = best[1]
        az0, el0 = math.degrees(math.atan2(v0[0], v0[1])), math.degrees(math.asin(v0[2]))
        best = search([heading(az0 + i, el0 + j) for i in range(-5, 6) for j in range(-5, 6)])
    _, v, s, tip, end = best
    s["kind"] = "csc"
    wrap1, off1 = idler_turn(v, u, P.BEARING_683["D"] / 2 + P.TENDON_D / 2)
    return dict(start=w, lead_end=a, stats=s, end=end, tip=tip, socket_dir=v, q=q, t_q=t_q,
                idler1_wrap=wrap1, idler1_centre=q + off1, bend_total=s["bend"])


def thumb_knuckle(stop="opposed", c=0.0):
    """Thumb MCP tendon geometry at flexion c (deg), in the hand frame.
    Returns the turn at G0 (from the axis onto the sector, sliding on the liner mouth), the sector wrap, the moment arm (= the
    sector radius), and the points: g0 (where the tendon leaves the axis), tp (where it meets the
    sector), ch (where it leaves the sector into the link's channel)."""
    tf = P.thumb_frame(stop)
    p0, u, e, n = (np.array(tf[k]) for k in ("P0", "u", "e", "n"))
    mcp = np.array(tf["mcp"])
    pin = unit(tf["pin"])
    R = P.THUMB_SECTOR_R
    g0 = p0 + P.THUMB_G0_T * u
    # bending plane: through the MCP pin centre, square to the pin; in-plane basis (e, n') with n'
    # the in-plane part of n (n is square to e and the pin already)
    nn = unit(n - np.dot(n, pin) * pin)
    ee = unit(np.cross(nn, pin)) if np.dot(np.cross(nn, pin), e) > 0 else -unit(np.cross(nn, pin))

    def to2(p):
        v = p - mcp
        return np.array([np.dot(v, ee), np.dot(v, nn)])

    g = to2(g0)
    dist = float(np.linalg.norm(g))
    if dist <= R:
        raise ValueError(f"G0 is {dist:.2f} mm from the MCP pin, inside the sector radius {R}")
    # tangent from g to the circle radius R, on the side that flexes the thumb (counter-clockwise in
    # the (e, n) plane): the tendon then winds clockwise round the sector to the channel
    base = math.atan2(-g[1], -g[0])
    head = base + math.asin(R / dist)
    tp_ang = head + math.pi / 2                               # radius to the tangent point
    tp = R * np.array([math.cos(tp_ang), math.sin(tp_ang)])
    c0 = math.radians(P.THUMB_FORK_ANGLE)
    link_ang = c0 + math.radians(c)                           # proximal link direction in the plane
    ch_ang = link_ang + math.pi / 2                           # palm side of the link: channel start
    wrap = math.degrees((tp_ang - ch_ang) % (2 * math.pi))
    head_v = np.array([math.cos(head), math.sin(head)])
    to3 = lambda q2: mcp + q2[0] * ee + q2[1] * nn            # noqa: E731
    d_tp = unit(to3(tp) - g0)
    turn2 = angle(u, d_tp)
    # moment arm of the incoming span about the pin (the sector centre): R by construction
    arm = abs(g[0] * head_v[1] - g[1] * head_v[0])
    return dict(g0=g0, tp=to3(tp), ch=to3(R * np.array([math.cos(ch_ang), math.sin(ch_ang)])),
                turn2=turn2, sector_wrap=wrap, arm=arm, g0_dist=dist, out_of_plane=math.degrees(
                    math.asin(abs(float(np.dot(u, pin))))), basis=(mcp, ee, nn, pin))


# finger_v0 CAD (cad/finger_v0/README.md): free-span moment arms vs joint angle, both joints equal
FREE_SPAN = dict(ang=(0, 15, 30, 45, 60, 75, 90), mcp=(7.5, 8.5, 9.4, 10.0, 10.3, 9.7, 5.7),
                 pip=(5.5, 6.3, 7.0, 7.5, 7.8, 7.5, 5.5))


def free_arm(joint, a):
    return float(np.interp(a, FREE_SPAN["ang"], FREE_SPAN[joint]))


def travel(arm_fn, a1, n=181):
    """Tendon taken up by a joint going 0 -> a1 deg with moment arm arm_fn(angle)."""
    a = np.linspace(0.0, a1, n)
    return float(np.trapezoid([arm_fn(x) for x in a], np.radians(a)))


def thumb_travel(c, d):
    return travel(lambda x: P.THUMB_SECTOR_R, c) + travel(lambda x: free_arm("pip", x), d)


def finger_travel(a, b):
    return travel(lambda x: free_arm("mcp", x), a) + travel(lambda x: free_arm("pip", x), b)


# ------------------------------------------------------------------ report
def efficiency(sliding_deg, bearing_deg=0.0, mu=0.1):
    return math.exp(-mu * math.radians(sliding_deg) - MU_BEARING * math.radians(bearing_deg))


def report():
    sys.stdout.reconfigure(encoding="utf-8")
    print("=" * 96)
    print("1. FINGER SHEATHS: wrist plane -> knuckle block (cubic Bezier, smallest total bend with "
          f"radius >= {P.SHEATH_BEND_R_MIN} mm)")
    print("=" * 96)
    print(f"  {'digit':7s} {'wrist (x, z)':>14s} {'block socket (x, y, z)':>24s} {'length':>7s} "
          f"{'r_min':>6s} {'bend':>6s} {'comb':>5s} {'eff mu .1/.2':>13s}")
    rows = {}
    for d in DIGITS:
        r = finger_route(d)
        s = r["stats"]
        comb = angle(np.array([0.0, 1.0, 0.0]), r["d0"])     # how far the wrist heading is off +Y
        rows[d] = r
        e1, e2 = (efficiency(s["bend"], mu=m) for m in MU)
        print(f"  {d:7s} ({r['start'][0]:6.1f},{r['start'][2]:5.1f}) ({r['rear'][0]:6.1f},{r['rear'][1]:6.1f},"
              f"{r['rear'][2]:5.1f}) {s['length']:7.1f} {s['r_min']:6.1f} {s['bend']:6.1f} {comb:5.1f} "
              f"{e1 * 100:5.1f}/{e2 * 100:4.1f} %")
    print("  bend = total bend of the sheath inside the hand (deg); comb = the wrist heading's angle off +Y.")

    print()
    print("=" * 96)
    print("2. THUMB: sheath -> idler 1 -> swing axis -> hollow pivot -> liner mouth G0 -> MCP sector")
    print("=" * 96)
    t = thumb_route()
    s = t["stats"]
    p0, u = thumb_axis()
    print(f"  swing axis u {np.round(u, 3)}, pivot P0 {np.round(p0, 1)}")
    print(f"  sheath: wrist {np.round(t['start'], 1)} -> socket tip {np.round(t['tip'], 1)}, heading "
          f"{np.round(t['socket_dir'], 3)}; length {s['length']:.1f}, r_min {s['r_min']:.1f}, bend {s['bend']:.1f} deg")
    print(f"  idler 1 (683ZZ, thenar module): tendon meets the axis at t = {t['t_q']:.1f} mm "
          f"{np.round(t['q'], 1)}; wrap {t['idler1_wrap']:.1f} deg; bearing centre {np.round(t['idler1_centre'], 1)}")
    for stop in ("opposed", "lateral"):
        k0, k60 = thumb_knuckle(stop, 0.0), thumb_knuckle(stop, P.THUMB_ROM_MCP[1])
        print(f"  {stop:8s}: G0 at t = {P.THUMB_G0_T:.1f} ({k0['g0_dist']:.1f} mm from the MCP pin), "
              f"turn {k0['turn2']:.1f} deg; sector R {P.THUMB_SECTOR_R} -> arm {k0['arm']:.2f} mm; "
              f"sector wrap {k0['sector_wrap']:.0f} deg open, {k60['sector_wrap']:.0f} deg at 60; "
              f"axis {k0['out_of_plane']:.1f} deg out of the bending plane")
    k = thumb_knuckle("opposed", 0.0)
    print(f"  thumb tendon travel: MCP 0-60 = {thumb_travel(60, 0):.1f} mm, + IP 0-80 = {thumb_travel(60, 80):.1f} mm "
          f"total (fingers: {finger_travel(90, 90):.1f} mm; TENDON_TRAVEL {P.TENDON_TRAVEL})")
    print(f"  key grip (60/72): {thumb_travel(60, 72):.1f} mm; pinch (14/0.9): {thumb_travel(14, 0.9):.1f} mm")
    slide_open = s["bend"] + k["turn2"]                      # sheath + liner mouth G0
    for m in MU:
        e_mcp = efficiency(slide_open, t["idler1_wrap"], mu=m)
        e_ip = e_mcp * math.exp(-m * math.radians(thumb_knuckle("opposed", 60)["sector_wrap"]))
        print(f"  mu {m:.2f}: tension reaching the MCP sector {e_mcp * 100:5.1f} % of the motor's; "
              f"reaching the IP while it closes after the MCP (sector slides) {e_ip * 100:5.1f} %")
    print(f"  sliding bends: sheath {s['bend']:.0f} + G0 {k['turn2']:.0f} = {slide_open:.0f} deg; on a bearing: idler 1 {t['idler1_wrap']:.0f} deg")
    return rows, t


if __name__ == "__main__":
    report()
