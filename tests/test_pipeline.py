"""Automated verification suite for SatPlanFigure."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from satplan_figure.critic import audit_figure
from satplan_figure.harvester.journal_whitelist import match_journal
from satplan_figure.harvester.quality_gate import evaluate_paper_relevance
from satplan_figure.taxonomy import FIGURE_TYPES, TOPICS
from satplan_figure.templates import list_templates


class SatPlanFigureTestSuite(unittest.TestCase):
    def test_whitelist_strictness(self) -> None:
        # Must admit whitelisted top journals
        self.assertIsNotNone(match_journal("Nature Communications"))
        self.assertEqual(match_journal("Nature Communications")[1], "nature-science")
        self.assertEqual(match_journal("IEEE Transactions on Aerospace and Electronic Systems")[1], "cas-1-top")
        self.assertEqual(match_journal("European Journal of Operational Research")[1], "cas-1-top")
        self.assertEqual(match_journal("Computers & Operations Research")[1], "cas-1")
        # Must reject non-whitelisted or lower-tier noisy venues
        self.assertIsNone(match_journal("Sensors (Basel, Switzerland)"))
        self.assertIsNone(match_journal("Journal of Predatory Science"))

    def test_domain_relevance_gate(self) -> None:
        good = evaluate_paper_relevance(
            "Adaptive Large Neighborhood Search for Agile Earth Observation Satellite Mission Planning with Time Windows",
            "We formulate a mixed-integer linear program and design destroy and repair operators for strip coverage.",
        )
        self.assertTrue(good.passed)
        self.assertIn("alns-algorithms", good.topics)

        # Off-topic medical paper must be vetoed even if it mentions scheduling/optimization
        bad_med = evaluate_paper_relevance(
            "Optimization of clinical trial patient scheduling for cancer therapy",
            "A heuristic scheduling model for oncology patients.",
        )
        self.assertFalse(bad_med.passed)

        # Pure remote sensing crop paper without planning/scheduling/networking must be rejected
        bad_rs = evaluate_paper_relevance(
            "Satellite estimation of chlorophyll concentration and leaf area index in wheat",
            "Remote sensing spectral indices for crop monitoring.",
        )
        self.assertFalse(bad_rs.passed)

    def test_ten_topics_and_eight_templates_pass_critic(self) -> None:
        self.assertEqual(len(TOPICS), 10)
        self.assertEqual(len(FIGURE_TYPES), 5)
        tpls = list_templates()
        self.assertEqual(len(tpls), 8)
        figs_dir = PROJECT_ROOT / "docs" / "figures"
        for meta in tpls:
            png_p = figs_dir / f"{meta['id']}.png"
            pdf_p = figs_dir / f"{meta['id']}.pdf"
            self.assertTrue(png_p.exists(), f"Missing rendered PNG for {meta['id']}")
            self.assertTrue(pdf_p.exists(), f"Missing rendered PDF for {meta['id']}")
            rep = audit_figure(png_path=png_p, pdf_path=pdf_p, profile_id=meta["profile"], columns="double")
            self.assertTrue(rep.passed, f"Template {meta['id']} failed Critic: {rep.issues}")

    def test_cli_search_json(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "satplan_figure", "search", "ALNS", "--limit", "3", "--json"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertGreaterEqual(len(data), 1)
        self.assertIn("local_image_path", data[0])


if __name__ == "__main__":
    unittest.main()
