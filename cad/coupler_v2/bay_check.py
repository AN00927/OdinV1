"""Wrist-bay checks for coupler_v2: roll and tab side per digit, clearances, access for the release, keep-out (job R1).

Run (outside the MCP sandbox):
    uv run --no-project --python 3.12 --with build123d python cad/coupler_v2/bay_check.py            # check the params layout
    uv run --no-project --python 3.12 --with build123d python cad/coupler_v2/bay_check.py --search   # search the layouts
Writes cad/coupler_v2/export/bay_report.txt (search: bay_search.txt), bay_keepout.step and bay_*.step render files.

What is checked (brief section 3), with the real shapes (body + pin + tab, and the crimp sleeve and knot that travel with
it) from coupler_v2's builders, placed with coupler_v2.frame():
  - every pair of couplers over a grid of both positions (travel 0 .. full + spare, 17 x 17 incl. the ends), at each
    digit's design roll and +-10 deg (3 x 3), at rest (>= 0.5 mm) and with either one pulled out by the stroke (>= 0.3);
  - each coupler against the fixed parts (>= 1.0 at rest, pull stroke reported against 0.3): the bay's inner surface
    (collar and closed lid), the bay face, the collar's arms, clips and joint pads, the connector board, header and hand
    plug, both harnesses, the lid's switch board and its tails/plug, the wrist screw heads, the future tray tongues, and the
    other digits' tendons; the collar's lid-screw tabs and the lid's screw pads are reported on their own (job R2 may
    remove them);
  - access: for each ring, a straight Ø3 probe from above the split line (lid open) down into the ring's hole, clear of
    the fixed parts and of every coupler not yet removed in the release order, in all their positions and rolls;
  - digits with no tab (COUPLER_DIGITS ring end 0: index, job R2b): body + flush Ø2 x 4 pin; "pulled" = the pin pushed
    out by a 1.5 mm hex key; check 5 = the key's path (short leg along the pin, long leg swung round), lid off.
The collar's lid-screw tabs (and, with the lid on, the lid's pads) are fixed parts like the others (since R2b).
The fast model (bay_geom.py: GJK between convex hulls of the real solids' tessellations) finds the worst cases; the
worst ones are then re-measured with OCC between the real solids.
"""

import itertools
import math
import os
import sys
import time

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _here)
import bay_geom as G  # noqa: E402
from bay_geom import C2, FW, P  # noqa: E402

OUT = os.path.join(_here, "export")
GROUPS = (("index", "middle", "thumb"), ("ring", "little"))
ROLL_TOL = (-10.0, 0.0, 10.0)
NEED_PAIR, NEED_PULL, NEED_FIXED, NEED_TENDON = 0.5, 0.3, 1.0, 0.3
PROBE_R = 1.5
PROBE_TOP_Z = 30.0
PROBE_MARGIN = 0.2         # a probe direction counts as free with this much room
PROBE_TILT_MAX = 20.0      # a Ø3 probe enters the Ø4.5 x 3.6 hole to its mid-plane up to ~20 deg off its axis
LINES = []


def say(s=""):
    print(s, flush=True)
    LINES.append(s)


def positions(d, n):
    sm = C2.travel_max(d)
    return [sm * i / (n - 1) for i in range(n)]


# ------------------------------------------------------------------ fixed parts
_FIXED = {}


def fixed_sets():
    if not _FIXED:
        t0 = time.time()
        _FIXED["base"] = G.fixed_pieces(G.fixed_solids(lid_closed=True))
        _FIXED["lidscrew"] = G.fixed_pieces(G.lid_screw_parts())
        _FIXED["tendons"] = {d: G.tendon_piece(d) for d in C2.DIGITS}
        _FIXED["open"] = G.fixed_pieces(G.fixed_solids(lid_closed=False))
        say(f"(fixed parts: {len(_FIXED['base'])} convex pieces with the lid closed, {len(_FIXED['lidscrew'])} lid-screw "
            f"pieces; {time.time() - t0:.0f} s)")
    return _FIXED


def eval_fixed(d, roll, side, end=1, npos=9, rolls=ROLL_TOL):
    """Smallest clearances of one digit's coupler to the fixed parts over its travel, rolls and both states."""
    F = fixed_sets()
    res = dict(rest=(math.inf, None), pull=(math.inf, None), lid=(math.inf, None), tendon=(math.inf, None),
               face=math.inf, crimp_face=math.inf, comb=math.inf)
    others = [F["tendons"][o] for o in C2.DIGITS if o != d]
    for s in positions(d, npos):
        for dr in rolls:
            for state in ("rest", "pull"):
                pcs = G.placed(d, s, roll + dr, side, end, pulled=(state == "pull"))
                # bay inner surface
                w = min(G.inner_clearance(p.pts) for p in pcs) - G.TOL
                if w < res[state][0]:
                    res[state] = (w, f"bay wall at travel {s:.1f}, roll {roll + dr:+.0f}")
                g, who = G.min_dist(pcs, F["base"], cutoff=res[state][0])
                if g < res[state][0]:
                    res[state] = (g, f"{who[1]} ({who[0]}) at travel {s:.1f}, roll {roll + dr:+.0f}")
                g, who = G.min_dist(pcs, F["lidscrew"], cutoff=res["lid"][0])
                if g < res["lid"][0]:
                    res["lid"] = (g, f"{who[1]} ({who[0]}, {state}) at travel {s:.1f}")
                g, who = G.min_dist(pcs, others, cutoff=res["tendon"][0])
                if g < res["tendon"][0]:
                    res["tendon"] = (g, f"{who[1]} ({who[0]}, {state}) at travel {s:.1f}, roll {roll + dr:+.0f}")
                front, back = G.face_clearance([p for p in pcs if p.name != "crimp"])
                res["face"] = min(res["face"], front)
                res["comb"] = min(res["comb"], back)
                res["crimp_face"] = min(res["crimp_face"], G.face_clearance([p for p in pcs if p.name == "crimp"])[0])
    return res


