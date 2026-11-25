"""Palm frame v1: the real, printable palm frame (Phase 3).

PROVISIONAL (jobs A, B1, B2 of notes/briefs/2026-11-25_palm-frame.md): the layout frame of cad/palm_layout_v0 (outer
shape, shelves, sheath tunnels, wire gallery, wrist face, thumb clearance cuts, thenar-corner notch: reused through
`import palm_layout_v0 as PL`) with
  * the real thenar module's seat (cad/thumb_v1: R 11.5 boss, flat trim, two mount ears) + 0.2 (no 45 deg roof: the
    swing axis is 33.5 deg from the print's vertical, so the cylinder's steepest overhang is 56.5 deg);
  * a pocket under each ear, swept out along the removal direction so the module lifts out sideways;
  * the module's mount: 2 x M3 heat-set inserts (horizontal in the standing print: flat-capped teardrop holes).
Job B1 added: the A3144 lead channel into the gallery ("hall" branch), teardrop balls at the gallery's corners (no
ceilings at the joints), the free tendon's mouth countersink, the thumb pad's service-loop room round the hub
(HUB_SERVICE_LOOP), a clean trim of the index shelf's corner, and the index knuckle block variant.
Job B3: the gallery's four port branches have their corner points moved inward (GALLERY_CORNER_SHIFT: walls to the
outside >= 1.6); the index block's second screw (an M2 on the thumb side) was searched and has no position that
passes (see the README's progress log), so it is not built.
Job B2: the index block has no insert_0 (B1 decision 1: the thumb's clearance cut opens that screw's
cavity): the variant's insert hole is refilled and the index shelf has no clearance hole or counterbore there; the
index block holding check (statics, one M3); and every check of section 4 with the real parts (finger_v2 on
knuckle_block_v1, thumb_v1's carrier, spigot, pulley and links via Thumb().at() and palm_checks), the walls, rule 30
with its one named exception, hand_parts.json and the assemblies.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/palm_frame_v1/palm_frame_v1.py [--quick | --b1 | --hold | --poses]
(full run about 8 min; --quick: 1 mm removal steps, no thumb grids, no assemblies; --b1: build, B1 checks, holding check,
insert walls and rule 30; --hold: build, B1 checks and the holding check only; --poses: also the other grip-pose
assemblies, which are not kept in git). Importing this module builds nothing; the checks run only as a script and
write export/frame_report.txt.
Frame: hand frame of params (D-024): +X little finger, +Y fingertips, +Z back of the hand; thumb -X.
"""

import math
import os
import sys
import time

import numpy as np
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
FRAME_FILL = PL.FRAME_FILL                              # E: 4 perimeters + 15 % infill on a chunky part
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


GALLERY_CORNER_SHIFT = {"index": (0.0, -0.6), "middle": (-1.5, -0.6), "ring": (-1.75, -0.6), "little": (-2.75, -0.6)}
# Job B3: the four port branches' corner points (hand x, z shift, mm), moved inward. The layout put each corner on its
# port's x and z (the block's wire port is 6.5 mm off the block's centre), so the corner ball (R 2.85) came within
# 1.55 (index, middle: the back of the hand), 0.55 (ring: the step face at x 19.5) and 0.16 mm (little: the frame's
# rounded back corner) of the outside. z -0.6 puts the corners at the hub's z (8.0); ring and little also move in x.
# The port ends (the last leg's end point) stay where the blocks have them, so the last leg now slants a little.


def gallery_paths():
    g = {k: [Vector(*p) for p in v] for k, v in PL.gallery_paths().items()}
    for nm, (dx, dz) in GALLERY_CORNER_SHIFT.items():
        g[nm][1] = g[nm][1] + Vector(dx, 0.0, dz)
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


INDEX_NO_INSERT = 0     # B1 decision 1: the index block has no insert_0 (thumb-side screw): its insert hole is refilled
                        # in the block variant, and the index shelf has no clearance hole or head counterbore there


def shelves():
    """PL.shelves() with the index shelf's insert_0 clearance hole and head counterbore left out (B1 decision 1: the
    thumb's clearance cut opens that screw's cavity and counterbore; the index block is held by insert_1 alone).
    The other three shelves are identical to the layout's."""
    out = None
    for d in DIGITS:
        pin = TRT.mcp_pin(d)
        s = PL.box(pin[0] - PL.BW / 2, pin[0] + PL.BW / 2, pin[1] - PL.BB - 2.0, pin[1] + PL.Y_NOTCH - 0.2,
                   -P.PALM_THICKNESS / 2, -P.PALM_THICKNESS / 2 + PL.SHELF_T)
        s &= extrude(PL.frame_section(pin[1] - PL.BB - 3.0, 2 * PL.FRAME_HALF_W, P.PALM_THICKNESS, PL.PALM_R), amount=-40.0)
        for i, (x, y) in enumerate(PL.BLOCK_INSERTS):
            if d == "index" and i == INDEX_NO_INSERT:
                continue
            s -= Pos(pin[0] + x, pin[1] + y, -P.PALM_THICKNESS / 2) * TV.Cylinder(1.7, 20)
            s -= Pos(pin[0] + x, pin[1] + y, -P.PALM_THICKNESS / 2) * TV.Cylinder(3.0, 2 * 1.8)
        out = s if out is None else out + s
    return out


