"""EuropePMC Open-Access top-journal figure extractor.

Targets whitelisted journals (Nature Communications, Science Advances, Communications Engineering,
Communications Earth & Environment, Nature Sustainability, Satellite Navigation, Space: Science & Technology,
International Journal of Applied Earth Observation and Geoinformation, Geo-spatial Information Science,
IEEE JSTARS, EJOR/COR OA articles, etc.) with explicit Creative Commons open-access licenses
and clean structured JATS XML `<fig>` captions.
"""

from __future__ import annotations

import io
import re
import tarfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional

import fitz  # PyMuPDF
import requests

from ..taxonomy import classify_topics
from .journal_whitelist import match_journal
from .quality_gate import (
    evaluate_caption_quality,
    evaluate_image_quality,
    evaluate_paper_relevance,
    save_optimized_webp,
)

EPMC_SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
EPMC_XML_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
NCBI_OA_API = "https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi?id={pmcid}"

DEFAULT_QUERIES = [
    '(JOURNAL:"Nature Communications" OR JOURNAL:"Communications Engineering" OR JOURNAL:"Science Advances" OR JOURNAL:"Nature Machine Intelligence" OR JOURNAL:"Nature Cities" OR JOURNAL:"Nature Sustainability") AND (satellite OR constellation OR "mission planning" OR scheduling OR routing OR optimization) AND OPEN_ACCESS:y',
    '(JOURNAL:"Satellite Navigation" OR JOURNAL:"Space: Science & Technology" OR JOURNAL:"Geo-spatial Information Science" OR JOURNAL:"International Journal of Digital Earth") AND (constellation OR scheduling OR orbit OR routing OR grid OR planning OR positioning) AND OPEN_ACCESS:y',
    '("earth observation satellite" OR "agile satellite" OR "satellite mission planning" OR "satellite scheduling") AND (scheduling OR planning OR optimization OR heuristic OR "time window") AND OPEN_ACCESS:y',
    '("satellite constellation" OR "inter-satellite link" OR "LEO constellation") AND (routing OR scheduling OR networking OR downlink OR "ground station") AND OPEN_ACCESS:y',
    '("adaptive large neighborhood search" OR "ALNS" OR "branch-and-price" OR "column generation") AND (scheduling OR routing OR satellite OR "time window") AND OPEN_ACCESS:y',
    '("discrete global grid" OR "area target" OR "strip planning" OR "coverage optimization") AND (satellite OR constellation OR scheduling) AND OPEN_ACCESS:y',
]


def _elem_text(elem: Optional[ET.Element]) -> str:
    if elem is None:
        return ""
    return " ".join("".join(elem.itertext()).split())


def _local_tag(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def _download_single_pmc_figure(
    session: requests.Session,
    pmcid: str,
    href: str,
    out_dir: Path,
    fig_id: str,
) -> Optional[Path]:
    """Fetch high-resolution figure directly from EuropePMC / PMC binary endpoints without downloading huge tgz."""
    clean_href = href.strip().lstrip("/")
    stem = Path(clean_href).stem
    candidates = []
    if Path(clean_href).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".gif"):
        candidates.append(f"https://europepmc.org/articles/{pmcid}/bin/{clean_href}")
    candidates.extend([
        f"https://europepmc.org/articles/{pmcid}/bin/{stem}.jpg",
        f"https://europepmc.org/articles/{pmcid}/bin/{stem}.png",
        f"https://www.ncbi.nlm.nih.gov/pmc/articles/{pmcid}/bin/{stem}.jpg",
    ])
    for url in candidates:
        try:
            r = session.get(url, timeout=18)
            if r.status_code == 200 and len(r.content) > 18_000 and r.headers.get("Content-Type", "").startswith("image"):
                ext = ".png" if "png" in r.headers.get("Content-Type", "") else ".jpg"
                dst = out_dir / f"{fig_id}{ext}"
                dst.write_bytes(r.content)
                return dst
        except Exception:
            continue
    return None


def _resolve_pmc_tgz_url(session: requests.Session, pmcid: str) -> Optional[str]:
    try:
        resp = session.get(NCBI_OA_API.format(pmcid=pmcid), timeout=15)
        if resp.status_code != 200:
            return None
        root = ET.fromstring(resp.text)
        for link in root.iter():
            if _local_tag(link.tag) == "link" and link.attrib.get("format") == "tgz":
                href = link.attrib.get("href", "")
                if href.startswith("ftp://ftp.ncbi.nlm.nih.gov/"):
                    return href.replace("ftp://ftp.ncbi.nlm.nih.gov/", "https://ftp.ncbi.nlm.nih.gov/", 1)
                return href
    except Exception:
        return None
    return None


