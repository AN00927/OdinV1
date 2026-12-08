"""Mirror of the REAL palm frame (cad/palm_frame_v1 build_frame()) in Fusion: design `frame`.

IN PROGRESS: this module builds the shell (job 7a of notes/briefs/2026-12-01_real-part-mirrors.md), the sheath tunnels,
the free tendon and its mouth (job 7b) and the wire gallery (job 7c). Job 7d (the thenar module's seat, the mount inserts,
the thumb's clearance cut, the hub, the service loop, the shelf trim) extends the same build; see "How 7d plugs in".

build123d (cad/palm_frame_v1/palm_frame_v1.py + cad/palm_layout_v0 + params/) stays the source of truth; this rebuilds the
same printed PETG part in Fusion with a readable timeline (Odinv1 / real_history / palm_frame_v1 / frame, a new version
each run), in the frame of cad/palm_frame_v1/export/frame.step: the hand frame (D-024), +X toward the little finger, +Y
toward the fingertips, +Z the back of the hand, the wrist face at y = 0.

build_frame() adds everything first and then only cuts, so the frame at any stage is "the additions minus some of the
cuts", and the order of the cuts does not change the shape. Job 7a builds:
- the additions, in the source's order:
  1. PL.frame_outer(): two ruled lofts chained at the palm section (wrist section 62.5 x 43.3, corners R 10.825, at
     y 0 -> palm section 77.7 x 26, corners R 5, at y Y_PALM -> the same section at Y_FRONT_MAX), intersected with the
     stepped front (each block's x-range ends at that block's rear face);
  2. wrist_face_chamfer(): the EF_CHAMFER elephant-foot chamfer round the wrist face, cut as an exact ruled loft (the
     collar's construction);
  3. insert_pad("a"): the pad under the thenar module's ear a (a cylinder round the insert and its 45 deg sweep down
     into the frame: both cylinders, the slab through the axis and the top disc swept along v);
  4. shelves(): the four block shelves (box & the palm section's prism), each with its screw holes and counterbores
     (index: no insert_0, the M2's hole and counterbore instead), joined;
- these cuts: the harness slot, the 4 wrist-screw insert holes, the 2 dowel holes, the thenar-corner notch.
Job 7b adds these cuts:
- the five sheath tunnels, tube(route_wire(route, pre, post), SHEATH_TUNNEL_D / 2) for the four fingers (pre 1.0, post
  0.5) and the thumb (pre 1.0, post 0.0): each a pipe (Fusion's circle swept square to a path) along a sketch of locked
  points, lead - R 25 arc - straight - R 25 arc - lead. The joins are tangent, so the pipe is build123d's sweep with
  Transition.ROUND exactly (job 7b's sweep check: cylinders and tori, deviation 0.00000);
- the free tendon's hole, F.rod(CH / 2, tip - v 0.5, q + v 1.0): a pipe along a line between two locked points;
- free_tendon_mouth(tr): its 45 deg countersink, a revolve of the cone's half section about the rear wall's normal (U)
  through the point m where the hole meets the wall (m and U locked; MOUTH_RC, MOUTH_PAST dimensioned).
The routes come from research/calcs/tendon_routes.py, which uses numpy: they are ported below as plain maths
(finger_route, csc_segs, route_wire, thumb_route on top of job 4c's thumb_module.route(), free_values), checked offline
against build123d (scratch/mirrors/frame_7b_src.py --routes: <= 1.3e-10 mm) and guarded by the hashes of every function
followed. A route change in params/ (WRIST_*, COMB_*, SHEATH_*, BLOCK_*, MCP_*, THUMB_*) needs a re-run of this mirror.
Job 7c adds frame -= gallery_cut(), one group per branch of gallery_paths() (trunk, index, middle, ring, little, thumb,
hall), in that order. Each branch's centreline is a sketch of locked points (gallery_paths() ported as plain maths:
the layout's literal points, the ports from mcp_pin + WIRE_PORT, GALLERY_CORNER_SHIFT, the Hall start from the swing-axis
frame; checked offline against build123d, scratch/mirrors/frame_7c_src.py --points: <= 3.6e-15 mm). Its pieces are made
as new bodies and cut from the frame together (gallery_branch() is their union):
- a leg within 45 deg of +Y: F.rod, a pipe along the leg (GALLERY_D, HALL_WIRE_D or, after a port neck, PORT_NECK_D);
- any other leg: PL.rod_td_up's pointed teardrop on a plane square to the leg at its start, swept along it. The roof
  points along +Y projected square to the leg: the projection of a +Y reference line onto that plane (no computed angle);
  one roof line is at GAL_TD_ANGLE to it, both tangent to the circle;
- a port branch's neck: port_neck()'s cone, the revolve of its half section (m1 and m2 locked on the leg, the radii
  GALLERY_D / 2 and PORT_NECK_D / 2 square to it); m1's place (PORT_NECK_LEN) and the cone's length (PORT_NECK_FLANK and
  the leg's lean) are checked against the parameters;
- td_ball(): the revolve of a half section about the +Y line through the corner, the arc R GAL_BALL_R (HALL_BALL_R)
  from the bottom to the 45 deg cone's tangent point, the cone's line tangent to it at BALL_CONE_ANGLE to the axis.
A change of a gallery point (params' harness slot, MCP_*, BLOCK_BACK, THUMB_*, or the sources' literals) needs a re-run.

How 7d plugs in: _frame() below calls one function per group in the source's order; the comment `# job 7d:` marks where
its groups go (they are cuts, so any position after the shelves gives the same shape; the marked place keeps the timeline
in the source's order). Each new group function takes `body` (the frame body) and adds its own parameters in its own
_parameters_7d(), called from _parameters(); its hashes go into SOURCE_HASHES (the build_frame hash already covers the
whole function, so any edit to build_frame stops this run until the mirror is checked). The comparison target moves from
the scratch partial build to export/frame.step in 7d.

Numbers: params/ values keep their names and tags; constants of palm_frame_v1.py, palm_layout_v0.py and tendon_routes.py
are READ from them ([CAD]); computed values are Fusion expressions checked against the source's value; the inline numbers
of the build functions are [CAD] parameters naming where they come from. The insert pad's tilted frame (the mount screw
axis from params' thumb_frame() and THENAR_MOUNT_*) is placed by locked sketch points computed when the mirror runs, as
the index block's thumb cut (re-run the mirror after a THUMB_* or THENAR_MOUNT_* change). The run stops if any function or
assignment this mirror follows changes (SOURCE_HASHES).

Run inside Fusion with the loader in study/real_history/README.md: mirror_all.run(["palm_frame_v1/frame"]).
Plain Python: python -I study/real_history/palm_frame_v1/frame.py [--hashes | --values | --routes].
"""

import math
import os
import sys

if __name__ == "__main__":                    # plain Python: the source hashes and the pad frame
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _mirror as M  # noqa: E402

try:                                          # inside Fusion
    import adsk.core
    import adsk.fusion

    import _common as C
    from _common import Sketch, group, mm, param
    from _mirror import cad, check_same
except ImportError:                           # plain Python
    adsk = C = None

FOLDER = "palm_frame_v1"
NAME = "frame"
STAGE = "7c"                                  # what this module builds so far (7a shell; 7b tunnels; 7c gallery; 7d complete)
REPO = M.REPO
PF_SRC = M.cad_path("palm_frame_v1", "palm_frame_v1.py")
PL_SRC = M.cad_path("palm_layout_v0", "palm_layout_v0.py")
F1_SRC = M.cad_path("finger_v1", "finger_v1.py")
F2_SRC = M.cad_path("finger_v2", "finger_v2.py")
TR_SRC = M.cad_path("thumb_rig_v0", "thumb_rig_v0.py")
TV_SRC = M.cad_path("thumb_v1", "thumb_v1.py")
TRT_SRC = os.path.join(REPO, "research", "calcs", "tendon_routes.py")
PF, PL, F1, TR, TRT = "palm_frame_v1.py", "palm_layout_v0.py", "finger_v1.py", "thumb_rig_v0.py", "tendon_routes.py"
DIGITS = ("index", "middle", "ring", "little")
TRACE = False                                 # scratch(trace=True): print Fusion's volume after every group

# Short hashes of the code of every function / assignment this mirror follows (_mirror.source_hash: comments and spacing
# don't count, any other change does). If one changes the run stops: check the mirror against the new code, then store
# the new hash the message prints (python -I study/real_history/palm_frame_v1/frame.py --hashes).
FOLLOWED = {
    PF_SRC: ("build_frame", "wrist_face_chamfer", "insert_pad", "shelves", "screw2_shelf_voids", "MOUNT_PADS", "PAD_R",
             "INDEX_NO_INSERT", "M2_CB_D", "Y_UP", "DIGITS", "free_tendon_mouth", "V",
             "gallery_paths", "hall_path", "GALLERY_CORNER_SHIFT", "HALL_WIRE_D", "HALL_START", "HALL_PATH",
             "GALLERY_PORT_ENDS", "td_ball", "channel", "PORT_NECK_D", "PORT_NECK_LEN", "PORT_NECK_FLANK", "port_neck",
             "gallery_branch", "gallery_cut"),
    PL_SRC: ("frame_outer", "frame_section", "box", "Y_PALM", "FRAME_HALF_W", "PALM_R", "WRIST_R", "Y_FRONT_MAX",
             "WRIST_INSERT_L", "INSERT_D", "BW", "SHELF_T", "Y_NOTCH", "BLOCK_INSERTS", "U", "P0", "DS", "AX", "DIGITS",
             "route_wire", "tube", "V", "gallery_paths", "rod_td_up", "GALLERY_D", "WIRE_PORT", "BB"),
    F1_SRC: ("yz_prism", "poly_edges", "CH", "rod"),
    F2_SRC: ("rod",),
    TR_SRC: ("perp", "U", "DS"),
    TV_SRC: ("mount_frame", "ld", "lp", "U", "P0", "AX", "MOUNT_SCREWS", "MOUNT_PSI", "V", "ax_pt"),
    TRT_SRC: ("mcp_pin", "SLOT", "DIGITS", "finger_route", "thumb_route", "route", "csc", "_arc_chord", "_dir", "wrist_dir",
              "block_socket", "unit", "angle", "thumb_axis", "axis_point"),
}
SOURCE_HASHES = {
    "palm_frame_v1.py:build_frame": "91f1be7277fc", "palm_frame_v1.py:wrist_face_chamfer": "51137e3e9741",
    "palm_frame_v1.py:insert_pad": "6ec806e193b0", "palm_frame_v1.py:shelves": "31a0df8ae39e",
    "palm_frame_v1.py:screw2_shelf_voids": "e410f718fa23", "palm_frame_v1.py:MOUNT_PADS": "cb44a1ac5fe8",
    "palm_frame_v1.py:PAD_R": "590230451644", "palm_frame_v1.py:INDEX_NO_INSERT": "4c0ca5620da3",
    "palm_frame_v1.py:M2_CB_D": "9b6e2b51acd6", "palm_frame_v1.py:Y_UP": "b476df1da057",
    "palm_frame_v1.py:DIGITS": "8dda5af6022a",
    "palm_layout_v0.py:frame_outer": "463441ff4531", "palm_layout_v0.py:frame_section": "45fc1eeca41a",
    "palm_layout_v0.py:box": "f6b439720564", "palm_layout_v0.py:Y_PALM": "8350d1bd44e4",
    "palm_layout_v0.py:FRAME_HALF_W": "68b79ef4ee6f", "palm_layout_v0.py:PALM_R": "973ed6b89e4e",
    "palm_layout_v0.py:WRIST_R": "9edf3090627a", "palm_layout_v0.py:Y_FRONT_MAX": "7c3cf8a8481f",
    "palm_layout_v0.py:WRIST_INSERT_L": "363d817101b7", "palm_layout_v0.py:INSERT_D": "798fc7feb3d6",
    "palm_layout_v0.py:BW": "957d193c2c67", "palm_layout_v0.py:SHELF_T": "f7537224e779",
    "palm_layout_v0.py:Y_NOTCH": "5edce317c053", "palm_layout_v0.py:BLOCK_INSERTS": "f77b41958224",
    "palm_layout_v0.py:U": "abec7a7b2776", "palm_layout_v0.py:P0": "df810268f89b", "palm_layout_v0.py:DS": "f6180956bcfe",
    "palm_layout_v0.py:AX": "6be65780af06", "palm_layout_v0.py:DIGITS": "fbf97c477b12",
    "finger_v1.py:yz_prism": "330770ee2cfe", "finger_v1.py:poly_edges": "2e40be345f22", "finger_v2.py:rod": "7315870d21ed",
    "thumb_rig_v0.py:perp": "5627a930f0f5", "thumb_rig_v0.py:U": "abec7a7b2776", "thumb_rig_v0.py:DS": "76fae458d28e",
    "thumb_v1.py:mount_frame": "bcb93778f118", "thumb_v1.py:ld": "8d58dfea052c", "thumb_v1.py:lp": "ca10819db66f",
    "thumb_v1.py:U": "1223b3c71457", "thumb_v1.py:P0": "f15122868857", "thumb_v1.py:AX": "3f586c40264b",
    "thumb_v1.py:MOUNT_SCREWS": "a074ba70b34a", "thumb_v1.py:MOUNT_PSI": "8ef4eda01936",
    "tendon_routes.py:mcp_pin": "d460c5af3968", "tendon_routes.py:SLOT": "4fe4141d843f",
    "tendon_routes.py:DIGITS": "a6e0bbedcc00",
    # job 7b: the tunnels' routes, the free tendon and its mouth
    "palm_frame_v1.py:free_tendon_mouth": "857df9dec768", "palm_frame_v1.py:V": "6e43a466d697",
    "palm_layout_v0.py:route_wire": "67fb36cfb626", "palm_layout_v0.py:tube": "df2947240cb8",
    "palm_layout_v0.py:V": "da5c8bd6eab8", "finger_v1.py:CH": "a07980612b4f", "thumb_v1.py:V": "da5c8bd6eab8",
    "tendon_routes.py:finger_route": "507c8292d1c8", "tendon_routes.py:thumb_route": "858b6bcc014f",
    "tendon_routes.py:route": "6b63b49260c6", "tendon_routes.py:csc": "0219aeb3d248",
    "tendon_routes.py:_arc_chord": "8d9235f766a3", "tendon_routes.py:_dir": "24b3c1f5a677",
    "tendon_routes.py:wrist_dir": "f925b9ecd9fa", "tendon_routes.py:block_socket": "fac1fc369968",
    "tendon_routes.py:unit": "2eff46ae4689", "tendon_routes.py:angle": "1d6a92656de3",
    "tendon_routes.py:thumb_axis": "3521f00d1138", "tendon_routes.py:axis_point": "ae97d4549462",
    # job 7c: the wire gallery
    "palm_frame_v1.py:gallery_paths": "3d8691ea2dac", "palm_frame_v1.py:hall_path": "5f98211743ec",
    "palm_frame_v1.py:GALLERY_CORNER_SHIFT": "ee9c225ac3e5", "palm_frame_v1.py:HALL_WIRE_D": "4d85b503cc71",
    "palm_frame_v1.py:HALL_START": "5dfefd55c248", "palm_frame_v1.py:HALL_PATH": "6ec1382abe99",
    "palm_frame_v1.py:GALLERY_PORT_ENDS": "2d3835205f11", "palm_frame_v1.py:td_ball": "0ca56cc418d1",
    "palm_frame_v1.py:channel": "c22a7b848c68", "palm_frame_v1.py:PORT_NECK_D": "68c74a5cba7b",
    "palm_frame_v1.py:PORT_NECK_LEN": "040444504c52", "palm_frame_v1.py:PORT_NECK_FLANK": "fe336fbf5d0c",
    "palm_frame_v1.py:port_neck": "e929eba8bffa", "palm_frame_v1.py:gallery_branch": "387652530395",
    "palm_frame_v1.py:gallery_cut": "972668ccd93d",
    "palm_layout_v0.py:gallery_paths": "1acb993d647f", "palm_layout_v0.py:rod_td_up": "87727f979518",
    "palm_layout_v0.py:GALLERY_D": "bed525df585b", "palm_layout_v0.py:WIRE_PORT": "cce6432df517",
    "palm_layout_v0.py:BB": "957d193c2c67", "finger_v1.py:rod": "7315870d21ed", "thumb_v1.py:ax_pt": "4e44cfced213",
}   # (python -I study/real_history/palm_frame_v1/frame.py --hashes prints them)


