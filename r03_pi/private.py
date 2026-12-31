"""Ternary private-neighbor and diagonal-panel reduction. PUBLIC supplies the 555 words."""
from itertools import product,combinations
from collections import Counter
import numpy as np


def analyse():
    A = [a*5 for a in '012']
    P = sorted(p for p,m in Counter(w[:7] for w in PUBLIC).items() if m==3)
    R = sorted(set(P)-{a+"01" for a in A})
    E = [a+"22" for a in A]
    def d(x,y):
        return sum(c!=e for c,e in zip(x,y))
    def sphere(p):
        return {p[:i]+c+p[i+1:] for i,t in enumerate(p) for c in '012' if c!=t}
    own = Counter(x for p in P for x in [p,*sphere(p)])
    size=Counter()
    profiles={}
    for p in R:
        X = [x for x in sphere(p) if own[x]==1]
        U = [x for x in X if min(d(x,e) for e in E)>=3]
        V = [x for x in U if sum(d(x,e)==3 for e in E)<=1]
        F = [x for x in X if min(d(x,a) for a in A)>=3 or
                (x[5]!=x[6] and sorted(d(x,a) for a in A)[1]>=4)]
        T = [x for x in F if min(d(x,a) for a in A)>=3]
        key = len(X),len(U),len(V),len(F),len(T)
        size[key]+=1
        profiles[key]=(p,sorted(X))
    print("P/R",len(P),len(R),"private",size,flush=True)
    for k,pr in sorted(profiles.items()):
        print(k,pr)
    # Aggregate incidence by panel. Classes D, B, S, L and J (head distance 2).
    vec = [[12,0,0],[13,1,1],[0,6,6],[1,4,4],[6,0,0],[4,0,0],[0,1,1],[1,0,0]]
    rows=[np.roll(v,j) for v in vec for j in range(3)]
    for m in (5,6):
        stats=Counter()
        def branch(left, i, y, c):
            if max(y)>left*13 or sum(y)>left*15:
                return
            if not left:
                stats[tuple(c)]+=1
                return
            for k in range(i,len(rows)):
                c[k//3]+=1
                branch(left-1,k,y-rows[k],c)
                c[k//3]-=1
        branch(m,0,np.array([18]*3),[0]*8)
        print("caps",m,len(stats),flush=True)
        for func in [lambda c:c[3]+c[5],lambda c:sum(c[4:]),lambda c:sum(c[6:]),lambda c:c[5]+c[6]+c[7]]:
            print(max(map(func,stats)),[k for k in stats if func(k)==max(map(func,stats))][:10])
        if m==5:
            print("caps5",list(stats))


analyse()
