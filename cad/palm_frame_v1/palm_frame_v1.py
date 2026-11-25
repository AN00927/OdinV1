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
Not yet (job B): wires (thumb branch of the gallery, Hall leads, service loop), the stop-face cone, gallery joints,
slivers, the index block variant, the full finger / thumb / grip checks, hand_parts.json, the renders.

Run (outside the MCP sandbox, which blocks importing params/):
    uv run --no-project --python 3.12 --with build123d python cad/palm_frame_v1/palm_frame_v1.py [--quick]
Importing this module builds nothing; the checks run only as a script and write export/frame_report.txt.
Frame: hand frame of params (D-024): +X little finger, +Y fingertips, +Z back of the hand; thumb -X.
"""

import math
import os
import sys
import time

from build123d import Align, Box, Circle, Compound, Rectangle, Face, GeomType, Location, Plane, Pos, Rot, Vector, export_step, export_stl, extrude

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
    gal = PL.gallery_paths()
    gal_cut = None
    for pts in gal.values():
        g = PL.poly_tube(pts, PL.GALLERY_D / 2)
        gal_cut = g if gal_cut is None else gal_cut + g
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
    notch = [(46.0, -9.5), (64.0, -9.5), (64.0 - 16.5, -26.0), (46.0, -26.0)]      # thenar corner (as the layout)
    notch_cut = PL.F.yz_prism(PL.F.poly_edges(notch), PL.FRAME_HALF_W + 6 - 30.5, x0=(-PL.FRAME_HALF_W - 6 - 30.5) / 2)
    frame -= notch_cut
    log(f"frame built: volume {frame.volume / 1000:.2f} cm3, valid {frame.is_valid}, solids {len(frame.solids())}")
    return dict(frame=frame, outer=outer, routes=routes, tunnels=tunnels, sheaths=sheaths, gallery=gal, gal_cut=gal_cut,
                seat=seat, seat_boss=seat_boss(tr), inserts=inserts, cut=cut, hub=hub, notch=notch_cut, free=free)


def blocks(cut):
    """knuckle_block_v1 at each finger; the index one minus the thumb clearance cut (job B exports it)."""
    blk = KB.make_block()
    out = {d: PL.block_loc(d) * blk for d in DIGITS}
    out["index"] = out["index"] - cut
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
                 "thumb cuts": B["cut"] + B["hub"], "notch": B["notch"], "free tendon": B["free"],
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
    cuts = {"seat": B["seat"], "inserts": B["inserts"]["a"] + B["inserts"]["b"], "thumb cuts": B["cut"] + B["hub"]}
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
        gr = PL.poly_tube(pts, PL.GALLERY_D / 2 + P.MIN_WALL)
        row = [f"{cn} {overlap(gr, c):.2f}" for cn, c in cuts.items()]
        say(f"  gallery {nm:7s} " + ", ".join(row))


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
    blks = blocks(B["cut"])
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
