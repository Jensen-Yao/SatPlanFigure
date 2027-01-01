"""Template 20: Time-Expanded Space-Time Network Flow Graph for Store-Carry-Forward Constellation Routing.

Pure vector network-flow schematic $G_T = (V_T, E_{\\text{store}} \\cup E_{\\text{ISL}} \\cup E_{\\text{downlink}})$
for Operations Research / IEEE JSAC / TWC / TAES.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from .style_kit import apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_20_time_expanded_network_flow_dag",
    "name": "t20_time_expanded_network_flow_dag",
    "title": "Time-Expanded Store-Carry-Forward Space-Time Network Flow Graph Schematic",
    "caption": (
        "Time-expanded directed acyclic graph (TEG) representation for joint onboard SSR storage, "
        "time-varying laser inter-satellite link (ISL) forwarding, and ground-station downlink capacity "
        "allocation across discrete topology snapshots $t_1 \\dots t_4$."
    ),
    "topics": ["constellation-networking", "operations-research", "imaging-downlink", "ttc-rs-distribution"],
    "figure_type": "network-architecture",
    "profile": "informs-ejor",
}


def render(out_stem: Path, profile_id: str = "informs-ejor") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, ax = plt.subplots(figsize=(width_in, width_in * 0.46))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    slots_x = [0.29, 0.46, 0.63, 0.80]
    slot_lbls = ["Snapshot $t_1$", "Snapshot $t_2$", "Snapshot $t_3$", "Snapshot $t_4$"]
    rows_y = [0.78, 0.56, 0.34, 0.14]
    row_lbls = ["LEO-1 (Source)", "LEO-2 (Relay)", "LEO-3 (Relay)", "Ground GS-A"]
    row_cols = ["#1E40AF", "#1E56A0", "#1D7874", "#B45309"]

    # Column shading for time snapshots
    for sx, sl in zip(slots_x, slot_lbls):
        col_box = mpatches.FancyBboxPatch((sx - 0.060, 0.07), 0.12, 0.82, boxstyle="round,pad=0.005,rounding_size=0.012", fc="#F8FAFC", ec="#DCE3EC", lw=0.8, zorder=1)
        ax.add_patch(col_box)
        ax.text(sx, 0.925, sl, ha="center", va="center", fontsize=6.8, fontweight="bold", color="#0F172A")

    for ry, rl, rc in zip(rows_y, row_lbls, row_cols):
        ax.text(0.145, ry, rl, ha="right", va="center", fontsize=6.6, fontweight="bold", color=rc)

    # Virtual Source & Virtual Sink (placed clear of row labels!)
    src = mpatches.Circle((0.19, 0.78), 0.028, fc="#FEF2F2", ec="#C53030", lw=1.2, zorder=4)
    snk = mpatches.Circle((0.935, 0.14), 0.030, fc="#F0FDF4", ec="#115E59", lw=1.2, zorder=4)
    ax.add_patch(src)
    ax.add_patch(snk)
    ax.text(0.19, 0.78, "$S_0$", ha="center", va="center", fontsize=6.7, fontweight="bold", color="#9B2C2C", zorder=5)
    ax.text(0.935, 0.14, "$T^*$", ha="center", va="center", fontsize=6.7, fontweight="bold", color="#115E59", zorder=5)

    # Nodes (r, c)
    for r_i, (ry, rc) in enumerate(zip(rows_y, row_cols)):
        for c_i, sx in enumerate(slots_x):
            circ = mpatches.Circle((sx, ry), 0.027, fc="#FFFFFF", ec=rc, lw=1.2, zorder=4)
            ax.add_patch(circ)
            lbl = f"G{c_i+1}" if r_i == 3 else f"S{r_i+1}.{c_i+1}"
            ax.text(sx, ry, lbl, ha="center", va="center", fontsize=6.3, fontweight="bold", color="#0F172A", zorder=5)

    def _arc(p0, p1, col, ls="-", lw=1.15, rad=0.0):
        a = mpatches.FancyArrowPatch(
            p0, p1,
            arrowstyle="-|>,head_length=4.2,head_width=2.4",
            connectionstyle=f"arc3,rad={rad}",
            linestyle=ls, linewidth=lw, color=col, zorder=3
        )
        ax.add_patch(a)

    # Observation inflow
    _arc((0.218, 0.78), (slots_x[0] - 0.028, 0.78), "#C53030", lw=1.4)

    # Horizontal SSR storage carryover arcs (for satellites r=0..2)
    for r_i in range(3):
        ry = rows_y[r_i]
        for c_i in range(3):
            is_opt = (r_i == 0 and c_i == 0) or (r_i == 1 and c_i == 1)
            _arc(
                (slots_x[c_i] + 0.026, ry),
                (slots_x[c_i + 1] - 0.026, ry),
                "#C53030" if is_opt else "#64748B",
                ls="-" if is_opt else "--",
                lw=1.5 if is_opt else 0.9,
            )

    # Time-varying ISL arcs (diagonal across time or instant within slot)
    isl_edges = [
        ((slots_x[0], rows_y[0] - 0.026), (slots_x[1] - 0.018, rows_y[1] + 0.022), False),
        ((slots_x[1], rows_y[0] - 0.026), (slots_x[1], rows_y[1] + 0.026), True),   # Optimal ISL hop 1
        ((slots_x[2], rows_y[1] - 0.026), (slots_x[2], rows_y[2] + 0.026), True),   # Optimal ISL hop 2
        ((slots_x[1], rows_y[1] - 0.026), (slots_x[2] - 0.018, rows_y[2] + 0.022), False),
        ((slots_x[2], rows_y[0] - 0.026), (slots_x[3] - 0.018, rows_y[1] + 0.022), False),
    ]
    for p0, p1, opt in isl_edges:
        _arc(p0, p1, "#C53030" if opt else "#1E56A0", lw=1.55 if opt else 1.0)

    # Ground downlink contact arcs (only active when VTW exists!)
    _arc((slots_x[2], rows_y[2] - 0.026), (slots_x[3] - 0.018, rows_y[3] + 0.022), "#C53030", lw=1.6)
    _arc((slots_x[1], rows_y[2] - 0.026), (slots_x[1], rows_y[3] + 0.026), "#B45309", ls=":", lw=1.0)
    _arc((slots_x[3] + 0.026, rows_y[3]), (0.908, 0.14), "#115E59", lw=1.55)

    # Legend strip at bottom
    handles = [
        mpatches.Patch(color="#C53030", label="Optimal Store-Carry-Forward Flow $f^*$"),
        mpatches.Patch(color="#64748B", label="Onboard SSR Hold Arc ($c \\leq M$)"),
        mpatches.Patch(color="#1E56A0", label="Feasible Laser ISL Arc"),
        mpatches.Patch(color="#B45309", label="Ground Downlink VTW Arc"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.54, -0.02), ncol=4, frameon=True, fontsize=6.4)

    return save_publication_figure(fig, out_stem)
