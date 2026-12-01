"""Study hand: the forearm LAYOUT behind the wrist collar (level 1: blocks and cylinders only).  LAYOUT ONLY, PROVISIONAL.

Runs inside Fusion through the connector (loader in study/simple_hand/README.md; import and reload wrist_collar
after _common, because the shell's first outline is the collar's bay-end outline). Builds the design `forearm_layout` in
Odinv1/study_hand. Real models: cad/forearm_layout_v0 (forearm_layout_v0.py, export/forearm_layout_v0_assembly.step),
cad/drive_v0 (motor and spool sizes), cad/battery_cradle_v1 (cells). Study sheet: study/simple_hand/forearm_layout.md.

PROVISIONAL: no motor has been measured (T0) and the forearm's thickness at y -115 and -230 is assumed
(FOREARM_STATIONS: 0.80 / 0.85 x the measured width; Q14). Every size that is not measured is tagged [PROVISIONAL],
[DEFAULT] or [DERIVED] in its parameter comment. The group names say "provisional".

Frame = the hand frame (D-024) like forearm_layout_v0's STEP: +X toward the little finger, +Y toward the fingertips,
+Z the back of the hand, the wrist plane at y = 0. The layout starts where the wrist collar ends (the bay end,
y = WRIST_BAY_END = -47) and runs to the stand face at y = -230. One component per element, one timeline group each:
    shell envelope      3 station outlines (y -47, -115, -230), one loft, shelled to 2.5 walls
    drive cartridge     one block y -47 .. -96 with the 5 drive slots cut through it
    motors and spools   5 motor + encoder blocks and 5 spool cylinders (drive_v0 sizes), in the slots
    battery cells       2 x 18650 (cylinders)
    boards              the power board and the logic board (blocks)
    end cap             a block filling the shell's end, y -218 .. -230
The real layout has more (firewall, covers, hatch, tendon hardware, panel parts, wiring, the stand plate): the sheet
lists what was left out.
"""

import adsk.core

import _common as C
import wrist_collar
from _common import Sketch, group, local, mm, param

NAME = "forearm_layout"
PROV = "provisional"


