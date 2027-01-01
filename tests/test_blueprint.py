"""Test measured geometry against known panels rather than catalog descriptions."""

import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
from PIL import Image

from satplan_figure.blueprint import analyze_layout


class LayoutTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "布局.png"

    def measure(self, pixels, figure_type="algorithm-framework"):
        Image.fromarray(pixels).save(self.path)
        result = analyze_layout(self.path, figure_type)
        json.dumps(result, allow_nan=False)
        return result

    def test_same_category_different_arrangements(self):
        im = np.full((240, 600, 3), 255, np.uint8)
        im[24:216, 30:270] = (20, 80, 160)
        im[24:216, 330:570] = (190, 70, 50)
        panels = self.measure(im)
        self.assertEqual(panels["regions"][0]["bbox"], [0.05, 0.1, 0.45, 0.9])
        self.assertEqual(panels["regions"][1]["bbox"], [0.55, 0.1, 0.95, 0.9])
        self.assertEqual(panels["gutters"], {"vertical": [[0.45, 0.55]], "horizontal": []})
        self.assertEqual(panels["whitespace_fraction"], 0.36)
        self.assertEqual(set(panels["palette"]), {"#1450A0", "#BE4632"})
        self.assertEqual(panels, self.measure(im))
        rows = self.measure(im.transpose(1, 0, 2))
        self.assertEqual(rows["gutters"], {"vertical": [], "horizontal": [[0.45, 0.55]]})
        self.assertNotEqual(panels["drawing_hint"], rows["drawing_hint"])

    def test_connected_frames_with_transparent_background(self):
        im = np.zeros((300, 650, 4), np.uint8)
        im[149:151, 30:620] = (0, 0, 0, 255)
        for x in (30, 240, 450):
            im[50:250, x:x+170] = (8, 55, 110, 255)
            im[55:245, x+5:x+165] = 0
            im[141:159, x+28:x+142] = (8, 55, 110, 255)
        measured = self.measure(im)
        self.assertEqual(measured["background"], "#FFFFFF")
        self.assertEqual(len(measured["regions"]), 3)
        # The shared connector produces one ink component, but each interior
        # must remain a distinct rectangular hypothesis.
        large = [b for b in measured["boxes"] if b[3] - b[1] > 0.5]
        self.assertEqual(len(large), 3)
        for a, b in measured["gutters"]["vertical"]:
            self.assertFalse(any(x < b and right > a for x, _, right, _ in large))

    def test_shared_schedule_axes_block_spurious_lane_cuts(self):
        im = np.full((440, 600, 3), 255, np.uint8)
        for top in (20, 240):
            im[top:top+180, 40:43] = 0
            im[top+177:top+180, 40:560] = 0
            for y in (top + 10, top + 100):
                im[y:y+55, 55:230] = (30, 95, 140)
                im[y:y+55, 350:530] = (20, 155, 120)
        result = self.measure(im, "schedule-gantt")
        self.assertEqual(len(result["regions"]), 2)
        self.assertEqual(result["gutters"]["vertical"], [])
        self.assertEqual(result["gutters"]["horizontal"], [[0.455, 0.545]])

    def test_missing_corrupt_blank_and_low_resolution(self):
        self.assertEqual(analyze_layout(self.path)["status"], "unavailable")
        self.path.write_bytes(b"invalid")
        self.assertEqual(analyze_layout(self.path)["confidence"], "none")
        im = np.full((32, 64, 3), 20, np.uint8)
        blank = self.measure(im)
        self.assertEqual(blank["status"], "blank")
        self.assertNotIn("boxes", blank)
        im[3:26, 9:42] = 240
        self.assertEqual(self.measure(im)["confidence"], "low")

    def test_real_swimlanes_and_heatmap(self):
        root = Path(__file__).resolve().parents[1] / "docs" / "figures"
        lanes = analyze_layout(root / "tpl_12_rolling_horizon_dynamic_replanning_arch.webp")
        grid = analyze_layout(root / "tpl_14_dggs_hexagonal_strip_decomposition.webp")
        self.assertEqual(len(lanes["gutters"]["horizontal"]), 3)
        self.assertGreaterEqual(len(lanes["boxes"]), 12)
        self.assertEqual(len(grid["gutters"]["vertical"]), 2)
        self.assertEqual(len(grid["regions"]), 3)
        self.assertNotEqual(lanes["palette"], grid["palette"])


if __name__ == "__main__":
    unittest.main()
