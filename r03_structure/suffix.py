"""Recalculate exact short-suffix capacities without any numeric packages."""
from itertools import combinations, product
from operator import or_
from functools import reduce
import json


def tables():
    suffixes = ["".join(w) for w in product("012",repeat=3)]
    bad = [w for w in suffixes if len(set(w))==2]
    zero = [w for w in suffixes if w not in bad]
    def hits(w, r):
        return sum(1<<i for i,u in enumerate(bad) if sum(c!=d for c,d in zip(w,u))<=r)
    sizes = [[max(hits(w,r).bit_count() for w in group) for r in range(3)] for group in (zero,bad)]
    maxima = []
    for nz in range(3):
        choices = [reduce(or_, (hits(x,1) for x in c),0) for c in combinations(zero,nz)]
        maxima.append([max((a|b).bit_count() for b in
                           (reduce(or_, (hits(x,1) for x in c),0) for c in combinations(bad,h))
                           for a in choices) for h in range(5)])
    mixed = max((hits(w,2)|hits(v,1)).bit_count() for w in suffixes for v in bad)
    return {"radii":sizes,"host":maxima,"mixed":mixed}


if __name__ == "__main__":
    print(json.dumps(tables()))
