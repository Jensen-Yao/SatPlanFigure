"""ALNS destruction and cheapest insertion of a partial route."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib.patheffects as pe

from . import _mechanisms as m

TEMPLATE_META = {
    "id": "tpl_31_alns_destroy_repair_routes",
    "name": "t31_alns_destroy_repair_routes",
    "title": "ALNS destruction and cheapest insertion of a partial route",
    "caption": "Removing visits can expose a shorter sequence. Reinsert removed tasks by minimum incremental Euclidean path cost with fixed endpoints.",
    "topics": ["alns-algorithms", "heuristic-algorithms", "operations-research"],
    "figure_type": "algorithm-framework",
    "profile": "informs-ejor",
}

DEFAULT_PARAMS = {
    "points": [[1, 5], [3, 9], [8, 3], [6, 8], [9, 6], [4, 2], [2, 4]],
    "removed": [2, 5],
}

PARAM_GUIDE = {
    "points": "5–10 distinct [x,y] coordinates in visit order, 0–999. Separate points by at least 16% of the larger axis range.",
    "removed": "One to three distinct internal indices, zero-based. Endpoints stay fixed.",
}


def _length(points, path):
    return np.linalg.norm(np.diff(points[path], axis=0), axis=1).sum()


def _repair(points, path, pool):
    """Global cheapest insertion; break ties by task index and gap index."""
    path = path.copy()
    pending = set(pool)
    steps = []
    while pending:
        cost = _length(points, path)
        gain, task, pos = min(
            (_length(points, path[:i] + [j] + path[i:]) - cost, j, i)
            for j in pending for i in range(1, len(path))
        )
        steps.append((task, path[pos-1], path[pos], gain))
        path.insert(pos, task)
        pending.remove(task)
    return path, steps


def render(out_stem: Path, profile_id="informs-ejor", *, params=None):
    p = m.read(DEFAULT_PARAMS, params)
    n = m.count(p, "points", 5, 10)
    points = m.array(p, "points", (n, 2))
    k = m.count(p, "removed", 1, 3)
    pool = set(m.array(p, "removed", (k,), 1, n-2, integer=True))
    if len(pool) != k:
        raise ValueError("removed indices must be unique")
    span = np.ptp(points, axis=0).max()
    if not span:
        raise ValueError("points cannot all coincide")
    # One scale for both axes and all stages, so lengths remain comparable.
    coords = (points - (points.min(axis=0)+points.max(axis=0))/2) * (116 / span)
    for i in range(n):
        for j in range(i):
            if np.linalg.norm(coords[i]-coords[j]) < 18:
                raise ValueError(f"points {i} and {j} too close to label; separate or simplify")
    initial = list(range(n))
    partial = [i for i in initial if i not in pool]
    repaired, steps = _repair(points, partial, pool)
    ax = m.canvas(profile_id, 232+14*k)
    for stage, (title, path) in enumerate([
        ("Incumbent route", initial), ("Destroy", partial), ("Repair", repaired)
    ]):
        x = 5 + stage*172
        m.head(ax, x, 11, "abc"[stage], title)
        m.rect(ax, x, 29, 146, 146, "#f6f9fa", m.HAIR)
        for j in range(1, 5):
            m.line(ax, x+j*29.2, 29, x+j*29.2, 175, m.PALE, 0.6)
            m.line(ax, x, 29+j*29.2, x+146, 29+j*29.2, m.PALE, 0.6)
        loc = coords * [1, -1] + [x+73, 102]
        for i, j in zip(path[:-1], path[1:]):
            near = i in pool or j in pool
            color = (m.RUST if stage == 0 else m.TEAL) if near else m.INK
            start, end = loc[i], loc[j]
            unit = (end-start)/np.linalg.norm(end-start)
            m.arrow(ax, *(start+6*unit), *(end-7.5*unit), color, 1.35,
                    path_effects=[pe.withStroke(linewidth=3.3, foreground=m.PAPER)])
        for i, (u, v) in enumerate(loc):
            if i in pool:
                col = m.TEAL if stage == 2 else m.RUST
            else:
                col = m.INK
            m.dot(ax, u, v, 6.9, col if i in path else m.PAPER,
                  m.PAPER if i in path else m.RUST, 0.9)
            m.label(ax, u, v, i, m.PAPER if i in path else col, 7.4, "center", True)
        if stage < 2:
            m.arrow(ax, x+150, 102, x+167, 102, m.MUTED)
        m.label(ax, x, 188, f"Length   {_length(points,path):.2f}", m.INK, 8.3, bold=True)
    m.line(ax, 5, 201, 495, 201)
    m.head(ax, 5, 217, "d", "Cheapest feasible gap")
    m.label(ax, 495, 217, f"Net length change    {_length(points,repaired)-_length(points,initial):+.2f}",
            m.TEAL, 8.2, "right", True)
    for i, (task, left, right, gain) in enumerate(steps):
        y = 234 + i*14
        m.label(ax, 6, y, f"Step {i+1}", m.MUTED)
        m.label(ax, 68, y, f"Insert task {task}", m.TEAL, bold=True)
        m.label(ax, 167, y, f"Between {left} and {right}")
        m.label(ax, 277, y, f"Added length   {gain:.2f}", m.INK)
    return m.save(ax, out_stem)