def shelf_trim(cut):
    """The thumb's clearance cut crosses the index shelf's rear thumb-side corner in small steps (the swept
    sectors), which leaves slivers and short ceilings. Trim that corner by one flat face instead: a plane through
    hand Z along the cut's chord on the shelf, moved to just beyond the deepest step. Its face points to the thumb
    side and the wrist, ~40 deg below horizontal in the standing print (a 50 deg wall: no support)."""
    pin = TRT.mcp_pin("index")
    z0, z1 = -P.PALM_THICKNESS / 2 - 1.0, -P.PALM_THICKNESS / 2 + PL.SHELF_T + 0.01
    x0, x1 = pin[0] - PL.BW / 2 - 1.0, pin[0] + PL.BW / 2
    y0, y1 = pin[1] - PL.BB, pin[1] + PL.Y_NOTCH + 1.0                  # from the block's rear face (the frame's front)
    shelf = shelves() & PL.box(x0, x1, y0, y1, z0, z1)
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
    frame += shelves()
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
    """knuckle_block_index: knuckle_block_v1's block without insert_0 (the hole is refilled: B1 decision 1) minus the
    thumb's clearance cut (and the service-loop room), in the block's own frame (as knuckle_block_v1 exports it).
    knuckle_block_v1 itself is untouched: the variant is made from its profile and its named tools, leaving
    insert_0 out, which is the same solid as refilling the hole (the tool starts 0.01 below the notch face, where
    the block has no material)."""
    inv = PL.block_loc("index").inverse()
    blk = KB.block_profile()
    for nm, tool in KB.block_tools().items():
        if nm != f"insert_{INDEX_NO_INSERT}":
            blk -= tool
    blk -= inv * cut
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
        if nm in ("notch", "relief", f"insert_{INDEX_NO_INSERT}"):          # (the omitted insert has no hole in the variant)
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


# ================================================================== job B2: full checks with the real parts
def ov(a, b, bb_b=None):
    """Overlap volume (mm3; 0 below 0.001) with a bounding-box pre-filter: boxes that don't touch can't overlap."""
    ba = a.bounding_box()
    bb = bb_b if bb_b is not None else b.bounding_box()
    if (ba.max.X < bb.min.X or bb.max.X < ba.min.X or ba.max.Y < bb.min.Y or bb.max.Y < ba.min.Y
            or ba.max.Z < bb.min.Z or bb.max.Z < ba.min.Z):
        return 0.0
    return overlap(a, b)


def prep(d):
    """{name: shape} -> {name: (shape, bounding box)} for shapes that stay put."""
    return {k: (v, v.bounding_box()) for k, v in d.items()}


def fixed_ov(part, fixed):
    """Total overlap of `part` with every shape of a prep()'d dict, and the name of the first one it touches."""
    tot, who = 0.0, ""
    for nm, (shp, bb) in fixed.items():
        v = ov(part, shp, bb)
        tot += v
        if v > 0 and not who:
            who = nm
    return tot, who


def posed2(base_loc, prox, dist, a, b):
    """finger_v2's pose() at base_loc (TR.posed uses finger_v1's, which is the same rotation)."""
    pr, di = F.pose(prox, dist, a, b)
    return base_loc * pr, base_loc * di


def finger_checks(B, blks, T):
    """Each finger (finger_v2) 0-90 deg at both joints (15 deg grid) vs its own block, the neighbouring blocks (the
    real ones, the index on its variant), the frame and the thenar module's two halves; then the fist."""
    prox, dist = F.make_proximal(), F.make_distal()
    others = {"frame": B["frame"], "module_a": T.half_a, "module_b": T.half_b}
    say("Fingers (finger_v2 on knuckle_block_v1; the index on its variant). Overlaps in mm3, 0 = clear:")
    res = {}
    for d in DIGITS:
        loc = PL.block_loc(d)
        near = {f"block_{e}": blks[e] for e in DIGITS if abs(DIGITS.index(e) - DIGITS.index(d)) <= 1}
        near.update(others)
        fx = prep(near)
        w = (0.0, None, "")
        for a in range(0, 100, 15):
            for b in range(0, 100, 15):
                if (a, b) == (90, 90):
                    continue                              # the fist: the tip meets the palm face (below)
                pr, di = posed2(loc, prox, dist, a, b)
                v1, w1 = fixed_ov(pr, fx)
                v2, w2 = fixed_ov(di, fx)
                if v1 + v2 > w[0]:
                    w = (v1 + v2, (a, b), w1 or w2)
        fist = []
        for ab in ((90, 85), (90, 90)):
            pr, di = posed2(loc, prox, dist, *ab)
            fist.append(fixed_ov(pr, fx)[0] + fixed_ov(di, fx)[0])
        first = None                                      # the palm stops the fist: first contact with the frame
        frame_only = {"frame": fx["frame"]}
        for b in (85, 86, 87, 88, 89, 90):
            pr, di = posed2(loc, prox, dist, 90, b)
            if fixed_ov(pr, frame_only)[0] + fixed_ov(di, frame_only)[0] > 0:
                first = b
                break
        res[d] = (w, fist, first)
        say(f"  {d:7s} 0-90 deg at both joints (15 deg grid) vs its block, the neighbouring blocks, frame, module: "
            f"worst {w[0]:.3f} mm3{'' if w[1] is None else f' at {w[1]} vs {w[2]}'}; fist 90/85 {fist[0]:.2f}, "
            f"90/90 {fist[1]:.2f} mm3 (palm face first touched at 90/{first})")
    return res


def thumb_sweeps(T, B, blks):
    """thumb_v1's real parts at both stops (opposed -2/0/+2, lateral), MCP -2..60, IP 0..80, and swung stop to stop in
    steps of <= 5 deg, against the frame, the index block (variant) and the middle block."""
    fx = prep({"frame": B["frame"], "block_index": blks["index"], "block_middle": blks["middle"]})
    say("Thumb sweeps (thumb_v1's real carrier, spigot, pulley and links) vs the frame and the index / middle blocks:")
    w = (0.0, "")
    n_pose = 0
    for stop, dphi in TV.STOPS.items():
        for c in (-2, 0, 10, 20, 30, 40, 50, 60):
            for d in (0, 20, 40, 60, 80):
                n_pose += 1
                for k, shp in T.at(dphi, c, d).items():
                    v, who = fixed_ov(shp, fx)
                    if v > w[0]:
                        w = (v, f"{stop} c{c} d{d} {k}/{who}")
    say(f"  both stops (opposed -2/0/+2), MCP -2..60 (8 steps), IP 0..80 (5 steps), {n_pose} poses: worst {w[0]:.3f} mm3 {w[1]}")
    n = int(math.ceil((TV.SWING + 2.0) / 5.0))
    w2 = (0.0, "")
    for i in range(n + 1):
        dphi = -2.0 + (TV.SWING + 2.0) * i / n
        for k, shp in T.at(dphi).items():
            v, who = fixed_ov(shp, fx)
            if v > w2[0]:
                w2 = (v, f"dphi {dphi:.1f} {k}/{who}")
    say(f"  open thumb swung stop to stop ({n + 1} steps of {(TV.SWING + 2) / n:.1f} deg): worst {w2[0]:.3f} mm3 {w2[1]}")
    return w, w2


