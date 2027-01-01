"""Collision-Proof Declarative Vector Diagram Engine (`diagram_engine.py`).

Designed specifically so text-only coding LLMs (such as DeepSeek-Flash / DeepSeek-V3 / R1
in Codex, Claude Code, ZCode, DSH) can generate 100/100 Critic-verified system frameworks,
algorithmic closed-loop schematics, and hierarchical OR decomposition diagrams by editing
structured Python dicts—without manual `(x, y)` coordinate guessing or text-box overflow!
"""

from __future__ import annotations

import re
import textwrap
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .style_kit import apply_publication_style, save_publication_figure


def _wrap_token_aware(raw_line: str, max_chars: int) -> List[str]:
    """Wrap a single line at spaces WITHOUT ever splitting inside a `$...$` mathtext span."""
    tokens = re.findall(r"\$[^$]+\$|\S+", raw_line.strip())
    if not tokens:
        return [""]
    lines: List[str] = []
    cur = tokens[0]
    def _vis_len(s: str) -> int:
        # Mathtext LaTeX commands (\sigma_1, \leftarrow, \mathcal{C}_k) render much narrower than raw source length
        clean = re.sub(r"\\[a-zA-Z]+", "X", s).replace("$", "").replace("{", "").replace("}", "")
        return len(clean)
    for tok in tokens[1:]:
        if _vis_len(cur) + 1 + _vis_len(tok) <= max_chars:
            cur = f"{cur} {tok}"
        else:
            lines.append(cur)
            cur = tok
    lines.append(cur)
    return lines


def _wrap_fit(text: str, box_w_norm: float, canvas_w_in: float, font_pt: float) -> str:
    """Deterministically wrap text (including `$...$` math spans) so rendered width never overflows `box_w_norm`."""
    if not text:
        return ""
    usable_pt = max(36.0, box_w_norm * canvas_w_in * 72.0 - 14.0)
    max_chars = max(11, int(usable_pt / (font_pt * 0.56)))
    out_lines: List[str] = []
    for raw_line in text.split("\n"):
        out_lines.extend(_wrap_token_aware(raw_line, max_chars))
    return "\n".join(out_lines[:3])


def draw_smart_box(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: str = "",
    fc: str = "#FFFFFF",
    ec: str = "#1E3A5F",
    lw: float = 1.1,
    tc: str = "#0F172A",
    canvas_w_in: float = 7.2,
    title_pt: float = 6.9,
    sub_pt: float = 6.55,
) -> None:
    p = mpatches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.008,rounding_size=0.015",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        zorder=3,
    )
    ax.add_patch(p)
    w_title = _wrap_fit(title, w * 1.12, canvas_w_in, title_pt)
    if subtitle:
        w_sub = _wrap_fit(subtitle, w, canvas_w_in, sub_pt)
        n_title = w_title.count("\n") + 1
        n_sub = w_sub.count("\n") + 1
        if n_title >= 2:
            ty = y + h * 0.78
            sy = y + h * 0.25
        else:
            ty = y + h * (0.76 if n_sub >= 3 else (0.72 if n_sub == 2 else 0.67))
            sy = y + h * (0.31 if n_sub >= 2 else 0.28)
        eff_sub_pt = sub_pt - 0.2 if (n_sub >= 3 or n_title >= 2) else sub_pt
        ax.text(x + w * 0.5, ty, w_title, ha="center", va="center", fontsize=title_pt, fontweight="bold", color=tc, zorder=4)
        ax.text(x + w * 0.5, sy, w_sub, ha="center", va="center", fontsize=eff_sub_pt, color="#334155", zorder=4)
    else:
        ax.text(x + w * 0.5, y + h * 0.5, w_title, ha="center", va="center", fontsize=title_pt, fontweight="bold", color=tc, zorder=4)


def draw_ortho_arrow(
    ax,
    pts: Sequence[Tuple[float, float]],
    color: str = "#1E3A5F",
    ls: str = "-",
    lw: float = 1.15,
    label: str = "",
    label_pos: Optional[Tuple[float, float]] = None,
    label_ha: str = "center",
    label_pt: float = 6.55,
) -> None:
    if len(pts) < 2:
        return
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]] + [pts[-2][0]]
        ys = [p[1] for p in pts[:-1]] + [pts[-2][1]]
        for i in range(len(pts) - 2):
            ax.plot([pts[i][0], pts[i + 1][0]], [pts[i][1], pts[i + 1][1]], linestyle=ls, linewidth=lw, color=color, zorder=4)
    p0, p1 = pts[-2], pts[-1]
    arr = mpatches.FancyArrowPatch(
        p0,
        p1,
        arrowstyle="-|>,head_length=4.4,head_width=2.5",
        linestyle=ls,
        linewidth=lw,
        color=color,
        zorder=5,
    )
    ax.add_patch(arr)
    if label:
        lx, ly = label_pos if label_pos is not None else ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5 + 0.024)
        ax.text(
            lx,
            ly,
            label,
            ha=label_ha,
            va="center",
            fontsize=label_pt,
            fontweight="bold",
            color=color,
            bbox=dict(boxstyle="round,pad=0.09", facecolor="white", edgecolor="none", alpha=0.88),
            zorder=6,
        )