def hashes():
    """Every hash this mirror follows, as the source gives it now (plain Python)."""
    return {(p, n): M.source_hash(p, n) for p, names in FOLLOWED.items() for n in names}


def sources():
    """Read the build123d scripts' constants and stop if the code this mirror follows changed."""
    M.load([(F1, F1_SRC, {}, False), (TR, TR_SRC, {}, False), (TRT, TRT_SRC, {}, False),
            (PL, PL_SRC, {"F": F1, "TR": TR, "TRT": TRT}, True), (PF, PF_SRC, {"PL": PL, "TR": TR}, False)])
    want = {(p, n): SOURCE_HASHES.get(f"{os.path.basename(p)}:{n}") for p, names in FOLLOWED.items() for n in names}
    missing = [f"{os.path.basename(p)}:{n}" for (p, n), h in want.items() if h is None]
    if missing:
        raise ValueError(f"no stored hash for {missing}")
    M.check_sources(want)
    if M.SRC[PF]["MOUNT_PADS"] != ("a",):
        raise ValueError("palm_frame_v1.MOUNT_PADS is no longer ('a',): update this mirror")
    if M.SRC[PF]["INDEX_NO_INSERT"] != 0:
        raise ValueError("palm_frame_v1.INDEX_NO_INSERT is no longer 0 (insert_0): update this mirror")
    if tuple(M.SRC[PL]["DIGITS"]) != DIGITS:
        raise ValueError("palm_layout_v0.DIGITS changed: update this mirror")
    if tuple(M.SRC[PF]["GALLERY_PORT_ENDS"]) != DIGITS:
        raise ValueError("palm_frame_v1.GALLERY_PORT_ENDS is no longer the four fingers: update this mirror")


# ================================================================== plain maths (also runs without Fusion)
def _add(a, b, k=1.0):
    return tuple(x + k * y for x, y in zip(a, b))


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _unit(a):
    n = math.sqrt(_dot(a, a))
    return tuple(x / n for x in a)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def mcp_pin(d):
    """tendon_routes.mcp_pin(d) (numpy there, plain here): MCP pin centre of finger d, hand frame."""
    P = M.P
    off = P.MCP_Y_OFFSETS["pinky" if d == "little" else d]
    return (P.RADIAL * M.SRC[TRT]["SLOT"][d] * P.FINGER_PITCH, P.MCP_Y + off, P.MCP_PIN_DORSAL_OFFSET)


def pad_frame(k="a", depth=8.0, drop=8.0):
    """thumb_v1.mount_frame(k) and insert_pad()'s directions, as plain maths: p (the frame floor on the screw axis), d (the
    screw toward its head), v (the 45 deg sweep: inward and down in the print), e (the slab's in-plane direction, square
    to d and v: the sweep's silhouette), plus the points the mirror locks. Hand frame, mm."""
    P = M.P
    u = _unit(P.thumb_frame("opposed")["u"])                                  # PL.U
    zdn = (0.0, 0.0, -1.0)
    ds = _unit(_add(zdn, u, -_dot(zdn, u)))                                    # TR.DS = perp(-Z, U)
    dy = _cross(u, ds)                                                         # AX's y = z x x
    s, t, b = P.THENAR_MOUNT_SCREWS[k]
    a = math.radians(P.THENAR_MOUNT_PSI)
    d = _add(_add((0, 0, 0), ds, math.cos(a)), dy, math.sin(a))
    sd = _add(_add((0, 0, 0), ds, math.cos(a - math.pi / 2)), dy, math.sin(a - math.pi / 2))
    p = _add(_add(_add(tuple(P.THUMB_PIVOT), u, t), sd, s), d, b)
    inward = _unit((-d[0], 0.0, -d[2]))
    v = _unit(_add(inward, (0.0, 1.0, 0.0), -1.0))                             # (inward - Y_UP).normalized()
    vp = _unit(_add(v, d, -_dot(v, d)))
    e = _unit(_cross(vp, d))                                                   # Plane(x_dir=d, z_dir=vp): y = z x x
    a0 = _add(p, d, -depth)
    return dict(p=p, d=d, v=v, vp=vp, e=e, A0=a0, A1=p, B0=_add(a0, v, drop), B1=_add(p, v, drop))


# ------------------------------------------------------------------ job 7b: the sheath routes, the free tendon, its mouth
# tendon_routes.py and palm_layout_v0.route_wire() use numpy (not in Fusion's Python): ported here step for step, in the
# source's order of operations. The thumb's sheath heading comes from job 4c's port (thumb_module.route()); everything
# else is below. Checked offline against build123d (scratch/mirrors/frame_7b_src.py --routes) and guarded by the hashes
# of every function followed (FOLLOWED).
def _tm():
    from thumb_v1 import thumb_module as TM       # job 4c's port of tendon_routes.thumb_route() (plain maths)
    return TM


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _scale(a, k):
    return tuple(k * x for x in a)


def _np_unit(v):
    """tendon_routes.unit()."""
    n = math.sqrt(_dot(v, v))
    return tuple(x / n for x in v)


def wrist_dir(d):
    """tendon_routes.wrist_dir(d): tendon d's heading where it crosses the wrist plane (from its comb hole)."""
    P = M.P
    cx, cz = P.COMB_TENDON_XZ[d]
    wx, wz = P.WRIST_TENDON_XZ[d]
    return _np_unit((wx - cx, -P.WRIST_BAY_END, wz - cz))


def block_socket(d):
    """tendon_routes.block_socket(d): the socket's mouth in the block's rear face, and the sheath tip (socket floor)."""
    P = M.P
    rear = _add(mcp_pin(d), (0.0, -P.BLOCK_BACK, -P.R_MCP))
    return rear, _add(rear, (0.0, P.BLOCK_SOCKET_DEPTH, 0.0))


def csc_segs(p0, d0, p3, d3, R, iters=60):
    """tendon_routes.csc(): arc - straight - arc from p0 (heading d0) to p3 (heading d3), both arcs radius R, solved by
    Newton on the straight part's heading and length (job 4c's _arc_chord, _dir, _solve3). Returns its segs,
    [("arc", start, mid, end), ("line", a, b), ("arc", ...)] (an arc under 1e-6 rad or a line under 1e-6 mm left out,
    as the source), or None if it doesn't converge."""
    TM = _tm()
    d0, d3 = _np_unit(d0), _np_unit(d3)
    s0 = _np_unit(_sub(p3, p0))
    x = [math.atan2(s0[0], s0[1]), math.asin(s0[2]), math.sqrt(_dot(_sub(p3, p0), _sub(p3, p0)))]

    def F(x):
        s = TM._dir(x[0], x[1])
        return _sub(_add(_add(_add(p0, TM._arc_chord(d0, s, R)[0]), s, x[2]), TM._arc_chord(s, d3, R)[0]), p3)

    for _ in range(iters):
        f = F(x)
        if math.sqrt(_dot(f, f)) < 1e-7:
            break
        J = [[0.0] * 3 for _ in range(3)]
        for k in range(3):
            hp, hm = list(x), list(x)
            hp[k] += 1e-6
            hm[k] -= 1e-6
            col = _sub(F(hp), F(hm))
            for i in range(3):
                J[i][k] = col[i] / 2e-6
        try:
            dx = TM._solve3(J, f)
        except ZeroDivisionError:
            return None
        x = [x[i] - dx[i] for i in range(3)]
    f = F(x)
    if math.sqrt(_dot(f, f)) > 1e-5 or x[2] < 0:
        return None
    s = TM._dir(x[0], x[1])
    _, t1, m1 = TM._arc_chord(d0, s, R)
    _, t2, m2 = TM._arc_chord(s, d3, R)
    c1 = TM._arc_chord(d0, s, R)[0]
    a1 = _add(p0, c1)
    b1 = _add(a1, s, x[2])

    def arc_pts(start, a, m, th):
        if th < 1e-6:
            return None
        mid = tuple(start[i] + R * (math.sin(th / 2) * a[i] + (1 - math.cos(th / 2)) * m[i]) for i in range(3))
        end = tuple(start[i] + R * (math.sin(th) * a[i] + (1 - math.cos(th)) * m[i]) for i in range(3))
        return ("arc", start, mid, end)
    parts = [(arc_pts(p0, d0, m1, t1), p0, m1), (("line", a1, b1) if x[2] > 1e-6 else None, None, None),
             (arc_pts(b1, s, m2, t2), b1, m2)]
    segs = [g for g, _, _ in parts if g is not None]
    centres = [tuple(st[i] + R * m[i] for i in range(3)) for g, st, m in parts if g is not None and g[0] == "arc"]
    return dict(segs=segs, centres=centres, bends=(math.degrees(t1), math.degrees(t2)), straight=x[2], heading=s)


def finger_route(d):
    """tendon_routes.finger_route(d): straight lead through the wrist face, arc - straight - arc at SHEATH_BEND_R_MIN,
    straight into the block's socket. Only the CSC case (route() falls back to a Bezier when CSC fails to solve, and
    route_wire() refuses a Bezier: so does this)."""
    P = M.P
    wx, wz = P.WRIST_TENDON_XZ[d]
    w = (wx, 0.0, wz)
    d0 = wrist_dir(d)
    a = _add(w, d0, P.SHEATH_LEAD)
    rear, tip = block_socket(d)
    b = _sub(rear, (0.0, P.SHEATH_LEAD, 0.0))
    s = csc_segs(a, d0, b, (0, 1, 0), P.SHEATH_BEND_R_MIN)
    if s is None:
        raise ValueError(f"{d}'s route is not arc-straight-arc (tendon_routes falls back to a Bezier): update this mirror")
    return dict(start=w, lead_end=a, stats=s, end=b, rear=rear, tip=tip, d0=d0)