def channel_gaps(B, tr):
    """Smallest wall between any two channels (centreline sample points): the five sheath tunnels and the gallery's
    branches (4.0 for the trunk and ports, the Hall branch at HALL_WIRE_D); gallery branches share the hub on purpose."""
    chans = {}
    for d, r in list(B["routes"].items()) + [("thumb", tr)]:
        pts = np.asarray(r["stats"]["pts"])
        pts = np.vstack([r["start"], r["lead_end"], pts, r["rear"] if "rear" in r else r["tip"]])
        dense = np.vstack([np.linspace(a, b, 8) for a, b in zip(pts, pts[1:])])
        chans[f"sheath {d}"] = (dense, P.SHEATH_TUNNEL_D / 2)
    for nm, pts in B["gallery"].items():
        pts = np.asarray([tuple(p) for p in pts], float)
        dense = np.vstack([np.linspace(a, b, 20) for a, b in zip(pts, pts[1:])])
        chans[f"gallery {nm}"] = (dense, (HALL_WIRE_D if nm == "hall" else PL.GALLERY_D) / 2)
    names = list(chans)
    res = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if names[i].startswith("gallery") and names[j].startswith("gallery"):
                continue
            a, ra = chans[names[i]]
            b, rb = chans[names[j]]
            dmat = np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2)
            k = np.unravel_index(np.argmin(dmat), dmat.shape)
            res.append((dmat[k] - ra - rb, names[i], names[j], a[k[0]]))
    res.sort()
    say("Walls between channels (centreline samples; the six smallest):")
    for g, a, b, p in res[:6]:
        say(f"  {g:5.2f} mm  {a} / {b} at {np.round(p, 1)}{'' if g >= P.MIN_WALL else f'  < MIN_WALL {P.MIN_WALL}'}")
    return res


def gallery_walls(B):
    """Each gallery branch's wall to the frame's outside (from y 4 on: the trunk starts in the harness slot, and the
    four ports open on the blocks' rear faces on purpose, so each port's last 3 mm is left out), with where it is."""
    big = PL.box(-120, 120, -20, 140, -80, 80)
    out = big - B["outer"]
    rows = []
    for nm, pts in B["gallery"].items():
        g = gallery_branch(nm, pts) & PL.box(-120, 120, 4.0, 140, -80, 80)
        if nm in GALLERY_PORT_ENDS:
            ymax = max(p.Y for p in pts)
            g = g & PL.box(-120, 120, 4.0, ymax - 3.0, -80, 80)       # leave the port's last 3 mm out (it opens)
        d, p1, _ = g.distance_to_with_closest_points(out)
        rows.append((nm, d, p1))
    say("Gallery branches to the frame's outside (mm, with where; trunk from y 4, ports without their last 3 mm):")
    for nm, d, p1 in rows:
        say(f"  {nm:7s} {d:5.2f} mm at ({p1.X:.1f}, {p1.Y:.1f}, {p1.Z:.1f})" + ("" if d >= P.MIN_WALL else f"  < MIN_WALL {P.MIN_WALL}"))
    say("  Left out of that check on purpose (the gallery opens there): the harness slot (the trunk's start, y < 4), the four "
        "block wire ports (each port branch's last 3 mm, ending on its block's rear face), and the module's lead groove "
        "(the Hall branch's first leg, which starts inside the seat).")
    say("  The port stretches themselves (the last 3 mm up to each block's rear face; walls beside the mouth, rear face left out):")
    for nm in GALLERY_PORT_ENDS:
        pts = B["gallery"][nm]
        ymax = max(p.Y for p in pts)
        rear = ymax - 1.0                                               # the port ends 1 mm inside the block
        lat = out & PL.box(-120, 120, -20, rear - 0.01, -80, 80)
        g = gallery_branch(nm, pts) & PL.box(-120, 120, ymax - 3.0, rear - 0.01, -80, 80)
        d, p1, _ = g.distance_to_with_closest_points(lat)
        say(f"    {nm:7s} {d:5.2f} mm at ({p1.X:.1f}, {p1.Y:.1f}, {p1.Z:.1f})")
    return rows


def shelf_holes():
    """The screw clearance holes and head counterbores left in the shelves (all but the index's insert_0)."""
    out = None
    for d in DIGITS:
        pin = TRT.mcp_pin(d)
        for i, (x, y) in enumerate(PL.BLOCK_INSERTS):
            if d == "index" and i == INDEX_NO_INSERT:
                continue
            h = Pos(pin[0] + x, pin[1] + y, -P.PALM_THICKNESS / 2) * TV.Cylinder(1.7, 20)
            h += Pos(pin[0] + x, pin[1] + y, -P.PALM_THICKNESS / 2) * TV.Cylinder(3.0, 2 * 1.8)
            h = h & PL.box(pin[0] - PL.BW / 2, pin[0] + PL.BW / 2, pin[1] - PL.BB - 2.0, pin[1] + PL.Y_NOTCH - 0.2,
                           -P.PALM_THICKNESS / 2 - 1, -P.PALM_THICKNESS / 2 + PL.SHELF_T)
            out = h if out is None else out + h
    return out


