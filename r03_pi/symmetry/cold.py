"""Standalone standard-library verifier for certificates.json. No solver or generator."""
from collections import Counter
from itertools import product
import json


def need(test,msg):
    if not test:
        raise ValueError(msg)


def edges(x):
    for i,c in enumerate(x):
        for d in '012':
            if c!=d:
                yield x[:i]+d+x[i+1:]


def action(x):
    head=x[:5]
    tail=x[5:]
    # Head letters, tail exchange, head positions (1234) and (12).
    # On the three pairings the latter two act by (12) and (01), respectively.
    for alpha in ('120','210'):
        yield head.translate(str.maketrans('012',alpha))+tail
    yield head+tail[::-1]
    yield x[0]+x[4]+x[1:4]+tail.translate(str.maketrans('012','021'))
    yield x[0]+x[2]+x[1]+x[3:5]+tail.translate(str.maketrans('012','102'))


def quotient(original):
    indices={}
    points=[]
    for word in product("012",repeat=7):
        x="".join(word)
        if x in indices:
            continue
        i=len(points)
        points.append(x)
        stack=[x]
        indices[x]=i
        while stack:
            for y in action(stack.pop()):
                if y not in indices:
                    indices[y]=i
                    stack.append(y)
                need(indices[y]==i,"component")
    sizes=Counter(indices.values())
    n=len(points)
    old={indices[x] for x in original}
    need(len(original)==180 and {x for x,i in indices.items() if i in old}==set(original),"reference invariant")
    A=[]
    for x in points:
        freq=Counter(indices[y] for y in edges(x))
        A.append([freq[i] for i in range(n)])
    for x,i in indices.items():
        freq=Counter(indices[y] for y in edges(x))
        need(A[i]==[freq[j] for j in range(n)],"not equitable")
    groups=[]
    costs=[]
    for i,row in enumerate(A):
        # Two steps return in 14 ways, reach a neighbor in one way,
        # and reach a distance-two point in two ways.
        unit=[int(i==j) for j in range(n)]
        B=[sum(row[k]*A[k][j] for k in range(n))-14*unit[j]-row[j] for j in range(n)]
        need(sum(B)==168 and all(x>=0 and x%2==0 for x in B),"quadratic relation")
        costs.append([12*unit[j]+6*row[j] for j in range(n)])
        costs.append([13*unit[j]+4*row[j]+B[j]//2 for j in range(n)])
        shadow=sum(1<<j for j in range(n) if row[j] or i==j)
        groups.append([int(points[i],3),sizes[i],shadow])
    return groups,costs,sum(1<<i for i in old)


def audit(raw):
    data=json.loads(raw)
    groups,costs,old=quotient(data["R"])
    n=len(groups)
    sizes=[row[1] for row in groups]
    prices=dict(data["prices"])
    need(len(prices)==len(data["prices"])>0,"price entries")
    def bound(missed,w):
        need(len(w)==n and all(type(t)==int and t>=0 for t in w),"integer prices")
        support=[(j,t) for j,t in enumerate(w) if t]
        need(support and all(missed>>j&1 for j,t in support),"support of prices")
        cap=max(sum(row[j]*t for j,t in support) for row in costs)
        total=18*sum(sizes[j]*t for j,t in support)
        q,r=divmod(total,cap)
        return q+int(r>0)
    # The price checker must reject invalid signs, zero mass and charging inside a border.
    for y,a in [((1<<n)-1,[-1]*n),((1<<n)-1,[0]*n),(0,[1]*n)]:
        try:
            bound(y,a)
        except ValueError:
            continue
        raise ValueError("untested price")
    # Enumerate directly by selected indices; stopping at every partial combination
    # differs from the binary inclusion tree and level-by-level generation.
    rows={}
    other=[]
    small=[]
    def inspect(first,selected,missed,m):
        w=[missed>>i&1 for i in range(n)]
        h=sum(s*t for s,t in zip(sizes,w))
        price=bound(missed,w) if missed else 0
        if selected==old:
            need(h==9,"reference holes")
            price=max(price,15)
        elif m==180:
            other.append([price,h])
        elif m<180:
            small.append(price)
        plain=3*m+price
        final=plain
        if selected in prices:
            final=3*m+bound(missed,prices.pop(selected))
            need(plain<555<=final,"invalid strengthening")
        row=rows.setdefault(m,[m,0,2188,100000,0,100000,0])
        row[1]+=1
        row[2]=min(row[2],h)
        row[3]=min(row[3],plain)
        row[4]+=int(plain<555)
        row[5]=min(row[5],final)
        row[6]+=int(final<555)
        for j in range(first,n):
            if m+sizes[j]<185:
                inspect(j+1,selected|(1<<j),missed&~groups[j][2],m+sizes[j])
    inspect(0,0,(1<<n)-1,0)
    need(not prices,"unused certificate")
    return dict(groups=groups,rows=sorted(rows.values()),other180=len(other),
                other180_min_charge=min(row[0] for row in other),
                other180_min_holes=min(row[1] for row in other),
                smaller=len(small),smaller_min_charge=min(small),
                certificates=len(data["prices"]),controls=3)


if "INPUT_JSON" in globals() or __name__=="__main__":
    if "INPUT_JSON" not in globals():
        from pathlib import Path
        INPUT_JSON=Path(__file__).with_name("certificates.json").read_text()
    print("EXACT",json.dumps(audit(INPUT_JSON)),flush=True)
