"""OpenCV and caption heuristics for SatPlanFigure.

Candidate checks before visual review:
1. REQUIRES explicit architectural, framework, schematic, workflow, topology,
   spatiotemporal orbit/grid/swath, decomposition, or Gantt diagram semantics.
2. VETOES metric/statistical captions ("Number of...", "RMSE", "Convergence",
   "Runtime", "Performance comparison of the proposed framework", etc.).
3. REJECTS garish pure-RGB / neon MATLAB & Excel plots (high HSV S>228, V>215 ratio).
4. REJECTS thin & thick grouped vertical bar charts and common-left-baseline horizontal
   bar charts via HSV color connected-component alignment (while preserving staggered Gantt charts).
5. REJECTS single-axis 2D plot boxes (1 dominant axis frame >48% of canvas with sparse interior).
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

RE_ANY_DIAGRAM_WORD = re.compile(
    r"\b("
    r"framework|architecture|schematic|overview|overall|workflow|pipeline|flowchart|"
    r"block\s+diagram|conceptual|diagram|structure|system\s+model|network\s+model|graph\s+model|"
    r"mechanism|illustration|encoding|chromosome|destroy|repair|operator\s+pool|operator\s+design|"
    r"decomposition|branch[- ]and[- ]price|column\s+generation|benders|disjunctive|bipartite|"
    r"time[- ]expanded|topology|constellation|inter[- ]satellite|ground\s+track|swath|"
    r"observation\s+strip|strip\s+planning|strip\s+decomposition|discrete\s+global\s+grid|\bdggs\b|"
    r"heatmap|heat\s+map|tessellation|footprint|field\s+of\s+view|attitude\s+slew|gantt|timeline|"
    r"handover\s+strategy|handover\s+process|state\s+transition|phase\s+diagram|skyplot"
    r")\b",
    re.IGNORECASE,
)

RE_METRIC_VETO = re.compile(
    r"\b("
    r"number\s+of|percentage\s+of|proportion\s+of|rmse\b|mae\b|mse\b|cdf\b|ecdf\b|"
    r"error\w*\s+of|position\s+error\w*|orbit\s+error\w*|residual\w*|"
    r"throughput\s+vs|latency\s+vs|delay\s+vs|outage\s+probability|ber\b|sinr\b|snr\b|"
    r"spectral\s+efficiency|sum\s+rate|convergence\s+curve\w*|convergence\s+behavior|"
    r"convergence\s+performance|convergence\s+comparison|convergence\s+of|"
    r"computation\s+time|cpu\s+time|running\s+time|runtime|execution\s+time|"
    r"training\s+curve|learning\s+curve|reward\s+curve|loss\s+curve|"
    r"average\s+gap|avg\.?\s+gap|optimality\s+gap|relative\s+gap|gap\s+reduction\w*|cost\s+comparison|"
    r"performance\s+comparison|performance\s+evaluation\s+of|comparison\s+of\s+different|"
    r"comparison\s+between|comparison\s+with|comparison\s+of\s+the\s+average|"
    r"impact\s+of|effect\s+of|influence\s+of|sensitivity\s+analysis|parameter\s+sensitivity|"
    r"ablation\s+study|box\s*plot|bar\s+chart|histogram|wilcoxon|standard\s+deviation"
    r")\b",
    re.IGNORECASE,
)

RE_FIG1_OVERVIEW_OVERRIDE = re.compile(
    r"^(?:fig\.?|figure)\s*1\b[^.]{0,120}\b(overview|overall\s+framework|system\s+architecture|schematic|workflow|pipeline)\b",
    re.IGNORECASE,
)

REJECT_CAPTION_PREFIXES = (
    "table ",
    "tab.",
    "tab ",
    "algorithm ",
    "alg.",
    "supplementary table",
    "appendix table",
    "lemma ",
    "theorem ",
    "proof ",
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


SYNTHETIC = re.compile(
    r"(?:system architecture and (?:mission )?schematic for|mission planning framework and orbital schematic for|"
    r"system framework and mechanism for|overall method (?:& optimization )?framework\)|problem scenario & overview teaser\)|conceptual mechanism illustration\))", re.I
)


def aligned_columns(hsv: np.ndarray) -> int:
    """Split touching bars by hue. Require a common baseline AND unequal heights."""
    h, w = hsv.shape[:2]
    hue, sat, val = cv2.split(hsv)
    pixels = (sat > 62) & (val > 65)
    rects = []
    for band in np.unique(hue[pixels] // 15):
        mask = ((hue // 15 == band) & pixels).astype(np.uint8)
        if mask.sum() < w * h * .003:
            continue
        _, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=4)
        for x, y, dx, dy, size in stats[1:]:
            if 3 <= dx <= w * .14 and dy >= h * .047 and size >= .82 * dx * dy:
                rects.append((x, y + dy, dx, dy))
    best = 0
    for _, base, width, _ in rects:
        group = [(x, dy) for x, b, dx, dy in rects
                 if abs(b - base) <= max(2, .008*h) and abs(dx-width) <= max(3, width*.20)]
        if len(group) >= 5 and np.ptp([dy for x, dy in group]) > h*.055:
            best = max(best, len(set(x for x, dy in group)))
    return best


def evaluate_figure_structure_and_quality(
    image_path: Path,
    caption: str = "",
    paper_title: str = "",
    fig_number_hint: int = 0,
    require_high_design: bool = True,
) -> StructuralAudit:
    """v3.0 Combined Semantic + OpenCV Geometric & Aesthetic Gate."""
    cleaned_cap = clean_text(caption)
    low_cap = cleaned_cap.lower()

    if low_cap.startswith(REJECT_CAPTION_PREFIXES):
        return StructuralAudit(False, 0, "", False, 0, 0, 0, 0, 0, 0, "Table/algorithm block")

    if any(bad in low_cap for bad in ("photograph of", "biography", "hardware testbed photo", "experimental setup photo")):
        return StructuralAudit(False, 0, "", False, 0, 0, 0, 0, 0, 0, "Photograph")

    diag_matches = RE_ANY_DIAGRAM_WORD.findall(cleaned_cap)
    struct_hits = len(diag_matches)
    metric_hit = RE_METRIC_VETO.search(cleaned_cap)

    if require_high_design:
        if SYNTHETIC.search(cleaned_cap):
            return StructuralAudit(False, 0, "", False, 0, 0, 0, 0, 0, 0, "Synthetic caption")
        if metric_hit and (not RE_FIG1_OVERVIEW_OVERRIDE.search(cleaned_cap) or re.search(r"gap reduction|bar chart|histogram|box plot", low_cap)):
            return StructuralAudit(False, 0, "", False, 0, 0, 0, 0, 0, 0, f"Metric/statistical plot veto ({metric_hit.group(0)})")
        if struct_hits == 0:
            return StructuralAudit(False, 0, "", False, 0, 0, 0, 0, 0, 0, "No architectural/diagram cue in caption")

    if fig_number_hint == 0:
        m_num = re.match(r"^(?:fig\.?|figure)\s*(\d+)\b", low_cap)
        if m_num:
            fig_number_hint = int(m_num.group(1))
    early_fig_bonus = 9.0 if (1 <= fig_number_hint <= 3) else (3.0 if fig_number_hint == 4 else 0.0)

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
    if w < 600 or h < 270 or (w * h) < 230_000:
        return StructuralAudit(False, 0, "", False, w, h, 0, 0, 0, 0, f"Low resolution ({w}x{h})")

    aspect = w / float(h)
    if aspect < 0.36 or aspect > 3.8:
        return StructuralAudit(False, 0, "", False, w, h, 0, 0, 0, 0, f"Extreme aspect ({aspect:.2f})")

    scale = min(1.0, 820.0 / float(w))
    sw, sh = max(120, int(round(w * scale))), max(80, int(round(h * scale)))
    small = cv2.resize(rgb, (sw, sh), interpolation=cv2.INTER_AREA)

    # 1. White ratio & dark photo rejection
    white_mask = (small[:, :, 0] > 238) & (small[:, :, 1] > 238) & (small[:, :, 2] > 238)
    white_ratio = float(np.mean(white_mask))
    if white_ratio > 0.885:
        return StructuralAudit(False, 0, "", False, w, h, 0, 0, white_ratio, 0, f"Too sparse ({white_ratio:.2f})")
    if white_ratio < 0.14:
        return StructuralAudit(False, 0, "", False, w, h, 0, 0, white_ratio, 0, f"Full-bleed dark photo ({white_ratio:.2f})")

    # 2. Hue diversity & Garish Neon MATLAB/Gnuplot Veto!
    hsv = cv2.cvtColor(small, cv2.COLOR_RGB2HSV)
    colorful_pixels = (hsv[:, :, 1] > 40) & (hsv[:, :, 2] > 45)
    colorful_count = int(np.sum(colorful_pixels))
    colorful_ratio = colorful_count / float(sw * sh)

    if require_high_design and colorful_count > 200:
        neon_pixels = (hsv[:, :, 1] > 228) & (hsv[:, :, 2] > 215)
        neon_ratio = float(np.sum(neon_pixels)) / float(colorful_count)
        if neon_ratio > 0.42:
            return StructuralAudit(
                False, 0, "", False, w, h, 0, 0, white_ratio, 0,
                f"Garish pure-RGB/neon MATLAB palette (neon_ratio={neon_ratio:.2f})"
            )

    hue_clusters = 0
    if colorful_count > 0:
        hues = hsv[:, :, 0][colorful_pixels]
        hist, _ = np.histogram(hues, bins=12, range=(0, 180))
        hue_clusters = int(np.sum(hist > (sw * sh * 0.0032)))

    rg = small[:, :, 0].astype(np.float32) - small[:, :, 1].astype(np.float32)
    yb = 0.5 * (small[:, :, 0].astype(np.float32) + small[:, :, 1].astype(np.float32)) - small[:, :, 2].astype(np.float32)
    colorfulness = float(np.sqrt(np.std(rg) ** 2 + np.std(yb) ** 2) + 0.3 * np.sqrt(np.mean(rg) ** 2 + np.mean(yb) ** 2))
    if colorfulness < 11.0 or (hue_clusters <= 1 and colorful_ratio < 0.032):
        return StructuralAudit(False, 0, "", False, w, h, 0, hue_clusters, white_ratio, 0, "Monochrome/table or single-hue plot")

    # 3. Solid Vertical & Common-Baseline Horizontal Bar Chart Detector (catches thin 3px grouped bars too!)
    if require_high_design:
        count = aligned_columns(hsv)
        if count >= 5:
            return StructuralAudit(False, 0, "", False, w, h, 0, hue_clusters, white_ratio, 0, f"Grouped bar chart ({count} columns)")
        num_labels, _, cstats, _ = cv2.connectedComponentsWithStats(colorful_pixels.astype(np.uint8), connectivity=4)
        v_bottoms = []
        h_lefts = []
        for i in range(1, num_labels):
            cx, cy, cw, ch, area = cstats[i]
            fill = area / float(max(1, cw * ch))
            if fill >= 0.68:
                if cw >= 3 and ch >= int(sh * 0.08) and ch > cw * 1.45 and cw < int(sw * 0.12):
                    v_bottoms.append(cy + ch)
                elif ch >= 4 and cw >= int(sw * 0.08) and cw > ch * 1.8 and ch < int(sh * 0.10):
                    h_lefts.append(cx)

        if len(v_bottoms) >= 5:
            arr = np.array(v_bottoms)
            best_aligned = max(int(np.sum(np.abs(arr - b) <= sh * 0.025)) for b in arr)
            if best_aligned >= 5 and (best_aligned / float(len(arr))) >= 0.48:
                return StructuralAudit(False, 0, "", False, w, h, 0, hue_clusters, white_ratio, 0, f"Rejected vertical bar chart (bars={best_aligned})")

        # Distinguish common-left-axis horizontal bar chart from staggered Gantt chart!
        if len(h_lefts) >= 5 and "gantt" not in low_cap:
            arr_l = np.array(h_lefts)
            best_left = max(int(np.sum(np.abs(arr_l - l0) <= sw * 0.02)) for l0 in arr_l)
            if best_left >= 5 and (best_left / float(len(arr_l))) >= 0.72:
                return StructuralAudit(False, 0, "", False, w, h, 0, hue_clusters, white_ratio, 0, f"Rejected horizontal bar chart (bars={best_left})")

    # 4. Sharpness
    gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
    sharpness = float(cv2.Laplacian(gray, cv2.CV_32F).var())
    if sharpness < 105.0:
        return StructuralAudit(False, 0, "", False, w, h, 0, hue_clusters, white_ratio, sharpness, "Blurry image")

    # 5. Single-Axis 2D Plot Box Detector + Structural Module Box Count
    degridded = gray.copy()
    faint_grid_mask = (gray > 205) & (hsv[:, :, 1] < 28)
    degridded[faint_grid_mask] = 255

    edges = cv2.Canny(degridded, 60, 160)
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3)))

    ext_cnts, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    canvas_area = float(sw * sh)
    max_ext_frac = 0.0
    med_ext_boxes = 0
    for c in ext_cnts:
        _, _, bw, bh = cv2.boundingRect(c)
        fr = (bw * bh) / canvas_area
        if fr > max_ext_frac:
            max_ext_frac = fr
        if 0.008 <= fr <= 0.28:
            med_ext_boxes += 1

    if require_high_design and max_ext_frac > 0.48 and med_ext_boxes <= 2 and white_ratio > 0.74:
        return StructuralAudit(
            False, 0, "", False, w, h, med_ext_boxes, hue_clusters, white_ratio, sharpness,
            "Rejected single-axis 2D plot box"
        )

    tree_cnts, _ = cv2.findContours(closed, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    module_boxes = 0
    for cnt in tree_cnts:
        _, _, cw, ch = cv2.boundingRect(cnt)
        frac = (cw * ch) / canvas_area
        if 0.0022 <= frac <= 0.24 and cw >= 18 and ch >= 14:
            module_boxes += 1

    ink = degridded < 225
    mx, my = sw // 2, sh // 2
    active_quadrants = sum(
        1
        for d in (
            float(np.mean(ink[:my, :mx])),
            float(np.mean(ink[:my, mx:])),
            float(np.mean(ink[my:, :mx])),
            float(np.mean(ink[my:, mx:])),
        )
        if d > 0.055
    )

    if require_high_design:
        if module_boxes < 6 or active_quadrants < 3:
            return StructuralAudit(
                False, 0, "", False, w, h, module_boxes, hue_clusters, white_ratio, sharpness,
                f"Low structural density (modules={module_boxes}, quads={active_quadrants})"
            )
        if white_ratio > 0.82 and module_boxes < 14:
            return StructuralAudit(
                False, 0, "", False, w, h, module_boxes, hue_clusters, white_ratio, sharpness,
                f"Sparse plot (white={white_ratio:.2f}, modules={module_boxes})"
            )

    fig_type = classify_figure_type(cleaned_cap, paper_title)
    if fig_type == "benchmark-pareto" and require_high_design:
        return StructuralAudit(False, 0, fig_type, False, w, h, module_boxes, hue_clusters, white_ratio, sharpness, "Statistical figure")
    if fig_type == "benchmark-pareto":
        if any(w_cue in low_cap for w_cue in ("grid", "swath", "strip", "orbit", "ground track", "heatmap", "slew", "footprint", "skyplot", "dggs")):
            fig_type = "spatiotemporal-grid"
        elif any(w_cue in low_cap for w_cue in ("constellation", "topology", "inter-satellite", "network", "ground station", "tt&c", "relay")):
            fig_type = "network-architecture"
        elif any(w_cue in low_cap for w_cue in ("gantt", "timeline", "time window")):
            fig_type = "schedule-gantt"
        else:
            fig_type = "algorithm-framework"

    is_structural = fig_type != "benchmark-pareto"

    mod_score = min(28.0, module_boxes * 1.1)
    hue_score = min(18.0, hue_clusters * 3.0)
    sharp_score = min(16.0, (min(sharpness, 2200.0) / 2200.0) * 16.0)
    sem_score = min(22.0, struct_hits * 5.5 + early_fig_bonus + 6.0)
    quad_score = active_quadrants * 4.0

    total_score = round(min(99.5, mod_score + hue_score + sharp_score + sem_score + quad_score), 1)
    if total_score < 70.0:
        return StructuralAudit(False, total_score, fig_type, is_structural, w, h, module_boxes, hue_clusters, white_ratio, sharpness, f"Score {total_score} < 70.0")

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
        "Passed automated checks; verify relevance and visual quality",
    )
