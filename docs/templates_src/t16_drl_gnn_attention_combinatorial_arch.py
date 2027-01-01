"""Template 16: Heterogeneous GNN + Transformer Pointer-Attention Neural Combinatorial Architecture.

Pure editable vector DRL-OR architecture schematic for IEEE TEVC / TGRS / Nature Machine Intelligence / EJOR.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .diagram_engine import draw_ortho_arrow, draw_smart_box
from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_16_drl_gnn_attention_combinatorial_arch",
    "name": "t16_drl_gnn_attention_combinatorial_arch",
    "title": "Heterogeneous GNN & Kinematic-Masked Pointer Attention DRL-OR Architecture",
    "caption": (
        "End-to-end neural combinatorial optimization architecture for real-time satellite and vehicle "
        "scheduling. A bipartite satellite–window Graph Neural Network (GNN) encodes spatial-kinematic "
        "relations, while an autoregressive Multi-Head Pointer Decoder applies hard slew/SSR/time-window "
        "feasibility masks trained via POMO shared-baseline policy gradients."
    ),
    "topics": ["intelligent-optimization", "operations-research", "sat-mission-planning", "resource-scheduling"],
    "figure_type": "algorithm-framework",
    "profile": "nature-science",
}


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.45))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Stage 1: Heterogeneous Graph State
    s1 = mpatches.FancyBboxPatch((0.02, 0.36), 0.21, 0.56, boxstyle="round,pad=0.008,rounding_size=0.016", fc="#F0F7FF", ec="#1E40AF", lw=1.0)
    ax.add_patch(s1)
    ax.text(0.125, 0.885, "I. Bipartite Graph State", ha="center", va="center", fontsize=6.7, fontweight="bold", color="#1E40AF")
    draw_smart_box(ax, 0.035, 0.66, 0.18, 0.17, "Target & VTW Nodes", "Profit $p_i$, Heat $h_i$\nVTW $[e_i, l_i]$, Roll $\\phi_i$", ec="#1E40AF", canvas_w_in=width_in)
    draw_smart_box(ax, 0.035, 0.40, 0.18, 0.19, "Slew & Resource Edges", "Transition $\\Delta t_{ij}$, Energy $\\Delta e_{ij}$", ec="#1E40AF", canvas_w_in=width_in)

    # Stage 2: HetGNN Encoder
    s2 = mpatches.FancyBboxPatch((0.27, 0.36), 0.22, 0.56, boxstyle="round,pad=0.008,rounding_size=0.016", fc="#F0FDF4", ec="#1D7874", lw=1.0)
    ax.add_patch(s2)
    ax.text(0.38, 0.885, "II. $L$-Layer HetGNN Encoder", ha="center", va="center", fontsize=6.7, fontweight="bold", color="#115E59")
    draw_smart_box(ax, 0.285, 0.66, 0.19, 0.17, "Edge-Gated Attention", "$h_i^{(\\ell+1)} = \\mathrm{LN}(h_i^{(\\ell)} + \\mathrm{MHA})$", ec="#1D7874", canvas_w_in=width_in)
    draw_smart_box(ax, 0.285, 0.40, 0.19, 0.19, "Global Graph Pooling", "Fleet Context Embedding $\\bar{h}_{\\mathcal{G}}$", ec="#1D7874", canvas_w_in=width_in)

    # Stage 3: Kinematic-Masked Pointer Decoder
    s3 = mpatches.FancyBboxPatch((0.53, 0.36), 0.23, 0.56, boxstyle="round,pad=0.008,rounding_size=0.016", fc="#FFFBEB", ec="#B45309", lw=1.0)
    ax.add_patch(s3)
    ax.text(0.645, 0.885, "III. Masked Pointer Decoder", ha="center", va="center", fontsize=6.7, fontweight="bold", color="#B45309")
    draw_smart_box(ax, 0.545, 0.66, 0.20, 0.17, "Dynamic Context Query", "Time $t_k$, Roll $\\phi_k$, SSR $m_k$, SoC", ec="#B45309", canvas_w_in=width_in)
    draw_smart_box(ax, 0.545, 0.40, 0.20, 0.19, "Hard Feasibility Mask", "Mask $u_j = -\\infty$ if VTW/Slew/SSR Infeasible", ec="#C53030", fc="#FEF2F2", canvas_w_in=width_in)

    # Stage 4: Action & POMO RL Update
    draw_smart_box(ax, 0.80, 0.65, 0.18, 0.24, "Softmax Action $\\pi_\\theta$", "Sample / Greedy-Rollout Next Strip $a_t$", fc="#EFF6FF", ec="#1E40AF", canvas_w_in=width_in)
    draw_smart_box(ax, 0.80, 0.36, 0.18, 0.22, "2-Opt / ALNS Polish", "Optional Post-Hoc Local Search", fc="#F8FAFC", ec="#334155", canvas_w_in=width_in)

    # Bottom POMO Policy Gradient Bar
    draw_smart_box(
        ax, 0.22, 0.07, 0.56, 0.20,
        "POMO Multi-Trajectory Policy Gradient & Critic-Free Shared Baseline",
        "$\\nabla_\\theta J(\\theta) \\approx \\frac{1}{N} \\sum_{k=1}^{N} (R(\\tau^{(k)}) - \\bar{R}_{\\text{POMO}}) \\nabla_\\theta \\log \\pi_\\theta(\\tau^{(k)} \\mid \\mathcal{G})$",
        fc="#EEF2FF", ec="#3730A3", canvas_w_in=width_in
    )

    draw_ortho_arrow(ax, [(0.23, 0.74), (0.27, 0.74)], color="#1E40AF")
    draw_ortho_arrow(ax, [(0.23, 0.50), (0.27, 0.50)], color="#1E40AF")
    draw_ortho_arrow(ax, [(0.38, 0.66), (0.38, 0.59)], color="#1D7874")
    draw_ortho_arrow(ax, [(0.49, 0.74), (0.53, 0.74)], color="#1D7874")
    draw_ortho_arrow(ax, [(0.49, 0.50), (0.53, 0.50)], color="#1D7874")
    draw_ortho_arrow(ax, [(0.645, 0.66), (0.645, 0.59)], color="#B45309")
    draw_ortho_arrow(ax, [(0.76, 0.75), (0.80, 0.75)], color="#B45309")
    draw_ortho_arrow(ax, [(0.89, 0.65), (0.89, 0.58)], color="#334155")

    # Feedback arrows
    draw_ortho_arrow(ax, [(0.89, 0.36), (0.89, 0.17), (0.78, 0.17)], color="#3730A3", label="Reward $R(\\tau)$", label_pos=(0.85, 0.12))
    draw_ortho_arrow(ax, [(0.22, 0.17), (0.125, 0.17), (0.125, 0.36)], color="#3730A3", ls="--", label="Update $\\theta$", label_pos=(0.125, 0.12))

    return save_publication_figure(fig, out_stem)