def check_rule30_full(B, tr):
    """Rule 30, full: each sheath tunnel and gallery branch grown by MIN_WALL vs the seat (with its ear pockets), the
    inserts, the shelf holes and the thumb's clearance cuts (cut + hub clearance + service loop), in mm3 of wall zone
    lost. Nothing is subtracted to hide a result. The one non-zero entry is reported by name."""
    cuts = {"seat": B["seat"], "inserts": B["inserts"]["a"] + B["inserts"]["b"], "shelf holes": shelf_holes(),
            "thumb cuts": B["cut"] + B["hub"] + B["loop"]}
    say(f"Rule 30, every channel grown by MIN_WALL {P.MIN_WALL} vs the seat (+ ear pockets), the inserts, the shelf holes "
        "and the thumb's clearance cuts (mm3 of the wall zone lost; nothing subtracted to hide a result):")
    fails, exc = [], None
    for d, r in list(B["routes"].items()) + [("thumb", tr)]:
        w, _, _ = PL.route_wire(r, pre=0.0, post=0.0)
        gr = PL.tube(w, P.SHEATH_TUNNEL_D / 2 + P.MIN_WALL)
        if d == "thumb":                                  # its tunnel runs into the module's socket on purpose
            gr = gr - PL.module_envelope(0.2, tr, seat=True)
        row = []
        for nm, c in cuts.items():
            x = gr & c
            v = x.volume if x.volume > 1e-3 else 0.0
            row.append(f"{nm} {v:.2f}")
            if v > 0:
                if d == "index" and nm == "thumb cuts":
                    exc = (v, x.bounding_box().size, B["tunnels"]["index"].distance_to(cuts["thumb cuts"]))
                else:
                    fails.append(f"sheath {d} / {nm} {v:.2f}")
        say(f"  sheath {d:7s} " + ", ".join(row))
    for nm, pts in B["gallery"].items():
        gr = gallery_branch(nm, pts, P.MIN_WALL)
        note = ""
        if nm == "hall":                                  # its first leg opens into the module's lead groove on purpose
            gr = gallery_branch(nm, pts[1:], P.MIN_WALL)
            note = " (from its first corner on; the first leg opens into the module's lead groove)"
        row = []
        for cn, c in cuts.items():
            v = overlap(gr, c)
            row.append(f"{cn} {v:.2f}")
            if v > 0:
                fails.append(f"gallery {nm} / {cn} {v:.2f}")
        say(f"  gallery {nm:7s} " + ", ".join(row) + note)
    if exc:
        say(f"  ACCEPTED EXCEPTION (job B1, decision 2): the index tunnel's {P.MIN_WALL} mm wall zone loses {exc[0]:.2f} mm3 "
            f"to the hub's clearance (patch {exc[1].X:.1f} x {exc[1].Y:.1f} x {exc[1].Z:.1f} mm bounding box); the thinnest "
            f"wall there is {exc[2]:.2f} mm (tunnel to clearance, 3D distance). Only the 0.6 mm clearance round the hub "
            f"(rule 22) makes it thin; the wall is on the outside of the sheath's bend.")
    say("  Rule 30 verdict: " + ("PASS apart from the named exception" if not fails and exc else
                                 "PASS" if not fails else "FAIL: " + "; ".join(fails)))
    return fails, exc


# ---------------------------------------------------------------- the index knuckle block: holding check (statics)
HOLD_N = 0.4                                   # grid spacing for the contact patches (mm)


def _plane_points(patch, ax_fixed, val, h=HOLD_N):
    """Grid points (3-vectors) over a thin contact solid, taken on the plane ax_fixed = val."""
    bb = patch.bounding_box()
    idx = [i for i in (0, 1, 2) if i != ax_fixed]
    lo = [bb.min.X, bb.min.Y, bb.min.Z]
    hi = [bb.max.X, bb.max.Y, bb.max.Z]
    pts = []
    n0 = int(math.ceil((hi[idx[0]] - lo[idx[0]]) / h))
    n1 = int(math.ceil((hi[idx[1]] - lo[idx[1]]) / h))
    mid = (lo[ax_fixed] + hi[ax_fixed]) / 2
    for i in range(n0):
        for j in range(n1):
            c = [0.0, 0.0, 0.0]
            c[idx[0]] = lo[idx[0]] + (i + 0.5) * (hi[idx[0]] - lo[idx[0]]) / n0
            c[idx[1]] = lo[idx[1]] + (j + 0.5) * (hi[idx[1]] - lo[idx[1]]) / n1
            c[ax_fixed] = mid
            if patch.is_inside(Vector(*c)):
                c[ax_fixed] = val
                pts.append(c)
    return np.asarray(pts)


def _min_width(pts2):
    """Smallest caliper width of a point set's convex hull (mm): the thinnest direction of the contact patch."""
    from scipy.spatial import ConvexHull
    if len(pts2) < 3:
        return 0.0
    h = pts2[ConvexHull(pts2).vertices]
    best = 1e9
    for i in range(len(h)):
        e = h[(i + 1) % len(h)] - h[i]
        n = np.array([-e[1], e[0]]) / (np.linalg.norm(e) + 1e-12)
        best = min(best, float(np.ptp(h @ n)))
    return best


def contact_patches(frame_b, blk):
    """The faces that really touch between the index block variant and the frame (both in the block's frame): the shelf
    top under the block, the block's rear face against the frame's front step, and the notch step against the shelf's
    front edge (0.2 mm gap: it acts only after the block has slid 0.2 mm). Each is the thin overlap of the two parts'
    layers either side of the face, so the cut, the screw hole and the tunnel openings are all subtracted."""
    z0, yb, y1 = KB.Z_NOTCH, -KB.BB, KB.Y_NOTCH
    t = 0.05
    wide = 40.0
    spec = {}
    fa = frame_b & PL.box(-wide, wide, -60, 10, z0 - t, z0)
    spec["shelf top"] = ((Pos(0, 0, t) * fa) & (blk & PL.box(-wide, wide, -60, 10, z0, z0 + t)), 2, z0, (0, 1))
    fa = frame_b & PL.box(-wide, wide, yb - t, yb, -30, 30)
    spec["rear face"] = ((Pos(0, t, 0) * fa) & (blk & PL.box(-wide, wide, yb, yb + t, -30, 30)), 1, yb, (0, 2))
    fa = frame_b & PL.box(-wide, wide, y1 - 0.2 - t, y1 - 0.2, KB.Z_LO - 1, z0)
    spec["notch step"] = ((Pos(0, 0.2 + t, 0) * fa) & (blk & PL.box(-wide, wide, y1, y1 + t, KB.Z_LO - 1, z0)), 1, y1, (0, 2))
    out = {}
    for nm, (patch, ax, val, plane_axes) in spec.items():
        pts = _plane_points(patch, ax, val) if patch.volume > 1e-6 else np.zeros((0, 3))
        area = patch.volume / t
        if len(pts):
            p2 = pts[:, list(plane_axes)]
            ext = (float(np.ptp(p2[:, 0])), float(np.ptp(p2[:, 1])))
            wmin = _min_width(p2)
        else:
            ext, wmin = (0.0, 0.0), 0.0
        out[nm] = dict(pts=pts, area=area, ext=ext, wmin=wmin, axis=ax, val=val, planes=plane_axes)
    return out


