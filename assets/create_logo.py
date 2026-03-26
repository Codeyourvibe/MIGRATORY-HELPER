"""Generate the visual identity for Software de Viajes using Meridian Transit philosophy."""

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
from matplotlib.font_manager import FontProperties

# ── Paths ──
FONTS = Path(r"C:\Users\Diego\.claude\plugins\marketplaces\anthropic-agent-skills\skills\canvas-design\canvas-fonts")
OUTPUT = Path(__file__).parent

# ── Fonts ──
font_title = FontProperties(fname=str(FONTS / "Jura-Medium.ttf"))
font_thin = FontProperties(fname=str(FONTS / "Jura-Light.ttf"))
font_mono = FontProperties(fname=str(FONTS / "GeistMono-Regular.ttf"))
font_accent = FontProperties(fname=str(FONTS / "InstrumentSans-Regular.ttf"))

# ── Palette: Meridian Transit ──
NAVY = "#0B1D3A"
DEEP_BLUE = "#132E5B"
SLATE = "#2C3E5A"
MUTED_GOLD = "#C8A961"
WARM_AMBER = "#E8B94B"
LIGHT_SAND = "#F0E6D0"
OFF_WHITE = "#F7F4EE"
FADED_INK = "#6B7B8D"
RUNWAY_RED = "#C4484A"


def draw_flight_arc(ax, x0, y0, x1, y1, color, lw=0.8, alpha=0.4):
    """Draw a curved flight path between two points."""
    mid_x = (x0 + x1) / 2
    mid_y = (y0 + y1) / 2 + 1.5
    t_vals = [i / 60 for i in range(61)]
    xs = [(1 - t)**2 * x0 + 2 * (1 - t) * t * mid_x + t**2 * x1 for t in t_vals]
    ys = [(1 - t)**2 * y0 + 2 * (1 - t) * t * mid_y + t**2 * y1 for t in t_vals]
    ax.plot(xs, ys, color=color, lw=lw, alpha=alpha, solid_capstyle="round")


def draw_compass_rose(ax, cx, cy, radius, color, alpha=0.3):
    """Draw a stylized compass rose."""
    for angle in range(0, 360, 15):
        rad = math.radians(angle)
        length = radius if angle % 90 == 0 else radius * 0.5 if angle % 45 == 0 else radius * 0.3
        lw = 1.2 if angle % 90 == 0 else 0.5
        ax.plot(
            [cx, cx + length * math.cos(rad)],
            [cy, cy + length * math.sin(rad)],
            color=color, lw=lw, alpha=alpha, solid_capstyle="round"
        )


def draw_stamp_circle(ax, cx, cy, r, text, color, alpha=0.15, fontsize=4):
    """Draw a passport stamp-style circle with text."""
    circle = plt.Circle((cx, cy), r, fill=False, edgecolor=color, lw=0.7, alpha=alpha)
    ax.add_patch(circle)
    inner = plt.Circle((cx, cy), r * 0.85, fill=False, edgecolor=color, lw=0.3, alpha=alpha * 0.7)
    ax.add_patch(inner)
    ax.text(cx, cy, text, fontsize=fontsize, color=color, alpha=alpha * 1.5,
            ha="center", va="center", fontproperties=font_mono)


def draw_grid_overlay(ax, x0, y0, x1, y1, color, alpha=0.06):
    """Draw a subtle cartographic grid."""
    for x in [x0 + i * (x1 - x0) / 12 for i in range(13)]:
        ax.plot([x, x], [y0, y1], color=color, lw=0.3, alpha=alpha)
    for y in [y0 + i * (y1 - y0) / 8 for i in range(9)]:
        ax.plot([x0, x1], [y, y], color=color, lw=0.3, alpha=alpha)


def draw_dotted_path(ax, points, color, alpha=0.5):
    """Draw a dotted travel path through waypoints."""
    for i in range(len(points) - 1):
        x0, y0 = points[i]
        x1, y1 = points[i + 1]
        ax.plot([x0, x1], [y0, y1], color=color, lw=0.6, alpha=alpha,
                linestyle=(0, (2, 3)), solid_capstyle="round")
        ax.plot(x0, y0, "o", color=color, markersize=2.5, alpha=alpha * 1.2)
    ax.plot(points[-1][0], points[-1][1], "o", color=color, markersize=2.5, alpha=alpha * 1.2)


