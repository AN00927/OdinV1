"""Stage 1 bench rig v0: one drive, one coupler, one index sheath route, one knuckle block and finger.

PROVISIONAL TEST FIXTURE (Phase 3). It lays the index finger's whole tendon path flat on one printed
deck, at the real lengths and bends, so tests T2-T5 and the return-cord tuning measure what the hand
will see:
  drive_v0 (yawed 4.4 deg, the index's comb bend) -> comb post (PTFE liner stub, its front face = the
  forearm's comb face) -> 42 mm coupler run with an engraved mm scale -> bulkhead post (5 mm, Ø2.2
  tendon hole; the sheath stops on its front face) -> the index's palm sheath route made flat
  (lead - arc - straight - arc - lead) in an open groove with 4 bridges -> knuckle block on a shelf ->
  the finger, hanging free past the deck's front edge.
Two L-section rails lift the deck so a kitchen scale fits under the fingertip.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/stage1_rig_v0/stage1_rig_v0.py
Exports to cad/stage1_rig_v0/export/ and writes export/rig_report.txt.

Rig frame: +Y along the tendon from the drive toward the finger; deck top at z = 0; the tendon line
downstream of the comb runs along x = 0 at z = H_T; y = 0 is the bulkhead's rear (bay) face, so the
forearm's y = this y - 5 (comb face y = -42 here = -47 in the forearm; wrist plane y = +5 here).
The finger route turns toward -X.
"""

import math
import os
import sys

from build123d import (Align, Axis, Box, Compound, Cone, Cylinder, Line, Plane, Pos, Rot, Solid, Text,
                       ThreePointArc, Vector, Wire, Circle, chamfer, export_step, export_stl, extrude, make_face,
                       revolve, sweep)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
for sub in ("params", os.path.join("cad", "drive_v0"), os.path.join("cad", "coupler_v2"),
            os.path.join("research", "calcs")):
    sys.path.insert(0, os.path.join(_repo, sub))
import odin_params as P  # noqa: E402
import drive_v0 as D  # noqa: E402
import coupler_v2 as C  # noqa: E402  (pull-tab pin coupler; coupler_v1 is superseded)
import tendon_routes as TRT  # noqa: E402

# finger and knuckle block: finger_v2 + knuckle_block_v1 (cad/finger_v2, cad/knuckle_block_v1); until
# they exist, finger_v1 + palm_layout_v0's make_block (same outer interfaces)
try:
    sys.path.insert(0, os.path.join(_repo, "cad", "finger_v2"))
    sys.path.insert(0, os.path.join(_repo, "cad", "knuckle_block_v1"))
    import finger_v2 as F  # noqa: E402
    import knuckle_block_v1 as K  # noqa: E402
    SOURCE = "finger_v2 + knuckle_block_v1"
except ImportError as exc:
    sys.path.insert(0, os.path.join(_repo, "cad", "finger_v1"))
    sys.path.insert(0, os.path.join(_repo, "cad", "palm_layout_v0"))
    import finger_v1 as F  # noqa: E402
    import palm_layout_v0 as K  # noqa: E402
    SOURCE = f"FALLBACK finger_v1 + palm_layout_v0.make_block ({exc})"

OUT = []


def say(s=""):
    print(s)
    OUT.append(s)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def xform(loc, v):
    """A point moved by a Location."""
    return (loc * Pos(v.X, v.Y, v.Z)).position


def overlap(a, b):
    try:
        v = (a & b).volume
    except Exception:
        return 0.0
    return v if v > 1e-3 else 0.0


# ------------------------------------------------------------------ main dimensions
H_T = D.AXIS_Z - P.SPOOL_R_OPTIONS[1]          # tendon height above the deck (9.5): spool B's bottom tangent
DECK_T = 6.0                                   # deck plate thickness
RUN = -P.WRIST_BAY_END - P.WRIST_BULKHEAD_T    # 42: comb face -> bulkhead rear face
Y_COMB = -RUN                                  # comb post front face ("comb face")
COMB_T = 4.0                                   # comb post along Y = the PTFE liner stub's length
COMB_W, COMB_H = 10.0, H_T + 4.0
LINER_D = P.PTFE_SMALL_OD + P.CLEAR_TUBE_PRESS  # 1 x 2 mm PTFE stub, held in the post
MOUTH_C = 0.4                                  # rounded (chamfered) bore mouths
COMB_BEND = 4.4                                # deg: the index's forearm comb bend (research/calcs/phase2_checks.py)
DRIVE_GAP = 8.0                                # free tendon from the drive's front face to the comb post
BULK_T = P.WRIST_BULKHEAD_T                    # 5
BULK_W, BULK_H = 20.0, H_T + 5.0
HOLE_D = P.BULKHEAD_TENDON_HOLE_D              # 2.2
HOLE_C = 0.4                                   # bay-side chamfer of the tendon hole
# sheath route: the index's palm route made flat (tendon_routes.finger_route("index"))
_route = TRT.finger_route("index")
SHEATH_R = P.SHEATH_BEND_R_MIN
BEND_TOTAL = float(_route["bend_total"])       # 42.56 deg
ARC = BEND_TOTAL / 2                           # 21.28 deg each, the second the other way
STRAIGHT = float(_route["stats"]["straight"])  # 40.63
LEAD = P.SHEATH_LEAD
GROOVE_W = P.SHEATH_TUNNEL_D                   # 4.4 open-top U groove
RIB_WALL = 2.0
RIB_W = GROOVE_W + 2 * RIB_WALL                # 8.4
RIB_TOP = H_T + GROOVE_W / 2                   # sheath sits fully in the groove
BRIDGE_L = 2.5                                 # along the path, centred on each arc end
BRIDGE_TOP = H_T + C.TD_CAP * GROOVE_W / 2 + 1.6
RIB_END_GAP = 0.3                              # rib stops this short of the block's rear face
# block and shelf
BB = P.BLOCK_BACK
SHELF_TOP = H_T - (K.Z_T - K.Z_NOTCH)          # 5.4: the block's notch sits on it
SHELF_BACK = 2.0                               # shelf starts this far behind the block (as the palm frame)
SHELF_FRONT_GAP = 0.2                          # shelf (and deck) front stops this short of the notch end
CSK_D = P.CSK_HEAD_D["M3"]                     # block screws: M3 countersunk from the deck's underside
BLOCK_SCREW_L = 8.0                            # M3 x 8 countersunk, head flush with the fist slot's ceiling
FIST_SLOT_W = P.BLOCK_W                       # deck cut away under the block and finger, so the fist curls under the shelf;
                                               # as wide as the block so the screw seats (x ±6, Ø6.2) fit in its ceiling
