"""Satellite footprints, conflicts and spatial repair."""
from copy import deepcopy
from pathlib import Path

from ._mission_data import DEFAULT, GUIDE, Instance

TEMPLATE_META = {
    "id": "tpl_36_satellite_strip_repair",
    "name": "t36_satellite_strip_repair",
    "title": "Satellite footprints, conflicts and spatial repair",
    "caption": "A projected imaging footprint and six time windows explain how a destroy and repair move changes unique weighted coverage.",
    "topics": ["sat-mission-planning","grid-heatmap-planning","alns-algorithms","resource-scheduling"],
    "figure_type": "algorithm-framework",
    "profile": "nature-science",
}
DEFAULT_PARAMS = deepcopy(DEFAULT)
PARAM_GUIDE = dict(GUIDE)
DESIGN = {
    "rows": [
        [
            "footprint",
            "windows"
        ],
        [
            "repair"
        ]
    ],
    "focus": "B",
    "contrast": "D",
    "titles": {
        "footprint": "Observation geometry",
        "windows": "Imaging windows and slew constraints",
        "repair": "Spatial effect of one ALNS repair step"
    },
    "caption": "A projected imaging footprint and six time windows explain how a destroy and repair move changes unique weighted coverage."
}


def render(out_stem: Path, profile_id="nature-science", *, params=None):
    from ..mission_plate import draw
    inst = Instance(params)
    design = deepcopy(DESIGN)
    design["focus"] = inst.moves[0][1]
    eligible = {k:v for k,v in inst.moves[1][0].items() if v is not None}
    design["contrast"] = max(eligible, key=lambda k: inst.value(k)-eligible[k])
    return draw(inst, design, out_stem, profile_id)