# ------------------------------------------------------------------ parameters
def _parameters():
    wrist_collar.outside_params()      # stations 1 and 2, the bay-end outline (BAY_END_W / _T / _R), the wall, the split
    param("FOREARM_STATIONS", key=(3, 0), as_name="ST3_Y")
    param("FOREARM_STATIONS", key=(3, 1), as_name="ST3_W")
    param("FOREARM_STATIONS", key=(3, 2), as_name="ST3_T")
    param("END_CAP_T")
    local("ST2_R", "FOREARM_CORNER_FRAC * ST2_T", "outline corner radius at y -115 (the forearm's rule)")
    local("ST3_R", "FOREARM_CORNER_FRAC * ST3_T", "outline corner radius at the stand face, y -230")
    # end cap: fills the shell's inside from y -218 to the stand face (the real cap is pocketed; here a plain block)
    local("CAP_FRONT_Y", "ST3_Y + END_CAP_T", "front face of the end cap: END_CAP_T short of the stand face")
    local("CAP_F", "(ST2_Y - CAP_FRONT_Y) / (ST2_Y - ST3_Y)", "the cap's front lies this fraction of the way from the "
          "-115 station to the -230 one", unit="")
    local("CAP_OUT_W", "ST2_W + (ST3_W - ST2_W) * CAP_F", "outside width at the cap's front face")
    local("CAP_OUT_T", "ST2_T + (ST3_T - ST2_T) * CAP_F", "outside thickness at the cap's front face")
    local("CAP_CLEAR", "0.3 mm", "air between the cap block and the shell's inside: the shell's loft is smooth, so its "
          "inside is up to 0.3 mm narrower per side than the straight line the block is sized from")
    local("CAP_W", "CAP_OUT_W - 2 * SHELL_WALL - 2 * CAP_CLEAR", "the block's width: the shell's inside at its front face "
          "less the air (the inside only widens toward the stand face)")
    local("CAP_H", "CAP_OUT_T - 2 * SHELL_WALL - 2 * CAP_CLEAR", "the block's thickness (inside, less the air)")
    local("CAP_R", "FOREARM_CORNER_FRAC * CAP_OUT_T - SHELL_WALL - CAP_CLEAR", "the block's corner radius (the inside's, "
          "less the air)")
    # drive slots, motors, spools (cad/drive_v0 and forearm_layout_v0)
    for i in range(3):
        param("DRIVE_Y", key=i, as_name=f"DRIVE_Y{i + 1}")
    param("DRIVE_LAYER_Z")
    param("N20", key="body_w", as_name="MOTOR_W")
    param("N20", key="body_h", as_name="MOTOR_H")
    param("N20", key="gearbox_len", as_name="GEARBOX_L")
    param("N20", key="motor_len", as_name="MOTOR_L")
    param("N20", key="encoder_len", as_name="ENCODER_L")
    param("N20", key="cable_exit", as_name="CABLE_EXIT")
    param("BEARING_683", key="B", as_name="BEARING_B")
    local("SPOOL_FLANGE_D", "11 mm", "drive_v0.py FLANGE_D: the spool's flange (its largest diameter)", tag="DEFAULT")
    local("SPOOL_X0", "3 mm", "drive_v0.py SPOOL_X0: the spool starts this far from the gearbox face (face plate 2.5 + "
          "0.5)")
    local("SPOOL_END", "15.1 mm", "drive_v0.py make_spool: the spool's hub end, from the gearbox face")
    local("PILLAR_GAP", "1 mm", "drive_v0.py PILLAR_GAP: spool end to the bearing pillar")
    local("PILLAR_PLATE_T", "BEARING_B + 2 mm", "drive_v0.py: the bearing plate is the bearing's width + 2")
    local("MOTOR_TOTAL_L", "GEARBOX_L + MOTOR_L + ENCODER_L + CABLE_EXIT",
          "motor block: gearbox + can + encoder + room for its plug (from the gearbox face back)")
    local("DRIVE_X_MAX", "SPOOL_END + PILLAR_GAP + PILLAR_PLATE_T",
          "outer face of the bearing plate, from the gearbox face")
    local("DRIVE_OFF", "(MOTOR_TOTAL_L - DRIVE_X_MAX) / 2",
          "each drive's gearbox face sits this far from the centre line, so the whole drive is centred (layout's OFF)")
    local("CART_HALF_W", "(MOTOR_TOTAL_L + DRIVE_X_MAX) / 2", "half the cartridge's width: the drive's span")
    local("PLATE_REACH", "6 mm", "forearm_layout_v0.py: the cartridge's plates reach 6 above each layer's axis")
    local("RAIL_T", "2 mm", "forearm_layout_v0.py: the rails on top of the plates")
    local("CART_HALF_H", "DRIVE_LAYER_Z + PLATE_REACH + RAIL_T", "half the cartridge's height (the rails' top)")
    local("RIB_HALF", "7 mm", "forearm_layout_v0.py RIB_HALF: half the depth of a drive's rib")
    local("CART_REAR_GAP", "0.5 mm", "forearm_layout_v0.py: air between the last drive's rib and the rear plate")
    local("REAR_PLATE_T", "2 mm", "forearm_layout_v0.py: the cartridge's rear plate")
    local("CART_REAR_Y", "DRIVE_Y3 - RIB_HALF - CART_REAR_GAP - REAR_PLATE_T", "the cartridge's rear face")
    local("SLOT_Y", "MOTOR_W + 1 mm", "a drive slot's width along Y: the motor's 12 + 0.5 each side")
    local("SLOT_H", "SPOOL_FLANGE_D + 1 mm", "a drive slot's height: the spool's flange + 0.5 each side")
    # battery cells (cad/battery_cradle_v1, forearm_layout_v0)
    param("CELL_18650", key="d", as_name="CELL_D")
    param("CELL_18650", key="L", as_name="CELL_L")
    param("CELL_18650", key="contact", as_name="CELL_CONTACT")
    param("CELL_PITCH")
    param("CRADLE_AXIS_Z")
    param("CRADLE_Y", key=0, as_name="CRADLE_Y0")
    local("CELL_END_GAP", "1.5 mm", "forearm_layout_v0.py: the tray's end wall in front of the cells' contacts",
          tag="DEFAULT")
    local("CELL_Y0", "CRADLE_Y0 - CELL_END_GAP - CELL_CONTACT", "front end of a cell: behind the tray's front face, "
          "its end wall and the contact")
    local("CELL_Y1", "CELL_Y0 - CELL_L", "rear end of a cell")
    # boards (estimates from listings: forearm_layout_v0.py)
    local("POWER_BOARD_W", "50 mm", "forearm_layout_v0.py POWER_BOARD: 5 x DRV8833 + INA226 + plugs; estimate", tag="DEFAULT")
    local("POWER_BOARD_L", "38 mm", "forearm_layout_v0.py POWER_BOARD (along the forearm); estimate", tag="DEFAULT")
    local("LOGIC_BOARD_W", "50 mm", "forearm_layout_v0.py LOGIC_BOARD: ESP32-S3 board + mux + regulators + plugs; estimate",
          tag="DEFAULT")
    local("LOGIC_BOARD_L", "68 mm", "forearm_layout_v0.py LOGIC_BOARD (along the forearm); estimate", tag="DEFAULT")
    local("BOARD_STACK", "18 mm", "forearm_layout_v0.py BOARD_STACK: perfboard + headers + plug-in module + solder tails",
          tag="DEFAULT")
    local("BOARD_GAP_Y", "2 mm", "forearm_layout_v0.py: air between the two boards", tag="DEFAULT")
    local("BOARD_FLOOR_GAP", "2 mm", "forearm_layout_v0.py: the boards stand this far above the shell's inside floor",
          tag="DEFAULT")
    local("BOARD_SHELL_T", "ST1_T + (ST2_T - ST1_T) * (ST1_Y - CRADLE_Y0) / (ST1_Y - ST2_Y)",
          "shell thickness at the boards' front (y = the cradle's front): the shell is thinnest there")
    local("BOARD_Z0", "-(BOARD_SHELL_T / 2 - SHELL_WALL) + BOARD_FLOOR_GAP", "the boards' underside")
    local("POWER_Y1", "CRADLE_Y0 - POWER_BOARD_L", "rear end of the power board")
    local("LOGIC_Y0", "POWER_Y1 - BOARD_GAP_Y", "front end of the logic board")
    local("LOGIC_Y1", "LOGIC_Y0 - LOGIC_BOARD_L", "rear end of the logic board")
    local("CUT_RUNOUT_X", "CART_HALF_W + CUT_RUNOUT", "the slot cuts run this far each side of the centre line, past "
          "the cartridge's faces")


