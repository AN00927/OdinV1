"""Study hand: the palm frame (the palm's main printed piece), simplified to about 15 features of its own.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md). Builds the design
`palm_frame` in Odinv1/study_hand. Real part: cad/palm_frame_v1 (frame.step). Study sheet:
study/simple_hand/palm_frame.md.

Frame = the real part's export frame, the HAND frame (D-024): origin on the wrist plane, +X toward the
little finger, +Y distal (toward the fingertips), +Z dorsal (back of the hand). The wrist face is the
plane y = 0. Fusion is Y-up: the Front view looks at the back of the hand with the fingers pointing up.

What it keeps exact (from params/odin_params.py): the wrist face (outline, 4 screw-insert holes, 2 dowel
holes, harness slot, 5 tendon entry points), the 4 knuckle shelves (position, height, screw holes incl.
the index block's M2), one sheath tunnel per digit from its wrist entry point to its block socket (or,
for the thumb, to its stop in the frame), and the thumb seat (the thenar module's cradle on the swing
axis) with its 2 insert holes and a flat-floored pocket under the module's ear b.

3D lines: Fusion can't dimension points that lie off a sketch's plane. The tunnels' wrist ends are
included from the wrist-face sketch (so they follow it); every other 3D point (socket mouths, the thumb's
swing axis, the thumb tunnel's arc, the mount holes) is placed by this script from params and locked.
Change params/ and re-run to move them.
"""

import math

import adsk.core

import _common as C
from _common import Sketch, group, local, mm, param

NAME = "palm_frame"
DIGITS = ("index", "middle", "ring", "little")
SLOT = {"index": 1.5, "middle": 0.5, "ring": -0.5, "little": -1.5}   # research/calcs/tendon_routes.py SLOT
UP, AHEAD = (0, 0, 1), (0, 1, 0)
PTFE_LOOK = ("Plastic - Matte (White)", "Plastic - Glossy (White)", "Plastic - Translucent Matte (White)")
BRASS = ("Brass - Satin", "Brass - Polished", "Brass")


def _key(d):
    return "pinky" if d == "little" else d


