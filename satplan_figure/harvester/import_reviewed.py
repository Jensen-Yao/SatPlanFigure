"""Import independently reviewed reference batches; keep previews and provenance together."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlparse

import numpy as np
from PIL import Image

from .admission import removed_ids, validate_item
from .structural_gate import SYNTHETIC
from ..taxonomy import TOPICS, JOURNAL_TIERS, FIGURE_TYPES

ROOT = Path(__file__).resolve().parents[2]


def key(row):
    figure = re.search(r"\d+[a-z]?",row.get("figure_label","").lower())
    return (row.get("doi","").lower(),figure[0] if figure else row["id"])


def thumb(p):
    with Image.open(p) as img:
        if img.format!="WEBP" or min(img.size)<140 or max(img.size)<520:
            raise ValueError("small or invalid preview")
        gray = np.asarray(img.convert("L").resize((24,24)),dtype=np.int16)
        return gray.flatten(), img.size


def validate_source(a, batch):
    if not re.fullmatch(r"10\.\d{4,9}/\S+",a["doi"],re.I):
        raise ValueError("missing DOI")
    for name in ["title","authors","journal","figure_label","caption","license","layout_notes"]:
        if not str(a.get(name) or "").strip():
            raise ValueError("missing "+name)
    for name in ["paper_url","source_image_url","license_url"]:
        u=urlparse(a.get(name,""))
        if u.scheme not in ("http","https") or not u.netloc:
            raise ValueError("missing "+name)
    if not re.fullmatch(r"[\w.-]+",a["id"]) or a["id"].startswith("tpl_"):
        raise ValueError("invalid ID")
    if a["journal_tier"] not in JOURNAL_TIERS or a["journal_tier"] in ["template-verified","arxiv-or-sat","ccf-a-arch"]:
        raise ValueError("not a journal")
    if a["figure_type"] not in FIGURE_TYPES or a["figure_type"]=="benchmark-pareto":
        raise ValueError("not a reference diagram")
    if not a["topics"] or set(a["topics"])-TOPICS.keys():
        raise ValueError("unrecognized topic")
    if SYNTHETIC.search(a["caption"]) or a["title"].lower() in a["caption"].lower():
        raise ValueError("check caption")
    if not re.fullmatch(r"[a-fA-F0-9]{64}",a.get("source_sha256","")):
        raise ValueError("missing source hash")
    path=(ROOT / a["image_file"]).resolve()
    if not path.is_relative_to(batch.resolve().parent) or not path.is_file():
        raise ValueError("invalid image path")
    return path


def prepare(paths, apply=False):
    manifest = ROOT / "data/harvested_raw.json"
    archive = ROOT / "data/curation_v5.json"
    items = json.loads(manifest.read_bytes())
    previous = json.loads(archive.read_bytes()) if archive.exists() else {"ids":[]}
    original = [a for a in items if a["id"] not in previous["ids"]]
    upgrades=set(previous.get("upgraded_ids",[]))
    old_by_id={a["id"]:a for a in original}
    existing = {a["id"] for a in items}
    sources = {key(a) for a in items}
    banned = removed_ids(ROOT)
    candidates = [(batch,a) for batch in paths for a in json.loads(batch.read_text("utf-8-sig"))]
    seen = np.empty((len(items)+len(candidates),576),dtype=np.int16)
    skip = {}
    n=0
    for a in items:
        try:
            seen[n]=thumb(ROOT/"docs"/a["image"])[0]
            n+=1
        except ValueError:
            continue
    accepted = {}
    for batch, r in candidates:
        a=dict(r)
        uid=a["id"]
        old_id=uid.replace("w5a_", "ar5_", 1)
        older = old_by_id.get(old_id) if uid.startswith("w5a_") else None
        refresh = older and older["journal_tier"]=="arxiv-or-sat" and key(older)[1]==key(a)[1]
        if uid in existing or uid in banned or key(a) in sources:
            if uid not in previous["ids"]: skip[uid]="already recorded or excluded"
            continue
        try:
            src=validate_source(a,batch)
            gray,(w,h)=thumb(src)
            if not refresh and np.min(np.abs(seen[:n]-gray).mean(axis=1)) < 3.2:
                raise ValueError("near duplicate")
        except (KeyError,ValueError,OSError) as exc:
            skip[uid]=str(exc)
            continue
        a.pop("image_file")
        for k in ["num","quality_score","local_file"]:
            a.pop(k,None)
        if "grid-heatmap-planning" in a["topics"]:
            a.setdefault("grid_evidence","grid-or-coverage")
        if refresh:
            uid=a["id"]=old_id
            upgrades.add(uid)
            items.remove(older)
        a.update(image=f"figures/{uid}.webp", width=w, height=h, review_version=5, is_structural=True,
                 preview_sha256=sha256(src.read_bytes()).hexdigest())
        if any(str(ROOT).lower() in str(v).lower() for v in a.values()):raise ValueError("local file path")
        items.append(a)
        accepted[uid]=src
        existing.add(uid)
        sources.add(key(a))
        seen[n]=gray
        n+=1
    for a in items:
        if "alns-algorithms" not in a["topics"]:
            continue
        method=re.compile(r"\b(?:alns|adaptive[- ]large[- ]neighbou?rhood[- ]search)\b", re.I)
        a["alns_evidence"]=("caption" if method.search(a["caption"]) else
                            "title" if method.search(a["title"]) else "paper")
    ids=sorted((set(accepted)|set(previous["ids"]))-upgrades)
    updated=[a for a in items if a["id"] in ids]
    summary={"prior_figures":len(original),"added_figures":len(updated),"upgraded_ids":sorted(upgrades),
             "papers_represented":len({a["doi"].lower() for a in updated}),
             "new_papers":len({a["doi"].lower() for a in updated}-{a.get("doi","").lower() for a in original}),
             "by_tier":dict(Counter(a["journal_tier"] for a in updated)),
             "by_topic":dict(Counter(t for a in updated for t in a["topics"])),
             "by_journal":dict(Counter(a["journal"] for a in updated))}
    print(json.dumps(summary,ensure_ascii=False))
    print("skipped",len(skip),Counter(skip.values()),flush=True)
    if not apply:
        return
    for a in items:
        if a["id"] not in accepted:
            continue
        src=accepted.get(a["id"])
        if src:
            dest=ROOT/"docs"/a["image"]
            if dest.resolve().parent!=(ROOT/"docs/figures").resolve(): raise ValueError("target outside gallery")
            if dest.exists() and sha256(dest.read_bytes()).hexdigest()!=a["preview_sha256"]:
                if a["id"] not in upgrades:
                    raise ValueError(f"Different file already exists at {dest.name}")
                backup = ROOT/"data/upgrade_work"/dest.name
                backup.parent.mkdir(exist_ok=True)
                if not backup.exists():
                    shutil.copyfile(dest,backup)
            shutil.copyfile(src,dest)
        validate_item(a,ROOT/"docs",banned)
    for dest, obj in [(manifest,items),(archive,{**summary,"ids":ids})]:
        tmp=dest.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        tmp.replace(dest)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("paths",nargs="+",type=Path)
    ap.add_argument("--apply",action="store_true")
    opts=ap.parse_args()
    prepare(opts.paths,opts.apply)