FIST_SLOT_L = 34.0                             # ... this far back from the deck front (the fist's tip reaches ≈ 31)
SHELF_SIDE = 6.0                               # shelf (the "palm") reaches this far past each side of the slot
# rails and scale
SCALE_PAN_MAX = 30.0                           # tallest kitchen-scale pan the rig plans for
RAIL_H = 75.0                                  # = SCALE_PAN_MAX + 68.0 (the finger's lowest point below the MCP at the
                                               # pinch pose 80/11) - 23.0 (MCP above the deck bottom): a 30 mm pan meets the
                                               # finger at 80/11, card shims raise it for smaller angles, and the hanging
                                               # finger never reaches the bench (45 mm rails: it touches at ≈ 80/11)
RAIL_WEB = 8.0
RAIL_FOOT_W, RAIL_FOOT_T = 22.0, 5.0           # foot flange outward, for C-clamps
RAIL_GUSSET = 5.0
RAIL_SETBACK = 70.0                            # rails stop this far behind the deck's front: a scale slides under it
DECK_EDGE = 9.0                                # free strip along each deck side for the rail screws
TICK_W, ENGRAVE = 0.45, 0.6
SCALE_X0 = 4.0                                 # ticks start here (+X side of the run)
FONT = 3.5


# ------------------------------------------------------------------ the sheath path (flat, z = H_T)
def path_segments(y_start):
    """Segments of the sheath path from the bulkhead's front face: list of dicts with start point,
    heading, kind, and length; arcs also carry centre, radius, turn sign (+1 = left / -X)."""
    th = math.radians(ARC)
    segs = []
    p = Vector(0, y_start, 0)
    h = Vector(0, 1, 0)

    def add_line(p, h, L):
        segs.append(dict(kind="line", p=p, h=h, L=L))
        return p + h * L

    def add_arc(p, h, sign):
        n = Vector(-h.Y, h.X, 0) * sign             # toward the centre
        c = p + n * SHEATH_R
        segs.append(dict(kind="arc", p=p, h=h, c=c, sign=sign, L=SHEATH_R * th, th=ARC))
        a = th * sign
        hn = Vector(h.X * math.cos(a) - h.Y * math.sin(a), h.X * math.sin(a) + h.Y * math.cos(a), 0)
        r = p - c
        rn = Vector(r.X * math.cos(a) - r.Y * math.sin(a), r.X * math.sin(a) + r.Y * math.cos(a), 0)
        return c + rn, hn

    p = add_line(p, h, LEAD)
    p, h = add_arc(p, h, +1)
    p = add_line(p, h, STRAIGHT)
    p, h = add_arc(p, h, -1)
    p = add_line(p, h, LEAD)
    s = 0.0
    for g in segs:
        g["s0"], s = s, s + g["L"]
    return segs, p


def seg_point(g, t):
    """Point and heading t mm into segment g."""
    if g["kind"] == "line":
        return g["p"] + g["h"] * t, g["h"]
    a = (t / SHEATH_R) * g["sign"]
    r = g["p"] - g["c"]
    rn = Vector(r.X * math.cos(a) - r.Y * math.sin(a), r.X * math.sin(a) + r.Y * math.cos(a), 0)
    h = g["h"]
    hn = Vector(h.X * math.cos(a) - h.Y * math.sin(a), h.X * math.sin(a) + h.Y * math.cos(a), 0)
    return g["c"] + rn, hn


