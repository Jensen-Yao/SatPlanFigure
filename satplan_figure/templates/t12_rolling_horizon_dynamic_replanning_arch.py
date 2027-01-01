"""Template 12: Event-Triggered Rolling-Horizon Dynamic Satellite Replanning Architecture.

Pure editable vector framework built on `diagram_engine.render_swimlane_architecture`
so text-only coding agents (e.g., DeepSeek-Flash in Codex) can customize layers/modules
via a plain Python list without coordinate collisions.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

from .diagram_engine import render_swimlane_architecture

TEMPLATE_META = {
    "id": "tpl_12_rolling_horizon_dynamic_replanning_arch",
    "name": "t12_rolling_horizon_dynamic_replanning_arch",
    "title": "Event-Triggered Rolling-Horizon Dynamic Satellite Replanning Architecture",
    "caption": (
        "Closed-loop dynamic mission replanning framework coupling periodic rolling-horizon windows "
        "with asynchronous emergency task arrivals and onboard cloud-cover telemetry triggers. "
        "Frozen execution prefixes preserve telecommand stability while conflict-aware local repair "
        "incrementally updates uncommitted observation and downlink slots."
    ),
    "topics": ["sat-mission-planning", "grid-heatmap-planning", "alns-algorithms", "resource-scheduling"],
    "figure_type": "algorithm-framework",
    "profile": "ieee-taes",
}

DEFAULT_LAYERS = [
    {
        "badge": "I. Exogenous Events\n& Cloud Telemetry",
        "bg": "#FEF2F2",
        "ec": "#C53030",
        "modules": [
            ("Emergency Task Stream", "Disaster / Moving ROI Arrival $(t_a, w_i)$"),
            ("Onboard Cloud Sensor", "Real-Time Cloud Mask Update $\\kappa(g,t)$"),
            ("Payload / Link Anomaly", "SSR Quota or ISL Outage Alert"),
        ],
    },
    {
        "badge": "II. Rolling Window\nState Partition",
        "bg": "#F0F7FF",
        "ec": "#1E40AF",
        "modules": [
            ("Frozen Prefix $[t_0, t_0+\\Delta_f)$", "Locked Telecommands & Slewing"),
            ("Active Horizon $[t_0+\\Delta_f, t_0+H)$", "Editable VTWs & Residual Heat"),
            ("Lookahead Tail $[t_0+H, T]$", "Terminal SSR & SoC Boundary Value"),
        ],
    },
    {
        "badge": "III. Incremental\nRepair Optimizer",
        "bg": "#FFFBEB",
        "ec": "#B45309",
        "modules": [
            ("Conflict & Cloud Pruning", "Drop Cloud-Occluded / Violated Strips"),
            ("Fast Regret-ALNS Repair", "Warm-Start Destroy & Priority Insert"),
            ("Stability Regularizer", "Minimize $\\Delta S$ Perturbation Penalty"),
        ],
    },
    {
        "badge": "IV. Delta Uplink &\nConstellation Sync",
        "bg": "#F0FDF4",
        "ec": "#1D7874",
        "modules": [
            ("Differential TT&C Patch", "Uplink Modified Task Delta Only"),
            ("ISL Relay Re-Routing", "Update Ka/Laser Downlink Path"),
            ("Horizon Shift $t_0 \\leftarrow t_0 + \\delta$", "Commit Prefix & Advance State"),
        ],
    },
]


def render(out_stem: Path, profile_id: str = "ieee-taes", layers=None) -> Dict[str, Path]:
    return render_swimlane_architecture(
        layers or DEFAULT_LAYERS,
        out_stem,
        profile_id=profile_id,
        feedback_label="Advance Rolling Window & Telemetry Sync",
        aspect=0.53,
    )
