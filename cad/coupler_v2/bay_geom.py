"""Fast clearance geometry for the coupler_v2 bay checks (used by bay_check.py).

Every shape here is taken from the real built solids: the couplers from coupler_v2's builders, the fixed parts from
forearm_wrist_v1's builders (arms, clips, joint pads, lid tabs and pads, envelopes) plus the bay's inner surface as an
exact rounded-rectangle section (forearm_wrist_v1.inner_half). Each solid is reduced to the convex hull of its tessellation
vertices (the hull of a non-convex part, e.g. the coupler's slot or the tab's ring hole, is filled in: conservative), and
distances between hulls come from GJK. Hull vertices lie on the true surface, so a hull can sit up to the tessellation
tolerance (TOL) inside a curved face: every reported distance has TOL subtracted. bay_check.py confirms the worst cases
with OCC distances between the real solids.
"""

import math
import os
import sys

import numpy as np
from scipy.spatial import ConvexHull

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
for sub in ("params", os.path.join("cad", "coupler_v2"), os.path.join("cad", "forearm_wrist_v1")):
    sys.path.insert(0, os.path.join(_repo, sub))
import odin_params as P  # noqa: E402
import coupler_v2 as C2  # noqa: E402
import forearm_wrist_v1 as FW  # noqa: E402  (read-only: builders and envelopes; importing builds nothing)

TOL = 0.02


# ------------------------------------------------------------------ convex pieces
class Piece:
    __slots__ = ("name", "pts", "c", "r")

    def __init__(self, name, pts):
        self.name = name
        self.pts = np.ascontiguousarray(pts, dtype=float)
        self.c = self.pts.mean(axis=0)
        self.r = float(np.sqrt(((self.pts - self.c) ** 2).sum(axis=1).max()))

    def moved(self, R, t, name=None):
        return Piece(name or self.name, self.pts @ R.T + t)


def hull_pts(solid, tol=TOL):
    v, _ = solid.tessellate(tol)
    a = np.array([[p.X, p.Y, p.Z] for p in v])
    try:
        return a[ConvexHull(a).vertices]
    except Exception:
        return a


def hull_pts_np(a):
    """Hull vertices of a point array."""
    try:
        return a[ConvexHull(a).vertices]
    except Exception:
        return a


def pieces_of(solid, name, tol=TOL):
    """One Piece per solid of `solid` (a Compound of several solids gives several pieces)."""
    sols = solid.solids() if hasattr(solid, "solids") else [solid]
    return [Piece(name if len(sols) == 1 else f"{name}#{i}", hull_pts(s, tol)) for i, s in enumerate(sols)]


def is_convex(solid, tol=0.01):
    a = hull_pts(solid)
    try:
        hv = ConvexHull(a).volume
    except Exception:
        return False
    return abs(hv - solid.volume) <= tol * max(solid.volume, 1e-9) + 0.05


# ------------------------------------------------------------------ GJK distance between two point sets' hulls
# The simplex step uses closed-form closest points (Ericson, Real-Time Collision Detection, 5.1) on plain floats.
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _comb(pts, ws):
    return (sum(p[0] * w for p, w in zip(pts, ws)), sum(p[1] * w for p, w in zip(pts, ws)),
            sum(p[2] * w for p, w in zip(pts, ws)))


def _seg(a, b):
    ab = _sub(b, a)
    den = _dot(ab, ab)
    t = -_dot(a, ab) / den if den > 1e-18 else 0.0
    if t <= 0.0:
        return a, [a]
    if t >= 1.0:
        return b, [b]
    return (a[0] + t * ab[0], a[1] + t * ab[1], a[2] + t * ab[2]), [a, b]