def along(segs, profile, s0, s1):
    """Solid of a profile (function returning edges in local (lateral, z) coordinates) swept along the
    path from arc length s0 to s1: extrusions on the straights, revolutions on the arcs (exact)."""
    out = None
    for g in segs:
        a, b = max(s0, g["s0"]), min(s1, g["s0"] + g["L"])
        if b - a < 1e-6:
            continue
        p, h = seg_point(g, a - g["s0"])
        pl = Plane(origin=(p.X, p.Y, 0), x_dir=Vector(0, 0, 1).cross(h), z_dir=h)
        f = pl * make_face(Wire(profile()))
        if g["kind"] == "line":
            sol = extrude(f, amount=b - a)
        else:
            ax = Axis((g["c"].X, g["c"].Y, 0), (0, 0, g["sign"]))
            sol = revolve(f, ax, math.degrees((b - a) / SHEATH_R))
        out = sol if out is None else out + sol
    return out


def rect(x0, x1, z0, z1):
    return [Line((x0, z0), (x1, z0)), Line((x1, z0), (x1, z1)), Line((x1, z1), (x0, z1)), Line((x0, z1), (x0, z0))]


def u_profile():
    """Open-top U groove: circle at the tendon line + straight walls up and out."""
    r = GROOVE_W / 2
    top = RIB_TOP + 2.0
    return [Line((-r, H_T), (-r, top)), Line((-r, top), (r, top)), Line((r, top), (r, H_T)),
            ThreePointArc((r, H_T), (0, H_T - r), (-r, H_T))]


def td_profile():
    """Under a bridge: the groove's circle with a 45 deg roof (prints without support)."""
    return [Pos(0, H_T, 0) * e for e in C.td_edges(GROOVE_W / 2)]


def path_wire(segs, extra=0.0):
    """Centreline wire at z = H_T (+ extra mm straight past the end, e.g. into the block's socket)."""
    edges = []
    for g in segs:
        p0, _ = seg_point(g, 0)
        p1, _ = seg_point(g, g["L"])
        if g["kind"] == "line":
            edges.append(Line((p0.X, p0.Y, H_T), (p1.X, p1.Y, H_T)))
        else:
            pm, _ = seg_point(g, g["L"] / 2)
            edges.append(ThreePointArc((p0.X, p0.Y, H_T), (pm.X, pm.Y, H_T), (p1.X, p1.Y, H_T)))
    if extra:
        g = segs[-1]
        p1, h = seg_point(g, g["L"])
        edges.append(Line((p1.X, p1.Y, H_T), (p1.X + h.X * extra, p1.Y + h.Y * extra, H_T)))
    return Wire(edges)


def path_check(w):
    """Bend radius and total bend measured on the CAD path."""
    radii, total = [], 0.0
    for e in w.edges():
        if "CIRCLE" in str(e.geom_type).upper():
            radii.append(e.radius)
        t0, t1 = e.tangent_at(0), e.tangent_at(1)
        total += math.degrees(math.acos(max(-1, min(1, t0.dot(t1)))))
    return radii, total, w.length


# ------------------------------------------------------------------ parts
def drive_placement():
    """Location of drive_v0 on the deck: yawed COMB_BEND so its tendon reaches the comb at that angle."""
    a = math.radians(COMB_BEND)
    d = Vector(-math.sin(a), math.cos(a), 0)
    bend = Vector(0, Y_COMB - COMB_T / 2, H_T)                 # the tendon turns inside the comb liner
    exit_pt = bend - d * (DRIVE_GAP + COMB_T / 2)             # drive's front face on the tendon line
    e_local = Vector(D.WIND_X, DRIVE_SOCK_END, H_T)
    rot = Rot(0, 0, COMB_BEND)
    t = exit_pt - xform(rot, e_local)
    return Pos(t.X, t.Y, 0) * rot, d


def build_drive():
    spool_a, end_a = D.make_spool(P.SPOOL_R_OPTIONS[0])
    spool_b, end_b = D.make_spool(P.SPOOL_R_OPTIONS[1])
    spool_end = max(end_a, end_b)
    blk, xm, sock_y0, (x_min, x_max) = D.make_block(spool_end)
    blk = D.tendon_cut(blk, P.SPOOL_R_OPTIONS[1], xm, sock_y0)
    stub = D.x_cyl(D.STUB_D / 2, (spool_end - (end_b - D.STUB_SOCKET_L)) + D.PILLAR_GAP + D.BRG["B"],
                   end_b - D.STUB_SOCKET_L)
    return dict(block=blk, spool=spool_b, stub=stub, motor=D.motor_dummy(),
                holes=D.base_holes(x_min, x_max), x_min=x_min, x_max=x_max)


DRIVE_SOCK_END = 14.0 + 12.0      # drive_v0: socket block y 14 .. 26 (sock_y0 + 12), the tendon leaves here


