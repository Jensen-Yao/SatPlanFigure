"""Stereo task planning with paired look angles."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import _mechanisms as m

TEMPLATE_META = {
    "id": "tpl_30_stereo_pass_geometry",
    "name": "t30_stereo_pass_geometry",
    "title": "Stereo task planning with paired look angles",
    "caption": "Two looks at a single target in a flat-Earth cross section. Opposed off-nadir angles and sensor height determine projected baseline and convergence angle.",
    "topics": ["sat-mission-planning", "imaging-downlink"],
    "figure_type": "spatiotemporal-grid",
    "profile": "nature-science",
}

DEFAULT_PARAMS = {
    "altitude": 550,
    "angles": [-28, 19],
    "delay": 63,
}

PARAM_GUIDE = {
    "altitude": "Height of both looks, 100–2000 km.",
    "angles": "Two sensor positions signed from the target vertical, [-45 to -10, 10 to 45] degrees.",
    "delay": "Separation between acquisition times in seconds, 1–9999.",
}


def _spacecraft(ax, x, y):
    for offset in (-20, 7):
        m.rect(ax, x+offset, y-3.5, 13, 7, m.BLUE, m.INK, 0.6, zorder=4)
        for division in (4.3, 8.7):
            m.line(ax, x+offset+division, y-3.5, x+offset+division, y+3.5, m.PAPER, 0.4, z=5)
        m.line(ax, x+offset, y, x+offset+13, y, m.PAPER, 0.4, z=5)
    m.rect(ax, x-8, y-7, 16, 14, m.INK, zorder=4)
    m.rect(ax, x-5, y-4, 10, 7, "#dac693", zorder=5)
    m.rect(ax, x-3, y+6, 6, 4, m.INK, zorder=5)


def render(out_stem: Path, profile_id="nature-science", *, params=None):
    p = m.read(DEFAULT_PARAMS, params)
    height = m.scalar(p, "altitude", 100, 2000)
    a, b = m.array(p, "angles", (2,), -45, 45)
    delay = m.scalar(p, "delay", 1, 9999)
    if a > -10 or b < 10:
        raise ValueError("angles must be [-45 to -10, 10 to 45] degrees.")
    ratio = np.tan(np.radians(b)) - np.tan(np.radians(a))
    dist = height * ratio
    ax = m.canvas(profile_id, 262)
    m.head(ax, 4, 10, "a", "Paired viewing geometry")
    m.head(ax, 337, 10, "b", "Stereo task constraints")
    m.line(ax, 326, 3, 326, 250)
    cx, cy, scale = 160, 207, 136
    x1, x2 = cx + scale * np.tan(np.radians([a, b]))
    m.line(ax, 5, cy-scale, 315, cy-scale, m.HAIR, ls="--")
    m.line(ax, cx, cy-scale, cx, cy, m.MUTED, ls="--")
    for j, (x, col, fill) in enumerate([(x1, m.BLUE, "#e8f2fa"), (x2, m.TEAL, "#def1eb")]):
        m.line(ax, x, 36, x, cy, m.HAIR, ls=":")
        ax.fill([x, cx-10, cx+10], [cy-scale, cy, cy], color=fill, zorder=1)
        m.line(ax, x, cy-scale, cx, cy, col, 1.45)
        _spacecraft(ax, x, cy-scale)
        m.label(ax, x, 51, f"Look {j+1}", col, 7.8, "center", True)
    m.line(ax, x1, 33, x2, 33, m.INK)
    for x in (x1, x2):
        m.line(ax, x, 29, x, 37, m.INK)
    m.label(ax, (x1+x2)/2, 33, "B", m.INK, 8.2, "center", True)
    ax.texts[-1].set_bbox(dict(facecolor="white", edgecolor="none", pad=2))
    ax.add_patch(m.patches.Arc((cx, cy), 90, 90, theta1=270+a, theta2=270+b,
                                lw=1.5, color=m.GOLD, zorder=3))
    m.rect(ax, 6, cy, 308, 12, m.PALE)
    m.line(ax, 6, cy, 314, cy, m.MUTED, 1)
    m.rect(ax, cx-10, cy, 20, 4, m.GOLD, zorder=3)
    m.dot(ax, cx, cy, 3.2, m.GOLD)
    m.label(ax, cx, cy+23, "Common ground target", m.INK, 8.2, "center", True)
    m.label(ax, cx, 247, "Local flat-Earth section, equal sensor heights", m.MUTED, 7.4, "center")
    for i, (name, value, col) in enumerate([
        ("Altitude", f"{m.fmt(height)} km", m.INK),
        ("Look 1 offset", f"{m.fmt(a)}°", m.BLUE),
        ("Look 2 offset", f"+{m.fmt(b)}°", m.TEAL),
        ("Convergence", f"{m.fmt(b-a)}°", m.GOLD),
        ("Baseline B", f"{dist:.1f} km", m.INK),
        ("Baseline / height", f"{ratio:.3f}", m.INK),
    ]):
        y = 34+22*i
        m.label(ax, 338, y, name, m.MUTED, 7.6)
        m.label(ax, 493, y, value, col, 8.5, "right", True)
        m.line(ax, 338, y+10, 493, y+10, m.HAIR, 0.5)
    m.head(ax, 337, 181, "c", "Acquisition timing")
    m.line(ax, 351, 219, 480, 219, m.MUTED)
    for x, col, task in [(351, m.BLUE, "First"), (480, m.TEAL, "Second")]:
        m.dot(ax, x, 219, 4, col)
        m.label(ax, x, 235, task, col, 7.5, "center", True)
    m.label(ax, 416, 205, f"{m.fmt(delay)} s", m.INK, 8.5, "center", True)
    return m.save(ax, out_stem)
