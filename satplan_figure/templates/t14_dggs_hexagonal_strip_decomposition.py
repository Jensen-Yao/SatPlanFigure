"""Template 14: Polygon ROI -> Hexagonal DGGS Heatmap -> Agile Strip Decomposition Schematic (3-Panel).

Pure vector 3-panel spatial geometry illustration for Grid & Heatmap-Driven Satellite Planning:
(a) Irregular Disaster/Urban Polygon ROI & Multi-Source Priority Demand Field
(b) Discrete Global Grid System (Hexagonal ISEA4H / Square Cells) Cloud-Weighted Heat Scores
(c) Roll-Slewed Agile Observation Strip Decomposition & Redundant Overlap Pruning
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

from .style_kit import add_panel_label, apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_14_dggs_hexagonal_strip_decomposition",
    "name": "t14_dggs_hexagonal_strip_decomposition",
    "title": "Three-Stage Polygon ROI to Hexagonal DGGS Heatmap & Agile Strip Decomposition",
    "caption": (
        "Spatial discretization and strip-generation mechanism for grid-heatmap-driven agile satellite planning: "
        "(a) continuous demand density field inside an irregular region of interest (ROI), "
        "(b) hexagonal Discrete Global Grid System (DGGS) cell quantization with cloud-occlusion weighting, and "
        "(c) heading-aligned agile swath strip covering with overlap-pruned candidate selection."
    ),
    "topics": ["grid-heatmap-planning", "sat-mission-planning", "operations-research"],
    "figure_type": "spatiotemporal-grid",
    "profile": "nature-science",
}


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, axes = plt.subplots(1, 3, figsize=(width_in, width_in * 0.36))
    plt.subplots_adjust(wspace=0.25)

    roi_xy = np.array([
        [0.16, 0.25], [0.35, 0.14], [0.72, 0.18], [0.88, 0.44],
        [0.80, 0.78], [0.50, 0.88], [0.22, 0.74], [0.12, 0.48],
    ])

    # Panel a: Continuous ROI Demand Field
    ax = axes[0]
    xg, yg = np.meshgrid(np.linspace(0, 1, 90), np.linspace(0, 1, 90))
    heat = (
        0.95 * np.exp(-((xg - 0.44) ** 2 + (yg - 0.56) ** 2) / 0.045)
        + 0.78 * np.exp(-((xg - 0.68) ** 2 + (yg - 0.38) ** 2) / 0.032)
    )
    path_poly = mpatches.Polygon(roi_xy, closed=True)
    from matplotlib.path import Path as MplPath
    mask = MplPath(roi_xy).contains_points(np.column_stack([xg.ravel(), yg.ravel()])).reshape(xg.shape)
    heat_masked = np.where(mask, heat, np.nan)
    im = ax.contourf(xg, yg, heat_masked, levels=10, cmap="YlOrRd")
    poly_patch = mpatches.Polygon(roi_xy, closed=True, fill=False, edgecolor="#0F172A", linewidth=1.3, linestyle="--")
    ax.add_patch(poly_patch)
    ax.scatter([0.44, 0.68], [0.56, 0.38], c="#991B1B", s=26, marker="*", zorder=5, label="Hotspot Core")
    ax.set_xlim(0.04, 0.96)
    ax.set_ylim(0.06, 0.96)
    ax.set_xlabel("Longitude Normalized $x$")
    ax.set_ylabel("Latitude Normalized $y$")
    ax.set_title("Continuous ROI Demand Field", fontsize=7.4, fontweight="bold")
    ax.legend(loc="lower left", frameon=True, fontsize=6.0)
    add_panel_label(ax, "a", profile_id)

    # Panel b: Hexagonal DGGS Quantization & Cloud Mask
    ax2 = axes[1]
    dx = 0.095
    dy = dx * np.sqrt(3) / 2
    r_hex = dx / np.sqrt(3) * 0.94
    mpl_roi = MplPath(roi_xy)
    cmap = plt.get_cmap("YlOrRd")
    row = 0
    for cy in np.arange(0.14, 0.90, dy):
        offset = (dx * 0.5) if (row % 2 == 1) else 0.0
        for cx in np.arange(0.14 + offset, 0.90, dx):
            if not mpl_roi.contains_point((cx, cy)):
                continue
            val = (
                0.95 * np.exp(-((cx - 0.44) ** 2 + (cy - 0.56) ** 2) / 0.045)
                + 0.78 * np.exp(-((cx - 0.68) ** 2 + (cy - 0.38) ** 2) / 0.032)
            )
            is_cloud = (cx > 0.60 and cy > 0.62)
            fc = "#CBD5E1" if is_cloud else cmap(min(0.98, max(0.08, val)))
            ec = "#64748B" if is_cloud else "#475569"
            hx = mpatches.RegularPolygon((cx, cy), numVertices=6, radius=r_hex, orientation=0.0, facecolor=fc, edgecolor=ec, linewidth=0.7)
            ax2.add_patch(hx)
            if is_cloud:
                ax2.text(cx, cy, "×", ha="center", va="center", fontsize=6.2, color="#334155", fontweight="bold")
        row += 1
    ax2.add_patch(mpatches.Polygon(roi_xy, closed=True, fill=False, edgecolor="#0F172A", linewidth=1.1, linestyle=":"))
    ax2.text(
        0.75, 0.845, "Cloud Mask\n($\\kappa_g = 0$)",
        fontsize=6.0, color="#334155", ha="center",
        bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.86),
    )
    ax2.set_xlim(0.04, 0.96)
    ax2.set_ylim(0.06, 0.96)
    ax2.set_xlabel("ISEA4H Cell Index $u$")
    ax2.set_title("DGGS Heatmap & Cloud Weight", fontsize=7.4, fontweight="bold")
    add_panel_label(ax2, "b", profile_id)

    # Panel c: Roll-Tilted Agile Swath Strip Decomposition
    ax3 = axes[2]
    ax3.add_patch(mpatches.Polygon(roi_xy, closed=True, facecolor="#FFFBEB", edgecolor="#94A3B8", linewidth=1.0, linestyle="--"))
    # Sub-satellite ground track
    ax3.plot([0.12, 0.56], [0.93, 0.08], color="#0F172A", lw=1.4, label="Ground Track")
    ax3.annotate("", xy=(0.48, 0.23), xytext=(0.35, 0.48), arrowprops=dict(arrowstyle="->", color="#0F172A", lw=1.3))

    strips = [
        (0.28, 0.26, 0.16, 0.56, -24, "#1E56A0", "Strip $s_1$ ($\\phi=+12^\\circ$)", True),
        (0.45, 0.20, 0.16, 0.62, -24, "#1D7874", "Strip $s_2$ ($\\phi=+21^\\circ$)", True),
        (0.62, 0.18, 0.16, 0.50, -24, "#C53030", "Strip $s_3$ ($\\phi=+29^\\circ$)", True),
        (0.37, 0.22, 0.14, 0.54, -24, "#94A3B8", "Pruned Overlap", False),
    ]
    for sx, sy, sw, sh, ang, col, lbl, selected in strips:
        rect = mpatches.Rectangle(
            (sx, sy), sw, sh, angle=ang,
            facecolor=col if selected else "none",
            alpha=0.28 if selected else 0.9,
            edgecolor=col,
            linewidth=1.3 if selected else 0.9,
            linestyle="-" if selected else ":"
        )
        ax3.add_patch(rect)
    ax3.text(
        0.63, 0.875, r"Selected Strips $\{s_1, s_2, s_3\}$",
        fontsize=6.0, fontweight="bold", color="#1E56A0", ha="center",
        bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.86),
    )
    ax3.text(0.73, 0.11, "Pruned Redundant\nStrip ( Dotted )", fontsize=5.9, color="#475569", ha="center")
    ax3.set_xlim(0.04, 0.96)
    ax3.set_ylim(0.06, 0.96)
    ax3.set_xlabel("Cross-Track Slewed Swaths")
    ax3.set_title("Agile Strip Covering & Pruning", fontsize=7.4, fontweight="bold")
    ax3.legend(loc="lower left", frameon=True, fontsize=6.0)
    add_panel_label(ax3, "c", profile_id)

    return save_publication_figure(fig, out_stem)
