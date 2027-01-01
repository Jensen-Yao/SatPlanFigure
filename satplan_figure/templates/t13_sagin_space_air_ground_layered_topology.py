"""Template 13: 3-Tier Space-Air-Ground Integrated Network (SAGIN) Topology & Task Offloading Schematic.

Pure editable vector multi-layer spatial topology for Constellation Networking & TT&C/RS Distribution:
- GEO Backbone Relay Layer (Ka/Laser Inter-Orbit Trunk)
- LEO Optical ISL Mesh Layer (Onboard Edge AI Compression & Store-Carry-Forward)
- Stratospheric HAP / UAV Cooperative Relay Layer
- Ground TT&C Antenna Array, Cloud Data Center & Emergency End-Users
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

from .diagram_engine import draw_ortho_arrow, draw_smart_box
from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_13_sagin_space_air_ground_layered_topology",
    "name": "t13_sagin_space_air_ground_layered_topology",
    "title": "Space-Air-Ground Integrated Network (SAGIN) Constellation & TT&C Relay Architecture",
    "caption": (
        "Hierarchical four-plane Space-Air-Ground Integrated Network (SAGIN) architecture for low-latency "
        "remote-sensing observation, onboard edge offloading, laser inter-satellite routing, and multi-station "
        "TT&C command/data distribution."
    ),
    "topics": ["constellation-networking", "ttc-rs-distribution", "imaging-downlink", "resource-scheduling"],
    "figure_type": "network-architecture",
    "profile": "ieee-taes",
}


def render(out_stem: Path, profile_id: str = "ieee-taes") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.54))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    planes = [
        (0.79, 0.17, "#EEF2FF", "#3730A3", "GEO Backbone\n(35,786 km)"),
        (0.54, 0.21, "#F0F7FF", "#1E40AF", "LEO ISL Mesh\n(550–1,200 km)"),
        (0.30, 0.19, "#F0FDF4", "#1D7874", "HAP / UAV Tier\n(2–20 km)"),
        (0.05, 0.20, "#FFFBEB", "#B45309", "Ground TT&C &\nRS Cloud Center"),
    ]
    for py, ph, bg, ec, lbl in planes:
        band = mpatches.FancyBboxPatch(
            (0.02, py), 0.96, ph,
            boxstyle="round,pad=0.006,rounding_size=0.015",
            facecolor=bg, edgecolor=ec, linewidth=1.0, linestyle="-", zorder=1
        )
        ax.add_patch(band)
        tag = mpatches.FancyBboxPatch(
            (0.03, py + 0.02), 0.145, ph - 0.04,
            boxstyle="round,pad=0.005,rounding_size=0.010",
            facecolor=ec, edgecolor=ec, zorder=2
        )
        ax.add_patch(tag)
        ax.text(0.1025, py + ph * 0.5, lbl, ha="center", va="center", fontsize=6.4, fontweight="bold", color="white", zorder=3)

    # GEO nodes
    draw_smart_box(ax, 0.26, 0.815, 0.26, 0.12, "GEO-1 Data Relay (TDRSS)", "Global TT&C Broadcast & Emergency Uplink", ec="#3730A3", canvas_w_in=width_in)
    draw_smart_box(ax, 0.62, 0.815, 0.27, 0.12, "GEO-2 Optical Trunk Relay", "Cross-Hemisphere Backhaul Routing", ec="#3730A3", canvas_w_in=width_in)
    draw_ortho_arrow(ax, [(0.52, 0.875), (0.62, 0.875)], color="#3730A3", label="Laser Trunk", label_pos=(0.57, 0.905))

    # LEO Mesh nodes
    draw_smart_box(ax, 0.20, 0.575, 0.22, 0.14, "LEO-A1 Agile Optical/SAR", "Swath Capture & Tile Cloud Filter", ec="#1E40AF", canvas_w_in=width_in)
    draw_smart_box(ax, 0.47, 0.575, 0.22, 0.14, "LEO-B2 Onboard Edge Node", "ROI Compression & ISL Queueing", ec="#1E40AF", canvas_w_in=width_in)
    draw_smart_box(ax, 0.74, 0.575, 0.21, 0.14, "LEO-C3 Downlink Gateway", "Ka-Band High-Rate Dump Node", ec="#1E40AF", canvas_w_in=width_in)

    draw_ortho_arrow(ax, [(0.42, 0.645), (0.47, 0.645)], color="#1E40AF", label="ISL", label_pos=(0.445, 0.675))
    draw_ortho_arrow(ax, [(0.69, 0.645), (0.74, 0.645)], color="#1E40AF", label="ISL", label_pos=(0.715, 0.675))

    # Inter-orbit GEO <-> LEO links
    draw_ortho_arrow(ax, [(0.35, 0.815), (0.31, 0.715)], color="#3730A3", ls="--", label="S-Band Cmd", label_pos=(0.27, 0.765))
    draw_ortho_arrow(ax, [(0.58, 0.715), (0.72, 0.815)], color="#3730A3", ls="--", label="Inter-Orbit Relay", label_pos=(0.73, 0.765))

    # Air layer
    draw_smart_box(ax, 0.21, 0.33, 0.27, 0.13, "Stratospheric HAP Relay", "Persistent Regional Hotspot Aggregation", ec="#1D7874", canvas_w_in=width_in)
    draw_smart_box(ax, 0.55, 0.33, 0.285, 0.13, "Cooperative UAV Edge Swarm", "Cloud-Free Under-Flight & Tactical Delivery", ec="#1D7874", canvas_w_in=width_in)
    draw_ortho_arrow(ax, [(0.48, 0.395), (0.55, 0.395)], color="#1D7874")

    # LEO -> Air & Ground links
    draw_ortho_arrow(ax, [(0.31, 0.575), (0.34, 0.46)], color="#1D7874", ls="-.")
    draw_ortho_arrow(ax, [(0.58, 0.575), (0.68, 0.46)], color="#1D7874", ls="-.")

    # Ground layer
    draw_smart_box(ax, 0.20, 0.08, 0.23, 0.14, "TT&C Antenna Network", "S/X-Band Telemetry & Schedule Uplink", ec="#B45309", canvas_w_in=width_in)
    draw_smart_box(ax, 0.47, 0.08, 0.23, 0.14, "Mission Planning & OR Center", "Joint ISL-SSR-Antenna MILP/ALNS", ec="#B45309", canvas_w_in=width_in)
    draw_smart_box(ax, 0.74, 0.08, 0.21, 0.14, "Ka Ground Station & Users", "Low-Latency RS Product Delivery", ec="#B45309", canvas_w_in=width_in)

    draw_ortho_arrow(ax, [(0.47, 0.15), (0.43, 0.15)], color="#B45309")
    draw_ortho_arrow(ax, [(0.70, 0.15), (0.74, 0.15)], color="#B45309")
    draw_ortho_arrow(ax, [(0.205, 0.22), (0.205, 0.575)], color="#C53030", ls="--", label="TT&C Uplink", label_pos=(0.205, 0.508))
    draw_ortho_arrow(ax, [(0.885, 0.575), (0.885, 0.22)], color="#1E40AF", lw=1.3, label="Ka Dump", label_pos=(0.925, 0.508))
    draw_ortho_arrow(ax, [(0.72, 0.33), (0.79, 0.22)], color="#1D7874")

    return save_publication_figure(fig, out_stem)
