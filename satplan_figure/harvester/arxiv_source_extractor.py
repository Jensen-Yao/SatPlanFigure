r"""OpenAlex + arXiv e-print LaTeX vector source extractor.

Finds papers published in top whitelisted journals (e.g., IEEE TAES, IEEE TGRS, EJOR,
Computers & Operations Research, Operations Research, Transportation Science,
Aerospace Science and Technology, Swarm and Evolutionary Computation) that also
have an open arXiv e-print source tarball (`arxiv.org/e-print/<id>`), extracts original
vector PDF/EPS/TikZ figures and `\caption{...}` directly from LaTeX source, checks
Creative Commons open licenses on arXiv, and runs the 3-tier quality gate.
"""

from __future__ import annotations

import io
import re
import tarfile
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import fitz  # PyMuPDF
import requests

from ..taxonomy import classify_topics
from .journal_whitelist import ISSN_MAP, match_journal
from .quality_gate import (
    evaluate_caption_quality,
    evaluate_image_quality,
    evaluate_paper_relevance,
    save_optimized_webp,
)

OPENALEX_WORKS_URL = "https://api.openalex.org/works"
ARXIV_ABS_URL = "https://arxiv.org/abs/{arxiv_id}"
ARXIV_EPRINT_URL = "https://arxiv.org/e-print/{arxiv_id}"

OPENALEX_SEARCH_QUERIES = [
    "agile earth observation satellite scheduling time window",
    "satellite mission planning adaptive large neighborhood search",
    "satellite constellation inter-satellite link routing scheduling",
    "satellite imaging data downlink scheduling onboard memory",
    "earth observation grid coverage optimization strip planning",
    "ground station TT&C scheduling satellite",
    "adaptive large neighborhood search time windows routing scheduling",
    "branch and price vehicle routing scheduling time windows",
]


def _reconstruct_abstract(inverted_index: Optional[Dict[str, List[int]]]) -> str:
    if not inverted_index:
        return ""
    words: List[Tuple[int, str]] = []
    for token, positions in inverted_index.items():
        for pos in positions:
            words.append((pos, token))
    words.sort(key=lambda x: x[0])
    return " ".join(w for _, w in words)


def _extract_arxiv_id(work: Dict[str, object]) -> Optional[str]:
    ids = work.get("ids") or {}
    candidates = [str(ids.get("arxiv") or "")]
    for loc in work.get("locations") or []:
        candidates.append(str(loc.get("landing_page_url") or ""))
        candidates.append(str(loc.get("pdf_url") or ""))
    for url in candidates:
        m = re.search(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})", url)
        if m:
            return m.group(1)
    return None


def _check_arxiv_cc_license(session: requests.Session, arxiv_id: str) -> Optional[str]:
    """Verify if the arXiv e-print carries a Creative Commons / CC0 license."""
    try:
        resp = session.get(ARXIV_ABS_URL.format(arxiv_id=arxiv_id), timeout=20)
        if resp.status_code != 200:
            return None
        html = resp.text.lower()
        if "creativecommons.org/licenses/by/4.0" in html:
            return "CC BY 4.0"
        if "creativecommons.org/licenses/by-sa/4.0" in html:
            return "CC BY-SA 4.0"
        if "creativecommons.org/licenses/by-nc-sa/4.0" in html:
            return "CC BY-NC-SA 4.0"
        if "creativecommons.org/licenses/by-nc-nd/4.0" in html:
            return "CC BY-NC-ND 4.0"
        if "creativecommons.org/publicdomain/zero/1.0" in html:
            return "CC0 1.0"
    except Exception:
        return None
    return None


def _parse_latex_figure_blocks(tex_content: str) -> List[Tuple[List[str], str, bool]]:
    """Extract (included_graphic_paths, caption_text, has_tikz) from LaTeX figure environments."""
    # Strip LaTeX comments
    lines = [re.sub(r"(?<!\\)%.*$", "", ln) for ln in tex_content.splitlines()]
    clean_tex = "\n".join(lines)

    blocks = re.findall(r"\\begin\{figure\*?\}(.*?)\\end\{figure\*?\}", clean_tex, flags=re.DOTALL)
    parsed = []
    for blk in blocks:
        graphics = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", blk)
        has_tikz = "\\begin{tikzpicture}" in blk
        # Match \caption{...} handling one level of nested braces
        m_cap = re.search(r"\\caption(?:\[[^\]]*\])?\{((?:[^{}]|\{[^{}]*\})*)\}", blk, flags=re.DOTALL)
        if not m_cap:
            continue
        caption = m_cap.group(1).strip()
        if graphics:
            parsed.append((graphics, caption, has_tikz))
    return parsed


