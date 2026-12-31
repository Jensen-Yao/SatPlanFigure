"""Template 09: End-to-End 4-Layer System Architecture for Grid-Heatmap-Driven Satellite Mission Planning.

Pure editable vector system framework diagram (Figure 1 archetype for IEEE TAES / Nature Comms):
Layer 1: Multi-Source Demand Aggregation & Discrete Grid Heatmap Tessellation
Layer 2: Agile Orbit Propagation, Slew Envelope & Candidate Strip Pool Construction
Layer 3: Coupled Imaging-SSR-Battery-ISL-TT&C Joint MILP / Matheuristic Solver
Layer 4: Telecommand Uplink, Onboard Execution & Dynamic Rolling-Horizon Feedback
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_09_grid_heatmap_system_architecture",
    "name": "t09_grid_heatmap_system_architecture",
    "title": "Four-Layer System Framework for Grid-Heatmap-Driven Space-Ground Mission Planning",
    "caption": (
        "Overall system architecture of spatial heatmap-driven satellite constellation mission planning. "
        "The pipeline couples (I) demand-density grid discretization and polygon strip decomposition, "
        "(II) orbital visibility, attitude slew cone, and ground TT&C window precomputation, "
        "(III) coupled onboard SSR/SoC and inter-satellite routing matheuristic optimization, and "
        "(IV) telecommand uplink with rolling-horizon cloud/emergency feedback."
    ),
    "topics": ["grid-heatmap-planning", "sat-mission-planning", "constellation-networking", "ttc-rs-distribution"],
    "figure_type": "network-architecture",
    "profile": "nature-science",
}


def _draw_box(ax, x, y, w, h, title, subtitle="", fc="#FFFFFF", ec="#1B365D", lw=1.1, title_color="#0F172A"):
    box = mpatches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.018",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w * 0.5, y + h * 0.65, title, ha="center", va="center", fontsize=6.8, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w * 0.5, y + h * 0.29, subtitle, ha="center", va="center", fontsize=5.75, color="#334155", zorder=4)
    else:
        ax.text(x + w * 0.5, y + h * 0.50, title, ha="center", va="center", fontsize=6.9, fontweight="bold", color=title_color, zorder=4)


def _draw_arrow(ax, x0, y0, x1, y1, color="#1E3A5F", ls="-", lw=1.15, rad=0.0):
    arr = mpatches.FancyArrowPatch(
        (x0, y0), (x1, y1),
        arrowstyle="-|>,head_length=4.5,head_width=2.6",
        connectionstyle=f"arc3,rad={rad}",
        linestyle=ls, linewidth=lw, color=color, zorder=5
    )
    ax.add_patch(arr)


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.52))
    ax.set_xlim(0.0, 1.022)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    layers = [
        (0.76, 0.20, "#F0F7FF", "#2B6CB0", "I. Spatial Demand\n& Grid Heatmap"),
        (0.52, 0.20, "#F0FDF4", "#1D7874", "II. Kinematics &\nWindow Graph"),
        (0.27, 0.21, "#FFFBEB", "#B45309", "III. Coupled OR\nSolver Core"),
        (0.04, 0.19, "#FEF2F2", "#9B2C2C", "IV. Execution &\nRS Distribution"),
    ]

    for ly, lh, bg, bd, ltitle in layers:
        lane = mpatches.FancyBboxPatch(
            (0.02, ly), 0.94, lh,
            boxstyle="round,pad=0.008,rounding_size=0.015",
            facecolor=bg, edgecolor=bd, linewidth=1.0, zorder=1
        )
        ax.add_patch(lane)
        badge = mpatches.FancyBboxPatch(
            (0.03, ly + 0.02), 0.155, lh - 0.04,
            boxstyle="round,pad=0.006,rounding_size=0.012",
            facecolor=bd, edgecolor=bd, linewidth=0.8, zorder=2
        )
        ax.add_patch(badge)
        ax.text(0.1075, ly + lh * 0.5, ltitle, ha="center", va="center", fontsize=6.8, fontweight="bold", color="white", zorder=3)

    # Layer 1 modules
    _draw_box(ax, 0.21, 0.785, 0.22, 0.15, "Multi-Source Task Requests", "Point / Polygon / Emergency ROI", ec="#2B6CB0")
    _draw_box(ax, 0.46, 0.785, 0.22, 0.15, "DGGS Grid Tessellation", "0.25° Cells & Priority Weights", ec="#2B6CB0")
    _draw_box(ax, 0.71, 0.785, 0.23, 0.15, "Dynamic Demand Heatmap", "Cloud-Adjusted Heat Tensor H(x,y,t)", ec="#2B6CB0")
    _draw_arrow(ax, 0.43, 0.86, 0.46, 0.86, "#2B6CB0")
    _draw_arrow(ax, 0.68, 0.86, 0.71, 0.86, "#2B6CB0")

    # Layer 2 modules
    _draw_box(ax, 0.21, 0.545, 0.22, 0.15, "Orbit & Swath Strip Pool", "Roll/Pitch Slewed Mosaic Strips", ec="#1D7874")
    _draw_box(ax, 0.46, 0.545, 0.22, 0.15, "Time-Dependent Slew DAG", "Transition Cone & Disjunctive Edges", ec="#1D7874")
    _draw_box(ax, 0.71, 0.545, 0.23, 0.15, "ISL & TT&C Contact Graph", "Laser Mesh + Ground Antenna VTWs", ec="#1D7874")
    _draw_arrow(ax, 0.43, 0.62, 0.46, 0.62, "#1D7874")
    _draw_arrow(ax, 0.68, 0.62, 0.71, 0.62, "#1D7874")

    # Cross-layer arrows I -> II
    _draw_arrow(ax, 0.32, 0.785, 0.32, 0.695, "#1E3A5F")
    _draw_arrow(ax, 0.57, 0.785, 0.57, 0.695, "#1E3A5F")
    _draw_arrow(ax, 0.825, 0.785, 0.825, 0.695, "#1E3A5F")

    # Layer 3 modules
    _draw_box(ax, 0.21, 0.295, 0.22, 0.16, "Coupled MILP Formulation", "SSR Sawtooth + Battery DoD + VTW", ec="#B45309")
    _draw_box(ax, 0.46, 0.295, 0.22, 0.16, "Heatmap-Guided ALNS", "Heat-Cluster Destroy & Regret Repair", ec="#B45309")
    _draw_box(ax, 0.71, 0.295, 0.23, 0.16, "Joint ISL + Downlink Flow", "Min-Latency Space-Ground Routing", ec="#B45309")
    _draw_arrow(ax, 0.43, 0.375, 0.46, 0.375, "#B45309")
    _draw_arrow(ax, 0.68, 0.375, 0.71, 0.375, "#B45309")

    # Cross-layer arrows II -> III
    _draw_arrow(ax, 0.32, 0.545, 0.32, 0.455, "#1E3A5F")
    _draw_arrow(ax, 0.57, 0.545, 0.57, 0.455, "#1E3A5F")
    _draw_arrow(ax, 0.825, 0.545, 0.825, 0.455, "#1E3A5F")

    # Layer 4 modules
    _draw_box(ax, 0.21, 0.062, 0.22, 0.145, "TT&C Command Uplink", "Conflict-Free Slewing Timeline", ec="#9B2C2C")
    _draw_box(ax, 0.46, 0.062, 0.22, 0.145, "Onboard Edge & Downlink", "Ka-Band Dump & Relay Delivery", ec="#9B2C2C")
    _draw_box(ax, 0.71, 0.062, 0.23, 0.145, "Residual Heat & Cloud Sync", "Rolling-Horizon Trigger Feedback", ec="#9B2C2C")
    _draw_arrow(ax, 0.43, 0.135, 0.46, 0.135, "#9B2C2C")
    _draw_arrow(ax, 0.68, 0.135, 0.71, 0.135, "#9B2C2C")

    # Cross-layer arrows III -> IV
    _draw_arrow(ax, 0.32, 0.295, 0.32, 0.207, "#1E3A5F")
    _draw_arrow(ax, 0.57, 0.295, 0.57, 0.207, "#1E3A5F")
    _draw_arrow(ax, 0.825, 0.295, 0.825, 0.207, "#1E3A5F")

    # Closed-loop rolling-horizon feedback arc on right margin
    ax.plot([0.94, 0.980, 0.980, 0.94], [0.135, 0.135, 0.86, 0.86], linestyle="--", color="#9B2C2C", lw=1.15, zorder=4)
    _draw_arrow(ax, 0.96, 0.86, 0.94, 0.86, "#9B2C2C", ls="--")
    ax.text(1.003, 0.50, "Rolling-Horizon Feedback", rotation=90, ha="center", va="center", fontsize=6.2, fontweight="bold", color="#9B2C2C")

    return save_publication_figure(fig, out_stem)