def _tri(a, b, c):
    """Closest point to the origin on triangle abc (Ericson 5.1.5, p = origin)."""
    ab, ac = _sub(b, a), _sub(c, a)
    ap = (-a[0], -a[1], -a[2])
    d1, d2 = _dot(ab, ap), _dot(ac, ap)
    if d1 <= 0 and d2 <= 0:
        return a, [a]
    bp = (-b[0], -b[1], -b[2])
    d3, d4 = _dot(ab, bp), _dot(ac, bp)
    if d3 >= 0 and d4 <= d3:
        return b, [b]
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        v = d1 / (d1 - d3)
        return (a[0] + v * ab[0], a[1] + v * ab[1], a[2] + v * ab[2]), [a, b]
    cp = (-c[0], -c[1], -c[2])
    d5, d6 = _dot(ab, cp), _dot(ac, cp)
    if d6 >= 0 and d5 <= d6:
        return c, [c]
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        w = d2 / (d2 - d6)
        return (a[0] + w * ac[0], a[1] + w * ac[1], a[2] + w * ac[2]), [a, c]
    va = d3 * d6 - d5 * d4
    if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0:
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        bc = _sub(c, b)
        return (b[0] + w * bc[0], b[1] + w * bc[1], b[2] + w * bc[2]), [b, c]
    den = va + vb + vc
    if abs(den) < 1e-30:
        return _seg(a, b) if _dot(a, a) < _dot(c, c) else _seg(b, c)
    v, w = vb / den, vc / den
    return (a[0] + ab[0] * v + ac[0] * w, a[1] + ab[1] * v + ac[1] * w, a[2] + ab[2] * v + ac[2] * w), [a, b, c]


def _tet(a, b, c, d):
    """Closest point to the origin on tetrahedron abcd; None if the origin is inside."""
    best, bset, bd = None, None, math.inf
    inside = True
    for p, q, r, s in ((a, b, c, d), (a, c, d, b), (a, d, b, c), (b, d, c, a)):
        n = _cross(_sub(q, p), _sub(r, p))
        so = -_dot(n, p)                     # origin side
        sd = _dot(n, _sub(s, p))             # opposite vertex side
        if so * sd < -1e-18 or (abs(sd) < 1e-18):
            inside = False
            v, sset = _tri(p, q, r)
            dd = _dot(v, v)
            if dd < bd:
                best, bset, bd = v, sset, dd
    if inside:
        return None, None
    return best, bset


def gjk(A, B, max_it=60):
    """Distance between the convex hulls of the point arrays A and B (0 if they intersect)."""
    v = tuple(A[0] - B[0])
    S = [v]
    for _ in range(max_it):
        vn = np.array(v)
        w = tuple(A[np.argmax(A @ -vn)] - B[np.argmax(B @ vn)])
        vv = _dot(v, v)
        if vv < 1e-18:
            return 0.0
        if vv - _dot(v, w) <= 1e-10 * max(vv, 1.0):
            return math.sqrt(vv)
        if any(w == p for p in S):
            return math.sqrt(vv)
        S.append(w)
        if len(S) == 2:
            v, S = _seg(*S)
        elif len(S) == 3:
            v, S = _tri(*S)
        else:
            v, S = _tet(*S)
            if v is None:
                return 0.0
    return math.sqrt(_dot(v, v))


def dist(a, b, cutoff=math.inf):
    """GJK distance between two Pieces (minus TOL), or a lower bound > cutoff from the bounding spheres."""
    lb = float(np.linalg.norm(a.c - b.c)) - a.r - b.r
    if lb > cutoff:
        return lb
    return gjk(a.pts, b.pts) - TOL


def min_dist(As, Bs, cutoff=math.inf):
    best, who = math.inf, None
    for a in As:
        for b in Bs:
            d = dist(a, b, min(cutoff, best))
            if d < best:
                best, who = d, (a.name, b.name)
    return best, who


# ------------------------------------------------------------------ the bay's inner surface (exact section)
def inner_clearance(pts):
    """Smallest distance from points inside the bay to its inner surface (the collar's loft inset by SHELL_WALL; the same
    surface carries the lid above z 2). Negative = outside. For a convex piece the minimum is at a vertex."""
    y = pts[:, 1]
    w0, w1 = FW.W_0, FW.W_B
    t0, t1 = FW.T_0, FW.T_B
    f = (y - FW.Y0) / (FW.YB - FW.Y0)
    w = w0 + f * (w1 - w0)
    t = t0 + f * (t1 - t0)
    hw, hh, rc = w / 2 - FW.WALL, t / 2 - FW.WALL, FW.FRAC * t - FW.WALL
    qx = np.abs(pts[:, 0]) - (hw - rc)
    qz = np.abs(pts[:, 2]) - (hh - rc)
    outside = np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - rc
    return float((-outside).min())


