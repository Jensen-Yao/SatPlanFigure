"""Deterministic scientific figure QA gate (`satplan-figure audit`).

Combines vector PDF typography/collision inspection (via PyMuPDF) with raster
resolution, edge-clipping, whitespace, and grayscale contrast verification.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import fitz  # PyMuPDF
import numpy as np
from PIL import Image

from ..profiles import PROFILES


@dataclass
class AuditIssue:
    severity: str  # "ERROR" or "WARN"
    code: str
    message: str
    detail: str = ""


@dataclass
class AuditReport:
    passed: bool
    score: float
    profile: str
    png_path: Optional[str]
    pdf_path: Optional[str]
    metrics: Dict[str, object] = field(default_factory=dict)
    issues: List[AuditIssue] = field(default_factory=list)

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def _rect_intersection_ratio(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float]) -> float:
    ix0 = max(a[0], b[0])
    iy0 = max(a[1], b[1])
    ix1 = min(a[2], b[2])
    iy1 = min(a[3], b[3])
    if ix1 <= ix0 or iy1 <= iy0:
        return 0.0
    inter = (ix1 - ix0) * (iy1 - iy0)
    area_a = max(1e-6, (a[2] - a[0]) * (a[3] - a[1]))
    area_b = max(1e-6, (b[2] - b[0]) * (b[3] - b[1]))
    return inter / min(area_a, area_b)


def _audit_pdf_vector(
    pdf_path: Path,
    target_width_mm: float,
    min_font_pt: float,
) -> Tuple[Dict[str, object], List[AuditIssue]]:
    issues: List[AuditIssue] = []
    metrics: Dict[str, object] = {}

    doc = fitz.open(str(pdf_path))
    if len(doc) == 0:
        doc.close()
        issues.append(AuditIssue("ERROR", "EMPTY_PDF", "PDF has zero pages"))
        return metrics, issues

    page = doc[0]
    pw_pt, ph_pt = page.rect.width, page.rect.height
    pw_mm = pw_pt * 25.4 / 72.0
    ph_mm = ph_pt * 25.4 / 72.0
    scale_to_print = target_width_mm / max(1.0, pw_mm)

    # Check embedded fonts for Type 3 bitmap fonts
    fonts = page.get_fonts()
    type3_fonts = [f[3] for f in fonts if str(f[2]).lower() == "type3"]
    if type3_fonts:
        issues.append(
            AuditIssue(
                "ERROR",
                "TYPE3_BITMAP_FONT",
                "PDF contains non-editable Type 3 bitmap fonts (set pdf.fonttype = 42)",
                detail=str(type3_fonts[:3]),
            )
        )

    # Extract text spans and bboxes
    text_dict = page.get_text("dict")
    spans = []
    for block in text_dict.get("blocks", []):
        if block.get("type") != 0:
            continue
        for line_idx, line in enumerate(block.get("lines", [])):
            dir_vec = line.get("dir", (1.0, 0.0))
            is_rotated = abs(dir_vec[1]) > 0.25
            for sp in line.get("spans", []):
                txt = (sp.get("text") or "").strip()
                if not txt:
                    continue
                bbox = tuple(float(v) for v in sp["bbox"])
                eff_size_pt = float(sp.get("size", 0.0)) * scale_to_print
                spans.append({
                    "text": txt,
                    "bbox": bbox,
                    "size_pt": round(eff_size_pt, 2),
                    "line_key": (id(block), line_idx),
                    "rotated": is_rotated,
                })

    # Flag long, dark, unfilled vector strokes through a label's interior.
    # This is advisory: drawing order or a white halo can hide a crossing.
    crossed = set()
    for path in page.get_drawings():
        if path.get("type") != "s" or (path.get("width") or 0) < .55:
            continue
        if not path.get("color") or min(path["color"]) > .68:
            continue
        for segment in path["items"]:
            if segment[0] != "l":
                continue
            a, b = segment[1:3]
            if max(abs(a.x-b.x), abs(a.y-b.y)) < 12:
                continue
            for span in spans:
                if span["rotated"] or len(span["text"]) < 3:
                    continue
                x0, y0, x1, y1 = span["bbox"]
                dx, dy = (x1-x0)*.08, (y1-y0)*.32
                if (abs(a.y-b.y) < .15 and y0+dy < a.y < y1-dy
                    and min(max(a.x,b.x),x1-dx)-max(min(a.x,b.x),x0+dx) >= 5) or (
                    abs(a.x-b.x) < .15 and x0+dx < a.x < x1-dx
                    and min(max(a.y,b.y),y1-dy)-max(min(a.y,b.y),y0+dy) >= 2):
                    crossed.add((span["text"][:32], round(x0,1), round(y0,1)))
    metrics["possible_stroke_crossings"] = len(crossed)
    if crossed:
        issues.append(AuditIssue("WARN", "POSSIBLE_STROKE_THROUGH_LABEL",
                                 "Inspect vector lines near these labels. Move a label or reroute the connector.",
                                 detail=str(sorted(crossed)[:4])))
    doc.close()

    metrics["pdf_size_mm"] = [round(pw_mm, 1), round(ph_mm, 1)]
    metrics["scale_to_target_width"] = round(scale_to_print, 3)
    metrics["editable_text_spans"] = len(spans)
    metrics["embedded_font_count"] = len(fonts)

    if len(spans) == 0:
        issues.append(
            AuditIssue(
                "ERROR",
                "NO_EDITABLE_VECTOR_TEXT",
                "PDF contains 0 selectable text spans (all text outlined or rasterized)",
            )
        )
        return metrics, issues

    # Font size floor check (ignore 1-2 char math superscripts/subscripts)
    substantive_spans = [s for s in spans if len(s["text"]) >= 3 or s["text"].isalnum()]
    small_spans = [
        s for s in substantive_spans
        if s["size_pt"] < (min_font_pt - 0.3) and len(s["text"]) >= 2
    ]
    if small_spans:
        worst = min(small_spans, key=lambda x: x["size_pt"])
        issues.append(
            AuditIssue(
                "ERROR" if worst["size_pt"] < (min_font_pt - 1.0) else "WARN",
                "FONT_TOO_SMALL_AT_PRINT_SIZE",
                f"{len(small_spans)} text span(s) below {min_font_pt}pt floor at {target_width_mm}mm width",
                detail=f"Smallest: '{worst['text'][:28]}' = {worst['size_pt']}pt",
            )
        )
    metrics["min_text_pt_at_print"] = min(s["size_pt"] for s in spans)

    # Edge clipping check in PDF coordinates
    margin_floor_pt = 1.2
    for s in spans:
        x0, y0, x1, y1 = s["bbox"]
        if x0 < margin_floor_pt or y0 < margin_floor_pt or x1 > (pw_pt - margin_floor_pt) or y1 > (ph_pt - margin_floor_pt):
            issues.append(
                AuditIssue(
                    "ERROR",
                    "TEXT_CLIPPED_AT_EDGE",
                    f"Text '{s['text'][:28]}' touches or exceeds page boundary",
                    detail=f"bbox={tuple(round(v, 1) for v in s['bbox'])} vs page=({pw_pt:.1f}, {ph_pt:.1f})",
                )
            )
            break

    # Pairwise text bounding-box collision check (fixed 0.9pt glyph-padding trim so long strings never hide tail overlaps)
    collisions = []
    for i in range(len(spans)):
        si = spans[i]
        x0, y0, x1, y1 = si["bbox"]
        dx = min(1.0, (x1 - x0) * 0.08)
        dy = min(1.1, (y1 - y0) * 0.16)
        bi = (x0 + dx, y0 + dy, x1 - dx, y1 - dy)
        if bi[2] <= bi[0] or bi[3] <= bi[1]:
            continue
        for j in range(i + 1, len(spans)):
            sj = spans[j]
            if si["line_key"] == sj["line_key"]:
                continue
            jx0, jy0, jx1, jy1 = sj["bbox"]
            jdx = min(1.0, (jx1 - jx0) * 0.08)
            jdy = min(1.1, (jy1 - jy0) * 0.16)
            bj = (jx0 + jdx, jy0 + jdy, jx1 - jdx, jy1 - jdy)
            if bj[2] <= bj[0] or bj[3] <= bj[1]:
                continue
            ratio = _rect_intersection_ratio(bi, bj)
            if ratio > 0.12:
                collisions.append((ratio, si["text"], sj["text"], si["bbox"]))

    metrics["text_collisions"] = len(collisions)
    if collisions:
        collisions.sort(reverse=True)
        top_c = collisions[0]
        issues.append(
            AuditIssue(
                "ERROR",
                "TEXT_OVERLAP_COLLISION",
                f"Detected {len(collisions)} overlapping text pair(s)",
                detail=f"'{top_c[1][:24]}' overlaps '{top_c[2][:24]}' (overlap={top_c[0]:.0%}) near {tuple(round(v,1) for v in top_c[3])}",
            )
        )

    return metrics, issues


def _audit_png_raster(
    png_path: Path,
    target_width_mm: float,
    min_dpi: int,
) -> Tuple[Dict[str, object], List[AuditIssue]]:
    issues: List[AuditIssue] = []
    metrics: Dict[str, object] = {}

    with Image.open(png_path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        arr = np.asarray(rgb, dtype=np.float32)

    effective_dpi = w / (target_width_mm / 25.4)
    metrics["raster_px"] = [w, h]
    metrics["effective_dpi_at_target"] = round(effective_dpi, 1)

    if effective_dpi < (min_dpi * 0.88):
        issues.append(
            AuditIssue(
                "ERROR",
                "LOW_PRINT_DPI",
                f"Effective resolution {effective_dpi:.0f} DPI < required {min_dpi} DPI at {target_width_mm}mm width",
                detail=f"Image width is {w}px",
            )
        )

    white_mask = (arr[:, :, 0] > 245) & (arr[:, :, 1] > 245) & (arr[:, :, 2] > 245)
    white_ratio = float(np.mean(white_mask))
    metrics["white_ratio"] = round(white_ratio, 3)

    if white_ratio > 0.93:
        issues.append(AuditIssue("ERROR", "EXCESSIVE_EMPTY_SPACE", f"Canvas is {white_ratio:.0%} empty white space"))

    # Border ink clipping check on outermost 2 pixels
    border_nonwhite = (
        np.mean(~white_mask[0:2, :])
        + np.mean(~white_mask[-2:, :])
        + np.mean(~white_mask[:, 0:2])
        + np.mean(~white_mask[:, -2:])
    ) / 4.0
    metrics["border_ink_ratio"] = round(float(border_nonwhite), 4)
    if border_nonwhite > 0.12:
        issues.append(
            AuditIssue(
                "WARN",
                "BORDER_BLEED_OR_CLIP",
                f"Outermost 2px border has {border_nonwhite:.1%} non-white pixels; check tight bbox padding",
            )
        )

    # Grayscale print legibility
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    gray_std = float(np.std(gray))
    metrics["grayscale_contrast_std"] = round(gray_std, 2)
    if gray_std < 14.0:
        issues.append(
            AuditIssue("WARN", "LOW_GRAYSCALE_CONTRAST", f"Low grayscale contrast (std={gray_std:.1f}) for B/W print")
        )

    return metrics, issues


def audit_figure(
    png_path: Optional[Path] = None,
    pdf_path: Optional[Path] = None,
    profile_id: str = "nature-science",
    columns: str = "double",
) -> AuditReport:
    """Run deterministic scientific QA checks on a rendered figure pair."""
    prof = PROFILES.get(profile_id, PROFILES["nature-science"])
    target_mm = prof.double_col_mm if columns == "double" else prof.single_col_mm

    all_metrics: Dict[str, object] = {"target_width_mm": target_mm, "columns": columns}
    all_issues: List[AuditIssue] = []

    if pdf_path and Path(pdf_path).exists():
        m_pdf, i_pdf = _audit_pdf_vector(Path(pdf_path), target_mm, prof.min_font_pt)
        all_metrics.update(m_pdf)
        all_issues.extend(i_pdf)

    if png_path and Path(png_path).exists():
        m_png, i_png = _audit_png_raster(Path(png_path), target_mm, prof.dpi)
        all_metrics.update(m_png)
        all_issues.extend(i_png)

    for supplied in (png_path, pdf_path):
        if supplied and not Path(supplied).is_file():
            all_issues.append(AuditIssue("ERROR", "FILE_NOT_FOUND", f"Missing requested file: {supplied}"))
    if not png_path and not pdf_path:
        all_issues.append(AuditIssue("ERROR", "FILE_NOT_FOUND", "Neither PNG nor PDF file exists"))

    err_count = sum(1 for x in all_issues if x.severity == "ERROR")
    warn_count = sum(1 for x in all_issues if x.severity == "WARN")
    score = max(0.0, round(100.0 - err_count * 25.0 - warn_count * 6.0, 1))

    return AuditReport(
        passed=(err_count == 0),
        score=score,
        profile=prof.id,
        png_path=str(png_path) if png_path else None,
        pdf_path=str(pdf_path) if pdf_path else None,
        metrics=all_metrics,
        issues=all_issues,
    )
