"""Publication style profiles to prevent rule conflicts across venues."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class PublicationProfile:
    id: str
    label: str
    single_col_mm: float
    double_col_mm: float
    max_height_mm: float
    font_families: List[str]
    min_font_pt: float
    body_font_pt: float
    panel_label_pt: float
    panel_label_case: str  # "lower" (Nature: a, b, c) or "upper_paren" (IEEE/EJOR: (a), (b), (c))
    dpi: int
    language: str


PROFILES: Dict[str, PublicationProfile] = {
    "nature-science": PublicationProfile(
        id="nature-science",
        label="Nature / Science & Subjournals (Single 89mm / Double 183mm, Sans-Serif)",
        single_col_mm=89.0,
        double_col_mm=183.0,
        max_height_mm=210.0,
        font_families=["Arial", "Helvetica", "DejaVu Sans"],
        min_font_pt=5.5,
        body_font_pt=7.0,
        panel_label_pt=8.5,
        panel_label_case="lower",
        dpi=300,
        language="en",
    ),
    "ieee-taes": PublicationProfile(
        id="ieee-taes",
        label="IEEE TAES / TGRS / JSTARS (Single 88.9mm / Double 182mm, Serif/Sans)",
        single_col_mm=88.9,
        double_col_mm=182.0,
        max_height_mm=220.0,
        font_families=["Times New Roman", "Arial", "DejaVu Serif"],
        min_font_pt=6.0,
        body_font_pt=7.5,
        panel_label_pt=8.5,
        panel_label_case="upper_paren",
        dpi=300,
        language="en",
    ),
    "informs-ejor": PublicationProfile(
        id="informs-ejor",
        label="Operations Research / Management Science / EJOR / COR (165-180mm)",
        single_col_mm=85.0,
        double_col_mm=176.0,
        max_height_mm=215.0,
        font_families=["Arial", "Times New Roman", "DejaVu Sans"],
        min_font_pt=6.0,
        body_font_pt=7.5,
        panel_label_pt=8.5,
        panel_label_case="upper_paren",
        dpi=300,
        language="en",
    ),
    "cn-top": PublicationProfile(
        id="cn-top",
        label="中文顶刊 / 航空学报 / 自动化学报 / 系统工程理论与实践",
        single_col_mm=80.0,
        double_col_mm=170.0,
        max_height_mm=215.0,
        font_families=["Microsoft YaHei", "SimSun", "Times New Roman", "Arial"],
        min_font_pt=6.5,
        body_font_pt=8.0,
        panel_label_pt=8.5,
        panel_label_case="upper_paren",
        dpi=300,
        language="zh",
    ),
}
