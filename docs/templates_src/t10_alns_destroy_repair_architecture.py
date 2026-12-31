"""Template 10: ALNS Destroy-Repair Dual-Pool Mechanism & Credit Assignment Architecture.

Pure editable vector algorithmic framework schematic for Operations Research / EJOR / COR / TAES:
- Initial Constructive Schedule -> Adaptive Roulette-Wheel Selector
- Parallel Destroy Operator Pool (4 domain operators) & Repair Operator Pool (3 operators)
- Incremental O(1) Time-Window, Slew & SSR Feasibility Filter
- Simulated Annealing Acceptance & Segment-Based Weight Update Closed Loop
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_10_alns_destroy_repair_architecture",
    "name": "t10_alns_destroy_repair_architecture",
    "title": "ALNS Dual-Pool Destroy/Repair Mechanism & Adaptive Weight Feedback Schematic",
    "caption": (
        "Algorithmic architecture of the domain-tailored Adaptive Large Neighborhood Search (ALNS). "
        "At each iteration, adaptive roulette-wheel probabilities select paired destroy and repair operators "
        "to perturb the incumbent satellite task sequence, followed by incremental kinematic/resource feasibility "
        "checking, simulated-annealing acceptance, and segment-wise credit assignment."
    ),
    "topics": ["alns-algorithms", "heuristic-algorithms", "operations-research", "sat-mission-planning"],
    "figure_type": "algorithm-framework",
    "profile": "informs-ejor",
}


def _box(ax, x, y, w, h, title, sub="", fc="#FFFFFF", ec="#1E3A5F", lw=1.1, tc="#0F172A"):
    p = mpatches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.010,rounding_size=0.016",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(p)
    if sub:
        title_y = y + h * (0.73 if "\n" in sub else 0.65)
        sub_y = y + h * (0.33 if "\n" in sub else 0.28)
        ax.text(x + w * 0.5, title_y, title, ha="center", va="center", fontsize=6.7, fontweight="bold", color=tc, zorder=4)
        ax.text(x + w * 0.5, sub_y, sub, ha="center", va="center", fontsize=5.85, color="#334155", zorder=4)
    else:
        ax.text(x + w * 0.5, y + h * 0.50, title, ha="center", va="center", fontsize=6.6, fontweight="bold", color=tc, zorder=4)


def _arrow(ax, x0, y0, x1, y1, col="#1E3A5F", ls="-", lw=1.15):
    a = mpatches.FancyArrowPatch(
        (x0, y0), (x1, y1),
        arrowstyle="-|>,head_length=4.5,head_width=2.6",
        linestyle=ls, linewidth=lw, color=col, zorder=5
    )
    ax.add_patch(a)


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.46))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Left: Input & Roulette Wheel Selector
    _box(ax, 0.02, 0.58, 0.16, 0.24, "Incumbent Schedule", "Task Sequence S\n& Slack Buffers", fc="#F0F7FF", ec="#1B4965")
    _box(ax, 0.02, 0.22, 0.16, 0.24, "Roulette Selector", "Select $(d^-, r^+)$ via\nWeights $(\\omega^-, \\omega^+)$", fc="#FFFBEB", ec="#B45309")
    _arrow(ax, 0.10, 0.58, 0.10, 0.46, "#1B4965")

    # Destroy Pool Container
    d_cont = mpatches.FancyBboxPatch((0.22, 0.53), 0.23, 0.41, boxstyle="round,pad=0.01,rounding_size=0.018", fc="#FEF2F2", ec="#C53030", lw=1.0, zorder=1)
    ax.add_patch(d_cont)
    ax.text(0.335, 0.905, "Destroy Operator Pool $\\Omega^-$", ha="center", va="center", fontsize=6.9, fontweight="bold", color="#9B2C2C")
    _box(ax, 0.235, 0.79, 0.20, 0.075, "D1: Heat-Cluster Removal", ec="#C53030")
    _box(ax, 0.235, 0.70, 0.20, 0.075, "D2: Slew-Conflict Removal", ec="#C53030")
    _box(ax, 0.235, 0.61, 0.20, 0.075, "D3: Spatiotemporal Shaw", ec="#C53030")
    _box(ax, 0.235, 0.54, 0.20, 0.055, "D4: Random Escape (q%)", ec="#C53030")

    # Repair Pool Container
    r_cont = mpatches.FancyBboxPatch((0.49, 0.53), 0.23, 0.41, boxstyle="round,pad=0.01,rounding_size=0.018", fc="#F0FDF4", ec="#1D7874", lw=1.0, zorder=1)
    ax.add_patch(r_cont)
    ax.text(0.605, 0.905, "Repair Operator Pool $\\Omega^+$", ha="center", va="center", fontsize=6.9, fontweight="bold", color="#115E59")
    _box(ax, 0.505, 0.77, 0.20, 0.09, "R1: Regret-3 Insertion", "Lookahead $\\Delta f_2 - \\Delta f_1$", ec="#1D7874")
    _box(ax, 0.505, 0.66, 0.20, 0.09, "R2: Heat-Density Greedy", "Marginal Heat / Slew", ec="#1D7874")
    _box(ax, 0.505, 0.55, 0.20, 0.09, "R3: Downlink-Sync Repair", "SSR & GS Window Fit", ec="#1D7874")

    _arrow(ax, 0.18, 0.72, 0.22, 0.72, "#C53030")
    # Clean orthogonal operator selection lines into bottom of Destroy & Repair pools
    ax.plot([0.18, 0.335], [0.35, 0.35], linestyle="--", color="#B45309", lw=1.1)
    _arrow(ax, 0.335, 0.35, 0.335, 0.53, "#B45309", ls="--")
    ax.plot([0.335, 0.605], [0.35, 0.35], linestyle="--", color="#B45309", lw=1.1)
    _arrow(ax, 0.605, 0.35, 0.605, 0.53, "#B45309", ls="--")
    _arrow(ax, 0.45, 0.72, 0.49, 0.72, "#1E3A5F")

    # Right: Feasibility Filter & SA Acceptance
    _box(ax, 0.76, 0.68, 0.21, 0.22, "Incremental Feasibility", "O(1) Time-Window Slack,\nRoll Cone & SSR Check", fc="#F8FAFC", ec="#334155")
    _box(ax, 0.76, 0.38, 0.21, 0.22, "SA Acceptance & Elite LS", "Accept if $\\Delta f > 0$ or\n$\\exp(\\Delta f / T_k) > u$", fc="#EFF6FF", ec="#1E40AF")

    _arrow(ax, 0.72, 0.76, 0.76, 0.76, "#1D7874")
    _arrow(ax, 0.865, 0.68, 0.865, 0.60, "#334155")

    # Bottom Feedback Loop: Credit Assignment & Adaptive Weight Update
    _box(
        ax, 0.22, 0.06, 0.51, 0.24,
        "Segment Credit Assignment & Adaptive Weight Update",
        "Scores: $\\sigma_1$ (Global Best) > $\\sigma_2$ (Improved $S$) > $\\sigma_3$ (SA Accepted)\n$\\omega_i \\leftarrow (1 - \\rho)\\omega_i + \\rho (\\pi_i / \\theta_i)$",
        fc="#FFFBEB", ec="#B45309", lw=1.15
    )

    # Orthogonal return arrows
    ax.plot([0.865, 0.865, 0.73], [0.38, 0.18, 0.18], color="#B45309", lw=1.15)
    _arrow(ax, 0.75, 0.18, 0.73, 0.18, "#B45309")
    ax.plot([0.22, 0.10, 0.10], [0.18, 0.18, 0.22], color="#B45309", lw=1.15)
    _arrow(ax, 0.10, 0.19, 0.10, 0.22, "#B45309")

    # Clean orthogonal incumbent S update corridor (between y=0.45 and pools y=0.53)
    ax.plot([0.76, 0.20, 0.20], [0.45, 0.45, 0.64], linestyle=":", color="#1E40AF", lw=1.15)
    _arrow(ax, 0.20, 0.64, 0.18, 0.64, "#1E40AF", ls=":")
    ax.text(0.50, 0.478, "Update $S$ & Global Best $S^*$", fontsize=6.0, fontweight="bold", color="#1E40AF", ha="center")

    return save_publication_figure(fig, out_stem)