def build(log=say):
    R = {}
    segs, p_end = path_segments(BULK_T)
    R["segs"] = segs
    y_rear = p_end.Y                                           # block rear face
    x_blk = p_end.X
    pin = Vector(x_blk, y_rear + BB, H_T - K.Z_T)
    R["pin"] = pin
    y_front = pin.Y + K.Y_NOTCH - SHELF_FRONT_GAP              # shelf front = deck front
    # drive
    dr = build_drive()
    loc, d_in = drive_placement()
    R["drive_loc"] = loc
    drive_parts = {k: loc * dr[k] for k in ("block", "spool", "stub", "motor")}
    R["drive"] = drive_parts
    holes = [xform(loc, Vector(hx, hy, 0)) for hx, hy in dr["holes"]]
    R["drive_holes"] = holes
    fb = drive_parts["block"].bounding_box()
    # deck outline
    x0 = min(fb.min.X, x_blk - P.BLOCK_W / 2) - DECK_EDGE
    x1 = max(fb.max.X, SCALE_X0 + 13.0) + DECK_EDGE
    y0 = fb.min.Y - 4.0
    R["deck_xy"] = (x0, x1, y0, y_front)
    deck = box(x0, x1, y0, y_front, -DECK_T, 0)
    deck = chamfer(deck.edges().group_by(Axis.Z)[0], 0.6)   # bed-side edges
    # comb post
    comb = box(-COMB_W / 2, COMB_W / 2, Y_COMB - COMB_T, Y_COMB, -0.5, COMB_H)
    # bulkhead post
    bulk = box(-BULK_W / 2, BULK_W / 2, 0, BULK_T, -0.5, BULK_H)
    # rib along the sheath path, bridges, shelf
    s_tot = segs[-1]["s0"] + segs[-1]["L"]
    rib = along(segs, lambda: rect(-RIB_W / 2, RIB_W / 2, -0.5, RIB_TOP), 0, s_tot - RIB_END_GAP)
    bridge_s = []
    for g in segs:
        if g["kind"] == "arc":
            bridge_s += [g["s0"], g["s0"] + g["L"]]
    R["bridge_s"] = bridge_s
    bridges = None
    for s in bridge_s:
        b = along(segs, lambda: rect(-RIB_W / 2, RIB_W / 2, H_T, BRIDGE_TOP), s - BRIDGE_L / 2, s + BRIDGE_L / 2)
        bridges = b if bridges is None else bridges + b
    # shelf: like the palm frame's under the block's notch; here widened and lengthened into a plate over the
    # fist slot, whose ceiling is at the block's palm face (the hand's palm level)
    sw = FIST_SLOT_W / 2 + SHELF_SIDE
    shelf = box(x_blk - sw, x_blk + sw, min(y_rear - SHELF_BACK, y_front - FIST_SLOT_L - 4.0), y_front, -0.5, SHELF_TOP)
    deck = deck + comb + bulk + rib + bridges + shelf
    z_palm = pin.Z + K.Z_LO
    R["z_palm"] = z_palm
    deck -= box(x_blk - FIST_SLOT_W / 2, x_blk + FIST_SLOT_W / 2, y_front - FIST_SLOT_L, y_front + 1,
                -DECK_T - 1, z_palm)
    # groove: U outside the bridges, teardrop under them; both run 1 mm past each end
    cuts, last = [], -1.0
    for s in bridge_s:
        cuts.append((last, s - BRIDGE_L / 2))
        last = s + BRIDGE_L / 2
    cuts.append((last, s_tot + 1.0))
    for a, b in cuts:
        deck -= along(segs, u_profile, max(a, 0.0), b)
    for s in bridge_s:
        deck -= along(segs, td_profile, s - BRIDGE_L / 2 - 0.2, s + BRIDGE_L / 2 + 0.2)
    # comb liner bore (teardrop, roof up) with chamfered mouths
    deck -= C.td_rod(LINER_D / 2, (0, Y_COMB - COMB_T - 1, H_T), (0, Y_COMB + 1, H_T))
    for yf, sgn in ((Y_COMB - COMB_T, +1), (Y_COMB, -1)):
        deck -= Pos(0, yf, H_T) * Rot(-90 * sgn, 0, 0) * Cone(LINER_D / 2 + MOUTH_C, LINER_D / 2, MOUTH_C,
                                                              align=(Align.CENTER, Align.CENTER, Align.MIN))
    # bulkhead tendon hole (teardrop) with a chamfer on the bay side
    deck -= C.td_rod(HOLE_D / 2, (0, -1, H_T), (0, BULK_T + 1, H_T))
    deck -= Pos(0, 0, H_T) * Rot(-90, 0, 0) * Cone(HOLE_D / 2 + HOLE_C, HOLE_D / 2, HOLE_C,
                                                    align=(Align.CENTER, Align.CENTER, Align.MIN))
    # drive pilots
    for h in holes:
        deck -= Pos(h.X, h.Y, -DECK_T - 1) * Cylinder(P.SCREW_PILOT["M3"] / 2, DECK_T + 2,
                                                        align=(Align.CENTER, Align.CENTER, Align.MIN))
    # block screws: M3 countersunk from below, up through the shelf (3.5 thick over the fist slot, as the palm
    # frame's shelf) into the block's inserts; the 90 deg seat is also a 45 deg roof when printing
    plastic = SHELF_TOP - z_palm
    R["block_screw_engage"] = BLOCK_SCREW_L - plastic
    rc = CSK_D / 2 + 0.1
    for bx, by in K.BLOCK_INSERTS:
        x, y = pin.X + bx, pin.Y + by
        assert abs(x - x_blk) + rc < FIST_SLOT_W / 2 and y > y_front - FIST_SLOT_L, "screw seat must be in the slot ceiling"
        deck -= Pos(x, y, z_palm - 1) * Cylinder(P.SCREW_CLEAR["M3"] / 2, plastic + 2,
                                                  align=(Align.CENTER, Align.CENTER, Align.MIN))
        deck -= Pos(x, y, z_palm - 0.01) * Cone(rc, P.SCREW_CLEAR["M3"] / 2, rc - P.SCREW_CLEAR["M3"] / 2 + 0.01,
                                                align=(Align.CENTER, Align.CENTER, Align.MIN))
    # rails: L sections under the deck sides; M3 countersunk from the deck top into pilots in the web
    ry0, ry1 = y0, y_front - RAIL_SETBACK
    rail_screw_y = (ry0 + 8.0, (ry0 + ry1) / 2, ry1 - 8.0)
    rails = []
    for side in (-1, +1):
        xe = x0 if side < 0 else x1                              # outer face of the web = deck edge
        xw = xe - side * RAIL_WEB                                # inner face of the web
        zb = -DECK_T - RAIL_H
        web = box(min(xe, xw), max(xe, xw), ry0, ry1, zb, -DECK_T)
        foot = box(min(xe, xe + side * RAIL_FOOT_W), max(xe, xe + side * RAIL_FOOT_W), ry0, ry1, zb, zb + RAIL_FOOT_T)
        g = RAIL_GUSSET
        tri = Plane.XZ * make_face(Wire([Line((xe, zb + RAIL_FOOT_T), (xe + side * g, zb + RAIL_FOOT_T)),
                                         Line((xe + side * g, zb + RAIL_FOOT_T), (xe, zb + RAIL_FOOT_T + g)),
                                         Line((xe, zb + RAIL_FOOT_T + g), (xe, zb + RAIL_FOOT_T))]))
        gus = Pos(0, ry1, 0) * extrude(tri, amount=ry1 - ry0)
        rail = web + foot + gus
        xc = (xe + xw) / 2
        for y in rail_screw_y:
            rail -= Pos(xc, y, -DECK_T - 12.0) * Cylinder(P.SCREW_PILOT["M3"] / 2, 12.1,
                                                           align=(Align.CENTER, Align.CENTER, Align.MIN))
            deck -= Pos(xc, y, -DECK_T - 1) * Cylinder(P.SCREW_CLEAR["M3"] / 2, DECK_T + 2,
                                                        align=(Align.CENTER, Align.CENTER, Align.MIN))
            deck -= Pos(xc, y, 0) * Cone(P.SCREW_CLEAR["M3"] / 2, CSK_D / 2 + 0.1, CSK_D / 2 + 0.1 - P.SCREW_CLEAR["M3"] / 2,
                                         align=(Align.CENTER, Align.CENTER, Align.MAX))
        # bed-side edges of the foot chamfered
        rail = chamfer(rail.edges().filter_by(Axis.Y).group_by(Axis.Z)[0], 0.6)
        rails.append(rail)
    R["rail_screw_xy"] = [(x, y) for x in ((x0 + RAIL_WEB / 2), (x1 - RAIL_WEB / 2)) for y in rail_screw_y]
    R["rails"] = rails
    R["rail_y"] = (ry0, ry1)
    R["deck_plain"] = deck                                     # clash checks use this (no engraving)
    R["deck"] = engrave(deck)
    R["y_front"], R["y_rear"] = y_front, y_rear
    return R


