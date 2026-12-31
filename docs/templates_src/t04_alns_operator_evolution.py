"""Template 04: ALNS Destroy-Repair Adaptive Operator Weight Evolution & Attribution.

Dedicated Operations Research / EJOR / COR diagnostic figure for Adaptive Large
Neighborhood Search (ALNS):
(a) Adaptive roulette-wheel selection weight trajectories across iterations for
    4 Destroy operators and 3 Repair operators.
(b) Step-wise incumbent objective improvement & simulated-annealing acceptance trace.
(c) Destroy x Repair operator-pair net improvement attribution heatmap (% of total gain).
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

from .style_kit import SERIES_COLORS, add_panel_label, apply_publication_style, despine, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_04_alns_operator_evolution",
    "name": "t04_alns_operator_evolution",
    "title": "ALNS Destroy/Repair Operator Adaptive Weight Dynamics & Gain Attribution",
    "caption": (
        "Diagnostic analysis of Adaptive Large Neighborhood Search (ALNS) for time-windowed satellite task "
        "scheduling. Panel a tracks adaptive operator weights updated per segment via roulette-wheel credit "
        "assignment. Panel b shows incumbent profit escape jumps over local optima, and panel c quantifies "
        "pairwise Destroy-Repair net objective gain attribution (%)."
    ),
    "topics": ["alns-algorithms", "heuristic-algorithms", "operations-research", "sat-mission-planning"],
    "figure_type": "benchmark-pareto",
    "profile": "informs-ejor",
}


def render(out_stem: Path, profile_id: str = "nature-science", seed: int = 7) -> Dict[str, Path]:
    rng = np.random.default_rng(seed)
    width_in, label_case = apply_publication_style(profile_id, columns="double")
    fig = plt.figure(figsize=(width_in, width_in * 0.50))
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.20, 1.0], height_ratios=[1.0, 1.0], wspace=0.46, hspace=0.55)

    iters = np.linspace(0, 2000, 81)

    # --- Panel (a): Destroy Operator Adaptive Weight Trajectories ---
    ax_w = fig.add_subplot(gs[0, 0])
    w_heatmap = 0.25 + 0.21 * (1.0 - np.exp(-iters / 520.0)) + 0.012 * np.sin(iters / 95.0)
    w_conflict = 0.25 + 0.07 * np.sin(iters / 260.0)
    w_shaw = 0.25 - 0.06 * (1.0 - np.exp(-iters / 700.0))
    w_random = 1.0 - (w_heatmap + w_conflict + w_shaw)

    for arr, lbl, col, ls in [
        (w_heatmap, "D1: Heat-Cluster Removal", SERIES_COLORS[0], "-"),
        (w_conflict, "D2: Slew-Conflict Removal", SERIES_COLORS[2], "--"),
        (w_shaw, "D3: Spatiotemporal Shaw", SERIES_COLORS[1], "-."),
        (w_random, "D4: Random Diversification", SERIES_COLORS[5], ":"),
    ]:
        ax_w.plot(iters, arr, linestyle=ls, color=col, label=lbl)

    ax_w.set_ylabel("Normalized Weight")
    ax_w.set_xlabel("ALNS Iteration")
    ax_w.set_ylim(0.04, 0.64)
    ax_w.grid(True, linestyle="--", color="#E2E8F0")
    ax_w.set_title("Destroy Operator Adaptive Weight Evolution", pad=5, fontweight="bold")
    ax_w.legend(loc="upper left", ncol=2, frameon=False, fontsize=5.8, columnspacing=0.8)
    despine(ax_w)
    add_panel_label(ax_w, "a", case=label_case, x=-0.14, y=1.05)

    # --- Panel (b): Incumbent vs Current Objective Escape Trajectory ---
    ax_conv = fig.add_subplot(gs[1, 0])
    base = 720 + 245 * (1.0 - np.exp(-iters / 380.0))
    # Add discrete ALNS jump plateaus
    incumbent = np.maximum.accumulate(base + rng.normal(0, 3.8, size=iters.size))
    current = incumbent - np.abs(rng.normal(0, 14.0, size=iters.size)) * np.exp(-iters / 1400.0)

    ax_conv.plot(iters, current, color="#94A3B8", lw=0.85, alpha=0.85, label="Accepted Candidate")
    ax_conv.step(iters, incumbent, where="post", color=SERIES_COLORS[3], lw=1.5, label="Best Incumbent (BKS)")
    ax_conv.set_xlabel("ALNS Iteration")
    ax_conv.set_ylabel("Total Observation Profit")
    ax_conv.grid(True, linestyle="--", color="#E2E8F0")
    ax_conv.set_title("Simulated-Annealing Acceptance & Best Jumps", pad=5, fontweight="bold")
    ax_conv.legend(loc="lower right", frameon=False, fontsize=6.2)
    despine(ax_conv)
    add_panel_label(ax_conv, "b", case=label_case, x=-0.14, y=1.05)

    # --- Panel (c): Destroy x Repair Pairwise Gain Attribution Heatmap ---
    ax_hm = fig.add_subplot(gs[:, 1])
    mat = np.array([
        [24.6, 14.2, 5.1],
        [13.8, 11.4, 3.9],
        [8.5,  7.9,  2.8],
        [3.4,  2.7,  1.7],
    ])
    im = ax_hm.imshow(mat, cmap="YlGnBu", aspect="auto", vmin=0, vmax=26)
    ax_hm.set_xticks([0, 1, 2])
    ax_hm.set_xticklabels(["R1: Regret-3\nInsertion", "R2: Heat-Density\nGreedy", "R3: Slack-First\nRepair"])
    ax_hm.set_yticks([0, 1, 2, 3])
    ax_hm.set_yticklabels(["D1: Heat-Cluster", "D2: Slew-Conflict", "D3: Shaw Removal", "D4: Random"])

    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat[i, j]
            txt_col = "white" if val > 15.0 else "#0F172A"
            ax_hm.text(j, i, f"{val:.1f}%", ha="center", va="center", color=txt_col, fontsize=6.8, fontweight="bold")

    cbar = fig.colorbar(im, ax=ax_hm, orientation="horizontal", fraction=0.052, pad=0.15)
    cbar.set_label("Share of Total Net Objective Improvement (%)", fontsize=6.6)
    cbar.ax.tick_params(labelsize=6.1)
    ax_hm.set_title("Destroy × Repair Synergy Matrix", pad=6, fontweight="bold")
    add_panel_label(ax_hm, "c", case=label_case, x=-0.22, y=1.03)

    return save_publication_figure(fig, out_stem)