def _parameters():
    for n in ("WRIST_OUTER_W", "WRIST_OUTER_T", "FOREARM_CORNER_FRAC", "PALM_THICKNESS", "FINGER_PITCH", "BLOCK_W",
              "BLOCK_BACK", "MCP_Y", "MCP_PIN_DORSAL_OFFSET", "R_MCP", "FINGER_D_BASE", "PIN_D", "WRIST_DOWEL_L",
              "SHEATH_TUNNEL_D", "SHEATH_LEAD", "SHEATH_BEND_R_MIN", "PTFE_LARGE_OD", "PTFE_LARGE_ID",
              "THUMB_BOSS_R", "THUMB_BOSS_BACK_T", "THUMB_HUB_END_T", "THUMB_IDLER1_T", "THUMB_FREE_TO_IDLER",
              "THENAR_MOUNT_PSI", "THUMB_SPLAY", "THUMB_TILT"):
        param(n, unit="deg" if n in ("THENAR_MOUNT_PSI", "THUMB_SPLAY", "THUMB_TILT") else
              ("" if n == "FOREARM_CORNER_FRAC" else "mm"))
    param("RADIAL", unit="")
    for i, a in enumerate("XYZ"):
        param("THUMB_PIVOT", key=i, as_name=f"THUMB_PIVOT_{a}")
    for k in ("index", "middle", "ring", "pinky"):
        param("MCP_Y_OFFSETS", key=k)
    param("WRIST_SCREWS", key=(1, 0), as_name="WRIST_SCREW_X")      # (x, z) = (+-23.5, +-14.5): symmetric
    param("WRIST_SCREWS", key=(0, 1), as_name="WRIST_SCREW_Z")
    param("WRIST_DOWELS", key=(1, 0), as_name="WRIST_DOWEL_X")      # (+-10, -16)
    param("WRIST_DOWELS", key=(0, 1), as_name="WRIST_DOWEL_Z")
    for i, a in enumerate(("X", "Z", "W", "H")):
        param("WRIST_HARNESS_SLOT", key=i, as_name=f"HARNESS_{a}")
    for d in ("thumb",) + DIGITS:
        param("WRIST_TENDON_XZ", key=(d, 0), as_name=f"{d.upper()}_WRIST_X")
        param("WRIST_TENDON_XZ", key=(d, 1), as_name=f"{d.upper()}_WRIST_Z")
    param("INSERT_HOLE", key=("M3", 0), as_name="INSERT_HOLE_D")
    param("INSERT_HOLE", key=("M3", 1), as_name="INSERT_HOLE_L")
    param("SCREW_CLEAR", key="M3")
    param("SCREW_CLEAR", key="M2")
    param("INDEX_BLOCK_SCREW2", key=0, as_name="INDEX_SCREW2_X")
    param("INDEX_BLOCK_SCREW2", key=1, as_name="INDEX_SCREW2_Y")
    for i, a in enumerate("STB"):
        param("THENAR_MOUNT_SCREWS", key=("a", i), as_name=f"MOUNT_A_{a}")
        param("THENAR_MOUNT_SCREWS", key=("b", i), as_name=f"MOUNT_B_{a}")
    # where each knuckle sits (same names as study_hand_assembly)
    for d in DIGITS:
        D = d.upper()
        local(f"{D}_MCP_X", f"RADIAL * {SLOT[d]} * FINGER_PITCH",
              f"{d} knuckle: {abs(SLOT[d])} finger pitch{'es' if abs(SLOT[d]) > 1 else ''} toward the "
              f"{'thumb' if SLOT[d] > 0 else 'little finger'} from the centre line (tendon_routes.py mcp_pin)")
        local(f"{D}_MCP_Y", f"MCP_Y + MCP_Y_OFFSETS_{_key(d)}", f"{d} knuckle: MCP_Y plus its step on the knuckle arc")
        local(f"{D}_REAR_Y", f"{D}_MCP_Y - BLOCK_BACK", f"{d} block's rear face = the frame's front face there")
    # body
    local("FRAME_W", "3 * FINGER_PITCH + BLOCK_W", "palm width = the outer faces of the two outer knuckle blocks "
          "(palm_layout_v0 FRAME_HALF_W x 2 = 77.7; PALM_WIDTH 84.5 is the whole hand's)")
    local("WRIST_R", "FOREARM_CORNER_FRAC * WRIST_OUTER_T", "wrist outline corner radius, the same as the forearm's")
    local("Y_PALM", "35 mm", "palm_layout_v0.py Y_PALM: the wrist-to-palm taper ends here")
    local("PALM_R", "5 mm", "palm_layout_v0.py PALM_R: corner radius of the palm's section")
    # wrist face
    local("WRIST_HOLE_DEPTH", "6.5 mm", "one depth for the wrist face's holes: the dowel holes are 6.5 deep "
          "(WRIST_DOWEL_L comment); the real insert holes are 6 and the harness slot 8")
    local("M3_D", "3 mm", "M3 thread outside diameter (the inserts' bore, the screws' shank); until measured (T0)",
          tag="DEFAULT")
    local("INSERT_L", "5 mm", "M3 x 5 heat-set insert length; until measured (T0)", tag="DEFAULT")
    local("DOWEL_IN", "6 mm", "each dowel is pressed 6 mm into the frame, 4 stick out into the collar "
          "(WRIST_DOWEL_L comment)")
    # shelves
    local("SHELF_T", "3.5 mm", "palm_layout_v0.py SHELF_T: the shelf under each block's rear is this thick")
    local("NOTCH_FRONT", "FINGER_D_BASE / 2 + MCP_PIN_DORSAL_OFFSET + 4.9 mm",
          "the block's shelf notch ends this far behind the pin (= knuckle_block NOTCH_FRONT, 14.6)")
    local("SHELF_GAP", "0.2 mm", "palm_layout_v0.py: the shelf stops this short of the block's notch step")
    local("INSERT_X", "6 mm", "knuckle_block_v1.py BLOCK_INSERTS: block screws this far each side of the centre line")
    local("INSERT_BACK", "23 mm", "knuckle_block_v1.py BLOCK_INSERTS: block screws this far behind the pin")
    local("SHELF_SCREW_L", "8 mm", "block screw length under the head: the real M3 x 6 sits in a 1.8 counterbore; "
          "with no counterbore here, 2 mm longer reaches the same depth in the insert; until measured (T0)",
          tag="DEFAULT")
    local("M3_HEAD_D", "5.5 mm", "M3 socket-head cap screw head (ISO 4762); until measured (T0)", tag="DEFAULT")
    local("M3_HEAD_H", "3 mm", "M3 socket-head cap screw head height (ISO 4762); until measured (T0)", tag="DEFAULT")
    local("M2_D", "2 mm", "M2 thread outside diameter; until measured (T0)", tag="DEFAULT")
    local("M2_HEAD_D", "3.8 mm", "M2 socket-head cap screw head (ISO 4762); until measured (T0)", tag="DEFAULT")
    local("M2_HEAD_H", "2 mm", "M2 socket-head cap screw head height (ISO 4762); until measured (T0)", tag="DEFAULT")
    # tunnels and sheaths
    local("SOCKET_Z", "MCP_PIN_DORSAL_OFFSET - R_MCP", "height of the block sockets' axis (the tendon line, R_MCP "
          "below the pin)")
    local("SHEATH_STUB", "10 mm", "each finger tunnel's last 10 mm run straight along +Y: the knuckle block's "
          "sheath end (knuckle_block SHEATH_STUB) lies there")
    local("SHEATH_WALL", "(PTFE_LARGE_OD - PTFE_LARGE_ID) / 2", "PTFE sheath wall")
    local("SHEATH_TRIM", "1 mm", "the finger sheaths' slanted ends reach up to 0.7 mm past the wrist face (and up to "
          "0.6 mm past the plane where the knuckle block's sheath stub starts): this much is trimmed off each end, so "
          "they end flat at y 0 against the collar and flat against the stub")
    # thumb seat
    local("SEAT_CLEAR", "0.2 mm", "palm_frame_v1.py seat_boss: the seat is the module's boss grown by 0.2")
    local("SEAT_D", "2 * (THUMB_BOSS_R + SEAT_CLEAR)", "thumb seat cylinder (module boss + clearance)")
    local("SEAT_END_T", "20 mm", "the seat cylinder runs on past the carrier hub's end to t 20 (the real frame's hub "
          "clearance end, palm_layout_v0 HUB_CUT_END_T): the carrier's fork lugs, the pulley and the thumb's first link "
          "swing through here (job 4 clash check)")
    local("INSERT_PROUD", "0.3 mm", "palm_frame_v1.py insert_hole: the insert hole starts 0.3 above the floor")
    local("EAR_POCKET_D", "12.5 mm", "round pocket under the thenar module's ear b (its floor = the real frame's floor "
          "there, MOUNT_B_B): wide enough for the study ear's tab where it leaves the seat (5.8 from the screw) + 0.4")
    local("EAR_POCKET_H", "15 mm", "the ear b pocket runs out past the frame's surface")


