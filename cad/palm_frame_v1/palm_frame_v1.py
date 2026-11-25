"""Palm frame v1: the real, printable palm frame (Phase 3).

PROVISIONAL, first version (job A of notes/briefs/2026-11-25_palm-frame.md): the layout frame of
cad/palm_layout_v0 (outer shape, shelves, sheath tunnels, wire gallery, wrist face, thumb clearance cuts,
thenar-corner notch: reused through `import palm_layout_v0 as PL`) with
  * the real thenar module's seat (cad/thumb_v1: R 11.5 boss, flat trim, two mount ears) + 0.2, with the
    layout's 45 deg roof toward +Y over the boss;
  * a pocket under each ear, swept out along the removal direction so the module lifts out sideways;
  * the module's mount: 2 x M3 heat-set inserts (horizontal in the standing print: flat-capped teardrop holes);
  * the mount checks: the module's removal path, tool lines of sight, walls round the inserts, rule 30 near the
    seat, the module's walls (thumb_v1), the mount stresses.
Job B1 added: the A3144 lead channel into the gallery ("hall" branch), teardrop balls at the gallery's corners (no
ceilings at the joints), the free tendon's mouth countersink, the thumb pad's service-loop room round the hub
(HUB_SERVICE_LOOP), a clean trim of the index shelf's corner, and the index knuckle block variant
(export/knuckle_block_index.*), with their local checks (`--b1` runs only those).
Not yet (job B2): the full finger / thumb / grip checks with the real parts, hand_parts.json, the assemblies.
Open decisions (README): the index block's thumb-side screw sits in the thumb's clearance cut; the index tunnel's
wall to the hub clearance; the thumb sheath's 42 deg stop face.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/palm_frame_v1/palm_frame_v1.py [--quick | --b1]
Importing this module builds nothing; the checks run only as a script and write export/frame_report.txt.
Frame: hand frame of params (D-024): +X little finger, +Y fingertips, +Z back of the hand; thumb -X.
"""

import math
import os
import sys
import time

from build123d import (Align, Box, Circle, Compound, Rectangle, Face, GeomType, Location, Plane, Pos, Rot, Solid, Vector,
                       export_step, export_stl, extrude)

_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, "..", ".."))
for _sub in ("params", os.path.join("cad", "thumb_v1"), os.path.join("cad", "palm_layout_v0"),
             os.path.join("cad", "knuckle_block_v1"), os.path.join("research", "calcs")):
    _p = os.path.join(_repo, _sub)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import odin_params as P  # noqa: E402
import thumb_v1 as TV  # noqa: E402   (imports palm_layout_v0, finger_v2, thumb_rig_v0, tendon_routes)
import palm_layout_v0 as PL  # noqa: E402
import knuckle_block_v1 as KB  # noqa: E402

TR, TRT, F = TV.TR, TV.TRT, TV.F
DIGITS = PL.DIGITS
OUT = []


def say(s=""):
    print(s)
    OUT.append(s)


V, lp, ld, overlap = TV.V, TV.lp, TV.ld, TV.overlap
U, P0, AX, NS = TV.U, TV.P0, TV.AX, TV.NS
Y_UP = Vector(0, 1, 0)                                   # the frame prints standing on its wrist face: +Y is up


# ================================================================== mount (params "palm frame, Phase 3")
INSERT_D, INSERT_L = P.INSERT_HOLE["M3"]
MOUNT_PADS = ("a",)                                      # ear a's floor stands ~2.5 proud of the tapered thumb face
INSERT_TAIL = 1.5                                        # the screw's tip runs on this far past the insert (Ø3.4)
SCREW_M, SCREW_L = P.THENAR_MOUNT_SCREW
HEAD_D, HEAD_H = 5.5, 3.0                                # M3 socket-head cap screw (ISO 4762)


def removal_dir():
    a = math.radians(P.THENAR_REMOVAL_PSI)
    return ld(AX, (math.cos(a), math.sin(a), 0.0))


def swept(shape, v, length, step=0.5):
    """The volume `shape` sweeps moving straight along v for `length` mm. Planar faces are extruded along the move
    (exact); a curved face could fold over itself when extruded, so for those the shape is also copied every `step`
    mm (the scallops between copies are < 0.01 mm deep for the ears' R 3.95 lugs)."""
    vn = Vector(v).normalized()
    out = shape + Pos(vn * length) * shape
    curved = False
    for f in shape.faces():
        if f.geom_type != GeomType.PLANE:
            curved = True
            continue
        x = extrude(f, amount=length, dir=vn)
        if abs(x.volume) < 1e-3:                         # face parallel to the move
            continue
        if x.volume < 0:                                 # inside-out prism (face normal against the move)
            x = extrude(Face(f.wrapped.Reversed()), amount=length, dir=vn)
        out += x
    if curved:
        n = int(math.ceil(length / step))
        for i in range(1, n):
            out += Pos(vn * (length * i / n)) * shape
    return out


def swept_boss(tr, g, length):
    """The module's boss (grown by g, flat trim kept) swept along the removal direction: the boss at both ends and
    the box between its two tangent planes (exact)."""
    R = removal_dir()
    t0, t1 = P.THUMB_BOSS_BACK_T - g, P.THUMB_BOSS_FACE_T
    r = P.THUMB_BOSS_R + g
    cyl = PL.ax_cyl(r, t0, t1)
    band = Plane(origin=P0 + U * ((t0 + t1) / 2), x_dir=R, z_dir=U) * Pos(length / 2, 0, 0) * Box(length, 2 * r, t1 - t0)
    return (cyl + Pos(R * length) * cyl + band) - PL.module_trim(g)