# ------------------------------------------------------------------ the five drives
def drives():
    """[(digit, label, layer, slot, side)]: the drive map from params (DRIVE_SLOTS; side +1 = the spool toward +X)."""
    out = []
    for digit, (layer, slot, s) in C.P.DRIVE_SLOTS.items():
        out.append((digit, ("D" if layer > 0 else "P") + str(slot + 1), layer, slot, s * C.P.RADIAL))
    return out


def _y(slot):
    return f"DRIVE_Y{slot + 1}"


def _z(layer):
    return "DRIVE_LAYER_Z" if layer > 0 else "-DRIVE_LAYER_Z"


def _rects(s, specs):
    """Rectangles in a YZ sketch, one per spec (ylo, yhi, zlo, zhi expressions). A coordinate an earlier rectangle
    already dimensioned is aligned to it instead (a second dimension to the same y or z over-constrains)."""
    done = {}
    for ylo, yhi, zlo, zhi in specs:
        v = [mm(e) for e in (ylo, yhi, zlo, zhi)]
        pts, _ = s.rect((0, v[0], v[2]), (0, v[1], v[3]))
        for pt, axis, e, val in ((pts[0], "y", ylo, v[0]), (pts[2], "y", yhi, v[1]),
                                 (pts[0], "z", zlo, v[2]), (pts[2], "z", zhi, v[3])):
            key = (axis, round(val, 4))
            if key in done:
                s.align(done[key], pt, "z" if axis == "y" else "y")
            else:
                s.at(pt, axis, e)
                done[key] = pt