def engrave(deck):
    """mm scale beside the coupler run (+X side), zero at the bulkhead's rear face, reading toward the comb;
    marks for open / closed / comb limit on the -X side."""
    cuts = []
    for k in range(0, int(round(RUN)) + 1):
        L = 5.0 if k % 10 == 0 else (3.5 if k % 5 == 0 else 2.0)
        ya, yb = -k - TICK_W / 2, -k + TICK_W / 2
        if k == 0:
            ya, yb = -TICK_W, 0.0
        if k == RUN:
            ya, yb = Y_COMB, Y_COMB + TICK_W
        cuts.append(box(SCALE_X0, SCALE_X0 + L, ya, yb, -ENGRAVE, 0.1))
    for k in range(0, int(round(RUN)) + 1, 10):
        t = extrude(Text(str(k), font_size=FONT, align=(Align.MIN, Align.CENTER)), amount=ENGRAVE + 0.1)
        cuts.append(Pos(SCALE_X0 + 7.5, -k, -ENGRAVE) * t)
    o = 0.5
    marks = (("O", o), ("C", o + P.TENDON_TRAVEL), ("L", RUN - P.COUPLER_STACK))
    for label, y in marks:                                  # -X side of the run
        x_lab = -BULK_W / 2 - 1.0                           # labels stay clear of the bulkhead post
        cuts.append(box(x_lab + 0.5, -3.5, -y - TICK_W / 2, -y + TICK_W / 2, -ENGRAVE, 0.1))
        t = extrude(Text(label, font_size=FONT, align=(Align.MAX, Align.CENTER)), amount=ENGRAVE + 0.1)
        cuts.append(Pos(x_lab, -y, -ENGRAVE) * t)
    for c in cuts:
        deck -= c
    return deck


