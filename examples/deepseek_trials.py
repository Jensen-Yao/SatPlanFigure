"""Run three illustrative numeric tasks and a model-written method diagram."""
from pathlib import Path
import json
from satplan_figure.planner import run_design
from satplan_figure.blueprint import analyze_layout

cases = [
    ("architecture", "Design a closed loop for agile satellite observation planning. Stage 1 grid the region and discount demand by cloud. Stage 2 generate feasible strips respecting slew and visibility. Stage 3 use ALNS with destroy, regret repair and adaptive weights. Stage 4 execute imaging and downlink. Feed uncovered demand back into the grid.", None,"ar5_2211_00759_f1"),
    ("windows","Explain how to schedule conflicting imaging windows under a one-minute slew time to maximize reward.",
     dict(starts=[0,3,8,12,15,21],durations=[4,4,3,4,3,4],rewards=[5,8,4,7,9,5],slew=1),"tpl_02_aeos_imaging_downlink_gantt"),
    ("operator","Show ALNS per-operator learning at the end of a segment. Compare the new roulette probabilities with the original ones. Preserve the unused operator.",
     dict(weights=[3,2,4,1],uses=[4,7,0,3],scores=[28,14,0,12],reaction=0.35),"ar5_2211_00759_f1"),
    ("grid","Choose successive diagonal swaths that capture high priority grid cells. Explain the marginal contribution of each pass and remaining heat with no double counting.",
     dict(heat=[[1+(7*r+5*c)%4+max(0,10-3*abs(c-5)-2*abs(r-3)) for c in range(8)] for r in range(8)],strip_width=2,budget=3),"tpl_14_dggs_hexagonal_strip_decomposition"),
]

def run():
    catalog=json.loads(Path('data/catalog.json').read_bytes())['figures']
    failed = []
    for key,task,data,ref in cases:
        dest=Path('outputs/deepseek')/key
        if dest.with_suffix('.plan.json').exists():continue
        try:
            item=next(a for a in catalog if a['id']==ref)
            evidence=dict(id=ref,caption=item['caption'][:240],layout=analyze_layout(Path('docs')/item['image'],item['figure_type']))
            print(key,run_design(task,data,dest,evidence),flush=True)
        except (OSError, ValueError, RuntimeError, StopIteration) as e:
            failed.append(key)
            print(key,type(e).__name__,str(e)[:220],flush=True)
    if failed:
        raise SystemExit("Failed trials: " + ", ".join(failed))
if __name__=='__main__':run()
