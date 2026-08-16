"""Shared palette + rcParams for the Cosmos poster figures.

Design system (CVD-validated). Import and call `apply()` at the top of a figure
script, then `save(fig, "figN_name")` to emit both a vector PDF and a 300-dpi PNG.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import to_hex, to_rgb  # noqa: E402

# --- palette -----------------------------------------------------------------
BLUE = "#458588"      # categorical series 1
RED = "#cc241d"       # categorical series 2
CRITICAL = "#cc241d"  # status: critical
GOOD = "#98971a"      # status: good

INK = "#0b0b0b"       # primary ink
INK2 = "#52514e"      # secondary ink
INK3 = "#898781"      # muted ink

GRID = "#e1e0d9"
AXIS = "#c3c2b7"
SURFACE = "#fcfcfb"

# --- paths -------------------------------------------------------------------
HERE = Path(__file__).resolve().parent            # .../deliverables/figures
PROJ = HERE.parents[1]                            # .../cosmos-proj
PGD = PROJ                                        # repo root (was 17_pgd/); READ ONLY


def apply():
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans"],
        "font.size": 12,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.labelsize": 12,
        "axes.labelcolor": INK2,
        "axes.titlecolor": INK,
        "axes.edgecolor": AXIS,
        "axes.linewidth": 0.8,
        "axes.facecolor": SURFACE,
        "figure.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "text.color": INK,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "xtick.labelsize": 11,
        "ytick.labelsize": 11,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "grid.color": GRID,
        "grid.linewidth": 0.7,
        "legend.frameon": False,
        "figure.dpi": 110,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def despine(ax, keep=("left", "bottom")):
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(side in keep)
    for side in keep:
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(0.8)


def save(fig, stem):
    pdf = HERE / f"{stem}.pdf"
    png = HERE / f"{stem}.png"
    fig.savefig(pdf)
    fig.savefig(png, dpi=300)
    print(f"wrote {pdf}")
    print(f"wrote {png}")


def tint(color, frac, base=SURFACE):
    """Pale fill derived from an accent: alpha-composite `color` over the
    surface at opacity `frac`.  Same result as drawing the accent with
    alpha=frac, but usable where an opaque facecolor is required."""
    c = to_rgb(color)
    b = to_rgb(base)
    return to_hex(tuple(frac * ci + (1 - frac) * bi for ci, bi in zip(c, b)))


def truncate(s, n=40):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"