def ear_pocket(k):
    """The frame's pocket round ear k: the ear grown 0.2 (its floor kept the ear's gap below it), swept 30 mm out
    along the removal direction (nothing of the frame in the module's way out) and 12 mm up in the print (+Y): the
    pocket's walls above the ear would otherwise face down at 33.5 deg (rule 29); swept up they are vertical."""
    e = TV.ear(k, 0.2, floor_extra=TV.EAR["gap"] - 0.2)
    return swept(e, removal_dir(), 30.0) + swept(e, Y_UP, 12.0)


PAD_R = 4.1                                             # pad round an insert that stands proud of the frame


def insert_pad(k, depth=8.0, drop=8.0):
    """A pad of frame material under ear k, round its insert, up to the frame floor (where the floor stands proud of
    the frame's surface). Its underside is the pad cylinder swept 45 deg down and into the frame (exact: both end
    cylinders, the slab through the axis that holds the sweep's silhouette, and the top disc's oblique prism), so it prints without support; the
    swept-in end is buried in the frame."""
    p, d, _ = TV.mount_frame(k)
    cyl = F.rod(PAD_R, tuple(p - d * depth), tuple(p))
    inward = Vector(-d.X, 0.0, -d.Z).normalized()
    v = (inward - Y_UP).normalized()
    vp = (v - d * v.dot(d)).normalized()                  # v's part square to the pad's axis
    rect = Plane(origin=p - d * (depth / 2), x_dir=d, z_dir=vp) * Rectangle(depth, 2 * PAD_R)
    disc = Plane(origin=p, z_dir=d) * Circle(PAD_R)                     # the pad's top (floor) disc, swept too
    return cyl + Pos(v * drop) * cyl + extrude(rect, amount=drop, dir=v) + extrude(disc, amount=drop, dir=v)


def insert_hole(k):
    """M3 heat-set insert hole under ear k: from the frame floor along -screw, then the screw's tail. Horizontal in
    the standing print, so a flat-capped teardrop pointing +Y (rule 18a); the insert grips on its round part."""
    p, d, _ = TV.mount_frame(k)
    h = TV.rod_up(INSERT_D / 2, p + d * 0.3, p - d * INSERT_L, Y_UP)
    h += TV.rod_up(P.SCREW_CLEAR["M3"] / 2, p - d * (INSERT_L - 0.1), p - d * (INSERT_L + INSERT_TAIL), Y_UP)
    return h


SEAT_ROOF = False   # the layout's 45 deg teardrop roof over the boss seat (see seat_boss)


def seat_boss(tr):
    """The boss part of the seat: the boss + 0.2 (the index tunnel's wall kept) and the boss swept out along the
    removal direction (trims the cradle's lips to the module's way out).
    No 45 deg roof over it (the layout had one): the swing axis is 33.5 deg from the print's vertical, so the seat's
    cylinder faces down by at most 33.5 deg from vertical, i.e. its steepest overhang is 56.5 deg from horizontal
    (>= 45, rule 29 is met without a roof). The roof's empty space was where ear b's insert has to go."""
    s = PL.module_envelope(0.2, tr, seat=SEAT_ROOF) + swept_boss(tr, 0.2, 30.0)
    return s - PL.index_keepout(0.0)


def module_seat(tr):
    """The real module's seat: the boss part plus a pocket round each ear."""
    seat = seat_boss(tr)
    for k in TV.MOUNT_SCREWS:
        seat += ear_pocket(k)
    return seat


# ================================================================== wires and print fixes (job B1)
# Sensor-wire gallery: the layout's centreline polylines (PL.gallery_paths) plus a "hall" branch for the A3144's
# leads. The layout made each segment a teardrop extended past its ends; where two segments meet, their flat end
# faces stuck out as small ceilings. Here each segment stops at its corner and the corner is filled with a
# "teardrop ball": a sphere of radius r*sqrt(2) (it holds both segments' end faces, teardrop point included) with
# a 45 deg cone on top toward the print's +Y, so the void has no ceiling flatter than 45 deg.
HALL_WIRE_D = 2.5                     # A3144 lead channel (3 leads, ~1.1 mm bundle; = the module's groove width)
HALL_START = (10.0, P.THUMB_HALL_PSI, -24.5)      # (r, psi, t): on the floor of the module's lead groove, 0.5 mm
                                                  # in from its rear face; the channel starts inside the seat
HALL_PATH = ((1.2, -3.5, 4.0),        # first leg: offset from the start (away from the rear face, toward the back
                                      # of the hand; t -29.6, the next legs keep >= 1.6 from the seat)
             (-30.6, 26.0, 6.0),      # up the thumb side, between ear a's pocket and the thumb sheath
             (-28.0, 32.5, 9.0))      # over the free tendon and the index sheath, then into the gallery's thumb end
GALLERY_PORT_ENDS = ("index", "middle", "ring", "little")   # branches that end in a block's wire port (open end)


