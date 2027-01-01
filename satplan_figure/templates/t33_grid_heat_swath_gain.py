"""Greedy satellite swath selection by marginal heat gain."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import _mechanisms as m

TEMPLATE_META = {
    "id": "tpl_33_grid_heat_swath_gain",
    "name": "t33_grid_heat_swath_gain",
    "title": "Greedy satellite swath selection by marginal heat gain",
    "caption": "Three linked coverage states show the highest residual demand, first strip footprint and remaining unobserved cells after a budgeted sequence of imaging passes.",
    "topics": ["grid-heatmap-planning", "sat-mission-planning", "imaging-downlink"],
    "figure_type": "spatiotemporal-grid",
    "profile": "nature-science",
}

DEFAULT_PARAMS = {
    "strip_width": 2,
    "budget": 3,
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
}

PARAM_GUIDE = {
    "heat": "8 × 8 nonnegative demand matrix, 0–999, first row at top. At least one positive cell.",
    "strip_width": "Strip width in grid columns, integer 1–3.",
    "budget": "Maximum passes, integer 1–3.",
}


def _passes(heat, width, budget):
    """Rasterize two crossing families of diagonal tracks on cell centres."""
    row, col = np.indices(heat.shape)
    tracks = []
    for slope in (-1, 1):
        # Include tracks entering the grid through its sides.
        for offset in range(1-width-3, 8):
            start = offset + (row if slope > 0 else 7-row)//2
            mask = (col >= start) & (col < start + width)
            tracks.append(mask)
    remaining = heat.copy()
    passes = []
    for _ in range(budget):
        mask = max(tracks, key=lambda a: remaining[a].sum())
        gain = remaining[mask].sum()
        if gain <= 0:
            break
        passes.append((mask, gain))
        remaining[mask] = 0
    return passes, remaining


def _edge(ax, x, y, mask):
    """Trace the outside of a strip without obscuring heat values."""
    for r, c in zip(*np.where(mask)):
        for dr, dc in [(-1, 0), (0, 1), (1, 0), (0, -1)]:
            if 0 <= r+dr < 8 and 0 <= c+dc < 8 and mask[r+dr, c+dc]:
                continue
            u = x + (c + 0.5 + 0.5*dc) * 17
            v = y + (r + 0.5 + 0.5*dr) * 17
            m.line(ax, u-8.5*dr, v-8.5*dc, u+8.5*dr, v+8.5*dc, m.INK, 1.25)


def render(out_stem: Path, profile_id="nature-science", *, params=None):
    p = m.read(DEFAULT_PARAMS, params)
    heat = m.heat_field(p)
    width = m.scalar(p, "strip_width", 1, 3, integer=True)
    budget = m.scalar(p, "budget", 1, 3, integer=True)
    passes, residual = _passes(heat, width, budget)
    covered = np.logical_or.reduce([mask for mask, _ in passes])
    ax = m.canvas(profile_id, 275)
    for j, (title, field) in enumerate([
        ("Demand field", heat), ("First swath", heat), ("Residual demand", residual)
    ]):
        x = 8 + 174*j
        m.head(ax, x, 11, "abc"[j], title)
        m.grid(ax, x, 28, field, heat.max())
        if j == 1:
            _edge(ax, x, 28, passes[0][0])
        if j == 2:
            for r, c in zip(*np.where(covered)):
                m.rect(ax, x+17*c, 28+17*r, 17, 17, "#daece9", m.PAPER, 0.45)
                m.dot(ax, x+17*c+8.5, 28+17*r+8.5, 1.55, m.TEAL, m.TEAL)
        if j < 2:
            m.arrow(ax, x+145, 96, x+164, 96, m.MUTED)
    m.scale(ax, 26, 179, "0", m.fmt(heat.max()))
    m.rect(ax, 184, 174, 13, 10, "none", m.INK, 1.2)
    m.label(ax, 205, 179, f"Strip width   {width} cell" + ("s" if width > 1 else ""), m.MUTED)
    m.dot(ax, 362, 179, 2.7)
    m.label(ax, 371, 179, f"Covered   {covered.sum()} / 64 cells", m.MUTED)
    m.line(ax, 7, 196, 493, 196)
    m.head(ax, 7, 211, "d", "Marginal reward per pass")
    m.label(ax, 492, 211, f"Captured   {1 - residual.sum()/heat.sum():.1%}", m.TEAL, 8.3, "right", True)
    offset = 7
    for i, (name, mass) in enumerate(
        [(f"Pass {k+1}", gain) for k, (_, gain) in enumerate(passes)] + [("Residual", residual.sum())]
    ):
        color = m.HAIR if i == len(passes) else [m.INK, m.BLUE, m.TEAL][i]
        w = 486*mass/heat.sum()
        m.rect(ax, offset, 227, w, 15, color, m.PAPER, 0.75)
        offset += w
        m.rect(ax, 7+126*i, 255, 9, 9, color)
        m.label(ax, 21+126*i, 259, f"{name}   {mass/heat.sum():.1%}", m.MUTED, 7.5)
    return m.save(ax, out_stem)
