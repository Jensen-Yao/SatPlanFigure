"""Template 17: Multi-Objective Memetic NSGA-III & Critical-Path Local Search Architecture.

Pure editable vector evolutionary optimization framework for IEEE TEVC / Swarm & Evolutionary Computation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

from .diagram_engine import render_swimlane_architecture

TEMPLATE_META = {
    "id": "tpl_17_memetic_nsga3_pareto_framework",
    "name": "t17_memetic_nsga3_pareto_framework",
    "title": "Knowledge-Guided Multi-Objective Memetic NSGA-III Optimization Architecture",
    "caption": (
        "Multi-objective memetic evolutionary framework combining Das-Dennis reference-point non-dominated "
        "sorting (NSGA-III) with domain-specific critical-path local search for three-objective satellite "
        "mission profit, data latency, and onboard energy balancing."
    ),
    "topics": ["intelligent-optimization", "heuristic-algorithms", "sat-mission-planning", "resource-scheduling"],
    "figure_type": "algorithm-framework",
    "profile": "ieee-taes",
}

DEFAULT_LAYERS = [
    {
        "badge": "I. Hybrid Population\n& Reference Points",
        "bg": "#F0F7FF",
        "ec": "#1E40AF",
        "modules": [
            ("Two-Layer Encoding", "Task Permutation $\\pi$ + Sat/GS Mode $m$"),
            ("Heuristic Seeding (30%)", "Heat-Greedy + Earliest-Deadline Seeds"),
            ("Das-Dennis Hyperplane", "$H$ Structured Reference Vectors $Z^r$"),
        ],
    },
    {
        "badge": "II. Adaptive Genetic\nVariation Pool",
        "bg": "#FFFBEB",
        "ec": "#B45309",
        "modules": [
            ("Pareto Niche Mating", "Tournament by Rank & Niche Count $\\rho_j$"),
            ("POX / Strip Crossover", "Precedence-Preserving Block Exchange"),
            ("Adaptive Rate Mutation", "Window-Shift & Satellite Reassign"),
        ],
    },
    {
        "badge": "III. Memetic Critical\nPath Local Search",
        "bg": "#F0FDF4",
        "ec": "#1D7874",
        "modules": [
            ("Elite Front Filter", "Select Extreme & Knee Front-$F_1$ Solutions"),
            ("Disjunctive Critical Swap", "Compress Bottleneck Slew/Antenna Arcs"),
            ("Lamarckian Write-Back", "Repair SSR/SoC & Update Genotype"),
        ],
    },
    {
        "badge": "IV. Non-Dominated\nNiche Replacement",
        "bg": "#EEF2FF",
        "ec": "#3730A3",
        "modules": [
            ("Fast Non-Dominated Sort", "Partition $P_t \\cup Q_t \\to F_1, F_2, \\dots, F_l$"),
            ("Ideal-Point Normalization", "Perpendicular Distance to Ray $Z^r$"),
            ("Niche-Preserving Survival", "Fill $P_{t+1}$ & Output Knee Archive"),
        ],
    },
]


def render(out_stem: Path, profile_id: str = "ieee-taes", layers=None) -> Dict[str, Path]:
    return render_swimlane_architecture(
        layers or DEFAULT_LAYERS,
        out_stem,
        profile_id=profile_id,
        feedback_label="Next Generation $t \\leftarrow t+1$ Until Budget",
        aspect=0.53,
    )