def finger_points(a, b):
    """Fingertip (2 mm from the end) and pad centre (8 mm from the end) points, and the pad's inward normal, in the
    finger / block frame at MCP a, PIP b (deg)."""
    out = {}
    for nm, back in (("tip", 2.0), ("pad", 8.0)):
        pl = TR.pad_location(P.FINGER_L_MID, P.FINGER_L_TIP, P.FINGER_DIP_FIXED, back=back)
        p, n = TR.chain_pad(Location(), a, b, F.Y_PIP, pl)
        out[nm] = (np.array([p.X, p.Y, p.Z]), -np.array([n.X, n.Y, n.Z]))
    return out


def _solve_hold(load_F, load_M, pat, use_step, screw_shear=True, screws=None):
    """Min screw tension that holds the block under the load (force at the pin + moment about it): a rigid block with
    one-sided contacts (shelf top, rear face, optionally the notch step) and M3 screws at `screws` (default: insert_1
    only). Each screw can pull the block down and, once the 0.2 mm hole clearance is taken up, push it sideways (x, y;
    it acts at the shelf's top face). No friction is counted. Returns a dict, or None when it can't be held."""
    from scipy.optimize import linprog
    screws = screws or [KB.BLOCK_INSERTS[1]]
    cols, lab, cost = [], [], []

    def add(f, r, kind, c):
        f, r = np.asarray(f, float), np.asarray(r, float)
        cols.append(np.concatenate([f, np.cross(r, f)]))
        lab.append((kind, tuple(r)))
        cost.append(c)

    for kind, fv in (("shelf top", (0, 0, 1)), ("rear face", (0, 1, 0)), ("notch step", (0, 1, 0))):
        if kind == "notch step" and not use_step:
            continue
        for r in pat[kind]["pts"]:
            add(fv, r, kind, 0.0)
    n_contact = len(cols)
    sidx = []
    for sx, sy in screws:
        r_s = (sx, sy, KB.Z_NOTCH)
        add((0, 0, -1), r_s, "screw tension", 1.0)
        i0 = len(cols) - 1
        if screw_shear:
            for fv in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
                add(fv, r_s, "screw shear", 1e-3)
        sidx.append(i0)
    A = np.array(cols).T
    w = np.concatenate([np.asarray(load_F, float), np.asarray(load_M, float)])
    res = linprog(np.array(cost), A_eq=A, b_eq=-w, bounds=(0, None), method="highs")
    if res.status != 0:
        return None
    x = res.x
    sc = []
    for i0 in sidx:
        sc.append((float(x[i0]), float(x[i0 + 1] - x[i0 + 2]) if screw_shear else 0.0,
                   float(x[i0 + 3] - x[i0 + 4]) if screw_shear else 0.0))
    out = dict(T=max(t for t, _, _ in sc), Sx=sc[0][1], Sy=sc[0][2], screws=sc,
               shear=max(math.hypot(sx_, sy_) for _, sx_, sy_ in sc), faces={})
    for k in range(n_contact):
        if x[k] > 1e-6:
            kind, r = lab[k]
            d = out["faces"].setdefault(kind, dict(F=0.0, pts=[]))
            d["F"] += float(x[k])
            d["pts"].append((r, float(x[k])))
    return out


def _describe(sol, pat):
    parts = []
    for kind, d in sol["faces"].items():
        pts = np.array([p for p, _ in d["pts"]])
        wts = np.array([f for _, f in d["pts"]])
        cen = (pts * wts[:, None]).sum(0) / wts.sum()
        ex = ", ".join(f"({p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f})" for p, f in sorted(d["pts"], key=lambda q: -q[1])[:3])
        parts.append(f"{kind} {d['F']:.0f} N at ({cen[0]:.1f}, {cen[1]:.1f}, {cen[2]:.1f}) [main points {ex}], "
                     f"face {pat[kind]['ext'][0]:.1f} x {pat[kind]['ext'][1]:.1f} mm (thinnest width {pat[kind]['wmin']:.1f})")
    return "; ".join(parts) if parts else "none (the screw alone holds it)"


