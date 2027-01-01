"""A parameterized four-stage planning architecture with a feedback path."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextToPath

from . import _mechanisms as m

TEMPLATE_META = {
    "id": "tpl_35_planning_feedback_architecture",
    "name": "t35_planning_feedback_architecture",
    "title": "Satellite planning architecture with adaptive ALNS feedback",
    "caption": (
        "Four editable stages connect spatial priorities, feasible observation "
        "windows, ALNS search and plan verification. A feedback path returns "
        "the updated state to the first stage."
    ),
    "topics": ["sat-mission-planning", "grid-heatmap-planning", "alns-algorithms",
               "imaging-downlink", "resource-scheduling"],
    "figure_type": "algorithm-framework",
    "profile": "nature-science",
}

DEFAULT_PARAMS = {
    "stages": [
        {"title": "Demand mapping",
         "steps": ["Read target priorities", "Discount cloudy cells", "Rank candidate swaths"]},
        {"title": "Window selection",
         "steps": ["Find visible intervals", "Check slew margins", "Prune conflicting pairs"]},
        {"title": "ALNS search",
         "steps": ["Select operators", "Destroy and repair", "Update operator weights"]},
        {"title": "Plan verification",
         "steps": ["Check storage limits", "Assign downlink slots", "Score the schedule"]},
    ],
    "feedback": "Carry unmet demand into the next cycle",
}

PARAM_GUIDE = {
    "stages": (
        "Exactly four objects in process order. Each contains only title (1–20 printable "
        "English characters) and steps (exactly three English action phrases of 1–24 "
        "characters each). The last stage feeds back to the first."
    ),
    "feedback": "One English feedback label of 1–45 printable characters.",
}


def _text(value, name, limit):
    if not (isinstance(value, str) and value.isascii() and value.isprintable()
            and value.strip() and len(value) <= limit):
        raise ValueError(f"{name} must be printable English text of 1–{limit} characters.")
    return value.strip()


def _validate(params):
    data = m.read(DEFAULT_PARAMS, params)
    m.count(data, "stages", 4, 4)
    stages = []
    for i, stage in enumerate(data["stages"]):
        if not isinstance(stage, dict) or set(stage) != {"title", "steps"}:
            raise ValueError(f"stages[{i}] requires exactly title and steps")
        m.count(stage, "steps", 3, 3)
        stages.append((_text(stage["title"], f"stages[{i}].title", 20), [
            _text(s, f"stages[{i}].steps[{j}]", 24) for j, s in enumerate(stage["steps"])
        ]))
    return stages, _text(data["feedback"], "feedback", 45)


def _wrap(ax, text, width, size, bold=False):
    """Measure the selected profile font. Keep intact words whenever possible."""
    font = FontProperties(size=size, weight="bold" if bold else "normal")
    meter = TextToPath()
    max_pt = width * ax.figure.get_figwidth() * 72 / 500

    def fits(s):
        return meter.get_text_width_height_descent(s, font, ismath=False)[0] <= max_pt

    lines = []
    while text:
        n = len(text)
        while n > 1 and not fits(text[:n]):
            n -= 1
        if n < len(text):
            space = text.rfind(" ", 0, n+1)
            if space > 0:
                n = space
        lines.append(text[:n].rstrip())
        text = text[n:].lstrip()
    return lines


def _motif(ax, x, y, color, title, steps):
    """Choose a schematic glyph from the stage semantics. No data encoded."""
    words = (title + " " + " ".join(steps)).lower()
    if any(w in words for w in ("alns", "repair", "operator", "search", "destroy", "optim")):
        for start in (20, 200):
            theta = np.radians(np.linspace(start, start+130, 24))
            ax.plot(x+26*np.cos(theta), y+17*np.sin(theta), lw=1.1, color=color)
            m.arrow(ax, x+26*np.cos(theta[-3]), y+17*np.sin(theta[-3]),
                    x+26*np.cos(theta[-1]), y+17*np.sin(theta[-1]), color, 1.1)
        for k in range(5):
            m.dot(ax, x+9*(k-2), y, 3, color if k != 2 else m.PAPER, color, 0.85)
    elif any(w in words for w in ("schedul", "verify", "verification", "downlink", "report", "execute")):
        for i in range(4):
            u, v = x-29, y-16+i*10
            m.line(ax, u, v, u+59, v, m.HAIR, 0.7)
            m.rect(ax, u+[0, 16, 9, 35][i], v-3, [13, 15, 23, 18][i], 6, color, zorder=3)
        m.line(ax, x-31, y-21, x-31, y+19, m.MUTED, 0.9)
    elif any(w in title.lower() for w in ("strip", "swath", "slew", "visibility")):
        # Parallel ground tracks and their footprints across a common observation area.
        for dx in (-17, 0, 17):
            u = x + dx
            ax.fill([u-12, u-2, u+12, u+2], [y+17, y+17, y-17, y-17],
                    facecolor=color, alpha=.17, edgecolor=color, linewidth=.7)
            m.line(ax, u-7, y+17, u+7, y-17, color, .85)
            m.dot(ax, u+7, y-17, 2.1, color)
    elif any(w in words for w in ("grid", "demand", "heat", "cloud", "priority", "swath")):
        for r in range(5):
            for c in range(7):
                a, b = x-28+c*8, y-20+r*8
                hot = (c-4)**2+(r-1)**2 <= 1 or (c-1)**2+(r-3)**2 <= 1
                m.rect(ax, a, b, 8, 8, color if hot else "#dce9ec", m.PAPER, 0.65)
    else:
        layers = [[(x-29, y+10*k) for k in (-1, 1)],
                  [(x, y+15*k) for k in (-1, 0, 1)],
                  [(x+29, y+10*k) for k in (-1, 1)]]
        for a, b in zip(layers, layers[1:]):
            for u in a:
                for v in b:
                    m.line(ax, *u, *v, m.HAIR, 0.9)
        for layer in layers:
            for u, v in layer:
                m.dot(ax, u, v, 4.5, color)


def render(out_stem: Path, profile_id="nature-science", *, params=None):
    stages, feedback = _validate(params)
    ax = m.canvas(profile_id, 254)
    colors = [m.BLUE, m.TEAL, "#754e82", "#97531b"]
    header_fills = ["#e7f0f9", "#e3f3ef", "#f4ecf7", "#f8efe0"]
    for i, (title, steps) in enumerate(stages):
        left = 20+i*121
        x = left+54
        color = colors[i]
        m.rect(ax, left, 4, 108, 40, header_fills[i])
        m.rect(ax, left, 4, 108, 2.2, color)
        lines = _wrap(ax, title, 104, 9, True)
        for j, s in enumerate(lines):
            m.label(ax, x, 25+(j-(len(lines)-1)/2)*11.5, s, color, 9, "center", True)
        _motif(ax, x, 73, color, title, steps)
        if i < 3:
            m.arrow(ax, x+39, 73, x+82, 73, m.MUTED, 1.1)
        m.line(ax, left, 105, left+108, 105, m.HAIR, 0.6)
        m.line(ax, left+5, 128, left+5, 200, color, 0.9)
        for j, phrase in enumerate(steps):
            y = 128+36*j
            m.dot(ax, left+5, y, 3.5, color)
            lines = _wrap(ax, phrase, 93, 7.9)
            for k, s in enumerate(lines):
                m.label(ax, left+15, y+(k-(len(lines)-1)/2)*10.5, s, size=7.9)
    # The return path has a separate lane and enters the first stage from the left.
    m.line(ax, 388, 200, 388, 235, m.INK, 1.1)
    lines = _wrap(ax, feedback, 340, 8.3, True)
    font = FontProperties(size=8.3, weight="bold")
    meter = TextToPath()
    text_pt = max(meter.get_text_width_height_descent(s, font, ismath=False)[0] for s in lines)
    half_gap = text_pt * 250 / (ax.figure.get_figwidth() * 72) + 5
    m.line(ax, 388, 235, 197+half_gap, 235, m.INK, 1.1)
    m.line(ax, 197-half_gap, 235, 5, 235, m.INK, 1.1)
    m.line(ax, 5, 235, 5, 73, m.INK, 1.1)
    m.arrow(ax, 5, 73, 33, 73, m.INK, 1.1)
    for i, s in enumerate(lines):
        m.label(ax, 197, 235+(i-(len(lines)-1)/2)*11, s, m.INK, 8.3, "center", True)
        ax.texts[-1].set_bbox(dict(facecolor=m.PAPER, edgecolor="none", pad=3))
    return m.save(ax, out_stem)
