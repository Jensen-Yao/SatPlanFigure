"""OpenCV + Semantic Structural Figure Gate for SatPlanFigure v2.1.

Strictly enforces high design density:
1. PRIORITIZES System Frameworks, Algorithm Architectures (ALNS, Branch-and-Price,
   DRL-OR), 3D/2D Spatiotemporal Orbit-Grid-Heatmap Schematics, Constellation ISL
   Topologies, and Multi-Resource Coupled Gantt Schedules.
2. REJECTS mundane single-axis bar charts, simple line/convergence curves, boxplots,
   monochrome tables, pseudocode blocks, low-resolution thumbnails, and sparse plots.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np
from PIL import Image

from ..taxonomy import classify_figure_type

# Word-boundary regex for true structural / architectural / spatial / Gantt diagrams
RE_STRUCTURAL_STRONG = re.compile(
    r"\b("
    r"framework|architecture|overall|overview|schematic|illustration|mechanism|"
    r"workflow|pipeline|procedure|diagram|structure|system\s+model|scenario|"
    r"problem\s+description|conceptual|encoding|chromosome|destroy|repair|"
    r"operator\s+pool|decomposition|benders|branch[- ]and[- ]price|column\s+generation|"
    r"disjunctive\s+graph|bipartite|topology|constellation|inter[- ]satellite|"
    r"ground\s+track|swath|observation\s+strip|strip\s+planning|discrete\s+global\s+grid|"
    r"dggs|heatmap|heat\s+map|footprint|field\s+of\s+view|attitude\s+slew|"
    r"visible\s+time\s+window|gantt|timeline|tt&c|relay\s+satellite|multi[- ]layer"
    r")\b",
    re.IGNORECASE,
)

# Cues indicating routine experimental metric plots (rejected unless multi-panel composite)
RE_ROUTINE_CHART = re.compile(
    r"\b("
    r"average\s+gap|avg\.?\s+gap|optimality\s+gap|convergence\s+curve|convergence\s+comparison|"
    r"convergence\s+of|cpu\s+time|computation\s+time|running\s+time|runtime|"
    r"box\s*plot|bar\s+chart|histogram\s+of|ablation\s+study|parameter\s+sensitivity|"
    r"sensitivity\s+analysis|hyperparameter|learning\s+curve|training\s+loss|reward\s+curve|"
    r"wilcoxon|standard\s+deviation|acceptance\s+rate|average\s+e2e\s+latency|"
    r"influence\s+of\s+[a-z]+\s+on|impact\s+of\s+[a-z]+\s+on|effect\s+of\s+[a-z]+\s+on|"
    r"comparison\s+of\s+online|comparison\s+of\s+the\s+average"
    r")\b",
    re.IGNORECASE,
)

REJECT_CAPTION_PREFIXES = (
    "table ", "tab.", "tab ", "algorithm ", "alg.", "supplementary table",
    "appendix table", "lemma ", "theorem ", "proof ",
)


@dataclass
class StructuralAudit:
    passed: bool
    score: float
    figure_type: str
    is_structural: bool
    width: int
    height: int
    module_boxes: int
    hue_clusters: int
    white_ratio: float
    sharpness: float
    reason: str


def clean_text(s: str) -> str:
    if not s:
        return ""
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", s)
    s = s.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", s).strip()


def save_compact_gallery_webp(src_path: Path, dst_webp: Path, max_width: int = 1180) -> Tuple[int, int]:
    """Save crisp, storage-efficient WebP (~50-80 KB per figure) suitable for 3,000+ figure gallery."""
    dst_webp.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src_path) as im:
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            rgba = im.convert("RGBA")
            bg = Image.new("RGB", rgba.size, (255, 255, 255))
            bg.paste(rgba, mask=rgba.split()[3])
            rgb = bg
        else:
            rgb = im.convert("RGB")
        w, h = rgb.size
        if w > max_width:
            new_h = max(1, int(round(h * (max_width / float(w)))))
            rgb = rgb.resize((max_width, new_h), Image.Resampling.LANCZOS)
            w, h = rgb.size
        rgb.save(str(dst_webp), format="WEBP", quality=80, method=6)
        return w, h


def evaluate_figure_structure_and_quality(
    image_path: Path,
    caption: str = "",
    paper_title: str = "",
    fig_number_hint: int = 0,
    require_high_design: bool = True,
) -> StructuralAudit:
    """Combined NLP + OpenCV geometric gate that eliminates plain bar/line plots."""
    cleaned_cap = clean_text(caption)
    low_cap = cleaned_cap.lower()

    if low_cap.startswith(REJECT_CAPTION_PREFIXES):
        return StructuralAudit(False, 0, "", False, 0, 0, 0, 0, 0, 0, "Table/algorithm block")

    if any(bad in low_cap for bad in ("photograph of the author", "biography", "hardware testbed photo")):
        return StructuralAudit(False, 0, "", False, 0, 0, 0, 0, 0, 0, "Author/hardware photo")

    struct_matches = RE_STRUCTURAL_STRONG.findall(cleaned_cap)
    struct_hits = len(struct_matches)
    routine_matches = RE_ROUTINE_CHART.findall(cleaned_cap)
    routine_hits = len(routine_matches)

    if fig_number_hint == 0:
        m_num = re.match(r"^(?:fig\.?|figure)\s*(\d+)\b", low_cap)
        if m_num:
            fig_number_hint = int(m_num.group(1))
    early_fig_bonus = 9.0 if (1 <= fig_number_hint <= 3) else (3.0 if fig_number_hint == 4 else 0.0)

    # Routine single-metric plot caption without strong structural terminology -> reject!
    if require_high_design and routine_hits >= 1 and struct_hits == 0:
        return StructuralAudit(
            False, 0, "", False, 0, 0, 0, 0, 0, 0,
            f"Rejected routine statistical plot ({routine_matches[0]})"
        )

    try:
        with Image.open(image_path) as im:
            if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                rgba = im.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (255, 255, 255))
                bg.paste(rgba, mask=rgba.split()[3])
                rgb = np.asarray(bg, dtype=np.uint8)
            else:
                rgb = np.asarray(im.convert("RGB"), dtype=np.uint8)
    except Exception as exc:
        return StructuralAudit(False, 0, "", False, 0, 0, 0, 0, 0, 0, f"Unreadable image: {exc}")

    h, w, _ = rgb.shape
    if w < 520 or h < 250 or (w * h) < 190_000:
        return StructuralAudit(False, 0, "", False, w, h, 0, 0, 0, 0, f"Low resolution ({w}x{h})")

    aspect = w / float(h)
    if aspect < 0.34 or aspect > 3.9:
        return StructuralAudit(False, 0, "", False, w, h, 0, 0, 0, 0, f"Extreme aspect ({aspect:.2f})")

    scale = min(1.0, 900.0 / float(w))
    sw, sh = max(120, int(round(w * scale))), max(80, int(round(h * scale)))
    small = cv2.resize(rgb, (sw, sh), interpolation=cv2.INTER_AREA)

    # 1. White ratio & dark photo rejection
    white_mask = (small[:, :, 0] > 238) & (small[:, :, 1] > 238) & (small[:, :, 2] > 238)
    white_ratio = float(np.mean(white_mask))
    if white_ratio > 0.895:
        return StructuralAudit(False, 0, "", False, w, h, 0, 0, white_ratio, 0, f"Too sparse/empty ({white_ratio:.2f})")
    if white_ratio < 0.12:
        return StructuralAudit(False, 0, "", False, w, h, 0, 0, white_ratio, 0, f"Full-bleed dark photo ({white_ratio:.2f})")

    # 2. Hue diversity & colorfulness
    hsv = cv2.cvtColor(small, cv2.COLOR_RGB2HSV)
    colorful_pixels = (hsv[:, :, 1] > 38) & (hsv[:, :, 2] > 45)
    colorful_ratio = float(np.mean(colorful_pixels))

    hue_clusters = 0
    if np.any(colorful_pixels):
        hues = hsv[:, :, 0][colorful_pixels]
        hist, _ = np.histogram(hues, bins=12, range=(0, 180))
        total_px = sw * sh
        hue_clusters = int(np.sum(hist > (total_px * 0.0032)))

    rg = small[:, :, 0].astype(np.float32) - small[:, :, 1].astype(np.float32)
    yb = 0.5 * (small[:, :, 0].astype(np.float32) + small[:, :, 1].astype(np.float32)) - small[:, :, 2].astype(np.float32)
    colorfulness = float(np.sqrt(np.std(rg) ** 2 + np.std(yb) ** 2) + 0.3 * np.sqrt(np.mean(rg) ** 2 + np.mean(yb) ** 2))

    if colorfulness < 10.0 or (hue_clusters <= 1 and colorful_ratio < 0.03):
        return StructuralAudit(
            False, 0, "", False, w, h, 0, hue_clusters, white_ratio, 0,
            f"Monochrome/table or single-hue plot (colorfulness={colorfulness:.1f}, hues={hue_clusters})"
        )

    # 3. Sharpness
    gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
    sharpness = float(cv2.Laplacian(gray, cv2.CV_32F).var())
    if sharpness < 90.0:
        return StructuralAudit(False, 0, "", False, w, h, 0, hue_clusters, white_ratio, sharpness, "Blurry image")

    # 4. Suppress faint gray background gridlines BEFORE contour extraction!
    degridded = gray.copy()
    faint_grid_mask = (gray > 205) & (hsv[:, :, 1] < 28)
    degridded[faint_grid_mask] = 255

    edges = cv2.Canny(degridded, 60, 160)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(closed, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    canvas_area = float(sw * sh)
    module_boxes = 0
    vertical_bars_bottoms = []
    large_frames = 0

    for cnt in contours:
        x, y, cw, ch = cv2.boundingRect(cnt)
        box_area = float(cw * ch)
        frac = box_area / canvas_area
        if frac >= 0.25:
            large_frames += 1
        if 0.0020 <= frac <= 0.24 and cw >= 18 and ch >= 14:
            module_boxes += 1
            if ch > cw * 1.35 and frac < 0.08:
                vertical_bars_bottoms.append(y + ch)

    ink = degridded < 225
    mx, my = sw // 2, sh // 2
    q_densities = [
        float(np.mean(ink[:my, :mx])),
        float(np.mean(ink[:my, mx:])),
        float(np.mean(ink[my:, :mx])),
        float(np.mean(ink[my:, mx:])),
    ]
    active_quadrants = sum(1 for d in q_densities if d > 0.055)

    # Detect plain single-baseline bar chart
    is_plain_barchart = False
    if len(vertical_bars_bottoms) >= 4:
        arr_b = np.array(vertical_bars_bottoms)
        med_b = np.median(arr_b)
        aligned_frac = float(np.mean(np.abs(arr_b - med_b) < (sh * 0.025)))
        if aligned_frac > 0.62 and struct_hits == 0:
            is_plain_barchart = True

    if require_high_design:
        if is_plain_barchart:
            return StructuralAudit(
                False, 0, "", False, w, h, module_boxes, hue_clusters, white_ratio, sharpness,
                "Rejected plain single-baseline bar chart"
            )
        if white_ratio > 0.83 and module_boxes < 14 and struct_hits < 2:
            return StructuralAudit(
                False, 0, "", False, w, h, module_boxes, hue_clusters, white_ratio, sharpness,
                f"Rejected sparse simple chart (white={white_ratio:.2f}, modules={module_boxes})"
            )
        if module_boxes < 7 and struct_hits == 0:
            return StructuralAudit(
                False, 0, "", False, w, h, module_boxes, hue_clusters, white_ratio, sharpness,
                f"Low structural component count (modules={module_boxes})"
            )
        if active_quadrants < 3 and struct_hits == 0:
            return StructuralAudit(
                False, 0, "", False, w, h, module_boxes, hue_clusters, white_ratio, sharpness,
                "Sparse unbalanced single-region plot"
            )

    fig_type = classify_figure_type(cleaned_cap, paper_title)
    if struct_hits >= 1 and fig_type == "benchmark-pareto":
        # Re-route structural captions away from benchmark-pareto
        if any(w in low_cap for w in ("grid", "swath", "strip", "orbit", "ground track", "heatmap", "slew", "footprint")):
            fig_type = "spatiotemporal-grid"
        elif any(w in low_cap for w in ("constellation", "topology", "inter-satellite", "network", "ground station", "tt&c", "relay")):
            fig_type = "network-architecture"
        elif any(w in low_cap for w in ("gantt", "timeline", "time window")):
            fig_type = "schedule-gantt"
        else:
            fig_type = "algorithm-framework"

    is_structural = fig_type in (
        "algorithm-framework",
        "network-architecture",
        "spatiotemporal-grid",
        "schedule-gantt",
    )

    # For remaining benchmark-pareto figures, enforce strict multi-panel / dense information requirement
    if require_high_design and not is_structural:
        if module_boxes < 18 or hue_clusters < 3 or white_ratio > 0.78:
            return StructuralAudit(
                False, 0, fig_type, False, w, h, module_boxes, hue_clusters, white_ratio, sharpness,
                f"Rejected ordinary benchmark plot (boxes={module_boxes}, hues={hue_clusters}, white={white_ratio:.2f})"
            )

    mod_score = min(28.0, module_boxes * 1.1)
    hue_score = min(18.0, hue_clusters * 3.0)
    sharp_score = min(16.0, (min(sharpness, 2200.0) / 2200.0) * 16.0)
    sem_score = min(22.0, struct_hits * 5.0 + early_fig_bonus + (6.0 if is_structural else 0.0))
    quad_score = active_quadrants * 4.0

    total_score = round(min(99.5, mod_score + hue_score + sharp_score + sem_score + quad_score), 1)
    if total_score < 68.0:
        return StructuralAudit(
            False, total_score, fig_type, is_structural, w, h, module_boxes, hue_clusters, white_ratio, sharpness,
            f"Design richness score {total_score} < 68.0"
        )

    return StructuralAudit(
        True,
        total_score,
        fig_type,
        is_structural,
        w,
        h,
        module_boxes,
        hue_clusters,
        round(white_ratio, 3),
        round(sharpness, 1),
        "Passed structural & aesthetic gate",
    )
