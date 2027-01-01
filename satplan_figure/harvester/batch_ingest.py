"""Multi-process OpenCV Structural Gate, Strict Domain-Purity Filter & dHash Deduplicator.

Screens candidates for the 10 target research directions (Satellite Mission Planning,
Grid/Heatmap Satellite Planning, Constellation Networking, Imaging & Downlink, TT&C & RS
Distribution, Operations Research, Resource Scheduling, ALNS, Heuristics, Intelligent
Optimization) while rejecting plain bar/line plots and removing any off-topic pollution.
"""

from __future__ import annotations

import json
import os
import re
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image

from ..taxonomy import classify_topics
from .admission import removed_ids, validate_item
from .structural_gate import evaluate_figure_structure_and_quality, save_compact_gallery_webp

DEDICATED_DOMAIN_JOURNALS = {
    "Satellite Navigation",
    "Astrodynamics",
    "Aerospace",
    "IEEE Transactions on Aerospace and Electronic Systems",
    "Acta Astronautica",
    "Aerospace Science and Technology",
    "Chinese Journal of Aeronautics",
    "Space: Science & Technology",
    "Journal of Guidance, Control, and Dynamics",
    "Journal of Spacecraft and Rockets",
    "Journal of Aerospace Information Systems",
    "GPS Solutions",
    "Operations Research",
    "Management Science",
    "Manufacturing & Service Operations Management",
    "Transportation Science",
    "INFORMS Journal on Computing",
    "European Journal of Operational Research",
    "Transportation Research Part B",
    "Transportation Research Part C",
    "Transportation Research Part E",
    "Omega",
    "Computers & Operations Research",
    "EURO J. Transp. Logist.",
    "OR Spectrum",
    "IISE Transactions",
    "Computers & Industrial Engineering",
    "International Journal of Production Research",
    "Annals of Operations Research",
    "Journal of Heuristics",
    "Journal of Scheduling",
    "Flexible Services and Manufacturing Journal",
    "Journal of Combinatorial Optimization",
    "Memetic Computing",
    "Swarm and Evolutionary Computation",
    "IEEE Transactions on Evolutionary Computation",
    "Engineering Optimization",
}

OFFTOPIC_VETO_RE = re.compile(
    r"\b("
    r"satellite\s+cell\w*|stem\s+cell\w*|t-cell\w*|b-cell\w*|cancer|tumou?r|carcinoma|oncolog\w*|"
    r"patient\w*|clinical|surgical|surgery|nephrostomy|percutaneous|catheter|endoscop\w*|biopsy|lesion|"
    r"pathology|diagnosis|diagnostic|disease\w*|syndrome|diabetes|cardiac|heart|lung|liver|kidney|renal|"
    r"retinal|ocular|dental|orthopedic|rehabilitation|hospital|healthcare|medical|physician|nurse|"
    r"drug\w*|molecular|molecule\w*|protein\w*|peptide\w*|proteomic\w*|genome|genomic\w*|dna\b|rna\b|mrna\b|trna\b|"
    r"synthetase\w*|enzyme\w*|cataly\w*|photocataly\w*|electrocataly\w*|ammonium|ion\s+transport|electron\s+transport|"
    r"virome|microbiome|plankton\w*|phage|bacteria\w*|microbial|bovine|mouse|mice|zebrafish|drosophila|"
    r"arabidopsis|crop\w*|wheat|maize|rice\s+paddy|chlorophyll|soil\s+organic|forest\s+biomass|hydrometeorolog\w*|drought|"
    r"snow\s+mass|glacier|sea\s+ice|sea\s+surface\s+temperature|land\s+surface\s+temperature|ocean\s+color|"
    r"metasurface\w*|liquid\s+crystal\w*|subterahertz|plasmon\w*|nanoparticle\w*|nanowire\w*|perovskite|quantum\s+dot\w*|"
    r"ferroelectric|superconduct\w*|tokamak|galaxy|exoplanet|black\s+hole|cosmolog\w*|neutrino|natural\s+satellite|"
    r"ood\s+detection|out-of-distribution|style\s+transfer|super-resolution|denoising|deblurring|inpainting|"
    r"face\s+recognition|person\s+re-identification|talking\s+head|avatar|text-to-image|text-to-video|photo\s+editing|image\s+editing|"
    r"speech\s+recognition|audio\s+generation|music\s+generation|sentiment|jailbreak|backdoor\s+attack\w*|question\s+answering|"
    r"zero-shot\s+information\s+extraction|machine\s+translation|masked\s+autoencoder|"
    r"kitchen|household|tabletop|grasping|dexterous|robotic\s+manipulation|multi-task\s+manipulation|humanoid|quadruped|"
    r"malaria|parasite\w*|plasmodium|schizogony|solar\s+wind|coronal\s+mass|\bcme\b|eddy|eddies|beaufort\s+sea|"
    r"tidal\s+amplitude\w*|earthquake\w*|tectonic\w*|volcan\w*|memristor|photovoltaic|\bpv\s+plant\w*|kaiC|"
    r"quorum\s+sensing|gene\s+regulatory|phylogenet\w*|paleoclimate|sediment\w*|mineral\w*"
    r")\b",
    re.IGNORECASE,
)

