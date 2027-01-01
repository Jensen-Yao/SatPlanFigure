"""Imaged area versus captured demand."""
from copy import deepcopy
from pathlib import Path

from ._mission_data import DEFAULT, GUIDE, Instance

TEMPLATE_META = {
    "id": "tpl_38_swath_coverage_tradeoff",
    "name": "t38_swath_coverage_tradeoff",
    "title": "Imaged area versus captured demand",
    "caption": "All feasible schedules of three passes are compared with their distinct-cell count and demand. The atlas shows what each observation can cover.",
    "topics": ["grid-heatmap-planning","sat-mission-planning","operations-research"],
    "figure_type": "spatiotemporal-grid",
    "profile": "nature-science",
}
DEFAULT_PARAMS = deepcopy(DEFAULT)
PARAM_GUIDE = dict(GUIDE)
DESIGN = {
    "rows": [
        [
            "tracks"
        ],
        [
            "frontier",
            "cumulative"
        ]
    ],
    "focus": "B",
    "contrast": "D",
    "titles": {
        "tracks": "Six candidate swaths",
        "frontier": "Feasible schedules",
        "cumulative": "Coverage over time"
    },
    "caption": "All feasible schedules of three passes are compared with their distinct-cell count and demand. The atlas shows what each observation can cover."
}


def render(out_stem: Path, profile_id="nature-science", *, params=None):
    from ..mission_plate import draw
    inst = Instance(params)
    design = deepcopy(DESIGN)
    design["focus"] = inst.moves[0][1]
    eligible = {k:v for k,v in inst.moves[1][0].items() if v is not None}
    design["contrast"] = max(eligible, key=lambda k: inst.value(k)-eligible[k])
    return draw(inst, design, out_stem, profile_id)
