"""Template 25: Two-Layer Chromosome Encoding, Precedence Crossover & Active VTW Decoder Schematic.

Pure editable vector representation diagram for Evolutionary / Heuristic Scheduling papers (CAIE, EJOR, SWEVO, COR).
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .diagram_engine import draw_ortho_arrow, draw_smart_box
from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_25_chromosome_encoding_decoding_schematic",
    "name": "t25_chromosome_encoding_decoding_schematic",
    "title": "Two-Layer Task-Permutation & Satellite-VTW Chromosome Encoding and Active Decoder",
    "caption": (
        "Genotype-to-phenotype encoding and active schedule decoding mechanism: Layer I encodes priority task "
        "insertion order $\\pi$, Layer II encodes assigned satellite-window index $w_i$, followed by POX crossover, "
        "adaptive window mutation, and earliest-feasible slew/SSR left-shift active schedule decoding."
    ),
    "topics": ["heuristic-algorithms", "intelligent-optimization", "resource-scheduling", "sat-mission-planning"],
    "figure_type": "algorithm-framework",
    "profile": "informs-ejor",
}


def render(out_stem: Path, profile_id: str = "informs-ejor") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.43))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Left: Two-Layer Chromosome Representation Table
    cont = mpatches.FancyBboxPatch((0.02, 0.44), 0.44, 0.48, boxstyle="round,pad=0.008,rounding_size=0.016", fc="#F8FAFC", ec="#1E3A5F", lw=1.05)
    ax.add_patch(cont)
    ax.text(0.24, 0.88, "Two-Layer Coupled Chromosome Genotype", ha="center", va="center", fontsize=6.9, fontweight="bold", color="#0F172A")

    genes_t = ["$T_4$", "$T_1$", "$T_6$", "$T_2$", "$T_5$", "$T_3$"]
    genes_s = ["S2-W1", "S1-W2", "S2-W2", "S3-W1", "S1-W3", "S2-W3"]
    cols_g = ["#EFF6FF", "#F0FDF4", "#EFF6FF", "#FFFBEB", "#F0FDF4", "#EFF6FF"]

    ax.text(0.035, 0.74, "Layer I\n(Order $\\pi$)", ha="left", va="center", fontsize=6.4, fontweight="bold", color="#1E40AF")
    ax.text(0.035, 0.56, "Layer II\n(Sat-VTW)", ha="left", va="center", fontsize=6.4, fontweight="bold", color="#1D7874")

    gx0 = 0.135
    gw = 0.050
    for idx, (gt, gs, gc) in enumerate(zip(genes_t, genes_s, cols_g)):
        x = gx0 + idx * (gw + 0.003)
        r1 = mpatches.Rectangle((x, 0.68), gw, 0.12, facecolor=gc, edgecolor="#1E40AF", lw=0.9)
        r2 = mpatches.Rectangle((x, 0.50), gw, 0.12, facecolor=gc, edgecolor="#1D7874", lw=0.9)
        ax.add_patch(r1)
        ax.add_patch(r2)
        ax.text(x + gw * 0.5, 0.74, gt, ha="center", va="center", fontsize=6.6, fontweight="bold", color="#0F172A")
        ax.text(x + gw * 0.5, 0.56, gs, ha="center", va="center", fontsize=6.1, color="#334155")

    # Bottom Left: Variation Operators
    draw_smart_box(
        ax, 0.02, 0.10, 0.44, 0.24,
        "Structure-Preserving Genetic Operators",
        "Layer I: Precedence-Preserving POX Crossover & 2-Opt\nLayer II: VTW Load-Balancing Mutation",
        fc="#FFFBEB", ec="#B45309", canvas_w_in=width_in
    )
    draw_ortho_arrow(ax, [(0.24, 0.44), (0.24, 0.34)], color="#B45309")

    # Right Top: Active Left-Shift Decoder
    draw_smart_box(
        ax, 0.52, 0.56, 0.45, 0.35,
        "Active Earliest-Valid-Window Schedule Decoder",
        "For each task in $\\pi$: check attitude slew $t_0 + \\Delta t(\\phi) \\leq l_i$ & SSR quota $m_k + d_i \\leq M$; insert into earliest slack gap or skip",
        fc="#F0FDF4", ec="#1D7874", canvas_w_in=width_in
    )

    # Right Bottom: Decoded Phenotype & Fitness
    draw_smart_box(
        ax, 0.52, 0.10, 0.45, 0.34,
        "Decoded Conflict-Free Phenotype & Fitness Vector",
        "S1: $[T_1 \\to T_5 \\to \\text{GS}]$  |  S2: $[T_4 \\to T_6 \\to T_3]$  |  S3: $[T_2]$\nEvaluate $\\mathbf{F}(S) = (\\sum p_i x_i,\\; -L,\\; -\\Delta E)$",
        fc="#EFF6FF", ec="#1E40AF", canvas_w_in=width_in
    )

    draw_ortho_arrow(ax, [(0.46, 0.70), (0.52, 0.70)], color="#1E3A5F", label="Decode", label_pos=(0.49, 0.74))
    draw_ortho_arrow(ax, [(0.46, 0.22), (0.49, 0.22), (0.49, 0.65), (0.52, 0.65)], color="#B45309", ls="--")
    draw_ortho_arrow(ax, [(0.745, 0.56), (0.745, 0.44)], color="#1D7874")

    return save_publication_figure(fig, out_stem)