BROAD_VENUE_DOMAIN_RE = re.compile(
    r"\b("
    r"satellit\w*|constellation\w*|spacecraft\w*|cubesat\w*|nanosat\w*|aeos\b|leo\b|meo\b|sagin\b|space[- ]air[- ]ground|"
    r"inter[- ]satellite|\bisl\b|\bisls\b|downlink\w*|tt&c|ground\s+station\w*|gnss|dggs\b|discrete\s+global\s+grid|"
    r"swath\w*|attitude\s+slew\w*|observation\s+strip\w*|orbital\s+plane\w*|"
    r"schedul\w*|timetabl\w*|rostering|dispatch\w*|vehicle\s+routing|\bvrp\w*|\btsp\b|orienteering|"
    r"pickup\s+and\s+delivery|job[- ]shop|\bfjsp\b|flow[- ]shop|disjunctive|makespan|tardiness|"
    r"alns\b|neighborhood\s+search|destroy\s+and\s+repair|tabu\s+search|simulated\s+annealing|memetic|"
    r"branch[- ]and[- ]price|branch[- ]and[- ]bound|branch[- ]and[- ]cut|column\s+generation|benders|"
    r"lagrangian|cutting\s+plane\w*|mixed[- ]integer|\bmilp\b|\bminlp\b|integer\s+programming|linear\s+programming|"
    r"combinatorial\s+optimization|neural\s+combinatorial|pareto|multi[- ]objective|many[- ]objective|"
    r"nsga\w*|moea\w*|evolutionary\s+algorithm\w*|genetic\s+algorithm\w*|ant\s+colony|particle\s+swarm|bee\s+colony|"
    r"hyper[- ]heuristic\w*|matheuristic\w*|metaheuristic\w*|resource\s+allocat\w*|task\s+allocat\w*|"
    r"mission\s+plan\w*|uav\s+path|uav\s+trajectory|uav\s+task|multi[- ]uav|multi[- ]agent\s+path|\bmapf\b|"
    r"fleet|logistics|supply\s+chain|transportation\s+network|traffic\s+signal|knapsack|bin\s+packing|"
    r"bipartite\s+matching|network\s+flow|multicommodity\s+flow|routing\s+in|routing\s+protocol|routing\s+optimization|dynamic\s+routing|qos[- ]aware\s+routing"
    r")\b",
    re.IGNORECASE,
)

RS_STRICT_RE = re.compile(
    r"\b(schedul\w*|plan\w*|constellation\w*|rout\w*|downlink\w*|tt&c|isl\b|handover|grid|dggs|swath|slew\w*|optim\w*|allocat\w*|gnss|orbit\w*|spacecraft|cubesat)\b",
    re.IGNORECASE,
)


def is_strictly_domain_pure(title: str, caption: str, journal: str) -> bool:
    full = f"{title} {caption}"
    if OFFTOPIC_VETO_RE.search(full):
        return False
    if journal in DEDICATED_DOMAIN_JOURNALS:
        return True
    if journal == "Remote Sensing":
        return bool(RS_STRICT_RE.search(title))
    return bool(BROAD_VENUE_DOMAIN_RE.search(title))


