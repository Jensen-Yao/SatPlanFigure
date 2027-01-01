"""Template 22: 2D Joint Parameter Sensitivity Contour Surface + Marginal Cross-Section Envelopes.

High-density publication replacement for plain 1D sensitivity line plots:
(a) Joint 2D Response Surface Contour (Destroy Fraction $q$ vs. Reaction Factor $\rho$) with Optimal Ridge
(b) Constellation Scale $\times$ Ground-Station Count Scalability Matrix with Iso-Throughput Contours
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import numpy as np

from .style_kit import add_panel_label, apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_22_parameter_sensitivity_contour_surface",
    "name": "t22_parameter_sensitivity_contour_surface",
    "title": "Joint 2D Hyperparameter & Fleet-Capacity Sensitivity Response Contour Surfaces",
    "caption": (
        "Two-dimensional joint sensitivity response surfaces: "
        "(a) ALNS destroy degree $q$ versus weight reaction factor $\\rho$ optimality-gap contour map "
        "highlighting the robust operating basin; "
        "(b) constellation fleet size $N_{\\text{sat}}$ versus ground TT&C station count $N_{\\text{GS}}$ "
        "mission completion ratio with onboard SSR bottleneck regime boundary."
    ),
    "topics": ["alns-algorithms", "operations-research", "constellation-networking", "sat-mission-planning"],
    "figure_type": "benchmark-pareto",
    "profile": "informs-ejor",
}


def render(out_stem: Path, profile_id: str = "informs-ejor") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(width_in, width_in * 0.39))
    plt.subplots_adjust(wspace=0.44)

    # Panel a: Destroy ratio q vs Reaction factor rho
    q = np.linspace(0.08, 0.45, 80)
    rho = np.linspace(0.05, 0.50, 80)
    Q, R = np.meshgrid(q, rho)
    gap = 0.48 + 26.0 * (Q - 0.22) ** 2 + 14.0 * (R - 0.20) ** 2 + 6.5 * (Q - 0.22) * (R - 0.20)

    cf1 = ax1.contourf(Q * 100, R, gap, levels=12, cmap="YlGnBu_r")
    cs1 = ax1.contour(Q * 100, R, gap, levels=[0.6, 0.9, 1.4, 2.2], colors="#0F172A", linewidths=0.75)
    ax1.clabel(cs1, inline=True, fontsize=6.2, fmt="%.1f%%")
    ax1.scatter([22.0], [0.20], color="#C53030", marker="*", s=55, zorder=5, label="Selected ($q=22\\%, \\rho=0.20$)")
    cb1 = fig.colorbar(cf1, ax=ax1, fraction=0.046, pad=0.03)
    cb1.set_label("Mean Gap (%)", fontsize=6.5)
    ax1.set_xlabel("Destroy Removal Degree $q$ (%)")
    ax1.set_ylabel("Weight Reaction Factor $\\rho$")
    ax1.set_title("Hyperparameter Robustness Basin", fontsize=7.3, fontweight="bold")
    ax1.legend(loc="upper right", frameon=True, fontsize=6.1)
    add_panel_label(ax1, "a", profile_id)

    # Panel b: Fleet size vs Ground station count
    nsat = np.linspace(6, 36, 80)
    ngs = np.linspace(2, 12, 80)
    NS, NG = np.meshgrid(nsat, ngs)
    comp = 100.0 * (1.0 - np.exp(-0.085 * NS)) * (1.0 - 0.65 * np.exp(-0.34 * NG / (0.04 * NS + 0.5)))

    cf2 = ax2.contourf(NS, NG, comp, levels=12, cmap="RdYlBu_r")
    cs2 = ax2.contour(NS, NG, comp, levels=[60, 75, 85, 92], colors="#0F172A", linewidths=0.75)
    ax2.clabel(cs2, inline=True, fontsize=6.2, fmt="%d%%")
    # Bottleneck regime curve
    ridge_gs = 1.6 + 0.24 * nsat
    valid_m = ridge_gs <= 11.8
    ax2.plot(nsat[valid_m], ridge_gs[valid_m], color="#FFFFFF", linestyle="--", lw=1.4, label="SSR-Downlink Parity Ridge")
    cb2 = fig.colorbar(cf2, ax=ax2, fraction=0.046, pad=0.03)
    cb2.set_label("Heat Fulfillment (%)", fontsize=6.5)
    ax2.set_xlabel("Constellation Size $N_{\\text{sat}}$")
    ax2.set_ylabel("Ground TT&C/Ka Stations $N_{\\text{GS}}$")
    ax2.set_title("Space-Ground Capacity Scaling Surface", fontsize=7.3, fontweight="bold")
    ax2.legend(loc="lower right", frameon=True, fontsize=6.1)
    add_panel_label(ax2, "b", profile_id)

    return save_publication_figure(fig, out_stem)