def main():
    fig, ax = plt.subplots(1, 1, figsize=(11, 14), dpi=300)
    fig.patch.set_facecolor(NAVY)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 14)
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Background gradient rectangles ──
    for i in range(20):
        frac = i / 20
        c = [
            int(NAVY[j:j+2], 16) * (1 - frac * 0.3) / 255
            for j in (1, 3, 5)
        ]
        rect = patches.Rectangle((0, 14 - (i + 1) * 0.7), 11, 0.7,
                                  facecolor=c, edgecolor="none")
        ax.add_patch(rect)

    # ── Cartographic grid ──
    draw_grid_overlay(ax, 0.5, 0.5, 10.5, 13.5, OFF_WHITE, alpha=0.04)

    # ── Flight arcs — layered routes ──
    arcs = [
        (1.5, 4, 8, 10.5, MUTED_GOLD, 0.8, 0.25),
        (2, 3, 9.5, 8, FADED_INK, 0.6, 0.2),
        (0.5, 7, 7, 12, OFF_WHITE, 0.5, 0.12),
        (3, 2, 10, 6, WARM_AMBER, 0.7, 0.18),
        (1, 9, 6, 5, FADED_INK, 0.5, 0.15),
        (4, 11, 9, 3, MUTED_GOLD, 0.6, 0.15),
        (2.5, 6, 8.5, 11.5, OFF_WHITE, 0.4, 0.1),
    ]
    for x0, y0, x1, y1, col, lw, al in arcs:
        draw_flight_arc(ax, x0, y0, x1, y1, col, lw, al)

    # ── Compass rose — upper right ──
    draw_compass_rose(ax, 8.8, 11.8, 1.2, MUTED_GOLD, alpha=0.2)

    # ── Passport stamps ──
    stamps = [
        (2.2, 11, 0.7, "ARG", FADED_INK, 0.12),
        (8.5, 4.5, 0.55, "EUR", MUTED_GOLD, 0.1),
        (1.5, 3.5, 0.5, "MEX", FADED_INK, 0.1),
        (9, 8, 0.6, "USA", OFF_WHITE, 0.08),
        (4, 1.8, 0.45, "JPN", WARM_AMBER, 0.1),
        (7, 12, 0.5, "BRA", FADED_INK, 0.09),
    ]
    for cx, cy, r, txt, col, al in stamps:
        draw_stamp_circle(ax, cx, cy, r, txt, col, al)

    # ── Dotted paths ──
    draw_dotted_path(ax, [(1.5, 6), (3, 7.5), (5, 7), (7, 8.5), (9, 8)], MUTED_GOLD, 0.3)
    draw_dotted_path(ax, [(2, 2.5), (4, 4), (6.5, 3.5), (8.5, 5)], FADED_INK, 0.25)

    # ── Central globe element ──
    # Outer glow ring
    for i in range(3):
        glow = plt.Circle((5.5, 7.4), 2.8 + i * 0.15, fill=False,
                           edgecolor=MUTED_GOLD, lw=0.2, alpha=0.04)
        ax.add_patch(glow)
    globe = plt.Circle((5.5, 7.4), 2.5, fill=False, edgecolor=MUTED_GOLD, lw=1.2, alpha=0.3)
    ax.add_patch(globe)
    globe_inner = plt.Circle((5.5, 7.4), 2.3, fill=False, edgecolor=MUTED_GOLD, lw=0.4, alpha=0.15)
    ax.add_patch(globe_inner)
    # Meridian lines on globe
    for offset in [-1.5, -1.0, -0.5, 0, 0.5, 1.0, 1.5]:
        w = max(0.3, 2.0 - abs(offset) * 0.7)
        ellipse = patches.Arc((5.5 + offset * 0.3, 7.4), w, 4.4,
                               angle=0, theta1=270, theta2=450,
                               edgecolor=MUTED_GOLD, lw=0.35, alpha=0.15)
        ax.add_patch(ellipse)
    # Latitude lines
    for y_off in [-1.6, -1.0, -0.5, 0, 0.5, 1.0, 1.6]:
        r_globe = 2.3
        disc = r_globe**2 - y_off**2
        if disc > 0:
            half_w = math.sqrt(disc)
            ax.plot([5.5 - half_w, 5.5 + half_w], [7.4 + y_off, 7.4 + y_off],
                    color=MUTED_GOLD, lw=0.35, alpha=0.13)

    # ── Central accent ring ──
    accent_ring = plt.Circle((5.5, 7.4), 3.0, fill=False, edgecolor=WARM_AMBER, lw=0.5, alpha=0.18)
    ax.add_patch(accent_ring)

    # ── Small coordinate markers ──
    coords = [
        (1.2, 12.5, "48.8566°N"), (9.2, 2, "35.6762°N"),
        (0.8, 5.5, "19.4326°N"), (9.8, 10, "-34.6037°S"),
    ]
    for x, y, label in coords:
        ax.text(x, y, label, fontsize=3.5, color=FADED_INK, alpha=0.35,
                fontproperties=font_mono, ha="center")

    # ══════════════════════════════════════════
    # ── TITLE BLOCK — the visual anchor ──
    # ══════════════════════════════════════════

    # Thin horizontal rules
    ax.plot([1.5, 9.5], [10.6, 10.6], color=MUTED_GOLD, lw=0.6, alpha=0.45)
    ax.plot([1.5, 9.5], [4.3, 4.3], color=MUTED_GOLD, lw=0.6, alpha=0.45)

    # Small decorative diamonds on rules
    for x in [1.5, 9.5]:
        ax.plot(x, 10.6, "D", color=MUTED_GOLD, markersize=3, alpha=0.4)
        ax.plot(x, 4.3, "D", color=MUTED_GOLD, markersize=3, alpha=0.4)

    # Main title
    ax.text(5.5, 9.0, "S O F T W A R E", fontsize=30, color=OFF_WHITE, alpha=0.95,
            ha="center", va="center", fontproperties=font_thin)
    ax.text(5.5, 7.8, "D E   V I A J E S", fontsize=30, color=MUTED_GOLD, alpha=0.92,
            ha="center", va="center", fontproperties=font_title)

    # Subtitle line
    ax.text(5.5, 6.7, "DOCUMENTACIÓN  INTERNACIONAL  DE  VIAJE",
            fontsize=6, color=LIGHT_SAND, alpha=0.55,
            ha="center", va="center", fontproperties=font_accent)

    # Thin separator
    ax.plot([3.5, 7.5], [6.25, 6.25], color=MUTED_GOLD, lw=0.4, alpha=0.35)

    # Tagline
    ax.text(5.5, 5.7, "P O W E R E D   B Y   C L A U D E   A I",
            fontsize=4.5, color=WARM_AMBER, alpha=0.55,
            ha="center", va="center", fontproperties=font_mono)

    # ── Bottom bar ──
    bottom_bar = patches.Rectangle((0, 0), 11, 0.9, facecolor=DEEP_BLUE, edgecolor="none", alpha=0.8)
    ax.add_patch(bottom_bar)
    ax.text(5.5, 0.45, "CONSULTA  ·  REQUISITOS  ·  DOCUMENTACIÓN  ·  SEGURIDAD",
            fontsize=4, color=FADED_INK, alpha=0.5,
            ha="center", va="center", fontproperties=font_accent)

    # ── Top bar ──
    top_bar = patches.Rectangle((0, 13.2), 11, 0.8, facecolor=DEEP_BLUE, edgecolor="none", alpha=0.6)
    ax.add_patch(top_bar)
    ax.text(1, 13.6, "MERIDIAN TRANSIT", fontsize=4, color=FADED_INK, alpha=0.35,
            ha="left", va="center", fontproperties=font_mono)
    ax.text(10, 13.6, "2026", fontsize=4, color=FADED_INK, alpha=0.35,
            ha="right", va="center", fontproperties=font_mono)

    # ── Small runway-red accent dot ──
    ax.plot(5.5, 5.3, "o", color=RUNWAY_RED, markersize=4, alpha=0.7)
    # Subtle red glow
    glow_dot = plt.Circle((5.5, 5.3), 0.15, facecolor=RUNWAY_RED, edgecolor="none", alpha=0.08)
    ax.add_patch(glow_dot)

    # ── Decorative corner marks ──
    corner_len = 0.6
    corner_col = MUTED_GOLD
    corner_al = 0.25
    corner_lw = 0.6
    margins = [(0.8, 0.8), (10.2, 0.8), (0.8, 13.2), (10.2, 13.2)]
    for cx, cy in margins:
        dx = corner_len if cx < 5.5 else -corner_len
        dy = corner_len if cy < 7 else -corner_len
        ax.plot([cx, cx + dx], [cy, cy], color=corner_col, lw=corner_lw, alpha=corner_al)
        ax.plot([cx, cx], [cy, cy + dy], color=corner_col, lw=corner_lw, alpha=corner_al)

    # ── Save ──
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    out_png = OUTPUT / "software-de-viajes-identity.png"
    fig.savefig(str(out_png), dpi=300, bbox_inches="tight", pad_inches=0,
                facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {out_png}")


if __name__ == "__main__":
    main()
