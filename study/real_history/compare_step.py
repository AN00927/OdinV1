"""Compare a Fusion mirror (exported to STEP) with the real build123d STEP of the same part.

Run from the repo root (about 20 s for a small part):
    uv run --no-project --python 3.12 --with build123d python study/real_history/compare_step.py \
        <real.step> <fusion.step> [--planes auto|knuckle|<list>]

<real.step> is the part's export in cad/<folder>/export/ (the part frame, not a _print pose); <fusion.step> is what
_mirror.measure(<path>) wrote from the Fusion design.

--planes chooses the plane sections:
    auto      (default) 5 planes across the box on each axis (at 10, 30, 50, 70, 90 % of it), plus two planes through
              the axis of every round face (cylinder, cone, torus) of the real part, duplicates removed.
    knuckle   the 17 planes used for knuckle_block_v1 (x 0, 3, 6.5, -6; y -23, -22, -18.2, -12, -9, -2, 3;
              z -7.5, -9, 0, 4.5, 6.5, 9).
    <list>    comma-separated axis-aligned planes, e.g. "x=0,y=-23,z=4.5".

Prints: volumes and boxes (OCC), the Boolean differences, every round face (cylinder, cone, torus) matched by axis and
size, the plane sections (areas and the area only in one of them), the largest surface deviation (points on every edge
of one part, distance to the other part's faces, both ways), and a summary against the brief's acceptance (§2 of
notes/briefs/2026-12-01_real-part-mirrors.md). Fusion's own volume is printed by _mirror.measure() in Fusion: OCC
volumes of Fusion STEP exports can be wrong on lofts, so for lofted parts trust Fusion's figure and the sections.
"""

import argparse
import math
import sys

import build123d as bd
from build123d import Compound, GeomType, Vector, Vertex, import_step
from OCP.BRepAdaptor import BRepAdaptor_Surface

PRESETS = {
    "knuckle": "x=0,x=3,x=6.5,x=-6,y=-23,y=-22,y=-18.2,y=-12,y=-9,y=-2,y=3,z=-7.5,z=-9,z=0,z=4.5,z=6.5,z=9",
}
FRACTIONS = (0.1, 0.3, 0.5, 0.7, 0.9)
ROUND = {GeomType.CYLINDER: "cyl", GeomType.CONE: "cone", GeomType.TORUS: "torus"}


def solid(path):
    s = import_step(path)
    sols = s.solids()
    return sols[0] if len(sols) == 1 else Compound(sols)


def box(s):
    b = s.bounding_box()
    return f"x {b.min.X:.3f}..{b.max.X:.3f}, y {b.min.Y:.3f}..{b.max.Y:.3f}, z {b.min.Z:.3f}..{b.max.Z:.3f}"


def box_diff(a, b):
    p, q = a.bounding_box(), b.bounding_box()
    return max(max(abs(getattr(p.min, c) - getattr(q.min, c)), abs(getattr(p.max, c) - getattr(q.max, c)))
               for c in "XYZ")


# ------------------------------------------------------------------ round faces
def _vec(v):
    return Vector(v.X(), v.Y(), v.Z())


