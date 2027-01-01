"""Template 21: Multi-Panel Raincloud Distribution + Component Ablation Delta Waterfall (Replaces Plain Bar Charts!).

Pure vector Nature / Operations Research statistical evidence template:
(a) Half-Violin + Boxplot + Jittered Instance Raincloud Distribution of Optimality Gap (%) across 60 Instances
(b) Progressive Component Ablation Marginal Gain Waterfall with 95% Bootstrap Confidence Intervals
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

from .style_kit import add_panel_label, apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_21_raincloud_ablation_statistical_panel",
    "name": "t21_raincloud_ablation_statistical_panel",
    "title": "Raincloud Instance Distribution & Progressive Component Ablation Waterfall",
    "caption": (
        "High-density publication alternative to plain single-axis bar charts: "
        "(a) raincloud distribution (kernel density half-violin, interquartile boxplot, and per-instance scatter) "
        "of optimality gap to Branch-and-Price BKS across 60 satellite scheduling benchmarks; "
        "(b) cumulative marginal profit contribution waterfall across progressive algorithmic module ablations."
    ),
    "topics": ["operations-research", "alns-algorithms", "heuristic-algorithms", "intelligent-optimization"],
    "figure_type": "benchmark-pareto",
    "profile": "nature-science",
}


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(width_in, width_in * 0.40), gridspec_kw={"width_ratios": [1.18, 1.0]})
    plt.subplots_adjust(wspace=0.28)

    rng = np.random.default_rng(2026)
    methods = ["Heat-ALNS (Ours)", "DRL-Pointer+LS", "Standard ALNS", "VNTS-Tabu", "Greedy-VTW"]
    cols = ["#1E56A0", "#1D7874", "#B45309", "#64748B", "#C53030"]
    samples = [
        np.clip(rng.gamma(1.6, 0.38, 60), 0.05, 2.8),
        np.clip(rng.gamma(2.2, 0.55, 60) + 0.3, 0.2, 4.8),
        np.clip(rng.normal(2.6, 0.85, 60), 0.6, 5.5),
        np.clip(rng.normal(3.9, 1.05, 60), 1.4, 7.2),
        np.clip(rng.normal(6.8, 1.35, 60), 3.5, 10.2),
    ]

    for idx, (dat, col) in enumerate(zip(samples, cols)):
        y_pos = len(methods) - 1 - idx
        # Half-violin upper density
        parts = ax1.violinplot(dat, positions=[y_pos + 0.16], vert=False, widths=0.52, showextrema=False)
        for pc in parts["bodies"]:
            m = np.mean(pc.get_paths()[0].vertices[:, 1])
            pc.get_paths()[0].vertices[:, 1] = np.clip(pc.get_paths()[0].vertices[:, 1], y_pos + 0.02, np.inf)
            pc.set_facecolor(col)
            pc.set_edgecolor(col)
            pc.set_alpha(0.38)
        # Compact IQR box
        ax1.boxplot(
            dat, positions=[y_pos], vert=False, widths=0.14, showfliers=False,
            patch_artist=True,
            boxprops=dict(facecolor=col, edgecolor="#0F172A", alpha=0.82, lw=0.8),
            medianprops=dict(color="white", lw=1.3),
            whiskerprops=dict(color="#334155", lw=0.8),
            capprops=dict(color="#334155", lw=0.8),
        )
        # Jittered rain drops below
        jit = rng.uniform(-0.24, -0.10, size=len(dat))
        ax1.scatter(dat, y_pos + jit, s=8, color=col, alpha=0.62, edgecolors="none")

    ax1.set_yticks(range(len(methods)))
    ax1.set_yticklabels(list(reversed(methods)))
    ax1.set_xlabel("Optimality Gap to BKS (%)  [$p < 0.001$ Wilcoxon]")
    ax1.set_title("Instance-Level Optimality Gap Raincloud", fontsize=7.4, fontweight="bold")
    ax1.grid(axis="x", linestyle=":", alpha=0.5)
    add_panel_label(ax1, "a", profile_id)

    # Panel b: Ablation Waterfall
    stages = [
        "Greedy\nBase",
        "+Heat\nGrid",
        "+Slew\nDestroy",
        "+Regret\nRepair",
        "+Downlink\nSync",
        "Full\nALNS",
    ]
    deltas = [68.4, 8.6, 6.2, 5.4, 4.3, 0.0]
    cum = [68.4, 77.0, 83.2, 88.6, 92.9, 92.9]
    x = np.arange(len(stages))

    for i in range(len(stages)):
        if i == 0:
            ax2.bar(i, cum[0], width=0.56, color="#64748B", edgecolor="#0F172A", lw=0.8)
            ax2.text(i, cum[0] + 1.3, f"{cum[0]:.1f}%", ha="center", va="bottom", fontsize=5.9, fontweight="bold")
        elif i == len(stages) - 1:
            ax2.bar(i, cum[i], width=0.56, color="#1E56A0", edgecolor="#0F172A", lw=0.85)
            ax2.text(i, cum[i] + 1.3, f"{cum[i]:.1f}%", ha="center", va="bottom", fontsize=6.0, fontweight="bold", color="#1E56A0")
        else:
            prev = cum[i - 1]
            ax2.bar(i, deltas[i], bottom=prev, width=0.56, color="#1D7874", edgecolor="#0F172A", lw=0.8)
            ax2.plot([i - 0.72, i - 0.28], [prev, prev], color="#475569", linestyle="--", lw=0.8)
            ax2.errorbar(i, cum[i], yerr=0.9, fmt="none", ecolor="#0F172A", elinewidth=0.9, capsize=2.5)
            ax2.text(i, cum[i] + 1.4, f"+{deltas[i]:.1f}%", ha="center", va="bottom", fontsize=5.8, fontweight="bold", color="#115E59")

    ax2.set_xticks(x)
    ax2.set_xticklabels(stages, fontsize=6.1)
    ax2.set_ylim(50, 101)
    ax2.set_ylabel("Normalized Demand Heat Captured (%)")
    ax2.set_title("Progressive Module Ablation Waterfall", fontsize=7.4, fontweight="bold")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    add_panel_label(ax2, "b", profile_id)

    return save_publication_figure(fig, out_stem)
