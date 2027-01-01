"""Template 19: Variable Neighborhood Search (VNS) & Tabu Shaking Multi-Operator Transition Flow.

Pure editable vector metaheuristic schematic for Journal of Heuristics / COR / EJOR / CAIE.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .diagram_engine import draw_ortho_arrow, draw_smart_box
from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_19_vns_tabu_neighborhood_shaking_flow",
    "name": "t19_vns_tabu_neighborhood_shaking_flow",
    "title": "Variable Neighborhood Search (VNS) & Tabu-Guided Local Descent Architecture",
    "caption": (
        "Systematic neighborhood-switching mechanism of the hybrid Variable Neighborhood Tabu Search (VNTS). "
        "Whenever local tabu descent stalls in neighborhood structure $N_k$, shaking perturbs the incumbent "
        "across progressively broader intra-orbit and cross-satellite neighborhoods ($k = 1 \\dots k_{\\max}$), "
        "resetting to $k = 1$ immediately upon discovering a strict or aspiration-qualified improvement."
    ),
    "topics": ["heuristic-algorithms", "resource-scheduling", "operations-research", "sat-mission-planning"],
    "figure_type": "algorithm-framework",
    "profile": "informs-ejor",
}


def render(out_stem: Path, profile_id: str = "informs-ejor") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.45))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    draw_smart_box(ax, 0.02, 0.62, 0.17, 0.24, "Constructive Seed", "Earliest-VTW & Max-Heat Schedule $S_0$, Set $k \\leftarrow 1$", fc="#F0F7FF", ec="#1E40AF", canvas_w_in=width_in)
    draw_smart_box(ax, 0.02, 0.20, 0.17, 0.24, "Neighborhood Index", "Reset $k \\leftarrow 1$ if Improved; Else $k \\leftarrow k + 1$", fc="#FFFBEB", ec="#B45309", canvas_w_in=width_in)

    # Shaking Hierarchy Container
    shk = mpatches.FancyBboxPatch((0.23, 0.34), 0.26, 0.58, boxstyle="round,pad=0.008,rounding_size=0.016", fc="#FEF2F2", ec="#C53030", lw=1.0)
    ax.add_patch(shk)
    ax.text(0.36, 0.885, "Ordered Shaking Structures $\\mathcal{N}_k$", ha="center", va="center", fontsize=6.7, fontweight="bold", color="#9B2C2C")
    draw_smart_box(ax, 0.248, 0.74, 0.224, 0.10, "$\\mathcal{N}_1$: Intra-Orbit Task Swap", ec="#C53030", canvas_w_in=width_in)
    draw_smart_box(ax, 0.248, 0.62, 0.224, 0.10, "$\\mathcal{N}_2$: Slew- Slack 2-Opt* Move", ec="#C53030", canvas_w_in=width_in)
    draw_smart_box(ax, 0.248, 0.50, 0.224, 0.10, "$\\mathcal{N}_3$: Cross-Satellite Relocate", ec="#C53030", canvas_w_in=width_in)
    draw_smart_box(ax, 0.248, 0.37, 0.224, 0.10, "$\\mathcal{N}_4$: Downlink Window Ejection", ec="#C53030", canvas_w_in=width_in)

    # Tabu Intensification Container
    tab = mpatches.FancyBboxPatch((0.53, 0.34), 0.23, 0.58, boxstyle="round,pad=0.008,rounding_size=0.016", fc="#F0FDF4", ec="#1D7874", lw=1.0)
    ax.add_patch(tab)
    ax.text(0.645, 0.885, "Tabu Local Descent on $S'$", ha="center", va="center", fontsize=6.7, fontweight="bold", color="#115E59")
    draw_smart_box(ax, 0.548, 0.64, 0.194, 0.19, "Short-Term Tabu List", "Forbid Reversing Arc $(i,j)$ for Tenure $\\tau$", ec="#1D7874", canvas_w_in=width_in)
    draw_smart_box(ax, 0.548, 0.39, 0.194, 0.19, "Aspiration Criterion", "Override Tabu if $f(S_2) > f(S^*)$", ec="#1D7874", canvas_w_in=width_in)

    # Right: Move or Restart Gate
    draw_smart_box(ax, 0.80, 0.62, 0.18, 0.25, "Move Acceptance", "Compare $f(S_2)$ vs. Incumbent $f(S)$", fc="#EFF6FF", ec="#1E40AF", canvas_w_in=width_in)
    draw_smart_box(ax, 0.80, 0.20, 0.18, 0.24, "Elite Schedule $S^*$", "Stop when $k > K$ & Budget Hit", fc="#F8FAFC", ec="#334155", canvas_w_in=width_in)

    draw_ortho_arrow(ax, [(0.19, 0.74), (0.23, 0.74)], color="#1E40AF")
    draw_ortho_arrow(ax, [(0.19, 0.32), (0.36, 0.32), (0.36, 0.34)], color="#B45309", ls="--")
    draw_ortho_arrow(ax, [(0.49, 0.63), (0.53, 0.63)], color="#C53030", label="$S_1$", label_pos=(0.51, 0.668))
    draw_ortho_arrow(ax, [(0.645, 0.64), (0.645, 0.58)], color="#1D7874")
    draw_ortho_arrow(ax, [(0.76, 0.73), (0.80, 0.73)], color="#1D7874", label="$S_2$", label_pos=(0.78, 0.768))
    draw_ortho_arrow(ax, [(0.89, 0.62), (0.89, 0.44)], color="#334155", label="Stop", label_pos=(0.93, 0.53))

    # Feedback corridor along bottom
    ax.plot([0.80, 0.78, 0.78, 0.105, 0.105], [0.68, 0.68, 0.08, 0.08, 0.20], linestyle="--", color="#B45309", lw=1.15)
    draw_ortho_arrow(ax, [(0.105, 0.17), (0.105, 0.20)], color="#B45309", ls="--")
    ax.text(0.45, 0.125, "Feedback: If $f(S_2) > f(S)$, update $S$ and reset $k=1$; else expand neighborhood $k \\to k+1$", ha="center", va="center", fontsize=6.55, fontweight="bold", color="#B45309")

    return save_publication_figure(fig, out_stem)