def check_inner_section():
    """Compare inner_clearance with FW.inner_half (they must agree)."""
    errs = []
    for y in (-5.0, -20.0, -47.0):
        hw, hh, rc = FW.inner_half(y)
        for (x, z) in ((0, 0), (hw - 1, 0), (0, -hh + 1), (hw - rc + (rc - 1) * 0.7071, -hh + rc - (rc - 1) * 0.7071)):
            errs.append(abs(inner_clearance(np.array([[x, y, z]])) - 1.0) if (x, z) != (0, 0) else 0.0)
    return max(errs)


# ------------------------------------------------------------------ fixed parts in the bay
def tray_tongues():
    """The future tray's two tongues (TRAY_TONGUE): CSK_PAD + gap in from the collar's inner surface, t thick."""
    from build123d import Plane, Polygon, Pos, extrude
    TG = P.TRAY_TONGUE
    y0, y1 = TG["y"]
    z0, z1 = TG["z"]
    out = []
    for sx in (-1, 1):
        xo = lambda y: FW.inner_half(y)[0] - P.CSK_PAD - TG["gap"]          # noqa: E731
        pts = [(sx * xo(y0), y0), (sx * (xo(y0) - TG["t"]), y0), (sx * (xo(y1) - TG["t"]), y1), (sx * xo(y1), y1)]
        out.append(Pos(0, 0, z0) * extrude(Plane.XY * Polygon(*pts, align=None), amount=z1 - z0, dir=(0, 0, 1)))
        # dir: the mirrored outline (sx -1) winds the other way, so its own normal put that tongue at z -25 .. -12
    return out


def screw_heads():
    """The 4 wrist screws' washers and heads on the bay face (DIN 912 M3 + washer, forearm_wrist_v1 sizes)."""
    out = []
    for x, z in P.WRIST_SCREWS:
        out.append(FW.rod(FW.WASHER_D / 2, (x, -FW.BH, z), (x, -FW.BH - FW.WASHER_T, z)))
        out.append(FW.rod(FW.HEAD_D / 2, (x, -FW.BH - FW.WASHER_T, z), (x, FW.HEAD_TOP_Y, z)))
    return out


def fixed_solids(lid_closed=True):
    """{name: solid} of the fixed parts (other than the bay's inner surface, the bay face and the comb plane)."""
    F = {}
    for i, a in enumerate(FW.arms()):
        F[f"collar arm {i}"] = a
    for i, c in enumerate(FW.bayface_clips()):
        F[f"collar bay-face clip {i // 2}{'ab'[i % 2]}"] = c
    for i, c in enumerate(FW.floor_clips()):
        F[f"collar floor clip {i // 2}{'ab'[i % 2]}"] = c
    for i, j in enumerate(FW.joint_pads()):
        F[f"collar joint pad {'-+'[i]}x"] = j
    for i, t in enumerate(tray_tongues()):
        F[f"tray tongue {'-+'[i]}x"] = t
    for i, h in enumerate(screw_heads()):
        F[f"wrist screw {i // 2} {'washer' if i % 2 == 0 else 'head'}"] = h
    # the screwed lid's fixing (R2b): the collar's two lid-screw tabs always; the lid's pads round the screws when it is on
    for t in FW.lid_tabs().solids():
        F[f"collar lid-screw tab {'thumb' if t.center().X < 0 else 'little'} side"] = t
    if lid_closed:
        for t in FW.lid_pads().solids():
            F[f"lid pad {'thumb' if t.center().X < 0 else 'little'} side"] = t
    env = FW.envelopes()
    lid_parts = ("switch_board", "switch", "led", "switch_tails_and_plug")
    for k, s in env.items():
        if k in lid_parts and not lid_closed:
            continue
        F[k] = s
    return F


def lid_screw_parts():
    """The collar's two lid-screw tabs and the lid's pads round the lid screws (reported on their own as well; since R2b
    they are also in fixed_solids())."""
    F = {}
    for i, s in enumerate(FW.lid_tabs().solids()):
        F[f"collar lid-screw tab {i}"] = s
    for i, s in enumerate(FW.lid_pads().solids()):
        F[f"lid pad {i}"] = s
    return F


