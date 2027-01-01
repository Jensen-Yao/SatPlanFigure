"""Check the gallery, admission logic and CLI against the actual delivered assets."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
import fitz
import cv2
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
from satplan_figure.harvester.structural_gate import aligned_columns, SYNTHETIC
from satplan_figure.harvester.admission import validate_item
from satplan_figure.taxonomy import FIGURE_TYPES, JOURNAL_TIERS, TOPICS, classify_topics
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

    def test_topics_and_all_registered_templates_pass_critic(self) -> None:
        self.assertEqual(len(TOPICS), 10)
        self.assertEqual(len(FIGURE_TYPES), 5)
        tpls = list_templates()
        self.assertEqual(len(tpls), 38)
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
            self.assertEqual(cat["stats"]["total_figures"], len(cat["figures"]))
            self.assertEqual(cat["stats"]["verified_templates"], len(list_templates()))
            self.assertGreaterEqual(cat["stats"]["journal_figures"], 200)

    def test_catalog_sources_exclusions_and_integrity(self):
        data = PROJECT_ROOT / "data"
        manifest = json.loads((data/"curation_v4.json").read_bytes())
        candidates = json.loads((data/"harvested_raw.json").read_bytes())
        cat = json.loads((PROJECT_ROOT/"docs/data/catalog.json").read_bytes())
        removed = set(manifest["removed"])
        current = {a["id"] for a in candidates}
        self.assertIn("ar5_2612_13129_f7", removed)
        self.assertFalse(current.intersection(removed))
        self.assertTrue(set(manifest["new"]).issubset(current))
        self.assertEqual(len(current),len(candidates))
        self.assertEqual(len(current),cat["stats"]["real_figures"])
        self.assertEqual(cat["stats"]["journal_figures"],sum(
            a["journal_tier"] not in {"arxiv-or-sat","ccf-a-arch"} for a in candidates))
        for a in candidates:
            validate_item(a, PROJECT_ROOT/"docs", removed)
            if a["id"] in manifest["new"]:
                self.assertTrue(a.get("doi") and a.get("license_url") and a.get("source_image_url"),a["id"])
                self.assertNotIn(a["journal_tier"], {"arxiv-or-sat","ccf-a-arch"})
        ids = {a["id"] for a in cat["figures"]}
        self.assertEqual(ids, {p.stem for p in (PROJECT_ROOT/"docs/figures").glob("*.webp")})
        with closing(sqlite3.connect((data/"satplan_figures.sqlite").as_uri()+"?mode=ro", uri=True)) as con:
            self.assertEqual(ids,{r[0] for r in con.execute("select id from figures")})
            self.assertEqual(ids,{r[0] for r in con.execute("select id from figures_fts")})
        topics = {a["id"]:a["topics"] for a in candidates}
        self.assertIn("alns-algorithms",topics["paper_2412_09090_f2"])
        self.assertIn("sat-mission-planning",topics["paper_2206_10178_f5"])
        self.assertIn("grid-heatmap-planning",topics["pasp_adcfc6_f3"])

    def test_review_batch_visibility_and_provenance(self):
        data = PROJECT_ROOT / "data"
        added = json.loads((data/"curation_v5.json").read_bytes())
        refs = json.loads((data/"harvested_raw.json").read_bytes())
        recent = set(added["ids"])
        self.assertEqual(len(recent),added["added_figures"])
        self.assertFalse(recent.intersection(added["upgraded_ids"]))
        self.assertEqual(len(refs),added["prior_figures"]+len(recent))
        rejected = set(json.loads((data/"review_exclusions.json").read_bytes())["ids"])
        self.assertFalse({r["id"] for r in refs}.intersection(rejected))
        catalog = json.loads((PROJECT_ROOT/"docs/data/catalog.json").read_bytes())
        self.assertEqual({r["id"] for r in catalog["figures"] if r.get("new_reference")},recent)
        self.assertTrue(any(r.get("alns_evidence")=="caption" for r in refs))
        for row in refs:
            if row["id"] in recent:
                self.assertTrue(all(row.get(k) for k in ("doi","authors","license_url","source_image_url",
                                                         "source_sha256","preview_sha256","figure_label","layout_notes")))
                self.assertNotIn(row["journal_tier"],{"arxiv-or-sat","ccf-a-arch"})
            if "alns-algorithms" in row["topics"]:
                self.assertIn(row.get("alns_evidence"),{"paper","title","caption"})

    def test_reject_touching_bars_and_generic_labels(self):
        rgb = np.full((420, 690, 3),255,dtype=np.uint8)
        for i in range(4):
            for j,color in enumerate([(226,156,10),(4,148,115),(199,121,161)]):
                x = 14 + i*165 + j*43
                rgb[100+15*i-24*j:360,x:x+43] = color
        self.assertGreaterEqual(aligned_columns(cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)), 10)
        self.assertTrue(SYNTHETIC.search("Figure 4. Mission planning framework and orbital schematic for A Study"))
        self.assertNotIn("alns-algorithms",classify_topics("Local neighborhood search and VLNs"))
        self.assertIn("alns-algorithms",classify_topics("Adaptive Large Neighbourhood Search"))
        self.assertNotIn("grid-heatmap-planning",classify_topics("A confusion matrix heatmap"))

    def test_exact_id_and_unscored_reference_in_text_cli(self):
        from contextlib import redirect_stdout
        import io
        from unittest.mock import patch
        from satplan_figure.cli import main
        stream = io.StringIO()
        with redirect_stdout(stream), patch.object(sys, "argv", ["satplan-figure","search","--id","paper_2412_09090_f2"]):
            self.assertEqual(main(),0)
        self.assertIn("European Journal of Operational Research",stream.getvalue())
        with redirect_stdout(io.StringIO()) as stream, patch.object(sys,"argv",["satplan-figure","search","网格热力驱动规划","--limit","1","--journal-only","--json"]):
            self.assertEqual(main(),0)
        hit = json.loads(stream.getvalue())[0]
        self.assertEqual(hit["grid_evidence"],"heat-weighted")
        self.assertTrue(hit["text_blueprint"]["measured_layout"]["regions"])

    def test_new_critic_flags_crossing_and_missing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/"crossing.pdf"
            with fitz.open() as doc:
                page = doc.new_page()
                page.insert_text((100,100), "Observation windows", fontsize=14)
                page.draw_line((90,95),(280,95), width=1.0)
                doc.save(p)
            report = audit_figure(pdf_path=p, png_path=p.with_suffix(".png"))
            codes={v.code for v in report.issues}
            self.assertIn("POSSIBLE_STROKE_THROUGH_LABEL",codes)
            self.assertIn("FILE_NOT_FOUND",codes)
            self.assertFalse(report.passed)


if __name__ == "__main__":
    unittest.main()