def fixed_ok(r):
    return r["rest"][0] >= NEED_FIXED and r["pull"][0] >= NEED_PULL and r["tendon"][0] >= NEED_TENDON \
        and r["face"] >= NEED_FIXED and r["comb"] >= NEED_FIXED


# ------------------------------------------------------------------ pairs
def eval_pair(a, oa, b, ob, npos=9, rolls=(0.0,), state="rest", stop_below=-math.inf):
    """Smallest distance between digit a's and digit b's couplers over a grid of both positions and the roll offsets.
    state: 'rest', 'pull_a' or 'pull_b'. Stops early once it is below stop_below."""
    best, where = math.inf, None
    pa = positions(a, npos)
    pb = positions(b, npos)
    cache_b = {}
    for sa in pa:
        for ra in rolls:
            A = G.placed(a, sa, oa[0] + ra, oa[1], oa[2], pulled=(state == "pull_a"))
            for sb in pb:
                for rb in rolls:
                    k = (sb, rb)
                    if k not in cache_b:
                        cache_b[k] = G.placed(b, sb, ob[0] + rb, ob[1], ob[2], pulled=(state == "pull_b"))
                    g, who = G.min_dist(A, cache_b[k], cutoff=best)
                    if g < best:
                        best, where = g, (sa, ra, sb, rb, who)
                        if best < stop_below:
                            return best, where
    return best, where


