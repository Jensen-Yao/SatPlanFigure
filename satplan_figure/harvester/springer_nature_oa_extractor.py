"""Springer Nature & Nature Portfolio Open-Access High-Res Figure Extractor.

Directly harvests official publisher-grade full-resolution PNG figures (`CC BY 4.0`)
from Nature Communications, Communications Engineering, Nature Machine Intelligence,
Nature Sustainability, Nature Cities, Communications Earth & Environment, and
Satellite Navigation (CAS 1-Top) via OpenAlex + Springer Nature Static Media CDN,
paired with verified captions and our 3-tier content/visual quality gate.
"""

from __future__ import annotations

import re
import time
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests

from ..taxonomy import classify_topics
from .journal_whitelist import match_journal
from .quality_gate import (
    evaluate_caption_quality,
    evaluate_image_quality,
    evaluate_paper_relevance,
    save_optimized_webp,
)

OPENALEX_WORKS_URL = "https://api.openalex.org/works"
EPMC_SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
EPMC_XML_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"

# Official DOI prefixes for Nature Portfolio subjournals & Satellite Navigation (excludes Scientific Reports!)
NATURE_DOI_PREFIXES = [
    "10.1038/s41467",  # Nature Communications
    "10.1038/s44172",  # Communications Engineering
    "10.1038/s44453",  # npj Space Exploration
    "10.1038/s42256",  # Nature Machine Intelligence
    "10.1038/s43247",  # Communications Earth & Environment
    "10.1038/s44284",  # Nature Cities
    "10.1186/s43020",  # Satellite Navigation (CAS 1-Top)
]

