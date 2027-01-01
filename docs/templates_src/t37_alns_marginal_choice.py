"""ALNS alternatives under overlap and slew constraints."""
from copy import deepcopy
from pathlib import Path

from ._mission_data import DEFAULT, GUIDE, Instance

TEMPLATE_META = {
    "id": "tpl_37_alns_marginal_choice",
    "name": "t37_alns_marginal_choice",
    "title": "ALNS alternatives under overlap and slew constraints",
    "caption": "A branching repair graph shows excluded candidates, overlap penalties and cumulative demand of the incumbent and repaired schedules.",
    "topics": ["alns-algorithms","sat-mission-planning","grid-heatmap-planning","heuristic-algorithms"],
    "figure_type": "algorithm-framework",
    "profile": "nature-science",
}
DEFAULT_PARAMS = deepcopy(DEFAULT)
PARAM_GUIDE = dict(GUIDE)
DESIGN = {
    "rows": [
        [
            "choices"
        ],
        [
            "overlap",
            "cumulative"
        ]
    ],
    "focus": "B",
    "contrast": "D",
    "titles": {
        "choices": "Feasible repair moves",
        "overlap": "Overlap penalty",
        "cumulative": "Cumulative demand"
    },
    "caption": "A branching repair graph shows excluded candidates, overlap penalties and cumulative demand of the incumbent and repaired schedules."
}


def render(out_stem: Path, profile_id="nature-science", *, params=None):
    from ..mission_plate import draw
    inst = Instance(params)
    design = deepcopy(DESIGN)
    design["focus"] = inst.moves[0][1]
    eligible = {k:v for k,v in inst.moves[1][0].items() if v is not None}
    design["contrast"] = max(eligible, key=lambda k: inst.value(k)-eligible[k])
    return draw(inst, design, out_stem, profile_id)