def thumb_route():
    """tendon_routes.thumb_route(): the heading search is job 4c's port (thumb_module.route(): socket_dir, tip, q); the
    sheath's arc - straight - arc is then solved again for that heading, as the source's search did (same inputs)."""
    P = M.P
    tr = _tm().route()
    v, tip = tr["socket_dir"], tr["tip"]
    wx, wz = P.WRIST_TENDON_XZ["thumb"]
    w = (wx, 0.0, wz)
    d0 = wrist_dir("thumb")
    a = _add(w, d0, P.SHEATH_LEAD)
    end = _add(tip, v, -(P.THUMB_SOCKET_DEPTH + P.SHEATH_LEAD))
    s = csc_segs(a, d0, end, v, P.SHEATH_BEND_R_MIN)
    return dict(start=w, lead_end=a, stats=s, end=end, tip=tip, socket_dir=v, q=tr["q"])


def route_wire(r, pre=0.0, post=0.0):
    """palm_layout_v0.route_wire(r, pre, post) as a list of segments: ("line", a, b) / ("arc", start, mid, end, centre)
    (the centre, start + R m, is the port's own: the mirror draws each arc by centre, start and end), the lead line
    extended `pre` back along d0, the tail line extended `post` past the socket mouth (finger) or tip (thumb)."""
    d0 = _np_unit(r["d0"]) if "d0" in r else wrist_dir("thumb")
    start = _sub(r["start"], _scale(d0, pre))
    out = [("line", start, r["lead_end"])]
    centres = list(r["stats"]["centres"])
    for seg in r["stats"]["segs"]:
        if seg[0] == "line":
            if math.sqrt(_dot(_sub(seg[2], seg[1]), _sub(seg[2], seg[1]))) > 1e-3:
                out.append(seg)
        elif seg[0] == "arc":
            out.append(seg + (centres.pop(0),))
        else:
            raise ValueError("route is not arc-line-arc: " + seg[0])
    end = r["stats"]["segs"][-1][-1]
    far = r["rear"] if "rear" in r else r["tip"]
    tail_dir = _np_unit(_sub(far, end))
    out.append(("line", end, _add(far, _scale(tail_dir, post))))
    return out


def tunnel_paths():
    """build_frame()'s five tunnel centrelines: {digit: segments} (fingers pre 1.0, post 0.5; the thumb pre 1.0, post 0)."""
    out = {d: route_wire(finger_route(d), pre=1.0, post=0.5) for d in DIGITS}
    out["thumb"] = route_wire(thumb_route(), pre=1.0, post=0.0)
    return out


def free_values(tr=None):
    """The free tendon's rod (F.rod(CH / 2, tip - v 0.5, q + v 1.0)) and free_tendon_mouth(tr): v (socket_dir), the
    rod's ends, U (palm_layout_v0.U = params' thumb_frame u as it is, not re-normalised), v.U, s_m (along v from the tip
    to the seat's rear wall t = THUMB_BOSS_BACK_T - 0.2), m (where the axis meets that wall), rc (the mouth's radius on
    the wall), the cone's apex (m - U rc) and its top (apex + U (rc + past))."""
    P = M.P
    tr = tr or thumb_route()
    v, tip, q = tr["socket_dir"], tr["tip"], tr["q"]
    U = tuple(float(c) for c in P.thumb_frame("opposed")["u"])
    P0 = tuple(float(c) for c in P.THUMB_PIVOT)
    ch = M.SRC[F1]["CH"] if F1 in M.SRC else P.TENDON_D + P.TENDON_HOLE_EXTRA + 0.3
    t_tip = _dot(_sub(tip, P0), U)
    vu = _dot(v, U)
    s_m = (P.THUMB_BOSS_BACK_T - 0.2 - t_tip) / vu
    m = _add(tip, v, s_m)
    rc = ch / 2 / vu + 0.5
    past = 1.0
    apex = _sub(m, _scale(U, rc))
    return dict(v=v, tip=tip, q=q, U=U, P0=P0, ch=ch, rod0=_sub(tip, _scale(v, 0.5)), rod1=_add(q, _scale(v, 1.0)),
                t_tip=t_tip, vu=vu, s_m=s_m, m=m, rc=rc, past=past, apex=apex, top=_add(apex, U, rc + past))


# ------------------------------------------------------------------ job 7c: the wire gallery's points
# palm_layout_v0.gallery_paths() writes its trunk and thumb points as literals: copied here (the hash of gallery_paths stops
# the run if any of them changes). Everything else is read from the sources (M.SRC) or params when the mirror runs.
GALLERY_LAYOUT = dict(a_y=3.0,                              # the trunk starts inside the harness slot, y 3
                      b=(12.0, 16.0, 13.0), c=(14.0, 34.0, 8.5), hub=(8.0, 48.0, 8.0),
                      port_run=1.0,                         # a block's wire port: 1.0 past its rear face (pin y - BB + 1)
                      corner_back=8.0,                      # a port branch's corner: 8 behind its port
                      thumb=((-12.0, 44.0, 8.0), (-24.0, 40.0, 6.0)))
UP_REF = 10.0          # length of the +Y reference lines drawn at the teardrop legs' starts and the balls' centres (a
                       # direction only: no size depends on it)
Y_UP = (0.0, 1.0, 0.0)


def _tf():
    from thumb_v1 import thumb_frame as TF        # job 4a's swing-axis frame (plain maths)
    return TF


def gallery_paths():
    """palm_frame_v1.gallery_paths() as plain maths: PL.gallery_paths() (trunk, the four port branches, thumb) with
    GALLERY_CORNER_SHIFT applied to the port branches' corners, plus hall_path() (its start from TV.ax_pt, the swing-axis
    frame). {name: [points]} in the source's order."""
    P, S, L = M.P, M.SRC, GALLERY_LAYOUT
    hx, hz = P.WRIST_HARNESS_SLOT[0], P.WRIST_HARNESS_SLOT[1]
    paths = {"trunk": [(hx, L["a_y"], hz), L["b"], L["c"], L["hub"]]}
    wp, bb = S[PL]["WIRE_PORT"], S[PL]["BB"]
    for d in DIGITS:
        pin = mcp_pin(d)
        port = (pin[0] + wp[0], pin[1] - bb + L["port_run"], pin[2] + wp[1])
        paths[d] = [L["hub"], (port[0], port[1] - L["corner_back"], port[2]), port]
    paths["thumb"] = [L["hub"]] + [tuple(p) for p in L["thumb"]]
    for nm, (dx, dz) in S[PF]["GALLERY_CORNER_SHIFT"].items():
        paths[nm][1] = _add(paths[nm][1], (dx, 0.0, dz))
    r, psi, t = S[PF]["HALL_START"]
    a = math.radians(psi)
    TF = _tf()
    s = TF.to_hand(TF.ax_frame(), (r * math.cos(a), r * math.sin(a), t))
    hp = S[PF]["HALL_PATH"]
    paths["hall"] = [s, _add(s, hp[0])] + [tuple(p) for p in hp[1:]] + [paths["thumb"][-1]]
    return paths


def _leg_kind(a, b):
    """PL.rod_td_up(): a pointed teardrop ('td'), or a plain round rod ('round') when the leg runs within 45 deg of +Y."""
    d = _unit(_sub(b, a))
    upp = _add(Y_UP, d, -_dot(Y_UP, d))
    return "round" if math.sqrt(_dot(upp, upp)) < math.sin(math.radians(45)) else "td"


def port_neck(pts):
    """palm_frame_v1.port_neck(pts): (a, m1, m2, b, d, lean, alpha)."""
    S = M.SRC
    a, b = tuple(pts[-2]), tuple(pts[-1])
    d = _unit(_sub(b, a))
    lean = math.degrees(math.acos(max(-1.0, min(1.0, _dot(d, Y_UP)))))
    alpha = 90.0 - S[PF]["PORT_NECK_FLANK"] - lean
    L = (S[PL]["GALLERY_D"] - S[PF]["PORT_NECK_D"]) / 2 / math.tan(math.radians(alpha))
    t = (b[1] - S[PF]["PORT_NECK_LEN"] - a[1]) / (b[1] - a[1])
    m1 = _add(a, _sub(b, a), t)
    return dict(a=a, m1=m1, m2=_add(m1, d, L), b=b, d=d, lean=lean, alpha=alpha, L=L)


def gallery_branch(nm, pts):
    """palm_frame_v1.gallery_branch(nm, pts) as a list of pieces: chain (the polyline the mirror draws, with m1 and m2 on a
    port branch's last leg), legs [(i, kind, diameter parameter)] (leg i runs chain[i] -> chain[i + 1]), the neck cone
    (chain index of m1) and the balls (chain indices; radius parameter)."""
    S = M.SRC
    hall = nm == "hall"
    dia, ball_r = ("HALL_WIRE_D", "HALL_BALL_R") if hall else ("GALLERY_D", "GAL_BALL_R")
    ports = nm in S[PF]["GALLERY_PORT_ENDS"]
    balls = list(range(1, len(pts) - 1)) + ([] if ports else [len(pts) - 1])
    if not ports:
        chain = [tuple(p) for p in pts]
        legs = [(i, _leg_kind(chain[i], chain[i + 1]), dia) for i in range(len(chain) - 1)]
        return dict(chain=chain, legs=legs, neck=None, balls=balls, ball_r=ball_r, dia=dia)
    n = port_neck(pts)
    chain = [tuple(p) for p in pts[:-1]] + [n["m1"], n["m2"], n["b"]]
    k = len(pts) - 1                                    # chain index of m1
    legs = [(i, _leg_kind(chain[i], chain[i + 1]), dia) for i in range(k)]
    legs.append((k + 1, _leg_kind(n["m2"], n["b"]), "PORT_NECK_D"))
    return dict(chain=chain, legs=legs, neck=dict(n, i=k), balls=balls, ball_r=ball_r, dia=dia)


# ================================================================== Fusion: small helpers
def _inline(name, value, why, unit="mm"):
    """A number written inline in a build function: a [CAD] parameter naming where it is from."""
    return C.local(name, f"{float(value)!r} {unit}" if unit else repr(float(value)), why, unit=unit, tag="CAD")


def _derived(name, expr, why, value=None, unit="mm"):
    """A value the source computes: a [CAD] parameter written as the formula, checked against `value` (the source's)."""
    C.local(name, expr, why, unit=unit, tag="CAD")
    if value is not None:
        _agree(name, M._value(name, unit), value)
    return name


def _agree(what, got, want, tol=1e-6):
    if abs(got - float(want)) > tol:
        raise ValueError(f"{what} = {got:.6f} but the source gives {float(want):.6f}: update this mirror")


def _t(label):
    if TRACE:
        print(f"  volume after {label}: {M.fusion_volume():.5f}")


_J = [0]


def _jit():
    """A different small offset (mm) for each coordinate drawn off its place (see _dim_free)."""
    _J[0] = _J[0] % 17 + 1
    return _J[0] * 0.0007


def _dim_free(s, pt, axis, expr):
    """Dimension point pt's model coordinate along `axis` from the sketch origin to expr. The point is drawn a little off
    (_jit): Fusion's solver refuses a distance dimension to a point drawn exactly at a coordinate other points share, or
    at a mirror image of one ("over constrained", job 6a's _free_point), although the dimensions are independent. The
    dimension is added at the drawn size and then given its expression, which moves the point exactly into place."""
    v = mm(expr)
    if abs(v) < 1e-9:
        other = [b for b in "xyz" if b != axis and s._in_plane(b)][0]
        s.align(pt, s.o, other)
        return
    d = s.dm.addDistanceDimension(s.o, pt, s._orient(axis), s._text(s.o, pt))
    d.parameter.expression = expr if v > 0 else C.negate(expr)


def _check_at(s, pt, coords):
    for a, e in coords.items():
        got = s._coord(pt, a) - s._coord(s.o, a)
        if abs(got - mm(e)) > 1e-6:
            raise ValueError(f"{s.name}: point at {a} = {got:.6f}, but {e} = {mm(e):.6f}")


def _xyz(s, coords):
    """Model point (mm) for {axis: value} in an origin-plane sketch (the third coordinate 0)."""
    q = {"x": 0.0, "y": 0.0, "z": 0.0}
    q.update(coords)
    return (q["x"], q["y"], q["z"])


def _fpoint(s, coords):
    """A free sketch point at {axis: expr} (two in-plane axes), drawn a little off and dimensioned (_dim_free)."""
    ja, jb = _jit(), _jit() * 0.6
    axes = list(coords)
    p = s.point(_xyz(s, {axes[0]: mm(coords[axes[0]]) + ja, axes[1]: mm(coords[axes[1]]) + jb}))
    for a in axes:
        _dim_free(s, p, a, coords[a])
    _check_at(s, p, coords)
    return p


