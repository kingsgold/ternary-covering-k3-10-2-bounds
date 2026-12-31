"""Check a proposed integer dual, independently of the Lean definitions."""
from fractions import Fraction
from math import comb
from itertools import product
from collections import Counter
import json

V=3**10
N=201


def need(ok,msg):
    if not ok:
        raise ValueError(msg)


def check(weight, words):
    a,b,c,fan,shell=weight
    need(all(type(x)==int for x in weight) and b>=0,"coefficients")
    # Krawtchouk coefficients by the binomial formula, no adjacency recurrence.
    def K(t,r):
        return sum((-1)**i*2**(r-i)*comb(t,i)*comb(10-t,r-i) for i in range(r+1))
    spectrum=[]
    for t in range(11):
        eig=sum(K(t,j) for j in range(3))
        rem=eig*eig-a-b*K(t,1)-c*int(not t)
        need(rem>=0,"negative spectral pivot")
        spectrum.append([K(t,1),eig,rem])
    # Direct balls of centers with support at most two around the origin.
    def around(x):
        for i,u in enumerate(x):
            for v in '012':
                if u!=v:
                    yield x[:i]+v+x[i+1:]
    def ball(x):
        adj=set(around(x))
        return {x}|adj|{z for y in adj for z in around(y)}
    origin='0'*10
    inner={origin,*around(origin)}
    rad=ball(origin)
    layer=rad-inner
    adj=sorted(inner-{origin})
    need((len(inner),len(rad),len(layer))==(21,N,180),"volume")
    score=[0]*11
    kernel=[]
    for d in range(11):
        q='1'*d+'0'*(10-d)
        Z=ball(q)
        score[d]=len(set(adj)&Z)
        kernel.append(len(rad&Z))
        if d<=2:
            need(len(layer&Z)>=shell,"sphere incidence")
    need(score==[20,20,4,3]+[0]*7 and (score[2]-20)%3==2,"residue")
    table=[]
    for q in sorted(rad):
        T=ball(q)
        I={q,*around(q)}
        table.append((sum(1<<j for j,y in enumerate(adj) if y in I),
                      sum(1<<j for j,y in enumerate(adj) if y in T)))
    counts=Counter()
    for i,(m,p) in enumerate(table):
        for n,q in table[:i+1]:
            counts[20-(m|n|(p&q)).bit_count()]+=1
    need(max(counts)<=fan,"outgoing capacity")
    # Every cover of size <=323 can also be padded to 323.
    m=323
    excess=N*m-V
    slack=(fan+2)*excess+42*m-2*V
    def loss(t):
        return (fan+2)*t-2*int(t>0)-fan*min(t,2)
    for t in range(m):
        need(loss(t)>=0 and loss(t)>=(fan+2)*t-2-2*fan,"loss")
        peak=(fan+2)*(shell*(t+1)-180)-(2+2*fan)*180
        need(peak>slack or t*(t-1)<=loss(t),"peak")
    bound=(a-3*N)*m+2*V+Fraction(c*m*m,V)
    need(bound>slack,"no strict gap")
    need(len(words)==len(set(words))==555 and all(len(x)==10 and set(x)<=set("012") for x in words),"control")
    hits=Counter(y for x in words for y in ball(x))
    need(len(hits)==V,"known cover")
    U=sum((v-1)*(v-2) for v in hits.values())
    need(U>=(a-3*N)*555+2*V+Fraction(c*555**2,V),"control moment")
    return dict(spectrum=spectrum,kernel=kernel,fan=max(counts),pairs=sum(counts.values()),slack=slack,
                floor=bound.numerator//bound.denominator,margin_scaled=int((bound-slack)*V),
                control_moment=U,control_volume=len(hits),control_peak=max(hits.values())-1)


def validate(words):
    coeff=[21,3,40320,16,36]
    data=check(coeff,words)
    failures=[]
    for idx,delta in [(0,1),(1,-1),(2,1),(3,-1),(4,1),(2,-1000)]:
        v=coeff.copy()
        v[idx]+=delta
        try:
            check(v,words)
        except ValueError as reason:
            failures.append(str(reason))
        else:
            raise ValueError("bad perturbation accepted")
    need(failures==["negative spectral pivot"]*3+["outgoing capacity","sphere incidence","no strict gap"],"controls")
    data["rejected"]=failures
    print("REFERENCE",json.dumps(data),flush=True)
    return data