def hall_path():
    s = TV.ax_pt(*HALL_START)
    pts = [s, s + Vector(*HALL_PATH[0])] + [Vector(*p) for p in HALL_PATH[1:]]
    return pts + [Vector(*PL.gallery_paths()["thumb"][-1])]


def gallery_paths():
    g = {k: [Vector(*p) for p in v] for k, v in PL.gallery_paths().items()}
    g["hall"] = hall_path()
    return g


def td_ball(c, R):
    """Sphere radius R at c with a 45 deg cone toward +Y (apex R*sqrt(2) above c): a teardrop of revolution."""
    c = Vector(c)
    h = R / math.sqrt(2)
    return (Solid.make_sphere(R, angle1=-90, angle2=90, angle3=360, plane=Plane(origin=c, z_dir=Y_UP))
            + Solid.make_cone(h, 0.0, h, Plane(origin=c + Y_UP * h, z_dir=Y_UP)))


def channel(pts, r, grow=0.0, balls=None):
    """Teardrop channel along a polyline (segments end at the corners) with a teardrop ball at each listed vertex
    (default: every interior vertex). grow: the wall zone (segments r + grow, balls r*sqrt(2) + grow)."""
    out = None
    for p, q in zip(pts, pts[1:]):
        seg = PL.rod_td_up(r + grow, tuple(p), tuple(q))
        out = seg if out is None else out + seg
    idx = range(1, len(pts) - 1) if balls is None else balls
    for i in idx:
        out += td_ball(pts[i], r * math.sqrt(2) + 0.02 + grow)
    return out


def gallery_branch(nm, pts, grow=0.0):
    """One branch: balls at its corners and at a closed end (the trunk's hub end, the thumb's end where the Hall
    leads join); the port ends open into the blocks, the trunk starts inside the harness slot, and the other
    branches start in the trunk's hub ball."""
    balls = list(range(1, len(pts) - 1)) + ([] if nm in GALLERY_PORT_ENDS else [len(pts) - 1])
    r = HALL_WIRE_D / 2 if nm == "hall" else PL.GALLERY_D / 2
    return channel(pts, r, grow, balls=balls)


def gallery_cut(grow=0.0, names=None):
    out = None
    for nm, pts in gallery_paths().items():
        if names is not None and nm not in names:
            continue
        g = gallery_branch(nm, pts, grow)
        out = g if out is None else out + g
    return out


def free_tendon_mouth(tr):
    """0.5 mm x 45 deg countersink where the free tendon's frame hole opens into the seat's rear wall (the tendon bends
    over this edge when the module is lifted out for service). The hole meets the wall at ~45 deg, so the
    countersink's axis is the wall's normal (U), not the hole's: a cone about the hole's axis would run along the wall
    on one side. Its opening is 0.5 wider than the hole's elliptical mouth (semi-axis r / cos)."""
    v, tip = V(tr["socket_dir"]), V(tr["tip"])
    t_tip = (tip - P0).dot(U)
    s_m = (P.THUMB_BOSS_BACK_T - 0.2 - t_tip) / v.dot(U)          # along v from the stop face to the rear wall
    m = tip + v * s_m
    rc = PL.F.CH / 2 / v.dot(U) + 0.5                            # radius on the wall
    past = 1.0
    return Solid.make_cone(0.0, rc + past, rc + past, Plane(origin=m - U * rc, z_dir=U)), s_m


LOOP_PSI = (-45.0, 195.0)             # the hub's open side (no frame within R 12.5 there over the hub's length)


def service_loop():
    """HUB_SERVICE_LOOP: room for a loop of the thumb pad's wires round the hub's outside, from the hub clearance
    (R HUB_R + 0.6) out by HUB_SERVICE_LOOP, over the hub's length, on its open side. The frame's side of the hub
    (psi -130..-60) is where the index tunnel passes; it can't take the extra radius (see the report)."""
    g = TR.ENVELOPE_GROW
    r0 = PL.HUB_R + g
    return TV.ann_sector(r0 - 0.01, r0 + P.HUB_SERVICE_LOOP, LOOP_PSI[0], LOOP_PSI[1],
                         P.THUMB_BOSS_FACE_T + 0.3 - g, P.THUMB_HUB_END_T + g)


def shelf_trim(cut):
    """The thumb's clearance cut crosses the index shelf's rear thumb-side corner in small steps (the swept
    sectors), which leaves slivers and short ceilings. Trim that corner by one flat face instead: a plane through
    hand Z along the cut's chord on the shelf, moved to just beyond the deepest step. Its face points to the thumb
    side and the wrist, ~40 deg below horizontal in the standing print (a 50 deg wall: no support)."""
    pin = TRT.mcp_pin("index")
    z0, z1 = -P.PALM_THICKNESS / 2 - 1.0, -P.PALM_THICKNESS / 2 + PL.SHELF_T + 0.01
    x0, x1 = pin[0] - PL.BW / 2 - 1.0, pin[0] + PL.BW / 2
    y0, y1 = pin[1] - PL.BB, pin[1] + PL.Y_NOTCH + 1.0                  # from the block's rear face (the frame's front)
    shelf = PL.shelves() & PL.box(x0, x1, y0, y1, z0, z1)
    hit = cut & shelf
    bb = hit.bounding_box()
    a = Vector(bb.max.X, bb.min.Y, 0)                                    # the cut's chord across the shelf corner
    b = Vector(bb.min.X, bb.max.Y, 0)
    d = (b - a).normalized()
    n = Vector(d.Y, -d.X, 0)                                             # toward the rear thumb corner (the cut)
    if n.dot(Vector(-1, -1, 0)) < 0:
        n = n * -1.0
    pts = []
    for e in hit.edges():
        for k in range(21):
            pts.append(e.position_at(k / 20))
    c = min(p.dot(n) for p in pts) - 0.05
    pl = Plane(origin=n * c + Vector(0, 0, (z0 + z1) / 2), x_dir=d, z_dir=n)
    return pl * Box(200, 60, 60, align=(Align.CENTER, Align.CENTER, Align.MIN)) & PL.box(x0 - 5, x1, y0, y1 + 5, z0, z1)