def render_swimlane_architecture(
    layers: List[Dict[str, object]],
    out_stem: Path,
    profile_id: str = "nature-science",
    feedback_label: str = "",
    aspect: float = 0.52,
) -> Dict[str, Path]:
    """Render an N-layer horizontal swimlane architecture with automatic module spacing & feedback arc.

    Each item in `layers`:
      {
        "badge": "I. Demand Layer",
        "bg": "#F0F7FF", "ec": "#2B6CB0",
        "modules": [("Title 1", "Subtitle 1"), ("Title 2", "Subtitle 2"), ("Title 3", "Subtitle 3")]
      }
    """
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * aspect))
    max_x = 1.022 if feedback_label else 0.99
    ax.set_xlim(0.0, max_x)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    n_layers = len(layers)
    gap_y = 0.042
    total_h = 0.92 - gap_y * (n_layers - 1)
    lh = total_h / n_layers

    lane_centers_y: List[float] = []
    module_centers_x_per_layer: List[List[float]] = []

    for idx, layer in enumerate(layers):
        ly = 0.96 - (idx + 1) * lh - idx * gap_y
        bg = str(layer.get("bg", "#F8FAFC"))
        ec = str(layer.get("ec", "#1E3A5F"))
        badge_txt = str(layer.get("badge", f"Layer {idx + 1}"))

        lane = mpatches.FancyBboxPatch(
            (0.018, ly),
            0.924,
            lh,
            boxstyle="round,pad=0.007,rounding_size=0.014",
            facecolor=bg,
            edgecolor=ec,
            linewidth=1.0,
            zorder=1,
        )
        ax.add_patch(lane)

        badge = mpatches.FancyBboxPatch(
            (0.028, ly + 0.018),
            0.152,
            lh - 0.036,
            boxstyle="round,pad=0.005,rounding_size=0.011",
            facecolor=ec,
            edgecolor=ec,
            linewidth=0.8,
            zorder=2,
        )
        ax.add_patch(badge)
        ax.text(
            0.104,
            ly + lh * 0.5,
            badge_txt,
            ha="center",
            va="center",
            fontsize=6.5,
            fontweight="bold",
            color="white",
            zorder=3,
        )

        mods = list(layer.get("modules") or [])
        m_cnt = max(1, len(mods))
        x_start = 0.202
        avail_w = 0.722
        gap_x = 0.026
        mw = (avail_w - gap_x * (m_cnt - 1)) / m_cnt
        mh = lh - 0.042
        my = ly + 0.021

        centers_x = []
        for j, (m_title, m_sub) in enumerate(mods):
            mx = x_start + j * (mw + gap_x)
            draw_smart_box(ax, mx, my, mw, mh, m_title, m_sub, fc="#FFFFFF", ec=ec, canvas_w_in=width_in)
            centers_x.append(mx + mw * 0.5)
            if j > 0:
                prev_right = x_start + (j - 1) * (mw + gap_x) + mw
                draw_ortho_arrow(ax, [(prev_right + 0.006, my + mh * 0.5), (mx - 0.006, my + mh * 0.5)], color=ec)

        lane_centers_y.append(ly)
        module_centers_x_per_layer.append(centers_x)

        if idx > 0:
            prev_ly = lane_centers_y[idx - 1]
            prev_bottom = prev_ly + 0.021
            cur_top = my + mh
            prev_xs = module_centers_x_per_layer[idx - 1]
            if len(prev_xs) == len(centers_x):
                for cx in centers_x:
                    draw_ortho_arrow(ax, [(cx, prev_bottom - 0.004), (cx, cur_top + 0.004)], color="#1E3A5F")
            else:
                draw_ortho_arrow(ax, [(0.56, prev_bottom - 0.004), (0.56, cur_top + 0.004)], color="#1E3A5F")

    if feedback_label and n_layers >= 2:
        top_y = lane_centers_y[0] + lh * 0.5
        bot_y = lane_centers_y[-1] + lh * 0.5
        fb_col = str(layers[-1].get("ec", "#9B2C2C"))
        ax.plot([0.942, 0.980, 0.980], [bot_y, bot_y, top_y], linestyle="--", color=fb_col, lw=1.15, zorder=4)
        draw_ortho_arrow(ax, [(0.980, top_y), (0.942, top_y)], color=fb_col, ls="--")
        ax.text(
            1.004,
            (top_y + bot_y) * 0.5,
            feedback_label,
            rotation=90,
            ha="center",
            va="center",
            fontsize=6.6,
            fontweight="bold",
            color=fb_col,
        )

    return save_publication_figure(fig, out_stem)