def _circles(s, specs, d_expr):
    """Circles in a sketch, one per (a_expr, b_expr, plane axes) centre; shared coordinates aligned like _rects."""
    done = {}
    for ae, be, axes in specs:
        va, vb = mm(ae), mm(be)
        pos = [0.0, 0.0, 0.0]
        pos["xyz".index(axes[0])], pos["xyz".index(axes[1])] = va, vb
        c = s.point(tuple(pos))
        for axis, e, val in ((axes[0], ae, va), (axes[1], be, vb)):
            key = (axis, round(val, 4))
            if key in done:
                s.align(done[key], c, axes[1] if axis == axes[0] else axes[0])
            else:
                s.at(c, axis, e)
                done[key] = c
        s.circle(c, d_expr)


def _centre_yz(body):
    bb = body.boundingBox
    return (bb.minPoint.y + bb.maxPoint.y) * 5.0, (bb.minPoint.z + bb.maxPoint.z) * 5.0


def _name_by_drive(feature, prefix, comp):
    """Name each body a feature made after the drive whose slot it sits in; return {label: body}."""
    out = {}
    for i in range(feature.bodies.count):
        b = feature.bodies.item(i)
        cy, cz = _centre_yz(b)
        for digit, label, layer, slot, side in drives():
            if abs(cy - mm(_y(slot))) < 1.0 and abs(cz - mm(_z(layer))) < 1.0:
                b.name = f"{prefix} {label} ({digit})"
                out[label] = b
    if len(out) != feature.bodies.count:
        raise RuntimeError(f"{prefix}: could not match every body to a drive")
    return out


def _on_side(side):
    """Profile filter for a YZ sketch: the profile's centre lies on a drive whose spool is on `side`."""
    spots = [(mm(_y(slot)), mm(_z(layer))) for digit, label, layer, slot, sd in drives() if sd == side]

    def test(pr):
        _, cy, cz = C.profile_centroid(pr)
        return any(abs(cy - y) < 1.0 and abs(cz - z) < 1.0 for y, z in spots)
    return test