# ================================================================== frame
def build_frame(tr, log=say):
    """The frame (PL.build's frame part, re-implemented: the layout's 2 x Z screws through the module are gone,
    and the seat is the real module's, with the ear pockets and the mount inserts)."""
    routes = {d: TRT.finger_route(d) for d in DIGITS}
    frame = PL.frame_outer()
    for k in MOUNT_PADS:
        frame += insert_pad(k)
    outer = frame
    frame += PL.shelves()
    tunnels, sheaths = {}, {}
    for d, r in routes.items():
        w, _, _ = PL.route_wire(r, pre=1.0, post=0.5)
        tunnels[d] = PL.tube(w, P.SHEATH_TUNNEL_D / 2)
        ws, _, _ = PL.route_wire(r, pre=8.0, post=P.BLOCK_SOCKET_DEPTH)
        sheaths[d] = PL.tube(ws, P.PTFE_LARGE_OD / 2)
    wt, _, _ = PL.route_wire(tr, pre=1.0, post=0.0)
    tunnels["thumb"] = PL.tube(wt, P.SHEATH_TUNNEL_D / 2)
    sheaths["thumb"] = PL.tube(PL.route_wire(tr, pre=8.0, post=0.0)[0], P.PTFE_LARGE_OD / 2)
    for t in tunnels.values():
        frame -= t
    gal = gallery_paths()
    gal_cut = gallery_cut()
    frame -= gal_cut
    hx, hz, hw, hh = P.WRIST_HARNESS_SLOT
    frame -= PL.box(hx - hw / 2, hx + hw / 2, -1, 8.0, hz - hh / 2, hz + hh / 2)
    for x, z in P.WRIST_SCREWS:
        frame -= Pos(x, PL.WRIST_INSERT_L / 2 - 0.5, z) * Rot(90, 0, 0) * TV.Cylinder(PL.INSERT_D / 2, PL.WRIST_INSERT_L + 1)
    for x, z in P.WRIST_DOWELS:
        frame -= Pos(x, 3.0, z) * Rot(90, 0, 0) * TV.Cylinder(P.PIN_D / 2, 7.0)
    v, tip = V(tr["socket_dir"]), V(tr["tip"])        # thumb sheath stops at its tunnel's end in the frame;
    free = F.rod(PL.F.CH / 2, tuple(tip - v * 0.5), tuple(V(tr["q"]) + v * 1.0))   # free tendon on to idler 1
    frame -= free
    mouth, _ = free_tendon_mouth(tr)
    frame -= mouth
    seat = module_seat(tr)
    frame -= seat
    inserts = {k: insert_hole(k) for k in TV.MOUNT_SCREWS}
    for h in inserts.values():
        frame -= h
    cut = PL.thumb_clearance_cut()
    frame -= cut
    g = TR.ENVELOPE_GROW
    hub = PL.ax_teardrop(PL.HUB_R + g, P.THUMB_BOSS_FACE_T + 0.3 - g, PL.HUB_CUT_END_T)
    frame -= hub
    loop = service_loop()
    lx = frame & loop
    loop_vol = lx.volume
    loop_where = [(round(q.volume, 2), tuple(round(c, 1) for c in TV.to_ax(q.center()))) for q in lx.solids()]
    frame -= loop
    trim = shelf_trim(cut)
    trim_vol = (frame & trim).volume
    frame -= trim
    notch =[(46.0, -9.5), (64.0, -9.5), (64.0 - 16.5, -26.0), (46.0, -26.0)]      # thenar corner (as the layout)
    notch_cut = PL.F.yz_prism(PL.F.poly_edges(notch), PL.FRAME_HALF_W + 6 - 30.5, x0=(-PL.FRAME_HALF_W - 6 - 30.5) / 2)
    frame -= notch_cut
    log(f"frame built: volume {frame.volume / 1000:.2f} cm3, valid {frame.is_valid}, solids {len(frame.solids())}")
    return dict(frame=frame, outer=outer, routes=routes, tunnels=tunnels, sheaths=sheaths, gallery=gal, gal_cut=gal_cut,
                seat=seat, seat_boss=seat_boss(tr), inserts=inserts, cut=cut, hub=hub, notch=notch_cut, free=free,
                mouth=mouth, loop=loop, trim=trim, loop_vol=loop_vol, loop_where=loop_where, trim_vol=trim_vol)


def index_block(cut, loop=None):
    """knuckle_block_index: knuckle_block_v1's block minus the thumb's clearance cut (and the service-loop room),
    in the block's own frame (as knuckle_block_v1 exports it)."""
    inv = PL.block_loc("index").inverse()
    blk = KB.make_block() - inv * cut
    if loop is not None:
        blk -= inv * loop
    return blk


