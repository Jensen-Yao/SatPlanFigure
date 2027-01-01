"""Template 15: Exact & Logic-Based Benders Decomposition Master-Subproblem Cut Loop.

Pure editable vector Operations Research schematic for EJOR / COR / Operations Research / Transportation Science.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .diagram_engine import draw_ortho_arrow, draw_smart_box
from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_15_benders_decomposition_cut_loop",
    "name": "t15_benders_decomposition_cut_loop",
    "title": "Logic-Based Benders Decomposition Master–Subproblem Cut Generation Framework",
    "caption": (
        "Two-stage Logic-Based Benders Decomposition (LBBD) architecture for coupled constellation task "
        "assignment and continuous attitude-slew/downlink timing. First-stage integer allocations trigger "
        "decoupled per-satellite feasibility and optimality subproblems, returning strengthened combinatorial "
        "no-good and analytical Benders cuts until upper-lower bound convergence."
    ),
    "topics": ["operations-research", "resource-scheduling", "sat-mission-planning", "imaging-downlink"],
    "figure_type": "algorithm-framework",
    "profile": "informs-ejor",
}


def render(out_stem: Path, profile_id: str = "informs-ejor") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.46))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Left: Preprocessing & Valid Inequalities
    draw_smart_box(
        ax, 0.02, 0.60, 0.19, 0.26,
        "Instance & VTW Graph",
        "Pre-Eliminate Clique Conflicts & Lift Subtour Cuts",
        fc="#F8FAFC", ec="#334155", canvas_w_in=width_in
    )
    draw_smart_box(
        ax, 0.02, 0.18, 0.19, 0.26,
        "Benders Cut Pool ($C$)",
        "Feasibility No-Good & Pareto-Optimal Cuts",
        fc="#FEF2F2", ec="#C53030", canvas_w_in=width_in
    )

    # Center Top: Master Problem
    draw_smart_box(
        ax, 0.26, 0.60, 0.45, 0.27,
        "Relaxed Master Problem (RMP — Integer Assignment)",
        "Assign Targets & Ground Antennas $y(i,k) \\in \\{0,1\\},\\; \\eta \\geq \\text{Cuts}(C)$\nUpdates Global Lower Bound $LB$",
        fc="#EFF6FF", ec="#1E40AF", canvas_w_in=width_in
    )

    # Center Bottom: Parallel Satellite Subproblems
    sub_frame = mpatches.FancyBboxPatch(
        (0.26, 0.14), 0.45, 0.34,
        boxstyle="round,pad=0.008,rounding_size=0.016",
        facecolor="#F0FDF4", edgecolor="#1D7874", linestyle="--", linewidth=1.05, zorder=1
    )
    ax.add_patch(sub_frame)
    ax.text(0.485, 0.445, "Decoupled Parallel Satellite Subproblems $SP(\\bar{y})$", ha="center", va="center", fontsize=6.7, fontweight="bold", color="#115E59")
    draw_smart_box(ax, 0.28, 0.18, 0.195, 0.21, "Kinematic & SSR Check", "Continuous Slew $t$, Roll $\\phi$ & Memory LP", ec="#1D7874", canvas_w_in=width_in)
    draw_smart_box(ax, 0.50, 0.18, 0.195, 0.21, "Minimal Conflict Core", "Extract Irreducible Set $I^*$ via Greedy Ray", ec="#1D7874", canvas_w_in=width_in)

    # Right: Convergence Gate & Certified Output
    draw_smart_box(
        ax, 0.76, 0.58, 0.21, 0.27,
        "Bound Convergence",
        "Update $UB$;\nCheck $(UB - LB)/UB \\leq \\varepsilon$",
        fc="#FFFBEB", ec="#B45309", canvas_w_in=width_in
    )
    draw_smart_box(
        ax, 0.76, 0.16, 0.21, 0.24,
        "Exact Optimal Schedule",
        "Conflict-Free Timeline $(y^*, t^*)$ & Dual Proof",
        fc="#F0FDF4", ec="#115E59", canvas_w_in=width_in
    )

    draw_ortho_arrow(ax, [(0.21, 0.73), (0.26, 0.73)], color="#334155")
    draw_ortho_arrow(ax, [(0.21, 0.31), (0.235, 0.31), (0.235, 0.67), (0.26, 0.67)], color="#C53030", label="Inject Cuts", label_pos=(0.17, 0.51))
    draw_ortho_arrow(ax, [(0.485, 0.60), (0.485, 0.48)], color="#1E40AF", label="Trial Allocation $\\bar{y}$", label_pos=(0.57, 0.54))
    draw_ortho_arrow(ax, [(0.475, 0.285), (0.50, 0.285)], color="#1D7874")
    draw_ortho_arrow(ax, [(0.26, 0.26), (0.21, 0.26)], color="#C53030", ls="--")
    draw_ortho_arrow(ax, [(0.71, 0.72), (0.76, 0.72)], color="#1E40AF", label="$LB$", label_pos=(0.735, 0.755))
    draw_ortho_arrow(ax, [(0.71, 0.31), (0.735, 0.31), (0.735, 0.66), (0.76, 0.66)], color="#1D7874", label="$UB$", label_pos=(0.735, 0.49))
    draw_ortho_arrow(ax, [(0.865, 0.58), (0.865, 0.40)], color="#115E59", label="Converged", label_pos=(0.92, 0.49))

    return save_publication_figure(fig, out_stem)
