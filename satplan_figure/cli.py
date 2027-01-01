"""Unified CLI for SatPlanFigure (`python -m satplan_figure` or `satplan-figure`)."""

from __future__ import annotations

import argparse
import json
import sqlite3
import shutil
import sys
from pathlib import Path
import re
from typing import Dict, List

from .critic import audit_figure
from .gallery_builder import build_catalog_and_index
from .harvester.admission import removed_ids, assess_candidate
from .profiles import PROFILES
from .taxonomy import FIGURE_TYPES, JOURNAL_TIERS, TOPICS
from .templates import get_template_parameters, list_templates, render_template
from .blueprint import analyze_layout

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _build_text_blueprint(obj: Dict[str, object]) -> Dict[str, object]:
    """Generate a structured text-only layout & template blueprint for non-vision LLMs (e.g., DeepSeek-Flash)."""
    ft = str(obj.get("figure_type") or "algorithm-framework")
    tps = list(obj.get("topics") or [])
    matched_tpls = []
    for tmeta in list_templates():
        overlap = len(set(tps) & set(tmeta["topics"]))
        same_ft = 2 if tmeta["figure_type"] == ft else 0
        focus = set(tps).intersection({"grid-heatmap-planning","sat-mission-planning","alns-algorithms"})
        bonus = 4 * len(focus.intersection(tmeta["topics"]))
        if "alns-algorithms" in focus and ft == "algorithm-framework" and tmeta["name"][:3] in {"t10","t37"}:
            bonus += 8
        if obj.get("grid_evidence") == "heat-weighted" and tmeta["name"].startswith("t33"):
            bonus += 8
        if tmeta["name"] == obj.get("template_name"):
            bonus += 20
        matched_tpls.append((same_ft + overlap + bonus, tmeta["name"], tmeta["title"]))
    matched_tpls.sort(reverse=True)
    top_tpls = [{"template": m[1], "title": m[2]} for m in matched_tpls[:3]]

    grammar_map = {
        "algorithm-framework": (
            "Use satplan_figure.templates.diagram_engine.render_swimlane_architecture or draw_smart_box + "
            "draw_ortho_arrow. Auto-wraps text & $math$ inside rounded module boxes; route feedback loops "
            "along dedicated outer margins so arrows never cross boxes."
        ),
        "network-architecture": (
            "Use horizontal altitude/tier bands (GEO -> LEO ISL Mesh -> Air/UAV -> Ground TT&C) or "
            "time-expanded DAG columns (t_1..t_K); distinguish laser ISL, S-band telecommand, and Ka downlink "
            "with distinct line styles and restrained palette (#1E40AF, #1D7874, #B45309, #C53030)."
        ),
        "spatiotemporal-grid": (
            "Pair 2-3 coordinated panels: (a) spatial ROI / hexagonal or square DGGS demand heatmap + "
            "sub-satellite ground tracks + roll-tilted swath strips, (b) polar skyplot or attitude slew cone, "
            "(c) marginal heat capture efficiency."
        ),
        "schedule-gantt": (
            "Stack coupled vertically-shared time axes (sharex=True): upper panel draws hollow dashed "
            "candidate VTW boxes, solid execution bars, and hatched slew/antenna guard intervals; lower panel "
            "plots continuous onboard SSR memory sawtooth & battery SoC or pass elevation curves."
        ),
        "benchmark-pareto": (
            "NEVER plot single-axis plain bar charts. Use multi-panel Raincloud (half-violin + IQR box + "
            "instance jitter) + ablation waterfall (t21), Dolan-More performance profiles (t05), 2D joint "
            "response contour surfaces (t22), or 3D Pareto projection + parallel coordinates (t07)."
        ),
    }
    measured = analyze_layout(PROJECT_ROOT / "docs" / str(obj["image"]), ft)
    return {
        "figure_type": ft,
        "layout_grammar": grammar_map.get(ft, grammar_map["algorithm-framework"]),
        "recommended_templates": top_tpls,
        "notes": obj.get("layout_notes", ""),
        "measured_layout": measured,
        "grid_evidence": obj.get("grid_evidence"),
        "caution": "Use measured_layout for geometry and the paper for meaning. Do not infer data from a preview.",
        "zero_vision_qa_cmd": "satplan-figure audit --png <out>.png --pdf <out>.pdf --profile nature-science",
    }


