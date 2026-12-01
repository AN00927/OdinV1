"""Compare the Fusion mirror of knuckle_block_v1 with the real build123d STEP.

Run (from the repo root), with the Fusion STEP exported by knuckle_block_v1.measure(<path>):
    uv run --no-project --python 3.12 --with build123d python study/real_history/compare_step.py <fusion.step>

Prints: volumes and boxes (OCC), the boolean differences, every cylindrical and conical face matched by axis
and size, plane sections (areas and the area only in one of them), and the largest surface deviation
(points sampled on every edge of one part, distance to the other part's faces, both ways).
"""

import math
import os
import sys

import build123d as bd
from build123d import Compound, GeomType, Vector, Vertex, import_step
from OCP.BRepAdaptor import BRepAdaptor_Surface

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
REAL = os.path.join(REPO, "cad", "knuckle_block_v1", "export", "knuckle_block.step")


def solid(path):
    s = import_step(path)
    sols = s.solids()
    return sols[0] if len(sols) == 1 else Compound(sols)


def box(s):
    b = s.bounding_box()
    return f"x {b.min.X:.3f}..{b.max.X:.3f}, y {b.min.Y:.3f}..{b.max.Y:.3f}, z {b.min.Z:.3f}..{b.max.Z:.3f}"


def round_faces(s):
    """(kind, radius or half-angle, axis dir, axis point closest to the origin, axial extent) per cylinder/cone."""
    out = []
    for f in s.faces():
        if f.geom_type not in (GeomType.CYLINDER, GeomType.CONE):
            continue
        a = BRepAdaptor_Surface(f.wrapped)
        if f.geom_type == GeomType.CYLINDER:
            g = a.Cylinder()
            size = g.Radius()
        else:
            g = a.Cone()
            size = math.degrees(g.SemiAngle())
        ax = g.Axis()
        d = Vector(ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z())
        if d.X + d.Y + d.Z < 0:
            d = -d
        p = Vector(ax.Location().X(), ax.Location().Y(), ax.Location().Z())
        p = p - d * p.dot(d)                       # axis point closest to the origin
        bb = f.bounding_box()
        ends = sorted(Vector(*c).dot(d) for c in ((bb.min.X, bb.min.Y, bb.min.Z), (bb.max.X, bb.max.Y, bb.max.Z)))
        kind = "cyl" if f.geom_type == GeomType.CYLINDER else "cone"
        out.append((kind, size, d, p, ends, f.area))
    return out


def match(real, fus):
    worst = 0.0
    used = set()
    rows = []
    for kind, size, d, p, ends, area in real:
        best = None
        for j, (k2, s2, d2, p2, e2, a2) in enumerate(fus):
            if k2 != kind or j in used:
                continue
            ang = (d - d2).length
            off = (p - p2).length
            ds = abs(size - s2)
            score = ang + off + ds + 0.01 * abs(ends[0] - e2[0]) + 0.01 * abs(ends[1] - e2[1])
            if best is None or score < best[0]:
                best = (score, j, ang, off, ds, e2, a2)
        if best is None:
            rows.append((kind, size, d, p, "NO MATCH"))
            continue
        used.add(best[1])
        _, j, ang, off, ds, e2, a2 = best
        dev = max(off, ds if kind == "cyl" else 0.0)
        worst = max(worst, dev)
        rows.append((kind, size, d, p, f"axis offset {off:.4f}, size diff {ds:.4f}, dir diff {ang:.4f}, "
                                       f"area {area:.3f}/{a2:.3f}"))
    return rows, worst, len(fus) - len(used)


