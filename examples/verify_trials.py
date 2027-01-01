"""Replay validated JSON locally. Check fixture values independently of the drawing code."""
from __future__ import annotations

from itertools import combinations
import json
from pathlib import Path

import fitz

from .deepseek_trials import cases
from satplan_figure.planner import parse_plan, run_design


def check():
    report = {}
    for key, task, data, ref in cases:
        previous = json.loads((Path(__file__).parent/"recorded"/(key+".json")).read_bytes())
        raw = json.dumps(previous["plan"])
        plan = parse_plan(raw, data)
        # Replay the actual saved answer with the installed renderer. No fresh API call.
        stem = Path("outputs/replay") / key
        result = run_design(task, data, stem, {"id": ref}, ask=lambda _: raw, attempts=1)
        with fitz.open(stem.with_suffix(".pdf")) as doc:
            text = " ".join(doc[0].get_text().split())
        report[key] = dict(template=result["template"], live_attempts=previous["attempts"],
                           replay_score=result["score"], reference=ref)
        if key == "architecture":
            for word in ("grid", "cloud", "visibility", "slew", "destroy", "regret", "weight", "downlink"):
                assert word in text.lower(), word
            assert plan["params"]["feedback"] in text
        if key == "windows":
            s, d, r = data["starts"], data["durations"], data["rewards"]
            reward, selected = max(
                (sum(r[i] for i in ix), "".join(chr(65+i) for i in ix))
                for length in range(1,len(r)+1) for ix in combinations(range(len(r)),length)
                if all(s[u]+d[u]+data["slew"] <= s[v] for u,v in zip(ix,ix[1:]))
            )
            assert " ".join(selected) in text and f"Total reward {reward}" in text, text
            report[key].update(selected=selected,total=reward)
        if key == "operator":
            a = data["reaction"]
            weights = [w if not n else w+a*(score/n-w)
                       for w,n,score in zip(data["weights"],data["uses"],data["scores"])]
            probs = [f"{w/sum(weights):.1%}" for w in weights]
            assert all(p in text for p in probs)
            report[key].update(probabilities=probs)
        if key == "grid":
            demand = {(r,c): val for r,row in enumerate(data["heat"]) for c,val in enumerate(row)}
            tracks = [{(r,c) for r,c in demand if 0 <= c-b-(7-r if inverse else r)//2 < data["strip_width"]}
                      for inverse in (True,False) for b in range(-8,8)]
            used = set()
            gains = []
            for _ in range(data["budget"]):
                best = max(tracks, key=lambda t: sum(demand[i] for i in t-used))
                gains.append(sum(demand[i] for i in best-used))
                used.update(best)
            total = sum(demand.values())
            ratio = f"{sum(gains)/total:.1%}"
            assert f"{len(used)} / 64" in text and ratio in text
            assert all(f"{g/total:.1%}" in text for g in gains)
            report[key].update(gains=gains,total=total,covered=len(used),captured=ratio)
    payload = json.dumps(report,indent=2)
    Path("outputs/replay/verification.json").write_text(payload,encoding="utf8")
    print(payload)


if __name__ == "__main__":
    check()