# ------------------------------------------------------------------ search
def search():
    rolls = list(range(0, 360, 15))
    sides = (-1, 1)
    say("Layout search: per digit, each roll (15 deg steps) and tab side against the fixed parts (9 positions, roll +-10, "
        "rest and pulled)")
    feas = {}
    only = [a for a in sys.argv if a.startswith("--only=")]
    groups = GROUPS if not only else tuple(g for g in GROUPS if g[0] in only[0][7:].split(","))
    for d in [d for g in groups for d in g]:
        t0 = time.time()
        feas[d] = []
        rows = []
        for r in rolls:
            for sd in sides:
                for en in (1, -1):
                    res = eval_fixed(d, r, sd, en, npos=9)
                    rows.append((r, sd, en, res))
                    if fixed_ok(res):
                        feas[d].append((r, sd, en, res))
        say(f"\n{d}: {len(feas[d])} of {len(rows)} options pass the fixed parts ({time.time() - t0:.0f} s)")
        for r, sd, en, res in rows:
            pdir = C2.pull_dir_world(d, roll=r, side=sd)
            say(f"   roll {r:4d} side {sd:+d} ring {'hand' if en > 0 else 'comb'} (pull toward ({pdir.X:+.2f}, {pdir.Y:+.2f}, {pdir.Z:+.2f})): rest "
                f"{res['rest'][0]:6.2f} [{res['rest'][1]}], pulled {res['pull'][0]:6.2f}, tendons {res['tendon'][0]:5.2f}, "
                f"face {res['face']:5.2f}, comb {res['comb']:5.2f}, lid-screw parts {res['lid'][0]:6.2f} "
                f"{'OK' if fixed_ok(res) else '--'}")
    # pairs within the groups (coarse: 9 x 9 positions, design roll only, at rest); a combo dies once under 0.5
    say("\nPairs (9 x 9 positions, design roll, at rest): option combos that keep >= 0.5")
    pairres = {}
    for grp in groups:
        for a, b in itertools.combinations(grp, 2):
            t0 = time.time()
            n_ok = 0
            for (ra, sa, ea, _), (rb, sb, eb, _) in itertools.product(feas[a], feas[b]):
                g, w = eval_pair(a, (ra, sa, ea), b, (rb, sb, eb), npos=9, stop_below=NEED_PAIR)
                pairres[(a, ra, sa, ea, b, rb, sb, eb)] = g
                n_ok += g >= NEED_PAIR
            say(f"   {a}/{b}: {n_ok} of {len(feas[a]) * len(feas[b])} combos keep >= {NEED_PAIR} ({time.time() - t0:.0f} s)")
    # layouts per group: every combination whose pairs all keep >= 0.5; score = the smallest margin ratio
    say("\nBest layouts per group (coarse pairs; score = smallest of pair/0.5, fixed/1.0, pulled/0.3):")
    best = {}
    for grp in groups:
        cands = []
        for combo in itertools.product(*[feas[d] for d in grp]):
            ok, score = True, math.inf
            for (i, a), (j, b) in itertools.combinations(enumerate(grp), 2):
                g = pairres[(a,) + tuple(combo[i][:3]) + (b,) + tuple(combo[j][:3])]
                if g < NEED_PAIR:
                    ok = False
                    break
                score = min(score, g / NEED_PAIR)
            if not ok:
                continue
            for d, (r, sd, en, res) in zip(grp, combo):
                score = min(score, res["rest"][0] / NEED_FIXED, res["pull"][0] / NEED_PULL)
            cands.append((score, combo))
        cands.sort(key=lambda c: -c[0])
        best[grp] = cands[:12]
        for score, combo in cands[:12]:
            say("   " + ", ".join(f"{d} roll {r} side {sd:+d} ring {'hand' if en > 0 else 'comb'}"
                              for d, (r, sd, en, _) in zip(grp, combo)) + f": score {score:.2f}")
        if not cands:
            say(f"   {grp}: NO layout keeps every pair >= {NEED_PAIR} with every coupler clear of the fixed parts")
    with open(os.path.join(OUT, "bay_search.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(LINES) + "\n")
    return best


# ------------------------------------------------------------------ main checks (params layout)
def layout():
    return {d: tuple(P.COUPLER_DIGITS[d]) for d in C2.DIGITS}


def main_checks():
    lay = layout()
    say("Coupler v2 in the wrist bay: checks of the params layout (COUPLER_DIGITS)")
    for d in C2.DIGITS:
        r, sd, en = lay[d]
        pdir = C2.pull_dir_world(d)
        what = (f"tab side {sd:+d}, ring toward the {'hand' if en > 0 else 'comb'}: pulls toward" if en != 0 else
                f"no tab: flush Ø{C2.PLAIN_PIN_D:.0f} x {C2.PLAIN_PIN_L:.0f} pin, pushed {C2.PUSH:.1f} by a {KEY_AF} mm hex "
                f"key toward")
        say(f"   {d:6s} roll {r:+6.1f} deg, {what} ({pdir.X:+.2f}, {pdir.Y:+.2f}, {pdir.Z:+.2f}); "
            f"travel 0 .. {C2.travel_max(d):.2f} mm along its line")
    # 1. fixed parts (17 positions)
    say("\n1. Each coupler (body + pin + tab + crimp + knot; a no-tab digit: 'pulled' = its pin pushed out) against the "
        f"fixed parts, the screwed lid's tabs and pads included: 17 positions, roll +-10 deg, at rest (need >= {NEED_FIXED}) "
        f"and pulled (aim >= {NEED_PULL})")
    for d in C2.DIGITS:
        res = eval_fixed(d, *lay[d], npos=17)
        say(f"   {d:6s} rest {res['rest'][0]:6.2f} [{res['rest'][1]}]")
        say(f"          pulled {res['pull'][0]:6.2f} [{res['pull'][1]}]")
        say(f"          other digits' tendons {res['tendon'][0]:6.2f} [{res['tendon'][1]}]; bay face {res['face']:.2f} "
            f"(crimp front {res['crimp_face']:.2f}: the 0.5 open-stop gap, by design); comb plane {res['comb']:.2f}")
        say(f"          of which the lid-screw tabs and pads: {res['lid'][0]:6.2f} [{res['lid'][1]}]")
    # 2. pairs (17 x 17, +-10)
    say(f"\n2. Pairs: 17 x 17 positions x 3 x 3 rolls; at rest (need >= {NEED_PAIR}), one pulled (need >= {NEED_PULL})")
    worst = []
    for a, b in itertools.combinations(C2.DIGITS, 2):
        for state in ("rest", "pull_a", "pull_b"):
            g, w = eval_pair(a, lay[a], b, lay[b], npos=17, rolls=ROLL_TOL, state=state)
            need = NEED_PAIR if state == "rest" else NEED_PULL
            if g < 6:
                say(f"   {a}/{b} {state:6s}: {g:6.2f} at travel {w[0]:.1f}/{w[2]:.1f}, roll {lay[a][0] + w[1]:+.0f}/"
                    f"{lay[b][0] + w[3]:+.0f} ({w[4][0]}/{w[4][1]}) {'OK' if g >= need else 'FAIL'}")
            worst.append((g, a, b, state, w))
    return lay, worst


# ------------------------------------------------------------------ roll tolerance (how far each can turn before a touch)
def roll_room(lay, d, step=5.0, limit=90.0, npos=9):
    """Roll range round d's design roll (others at their design rolls, anywhere) before d's coupler touches a neighbour
    (gap < 0) or comes within 0.5 / 1.0 of a neighbour / a fixed part."""
    out = {}
    for sgn in (-1, 1):
        k = 0.0
        first = {}
        while k < limit:
            k += step
            r = lay[d][0] + sgn * k
            fx = eval_fixed(d, r, lay[d][1], lay[d][2], npos=npos, rolls=(0.0,))
            gp = min(eval_pair(d, (r, lay[d][1], lay[d][2]), o, lay[o], npos=npos)[0] for o in C2.DIGITS if o != d)
            g = min(fx["rest"][0], fx["tendon"][0], gp)
            if "need" not in first and (gp < NEED_PAIR or fx["rest"][0] < NEED_FIXED):
                first["need"] = sgn * k
            if g < 0:
                first["touch"] = sgn * k
                break
        out[sgn] = first
    return out


# ------------------------------------------------------------------ access for the release
def ring_point(d, s, roll, side, end):
    R, t = G.frame_np(d, s, roll)
    xh, yh = C2.RING_XY
    p = t + R @ np.array([-side * xh, end * yh, 0.0])
    ax = R[:, 2] if R[2, 2] >= 0 else -R[:, 2]
    return p, ax


def _seg_sphere_gap(p0, p1, centres, radii):
    d = p1 - p0
    L2 = float(d @ d)
    t = np.clip(((centres - p0) @ d) / L2, 0.0, 1.0)
    q = p0 + t[:, None] * d
    return np.linalg.norm(centres - q, axis=1) - radii


def probe_dirs(ax):
    """The ring axis and directions tilted 7, 14 and 20 deg round it (12 azimuths)."""
    ax = ax / np.linalg.norm(ax)
    e1 = np.cross(ax, [0.0, 1.0, 0.0])
    if np.linalg.norm(e1) < 1e-6:
        e1 = np.cross(ax, [1.0, 0.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    out = [(0.0, 0.0, ax)]
    for tilt in (7.0, 14.0, PROBE_TILT_MAX):
        for k in range(12):
            az = 30.0 * k
            t, a = math.radians(tilt), math.radians(az)
            v = ax * math.cos(t) + (e1 * math.cos(a) + e2 * math.sin(a)) * math.sin(t)
            out.append((tilt, az, v))
    return [(t, a, v) for t, a, v in out if v[2] > 0.2]


def probe_gap(p0, v, obstacles, cen, rad):
    """Clearance of a Ø3 probe from p0 along v up to z PROBE_TOP_Z: bay walls below the split line, the bulkhead and comb
    planes, and the obstacle pieces (array-culled, then GJK on the segment)."""
    L = (PROBE_TOP_Z - p0[2]) / v[2]
    p1 = p0 + v * L
    best, who = math.inf, None
    # walls below the split (lid open) and the planes y -5 / y YB, sampled along the axis
    for t in np.linspace(0.0, 1.0, 40):
        q = p0 + (p1 - p0) * t
        if q[2] < FW.ZS:
            w = G.inner_clearance(q[None, :]) - PROBE_R
            if w < best:
                best, who = w, "bay wall"
        for g, nm in ((-FW.BH - q[1] - PROBE_R, "bulkhead / hand"), (q[1] - C2.YB - PROBE_R, "comb / drive bay")):
            if g < best:
                best, who = g, nm
    if obstacles:
        gaps = _seg_sphere_gap(p0, p1, cen, rad) - PROBE_R
        seg = G.Piece("probe", np.array([p0, p1]))
        for i in np.argsort(gaps):
            if gaps[i] >= best:
                break
            g = G.gjk(seg.pts, obstacles[i].pts) - G.TOL - PROBE_R
            if g < best:
                best, who = g, obstacles[i].name
    return best, who


def access(lay, order, npos=17, rolls=ROLL_TOL):
    F = fixed_sets()
    say("\n4. Access: a straight Ø3 probe from above (z %.0f, lid open) into each ring's hole, within %.0f deg of the ring's "
        "axis; obstacles: the fixed parts (lid open), the bay walls below z %.0f, the bulkhead and comb planes, the own "
        "coupler (not its tab) and every coupler not yet removed, at all %d positions x %d rolls" %
        (PROBE_TOP_Z, PROBE_TILT_MAX, FW.ZS, npos, len(rolls)))
    res = {}
    for k, d in enumerate(order):
        rest = order[k + 1:]
        if not C2.has_tab(d):
            say(f"   {k + 1}. {d:6s} (still in: {', '.join(rest) or 'none'}): no tab; its pin is pushed out with a hex key "
                f"(check 5)")
            continue
        obs = list(F["open"])
        for o in rest:
            for s in positions(o, npos):
                for dr in rolls:
                    for p in G.placed(o, s, lay[o][0] + dr, lay[o][1], lay[o][2]):
                        obs.append(G.Piece(f"{o} {p.name} (travel {s:.1f}, roll {lay[o][0] + dr:+.0f})", p.pts))
        n_ok, n_all, worst, dirs_used = 0, 0, (math.inf, None), {}
        fails = []
        for s in positions(d, npos):
            for dr in rolls:
                r = lay[d][0] + dr
                own = G.placed(d, s, r, lay[d][1], lay[d][2], names=("body", "pin", "crimp", "knot"))
                ob = obs + own
                cen = np.array([o.c for o in ob])
                rad = np.array([o.r for o in ob])
                p0, ax = ring_point(d, s, r, lay[d][1], lay[d][2])
                # the most vertical direction with >= PROBE_MARGIN (keeps the probes clear of the opened lid), else the
                # direction with the most room
                cands = []
                for tilt, az, v in probe_dirs(ax):
                    g, who = probe_gap(p0, v, ob, cen, rad)
                    cands.append((g, (tilt, az, v), who))
                free = [c for c in cands if c[0] >= PROBE_MARGIN]
                best = min(free, key=lambda c: -c[1][2][2]) if free else max(cands, key=lambda c: c[0])
                n_all += 1
                if best[0] >= 0:
                    n_ok += 1
                    dirs_used[(s, dr)] = best
                else:
                    fails.append((s, dr, best))
                if best[0] < worst[0]:
                    worst = (best[0], (s, dr, best))
        res[d] = dict(ok=n_ok, all=n_all, worst=worst, dirs=dirs_used, fails=fails)
        tilts = [math.degrees(math.acos(b_[1][2][2])) for b_ in dirs_used.values()]
        mx = float(np.mean([b_[1][2][0] for b_ in dirs_used.values()])) if tilts else 0.0
        w = worst[1]
        say(f"   {k + 1}. {d:6s} (still in: {', '.join(rest) or 'none'}): {n_ok}/{n_all} ring positions reachable; "
            f"tightest: {worst[0]:.2f} mm at travel {w[0]:.1f}, roll {lay[d][0] + w[1]:+.0f} (best direction tilt "
            f"{w[2][1][0] if w[2][1] else float('nan'):.0f} deg; limited by {w[2][2]})")
        if tilts:
            say(f"        probe {min(tilts):.0f} .. {max(tilts):.0f} deg from vertical (mean lean toward x {mx:+.2f})")
        for s, dr, b in fails[:6]:
            say(f"        blocked at travel {s:.1f}, roll {lay[d][0] + dr:+.0f}: best {b[0]:.2f} ({b[2]})")
    return res


# ------------------------------------------------------------------ push-out with a hex key (digits with no tab)
KEY_AF = 1.5                # hex key across flats (the coupler_v1 key)
KEY_LEGS = (45.0, 14.0)     # [DEFAULT, from memory of ISO 2936 / DIN 911: measure the real key] long leg, short leg (outside)
KEY_R = KEY_AF / math.cos(math.radians(30)) / 2     # 0.87: legs modelled round at the hex's across-corners size
KEY_STEP = 5.0              # long-leg swing step (deg)
KEY_NEED = 0.3              # the key and the pushed pin must clear everything by this much (as the pull stroke)
KEY_ARC_NEED = 20.0         # a usable key position: a free arc of the long leg at least this wide (DEFAULT, judgement)


def _seg_gap(p0, p1, r, obs, cen, rad, best=math.inf):
    """Clearance of a round rod p0 -> p1 (radius r): bay walls below the split (lid off), the bulkhead / hand plane, the comb
    plane and the obstacle pieces. Returns (gap, who)."""
    who = None
    for t in np.linspace(0.0, 1.0, max(2, int(np.linalg.norm(p1 - p0) / 1.0) + 1)):
        q = p0 + (p1 - p0) * t
        if q[2] < FW.ZS:
            w = G.inner_clearance(q[None, :]) - r
            if w < best:
                best, who = w, "bay wall (below the split)"
        for g, nm in ((-FW.BH - q[1] - r, "bulkhead / hand"), (q[1] - C2.YB - r, "comb / drive bay")):
            if g < best:
                best, who = g, nm
    if obs:
        gaps = _seg_sphere_gap(p0, p1, cen, rad) - r
        seg = np.array([p0, p1])
        for i in np.argsort(gaps):
            if gaps[i] >= best:
                break
            g = G.gjk(seg, obs[i].pts) - G.TOL - r
            if g < best:
                best, who = g, obs[i].name
    return best, who


def key_case(d, s, roll, exit_side, depth, obs_fixed, others, legs=KEY_LEGS):
    """One push-out: digit d's flush pin pushed `depth` mm toward its coupler-frame side `exit_side` (+1 = +X) by a hex
    key whose short leg comes in along the pin axis from the other side; the long leg swings round the short leg's axis.
    obs_fixed / others: obstacle Pieces (fixed parts with the lid off; couplers still in the bay).
    Returns dict(pin=(gap, who), short=(gap, who), arcs=[(a0, a1)], best_up=(angle, z of the leg's end), free=[bool])."""
    R, t = G.frame_np(d, s, roll)
    ax = R[:, 0] * exit_side                         # push direction (world)
    hw = C2.W / 2
    entry = t - ax * hw                              # entry face centre
    exitp = t + ax * hw
    own = G.placed(d, s, roll, *P.COUPLER_DIGITS[d][1:], names=("crimp", "knot"))
    body = G.placed(d, s, roll, *P.COUPLER_DIGITS[d][1:], names=("body",))
    obs = list(obs_fixed) + list(others) + own
    cen = np.array([o.c for o in obs])
    rad = np.array([o.r for o in obs])
    # the pin pushed out: the part beyond the exit face (the rest is in the body)
    pin = _seg_gap(exitp + ax * 0.05, exitp + ax * depth, C2.PIN_D / 2, obs, cen, rad)
    # short leg: from the entry face out to the bend; the tip sits `depth` past the entry face
    L1, L2 = legs
    tip = entry + ax * depth
    bend = tip - ax * (L2 - KEY_AF / 2)
    short = _seg_gap(entry - ax * 0.05, bend, KEY_R, obs, cen, rad)
    # long leg: from the bend, perpendicular to the short leg, swung in KEY_STEP steps (0 deg = as near +Z as it goes)
    zw = np.array([0.0, 0.0, 1.0])
    e1 = zw - ax * (zw @ ax)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    obs_l = obs + body
    cen_l = np.array([o.c for o in obs_l])
    rad_l = np.array([o.r for o in obs_l])
    n = int(round(360 / KEY_STEP))
    free, gaps, ends = [], [], []
    for i in range(n):
        a = math.radians(i * KEY_STEP)
        u = e1 * math.cos(a) + e2 * math.sin(a)
        end_ = bend + u * (L1 - KEY_AF / 2)
        g, w = _seg_gap(bend, end_, KEY_R, obs_l, cen_l, rad_l)
        gaps.append((g, w))
        free.append(g >= KEY_NEED)
        ends.append(end_)
    arcs = []
    if all(free):
        arcs = [(-180.0, 180.0)]
    elif any(free):
        start = free.index(False)
        cur = None
        for k in range(1, n + 1):
            i = (start + k) % n
            if free[i]:
                cur = [k, k] if cur is None else [cur[0], k]
            elif cur is not None:
                arcs.append(cur)
                cur = None
        if cur is not None:
            arcs.append(cur)
        arcs = [(((start + a) % n) * KEY_STEP, ((start + a) % n) * KEY_STEP + (b - a) * KEY_STEP) for a, b in arcs]
    widest = max((b - a for a, b in arcs), default=-1.0)
    blockers = sorted({w for g, w in gaps if g < KEY_NEED and w})
    # the free long-leg direction nearest straight up (how the key would be held), for the keep-out
    up = max((i for i in range(n) if free[i]), key=lambda i: ends[i][2], default=None)
    key = (entry, bend, ends[up]) if up is not None else None
    return dict(pin=pin, short=short, arcs=arcs, widest=widest, blockers=blockers, bend=bend, key=key,
                pin_seg=(exitp, exitp + ax * depth))


def key_ok(r):
    return r["pin"][0] >= KEY_NEED and r["short"][0] >= KEY_NEED and r["widest"] >= KEY_ARC_NEED


def key_pushout(lay, d, others_in, exit_side=None, depths=(3.0,), npos=17, rolls=ROLL_TOL, legs=KEY_LEGS):
    """Check of digit d's key push-out over its travel and roll, with the couplers `others_in` still in the bay at all their
    positions and rolls (fast model). The lid is off; the collar's lid-screw tabs stay. Returns a summary dict."""
    F = fixed_sets()
    obs_fixed = list(F["open"])                      # lid off: the collar's lid-screw tabs stay
    others = []
    for o in others_in:
        for s in positions(o, npos):
            for dr in rolls:
                for p in G.placed(o, s, lay[o][0] + dr, lay[o][1], lay[o][2]):
                    others.append(G.Piece(f"{o} {p.name}", p.pts))
    es = lay[d][1] if exit_side is None else exit_side
    out = {}
    for depth in depths:
        rows = []
        for s in positions(d, npos):
            for dr in rolls:
                r = key_case(d, s, lay[d][0] + dr, es, depth, obs_fixed, others, legs)
                rows.append((s, dr, r))
        ok = [x for x in rows if key_ok(x[2])]
        open_ok = [x for x in rows if x[0] == 0.0 and key_ok(x[2])]
        out[depth] = dict(rows=rows, ok=len(ok), all=len(rows), open_ok=len(open_ok), open_all=len(rolls))
    return out


def key_checks(lay, order, npos=17):
    """Check 5: every no-tab digit's key push-out, with the couplers after it in the release order still in the bay."""
    say(f"\n5. Key push-out (digits with no tab): a {KEY_AF} mm hex key (legs {KEY_LEGS[0]:.0f} / {KEY_LEGS[1]:.0f}, DEFAULT), "
        f"its short leg along the pin from the side opposite the pin's exit side, the tip pushing the pin {C2.PUSH:.1f} "
        f"(designed: both loops free, the pin still held in the exit wall) and 4.0 (the pin pushed right out); the long "
        f"leg swung round in {KEY_STEP:.0f} deg steps. Lid off (the collar's lid-screw tabs stay). Works = the pushed pin, the "
        f"short leg and the long leg clear everything by >= {KEY_NEED} and the long leg has a free arc >= {KEY_ARC_NEED:.0f} deg; "
        f"{npos} positions x {len(ROLL_TOL)} rolls; obstacles as the access check plus the own crimp and knot")
    out = {}
    for k, d in enumerate(order):
        if C2.has_tab(d):
            continue
        rest = order[k + 1:]
        res = key_pushout(lay, d, rest, depths=(C2.PUSH, 4.0), npos=npos)
        say_key(d, res, lay[d][1], rest, f"{k + 1}. {d}")
        rows = res[C2.PUSH]["rows"]
        ok_s = sorted({x[0] for x in rows if all(key_ok(y[2]) for y in rows if y[0] == x[0])})
        tm = C2.travel_max(d)
        if ok_s:
            say(f"      works at every roll from travel {ok_s[0]:.2f} mm (of 0 .. {tm:.2f}) on: {len(ok_s)} of {npos} positions "
                f"({(tm - ok_s[0]) / tm * 100:.0f} % of the travel); not at the open stop")
        out[d] = res
    return out


def say_key(d, res, exit_side, others_in, title):
    say(f"   {title}: {d}'s pin pushed toward its coupler side {exit_side:+d} (key from the other side); couplers still "
        f"in: {', '.join(others_in) or 'none'}")
    for depth, r in res.items():
        rows = r["rows"]
        say(f"      push {depth:.1f} mm: {r['ok']}/{r['all']} positions x rolls work (open stop: {r['open_ok']}/{r['open_all']})")
        worst_pin = min(rows, key=lambda x: x[2]["pin"][0])
        worst_short = min(rows, key=lambda x: x[2]["short"][0])
        worst_arc = min(rows, key=lambda x: x[2]["widest"])
        say(f"         pushed pin's end: worst {worst_pin[2]['pin'][0]:.2f} ({worst_pin[2]['pin'][1]}) at travel "
            f"{worst_pin[0]:.1f}, roll {worst_pin[1]:+.0f}")
        say(f"         key's short leg: worst {worst_short[2]['short'][0]:.2f} ({worst_short[2]['short'][1]}) at travel "
            f"{worst_short[0]:.1f}, roll {worst_short[1]:+.0f}")
        say(f"         long leg's widest free arc: smallest {worst_arc[2]['widest']:.0f} deg at travel {worst_arc[0]:.1f}, "
            f"roll {worst_arc[1]:+.0f}; blocked by {', '.join(worst_arc[2]['blockers'][:4]) or '-'}")
        bad = [x for x in rows if not key_ok(x[2])]
        if bad:
            ss = sorted({round(x[0], 1) for x in bad})
            say(f"         fails at travel {ss[0]:.1f} .. {ss[-1]:.1f} ({len(bad)} cases), e.g. "
                + "; ".join(f"travel {x[0]:.1f} roll {x[1]:+.0f}: pin {x[2]['pin'][0]:.2f}, short leg {x[2]['short'][0]:.2f}"
                            f" ({x[2]['short'][1]}), arc {x[2]['widest']:.0f}" for x in bad[:3]))


# ------------------------------------------------------------------ OCC confirmation with the real solids
def real(d, s, roll, side, end, pulled=False):
    from build123d import Compound
    return Compound(list(C2.coupler_in_bay(d, s, roll=roll, side=side, end=end, pulled=pulled).values()))


def occ_confirm(lay, worst, fixed_worst):
    """Re-measure the worst pair and fixed-part cases with OCC distances between the real solids."""
    from build123d import Compound
    say("\n3. OCC check of the worst cases with the real solids (fast model minus 0.02 vs OCC)")
    worst = sorted(worst, key=lambda w: w[0])[:6]
    for g, a, b, state, w in worst:
        sa, ra, sb, rb, _ = w
        A = real(a, sa, lay[a][0] + ra, lay[a][1], lay[a][2], pulled=(state == "pull_a"))
        B = real(b, sb, lay[b][0] + rb, lay[b][1], lay[b][2], pulled=(state == "pull_b"))
        say(f"   {a}/{b} {state:6s} travel {sa:.1f}/{sb:.1f}, roll {lay[a][0] + ra:+.0f}/{lay[b][0] + rb:+.0f}: fast {g:.3f}, "
            f"OCC {A.distance_to(B):.3f}")
    t0 = time.time()
    collar, lid = FW.build_collar(), FW.build_lid()
    env = FW.envelopes()
    from bay_geom import tray_tongues, screw_heads
    things = {"collar": collar, "lid (closed)": lid, "tray tongues": Compound(tray_tongues()),
              "wrist screw heads": Compound(screw_heads())}
    things.update(env)
    collar_nt = collar - FW.lid_tabs()
    say(f"   (built the real collar and lid in {time.time() - t0:.0f} s)")
    for d, (g, s, r, state, who) in fixed_worst.items():
        C = real(d, s, r, lay[d][1], lay[d][2], pulled=(state == "pull"))
        bh = collar_nt & FW.box(-60, 60, -FW.BH - 0.45, FW.YB - 5, -60, 60)
        best = min((C.distance_to(v), k) for k, v in things.items() if k != "collar")
        say(f"   {d:6s} {state:4s} travel {s:.1f}, roll {r:+.0f}: fast {g:.3f} ({who}); OCC nearest {best[1]} {best[0]:.3f}, "
            f"collar behind the bay face (lid-screw tabs taken off) {C.distance_to(bh):.3f}, with the tabs "
            f"{C.distance_to(collar):.3f} (the whole collar would count the crimp's 0.5 open-stop gap)")
    return collar, lid, env


def fixed_worst_cases(lay, npos=17):
    """Per digit, the worst rest and pulled fixed-part case: (gap, travel, roll, state, who)."""
    out = {}
    F = fixed_sets()
    for d in C2.DIGITS:
        best = (math.inf, None, None, None, None)
        for s in positions(d, npos):
            for dr in ROLL_TOL:
                r = lay[d][0] + dr
                for state in ("rest", "pull"):
                    pcs = G.placed(d, s, r, lay[d][1], lay[d][2], pulled=(state == "pull"))
                    g, who = G.min_dist(pcs, F["base"])
                    w = min(G.inner_clearance(p.pts) for p in pcs) - G.TOL
                    if w < g:
                        g, who = w, ("coupler", "bay wall")
                    if state == "pull":
                        g -= NEED_FIXED - NEED_PULL                    # rank against its own need
                    if g < best[0]:
                        best = (g, s, r, state, who)
        g, s, r, state, who = best
        out[d] = (g + (NEED_FIXED - NEED_PULL if state == "pull" else 0.0), s, r, state, f"{who[1]} ({who[0]})")
    return out


# ------------------------------------------------------------------ keep-out and render exports
def hull_solid(pts):
    from scipy.spatial import ConvexHull
    from build123d import Face, Shell, Solid, Vector, Wire
    h = ConvexHull(pts)
    faces = []
    for simp, eq in zip(h.simplices, h.equations):
        tri = pts[simp]
        n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
        if n @ eq[:3] < 0:
            tri = tri[[0, 2, 1]]
        faces.append(Face(Wire.make_polygon([Vector(*p) for p in tri], close=True)))
    return Solid(Shell(faces))


KO_TOL = 0.2               # keep-out hulls: tessellation chord tolerance
KO_GRID = 0.25             # ... hull points snapped to this grid and de-duplicated (keeps the STEP small)
KO_INFLATE = 0.4           # ... every vertex then pushed this far out from the piece's centre (covers the chord sag,
                           # the grid snap and the 5 deg roll steps)
_KO_LOCAL = {}


def _ko_local(side, end):
    """Coarse local pieces for the keep-out: {name: (rest pts, pulled pts)}, inflated KO_TOL from each piece's centre."""
    if (side, end) not in _KO_LOCAL:
        body = C2.make_coupler(side, plain=(end == 0))
        pin, tab = C2.make_pin_tab(side, False, end)
        pp, tp = C2.make_pin_tab(side, True, end)
        crimp, knot = C2.stack_pieces(side)
        out = {}
        for k, (a, b_) in {"body": (body, body), "pin": (pin, pp), "tab": (tab, tp), "crimp": (crimp, crimp),
                           "knot": (knot, knot)}.items():
            if a is None:                            # no tab
                continue
            pair = []
            for sol in (a, b_):
                q = G.hull_pts(sol, KO_TOL)
                q = np.unique(np.round(q / KO_GRID) * KO_GRID, axis=0)
                q = G.hull_pts_np(q)
                c = q.mean(axis=0)
                v = q - c
                n = np.linalg.norm(v, axis=1, keepdims=True)
                pair.append(q + v / np.maximum(n, 1e-9) * KO_INFLATE)
            out[k] = pair
        _KO_LOCAL[(side, end)] = out
    return _KO_LOCAL[(side, end)]


def export_keepout(lay, acc, keys=None):
    """Keep-out for job R2: per digit and piece, the convex hull of the piece over its whole travel (both ends; a translation
    sweep of a convex shape is the hull of its end copies), rolls -10 .. +10 (5 steps) and rest + pulled; plus each ring's
    access path: the hull of the Ø3 probes actually used (one per reachable ring position). Built from coarse tessellations
    (KO_TOL), snapped to KO_GRID and pushed KO_INFLATE outward, which keeps the STEP small (fine hulls made 250 MB)."""
    from build123d import Compound, export_step
    solids, names = [], []
    for d in C2.DIGITS:
        r0, sd, en = lay[d]
        for k in G.PIECE_NAMES:
            if k not in _ko_local(sd, en):
                continue
            pts = []
            for s in (0.0, C2.travel_max(d)):
                for dr in (-10.0, -5.0, 0.0, 5.0, 10.0):
                    R, t = G.frame_np(d, s, r0 + dr)
                    for q in (_ko_local(sd, en)[k] if k in ("pin", "tab") else _ko_local(sd, en)[k][:1]):
                        pts.append(q @ R.T + t)
            sol = hull_solid(np.vstack(pts))
            sol.label = f"{d} {k} swept"
            solids.append(sol)
            names.append(sol.label)
        dirs = acc.get(d, {}).get("dirs", {}) if acc else {}
        if dirs:
            pts = []
            for (s, dr), (g, (tilt, az, v), who) in dirs.items():
                p0, _ = ring_point(d, s, r0 + dr, sd, en)
                p1 = p0 + v * (PROBE_TOP_Z - p0[2]) / v[2]
                e1 = np.cross(v, [0.0, 1.0, 0.0])
                e1 /= np.linalg.norm(e1)
                e2 = np.cross(v, e1)
                rr = (PROBE_R + 0.05) / math.cos(math.pi / 16)          # 16-gon round the Ø3 probe
                for k16 in range(16):
                    a16 = 2 * math.pi * k16 / 16
                    off = (e1 * math.cos(a16) + e2 * math.sin(a16)) * rr
                    pts.append(np.array([p0 + off, p1 + off]))
            sol = hull_solid(np.vstack(pts))
            sol.label = f"{d} ring access path"
            solids.append(sol)
            names.append(sol.label)
    for d, res in (keys or {}).items():           # no-tab digits: the hex key (short + long leg as held) and the pushed pin
        pts = []
        for s, dr, r in res[C2.PUSH]["rows"]:
            if not key_ok(r) or r["key"] is None:
                continue
            for a, b_, rr in ((r["key"][0], r["key"][1], KEY_R), (r["key"][1], r["key"][2], KEY_R),
                              (r["pin_seg"][0], r["pin_seg"][1], C2.PIN_D / 2)):
                v = (b_ - a) / np.linalg.norm(b_ - a)
                e1 = np.cross(v, [0.0, 0.0, 1.0]) if abs(v[2]) < 0.9 else np.cross(v, [1.0, 0.0, 0.0])
                e1 /= np.linalg.norm(e1)
                e2 = np.cross(v, e1)
                for k8 in range(8):
                    a8 = 2 * math.pi * k8 / 8
                    off = (e1 * math.cos(a8) + e2 * math.sin(a8)) * (rr + 0.05) / math.cos(math.pi / 8)
                    pts += [a + off, b_ + off]
        if pts:
            sol = hull_solid(np.array(pts))
            sol.label = f"{d} key path"
            solids.append(sol)
            names.append(sol.label)
    export_step(Compound(solids), os.path.join(OUT, "bay_keepout.step"))
    say(f"\n6. Keep-out exported: export/bay_keepout.step, {len(solids)} solids: " + "; ".join(names))
    bb = Compound(solids).bounding_box()
    say(f"   overall x {bb.min.X:.2f} .. {bb.max.X:.2f}, y {bb.min.Y:.2f} .. {bb.max.Y:.2f}, z {bb.min.Z:.2f} .. {bb.max.Z:.2f}")
    return solids


def export_render_sets(lay, worst, collar, lid, env):
    """STEP files for renders: the collar with all five couplers at a few positions."""
    from build123d import Compound, export_step
    sets = {"open": {d: 0.0 for d in C2.DIGITS}, "closed": {d: C2.travel_max(d) for d in C2.DIGITS},
            "mid": {d: C2.travel_max(d) / 2 for d in C2.DIGITS}}
    g, a, b, state, w = sorted(worst, key=lambda x: x[0])[0]
    sets["worst_pair"] = {d: C2.travel_max(d) / 2 for d in C2.DIGITS}
    sets["worst_pair"][a], sets["worst_pair"][b] = w[0], w[2]
    for nm, pos in sets.items():
        parts = []
        for d in C2.DIGITS:
            parts += list(C2.coupler_in_bay(d, pos[d]).values())
        export_step(Compound(parts), os.path.join(OUT, f"bay_couplers_{nm}.step"))
    export_step(collar, os.path.join(OUT, "bay_collar.step"))
    lids = [lid] + [env[k] for k in ("switch_board", "switch", "led", "switch_tails_and_plug")]
    export_step(Compound(lids), os.path.join(OUT, "bay_lid.step"))
    export_step(Compound([v for k, v in env.items() if k not in ("switch_board", "switch", "led",
                                                                   "switch_tails_and_plug")]),
                os.path.join(OUT, "bay_envelopes.step"))
    say(f"   render sets: export/bay_couplers_{{{','.join(sets)}}}.step, bay_collar.step, bay_lid.step, bay_envelopes.step "
        f"(worst pair {a}/{b} {state} at travel {w[0]:.1f}/{w[2]:.1f})")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(OUT, exist_ok=True)
    if "--search" in sys.argv:
        search()
        return
    if "--keepout" in sys.argv:                      # access + keep-out only (writes bay_keepout.step)
        lay = layout()
        order = tuple(P.COUPLER_RELEASE_ORDER)
        acc = access(lay, order)
        export_keepout(lay, acc, key_checks(lay, order))
        return
    lay, worst = main_checks()
    fw = fixed_worst_cases(lay)
    collar, lid, env = occ_confirm(lay, worst, fw)
    order = tuple(P.COUPLER_RELEASE_ORDER)
    acc = access(lay, order)
    keys = key_checks(lay, order)
    export_keepout(lay, acc, keys)
    export_render_sets(lay, worst, collar, lid, env)
    if "--roll" in sys.argv:
        say("\n7. Roll room: how far each coupler can turn from its design roll (others anywhere at their design rolls) "
            "before it comes under 0.5 / 1.0 (need) and before it touches (0)")
        for d in C2.DIGITS:
            rr = roll_room(lay, d)
            say(f"   {d:6s}: under the need at {rr[-1].get('need', '< -90')} / {rr[1].get('need', '> +90')} deg; touches at "
                f"{rr[-1].get('touch', '< -90')} / {rr[1].get('touch', '> +90')} deg")
    with open(os.path.join(OUT, "bay_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(LINES) + "\n")


if __name__ == "__main__":
    main()
