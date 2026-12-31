"""Exact checker, no optimizer. Run on the private clean VM with its transcript as argument."""
from collections import Counter
from itertools import permutations, combinations, product
import json
import numpy as np


def ok(test,why):
    if not test:
        raise ValueError(why)


def classes(groups):
    # Act independently on each representative by all 288 explicit permutations.
    ids=[-1]*2187
    pair=[{frozenset((1,i)),frozenset({1,2,3,4}-{1,i})} for i in (3,4,2)]
    for j,(x,size,_) in enumerate(groups):
        v=[x//(3**k)%3 for k in reversed(range(7))]
        orbit=set()
        for order in permutations(range(1,5)):
            f=(0,)+order
            tails=[pair.index({frozenset(f[i] for i in edge) for edge in t}) for t in pair]
            a,b=tails[v[5]],tails[v[6]]
            for digits in permutations(range(3)):
                h=sum(digits[v[i]]*3**(6-f[i]) for i in range(5))
                orbit.update((h+3*a+b,h+3*b+a))
        ok(len(orbit)==size and min(orbit)==x,"orbit size")
        for y in orbit:
            ok(ids[y]==-1,"overlap")
            ids[y]=j
    ok(-1 not in ids,"partition")
    return ids


def capacities(ids,n):
    # Enumerate the exact shells around EVERY possible center, not only orbit reps.
    costs=np.zeros((2,2187,n),dtype=np.int64)
    shadow=[0]*n
    for i in range(2187):
        j=ids[i]
        shadow[j]|=1<<j
        costs[0,i,j]=12
        costs[1,i,j]=13
        before=[]
        for k in (1,3,9,27,81,243,729):
            digit=i//k%3
            moves=[(v-digit)*k for v in (0,1,2) if digit!=v]
            for delta in moves:
                row=ids[i+delta]
                shadow[j]|=1<<row
                costs[0,i,row]+=6
                costs[1,i,row]+=4
                for prev in before:
                    costs[1,i,ids[i+delta+prev]]+=1
            before+=moves
    ok(np.all(costs[0].sum(axis=1)==96) and np.all(costs[1].sum(axis=1)==153),"shell counts")
    return costs.reshape(-1,n),shadow


def replay_prices(data,public,certs):
    groups=data["groups"]
    n=len(groups)
    ok(n==26 and len(certs)>0,"missing prices")
    sizes=[g[1] for g in groups]
    ids=classes(groups)
    cost,shadow=capacities(ids,n)
    ok(shadow==[g[2] for g in groups],"neighbors")
    R={int(p,3) for p,c in Counter(w[:7] for w in public).items() if c==3 and len(set(p[:5]))>1}
    old=sum(1<<i for i,(rep,_,_) in enumerate(groups) if rep in R)
    ok(len(R)==180 and {i for i,k in enumerate(ids) if old>>k&1}==R,"old support")
    def ratio(weight,covered):
        ok(len(weight)==n and all(type(w)==int and 0<=w<=100000000 for w in weight),"price range")
        ok(all(not w or not covered>>j&1 for j,w in enumerate(weight)),"non-hole price")
        demand=18*sum(size*w for size,w in zip(sizes,weight))
        ok(demand>0,"empty witness")
        # Every scalar product is <=153*10^8, within signed 64 bits.
        bound=int(np.max(cost@np.array(weight,dtype=np.int64)))
        ok(bound>0,"empty capacity")
        return (demand+bound-1)//bound
    # Independent deletion controls for the price certificates.
    for bad,covered in [([0]*n,0),([-1]+[0]*(n-1),0),([1]*n,1)]:
        try:
            ratio(bad,covered)
        except ValueError:
            continue
        raise ValueError("invalid certificate accepted")
    index=dict(certs)
    ok(len(index)==len(certs),"duplicate prices")
    stats={}
    non_R=[]
    def visit(j,mask,cov,m):
        if j<n:
            visit(j+1,mask,cov,m)
            if m+sizes[j]<185:
                visit(j+1,mask+(1<<j),cov|shadow[j],m+sizes[j])
            return
        y=[int(not cov>>b&1) for b in range(n)]
        holes=sum(s*t for s,t in zip(sizes,y))
        charge=ratio(y,cov) if holes else 0
        if mask==old:
            ok(holes==9,"old holes")
            charge=max(charge,15)
        elif m==180:
            non_R.append((charge,holes))
        initial=3*m+charge
        weak=int(initial<555)
        if mask in index:
            ok(weak,"redundant vector")
            charge=ratio(index.pop(mask),cov)
            ok(3*m+charge>=555,"insufficient price")
        row=stats.setdefault(m,[m,0,2188,100000,0,100000,0])
        row[1]+=1
        row[2]=min(row[2],holes)
        row[3]=min(row[3],initial)
        row[4]+=weak
        row[5]=min(row[5],3*m+charge)
        row[6]+=int(3*m+charge<555)
    visit(0,0,0,0)
    rows=sorted(stats.values())
    ok(not index and [r[:5] for r in rows]==data["results"],"baseline and completeness")
    ok(sum(r[4]-r[6] for r in rows)==len(certs),"weight accounting")
    return dict(rows=rows,controls=3,certificates=len(certs),other180=len(non_R),
                other180_min_charge=min(x[0] for x in non_R),other180_min_holes=min(x[1] for x in non_R),
                largest_unresolved=max(r[0] for r in rows if r[6]))


if __name__=="__main__" and "CERTIFICATES" not in globals():
    import sys
    from pathlib import Path
    lines=Path(sys.argv[1]).read_text().splitlines()
    def record(key):
        out=[json.loads(t[len(key)+1:]) for t in lines if t.startswith(key+" ")]
        ok(len(out)==1,key)
        return out[0]
    public=Path("r00_phase0/evidence/covering-code-3-10-2-upper-555.txt").read_text().splitlines()
    ok(replay_prices(record("FLATS"),public,record("PRICES"))==record("WEIGHTED"),"transcript")
    print("integer replay OK")
