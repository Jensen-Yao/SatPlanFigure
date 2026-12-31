"""Template 07: Multi-Objective Intelligent Optimization Pareto Front & Trade-off Coordinates.

IEEE TEVC / Swarm and Evolutionary Computation multi-objective constellation
scheduling figure:
(a) Bi-objective Pareto front projection (Observation Profit vs. Mean Data Delivery Latency)
    with bubble size/hue encoding Energy Discrepancy (3rd objective).
(b) Hypervolume (HV) convergence curves with interquartile confidence bands across
    NSGA-III, MOEA/D, DRL-AM, and Hybrid Knowledge-Guided Memetic/ALNS.
(c) Parallel-coordinate trade-off profiles of knee-point vs extreme-point schedules.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

from .style_kit import SERIES_COLORS, add_panel_label, apply_publication_style, despine, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_07_multiobj_pareto_scheduling",
    "name": "t07_multiobj_pareto_scheduling",
    "title": "Multi-Objective Pareto Front, Hypervolume Convergence & Knee-Point Trade-offs",
    "caption": (
        "Tri-objective evolutionary and hybrid optimization analysis for constellation imaging-downlink "
        "scheduling. Panel a displays non-dominated Pareto fronts trading off observation profit against "
        "mean downlink latency (marker color encodes inter-satellite energy imbalance). Panel b tracks "
        "hypervolume (HV) convergence over 30 runs, and panel c compares normalized parallel-coordinate "
        "profiles of representative knee and boundary schedules."
    ),
    "topics": ["intelligent-optimization", "constellation-networking", "imaging-downlink", "alns-algorithms"],
    "figure_type": "benchmark-pareto",
    "profile": "nature-science",
}


def render(out_stem: Path, profile_id: str = "nature-science", seed: int = 101) -> Dict[str, Path]:
    rng = np.random.default_rng(seed)
    width_in, label_case = apply_publication_style(profile_id, columns="double")
    fig = plt.figure(figsize=(width_in, width_in * 0.36))
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1.12, 0.98, 1.0], wspace=0.33)

    # --- Panel (a): Non-Dominated Pareto Front Projection ---
    ax_pf = fig.add_subplot(gs[0])
    lat_ours = np.linspace(22, 88, 22)
    prof_ours = 980 - 490 * np.exp(-(lat_ours - 18) / 24.0) + rng.normal(0, 4.5, 22)
    energy_imb = np.linspace(14.5, 4.2, 22)

    lat_nsga = np.linspace(26, 92, 18)
    prof_nsga = 935 - 480 * np.exp(-(lat_nsga - 20) / 25.0) + rng.normal(0, 6.0, 18)

    lat_moead = np.linspace(28, 90, 16)
    prof_moead = 915 - 470 * np.exp(-(lat_moead - 20) / 26.0) + rng.normal(0, 7.0, 16)

    ax_pf.scatter(lat_nsga, prof_nsga, marker="s", s=18, facecolor="none", edgecolor=SERIES_COLORS[1], lw=0.9, label="NSGA-III")
    ax_pf.scatter(lat_moead, prof_moead, marker="^", s=20, facecolor="none", edgecolor=SERIES_COLORS[5], lw=0.9, label="MOEA/D-PBI")
    sc = ax_pf.scatter(lat_ours, prof_ours, c=energy_imb, cmap="viridis_r", s=30, edgecolor="#0F172A", lw=0.5, label="KG-MOALNS (Ours)", zorder=4)

    # Highlight Knee point
    knee_idx = 9
    ax_pf.annotate(
        "Knee Solution",
        xy=(lat_ours[knee_idx], prof_ours[knee_idx]),
        xytext=(lat_ours[knee_idx] + 14, prof_ours[knee_idx] - 95),
        fontsize=6.0,
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.8),
    )

    cbar = fig.colorbar(sc, ax=ax_pf, orientation="horizontal", fraction=0.055, pad=0.22)
    cbar.set_label("3rd Obj: SoC Imbalance (%)", fontsize=6.1)
    cbar.ax.tick_params(labelsize=5.8)

    ax_pf.set_xlabel("Mean Delivery Latency (min)")
    ax_pf.set_ylabel("Total Observation Profit")
    ax_pf.grid(True, linestyle="--", color="#E2E8F0")
    ax_pf.set_title("Pareto Front Approximation", pad=5, fontweight="bold")
    ax_pf.legend(loc="lower right", frameon=False, fontsize=5.8)
    despine(ax_pf)
    add_panel_label(ax_pf, "a", case=label_case, x=-0.18, y=1.06)

    # --- Panel (b): Hypervolume (HV) Convergence Curves ---
    ax_hv = fig.add_subplot(gs[1])
    gen = np.linspace(0, 300, 61)
    for asym, tau, ci, lbl, col, ls in [
        (0.845, 46.0, 0.016, "KG-MOALNS (Ours)", SERIES_COLORS[0], "-"),
        (0.790, 68.0, 0.022, "DRL-Warmstart EA", SERIES_COLORS[2], "--"),
        (0.742, 85.0, 0.025, "NSGA-III", SERIES_COLORS[1], "-."),
        (0.715, 92.0, 0.028, "MOEA/D-PBI", SERIES_COLORS[5], ":"),
    ]:
        curve = 0.34 + (asym - 0.34) * (1.0 - np.exp(-gen / tau))
        ax_hv.plot(gen, curve, linestyle=ls, color=col, label=lbl)
        ax_hv.fill_between(gen, curve - ci, curve + ci, color=col, alpha=0.14, lw=0)

    ax_hv.set_xlabel("Function Evaluations ($\\times 10^2$)")
    ax_hv.set_ylabel("Normalized Hypervolume (HV)")
    ax_hv.set_ylim(0.30, 0.90)
    ax_hv.grid(True, linestyle="--", color="#E2E8F0")
    ax_hv.set_title("Hypervolume Convergence", pad=5, fontweight="bold")
    ax_hv.legend(loc="lower right", frameon=False, fontsize=5.7)
    despine(ax_hv)
    add_panel_label(ax_hv, "b", case=label_case, x=-0.19, y=1.06)

    # --- Panel (c): Normalized Parallel Coordinates of Representative Policies ---
    ax_pc = fig.add_subplot(gs[2])
    axes_names = ["Profit\n(Max)", "1 - Latency\n(Max)", "SoC Balance\n(Max)", "Hotspot\nHit"]
    px = np.arange(len(axes_names))
    profiles = [
        ([0.89, 0.85, 0.88, 0.92], "Balanced Knee", SERIES_COLORS[0], "-", "o"),
        ([0.98, 0.54, 0.62, 0.95], "Profit-Extreme", SERIES_COLORS[3], "--", "s"),
        ([0.64, 0.97, 0.81, 0.72], "Latency-Extreme", SERIES_COLORS[2], "-.", "^"),
    ]
    for vals, lbl, col, ls, mk in profiles:
        ax_pc.plot(px, vals, linestyle=ls, marker=mk, markersize=3.6, color=col, label=lbl)

    ax_pc.set_xticks(px)
    ax_pc.set_xticklabels(axes_names, fontsize=6.0)
    ax_pc.set_ylim(0.40, 1.05)
    ax_pc.set_ylabel("Normalized Criterion Score")
    ax_pc.grid(True, linestyle="--", color="#E2E8F0")
    ax_pc.set_title("Decision-Maker Trade-offs", pad=5, fontweight="bold")
    ax_pc.legend(loc="lower left", frameon=False, fontsize=5.8)
    despine(ax_pc)
    add_panel_label(ax_pc, "c", case=label_case, x=-0.19, y=1.06)

    return save_publication_figure(fig, out_stem)