def blocks(cut, loop=None):
    """knuckle_block_v1 at each finger; the index one is the variant."""
    blk = KB.make_block()
    out = {d: PL.block_loc(d) * blk for d in DIGITS}
    out["index"] = PL.block_loc("index") * index_block(cut, loop)
    return out


# ================================================================== mount checks
def check_removal(T, B, blks, step=1.0, travel=25.0):
    """Module halves + carrier + spigot + pulley + thumb links (open, opposed stop) moved out along the removal
    direction: overlap with the frame and the index block at every step."""
    R = removal_dir()
    moving = {"module_a": T.half_a, "module_b": T.half_b}
    moving.update(T.at(0.0))
    fixed = {"frame": B["frame"], "block_index": blks["index"], "block_middle": blks["middle"]}
    worst = (0.0, "")
    n = int(round(travel / step))
    for i in range(1, n + 1):
        s = i * step
        for mn, m in moving.items():
            mm = Pos(R * s) * m
            for fn, f in fixed.items():
                v = overlap(mm, f)
                if v > worst[0]:
                    worst = (v, f"{s:.1f} mm: {mn} / {fn}")
    rh = R
    say(f"Removal path: module + carrier + thumb (open, opposed) moved {travel:.0f} mm along psi {P.THENAR_REMOVAL_PSI} "
        f"(hand {rh.X:+.2f}, {rh.Y:+.2f}, {rh.Z:+.2f}), {step} mm steps, vs the frame and the index / middle blocks: "
        f"worst {worst[0]:.3f} mm3 {worst[1]}")
    return worst


def tool_lines(T):
    """Lines of sight for every tool used with the hand assembled (rods, hand frame)."""
    out = {}
    for k in TV.MOUNT_SCREWS:
        p, d, _ = TV.mount_frame(k)
        top = p + d * (TV.EAR["gap"] + TV.EAR["t"])
        out[f"mount screw {k}: head (Ø{HEAD_D + 1:.1f})"] = F.rod((HEAD_D + 1.0) / 2, tuple(top + d * 0.05), tuple(top + d * HEAD_H))
        out[f"mount screw {k}: 2.5 hex key + hand (Ø4, 30 mm)"] = F.rod(2.0, tuple(top + d * HEAD_H), tuple(top + d * 33.0))
    p, d, L = TV.stop_screw_axis()                       # AX local: tangent point, direction toward the exit, length
    exit_ = lp(AX, p + d * L)
    dh = ld(AX, d)
    out["stop screw: 1.5 hex key (Ø2, 25 mm)"] = F.rod(1.0, tuple(exit_ + dh * 0.7), tuple(exit_ + dh * 25.0))
    out["stop nut: 5.5 nut driver (Ø9, 25 mm)"] = F.rod(4.5, tuple(exit_ + dh * 3.0), tuple(exit_ + dh * 25.0))
    a = math.radians(TV.LOCK_PIN_PSI)
    rv = ld(AX, (math.cos(a), math.sin(a), 0.0))
    c = lp(AX, (0.0, 0.0, TV.LOCK_PIN_T))
    out["lock pin: in/out from the thumb side (Ø3, 20 mm)"] = F.rod(1.5, tuple(c + rv * (TV.BOSS_R + 0.5)), tuple(c + rv * (TV.BOSS_R + 20.0)))
    return out


def check_tools(T, B, blks):
    say("Tool lines of sight (hand assembled; rods in mm3 of overlap; 0 = clear):")
    lines = tool_lines(T)
    fixed = {"frame": B["frame"], "module_a": T.half_a, "module_b": T.half_b}
    fixed.update({f"block_{d}": blks[d] for d in DIGITS})
    res = {}
    for nm, rod in lines.items():
        hits = []
        for fn, f in fixed.items():
            v = overlap(rod, f)
            if v > 0.005:
                hits.append(f"{fn} {v:.2f}")
        for stop, dphi in (("opposed", 0.0), ("lateral", TV.SWING)):
            for c in (0.0, 60.0):
                for kk, shp in T.at(dphi, c, 0.0).items():
                    v = overlap(rod, shp)
                    if v > 0.005:
                        hits.append(f"thumb {stop} MCP {c:.0f} {kk} {v:.2f}")
        res[nm] = hits
        say(f"  {nm:48s} {'clear' if not hits else 'HITS ' + '; '.join(sorted(set(hits)))}")
    return res


