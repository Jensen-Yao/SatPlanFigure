"""Template 27: Ground Station Polar Azimuth-Elevation Skyplot & Multi-Beam Link Margin Panel.

Pure vector aerospace/navigation visibility geometry diagram for Satellite Navigation / IEEE TAES / GPS Solutions:
(a) Polar Azimuth–Elevation Skyplot of Simultaneous LEO/MEO Passes with Horizon Mask & Beam Handover Points
(b) Carrier-to-Noise Ratio ($C/N_0$) & Slant-Range Link Margin Evolution Across Active Pass Windows
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import numpy as np

from .style_kit import add_panel_label, apply_publication_style, save_publication_figure

TEMPLATE_META = {
    "id": "tpl_27_polar_azimuth_elevation_skyplot_visibility",
    "name": "t27_polar_azimuth_elevation_skyplot_visibility",
    "title": "Ground-Station Polar Azimuth–Elevation Skyplot & Ka-Band Link Margin Trajectory",
    "caption": (
        "Geometric visibility and RF link-budget scheduling profile at a polar ground TT&C station: "
        "(a) azimuth–elevation skyplot displaying four concurrent LEO/MEO satellite passes, the 15-degree "
        "terrain mask ring, and scheduled beam handover epochs; "
        "(b) time-varying slant-range $C/N_0$ margin and adaptive modulation coding (AMC) tier switching."
    ),
    "topics": ["ttc-rs-distribution", "constellation-networking", "sat-mission-planning", "imaging-downlink"],
    "figure_type": "spatiotemporal-grid",
    "profile": "ieee-taes",
}


def render(out_stem: Path, profile_id: str = "ieee-taes") -> Dict[str, Path]:
    width_in, _ = apply_publication_style(profile_id, columns="double")
    fig = plt.figure(figsize=(width_in, width_in * 0.41))
    ax1 = fig.add_subplot(1, 2, 1, projection="polar")
    ax2 = fig.add_subplot(1, 2, 2)
    plt.subplots_adjust(wspace=0.30)

    # Polar skyplot: radius r = 90 - elevation (zenith = 0 at center, horizon = 90 at outer rim)
    ax1.set_theta_zero_location("N")
    ax1.set_theta_direction(-1)
    ax1.set_rlim(0, 90)
    ax1.set_rticks([30, 60, 75, 90])
    ax1.set_yticklabels(["$60^\\circ$", "$30^\\circ$", "$15^\\circ$", "$0^\\circ$"], fontsize=5.8)

    # Shaded horizon mask ring (elevation < 15 deg -> r in [75, 90])
    theta_ring = np.linspace(0, 2 * np.pi, 180)
    ax1.fill_between(theta_ring, 75, 90, color="#CBD5E1", alpha=0.45, label="Mask ($<15^\\circ$)")

    tracks = [
        (np.deg2rad(np.linspace(330, 145, 50)), 90 - (18 + 62 * np.sin(np.linspace(0, np.pi, 50))), "#1E56A0", "LEO-01"),
        (np.deg2rad(np.linspace(45, 210, 50)), 90 - (12 + 54 * np.sin(np.linspace(0, np.pi, 50))), "#1D7874", "LEO-04"),
        (np.deg2rad(np.linspace(260, 75, 50)), 90 - (15 + 41 * np.sin(np.linspace(0, np.pi, 50))), "#C53030", "LEO-07"),
        (np.deg2rad(np.linspace(110, 165, 50)), 90 - (42 + 25 * np.sin(np.linspace(0, np.pi, 50))), "#B45309", "MEO-R2"),
    ]
    for az, r_el, col, lbl in tracks:
        ax1.plot(az, r_el, color=col, lw=1.5, label=lbl)
        ax1.scatter([az[0]], [r_el[0]], color=col, marker="o", s=16, zorder=5)
        ax1.scatter([az[-1]], [r_el[-1]], color=col, marker="^", s=22, zorder=5)
        ax1.scatter([az[24]], [r_el[24]], color="white", edgecolors=col, linewidths=1.2, s=26, zorder=6)

    ax1.set_title("Station Polar Visibility Skyplot", fontsize=7.4, fontweight="bold", pad=12)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.50, -0.10), ncol=3, frameon=True, fontsize=6.0)
    add_panel_label(ax1, "a", profile_id)

    # Panel b: Link Margin & AMC Tier Switching
    t = np.linspace(0, 16, 200)
    cn0_1 = 46.0 + 14.5 * np.sin(np.pi * np.clip(t / 12.0, 0, 1)) ** 1.3
    cn0_4 = 44.5 + 12.0 * np.sin(np.pi * np.clip((t - 3.5) / 11.5, 0, 1)) ** 1.3
    cn0_7 = 45.0 + 9.8 * np.sin(np.pi * np.clip((t - 5.0) / 10.5, 0, 1)) ** 1.2

    ax2.axhspan(55.0, 63.0, color="#F0FDF4", alpha=0.85, label="32APSK (3.2 Gbps)")
    ax2.axhspan(50.0, 55.0, color="#EFF6FF", alpha=0.85, label="16APSK (2.1 Gbps)")
    ax2.axhspan(45.5, 50.0, color="#FFFBEB", alpha=0.85, label="QPSK (1.0 Gbps)")
    ax2.axhline(45.5, color="#C53030", linestyle="--", lw=0.95, label="Lock Threshold")

    ax2.plot(t[t <= 12.0], cn0_1[t <= 12.0], color="#1E56A0", lw=1.5, label="LEO-01 $C/N_0$")
    m4 = (t >= 3.5) & (t <= 15.0)
    ax2.plot(t[m4], cn0_4[m4], color="#1D7874", lw=1.5, label="LEO-04 $C/N_0$")
    m7 = (t >= 5.0) & (t <= 15.5)
    ax2.plot(t[m7], cn0_7[m7], color="#C53030", lw=1.35, linestyle="-.", label="LEO-07 $C/N_0$")

    # Handover vertical marker
    ax2.axvline(8.2, color="#334155", linestyle=":", lw=1.1)
    ax2.text(8.35, 61.2, "Beam Handover\nLEO-01 $\\to$ LEO-04", fontsize=5.8, fontweight="bold", color="#334155")

    ax2.set_xlim(0, 16)
    ax2.set_ylim(44, 62.8)
    ax2.set_xlabel("Contact Pass Elapsed Time (min)")
    ax2.set_ylabel("Received $C/N_0$ (dB-Hz)")
    ax2.set_title("Slant-Range Link Margin & AMC Tiers", fontsize=7.4, fontweight="bold")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False, fontsize=6.1)
    add_panel_label(ax2, "b", profile_id)

    return save_publication_figure(fig, out_stem)