CPL_SIDE = -1                                  # the pull tab on the rig's -X side (over the O / C / L marks), so the mm
                                               # scale on +X stays readable from above; a spring scale hooked in the ring
                                               # pulls along -X (bench test K2)


def place_coupler(reading, pulled=False):
    """Coupler (body, pin, pull tab) and loops with the stack's hand-side end (the finger crimp's front) `reading` mm
    behind the bulkhead's rear face; slot up, tab on CPL_SIDE; pulled = pin and tab pulled out by the release stroke."""
    y_pin = -reading - C.CRIMP["L"] - C.L / 2
    loc = Pos(0, y_pin, H_T)
    pin, tab = C.make_pin_tab(CPL_SIDE, pulled)
    return [loc * C.make_coupler(CPL_SIDE), loc * pin, loc * tab, loc * C.loop(+1, -C.LOOP_X),
            loc * C.loop(-1, +C.LOOP_X, knot=True)]


def sheath_tube(segs):
    w = path_wire(segs, extra=P.BLOCK_SOCKET_DEPTH)
    e0 = w.edges()[0]
    pl = Plane(origin=e0.position_at(0), z_dir=e0.tangent_at(0))
    outer = sweep(pl * Circle(P.PTFE_LARGE_OD / 2), path=w)
    inner = sweep(pl * Circle(P.PTFE_LARGE_ID / 2), path=w)
    return outer - inner, w


def finger_at(pin, a, b):
    pr, di = F.pose(F.make_proximal(), F.make_distal(), a, b)
    return Pos(pin) * pr, Pos(pin) * di