def _jpoly(s, axes, vertices):
    """A closed polygon of straight lines in an origin-plane sketch, fully constrained: vertices = [(expr_a, expr_b)].
    Consecutive vertices with the same coordinate are joined by a horizontal / vertical line (one class, drawn with one
    offset); each class is dimensioned once from the origin with _dim_free (so shared and mirror-image coordinates of
    different classes are accepted). Returns (points, lines)."""
    a, b = axes
    n = len(vertices)
    val = [(mm(ea), mm(eb)) for ea, eb in vertices]
    cls = {a: list(range(n)), b: list(range(n))}
    for k, ax in ((0, a), (1, b)):
        for i in range(n):
            j = (i + 1) % n
            if abs(val[i][k] - val[j][k]) < 1e-9:
                lo, hi = sorted((cls[ax][i], cls[ax][j]))
                cls[ax] = [lo if c == hi else c for c in cls[ax]]
    jit = {ax: {c: _jit() * (1.0 if ax == a else 0.6) for c in set(cls[ax])} for ax in axes}
    pts = [s.point(_xyz(s, {a: val[i][0] + jit[a][cls[a][i]], b: val[i][1] + jit[b][cls[b][i]]})) for i in range(n)]
    lines = [s.line(pts[i], pts[(i + 1) % n]) for i in range(n)]
    for k, ax in ((0, a), (1, b)):
        for c in sorted(set(cls[ax])):
            i = cls[ax].index(c)
            _dim_free(s, pts[i], ax, vertices[i][k])
    for i in range(n):
        _check_at(s, pts[i], {a: vertices[i][0], b: vertices[i][1]})
    return pts, lines


def _rect(s, axes, a0, a1, b0, b1):
    return _jpoly(s, axes, [(a0, b0), (a1, b0), (a1, b1), (a0, b1)])


def _span(profs, lo, hi, op, name, axis, bodies=None):
    f = C.extrude_span(profs, lo, hi, op, name, axis, bodies=bodies)
    _t(name)
    return f


PLANES = {}


def _plane_y(y):
    """The plane square to Y at y (an expression): the XZ origin plane at 0, else an offset plane made once per build."""
    if abs(mm(y)) < 1e-12:
        return C.root().xZConstructionPlane
    key = " ".join(str(y).split())
    if key not in PLANES or not PLANES[key].isValid:
        PLANES[key] = C.plane_at("y", y, f"Plane y {mm(y):g}")
    return PLANES[key]


def section(y, w, t, r, what):
    """frame_section(y, w, t, r): a rounded rectangle w wide (x) and t thick (z), corners r, square to Y at y."""
    s = Sketch(_plane_y(y), f"SK Section y {mm(y):g}: {what} [frame_section]")
    s.rounded_rect(("x", "z"), mm(y), w, t, r)
    s.done()
    return s


def loft(s0, s1, op, name, bodies=None):
    """Ruled loft between two section sketches (job 6a: two profiles, free ends, tangent edges kept = build123d's ruled
    loft exactly)."""
    lf = C.root().features.loftFeatures
    inp = lf.createInput(C.OPS[op])
    inp.loftSections.add(s0.sk.profiles.item(0))
    inp.loftSections.add(s1.sk.profiles.item(0))
    inp.isSolid = True
    inp.isClosed = False
    inp.isTangentEdgesMerged = False
    if bodies:
        inp.participantBodies = list(bodies)
    f = lf.add(inp)
    f.name = name
    _t(name)
    return f


def sweep_parallel(profs, path_line, op, name, bodies=None):
    """build123d's extrude(face, amount, dir=v): the profile moved straight along a sketch line (the sweep keeps the
    profile's orientation: an oblique prism)."""
    feats = C.root().features
    path = feats.createPath(path_line, False)
    inp = feats.sweepFeatures.createInput(profs, path, C.OPS[op])
    inp.orientation = adsk.fusion.SweepOrientationTypes.ParallelOrientationType
    if bodies and hasattr(inp, "participantBodies"):
        inp.participantBodies = list(bodies)
    f = feats.sweepFeatures.add(inp)
    f.name = name
    _t(name)
    return f


def _bodies_except(keep):
    rt = C.root()
    return [rt.bRepBodies.item(i) for i in range(rt.bRepBodies.count) if rt.bRepBodies.item(i) not in keep]


def _length(ln):
    """A sketch line's length in mm (model space)."""
    a, b = (ln.parentSketch.sketchToModelSpace(p.geometry) for p in (ln.startSketchPoint, ln.endSketchPoint))
    return a.distanceTo(b) * 10.0


def route_sketch(name, segs):
    """A route (route_wire()'s segments) as a sketch of locked points: each line between its two end points, each arc
    by its locked centre, start and end (addByCenterStartEnd with the arc's own normal; a locked mid point, _common's
    arc3d, was refused as "over constrained" on the thumb's 0.6 deg arc), every joint one shared point, so the curves
    chain.
    A tilted 3D path can't be dimensioned in a sketch; the points are computed when the mirror runs (re-run it after a
    route change in params/). Returns (sketch, curves)."""
    s = Sketch(C.root().xYConstructionPlane, name)
    prev = s.fixed_point(segs[0][1])
    curves = []
    for seg in segs:
        if seg[0] == "line":
            end = s.fixed_point(seg[2])
            curves.append(s.line3d(prev, end))
        else:
            _, a, mid, b, c = seg
            end = s.fixed_point(b)
            n = _unit(_cross(_sub(a, c), _sub(b, c)))
            arc = s.sk.sketchCurves.sketchArcs.addByCenterStartEnd(s.p3(c), prev, end, adsk.core.Vector3D.create(*n))
            arc.centerSketchPoint.isFixed = True           # the arc makes its own centre point: lock it where drawn
            g = arc.worldGeometry
            gc = g.center
            if math.dist((gc.x * 10, gc.y * 10, gc.z * 10), c) > 1e-9:
                raise RuntimeError(f"{name}: the arc's centre is {math.dist((gc.x * 10, gc.y * 10, gc.z * 10), c):.2e} "
                                   "mm off the route's")
            if not (arc.startSketchPoint == prev and arc.endSketchPoint == end):
                raise RuntimeError(f"{name}: the arc did not take its end points as drawn")
            mg = s.sk.modelToSketchSpace(adsk.core.Point3D.create(*(q / 10.0 for q in mid)))
            off = abs(g.center.distanceTo(s.sk.sketchToModelSpace(mg)) - g.radius) * 10.0
            if off > 1e-6:
                raise RuntimeError(f"{name}: the arc misses the route's mid point by {off:.2e} mm")
            curves.append(arc)
        prev = end
    s.done()
    return s, curves


def _check_route(digit, curves):
    """The drawn route against its parameters: every arc R SHEATH_BEND_R_MIN, the lead SHEATH_LEAD + TUNNEL_PRE, the
    tail SHEATH_LEAD + TUNNEL_POST (fingers) or THUMB_SOCKET_DEPTH + SHEATH_LEAD + THUMB_POST (thumb)."""
    for c in curves:
        if adsk.fusion.SketchArc.cast(c) is not None:
            _agree(f"{digit} tunnel: arc radius", c.geometry.radius * 10.0, mm("SHEATH_BEND_R_MIN"))
    _agree(f"{digit} tunnel: lead length", _length(curves[0]), mm("SHEATH_LEAD + TUNNEL_PRE"))
    tail = "SHEATH_LEAD + TUNNEL_POST" if digit != "thumb" else "THUMB_SOCKET_DEPTH + SHEATH_LEAD + THUMB_POST"
    _agree(f"{digit} tunnel: tail length", _length(curves[-1]), mm(tail))


def _revolve(profs, axis, op, name, bodies=None):
    rev = C.root().features.revolveFeatures
    inp = rev.createInput(profs, axis, C.OPS[op])
    inp.setAngleExtent(False, C.VI("360 deg"))
    if bodies:
        inp.participantBodies = list(bodies)
    f = rev.add(inp)
    f.name = name
    _t(name)
    return f


# ================================================================== parameters
def _parameters():
    S = M.SRC
    for n in ("WRIST_OUTER_W", "WRIST_OUTER_T", "PALM_THICKNESS", "FINGER_PITCH", "BLOCK_W", "BLOCK_BACK", "MCP_Y",
              "EF_CHAMFER", "PIN_D"):
        param(n)
    param("RADIAL", unit="")
    for d, key in (("INDEX", "index"), ("MIDDLE", "middle"), ("RING", "ring"), ("LITTLE", "pinky")):
        param("MCP_Y_OFFSETS", key=key, as_name=f"MCP_Y_OFF_{d}")
    check_same("BLOCK_W", (PL, "BW"))
    for d in DIGITS:
        D = d.upper()
        cad(f"SLOT_{D}", (TRT, "SLOT", d), f"tendon_routes.py SLOT: {d}'s pin slot, in finger pitches toward the thumb",
            unit="")
        x, y, _ = mcp_pin(d)
        _derived(f"PIN_X_{D}", f"RADIAL * SLOT_{D} * FINGER_PITCH", f"{d}'s MCP pin x (tendon_routes.mcp_pin())", x)
        _derived(f"PIN_Y_{D}", f"MCP_Y + MCP_Y_OFF_{D}", f"{d}'s MCP pin y (tendon_routes.mcp_pin())", y)
    # the shell (palm_layout_v0.py frame_outer, frame_section)
    cad("Y_PALM", (PL, "Y_PALM"), "the wrist-to-palm loft ends here (the palm section)")
    cad("PALM_R", (PL, "PALM_R"), "palm section corner radius")
    _inline("WRIST_R_FRAC", 0.25, "palm_layout_v0.py WRIST_R = 0.25 x WRIST_OUTER_T (the forearm's wrist section)", unit="")
    cad("WRIST_R", (PL, "WRIST_R"), "wrist section corner radius", "WRIST_R_FRAC * WRIST_OUTER_T")
    cad("FRAME_HALF_W", (PL, "FRAME_HALF_W"), "half the palm width: the outer faces of the outer blocks",
        "2 * FINGER_PITCH - (FINGER_PITCH - BLOCK_W) / 2")
    _inline("FRONT_RUN", 1.0, "palm_layout_v0.py Y_FRONT_MAX: the palm loft runs 1.0 past the furthest block rear face")
    fronts = {d: mcp_pin(d)[1] for d in DIGITS}
    far = max(fronts, key=fronts.get)
    _derived("Y_FRONT_MAX", f"PIN_Y_{far.upper()} - BLOCK_BACK + FRONT_RUN", "palm_layout_v0.py Y_FRONT_MAX: the furthest "
             f"block rear face ({far}'s: the mirror picks the largest when it runs) + FRONT_RUN",
             max(fronts.values()) - M.P.BLOCK_BACK + 1.0)
    _inline("KEEP_SIDE", 10.0, "frame_outer(): the stepped front's outer blocks reach 10 past their pitch (beyond the part)")
    _inline("KEEP_Y0", -1.0, "frame_outer(): the stepped front's boxes start at y -1 (before the wrist face)")
    _inline("KEEP_Z", 40.0, "frame_outer(): the stepped front's boxes span z -/+40 (beyond the part)")
    # the wrist-face chamfer (palm_frame_v1.py wrist_face_chamfer)
    _inline("CUT_X", 60.0, "wrist_face_chamfer(): the cutter box spans x -/+60 (beyond the part)")
    _inline("CUT_Z", 40.0, "wrist_face_chamfer(): the cutter box spans z -/+40")
    _inline("EF_RUN", 1.0, "wrist_face_chamfer(): the cutter box starts 1.0 in front of the wrist face (y -1)")
    # the insert pad (insert_pad("a"))
    cad("PAD_R", (PF, "PAD_R"), "pad round the ear's insert (where the floor stands proud of the frame)")
    _inline("PAD_DEPTH", 8.0, "insert_pad(k, depth=8.0): the pad cylinder runs 8 back from the frame floor along the screw")
    _inline("PAD_DROP", 8.0, "insert_pad(k, drop=8.0): the pad is swept 8 along v (45 deg down and into the frame)")
    param("THENAR_MOUNT_PSI", unit="deg")
    for i, q in enumerate("STB"):
        param("THENAR_MOUNT_SCREWS", key=("a", i), as_name=f"MOUNT_A_{q}")
    # the shelves (palm_frame_v1.py shelves, screw2_shelf_voids; palm_layout_v0.py constants)
    cad("SHELF_T", (PL, "SHELF_T"), "frame shelf under the block's rear (palm side)")
    cad("Y_NOTCH", (PL, "Y_NOTCH"), "the block's notch runs from its rear face to here (block frame y; the shelf's front)")
    _inline("SHELF_BACK", 2.0, "shelves(): the shelf box starts 2.0 behind the block's rear face (inside the frame)")
    _inline("SHELF_GAP", 0.2, "shelves(): the shelf ends 0.2 short of the block's notch step")
    _inline("SEC_BACK", 3.0, "shelves(): the palm-section prism starts 3.0 behind the block's rear face")
    _inline("SEC_LEN", 40.0, "shelves(): ... and runs 40 toward the fingertips (extrude amount -40 on a -Y section: +Y)")
    for i, (x, y) in enumerate(S[PL]["BLOCK_INSERTS"], start=1):
        cad(f"BLK_INS{i}_X", (PL, "BLOCK_INSERTS", i - 1, 0), f"block insert {i - 1}: x from the pin (through the shelf)")
        cad(f"BLK_INS{i}_Y", (PL, "BLOCK_INSERTS", i - 1, 1), f"block insert {i - 1}: y from the pin")
    _inline("SHELF_HOLE_R", 1.7, "shelves(): M3 clearance hole radius (Cylinder(1.7, 20))")
    _inline("SHELF_HOLE_L", 20.0, "shelves(): the clearance hole cylinder is 20 long, centred on the palm face")
    _inline("SHELF_CB_R", 3.0, "shelves(): M3 head counterbore radius (Cylinder(3.0, 2 x 1.8))")
    _inline("SHELF_CB_DEPTH", 1.8, "shelves(): counterbore depth from the palm face (the cylinder is centred on it)")
    param("INDEX_BLOCK_SCREW2", key=0, as_name="SCREW2_X")
    param("INDEX_BLOCK_SCREW2", key=1, as_name="SCREW2_Y")
    param("SCREW_CLEAR", key="M2")
    cad("M2_CB_D", (PF, "M2_CB_D"), "the index M2's head counterbore diameter (screw2_shelf_voids)")
    cad("M2_CB_DEPTH", (PF, "M2_CB_DEPTH"), "its depth from the palm face (the cylinder is centred on it)")
    _inline("M2_HOLE_L", 20.0, "screw2_shelf_voids(): the M2 clearance cylinder is 20 long, centred on the palm face")
    # the wrist-face cuts (build_frame)
    for k, q in enumerate("XZWH"):
        param("WRIST_HARNESS_SLOT", key=k, as_name=f"HARNESS_{q}")
    _inline("SLOT_Y0", -1.0, "build_frame(): the harness slot box runs from y -1 ...")
    _inline("SLOT_Y1", 8.0, "build_frame(): ... to y 8 into the frame")
    for i in range(len(M.P.WRIST_SCREWS)):
        param("WRIST_SCREWS", key=(i, 0), as_name=f"WRIST_SCREW{i + 1}_X")
        param("WRIST_SCREWS", key=(i, 1), as_name=f"WRIST_SCREW{i + 1}_Z")
    for i in range(len(M.P.WRIST_DOWELS)):
        param("WRIST_DOWELS", key=(i, 0), as_name=f"WRIST_DOWEL{i + 1}_X")
        param("WRIST_DOWELS", key=(i, 1), as_name=f"WRIST_DOWEL{i + 1}_Z")
    cad("WRIST_INSERT_D", (PL, "INSERT_D"), "M3 heat-set insert hole for the wrist screws (DEFAULT until the coupon)")
    cad("WRIST_INSERT_L", (PL, "WRIST_INSERT_L"), "the wrist inserts' hole depth")
    _inline("INS_BACK", 0.5, "build_frame(): the insert cylinder's centre is at y WRIST_INSERT_L / 2 - 0.5")
    _inline("INS_RUN", 1.0, "build_frame(): the insert cylinder is WRIST_INSERT_L + 1 long (y -1 .. 6)")
    _inline("DOWEL_Y", 3.0, "build_frame(): the dowel cylinder's centre y")
    _inline("DOWEL_L", 7.0, "build_frame(): the dowel cylinder's length (y -0.5 .. 6.5)")
    # the thenar-corner notch (build_frame: notch, yz_prism)
    _inline("NOTCH_Y0", 46.0, "build_frame() notch: the outline's rear edge y")
    _inline("NOTCH_Y1", 64.0, "build_frame() notch: its front edge y (at the top)")
    _inline("NOTCH_CUT", 16.5, "build_frame() notch: the slanted front runs back 16.5 from top to bottom")
    _inline("NOTCH_ZT", -9.5, "build_frame() notch: top z")
    _inline("NOTCH_ZB", -26.0, "build_frame() notch: bottom z (below the part)")
    _inline("NOTCH_OUT", 6.0, "build_frame() notch: the prism reaches 6 beyond the thumb-side face")
    _inline("NOTCH_X", 30.5, "build_frame() notch: the prism ends at x -30.5")
    _check_values()
    _parameters_7b()
    _parameters_7c()