# ------------------------------------------------------------------ 3D points from params (plain Python)
def _v(a, b, k=1.0):
    return tuple(x + k * y for x, y in zip(a, b))


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _unit(a):
    n = math.sqrt(_dot(a, a))
    return tuple(x / n for x in a)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def socket_points(d):
    """(B, R): the finger tunnel's bend point (SHEATH_STUB behind the block) and the socket mouth in the block's
    rear face (hand frame, mm)."""
    x, y, z = mm(f"{d.upper()}_MCP_X"), mm(f"{d.upper()}_REAR_Y"), mm("SOCKET_Z")
    return (x, y - mm("SHEATH_STUB"), z), (x, y, z)


def thumb_points():
    """Swing axis, seat, thumb tunnel and mount points from params (thumb_frame(), THUMB_*, THENAR_*), in mm.
    The thumb tunnel is the real route's idea in one plane: from the wrist entry straight along +Y for SHEATH_LEAD,
    one arc of SHEATH_BEND_R_MIN, then straight to the sheath's stop, THUMB_FREE_TO_IDLER short of idler 1 (q, on
    the swing axis). The real route (tendon_routes.thumb_route) ends within 0.02 mm of this plane."""
    P = C.P
    tf = P.thumb_frame("opposed")
    P0, u = tf["P0"], _unit(tf["u"])
    zdn = (0.0, 0.0, -1.0)
    ds = _unit(_v(zdn, u, -_dot(zdn, u)))                       # psi 0: toward the palm face (thumb_rig_v0 DS)
    yax = _cross(u, ds)

    def ax(psi):
        a = math.radians(psi)
        return _v(tuple(math.cos(a) * c for c in ds), yax, math.sin(a))
    out = {"P0": P0, "u": u}
    out["seat0"] = _v(P0, u, P.THUMB_BOSS_BACK_T - mm("SEAT_CLEAR"))
    out["seat1"] = _v(P0, u, mm("SEAT_END_T"))
    dd, sd = ax(P.THENAR_MOUNT_PSI), ax(P.THENAR_MOUNT_PSI - 90.0)
    out["d"] = dd
    for k, (s, t, b) in P.THENAR_MOUNT_SCREWS.items():
        p = _v(_v(_v(P0, u, t), sd, s), dd, b)
        out[f"hole_{k}"] = (_v(p, dd, mm("INSERT_PROUD")), _v(p, dd, -P.INSERT_HOLE["M3"][1]))
        out[f"insert_{k}"] = (p, _v(p, dd, -mm("INSERT_L")))
        out[f"pocket_{k}"] = (p, _v(p, dd, mm("EAR_POCKET_H")))      # floor on the screw axis, out along it
    # thumb tunnel in the plane through W (wrist entry), +Y and q
    wx, wz = P.WRIST_TENDON_XZ["thumb"]
    W = (wx, 0.0, wz)
    q = _v(P0, u, P.THUMB_IDLER1_T)
    Y = (0.0, 1.0, 0.0)
    rel = _v(q, W, -1.0)
    lat = _v(rel, Y, -rel[1])
    e2 = _unit(lat)
    L, R = P.SHEATH_LEAD, P.SHEATH_BEND_R_MIN
    a, b = rel[1] - L, math.sqrt(_dot(lat, lat)) - R               # q relative to the arc centre (L, R), 2D
    th = math.atan2(b, a) + math.asin(R / math.hypot(a, b))

    def to3(s, v):
        return _v(_v(W, Y, s), e2, v)
    out["W_thumb"] = W
    out["lead_end"] = to3(L, 0.0)
    out["arc_mid"] = to3(L + R * math.sin(th / 2), R - R * math.cos(th / 2))
    out["arc_end"] = to3(L + R * math.sin(th), R - R * math.cos(th))
    h = _v(tuple(math.cos(th) * c for c in Y), e2, math.sin(th))
    out["q"] = q
    out["tip"] = _v(q, h, -P.THUMB_FREE_TO_IDLER)
    out["thumb_bend_deg"] = math.degrees(th)
    out["socket_dir"] = h
    return out