def _extract_figures_from_arxiv_tar(
    raw_bytes: bytes,
    arxiv_id: str,
    paper_title: str,
    out_raw_dir: Path,
    max_figs: int = 2,
) -> List[Dict[str, object]]:
    """Unpack arXiv e-print tar.gz, match figures to captions, and render vector PDFs at 300 DPI."""
    results = []
    try:
        tf = tarfile.open(fileobj=io.BytesIO(raw_bytes), mode="r:*")
    except Exception:
        return results

    members = [m for m in tf.getmembers() if m.isfile()]
    tex_texts = []
    file_index: Dict[str, tarfile.TarInfo] = {}
    stem_index: Dict[str, List[tarfile.TarInfo]] = {}

    for m in members:
        norm_path = m.name.replace("\\", "/").lstrip("./")
        low_path = norm_path.lower()
        if low_path.endswith(".tex"):
            try:
                tex_texts.append(tf.extractfile(m).read().decode("utf-8", errors="ignore"))
            except Exception:
                pass
        elif Path(low_path).suffix in (".pdf", ".png", ".jpg", ".jpeg"):
            file_index[low_path] = m
            stem = Path(low_path).stem
            stem_index.setdefault(stem, []).append(m)

    candidates = []
    for tex in tex_texts:
        for graphics, raw_cap, has_tikz in _parse_latex_figure_blocks(tex):
            # Skip multi-subfile figures (>2 separate includegraphics) because a single sub-file lacks whole-figure context
            if len(graphics) != 1:
                continue
            gpath = graphics[0].strip().replace("\\", "/").lstrip("./")
            passed_cap, cap_score, fig_type, cleaned_cap = evaluate_caption_quality(raw_cap, paper_title)
            if not passed_cap:
                continue
            candidates.append((cap_score, gpath, cleaned_cap, fig_type, has_tikz))

    candidates.sort(key=lambda x: x[0], reverse=True)
    out_raw_dir.mkdir(parents=True, exist_ok=True)

    used_members = set()
    for idx, (cap_score, gpath, cleaned_cap, fig_type, has_tikz) in enumerate(candidates):
        if len(results) >= max_figs:
            break
        g_low = gpath.lower()
        matched_m = file_index.get(g_low)
        if not matched_m:
            for ext in (".pdf", ".png", ".jpg", ".jpeg"):
                if (g_low + ext) in file_index:
                    matched_m = file_index[g_low + ext]
                    break
        if not matched_m:
            g_stem = Path(g_low).stem
            if g_stem in stem_index:
                # Prefer vector PDF first!
                opts = sorted(stem_index[g_stem], key=lambda m: 0 if m.name.lower().endswith(".pdf") else 1)
                matched_m = opts[0]
        if not matched_m or matched_m.name in used_members:
            continue
        used_members.add(matched_m.name)

        ext = Path(matched_m.name).suffix.lower()
        fbytes = tf.extractfile(matched_m).read()
        is_vector = ext == ".pdf"
        rendered_path = out_raw_dir / f"arxiv_{arxiv_id.replace('.', '_')}_{idx}.png"

        try:
            if is_vector:
                doc = fitz.open(stream=fbytes, filetype="pdf")
                if len(doc) != 1:
                    doc.close()
                    continue
                rect = doc[0].rect
                max_dim_pt = max(rect.width, rect.height, 1.0)
                target_dpi = int(min(320, max(120, round(2000.0 * 72.0 / max_dim_pt))))
                pix = doc[0].get_pixmap(dpi=target_dpi, alpha=False)
                pix.save(str(rendered_path))
                doc.close()
            else:
                rendered_path.write_bytes(fbytes)
        except Exception:
            continue

        iq = evaluate_image_quality(rendered_path)
        if not iq.passed:
            continue

        results.append({
            "rendered_path": rendered_path,
            "caption": cleaned_cap,
            "cap_score": cap_score,
            "fig_type": fig_type,
            "is_vector_source": is_vector,
            "has_tikz": has_tikz,
            "iq": iq,
        })

    tf.close()
    return results


