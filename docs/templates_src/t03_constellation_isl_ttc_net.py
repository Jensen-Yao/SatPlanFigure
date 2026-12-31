"""Template 03: LEO Mega-Constellation ISL Networking & Remote-Sensing Distribution.

Three-panel constellation networking & TT&C data distribution figure:
(a) Multi-orbital-plane Walker-Delta ISL grid topology showing intra-plane / inter-plane
    laser links, remote-sensing source satellite, TT&C ground stations, and minimum-latency
    multi-hop data delivery routes.
(b) End-to-end delivery latency CDF across routing/scheduling schemes.
(c) Ground station antenna load balancing & throughput utilization.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

from .style_kit import SERIES_COLORS, add_panel_label, apply_publication_style, despine, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_03_constellation_isl_ttc_net",
    "name": "t03_constellation_isl_ttc_net",
    "title": "LEO Constellation ISL Routing Topology & Remote-Sensing Data Distribution",
    "caption": (
        "Space-ground integrated networking and remote-sensing data distribution analysis. Panel a illustrates "
        "a 4x5 Walker-Delta LEO constellation sub-graph with intra-/inter-plane laser ISLs and congestion-aware "
        "multi-hop delivery paths toward ground TT&C stations. Panel b plots end-to-end delivery latency CDFs, "
        "and panel c compares ground station antenna throughput utilization."
    ),
    "topics": ["constellation-networking", "ttc-rs-distribution", "imaging-downlink", "operations-research"],
    "figure_type": "network-architecture",
    "profile": "ieee-taes",
}


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, label_case = apply_publication_style(profile_id, columns="double")
    fig = plt.figure(figsize=(width_in, width_in * 0.49))
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.32, 1.0], height_ratios=[1.0, 1.0], wspace=0.28, hspace=0.56)

    # --- Panel (a): Walker ISL Grid Topology & Multi-Hop Delivery Paths ---
    ax_net = fig.add_subplot(gs[:, 0])
    planes, sats_per_plane = 4, 5
    coords = {}
    for p in range(planes):
        for s in range(sats_per_plane):
            # Slanted orbital plane geometry
            x = p * 2.2 + s * 0.35
            y = s * 1.45
            coords[(p, s)] = (x, y)

    # Draw intra-plane and inter-plane ISLs
    for p in range(planes):
        for s in range(sats_per_plane):
            x0, y0 = coords[(p, s)]
            if s + 1 < sats_per_plane:
                x1, y1 = coords[(p, s + 1)]
                ax_net.plot([x0, x1], [y0, y1], "-", color="#CBD5E1", lw=1.0, zorder=1)
            if p + 1 < planes:
                x2, y2 = coords[(p + 1, s)]
                ax_net.plot([x0, x2], [y0, y2], "--", color="#CBD5E1", lw=0.9, zorder=1)

    # Highlight primary & backup ISL routing paths
    primary_route = [(0, 4), (1, 4), (1, 3), (2, 3), (2, 2), (3, 2), (3, 1)]
    backup_route = [(0, 4), (0, 3), (0, 2), (1, 2), (2, 1), (3, 1)]

    for route, col, ls, lbl in [
        (primary_route, SERIES_COLORS[0], "-", "Joint ISL+GS Optimal Flow"),
        (backup_route, SERIES_COLORS[1], "-.", "Disjoint Backup ISL Flow"),
    ]:
        rx = [coords[n][0] for n in route]
        ry = [coords[n][1] for n in route]
        ax_net.plot(rx, ry, linestyle=ls, color=col, lw=2.2, label=lbl, zorder=3)

    # Satellite nodes
    for (p, s), (x, y) in coords.items():
        is_src = (p, s) == (0, 4)
        is_sink_sat = (p, s) == (3, 1)
        fc = "#C53030" if is_src else ("#2A9D8F" if is_sink_sat else "#F8FAFC")
        ec = "#C53030" if is_src else ("#1D7874" if is_sink_sat else "#334155")
        sz = 88 if (is_src or is_sink_sat) else 48
        ax_net.scatter([x], [y], s=sz, facecolor=fc, edgecolor=ec, linewidth=1.1, zorder=4)
        ax_net.text(x, y - 0.36, f"P{p+1}S{s+1}", fontsize=5.8, ha="center", va="top", color="#334155")

    # Ground station node & feeder link
    gs_x, gs_y = 8.3, 0.25
    sink_x, sink_y = coords[(3, 1)]
    ax_net.plot([sink_x, gs_x], [sink_y, gs_y], ":", color="#2A9D8F", lw=2.0, label="Ka Feeder Downlink", zorder=3)
    ax_net.scatter([gs_x], [gs_y], marker="^", s=115, facecolor="#2A9D8F", edgecolor="#0F172A", lw=1.0, zorder=5)
    ax_net.text(gs_x - 0.1, gs_y - 0.42, "TT&C / GS-East", fontsize=6.4, fontweight="bold", ha="center", color="#0F172A")
    ax_net.text(coords[(0, 4)][0] + 0.15, coords[(0, 4)][1] + 0.32, "RS Imaging Source", fontsize=6.4, fontweight="bold", color="#C53030")

    ax_net.set_xlim(-0.8, 9.75)
    ax_net.set_ylim(-1.85, 6.75)
    ax_net.set_xlabel("Relative Orbital Plane Phase Index")
    ax_net.set_ylabel("Along-Track Phase Slot")
    ax_net.set_xticks([])
    ax_net.set_yticks([])
    ax_net.set_title("Walker-Delta ISL Mesh & Space-Ground Delivery Flow", pad=6, fontweight="bold")
    ax_net.legend(loc="lower left", ncol=2, frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=6.2)
    add_panel_label(ax_net, "a", case=label_case, x=-0.08, y=1.03)

    # --- Panel (b): End-to-End Delivery Latency CDF ---
    ax_cdf = fig.add_subplot(gs[0, 1])
    lat = np.linspace(15, 145, 120)
    cdf_ours = 1.0 / (1.0 + np.exp(-(lat - 48.0) / 8.5))
    cdf_ospf = 1.0 / (1.0 + np.exp(-(lat - 72.0) / 12.0))
    cdf_store = 1.0 / (1.0 + np.exp(-(lat - 96.0) / 15.0))

    ax_cdf.plot(lat, cdf_ours, color=SERIES_COLORS[0], label="CGR-MILP Flow (Ours)")
    ax_cdf.plot(lat, cdf_ospf, "--", color=SERIES_COLORS[1], label="Shortest-Hop ISL")
    ax_cdf.plot(lat, cdf_store, "-.", color=SERIES_COLORS[5], label="Store-and-Forward")
    ax_cdf.axhline(0.90, color="#94A3B8", linestyle=":", lw=0.8)

    ax_cdf.set_xlabel("End-to-End RS Delivery Latency (ms)")
    ax_cdf.set_ylabel("Empirical CDF")
    ax_cdf.set_ylim(0, 1.05)
    ax_cdf.grid(True, linestyle="--", color="#E2E8F0")
    ax_cdf.set_title("Remote-Sensing Packet Latency Distribution", pad=5, fontweight="bold")
    ax_cdf.legend(loc="lower right", frameon=False, fontsize=6.1)
    despine(ax_cdf)
    add_panel_label(ax_cdf, "b", case=label_case, x=-0.16, y=1.05)

    # --- Panel (c): Ground Station Antenna Throughput Utilization ---
    ax_gs = fig.add_subplot(gs[1, 1])
    stations = ["GS-Kashi", "GS-Xi'an", "GS-Miyun", "GS-Sanya"]
    x = np.arange(len(stations))
    w = 0.28
    ax_gs.bar(x - w / 2, [84.5, 81.2, 86.0, 82.8], width=w * 0.92, color=SERIES_COLORS[0], alpha=0.88, label="Balanced Flow (Ours)")
    ax_gs.bar(x + w / 2, [97.5, 58.0, 95.2, 49.4], width=w * 0.92, color=SERIES_COLORS[1], alpha=0.85, label="Greedy Nearest-GS")
    ax_gs.axhline(90.0, color="#C53030", linestyle=":", lw=0.9, label="Congestion Cap")

    ax_gs.set_xticks(x)
    ax_gs.set_xticklabels(stations)
    ax_gs.set_ylabel("Antenna Load (%)")
    ax_gs.set_ylim(0, 134)
    ax_gs.grid(True, axis="y", linestyle="--", color="#E2E8F0")
    ax_gs.set_title("TT&C Ground Network Load Balancing", pad=5, fontweight="bold")
    ax_gs.legend(loc="upper center", ncol=2, frameon=False, fontsize=5.9)
    despine(ax_gs)
    add_panel_label(ax_gs, "c", case=label_case, x=-0.16, y=1.05)

    return save_publication_figure(fig, out_stem)