def main(fpath):
    sys.stdout.reconfigure(encoding="utf-8")
    real, fus = solid(REAL), solid(fpath)
    print(f"volume (OCC): real {real.volume:.3f} mm3, Fusion STEP {fus.volume:.3f} mm3, "
          f"diff {fus.volume - real.volume:+.3f} ({(fus.volume - real.volume) / real.volume * 100:+.4f} %)")
    print(f"box real   {box(real)}\nbox Fusion {box(fus)}")
    print(f"faces real {len(real.faces())}, Fusion {len(fus.faces())}; valid real {real.is_valid}, Fusion {fus.is_valid}")
    try:
        a, b = real - fus, fus - real
        for nm, d in (("only in real", a), ("only in Fusion", b)):
            print(f"  boolean {nm}: {d.volume:.4f} mm3" + (f", box {box(d)}" if d.volume > 1e-3 else ""))
    except Exception as e:
        print("  boolean failed:", e)

    print("\nRound faces (cylinders: radius; cones: half-angle deg), real matched to Fusion:")
    rows, worst, extra = match(round_faces(real), round_faces(fus))
    for kind, size, d, p, txt in rows:
        print(f"  {kind:4s} {size:7.4f} dir ({d.X:+.0f},{d.Y:+.0f},{d.Z:+.0f}) at ({p.X:7.3f},{p.Y:7.3f},{p.Z:7.3f}): {txt}")
    print(f"  largest axis/radius deviation: {worst:.5f} mm; Fusion faces left unmatched: {extra}")

    print("\nPlane sections (area real / Fusion, area only in one):")
    planes = [("x = 0", bd.Plane.YZ), ("x = 3", bd.Plane.YZ.offset(3)), ("x = 6.5", bd.Plane.YZ.offset(6.5)),
              ("x = -6", bd.Plane.YZ.offset(-6)),
              ("y = -23", bd.Plane.XZ.offset(23)), ("y = -22", bd.Plane.XZ.offset(22)), ("y = -18.2", bd.Plane.XZ.offset(18.2)),
              ("y = -12", bd.Plane.XZ.offset(12)), ("y = -9", bd.Plane.XZ.offset(9)), ("y = -2", bd.Plane.XZ.offset(2)),
              ("y = 3", bd.Plane.XZ.offset(-3)),
              ("z = -7.5", bd.Plane.XY.offset(-7.5)), ("z = -9", bd.Plane.XY.offset(-9)), ("z = 0", bd.Plane.XY),
              ("z = 4.5", bd.Plane.XY.offset(4.5)), ("z = 6.5", bd.Plane.XY.offset(6.5)), ("z = 9", bd.Plane.XY.offset(9))]
    worst_sec = 0.0
    for nm, pl in planes:
        big = pl * bd.Rectangle(300, 300)
        sr = real.intersect(big)
        sf = fus.intersect(big)
        ar = sum(f.area for f in sr.faces()) if sr else 0.0
        af = sum(f.area for f in sf.faces()) if sf else 0.0
        fr, ff = Compound(sr.faces()), Compound(sf.faces())
        only = sum(x.area for x in fr.cut(ff).faces())
        only2 = sum(x.area for x in ff.cut(fr).faces())
        worst_sec = max(worst_sec, abs(ar - af), only, only2)
        print(f"  {nm:9s} {ar:9.4f} / {af:9.4f}  diff {af - ar:+.4f}; only real {only:.4f}, only Fusion {only2:.4f}")
    print(f"  largest section difference (area or area only in one): {worst_sec:.4f} mm2")

    print("\nSurface deviation (points on every edge, distance to the other part's faces):")
    worst_pt = {}
    for nm, a, b in (("real -> Fusion", real, fus), ("Fusion -> real", fus, real)):
        shell = Compound(b.faces())
        m, where = 0.0, None
        for e in a.edges():
            for k in range(11):
                p = e.position_at(k / 10)
                dist = Vertex(p.X, p.Y, p.Z).distance_to(shell)
                if dist > m:
                    m, where = dist, p
        worst_pt[nm] = (m, where)
        print(f"  {nm}: max {m:.5f} mm at ({where.X:.3f}, {where.Y:.3f}, {where.Z:.3f})" if where else f"  {nm}: 0")


if __name__ == "__main__":
    main(sys.argv[1])