def infer_fallback_topics(title: str, caption: str, journal: str) -> List[str]:
    low = f"{title} {caption} {journal}".lower()
    if any(k in low for k in ("satellite", "constellation", "orbit", "spacecraft", "gnss", "leo", "cubesat")):
        if any(k in low for k in ("constellation", "isl", "routing", "network", "gnss")):
            return ["constellation-networking", "sat-mission-planning"]
        return ["sat-mission-planning"]
    if any(k in low for k in ("schedul", "timetabl", "job", "allocat", "dispatch", "makespan")):
        return ["resource-scheduling", "operations-research"]
    if any(k in low for k in ("heuristic", "search", "annealing", "tabu", "neighborhood")):
        return ["heuristic-algorithms", "operations-research"]
    if any(k in low for k in ("evolutionary", "pareto", "multi-objective", "genetic", "swarm", "reinforcement")):
        return ["intelligent-optimization"]
    return ["operations-research", "resource-scheduling"]


def _compute_dhash(image_path: Path) -> int:
    with Image.open(image_path) as im:
        gray = im.convert("L").resize((9, 8), Image.Resampling.BILINEAR)
        px = list(gray.getdata())
    bits = 0
    for row in range(8):
        off = row * 9
        for col in range(8):
            bits = (bits << 1) | (1 if px[off + col] > px[off + col + 1] else 0)
    return bits


def _process_one_candidate(args: Tuple[Dict[str, object], str]) -> Optional[Dict[str, object]]:
    cand, figs_dir_str = args
    title = str(cand.get("title") or "")
    caption = str(cand.get("caption") or "")
    journal = str(cand.get("journal") or "")

    if not is_strictly_domain_pure(title, caption, journal):
        return None

    src_path = Path(str(cand["local_file"]))
    if not src_path.exists():
        return None

    is_curated_arch = cand.get("source_kind") == "curated-arch"
    audit = evaluate_figure_structure_and_quality(
        src_path,
        caption=caption,
        paper_title=title,
        fig_number_hint=int(cand.get("fig_num") or 0),
        require_high_design=True,
    )
    if not audit.passed:
        return None

    try:
        dhash = _compute_dhash(src_path)
        uid = str(cand["id"])
        dst_webp = Path(figs_dir_str) / f"{uid}.webp"
        w, h = save_compact_gallery_webp(src_path, dst_webp, max_width=1160)
    except Exception:
        return None

    topics = classify_topics(f"{title} {title} {caption}")
    if not topics:
        topics = infer_fallback_topics(title, caption, journal)

    fig_type = str(cand.get("forced_figure_type") or audit.figure_type)
    is_struct = audit.is_structural or is_curated_arch

    return {
        "id": uid,
        "source_kind": cand.get("source_kind", "journal-oa"),
        "title": title,
        "caption": caption,
        "figure_label": f"Fig. {cand.get('fig_num', 1)}",
        "authors": cand.get("authors", ""),
        "journal": journal,
        "journal_tier": cand.get("journal_tier", "cas-2"),
        "year": int(cand.get("year") or 2024),
        "doi": cand.get("doi", ""),
        "paper_url": cand.get("paper_url", ""),
        "license": cand.get("license", "CC BY 4.0"),
        "topics": topics[:4],
        "figure_type": fig_type,
        "is_structural": is_struct,
        "image": f"figures/{uid}.webp",
        "width": w,
        "height": h,
        "quality_score": audit.score,
        "v3_audited": True,
        "dhash": dhash,
        "visual_metrics": {
            "module_boxes": audit.module_boxes,
            "hue_clusters": audit.hue_clusters,
            "white_ratio": audit.white_ratio,
            "sharpness": audit.sharpness,
        },
    }


