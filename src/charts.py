"""Shared chart style, so every figure in the project looks the same."""

import matplotlib.pyplot as plt

INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
BLUE, ORANGE, AQUA, RED = "#257de0", "#f47230", "#00b894", "#ec4647"
# A country keeps the same colour in every chart.
COUNTRY_COLORS = {"US": BLUE, "Saudi Arabia": ORANGE, "Russian Federation": AQUA}
SOURCE = "Source: Energy Institute, Statistical Review of World Energy 2026"


def use_project_style():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 180, "savefig.bbox": "tight",
        "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
        "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID,
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "axes.axisbelow": True,
        "lines.linewidth": 2, "lines.solid_capstyle": "round",
        "xtick.major.size": 0, "ytick.major.size": 0,
    })


def finish(fig, title, subtitle, path=None, source=SOURCE):
    """Add the title, subtitle and source, then optionally save."""
    height = fig.get_figheight()
    fig.text(0.01, 1 + 0.34 / height, title, fontsize=13, fontweight="bold")
    fig.text(0.01, 1 + 0.08 / height, subtitle, fontsize=10, color=MUTED)
    fig.text(0.01, -0.22 / height, source, fontsize=8, color=MUTED)
    if path is not None:
        fig.savefig(path, facecolor="white")


def label_end(ax, x, y, text, color, dy=0):
    """Mark the last point of a line and name it."""
    ax.plot([x], [y], "o", color=color, markersize=8, markeredgecolor="white", markeredgewidth=2)
    ax.annotate(text, (x, y), xytext=(8, dy), textcoords="offset points", va="center")
