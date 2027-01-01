"""Template 18: Multi-Ground-Station Multi-Antenna TT&C & Ka-Band Handover Schedule + Elevation Envelopes.

Pure vector 2-panel coupled TT&C & Data Distribution operational chart:
(a) Ground Station Multi-Antenna Allocation Gantt with Antenna Slew Guard Intervals & Candidate VTWs
(b) Pass Elevation Angle Curves ($\\theta(t) \\geq \\theta_{\\min}$) & Simultaneous Ka-Band Downlink Rate Profile
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

from .style_kit import add_panel_label, apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_18_ttc_multi_antenna_handover_gantt",
    "name": "t18_ttc_multi_antenna_handover_gantt",
    "title": "Multi-Station Multi-Antenna TT&C Handover Gantt & Pass Elevation Link Profile",
    "caption": (
        "Coupled ground-segment TT&C and Ka-band remote-sensing data reception schedule: "
        "(a) multi-antenna contact allocation across Kiruna, Kashi, and Sanya stations showing candidate "
        "visibility windows (dashed), scheduled telemetry/downlink bars, and antenna mechanical setup guard times; "
        "(b) corresponding pass elevation trajectories above the 10-degree horizon mask and adaptive ACM throughput."
    ),
    "topics": ["ttc-rs-distribution", "imaging-downlink", "resource-scheduling", "constellation-networking"],
    "figure_type": "schedule-gantt",
    "profile": "ieee-taes",
}


def render(out_stem: Path, profile_id: str = "ieee-taes") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(width_in, width_in * 0.56), gridspec_kw={"height_ratios": [1.35, 1.0]}, sharex=True)
    plt.subplots_adjust(hspace=0.16)

    antennas = [
        "Kiruna-Ant1 (Ka/S)",
        "Kiruna-Ant2 (Ka)",
        "Kashi-Ant1 (X/S)",
        "Kashi-Ant2 (Ka)",
        "Sanya-Ant1 (Ka/S)",
    ]
    # (row_idx, vtw_start, vtw_end, act_start, act_end, guard_end, sat_lbl, mode_col)
    contacts = [
        (4, 4, 19, 6, 17, 19.5, "LEO-01 (TT&C+Dump)", "#1E56A0"),
        (4, 34, 50, 36, 48, 50.5, "LEO-04 (Ka Dump)", "#1D7874"),
        (3, 12, 28, 14, 26, 28.5, "LEO-02 (Ka Dump)", "#1D7874"),
        (3, 44, 58, 45, 56, 58.0, "LEO-06 (Ka Dump)", "#1D7874"),
        (2, 8, 22, 9, 19, 21.5, "LEO-03 (S-Band Cmd)", "#B45309"),
        (2, 30, 45, 31.5, 42.5, 45.0, "LEO-05 (Emerg. Cmd)", "#C53030"),
        (1, 18, 35, 20, 33, 35.5, "LEO-01 (Relay Dump)", "#1D7874"),
        (0, 2, 16, 3, 14, 16.5, "LEO-02 (TT&C+Dump)", "#1E56A0"),
        (0, 26, 42, 28, 40, 42.5, "LEO-03 (Ka Dump)", "#1E56A0"),
    ]

    for r_idx, vs, ve, s0, s1, ge, lbl, col in contacts:
        # Candidate VTW hollow box
        ax1.add_patch(mpatches.Rectangle((vs, r_idx - 0.30), ve - vs, 0.60, fill=False, edgecolor="#94A3B8", linestyle="--", linewidth=0.85))
        # Active contact bar
        ax1.add_patch(mpatches.Rectangle((s0, r_idx - 0.24), s1 - s0, 0.48, facecolor=col, edgecolor="#0F172A", linewidth=0.75, alpha=0.90))
        # Antenna mechanical slewing / calibration guard time
        ax1.add_patch(mpatches.Rectangle((s1, r_idx - 0.24), ge - s1, 0.48, facecolor="#CBD5E1", edgecolor="#64748B", hatch="///", linewidth=0.6))
        ax1.text((s0 + s1) * 0.5, r_idx, lbl, ha="center", va="center", fontsize=6.3, color="white", fontweight="bold")

    ax1.set_yticks(range(len(antennas)))
    ax1.set_yticklabels(antennas)
    ax1.set_ylim(-0.6, len(antennas) - 0.25)
    ax1.set_xlim(0, 60)
    ax1.set_ylabel("Ground Station Antennas")
    ax1.set_title("Multi-Station TT&C & Ka-Band Downlink Allocation Schedule", fontsize=7.6, fontweight="bold", pad=22)
    ax1.grid(axis="x", linestyle=":", alpha=0.5)

    legend_handles = [
        mpatches.Patch(facecolor="#1E56A0", edgecolor="#0F172A", label="TT&C + Ka Dump"),
        mpatches.Patch(facecolor="#1D7874", edgecolor="#0F172A", label="Ka Data Dump"),
        mpatches.Patch(facecolor="#B45309", edgecolor="#0F172A", label="S-Band Cmd"),
        mpatches.Patch(facecolor="#CBD5E1", edgecolor="#64748B", hatch="///", label="Slew Guard"),
        mpatches.Patch(fill=False, edgecolor="#94A3B8", linestyle="--", label="Candidate VTW"),
    ]
    ax1.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.50, 1.01), ncol=5, frameon=True, fontsize=6.2)
    add_panel_label(ax1, "a", profile_id)

    # Panel b: Elevation Angle Envelopes & Aggregate Throughput
    t = np.linspace(0, 60, 400)
    passes = [
        (3, 14, 68, "#1E56A0", "LEO-02 @ Kiruna"),
        (14, 26, 74, "#1D7874", "LEO-02 @ Kashi"),
        (28, 40, 59, "#2B6CB0", "LEO-03 @ Kiruna"),
        (36, 48, 81, "#B45309", "LEO-04 @ Sanya"),
        (45, 56, 64, "#C53030", "LEO-06 @ Kashi"),
    ]
    agg_rate = np.zeros_like(t)
    for t0, t1, peak_el, col, plbl in passes:
        mask = (t >= t0 - 1.5) & (t <= t1 + 1.5)
        tau = (t[mask] - (t0 + t1) * 0.5) / ((t1 - t0) * 0.5 + 1.5)
        el = np.maximum(0.0, peak_el * (1.0 - tau ** 2))
        ax2.plot(t[mask], el, color=col, lw=1.35, label=plbl)
        ax2.fill_between(t[mask], 10.0, np.maximum(10.0, el), color=col, alpha=0.10)
        active = (t >= t0) & (t <= t1)
        agg_rate[active] += 1.2 + 0.022 * peak_el * (1.0 - ((t[active] - (t0 + t1) * 0.5) / ((t1 - t0) * 0.5 + 0.5)) ** 2)

    ax2.axhline(10.0, color="#C53030", linestyle="--", lw=0.95, label="Min Elevation Mask ($10^\\circ$)")
    ax2.set_ylabel("Pass Elevation ($^\\circ$)")
    ax2.set_xlabel("Planning Horizon Time (min)")
    ax2.set_ylim(0, 92)
    ax2.grid(True, linestyle=":", alpha=0.45)

    ax2_r = ax2.twinx()
    ax2_r.plot(t, agg_rate, color="#0F172A", linestyle="-.", lw=1.15, alpha=0.85, label="Aggregate Ka Throughput")
    ax2_r.set_ylabel("Total Downlink (Gbps)", color="#0F172A")
    ax2_r.set_ylim(0, 5.5)

    ax2.legend(loc="upper left", ncol=3, frameon=True, fontsize=6.2)
    add_panel_label(ax2, "b", profile_id)

    return save_publication_figure(fig, out_stem)
