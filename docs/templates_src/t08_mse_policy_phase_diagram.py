"""Template 08: Management Science 2D Optimal Policy Phase Diagram (RS Distribution & Resource Pricing).

Signature Management Science / MSOM / EJOR analytical structural theorem figure:
(a) 2D optimal operating policy phase diagram over Urgent Task Arrival Rate (lambda)
    and Inter-Satellite Relay Cost Ratio (gamma), partitioning the parameter space into
    three analytical optimal regimes separated by closed-form threshold curves.
(b) Social welfare / net service utility cross-section across congestion intensity.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.gridspec import GridSpec

from .style_kit import SERIES_COLORS, add_panel_label, apply_publication_style, despine, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_08_mse_policy_phase_diagram",
    "name": "t08_mse_policy_phase_diagram",
    "title": "Management Science 2D Optimal Policy Phase Diagram for RS Data Distribution",
    "caption": (
        "Equilibrium regime characterization for commercial remote-sensing data distribution and TT&C bandwidth "
        "allocation. Panel a partitions the (urgent arrival rate lambda, ISL relay unit cost ratio gamma) "
        "space into three dominant dispatching regimes separated by analytical switching thresholds gamma_1*(lambda) "
        "and gamma_2*(lambda). Panel b illustrates expected net utility sensitivity along slice gamma = 0.45."
    ),
    "topics": ["ttc-rs-distribution", "operations-research", "resource-scheduling", "constellation-networking"],
    "figure_type": "benchmark-pareto",
    "profile": "informs-ejor",
}


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, label_case = apply_publication_style(profile_id, columns="double")
    fig = plt.figure(figsize=(width_in, width_in * 0.40))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.22, 1.0], wspace=0.28)

    # --- Panel (a): 2D Optimal Policy Region Phase Diagram ---
    ax_ph = fig.add_subplot(gs[0])
    lam = np.linspace(0.5, 5.0, 260)
    gam = np.linspace(0.1, 1.0, 260)
    LL, GG = np.meshgrid(lam, gam)

    # Closed-form analytical boundary curves
    g1_curve = 0.22 + 0.14 * np.sqrt(lam - 0.45)
    g2_curve = 0.50 + 0.11 * (lam - 0.5) ** 0.78

    G1 = 0.22 + 0.14 * np.sqrt(LL - 0.45)
    G2 = 0.50 + 0.11 * (LL - 0.5) ** 0.78

    regime = np.zeros_like(LL, dtype=int)
    regime[(GG >= G1) & (GG < G2)] = 1
    regime[GG >= G2] = 2

    cmap = ListedColormap(["#DCEEFB", "#E6F4EA", "#FEF3C7"])
    ax_ph.pcolormesh(lam, gam, regime, cmap=cmap, shading="auto", zorder=1)
    ax_ph.plot(lam, g1_curve, "-", color="#1B365D", lw=1.6, label="Threshold $\\gamma_1^*(\\lambda)$", zorder=3)
    ax_ph.plot(lam, g2_curve, "--", color="#9C4221", lw=1.6, label="Threshold $\\gamma_2^*(\\lambda)$", zorder=3)
    ax_ph.axhline(0.45, color="#475569", linestyle=":", lw=1.0, zorder=3)

    ax_ph.text(1.95, 0.19, "Regime I:\nFull ISL Instant Relay\n($U_1 > U_2$)", fontsize=6.8, fontweight="bold", ha="center", color="#1B365D")
    ax_ph.text(2.8, 0.55, "Regime II:\nPriority-Gated Hybrid\n(Onboard Edge + ISL)", fontsize=6.8, fontweight="bold", ha="center", color="#1D7874")
    ax_ph.text(1.6, 0.84, "Regime III:\nDirect Ground TT&C\nStore-and-Forward", fontsize=6.8, fontweight="bold", ha="center", color="#9C4221")

    ax_ph.set_xlim(0.5, 5.0)
    ax_ph.set_ylim(0.1, 1.0)
    ax_ph.set_xlabel("Urgent RS Task Arrival Intensity $\\lambda$ (req/min)")
    ax_ph.set_ylabel("ISL Relay Marginal Cost Ratio $\\gamma$")
    ax_ph.set_title("Optimal Dispatching Policy Phase Diagram", pad=6, fontweight="bold")
    ax_ph.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=6.4)
    add_panel_label(ax_ph, "a", case=label_case, x=-0.13, y=1.05)

    # --- Panel (b): Net Service Utility Slice along gamma = 0.45 ---
    ax_sl = fig.add_subplot(gs[1])
    u_isl = 42.0 + 16.5 * lam - 1.55 * lam**2 - 0.45 * (12.0 + 4.8 * lam)
    u_hyb = 39.5 + 17.8 * lam - 1.18 * lam**2 - 0.45 * (6.5 + 2.4 * lam)
    u_gs = 44.0 + 12.2 * lam - 1.85 * lam**2

    ax_sl.plot(lam, u_hyb, "-", color=SERIES_COLORS[2], lw=1.7, label="Regime II: Priority Hybrid")
    ax_sl.plot(lam, u_isl, "--", color=SERIES_COLORS[0], lw=1.35, label="Regime I: Full ISL Relay")
    ax_sl.plot(lam, u_gs, "-.", color=SERIES_COLORS[1], lw=1.35, label="Regime III: Direct Ground TT&C")

    # Upper envelope highlight
    env = np.maximum(np.maximum(u_isl, u_hyb), u_gs)
    ax_sl.plot(lam, env, color="#0F172A", lw=2.4, alpha=0.22, label="Optimal Envelope $V^*(\\lambda)$")

    ax_sl.set_xlabel("Urgent RS Task Arrival Intensity $\\lambda$ (req/min)")
    ax_sl.set_ylabel("Expected Net Utility $V(\\lambda)$")
    ax_sl.grid(True, linestyle="--", color="#E2E8F0")
    ax_sl.set_title("Expected Utility Cross-Section ($\\gamma = 0.45$)", pad=6, fontweight="bold")
    ax_sl.legend(loc="lower right", frameon=False, fontsize=5.9)
    despine(ax_sl)
    add_panel_label(ax_sl, "b", case=label_case, x=-0.16, y=1.05)

    return save_publication_figure(fig, out_stem)