def _cmd_search(args: argparse.Namespace) -> int:
    db_path = PROJECT_ROOT / "data" / "satplan_figures.sqlite"
    if not db_path.exists():
        build_catalog_and_index(PROJECT_ROOT, re_render_templates=False)

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    where_clauses: List[str] = []
    params: List[object] = []

    if args.id:
        where_clauses.append("f.id = ?")
        params.append(args.id)
    elif args.query in ("卫星任务规划", "网格热力驱动规划", "网格热力驱动卫星规划", "网格热力规划", "网格热力") or args.query.casefold() == "alns":
        term = ("alns-algorithms" if args.query.casefold() == "alns" else
                "sat-mission-planning" if args.query == "卫星任务规划" else "grid-heatmap-planning")
        where_clauses.append("f.topics_json LIKE ?")
        params.append(f'%"{term}"%')
    elif args.query:
        tokens = re.findall(r"\w+", args.query.replace("_", " "))
        if tokens:
            fts_expr = " OR ".join(f'"{t}"*' for t in tokens)
            where_clauses.append("(f.id = ? OR f.id IN (SELECT id FROM figures_fts WHERE figures_fts MATCH ?))")
            params.extend([args.query, fts_expr])
        else:
            where_clauses.append("0")

    if args.topic:
        where_clauses.append("f.topics_json LIKE ?")
        params.append(f'%"{args.topic}"%')

    if args.type:
        where_clauses.append("f.figure_type = ?")
        params.append(args.type)

    if args.tier:
        where_clauses.append("f.journal_tier = ?")
        params.append(args.tier)
    if args.journal_only:
        where_clauses.append("f.journal_tier NOT IN ('arxiv-or-sat','ccf-a-arch','template-verified')")
    if args.alns_direct:
        where_clauses.append("json_extract(f.raw_json, '$.alns_evidence') = 'caption'")
    if args.recent:
        latest = json.loads((PROJECT_ROOT/"data/curation_v5.json").read_bytes())["ids"]
        where_clauses.append("f.id IN (SELECT value FROM json_each(?))")
        params.append(json.dumps(latest))

    if args.kind == "real":
        where_clauses.append("f.source_kind != 'builtin-template'")
    elif args.kind == "template":
        where_clauses.append("f.source_kind = 'builtin-template'")
    elif args.kind == "structural":
        where_clauses.append("f.figure_type != 'benchmark-pareto'")

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
    sql = f"""
        SELECT f.* FROM figures f
        {where_sql}
        ORDER BY f.quality_score DESC, f.id
    """
    rows = cur.execute(sql, params).fetchall()
    conn.close()
    query = (args.query or "").strip().casefold()
    words = set(re.findall(r"\w+", query))
    def rank(row):
        title, caption = row["title"].casefold(), row["caption"].casefold()
        terms = set(re.findall(r"\w+", title + " " + caption))
        grid = "热力" in query or "heat" in query or "probability" in query
        topic_search = query in ("alns", "卫星任务规划", "网格热力驱动规划", "网格热力驱动卫星规划", "网格热力规划", "网格热力")
        framework = row["figure_type"] == "algorithm-framework" and bool(
            re.search(r"framework|flowchart|architecture|workflow|algorithm|procedure", caption))
        return (row["id"].casefold() == query,
                grid and json.loads(row["raw_json"]).get("grid_evidence") == "heat-weighted",
                query=="alns" and json.loads(row["raw_json"]).get("alns_evidence")=="caption",
                topic_search and framework, topic_search and row["journal_tier"] in ("nature-science","cas-1-top","cas-1"),
                len(words & terms),
                bool(query) and query in title, bool(query) and query in caption,
                row["journal_tier"] in ("nature-science", "cas-1-top", "cas-1"),
                row["journal_tier"] not in ("arxiv-or-sat", "ccf-a-arch"),
                row["quality_score"] or 0)
    rows = sorted(rows, key=rank, reverse=True)[:max(0, args.limit)]

    results = []
    for r in rows:
        obj = json.loads(r["raw_json"])
        abs_img = PROJECT_ROOT / "docs" / obj["image"]
        obj["local_image_path"] = str(abs_img)
        if obj.get("template_code_url"):
            obj["local_template_code_path"] = str(PROJECT_ROOT / "docs" / obj["template_code_url"])
        obj["text_blueprint"] = _build_text_blueprint(obj)
        results.append(obj)

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(f"Found {len(results)} figure(s) in SatPlanFigure:")
        for idx, it in enumerate(results, 1):
            bp = it["text_blueprint"]
            rec_names = ", ".join(x["template"] for x in bp["recommended_templates"])
            print(
                f"[{idx}] {it['id']} | tier={it['journal_tier']} | type={it['figure_type']} | score={it.get('quality_score', 'unscored')}\n"
                f"    Journal   : {it['journal']} ({it['year']}) [{it['license']}]\n"
                f"    Title     : {it['title']}\n"
                f"    Caption   : {str(it.get('caption', ''))[:160]}\n"
                f"    Topics    : {', '.join(it.get('topics', []))}\n"
                f"    Image     : {it['local_image_path']}\n"
                f"    Layout    : {bp['measured_layout'].get('drawing_hint', 'Inspect original')}\n"
                f"    Blueprint : {bp['notes'] or bp['layout_grammar']}\n"
                f"    Best Tpls : {rec_names}"
            )
            if it.get("local_template_code_path"):
                print(f"    Code      : {it['local_template_code_path']}")
    return 0


