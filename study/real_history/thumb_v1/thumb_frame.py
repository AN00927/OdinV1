"""The thumb's frames, shared by the thumb_v1 mirrors (study/real_history/thumb_v1/).

Every STEP file of cad/thumb_v1/export (carrier, spigot, modules, links, pulley) is in the HAND frame of params (D-024:
+X toward the little finger, +Y toward the fingertips, +Z the back of the hand; the thumb is on -X) with the thumb at its
OPPOSED stop (swing angle THUMB_PHI_OPPOSED). So a mirror either draws in that frame, or draws a part in its own frame and
moves the body there with place() as its last step. Two frames matter:

- fork_frame(): the thumb's MCP fork frame, `FL = palm_layout_v0.thumb_fork_loc(PHI_OPP)` in cad/thumb_v1. Origin = the MCP
  pin's centre, x = the pin axis, z = the back of the thumb (pin x open direction), y = z x x = the open thumb's direction.
  This is the frame finger_v2's links are drawn in (their MCP pin is the X axis through the origin, the thumb points +Y,
  +Z is its back): thumb_proximal = FL * (finger_v2-style proximal), thumb_distal = FL * Pos(0, L_PROX, Z_PIP) * (distal in
  its own PIP pin frame), thumb_pulley = FL * (pulley turning about x).
- ax_frame(): the swing-axis frame `AX = palm_layout_v0.AX` (origin = the pivot P0, z = the swing axis u pointing out of the
  palm, x = DS, the direction toward the palm face square to u). The carrier, spigot and thenar modules are drawn about it.
  (Not used by the links; here for the carrier and module mirrors.)

Both come from params' thumb_frame() as plain maths (no build123d), and check_frame_source() stops the run if the cad code
that builds the same frames or places the STEP exports changes. The tilted frames cannot be dimensioned inside a Fusion
sketch (their points are off the sketch plane), so the numbers are computed when the script runs: after a change to a THUMB_*
value in params/, re-run the mirror. frame_sketch() draws a frame as locked points with construction axes, so the frame is
visible in the design; place() is the Move that takes bodies from a part's own frame to the hand frame.

Runs inside Fusion (place, frame_sketch); fork_frame(), ax_frame() and the source checks also run in plain Python.
"""

import math

import _mirror as M

P = M.P
PL_SRC = M.cad_path("palm_layout_v0", "palm_layout_v0.py")
TR_SRC = M.cad_path("thumb_rig_v0", "thumb_rig_v0.py")
TV_SRC = M.cad_path("thumb_v1", "thumb_v1.py")

# Hashes (_mirror.source_hash) of the cad code that fixes the frames and places the exports: if it changes, check this
# module against it, then store the new hash.
FRAME_SOURCES = {
    (PL_SRC, "thumb_fork_loc"): "9b4fab8e724e",
    (PL_SRC, "AX"): "6be65780af06",
    (TV_SRC, "swing_loc"): "f2d004c0d81f",
    (TV_SRC, "pose"): "7a8bfdaa5863",
    (TV_SRC, "exports"): "1cfc1ddc3fda",
    (TV_SRC, "Thumb.at"): "51aba5c940fd",
    (TV_SRC, "FL"): "97918b2696e4",
    (TV_SRC, "PHI_OPP"): "60b68e2490db",
}


def check_frame_source():
    M.check_sources(FRAME_SOURCES)


# ------------------------------------------------------------------ plain vector maths (mm, tuples)
def vadd(a, b, k=1.0):
    return tuple(x + k * y for x, y in zip(a, b))


def vdot(a, b):
    return sum(x * y for x, y in zip(a, b))


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def vunit(a):
    n = math.sqrt(vdot(a, a))
    return tuple(x / n for x in a)


# ------------------------------------------------------------------ the two frames
def fork_frame(phi=None):
    """The thumb's MCP fork frame at swing angle phi (degrees; default the opposed stop THUMB_PHI_OPPOSED), in the hand
    frame, mm: dict(O=pin centre, x=pin axis, y=open thumb's direction, z=back of the thumb). Same as
    palm_layout_v0.thumb_fork_loc(phi): Plane(origin=mcp, x_dir=pin, z_dir=pin x open_dir)."""
    tf = P.thumb_frame(phi=P.THUMB_PHI_OPPOSED if phi is None else phi)
    fx = vunit(tf["pin"])
    fz = vunit(vcross(fx, tf["open_dir"]))
    fy = vcross(fz, fx)
    return dict(O=tuple(tf["mcp"]), x=fx, y=fy, z=fz)


