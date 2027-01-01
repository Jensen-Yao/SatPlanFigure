"""ALNS segment credit and adaptive operator selection."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import _mechanisms as m

TEMPLATE_META = {
    "id": "tpl_32_alns_operator_credit",
    "name": "t32_alns_operator_credit",
    "title": "ALNS segment credit and adaptive operator selection",
    "caption": "A destroy-operator pool receives rewards and updates weights by exponential smoothing. Normalization converts updated scores into roulette selection probabilities.",
    "topics": ["alns-algorithms", "heuristic-algorithms", "operations-research"],
    "figure_type": "algorithm-framework",
    "profile": "informs-ejor",
}

DEFAULT_PARAMS = {
    "weights": [2, 4, 3, 1],
    "uses": [5, 9, 7, 3],
    "scores": [28, 14, 21, 18],
    "reaction": 0.45,
}

PARAM_GUIDE = {
    "weights": "Four positive prior weights, at most 999.",
    "uses": "Four integer selection counts, 0–999. Unused operators keep their prior weights.",
    "scores": "Accumulated nonnegative reward for each operator, at most 999. Use zero for unused operators.",
    "reaction": "Smoothing factor from 0 to 1.",
}


def render(out_stem: Path, profile_id="informs-ejor", *, params=None):
    p = m.read(DEFAULT_PARAMS, params)
    old = m.array(p, "weights", (4,))
    uses = m.array(p, "uses", (4,), integer=True)
    scores = m.array(p, "scores", (4,))
    reaction = m.scalar(p, "reaction", 0, 1)
    if (old <= 0).any() or np.any((uses == 0) & (scores != 0)):
        raise ValueError("Use positive weights and zero reward for unused operators")
    means = np.divide(scores, uses, out=old.copy(), where=uses != 0)
    new = (1 - reaction)*old + reaction*means
    if new.sum() <= 0:
        raise ValueError("Cannot normalize zero weights. Lower reaction or assign positive rewards.")
    prior, posterior = old/old.sum(), new/new.sum()
    colors = [m.BLUE, m.GOLD, m.TEAL, "#824a83"]
    names = ["Random", "Worst cost", "Related", "Spatial"]
    ax = m.canvas(profile_id, 271)
    m.head(ax, 5, 10, "a", "Segment credit")
    m.head(ax, 264, 10, "b", "Weight update")
    m.label(ax, 495, 11, f"Reaction   {m.fmt(reaction)}", m.MUTED, ha="right")
    for x, name in [(5,"Destroy operator"), (115,"Calls"), (170,"Reward"), (228,"Per call"),
                    (286,"Prior"), (475,"Updated")]:
        m.label(ax, x, 34, name, m.MUTED, 7.6, "left" if x == 5 else "right", True)
    m.line(ax, 246, 1, 246, 157)
    m.dot(ax, 302, 34, 3.3, m.PAPER, m.MUTED, 1)
    m.dot(ax, 438, 34, 3.3, m.MUTED)
    peak = max(old.max(), new.max())
    for i, color in enumerate(colors):
        y = 52+28*i
        m.line(ax, 5, y-13, 236, y-13, m.HAIR, 0.45)
        m.dot(ax, 10, y, 4.1, color)
        m.label(ax, 21, y, names[i], m.INK, 8, bold=True)
        for x, value in [(115, uses[i]), (170, m.fmt(scores[i])),
                         (228, m.fmt(means[i]) if uses[i] else "n/a"),
                         (286, m.fmt(old[i])), (475, m.fmt(new[i]))]:
            m.label(ax, x, y, value, m.INK, 7.7, "right")
        m.line(ax, 300, y, 438, y, m.PALE, 4)
        x0, x1 = 300+138*old[i]/peak, 300+138*new[i]/peak
        m.line(ax, x0, y, x1, y, color, 2)
        m.dot(ax, x0, y, 4.2, m.PAPER, color, 1.3)
        m.dot(ax, x1, y, 3.1, color)
    m.line(ax, 5, 157, 495, 157)
    m.label(ax, 5, 170, "Updated weight = (1 − reaction) × prior + reaction × reward per call", m.MUTED, 7.6)
    m.label(ax, 495, 170, "Unused operators retain their weight.", m.MUTED, 7.3, "right")
    m.head(ax, 5, 194, "c", "Selection probabilities after normalization")
    for y, name, probs in [(219, "Before", prior), (249, "After", posterior)]:
        m.label(ax, 5, y, name, m.INK, 8, bold=True)
        x = 59
        for color, prob in zip(colors, probs):
            width = 436 * prob
            if width:
                m.rect(ax, x, y-11, width, 22, color, m.PAPER, 0.75)
            if width >= 32:
                m.label(ax, x+width/2, y, f"{prob:.1%}", m.PAPER, 7.7, "center", True)
            x += width
    return m.save(ax, out_stem)
