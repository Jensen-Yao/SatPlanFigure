"""Template 26: Lagrangian Relaxation Coupling-Constraint Dualization & Subgradient Update Schematic.

Pure editable vector Operations Research decomposition diagram for Management Science / EJOR / IISE / TAES.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .diagram_engine import draw_ortho_arrow, draw_smart_box
from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_26_lagrangian_relaxation_subgradient_arch",
    "name": "t26_lagrangian_relaxation_subgradient_arch",
    "title": "Lagrangian Relaxation Dual Decomposition & Primal Repair Heuristic Architecture",
    "caption": (
        "Lagrangian Relaxation (LR) decomposition framework dualizing cross-satellite target exclusivity "
        "and ground-station antenna capacity constraints via multipliers $(\\lambda^{(k)}, \\mu^{(k)})$, "
        "enabling parallel time-indexed dynamic programming per satellite paired with primal conflict repair."
    ),
    "topics": ["operations-research", "resource-scheduling", "sat-mission-planning", "ttc-rs-distribution"],
    "figure_type": "algorithm-framework",
    "profile": "informs-ejor",
}


def render(out_stem: Path, profile_id: str = "informs-ejor") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.45))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    draw_smart_box(
        ax, 0.02, 0.56, 0.21, 0.34,
        "Coupled Primal MILP",
        "Target Exclusivity $\\sum x_i \\leq 1$ & Antenna Cap $\\sum z_g \\leq C_g$",
        fc="#F8FAFC", ec="#334155", canvas_w_in=width_in
    )
    draw_smart_box(
        ax, 0.02, 0.12, 0.21, 0.30,
        "Subgradient Update",
        "$\\lambda^{(t+1)} = [\\lambda^{(t)} + \\alpha g_t]^+$",
        fc="#FFFBEB", ec="#B45309", canvas_w_in=width_in
    )

    # Center: Decoupled Satellite DP Subproblems
    dp_frame = mpatches.FancyBboxPatch((0.28, 0.46), 0.44, 0.45, boxstyle="round,pad=0.008,rounding_size=0.016", fc="#EFF6FF", ec="#1E40AF", lw=1.05)
    ax.add_patch(dp_frame)
    ax.text(0.50, 0.875, "Decoupled Satellite Subproblems $L_k(\\lambda, \\mu)$", ha="center", va="center", fontsize=6.6, fontweight="bold", color="#1E40AF")
    draw_smart_box(ax, 0.30, 0.50, 0.185, 0.32, "Modified Prize", "Net Prize $p_i - \\lambda_i$\nAntenna Cost $\\mu_g$", ec="#1E40AF", canvas_w_in=width_in)
    draw_smart_box(ax, 0.515, 0.50, 0.185, 0.32, "Time-Indexed DP", "Parallel Forward DAG Shortest Path", ec="#1E40AF", canvas_w_in=width_in)

    # Center Bottom: Primal Feasibility Repair Heuristic
    draw_smart_box(
        ax, 0.28, 0.12, 0.44, 0.26,
        "Primal Conflict Resolution & Regret Re-Insertion",
        "Resolve Duplicate Claims ($\\sum x_i > 1$) by Marginal Gain & Fill Idle VTWs",
        fc="#F0FDF4", ec="#1D7874", canvas_w_in=width_in
    )

    # Right: Duality Gap Gate
    draw_smart_box(
        ax, 0.77, 0.54, 0.21, 0.34,
        "Duality Gap Monitor",
        "Best $UB^*$ & Best $LB^*$\nCheck $(UB^* - LB^*)/LB^* \\leq \\varepsilon$",
        fc="#FEF2F2", ec="#C53030", canvas_w_in=width_in
    )
    draw_smart_box(
        ax, 0.77, 0.12, 0.21, 0.26,
        "Near-Optimal Output",
        "Feasible Schedule $S^*$ with Guaranteed Gap Certificate",
        fc="#F0FDF4", ec="#115E59", canvas_w_in=width_in
    )

    draw_ortho_arrow(ax, [(0.23, 0.73), (0.28, 0.73)], color="#334155", label="Dualize", label_pos=(0.255, 0.77))
    draw_ortho_arrow(ax, [(0.485, 0.66), (0.515, 0.66)], color="#1E40AF")
    draw_ortho_arrow(ax, [(0.50, 0.46), (0.50, 0.38)], color="#1D7874", label="Relaxed $x$", label_pos=(0.565, 0.42))
    draw_ortho_arrow(ax, [(0.72, 0.71), (0.77, 0.71)], color="#1E40AF", label="$UB$", label_pos=(0.745, 0.75))
    draw_ortho_arrow(ax, [(0.72, 0.25), (0.745, 0.25), (0.745, 0.62), (0.77, 0.62)], color="#1D7874", label="$LB$", label_pos=(0.745, 0.44))
    draw_ortho_arrow(ax, [(0.875, 0.54), (0.875, 0.38)], color="#115E59", label="Gap $\\leq \\varepsilon$", label_pos=(0.925, 0.46))
    draw_ortho_arrow(ax, [(0.28, 0.22), (0.23, 0.22)], color="#B45309", ls="--", label="Violations", label_pos=(0.255, 0.165))
    draw_ortho_arrow(ax, [(0.125, 0.42), (0.125, 0.49), (0.28, 0.49)], color="#B45309", ls="--", label="$\\lambda$", label_pos=(0.18, 0.46))

    return save_publication_figure(fig, out_stem)
