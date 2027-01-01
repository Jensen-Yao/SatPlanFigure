"""Observation windows and the optimal single-satellite assignment."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import _mechanisms as m

TEMPLATE_META = {
    "id": "tpl_29_satellite_window_assignment",
    "name": "t29_satellite_window_assignment",
    "title": "Observation windows and the optimal single-satellite assignment",
    "caption": "An interval-conflict matrix connects candidate imaging windows and attitude settling time to a maximum-reward single-satellite schedule.",
    "topics": ["sat-mission-planning", "imaging-downlink", "resource-scheduling"],
    "figure_type": "schedule-gantt",
    "profile": "nature-science",
}

DEFAULT_PARAMS = {
    "starts": [0, 3, 8, 11, 16, 20],
    "durations": [4, 4, 3, 4, 3, 4],
    "rewards": [6, 9, 4, 7, 9, 5],
    "slew": 1,
}

PARAM_GUIDE = {
    "starts": "4–8 nondecreasing start times in minutes, 0–999.",
    "durations": "Positive acquisition durations in minutes, one per start, at most 999.",
    "rewards": "Reward per request, 0–999.",
    "slew": "Fixed nonnegative settling time between acquisitions in minutes, at most 999.",
}


def render(out_stem: Path, profile_id="nature-science", *, params=None):
    p = m.read(DEFAULT_PARAMS, params)
    n = m.count(p, "starts", 4, 8)
    starts = m.array(p, "starts", (n,))
    lengths = m.array(p, "durations", (n,))
    rewards = m.array(p, "rewards", (n,))
    slew = m.scalar(p, "slew")
    if np.any(np.diff(starts) < 0) or np.any(lengths <= 0):
        raise ValueError("Sort starts in ascending order and use positive durations.")
    ends = starts + lengths
    conflict = (starts[:, None] < ends + slew) & (ends[:, None] + slew > starts)
    np.fill_diagonal(conflict, False)

    # Enumerating all subsets is exact here (at most eight requests).
    feasible = []
    for mask in range(1 << n):
        choices = [i for i in range(n) if mask & (1 << i)]
        if not conflict[np.ix_(choices, choices)].any():
            feasible.append(choices)
    chosen = max(feasible, key=lambda ix: (sum(rewards[ix]), len(ix)))
    total = sum(rewards[chosen])
    ax = m.canvas(profile_id, 274)
    m.head(ax, 4, 10, "a", "Imaging opportunities")
    m.head(ax, 342, 10, "b", "Pairwise exclusions")
    m.line(ax, 329, 2, 329, 192)
    m.label(ax, 5, 29, "Task", m.MUTED)
    m.label(ax, 316, 29, "Reward", m.MUTED, ha="right")
    m.label(ax, 156, 29, "Acquisition start and end (min)", m.MUTED, ha="center")
    span = max(ends) + slew
    step = 126/n
    for t in np.linspace(0, span, 5):
        x = 39 + 232*t/span
        m.line(ax, x, 40, x, 168, m.HAIR, 0.5, ":")
        m.label(ax, x, 179, m.fmt(t), m.MUTED, 7.2, "center")
    for i in range(n):
        y = 41 + step*(i+0.5)
        color = m.TEAL if i in chosen else m.MUTED
        task = chr(65+i)
        m.label(ax, 14, y, task, color, 8.4, "center", True)
        m.label(ax, 309, y, m.fmt(rewards[i]), color, 7.8, "right", True)
        x, w = 39 + 232*starts[i]/span, 232*lengths[i]/span
        m.rect(ax, x, y-4.6, w, 9.2, color, zorder=3)
        m.rect(ax, x+w, y-4.6, 232*slew/span, 9.2, "#f9e3c7", m.GOLD, 0.3, hatch="///")
        m.label(ax, 361, y, task, m.MUTED, ha="right")
        m.label(ax, 367 + step*(i+0.5), 31, task, m.MUTED, ha="center")
        for j in range(n):
            fill = m.RUST if conflict[i, j] else (m.HAIR if i == j else m.PALE)
            m.rect(ax, 367 + step*j, y-step/2, step, step, fill, m.PAPER, 1)
    m.rect(ax, 365, 175, 9, 9, m.RUST)
    m.label(ax, 380, 179, "Incompatible pair", m.MUTED)
    m.line(ax, 4, 195, 496, 195)
    m.head(ax, 4, 211, "c", "Maximum-reward sequence")
    m.label(ax, 495, 211, f"Total reward   {m.fmt(total)}", m.TEAL, 8.5, "right", True)
    for k, i in enumerate(chosen):
        x = 5 + k*62
        if k:
            m.arrow(ax, x-20, 236, x-3, 236, m.MUTED)
        m.rect(ax, x, 225, 39, 22, m.TEAL)
        m.label(ax, x+19.5, 236, chr(65+i), m.PAPER, 8.5, "center", True)
    for x, col, text in [(5, m.TEAL, "Selected"), (110, m.MUTED, "Unselected"),
                         (240, m.GOLD, f"Settling buffer   {m.fmt(slew)} min")]:
        if col == m.GOLD:
            m.rect(ax, x, 260, 14, 7, "#f9e3c7", col, 0.3, hatch="///")
        else:
            m.rect(ax, x, 260, 14, 7, col)
        m.label(ax, x+20, 263, text, m.MUTED)
    return m.save(ax, out_stem)
