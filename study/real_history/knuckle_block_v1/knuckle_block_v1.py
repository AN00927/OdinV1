"""Real-part history test: the REAL knuckle block (cad/knuckle_block_v1) rebuilt natively in Fusion.

A "mirror" script: build123d (cad/knuckle_block_v1/knuckle_block_v1.py + params/) stays the source of truth
and keeps the checks; this script rebuilds the same part in Fusion with a readable timeline, so Ahaan can
see how it is made. Re-run it after any change to the part. It writes the design `knuckle_block` in
Odinv1 / real_history / knuckle_block_v1 (a new version each run; the data file is never deleted).

Every cut of the build123d part (block_tools() there) is one Fusion feature here, named after it, so the
two can be read side by side. Nothing is simplified: teardrop holes, the shelf notch, the flexion relief,
the cord groove, the countersunk anchor seat with its drill point, the wire slot, cross hole and tunnel.

Where the numbers come from (no hand-copied values):
- params/odin_params.py values: user parameters with the same name (via _common.param).
- Constants that live only in the build123d scripts (finger_v2.py, knuckle_block_v1.py) are READ from
  those files: their top-level assignments are evaluated here (Fusion's Python has no build123d, so the
  modules can't be imported, but plain number lines can). A plain number becomes a parameter with that
  value; a value the source computes is written as a Fusion expression of other parameters (so the
  relation shows) and checked against the source's own value: if the source changes its formula, the
  run stops with a message instead of drifting silently.
- Tag [CAD] in a parameter comment = a constant of the build123d script, not of params/.

Frame = the real STEP's frame (cad/knuckle_block_v1/export/knuckle_block.step): MCP pin = X axis through
the origin, the finger points +Y, +Z = back of the hand.

Run inside Fusion through the connector with the loader in study/real_history/README.md
(mirror_all.run(["knuckle_block_v1"]), or build() here). Shared helpers: study/real_history/_mirror.py.
"""

import _common as C
import _mirror as M
from _common import Sketch, group, mm, param
from _mirror import cad, check_same, rect, within

FOLDER = "knuckle_block_v1"                   # Odinv1 / real_history / knuckle_block_v1 / knuckle_block
DESIGNS = ("knuckle_block",)
FINGER_SRC = M.cad_path("finger_v2", "finger_v2.py")
BLOCK_SRC = M.cad_path("knuckle_block_v1", "knuckle_block_v1.py")
SQ2 = M.SQ2
FV, KB = "finger_v2.py", "knuckle_block_v1.py"

# The cuts of block_tools() in knuckle_block_v1.py that this mirror makes (each feature name ends in [key]).
COVERED = {"notch", "relief", "fork_slot", "pin", "channel", "liner", "socket", "cord_groove", "anchor",
           "wire_slot", "wire_cross", "wire_tunnel", "insert_0", "insert_1"}


def sources():
    """Read the build123d constants (finger_v2.py first: knuckle_block_v1.py uses them as F.<NAME>) and stop if
    block_tools() gained or lost a cut."""
    M.load([(FV, FINGER_SRC, {}, False), (KB, BLOCK_SRC, {"F": FV}, False)])
    M.check_keys(BLOCK_SRC, "block_tools", COVERED, fstring_counts={"insert_": len(M.SRC[KB]["BLOCK_INSERTS"])})


