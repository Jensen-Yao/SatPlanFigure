"""Shared admission checks for the CLI, legacy batch pipeline and gallery builder."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

from .structural_gate import SYNTHETIC, evaluate_figure_structure_and_quality
from ..taxonomy import FIGURE_TYPES, JOURNAL_TIERS, TOPICS


def removed_ids(root: Path) -> set[str]:
    path = root / "data/curation_v4.json"
    blocked = set(json.loads(path.read_bytes())["removed"]) if path.is_file() else set()
    later = root / "data/review_exclusions.json"
    if later.is_file():
        blocked.update(json.loads(later.read_bytes())["ids"])
    return blocked


def validate_item(item: dict, docs: Path, blocked: set[str]) -> Path:
    """Validate metadata without deleting anything. Old automated scores never imply admission."""
    key = item["id"]
    if not re.fullmatch(r"[\w.-]+", key) or key.startswith("tpl_") or key in blocked:
        raise ValueError(f"Unsafe, reserved or excluded ID: {key}")
    path = (docs / item["image"]).resolve()
    if path.parent != (docs / "figures").resolve() or path.stem != key or not path.is_file():
        raise ValueError(f"Invalid or missing reference file: {key}")
    caption, title = item.get("caption","").strip(), item.get("title","").strip()
    if not caption or not title or SYNTHETIC.search(caption) or caption.removeprefix(item.get("figure_label", "")).strip(" .:") == title:
        raise ValueError(f"Missing or generated caption: {key}")
    if not item.get("topics") or set(item["topics"]) - TOPICS.keys():
        raise ValueError(f"Missing or unknown subject: {key}")
    if item.get("journal_tier") not in JOURNAL_TIERS or item["journal_tier"] == "template-verified":
        raise ValueError(f"Invalid source tier: {key}")
    if not item.get("paper_url", "").startswith(("http://", "https://")):
        raise ValueError(f"Missing paper link: {key}")
    if item.get("figure_type") not in FIGURE_TYPES or item["figure_type"] == "benchmark-pareto":
        raise ValueError(f"Not a structural reference: {key}")
    if item.get("preview_sha256") and hashlib.sha256(path.read_bytes()).hexdigest() != item["preview_sha256"]:
        raise ValueError(f"Image changed since review: {key}")
    return path


def assess_candidate(item, docs, blocked):
    """New candidates need both a source and structural evidence from their own pixels."""
    path = validate_item(item, docs, blocked)
    report = evaluate_figure_structure_and_quality(path, caption=item["caption"], paper_title=item["title"])
    if not report.passed:
        raise ValueError(report.reason)
    item.update(figure_type=report.figure_type, is_structural=report.is_structural,
                quality_score=report.score, review_version=4, visual_review="automated")
    return item
