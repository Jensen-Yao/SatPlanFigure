"""Automated verification suite for SatPlanFigure v3."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from satplan_figure.critic import audit_figure
from satplan_figure.harvester.journal_whitelist import match_journal
from satplan_figure.harvester.quality_gate import evaluate_paper_relevance
from satplan_figure.harvester.structural_gate import evaluate_figure_structure_and_quality
from satplan_figure.taxonomy import FIGURE_TYPES, JOURNAL_TIERS, TOPICS
from satplan_figure.templates import list_templates


class SatPlanFigureTestSuite(unittest.TestCase):
    def test_whitelist_strictness(self) -> None:
        self.assertIsNotNone(match_journal("Nature Communications"))
        self.assertEqual(match_journal("Nature Communications")[1], "nature-science")
        self.assertEqual(match_journal("IEEE Transactions on Aerospace and Electronic Systems")[1], "cas-1-top")
        self.assertEqual(match_journal("European Journal of Operational Research")[1], "cas-1-top")
        self.assertEqual(match_journal("Computers & Operations Research")[1], "cas-1")
        self.assertIn("ccf-a-arch", JOURNAL_TIERS)
        self.assertIsNone(match_journal("Sensors (Basel, Switzerland)"))
        self.assertIsNone(match_journal("Journal of Predatory Science"))

    def test_domain_relevance_gate(self) -> None:
        good = evaluate_paper_relevance(
            "Adaptive Large Neighborhood Search for Agile Earth Observation Satellite Mission Planning with Time Windows",
            "We formulate a mixed-integer linear program and design destroy and repair operators for strip coverage.",
        )
        self.assertTrue(good.passed)
        self.assertIn("alns-algorithms", good.topics)

        bad_med = evaluate_paper_relevance(
            "Optimization of clinical trial patient scheduling for cancer therapy",
            "A heuristic scheduling model for oncology patients.",
        )
        self.assertFalse(bad_med.passed)

    def test_v3_structural_gate_rejects_neon_grouped_barchart_even_with_orbit_keywords(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            neon_bar_png = Path(tmp) / "neon_grouped_bar.png"
            fig, ax = plt.subplots(figsize=(8, 4), dpi=160)
            x = np.arange(12)
            w = 0.18
            ax.bar(x - 1.5 * w, np.full(12, 5), width=w, color="#FF00FF", label="Minimum observed")
            ax.bar(x - 0.5 * w, np.full(12, 11), width=w, color="#00FFFF", label="Maximum observed")
            ax.bar(x + 0.5 * w, np.full(12, 9), width=w, color="#FF0000", label="Average observed")
            ax.bar(x + 1.5 * w, np.full(12, 8.5), width=w, color="#0000FF", label="Average valid")
            ax.set_ylabel("Number of GPS satellites")
            ax.set_xlabel("LEO satellites")
            ax.legend()
            fig.savefig(str(neon_bar_png), bbox_inches="tight", facecolor="white")
            plt.close(fig)

            rep_neon = evaluate_figure_structure_and_quality(
                neon_bar_png,
                caption="Figure 2. Number of GPS satellites tracked by 12 LEO satellites in constellation topology.",
                paper_title="High-precision GPS orbit determination with LEO satellites",
            )
            self.assertFalse(rep_neon.passed, f"Neon grouped bar chart MUST be rejected, got: {rep_neon}")

        arch_png = PROJECT_ROOT / "docs" / "figures" / "tpl_09_grid_heatmap_system_architecture.png"
        rep_arch = evaluate_figure_structure_and_quality(
            arch_png,
            caption="Figure 1. Overall four-layer system architecture for grid-heatmap satellite mission planning.",
            paper_title="Grid-Heatmap Satellite Planning",
        )
        self.assertTrue(rep_arch.passed, f"Architecture schematic should pass, got: {rep_arch}")
        self.assertTrue(rep_arch.is_structural)

    def test_ten_topics_and_twentyeight_templates_pass_critic(self) -> None:
        self.assertEqual(len(TOPICS), 10)
        self.assertEqual(len(FIGURE_TYPES), 5)
        tpls = list_templates()
        self.assertEqual(len(tpls), 28)
        figs_dir = PROJECT_ROOT / "docs" / "figures"
        for meta in tpls:
            png_p = figs_dir / f"{meta['id']}.png"
            pdf_p = figs_dir / f"{meta['id']}.pdf"
            self.assertTrue(png_p.exists(), f"Missing rendered PNG for {meta['id']}")
            self.assertTrue(pdf_p.exists(), f"Missing rendered PDF for {meta['id']}")
            rep = audit_figure(png_path=png_p, pdf_path=pdf_p, profile_id=meta["profile"], columns="double")
            self.assertTrue(rep.passed, f"Template {meta['id']} failed Critic: {rep.issues}")

    def test_cli_search_json_blueprint_and_corpus_scale(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "satplan_figure", "search", "ALNS", "--limit", "5", "--json"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertGreaterEqual(len(data), 1)
        self.assertIn("local_image_path", data[0])
        self.assertIn("text_blueprint", data[0])
        self.assertGreaterEqual(len(data[0]["text_blueprint"]["recommended_templates"]), 1)

        cat_path = PROJECT_ROOT / "docs" / "data" / "catalog.json"
        if cat_path.exists():
            cat = json.loads(cat_path.read_text(encoding="utf-8"))
            self.assertGreaterEqual(cat["stats"]["total_figures"], 3000)
            self.assertGreaterEqual(cat["stats"]["verified_templates"], 28)
            self.assertGreaterEqual(cat["stats"]["structural_percentage"], 90.0)


if __name__ == "__main__":
    unittest.main()
