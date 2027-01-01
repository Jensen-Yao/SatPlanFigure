"""Template 23: Onboard Edge AI Cloud-Tile Filtering, ROI Compression & Priority Downlink Pipeline.

Pure editable vector architecture schematic for Satellite Imaging-Downlink & Remote-Sensing Distribution.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

from .diagram_engine import render_swimlane_architecture

TEMPLATE_META = {
    "id": "tpl_23_onboard_edge_cloud_tile_filtering_flow",
    "name": "t23_onboard_edge_cloud_tile_filtering_flow",
    "title": "Onboard Edge Cloud-Tile Filtering & Priority-Queue Downlink Dispatching Pipeline",
    "caption": (
        "Onboard edge-computing and selective data downlink architecture for optical remote-sensing satellites. "
        "Raw push-broom swath streams undergo lightweight cloud/fog tile segmentation and ROI saliency scoring "
        "on onboard SoCs, discarding occluded tiles before SSR priority-queue scheduling and Ka/ISL transmission."
    ),
    "topics": ["imaging-downlink", "ttc-rs-distribution", "grid-heatmap-planning", "resource-scheduling"],
    "figure_type": "algorithm-framework",
    "profile": "nature-science",
}

DEFAULT_LAYERS = [
    {
        "badge": "I. Swath Capture\n& Tile Slicing",
        "bg": "#F0F7FF",
        "ec": "#1E40AF",
        "modules": [
            ("Push-Broom Raw Stream", "Multispectral Strip $12\\text{ Gbps}$ Inflow"),
            ("DGGS Geo-Tile Slicer", "Align $512\\times 512$ Tiles to Grid IDs"),
            ("Radiometric Calibration", "FPGA Real-Time Dark/Gain Correction"),
        ],
    },
    {
        "badge": "II. Onboard Edge\nCloud & ROI Filter",
        "bg": "#F0FDF4",
        "ec": "#1D7874",
        "modules": [
            ("Lightweight Cloud Mask", "Drop Tiles with Cloud Ratio $\\kappa_g > 0.75$"),
            ("Target Saliency Scorer", "Assign Utility $u_g = w_g (1-\\kappa_g)$"),
            ("Adaptive ROI Codec", "Lossless ROI + 8:1 Background Wavelet"),
        ],
    },
    {
        "badge": "III. Coupled SSR &\nDownlink Scheduler",
        "bg": "#FFFBEB",
        "ec": "#B45309",
        "modules": [
            ("Multi-Class SSR Queue", "Emergency $Q_1 >$ Hotspot $Q_2 >$ Archive $Q_3$"),
            ("Contact Knapsack MILP", "Match Tile Quotas to GS/ISL Bandwidth"),
            ("Memory Eviction Guard", "Preempt Lowest-$u_g$ Tiles near $M_{\\max}$"),
        ],
    },
    {
        "badge": "IV. Space-Ground\nRS Distribution",
        "bg": "#FEF2F2",
        "ec": "#C53030",
        "modules": [
            ("Direct Ka Ground Dump", "ACM Rate Adaptation by Elevation $\\theta(t)$"),
            ("Optical ISL Relay Hop", "Forward Urgent $Q_1$ via Visible Relay"),
            ("Grid Heatmap Ack", "Clear Fulfilled Grid Demand $H(x,y)$"),
        ],
    },
]


def render(out_stem: Path, profile_id: str = "nature-science", layers=None) -> Dict[str, Path]:
    return render_swimlane_architecture(
        layers or DEFAULT_LAYERS,
        out_stem,
        profile_id=profile_id,
        feedback_label="Update Residual Grid Demand",
        aspect=0.53,
    )