def round_faces(s):
    """One dict per cylinder, cone or torus face: kind, sizes (radius; cone half-angle in deg + apex; torus major and
    minor radius), axis direction (sign fixed), the axis point closest to the origin, axial extent, area."""
    out = []
    for f in s.faces():
        kind = ROUND.get(f.geom_type)
        if kind is None:
            continue
        a = BRepAdaptor_Surface(f.wrapped)
        g = {"cyl": a.Cylinder, "cone": a.Cone, "torus": a.Torus}[kind]()
        ax = g.Axis()
        d = _vec(ax.Direction())
        if d.X + d.Y + d.Z < 0 or (abs(d.X + d.Y + d.Z) < 1e-9 and (d.X, d.Y, d.Z) < (0, 0, 0)):
            d = -d
        loc = _vec(ax.Location())
        p = loc - d * loc.dot(d)                       # axis point closest to the origin
        apex = None
        if kind == "cyl":
            sizes = (g.Radius(),)
        elif kind == "cone":
            sizes = (math.degrees(abs(g.SemiAngle())),)
            ap = g.Apex()
            apex = Vector(ap.X(), ap.Y(), ap.Z())
        else:
            sizes = (g.MajorRadius(), g.MinorRadius())
            p = loc                                    # a torus has a centre: compare it
        bb = f.bounding_box()
        ends = sorted(Vector(*c).dot(d) for c in ((bb.min.X, bb.min.Y, bb.min.Z), (bb.max.X, bb.max.Y, bb.max.Z)))
        out.append(dict(kind=kind, sizes=sizes, d=d, p=p, apex=apex, ends=ends, area=f.area,
                        centre=f.center(), face=f))
    return out


def face_distance(f1, f2, n=6):
    """Largest distance between two faces, both ways, from an (n + 1) x (n + 1) grid of points on each."""
    m = 0.0
    for a, b in ((f1, f2), (f2, f1)):
        for i in range(n + 1):
            for j in range(n + 1):
                p = a.position_at(i / n, j / n)
                m = max(m, Vertex(p.X, p.Y, p.Z).distance_to(b))
    return m


def match(real, fus, fus_shape=None):
    """Greedy match of each real round face to the nearest unused Fusion face of the same kind. Deviation = the larger
    of the axis offset, the size difference (radii) and, for cones, the apex shift. A real round face with no Fusion
    face of its kind is matched to a Fusion face of another type (Fusion's STEP export writes some tori as B-spline
    patches) with the same area (1 %) and centre (0.05 mm), and the deviation is the two faces' largest distance."""
    worst, used, rows = 0.0, set(), []
    other = [f for f in (fus_shape.faces() if fus_shape is not None else []) if f.geom_type not in ROUND]
    used_other = set()
    for r in real:
        best = None
        for j, f in enumerate(fus):
            if f["kind"] != r["kind"] or j in used:
                continue
            ang = min((r["d"] - f["d"]).length, (r["d"] + f["d"]).length)
            off = (r["p"] - f["p"]).length
            ds = max(abs(a - b) for a, b in zip(r["sizes"], f["sizes"]))
            ds_len = 0.0 if r["kind"] == "cone" else ds
            apex = (r["apex"] - f["apex"]).length if r["kind"] == "cone" else 0.0
            score = ang + off + ds + apex + 0.1 * (r["centre"] - f["centre"]).length
            if best is None or score < best[0]:
                best = (score, j, ang, off, ds, ds_len, apex, f["area"])
        if best is None or best[2] + best[3] + best[4] + best[6] > 1e-4:     # (the geometric part of the score only: Face.center() of a periodic face depends on its seam)
            # No unused Fusion face of this kind (or only a different surface). The real STEP may split one surface in
            # two (OCC cuts a conical seat into two faces where a groove crosses it; Fusion keeps one): match to the
            # Fusion face already used for the same surface (axis, size, apex), if there is one. (Added for thumb_v1,
            # whose MCP clamp's second seat piece was matched greedily to the drill-point cone of the same axis.)
            same = None
            for j, f in enumerate(fus):
                if f["kind"] != r["kind"] or j not in used:
                    continue
                ang = min((r["d"] - f["d"]).length, (r["d"] + f["d"]).length)
                off = (r["p"] - f["p"]).length
                ds = max(abs(a - b) for a, b in zip(r["sizes"], f["sizes"]))
                apex = (r["apex"] - f["apex"]).length if r["kind"] == "cone" else 0.0
                score = ang + off + ds + apex
                if same is None or score < same[0]:
                    same = (score, j, ang, off, ds, apex, f["area"])
            if same is not None and same[0] < 1e-4:
                _, j, ang, off, ds, apex, a2 = same
                worst = max(worst, off, ds if r["kind"] != "cone" else 0.0, apex, ang)
                rows.append((r, f"same surface as a Fusion face already matched (the real STEP splits it into two faces, "
                                f"Fusion keeps one): axis offset {off:.4f}, size diff {ds:.4f}"
                                + (f", apex {apex:.4f}" if r["kind"] == "cone" else "") + f", dir diff {ang:.4f}, "
                                f"area of this piece {r['area']:.3f} (Fusion's face {a2:.3f})"))
                continue
        if best is None:
            cands = [(k, f) for k, f in enumerate(other) if k not in used_other
                     and abs(f.area - r["area"]) < 0.01 * r["area"] and (f.center() - r["centre"]).length < 0.05]
            if not cands:
                rows.append((r, "NO MATCH"))
                worst = math.inf
                continue
            k, f = min(cands, key=lambda kf: (kf[1].center() - r["centre"]).length)
            used_other.add(k)
            dist = face_distance(r["face"], f)
            worst = max(worst, dist)
            rows.append((r, f"matched to a {f.geom_type.name} face of the Fusion STEP (same area and centre): largest "
                            f"distance between the faces {dist:.5f}, area {r['area']:.3f}/{f.area:.3f}"))
            continue
        _, j, ang, off, ds, ds_len, apex, a2 = best
        used.add(j)
        dev = max(off, ds_len, apex, ang)
        worst = max(worst, dev)
        txt = (f"axis offset {off:.4f}, size diff {ds:.4f}" + (f", apex {apex:.4f}" if r["kind"] == "cone" else "")
               + f", dir diff {ang:.4f}, area {r['area']:.3f}/{a2:.3f}")
        rows.append((r, txt))
    return rows, worst, len(fus) - len(used)


