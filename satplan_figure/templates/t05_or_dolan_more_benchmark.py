"""Template 05: Operations Research Benchmark Suite (Dolan-Moré Profile, Gap Distribution & Scaling).

Canonical INFORMS Journal on Computing / Operations Research / EJOR computational
evaluation figure:
(a) Dolan-Moré performance profile rho_s(tau) across 120 benchmark instances.
(b) Optimality gap to Branch-and-Price BKS (%) box + jittered instance strip across solvers.
(c) Computational runtime scaling (log-scale) vs task instance size N (50 to 1,000 targets).
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

from .style_kit import SERIES_COLORS, add_panel_label, apply_publication_style, despine, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_05_or_dolan_more_benchmark",
    "name": "t05_or_dolan_more_benchmark",
    "title": "Operations Research Benchmark: Dolan-Moré Performance Profile, BKS Gap & Runtime Scaling",
    "caption": (
        "Comprehensive computational benchmark over 120 satellite & resource scheduling instances (N = 50..1000). "
        "Panel a presents Dolan-Moré performance profiles rho_s(tau) over relative performance ratios. Panel b "
        "shows optimality gap (%) distributions relative to Branch-and-Price best-known solutions (BKS), and "
        "panel c reports wall-clock solve time scaling on a logarithmic axis."
    ),
    "topics": ["operations-research", "alns-algorithms", "heuristic-algorithms", "resource-scheduling"],
    "figure_type": "benchmark-pareto",
    "profile": "informs-ejor",
}


def render(out_stem: Path, profile_id: str = "nature-science", seed: int = 19) -> Dict[str, Path]:
    rng = np.random.default_rng(seed)
    width_in, label_case = apply_publication_style(profile_id, columns="double")
    fig = plt.figure(figsize=(width_in, width_in * 0.35))
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1.05, 1.05, 1.0], wspace=0.32)

    # --- Panel (a): Dolan-Moré Performance Profile ---
    ax_dm = fig.add_subplot(gs[0])
    tau = np.linspace(1.0, 3.0, 80)
    p_bnp_alns = 0.64 + 0.35 * (1.0 - np.exp(-(tau - 1.0) / 0.22))
    p_alns = 0.28 + 0.69 * (1.0 - np.exp(-(tau - 1.0) / 0.38))
    p_vns = 0.11 + 0.77 * (1.0 - np.exp(-(tau - 1.0) / 0.68))
    p_gurobi = np.clip(0.32 + 0.36 * (1.0 - np.exp(-(tau - 1.0) / 0.55)), 0, 0.72)

    for arr, lbl, col, ls in [
        (p_bnp_alns, "CG-ALNS Matheuristic", SERIES_COLORS[0], "-"),
        (p_alns, "Standard ALNS", SERIES_COLORS[2], "--"),
        (p_vns, "Tabu-VNS", SERIES_COLORS[1], "-."),
        (p_gurobi, "Gurobi 11 (3600s)", SERIES_COLORS[3], ":"),
    ]:
        ax_dm.step(tau, np.clip(arr, 0, 1.0), where="post", linestyle=ls, color=col, label=lbl)

    ax_dm.set_xlabel("Performance Ratio ($\\tau$)")
    ax_dm.set_ylabel("Fraction of Instances $\\rho_s(\\tau)$")
    ax_dm.set_xlim(1.0, 3.0)
    ax_dm.set_ylim(0.0, 1.05)
    ax_dm.grid(True, linestyle="--", color="#E2E8F0")
    ax_dm.set_title("Dolan–Moré Profile", pad=5, fontweight="bold")
    ax_dm.legend(loc="lower right", frameon=False, fontsize=5.8)
    despine(ax_dm)
    add_panel_label(ax_dm, "a", case=label_case, x=-0.18, y=1.06)

    # --- Panel (b): Optimality Gap to BKS (%) Box + Jittered Strip ---
    ax_gap = fig.add_subplot(gs[1])
    g1 = np.clip(rng.gamma(1.4, 0.28, 45), 0.0, 1.9)
    g2 = np.clip(rng.gamma(2.1, 0.55, 45), 0.15, 4.2)
    g3 = np.clip(rng.gamma(2.8, 0.85, 45), 0.5, 6.8)
    g4 = np.clip(rng.gamma(2.5, 1.25, 45), 0.0, 8.9)
    datasets = [g1, g2, g3, g4]
    names = ["CG-ALNS", "ALNS", "Tabu-VNS", "Gurobi\n(1h Cap)"]

    bp = ax_gap.boxplot(
        datasets, positions=np.arange(1, 5), widths=0.44, patch_artist=True,
        showfliers=False, medianprops=dict(color="#0F172A", linewidth=1.3)
    )
    for idx, (patch, col, vals) in enumerate(zip(bp["boxes"], [SERIES_COLORS[0], SERIES_COLORS[2], SERIES_COLORS[1], SERIES_COLORS[3]], datasets), 1):
        patch.set_facecolor(col)
        patch.set_alpha(0.30)
        patch.set_edgecolor(col)
        patch.set_linewidth(1.0)
        jitter = rng.uniform(-0.13, 0.13, size=vals.size)
        ax_gap.scatter(np.full_like(vals, idx) + jitter, vals, s=8, color=col, alpha=0.65, edgecolors="none", zorder=3)

    ax_gap.set_xticks(np.arange(1, 5))
    ax_gap.set_xticklabels(names)
    ax_gap.set_ylabel("Optimality Gap to BKS (%)")
    ax_gap.set_ylim(-0.3, 9.6)
    ax_gap.grid(True, axis="y", linestyle="--", color="#E2E8F0")
    ax_gap.set_title("Optimality Gap Distribution", pad=5, fontweight="bold")
    despine(ax_gap)
    add_panel_label(ax_gap, "b", case=label_case, x=-0.18, y=1.06)

    # --- Panel (c): Wall-Clock Runtime Scaling (Log Scale) ---
    ax_rt = fig.add_subplot(gs[2])
    sizes = np.array([50, 100, 200, 400, 700, 1000])
    t_gurobi = np.array([4.2, 38.0, 490.0, 3600.0, 3600.0, 3600.0])
    t_bnp = np.array([1.8, 7.5, 29.0, 118.0, 410.0, 920.0])
    t_cgalns = np.array([0.9, 2.4, 6.8, 19.5, 48.0, 86.0])
    t_alns = np.array([0.5, 1.3, 3.4, 9.1, 22.0, 39.0])

    for arr, lbl, col, mk in [
        (t_gurobi, "Gurobi MILP", SERIES_COLORS[3], "^"),
        (t_bnp, "Exact Branch & Price", SERIES_COLORS[4], "d"),
        (t_cgalns, "CG-ALNS (Ours)", SERIES_COLORS[0], "o"),
        (t_alns, "Fast ALNS", SERIES_COLORS[2], "s"),
    ]:
        ax_rt.plot(sizes, arr, marker=mk, markersize=3.5, color=col, label=lbl)

    ax_rt.set_yscale("log")
    ax_rt.axhline(3600, color="#94A3B8", linestyle=":", lw=0.8)
    ax_rt.set_xlabel("Target Count ($|V|$)")
    ax_rt.set_ylabel("CPU Time (s, log)")
    ax_rt.grid(True, which="major", linestyle="--", color="#E2E8F0")
    ax_rt.set_title("Computational Scalability", pad=5, fontweight="bold")
    ax_rt.legend(loc="lower right", frameon=False, fontsize=5.7)
    despine(ax_rt)
    add_panel_label(ax_rt, "c", case=label_case, x=-0.20, y=1.06)

    return save_publication_figure(fig, out_stem)