def harvest_europepmc(
    figures_dir: Path,
    raw_cache_dir: Path,
    queries: Optional[List[str]] = None,
    max_papers_per_query: int = 35,
    max_figures_per_paper: int = 2,
    max_total_figures: int = 26,
) -> List[Dict[str, object]]:
    """Harvest and quality-gate top-journal OA figures via EuropePMC JATS XML + direct figure endpoints."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    raw_cache_dir.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    session.headers.update({"User-Agent": "SatPlanFigure-Harvester/0.1 (Academic Research)"})

    seen_pmcids = set()
    collected: List[Dict[str, object]] = []

    for q in (queries or DEFAULT_QUERIES):
        if len(collected) >= max_total_figures:
            break
        params = {
            "query": q,
            "resultType": "core",
            "pageSize": str(max_papers_per_query),
            "format": "json",
        }
        try:
            resp = session.get(EPMC_SEARCH_URL, params=params, timeout=25)
            if resp.status_code != 200:
                continue
            results = resp.json().get("resultList", {}).get("result", [])
        except Exception:
            continue

        for item in results:
            if len(collected) >= max_total_figures:
                break
            pmcid = item.get("pmcid")
            if not pmcid or pmcid in seen_pmcids:
                continue
            seen_pmcids.add(pmcid)

            journal_title = item.get("journalInfo", {}).get("journal", {}).get("title", "")
            issn = item.get("journalInfo", {}).get("journal", {}).get("issn", "")
            essn = item.get("journalInfo", {}).get("journal", {}).get("essn", "")
            issns = [x for x in (issn, essn) if x]

            jmatch = match_journal(journal_title, issns)
            if not jmatch:
                continue
            canonical_journal, tier_id, extra_thresh = jmatch

            title = (item.get("title") or "").strip()
            abstract = (item.get("abstractText") or "").strip()
            rel = evaluate_paper_relevance(title, abstract, extra_threshold=extra_thresh)
            if not rel.passed:
                continue

            try:
                xml_resp = session.get(EPMC_XML_URL.format(pmcid=pmcid), timeout=20)
                if xml_resp.status_code != 200:
                    continue
                root = ET.fromstring(xml_resp.text)
            except Exception:
                continue

            # Check CC license across any namespace
            lic_chunks = []
            for el in root.iter():
                if _local_tag(el.tag) in ("license", "permissions"):
                    lic_chunks.append(_elem_text(el))
            low_lic = " ".join(lic_chunks).lower()
            if not any(k in low_lic for k in ("creativecommons", "cc by", "cc-by", "cc0")):
                continue
            license_badge = "CC BY 4.0" if "4.0" in low_lic else "CC BY"
            if "by-nc" in low_lic or "non-commercial" in low_lic:
                license_badge = "CC BY-NC 4.0"

            # Extract <fig> elements across any XML namespace
            candidate_specs = []
            fig_counter = 0
            for fig_el in root.iter():
                if _local_tag(fig_el.tag) != "fig":
                    continue
                fig_counter += 1
                fig_id = fig_el.attrib.get("id", f"fig{fig_counter}")
                label = ""
                cap_text = ""
                href = ""
                for child in fig_el.iter():
                    ctag = _local_tag(child.tag)
                    if ctag == "label" and not label:
                        label = _elem_text(child)
                    elif ctag == "caption" and not cap_text:
                        cap_text = _elem_text(child)
                    elif ctag == "graphic" and not href:
                        for ak, av in child.attrib.items():
                            if ak.endswith("href"):
                                href = av
                                break
                label = label or f"Figure {fig_counter}"
                full_cap = f"{label}: {cap_text}" if cap_text and not cap_text.startswith(label) else cap_text
                passed_cap, cap_score, fig_type, cleaned_cap = evaluate_caption_quality(full_cap, title)
                if not passed_cap or not href:
                    continue
                candidate_specs.append({
                    "fig_id": fig_id,
                    "label": label,
                    "caption": cleaned_cap,
                    "cap_score": cap_score,
                    "fig_type": fig_type,
                    "href": href,
                })

            if not candidate_specs:
                continue

            candidate_specs.sort(key=lambda s: s["cap_score"], reverse=True)
            paper_raw_dir = raw_cache_dir / pmcid
            paper_raw_dir.mkdir(parents=True, exist_ok=True)

            doi = item.get("doi", "")
            year = int(item.get("pubYear") or 2025)
            authors = item.get("authorString", "")

            taken = 0
            for spec in candidate_specs[: max_figures_per_paper + 2]:
                if taken >= max_figures_per_paper or len(collected) >= max_total_figures:
                    break
                local_img = _download_single_pmc_figure(session, pmcid, spec["href"], paper_raw_dir, spec["fig_id"])
                if not local_img or not local_img.exists():
                    continue
                iq = evaluate_image_quality(local_img)
                if not iq.passed:
                    continue

                uid = f"pmc_{pmcid.lower()}_{re.sub(r'[^a-z0-9]+', '', spec['fig_id'].lower())}"
                webp_rel = f"figures/{uid}.webp"
                webp_abs = figures_dir / f"{uid}.webp"
                dims = save_optimized_webp(local_img, webp_abs)
                if not dims:
                    continue

                fig_topics = classify_topics(f"{title} {spec['caption']} {abstract}") or rel.topics
                combined_quality = round(min(99.0, iq.score * 0.72 + spec["cap_score"] * 0.95), 1)

                collected.append({
                    "id": uid,
                    "source_kind": "journal-oa",
                    "title": title,
                    "caption": spec["caption"],
                    "figure_label": spec["label"],
                    "authors": authors,
                    "journal": canonical_journal,
                    "journal_tier": tier_id,
                    "year": year,
                    "doi": doi,
                    "paper_url": f"https://doi.org/{doi}" if doi else f"https://europepmc.org/article/PMC/{pmcid}",
                    "pmcid": pmcid,
                    "license": license_badge,
                    "topics": fig_topics[:4],
                    "figure_type": spec["fig_type"],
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
            time.sleep(0.15)

    return collected
