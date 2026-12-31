"""Build unified `catalog.json`, `catalog.js` (offline-ready), and SQLite FTS5 search index."""

from __future__ import annotations

import json
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from ..critic import audit_figure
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
    harvested: List[Dict[str, object]] = []
    if harvested_file.exists():
        raw_list = json.loads(harvested_file.read_text(encoding="utf-8"))
        for item in raw_list:
            img_rel = str(item.get("image") or "")
            if (docs_dir / img_rel).exists():
                harvested.append(item)

    # 2. Build template entries & copy clean Python source into docs/templates_src/
    tpl_pkg_dir = project_root / "satplan_figure" / "templates"
    template_entries: List[Dict[str, object]] = []
    for meta in list_templates():
        tid = meta["id"]
        mod_name = meta["name"]
        stem = figs_dir / tid
        webp_path = stem.with_suffix(".webp")
        png_path = stem.with_suffix(".png")
        pdf_path = stem.with_suffix(".pdf")
        if re_render_templates or not webp_path.exists() or not pdf_path.exists():
            render_template(tid, stem)

        audit_rep = audit_figure(png_path=png_path, pdf_path=pdf_path, profile_id=meta["profile"], columns="double")
        src_py = tpl_pkg_dir / f"{mod_name}.py"
        dst_py = tpl_src_dir / f"{mod_name}.py"
        code_text = ""
        if src_py.exists():
            shutil.copy2(src_py, dst_py)
            code_text = src_py.read_text(encoding="utf-8")

        px = audit_rep.metrics.get("raster_px", [2550, 1100])
        template_entries.append({
            "id": tid,
            "source_kind": "builtin-template",
            "template_name": mod_name,
            "title": meta["title"],
            "caption": meta["caption"],
            "figure_label": f"Template ({mod_name})",
            "authors": "SatPlanFigure Deterministic Engine",
            "journal": f"Publication Template ({meta['profile']})",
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
            "image": f"figures/{tid}.webp",
            "width": px[0],
            "height": px[1],
            "quality_score": round(float(audit_rep.score), 1),
            "audit_passed": audit_rep.passed,
            "code_preview": "\n".join(code_text.splitlines()[:55]),
        })

    # Sort harvested by tier prestige then quality_score
    tier_order = {"nature-science": 0, "cas-1-top": 1, "cas-1": 2, "cas-2": 3, "template-verified": 4}
    harvested.sort(key=lambda x: (tier_order.get(str(x.get("journal_tier")), 9), -float(x.get("quality_score", 0))))

    # Combine: put verified templates + top-tier real figures in a unified catalog
    all_items = harvested + template_entries

    # Topic & tier counts
    topic_counts = {k: 0 for k in TOPICS}
    type_counts = {k: 0 for k in FIGURE_TYPES}
    tier_counts = {k: 0 for k in JOURNAL_TIERS}
    journal_set = set()

    for it in all_items:
        for tp in it.get("topics") or []:
            if tp in topic_counts:
                topic_counts[tp] += 1
        ft = str(it.get("figure_type") or "")
        if ft in type_counts:
            type_counts[ft] += 1
        jt = str(it.get("journal_tier") or "")
        if jt in tier_counts:
            tier_counts[jt] += 1
        if it.get("source_kind") != "builtin-template" and it.get("journal"):
            journal_set.add(str(it["journal"]))

    catalog_payload = {
        "version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stats": {
            "total_figures": len(all_items),
            "real_top_journal_figures": len(harvested),
            "verified_templates": len(template_entries),
            "distinct_journals": len(journal_set),
            "by_topic": topic_counts,
            "by_figure_type": type_counts,
            "by_tier": tier_counts,
        },
        "taxonomy": {
            "tiers": JOURNAL_TIERS,
            "topics": TOPICS,
            "figure_types": FIGURE_TYPES,
        },
        "figures": all_items,
    }

    json_str = json.dumps(catalog_payload, ensure_ascii=False, indent=2)
    (data_dir / "catalog.json").write_text(json_str, encoding="utf-8")
    (docs_data_dir / "catalog.json").write_text(json_str, encoding="utf-8")
    (docs_data_dir / "catalog.js").write_text(
        f"window.SATPLAN_CATALOG = {json_str};\n", encoding="utf-8"
    )

    # 3. Build SQLite FTS5 index for instant CLI / Agent search
    db_path = data_dir / "satplan_figures.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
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
                int(it.get("year") or 2025),
                it.get("paper_url", ""),
                it.get("license", ""),
                json.dumps(topics_list, ensure_ascii=False),
                it.get("figure_type", ""),
                it.get("image", ""),
                float(it.get("quality_score") or 0.0),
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
    return catalog_payload["stats"]
