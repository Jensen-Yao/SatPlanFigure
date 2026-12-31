"""Template 01: Grid & Spatial Heatmap-Driven Agile Satellite Mission Planning.

Three-panel Nature/IEEE double-column figure:
(a) Discrete spatial grid demand heatmap overlaid with multi-pass agile satellite
    ground tracks and roll-tilted observation swath footprints.
(b) Cumulative demand heat captured vs. swath count across planning strategies
    (Heatmap-ALNS vs. Greedy-Strip vs. Fixed-Nadir).
(c) Grid priority tier coverage ratio breakdown.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

from .style_kit import SERIES_COLORS, add_panel_label, apply_publication_style, despine, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_01_grid_heatmap_sat_planning",
    "name": "t01_grid_heatmap_sat_planning",
    "title": "Grid & Spatial Heatmap-Driven Agile Satellite Observation Planning",
    "caption": (
        "Multi-panel visualization of spatial heatmap-driven satellite mission planning over a discretized "
        "regional grid (0.25 deg cells). Panel a maps normalized observation demand density alongside three "
        "agile LEO passes and roll-steered imaging strips (S1-S5). Panel b compares cumulative heat reward "
        "capture against strip budget, and panel c reports coverage completeness across priority tiers."
    ),
    "topics": ["grid-heatmap-planning", "sat-mission-planning", "alns-algorithms", "heuristic-algorithms"],
    "figure_type": "spatiotemporal-grid",
    "profile": "nature-science",
}


def render(out_stem: Path, profile_id: str = "nature-science", seed: int = 42) -> Dict[str, Path]:
    rng = np.random.default_rng(seed)
    width_in, label_case = apply_publication_style(profile_id, columns="double")
    fig = plt.figure(figsize=(width_in, width_in * 0.50))
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.38, 1.0], height_ratios=[1.05, 0.95], wspace=0.28, hspace=0.54)

    # --- Panel (a): Spatial Grid Heatmap + Ground Tracks + Slewed Swath Strips ---
    ax_map = fig.add_subplot(gs[:, 0])
    lon_edges = np.linspace(108.0, 122.0, 29)
    lat_edges = np.linspace(18.0, 32.0, 29)
    lon_c = 0.5 * (lon_edges[:-1] + lon_edges[1:])
    lat_c = 0.5 * (lat_edges[:-1] + lat_edges[1:])
    XX, YY = np.meshgrid(lon_c, lat_c)

    # Multi-center Gaussian demand density field
    centers = [(113.6, 23.2, 1.6, 1.2, 1.0), (118.2, 28.4, 1.8, 1.3, 0.88), (115.5, 25.8, 1.2, 1.1, 0.72), (111.2, 20.6, 1.4, 1.0, 0.58)]
    heat = np.zeros_like(XX)
    for cx, cy, sx, sy, amp in centers:
        heat += amp * np.exp(-(((XX - cx) ** 2) / (2 * sx**2) + ((YY - cy) ** 2) / (2 * sy**2)))
    heat += 0.05 * rng.uniform(0, 1, size=heat.shape)
    heat = np.clip(heat / heat.max(), 0.0, 1.0)

    pcm = ax_map.pcolormesh(lon_edges, lat_edges, heat, cmap="YlOrRd", vmin=0.0, vmax=1.0, shading="flat", alpha=0.88)
    # Subtle grid mesh lines
    ax_map.set_xticks(np.arange(108, 123, 2))
    ax_map.set_yticks(np.arange(18, 33, 2))
    ax_map.grid(True, linestyle=":", color="#4A5568", alpha=0.35, linewidth=0.45)

    # Satellite ground tracks (descending LEO passes)
    t_lat = np.linspace(31.8, 18.2, 80)
    pass1_lon = 115.8 - 0.28 * (31.8 - t_lat)
    pass2_lon = 120.4 - 0.28 * (31.8 - t_lat)
    ax_map.plot(pass1_lon, t_lat, "--", color="#1B365D", lw=1.25, label="Orbit Pass P1 / P2")
    ax_map.plot(pass2_lon, t_lat, "-.", color="#1D7874", lw=1.25)

    # Slewed observation strips (oriented rectangles)
    strips = [
        (112.6, 21.8, 1.55, 3.1, -15, "S1 (+18°)", "#1B365D"),
        (114.6, 24.4, 1.55, 2.9, -15, "S2 (-12°)", "#1B365D"),
        (110.3, 19.6, 1.45, 2.4, -15, "S3 (+9°)", "#1B365D"),
        (117.2, 27.1, 1.60, 3.2, -15, "S4 (+22°)", "#1D7874"),
        (115.8, 25.0, 1.50, 2.6, -15, "S5 (-16°)", "#1D7874"),
    ]
    for sx, sy, sw, sh, ang, tag, col in strips:
        rect = mpatches.Rectangle(
            (sx, sy), sw, sh, angle=ang, linewidth=1.25,
            edgecolor=col, facecolor=col, alpha=0.18, zorder=4
        )
        border = mpatches.Rectangle(
            (sx, sy), sw, sh, angle=ang, linewidth=1.25,
            edgecolor=col, facecolor="none", zorder=5
        )
        ax_map.add_patch(rect)
        ax_map.add_patch(border)
        ax_map.text(
            sx + 0.15, sy + sh * 0.46, tag, fontsize=6.2, fontweight="bold",
            color="#0F172A", bbox=dict(boxstyle="round,pad=0.14", fc="white", ec=col, lw=0.5, alpha=0.88),
            zorder=6
        )

    cbar = fig.colorbar(pcm, ax=ax_map, orientation="horizontal", fraction=0.048, pad=0.13, aspect=28)
    cbar.set_label("Normalized Spatial Observation Demand Density", fontsize=6.8)
    cbar.ax.tick_params(labelsize=6.2)

    ax_map.set_xlim(108.0, 122.0)
    ax_map.set_ylim(18.0, 32.0)
    ax_map.set_xlabel("Longitude (°E)")
    ax_map.set_ylabel("Latitude (°N)")
    ax_map.set_title("Discretized Demand Field & Agile Strip Tasking", pad=6, fontweight="bold")
    ax_map.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.9, edgecolor="#CBD5E1")
    add_panel_label(ax_map, "a", case=label_case, x=-0.13, y=1.03)

    # --- Panel (b): Cumulative Heat Reward Capture vs Strip Budget ---
    ax_curve = fig.add_subplot(gs[0, 1])
    k = np.arange(1, 13)
    alns_mean = 100.0 * (1.0 - np.exp(-0.29 * k)) * 0.98
    greedy_mean = 100.0 * (1.0 - np.exp(-0.21 * k)) * 0.91
    nadir_mean = 100.0 * (1.0 - np.exp(-0.14 * k)) * 0.78

    for mean_arr, ci, lbl, col, mk in [
        (alns_mean, 2.1, "Heatmap-ALNS (Ours)", SERIES_COLORS[0], "o"),
        (greedy_mean, 2.8, "Max-Heat Greedy", SERIES_COLORS[1], "s"),
        (nadir_mean, 3.2, "Fixed-Nadir Baseline", SERIES_COLORS[5], "^"),
    ]:
        ax_curve.plot(k, mean_arr, marker=mk, markersize=3.6, color=col, label=lbl)
        ax_curve.fill_between(k, mean_arr - ci, mean_arr + ci, color=col, alpha=0.15, linewidth=0)

    ax_curve.set_xlabel("Allocated Imaging Strips (K)")
    ax_curve.set_ylabel("Captured Demand (%)")
    ax_curve.set_ylim(15, 103)
    ax_curve.set_xticks([2, 4, 6, 8, 10, 12])
    ax_curve.grid(True, axis="y", linestyle="--", color="#E2E8F0")
    ax_curve.set_title("Marginal Heat Capture Efficiency", pad=5, fontweight="bold")
    ax_curve.legend(loc="lower right", frameon=False, fontsize=6.3)
    despine(ax_curve)
    add_panel_label(ax_curve, "b", case=label_case, x=-0.16, y=1.05)

    # --- Panel (c): Priority Tier Coverage Completeness ---
    ax_bar = fig.add_subplot(gs[1, 1])
    tiers = ["Tier-1\n(Hotspot)", "Tier-2\n(High)", "Tier-3\n(Medium)", "Total\nWeighted"]
    x = np.arange(len(tiers))
    w = 0.25
    vals_alns = [96.4, 88.2, 71.5, 91.0]
    vals_greedy = [89.1, 76.4, 58.0, 79.8]
    vals_nadir = [64.2, 53.8, 44.1, 56.5]

    for offset, vals, lbl, col in [
        (-w, vals_alns, "Heatmap-ALNS", SERIES_COLORS[0]),
        (0.0, vals_greedy, "Max-Heat Greedy", SERIES_COLORS[1]),
        (w, vals_nadir, "Fixed-Nadir", SERIES_COLORS[5]),
    ]:
        ax_bar.bar(x + offset, vals, width=w * 0.9, color=col, alpha=0.88, edgecolor=col, linewidth=0.8, label=lbl)

    ax_bar.set_xticks(x)
    ax_bar.set_xticklabels(tiers)
    ax_bar.set_ylabel("Grid Coverage (%)")
    ax_bar.set_ylim(0, 108)
    ax_bar.grid(True, axis="y", linestyle="--", color="#E2E8F0")
    ax_bar.set_title("Coverage by Grid Demand Priority", pad=5, fontweight="bold")
    despine(ax_bar)
    add_panel_label(ax_bar, "c", case=label_case, x=-0.16, y=1.05)

    return save_publication_figure(fig, out_stem)
