"""Template 24: Multi-Satellite Optical-SAR Tip-and-Cue Cooperative Relay Observation Timeline.

Pure vector operational sequence & space-time coordination diagram for Satellite Mission Planning & Constellation Networking.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .diagram_engine import draw_ortho_arrow, draw_smart_box
from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_24_multi_satellite_cooperative_relay_timeline",
    "name": "t24_multi_satellite_cooperative_relay_timeline",
    "title": "Optical–SAR Tip-and-Cue Multi-Satellite Cooperative Observation Sequence Schematic",
    "caption": (
        "Autonomous 'Tip-and-Cue' cross-payload cooperative mission planning sequence across GEO early-warning, "
        "wide-swath SAR cloud-penetrating detection, laser ISL cueing, agile high-resolution optical verification, "
        "and low-latency ground TT&C delivery."
    ),
    "topics": ["sat-mission-planning", "constellation-networking", "ttc-rs-distribution", "imaging-downlink"],
    "figure_type": "spatiotemporal-grid",
    "profile": "ieee-taes",
}


def render(out_stem: Path, profile_id: str = "ieee-taes") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.54))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Horizontal platform lifelines
    lanes = [
        (0.86, "GEO-EW1\nWide-FOV Sensor", "#3730A3"),
        (0.64, "LEO-SAR2\nCloud-Penetrating", "#1E40AF"),
        (0.42, "LEO-OPT5\nAgile 0.3m Optical", "#1D7874"),
        (0.19, "Ground TT&C &\nUser Center", "#B45309"),
    ]
    for ly, name, col in lanes:
        ax.plot([0.22, 0.96], [ly, ly], linestyle="--", color="#CBD5E1", lw=1.1, zorder=1)
        badge = mpatches.FancyBboxPatch((0.02, ly - 0.055), 0.185, 0.11, boxstyle="round,pad=0.005,rounding_size=0.012", fc=col, ec=col, zorder=2)
        ax.add_patch(badge)
        ax.text(0.1125, ly, name, ha="center", va="center", fontsize=6.2, fontweight="bold", color="white", zorder=3)

    # Time axis at bottom
    ax.annotate("", xy=(0.97, 0.06), xytext=(0.22, 0.06), arrowprops=dict(arrowstyle="-|>", color="#0F172A", lw=1.2))
    ticks = [(0.26, "$t_0$: Trigger"), (0.43, "$t_1$: SAR Cue"), (0.62, "$t_2$: Optical Slew"), (0.81, "$t_3$: Ka Delivery")]
    for tx, tlbl in ticks:
        ax.plot([tx, tx], [0.05, 0.075], color="#0F172A", lw=1.1)
        ax.text(tx, 0.020, tlbl, ha="center", va="center", fontsize=6.3, fontweight="bold", color="#0F172A")

    # Event boxes on lifelines
    draw_smart_box(ax, 0.23, 0.785, 0.17, 0.15, "Anomaly Hotspot", "Thermal Trigger $(x_0, y_0)$", fc="#EEF2FF", ec="#3730A3", canvas_w_in=width_in)
    draw_smart_box(ax, 0.38, 0.565, 0.19, 0.15, "Wide-Swath SAR Scan", "Cloud-Penetrating ROI", fc="#EFF6FF", ec="#1E40AF", canvas_w_in=width_in)
    draw_smart_box(ax, 0.58, 0.345, 0.19, 0.15, "Agile Roll Slew $+24^\\circ$", "Urgent High-Res Strip", fc="#F0FDF4", ec="#1D7874", canvas_w_in=width_in)
    draw_smart_box(ax, 0.79, 0.565, 0.17, 0.15, "ISL Relay Buffer", "Forward Optical Stream", fc="#EFF6FF", ec="#1E40AF", canvas_w_in=width_in)
    draw_smart_box(ax, 0.77, 0.115, 0.19, 0.15, "Joint SAR+Opt Product", "Latency $\\Delta t = 142\\text{ s}$", fc="#FFFBEB", ec="#B45309", canvas_w_in=width_in)
    draw_smart_box(ax, 0.25, 0.115, 0.20, 0.15, "TT&C Emergency Auth", "Broadcast Priority Policy", fc="#FFFBEB", ec="#B45309", canvas_w_in=width_in)

    # Inter-platform message / link arrows
    draw_ortho_arrow(ax, [(0.33, 0.785), (0.43, 0.715)], color="#C53030", label="S-Band Tip", label_pos=(0.32, 0.745))
    draw_ortho_arrow(ax, [(0.35, 0.265), (0.35, 0.785)], color="#B45309", ls=":")
    draw_ortho_arrow(ax, [(0.51, 0.565), (0.63, 0.495)], color="#1E40AF", label="Laser ISL Cue", label_pos=(0.50, 0.525))
    draw_ortho_arrow(ax, [(0.74, 0.495), (0.83, 0.565)], color="#1D7874", label="ISL Hop", label_pos=(0.825, 0.525))
    draw_ortho_arrow(ax, [(0.875, 0.565), (0.875, 0.265)], color="#C53030", lw=1.35, label="Ka Dump", label_pos=(0.93, 0.42))

    return save_publication_figure(fig, out_stem)