def _parameters():
    for n in ("BLOCK_W", "BLOCK_BACK", "BLOCK_SOCKET_DEPTH", "PALM_THICKNESS", "MCP_PIN_DORSAL_OFFSET",
              "FINGER_W_BASE", "FINGER_D_BASE", "KNUCKLE_LUG_T", "LUG_SIDE_GAP", "PIN_D", "CLEAR_PIN_PRESS",
              "R_MCP", "TENDON_D", "TENDON_HOLE_EXTRA", "PTFE_SMALL_OD", "PTFE_LARGE_OD", "CLEAR_TUBE_PRESS",
              "RETURN_CORD_D"):
        param(n)
    param("SCREW_PILOT", key="M3")
    param("CSK_HEAD_D", key="M3")
    param("INSERT_HOLE", key=("M3", 0), as_name="INSERT_HOLE_D")
    param("INSERT_HOLE", key=("M3", 1), as_name="INSERT_HOLE_L")
    check_same("INSERT_HOLE_D", ("knuckle_block_v1.py", "INSERT_D"))
    check_same("INSERT_HOLE_L", ("knuckle_block_v1.py", "INSERT_L"))
    fv, kb = FV, KB
    local = C.local
    local("CUT_RUNOUT", "1 mm", "cuts run 1 mm past the face they open onto (the build123d tools use +-1)",
          tag="CAD")
    # finger_v2 values the block shares with the finger links
    cad("R_LUG_BASE", (fv, "R_LUG_BASE"), "round front end of the fork lugs (radius about the pin)")
    cad("R_TONGUE1", (fv, "R_TONGUE1"), "round end of the proximal link's tongue")
    cad("SLOT_BACK", (fv, "SLOT_BACK"), "fork slot wall this far behind the tongue's round end")
    cad("TONGUE_W", (fv, "TONGUE_W"), "the finger's tongue: base width minus two lugs and two side gaps",
        "FINGER_W_BASE - 2 * KNUCKLE_LUG_T - 2 * LUG_SIDE_GAP")
    cad("SLOT_W", (fv, "SLOT_W"), "fork slot width: the tongue + a side gap each side", "TONGUE_W + 2 * LUG_SIDE_GAP")
    cad("PIN_PRESS", (fv, "PIN_PRESS"), "dowel hole in the fork lugs (pin held)", "PIN_D + CLEAR_PIN_PRESS")
    cad("CH", (fv, "CH"), "tendon channel: coupon hole size + 0.3 for a long channel",
        "TENDON_D + TENDON_HOLE_EXTRA + 0.3 mm")
    cad("LINER_D", (fv, "LINER_D"), "bore for the 1 x 2 PTFE liner stub", "PTFE_SMALL_OD + CLEAR_TUBE_PRESS")
    cad("LINER_L", (fv, "LINER_L"), "liner stub length")
    cad("CORD_W", (fv, "CORD_W"), "return-cord groove width", "RETURN_CORD_D + 0.4 mm")
    cad("CORD_DEPTH", (fv, "CORD_DEPTH"), "return-cord groove depth", "RETURN_CORD_D + 0.2 mm")
    cad("Z_TOP", (fv, "Z_TOP"), "the finger's back face height at the MCP (pin frame)",
        "-MCP_PIN_DORSAL_OFFSET + FINGER_D_BASE / 2")
    cad("RELIEF_MCP_Y", (fv, "RELIEF_MCP_Y"), "flexion relief: palm side cut away from here forward",
        "-(FINGER_D_BASE / 2 + MCP_PIN_DORSAL_OFFSET + 0.9 mm)")
    cad("RELIEF_Z_MCP", (fv, "RELIEF_Z_MCP"), "flexion relief roof: 0.1 above the lug circle (rule 10a)",
        "-(R_LUG_BASE - 0.1 mm)")
    cad("TD_CAP", (fv, "TD_CAP"), "teardrop holes: the 45 deg point is cut flat at TD_CAP x radius from the axis",
        unit="")
    cad("SEAT_BELOW_FLOOR", (fv, "SEAT_BELOW_FLOOR"), "countersunk seat starts this far below the groove floor")
    cad("SEAT_EXTRA_R", (fv, "SEAT_EXTRA_R"), "seat opens to the head radius + this")
    cad("PILOT_BELOW_TIP", (fv, "PILOT_BELOW_TIP"), "pilot runs this far past the screw tip")
    # knuckle_block_v1 interface and features
    cad("Z_HI", (kb, "Z_HI"), "block back face, flush with the back of the palm",
        "PALM_THICKNESS / 2 - MCP_PIN_DORSAL_OFFSET")
    cad("Z_LO", (kb, "Z_LO"), "block palm face, flush with the palm side", "-PALM_THICKNESS / 2 - MCP_PIN_DORSAL_OFFSET")
    cad("SHELF_T", (kb, "SHELF_T"), "palm frame shelf under the block's rear")
    cad("Z_NOTCH", (kb, "Z_NOTCH"), "block underside where it sits on the shelf", "Z_LO + SHELF_T")
    cad("Y_NOTCH", (kb, "Y_NOTCH"), "shelf notch runs from the rear face to here", "-(LINER_L - RELIEF_MCP_Y) - 1 mm")
    cad("Z_T", (kb, "Z_T"), "tendon line", "-R_MCP")
    cad("SOCKET_D", (kb, "SOCKET_D"), "finger sheath socket", "PTFE_LARGE_OD + CLEAR_TUBE_PRESS")
    cad("Y_SOCKET_FLOOR", (kb, "Y_SOCKET_FLOOR"), "the sheath stops on this floor", "-BLOCK_BACK + BLOCK_SOCKET_DEPTH")
    cad("Y_ANCHOR", (kb, "Y_ANCHOR"), "MCP return-cord anchor screw (M3, vertical, from the back)")
    cad("Z_CORD", (kb, "Z_CORD"), "cord groove floor (= finger_v2's MCP lane)", "Z_TOP - CORD_DEPTH")
    cad("INSERT_X", (kb, "BLOCK_INSERTS", 1, 0), "heat-set inserts this far each side of the centre line")
    cad("INSERT_Y", (kb, "BLOCK_INSERTS", 1, 1), "heat-set inserts' y")
    ins = M.SRC[kb]["BLOCK_INSERTS"]
    if tuple(ins[0]) != (-ins[1][0], ins[1][1]):
        raise ValueError("BLOCK_INSERTS is no longer a mirrored pair: update this mirror")
    cad("WIRE_X", (kb, "WIRE_PORT", 0), "sensor-wire tunnel x")
    cad("WIRE_Z", (kb, "WIRE_PORT", 1), "sensor-wire tunnel height")
    cad("WIRE_D", (kb, "WIRE_PORT", 2), "sensor-wire tunnel diameter")
    cad("WIRE_Y0", (kb, "WIRE_Y0"), "the wire tunnel starts at a cross slot here")
    cad("GROOVE_FRONT", (kb, "GROOVE_FRONT"), "the cord groove runs from the anchor to here")
    cad("ANCHOR_SCREW_L", (kb, "ANCHOR_SCREW_L"), "M3 x 6 countersunk anchor screw, overall length")
    cad("ANCHOR_PILOT_R", (kb, "ANCHOR_PILOT_R"), "anchor pilot radius", "SCREW_PILOT_M3 / 2")
    cad("ANCHOR_HEAD_R", (kb, "ANCHOR_HEAD_R"), "anchor head radius", "CSK_HEAD_D_M3 / 2")
    cad("ANCHOR_SEAT_R", (kb, "ANCHOR_SEAT_R"), "seat top radius, then straight up", "ANCHOR_HEAD_R + SEAT_EXTRA_R")
    cad("Z_ANCHOR_SEAT", (kb, "Z_ANCHOR_SEAT"), "seat cone bottom (at the pilot radius)", "Z_CORD - SEAT_BELOW_FLOOR")
    cad("Z_ANCHOR_HEAD", (kb, "Z_ANCHOR_HEAD"), "head top when fully seated",
        "Z_ANCHOR_SEAT + ANCHOR_HEAD_R - ANCHOR_PILOT_R")
    cad("Z_ANCHOR_PILOT", (kb, "Z_ANCHOR_PILOT"), "straight pilot ends here, then a 45 deg drill point",
        "Z_ANCHOR_HEAD - ANCHOR_SCREW_L - PILOT_BELOW_TIP")
    # sizes written inline in block_tools() / fork_slot() / block_profile() (not module constants)
    local("BEVEL_ANGLE", "45 deg", "knuckle_block_v1.py block_profile(): 45 deg chamfer from the lug circle up to "
          "the back face, tangent to the circle (so the block prints on its back)", unit="deg", tag="CAD")
    local("SLOT_Y0", "-(R_TONGUE1 + SLOT_BACK)", "finger_v2.py fork_slot(): the slot wall (the heel stops on it)",
          tag="CAD")
    local("SLOT_LEN", "30 mm", "finger_v2.py fork_slot(): slot length forward from its wall (runs out)", tag="CAD")
    local("RELIEF_FRONT", "8 mm", "knuckle_block_v1.py block_tools() 'relief': box front (runs out)", tag="CAD")
    local("RELIEF_LOW", "-40 mm", "knuckle_block_v1.py block_tools() 'relief': box bottom (runs out)", tag="CAD")
    local("CH_INTO_SOCKET", "0.5 mm", "knuckle_block_v1.py 'channel': runs 0.5 into the socket", tag="CAD")
    local("CH_INTO_SLOT", "1 mm", "knuckle_block_v1.py 'channel': starts 1 in front of the slot wall", tag="CAD")
    local("WIRE_SLOT_INSET", "0.2 mm", "knuckle_block_v1.py 'wire_slot': 0.2 inside the cross hole's diameter",
          tag="CAD")
    local("WIRE_CROSS_RUN", "0.5 mm", "knuckle_block_v1.py 'wire_cross': runs 0.5 past x 0 into the groove",
          tag="CAD")
    local("INSERT_SINK", "0.01 mm", "knuckle_block_v1.py 'insert_i': the hole is placed 0.01 low (run-in)",
          tag="CAD")


