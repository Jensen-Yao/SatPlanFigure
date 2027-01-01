"""Run DeepSeek only with --live. Defaults to offline replay of the recorded compositions."""
from pathlib import Path
import json
import sys
from satplan_figure.mission_design import design, Instance, validate

TASKS = {
    "planning": ("Connect the B spacecraft footprint to candidate imaging windows and the spatial effects of destroy and repair. Show geometry and constraints above the spatial states. Two rows. Explain the gain in covered demand.", ["paper_2206_10178_f2","paper_2608_24471_f1"]),
    "search": ("Explain how greedy repair chooses two insertions by marginal reward. Show the full decision graph including rejected alternatives. Also show why D loses value after B and how repaired and original schedules accumulate demand. Two rows.",["paper_2412_09090_f2","pmc_PMC13334028_f6"]),
    "tradeoff": ("Show how the six geometric strip options lead to different feasible schedules. Explain why collecting more cells need not mean a larger weighted reward, comparing BCE to ADF. Use a strip atlas and quantify the distinction with a plot and any other supporting panel. Two rows.",["paper_2206_10178_f4","jats_rs16010194_f6"])
}
if __name__=="__main__":
    inst=Instance()
    for key,(task,refs) in TASKS.items():
        file=Path("examples/recorded")/("mission_"+key+".json")
        if "--live" in sys.argv:
            if file.exists():
                continue
            plan=design(task,inst,refs)
            print(key,plan,flush=True)
            file.write_text(json.dumps(plan,indent=2)+"\n",encoding="utf8")
        else:
            from satplan_figure.mission_plate import export
            spec=validate(json.loads(file.read_bytes()),inst)
            print(key,export(inst,spec,Path("outputs/mission")/key),flush=True)