# ------------------------------------------------------------------ plane sections
def _plane(axis, v):
    base = {"x": bd.Plane.YZ, "y": bd.Plane.XZ, "z": bd.Plane.XY}[axis]
    # Plane.XZ's normal is -Y, so offset(-v) puts it at y = v
    return base.offset(-v if axis == "y" else v)


def parse_planes(spec):
    out = []
    for item in spec.split(","):
        axis, v = item.strip().split("=")
        v = float(v)
        out.append((f"{axis} = {v:g}", _plane(axis.strip(), v)))
    return out


def auto_planes(real):
    """5 planes across the box on each axis + 2 planes through the axis of every round face (deduplicated)."""
    bb = real.bounding_box()
    out, seen = [], set()

    def add(name, origin, normal):
        n = normal.normalized()
        if n.X + n.Y + n.Z < 0:
            n = -n
        key = (round(n.X, 4), round(n.Y, 4), round(n.Z, 4), round(origin.dot(n), 3))
        if key in seen:
            return
        seen.add(key)
        out.append((name, bd.Plane(origin=origin, z_dir=n)))

    for axis, lo, hi in (("x", bb.min.X, bb.max.X), ("y", bb.min.Y, bb.max.Y), ("z", bb.min.Z, bb.max.Z)):
        for f in FRACTIONS:
            v = lo + f * (hi - lo)
            o = Vector(v if axis == "x" else 0, v if axis == "y" else 0, v if axis == "z" else 0)
            add(f"{axis} = {v:.3f}", o, Vector(axis == "x", axis == "y", axis == "z"))
    for r in round_faces(real):
        d, p = r["d"], r["p"]
        e = min((Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1)), key=lambda v: abs(v.dot(d)))
        n1 = d.cross(e).normalized()
        n2 = d.cross(n1).normalized()
        for n in (n1, n2):
            nn = n if n.X + n.Y + n.Z >= 0 else -n
            name = (f"{r['kind']} axis ({p.X:.2f},{p.Y:.2f},{p.Z:.2f}) dir ({d.X:+.2f},{d.Y:+.2f},{d.Z:+.2f}), "
                    f"normal ({nn.X:+.2f},{nn.Y:+.2f},{nn.Z:+.2f})")
            add(name, p, n)
    return out


