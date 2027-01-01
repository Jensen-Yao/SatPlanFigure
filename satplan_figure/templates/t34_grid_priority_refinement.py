"""Cloud-aware quadtree refinement of observation priorities."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import _mechanisms as m

TEMPLATE_META = {
    "id": "tpl_34_grid_priority_refinement",
    "name": "t34_grid_priority_refinement",
    "title": "Cloud-aware quadtree refinement of observation priorities",
    "caption": "Cloud-free probability discounts the spatial heat field. Recursively subdividing tiles with high expected reward preserves fine resolution near priority targets.",
    "topics": ["grid-heatmap-planning", "sat-mission-planning"],
    "figure_type": "spatiotemporal-grid",
    "profile": "nature-science",
}

DEFAULT_PARAMS = {
    "threshold": 0.55,
    "heat": [
        [1, 1, 2, 2, 3, 4, 3, 2],
        [2, 3, 4, 4, 7, 9, 6, 3],
        [1, 3, 6, 6, 9, 8, 5, 1],
        [2, 4, 8, 7, 5, 3, 3, 2],
        [2, 7, 9, 6, 4, 1, 2, 3],
        [3, 8, 7, 4, 2, 2, 5, 4],
        [2, 6, 4, 2, 1, 3, 7, 5],
        [1, 2, 1, 1, 2, 4, 5, 3],
    ],
    "cloud": [
        [0.1, 0.1, 0.2, 0.3, 0.6, 0.7, 0.6, 0.4],
        [0.1, 0.1, 0.2, 0.5, 0.7, 0.9, 0.8, 0.7],
        [0.2, 0.1, 0.1, 0.3, 0.6, 0.8, 0.7, 0.5],
        [0.4, 0.3, 0.2, 0.1, 0.2, 0.6, 0.5, 0.4],
        [0.7, 0.6, 0.3, 0.2, 0.1, 0.3, 0.2, 0.2],
        [0.8, 0.8, 0.4, 0.1, 0.1, 0.2, 0.1, 0.2],
        [0.6, 0.7, 0.5, 0.3, 0.1, 0.1, 0.1, 0.3],
        [0.5, 0.7, 0.6, 0.4, 0.2, 0.2, 0.3, 0.3],
    ],
}

PARAM_GUIDE = {
    "heat": "8 × 8 nonnegative demand matrix, 0–999, first row at top. At least one positive cell.",
    "cloud": "8 × 8 cloud obstruction probabilities, 0–1, first row at top.",
    "threshold": "Split tiles if any weighted cell reaches this fraction of maximum raw heat, 0–1.",
}


def _partition(field, limit):
    """Partition the grid into nonoverlapping dyadic leaves by peak value."""
    leaves = []

    def visit(r, c, size):
        tile = field[r:r+size, c:c+size]
        if size == 1 or tile.max() < limit:
            leaves.append((r, c, size, tile.mean()))
            return
        half = size // 2
        for y in (r, r+half):
            for x in (c, c+half):
                visit(y, x, half)

    visit(0, 0, len(field))
    return leaves


def render(out_stem: Path, profile_id="nature-science", *, params=None):
    p = m.read(DEFAULT_PARAMS, params)
    heat = m.heat_field(p)
    cloud = m.array(p, "cloud", (8, 8), hi=1)
    threshold = m.scalar(p, "threshold", 0, 1)
    peak = heat.max()
    expected = heat*(1-cloud)
    limit = threshold*peak
    leaves = _partition(expected, limit)
    prob = m.LinearSegmentedColormap.from_list("clear", ["#f3f7f5", "#86bfcb", "#174f83"])
    ax = m.canvas(profile_id, 285)
    m.head(ax, 7, 10, "a", "Expected reward")
    m.head(ax, 236, 10, "b", "Refinement by peak reward")
    m.grid(ax, 7, 42, heat, peak, step=10)
    m.grid(ax, 126, 42, 1-cloud, 1, cmap=prob, step=10)
    m.label(ax, 47, 30, "Demand", m.MUTED, 7.8, "center", True)
    m.label(ax, 166, 30, "Clear probability", m.MUTED, 7.8, "center", True)
    m.label(ax, 106, 82, "×", m.INK, 16, "center", True)
    m.scale(ax, 18, 134, "0", m.fmt(peak), width=46)
    m.scale(ax, 137, 134, "0", "1", cmap=prob, width=55)
    m.arrow(ax, 213, 82, 230, 82, m.INK)
    m.grid(ax, 237, 42, expected, peak, step=13.5)
    m.label(ax, 291, 30, "Weighted cells", m.MUTED, 7.8, "center", True)
    m.arrow(ax, 353, 96, 378, 96, m.INK)
    for r, c, size, value in leaves:
        m.rect(ax, 386+13.5*c, 42+13.5*r, 13.5*size, 13.5*size, m.HEAT(value/peak), m.INK, 0.6)
    m.label(ax, 440, 30, "Leaf means", m.MUTED, 7.8, "center", True)
    m.line(ax, 7, 165, 494, 165)
    m.head(ax, 7, 181, "c", "Adaptive observation tiles")
    m.label(ax, 495, 181, f"Split threshold   {threshold:.1%} of peak demand", m.MUTED, 7.7, "right")
    for i, side in enumerate((8, 4, 2, 1)):
        x = 7 + i*128
        count = sum(size == side for _, _, size, _ in leaves)
        color = m.TEAL if count else m.HAIR
        # Keep the same footprint at all four depths to compare resolution.
        m.rect(ax, x, 204, 36, 36, "#f0f6f5", color, 0.85)
        for offset in range(side, 8, side):
            m.line(ax, x+4.5*offset, 204, x+4.5*offset, 240, color, 0.45)
            m.line(ax, x, 204+4.5*offset, x+36, 204+4.5*offset, color, 0.45)
        m.label(ax, x+44, 214, f"{side} × {side}", m.INK, 8.5, bold=True)
        m.label(ax, x+44, 230, f"{count} tile" + ("" if count == 1 else "s"), m.MUTED)
        if i < 3:
            m.arrow(ax, x+92, 222, x+115, 222, m.MUTED, 0.8)
    m.rect(ax, 7, 255, 487, 24, m.PALE)
    m.label(ax, 15, 267, f"64 input cells    /    {len(leaves)} output tiles", m.INK, 8.2, bold=True)
    m.label(ax, 485, 267, f"Tile count reduction    {1-len(leaves)/64:.1%}", m.TEAL, 8.2, "right", True)
    return m.save(ax, out_stem)