def check_insert_walls(B):
    """Each insert hole (from the frame floor down): wall to the frame's outside (the side walls only: above the
    floor plane is the ear's pocket, open by design), the tunnels, the gallery, the seat (boss + the other ear's
    pocket) and the clearance cuts."""
    say(f"Mount inserts (M3 x 5, hole Ø{INSERT_D} x {INSERT_L} + {INSERT_TAIL} tail), walls from the floor down "
        f"(need {P.MIN_WALL}):")
    big = PL.box(-120, 120, -20, 140, -80, 80)
    tun = None
    for t in B["tunnels"].values():
        tun = t if tun is None else tun + t
    res = {}
    for k in B["inserts"]:
        p, d, _ = TV.mount_frame(k)
        above = Plane(origin=p, z_dir=d) * Box(300, 300, 150, align=(Align.CENTER, Align.CENTER, Align.MIN))
        seat_other = B["seat_boss"]
        for kk in TV.MOUNT_SCREWS:
            if kk != k:
                seat_other = seat_other + ear_pocket(kk)
        voids = {"outside": (big - B["outer"]) - above, "tunnels": tun, "gallery": B["gal_cut"],
                 "thumb cuts": B["cut"] + B["hub"] + B["loop"], "notch": B["notch"], "free tendon": B["free"],
                 "seat (boss + other ear)": seat_other}
        body = F.rod(INSERT_D / 2, tuple(p - d * 0.01), tuple(p - d * (INSERT_L + INSERT_TAIL)))
        row = {nm: body.distance_to(vd) for nm, vd in voids.items()}
        res[k] = row
        say(f"  insert {k} at ({p.X:.1f}, {p.Y:.1f}, {p.Z:.1f}): " + ", ".join(f"{nm} {v:.2f}" for nm, v in row.items()))
    return res


def check_rule30(B, tr):
    """Each tunnel and the gallery, grown by MIN_WALL, against the seat (with ears), the inserts and the cuts."""
    say(f"Rule 30 near the seat: each channel grown by MIN_WALL {P.MIN_WALL} vs the seat with its ear pockets, the "
        "inserts and the thumb's clearance cuts (mm3):")
    cuts = {"seat": B["seat"], "inserts": B["inserts"]["a"] + B["inserts"]["b"], "thumb cuts": B["cut"] + B["hub"] + B["loop"]}
    for d, r in list(B["routes"].items()) + [("thumb", tr)]:
        w, _, _ = PL.route_wire(r, pre=0.0, post=0.0)
        gr = PL.tube(w, P.SHEATH_TUNNEL_D / 2 + P.MIN_WALL)
        if d == "thumb":                                  # its tunnel runs into the module's socket on purpose
            gr = gr - PL.module_envelope(0.2, tr, seat=True)
        row = []
        for nm, c in cuts.items():
            if d == "index" and nm == "seat":
                c = c - PL.index_keepout(0.0)
            row.append(f"{nm} {overlap(gr, c):.2f}")
        say(f"  sheath {d:7s} " + ", ".join(row))
    for nm, pts in B["gallery"].items():
        gr = gallery_branch(nm, pts, P.MIN_WALL)
        note = ""
        if nm == "hall":                                  # its first leg starts in the module's lead groove on purpose
            gr = gallery_branch(nm, pts[1:], P.MIN_WALL)
            note = " (from its first corner on; the first leg opens into the module's lead groove)"
        row = [f"{cn} {overlap(gr, c):.2f}" for cn, c in cuts.items()]
        say(f"  gallery {nm:7s} " + ", ".join(row) + note)


