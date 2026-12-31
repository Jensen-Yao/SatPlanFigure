"""Three-tier content & visual quality gate for SatPlanFigure.

Strictly rejects off-topic papers, predatory/non-whitelisted venues, plain tables,
low-resolution thumbnails, pure dark satellite photos without analytical annotations,
and blurry scans.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
from PIL import Image

from ..taxonomy import classify_figure_type, classify_topics

NEGATIVE_PAPER_TERMS = [
    "cancer", "tumor", "tumour", "carcinoma", "patient", "clinical trial",
    "gene expression", "rna-seq", "single-cell", "protein folding", "alzheimer",
    "mouse model", "mice", "bacteria", "antibiotic", "covid-19", "vaccine",
    "galaxy cluster", "black hole", "exoplanet", "neutrino", "cosmology",
    "chlorophyll concentration", "leaf area index", "soil organic carbon",
    "crop yield prediction", "seismic waveform", "lithology",
]

CORE_SATELLITE_TERMS = [
    "satellite", "constellation", "earth observation", "aeos", "leo ", "orbit",
    "inter-satellite", "ground station", "tt&c", "downlink", "remote sensing",
    "swath", "spacecraft", "cube-sat", "cubesat",
]

CORE_PLANNING_OR_TERMS = [
    "mission planning", "task planning", "observation scheduling", "satellite scheduling",
    "downlink scheduling", "antenna scheduling", "ground station scheduling",
    "task scheduling", "resource scheduling", "resource allocation",
    "alns", "adaptive large neighborhood search", "large neighborhood search",
    "branch-and-price", "branch and price", "column generation", "benders",
    "mixed-integer", "milp", "vehicle routing", "vrp", "team orienteering",
    "orienteering problem", "job shop", "flexible job-shop", "disjunctive graph",
    "time window", "visible time window", "coverage optimization", "area target",
    "grid-based", "discrete global grid", "spatial heatmap", "strip planning",
    "attitude slew", "heuristic", "metaheuristic", "tabu search",
    "evolutionary algorithm", "multi-objective optimization", "nsga", "moea/d",
    "pareto", "hyper-heuristic", "combinatorial optimization", "routing",
]

HIGH_VALUE_CAPTION_CUES = [
    "framework", "architecture", "illustration", "schematic", "overview",
    "workflow", "flowchart", "gantt", "schedule", "time window", "timeline",
    "grid", "heatmap", "heat map", "coverage", "swath", "ground track",
    "constellation", "topology", "inter-satellite", "downlink", "ground station",
    "destroy", "repair", "operator", "alns", "neighborhood", "branch",
    "decomposition", "pareto", "convergence", "comparison", "gap", "distribution",
    "memory", "battery", "energy", "slew", "conflict", "graph", "routing",
]

BAD_CAPTION_PREFIXES = (
    "table ", "tab.", "algorithm ", "alg.", "supplementary table", "author ",
    "biography", "appendix table",
)


@dataclass
class PaperRelevanceResult:
    passed: bool
    score: int
    topics: List[str]
    reason: str


@dataclass
class ImageQualityResult:
    passed: bool
    score: float
    width: int
    height: int
    white_ratio: float
    colorfulness: float
    sharpness: float
    reason: str


def clean_caption(text: str) -> str:
    if not text:
        return ""
    s = re.sub(r"<[^>]+>", " ", text)
    s = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", s)
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def evaluate_paper_relevance(
    title: str,
    abstract: str = "",
    extra_threshold: int = 0,
) -> PaperRelevanceResult:
    """Gate 1: Strict domain relevance across the 10 target topics."""
    full_text = f"{title} {abstract}".lower()
    title_low = (title or "").lower()

    # Negative filter veto
    neg_hits = [term for term in NEGATIVE_PAPER_TERMS if term in full_text]
    if neg_hits:
        return PaperRelevanceResult(False, 0, [], f"Vetoed by off-topic terms: {neg_hits[:2]}")

    sat_hits = sum(2 if t in title_low else 1 for t in CORE_SATELLITE_TERMS if t in full_text)
    or_hits = sum(3 if t in title_low else 1 for t in CORE_PLANNING_OR_TERMS if t in full_text)

    # Reject pure remote-sensing observation papers without planning/scheduling/OR/networking
    has_planning_in_title_or_abs = any(t in full_text for t in CORE_PLANNING_OR_TERMS)
    has_constellation_net = any(
        t in full_text for t in ("inter-satellite", "constellation", "routing", "tt&c", "downlink", "handover")
    )
    if sat_hits > 0 and not (has_planning_in_title_or_abs or has_constellation_net):
        return PaperRelevanceResult(False, sat_hits, [], "Satellite paper lacks planning/scheduling/networking core")

    if sat_hits == 0 and or_hits < 4:
        return PaperRelevanceResult(False, or_hits, [], "Insufficient OR/scheduling topical depth")

    topics = classify_topics(f"{title} {title} {abstract}")
    if not topics:
        return PaperRelevanceResult(False, 0, [], "No target topic matched")

    # Dual-domain bonus (Satellite + OR/Scheduling/ALNS/Grid)
    dual_bonus = 4 if (sat_hits >= 2 and or_hits >= 2) else 0
    total_score = sat_hits + or_hits + dual_bonus
    min_required = 5 + extra_threshold

    if total_score < min_required:
        return PaperRelevanceResult(
            False, total_score, topics, f"Score {total_score} < required {min_required}"
        )

    return PaperRelevanceResult(True, total_score, topics[:4], "Passed domain relevance gate")


def evaluate_caption_quality(caption: str, paper_title: str = "") -> Tuple[bool, int, str, str]:
    """Gate 2: Caption quality & figure type classification.

    Returns (passed, score, figure_type, cleaned_caption).
    """
    cleaned = clean_caption(caption)
    if len(cleaned) < 42:
        return False, 0, "", "Caption too short (<42 chars)"

    low = cleaned.lower()
    if low.startswith(BAD_CAPTION_PREFIXES):
        return False, 0, "", "Table/algorithm/non-figure caption"

    if any(bad in low for bad in ("photograph of the author", "experimental testbed photo", " ethical approval")):
        return False, 0, "", "Non-diagram hardware/author photo"

    cue_hits = sum(1 for cue in HIGH_VALUE_CAPTION_CUES if cue in low)
    if cue_hits == 0 and len(cleaned) < 85:
        return False, 0, "", "Caption lacks scientific visual structure cues"

    fig_type = classify_figure_type(cleaned, paper_title)
    score = min(30, 10 + cue_hits * 4 + (5 if len(cleaned) >= 100 else 0))
    return True, score, fig_type, cleaned


def evaluate_image_quality(image_path: Path) -> ImageQualityResult:
    """Gate 3: Pixel-level visual & layout quality check."""
    try:
        with Image.open(image_path) as im:
            im_rgb = im.convert("RGB")
            w, h = im_rgb.size
            arr = np.asarray(im_rgb, dtype=np.float32)
    except Exception as exc:
        return ImageQualityResult(False, 0.0, 0, 0, 0.0, 0.0, 0.0, f"Corrupt image: {exc}")

    if w < 600 or h < 320 or (w * h) < 260_000:
        return ImageQualityResult(
            False, 0.0, w, h, 0.0, 0.0, 0.0, f"Resolution too low ({w}x{h})"
        )

    aspect = w / float(h)
    if aspect < 0.36 or aspect > 3.5:
        return ImageQualityResult(
            False, 0.0, w, h, 0.0, 0.0, 0.0, f"Extreme aspect ratio ({aspect:.2f})"
        )

    # White background ratio
    white_mask = (arr[:, :, 0] > 242) & (arr[:, :, 1] > 242) & (arr[:, :, 2] > 242)
    white_ratio = float(np.mean(white_mask))
    if white_ratio > 0.945:
        return ImageQualityResult(
            False, 0.0, w, h, white_ratio, 0.0, 0.0, f"Mostly blank image (white={white_ratio:.2f})"
        )
    if white_ratio < 0.14:
        return ImageQualityResult(
            False, 0.0, w, h, white_ratio, 0.0, 0.0,
            f"Dark full-bleed photo without clean scientific canvas (white={white_ratio:.2f})"
        )

    # Hasler-Susstrunk colorfulness metric (distinguishes rich scientific diagrams from plain text tables)
    rg = arr[:, :, 0] - arr[:, :, 1]
    yb = 0.5 * (arr[:, :, 0] + arr[:, :, 1]) - arr[:, :, 2]
    std_root = np.sqrt(np.std(rg) ** 2 + np.std(yb) ** 2)
    mean_root = np.sqrt(np.mean(rg) ** 2 + np.mean(yb) ** 2)
    colorfulness = float(std_root + 0.3 * mean_root)

    if colorfulness < 6.5:
        return ImageQualityResult(
            False, 0.0, w, h, white_ratio, colorfulness, 0.0,
            f"Monochrome/table-like low colorfulness ({colorfulness:.1f})"
        )

    # Sharpness via discrete 2D Laplacian variance on luminance
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    lap = (
        -4.0 * gray[1:-1, 1:-1]
        + gray[:-2, 1:-1]
        + gray[2:, 1:-1]
        + gray[1:-1, :-2]
        + gray[1:-1, 2:]
    )
    sharpness = float(np.var(lap))
    if sharpness < 85.0:
        return ImageQualityResult(
            False, 0.0, w, h, white_ratio, colorfulness, sharpness,
            f"Blurry/low-contrast raster (sharpness={sharpness:.1f})"
        )

    # Compute 0..100 visual quality score
    res_score = min(30.0, (min(w, 1800) / 1800.0) * 20.0 + (min(h, 1100) / 1100.0) * 10.0)
    color_score = min(25.0, (min(colorfulness, 65.0) / 65.0) * 25.0)
    sharp_score = min(25.0, (min(sharpness, 1800.0) / 1800.0) * 25.0)
    canvas_score = 20.0 if 0.25 <= white_ratio <= 0.88 else 12.0
    total = round(res_score + color_score + sharp_score + canvas_score, 1)

    if total < 68.0:
        return ImageQualityResult(
            False, total, w, h, white_ratio, colorfulness, sharpness,
            f"Visual score {total} below threshold 68.0"
        )

    return ImageQualityResult(
        True, total, w, h, round(white_ratio, 3), round(colorfulness, 1), round(sharpness, 1), "OK"
    )


def save_optimized_webp(src_path: Path, dst_webp: Path, max_width: int = 1600) -> Optional[Tuple[int, int]]:
    """Convert validated figure to crisp, fast-loading WebP for GitHub Pages."""
    dst_webp.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src_path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        if w > max_width:
            new_h = int(round(h * (max_width / float(w))))
            rgb = rgb.resize((max_width, new_h), Image.Resampling.LANCZOS)
            w, h = rgb.size
        rgb.save(dst_webp, format="WEBP", quality=88, method=6)
        return w, h