def _parameters_7b():
    """The tunnels', free tendon's and mouth's parameters (job 7b)."""
    for n in ("SHEATH_TUNNEL_D", "SHEATH_BEND_R_MIN", "SHEATH_LEAD", "THUMB_SOCKET_DEPTH", "THUMB_FREE_TO_IDLER",
              "THUMB_BOSS_BACK_T", "TENDON_D", "TENDON_HOLE_EXTRA"):
        param(n)
    _inline("TUNNEL_PRE", 1.0, "build_frame(): each tunnel's route runs on 1.0 before the wrist face (route_wire pre=1.0)")
    _inline("TUNNEL_POST", 0.5, "build_frame(): a finger tunnel runs 0.5 past its block's rear face (route_wire post=0.5)")
    _inline("THUMB_POST", 0.0, "build_frame(): the thumb's tunnel ends at the sheath tip (route_wire(tr, post=0.0))")
    _inline("CH_EXTRA", 0.3, "finger_v1.py CH = TENDON_D + TENDON_HOLE_EXTRA + 0.3 (the tendon channel)")
    cad("FREE_CH", (F1, "CH"), "the free tendon's hole: finger_v1's tendon channel (PL.F.CH)",
        "TENDON_D + TENDON_HOLE_EXTRA + CH_EXTRA")
    _inline("FREE_BACK", 0.5, "build_frame(): the free tendon's rod starts 0.5 back inside the thumb tunnel (tip - v 0.5)")
    _inline("FREE_ON", 1.0, "build_frame(): ... and runs on 1.0 past q, its point on the swing axis (q + v 1.0)")
    fv = free_values()
    C.local("MOUTH_VU", repr(float(fv["vu"])), "free_tendon_mouth(): v.U, the cosine between the free tendon (the thumb "
            "sheath's last heading) and the swing axis, the rear wall's normal (computed by the mirror from params when it "
            "runs)", unit="", tag="CAD")
    _inline("MOUTH_GAP", 0.2, "free_tendon_mouth(): the seat's rear wall is at t THUMB_BOSS_BACK_T - 0.2 on the swing axis")
    _inline("MOUTH_GROW", 0.5, "free_tendon_mouth(): the countersink's opening is 0.5 wider than the hole's mouth")
    _inline("MOUTH_PAST", 1.0, "free_tendon_mouth(): the cone runs on 1.0 past the wall (past)")
    _derived("MOUTH_RC", "FREE_CH / 2 / MOUTH_VU + MOUTH_GROW", "free_tendon_mouth() rc: the countersink's radius on the "
             "wall (the hole's elliptical mouth, semi-axis r / cos, + 0.5)", fv["rc"])


def _parameters_7c():
    """The wire gallery's parameters (job 7c). The centrelines' points are locked (computed from params and the sources
    when the mirror runs); these size the channels, balls and necks, and the neck's placement is checked against them."""
    cad("GALLERY_D", (PL, "GALLERY_D"), "sensor-wire gallery channel diameter (palm_layout_v0)")
    cad("HALL_WIRE_D", (PF, "HALL_WIRE_D"), "A3144 Hall-sensor lead channel diameter")
    cad("PORT_NECK_D", (PF, "PORT_NECK_D"), "a port branch's last PORT_NECK_LEN mm are necked down to this diameter")
    cad("PORT_NECK_LEN", (PF, "PORT_NECK_LEN"), "length of the neck, measured in y back from the port end")
    cad("PORT_NECK_FLANK", (PF, "PORT_NECK_FLANK"), "the neck cone's flattest flank is at least this far from horizontal "
        "in the print (sets the cone's half-angle with the leg's lean)", unit="deg")
    _inline("BALL_EXTRA", 0.02, "channel(): a corner ball's radius is r * sqrt(2) + 0.02")
    _derived("GAL_BALL_R", "GALLERY_D / 2 * sqrt(2) + BALL_EXTRA", "channel(): the gallery's corner and end balls' radius",
             M.SRC[PL]["GALLERY_D"] / 2 * math.sqrt(2) + 0.02)
    _derived("HALL_BALL_R", "HALL_WIRE_D / 2 * sqrt(2) + BALL_EXTRA", "channel(): the Hall channel's balls' radius",
             M.SRC[PF]["HALL_WIRE_D"] / 2 * math.sqrt(2) + 0.02)
    _inline("GAL_TD_ANGLE", 45.0, "rod_td_up(): the pointed teardrop's roof lines are at 45 deg to its roof direction",
            unit="deg")
    _inline("BALL_CONE_ANGLE", 45.0, "td_ball(): the ball's cone toward +Y has a 45 deg half-angle (h = R / sqrt(2))",
            unit="deg")


def _check_values():
    """Values the mirror writes as formulas or copies, checked against the source's own numbers."""
    for name, n in (("WRIST_SCREWS", 4), ("WRIST_DOWELS", 2)):
        if len(getattr(M.P, name)) != n:
            raise ValueError(f"params {name} has {len(getattr(M.P, name))} entries (the mirror was checked with {n})")
    if len(M.SRC[PL]["BLOCK_INSERTS"]) != 2:
        raise ValueError("palm_layout_v0.BLOCK_INSERTS no longer has 2 entries: update this mirror")
    S = M.SRC[PL]
    _agree("Y_NOTCH", mm("Y_NOTCH"), S["Y_NOTCH"])
    _agree("WRIST_INSERT_D", mm("WRIST_INSERT_D"), S["INSERT_D"])


# ================================================================== the groups, in build_frame()'s order
def _shell(chamfer=True):
    """PL.frame_outer() (two ruled lofts chained at the palm section, intersected with the stepped front), then
    wrist_face_chamfer(). Returns the frame body."""
    rt = C.root()
    with group("Shell: two ruled lofts, the wrist section (62.5 × 43.3, R 10.8) to the palm section at y 35 (77.7 × 26, "
               "R 5) and on to y 64.8, cut to the stepped front (each block's x-range ends at its rear face)  "
               "[frame_outer]"):
        s0 = section("0", "WRIST_OUTER_W", "WRIST_OUTER_T", "WRIST_R", "wrist")
        s1 = section("Y_PALM", "2 * FRAME_HALF_W", "PALM_THICKNESS", "PALM_R", "palm")
        s2 = section("Y_FRONT_MAX", "2 * FRAME_HALF_W", "PALM_THICKNESS", "PALM_R", "front")
        f = loft(s0, s1, "new", "Wrist to palm, ruled loft [loft([s0, s1], ruled=True)]")
        body = f.bodies.item(0)
        body.name = "Frame"
        loft(s1, s2, "join", "Palm to front, ruled loft, joined [+ loft([s1, s2], ruled=True)]", bodies=[body])
        s = Sketch(rt.xYConstructionPlane, "SK Stepped front (top view): the four blocks' x-ranges, each to its rear face "
                   "[keep]")
        x0 = {d: f"PIN_X_{d.upper()} - FINGER_PITCH / 2" for d in DIGITS}
        x1 = {d: f"PIN_X_{d.upper()} + FINGER_PITCH / 2" for d in DIGITS}
        yf = {d: f"PIN_Y_{d.upper()} - BLOCK_BACK" for d in DIGITS}
        for a, b in zip(DIGITS, DIGITS[1:]):
            _agree(f"keep: {a}'s x1 = {b}'s x0", mm(x1[a]), mm(x0[b]))
        # block i spans xs[i] .. xs[i + 1] (neighbours share their boundary; the outer two reach KEEP_SIDE further)
        xs = [x0["index"] + " - KEEP_SIDE", x0["middle"], x0["ring"], x0["little"], x1["little"] + " + KEEP_SIDE"]
        verts = [(xs[0], "KEEP_Y0"), (xs[4], "KEEP_Y0")]
        for i in range(3, -1, -1):                                 # little .. index, along each block's rear face
            verts += [(xs[i + 1], yf[DIGITS[i]]), (xs[i], yf[DIGITS[i]])]
        _jpoly(s, ("x", "y"), verts)
        s.done()
        _span(s.profiles(), "-KEEP_Z", "KEEP_Z", "intersect", "Stepped front [body & keep]", "z", [body])
    if not chamfer:
        return body
    with group("Elephant-foot chamfer 0.4 round the wrist face: the shell's first 0.4 mm cut down to a ruled loft from the "
               "wrist outline inset 0.4 at y 0 to the shell's own outline at y 0.4  [wrist_face_chamfer: "
               "s - (box - keep)]"):
        e = "EF_CHAMFER"
        f_ = f"{e} / Y_PALM"
        k0 = section("0", f"WRIST_OUTER_W - 2 * {e}", f"WRIST_OUTER_T - 2 * {e}", f"WRIST_R - {e}", "wrist outline inset 0.4")
        k1 = section(e, f"WRIST_OUTER_W + {f_} * (2 * FRAME_HALF_W - WRIST_OUTER_W)",
                     f"WRIST_OUTER_T + {f_} * (PALM_THICKNESS - WRIST_OUTER_T)", f"WRIST_R + {f_} * (PALM_R - WRIST_R)",
                     "the shell's own outline at y 0.4")
        f = loft(k0, k1, "new", "Keep: ruled loft inset 0.4 -> 0 [keep]")
        keep = f.bodies.item(0)
        keep.name = "Keep (elephant foot)"
        s = Sketch(rt.xZConstructionPlane, "SK Elephant-foot cutter (end view) [box]")
        _rect(s, ("x", "z"), "-CUT_X", "CUT_X", "-CUT_Z", "CUT_Z")
        s.done()
        f = _span(s.profiles(), "-EF_RUN", e, "new", "Cutter box [box(-60, 60, -1, EF, -40, 40)]", "y")
        cutter = f.bodies.item(0)
        cutter.name = "Cutter (elephant foot)"
        M.combine(cutter, [keep], "cut", "Cutter less the keep [box - keep]")
        M.combine(body, [cutter], "cut", "Elephant-foot chamfer [s - (box - keep)]")
        _t("elephant foot")
    return body


