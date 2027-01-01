"""Offline checks of the strip model, layout contract and exported evidence."""
import json
import unittest
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import numpy as np

from satplan_figure import mission_design, mission_plate
from satplan_figure.templates._mission_data import Instance


def layout():
    return dict(rows=[["windows", "overlap"], ["repair"]], focus="B", contrast="D",
                titles={"windows": "Observation windows", "overlap": "Marginal demand",
                        "repair": "One repair iteration"},
                caption="A synthetic assignment illustrating overlapping swaths.")


class MissionDataTests(unittest.TestCase):
    def test_six_tracks_and_exact_feasible_triples(self):
        inst = Instance()
        self.assertEqual(inst.heat.shape, (8, 8))
        self.assertEqual(inst.total, 275)
        self.assertEqual(inst.conflicts, ["AB", "DE"])
        self.assertEqual(set(inst.masks), set("ABCDEF"))
        # Reference footprints use sets of cell coordinates and explicit row starts.
        columns = {"A": [2, 3, 4, 5], "B": [6, 5, 4, 3], "C": [4, 3, 2, 1],
                   "D": [4, 5, 6, 7], "E": [8, 7, 6, 5], "F": [0, 1, 2, 3]}
        coverage = {}
        for name, offsets in columns.items():
            coverage[name] = {(row, col) for row in range(8)
                              for col in (offsets[row//2], offsets[row//2]+1) if col < 8}
            self.assertEqual(set(zip(*inst.masks[name].nonzero())), coverage[name])
        expected = []
        for triple in combinations("ABCDEF", 3):
            feasible = not ({"A", "B"} <= set(triple) or {"D", "E"} <= set(triple))
            self.assertEqual(inst.feasible(triple), feasible)
            if feasible:
                cells = set.union(*(coverage[key] for key in triple))
                expected.append((sum(inst.heat[pos] for pos in cells), "".join(triple)))
        self.assertEqual(len(expected), 12)
        self.assertEqual(inst.trials, sorted(expected, key=lambda z: (-z[0], z[1])))
        self.assertEqual(inst.trials[:2], [(221, "BCE"), (220, "ADF")])

    def test_repair_scores_and_credit(self):
        inst = Instance()
        ev = inst.evidence()
        self.assertEqual(inst.states, ["ACD", "C", "BC", "BCE"])
        self.assertEqual([(s["covered"], s["value"], s["duplicate_credit"]) for s in ev["states"]],
                         [(38, 202, 48), (16, 74, 0), (32, 171, 0), (42, 221, 0)])
        self.assertEqual(inst.moves[1], ({"A": None, "D": 25, "E": 50, "F": 21}, "E"))
        self.assertEqual(inst.value("D") - inst.gain("BC", "D"), 64)
        self.assertEqual((ev["change"], ev["accepted"]), (19, "BCE"))
        np.testing.assert_allclose(inst.after, [4.4, 2, 4, 2.05])
        self.assertAlmostEqual(sum(ev["probability_after"]), 1)
        # Unused operators keep their previous weight even at a reaction of one.
        np.testing.assert_array_equal(Instance({"reaction": 1, "scores": [0]*4}).after, [0, 0, 4, 0])
        # With uniform demand the greedy repair no longer attains the exact optimum.
        flat = Instance({"heat": [[1]*8 for _ in range(8)]})
        self.assertEqual(flat.trials[0], (46, "ADF"))
        self.assertLess(flat.value(flat.chosen), 46)

    def test_bounds_and_feasibility(self):
        self.assertTrue(Instance().feasible("BC"))  # B ends at 7, C starts at 8.
        self.assertFalse(Instance({"slew": 1.1, "initial": "ACF", "remove": "CF"}).feasible("BC"))
        bad = [
            {"heat": [[1]*7]*8}, {"heat": [[0]*8]*8}, {"starts": [0]*5},
            {"starts": [0, 3, 8, 12, 21, 15]}, {"durations": [4, 4, 0, 4, 3, 4]},
            {"slew": -1}, {"strip_width": 1.5}, {"strip_width": 4},
            {"tracks": [[0, 2]]*6}, {"tracks": [[1, -5]]*6},
            {"initial": "ABC"}, {"initial": "DAC"}, {"initial": "ACC"},
            {"remove": "AB"}, {"remove": "AA"}, {"weights": [1, 0, 1, 1]},
            {"scores": [0, 0, 1, 0]}, {"reaction": float("nan")},
            {"reaction": 1, "scores": [0]*4, "uses": [1]*4}, {"extra": None},
        ]
        for params in bad:
            with self.subTest(params=params), self.assertRaises(ValueError):
                Instance(params)


class MissionDesignTests(unittest.TestCase):
    def test_layout_constraints(self):
        inst, spec = Instance(), layout()
        self.assertEqual(mission_design.validate(spec, inst), spec)
        self.assertEqual(set(mission_design.PANELS), set(mission_plate.PANELS))
        for rows in [[], [["windows"]], [["windows", "tracks"]], [["repair", "tracks"]],
                     [["repair"], ["repair"]], [["foreign"]], [["tracks"]]*4]:
            titles = {name: name for row in rows for name in row}
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                mission_design.validate(dict(spec, rows=rows, titles=titles), inst)
        for change in [dict(focus="Z"), dict(contrast="A"), dict(contrast="C"), dict(titles={}),
                       dict(titles=dict(spec["titles"], repair="x"*39)), dict(caption="x"*851),
                       dict(caption="bad\ncaption"), dict(heat=0)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                mission_design.validate(dict(spec, **change), inst)

    def test_model_retry_and_export_without_network(self):
        inst, spec = Instance(), layout()
        ask = Mock(side_effect=[json.dumps(dict(spec, contrast="A")), json.dumps(spec)])
        with TemporaryDirectory() as folder, patch.object(mission_design, "ROOT", Path(folder)):
            catalog = Path(folder)/"data/catalog.json"
            catalog.parent.mkdir()
            catalog.write_text('{"figures":[{"id":"ref","caption":"Example"}]}', encoding="utf8")
            result = mission_design.design("Explain repair", inst, references=["ref"], ask=ask)
            self.assertEqual(result, spec)
            self.assertEqual(ask.call_count, 2)
            self.assertIn("Example", ask.call_args_list[0].args[0])
            self.assertIn("Correct this validation error", ask.call_args.args[0])
            with self.assertRaises(ValueError):
                mission_design.design("Invalid response", inst, ask=lambda _: "invalid JSON")
            stem = Path(folder)/"figure"
            output = mission_plate.export(inst, result, stem)
            self.assertTrue(Path(output["pdf"]).is_file())
            doc = json.loads(stem.with_suffix(".json").read_bytes())
            self.assertEqual(doc["design"], spec)
            self.assertEqual(doc["input"], inst.input)
            self.assertEqual(doc["calculations"], json.loads(json.dumps(inst.evidence())))
