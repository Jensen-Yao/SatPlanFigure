"""Template 02: Coupled AEOS Imaging, TT&C/Downlink Gantt & Onboard SSR/SoC Profiles.

Classic IEEE TAES / Aerospace Science & Technology coupled resource schedule figure:
(a) Multi-satellite timeline Gantt showing candidate Visible Time Windows (VTWs),
    executed imaging tasks (with roll angle annotations), attitude slew transitions,
    and ground-station data downlink / TT&C contact windows.
(b) Onboard Solid-State Recorder (SSR) memory occupancy sawtooth curves vs capacity limit.
(c) Onboard battery State-of-Charge (SoC) dynamics across eclipse/sunlit intervals.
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
    "id": "tpl_02_aeos_imaging_downlink_gantt",
    "name": "t02_aeos_imaging_downlink_gantt",
    "title": "Coupled Satellite Imaging, TT&C Downlink Gantt & Onboard SSR/Battery Dynamics",
    "caption": (
        "Integrated multi-satellite observation and ground-station downlink schedule over a 120-min planning "
        "horizon. Panel a displays candidate visible time windows (hollow frames), scheduled imaging tasks "
        "with roll slew angles, attitude transition intervals, and Ka-band downlink/TT&C contacts. Panels b "
        "and c verify onboard solid-state recorder (SSR) capacity and battery depth-of-discharge safety margins."
    ),
    "topics": ["imaging-downlink", "sat-mission-planning", "ttc-rs-distribution", "resource-scheduling"],
    "figure_type": "schedule-gantt",
    "profile": "ieee-taes",
}


def render(out_stem: Path, profile_id: str = "nature-science") -> Dict[str, Path]:
    width_in, label_case = apply_publication_style(profile_id, columns="double")
    fig = plt.figure(figsize=(width_in, width_in * 0.62))
    gs = GridSpec(3, 1, figure=fig, height_ratios=[1.55, 0.85, 0.85], hspace=0.26)

    ax_gantt = fig.add_subplot(gs[0])
    ax_mem = fig.add_subplot(gs[1], sharex=ax_gantt)
    ax_soc = fig.add_subplot(gs[2], sharex=ax_gantt)

    # Eclipse shaded intervals across all panels
    eclipses = [(36, 54), (98, 114)]
    for ax in (ax_gantt, ax_mem, ax_soc):
        for e0, e1 in eclipses:
            ax.axvspan(e0, e1, color="#CBD5E1", alpha=0.25, zorder=0)

    sats = ["AEOS-01", "AEOS-02", "AEOS-03"]
    y_pos = [2, 1, 0]

    # (sat_idx, vtw_start, vtw_end, exec_start, exec_dur, kind, label)
    tasks = [
        (0, 4, 16, 5.5, 8.0, "img", "T01 (+14°)"),
        (0, 15, 27, 16.5, 8.0, "img", "T04 (-19°)"),
        (0, 28, 42, 30.0, 9.5, "dl", "GS-Kashi"),
        (0, 55, 69, 57.0, 8.5, "img", "T09 (+8°)"),
        (0, 71, 84, 73.0, 8.5, "img", "T12 (-22°)"),
        (0, 88, 103, 90.0, 10.5, "dl", "GS-Sanya"),
        (1, 9, 23, 11.0, 8.5, "img", "T02 (-11°)"),
        (1, 25, 38, 27.0, 8.5, "img", "T05 (+24°)"),
        (1, 43, 58, 45.0, 10.5, "ttc", "TT&C-Xi'an"),
        (1, 62, 77, 64.0, 8.5, "img", "T10 (+17°)"),
        (1, 80, 96, 82.0, 11.0, "dl", "GS-Miyun"),
        (2, 3, 16, 5.0, 8.0, "img", "T03 (+6°)"),
        (2, 20, 35, 22.0, 10.0, "dl", "GS-Miyun"),
        (2, 49, 63, 51.0, 8.5, "img", "T07 (-15°)"),
        (2, 66, 80, 68.0, 8.5, "img", "T11 (+21°)"),
        (2, 100, 116, 102.0, 11.0, "ttc", "TT&C-Kashi"),
    ]

    kind_colors = {
        "img": SERIES_COLORS[0],
        "dl": SERIES_COLORS[2],
        "ttc": SERIES_COLORS[1],
    }

    prev_end_by_sat = {}
    for s_idx, v0, v1, t0, dur, kind, tag in tasks:
        y = y_pos[s_idx]
        # Candidate VTW hollow dashed box
        vtw_rect = mpatches.Rectangle(
            (v0, y - 0.31), v1 - v0, 0.62,
            linewidth=0.75, linestyle="--", edgecolor="#94A3B8", facecolor="none", zorder=2
        )
        ax_gantt.add_patch(vtw_rect)

        # Slew transition bar between consecutive tasks
        if s_idx in prev_end_by_sat and (t0 - prev_end_by_sat[s_idx]) <= 5.5:
            p_end = prev_end_by_sat[s_idx]
            slew_rect = mpatches.Rectangle(
                (p_end, y - 0.11), t0 - p_end, 0.22,
                linewidth=0.5, edgecolor="#64748B", facecolor="#CBD5E1", hatch="///", zorder=3
            )
            ax_gantt.add_patch(slew_rect)

        col = kind_colors[kind]
        exec_rect = mpatches.Rectangle(
            (t0, y - 0.26), dur, 0.52,
            linewidth=0.9, edgecolor=col, facecolor=col, alpha=0.86, zorder=4
        )
        ax_gantt.add_patch(exec_rect)
        ax_gantt.text(
            t0 + dur * 0.5, y, tag, color="white", fontsize=5.9, fontweight="bold",
            ha="center", va="center", zorder=5
        )
        prev_end_by_sat[s_idx] = t0 + dur

    ax_gantt.set_yticks(y_pos)
    ax_gantt.set_yticklabels(sats, fontweight="bold")
    ax_gantt.set_ylim(-0.55, 2.65)
    ax_gantt.set_xlim(0, 120)
    ax_gantt.set_ylabel("Spacecraft")
    ax_gantt.set_title("Coupled Observation, Attitude Slew & Ground-Station Contact Schedule", pad=6, fontweight="bold")
    ax_gantt.grid(True, axis="x", linestyle=":", color="#CBD5E1")

    legend_handles = [
        mpatches.Patch(facecolor=kind_colors["img"], edgecolor=kind_colors["img"], alpha=0.86, label="Agile Imaging"),
        mpatches.Patch(facecolor=kind_colors["dl"], edgecolor=kind_colors["dl"], alpha=0.86, label="Ka-Band Downlink"),
        mpatches.Patch(facecolor=kind_colors["ttc"], edgecolor=kind_colors["ttc"], alpha=0.86, label="TT&C Contact"),
        mpatches.Patch(facecolor="none", edgecolor="#94A3B8", linestyle="--", label="Candidate VTW"),
        mpatches.Patch(facecolor="#CBD5E1", alpha=0.35, label="Eclipse Zone"),
    ]
    ax_gantt.legend(handles=legend_handles, loc="upper center", ncol=5, frameon=False, fontsize=6.2, bbox_to_anchor=(0.5, 1.02))
    despine(ax_gantt)
    add_panel_label(ax_gantt, "a", case=label_case, x=-0.08, y=1.05)

    # --- Panel (b): Onboard SSR Memory Sawtooth Dynamics ---
    t = np.linspace(0, 120, 481)
    for s_idx, s_name, col, ls in [
        (0, "AEOS-01", SERIES_COLORS[0], "-"),
        (1, "AEOS-02", SERIES_COLORS[1], "--"),
        (2, "AEOS-03", SERIES_COLORS[2], "-."),
    ]:
        mem = np.zeros_like(t)
        val = 18.0 + s_idx * 8.0
        for k_i, tk in enumerate(t):
            rate = 0.0
            for ts_i, _, _, t0, dur, kind, _ in tasks:
                if ts_i == s_idx and t0 <= tk <= (t0 + dur):
                    rate = 4.2 if kind == "img" else (-5.6 if kind == "dl" else -1.2)
            val = np.clip(val + rate * 0.25, 4.0, 96.0)
            mem[k_i] = val
        ax_mem.plot(t, mem, linestyle=ls, color=col, label=s_name)

    ax_mem.axhline(92.0, color="#C53030", linestyle=":", linewidth=0.95, label="SSR Cap (92 GB)")
    ax_mem.set_ylabel("SSR Memory (GB)")
    ax_mem.set_ylim(0, 122)
    ax_mem.grid(True, linestyle=":", color="#E2E8F0")
    ax_mem.legend(loc="upper right", ncol=4, frameon=False, fontsize=6.1)
    despine(ax_mem)
    add_panel_label(ax_mem, "b", case=label_case, x=-0.08, y=1.04)

    # --- Panel (c): Battery State-of-Charge (SoC) Dynamics ---
    for s_idx, s_name, col, ls in [
        (0, "AEOS-01", SERIES_COLORS[0], "-"),
        (1, "AEOS-02", SERIES_COLORS[1], "--"),
        (2, "AEOS-03", SERIES_COLORS[2], "-."),
    ]:
        soc = np.zeros_like(t)
        val = 88.0 - s_idx * 3.0
        for k_i, tk in enumerate(t):
            in_ecl = any(e0 <= tk <= e1 for e0, e1 in eclipses)
            solar_in = 0.0 if in_ecl else 0.72
            load = 0.18
            for ts_i, _, _, t0, dur, kind, _ in tasks:
                if ts_i == s_idx and t0 <= tk <= (t0 + dur):
                    load += 1.35 if kind == "img" else 1.05
            val = np.clip(val + (solar_in - load) * 0.25, 38.0, 99.0)
            soc[k_i] = val
        ax_soc.plot(t, soc, linestyle=ls, color=col, label=s_name)

    ax_soc.axhline(40.0, color="#C53030", linestyle=":", linewidth=0.95, label="Min DoD Floor (40%)")
    ax_soc.set_ylabel("Battery SoC (%)")
    ax_soc.set_xlabel("Mission Planning Horizon (min)")
    ax_soc.set_ylim(30, 105)
    ax_soc.grid(True, linestyle=":", color="#E2E8F0")
    ax_soc.legend(loc="lower left", ncol=4, frameon=False, fontsize=6.1)
    despine(ax_soc)
    add_panel_label(ax_soc, "c", case=label_case, x=-0.08, y=1.04)

    plt.setp(ax_gantt.get_xticklabels(), visible=False)
    plt.setp(ax_mem.get_xticklabels(), visible=False)

    return save_publication_figure(fig, out_stem)