def _pad(body):
    """insert_pad("a"): cyl + Pos(v * drop) * cyl + extrude(rect, drop, dir=v) + extrude(disc, drop, dir=v), each joined."""
    rt = C.root()
    g = pad_frame("a", mm("PAD_DEPTH"), mm("PAD_DROP"))
    with group("Insert pad under the thenar module's ear a: a cylinder R 4.1 round the insert, 8 back along the screw, "
               "swept 8 at 45° down and into the frame so it prints without support  [insert_pad('a')]"):
        s = Sketch(rt.xYConstructionPlane, "SK Pad frame: the screw axis at the frame floor and the 45° sweep (locked "
                   "points from thumb_frame() and THENAR_MOUNT_*) [mount_frame('a')]")
        pts = {k: s.fixed_point(g[k]) for k in ("A0", "A1", "B0", "B1")}
        pe = s.fixed_point(_add(g["p"], g["e"], mm("PAD_R")))
        axis_a = s.line3d(pts["A0"], pts["A1"])
        axis_b = s.line3d(pts["B0"], pts["B1"])
        path = s.line3d(pts["A1"], pts["B1"])
        s.done()
        down = tuple(-c for c in g["d"])
        pa = M.plane_on_path(axis_a, 1.0, "Plane square to the screw at the frame floor (pad top)")
        sa = Sketch(pa, "SK Pad disc R 4.1 at the frame floor [disc]")
        sa.circle(sa.o, "2 * PAD_R")
        sa.done()
        C.extrude_from(sa.profiles(), "0 mm", "PAD_DEPTH", "join", "Pad cylinder [cyl = rod(PAD_R, p - d depth, p)]",
                       down, bodies=[body])
        _t("pad cylinder")
        pb = M.plane_on_path(axis_b, 1.0, "Plane square to the screw at the pad top moved along v by PAD_DROP")
        sb = Sketch(pb, "SK Pad disc, moved [Pos(v * drop) * cyl]")
        sb.circle(sb.o, "2 * PAD_R")
        sb.done()
        C.extrude_from(sb.profiles(), "0 mm", "PAD_DEPTH", "join", "Pad cylinder, moved along v [Pos(v * drop) * cyl]",
                       down, bodies=[body])
        _t("pad cylinder, moved")
        pr = C.plane_3pts(pts["A0"], pts["A1"], pe, "Plane through the pad's axis, square to v's part across it")
        sr = Sketch(pr, "SK Pad slab through the axis: depth × 2 R [rect]")
        a0, a1 = sr.include(pts["A0"]), sr.include(pts["A1"])
        ax = sr.line3d(a0, a1)
        ax.isConstruction = True
        R = mm("PAD_R")
        q = [sr.point(_add(g[k], g["e"], sg * R)) for k, sg in (("A1", 1), ("A1", -1), ("A0", -1), ("A0", 1))]
        top, side1, bot, side2 = (sr.line3d(q[i], q[(i + 1) % 4]) for i in range(4))
        for ln, mid in ((top, a1), (bot, a0)):
            sr.gc.addMidPoint(mid, ln)
            sr.perpendicular(ln, ax)
            sr.length(ln, "2 * PAD_R")
        sr.done()
        sweep_parallel(sr.profiles(), path, "join", "Pad slab swept along v [extrude(rect, drop, dir=v)]", [body])
        sweep_parallel(sa.profiles(), path, "join", "Pad top disc swept along v [extrude(disc, drop, dir=v)]", [body])
    return body


def _shelves(body):
    """shelves(): per finger box & the palm section's prism, minus the screw holes and head counterbores (index: no
    insert_0; the M2's hole and counterbore instead), then joined to the frame."""
    rt = C.root()
    with group("Block shelves: four 3.5 thick shelves under the blocks' rear ends, trimmed to the palm section, with the "
               "screw holes and head counterbores from the palm face (index: the M2 in place of insert 0), joined  "
               "[shelves]"):
        s = Sketch(rt.xYConstructionPlane, "SK Shelves (top view): each block's width, from 2 behind its rear face to "
                   "its notch step [box]")
        for d in DIGITS:
            D = d.upper()
            _rect(s, ("x", "y"), f"PIN_X_{D} - BLOCK_W / 2", f"PIN_X_{D} + BLOCK_W / 2",
                  f"PIN_Y_{D} - BLOCK_BACK - SHELF_BACK", f"PIN_Y_{D} + Y_NOTCH - SHELF_GAP")
        s.done()
        f = _span(s.profiles(), "-PALM_THICKNESS / 2", "-PALM_THICKNESS / 2 + SHELF_T", "new", "Shelf boxes [box]", "z")
        shelves = {}
        for i in range(f.bodies.count):
            b = f.bodies.item(i)
            bb = b.boundingBox
            xc = (bb.minPoint.x + bb.maxPoint.x) * 5.0
            d = min(DIGITS, key=lambda q: abs(mcp_pin(q)[0] - xc))
            b.name = f"Shelf {d}"
            shelves[d] = b
        if len(shelves) != 4:
            raise RuntimeError(f"expected 4 shelf bodies, found {len(shelves)}")
        s = Sketch(rt.xZConstructionPlane, "SK Palm section for the shelves (77.7 × 26, R 5) [frame_section]")
        s.rounded_rect(("x", "z"), 0.0, "2 * FRAME_HALF_W", "PALM_THICKNESS", "PALM_R")
        s.done()
        for d in DIGITS:
            D = d.upper()
            _span(s.profiles(), f"PIN_Y_{D} - BLOCK_BACK - SEC_BACK", f"PIN_Y_{D} - BLOCK_BACK - SEC_BACK + SEC_LEN",
                  "intersect", f"{d.capitalize()} shelf within the palm section [s &= extrude(frame_section(...), -40)]", "y",
                  [shelves[d]])
        holes = Sketch(rt.xYConstructionPlane, "SK Shelf screw holes (top view): M3 Ø3.4, the index M2 Ø2.4")
        cbs = Sketch(rt.xYConstructionPlane, "SK Shelf counterbores (top view): M3 Ø6, the index M2 Ø4.2")
        for d in DIGITS:
            D = d.upper()
            for i in (1, 2):
                if d == "index" and i - 1 == M.SRC[PF]["INDEX_NO_INSERT"]:
                    continue
                at = {"x": f"PIN_X_{D} + BLK_INS{i}_X", "y": f"PIN_Y_{D} + BLK_INS{i}_Y"}
                holes.circle(_fpoint(holes, at), "2 * SHELF_HOLE_R")
                cbs.circle(_fpoint(cbs, at), "2 * SHELF_CB_R")
        at = {"x": "PIN_X_INDEX + SCREW2_X", "y": "PIN_Y_INDEX + SCREW2_Y"}
        holes.circle(_fpoint(holes, at), "SCREW_CLEAR_M2")
        cbs.circle(_fpoint(cbs, at), "M2_CB_D")
        holes.done()
        cbs.done()
        sh = list(shelves.values())
        z = "-PALM_THICKNESS / 2"
        _span(holes.profiles(C.has_radii("2 * SHELF_HOLE_R")), f"{z} - SHELF_HOLE_L / 2", f"{z} + SHELF_HOLE_L / 2", "cut",
              "M3 clearance holes [s -= Cylinder(1.7, 20)]", "z", sh)
        _span(holes.profiles(C.has_radii("SCREW_CLEAR_M2")), f"{z} - M2_HOLE_L / 2", f"{z} + M2_HOLE_L / 2", "cut",
              "Index M2 clearance hole [screw2_shelf_voids]", "z", [shelves["index"]])
        _span(cbs.profiles(C.has_radii("2 * SHELF_CB_R")), f"{z} - SHELF_CB_DEPTH", f"{z} + SHELF_CB_DEPTH", "cut",
              "M3 head counterbores [s -= Cylinder(3.0, 2 x 1.8)]", "z", sh)
        _span(cbs.profiles(C.has_radii("M2_CB_D")), f"{z} - M2_CB_DEPTH", f"{z} + M2_CB_DEPTH", "cut",
              "Index M2 head counterbore [screw2_shelf_voids]", "z", [shelves["index"]])
        M.combine(body, sh, "join", "Join the shelves [frame += shelves()]")
        _t("shelves")
    return body


def _harness_slot(body):
    with group("Harness slot: 16 × 3.5 through the wrist face, 8 deep, for the 12-wire harness  [box WRIST_HARNESS_SLOT]"):
        s = Sketch(C.root().xZConstructionPlane, "SK Harness slot (end view)")
        _rect(s, ("x", "z"), "HARNESS_X - HARNESS_W / 2", "HARNESS_X + HARNESS_W / 2", "HARNESS_Z - HARNESS_H / 2",
              "HARNESS_Z + HARNESS_H / 2")
        s.done()
        _span(s.profiles(), "SLOT_Y0", "SLOT_Y1", "cut", "Harness slot [frame -= box]", "y", [body])


def _wrist_inserts(body):
    with group("Wrist-screw inserts: 4 × Ø4 holes 6 deep for the M3 heat-set inserts the forearm's screws go into  "
               "[Cylinder WRIST_SCREWS]"):
        s = Sketch(C.root().xZConstructionPlane, "SK Wrist insert holes (end view)")
        for i in range(len(M.P.WRIST_SCREWS)):
            s.circle(_fpoint(s, {"x": f"WRIST_SCREW{i + 1}_X", "z": f"WRIST_SCREW{i + 1}_Z"}), "WRIST_INSERT_D")
        s.done()
        c = "(WRIST_INSERT_L / 2 - INS_BACK)"
        h = "(WRIST_INSERT_L + INS_RUN) / 2"
        _span(s.profiles(), f"{c} - {h}", f"{c} + {h}", "cut", "Wrist insert holes [frame -= Cylinder(INSERT_D / 2, "
              "WRIST_INSERT_L + 1)]", "y", [body])


def _dowels(body):
    with group("Dowel holes: 2 × Ø3 for the locating dowels across the wrist joint (pressed into the frame)  "
               "[Cylinder WRIST_DOWELS]"):
        s = Sketch(C.root().xZConstructionPlane, "SK Dowel holes (end view)")
        for i in range(len(M.P.WRIST_DOWELS)):
            s.circle(_fpoint(s, {"x": f"WRIST_DOWEL{i + 1}_X", "z": f"WRIST_DOWEL{i + 1}_Z"}), "PIN_D")
        s.done()
        _span(s.profiles(), "DOWEL_Y - DOWEL_L / 2", "DOWEL_Y + DOWEL_L / 2", "cut",
              "Dowel holes [frame -= Cylinder(PIN_D / 2, 7)]", "y", [body])


def _tunnels(body):
    """build_frame(): frame -= tube(route_wire(route, pre, post), SHEATH_TUNNEL_D / 2) for the four fingers and the thumb.
    Each route is a pipe (a circle of diameter SHEATH_TUNNEL_D swept square to the path) along a sketch of locked points:
    every join is tangent (G1), so build123d's Transition.ROUND never acts and the pipe is the same solid (job 7b's
    sweep check: exact cylinders and tori)."""
    paths = tunnel_paths()
    with group("Sheath tunnels: five Ø4.4 round tunnels for the PTFE sheaths, each a straight lead in from the wrist "
               "face, an R 25 arc, a straight, an R 25 arc and a straight lead into its knuckle block's socket (the "
               "thumb's ends at its sheath tip in the thenar seat)  [tube(route_wire(...), SHEATH_TUNNEL_D / 2)]"):
        for d in DIGITS + ("thumb",):
            nm = d.capitalize()
            src = "finger_route" if d != "thumb" else "thumb_route"
            prepost = "pre=1.0, post=0.5" if d != "thumb" else "pre=1.0, post=0.0"
            s, curves = route_sketch(f"SK {nm} tunnel route: lead, R 25 arc, straight, R 25 arc, lead (locked points "
                                     f"from tendon_routes.{src}) [route_wire({d}, {prepost})]", paths[d])
            _check_route(d, curves)
            C.pipe_path(curves, "SHEATH_TUNNEL_D", "cut", f"{nm} tunnel Ø4.4 [frame -= tube(route_wire, "
                        "SHEATH_TUNNEL_D / 2)]", bodies=[body])
            _t(f"{d} tunnel")