def hold_check(B, vb):
    """Index block holding check (job B2, brief section 7): one M3 at insert_1 (block (+6, -23)) and the contact faces
    left after the thumb's cut. Statics of a rigid block: the finger is a rigid lever, so a load at the fingertip or
    pad reaches the block as that force at the pin plus its moment about the pin; the tendon burst (sheath pushing on
    the socket floor, finger pulling on the pin) adds only the sheath's couple T x R_MCP about the pin axis (the
    finger's own moment balance is internal). The faces counted are the shelf top and the rear face (zero gap); the
    notch step has a 0.2 mm gap and is only listed as a second solution. PASS: the screw's tension <= 100 N (4 x margin
    on the 400 N pull-out estimate) and every loaded face >= 4 mm wide (across the block, x). The screw's shear is
    reported too (it is what stops the block yawing)."""
    frame_b = PL.block_loc("index").inverse() * B["frame"]
    pat = contact_patches(frame_b, vb)
    say("Index block holding check (rigid-block statics, one M3 at insert_1 = block (%+.0f, %.0f), no friction counted):"
        % KB.BLOCK_INSERTS[1])
    say("  contact faces left after the cut (block frame; thin-layer overlap of block and frame; width = extent across the block, x):")
    for nm, p in pat.items():
        say(f"    {nm:10s} area {p['area']:6.1f} mm2, width (x) {p['ext'][0]:.1f} mm, other extent {p['ext'][1]:.1f} mm, thinnest "
            f"caliper width {p['wmin']:.1f} mm" + ("  (0.2 mm gap: acts only after the block slides 0.2 mm; the step is 3.5 mm tall "
                                                   "in the plain block too)" if nm == "notch step" else ""))
    Fk, Fg, Fp, Tb = 20.0, 15.0, 5.0, P.TENDON_PULL_PEAK
    limit_T, limit_w = 100.0, 4.0
    hole_len = (KB.Z_NOTCH + P.PALM_THICKNESS / 2 + KB.ZP) - 1.8          # clearance hole's length: shelf top to the counterbore floor
    hole_area = 3.0 * hole_len
    results, ok_all, whatif = [], True, []
    opts = (("as built: insert_1 (x +6)", None), ("insert at x -6 instead", [(-6.0, -23.0)]),
            ("both inserts (x +/-6)", [(6.0, -23.0), (-6.0, -23.0)]))
    for pose in ((0, 0), (45, 45)):
        fp = finger_points(*pose)
        tip, pad = fp["tip"][0], fp["pad"][0]
        n_in = fp["pad"][1]
        cases = [
            ("(i) 20 N knock toward the thumb at the tip", (-Fk, 0, 0), tip),
            ("(i) 20 N knock toward the middle finger at the tip", (+Fk, 0, 0), tip),
            ("(ii) 15 N push on the pad toward the back of the hand (+Z)", (0, 0, Fg), pad),
            ("(iii) 40 N tendon burst against a 5 N pad force", None, None),
        ]
        if pose != (0, 0):
            cases.insert(3, (f"(ii') 15 N on the pad along its inward normal ({n_in[0]:+.2f}, {n_in[1]:+.2f}, {n_in[2]:+.2f})",
                             tuple(Fg * n_in), pad))
        say(f"  index at {pose[0]}/{pose[1]} (fixed DIP {P.FINGER_DIP_FIXED:.0f}): tip point ({tip[0]:.1f}, {tip[1]:.1f}, "
            f"{tip[2]:.1f}), pad point ({pad[0]:.1f}, {pad[1]:.1f}, {pad[2]:.1f}) (block frame)")
        for nm, Fv, r in cases:
            if Fv is None:                                # tendon burst: force at the pin + the sheath's couple
                load_F = np.array(Fp * n_in)
                load_M = np.array([P.R_MCP * Tb, 0.0, 0.0])
                m_pad = float(np.cross(pad, load_F)[0])
                nm = (nm + f" (pad force {Fp:.0f} N along the inward normal; its moment about the pin {m_pad:.0f} N*mm "
                      f"vs the tendon's {P.R_MCP * Tb:.0f})")
            else:
                load_F = np.array(Fv, float)
                load_M = np.cross(r, load_F)
            sol = _solve_hold(load_F, load_M, pat, use_step=False)
            sol_st = _solve_hold(load_F, load_M, pat, use_step=True)
            sol_nosh = _solve_hold(load_F, load_M, pat, use_step=False, screw_shear=False)
            head = (f"    {nm}: load {load_F[0]:+.0f}, {load_F[1]:+.0f}, {load_F[2]:+.0f} N at the pin, moment "
                    f"{load_M[0]:+.0f}, {load_M[1]:+.0f}, {load_M[2]:+.0f} N*mm")
            if sol is None:
                say(head + " -> CANNOT BE HELD on the shelf top and rear face at any screw tension  [FAIL]")
                ok_all = False
                results.append((nm, pose, float("inf"), 0.0, False))
                continue
            wid = [pat[k]["ext"][0] for k in sol["faces"]]
            ok = sol["T"] <= limit_T and all(w >= limit_w for w in wid)
            ok_all &= ok
            say(head + f" -> screw tension {sol['T']:.0f} N, screw shear {sol['Sx']:+.0f} / {sol['Sy']:+.0f} N (x / y; "
                f"{math.hypot(sol['Sx'], sol['Sy']) / hole_area:.0f} MPa bearing on {hole_area:.1f} mm2 of shelf hole); with the "
                f"notch step too: T {sol_st['T']:.0f} N, shear {sol_st['Sx']:+.0f} / {sol_st['Sy']:+.0f}; screw carrying no shear: "
                + ("T %.0f N" % sol_nosh["T"] if sol_nosh else "cannot be held")
                + f"  [{'PASS' if ok else 'FAIL'}]")
            say(f"        faces carrying load: {_describe(sol, pat)}")
            results.append((nm, pose, sol["T"], math.hypot(sol["Sx"], sol["Sy"]), ok))
            row = [f"{pose[0]}/{pose[1]} {nm.split(' (')[0][:48]}"]
            for on, sc in opts:
                so = _solve_hold(load_F, load_M, pat, use_step=False, screws=sc)
                row.append("cannot be held" if so is None else f"T {so['T']:.0f} N, shear {so['shear']:.0f} N")
            whatif.append(row)
    worst = max(results, key=lambda q: q[2])
    say(f"  Index block holding check verdict: {'PASS' if ok_all else 'FAIL (rows marked FAIL)'}; worst screw tension "
        f"{worst[2]:.0f} N (limit {limit_T:.0f} N): {worst[0].split(' (')[0]} at {worst[1][0]}/{worst[1][1]}; "
        f"largest screw shear {max(r[3] for r in results):.0f} N")
    say("  For information, the same loads and faces with other screw positions (rear face + shelf top, no notch step):")
    for row in whatif:
        say(f"    {row[0]:52s} " + " | ".join(f"{on}: {v}" for (on, _), v in zip(opts, row[1:])))
    say("  Job B3, second screw (an M2 on the thumb side): NOT BUILT. Grid search in the block frame (x -8..-2, y -27.5..-15, "
        "0.25 mm: 1275 points): no position keeps the pilot >= 1.6 from the block's cavities and outside, the shelf's hole + "
        "head counterbore >= 1.0 from the thumb's cut (and its trim face) and >= 1.6 from the tunnels, and the counterbore "
        "inside the shelf. The 75 points that meet the three limits all have the counterbore 0.6 mm or less from the shelf's "
        "front edge (down to 1.9 mm through it); the holding check would pass at any of them (M3 <= 82 N, M2 <= 49 N). "
        "Best candidates: see the README progress log.")
    return results, pat


