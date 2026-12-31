"""Find nonnegative integer weights on the missed orbits. Floats have no proof role."""
import json
import warnings
import numpy as np
from scipy.optimize import linprog


def find_prices(data):
    groups=data["groups"]
    n=len(groups)
    universe=np.arange(2187)
    basis=3**np.arange(6,-1,-1)
    W=universe[:,None]//basis%3
    maps=[]
    for i,b in [(1,1),(2,2),(3,1)]:
        v=W.copy()
        v[:,[i,i+1]]=v[:,[i+1,i]]
        v[:,5:]=np.where(v[:,5:]==0,b,np.where(v[:,5:]==b,0,v[:,5:]))
        maps.append(v@basis)
    maps.append(W[:,[0,1,2,3,4,6,5]]@basis)
    for f in ([1,2,0],[0,2,1]):
        v=W.copy()
        v[:,:5]=np.array(f)[v[:,:5]]
        maps.append(v@basis)
    t=universe
    while True:
        u=np.minimum(t,t[maps].min(axis=0))
        if np.array_equal(t,u):
            break
        t=u
    reps,ids,w=np.unique(t,return_inverse=True,return_counts=True)
    ids=ids.ravel()
    if list(zip(reps,w))!=[tuple(row[:2]) for row in groups]:
        raise ValueError("price quotient")
    d=(W[reps,None,:]!=W).sum(axis=2)
    hist=[np.stack([np.bincount(ids[row==r],minlength=n) for row in d]) for r in range(3)]
    cost=np.vstack([12*hist[0]+6*hist[1],13*hist[0]+4*hist[1]+hist[2]])
    border=[sum(1<<int(j) for j in np.flatnonzero(row)) for row in hist[0]+hist[1]]
    if border!=[row[2] for row in groups]:
        raise ValueError("price neighbors")
    todo={(0,0,0)}
    for j,(_,size,hit) in enumerate(groups):
        todo |= {(m+size,mask|(1<<j),cov|hit) for m,mask,cov in todo if m+size<=184}
    if len(todo)!=data["leaves"]:
        raise ValueError("price subsets")
    found=[]
    cache={}
    for m,mask,cov in sorted(todo):
        if m==180:  # already settled by the baseline counting proof
            continue
        y=np.array([j for j in range(n) if not cov>>j&1],dtype=int)
        if not len(y):
            continue
        rem=554-3*m
        block=cost[:,y]
        if 18*w[y].sum()>rem*block.sum(axis=1).max():
            continue
        if cov not in cache:
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore",message="Unrecognized options")
                sol=linprog(-18*w[y],A_ub=block,b_ub=np.ones(2*n),bounds=(0,None),
                            method="highs",options={"threads":1,"time_limit":1.0})
            cache[cov]=sol.x if sol.success else None
        price=cache[cov]
        if price is None:
            continue
        for scale in (100,10000,1000000,100000000):
            p=np.rint(scale*price).astype(np.int64)
            if min(p)>=0 and 18*int(w[y]@p)>rem*int((block@p).max()):
                vec=np.zeros(n,dtype=np.int64)
                vec[y]=p
                found.append([mask,vec.tolist()])
                break
    return found


CERTIFICATES=find_prices(ORBIT_DATA)
print("PRICES",json.dumps(CERTIFICATES,separators=(",",":")),flush=True)