def sections(real, fus, planes, size):
    worst = 0.0
    for nm, pl in planes:
        big = pl * bd.Rectangle(size, size)
        sr, sf = real.intersect(big), fus.intersect(big)
        ar = sum(f.area for f in sr.faces()) if sr else 0.0
        af = sum(f.area for f in sf.faces()) if sf else 0.0
        fr, ff = Compound(sr.faces() if sr else []), Compound(sf.faces() if sf else [])
        try:
            only = sum(x.area for x in fr.cut(ff).faces()) if sr else 0.0
            only2 = sum(x.area for x in ff.cut(fr).faces()) if sf else 0.0
        except Exception as e:                       # noqa: BLE001
            print(f"  {nm}: section Boolean failed ({e}); area difference only")
            only = only2 = 0.0
        worst = max(worst, abs(ar - af), only, only2)
        print(f"  {nm:9s} {ar:9.4f} / {af:9.4f}  diff {af - ar:+.4f}; only real {only:.4f}, only Fusion {only2:.4f}")
    return worst


# ------------------------------------------------------------------ surface deviation
def deviation(a, b, n=10):
    """Largest distance from points on a's edges (n + 1 per edge) to b's faces, and where."""
    shell = Compound(b.faces())
    m, where = 0.0, None
    for e in a.edges():
        for k in range(n + 1):
            p = e.position_at(k / n)
            dist = Vertex(p.X, p.Y, p.Z).distance_to(shell)
            if dist > m:
                m, where = dist, p
    return m, where