# ---------------------------------------------------------------- masses, parts table, assemblies
def masses_real(B, T, blks):
    fp, fd = F.make_proximal(), F.make_distal()
    links = len(DIGITS) * (fp.volume + fd.volume)
    rows = [("frame", B["frame"].volume, FRAME_FILL, "PETG"),
            ("4 knuckle blocks (3 plain + the index variant)", sum(blks[d].volume for d in DIGITS), 0.70, "PETG"),
            ("thenar module (2 halves)", T.half_a.volume + T.half_b.volume, 0.80, "PETG"),
            ("carrier", T.carrier.volume, 0.80, "PETG"), ("carrier spigot", T.spigot.volume, 1.00, "PETG")]
    tot_palm = 0.0
    say("Mass (CAD volume x density x infill factor, E):")
    for nm, v, fill, mat in rows:
        m = v / 1000 * P.DENSITY[mat] * fill
        tot_palm += m
        say(f"  {nm:48s} {v / 1000:6.1f} cm3 x {fill:.2f} -> {m:5.1f} g")
    say(f"  printed palm total (frame + blocks + module + carrier + spigot): {tot_palm:.0f} g "
        f"(study 12's layout: frame 70 + blocks 36.7 + module 5.7 + carrier 4.1 = 116 g)")
    rest = [("finger links (4 x proximal + distal, finger_v2)", links, 0.75, "PETG"),
            ("thumb links (proximal + distal)", T.prox_f.volume + T.dist_f.volume, 0.75, "PETG"),
            ("thumb pulley (PC)", T.pulley_f.volume, 1.00, "PC")]
    tot_all = tot_palm
    for nm, v, fill, mat in rest:
        m = v / 1000 * P.DENSITY[mat] * fill
        tot_all += m
        say(f"  {nm:48s} {v / 1000:6.1f} cm3 x {fill:.2f} -> {m:5.1f} g")
    say(f"  hand's printed total (palm + finger and thumb links + pulley): {tot_all:.0f} g "
        f"(study 12: frame 70 + blocks 37 + finger links 43 + thumb links, carrier, module 17 = 167 g)")
    return tot_palm, tot_all


