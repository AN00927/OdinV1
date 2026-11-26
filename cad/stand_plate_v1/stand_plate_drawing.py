"""Dimensioned drawing of the stand plate for the shop teacher: export/stand_plate_drawing.pdf and .png (A4 landscape, 2:1).

Made with matplotlib, drawn from the same numbers as the model (it imports stand_plate_v1, which builds nothing on import,
and params/odin_params.py). Hole positions are ORDINATE dimensions from one datum corner (the lower-left corner of the top
view, on the tripod face). Views: top view (from the tripod face), section A-A through two M4 holes (countersinks), section B-B
through the tapped centre hole (thread), title block, notes.

Run:
    uv run --no-project --python 3.12 --with build123d --with matplotlib python cad/stand_plate_v1/stand_plate_drawing.py
"""

import math
import os
import sys
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon  # noqa: E402

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _here)
import stand_plate_v1 as S  # noqa: E402  (importing it builds nothing)
P = S.P

matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["font.family"] = "DejaVu Sans"

SC = 2.0                                   # drawing scale 2:1
W, H, T, CR, EB = S.W, S.H, S.T, S.CR, S.EB
INK = "#111111"
LW_OUT, LW_MID, LW_THIN = 1.5, 0.9, 0.45


def build(path_stem):
    fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 297)
    ax.set_ylim(0, 210)
    ax.set_aspect("equal")
    ax.axis("off")

    def line(p, q, lw=LW_THIN, ls="-", c=INK, z=2):
        ax.plot([p[0], q[0]], [p[1], q[1]], lw=lw, ls=ls, color=c, solid_capstyle="butt", zorder=z)

    def text(x, y, s, size=7, ha="center", va="center", weight="normal", rot=0, bg=False):
        ax.text(x, y, s, fontsize=size, ha=ha, va=va, fontweight=weight, rotation=rot, color=INK, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.6) if bg else None)

    def arrow(p, q, both=True, lw=0.55, scale=6):
        ax.annotate("", xy=q, xytext=p, zorder=5,
                    arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", lw=lw, color=INK, shrinkA=0, shrinkB=0,
                                    mutation_scale=scale))

    def leader(target, label_xy, label, size=7, ha="left", va="center"):
        ax.annotate(label, xy=target, xytext=label_xy, fontsize=size, ha=ha, va=va, color=INK, zorder=6,
                    arrowprops=dict(arrowstyle="-|>", lw=0.5, color=INK, shrinkA=1, shrinkB=0, mutation_scale=5,
                                    connectionstyle="arc3,rad=0"))

    CL = (0, (9, 2, 1.5, 2))              # centre-line pattern
    ok, oy = 34.0, 93.0                   # sheet position of the datum corner (top view)

    def TV(x, y):
        return (ok + SC * x, oy + SC * y)

    # ---- frame
    ax.add_patch(plt.Rectangle((8, 8), 281, 194, fill=False, lw=1.0, ec=INK))

    # ================================================================== TOP VIEW
    x0, y0 = TV(0, 0)
    ax.add_patch(FancyBboxPatch((x0, y0), SC * W, SC * H, boxstyle="round,pad=0,rounding_size=%g" % (SC * CR),
                                fill=False, lw=LW_OUT, ec=INK, zorder=3))
    ax.add_patch(FancyBboxPatch((x0 + SC * EB, y0 + SC * EB), SC * (W - 2 * EB), SC * (H - 2 * EB),
                                boxstyle="round,pad=0,rounding_size=%g" % (SC * (CR - EB)), fill=False, lw=LW_THIN, ec=INK, zorder=3))
    for (hx, hy) in S.BOLTS:
        cx, cy = TV(hx, hy)
        ax.add_patch(Circle((cx, cy), SC * S.M4_D / 2, fill=False, lw=LW_OUT, ec=INK, zorder=3))
        ax.add_patch(Circle((cx, cy), SC * S.CSK_D / 2, fill=False, lw=LW_MID, ec=INK, zorder=3))
    tx, ty = TV(S.CX, S.CY)
    ax.add_patch(Circle((tx, ty), SC * S.TAP_D / 2, fill=False, lw=LW_OUT, ec=INK, zorder=3))
    ax.add_patch(Circle((tx, ty), SC * S.TAP_CH_D / 2, fill=False, lw=LW_MID, ec=INK, zorder=3))
    # centre lines, extended to the ordinate rows
    xs = sorted({h[0] for h in S.BOLTS} | {S.CX})
    ys = sorted({h[1] for h in S.BOLTS} | {S.CY})
    for x in xs:
        line(TV(x, -7.5), TV(x, H + 3), ls=CL)
    for y in ys:
        line(TV(-7.5, y), TV(W + 3, y), ls=CL)
    # ordinate dimensions from the datum corner
    for x in [0] + xs + [W]:
        px, py = TV(x, -7.5)
        if x in (0, W):
            line(TV(x, -0.8), (px, py))
        text(px, py - 3.0, "%g" % x, size=8, weight="bold")
    for y in [0] + ys + [H]:
        px, py = TV(-7.5, y)
        if y in (0, H):
            line(TV(-0.8, y), (px, py))
        text(px - 2.2, py, "%g" % y, size=8, weight="bold", ha="right")
    # datum marker
    ax.add_patch(Polygon([TV(0, 0), (x0 - 5.5, y0 - 2.4), (x0 - 2.4, y0 - 5.5)], closed=True, fc=INK, ec=INK, zorder=4))
    leader(TV(-1.0, 0.8), (9.5, 101.5), "DATUM (0, 0)", size=6.5, ha="left")
    # corner radius and edge break callouts
    rx, ry = TV(W - CR + CR * math.cos(math.radians(-45)), CR - CR * math.sin(math.radians(45)))
    leader((rx, ry), (x0 + SC * (W - 26.0), y0 - 7.5), "4 x R%g" % CR, size=6.5)
    # section cut lines
    for (p, q, lab, up) in ((TV(-3, S.BOLTS[0][1]), TV(W + 2, S.BOLTS[0][1]), "A", True),):
        line(p, q, lw=1.1, ls=(0, (10, 2, 2, 2)))
        arrow((p[0], p[1]), (p[0], p[1] + 6.5), both=False, lw=1.0, scale=7)
        arrow((q[0], q[1]), (q[0], q[1] + 6.5), both=False, lw=1.0, scale=7)
        text(p[0] - 3.2, p[1] + 2.5, lab, size=9, weight="bold")
        text(q[0] + 3.2, q[1] + 2.5, lab, size=9, weight="bold")
    bx, by0 = TV(S.CX, -3)
    _, by1 = TV(S.CX, H + 2.6)
    line((bx, by0), (bx, by1), lw=1.1, ls=(0, (10, 2, 2, 2)))
    arrow((bx, by0), (bx - 6.5, by0), both=False, lw=1.0, scale=7)
    arrow((bx, by1), (bx - 6.5, by1), both=False, lw=1.0, scale=7)
    text(bx + 0.4, by0 - 2.6, "B", size=9, weight="bold")
    text(bx + 0.4, by1 + 2.4, "B", size=9, weight="bold")
    text(ok + SC * W / 2, 69.5, "TOP VIEW: the TRIPOD FACE (the face with the countersinks)   scale 2:1", size=7.5, weight="bold")

    # hole callouts (right column, top)
    text(166, 199.5, "HOLES", size=7.5, weight="bold", ha="left")
    h = S.BOLTS[3]                         # (45, 40)
    hx, hy = TV(*h)
    ang = math.radians(32)
    leader((hx + SC * S.CSK_D / 2 * math.cos(ang), hy + SC * S.CSK_D / 2 * math.sin(ang)), (166, 193.5),
           "4 x dia %.1f THRU, 90° CSK dia %.1f x %.2f deep,\nTRIPOD FACE ONLY (for M4 flat-head screws);\n%g x %g square, centred on the plate"
           % (S.M4_D, S.CSK_D, S.CSK_DEPTH, S.SQ, S.SQ), size=6.6)
    ang = math.radians(20)
    leader((tx + SC * S.TAP_CH_D / 2 * math.cos(ang), ty + SC * S.TAP_CH_D / 2 * math.sin(ang)), (166, 182.0),
           "1/4-20 UNC THRU, tap by hand; tap drill #7 = dia %.3f (5.1),\n90° CSK dia %.1f x %.2f deep on BOTH faces;\nat the plate centre (%g, %g)"
           % (S.TAP_D, S.TAP_CH_D, S.TAP_CH_DEPTH, S.CX, S.CY), size=6.6)

    # ================================================================== SECTIONS
    def hatch(poly_pts, spacing=1.7):
        patch = Polygon(poly_pts, closed=True, fc="white", ec=INK, lw=LW_OUT, zorder=3)
        ax.add_patch(patch)
        xs_, ys_ = [p[0] for p in poly_pts], [p[1] for p in poly_pts]
        x_lo, x_hi, y_lo, y_hi = min(xs_), max(xs_), min(ys_), max(ys_)
        k = x_lo - (y_hi - y_lo)
        while k < x_hi:
            ln, = ax.plot([k, k + (y_hi - y_lo)], [y_lo, y_hi], lw=0.3, color=INK, zorder=3)
            ln.set_clip_path(patch)
            k += spacing

    def section_polys(centres, rim_r, drill_r, ch_depth, total, bottom_break):
        """Material segments of a section across `total` mm with round holes at `centres`.\n        rim_r = radius at the tripod face; drill_r = straight radius; ch_depth = countersink depth below the face;\n        bottom_break = 45 deg break at the end-cap face (radius grows by it)."""
        cut = [(c - rim_r, c + rim_r, c - drill_r, c + drill_r) for c in centres]
        bounds = [0.0] + [v for c in centres for v in (c, c)] + [total]
        segs = []
        for i in range(len(centres) + 1):
            left = 0.0 if i == 0 else centres[i - 1]
            right = total if i == len(centres) else centres[i]
            pts = []
            # bottom edge, left to right
            if i == 0:
                pts += [(0, -T + EB), (EB, -T)]
            else:
                c = centres[i - 1]
                pts += [(c + drill_r, -T + bottom_break), (c + drill_r + bottom_break, -T)]
            if i == len(centres):
                pts += [(total - EB, -T), (total, -T + EB)]
            else:
                c = centres[i]
                pts += [(c - drill_r - bottom_break, -T), (c - drill_r, -T + bottom_break)]
            # up the hole wall and out along the countersink to the face, then back along the top
            if i == len(centres):
                pts += [(total, -EB), (total - EB, 0)]
            else:
                c = centres[i]
                pts += [(c - drill_r, -ch_depth), (c - rim_r, 0)]
            if i == 0:
                pts += [(EB, 0), (0, -EB)]
            else:
                c = centres[i - 1]
                pts += [(c + rim_r, 0), (c + drill_r, -ch_depth)]
            segs.append(pts)
        return segs

    # ---- A-A: along x at y = 10, through the two lower M4 holes, tripod face up
    ax0, ay0 = ok, 53.0                    # datum x, tripod-face level
    def AA(x, z):
        return (ax0 + SC * x, ay0 + SC * z)
    centres = sorted({h[0] for h in S.BOLTS})
    segs = section_polys(centres, S.CSK_D / 2, S.M4_D / 2, S.CSK_DEPTH, W, EB)
    for pts in segs:
        hatch([AA(x, z) for (x, z) in pts])
    for c in centres:
        line(AA(c, 1.6), AA(c, -T - 1.6), ls=CL)
    text(AA(W / 2, 0)[0], 14.0, "SECTION A-A  (cut at y = %g, through the two lower M4 holes)   scale 2:1" % S.BOLTS[0][1],
         size=7.5, weight="bold")
    text(AA(W, 0)[0], AA(0, 0)[1] + 1.8, "TRIPOD FACE", size=6.2, ha="right")
    text(AA(0, -T)[0] + 1.0, AA(0, -T)[1] - 2.2, "END-CAP FACE", size=6.2, ha="left")
    # thickness dimension (left)
    xl = ax0 - 6.0
    line(AA(0, 0), (xl - 1.5, AA(0, 0)[1]))
    line(AA(0, -T), (xl - 1.5, AA(0, -T)[1]))
    arrow((xl, AA(0, 0)[1]), (xl, AA(0, -T)[1]))
    text(xl - 1.2, (AA(0, 0)[1] + AA(0, -T)[1]) / 2 + 1.5, "%.2f" % T, size=7, ha="right", weight="bold")
    text(xl - 1.2, (AA(0, 0)[1] + AA(0, -T)[1]) / 2 - 2.0, "caliper\nthe stock", size=5.2, ha="right")
    # countersink diameter, above the left hole
    c15 = centres[0]
    zt = 4.5
    for sgn in (-1, 1):
        line(AA(c15 + sgn * S.CSK_D / 2, 0.4), AA(c15 + sgn * S.CSK_D / 2, zt + 0.8), lw=LW_THIN)
    arrow(AA(c15 - S.CSK_D / 2, zt), AA(c15 + S.CSK_D / 2, zt))
    text(AA(c15, 0)[0] + 2, AA(0, zt)[1] + 3.2,
         "dia %.1f x 90° CSK, %.2f deep (both holes the same)" % (S.CSK_D, S.CSK_DEPTH), size=6.5, ha="center")
    # the countersink depth, between the left hole's csk rim and the face
    zd = AA(0, -S.CSK_DEPTH)[1]
    # clearance diameter, below the left hole (arrows point in from outside: the gap is small)
    yb = AA(0, -T)[1] - 4.5
    for sgn in (-1, 1):
        line(AA(c15 + sgn * S.M4_D / 2, -T - 0.4), (AA(c15 + sgn * S.M4_D / 2, 0)[0], yb - 0.8), lw=LW_THIN)
    xa, xb = AA(c15 - S.M4_D / 2, 0)[0], AA(c15 + S.M4_D / 2, 0)[0]
    arrow((xa - 5.5, yb), (xa, yb), both=False)
    arrow((xb + 5.5, yb), (xb, yb), both=False)
    line((xa - 5.5, yb), (xb + 5.5, yb), lw=LW_THIN)
    text(xb + 7.5, yb, "dia %.1f THRU (M4 clearance)" % S.M4_D, size=6.5, ha="left")
    # edge break leader at the right end
    leader(AA(W - 0.05, -T + EB / 2), (AA(W - 30, 0)[0], AA(0, -T)[1] - 10.5), "edge break 0.3 x 45°, all edges", size=6.5)

    # ---- B-B: along y at x = 30, through the tapped hole, tripod face up (looking toward -x: +y to the right)
    bx0, by0_ = 181.0, 152.0
    def BB(y, z):
        return (bx0 + SC * y, by0_ + SC * z)
    segsb = section_polys([S.CY], S.TAP_CH_D / 2, S.TAP_D / 2, S.TAP_CH_DEPTH, H, S.TAP_CH_DEPTH)
    for pts in segsb:
        hatch([BB(y, z) for (y, z) in pts])
    line(BB(S.CY, 3.0), BB(S.CY, -T - 3.0), ls=CL)
    # thread major diameter: thin line (ISO 6410)
    for sgn in (-1, 1):
        line(BB(S.CY + sgn * S.TAP_MAJOR / 2, -(S.TAP_CH_D / 2 - S.TAP_MAJOR / 2)),
             BB(S.CY + sgn * S.TAP_MAJOR / 2, -T + (S.TAP_CH_D / 2 - S.TAP_MAJOR / 2)), lw=LW_THIN)
    text(BB(S.CY, 0)[0], by0_ - T * SC - 7.0, "SECTION B-B  (cut at x = %g, through the tapped hole)   scale 2:1" % S.CX,
         size=7.5, weight="bold")
    text(BB(H, 0)[0], BB(0, 0)[1] + 1.8, "TRIPOD FACE", size=6.2, ha="right")
    text(BB(H, -T)[0], BB(0, -T)[1] - 2.0, "END-CAP FACE", size=6.2, ha="right")
    xl = bx0 - 6.0
    line(BB(0, 0), (xl - 1.5, BB(0, 0)[1]))
    line(BB(0, -T), (xl - 1.5, BB(0, -T)[1]))
    arrow((xl, BB(0, 0)[1]), (xl, BB(0, -T)[1]))
    text(xl - 1.2, (BB(0, 0)[1] + BB(0, -T)[1]) / 2, "%.2f" % T, size=7, ha="right", weight="bold")
    leader(BB(S.CY + S.TAP_D / 2, -T * 0.4), (bx0 + SC * 14, by0_ + 21.5),
           "1/4-20 UNC THRU the full thickness (%.2f turns);\ntap drill #7 = dia %.3f, thread major dia %.2f"
           % (T / S.PITCH_1420, S.TAP_D, S.TAP_MAJOR), size=6.5, ha="left")
    leader(BB(S.CY - S.TAP_CH_D / 2 + 0.3, -0.3), (bx0 + SC * 3, by0_ + 11.5),
           "90° CSK dia %.1f x %.2f deep, both faces" % (S.TAP_CH_D, S.TAP_CH_DEPTH), size=6.5, ha="left")

    # ================================================================== NOTES
    notes = [
        "1. Material: 6061-T6 aluminium plate. Use the stock as it is, do not face it. The drawing assumes %.2f mm (1/4 in): caliper "
        "the plate and tell the team before cutting if it is not %.2f +/-0.2 (the screw length depends on it)." % (T, T),
        "2. All dimensions in mm. General tolerance +/-0.1. Every hole position is measured from the datum corner (0, 0).",
        "3. The top view is the tripod face. The 4 countersinks are on this face only and it must stay flat. Test-fit an M4 flat-head "
        "screw: its head must sit flush with or below the face.",
        "4. Tap the centre hole 1/4-20 UNC by hand, all the way through (tap drill #7 = %.3f). Chamfer both ends 90° to dia %.1f."
        % (S.TAP_D, S.TAP_CH_D),
        "5. Break all sharp edges 0.3 x 45° and deburr, including the holes on the end-cap face. No raised burr on the tripod face.",
        "6. As machined, no coating. Quantity 1. The plate is symmetric: it can go in the vise either way round.",
    ]
    text(166, 124.5, "NOTES", size=7.5, weight="bold", ha="left")
    yy = 120.0
    for n in notes:
        for i, ln in enumerate(textwrap.wrap(n, 78)):
            text(166, yy, ln if i == 0 else "    " + ln, size=6.3, ha="left")
            yy -= 3.05
        yy -= 0.6

    # ================================================================== TITLE BLOCK
    X0, Y0, BW = 166.0, 8.0, 123.0
    rows = [  # (height, [(label, value, width_fraction, value_size)])
        (6.0, [("PART", "STAND PLATE v1  (Odin Pro V1 forearm, elbow end)", 1.0, 9.5)]),
        (11.0, [("MATERIAL", "6061-T6 aluminium plate", 0.55, 8), ("DRAWING NO.", "ODIN-STAND-01", 0.45, 8)]),
        (13.0, [("STOCK THICKNESS", "%.2f mm (1/4 in)\nCALIPER THE STOCK (Q13)" % T, 0.7, 8), ("QUANTITY", "1", 0.3, 11)]),
        (12.0, [("UNITS", "mm", 0.25, 8.5), ("GENERAL TOLERANCE", "+/-0.1", 0.45, 8.5), ("SCALE", "2 : 1", 0.30, 8.5)]),
        (11.0, [("FINISH", "As machined. DEBURR ALL EDGES\n(0.3 x 45°)", 0.7, 7.5), ("MASS (calc.)", "≈ %.0f g" % S_MASS[0], 0.3, 8.5)]),
        (9.0, [("DRAWN BY", "Odin Pro V1 team", 0.4, 7.5), ("DATE", "2026-11-26", 0.3, 7.5), ("SHEET", "1 / 1", 0.3, 7.5)]),
    ]
    total_h = sum(r[0] for r in rows)
    y = Y0 + total_h
    ax.add_patch(plt.Rectangle((X0, Y0), BW, total_h, fill=False, lw=1.2, ec=INK, zorder=3))
    for (rh, cells) in rows:
        y -= rh
        x = X0
        for (lab, val, frac, fs) in cells:
            w = BW * frac
            ax.add_patch(plt.Rectangle((x, y), w, rh, fill=False, lw=0.6, ec=INK, zorder=3))
            text(x + 1.0, y + rh - 1.5, lab, size=4.8, ha="left", va="top")
            text(x + w / 2, y + rh / 2 - 0.8, val, size=fs, weight="bold")
            x += w

    fig.savefig(path_stem + ".pdf")
    fig.savefig(path_stem + ".png", dpi=220)
    plt.close(fig)


S_MASS = [0.0]


def main():
    plate = S.build_plate()
    S_MASS[0] = plate.volume / 1000 * P.DENSITY["AL6061"]
    out = os.path.join(_here, "export")
    os.makedirs(out, exist_ok=True)
    build(os.path.join(out, "stand_plate_drawing"))
    print("wrote", os.path.join(out, "stand_plate_drawing.pdf"), "and .png; mass %.1f g" % S_MASS[0])


if __name__ == "__main__":
    main()