def fuzzy_booleans(real, fus):
    """Retry the Boolean differences with OCC's fuzzy option (faces that coincide within a tolerance are treated as
    one). Used only when the plain Boolean fails or returns more than 1 % of the part (the thumb carrier's tilted hub
    needed 0.0001 mm). Prints the smallest tolerance that gives a sensible answer."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCP.collections import List_TopoDS_Shape as TopTools_ListOfShape     # OCP's name for TopTools_ListOfShape
    for fuzz in (1e-6, 1e-5, 1e-4):
        out = []
        for x, y in ((real, fus), (fus, real)):
            op = BRepAlgoAPI_Cut()
            l1, l2 = TopTools_ListOfShape(), TopTools_ListOfShape()
            l1.Append(x.wrapped)
            l2.Append(y.wrapped)
            op.SetArguments(l1)
            op.SetTools(l2)
            op.SetFuzzyValue(fuzz)
            op.Build()
            out.append(Compound(op.Shape()).volume if op.IsDone() and not op.Shape().IsNull() else None)
        if None not in out and max(out) < 0.01 * real.volume:
            print(f"  boolean with fuzzy tolerance {fuzz:g} mm: only in real {out[0]:.4f} mm3, only in Fusion "
                  f"{out[1]:.4f} mm3 (the plain Boolean above failed)")
            return out
    print("  boolean with fuzzy tolerance up to 0.0001 mm failed too: judge by the sections and the surface deviation")
    return None


def precise_volume(shape, eps=1e-6):
    """Volume with OCC's integration tolerance set (its default reading is off by a few mm3 on lofted parts). Added in
    job 6b; the plain `.volume` lines above it are unchanged."""
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, props, eps)
    return props.Mass()


def robust_deviation(a, b, n=10, near=0.3):
    """deviation() with a second opinion where BRepExtrema reports more than 0.0001 mm: the point is also projected onto
    the surface of every face of b within `near` of it, and a projection whose foot lies inside that face
    (BRepClass_FaceClassifier) counts. Added in job 7b (palm frame): BRepExtrema returned 0.1317 mm, the distance to an
    edge's end vertex, for a point 0.00003 mm from a small torus face near the torus's periodic seam. Opt-in
    (--robust-deviation): the plain deviation() line and its check are unchanged."""
    from OCP.BRep import BRep_Tool
    from OCP.BRepClass import BRepClass_FaceClassifier
    from OCP.GeomAPI import GeomAPI_ProjectPointOnSurf
    from OCP.gp import gp_Pnt
    from OCP.TopAbs import TopAbs_IN, TopAbs_ON
    shell = Compound(b.faces())
    faces = [(f, BRep_Tool.Surface_s(f.wrapped), f.bounding_box()) for f in b.faces()]
    m, where = 0.0, None
    for e in a.edges():
        for k in range(n + 1):
            p = e.position_at(k / n)
            dist = Vertex(p.X, p.Y, p.Z).distance_to(shell)
            if dist > 1e-4:
                for f, srf, bb in faces:
                    if not (bb.min.X - near <= p.X <= bb.max.X + near and bb.min.Y - near <= p.Y <= bb.max.Y + near
                            and bb.min.Z - near <= p.Z <= bb.max.Z + near):
                        continue
                    pr = GeomAPI_ProjectPointOnSurf(gp_Pnt(p.X, p.Y, p.Z), srf)
                    if pr.NbPoints() > 0 and BRepClass_FaceClassifier(f.wrapped, pr.NearestPoint(), 1e-6).State() in (
                            TopAbs_IN, TopAbs_ON):
                        dist = min(dist, pr.LowerDistance())
            if dist > m:
                m, where = dist, p
    return m, where


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("real")
    ap.add_argument("fusion")
    ap.add_argument("--planes", default="auto", help="auto | knuckle | x=0,y=-23,...")
    ap.add_argument("--skip-booleans", action="store_true", help="leave out the whole-part Booleans (added in job 7b: "
                    "on the palm frame OCC's Boolean returns a broken shape and the fuzzy retry then crashes the process; "
                    "check that part box-wise instead)")
    ap.add_argument("--robust-deviation", action="store_true", help="also print robust_deviation() (job 7b) and check it")
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    real, fus = solid(args.real), solid(args.fusion)
    print(f"real   {args.real}\nFusion {args.fusion}")
    vol_diff = fus.volume - real.volume
    print(f"volume (OCC): real {real.volume:.3f} mm3, Fusion STEP {fus.volume:.3f} mm3, "
          f"diff {vol_diff:+.4f} ({vol_diff / real.volume * 100:+.5f} %)")
    pv_real, pv_fus = precise_volume(real), precise_volume(fus)
    print(f"volume (OCC precise, eps 1e-6): real {pv_real:.4f} mm3, Fusion STEP {pv_fus:.4f} mm3, diff {pv_fus - pv_real:+.4f} "
          "(OCC's default figure above is off by up to a few mm3 on lofted parts; this one is the better reading)")
    bdiff = box_diff(real, fus)
    print(f"box real   {box(real)}\nbox Fusion {box(fus)}\nbox largest difference {bdiff:.5f}")
    print(f"faces real {len(real.faces())}, Fusion {len(fus.faces())}; valid real {real.is_valid}, Fusion {fus.is_valid}")
    plain_ok = False
    if args.skip_booleans:
        print("  booleans skipped (--skip-booleans): check them box-wise")
        plain_ok = True
    else:
        try:
            a, b = real - fus, fus - real
            for nm, d in (("only in real", a), ("only in Fusion", b)):
                print(f"  boolean {nm}: {d.volume:.4f} mm3" + (f", box {box(d)}" if d.volume > 1e-3 else ""))
            plain_ok = max(a.volume, b.volume) <= 0.01 * real.volume     # a plain Boolean that "fails" returns a whole solid
        except Exception as e:                           # noqa: BLE001
            print("  boolean failed:", e)
    if not plain_ok:
        fuzzy_booleans(real, fus)

    print("\nRound faces (cyl: radius; cone: half-angle deg; torus: major, minor radius), real matched to Fusion:")
    rf, ff = round_faces(real), round_faces(fus)
    rows, worst, extra = match(rf, ff, fus)
    for r, txt in rows:
        d, p = r["d"], r["p"]
        sz = "/".join(f"{s:.4f}" for s in r["sizes"])
        print(f"  {r['kind']:5s} {sz:>15s} dir ({d.X:+.2f},{d.Y:+.2f},{d.Z:+.2f}) at ({p.X:7.3f},{p.Y:7.3f},{p.Z:7.3f}): {txt}")
    print(f"  real {len(rf)}, Fusion {len(ff)}; largest axis/size deviation: {worst:.5f} mm; Fusion faces left unmatched: "
          f"{extra}")

    spec = PRESETS.get(args.planes, args.planes)
    planes = auto_planes(real) if spec == "auto" else parse_planes(spec)
    bb = real.bounding_box()
    size = 4 * max(bb.size.X, bb.size.Y, bb.size.Z) + 20
    print(f"\nPlane sections ({args.planes}, {len(planes)} planes; area real / Fusion, area only in one):")
    worst_sec = sections(real, fus, planes, size)
    print(f"  largest section difference (area or area only in one): {worst_sec:.4f} mm2")

    print("\nSurface deviation (points on every edge, distance to the other part's faces):")
    devs = {}
    for nm, a, b in (("real -> Fusion", real, fus), ("Fusion -> real", fus, real)):
        m, where = deviation(a, b)
        devs[nm] = (m, where)
        print(f"  {nm}: max {m:.5f} mm at ({where.X:.3f}, {where.Y:.3f}, {where.Z:.3f})" if where else f"  {nm}: 0")
    big = max(devs.items(), key=lambda kv: kv[1][0])
    rdevs = {}
    if args.robust_deviation:
        for nm, a, b in (("real -> Fusion", real, fus), ("Fusion -> real", fus, real)):
            m, where = robust_deviation(a, b)
            rdevs[nm] = (m, where)
            print(f"  {nm} (with the projection check): max {m:.5f} mm at ({where.X:.3f}, {where.Y:.3f}, {where.Z:.3f})"
                  if where else f"  {nm} (with the projection check): 0")

    print("\nSummary (brief §2; Fusion's own volume comes from _mirror.measure()):")
    checks = [("volume (OCC) equal to 3 decimals", round(real.volume, 3) == round(fus.volume, 3),
               f"{real.volume:.3f} / {fus.volume:.3f} mm3 ({vol_diff:+.4f})"),
              ("volume (OCC precise, eps 1e-6) equal to 3 decimals (information)", round(pv_real, 3) == round(pv_fus, 3),
               f"{pv_real:.4f} / {pv_fus:.4f} mm3 ({pv_fus - pv_real:+.4f})"),
              ("bounding box identical", bdiff < 0.0005, f"{bdiff:.5f} mm"),
              ("every round face matched, axis and size <= 0.001", worst <= 0.001 and extra == 0,
               f"{worst:.5f} mm, {extra} unmatched"),
              ("largest surface deviation <= 0.02", big[1][0] <= 0.02,
               f"{big[1][0]:.5f} mm ({big[0]}" + (f" at ({big[1][1].X:.3f}, {big[1][1].Y:.3f}, {big[1][1].Z:.3f}))"
                                                    if big[1][1] else ")")),
              ("sections (information)", True, f"largest {worst_sec:.4f} mm2")]
    if rdevs:
        rb = max(rdevs.items(), key=lambda kv: kv[1][0])
        checks.append(("largest surface deviation with the projection check <= 0.02", rb[1][0] <= 0.02,
                       f"{rb[1][0]:.5f} mm ({rb[0]}" + (f" at ({rb[1][1].X:.3f}, {rb[1][1].Y:.3f}, {rb[1][1].Z:.3f}))"
                                                        if rb[1][1] else ")")))
    for nm, ok, val in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {nm}: {val}")


if __name__ == "__main__":
    main()