def _hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def run_batch_ingest(project_root: Path) -> Dict[str, object]:
    manifest_path = project_root / "data" / "raw_cache" / "candidates_v2.jsonl"
    rej_cache_path = project_root / "data" / "raw_cache" / "rejected_ids.json"
    figs_dir = project_root / "docs" / "figures"
    figs_dir.mkdir(parents=True, exist_ok=True)

    rejected_ids = set()
    if rej_cache_path.exists():
        try:
            rejected_ids = set(json.loads(rej_cache_path.read_text(encoding="utf-8")))
        except Exception:
            rejected_ids = set()

    blocked = removed_ids(project_root)
    rejected_ids.update(blocked)
    existing_path = project_root / "data" / "harvested_raw.json"
    seed_existing: List[Dict[str, object]] = []
    purged_offtopic = 0
    if existing_path.exists():
        for it in json.loads(existing_path.read_text(encoding="utf-8")):
            if it.get("review_version", 0) >= 4:
                path = validate_item(it, project_root / "docs", blocked)
                it["dhash"] = _compute_dhash(path)
                seed_existing.append(it)
                continue
            p_img = project_root / "docs" / str(it.get("image", ""))
            title = str(it.get("title") or "")
            caption = str(it.get("caption") or "")
            journal = str(it.get("journal") or "")
            if not p_img.exists() or not is_strictly_domain_pure(title, caption, journal):
                purged_offtopic += 1
                rejected_ids.add(str(it["id"]))
                if p_img.exists():
                    p_img.unlink()
                continue
            # Re-verify against v3.0 Ultra-Clean Structural & Aesthetic Gate if not already v3_audited!
            if not it.get("v3_audited"):
                re_audit = evaluate_figure_structure_and_quality(
                    p_img, caption=caption, paper_title=title, require_high_design=True
                )
                if not re_audit.passed:
                    purged_offtopic += 1
                    rejected_ids.add(str(it["id"]))
                    p_img.unlink()
                    continue
                it["figure_type"] = it.get("forced_figure_type") or re_audit.figure_type
                it["is_structural"] = re_audit.is_structural
                it["quality_score"] = re_audit.score
                it["v3_audited"] = True
            topics = classify_topics(f"{title} {title} {caption}")
            it["topics"] = (topics or infer_fallback_topics(title, caption, journal))[:4]
            it["dhash"] = _compute_dhash(p_img)
            seed_existing.append(it)

    candidates = []
    seen_cand_ids = {x["id"] for x in seed_existing} | rejected_ids
    if manifest_path.exists():
        for line in manifest_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
                if obj["id"] not in seen_cand_ids:
                    candidates.append(obj)
                    seen_cand_ids.add(obj["id"])
            except Exception:
                continue

    print(
        f"[BatchIngest] Seed pure figures: {len(seed_existing)} (purged off-topic: {purged_offtopic}). "
        f"Evaluating {len(candidates)} new candidates..."
    )
    workers = min(10, max(2, (os.cpu_count() or 4) - 2))
    passed_items: List[Dict[str, object]] = list(seed_existing)

    if candidates:
        tasks = [(c, str(figs_dir)) for c in candidates]
        done_cnt = 0
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(_process_one_candidate, t): t[0]["id"] for t in tasks}
            for fut in as_completed(futures):
                done_cnt += 1
                cid = futures[fut]
                res = fut.result()
                if res is not None:
                    passed_items.append(res)
                else:
                    rejected_ids.add(cid)
                if done_cnt % 400 == 0:
                    print(f"  Processed {done_cnt}/{len(tasks)} -> total pure passed so far: {len(passed_items)}")

    rej_cache_path.write_text(json.dumps(sorted(rejected_ids)), encoding="utf-8")

    tier_rank = {"nature-science": 0, "cas-1-top": 1, "cas-1": 2, "ccf-a-arch": 2, "cas-2": 3, "arxiv-or-sat": 4}
    passed_items.sort(key=lambda x: (x.get("review_version", 0) < 4, tier_rank.get(str(x.get("journal_tier")), 9), -float(x.get("quality_score") or 0)))

    deduped: List[Dict[str, object]] = []
    accepted_hashes: List[int] = []
    removed_dups = 0

    for it in passed_items:
        dh = int(it.pop("dhash", 0))
        is_dup = any(_hamming(dh, prev_h) <= 4 for prev_h in accepted_hashes) if dh else False
        if is_dup and it.get("review_version", 0) < 4:
            removed_dups += 1
            p_img = project_root / "docs" / str(it["image"])
            if p_img.exists():
                p_img.unlink()
            continue
        if dh:
            accepted_hashes.append(dh)
        deduped.append(it)

    # Clean any orphan non-template .webp files in docs/figures/ so git repo stays 100% clean
    valid_webp_names = {Path(str(x["image"])).name for x in deduped}
    for f in figs_dir.glob("*.webp"):
        if not f.name.startswith("tpl_") and f.name not in valid_webp_names:
            f.unlink()

    existing_path.write_text(json.dumps(deduped, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "purged_offtopic": purged_offtopic,
        "new_candidates_evaluated": len(candidates),
        "admitted_pure_after_gate_and_dedup": len(deduped),
        "near_duplicates_removed": removed_dups,
        "structural_ratio": round(
            sum(1 for x in deduped if x.get("is_structural")) / max(1, len(deduped)), 3
        ),
    }
    print("[BatchIngest] Summary:", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent.parent
    run_batch_ingest(root)