def parts_table(B, T, blks, out):
    """hand_parts.json with the real parts (open hand, thumb opposed), read by research/calcs/phase2_checks.py."""
    import json
    fp, fd = F.make_proximal(), F.make_distal()
    rows = {"frame": (B["frame"], "palm", FRAME_FILL)}
    for d in DIGITS:
        rows[f"block_{d}"] = (blks[d], "palm", 0.7)
        pr, di = posed2(PL.block_loc(d), fp, fd, 0, 0)
        rows[f"{d}_proximal"] = (pr, "links", 0.75)
        rows[f"{d}_distal"] = (di, "links", 0.75)
    rows["thenar_module_a"] = (T.half_a, "palm", 0.8)
    rows["thenar_module_b"] = (T.half_b, "palm", 0.8)
    th = T.at(0.0)
    rows["carrier"] = (th["carrier"], "thumb_carrier", 0.8)
    rows["carrier_spigot"] = (th["spigot"], "thumb_carrier", 1.0)
    rows["thumb_pulley"] = (th["pulley"], "PC", 1.0)
    rows["thumb_proximal"] = (th["proximal"], "links", 0.75)
    rows["thumb_distal"] = (th["distal"], "links", 0.75)
    for d, sh in B["sheaths"].items():                       # the part inside the hand (y > 0)
        rows[f"sheath_{d}"] = (sh & PL.box(-80, 80, 0.0, 120, -60, 60), "PTFE", 1.0)
    data = {}
    for nm, (shp, mat, fill) in rows.items():
        c = shp.center()
        data[nm] = dict(volume_cm3=round(shp.volume / 1000, 3), centre=[round(c.X, 2), round(c.Y, 2), round(c.Z, 2)],
                        material=mat, fill=fill)
    with open(os.path.join(out, "hand_parts.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    return data


def assemblies(B, T, blks, out, poses=("open_opp", "pinch")):
    """STEP assemblies (about 6 MB each): the open hand with the thumb opposed and the pinch pose; with --poses also the
    others (those extra files are not kept in git). Real parts and the sheaths; no screws."""
    fp, fd = F.make_proximal(), F.make_distal()
    base = [B["frame"], T.half_a, T.half_b] + [blks[d] for d in DIGITS] + list(B["sheaths"].values())
    for pose, ps in TR.POSES.items():
        if pose not in poses:
            continue
        dphi = 0.0 if ps["carrier"].startswith("opp") else TV.SWING
        parts = base + list(T.at(dphi, *ps["thumb"]).values())
        for d in DIGITS:
            ab = ps["index"] if d == "index" else ps["middle"]
            parts += list(posed2(PL.block_loc(d), fp, fd, *ab))
        export_step(Compound(parts), os.path.join(out, f"assembly_{pose}.step"))


def wrist_screws(tot_all):
    """Study 12 section 7: the four wrist M3 screws, forearm horizontal, 0.5 kg at the fingertips (0.89 N*m at the wrist),
    then with this hand's own weight added (printed parts + study 12's ~44 g of bought parts, centre ~ y 75)."""
    zs = [z for _, z in P.WRIST_SCREWS]
    dz = max(zs) - min(zs)
    m_own = (tot_all + 44.0) / 1000 * 9.81 * 0.075
    for lab, M in (("study 12's case (0.5 kg at the fingertips)", 0.89), ("plus this hand's own weight", 0.89 + m_own)):
        f = M * 1000 / dz / 2
        say(f"  wrist screws, {lab}: {M:.2f} N*m over rows {dz:.0f} mm apart -> {f:.0f} N per upper screw; insert pull-out "
            f"400-1000 N (E) -> margin {400 / f:.0f}-{1000 / f:.0f}")


def kinematics_check():
    """9. research/calcs/thumb_kinematics.py --check (04a): the palm moved nothing 04a assumed; still PASS."""
    import subprocess
    try:
        r = subprocess.run([sys.executable, "-I", os.path.join(_repo, "research", "calcs", "thumb_kinematics.py"), "--check"],
                           capture_output=True, text=True, timeout=600, encoding="utf-8")
        lines = [ln.strip() for ln in r.stdout.splitlines() if "overall margin" in ln]
        say("9. thumb_kinematics.py --check (04a): " + (" | ".join(lines) if lines else f"no result line (exit {r.returncode})"))
    except Exception as exc:                              # keep the report going
        say(f"9. thumb_kinematics.py --check: could not run here ({exc}); run it by hand: python -I research/calcs/thumb_kinematics.py --check")


# ================================================================== main
def main():
    sys.stdout.reconfigure(encoding="utf-8")
    TV.say = say                                         # thumb_v1's and palm_layout_v0's helpers report into this file
    PL.say = say
    t0 = time.time()
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    quick = "--quick" in sys.argv
    say("palm_frame_v1 - the real palm frame (Phase 3): full checks with the real parts (job B2). "
        "Hand frame D-024; values from params/.")
    say(f"Run: {'--quick (1 mm removal steps; motion grids and exports of the assemblies skipped)' if quick else 'full'}")
    tr = TRT.thumb_route()
    B = build_frame(tr)
    T = TV.Thumb()
    blks = blocks(B["cut"], B["loop"])
    say()
    say("1. Validity")
    bb = B["frame"].bounding_box().size
    say(f"frame: valid {B['frame'].is_valid}, solids {len(B['frame'].solids())}, volume {B['frame'].volume / 1000:.2f} cm3, bbox "
        f"{bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} (X1E 256 cube; standing, the height is {bb.Y:.1f})")
    for k in TV.MOUNT_SCREWS:
        p, d, _ = TV.mount_frame(k)
        say(f"mount screw {k}: floor point ({p.X:.1f}, {p.Y:.1f}, {p.Z:.1f}), direction ({d.X:+.3f}, {d.Y:+.3f}, {d.Z:+.3f}) "
            f"(head side); {d.Y:+.2f} along +Y: the insert hole is horizontal in the print")
    export_step(B["frame"], os.path.join(out, "frame.step"))
    export_stl(PL.print_pose(B["frame"], Rot(90, 0, 0)), os.path.join(out, "frame_print.stl"))
    say(f"  (frame exported, {time.time() - t0:.0f} s)")
    say()
    b1_checks(B, tr, blks, out)
    vb = index_block(B["cut"], B["loop"])
    say(f"index block variant: valid {vb.is_valid}, solids {len(vb.solids())}, bbox "
        f"{vb.bounding_box().size.X:.1f} x {vb.bounding_box().size.Y:.1f} x {vb.bounding_box().size.Z:.1f}; "
        f"the other blocks are knuckle_block_v1 as built (valid {blks['middle'].is_valid})")
    say()
    hold_check(B, vb)
    say()
    if "--b1" in sys.argv:                               # local checks only (no mount / motion checks)
        check_insert_walls(B)
        say()
        check_rule30_full(B, tr)
        say(f"done in {time.time() - t0:.0f} s (--b1)")
        with open(os.path.join(out, "frame_report.txt"), "w", encoding="utf-8") as f:
            f.write(chr(10).join(OUT) + chr(10))
        return
    if "--hold" in sys.argv:                             # holding check only
        say(f"done in {time.time() - t0:.0f} s (--hold)")
        return
    say("2. Fingers")
    finger_checks(B, blks, T)
    say("  (the fist stops on the palm face at about 90/87, as before)")
    say()
    say("3. Thumb")
    if not quick:
        thumb_sweeps(T, B, blks)
        TV.palm_checks(T, {"frame": B["frame"], "block_index": blks["index"]})
    else:
        say("  (skipped with --quick)")
    say()
    say("4. Mount")
    check_removal(T, B, blks, step=1.0 if quick else 0.5)
    check_tools(T, B, blks)
    check_insert_walls(B)
    for k, h in (("module_a", T.half_a), ("module_b", T.half_b)):
        say(f"{k} vs frame (seat fit): {overlap(h, B['frame']):.3f} mm3")
    mount_loads()
    say()
    say("5. Rule 30")
    check_rule30_full(B, tr)
    say()
    say("6. Walls")
    PL.wall_checks(dict(outer=B["outer"], routes=B["routes"], tr=tr))
    gallery_walls(B)
    channel_gaps(B, tr)
    say("Module walls (thumb_v1's wall checks, re-run here with the real module: bores to the trim, the outside and the ears):")
    TV.say = lambda t="": say(t.replace("7. Walls", "Walls", 1))
    TV.wall_checks(T)
    TV.say = say
    say()
    say("8. Stress (the thumb sheath's stop face is in the job B1 lines above, the module seat's rear wall and the mount screws in "
        "'Mount loads'; the wrist screws below with the mass)")
    say()
    say("10. Mass")
    tot_palm, tot_all = masses_real(B, T, blks)
    wrist_screws(tot_all)
    parts_table(B, T, blks, out)
    say("  hand_parts.json written (the real parts, open hand, thumb opposed)")
    if not quick:
        assemblies(B, T, blks, out, tuple(TR.POSES) if "--poses" in sys.argv else ("open_opp", "pinch"))
        say("  assemblies written: assembly_open_opp.step, assembly_pinch.step")
        old = os.path.join(out, "assembly_module_seat.step")
        if os.path.exists(old):
            os.remove(old)
    say()
    kinematics_check()
    say(f"done in {time.time() - t0:.0f} s")
    with open(os.path.join(out, "frame_report.txt"), "w", encoding="utf-8") as f:
        f.write(chr(10).join(OUT) + chr(10))


if __name__ == "__main__":
    main()
