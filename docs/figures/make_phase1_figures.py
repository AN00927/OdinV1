"""Figures for the Phase 1 architecture summary.

Run from the repo root:  python -I docs/figures/make_phase1_figures.py
Writes docs/figures/system_block_diagram.png and docs/figures/forearm_layout.png.
Concept diagrams only: positions and sizes are illustrative, not dimensions.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon  # noqa: E402

OUT = "docs/figures/"
C_BODY = "#E8F1FA"     # wearer
C_FORE = "#EEF5EA"     # forearm unit
C_HAND = "#FFF4E0"     # hand
C_EDGE = "#3A4A5A"
C_POWER = "#F6E3E3"


def box(ax, x, y, w, h, text, fc, fs=8.5, bold=False):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                       fc=fc, ec=C_EDGE, lw=1.0)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", wrap=True)
    return (x, y, w, h)


def arrow(ax, x0, y0, x1, y1, text=None, color=C_EDGE, both=False, fs=7.5, dy=0.12):
    a = FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="<|-|>" if both else "-|>",
                        mutation_scale=9, lw=1.0, color=color)
    ax.add_patch(a)
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, text, ha="center", va="bottom", fontsize=fs,
                color=color)


def block_diagram():
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    # zones
    for (x, w, label, fc) in ((0.1, 2.3, "Wearer's forearm\n(test subject)", C_BODY),
                              (2.6, 5.4, "Device forearm (on the stand)", C_FORE),
                              (8.2, 2.7, "Hand", C_HAND)):
        ax.add_patch(FancyBboxPatch((x, 0.15), w, 5.85, boxstyle="round,pad=0.02,rounding_size=0.15",
                                    fc=fc, ec="#9AA8B5", lw=0.8, ls="--"))
        ax.text(x + w / 2, 5.78, label, ha="center", va="top", fontsize=10, fontweight="bold",
                color="#2A3A4A")

    # wearer
    box(ax, 0.3, 4.15, 1.9, 0.75, "Muscle sensor 1\n(flexors: close)", "white")
    box(ax, 0.3, 3.15, 1.9, 0.75, "Muscle sensor 2\n(extensors: open)", "white")
    box(ax, 0.3, 1.6, 1.9, 0.75, "Vibration motor\n(grip feedback)", "white")

    # forearm unit
    box(ax, 3.9, 3.35, 1.9, 1.3, "ESP32-S3\nmicrocontroller\n(the brain)", "white", fs=9, bold=True)
    box(ax, 2.8, 4.85, 1.7, 0.6, "Mode button + LED", "white", fs=8)
    box(ax, 6.2, 3.55, 1.6, 0.9, "5 motor drivers\n(DRV8833)", "white")
    box(ax, 6.2, 2.15, 1.6, 1.05, "Drive module:\n5 N20 motors +\nencoders + spools", "white")
    box(ax, 2.8, 0.35, 1.6, 0.8, "2S Li-ion battery\n+ protection (BMS) + fuse", C_POWER, fs=8)
    box(ax, 4.6, 0.35, 1.5, 0.8, "Power switch,\n5 V + clean 3.3 V", C_POWER, fs=8)
    box(ax, 6.3, 0.35, 1.5, 0.8, "Current + battery\nmonitor (INA226,\nI2C to the brain)", C_POWER, fs=7.5)
    box(ax, 3.9, 1.75, 1.9, 0.85, "Analog selector\n(mux): pads,\ntemperatures", "white", fs=8)

    # hand
    box(ax, 8.45, 3.55, 2.2, 1.1, "4 fingers + thumb\n(pin joints, tendons,\nreturn cords)", "white")
    box(ax, 8.45, 1.75, 2.2, 0.85, "5 fingertip pads\n(touch / force)", "white")
    box(ax, 8.45, 0.55, 2.2, 0.75, "Thumb position sensor\n(Hall): lateral or\nopposed", "white", fs=8)

    # arrows
    arrow(ax, 2.2, 4.5, 3.9, 4.25, "muscle signal")
    arrow(ax, 2.2, 3.5, 3.9, 3.75)
    arrow(ax, 3.9, 3.55, 2.2, 1.98, "buzz", dy=-0.3)
    arrow(ax, 3.65, 4.85, 4.3, 4.65)
    arrow(ax, 5.8, 4.0, 6.2, 4.0, "PWM", dy=0.05)
    arrow(ax, 7.0, 3.55, 7.0, 3.2)
    arrow(ax, 6.2, 2.65, 5.8, 3.45, "encoder\ncounts", dy=-0.05)
    arrow(ax, 7.8, 2.7, 8.45, 3.95, "tendons in\nPTFE tubes", dy=0.0)
    arrow(ax, 8.45, 2.0, 5.8, 2.0, None)
    arrow(ax, 8.45, 0.95, 5.8, 1.85, None)
    arrow(ax, 4.85, 2.6, 4.85, 3.35)
    arrow(ax, 4.4, 0.75, 4.6, 0.75)
    arrow(ax, 5.35, 1.15, 5.35, 1.75, None)
    arrow(ax, 6.1, 0.75, 6.3, 0.75)
    arrow(ax, 7.05, 1.15, 7.05, 2.15, None)
    ax.text(7.12, 1.5, "motor\npower", fontsize=7.5, color=C_EDGE, va="center")

    ax.text(5.5, 0.02, "Concept diagram: what connects to what. Bluetooth logging goes to a laptop "
            "(not shown). Sizes are not to scale.", ha="center", va="bottom", fontsize=7.5,
            color="#555")
    fig.tight_layout()
    fig.savefig(OUT + "system_block_diagram.png", dpi=200)
    plt.close(fig)


def forearm_layout():
    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.set_xlim(-130, 300)
    ax.set_ylim(-60, 75)
    ax.set_aspect("equal")
    ax.axis("off")

    # hand silhouette (very simplified side view): palm + fingers
    ax.add_patch(Polygon([(-120, -8), (-95, -10), (-2, -22), (0, 22), (-95, 12), (-120, 8)],
                         closed=True, fc=C_HAND, ec=C_EDGE, lw=1))
    ax.text(-60, 0, "Hand ≈ 200 g\n(no motors inside)", ha="center", va="center", fontsize=8.5)

    # forearm tapered shell: wrist 43 mm tall -> elbow 78 mm
    L = 260
    ax.add_patch(Polygon([(0, -21.5), (L, -39), (L, 39), (0, 21.5)], closed=True, fc="white",
                         ec=C_EDGE, lw=1.2))

    def bay(x0, x1, label, fc):
        h0 = 21.5 + (39 - 21.5) * x0 / L - 4
        h1 = 21.5 + (39 - 21.5) * x1 / L - 4
        ax.add_patch(Polygon([(x0, -h0), (x1, -h1), (x1, h1), (x0, h0)], closed=True, fc=fc,
                             ec="#6B7B8B", lw=0.8))
        ax.text((x0 + x1) / 2, 0, label, ha="center", va="center", fontsize=8)

    bay(4, 14, "", "#DDE6EE")
    ax.text(9, -33, "wrist plate:\ntendon couplers,\nhand mount", ha="center", va="top", fontsize=7.5)
    bay(16, 70, "Drive module\n5 × N20 + spools\n≈ 50 mm", C_FORE)
    bay(74, 150, "Electronics bay\nESP32-S3, drivers,\nregulators", "#EAF0F8")
    bay(154, 236, "Battery bay\n2 × 18650\n(padded, separate)", C_POWER)
    bay(240, 256, "", "#DDE6EE")
    ax.text(240, -44, "elbow cap +\n1/4\"-20 tripod thread", ha="right", va="top", fontsize=7.5)

    # tendons
    for dy in (-6, -3, 0, 3, 6):
        ax.plot([16, -5], [dy * 0.6, dy * 0.9], color="#B5651D", lw=0.8)
    ax.text(-50, 26, "tendons in PTFE tubes\nthrough the fixed wrist", ha="center", va="bottom",
            fontsize=7.5, color="#B5651D")
    # switch + LED on top near wrist
    ax.add_patch(FancyBboxPatch((22, 24.0), 10, 3.5, boxstyle="round,pad=0.5", fc="#C9D7E5",
                                ec=C_EDGE, lw=0.8))
    ax.text(40, 31, "mode button + LED\n(back of the forearm)", ha="center", va="bottom",
            fontsize=7.5)
    # stand
    ax.plot([248, 248], [-39, -58], color="#555", lw=2)
    ax.text(254, -54, "camera tripod\n(stand)", ha="left", va="center", fontsize=7.5, color="#555")
    ax.annotate("", xy=(0, 50), xytext=(L, 50), arrowprops=dict(arrowstyle="<->", color="#555", lw=0.8))
    ax.text(L / 2, 52, "forearm ≈ 260 mm (estimate; set in Phase 2)", ha="center", va="bottom", fontsize=7.5,
            color="#555")
    ax.text(60, -60, "Side view, concept only. Wrist ≈ 62 × 43 mm, near the elbow ≈ 78 mm "
            "(from Ahaan's measurements). Total ≈ 600 g estimated.",
            ha="center", va="bottom", fontsize=7.5, color="#555")
    fig.tight_layout()
    fig.savefig(OUT + "forearm_layout.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    block_diagram()
    forearm_layout()
    print("figures written")