def b1_checks(B, tr, blks, out):
    """Job B1's local checks: the Hall lead channel, the free tendon's mouth, the service-loop room, the shelf trim,
    the sheath stop face, the index wall, and the index block variant."""
    say("Hall lead channel (Ø%.1f teardrop, from the module's groove at the rear face into the gallery's thumb end):"
        % HALL_WIRE_D)
    pts = B["gallery"]["hall"]
    say("  path " + " -> ".join(f"({p.X:.1f}, {p.Y:.1f}, {p.Z:.1f})" for p in pts)
        + f"; t of the corners {', '.join(f'{TV.to_ax(p).Z:.1f}' for p in pts)}")
    hall = gallery_branch("hall", pts[1:])                 # from its first corner on (the first leg opens into the seat)
    big = PL.box(-120, 120, -20, 140, -80, 80)
    others = None
    for nm, p in B["gallery"].items():
        if nm not in ("hall", "thumb"):
            g = gallery_branch(nm, p)
            others = g if others is None else others + g
    voids = dict(B["tunnels"])
    voids.update({"outside": big - B["outer"], "seat (+ ear pockets)": B["seat"], "free tendon": B["free"] + B["mouth"],
                  "inserts": B["inserts"]["a"] + B["inserts"]["b"], "thumb cuts": B["cut"] + B["hub"] + B["loop"],
                  "other gallery branches": others})
    say("  walls (mm): " + ", ".join(f"{nm} {hall.distance_to(v):.2f}" for nm, v in voids.items()))
    m, s_m = free_tendon_mouth(tr)
    say(f"Free tendon mouth: 0.5 x 45 deg countersink where the hole meets the seat's rear wall ({s_m:.1f} mm from the "
        f"stop face); walls: " + ", ".join(f"{nm} {m.distance_to(v):.2f}" for nm, v in
                                           (("Hall channel", gallery_branch("hall", pts)), ("index tunnel", B["tunnels"]["index"]),
                                            ("outside", big - B["outer"]))))
    w, _, _ = PL.route_wire(TRT.finger_route("index"), pre=0.0, post=0.0)
    iz = PL.tube(w, P.SHEATH_TUNNEL_D / 2 + P.MIN_WALL)
    say(f"Service loop room: frame removed {B['loop_vol']:.2f} mm3 (pieces: volume, AX (x, y, t) of centre: {B['loop_where']}); index block overlap {overlap(PL.block_loc('index') * KB.make_block(), B['loop']):.2f} mm3; "
        f"index tunnel wall zone vs a full-round loop room (R {PL.HUB_R + TR.ENVELOPE_GROW + P.HUB_SERVICE_LOOP:.1f}): "
        f"{overlap(iz, PL.ax_cyl(PL.HUB_R + TR.ENVELOPE_GROW + P.HUB_SERVICE_LOOP, P.THUMB_BOSS_FACE_T, P.THUMB_HUB_END_T)):.1f} mm3 "
        f"(why the frame's side of the hub can't take it)")
    say(f"Index shelf corner trim: {B['trim_vol']:.1f} mm3 removed (one flat face, vertical in the hand)")
    # sheath stop face: the sheath's end ring bears on the flat end of its tunnel
    v = V(tr["socket_dir"])
    ring = math.pi / 4 * (P.PTFE_LARGE_OD ** 2 - P.PTFE_LARGE_ID ** 2)
    face = math.pi / 4 * (P.SHEATH_TUNNEL_D ** 2 - PL.F.CH ** 2)
    ang = math.degrees(math.asin(abs(v.Y)))
    say(f"Thumb sheath stop face: square to the sheath (socket_dir), {90 - ang:.1f} deg from horizontal in the print; "
        f"face {face:.1f} mm2, sheath ring {ring:.2f} mm2 -> {P.TENDON_PULL_PEAK / ring:.2f} MPa at {P.TENDON_PULL_PEAK:.0f} N "
        f"(limit {P.SUSTAINED_STRESS_MAX}). Left flat: see the README")
    # index tunnel's wall to the hub clearance, by t
    rows = []
    for t in (-5.8, -5.45, -5.0, -4.5, -4.0, -3.5):
        d = min(math.hypot(*(lambda a: (a.X, a.Y))(TV.to_ax(w.position_at(i / 400)))) for i in range(401)
                if abs(TV.to_ax(w.position_at(i / 400)).Z - t) < 0.15)
        rows.append(f"t {t}: {d - P.SHEATH_TUNNEL_D / 2 - (PL.HUB_R + TR.ENVELOPE_GROW):.2f} "
                    f"(hub itself {d - P.SHEATH_TUNNEL_D / 2 - PL.HUB_R:.2f})")
    say("Index tunnel wall to the hub clearance (R %.1f), radial: " % (PL.HUB_R + TR.ENVELOPE_GROW) + "; ".join(rows))
    # index block variant
    vb = index_block(B["cut"], B["loop"])
    plain = KB.make_block()
    say(f"knuckle_block_index: valid {vb.is_valid}, solids {len(vb.solids())}, volume {vb.volume:.0f} mm3 "
        f"({plain.volume - vb.volume:.1f} mm3 less than knuckle_block_v1)")
    inv = PL.block_loc("index").inverse()
    cl = inv * (B["cut"] + B["loop"])
    tw = []
    for nm, tool in KB.block_tools().items():
        if nm in ("notch", "relief"):
            continue
        d = tool.distance_to(cl)
        tw.append((d, nm))
    tw.sort()
    say("  wall from each block feature to the cut (mm, smallest first): " + ", ".join(f"{nm} {d:.2f}" for d, nm in tw))
    pp = KB.print_pose(vb)
    export_step(vb, os.path.join(out, "knuckle_block_index.step"))
    export_stl(pp, os.path.join(out, "knuckle_block_index_print.stl"))


