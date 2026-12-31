"""Finite interfaces for the 16-outside-R obstruction. Read only public codewords."""
from collections import Counter
from itertools import combinations, product


def ball(s):
    return {s}|{s[:i]+a+s[i+1:] for i in range(len(s)) for a in "012" if s[i]!=a}


def d(x,y):
    return sum(a!=b for a,b in zip(x,y,strict=True))


def panel_geometry(words):
    P = {p for p,n in Counter(w[:7] for w in words).items() if n==3}
    A = [c*5 for c in '012']
    R = P-{a+'01' for a in A}
    private = Counter(x for p in P for x in ball(p))
    def head(x):
        return min(d(x[:5],a) for a in A)
    distribution = Counter()
    common = Counter()
    minimum = 15
    for p in R:
        X = {x for x in ball(p)-{p} if private[x]==1}
        T = {x for x in X if head(x)>=3}
        # A free helper must reach T and the off-diagonal neighbors at head distance two.
        extra = {x for x in X if head(x)==2 and x[5]!=x[6]}
        minimum = min(minimum,len(T | extra))
        if T:
            if len(T)<2:
                raise ValueError("at least two")
            helpers = set.intersection(*map(ball,T))-{p}
            if any(head(q)<=2 for q in helpers):
                raise ValueError("panel helper")
            common.update(helpers)
            distribution['T'+str(len(T))]+=1
        else:
            good = False
            for a in A:
                F = {x for x in X if d(x[:5],a)==2 and x[5]!=x[6] and
                     all(d(x[:5],b)>=4 for b in A if b!=a)}
                if len(F)<4:
                    continue
                freq = Counter(q for x in F for q in ball(x)-{p} if d(q[:5],a)<=2)
                if max(freq.values(),default=0)<=1:
                    distribution['F'+str(len(F))]+=1
                    good = True
                    break
            if not good:
                raise ValueError("short or overlapping")
    return dict(types=dict(distribution),free_min=minimum,max_shared=max(common.values(),default=0),
                alternatives=len(common),shared={q:n for q,n in common.items() if n>1})


def four_slices():
    # If four words hit 52, there must be D_i, D_j, D_k, B_i, all nonzero suffixes.
    N = ["".join(t) for t in product("012",repeat=3) if len(set(t))==2]
    b = [[sum(1<<i for i,x in enumerate(N) if d(x,y)<=r) for r in range(3)] for y in N]
    tight = left = 0
    for (a0,_,a),(c0,_,c),(e0,_,e),(f0,f,_) in product(b,repeat=4):
        if (a|c0|e0|f0).bit_count()!=16:
            continue
        tight+=1
        left=max(left,(c|a0|e0|f).bit_count()+(e|a0|c0|f).bit_count())
    return [tight,left]