def _free_tendon(body):
    """build_frame(): frame -= F.rod(CH / 2, tip - v 0.5, q + v 1.0): the free tendon's hole, from inside the thumb
    tunnel's end on along the sheath's last heading v to 1.0 past q (idler 1's point on the swing axis)."""
    fv = free_values()
    with group("Free tendon hole: Ø1.37 from 0.5 inside the thumb tunnel's end, straight on along the sheath's last "
               "heading to 1 past idler 1's point on the swing axis  [frame -= F.rod(CH / 2, tip - v 0.5, q + v)]"):
        s = Sketch(C.root().xYConstructionPlane, "SK Free tendon line: 0.5 behind the sheath tip to 1 past q (locked "
                   "points from tendon_routes.thumb_route) [rod]")
        ln = s.line3d(s.fixed_point(fv["rod0"]), s.fixed_point(fv["rod1"]))
        s.done()
        _agree("free tendon line length", _length(ln), mm("FREE_BACK + THUMB_FREE_TO_IDLER + FREE_ON"))
        C.pipe_path([ln], "FREE_CH", "cut", "Free tendon hole Ø1.37 [frame -= F.rod(PL.F.CH / 2, ...)]", bodies=[body])
        _t("free tendon")
    return fv


def _mouth(body, fv):
    """free_tendon_mouth(tr): a 45° cone (apex m - U rc, axis U, height and top radius rc + past) cut where the free
    tendon's hole meets the seat's rear wall. Drawn as a revolve of its half section about the wall's normal through m:
    m and the normal's direction are locked points, the cone's size is dimensioned (MOUTH_RC, MOUTH_PAST)."""
    rt = C.root()
    U, m = fv["U"], fv["m"]
    e = _unit(_cross(U, fv["v"]))                    # square to U: the section plane holds U and the hole's axis
    e = _unit(_cross(e, U))
    _agree("mouth wall point t", _dot(_sub(m, fv["P0"]), U), mm("THUMB_BOSS_BACK_T - MOUTH_GAP"))
    with group("Free tendon mouth: a 0.5 × 45° countersink round the free tendon's hole where it opens into the seat's "
               "rear wall, its axis square to the wall (the swing axis), not along the slanted hole  "
               "[free_tendon_mouth]"):
        s = Sketch(rt.xYConstructionPlane, "SK Mouth axis: where the free tendon meets the rear wall, the wall's normal "
                   "and a side point (locked points from thumb_route and thumb_frame) [m, U]")
        pm, pu, pe = (s.fixed_point(q) for q in (m, _add(m, U, 3.0), _add(m, e, 3.0)))
        s.line3d(pm, pu).isConstruction = True
        s.done()
        pl = C.plane_3pts(pm, pu, pe, "Plane through the mouth's axis and the free tendon")
        sr = Sketch(pl, "SK Mouth half section: apex MOUTH_RC below the wall on its normal, height and top radius "
                    "MOUTH_RC + MOUTH_PAST (45°) [make_cone(0, rc + past, rc + past)]")
        mi, ui = sr.include(pm), sr.include(pu)
        ax = sr.line3d(mi, ui)
        ax.isConstruction = True
        rc, past = mm("MOUTH_RC"), mm("MOUTH_PAST")
        A = sr.point(_sub(m, _scale(U, rc)))
        T = sr.point(_add(m, U, past))
        Cn = sr.point(_add(_add(m, U, past), e, rc + past))
        for p in (A, T):
            sr.coincident(p, ax)
        sr.dist(mi, A, None, "MOUTH_RC")
        sr.dist(mi, T, None, "MOUTH_PAST")
        axis = sr.line3d(A, T)
        top = sr.line3d(T, Cn)
        sr.line3d(Cn, A)
        sr.perpendicular(top, axis)
        sr.length(top, "MOUTH_RC + MOUTH_PAST")
        sr.done()
        for k, p in (("apex", A), ("top", T)):
            g = sr.sk.sketchToModelSpace(p.geometry)
            _agree(f"mouth {k}", math.dist((g.x * 10, g.y * 10, g.z * 10), fv[k]), 0.0)
        _revolve(sr.profiles(), axis, "cut", "Free tendon mouth, 45° countersink [frame -= mouth]", [body])


GALLERY_WHAT = {
    "trunk": ("Trunk", "from the harness slot in the wrist face along the little-finger side of the back to the hub "
                       "behind the middle knuckle"),
    "index": ("Index branch", "from the hub to the index block's wire port"),
    "middle": ("Middle branch", "from the hub to the middle block's wire port"),
    "ring": ("Ring branch", "from the hub to the ring block's wire port"),
    "little": ("Little branch", "from the hub to the little block's wire port"),
    "thumb": ("Thumb branch", "from the hub across the back to the thenar module's corner"),
    "hall": ("Hall lead channel", "from the floor of the module's Hall-sensor groove up the thumb side into the thumb "
                                  "branch's end"),
}


def _gallery_route(nm, br):
    """A branch's polyline (with m1 and m2 on a port branch's last leg) as a sketch of locked points, a line per leg, and
    a +Y reference line (UP_REF long, construction) at every teardrop leg's start and every ball's centre. Returns
    (points, lines {leg index: line}, ups {chain index: up line})."""
    chain = br["chain"]
    s = Sketch(C.root().xYConstructionPlane, f"SK {GALLERY_WHAT[nm][0]}: the centreline's corners (locked points from "
               f"gallery_paths()){', the neck at m1 - m2' if br['neck'] else ''} and +Y references [gallery_paths()['{nm}']]")
    pts = [s.fixed_point(p) for p in chain]
    lines = {}
    for i in range(len(chain) - 1):
        lines[i] = s.line3d(pts[i], pts[i + 1])
    need = set(br["balls"]) | {i for i, k, _ in br["legs"] if k == "td"}
    ups = {}
    for i in sorted(need):
        u = s.line3d(pts[i], s.fixed_point(_add(chain[i], Y_UP, UP_REF)))
        u.isConstruction = True
        ups[i] = u
    s.done()
    return pts, lines, ups


def _td_leg(line, up, a, b, d_expr, what, key):
    """PL.rod_td_up(r, a, b), the teardrop case: on a plane square to the leg at a, a circle of diameter d_expr with a
    pointed 45° roof (two lines tangent to it meeting on the roof direction), swept along the leg as a new body. The roof
    direction is +Y projected square to the leg: the projection of the +Y reference line at a onto the plane (no computed
    angle). Constraints: the arc's centre on a, its radius, both lines tangent, the point on the projected line, one line at
    GAL_TD_ANGLE to it."""
    pl = M.plane_on_path(line, 0.0, f"Plane square to the {what} at its start")
    s = Sketch(pl, f"SK {what}: pointed teardrop Ø{mm(d_expr):g}, roof toward +Y [rod_td_up]")
    upr = s.ref(up)
    o = upr.startSketchPoint
    go = s.sk.sketchToModelSpace(o.geometry)
    if math.dist((go.x * 10, go.y * 10, go.z * 10), a) > 1e-6:
        o = upr.endSketchPoint
        go = s.sk.sketchToModelSpace(o.geometry)
        if math.dist((go.x * 10, go.y * 10, go.z * 10), a) > 1e-6:
            raise RuntimeError(f"{what}: the projected +Y line does not start at the leg's start")
    d = _unit(_sub(b, a))
    e_r = _unit(_add(Y_UP, d, -_dot(Y_UP, d)))
    e_s = _unit(_cross(e_r, d))
    r = mm(d_expr) / 2
    k = r / math.sqrt(2)

    def at(x, y):
        return _add(_add(a, e_s, x), e_r, y)
    arc = s.arc3(s.point(at(k, k)), at(0.0, -r), s.point(at(-k, k)))
    s.coincident(arc.centerSketchPoint, o)
    apex = s.point(at(0.0, r * math.sqrt(2)))
    a0, a1 = arc.startSketchPoint, arc.endSketchPoint
    l1 = s.line3d(a0, apex)
    l2 = s.line3d(apex, a1)
    s.tangent(arc, l1)
    s.tangent(arc, l2)
    s.radius(arc, f"({d_expr}) / 2")
    s.coincident(apex, upr)
    s.angle(l1, upr, "GAL_TD_ANGLE", at(0.4 * r, 1.6 * r))
    s.done()
    f = sweep_parallel(s.profiles(), line, "new", f"{what}, pointed teardrop Ø{mm(d_expr):g} [{key}]")
    return f.bodies.item(0)


def _round_leg(line, d_expr, what, key):
    """PL.rod_td_up(r, a, b) within 45° of +Y = F.rod(r, a, b): a pipe along the leg (a new body)."""
    f = C.pipe_path([line], d_expr, "new", f"{what}, round Ø{mm(d_expr):g} [{key}]")
    _t(what)
    return f.bodies.item(0)


def _ball(c_pt, up, third, c, r_expr, what, key):
    """td_ball(c, R): a sphere R at c with a 45° cone toward +Y on it (apex R sqrt(2) above c), as the revolve of its half
    section about the +Y line through c: the arc from the bottom (R below c) to the cone's tangent point, the cone's line
    tangent to it at BALL_CONE_ANGLE to the axis, and the axis back. The plane holds the axis and `third` (another
    locked point of the branch)."""
    cup = up.endSketchPoint
    pl = C.plane_3pts(c_pt, cup, third, f"Plane through the {what}'s vertical axis")
    s = Sketch(pl, f"SK {what}: half section, sphere R {mm(r_expr):.3f} and its 45° cone toward +Y [td_ball]")
    ci, ui = s.include(c_pt), s.include(cup)
    ax = s.line3d(ci, ui)
    ax.isConstruction = True
    R = mm(r_expr)
    g = third.worldGeometry
    tp = (g.x * 10, g.y * 10, g.z * 10)
    w = _sub(tp, c)
    w = _add(w, Y_UP, -_dot(w, Y_UP))
    if math.sqrt(_dot(w, w)) < 0.5:
        raise RuntimeError(f"{what}: the third point is (nearly) on the vertical axis; pick another")
    n = _unit(w)                                         # in the plane, square to the axis
    h = R / math.sqrt(2)
    B = s.point(_add(c, Y_UP, -R))
    T = s.point(_add(_add(c, Y_UP, h), n, h))
    mid = _add(_add(c, n, R * math.cos(math.radians(-22.5))), Y_UP, R * math.sin(math.radians(-22.5)))
    arc = s.arc3(B, mid, T)
    s.coincident(arc.centerSketchPoint, ci)
    s.radius(arc, r_expr)
    b0, t0 = arc.startSketchPoint, arc.endSketchPoint
    if b0.geometry.distanceTo(B.geometry) > b0.geometry.distanceTo(T.geometry):
        b0, t0 = t0, b0
    s.coincident(b0, ax)
    A = s.point(_add(c, Y_UP, R * math.sqrt(2)))
    cone = s.line3d(t0, A)
    s.tangent(arc, cone)
    s.coincident(A, ax)
    s.angle(cone, ax, "BALL_CONE_ANGLE", _add(_add(c, Y_UP, R * 1.2), n, 0.2 * R))
    s.line3d(A, b0)
    s.done()
    f = _revolve(s.profiles(), ax, "new", f"{what}, sphere R {mm(r_expr):.3f} + 45° cone toward +Y [{key}]")
    return f.bodies.item(0)


def _neck(pts, n, what, key):
    """port_neck(): Solid.make_cone(GALLERY_D / 2, PORT_NECK_D / 2, L, Plane(origin=m1, z_dir=d)), the revolve of its
    half section (m1 - m2 on the leg, the two radii square to it) in the plane of the branch's hub, corner and port."""
    i = n["i"]
    hub, corner, port = pts[0], pts[i - 1], pts[i + 2]
    pl = C.plane_3pts(hub, corner, port, f"Plane through the {what}'s branch (hub, corner, port)")
    s = Sketch(pl, f"SK {what}: half section, Ø{mm('GALLERY_D'):g} at m1 to Ø{mm('PORT_NECK_D'):g} at m2 [make_cone]")
    i1, i2 = s.include(pts[i]), s.include(pts[i + 1])
    ax = s.line3d(i1, i2)
    g = hub.worldGeometry
    w = _sub((g.x * 10, g.y * 10, g.z * 10), n["m1"])
    nn = _unit(_add(w, n["d"], -_dot(w, n["d"])))
    p2 = s.point(_add(n["m2"], nn, mm("PORT_NECK_D") / 2))
    p1 = s.point(_add(n["m1"], nn, mm("GALLERY_D") / 2))
    la, lc = s.line3d(i2, p2), s.line3d(p1, i1)
    s.line3d(p2, p1)
    s.perpendicular(la, ax)
    s.perpendicular(lc, ax)
    s.length(la, "PORT_NECK_D / 2")
    s.length(lc, "GALLERY_D / 2")
    s.done()
    f = _revolve(s.profiles(), ax, "new", f"{what}, cone Ø{mm('GALLERY_D'):g} → Ø{mm('PORT_NECK_D'):g} [{key}]")
    return f.bodies.item(0)