def harvest_openalex_arxiv(
    figures_dir: Path,
    raw_cache_dir: Path,
    queries: Optional[List[str]] = None,
    max_total_figures: int = 25,
) -> List[Dict[str, object]]:
    """Harvest vector-grade figures from whitelisted top-journal papers with CC-licensed arXiv sources."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    raw_cache_dir.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    session.headers.update({"User-Agent": "SatPlanFigure-Harvester/0.1 (mailto:research@satplanfigure.org)"})

    seen_arxiv = set()
    collected: List[Dict[str, object]] = []

    for q in (queries or OPENALEX_SEARCH_QUERIES):
        if len(collected) >= max_total_figures:
            break
        params = {
            "search": q,
            "filter": "from_publication_date:2020-01-01,indexed_in:arxiv",
            "per-page": "40",
            "sort": "relevance_score:desc",
        }
        try:
            resp = session.get(OPENALEX_WORKS_URL, params=params, timeout=25)
            if resp.status_code != 200:
                continue
            works = resp.json().get("results", [])
        except Exception:
            continue

        for w in works:
            if len(collected) >= max_total_figures:
                break
            arxiv_id = _extract_arxiv_id(w)
            if not arxiv_id or arxiv_id in seen_arxiv:
                continue

            # Check primary or any published journal location against strict whitelist
            matched_journal_info = None
            all_locs = []
            if w.get("primary_location"):
                all_locs.append(w["primary_location"])
            all_locs.extend(w.get("locations") or [])

            for loc in all_locs:
                src = loc.get("source") or {}
                jname = src.get("display_name") or ""
                jissns = src.get("issn") or []
                jm = match_journal(jname, jissns)
                if jm:
                    matched_journal_info = jm
                    break

            if not matched_journal_info:
                continue

            seen_arxiv.add(arxiv_id)
            canonical_journal, tier_id, extra_thresh = matched_journal_info
            title = (w.get("title") or "").strip()
            abstract = _reconstruct_abstract(w.get("abstract_inverted_index"))

            rel = evaluate_paper_relevance(title, abstract, extra_threshold=extra_thresh)
            if not rel.passed:
                continue

            cc_license = _check_arxiv_cc_license(session, arxiv_id)
            if not cc_license:
                continue

            # Download arXiv e-print source tarball
            try:
                er = session.get(ARXIV_EPRINT_URL.format(arxiv_id=arxiv_id), timeout=40)
                if er.status_code != 200 or len(er.content) > 35_000_000:
                    continue
            except Exception:
                continue

            extracted = _extract_figures_from_arxiv_tar(
                er.content, arxiv_id, title, raw_cache_dir / f"arxiv_{arxiv_id.replace('.', '_')}", max_figs=2
            )
            if not extracted:
                continue

            doi_raw = (w.get("doi") or "").replace("https://doi.org/", "").strip()
            year = int(w.get("publication_year") or 2025)
            authors = ", ".join(
                a.get("author", {}).get("display_name", "")
                for a in (w.get("authorships") or [])[:5]
                if a.get("author", {}).get("display_name")
            )
            if len(w.get("authorships") or []) > 5:
                authors += " et al."

            for f_idx, fig in enumerate(extracted, 1):
                if len(collected) >= max_total_figures:
                    break
                uid = f"arxiv_{arxiv_id.replace('.', '_')}_f{f_idx}"
                webp_rel = f"figures/{uid}.webp"
                webp_abs = figures_dir / f"{uid}.webp"
                dims = save_optimized_webp(fig["rendered_path"], webp_abs)
                if not dims:
                    continue

                iq = fig["iq"]
                fig_topics = classify_topics(f"{title} {fig['caption']} {abstract}") or rel.topics
                vector_bonus = 4.0 if fig["is_vector_source"] else 0.0
                combined_quality = round(min(99.5, iq.score * 0.72 + fig["cap_score"] * 0.95 + vector_bonus), 1)

                collected.append({
                    "id": uid,
                    "source_kind": "arxiv-eprint-vector" if fig["is_vector_source"] else "arxiv-eprint",
                    "title": title,
                    "caption": fig["caption"],
                    "figure_label": f"Figure ({arxiv_id})",
                    "authors": authors,
                    "journal": canonical_journal,
                    "journal_tier": tier_id,
                    "year": year,
                    "doi": doi_raw,
                    "arxiv_id": arxiv_id,
                    "paper_url": f"https://doi.org/{doi_raw}" if doi_raw else f"https://arxiv.org/abs/{arxiv_id}",
                    "license": cc_license,
                    "topics": fig_topics[:4],
                    "figure_type": fig["fig_type"],
                    "image": webp_rel,
                    "width": dims[0],
                    "height": dims[1],
                    "quality_score": combined_quality,
                    "is_vector_origin": fig["is_vector_source"],
                    "visual_metrics": {
                        "sharpness": iq.sharpness,
                        "colorfulness": iq.colorfulness,
                        "white_ratio": iq.white_ratio,
                    },
                })
            time.sleep(0.4)

    return collected