# ------------------------------------------------------------------ build
def build():
    des = C.open_or_create(NAME)
    rt = C.root()
    xz, xy = rt.xZConstructionPlane, rt.xYConstructionPlane
    _parameters()
    T = thumb_points()
    C.S["thumb"] = T
    FW = mm("FRAME_W")

    # 1 -------------------------------------------------------------- body
    with group("Body: wrist outline, palm block with its stepped front, rounded edges, taper"):
        # wrist face sketch: the outline (the loft's first section), its holes, the 5 tendon entry points
        s = Sketch(xz, "SK Wrist face: outline, 4 insert holes, 2 dowel holes, harness slot, 5 tendon entries")
        s.rounded_rect(("x", "z"), 0.0, "WRIST_OUTER_W", "WRIST_OUTER_T", "WRIST_R")
        for sx in (-1, 1):
            for sz in (-1, 1):
                c = s.point((sx * mm("WRIST_SCREW_X"), 0, sz * mm("WRIST_SCREW_Z")))
                s.at(c, "x", ("" if sx > 0 else "-") + "WRIST_SCREW_X")
                s.at(c, "z", ("" if sz > 0 else "-") + "WRIST_SCREW_Z")
                s.circle(c, "INSERT_HOLE_D")
                s.circle(c, "M3_D")
            c = s.point((sx * mm("WRIST_DOWEL_X"), 0, mm("WRIST_DOWEL_Z")))
            s.at(c, "x", ("" if sx > 0 else "-") + "WRIST_DOWEL_X")
            s.at(c, "z", "WRIST_DOWEL_Z")
            s.circle(c, "PIN_D")
        hx, hz, hw, hh = (mm(n) for n in ("HARNESS_X", "HARNESS_Z", "HARNESS_W", "HARNESS_H"))
        pts, _ = s.rect((hx - hw / 2, 0, hz - hh / 2), (hx + hw / 2, 0, hz + hh / 2))
        s.at(pts[0], "x", "HARNESS_X - HARNESS_W / 2")
        s.at(pts[0], "z", "HARNESS_Z - HARNESS_H / 2")
        s.at(pts[2], "x", "HARNESS_X + HARNESS_W / 2")
        s.at(pts[2], "z", "HARNESS_Z + HARNESS_H / 2")
        wpts = {}
        for d in ("thumb",) + DIGITS:
            D = d.upper()
            p = s.point((mm(f"{D}_WRIST_X"), 0, mm(f"{D}_WRIST_Z")))
            s.at(p, "x", f"{D}_WRIST_X")
            s.at(p, "z", f"{D}_WRIST_Z")
            wpts[d] = p
        s.done()
        wrist = s

        # top view sketch: palm block outline (stepped front), the 4 shelves with their screw holes
        s = Sketch(xy, "SK Top view: palm block with its stepped front, 4 shelves + screw holes")
        rear = {d: mm(f"{d.upper()}_REAR_Y") for d in DIGITS}
        yp, pitch = mm("Y_PALM"), mm("FINGER_PITCH")
        rad = C.P.RADIAL
        # outline from the thumb side's back corner, round to the little-finger side, then the steps back
        # (index at -X for RADIAL = -1)
        o = [(-FW / 2, yp), (FW / 2, yp)]
        steps = [(FW / 2, rear["little"]), (-rad * pitch, rear["little"]), (-rad * pitch, rear["ring"]),
                 (0.0, rear["ring"]), (0.0, rear["middle"]), (rad * pitch, rear["middle"]),
                 (rad * pitch, rear["index"]), (-FW / 2, rear["index"])]
        if rad > 0:
            raise RuntimeError("palm_frame.py assumes RADIAL = -1 (index at -X)")
        sp, lines = s.polyline([(x, y, 0) for x, y in o + steps])
        s.at(sp[0], "x", "-FRAME_W / 2")
        s.at(sp[0], "y", "Y_PALM")
        s.at(sp[1], "x", "FRAME_W / 2")
        s.at(sp[2], "y", "LITTLE_REAR_Y")
        s.at(sp[3], "x", "-RADIAL * FINGER_PITCH")
        s.at(sp[4], "y", "RING_REAR_Y")
        s.at(sp[5], "x", "0 mm")
        s.at(sp[6], "y", "MIDDLE_REAR_Y")
        s.at(sp[7], "x", "RADIAL * FINGER_PITCH")
        s.at(sp[8], "y", "INDEX_REAR_Y")
        edge = {"little": lines[2], "ring": lines[4], "middle": lines[6], "index": lines[8]}
        corner = {"little": (None, sp[2]), "index": (sp[9], None)}        # outer corners shared with the shelves
        holes = []
        for d in DIGITS:
            D = d.upper()
            px, py = mm(f"{D}_MCP_X"), mm(f"{D}_MCP_Y")
            bw = mm("BLOCK_W")
            yf = py - mm("NOTCH_FRONT") - mm("SHELF_GAP")
            left0, right0 = corner.get(d, (None, None))
            a0 = left0 or s.point((px - bw / 2, rear[d], 0))
            a1 = s.point((px - bw / 2, yf, 0))
            b1 = s.point((px + bw / 2, yf, 0))
            b0 = right0 or s.point((px + bw / 2, rear[d], 0))
            s.line(a0, a1)
            s.line(a1, b1)
            s.line(b1, b0)
            if left0 is None:
                s.coincident(a0, edge[d])
                s.at(a1, "x", f"{D}_MCP_X - BLOCK_W / 2")
            if right0 is None:
                s.coincident(b0, edge[d])
                s.at(b1, "x", f"{D}_MCP_X + BLOCK_W / 2")
            s.at(a1, "y", f"{D}_MCP_Y - NOTCH_FRONT - SHELF_GAP")
            xs_ = ("INSERT_X",) if d == "index" else ("-INSERT_X", "INSERT_X")
            first = None
            for xe in xs_:
                c = s.point((px + mm(xe), py - mm("INSERT_BACK"), 0))
                xexpr = f"{D}_MCP_X + {xe}" if not xe.startswith("-") else f"{D}_MCP_X - {xe[1:]}"
                s.at(c, "x", xexpr)
                if first is None:
                    s.at(c, "y", f"{D}_MCP_Y - INSERT_BACK")
                    first = c
                else:
                    s.align(first, c, "x")
                s.circle(c, "SCREW_CLEAR_M3")
                holes.append(("M3", c, xexpr, f"{D}_MCP_Y - INSERT_BACK"))
            if d == "index":
                c = s.point((px + mm("INDEX_SCREW2_X"), py + mm("INDEX_SCREW2_Y"), 0))
                s.at(c, "x", "INDEX_MCP_X + INDEX_SCREW2_X")
                s.at(c, "y", "INDEX_MCP_Y + INDEX_SCREW2_Y")
                s.circle(c, "SCREW_CLEAR_M2")
                holes.append(("M2", c, "INDEX_MCP_X + INDEX_SCREW2_X", "INDEX_MCP_Y + INDEX_SCREW2_Y"))
        s.done()
        top = s

        def in_palm(pr):
            x, y, _ = C.profile_centroid(pr)
            return y < min(rear.values()) and abs(x) < FW / 2
        f = C.extrude_sym(top.profiles(in_palm), "PALM_THICKNESS", "new",
                          "Palm block (top-view outline, stepped front at each block's rear face)")
        frame = f.bodies.item(0)
        frame.name = "Palm frame"
        h = mm("PALM_THICKNESS") / 2
        long_edges = C.edges_where(frame, lambda a, b: C.near(a[0], b[0]) and C.near(a[2], b[2])
                                   and C.near(abs(a[0]), FW / 2) and C.near(abs(a[2]), h))
        if len(long_edges) != 4:
            raise RuntimeError(f"expected 4 long palm edges, found {len(long_edges)}")
        C.fillet(long_edges, "PALM_R", "Round the palm's 4 long edges")
        frame = rt.bRepBodies.itemByName("Palm frame")
        back = [frame.faces.item(i) for i in range(frame.faces.count)
                if frame.faces.item(i).geometry.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType
                and C.near(frame.faces.item(i).boundingBox.maxPoint.y * 10, yp)
                and C.near(frame.faces.item(i).boundingBox.minPoint.y * 10, yp)]
        outline = max((wrist.sk.profiles.item(i) for i in range(wrist.sk.profiles.count)),
                      key=lambda pr: pr.profileLoops.count)
        C.loft_join([outline, back[0]], "join", "Taper: wrist outline to the palm block (loft)")
        frame = rt.bRepBodies.item(0)
        frame.name = "Palm frame"

    # 2 -------------------------------------------------------------- wrist face
    with group("Wrist face: insert holes, dowel holes, harness slot + 4 inserts, 2 dowels"):
        hole_profs = wrist.profiles(lambda pr: pr.profileLoops.count == 1 or
                                    (pr.profileLoops.count == 2 and C.profile_radii(pr)))
        ext = rt.features.extrudeFeatures
        inp = ext.createInput(hole_profs, C.OPS["cut"])
        inp.setOneSideExtent(C.F.DistanceExtentDefinition.create(C.VI("WRIST_HOLE_DEPTH")),
                             C.F.ExtentDirections.PositiveExtentDirection if C._agrees(hole_profs, AHEAD)
                             else C.F.ExtentDirections.NegativeExtentDirection)
        inp.participantBodies = [frame]
        ext.add(inp).name = "Wrist face holes: 4 insert holes, 2 dowel holes, harness slot (one depth)"
        ring = C.has_radii("M3_D", "INSERT_HOLE_D")
        f = C.extrude_toward(wrist.profiles(ring), "INSERT_L", "component", "Heat-set inserts, from the hole rings",
                             AHEAD)
        C.name_new_part(f, "Heat-set insert M3 × 5 (×4, wrist face)",
                        [f"Insert M3 × 5 (wrist {i + 1})" for i in range(4)], look=BRASS)

        def dowel(pr):
            x, _, _ = C.profile_centroid(pr)
            return C.has_radii("PIN_D")(pr) and abs(x) < (mm("WRIST_DOWEL_X") + mm("WRIST_SCREW_X")) / 2
        f = C.extrude_two_toward(wrist.profiles(dowel), "DOWEL_IN", "WRIST_DOWEL_L - DOWEL_IN", "component",
                                 "Dowels, from the dowel-hole circles", AHEAD)
        C.name_new_part(f, "Dowel Ø3 × 10 (×2, wrist)", ["Dowel Ø3 × 10 (wrist 1)", "Dowel Ø3 × 10 (wrist 2)"])

    # 3 -------------------------------------------------------------- shelves
    with group("Knuckle shelves: 4 ledges with their screw holes + the block screws"):
        def shelf(pr):
            _, y, _ = C.profile_centroid(pr)
            hole = pr.profileLoops.count == 1 and C.profile_radii(pr)
            return y > min(rear.values()) and not hole
        C.extrude_from(top.profiles(shelf), "-PALM_THICKNESS / 2", "SHELF_T", "join",
                       "Shelves (under each block's rear; the screw holes stay open)", UP, bodies=[frame])
        for kind in ("M3", "M2"):
            n = sum(1 for h_ in holes if h_[0] == kind)
            nm = (f"M3 × 8 socket-head (×{n}, block screws)" if kind == "M3"
                  else "M2 × 8 socket-head (index block, 2nd screw)")
            comp = C.component(nm)
            s = Sketch(comp.xYConstructionPlane, f"SK {nm}", comp)
            d_, hd = ("M3_D", "M3_HEAD_D") if kind == "M3" else ("M2_D", "M2_HEAD_D")
            row = {}          # a second point on the same y gets an alignment (a 2nd y dimension over-constrains)
            for k, c, xexpr, yexpr in holes:
                if k != kind:
                    continue
                p = s.point((mm(xexpr), mm(yexpr), 0))
                s.at(p, "x", xexpr)
                yk = round(mm(yexpr), 4)
                if yk in row:
                    s.align(row[yk], p, "x")
                else:
                    s.at(p, "y", yexpr)
                    row[yk] = p
                s.circle(p, d_)
                s.circle(p, hd)
            s.done()
            hh_ = "M3_HEAD_H" if kind == "M3" else "M2_HEAD_H"
            f = C.extrude_from(s.profiles(), "-PALM_THICKNESS / 2", hh_, "new", "Heads (on the palm face)", (0, 0, -1),
                               comp=comp)
            f = C.extrude_from(s.profiles(C.has_radii(d_)), "-PALM_THICKNESS / 2", "SHELF_SCREW_L", "join",
                               "Shanks (up through the shelf into the block)", UP, comp=comp,
                               bodies=[f.bodies.item(i) for i in range(f.bodies.count)])
            for i in range(comp.bRepBodies.count):
                b = comp.bRepBodies.item(i)
                b.name = f"{nm.split(' (')[0]} ({i + 1})"
                C.appearance(b)

    # 4 -------------------------------------------------------------- tunnels + sheaths
    with group("Sheath tunnels: 4 fingers + the thumb, and the 5 PTFE sheaths"):
        # 3D lines in their own sketch (Fusion stops reporting a sketch's 2D geometry as fully constrained once
        # it also holds 3D curves)
        s = Sketch(xy, "SK 3D lines: 5 tunnels, thumb seat axis, mount holes (end points from params)")
        paths = {}
        for d in DIGITS:
            B, R = socket_points(d)
            w = s.include(wpts[d])
            pb, pr = s.fixed_point(B), s.fixed_point(R)
            paths[d] = [s.line3d(w, pb), s.line3d(pb, pr)]
        w = s.include(wpts["thumb"])
        p1, p2, p3, p4 = (s.fixed_point(T[k]) for k in ("lead_end", "arc_end", "tip", "q"))
        l1 = s.line3d(w, p1)
        arc = s.arc3d(p1, T["arc_mid"], p2)
        l2 = s.line3d(p2, p3)
        l3 = s.line3d(p3, p4)
        paths["thumb"] = [l1, arc, l2, l3]
        paths["thumb_sheath"] = [l1, arc, l2]
        paths["seat"] = [s.line3d(s.fixed_point(T["seat0"]), s.fixed_point(T["seat1"]))]
        for k in ("a", "b"):
            paths[f"hole_{k}"] = [s.line3d(s.fixed_point(T[f"hole_{k}"][0]), s.fixed_point(T[f"hole_{k}"][1]))]
            paths[f"insert_{k}"] = [s.line3d(s.fixed_point(T[f"insert_{k}"][0]), s.fixed_point(T[f"insert_{k}"][1]))]
        paths["pocket_b"] = [s.line3d(s.fixed_point(T["pocket_b"][0]), s.fixed_point(T["pocket_b"][1]))]
        s.done()

        for d in DIGITS:
            C.pipe_path(paths[d], "SHEATH_TUNNEL_D", "cut", f"Tunnel: {d} (wrist entry -> straight -> 10 mm lead "
                        "into the block socket)", bodies=[frame])
        C.pipe_path(paths["thumb"], "SHEATH_TUNNEL_D", "cut", "Tunnel: thumb (lead, one R25 arc, straight to the "
                    "seat)", bodies=[frame])
        comp = C.component("PTFE sheath 4 × 2 (×5, wrist face to knuckles and thumb)")
        for d in DIGITS + ("thumb",):
            pth = paths["thumb_sheath"] if d == "thumb" else paths[d][:1]
            f = C.pipe_path(pth, "PTFE_LARGE_OD", "new", f"Sheath: {d}", comp=comp, wall_expr="SHEATH_WALL")
            b = f.bodies.item(0)
            b.name = f"PTFE sheath ({d})"
            C.appearance(b, PTFE_LOOK)
        # the finger sheaths head straight at their blocks, so their ends leave the wrist face on a slant: trim them
        # flat at y 0 (in the sheath component; the thumb's starts along +Y and is flat already)
        s = Sketch(comp.xZConstructionPlane, "SK Sheath trim: the wrist face outline", comp)
        w2, t2 = mm("WRIST_OUTER_W") / 2, mm("WRIST_OUTER_T") / 2
        pts, _ = s.rect((-w2, 0, -t2), (w2, 0, t2))
        s.at(pts[0], "x", "-WRIST_OUTER_W / 2")
        s.at(pts[0], "z", "-WRIST_OUTER_T / 2")
        s.at(pts[2], "x", "WRIST_OUTER_W / 2")
        s.at(pts[2], "z", "WRIST_OUTER_T / 2")
        s.done()
        fingers = [comp.bRepBodies.itemByName(f"PTFE sheath ({d})") for d in DIGITS]
        C.extrude_from(s.profiles(), "0 mm", "SHEATH_TRIM", "cut", "Trim the finger sheaths flat at the wrist face (y 0)",
                       (0, -1, 0), comp=comp, bodies=fingers)
        # their other ends are slanted too: each one meets the 10 mm sheath stub of its knuckle block (knuckle_block's
        # "PTFE sheath end", flat, starting SHEATH_STUB behind the block's rear face) and pokes up to 0.6 mm past the
        # plane where the stub starts. Trim that off so the two pieces meet end to end with no overlap.
        for d, body in zip(DIGITS, fingers):
            lo = f"{d.upper()}_REAR_Y - SHEATH_STUB"
            C.extrude_span(s.profiles(), lo, f"{lo} + SHEATH_TRIM", "cut",
                           f"Trim the {d} sheath flat where the block's stub starts", "y", comp=comp, bodies=[body])

    # 5 -------------------------------------------------------------- thumb seat
    with group("Thumb seat: cradle on the swing axis, ear b pocket, 2 insert holes + 2 inserts"):
        C.pipe_path(paths["seat"], "SEAT_D", "cut", "Seat: one cylinder on the swing axis (module boss + 0.2, "
                    "on past the hub to t 20, so the carrier's fork can swing)", bodies=[frame])
        C.pipe_path(paths["pocket_b"], "EAR_POCKET_D", "cut", "Ear b pocket: flat floor under the module's ear b "
                    "(round, along its screw)", bodies=[frame])
        for k in ("a", "b"):
            C.pipe_path(paths[f"hole_{k}"], "INSERT_HOLE_D", "cut", f"Mount insert hole {k} (along the screw)",
                        bodies=[frame])
        comp = C.component("Heat-set insert M3 × 5 (×2, thumb mount)")
        for k in ("a", "b"):
            f = C.pipe_path(paths[f"insert_{k}"], "INSERT_HOLE_D", "new", f"Insert {k}", comp=comp,
                            wall_expr="(INSERT_HOLE_D - M3_D) / 2")
            f.bodies.item(0).name = f"Insert M3 × 5 (thumb mount {k})"
            C.appearance(f.bodies.item(0), BRASS)

    print(f"thumb tunnel: bend {T['thumb_bend_deg']:.2f} deg, tip {tuple(round(c, 2) for c in T['tip'])}, "
          f"direction {tuple(round(c, 3) for c in T['socket_dir'])}")
    C.finish(f"Study hand: {NAME} rebuilt from study/simple_hand/fusion/palm_frame.py")
    return des