def fixed_pieces(solids, slice_mm=2.0):
    """Convex pieces of the fixed solids; a non-convex one is cut into slice_mm cubes first (hull of each cut)."""
    from build123d import Box, Pos
    out = []
    for name, s in solids.items():
        for k, sol in enumerate(s.solids()):
            nm = name if len(s.solids()) == 1 else f"{name}#{k}"
            if is_convex(sol):
                out.append(Piece(nm, hull_pts(sol)))
                continue
            bb = sol.bounding_box()
            nx, ny, nz = (max(1, math.ceil(v / slice_mm)) for v in (bb.size.X, bb.size.Y, bb.size.Z))
            for i in range(nx):
                for j in range(ny):
                    for kk in range(nz):
                        c = Pos(bb.min.X + (i + 0.5) * bb.size.X / nx, bb.min.Y + (j + 0.5) * bb.size.Y / ny,
                                bb.min.Z + (kk + 0.5) * bb.size.Z / nz)
                        cell = c * Box(bb.size.X / nx + 1e-3, bb.size.Y / ny + 1e-3, bb.size.Z / nz + 1e-3)
                        part = sol & cell
                        if part is None or not part.solids() or part.volume < 1e-4:
                            continue
                        for q in part.solids():
                            out.append(Piece(nm, hull_pts(q)))
    return out


# ------------------------------------------------------------------ couplers
PIECE_NAMES = ("body", "pin", "tab", "crimp", "knot")


def local_pieces(side, end):
    """Coupler pieces in the coupler frame for one tab side and ring end: rest and pulled (pin + tab moved by
    side x STROKE). Ring end 0 = no tab: body, flush pin (pulled = pushed PUSH toward `side`), crimp, knot."""
    body = C2.make_coupler(side)
    pin, tab = C2.make_pin_tab(side, pulled=False, end=end)
    pp, tp = C2.make_pin_tab(side, pulled=True, end=end)
    crimp, knot = C2.stack_pieces(side)
    if end == 0:                                     # no tab: the plain-pin body; "pulled" = the pin pushed out by the key
        body = C2.make_coupler(side, plain=True)
    rest = {"body": body, "pin": pin, "tab": tab, "crimp": crimp, "knot": knot}
    pulled = dict(rest, pin=pp, tab=tp)
    return ({k: Piece(k, hull_pts(v)) for k, v in rest.items() if v is not None},
            {k: Piece(k, hull_pts(v)) for k, v in pulled.items() if v is not None})


_LOCAL = {}


def local(side, end):
    if (side, end) not in _LOCAL:
        _LOCAL[(side, end)] = local_pieces(side, end)
    return _LOCAL[(side, end)]


def frame_np(d, s, roll_deg):
    """(R, t): the coupler frame of digit d at travel s and total roll roll_deg, as coupler_v2.frame() (numpy copy, for
    speed; bay_check.py asserts it equals frame())."""
    a, u = C2.tendon_line(d)
    a, u = np.array([a.X, a.Y, a.Z]), np.array([u.X, u.Y, u.Z])
    pf = a + u * (C2.CPL_Y0 / u[1]) + u * s
    origin = pf + u * C2.PIN_FROM_FRONT
    yc = -u
    z0 = np.array([0.0, 0.0, 1.0]) - yc * yc[2]
    z0 /= np.linalg.norm(z0)
    x0 = np.cross(yc, z0)
    r = math.radians(roll_deg)
    zc = z0 * math.cos(r) + x0 * math.sin(r)
    xc = x0 * math.cos(r) - z0 * math.sin(r)
    R = np.column_stack([xc, np.cross(zc, xc), zc])
    return R, origin


def placed(d, s, roll_deg, side, end, pulled=False, names=PIECE_NAMES):
    rest, pull = local(side, end)
    src = pull if pulled else rest
    R, t = frame_np(d, s, roll_deg)
    return [src[k].moved(R, t, k) for k in names if k in src]          # a no-tab digit has no "tab"


def tendon_piece(d, r=P.TENDON_D / 2):
    """Digit d's tendon along its whole line in the bay (bay face to comb), as a thin rod (a Piece)."""
    from build123d import Vector
    p0, p1 = C2.point_at_y(d, -FW.BH), C2.point_at_y(d, C2.YB)
    return Piece(f"{d} tendon", hull_pts(FW.rod(r, p0, p1), 0.01))


def face_clearance(pieces):
    """Distance to the bay face (y = -5, toward +Y) and to the comb plane (y = YB, toward -Y)."""
    ymax = max(p.pts[:, 1].max() for p in pieces)
    ymin = min(p.pts[:, 1].min() for p in pieces)
    return -FW.BH - ymax, ymin - C2.YB
