"""Cold bridge for the two-defect case. No SAT or mathematical search."""
from itertools import combinations,product
from collections import Counter
import json
from pathlib import Path


def neighbors(w):
    return {w[:i]+c+w[i+1:] for i,a in enumerate(w) for c in "012" if c!=a}


def dist(a,b):
    return sum(u!=v for u,v in zip(a,b,strict=True))


def check(public):
    supports = Counter(w[:7] for w in public)
    pp = {w for w in supports if supports[w]==3}
    exceptions = {a*5+"22" for a in "012"}
    regular = pp-{a*5+"01" for a in "012"}
    touch = Counter(x for p in pp for x in [p,*neighbors(p)])
    witnesses = {}
    lengths = Counter()
    for p in sorted(regular):
        ud = {x:[dist(x,e) for e in exceptions] for x in neighbors(p) if touch[x]==1}
        u = {x for x,ds in ud.items() if min(ds)>=3}
        v = {x for x in u if ud[x].count(3)<=1}
        if len(u)<6 or not v:
            raise ValueError("premises")
        pairs = {}
        for w in {y for x in u for y in [x,*neighbors(x)]} - pp:
            hits = u & (neighbors(w)|{w})
            if len(hits)>2:
                raise ValueError("diameter")
            if len(hits)==2:
                pairs[w]=hits
        witnesses[p]=(u,v,pairs)
        lengths[len(u),len(v)]+=1
    conflicts = []
    singles = []
    for p,q in combinations(witnesses,2):
        u,v,pairs = witnesses[p]
        z,t,more = witnesses[q]
        if len(u)==len(z)==6:
            common = pairs.keys() & more.keys()
            if set.union(set(),*(pairs[w] for w in common))==u and set.union(set(),*(more[w] for w in common))==z:
                conflicts.append([p,q,len(common)])
        if len(v)<=2 and len(t)<=2:
            close = set.intersection(*(neighbors(x)|{x} for x in v|t)) - pp
            if close:
                singles.append([p,q,len(close)])
    return {"regular":len(witnesses),"counts":sorted([x,y,n] for (x,y),n in lengths.items()),
            "pair_conflicts":conflicts,"single_conflicts":singles}


if __name__ == "__main__":
    print(json.dumps(check(Path("r00_phase0/evidence/covering-code-3-10-2-upper-555.txt").read_text().splitlines())))