def mount_loads():
    """Screw tension, ear bending and insert pull-out at the brief's knock (20 N at the thumb tip, ~65 mm from the
    module face) and the tendon burst."""
    say("Mount loads (hand calcs, E):")
    Fk, lever = 20.0, 65.0
    M = Fk * lever                                       # N*mm
    pa, d, _ = TV.mount_frame("a")
    pb, _, _ = TV.mount_frame("b")
    ta, tb = P.THENAR_MOUNT_SCREWS["a"][1], P.THENAR_MOUNT_SCREWS["b"][1]
    # worst case: the knock pulls the thumb out along the removal direction and rocks the module about the cradle's
    # rear edge (t = rear face) or front edge (t = face); only the screw on the far side of that edge holds it
    t_back, t_face = P.THUMB_BOSS_BACK_T, P.THUMB_BOSS_FACE_T
    tip_t = t_face + lever
    for nm, pivot in (("rear edge", t_back), ("front edge", t_face)):
        arms = {k: abs(t - pivot) for k, t in (("a", ta), ("b", tb))}
        Mp = Fk * abs(tip_t - pivot)
        held = {k: a for k, a in arms.items() if (pivot == t_back and P.THENAR_MOUNT_SCREWS[k][1] > t_back)
                or (pivot == t_face and P.THENAR_MOUNT_SCREWS[k][1] < t_face)}
        Fs = Mp / sum(held.values())
        say(f"  knock {Fk:.0f} N at the tip, rocking about the cradle's {nm} (t {pivot}): {Mp / 1000:.2f} N*m; screws "
            f"{', '.join(f'{k} arm {a:.1f}' for k, a in held.items())} -> {Fs:.0f} N per screw (both share it)")
    # the brief's figure: 1.3 N*m about the module face, the two screws' arms measured across the module
    sep = (pa - pb).length
    say(f"  brief's 1.3 N*m with the screws {sep:.1f} mm apart (diagonal) as the couple: {M / sep:.0f} N per screw")
    Fw = 2 * M / sep * 1.0
    # screw: M3 stress area 5.03 mm2, 8.8 steel proof ~600 MPa -> ~3000 N
    say(f"  M3 screw (8.8, stress area 5.03 mm2): proof load ~3000 N -> margin > 10 at {Fw:.0f} N")
    # insert pull-out in PETG: literature (heat-set M3 in PLA/PETG) ~ 500-1000 N axial; take 400 N as the floor (E)
    say(f"  insert pull-out (M3 x 5 heat-set in PETG, horizontal teardrop hole): ~400-1000 N (E, lit.; coupon row G "
        f"tests it) -> margin {400 / Fw:.1f}-{1000 / Fw:.1f} at {Fw:.0f} N")
    # ear: lug under the head, bending as a short cantilever from its root on the boss (span ~ |s| - boss R)
    for k in TV.MOUNT_SCREWS:
        s = abs(P.THENAR_MOUNT_SCREWS[k][0])
        span = s - TV.BOSS_R + TV.EAR["r"] * 0.5
        w = 2 * TV.EAR["r"]
        tt = TV.EAR["t"]
        sig = 6 * Fw * span / (w * tt ** 2)
        say(f"  ear {k}: {Fw:.0f} N at {span:.1f} mm from its root, {w:.1f} x {tt:.1f} section -> {sig:.1f} MPa bending "
            f"(short peak; PETG ~45 MPa along layers, the ear's layers run along it in both halves' print poses)")
    # the head on the ear
    A_head = math.pi / 4 * (HEAD_D ** 2 - P.SCREW_CLEAR["M3"] ** 2)
    A_wash = math.pi / 4 * (7.0 ** 2 - P.SCREW_CLEAR["M3"] ** 2)
    pre = P.SUSTAINED_STRESS_MAX * A_wash
    say(f"  head on the ear: {Fw:.0f} N on {A_head:.0f} mm2 (bare head) -> {Fw / A_head:.1f} MPa peak. Sustained: an M3 washer "
        f"(Ø7) gives {A_wash:.0f} mm2, so a snug preload up to ~{pre:.0f} N stays at the {P.SUSTAINED_STRESS_MAX} MPa limit "
        f"(the ear's lug is Ø{2 * TV.EAR['r']:.1f}). Snug, not tight: PETG under a screw head relaxes; re-check after a week")
    # rear wall under the tendon: 40 N along the axis onto the rear face's ring (the frame's rear wall)
    Ar = math.pi * (TV.BOSS_R ** 2 - 4.0 ** 2) * 0.6           # ~60 % of the rear face bears (the rest faces gaps/holes)
    say(f"  rear wall: tendon burst {P.TENDON_PULL_PEAK:.0f} N pushes the module onto the frame's rear wall over "
        f"~{Ar:.0f} mm2 -> {P.TENDON_PULL_PEAK / Ar:.2f} MPa")


# ================================================================== main
def main():
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    quick = "--quick" in sys.argv
    say("palm_frame_v1 - the real palm frame (Phase 3), first version (job A: the thenar module's mount). "
        "Hand frame D-024; values from params/.")
    tr = TRT.thumb_route()
    B = build_frame(tr)
    T = TV.Thumb()
    blks = blocks(B["cut"], B["loop"])
    bb = B["frame"].bounding_box().size
    say(f"frame bbox {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} (X1E 256 cube, standing: height {bb.Y:.1f})")
    for k in TV.MOUNT_SCREWS:
        p, d, _ = TV.mount_frame(k)
        say(f"mount screw {k}: floor point ({p.X:.1f}, {p.Y:.1f}, {p.Z:.1f}), direction ({d.X:+.3f}, {d.Y:+.3f}, {d.Z:+.3f}) "
            f"(head side); {d.Y:+.2f} along +Y: the insert hole is horizontal in the print")
    say()
    export_step(B["frame"], os.path.join(out, "frame.step"))
    export_stl(PL.print_pose(B["frame"], Rot(90, 0, 0)), os.path.join(out, "frame_print.stl"))
    say(f"  (frame exported, {time.time() - t0:.0f} s)")
    say()
    b1_checks(B, tr, blks, out)
    say()
    if "--b1" in sys.argv:                               # job B1's local checks only (no mount / motion checks)
        check_insert_walls(B)
        say()
        check_rule30(B, tr)
        say(f"done in {time.time() - t0:.0f} s (--b1)")
        with open(os.path.join(out, "frame_report.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(OUT) + "\n")
        return
    check_removal(T, B, blks, step=1.0 if quick else 0.5)
    say()
    check_tools(T, B, blks)
    say()
    check_insert_walls(B)
    say()
    check_rule30(B, tr)
    say()
    for k, h in (("module_a", T.half_a), ("module_b", T.half_b)):
        say(f"{k} vs frame (seat fit): {overlap(h, B['frame']):.3f} mm3")
    say()
    mount_loads()
    if not quick:
        say()
        TV.palm_checks(T, {"frame": B["frame"], "block_index": blks["index"]})
        export_step(Compound([B["frame"], T.half_a, T.half_b] + list(T.at(0.0).values())
                             + [blks[d] for d in DIGITS]), os.path.join(out, "assembly_module_seat.step"))
    say(f"done in {time.time() - t0:.0f} s")
    with open(os.path.join(out, "frame_report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
