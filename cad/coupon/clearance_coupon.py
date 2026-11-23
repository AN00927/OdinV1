"""Print-tolerance test coupon for the school printers (unknown U2).

Print this first, before any real part, once per printer + material that will make
fit-critical parts: first the Bambu X1E in PETG (D-025, study 11; design rule 16a),
then PC for the drive spools. It tells us which printed hole
size gives a press fit or a slip fit on the real pins, shafts, tubes, screws and
inserts, and which slot width lets a printed knuckle lug slide without wobble.
The results go into params/ (clearance values) and research/print-tolerances.md.

Run inside the build123d MCP session (execute_file) or any Python with build123d:
    the script registers two shapes, `coupon_plate` and `coupon_tabs` (two loose tabs).

Layout (seen from above, rows A-H front to back, row I is the raised block at the
back). In every row the hole or slot gets LARGER from left to right. The row
letter is engraved at the left end; a triangle at the back-right corner points
toward "larger".
"""

from build123d import (Align, Box, Cylinder, Pos, Rot, Text, Triangle, extrude,
                       chamfer, Axis)

try:  # show() exists inside the MCP session; fall back to a no-op elsewhere
    show  # type: ignore[name-defined]  # noqa: B018
except NameError:  # pragma: no cover
    def show(*_a, **_k):
        pass

PLATE_T = 6.0            # plate thickness (enough depth for M3 inserts)
COL_X0, COL_PITCH = 16.0, 10.0
ROW_Y0, ROW_PITCH = 6.0, 8.5
N_COLS = 6
SLOT_DEPTH = 4.0
LABEL_DEPTH = 0.6

# (letter, kind, sizes left -> right, what it tests)
ROWS = [
    ("A", "round", [1.9, 2.0, 2.1, 2.2, 2.3, 2.4], "2 mm steel pin / 2 mm OD PTFE tube"),
    ("B", "round", [2.9, 3.0, 3.1, 3.2, 3.3, 3.4], "3 mm steel pin / axle"),
    ("C", "dshaft", [-0.15, -0.10, -0.05, 0.0, 0.10, 0.20], "N20 3 mm D-shaft (flat 2.5 mm), offset added to both"),
    ("D", "round", [3.9, 4.0, 4.1, 4.2, 4.3, 4.4], "4 mm OD PTFE tube (tendon sheath)"),
    ("E", "round", [0.8, 1.0, 1.2, 1.4, 1.6, 2.0], "tendon holes (0.5-0.6 mm line)"),
    ("F", "round", [1.6, 1.8, 2.4, 2.5, 2.7, 3.4], "M2 tap 1.6/1.8, M2 clear 2.4, M3 tap 2.5/2.7, M3 clear 3.4"),
    ("G", "round", [3.2, 3.5, 3.8, 4.0, 4.2, 4.5], "heat-set inserts: M2 3.2/3.5, M3 3.8-4.5"),
    ("H", "slot", [4.0, 4.1, 4.2, 4.3, 4.4, 4.6], "slot width for the 4.0 mm printed tab (knuckle lug fit)"),
]
# Row I: horizontal holes through a raised block (tests holes printed on their side)
ROW_I = [2.2, 2.4, 3.2, 3.4, 4.2, 1.2]

PLATE_W = COL_X0 + COL_PITCH * (N_COLS - 1) + 9.0          # 75 mm
PLATE_D = ROW_Y0 + ROW_PITCH * (len(ROWS) - 1) + 7.0        # 72.5 mm
BLOCK_D, BLOCK_H = 6.0, 12.0
HOLE_I_Z = 7.0


def col_x(i):
    return COL_X0 + i * COL_PITCH


def row_y(j):
    return ROW_Y0 + j * ROW_PITCH


def d_shaft_tool(offset, height):
    """Through-cutter for a 3 mm D-shaft with a 2.5 mm across-flat, grown by offset."""
    d = 3.0 + offset
    flat_from_centre = (2.5 + offset) - d / 2.0
    cyl = Cylinder(d / 2.0, height, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cut_away = Pos(flat_from_centre, 0, 0) * Box(d, d + 1, height,
                                                  align=(Align.MIN, Align.CENTER, Align.MIN))
    return cyl - cut_away


def build():
    plate = Box(PLATE_W, PLATE_D, PLATE_T, align=(Align.MIN, Align.MIN, Align.MIN))
    block = Pos(0, PLATE_D, 0) * Box(PLATE_W, BLOCK_D, BLOCK_H,
                                    align=(Align.MIN, Align.MIN, Align.MIN))
    part = plate + block

    tall = PLATE_T + 2.0
    for j, (letter, kind, sizes, _desc) in enumerate(ROWS):
        y = row_y(j)
        for i, s in enumerate(sizes):
            x = col_x(i)
            if kind == "round":
                part -= Pos(x, y, -1.0) * Cylinder(s / 2.0, tall,
                                                   align=(Align.CENTER, Align.CENTER, Align.MIN))
            elif kind == "dshaft":
                part -= Pos(x, y, -1.0) * d_shaft_tool(s, tall)
            elif kind == "slot":
                part -= Pos(x, y, PLATE_T - SLOT_DEPTH) * Box(
                    s, 8.0, SLOT_DEPTH + 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # engraved row letter
        label = extrude(Text(letter, font_size=5.0), amount=LABEL_DEPTH)
        part -= Pos(5.5, y, PLATE_T - LABEL_DEPTH) * label

    # Row I: horizontal holes along Y through the raised block
    for i, s in enumerate(ROW_I):
        x = col_x(i)
        part -= Pos(x, PLATE_D - 1.0, HOLE_I_Z) * Rot(-90, 0, 0) * Cylinder(
            s / 2.0, BLOCK_D + 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    label_i = extrude(Text("I", font_size=5.0), amount=LABEL_DEPTH)
    part -= Pos(5.5, PLATE_D + BLOCK_D / 2.0, BLOCK_H - LABEL_DEPTH) * label_i

    # "larger this way" triangle, engraved at the back-right of the plate top
    tri = extrude(Triangle(a=5, b=5, C=60), amount=LABEL_DEPTH)
    part -= Pos(PLATE_W - 5.0, PLATE_D - 3.5, PLATE_T - LABEL_DEPTH) * Rot(0, 0, -90) * tri

    # Two separate 4.0 mm tabs for row H.
    # tab_z lies flat, so its 4.0 mm thickness is set by the layers (Z). That is
    #   how a finger's knuckle lug comes out when the finger prints on its side.
    # tab_xy stands up, so its 4.0 mm width is set by the XY outline instead.
    # Bottom edges get a 0.3 mm chamfer to cancel first-layer squish.
    tab_z = Box(12.0, 7.5, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    tab_z = chamfer(tab_z.edges().group_by(Axis.Z)[0], 0.3)
    tab_z = Pos(PLATE_W + 10.0, 10.0, 0) * tab_z
    tab_xy = Box(4.0, 7.5, 12.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    tab_xy = chamfer(tab_xy.edges().group_by(Axis.Z)[0], 0.3)
    tab_xy = Pos(PLATE_W + 10.0, 25.0, 0) * tab_xy
    tab = tab_z + tab_xy
    return part, tab


coupon_plate, coupon_tabs = build()
show(coupon_plate, "coupon_plate")
show(coupon_tabs, "coupon_tabs")
result = coupon_plate