def ax_frame():
    """The swing-axis frame AX in the hand frame, mm: dict(O=pivot P0, x=DS (toward the palm face, square to u),
    y=u x DS, z=u the swing axis). palm_layout_v0.AX = Location(Plane(origin=P0, x_dir=DS, z_dir=U)) with
    DS = perp(-Z, U) (thumb_rig_v0)."""
    u = vunit(P.thumb_frame("opposed")["u"])
    zdn = (0.0, 0.0, -1.0)
    ds = vunit(vadd(zdn, u, -vdot(zdn, u)))
    return dict(O=tuple(P.THUMB_PIVOT), x=ds, y=vcross(u, ds), z=u)


def to_hand(frame, local_xyz):
    """A point given in a frame's own coordinates (mm), in the hand frame."""
    out = frame["O"]
    for axis, c in zip("xyz", local_xyz):
        out = vadd(out, frame[axis], c)
    return out


# ------------------------------------------------------------------ Fusion: the frame as locked points, and the move
def frame_sketch(frame, name, length=10.0):
    """A sketch of locked points: the frame's origin and a point `length` mm along each of its axes, joined by
    construction lines (references only). Fully constrained (every point is locked)."""
    import _common as C
    s = C.Sketch(C.root().xYConstructionPlane, name)
    o = s.fixed_point(frame["O"])
    for axis in "xyz":
        tip = s.fixed_point(vadd(frame["O"], frame[axis], length))
        s.line3d(o, tip).isConstruction = True
    s.done()
    return s


def frame_matrix(frame):
    """Matrix3D that takes a body drawn in the frame's own coordinates to the hand frame (Fusion units: cm)."""
    import adsk.core
    m = adsk.core.Matrix3D.create()
    p3, v3 = adsk.core.Point3D.create, adsk.core.Vector3D.create
    m.setWithCoordinateSystem(p3(*[c / 10.0 for c in frame["O"]]), v3(*frame["x"]), v3(*frame["y"]), v3(*frame["z"]))
    return m


def place(bodies, frame, name):
    """Move feature: free move of the bodies from the frame's own coordinates to the hand frame (one timeline item).
    The matrix is computed from params when the script runs (see the module docstring)."""
    import adsk.core
    import _common as C
    col = adsk.core.ObjectCollection.create()
    for b in bodies:
        col.add(b)
    moves = C.root().features.moveFeatures
    inp = moves.createInput2(col)
    inp.defineAsFreeMove(frame_matrix(frame))
    f = moves.add(inp)
    f.name = name
    return f


def translate(bodies, x_expr, y_expr, z_expr, name):
    """Move feature: translate the bodies by Fusion length expressions (parametric: the distal's PIP pin frame onto the
    proximal's PIP pin)."""
    import adsk.core
    import _common as C
    col = adsk.core.ObjectCollection.create()
    for b in bodies:
        col.add(b)
    moves = C.root().features.moveFeatures
    inp = moves.createInput2(col)
    inp.defineAsTranslateXYZ(C.VI(x_expr), C.VI(y_expr), C.VI(z_expr), True)
    f = moves.add(inp)
    f.name = name
    return f


def look(frame, view):
    """(direction, up) for _mirror.shot_from(): a camera looking at a part drawn in `frame`, from the frame's own side.
    front = from its +z (the back of the finger-like parts), right = from +x (along the pin), back = from -z,
    iso = from +x +y +z, mcp_back = from behind the MCP end, above the back and a little to the +x side (shows the pulley
    slot and the cord lane), with the frame's y (the thumb's length direction) up."""
    d = {"front": (0, 0, 1), "right": (1, 0, 0), "back": (0, 0, -1), "top": (0, 1, 0), "iso": (1, 1, 1),
         "iso_bottom": (1, 1, -1), "mcp_back": (0.45, -0.9, 1.0)}[view]
    vec = (0.0, 0.0, 0.0)
    for axis, c in zip("xyz", d):
        vec = vadd(vec, frame[axis], float(c))
    return vec, frame["y"] if view not in ("top",) else frame["z"]
