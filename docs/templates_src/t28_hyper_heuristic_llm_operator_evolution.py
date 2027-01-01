"""Template 28: Automated Hyper-Heuristic & LLM-Guided Operator Evolution Closed-Loop Architecture.

Pure editable vector intelligent optimization framework for IEEE TEVC / Nature Machine Intelligence / EJOR.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .diagram_engine import draw_ortho_arrow, draw_smart_box
from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_28_hyper_heuristic_llm_operator_evolution",
    "name": "t28_hyper_heuristic_llm_operator_evolution",
    "title": "Bi-Level Hyper-Heuristic & Co-Evolutionary Operator Discovery Architecture",
    "caption": (
        "Bi-level hyper-heuristic framework decoupling the high-level landscape-state operator selector "
        "and automated heuristic synthesizer from the domain barrier and low-level satellite/OR neighborhood "
        "operator pool ($LLH_1 \\dots LLH_M$)."
    ),
    "topics": ["intelligent-optimization", "heuristic-algorithms", "alns-algorithms", "operations-research"],
    "figure_type": "algorithm-framework",
    "profile": "nature-science",
}


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.48))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Upper Tier: High-Level Strategy & Operator Evolution (Domain-Independent)
    hi_band = mpatches.FancyBboxPatch((0.02, 0.56), 0.96, 0.39, boxstyle="round,pad=0.008,rounding_size=0.016", fc="#EEF2FF", ec="#3730A3", lw=1.05, zorder=1)
    ax.add_patch(hi_band)
    ax.text(0.50, 0.915, "High-Level Hyper-Heuristic Controller (Domain-Independent Strategy Space)", ha="center", va="center", fontsize=6.9, fontweight="bold", color="#3730A3")

    draw_smart_box(ax, 0.04, 0.61, 0.27, 0.25, "Search Landscape State $s_t$", "Fitness Stagnation, Diversity $D_t$, Slack Entropy & Gap Velocity", ec="#3730A3", canvas_w_in=width_in)
    draw_smart_box(ax, 0.36, 0.61, 0.28, 0.25, "Contextual Bandit / DRL Policy", "UCB / Actor-Critic Selects Operator Pair $(h_d, h_r) \\in \\mathcal{H}$", ec="#3730A3", canvas_w_in=width_in)
    draw_smart_box(ax, 0.69, 0.61, 0.27, 0.25, "Co-Evolutionary Operator Archive", "Prune Dominated Rules & Mutate Scoring Heuristics", ec="#3730A3", canvas_w_in=width_in)

    draw_ortho_arrow(ax, [(0.31, 0.735), (0.36, 0.735)], color="#3730A3")
    draw_ortho_arrow(ax, [(0.69, 0.735), (0.64, 0.735)], color="#3730A3", ls="--")

    # Domain Barrier Bar
    barrier = mpatches.FancyBboxPatch((0.02, 0.445), 0.96, 0.065, boxstyle="round,pad=0.004,rounding_size=0.008", fc="#1E293B", ec="#0F172A", zorder=2)
    ax.add_patch(barrier)
    ax.text(0.50, 0.478, "Domain Barrier Interface (Transfers Only Normalized Fitness $\\Delta f$, CPU $\\Delta t$, & Diversity Metrics)", ha="center", va="center", fontsize=6.2, fontweight="bold", color="white", zorder=3)

    # Lower Tier: Low-Level Domain Heuristic Pool & Problem Evaluation
    lo_band = mpatches.FancyBboxPatch((0.02, 0.05), 0.96, 0.345, boxstyle="round,pad=0.008,rounding_size=0.016", fc="#F0FDF4", ec="#1D7874", lw=1.05, zorder=1)
    ax.add_patch(lo_band)
    ax.text(0.50, 0.36, "Low-Level Problem-Specific Heuristic Pool & Kinematic/OR Evaluator", ha="center", va="center", fontsize=6.8, fontweight="bold", color="#115E59")

    draw_smart_box(ax, 0.04, 0.09, 0.21, 0.22, "$LLH_1$: Heat-Shaw\nDestroy & Regret", ec="#1D7874", canvas_w_in=width_in)
    draw_smart_box(ax, 0.27, 0.09, 0.21, 0.22, "$LLH_2$: Disjunctive\nCritical-Arc Swap", ec="#1D7874", canvas_w_in=width_in)
    draw_smart_box(ax, 0.50, 0.09, 0.21, 0.22, "$LLH_3$: ISL-Downlink\nLoad Re-Balance", ec="#1D7874", canvas_w_in=width_in)
    draw_smart_box(ax, 0.73, 0.09, 0.23, 0.22, "Feasibility & Objective", "VTW, Slew, SSR & Pareto Scalarizer", fc="#FFFBEB", ec="#B45309", canvas_w_in=width_in)

    # Cross-barrier arrows
    draw_ortho_arrow(ax, [(0.50, 0.61), (0.50, 0.31)], color="#C53030", lw=1.3, label="Invoke $LLH_k$", label_pos=(0.56, 0.53))
    draw_ortho_arrow(ax, [(0.845, 0.31), (0.845, 0.61)], color="#B45309", lw=1.25, label="Credit $(\\Delta f / \\Delta t)$", label_pos=(0.91, 0.53))
    draw_ortho_arrow(ax, [(0.145, 0.31), (0.145, 0.61)], color="#1E40AF", ls="--", label="State $s_{t+1}$", label_pos=(0.20, 0.53))
    draw_ortho_arrow(ax, [(0.71, 0.20), (0.73, 0.20)], color="#1D7874")

    return save_publication_figure(fig, out_stem)