def _cmd_params(args):
    spec = get_template_parameters(args.template)
    if not spec["defaults"]:
        raise ValueError("This template has no parameter schema. Adapt its Python source instead.")
    print(json.dumps(spec if args.guide else spec["defaults"], indent=2, ensure_ascii=False))
    return 0


def _cmd_templates(args: argparse.Namespace) -> int:
    tpls = list_templates(query=args.query or "", topic=args.topic or "")
    if args.json:
        print(json.dumps(tpls, ensure_ascii=False, indent=2))
    else:
        for t in tpls:
            src_path = PROJECT_ROOT / "satplan_figure" / "templates" / f"{t['name']}.py"
            print(f"- {t['id']} ({t['name']})")
            print(f"  Title  : {t['title']}")
            print(f"  Topics : {', '.join(t['topics'])} | Type: {t['figure_type']} | Profile: {t['profile']}")
            print(f"  Source : {src_path}")
    return 0


def _cmd_render(args: argparse.Namespace) -> int:
    out_stem = Path(args.out).resolve()
    params = json.loads(Path(args.params).read_text(encoding="utf-8-sig")) if args.params else None
    profile = args.profile or next((t["profile"] for t in list_templates() if args.template in (t["name"], t["id"])), "")
    outs = render_template(args.template, out_stem, profile_id=profile, params=params)
    rep = audit_figure(
        png_path=outs["png"],
        pdf_path=outs["pdf"],
        profile_id=profile,
        columns=args.columns,
    )
    payload = {
        "outputs": {k: str(v) for k, v in outs.items()},
        "audit": rep.to_dict(),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if rep.passed else 1


def _cmd_audit(args: argparse.Namespace) -> int:
    png_p = Path(args.png).resolve() if args.png else None
    pdf_p = Path(args.pdf).resolve() if args.pdf else None
    rep = audit_figure(png_path=png_p, pdf_path=pdf_p, profile_id=args.profile, columns=args.columns)
    print(json.dumps(rep.to_dict(), ensure_ascii=False, indent=2))
    return 0 if rep.passed else 1


def _cmd_harvest(args: argparse.Namespace) -> int:
    from .harvester.arxiv_source_extractor import harvest_openalex_arxiv
    from .harvester.pmc_oa_extractor import harvest_europepmc
    raw_dir = PROJECT_ROOT / "data" / "raw_cache"
    stage = raw_dir / "pending"
    figs_dir = stage / "figures"
    blocked = removed_ids(PROJECT_ROOT)
    harvest_file = PROJECT_ROOT / "data" / "harvested_raw.json"
    existing = json.loads(harvest_file.read_text(encoding="utf-8")) if harvest_file.exists() else []
    seen = {x["id"] for x in existing}

    pending = []
    if args.source in ("all", "arxiv"):
        q = [args.query] if args.query else None
        res = harvest_openalex_arxiv(figs_dir, raw_dir, queries=q, max_total_figures=args.limit)
        pending.extend(res)

    if args.source in ("all", "pmc"):
        q = [f"({args.query}) AND OPEN_ACCESS:y"] if args.query else None
        res = harvest_europepmc(figs_dir, raw_dir, queries=q, max_total_figures=args.limit)
        pending.extend(res)

    added = 0
    rejected = {}
    for item in pending:
        if item["id"] in seen:
            continue
        try:
            assess_candidate(item, stage, blocked)
        except ValueError as exc:
            rejected[item["id"]] = str(exc)
            continue
        shutil.copyfile(stage / item["image"], PROJECT_ROOT / "docs" / item["image"])
        existing.append(item)
        seen.add(item["id"])
        added += 1

    harvest_file.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    stats = build_catalog_and_index(PROJECT_ROOT, re_render_templates=False)
    print(json.dumps({"added": added, "rejected": rejected, "catalog_stats": stats}, ensure_ascii=False, indent=2))
    return 0


def _cmd_build_gallery(args: argparse.Namespace) -> int:
    stats = build_catalog_and_index(PROJECT_ROOT, re_render_templates=args.rerender)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        prog="satplan-figure",
        description="SatPlanFigure: Top-journal figure search, templates, harvester & deterministic QA critic",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="Search top-journal reference figures & verified Python templates")
    p_search.add_argument("query", nargs="?", default="", help="Keywords (e.g. 'grid heatmap', 'ALNS', 'downlink gantt')")
    p_search.add_argument("--id", help="Exact catalog ID")
    p_search.add_argument("--journal-only", action="store_true", help="Exclude templates, conferences and preprints")
    p_search.add_argument("--alns-direct", action="store_true", help="Require ALNS in the original caption")
    p_search.add_argument("--recent", action="store_true", help="Only newly admitted journal references in v5")
    p_search.add_argument("--topic", choices=list(TOPICS.keys()), help="Filter by one of the 10 research topics")
    p_search.add_argument("--type", choices=list(FIGURE_TYPES.keys()), help="Filter by visual figure function")
    p_search.add_argument("--tier", choices=list(JOURNAL_TIERS.keys()), help="Filter by journal tier")
    p_search.add_argument("--kind", choices=["all", "structural", "real", "template"], default="all")
    p_search.add_argument("--limit", type=int, default=6)
    p_search.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    p_search.set_defaults(func=_cmd_search)

    p_tpl = sub.add_parser("templates", help="List built-in deterministic Python plotting templates")
    p_tpl.add_argument("--query", default="")
    p_tpl.add_argument("--topic", default="")
    p_tpl.add_argument("--json", action="store_true")
    p_tpl.set_defaults(func=_cmd_templates)

    p_par = sub.add_parser("params", help="Print a template's example parameters for editing")
    p_par.add_argument("template")
    p_par.add_argument("--guide", action="store_true", help="Include field constraints")
    p_par.set_defaults(func=_cmd_params)

    from .planner import add_planner
    from .mission_design import add_compose
    add_planner(sub)
    add_compose(sub)
    p_ren = sub.add_parser("render", help="Render a built-in template and run Critic QA check")
    p_ren.add_argument("template", help="Template ID or module name (e.g. t01_grid_heatmap_sat_planning)")
    p_ren.add_argument("--params", help="Path to a JSON object of validated parameter overrides")
    p_ren.add_argument("--out", required=True, help="Output file stem without extension")
    p_ren.add_argument("--profile", choices=list(PROFILES.keys()), default="")
    p_ren.add_argument("--columns", choices=["single", "double"], default="double")
    p_ren.set_defaults(func=_cmd_render)

    p_aud = sub.add_parser("audit", help="Run deterministic scientific QA gate on PNG + vector PDF")
    p_aud.add_argument("--png", help="Path to rendered PNG")
    p_aud.add_argument("--pdf", help="Path to rendered vector PDF")
    p_aud.add_argument("--profile", choices=list(PROFILES.keys()), default="nature-science")
    p_aud.add_argument("--columns", choices=["single", "double"], default="double")
    p_aud.set_defaults(func=_cmd_audit)

    p_har = sub.add_parser("harvest", help="Harvest new top-journal OA / arXiv vector figures with 3-tier quality gate")
    p_har.add_argument("--query", default="", help="Optional custom domain query")
    p_har.add_argument("--source", choices=["all", "arxiv", "pmc"], default="all")
    p_har.add_argument("--limit", type=int, default=12)
    p_har.set_defaults(func=_cmd_harvest)

    p_bld = sub.add_parser("build-gallery", help="Compile catalog.json, catalog.js, and SQLite FTS5 index")
    p_bld.add_argument("--rerender", action="store_true", help="Re-render all built-in templates")
    p_bld.set_defaults(func=_cmd_build_gallery)

    args = parser.parse_args()
    try:
        return args.func(args)
    except (OSError, KeyError, ValueError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc)},ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
