"""Domain invariants and an offline model-to-PDF round trip."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import matplotlib.pyplot as plt
import numpy as np

from satplan_figure.planner import parse_plan, run_design
from satplan_figure.templates import (
    _mechanisms, get_template_parameters,
    t29_satellite_window_assignment as windows, t30_stereo_pass_geometry as stereo,
    t31_alns_destroy_repair_routes as routes, t32_alns_operator_credit as credit,
    t33_grid_heat_swath_gain as swaths, t34_grid_priority_refinement as tiles,
    t35_planning_feedback_architecture as framework,
)


def labels(module, **params):
    """Inspect actual labels before export without paying for seven raster encodings."""
    with patch.object(_mechanisms, "save", side_effect=lambda ax, _: ax):
        ax = module.render(Path("unused"), params=params)
    try:
        return [text.get_text() for text in ax.texts]
    finally:
        plt.close(ax.figure)


class DomainTests(unittest.TestCase):
    def test_window_buffer_and_stereo(self):
        tasks = dict(starts=[0, 1, 2, 3], durations=[1]*4, rewards=[6, 9, 6, 1])
        self.assertIn("Total reward   12", labels(windows, **tasks, slew=1))
        self.assertIn("Total reward   22", labels(windows, **tasks, slew=0))
        values = labels(stereo, angles=[-45, 45], altitude=550)
        self.assertTrue({"1100.0 km", "90°", "2.000"} <= set(values))

    def test_repair_and_unused_operator(self):
        points = np.array([[0, 0], [1, 0], [2, 1], [3, 0], [4, 0]])
        partial = [0, 2, 4]
        path, steps = routes._repair(points, partial, {1, 3})
        self.assertEqual(path, list(range(5)))
        self.assertAlmostEqual(routes._length(points, partial) + sum(s[3] for s in steps),
                               routes._length(points, path))
        probs = labels(credit, weights=[1]*4, uses=[0, 1, 2, 3], scores=[0, 2, 6, 12], reaction=1)
        self.assertEqual(probs[-4:], ["10.0%", "20.0%", "30.0%", "40.0%"])

    def test_no_double_credit_and_complete_partition(self):
        heat = np.arange(64).reshape(8, 8)
        passes, residual = swaths._passes(heat, 3, 3)
        self.assertEqual(sum(v for _, v in passes) + residual.sum(), heat.sum())
        self.assertTrue((residual[np.logical_or.reduce([mask for mask, _ in passes])] == 0).all())
        for limit in (0, 32, 64):
            leaves = tiles._partition(heat, limit)
            coverage = np.zeros_like(heat)
            for row, col, side, _ in leaves:
                coverage[row:row+side, col:col+side] += 1
            self.assertTrue((coverage == 1).all())
            self.assertEqual(sum(side**2 * mean for _, _, side, mean in leaves), heat.sum())

    def test_stage_order_and_rejections(self):
        stages = framework.DEFAULT_PARAMS["stages"]
        texts = labels(framework)
        titles = [s["title"] for s in stages]
        self.assertEqual([t for t in texts if t in titles], titles)
        self.assertIn(framework.DEFAULT_PARAMS["feedback"], texts)
        for module, params in [
            (windows, {"slew": float("nan")}), (stereo, {"angles": [10, 30]}),
            (routes, {"removed": [1, 1]}), (credit, {"uses": [0]*4}),
            (swaths, {"budget": 1.5}), (tiles, {"cloud": [[1.1]*8]*8}),
            (framework, {"feedback": "x"*46}), (framework, {"stages": stages[:3]}),
        ]:
            with self.subTest(template=module.__name__, params=params), self.assertRaises(ValueError):
                labels(module, **params)


class PlannerTests(unittest.TestCase):
    name = stereo.TEMPLATE_META["name"]

    def test_only_authorized_data_and_fields(self):
        data = get_template_parameters(self.name)["defaults"]
        plan = {"template": self.name, "params": data}
        self.assertEqual(parse_plan(json.dumps(plan), data), plan)
        for bad in [dict(plan, template="../other"), dict(plan, code="ignored"),
                    dict(plan, params=dict(data, path="other")), dict(plan, params={}),
                    dict(plan, params=dict(data, altitude=data["altitude"]+1))]:
            with self.subTest(plan=bad), self.assertRaises(ValueError):
                parse_plan(json.dumps(bad), data)
        with self.assertRaises(ValueError):
            parse_plan(json.dumps(plan), None)

    def test_offline_retry_and_rejected_output(self):
        data = {"altitude": 670, "angles": [-19, 24], "delay": 80}
        reply = json.dumps({"template": self.name, "params": data})
        with TemporaryDirectory() as folder:
            stem = Path(folder) / "offline"
            with self.assertRaises(ValueError):
                run_design("Stereo", data, stem, ask=lambda _: "{}", attempts=2)
            self.assertFalse(list(stem.parent.iterdir()))
            ask = Mock(side_effect=[reply.replace("670", "500"), reply])
            result = run_design("Stereo", data, stem, ask=ask)
            self.assertEqual(result["attempts"], 2)
            self.assertIn("Validation failed", ask.call_args.args[0])
            self.assertEqual(json.loads(stem.with_suffix(".params.json").read_bytes()), data)
            self.assertTrue(json.loads(stem.with_suffix(".plan.json").read_bytes())["audit_passed"])
            self.assertTrue(stem.with_suffix(".pdf").is_file())
