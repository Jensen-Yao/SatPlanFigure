"""Publication-grade typography, colorblind-safe palettes, and multi-format export helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import matplotlib as mpl
import matplotlib.pyplot as plt
from PIL import Image

from ..profiles import PROFILES

# Curated colorblind-safe academic palette (Nature / IEEE / EJOR harmonious ink tones)
ACADEMIC_PALETTE: Dict[str, str] = {
    "navy": "#1B365D",
    "cobalt": "#2B6CB0",
    "sky": "#63B3ED",
    "teal": "#1D7874",
    "mint": "#68D391",
    "amber": "#D97706",
    "coral": "#C53030",
    "rose": "#E53E3E",
    "plum": "#6B46C1",
    "slate": "#4A5568",
    "ash": "#A0AEC0",
    "light_grid": "#E2E8F0",
    "panel_bg": "#F8FAFC",
}

SERIES_COLORS = [
    "#1B4965",  # Deep Prussian Blue
    "#CA6702",  # Ochre / Warm Amber
    "#2A9D8F",  # Verdigris Teal
    "#AE2012",  # Crimson Brick
    "#5A67D8",  # Indigo
    "#6C757D",  # Neutral Slate
]


def apply_publication_style(profile_id: str = "nature-science", columns: str = "double") -> Tuple[float, str]:
    """Configure Matplotlib rcParams for crisp vector PDF (Type 42) + 300 DPI raster output.

    Returns (figure_width_inches, panel_label_case).
    """
    prof = PROFILES.get(profile_id, PROFILES["nature-science"])
    width_mm = prof.double_col_mm if columns == "double" else prof.single_col_mm
    width_in = width_mm / 25.4

    mpl.rcParams.update({
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "font.family": "sans-serif" if "Arial" in prof.font_families[0] or "YaHei" in prof.font_families[0] else "serif",
        "font.sans-serif": prof.font_families + ["Arial", "DejaVu Sans"],
        "font.serif": prof.font_families + ["Times New Roman", "DejaVu Serif"],
        "font.size": prof.body_font_pt,
        "axes.titlesize": prof.body_font_pt + 0.8,
        "axes.labelsize": prof.body_font_pt + 0.3,
        "xtick.labelsize": prof.body_font_pt - 0.3,
        "ytick.labelsize": prof.body_font_pt - 0.3,
        "legend.fontsize": prof.body_font_pt - 0.3,
        "axes.linewidth": 0.65,
        "grid.linewidth": 0.45,
        "lines.linewidth": 1.35,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.8,
        "ytick.major.size": 2.8,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "axes.unicode_minus": False,
        "axes.edgecolor": "#2D3748",
        "axes.labelcolor": "#1A202C",
        "xtick.color": "#2D3748",
        "ytick.color": "#2D3748",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })
    return width_in, prof.panel_label_case


def despine(ax: mpl.axes.Axes, top: bool = True, right: bool = True) -> None:
    if top:
        ax.spines["top"].set_visible(False)
    if right:
        ax.spines["right"].set_visible(False)


def add_panel_label(
    ax: mpl.axes.Axes,
    letter: str,
    case: str = "lower",
    x: float = -0.11,
    y: float = 1.07,
) -> None:
    txt = letter.lower() if case == "lower" else f"({letter.lower()})"
    ax.text(
        x,
        y,
        txt,
        transform=ax.transAxes,
        fontsize=8.8,
        fontweight="bold",
        va="bottom",
        ha="left",
        color="#0F172A",
    )


def save_publication_figure(
    fig: mpl.figure.Figure,
    out_stem: Path,
    dpi: int = 350,
    export_webp: bool = True,
) -> Dict[str, Path]:
    """Export figure simultaneously to 350-DPI PNG, Type-42 editable PDF, SVG, and gallery WebP."""
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    png_path = out_stem.with_suffix(".png")
    pdf_path = out_stem.with_suffix(".pdf")
    svg_path = out_stem.with_suffix(".svg")

    fig.savefig(str(png_path), dpi=dpi, bbox_inches="tight", pad_inches=0.05, facecolor="white")
    fig.savefig(str(pdf_path), bbox_inches="tight", pad_inches=0.05, facecolor="white")
    fig.savefig(str(svg_path), bbox_inches="tight", pad_inches=0.05, facecolor="white")
    # Matplotlib emits a trailing separator on each SVG path line.
    svg_path.write_bytes(b"\n".join(line.rstrip() for line in svg_path.read_bytes().splitlines()) + b"\n")
    plt.close(fig)

    outputs = {"png": png_path, "pdf": pdf_path, "svg": svg_path}
    if export_webp:
        webp_path = out_stem.with_suffix(".webp")
        with Image.open(png_path) as im:
            rgb = im.convert("RGB")
            w, h = rgb.size
            if w > 1800:
                rgb = rgb.resize((1800, int(round(h * 1800.0 / w))), Image.Resampling.LANCZOS)
            rgb.save(str(webp_path), format="WEBP", quality=90, method=6)
        outputs["webp"] = webp_path
    return outputs