# ------------------------------------------------------------------ teardrop holes
def teardrop(s, h, center, d_expr, at=None):
    """Teardrop hole with its 45 deg point toward -Z (the block prints on its back), cap TD_CAP x radius."""
    return M.teardrop(s, h, center, d_expr, at=at, roof=-1, angle="BEVEL_ANGLE")


# ------------------------------------------------------------------ the build
def build(name="knuckle_block"):
    """Rebuild the design and save a new version (about 10 s)."""
    sources()
    return M.build(FOLDER, name, make,
                   "Real knuckle_block_v1 mirrored from build123d (study/real_history/knuckle_block_v1)")


def make(skip=(), body_name="Knuckle block v1"):
    """Draw the knuckle block's timeline in the open design. skip = block_tools() keys left out: only "insert_0"
    (the index block variant, study/real_history/palm_frame_v1, has no thumb-side insert hole). With the defaults
    this is the knuckle_block design exactly."""
    if set(skip) - {"insert_0"}:
        raise ValueError(f"make(skip={sorted(skip)}): only insert_0 can be left out")
    rt = C.root()
    yz, xy, xz = rt.yZConstructionPlane, rt.xYConstructionPlane, rt.xZConstructionPlane
    _parameters()
    r = mm("R_LUG_BASE")
    t = r / SQ2
    zhi, zlo, bb = mm("Z_HI"), mm("Z_LO"), mm("BLOCK_BACK")

    # 1 ------------------------------------------------------------------ body
    with group("Body: side profile (box behind the pin, lug circle, 45° knuckle bevel)  [block_profile]"):
        s = Sketch(yz, "SK Side profile")
        A, B, Cc, D = (s.point(p) for p in ((0, -bb, zhi), (0, -bb, zlo), (0, 0, zlo), (0, 0, -r)))
        I = s.point((0, 2 * t - zhi, zhi))
        s.line(A, B)
        s.line(B, Cc)
        cd = s.line(Cc, D)
        arc = s.arc3(D, (0, r, 0), (0, t, t))
        end = arc.endSketchPoint if s._coord(arc.endSketchPoint, "z") > 0 else arc.startSketchPoint
        hi = s.line(end, I)
        ia = s.line(I, A)
        s.coincident(arc.centerSketchPoint, s.o)
        s.tangent(arc, hi)
        s.radius(arc, "R_LUG_BASE")
        s.angle(hi, ia, "BEVEL_ANGLE", (0, 2 * t - zhi - 3, zhi - 1))
        s.at(A, "y", "-BLOCK_BACK")
        s.at(A, "z", "Z_HI")
        s.at(B, "z", "Z_LO")
        s.at(Cc, "y", "0 mm")
        s.done()
        f = C.extrude_sym(s.profiles(), "BLOCK_W", "new", "Block body [block_profile]")
        f.bodies.item(0).name = body_name

    # 2 ------------------------------------------------------------------ outer form cuts
    with group("Seat on the frame shelf: notch under the rear  [notch]"):
        s = Sketch(yz, "SK Shelf notch")
        rect(s, ("y", "z"), {"y": "-BLOCK_BACK - CUT_RUNOUT", "z": "Z_LO - CUT_RUNOUT"},
             {"y": "Y_NOTCH", "z": "Z_NOTCH"})
        s.done()
        C.extrude_through(s.profiles(), "cut", "Shelf notch [notch]")
    with group("Flexion relief: room for the finger's palm corner at 90°  [relief]"):
        s = Sketch(yz, "SK Flexion relief")
        rect(s, ("y", "z"), {"y": "RELIEF_MCP_Y", "z": "RELIEF_LOW"}, {"y": "RELIEF_FRONT", "z": "RELIEF_Z_MCP"})
        s.done()
        C.extrude_through(s.profiles(), "cut", "Flexion relief [relief]")

    # 3 ------------------------------------------------------------------ MCP joint
    with group("MCP joint: fork slot + Ø3 dowel hole (teardrop)  [fork_slot, pin]"):
        s = Sketch(xy, "SK Fork slot (top view)")
        rect(s, ("x", "y"), {"x": "-SLOT_W / 2", "y": "SLOT_Y0"}, {"x": "SLOT_W / 2", "y": "SLOT_Y0 + SLOT_LEN"})
        s.done()
        C.extrude_through(s.profiles(), "cut", "Fork slot (the finger's tongue turns in it) [fork_slot]")
        s = Sketch(yz, "SK Dowel hole (teardrop)")
        teardrop(s, "y", (0.0, 0.0), "PIN_PRESS", at=s.o)
        s.done()
        C.extrude_through(s.profiles(), "cut", "Dowel hole Ø3, pressed in both lugs [pin]")

    # 4 ------------------------------------------------------------------ tendon path
    with group("Tendon path: sheath socket, liner bore, tendon channel (teardrops on the tendon line)  "
               "[socket, liner, channel]"):
        s = Sketch(xz, "SK Tendon path (rear view): socket, liner, channel")
        zt = mm("Z_T")
        a1 = teardrop(s, "x", (0.0, zt), "SOCKET_D", at=("0 mm", "Z_T"))
        teardrop(s, "x", (0.0, zt), "LINER_D", at=a1.centerSketchPoint)
        teardrop(s, "x", (0.0, zt), "CH", at=a1.centerSketchPoint)
        s.done()
        C.extrude_span(s.profiles(within("SOCKET_D")), "-BLOCK_BACK - CUT_RUNOUT", "Y_SOCKET_FLOOR", "cut",
                       "Sheath socket Ø4.05 (the sheath stops on its floor) [socket]", "y")
        C.extrude_span(s.profiles(within("LINER_D")), "RELIEF_MCP_Y - LINER_L", "RELIEF_MCP_Y", "cut",
                       "PTFE liner bore [liner]", "y")
        C.extrude_span(s.profiles(within("CH")), "Y_SOCKET_FLOOR - CH_INTO_SOCKET", "SLOT_Y0 + CH_INTO_SLOT", "cut",
                       "Tendon channel [channel]", "y")

    # 5 ------------------------------------------------------------------ return cord anchor
    with group("Return-cord anchor: cord groove + M3 countersunk seat, pilot and drill point  "
               "[cord_groove, anchor]"):
        s = Sketch(xy, "SK Cord groove (top view)")
        rect(s, ("x", "y"), {"x": "-CORD_W / 2", "y": "Y_ANCHOR"}, {"x": "CORD_W / 2", "y": "GROOVE_FRONT"})
        s.done()
        C.extrude_span(s.profiles(), "Z_CORD", "Z_HI + CUT_RUNOUT", "cut", "Cord groove [cord_groove]", "z")
        s = Sketch(yz, "SK Anchor half section (revolved about the screw axis)")
        ya, rp, rs = mm("Y_ANCHOR"), mm("ANCHOR_PILOT_R"), mm("ANCHOR_SEAT_R")
        zp, zs, ztop = mm("Z_ANCHOR_PILOT"), mm("Z_ANCHOR_SEAT"), mm("Z_HI + CUT_RUNOUT")
        pa = s.point((0, ya, zp - rp))
        pb = s.point((0, ya + rp, zp))
        pc = s.point((0, ya + rp, zs))
        pd = s.point((0, ya + rs, zs + rs - rp))
        pe = s.point((0, ya + rs, ztop))
        pg = s.point((0, ya, ztop))
        s.line(pa, pb)
        s.line(pb, pc)
        s.line(pc, pd)
        s.line(pd, pe)
        s.line(pe, pg)
        axis = s.line(pg, pa)
        s.at(pa, "y", "Y_ANCHOR")
        s.at(pa, "z", "Z_ANCHOR_PILOT - ANCHOR_PILOT_R")
        s.dist(pa, pb, "y", "ANCHOR_PILOT_R")
        s.at(pb, "z", "Z_ANCHOR_PILOT")
        s.at(pc, "z", "Z_ANCHOR_SEAT")
        s.dist(pa, pd, "y", "ANCHOR_SEAT_R")
        s.dist(pc, pd, "z", "ANCHOR_SEAT_R - ANCHOR_PILOT_R")
        s.at(pe, "z", "Z_HI + CUT_RUNOUT")
        s.done()
        C.revolve(s.profiles(), axis, "cut", "Anchor: M3 countersunk seat, pilot, drill point [anchor]")

    # 6 ------------------------------------------------------------------ sensor wire port
    with group("Sensor wire port: cross slot from the groove, cross hole, tunnel to the rear face  "
               "[wire_slot, wire_cross, wire_tunnel]"):
        s = Sketch(xy, "SK Wire slot (top view)")
        rect(s, ("x", "y"), {"x": "0 mm", "y": "WIRE_Y0 - WIRE_D / 2 + WIRE_SLOT_INSET"},
             {"x": "WIRE_X + WIRE_D / 2 - WIRE_SLOT_INSET", "y": "WIRE_Y0 + WIRE_D / 2 - WIRE_SLOT_INSET"})
        s.done()
        C.extrude_span(s.profiles(), "WIRE_Z", "Z_HI + CUT_RUNOUT", "cut", "Wire slot [wire_slot]", "z")
        s = Sketch(yz, "SK Wire cross hole (teardrop, side view)")
        teardrop(s, "y", (mm("WIRE_Y0"), mm("WIRE_Z")), "WIRE_D", at=("WIRE_Y0", "WIRE_Z"))
        s.done()
        C.extrude_span(s.profiles(), "-WIRE_CROSS_RUN", "WIRE_X", "cut", "Wire cross hole [wire_cross]", "x")
        s = Sketch(xz, "SK Wire tunnel (teardrop, rear view)")
        teardrop(s, "x", (mm("WIRE_X"), mm("WIRE_Z")), "WIRE_D", at=("WIRE_X", "WIRE_Z"))
        s.done()
        C.extrude_span(s.profiles(), "-BLOCK_BACK - CUT_RUNOUT", "WIRE_Y0", "cut",
                       "Wire tunnel to the rear face [wire_tunnel]", "y")

    # 7 ------------------------------------------------------------------ shelf screws
    if "insert_0" in skip:
        with group("Shelf screw: 1 × M3 heat-set insert hole from the notch face (no insert_0 on the thumb side)  "
                   "[insert_1]"):
            s = Sketch(xy, "SK Insert hole (top view)")
            x, y = mm("INSERT_X"), mm("INSERT_Y")
            p1 = s.point((x, y, 0))
            s.at(p1, "x", "INSERT_X")
            s.at(p1, "y", "INSERT_Y")
            s.circle(p1, "INSERT_HOLE_D")
            s.done()
            C.extrude_span(s.profiles(), "Z_NOTCH - INSERT_SINK", "Z_NOTCH + INSERT_HOLE_L - INSERT_SINK", "cut",
                           "Insert hole M3 [insert_1]", "z")
    else:
        with group("Shelf screws: 2 × M3 heat-set insert holes from the notch face  [insert_0, insert_1]"):
            s = Sketch(xy, "SK Insert holes (top view)")
            x, y = mm("INSERT_X"), mm("INSERT_Y")
            p0, p1 = s.point((-x, y, 0)), s.point((x, y, 0))
            s.at(p0, "x", "-INSERT_X")
            s.at(p0, "y", "INSERT_Y")
            s.at(p1, "x", "INSERT_X")
            s.align(p0, p1, "x")
            s.circle(p0, "INSERT_HOLE_D")
            s.circle(p1, "INSERT_HOLE_D")
            s.done()
            C.extrude_span(s.profiles(), "Z_NOTCH - INSERT_SINK", "Z_NOTCH + INSERT_HOLE_L - INSERT_SINK", "cut",
                           "Insert holes M3 [insert_0, insert_1]", "z")

    C.own_count(verbose=False)


# ------------------------------------------------------------------ checks, export, pictures
def open_saved(name="knuckle_block"):
    return M.open_saved(FOLDER, name)


def shots(name="knuckle_block"):
    M.shots(name, ("iso", "front", "right", "iso_bottom"))