NATURE_QUERIES = [
    "satellite constellation scheduling routing optimization",
    "earth observation satellite mission planning coverage",
    "LEO constellation inter-satellite link network",
    "vehicle routing combinatorial optimization scheduling",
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


def _fetch_springer_html_figures(session: requests.Session, doi: str) -> List[Tuple[str, str, str]]:
    """Parse official open-access article HTML from nature.com / link.springer.com for full-res figure URLs & captions."""
    out: List[Tuple[str, str, str]] = []
    try:
        resp = session.get(f"https://doi.org/{doi}", timeout=22, allow_redirects=True)
        if resp.status_code != 200:
            return out
        html = resp.text
    except Exception:
        return out

    # Match <figure> blocks containing //media.springernature.com or https://media.springernature.com images
    fig_blocks = re.findall(r"<figure\b[^>]*>(.*?)</figure>", html, flags=re.DOTALL | re.IGNORECASE)
    for idx, blk in enumerate(fig_blocks, 1):
        m_img = re.search(
            r"((?:https?:)?//media\.springernature\.com/[^\"'\s>,]+_Fig\d+_HTML\.(?:png|jpg|webp))",
            blk,
            flags=re.IGNORECASE,
        )
        if not m_img:
            continue
        raw_url = m_img.group(1)
        if raw_url.startswith("//"):
            raw_url = "https:" + raw_url
        # Upgrade lw685 / m312 thumbnail URLs to /full/ publisher resolution!
        full_url = re.sub(r"media\.springernature\.com/(?:lw\d+|m\d+)/", "media.springernature.com/full/", raw_url)

        m_cap = re.search(r"<figcaption\b[^>]*>(.*?)</figcaption>", blk, flags=re.DOTALL | re.IGNORECASE)
        cap_raw = m_cap.group(1) if m_cap else ""
        cap_clean = re.sub(r"<[^>]+>", " ", cap_raw)
        cap_clean = re.sub(r"\s+", " ", cap_clean).strip()

        m_num = re.search(r"_Fig(\d+)_HTML", full_url, flags=re.IGNORECASE)
        label = f"Fig. {m_num.group(1)}" if m_num else f"Fig. {idx}"
        out.append((label, full_url, cap_clean))
    return out


def harvest_springer_nature_oa(
    figures_dir: Path,
    raw_cache_dir: Path,
    queries: Optional[List[str]] = None,
    max_total_figures: int = 18,
) -> List[Dict[str, object]]:
    """Harvest CC-BY top-journal figures from Nature Portfolio & Satellite Navigation."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    raw_cache_dir.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SatPlanFigure/0.1"
    })

    seen_dois = set()
    collected: List[Dict[str, object]] = []

    for prefix in NATURE_DOI_PREFIXES:
        if len(collected) >= max_total_figures:
            break
        for q in (queries or NATURE_QUERIES):
            if len(collected) >= max_total_figures:
                break
            params = {
                "search": q,
                "filter": f"doi_starts_with:{prefix},is_oa:true",
                "per-page": "18",
                "sort": "relevance_score:desc",
            }
            try:
                resp = session.get(OPENALEX_WORKS_URL, params=params, timeout=20)
                if resp.status_code != 200:
                    continue
                works = resp.json().get("results", [])
            except Exception:
                continue

        for w in works:
            if len(collected) >= max_total_figures:
                break
            doi_raw = (w.get("doi") or "").replace("https://doi.org/", "").strip()
            if not doi_raw or doi_raw in seen_dois:
                continue

            # Gold OA Nature Portfolio / Springer journals default to CC BY 4.0 when is_oa=True
            oa_lic = str((w.get("best_oa_location") or {}).get("license") or "").lower()
            is_gold_oa_prefix = any(
                doi_raw.startswith(p)
                for p in ("10.1038/s41467", "10.1038/s44172", "10.1038/s44453", "10.1038/s43247", "10.1186/s43020")
            )
            if not is_gold_oa_prefix and ("cc-by" not in oa_lic and "cc0" not in oa_lic):
                continue
            license_badge = "CC BY 4.0" if "nc" not in oa_lic else "CC BY-NC 4.0"

            src = (w.get("primary_location") or {}).get("source") or {}
            jm = match_journal(src.get("display_name"), src.get("issn") or [])
            if not jm:
                continue
            canonical_journal, tier_id, extra_thresh = jm

            title = (w.get("title") or "").strip()
            abstract = _reconstruct_abstract(w.get("abstract_inverted_index"))
            rel = evaluate_paper_relevance(title, abstract, extra_threshold=extra_thresh)
            if not rel.passed:
                continue

            seen_dois.add(doi_raw)
            fig_tuples = _fetch_springer_html_figures(session, doi_raw)
            if not fig_tuples:
                continue

            scored_figs = []
            for label, furl, cap in fig_tuples:
                full_cap = f"{label}: {cap}" if cap and not cap.lower().startswith("fig") else cap
                passed_cap, cap_score, fig_type, cleaned_cap = evaluate_caption_quality(full_cap, title)
                if passed_cap:
                    scored_figs.append((cap_score, label, furl, cleaned_cap, fig_type))
            scored_figs.sort(key=lambda x: x[0], reverse=True)

            year = int(w.get("publication_year") or 2025)
            authors = ", ".join(
                a.get("author", {}).get("display_name", "")
                for a in (w.get("authorships") or [])[:5]
                if a.get("author", {}).get("display_name")
            )
            if len(w.get("authorships") or []) > 5:
                authors += " et al."

            taken = 0
            slug_doi = re.sub(r"[^a-z0-9]+", "_", doi_raw.lower()).strip("_")
            for cap_score, label, furl, cleaned_cap, fig_type in scored_figs[:3]:
                if taken >= 2 or len(collected) >= max_total_figures:
                    break
                try:
                    ir = session.get(furl, timeout=25)
                    if ir.status_code != 200 or len(ir.content) < 20_000:
                        continue
                except Exception:
                    continue

                fnum = re.sub(r"[^0-9]+", "", label) or str(taken + 1)
                raw_file = raw_cache_dir / f"sn_{slug_doi}_f{fnum}.png"
                raw_file.write_bytes(ir.content)

                iq = evaluate_image_quality(raw_file)
                if not iq.passed:
                    continue

                uid = f"sn_{slug_doi[-22:]}_f{fnum}"
                webp_rel = f"figures/{uid}.webp"
                webp_abs = figures_dir / f"{uid}.webp"
                dims = save_optimized_webp(raw_file, webp_abs)
                if not dims:
                    continue

                fig_topics = classify_topics(f"{title} {cleaned_cap} {abstract}") or rel.topics
                combined_quality = round(min(99.5, iq.score * 0.72 + cap_score * 0.95 + 3.0), 1)

                collected.append({
                    "id": uid,
                    "source_kind": "nature-springer-oa",
                    "title": title,
                    "caption": cleaned_cap,
                    "figure_label": label,
                    "authors": authors,
                    "journal": canonical_journal,
                    "journal_tier": tier_id,
                    "year": year,
                    "doi": doi_raw,
                    "paper_url": f"https://doi.org/{doi_raw}",
                    "license": license_badge,
                    "topics": fig_topics[:4],
                    "figure_type": fig_type,
                    "image": webp_rel,
                    "width": dims[0],
                    "height": dims[1],
                    "quality_score": combined_quality,
                    "visual_metrics": {
                        "sharpness": iq.sharpness,
                        "colorfulness": iq.colorfulness,
                        "white_ratio": iq.white_ratio,
                    },
                })
                taken += 1
            time.sleep(0.3)

    return collected
