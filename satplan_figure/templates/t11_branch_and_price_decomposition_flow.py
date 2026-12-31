"""Template 11: Operations Research Branch-and-Price & Column Generation Decomposition Diagram.

Pure editable vector exact mathematical programming framework schematic for
Operations Research / Management Science / Transportation Science / EJOR:
- Restricted Master Problem (RMP: Set-Partitioning LP Relaxation)
- Dual Multipliers Transfer -> Parallel Satellite Pricing Subproblems (ESPPRC with Resource Labels)
- Negative Reduced-Cost Column Injection Loop + Cutting Planes & Branch-and-Bound Tree
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_11_branch_and_price_decomposition_flow",
    "name": "t11_branch_and_price_decomposition_flow",
    "title": "Branch-and-Price & Column Generation Master-Pricing Decomposition Schematic",
    "caption": (
        "Exact Branch-and-Price mathematical decomposition framework for multi-satellite time-windowed "
        "observation and downlink scheduling. Dual variables from the Restricted Master Problem (RMP) "
        "guide parallel Elementary Shortest Path Problems with Resource Constraints (ESPPRC) pricing "
        "subproblems per satellite, embedded within a Ryan-Foster & time-window Branch-and-Bound tree."
    ),
    "topics": ["operations-research", "resource-scheduling", "sat-mission-planning", "imaging-downlink"],
    "figure_type": "algorithm-framework",
    "profile": "informs-ejor",
}


def _node(ax, x, y, w, h, title, sub="", fc="#FFFFFF", ec="#1B365D", lw=1.15, tc="#0F172A"):
    p = mpatches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.010,rounding_size=0.015",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(p)
    if sub:
        title_y = y + h * (0.72 if "\n" in sub else 0.67)
        sub_y = y + h * (0.33 if "\n" in sub else 0.28)
        ax.text(x + w * 0.5, title_y, title, ha="center", va="center", fontsize=6.95, fontweight="bold", color=tc, zorder=4)
        ax.text(x + w * 0.5, sub_y, sub, ha="center", va="center", fontsize=6.55, color="#334155", zorder=4)
    else:
        ax.text(x + w * 0.5, y + h * 0.50, title, ha="center", va="center", fontsize=7.0, fontweight="bold", color=tc, zorder=4)


def _arr(ax, x0, y0, x1, y1, col="#1B365D", ls="-", lw=1.15):
    a = mpatches.FancyArrowPatch(
        (x0, y0), (x1, y1),
        arrowstyle="-|>,head_length=4.5,head_width=2.6",
        linestyle=ls, linewidth=lw, color=col, zorder=5
    )
    ax.add_patch(a)


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.47))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Outer Column Generation dashed container
    cg_frame = mpatches.FancyBboxPatch(
        (0.22, 0.28), 0.52, 0.65,
        boxstyle="round,pad=0.012,rounding_size=0.02",
        facecolor="#F8FAFC", edgecolor="#2B6CB0", linestyle="--", linewidth=1.1, zorder=1
    )
    ax.add_patch(cg_frame)
    ax.text(0.48, 0.90, "Column Generation Inner Loop (at Each B&B Node)", ha="center", va="center", fontsize=7.0, fontweight="bold", color="#1E40AF")

    # Left: Initial Warm-Start & B&B Node Queue
    _node(ax, 0.02, 0.64, 0.16, 0.22, "ALNS Warm-Start", "Initial Feasible Orbit\nColumns $\\Omega_0$ & LB", fc="#FFFBEB", ec="#B45309")
    _node(ax, 0.02, 0.32, 0.16, 0.22, "Active B&B Queue", "Best-Bound Node\n& Branch Constraints", fc="#F0F7FF", ec="#1B4965")
    _arr(ax, 0.18, 0.76, 0.25, 0.76, "#B45309")
    ax.plot([0.18, 0.205, 0.205], [0.43, 0.43, 0.68], color="#1B4965", lw=1.15)
    _arr(ax, 0.205, 0.68, 0.25, 0.68, "#1B4965")

    # Center Top: Restricted Master Problem (RMP)
    _node(
        ax, 0.25, 0.63, 0.46, 0.22,
        "Restricted Master Problem (RMP — LP Relaxation)",
        "max $\\sum c_p \\lambda_p$   s.t. Target Coverage $\\leq 1$ ($\\pi_i$),\nGS Capacity ($\\eta_g$),  Orbit Convexity ($\\mu_k$)",
        fc="#EFF6FF", ec="#1E40AF"
    )

    # Center Bottom: Parallel ESPPRC Pricing Subproblems
    _node(
        ax, 0.25, 0.32, 0.46, 0.22,
        "Parallel Satellite Pricing Subproblems (ESPPRC)",
        "Bi-Directional Label Setting on Time-Expanded DAG\nResources: Time $t$, Roll $\\phi$, SSR $m$, Battery $e$",
        fc="#F0FDF4", ec="#1D7874"
    )

    # Dual prices down arrow & New columns up arrow
    _arr(ax, 0.37, 0.63, 0.37, 0.54, "#1E40AF")
    ax.text(0.355, 0.585, "Duals $(\\pi, \\eta, \\mu)$", ha="right", va="center", fontsize=6.7, fontweight="bold", color="#1E40AF")

    _arr(ax, 0.59, 0.54, 0.59, 0.63, "#1D7874")
    ax.text(0.605, 0.585, "Columns $\\bar{c}_p > 0$", ha="left", va="center", fontsize=6.7, fontweight="bold", color="#1D7874")

    # Right Column: Optimality Check, Cutting Planes, Branching & Output
    _node(ax, 0.78, 0.64, 0.19, 0.21, "LP Bound & Cuts", "No $\\bar{c}_p > 0$ Found;\nAdd Subset-Row Cuts", fc="#FEF2F2", ec="#C53030")
    _node(ax, 0.78, 0.34, 0.19, 0.21, "Integrality & Branch", "Branch on Arc $x_{ij}$\nor Time-Window Split", fc="#FFFBEB", ec="#B45309")
    _node(ax, 0.78, 0.06, 0.19, 0.19, "Exact / $\\varepsilon$-Optimal", "Certified Schedule $S^*$\n& Optimality Gap", fc="#F0FDF4", ec="#115E59")

    _arr(ax, 0.71, 0.74, 0.78, 0.74, "#C53030")
    _arr(ax, 0.875, 0.64, 0.875, 0.55, "#C53030")
    _arr(ax, 0.875, 0.34, 0.875, 0.25, "#115E59")
    ax.text(0.89, 0.295, "Integer $\\lambda^*$", ha="left", va="center", fontsize=6.6, fontweight="bold", color="#115E59")

    # Fractional branch feedback back to Active B&B Queue
    ax.plot([0.78, 0.755, 0.755, 0.10, 0.10], [0.44, 0.44, 0.14, 0.14, 0.32], linestyle="--", color="#B45309", lw=1.1)
    _arr(ax, 0.10, 0.29, 0.10, 0.32, "#B45309", ls="--")
    ax.text(0.425, 0.172, "Fractional Solution: Enqueue Child Nodes with Branching Arcs", ha="center", va="center", fontsize=6.55, fontweight="bold", color="#B45309")

    return save_publication_figure(fig, out_stem)
