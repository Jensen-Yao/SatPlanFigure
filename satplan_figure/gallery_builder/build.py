"""Build unified `catalog.json`, `catalog.js` (offline-ready), and SQLite FTS5 search index.

Optimized for 3,000+ figure scale:
- Compact metadata fields to keep JSON/JS payload fast (<350 KB gzipped on GitHub Pages)
- Prioritizes structural/framework/spatiotemporal/Gantt diagrams over routine charts
"""

from __future__ import annotations

import json
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from ..critic import audit_figure
from ..harvester.admission import removed_ids, validate_item
from ..taxonomy import FIGURE_TYPES, JOURNAL_TIERS, TOPICS
from ..templates import list_templates, render_template


def build_catalog_and_index(project_root: Path, re_render_templates: bool = False) -> Dict[str, object]:
    data_dir = project_root / "data"
    docs_dir = project_root / "docs"
    figs_dir = docs_dir / "figures"
    tpl_src_dir = docs_dir / "templates_src"
    docs_data_dir = docs_dir / "data"

    for d in (data_dir, figs_dir, tpl_src_dir, docs_data_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Load harvested top-journal figures
    harvested_file = data_dir / "harvested_raw.json"
    recent_file = data_dir / "curation_v5.json"
    recent = set(json.loads(recent_file.read_bytes())["ids"]) if recent_file.exists() else set()
    harvested: List[Dict[str, object]] = []
    if harvested_file.exists():
        raw_list = json.loads(harvested_file.read_text(encoding="utf-8"))
        blocked = removed_ids(project_root)
        if len({it["id"] for it in raw_list}) != len(raw_list):
            raise ValueError("Duplicate reference IDs")
        for item in raw_list:
            validate_item(item, docs_dir, blocked)
            harvested.append(item)

    # 2. Build template entries & copy clean Python source + diagram_engine into docs/templates_src/
    tpl_pkg_dir = project_root / "satplan_figure" / "templates"
    for helper_py in ("diagram_engine.py", "style_kit.py", "_mechanisms.py", "_mission_data.py"):
        if (tpl_pkg_dir / helper_py).exists():
            shutil.copy2(tpl_pkg_dir / helper_py, tpl_src_dir / helper_py)
    template_entries: List[Dict[str, object]] = []
    for meta in list_templates():
        tid = meta["id"]
        mod_name = meta["name"]
        stem = figs_dir / tid
        webp_path = stem.with_suffix(".webp")
        png_path = stem.with_suffix(".png")
        pdf_path = stem.with_suffix(".pdf")
        if re_render_templates or not all(stem.with_suffix(ext).is_file() for ext in (".webp", ".png", ".pdf", ".svg")):
            render_template(tid, stem)

        audit_rep = audit_figure(png_path=png_path, pdf_path=pdf_path, profile_id=meta["profile"], columns="double")
        if not audit_rep.passed:
            raise ValueError(f"Template {tid} failed audit: {audit_rep.issues}")
        src_py = tpl_pkg_dir / f"{mod_name}.py"
        dst_py = tpl_src_dir / f"{mod_name}.py"
        code_text = ""
        if src_py.exists():
            shutil.copy2(src_py, dst_py)
            code_text = src_py.read_text(encoding="utf-8")

        px = audit_rep.metrics.get("raster_px", [2550, 1100])
        is_struct = meta["figure_type"] in (
            "algorithm-framework",
            "network-architecture",
            "spatiotemporal-grid",
            "schedule-gantt",
        )
        template_entries.append({
            "id": tid,
            "source_kind": "builtin-template",
            "template_name": mod_name,
            "title": meta["title"],
            "caption": meta["caption"],
            "figure_label": f"Template ({mod_name})",
            "authors": "SatPlanFigure Deterministic Engine",
            "journal": f"Verified Vector Template ({meta['profile']})",
            "journal_tier": "template-verified",
            "year": 2026,
            "doi": "",
            "paper_url": f"templates_src/{mod_name}.py",
            "template_code_url": f"templates_src/{mod_name}.py",
            "pdf_url": f"figures/{tid}.pdf",
            "svg_url": f"figures/{tid}.svg",
            "license": "MIT",
            "topics": meta["topics"],
            "figure_type": meta["figure_type"],
            "is_structural": is_struct,
            "image": f"figures/{tid}.webp",
            "width": px[0],
            "height": px[1],
            "quality_score": round(float(audit_rep.score), 1),
            "audit_passed": audit_rep.passed,
            "code_preview": "\n".join(code_text.splitlines()[:45]),
        })

    # Sort: structural frameworks/architectures/spatiotemporal/Gantt first, then tier prestige, then quality_score
    tier_order = {
        "nature-science": 0,
        "cas-1-top": 1,
        "cas-1": 2,
        "ccf-a-arch": 2,
        "cas-2": 3,
        "arxiv-or-sat": 3,
        "template-verified": 1,
    }
    type_priority = {
        "algorithm-framework": 0,
        "network-architecture": 0,
        "spatiotemporal-grid": 0,
        "schedule-gantt": 1,
        "benchmark-pareto": 2,
    }

    harvested.sort(
        key=lambda x: (
            type_priority.get(str(x.get("figure_type")), 2),
            tier_order.get(str(x.get("journal_tier")), 9),
            -float(x.get("quality_score") or 0),
        )
    )

    # Place structural verified templates right near the top alongside top-journal frameworks
    struct_tpls = [t for t in template_entries if t["figure_type"] != "benchmark-pareto"]
    bench_tpls = [t for t in template_entries if t["figure_type"] == "benchmark-pareto"]
    all_items = struct_tpls + harvested + bench_tpls

    topic_counts = {k: 0 for k in TOPICS}
    type_counts = {k: 0 for k in FIGURE_TYPES}
    tier_counts = {k: 0 for k in JOURNAL_TIERS}
    journal_set = set()
    structural_total = 0

    # Compact web items for fast 3,000+ gallery loading
    web_items = []
    for it in all_items:
        for tp in it.get("topics") or []:
            if tp in topic_counts:
                topic_counts[tp] += 1
        ft = str(it.get("figure_type") or "")
        if ft in type_counts:
            type_counts[ft] += 1
        if ft != "benchmark-pareto":
            structural_total += 1
        jt = str(it.get("journal_tier") or "")
        if jt in tier_counts:
            tier_counts[jt] += 1
        if jt not in {"arxiv-or-sat", "ccf-a-arch", "template-verified"} and it.get("journal"):
            journal_set.add(str(it["journal"]))

        compact = {
            "id": it["id"],
            "new_reference": it["id"] in recent,
            "sk": it.get("source_kind", ""),
            "t": it.get("title", ""),
            "c": it.get("caption") or "",
            "a": it.get("authors") or "",
            "journal_citation": it.get("journal_citation", ""),
            "source_version": it.get("source_version", ""),
            "doi": it.get("doi",""),
            "domain": it.get("domain",""),
            "coverage_role": it.get("coverage_role",""),
            "j": it.get("journal", ""),
            "jt": jt,
            "y": int(it.get("year") or 2024),
            "u": it.get("paper_url", ""),
            "lic": it.get("license") or "Verify source license",
            "focus": [key for key in it.get("topics", []) if key in {"sat-mission-planning", "alns-algorithms", "grid-heatmap-planning"}],
            "notes": it.get("layout_notes", ""),
            "alns_evidence": it.get("alns_evidence",""),
            "grid_evidence": it.get("grid_evidence", ""),
            "source_image_url": it.get("source_image_url",""),
            "license_url": it.get("license_url",""),
            "figure_label": it.get("figure_label",""),
            "tp": it.get("topics") or [],
            "ft": ft,
            "img": it.get("image", ""),
            "w": it.get("width", 1100),
            "h": it.get("height", 750),
            "q": it.get("quality_score"),
        }
        if it.get("source_kind") == "builtin-template":
            compact["tn"] = it.get("template_name", "")
            compact["cu"] = it.get("template_code_url", "")
            compact["pu"] = it.get("pdf_url", "")
            compact["su"] = it.get("svg_url", "")
            compact["cp"] = it.get("code_preview", "")
        web_items.append(compact)

    stats = {
        "total_figures": len(all_items),
        "real_figures": len(harvested),
        "journal_figures": sum(n for key,n in tier_counts.items() if key not in {"arxiv-or-sat", "ccf-a-arch", "template-verified"}),
        "real_top_journal_figures": tier_counts["nature-science"] + tier_counts["cas-1-top"],
        "verified_templates": len(template_entries),
        "structural_figures": structural_total,
        "structural_percentage": round(structural_total * 100.0 / max(1, len(all_items)), 1),
        "distinct_journals": len(journal_set),
        "by_topic": topic_counts,
        "by_figure_type": type_counts,
        "by_tier": tier_counts,
    }

    full_catalog = {
        "version": "5.0.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stats": stats,
        "taxonomy": {
            "tiers": JOURNAL_TIERS,
            "topics": TOPICS,
            "figure_types": FIGURE_TYPES,
        },
        "figures": web_items,
    }

    (data_dir / "catalog.json").write_text(
        json.dumps({**full_catalog, "figures": all_items}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    compact_json = json.dumps(full_catalog, ensure_ascii=False, separators=(",", ":"))
    (docs_data_dir / "catalog.json").write_text(compact_json, encoding="utf-8")
    (docs_data_dir / "catalog.js").write_text(f"window.SATPLAN_CATALOG={compact_json};\n", encoding="utf-8")

    # 3. Rebuild SQLite FTS5 index
    db_path = data_dir / "satplan_figures.sqlite"
    tmp_path = db_path.with_suffix(".sqlite.tmp")
    tmp_path.unlink(missing_ok=True)
    conn = sqlite3.connect(str(tmp_path))
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE figures (
            id TEXT PRIMARY KEY,
            source_kind TEXT,
            title TEXT,
            caption TEXT,
            journal TEXT,
            journal_tier TEXT,
            year INTEGER,
            paper_url TEXT,
            license TEXT,
            topics_json TEXT,
            figure_type TEXT,
            image_rel TEXT,
            quality_score REAL,
            raw_json TEXT
        )
        """
    )
    cur.execute(
        """
        CREATE VIRTUAL TABLE figures_fts USING fts5(
            id UNINDEXED,
            title,
            caption,
            journal,
            topics_text,
            figure_type
        )
        """
    )

    for it in all_items:
        topics_list = it.get("topics") or []
        topics_text = " ".join(
            f"{tp} {TOPICS.get(tp, {}).get('label', '')} {TOPICS.get(tp, {}).get('en', '')}"
            for tp in topics_list
        )
        cur.execute(
            "INSERT INTO figures VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                it["id"],
                it.get("source_kind", ""),
                it.get("title", ""),
                it.get("caption", ""),
                it.get("journal", ""),
                it.get("journal_tier", ""),
                int(it.get("year") or 2024),
                it.get("paper_url", ""),
                it.get("license", ""),
                json.dumps(topics_list, ensure_ascii=False),
                it.get("figure_type", ""),
                it.get("image", ""),
                it.get("quality_score"),
                json.dumps(it, ensure_ascii=False),
            ),
        )
        cur.execute(
            "INSERT INTO figures_fts VALUES (?, ?, ?, ?, ?, ?)",
            (
                it["id"],
                it.get("title", ""),
                it.get("caption", ""),
                it.get("journal", ""),
                topics_text,
                it.get("figure_type", ""),
            ),
        )

    conn.commit()
    conn.close()
    tmp_path.replace(db_path)
    return stats
