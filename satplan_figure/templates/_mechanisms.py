"""Shared numerical checks and vector primitives for domain schematics."""

from __future__ import annotations

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from .style_kit import apply_publication_style, save_publication_figure

INK = "#162d42"
MUTED = "#486375"
HAIR = "#b8c8d0"
PALE = "#eaf1f3"
BLUE = "#245f9b"
TEAL = "#00796f"
GOLD = "#bf690b"
RUST = "#b54a35"
PAPER = "#ffffff"
HEAT = LinearSegmentedColormap.from_list(
    "priority", ["#f3f5ed", "#f7da92", "#ed9c54", "#cc533c", "#79213f"]
)


def read(defaults, overrides):
    """Accept JSON numbers and fixed-rank lists only. Never evaluate model output."""
    if overrides is None:
        return defaults
    if not isinstance(overrides, dict):
        raise ValueError("Expected an object of parameter overrides.")
    extra = overrides.keys() - defaults.keys()
    if extra:
        raise ValueError(f"Unknown parameter(s): {sorted(extra)}")
    return {**defaults, **overrides}


def array(p, key, shape, lo=0, hi=999, integer=False):
    try:
        a = np.asarray(p[key], dtype=object)
        if a.shape != shape or any(type(x) not in (int, float) for x in a.flat):
            raise ValueError
        a = a.astype(float)
        if not (np.isfinite(a).all() and (a >= lo).all() and (a <= hi).all()):
            raise ValueError
        if integer and (a != np.floor(a)).any():
            raise ValueError
    except (ValueError, TypeError, OverflowError):
        kind = "integers" if integer else "numbers"
        raise ValueError(f"{key}: expected shape {shape}, {kind} in [{lo}, {hi}]") from None
    return a.astype(int) if integer else a


def count(p, key, lo, hi):
    if not isinstance(p[key], list) or not lo <= len(p[key]) <= hi:
        raise ValueError(f"{key}: expected {lo} to {hi} entries")
    return len(p[key])


def scalar(p, key, lo=0, hi=999, integer=False):
    return array(p, key, (), lo, hi, integer).item()


def heat_field(p):
    heat = array(p, "heat", (8, 8))
    if heat.max() == 0:
        raise ValueError("heat needs a positive cell")
    return heat


def fmt(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def canvas(profile, height):
    """Use a 500-unit page in approximate typographic points, y increasing down."""
    width, case = apply_publication_style(profile)
    fig = plt.figure(figsize=(width, width * height / 500))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 500), ylim=(height, 0))
    ax.set_axis_off()
    ax.label_case = case
    return ax


def label(ax, x, y, s, color=INK, size=7.6, ha="left", bold=False):
    ax.text(x, y, str(s), fontsize=size, color=color, va="center", ha=ha,
            weight="bold" if bold else "normal", zorder=6, parse_math=False)


def head(ax, x, y, letter, text):
    letter = letter if ax.label_case == "lower" else f"({letter})"
    label(ax, x, y, letter, TEAL, 10, bold=True)
    label(ax, x + 17, y, text, INK, 9.4, bold=True)


def line(ax, x1, y1, x2, y2, color=HAIR, lw=0.7, ls="-", z=2):
    ax.plot([x1, x2], [y1, y2], lw=lw, color=color, ls=ls, solid_capstyle="butt", zorder=z)


def rect(ax, x, y, w, h, fill=PALE, edge="none", lw=0.6, **kwargs):
    ax.add_patch(patches.Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge,
                                   lw=lw, **kwargs))


def dot(ax, x, y, r=3, fill=TEAL, edge=PAPER, lw=0.7):
    ax.add_patch(patches.Circle((x, y), r, fc=fill, ec=edge, lw=lw, zorder=4))


def arrow(ax, x1, y1, x2, y2, color=INK, lw=1, **kwargs):
    ax.add_patch(patches.FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                         mutation_scale=8, lw=lw, color=color,
                                         shrinkA=0, shrinkB=0, zorder=3, **kwargs))


def grid(ax, x, y, values, maximum, *, cmap=HEAT, step=17):
    """Editable cell polygons instead of an embedded raster image."""
    for (r, c), v in np.ndenumerate(values):
        rect(ax, x + c*step, y + r*step, step, step, cmap(v / maximum), PAPER, 0.45)


def scale(ax, x, y, low, high, *, cmap=HEAT, width=75):
    for i in range(50):
        rect(ax, x + width*i/50, y-3.5, width/50 + 0.1, 7, cmap(i/49))
    label(ax, x-6, y, low, MUTED, 7.2, "right")
    label(ax, x+width+6, y, high, MUTED, 7.2)


def save(ax, stem):
    return save_publication_figure(ax.figure, stem)
