"""Template 06: Time-Dependent Attitude Slew Feasibility & Resource Conflict Disjunctive Graph.

Two-panel satellite scheduling & combinatorial graph formulation figure:
(a) Time-dependent attitude maneuver transition feasibility between consecutive
    Visible Time Windows (VTW_i -> VTW_j) showing roll/pitch slew kinematics envelope.
(b) Disjunctive scheduling graph G = (V, C, D) combining directed precedence arcs (solid)
    with mutually exclusive attitude-slew / antenna conflict edges (dashed).
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

from .style_kit import SERIES_COLORS, add_panel_label, apply_publication_style, despine, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_06_slew_vtw_disjunctive_graph",
    "name": "t06_slew_vtw_disjunctive_graph",
    "title": "Time-Dependent Attitude Slew Kinematics & Disjunctive Conflict Graph",
    "caption": (
        "Formulation of time-dependent agile satellite transition constraints and disjunctive conflict structure. "
        "Panel a depicts roll-angle trajectories and minimum slew transition time Delta_t_ij between candidate "
        "visible time windows, separating feasible transitions from infeasible overlaps. Panel b encodes task "
        "precedence chains (solid arcs) and mutual resource/attitude conflict cliques (dashed disjunctive edges)."
    ),
    "topics": ["sat-mission-planning", "resource-scheduling", "operations-research", "intelligent-optimization"],
    "figure_type": "algorithm-framework",
    "profile": "ieee-taes",
}


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, label_case = apply_publication_style(profile_id, columns="double")
    fig = plt.figure(figsize=(width_in, width_in * 0.40))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.12, 1.0], wspace=0.28)

    # --- Panel (a): Time-Dependent Attitude Slew Transition Envelope ---
    ax_kin = fig.add_subplot(gs[0])
    t = np.linspace(0, 60, 200)

    # VTW boxes in (time, required_roll_deg) space
    vtws = [
        (6, 16, 18.0, 4.0, "VTW $i$ (Target A)", SERIES_COLORS[0]),
        (28, 40, -14.0, 4.5, "VTW $j$ (Feasible)", SERIES_COLORS[2]),
        (19, 27, -24.0, 4.0, "VTW $k$ (Conflict)", SERIES_COLORS[3]),
    ]
    for t0, t1, ang, half_h, lbl, col in vtws:
        rect = mpatches.Rectangle(
            (t0, ang - half_h), t1 - t0, 2 * half_h,
            facecolor=col, alpha=0.18, edgecolor=col, lw=1.2, zorder=2
        )
        ax_kin.add_patch(rect)
        label_x, label_y = ((10, -24) if ang == -24 else (0.5 * (t0+t1), ang + half_h + 1.8))
        ax_kin.text(label_x, label_y, lbl, fontsize=6.2, fontweight="bold", ha="center", color=col)

    # Smooth cubic slew i -> j with zero endpoint rates.
    t_slew = np.linspace(14.0, 31.0, 60)
    u = (t_slew - 14.0) / 17.0
    s_curve = 18.0 + (-14.0 - 18.0) * (3 * u**2 - 2 * u**3)
    ax_kin.plot([8.0, 14.0], [18.0, 18.0], "-", color=SERIES_COLORS[0], lw=2.2, zorder=4)
    ax_kin.plot(t_slew, s_curve, "-", color="#1E293B", lw=1.6, label="Feasible Slew Trajectory ($i \\to j$)", zorder=4)
    ax_kin.plot([31.0, 38.0], [-14.0, -14.0], "-", color=SERIES_COLORS[2], lw=2.2, zorder=4)

    # Max angular rate cone from end of task i (t=14, roll=18)
    cone_t = np.linspace(14.0, 34.0, 50)
    max_rate = 3.0  # deg/s, above the cubic peak rate (1.5*32/17).
    ax_kin.plot(cone_t, 18.0 - max_rate * (cone_t - 14.0), "--", color="#64748B", lw=1.0, label="Max Slew Rate Cone ($\\omega_m$)")
    ax_kin.fill_between(cone_t, 18.0 - max_rate * (cone_t - 14.0), 18.0 + np.minimum(14, max_rate * (cone_t - 14.0)), color="#94A3B8", alpha=0.10)

    # Infeasible direct jump i -> k
    ax_kin.annotate(
        "", xy=(21.5, -24.0), xytext=(14.0, 18.0),
        arrowprops=dict(arrowstyle="->", linestyle=":", color=SERIES_COLORS[3], lw=1.35)
    )
    ax_kin.text(4.5, -7.0, "Violates Slew Gap", fontsize=6.5, color=SERIES_COLORS[3], fontweight="bold")

    ax_kin.set_xlim(0, 46)
    ax_kin.set_ylim(-34, 32)
    ax_kin.set_xlabel("Orbit Elapsed Time $t$ (s)")
    ax_kin.set_ylabel("Required Roll Attitude $\\phi(t)$ (deg)")
    ax_kin.axhline(0, color="#CBD5E1", lw=0.6)
    ax_kin.grid(True, linestyle=":", color="#E2E8F0")
    ax_kin.set_title("Time-Dependent Slew Transition Feasibility", pad=6, fontweight="bold")
    ax_kin.legend(loc="upper center", bbox_to_anchor=(.5, -.17), frameon=False, fontsize=6.4)
    despine(ax_kin)
    add_panel_label(ax_kin, "a", case=label_case, x=-0.13, y=1.05)

    # --- Panel (b): Disjunctive Conflict & Precedence Graph ---
    ax_g = fig.add_subplot(gs[1])
    nodes = {
        "Src": (0.0, 1.0, "#475569"),
        "T1": (1.4, 1.9, SERIES_COLORS[0]),
        "T2": (3.0, 1.9, SERIES_COLORS[0]),
        "DL1": (4.6, 1.9, SERIES_COLORS[2]),
        "T3": (1.4, 0.1, SERIES_COLORS[1]),
        "T4": (3.0, 0.1, SERIES_COLORS[1]),
        "DL2": (4.6, 0.1, SERIES_COLORS[2]),
        "Snk": (6.3, 1.0, "#475569"),
    }

    conjunctive_arcs = [
        ("Src", "T1"), ("T1", "T2"), ("T2", "DL1"), ("DL1", "Snk"),
        ("Src", "T3"), ("T3", "T4"), ("T4", "DL2"), ("DL2", "Snk"),
    ]
    disjunctive_edges = [
        ("T1", "T3", "Slew Conflict"),
        ("T2", "T4", "Strip Overlap"),
        ("DL1", "DL2", "GS Antenna"),
    ]

    for u_n, v_n in conjunctive_arcs:
        x0, y0, _ = nodes[u_n]
        x1, y1, _ = nodes[v_n]
        ax_g.annotate(
            "", xy=(x1, y1), xytext=(x0, y0),
            arrowprops=dict(arrowstyle="-|>", color="#334155", lw=1.15, shrinkA=13, shrinkB=13),
            zorder=2,
        )

    for idx_e, (u_n, v_n, reason) in enumerate(disjunctive_edges):
        x0, y0, _ = nodes[u_n]
        x1, y1, _ = nodes[v_n]
        y_lbl = 1.24 if idx_e % 2 == 0 else 0.76
        for start, end in [(y0-.19, y_lbl+.095), (y_lbl-.095, y1+.19)]:
            ax_g.plot([x0, x1], [start, end], "--", color=SERIES_COLORS[3], lw=1.3, zorder=1)
        ax_g.text(
            0.5 * (x0 + x1), y_lbl, reason,
            fontsize=6.1, color=SERIES_COLORS[3], ha="center", va="center", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.92),
        )

    for name, (nx_pos, ny_pos, col) in nodes.items():
        ax_g.scatter([nx_pos], [ny_pos], s=390, facecolor="white", edgecolor=col, linewidth=1.6, zorder=4)
        ax_g.text(nx_pos, ny_pos, name, fontsize=6.4, fontweight="bold", ha="center", va="center", color=col, zorder=5)

    h_conj = mpatches.Patch(facecolor="#334155", label="Conjunctive Precedence ($C$)")
    h_disj = mpatches.Patch(facecolor=SERIES_COLORS[3], label="Disjunctive Conflict ($D$)")
    ax_g.legend(handles=[h_conj, h_disj], loc="lower center", ncol=2, frameon=False, fontsize=5.9, bbox_to_anchor=(0.5, -0.14))

    ax_g.set_xlim(-0.6, 6.95)
    ax_g.set_ylim(-0.45, 2.45)
    ax_g.axis("off")
    ax_g.set_title("Disjunctive Graph $G=(V, C \\cup D)$", pad=6, fontweight="bold")
    add_panel_label(ax_g, "b", case=label_case, x=-0.04, y=1.05)

    return save_publication_figure(fig, out_stem)