def pad_height(pin, a, b):
    (py, pz), n = F.pad_point()
    y = F.Y_PIP + py * math.cos(math.radians(b)) + pz * math.sin(math.radians(b))
    z = F.Z_PIP - py * math.sin(math.radians(b)) + pz * math.cos(math.radians(b))
    ar = math.radians(a)
    yy, zz = y * math.cos(ar) + z * math.sin(ar), -y * math.sin(ar) + z * math.cos(ar)
    return pin.Y + yy, pin.Z + zz


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    say(f"Stage 1 rig v0 - using {SOURCE}")
    R = build()
    deck, deck_plain, rails, pin = R["deck"], R["deck_plain"], R["rails"], R["pin"]
    x0, x1, y0, y1 = R["deck_xy"]
    bench = RAIL_H + DECK_T
    say(f"tendon height H_T = {H_T:.2f} above the deck; deck {x1 - x0:.1f} (X) x {y1 - y0:.1f} (Y) x {DECK_T} mm, "
        f"x {x0:.1f}..{x1:.1f}, y {y0:.1f}..{y1:.1f}")
    for name, shp in [("deck", deck)] + [(f"rail_{n}", r) for n, r in zip(("left", "right"), rails)]:
        bb = shp.bounding_box()
        say(f"  {name}: valid {shp.is_valid}, solids {len(shp.solids())}, volume {shp.volume / 1000:.1f} cm3, "
            f"bbox {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}; fits 256 x 256: "
            f"{max(bb.size.X, bb.size.Y) <= 256 and bb.size.Z <= 256}")
    say(f"MCP pin at ({pin.X:.2f}, {pin.Y:.2f}, {pin.Z:.2f}) -> {pin.Z + bench:.1f} above the bench "
        f"(rails {RAIL_H} + deck {DECK_T})")
    # line and height of the tendon features
    segs = R["segs"]
    w = path_wire(segs)
    p_s = w.edges()[0].position_at(0)
    say("tendon line (x, z) at: comb liner (0.00, %.2f); bulkhead hole (0.00, %.2f); sheath start (%.2f, %.2f); "
        "block tendon line z %.2f" % (H_T, H_T, p_s.X, p_s.Z, pin.Z + K.Z_T))
    say(f"run comb face y {Y_COMB:.2f} -> bulkhead rear face y 0.00 = {0 - Y_COMB:.2f} mm "
        f"(-WRIST_BAY_END - WRIST_BULKHEAD_T = {RUN})")
    radii, total, length = path_check(w)
    say(f"sheath groove from the CAD path: radii {', '.join(f'{r:.2f}' for r in radii)}; total bend "
        f"{total:.2f} deg (tendon_routes index {BEND_TOTAL:.2f}); arcs {ARC:.2f} each; straight {STRAIGHT:.2f}; "
        f"path length {length:.2f}; offset {R['segs'][-1]['p'].X:.2f} mm sideways")
    cut_len = length + P.BLOCK_SOCKET_DEPTH
    say(f"sheath cut length = lead {LEAD} + arcs {2 * SHEATH_R * math.radians(ARC):.2f} + straight {STRAIGHT:.2f} "
        f"+ lead {LEAD} + socket {P.BLOCK_SOCKET_DEPTH} = {cut_len:.1f} mm")
    say(f"bridges at path s = {', '.join(f'{s:.2f}' for s in R['bridge_s'])} (each {BRIDGE_L} long); "
        f"rib {RIB_W} wide, top {RIB_TOP:.2f}; groove floor {H_T - GROOVE_W / 2:.2f}; bridge top {BRIDGE_TOP:.2f}")
    say(f"scale marks (stack front from the bulkhead): open 0.5, closed {0.5 + P.TENDON_TRAVEL:.1f}, comb limit "
        f"{RUN - P.COUPLER_STACK:.1f} (stack {P.COUPLER_STACK:.1f} = crimp + body + drive knot); spare at closed "
        f"{RUN - P.COUPLER_STACK - 0.5 - P.TENDON_TRAVEL:.1f}")
    say(f"shelf top {SHELF_TOP:.2f}; fist slot {FIST_SLOT_W:.1f} wide x {FIST_SLOT_L:.1f} deep, ceiling at the palm level "
        f"z {R['z_palm']:.2f}; block screws M3 x {BLOCK_SCREW_L:.0f} countersunk up through the 3.5 mm shelf, "
        f"{R['block_screw_engage']:.1f} mm into the insert")
    say("drive pilot holes (rig x, y): " + ", ".join(f"({h.X:.1f}, {h.Y:.1f})" for h in R["drive_holes"]))
    # drive line check: the drive's tendon passes through the comb bend point
    loc, d_in = drive_placement()
    e_world = xform(loc, Vector(D.WIND_X, DRIVE_SOCK_END, H_T))
    bend = Vector(0, Y_COMB - COMB_T / 2, H_T)
    v = bend - e_world
    say(f"drive tendon exit ({e_world.X:.2f}, {e_world.Y:.2f}, {e_world.Z:.2f}); angle to the rig axis "
        f"{math.degrees(math.atan2(-v.X, v.Y)):.2f} deg; miss of the comb bend point "
        f"{(v - d_in * v.dot(d_in)).length:.4f}")
    # clashes of fixed parts
    dp = R["drive"]
    say("overlaps (mm3): drive/deck %.3f, spool/deck %.3f, motor/deck %.3f" % (
        overlap(dp["block"], deck_plain), overlap(dp["spool"], deck_plain), overlap(dp["motor"], deck_plain)))
    blk = Pos(pin) * K.make_block()
    say(f"  block/deck {overlap(blk, deck_plain):.3f}; block bottom on shelf: notch z {pin.Z + K.Z_NOTCH:.2f} vs shelf {SHELF_TOP:.2f}")
    for r in rails:
        say(f"  rail/deck {overlap(r, deck_plain):.3f}")
    sheath, _ = sheath_tube(segs)
    say(f"  sheath/deck {overlap(sheath, deck_plain):.3f}, sheath/block {overlap(sheath, blk):.3f} "
        f"(sheath enters the socket to its floor)")
    # coupler sweep: the real body + pin + pull tab + both loops, open to closed, at rest and with the tab pulled
    co, cc = place_coupler(0.5), place_coupler(0.5 + P.TENDON_TRAVEL)
    states = {"open": co, "closed": cc, "open, tab pulled": place_coupler(0.5, True),
              "closed, tab pulled": place_coupler(0.5 + P.TENDON_TRAVEL, True)}
    allc = Compound([s for v in states.values() for s in v[:3]])                       # body, pin, tab (no loop tails)
    ebb = allc.bounding_box()
    env = box(ebb.min.X, ebb.max.X, ebb.min.Y, ebb.max.Y, ebb.min.Z, ebb.max.Z)
    say(f"coupler v2 (pull tab on {'-X' if CPL_SIDE < 0 else '+X'}): box round body + pin + tab over open..closed and "
        f"pulled: x {ebb.min.X:.2f} .. {ebb.max.X:.2f}, y {ebb.min.Y:.2f} .. {ebb.max.Y:.2f}, z {ebb.min.Z:.2f} .. "
        f"{ebb.max.Z:.2f} above the deck top; overlap with the deck and posts {overlap(env, deck_plain):.3f}; gap "
        f"{env.distance_to(deck_plain):.2f}")
    for nm, parts in states.items():
        body, pin_, tab = parts[0], parts[1], parts[2]
        cb = Compound([body, pin_, tab])
        say(f"  {nm:18s}: body+pin+tab to the deck {cb.distance_to(deck_plain):.2f} (tab {tab.distance_to(deck_plain):.2f}, "
            f"tab {tab.bounding_box().min.Z:.2f} above the deck top); tab front edge to the bulkhead's rear face "
            f"{-tab.bounding_box().max.Y:.2f}; stack back to the comb face {min(p.bounding_box().min.Y for p in parts[:3]) - Y_COMB:.2f}"
            f" (body, pin, tab)")
    say(f"  crimp front to the bulkhead at open 0.50 (by design); stack (drive knot) to the comb face at closed "
        f"{-0.5 - P.TENDON_TRAVEL - P.COUPLER_STACK - Y_COMB:.2f}")
    # finger motion against the rig
    first, worst = None, []
    rig_fixed = [("deck", deck_plain)] + [(f"rail{i}", r) for i, r in enumerate(rails)]
    prox0, dist0 = F.make_proximal(), F.make_distal()
    grid = {}
    for a in range(0, 100, 10):
        for b in range(0, 100, 10):
            pr, di = F.pose(prox0, dist0, a, b)
            pr, di = Pos(pin) * pr, Pos(pin) * di
            hits = []
            for n, s in rig_fixed:
                v = overlap(pr, s) + overlap(di, s)
                if v > 0:
                    hits.append(f"{n} {v:.1f}")
            vb = overlap(pr, blk) + overlap(di, blk)
            if vb > 0:
                hits.append(f"block {vb:.2f}")
            grid[(a, b)] = hits
            if hits and (first is None or a < first[0]):
                first = (a, b, hits)
    clear = sum(1 for h in grid.values() if not h)
    lows = []
    for a in range(0, 100, 10):
        for b in range(0, 100, 10):
            pr, di = F.pose(prox0, dist0, a, b)
            lows.append(((Pos(pin) * di).bounding_box().min.Z + RAIL_H + DECK_T, a, b))
    lo = min(lows)
    say(f"finger's lowest point over 0-90 / 0-90: {lo[0]:.1f} mm above the bench at MCP {lo[1]} / PIP {lo[2]}")
    say(f"finger 0-90 / 0-90 (10 deg grid) vs deck, shelf, rib, rails, block: {clear}/100 poses clear")
    for a in range(0, 100, 10):
        hb = [b for b in range(0, 100, 10) if grid[(a, b)]]
        if hb:
            say(f"  MCP {a}: contact at PIP {hb} ({'; '.join(grid[(a, hb[0])])} at PIP {hb[0]})")
    # fine search of the first contact
    if first:
        for a in [x * 0.5 for x in range(int(2 * (first[0] - 10)), int(2 * first[0]) + 1)]:
            b_hit = None
            for b in range(0, 91, 5):
                pr, di = F.pose(prox0, dist0, a, b)
                if any(overlap(Pos(pin) * di, s) + overlap(Pos(pin) * pr, s) > 0 for _, s in rig_fixed):
                    b_hit = b
                    break
            if b_hit is not None:
                say(f"  first contact with the rig: MCP {a:.1f} deg with PIP {b_hit} deg (5 deg PIP steps)")
                break
    fist = []
    for b in (80, 85, 87, 90):
        pr, di = F.pose(prox0, dist0, 90, b)
        fist.append(f"90/{b} {sum(overlap(Pos(pin) * x, s) for x in (pr, di) for _, s in rig_fixed):.1f}")
    say("  fist vs the rig (mm3): " + ", ".join(fist) + "  (the hand's palm stops it at ≈ 90/87: palm_layout_v0)")
    say("pad centre above the bench (rails on the bench) and ahead of the deck front:")
    for a, b in ((0, 0), (45, 20), (80, 11), (90, 14), (40, 0), (60, 10)):
        y, z = pad_height(pin, a, b)
        pr, di = F.pose(prox0, dist0, a, b)
        lo = (Pos(pin) * di).bounding_box().min.Z
        face = P.FINGER_DIP_FIXED + a + b
        say(f"  MCP {a:>2} / PIP {b:>2}: pad {z + bench:5.1f} mm up, {y - y1:5.1f} ahead of the deck front "
            f"({y - R['rail_y'][1]:5.1f} ahead of the rails' front ends); pad faces {face:.0f} deg from straight down; "
            f"lowest point of the finger {lo + bench:5.1f}")
    # exports
    say("exports:")
    deck_print = Pos(0, 0, DECK_T) * deck
    export_step(deck, os.path.join(out, "deck.step"))
    export_stl(deck_print, os.path.join(out, "deck_print.stl"))
    for n, r in zip(("left", "right"), rails):
        export_step(r, os.path.join(out, f"rail_{n}.step"))
        bb = r.bounding_box()
        export_stl(Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * r, os.path.join(out, f"rail_{n}_print.stl"))
    export_step(Compound([dp["block"], dp["spool"], dp["stub"]]), os.path.join(out, "asm_drive.step"))
    export_step(dp["motor"], os.path.join(out, "asm_motor_dummy.step"))
    export_step(Compound(co), os.path.join(out, "asm_coupler_open.step"))
    export_step(Compound(cc), os.path.join(out, "asm_coupler_closed.step"))
    export_step(sheath, os.path.join(out, "asm_sheath.step"))
    export_step(blk, os.path.join(out, "asm_block.step"))
    fingers = {}
    for a in (0, 45, 90):
        pr, di = F.pose(prox0, dist0, a, a)
        fingers[a] = Compound([Pos(pin) * pr, Pos(pin) * di])
        export_step(fingers[a], os.path.join(out, f"asm_finger_{a}deg.step"))
    export_step(Compound([deck] + rails + [dp["block"], dp["spool"], dp["stub"], dp["motor"]] + co + cc
                         + [sheath, blk] + list(fingers.values())), os.path.join(out, "assembly.step"))
    say(f"  written to {out}")
    with open(os.path.join(out, "rig_report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