# ------------------------------------------------------------------ build
def build():
    des = C.open_or_create(NAME)
    rt = C.root()
    _parameters()

    # 1 -------------------------------------------------------------- shell envelope
    with group("Shell envelope (provisional: the thickness at y -115 and -230 is assumed, Q14): 3 station outlines "
               "lofted, shelled to 2.5 walls"):
        comp = C.component("Shell envelope (provisional)")
        secs = []
        for yname, wn, tn, rn, plane_name in (("WRIST_BAY_END", "BAY_END_W", "BAY_END_T", "BAY_END_R", "bay end (y -47)"),
                                              ("ST2_Y", "ST2_W", "ST2_T", "ST2_R", "mid station (y -115)"),
                                              ("ST3_Y", "ST3_W", "ST3_T", "ST3_R", "stand face (y -230)")):
            pl = C.plane_at("y", yname, f"Plane: {plane_name}", comp=comp)
            s = Sketch(pl, f"SK Outline at the {plane_name}", comp)
            s.rounded_rect(("x", "z"), mm(yname), wn, tn, rn)
            s.done()
            secs.append(s.sk.profiles.item(0))
        f = C.loft_join(secs, "new", "Loft through the 3 station outlines (the forearm's outside)", comp=comp)
        shell_body = f.bodies.item(0)
        shell_body.name = "Shell envelope (provisional)"
        C.shell_in(shell_body, C.y_end_faces(shell_body, (mm("WRIST_BAY_END"), mm("ST3_Y"))), "SHELL_WALL",
                   "Shell: 2.5 walls, open at both ends", comp=comp)
        shell_body.opacity = 0.25

    # 2 -------------------------------------------------------------- drive cartridge with its 5 slots
    with group("Drive cartridge (provisional): one block with the 5 drive slots cut through it"):
        comp = C.component("Drive cartridge (provisional)")
        s = Sketch(comp.xZConstructionPlane, "SK Cartridge outline (end view)", comp)
        pts, _ = s.rect((-mm("CART_HALF_W"), 0, -mm("CART_HALF_H")), (mm("CART_HALF_W"), 0, mm("CART_HALF_H")))
        s.at(pts[0], "x", "-CART_HALF_W")
        s.at(pts[0], "z", "-CART_HALF_H")
        s.at(pts[2], "x", "CART_HALF_W")
        s.at(pts[2], "z", "CART_HALF_H")
        s.done()
        f = C.extrude_span(s.profiles(), "CART_REAR_Y", "WRIST_BAY_END", "new",
                           "Cartridge block (the comb plate at y -47 to the rear plate at y -96)", "y", comp=comp)
        cart = f.bodies.item(0)
        cart.name = "Drive cartridge (provisional)"
        s = Sketch(comp.yZConstructionPlane, "SK Drive slots (5 windows, side view)", comp)
        _rects(s, [(f"{_y(slot)} - SLOT_Y / 2", f"{_y(slot)} + SLOT_Y / 2", f"{_z(layer)} - SLOT_H / 2",
                    f"{_z(layer)} + SLOT_H / 2") for digit, label, layer, slot, side in drives()])
        s.done()
        C.extrude_span(s.profiles(), "-CUT_RUNOUT_X", "CUT_RUNOUT_X", "cut",
                       "5 drive slots (each motor and spool lies in one), cut across the whole cartridge", "x",
                       comp=comp, bodies=[cart])

    # 3 -------------------------------------------------------------- motors and spools
    with group("Motors and spools (provisional: the N20 motor sizes are typical, not measured, T0): 5 + 5"):
        comp = C.component("Motors and spools (provisional)")
        s = Sketch(comp.yZConstructionPlane, "SK Motor blocks (12 x 10, one per drive)", comp)
        _rects(s, [(f"{_y(slot)} - MOTOR_W / 2", f"{_y(slot)} + MOTOR_W / 2", f"{_z(layer)} - MOTOR_H / 2",
                    f"{_z(layer)} + MOTOR_H / 2") for digit, label, layer, slot, side in drives()])
        s.done()
        motor_sk = s
        fa = C.extrude_span(motor_sk.profiles(_on_side(1)), "DRIVE_OFF - MOTOR_TOTAL_L", "DRIVE_OFF", "new",
                            "Motors, spool toward +X (ring, little): gearbox face at +DRIVE_OFF", "x", comp=comp)
        fb = C.extrude_span(motor_sk.profiles(_on_side(-1)), "-DRIVE_OFF", "MOTOR_TOTAL_L - DRIVE_OFF", "new",
                            "Motors, spool toward -X (index, thumb, middle): gearbox face at -DRIVE_OFF", "x", comp=comp)
        _name_by_drive(fa, "Motor + encoder", comp)
        _name_by_drive(fb, "Motor + encoder", comp)
        s = Sketch(comp.yZConstructionPlane, "SK Spools (O11, one per drive)", comp)
        _circles(s, [(_y(slot), _z(layer), "yz") for digit, label, layer, slot, side in drives()], "SPOOL_FLANGE_D")
        s.done()
        ga = C.extrude_span(s.profiles(_on_side(1)), "DRIVE_OFF + SPOOL_X0", "DRIVE_OFF + SPOOL_END", "new",
                            "Spools toward +X (the winding between the gearbox and its bearing plate)", "x", comp=comp)
        gb = C.extrude_span(s.profiles(_on_side(-1)), "-(DRIVE_OFF + SPOOL_END)", "-(DRIVE_OFF + SPOOL_X0)", "new",
                            "Spools toward -X", "x", comp=comp)
        _name_by_drive(ga, "Spool", comp)
        _name_by_drive(gb, "Spool", comp)
        for i in range(comp.bRepBodies.count):
            if comp.bRepBodies.item(i).name.startswith("Spool"):
                C.appearance(comp.bRepBodies.item(i), ("Plastic - Matte (Green)", "Plastic - Glossy (Green)"))

    # 4 -------------------------------------------------------------- the two cells
    with group("Battery cells (provisional): 2 x 18650 side by side under the hatch"):
        comp = C.component("Battery cells (provisional)")
        s = Sketch(comp.xZConstructionPlane, "SK Cell ends (O18.5, thumb side and little-finger side)", comp)
        _circles(s, [("-CELL_PITCH / 2", "CRADLE_AXIS_Z", "xz"), ("CELL_PITCH / 2", "CRADLE_AXIS_Z", "xz")], "CELL_D")
        s.done()
        f = C.extrude_span(s.profiles(), "CELL_Y1", "CELL_Y0", "new", "Cells (65.2 long, y -108.4 to -173.6)", "y",
                           comp=comp)
        for i in range(f.bodies.count):
            b = f.bodies.item(i)
            thumb_side = (b.boundingBox.minPoint.x + b.boundingBox.maxPoint.x) * C.P.RADIAL > 0
            b.name = "Cell 18650 (thumb side)" if thumb_side else "Cell 18650 (little-finger side)"
            C.appearance(b, ("Plastic - Matte (Red)", "Plastic - Glossy (Red)"))

    # 5 -------------------------------------------------------------- the two boards
    with group("Boards (provisional: sizes estimated from listings): the power board and the logic board"):
        comp = C.component("Boards (provisional)")
        s = Sketch(comp.xYConstructionPlane, "SK Board outlines (top view)", comp)
        pts_p, _ = s.rect((-mm("POWER_BOARD_W") / 2, mm("CRADLE_Y0"), 0), (mm("POWER_BOARD_W") / 2, mm("POWER_Y1"), 0))
        s.at(pts_p[0], "x", "-POWER_BOARD_W / 2")
        s.at(pts_p[0], "y", "CRADLE_Y0")
        s.at(pts_p[2], "x", "POWER_BOARD_W / 2")
        s.at(pts_p[2], "y", "POWER_Y1")
        pts_l, _ = s.rect((-mm("LOGIC_BOARD_W") / 2, mm("LOGIC_Y0"), 0), (mm("LOGIC_BOARD_W") / 2, mm("LOGIC_Y1"), 0))
        s.align(pts_p[0], pts_l[0], "y")
        s.align(pts_p[2], pts_l[2], "y")
        s.at(pts_l[0], "y", "LOGIC_Y0")
        s.at(pts_l[2], "y", "LOGIC_Y1")
        s.done()
        f = C.extrude_span(s.profiles(), "BOARD_Z0", "BOARD_Z0 + BOARD_STACK", "new",
                           "Boards (18 high with their headers and plugs), under the cells", "z", comp=comp)
        for i in range(f.bodies.count):
            b = f.bodies.item(i)
            b.name = "Power board (provisional)" if abs(b.boundingBox.maxPoint.y * 10 - mm("CRADLE_Y0")) < 1 else \
                "Logic board (provisional)"

    # 6 -------------------------------------------------------------- end cap
    with group("End cap (provisional): a plain block closing the shell, y -218 to -230"):
        s = Sketch(rt.xZConstructionPlane, "SK End cap outline (the shell's inside at y -218)")
        s.rounded_rect(("x", "z"), 0.0, "CAP_W", "CAP_H", "CAP_R")
        s.done()
        f = C.extrude_span(s.profiles(), "ST3_Y", "CAP_FRONT_Y", "component", "End cap block (12 thick)", "y")
        C.name_new_part(f, "End cap (provisional)", body_names=["End cap (provisional)"],
                        look=("Plastic - Matte (Yellow)", "Plastic - Glossy (Yellow)"))

    C.own_count()
    C.finish(f"Study hand: {NAME} layout built from study/simple_hand/fusion/forearm_layout.py")
    return des


def shots():
    w, h = C.fit_size()
    for v, nm in (("iso", "iso"), ("iso_bottom", "iso_bottom"), ("right", "side"), ("front", "above"),
                  ("bottom", "elbow_end")):
        C.screenshot(f"{NAME}_{nm}.png", v, w, h)


def measure():
    """Every body: bounding box and volume (the interface check compares these with forearm_layout_v0's STEP)."""
    for comp_name, b in C.all_bodies():
        bb = b.boundingBox
        print(f"{comp_name or 'root'} / {b.name}: x {bb.minPoint.x * 10:.2f}..{bb.maxPoint.x * 10:.2f} "
              f"y {bb.minPoint.y * 10:.2f}..{bb.maxPoint.y * 10:.2f} z {bb.minPoint.z * 10:.2f}..{bb.maxPoint.z * 10:.2f}"
              f" vol {b.volume * 1000:.1f}")