def _check_branch(nm, br, lines):
    """The drawn branch against its parameters: a port branch's m1 PORT_NECK_LEN behind its port (in y), the cone's
    length (GALLERY_D - PORT_NECK_D) / 2 / tan(alpha) with alpha = 90° - PORT_NECK_FLANK - the leg's lean."""
    n = br["neck"]
    if not n:
        return
    _agree(f"{nm} neck: port y - m1 y", n["b"][1] - n["m1"][1], mm("PORT_NECK_LEN"))
    alpha = 90.0 - M._value("PORT_NECK_FLANK", "deg") - n["lean"]
    _agree(f"{nm} neck: cone length", _length(lines[n["i"]]),
           (mm("GALLERY_D") - mm("PORT_NECK_D")) / 2 / math.tan(math.radians(alpha)))


def gallery_tools(nm, pts):
    """One branch's pieces as new bodies (gallery_branch(nm, pts)): the legs, the neck cone, the balls. Returns them."""
    br = gallery_branch(nm, pts)
    title = GALLERY_WHAT[nm][0]
    sp, lines, ups = _gallery_route(nm, br)
    _check_branch(nm, br, lines)
    chain = br["chain"]
    tools = []
    for i, kind, d_expr in br["legs"]:
        if br["neck"] and i == br["neck"]["i"] + 1:
            what, key = f"{title} port leg (after the neck)", "rod_td_up(PORT_NECK_D / 2, m2, b)"
        elif br["neck"] and i == br["neck"]["i"] - 1:
            what, key = f"{title} leg {i + 1} (to the neck)", "channel: rod_td_up(r, corner, m1)"
        else:
            what, key = f"{title} leg {i + 1}", "channel: rod_td_up"
        if kind == "td":
            tools.append(_td_leg(lines[i], ups[i], chain[i], chain[i + 1], d_expr, what, key))
        else:
            tools.append(_round_leg(lines[i], d_expr, what, key.replace("rod_td_up", "rod_td_up = F.rod")))
        _t(what)
    if br["neck"]:
        tools.append(_neck(sp, br["neck"], f"{title} neck", "port_neck: make_cone"))
    for i in br["balls"]:
        end = i == len(chain) - 1
        third = sp[i - 1] if i > 0 else sp[1]
        what = f"{title} {'end' if end else 'corner'} ball {i}"
        tools.append(_ball(sp[i], ups[i], third, chain[i], br["ball_r"], what, "td_ball"))
    return tools


def _gallery(body):
    """frame -= gallery_cut(): each branch in its own group, its pieces made as new bodies and cut from the frame together
    (gallery_cut() is the union of the branches; a piece that removes nothing alone, e.g. the Hall channel's end ball
    inside the thumb branch's, is then no failed cut)."""
    for nm, pts in gallery_paths().items():
        title, how = GALLERY_WHAT[nm]
        d = "Ø2.5" if nm == "hall" else "Ø4"
        neck = ", necked to Ø3 over its last 3 mm (45°-class cone)" if nm in DIGITS else ""
        what = title if nm == "hall" else title.lower()
        with group(f"Wire gallery, {what}: {d} channel {how}{neck}; pointed teardrops where a leg leans more than "
                   f"45° from the print's +Y, round otherwise, teardrop balls at the corners  "
                   f"[gallery_branch('{nm}')]"):
            tools = gallery_tools(nm, pts)
            M.combine(body, tools, "cut", f"{title} cut from the frame [frame -= gallery_branch('{nm}')]")
            _t(f"gallery {nm}")


def branch_check(nm="index", step=None, keep_open=False):
    """Job 7c step 1: one gallery branch alone (its pieces joined into one body) in an unsaved document, for compare_step
    against build123d's gallery_branch(nm, pts) (scratch/mirrors/frame_7c_src.py --branch <nm>)."""
    doc = _new_doc(f"frame_branch_check_{nm}")
    PLANES.clear()
    sources()
    _parameters_7c()
    tools = gallery_tools(nm, gallery_paths()[nm])
    body = tools[0]
    if len(tools) > 1:
        M.combine(body, tools[1:], "join", f"{nm} branch joined")
    print("bodies", C.root().bRepBodies.count, "faces", body.faces.count, face_types(body))
    problems = C.report(verbose=False)
    print("problems:", problems)
    M.measure(step)
    if not keep_open:
        doc.close(False)


def _notch(body):
    with group("Thenar-corner notch: the palm-side corner on the thumb side cut away for the thenar module, slanted at "
               "the front  [notch_cut = yz_prism(poly_edges(notch))]"):
        s = Sketch(C.root().yZConstructionPlane, "SK Notch outline (side view, y-z)")
        _jpoly(s, ("y", "z"), [("NOTCH_Y0", "NOTCH_ZT"), ("NOTCH_Y1", "NOTCH_ZT"), ("NOTCH_Y1 - NOTCH_CUT", "NOTCH_ZB"),
                               ("NOTCH_Y0", "NOTCH_ZB")])
        s.done()
        _span(s.profiles(), "-FRAME_HALF_W - NOTCH_OUT", "-NOTCH_X", "cut", "Thenar-corner notch [frame -= notch_cut]", "x",
              [body])


def _frame():
    """build_frame() in the source's order (so far: the additions and the cuts of jobs 7a, 7b and 7c)."""
    PLANES.clear()
    _parameters()
    body = _shell()
    _pad(body)
    _shelves(body)
    _tunnels(body)
    _gallery(body)
    _harness_slot(body)
    _wrist_inserts(body)
    _dowels(body)
    fv = _free_tendon(body)
    _mouth(body, fv)
    # job 7d: module_seat, insert holes, thumb_clearance_cut, hub teardrop, service_loop, shelf_trim
    _notch(body)
    return body


# ================================================================== entry points
def build(name=NAME):
    sources()
    return M.build(FOLDER, name, _frame, f"Real palm_frame_v1 build_frame() mirrored from build123d, stage {STAGE} "
                                         "(study/real_history/palm_frame_v1/frame.py)")


def open_saved(name=NAME):
    return M.open_saved(FOLDER, name)


def _new_doc(name):
    a = C.app()
    M.close_all()
    doc = a.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(a.activeProduct)
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    des.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    C.S.clear()
    C.S.update(name=name, doc=doc, design=des, folder=None, is_new=True, tags=C._source_tags(), params=[], sketches=[],
               groups=[])
    return doc


def face_types(body):
    S = adsk.core.SurfaceTypes
    names = {S.PlaneSurfaceType: "plane", S.CylinderSurfaceType: "cylinder", S.ConeSurfaceType: "cone",
             S.SphereSurfaceType: "sphere", S.TorusSurfaceType: "torus", S.EllipticalCylinderSurfaceType: "ell-cyl",
             S.EllipticalConeSurfaceType: "ell-cone", S.NurbsSurfaceType: "nurbs"}
    out = {}
    for i in range(body.faces.count):
        k = names.get(body.faces.item(i).geometry.surfaceType, "other")
        out[k] = out.get(k, 0) + 1
    return out


def loft_check(step=None, keep_open=False):
    """Job 7a step 1: only PL.frame_outer() (the two chained lofts and the stepped front) in an unsaved document."""
    doc = _new_doc("frame_loft_check")
    PLANES.clear()
    sources()
    _parameters()
    body = _shell(chamfer=False)
    print("faces", body.faces.count, face_types(body))
    problems = C.report(verbose=False)
    print("problems:", problems)
    M.measure(step, faces=False)
    if not keep_open:
        doc.close(False)


def sweep_check(digit="index", step=None, keep_open=False):
    """Job 7b step 1: one tunnel alone (route sketch + pipe, a new body) in an unsaved document, for compare_step against
    build123d's PL.tube of the same route (scratch/mirrors/frame_7b_src.py --tube <digit>)."""
    doc = _new_doc(f"frame_sweep_check_{digit}")
    PLANES.clear()
    sources()
    for n in ("SHEATH_TUNNEL_D", "SHEATH_BEND_R_MIN", "SHEATH_LEAD", "THUMB_SOCKET_DEPTH"):
        param(n)
    _inline("TUNNEL_PRE", 1.0, "route_wire pre")
    _inline("TUNNEL_POST", 0.5, "route_wire post (fingers)")
    _inline("THUMB_POST", 0.0, "route_wire post (thumb)")
    segs = tunnel_paths()[digit]
    s, curves = route_sketch(f"SK {digit} tunnel route (locked points)", segs)
    _check_route(digit, curves)
    f = C.pipe_path(curves, "SHEATH_TUNNEL_D", "new", f"{digit} tunnel (pipe)")
    body = f.bodies.item(0)
    print("segments", [g[0] for g in segs], "curves", [c.objectType.split("::")[-1] for c in curves])
    print("faces", body.faces.count, face_types(body))
    for i in range(body.faces.count):
        fc = body.faces.item(i)
        print("   face", i, face_types_one(fc), f"area {fc.area * 100:.6f} mm2")
    problems = C.report(verbose=False)
    print("problems:", problems)
    M.measure(step)
    if not keep_open:
        doc.close(False)


def face_types_one(face):
    S = adsk.core.SurfaceTypes
    g = face.geometry
    t = g.surfaceType
    if t == S.CylinderSurfaceType:
        return f"cylinder R {g.radius * 10:.9f}"
    if t == S.TorusSurfaceType:
        return f"torus R {g.majorRadius * 10:.9f} r {g.minorRadius * 10:.9f}"
    if t == S.PlaneSurfaceType:
        return "plane"
    return f"other ({t})"


def scratch(name=NAME, step=None, keep_open=False, trace=False):
    """Build the design in a new unsaved document (to try changes); report it, optionally export a STEP, then close it
    without saving (trace=True prints Fusion's volume after every feature)."""
    import time
    global TRACE
    TRACE = trace
    doc = _new_doc(name)
    t0 = time.perf_counter()
    try:
        sources()
        _frame()
        problems = C.report(verbose=False)
        st = M.stats()
        print(M.line(name, st, time.perf_counter() - t0), "PROBLEMS: " + "; ".join(problems) if problems else "OK")
        M.measure(step)
    finally:
        TRACE = False
    if not keep_open:
        doc.close(False)
    return st


def shots(name=NAME):
    """iso; front = Fusion's Front view (from +Z, the back of the hand, fingers up); right (from +X, the little-finger
    side); palm = from the palm side and the thumb side (the shelves with their holes, the insert pad, the notch);
    tunnels (stage 7b) / gallery (from stage 7c) = the back of the hand, the frame made see-through (opacity 0.25; the
    document is then modified: close it without saving)."""
    for v in ("iso", "front", "right"):
        M.shots(f"frame_{STAGE}", (v,))
    if STAGE == "7a":
        M.shot_from(f"frame_{STAGE}", "palm", (-0.7, -0.25, -1.0), up=(0.0, 1.0, 0.0))
        return
    body = C.root().bRepBodies.item(0)
    body.opacity = 0.25
    if STAGE == "7b":
        M.shot_from(f"frame_{STAGE}", "tunnels", (-0.25, -0.15, 1.0), up=(0.0, 1.0, 0.0))
        return
    M.shot_from(f"frame_{STAGE}", "gallery", (0.15, -0.35, 1.0), up=(0.0, 1.0, 0.0))


if __name__ == "__main__":
    if "--hashes" in sys.argv:
        h = hashes()
        print("SOURCE_HASHES = {")
        for (p, n), v in h.items():
            print(f'    "{os.path.basename(p)}:{n}": "{v}",')
        print("}")
    if "--values" in sys.argv:
        M.load([(TRT, TRT_SRC, {}, False)])
        g = pad_frame()
        for k in ("p", "d", "v", "e", "B1"):
            print(k, tuple(round(c, 6) for c in g[k]))
        for d in DIGITS:
            print(d, mcp_pin(d))
    if "--routes" in sys.argv:                   # the ported routes as JSON (scratch/mirrors/frame_7b_src.py compares)
        import json
        M.load([(F1, F1_SRC, {}, False), (TRT, TRT_SRC, {}, False)])
        out = {d: [list(map(list, seg[1:])) for seg in segs] for d, segs in tunnel_paths().items()}
        fv = free_values()
        out["free"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in fv.items()}
        print(json.dumps(out))
    if "--gallery" in sys.argv:                  # the ported gallery as JSON (scratch/mirrors/frame_7c_src.py --points)
        import json
        sources()
        g = gallery_paths()
        out = dict(paths={k: [list(p) for p in v] for k, v in g.items()}, necks={}, kinds={})
        for nm, pts in g.items():
            b = gallery_branch(nm, pts)
            out["kinds"][nm] = [k for _, k, _ in b["legs"]] if b["neck"] is None else \
                [k for _, k, _ in b["legs"][:-1]] + ["cone", b["legs"][-1][1]]
            if b["neck"]:
                out["necks"][nm] = {k: list(b["neck"][k]) for k in ("m1", "m2", "d")}
        print(json.dumps(out))