OWN = ("Sketch", "Extrude", "Fillet", "Loft", "Pipe")


def own_count():
    """Timeline items that belong to the frame itself (not its bought parts' components)."""
    des = C.design()
    n = 0
    names = []
    for i in range(des.timeline.count):
        it = des.timeline.item(i)
        items = [it] if not it.isGroup else [C.F.TimelineGroup.cast(it).item(j) for j in range(C.F.TimelineGroup.cast(it).count)]
        for x in items:
            e = x.entity
            comp = getattr(e, "parentComponent", None)
            if comp is not None and comp.name == C.root().name:
                n += 1
                names.append(x.name)
    print(f"own timeline items (root component): {n}")
    for nm in names:
        print("  ", nm)
    return n


def shots():
    for v, nm in (("front", "dorsal"), ("back", "palm_side"), ("iso", "iso"), ("iso_bottom", "iso_bottom"),
                  ("bottom", "wrist_face"), ("left", "thumb_side")):
        C.screenshot(f"palm_frame_{nm}.png", v)


def measure():
    """Interface check numbers: frame body cylinders (holes, tunnels at their ends), faces on y = 0, shelf tops."""
    import adsk.fusion
    des = C.design()
    fr = des.rootComponent.bRepBodies.itemByName("Palm frame")
    bb = fr.boundingBox
    print(f"frame bbox x {bb.minPoint.x * 10:.2f}..{bb.maxPoint.x * 10:.2f} y {bb.minPoint.y * 10:.2f}.."
          f"{bb.maxPoint.y * 10:.2f} z {bb.minPoint.z * 10:.2f}..{bb.maxPoint.z * 10:.2f} vol {fr.volume * 1000:.0f}")
    for i in range(fr.faces.count):
        fc = fr.faces.item(i)
        g = fc.geometry
        b = fc.boundingBox
        if g.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType:
            if C.near(b.minPoint.y * 10, 0) and C.near(b.maxPoint.y * 10, 0):
                print(f"  wrist face: x {b.minPoint.x * 10:.2f}..{b.maxPoint.x * 10:.2f} z {b.minPoint.z * 10:.2f}.."
                      f"{b.maxPoint.z * 10:.2f}, area {fc.area * 100:.1f}")
            if abs(g.normal.z - 1) < 1e-6 and C.near(b.minPoint.z * 10, -9.5):
                print(f"  shelf top z -9.5: x {b.minPoint.x * 10:.2f}..{b.maxPoint.x * 10:.2f} y "
                      f"{b.minPoint.y * 10:.2f}..{b.maxPoint.y * 10:.2f}")
    # circular edges on the wrist face and on the block rear faces
    for i in range(fr.edges.count):
        e = fr.edges.item(i)
        g = e.geometry
        if g is None or g.curveType != adsk.core.Curve3DTypes.Circle3DCurveType:
            continue
        c = g.center
        print(f"  circle d {g.radius * 20:.3f} at ({c.x * 10:.3f}, {c.y * 10:.3f}, {c.z * 10:.3f}) "
              f"normal ({g.normal.x:.3f}, {g.normal.y:.3f}, {g.normal.z:.3f})")
