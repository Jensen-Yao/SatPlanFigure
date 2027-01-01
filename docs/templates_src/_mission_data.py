"""One small observation-planning instance shared by the mechanism figures.

All six strips and all intermediate states are evaluated from the same demand cells.
The repair step is one ALNS iteration, not a claim about general optimality.
"""
from itertools import combinations
from copy import deepcopy
from . import _mechanisms as m
import numpy as np

DEFAULT = {
    "heat": [[1+(7*r+5*c)%4 + max(0,10-3*abs(c-5)-2*abs(r-3)) for c in range(8)] for r in range(8)],
    "starts": [0,3,8,12,15,21], "durations": [4,4,3,4,3,4], "slew": 1,
    "tracks": [[1,2],[-1,3],[-1,1],[1,4],[-1,5],[1,0]], "strip_width": 2,
    "initial": "ACD", "remove": "AD",
    "weights": [3,2,4,1], "uses": [4,7,0,3], "scores": [28,14,0,12], "reaction": 0.35
}
GUIDE = {
    "heat": "8 rows by 8 columns of non-negative demand weights, read from the top.",
    "starts": "Six ordered start times for A to F in minutes, 0–120.",
    "durations": "Six positive durations in minutes. Keep bars wide enough to see.",
    "slew": "Non-negative minimum gap between acquisitions, in minutes.",
    "tracks": "Six pairs [direction, offset]. Direction is +1 or -1, offset is the first column in the entering row. Each pair of rows shifts one cell to the right.",
    "strip_width": "Width of a strip in grid columns (1–3).",
    "initial": "Three different feasible IDs in chronological order, e.g. ACD.",
    "remove": "Two IDs in the incumbent to be removed together, e.g. AD.",
    "weights": "Four positive operator prior weights.",
    "uses": "Four operator counts from a segment. Use zero for unused operators.",
    "scores": "Four accumulated operator credits for this segment. Zero calls imply zero credit.",
    "reaction": "Reaction factor from 0 to 1."
}

IDS = "ABCDEF"


def ordered(s):
    return "".join(sorted(s))


class Instance:
    def __init__(self, values=None):
        p = deepcopy(m.read(DEFAULT, values))
        self.input = p
        self.heat = m.heat_field(p)
        self.total = float(self.heat.sum())
        starts = m.array(p, "starts", (6,), 0, 120)
        duration = m.array(p, "durations", (6,), 0.01, 120)
        self.gap = m.scalar(p, "slew", 0, 120)
        if (np.diff(starts)<0).any():
            raise ValueError("Windows must be in chronological order")
        self.times = {i:(float(t),float(t+d)) for i,t,d in zip(IDS,starts,duration)}
        self.end = max(t[1] for t in self.times.values())+self.gap
        self.conflicts = [a+b for a,b in combinations(IDS,2) if self.times[a][1]+self.gap>self.times[b][0]+1e-9]
        self.width = m.scalar(p,"strip_width",1,3,integer=True)
        self.tracks = dict(zip(IDS, m.array(p,"tracks",(6,2),-5,7,integer=True)))
        self.masks = {}
        row,col = np.indices((8,8))
        for i,(direction,offset) in self.tracks.items():
            first = offset + (row if direction==1 else 7-row)//2
            mask = (col>=first) & (col<first+self.width)
            if abs(direction)!=1 or not mask.any():
                raise ValueError("Each track must intersect the region and have direction +1 or -1.")
            self.masks[i] = mask
        init, destroy = p["initial"], p["remove"]
        if not isinstance(init,str) or len(init)!=3 or init!=ordered(set(init)) or not set(init)<=set(IDS) or not self.feasible(init):
            raise ValueError("Need three different, ordered and compatible incumbent observations.")
        if not isinstance(destroy,str) or len(destroy)!=2 or len(set(destroy))!=2 or not set(destroy)<=set(init):
            raise ValueError("The destroy set must contain two different incumbent IDs.")
        self.states = [init,ordered(set(init)-set(destroy))]
        self.moves = []
        for _ in range(2):
            s = self.states[-1]
            moves = {i:self.gain(s,i) if self.feasible(s+i) else None for i in IDS if i not in s}
            viable = [i for i,v in moves.items() if v is not None]
            if not viable:
                raise ValueError("Greedy repair stalled; change the removal operator or windows.")
            best = max(viable,key=moves.get)
            self.moves.append((moves,best))
            self.states.append(ordered(s+best))
        self.trials = sorted([(self.value(ordered(t)),ordered(t)) for t in combinations(IDS,3) if self.feasible(t)], key=lambda z:(-z[0],z[1]))
        self.initial, self.repaired = init, self.states[-1]
        self.difference = self.value(self.repaired)-self.value(init)
        self.chosen = self.repaired if self.difference>=0 else init
        self.weights = m.array(p,"weights",(4,))
        self.uses = m.array(p,"uses",(4,),integer=True)
        self.scores = m.array(p,"scores",(4,))
        self.factor = m.scalar(p,"reaction",0,1)
        if (self.weights<=0).any() or (self.scores[self.uses==0]!=0).any():
            raise ValueError("Prior weights must be positive. Unused operators have no reward.")
        means = np.divide(self.scores,self.uses,out=self.weights.copy(),where=self.uses>0)
        self.after = (1-self.factor)*self.weights+self.factor*means
        if self.after.sum()<=0:
            raise ValueError("All updated weights are zero.")

    def feasible(self, s):
        return not any(set(pair)<=set(s) for pair in self.conflicts)

    def union(self,s):
        mask = np.zeros((8,8),bool)
        for i in s:
            mask |= self.masks[i]
        return mask

    def value(self,s):
        return float(self.heat[self.union(s)].sum())

    def gain(self,s,i):
        return float(self.heat[self.masks[i] & ~self.union(s)].sum())

    def evidence(self):
        return {"demand":self.total, "windows":self.times, "gap_min": self.gap, "conflicts":self.conflicts,
                "per_pass":{i:self.value(i) for i in IDS},
                "states":[{"plan":s,"covered":int(self.union(s).sum()),"value":self.value(s),
                           "duplicate_credit":sum(self.value(i) for i in s)-self.value(s)} for s in self.states],
                "insertion_candidates":self.moves,"change":self.difference,"accepted":self.chosen,
                "feasible_triples":self.trials,"probability_before":(self.weights/self.weights.sum()).tolist(),
                "probability_after":(self.after/self.after.sum()).tolist()}
