"""Kaggle CPU, no network. Search movable length-seven supports, not a fixed-panel trim."""
from collections import Counter
from itertools import permutations, product, combinations
import json
import time
import warnings
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csc_matrix

Q = np.arange(2187,dtype=np.int32)
place = 3**np.arange(6,-1,-1,dtype=np.int32)
D = (Q[:,None]//place)%3
step = np.where(D==2,-2,1)*place
step2 = np.where(D==0,2,-1)*place
B = np.column_stack((Q,Q[:,None]+step,Q[:,None]+step2))
base = INPUT["old3"].decode("ascii").splitlines()
prefixes = Counter(int(w[:7],3) for w in base)
known = np.array(sorted(w for w,k in prefixes.items() if k==3))
R = np.array([w for w in known if len(set(D[w,:5]))>1])
Pmask,Rmask = [np.isin(Q,S) for S in [known,R]]
B2 = [np.unique(B[v]) for v in B]
rng = np.random.default_rng(530311)
S3 = list(permutations(range(3)))


def word(x):
    return "".join(map(str,D[x].tolist()))


def lines(A,holes,cols):
    code = {word(int(p))+"".join(str((k+c*j)%3) for j in range(3))
            for p,c in zip(A,cols,strict=True) for k in range(3)}
    code.update(word(h)+s for h in holes for s in ("000","111"))
    return sorted(code)


def miss(a):
    return Q[~np.isin(B,a).any(axis=1)]


def check_direct(code):
    d=np.array([[int(z) for z in w] for w in code],dtype=np.int32)
    pw=3**np.arange(9,-1,-1,dtype=np.int32)
    loc=d@pw
    occ=np.zeros(59049,dtype=bool)
    occ[loc]=True
    changes=[]
    for i in range(10):
        m=((d[:,i]+1)%3-d[:,i])*pw[i]
        n=((d[:,i]+2)%3-d[:,i])*pw[i]
        for v in (m,n):
            occ[loc+v]=True
            for u in changes:
                occ[loc+v+u]=True
        changes.extend((m,n))
    return int((~occ).sum())


def baseline():
    h=miss(known)
    classes={int(w[:7],3):int(w[8]) for w in base if w[7]=="0" and int(w[:7],3) in known}
    got=lines(known,h,[classes[p] for p in known])
    if got!=sorted(base) or check_direct(got) or not check_direct(got[1:]):
        raise ValueError("positive lift")
    if (len(known),len(h),len(R),len(miss(R)))!=(183,3,180,9):
        raise ValueError("prefix controls")
    print("POSITIVE 183+3 = 555; deletion rejected; R misses 9",flush=True)


def automorphisms():
    # Search a small subgroup of Hamming isometries using the public 180-word support.
    # Only permutations preserving R are used. No assumption that this is Aut(R).
    group=[]
    for middle in permutations(range(1,5)):
        for last in [(5,6),(6,5)]:
            perm=[0,*middle,*last]
            for s,t in product(S3,repeat=2):
                sub=np.array([s]*5+[t]*2)
                def action(Y):
                    return sub[np.arange(7),Y[:,perm]]@place
                if Rmask[action(D[R])].all():
                    p=action(D)
                    if not np.array_equal(np.sort(p),Q):
                        raise ValueError("bad permutation")
                    group.append(p)
    return np.array(group,dtype=np.int32)


def orbit_test(G):
    if len(G)==0 or not np.array_equal(G[0],Q):
        raise ValueError("identity")
    lookup={x.tobytes():i for i,x in enumerate(G)}
    table=np.array([[lookup[g[h].tobytes()] for h in G] for g in G])
    def closure(gens):
        seen={0}
        queue=[0]
        while queue:
            for g in table[queue.pop(),gens]:
                if g not in seen:
                    seen.add(g)
                    queue.append(g)
        return tuple(sorted(seen))
    groups={tuple(range(len(G)))}
    for i in range(1,len(G)):
        groups.add(closure([i]))
    for count in (2,3):
        for _ in range(550):
            groups.add(closure(rng.choice(len(G),count,replace=False)))
    # Do not count conjugate subgroups as distinct search families.
    inv=np.argmax(table==0,axis=1)
    known_equiv=set()
    for H in sorted(groups,key=lambda h:(-len(h),h)):
        if len(H)<4 or H in known_equiv:
            continue
        orbit=table[table[:,list(H)],inv[:,None]]
        if not np.array_equal(orbit[0],H):
            raise ValueError("conjugacy")
        known_equiv.update(tuple(row) for row in np.sort(orbit,axis=1))
        yield H


def quotient(G,H):
    reps,ids,weights=np.unique(G[list(H)].min(axis=0),return_inverse=True,return_counts=True)
    ids=ids.ravel()
    # Recheck the quotient on all 2187 original vertices, not just representatives.
    if not (np.array_equal(Rmask[reps][ids],Rmask) and int(weights.sum())==2187):
        raise ValueError("R not recovered")
    M=np.zeros((len(reps),len(reps)),dtype=np.int8)
    M[np.arange(len(reps))[:,None],ids[B[reps]]]=1
    uncovered=~(M[:,Rmask[reps]]>0).any(axis=1)
    if sorted(Q[uncovered[ids]].tolist())!=miss(R).tolist() or weights@uncovered!=9:
        raise ValueError("quotient preflight")
    return reps,ids,weights,M


def solve(c,mat,low,high,limit):
    # HiGHS is a construction oracle only. Its negative responses are NOT proofs.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore",message="Unrecognized options")
        return milp(c.astype(float),integrality=np.ones(len(c),dtype=np.uint8),
                    bounds=Bounds(0,1),constraints=LinearConstraint(csc_matrix(mat),low,high),
                    options={"threads":1,"time_limit":limit,"mip_rel_gap":0.0})


def lift(a,holes):
    # One color per prefix; A covers every nonzero-sum suffix through its radius-1 shell.
    # Other prefixes need all three Z lines at distance <=2, except a doublet needs only line 0.
    m=len(a)
    palette=np.array([np.isin(a,s) for s in B2],dtype=np.int8)
    demand=(~np.isin(Q,a))
    rows=[]
    for j in range(3):
        need=demand if not j else demand&(~np.isin(Q,holes))
        z=np.zeros((int(need.sum()),3*m),dtype=np.int8)
        z[:,j*m:(j+1)*m]=palette[need]
        rows.append(z)
    eq=np.tile(np.eye(m,dtype=np.int8),(1,3))
    mat=np.vstack([eq,*rows])
    high=np.r_[np.ones(m),np.full(len(mat)-m,np.inf)]
    res=solve(np.zeros(3*m),mat,1,high,12)
    if res.x is not None:
        cols=np.argmax(res.x.reshape(3,m),axis=0)
        w=lines(a,holes,cols.tolist())
        if len(w)>554 or check_direct(w):
            raise ValueError("candidate failed lift")
        return w
    return None


def main():
    baseline()
    start=time.monotonic()
    G=automorphisms()
    families=list(orbit_test(G))
    print("GROUP",len(G),len(families),flush=True)
    done=limits=hits=noncert=0
    best=558
    for H in families:
        if time.monotonic()-start>250:
            break
        reps,ids,weights,M=quotient(G,H)
        n=len(reps)
        # The active variables are prefixes, not fixed choices of ten-letter words.
        # Each missed prefix costs two actual words. Holes cannot coincide with A.
        I=np.eye(n,dtype=np.int16)
        price=np.r_[3*weights,2*weights]
        def external(mask):
            u=np.bincount(ids[~mask],minlength=n)
            return np.r_[3*u,2*u]
        left=np.block([[M,I],[I,I]])
        mat=np.vstack([left,price,external(Pmask),external(Rmask)])
        low=np.r_[np.ones(n),np.zeros(n),0,10,17]
        high=np.r_[np.full(n,np.inf),np.ones(n),554,np.inf,np.inf]
        # Every layer has the old R+9 candidate when only the improvement bound is lifted.
        prior=np.r_[Rmask[reps],np.isin(reps,miss(R))].astype(np.int32)
        val=mat@prior
        if np.any(val<low) or np.any(val>np.r_[high[:-3],558,np.inf,np.inf]) or val[-3]!=558:
            raise ValueError("old feasible rejected")
        ans=solve(price,mat,low,high,1.5 if n<400 else 2.0)
        done+=1
        status="NO_MODEL_UNCERTIFIED"
        if ans.x is not None:
            take=ans.x[:n]>.5
            a=Q[take[ids]]
            holes=miss(a)
            cost=3*len(a)+2*len(holes)
            if cost>554:
                raise ValueError("budget")
            best=min(cost,best)
            hits+=1
            print("SUPPORT",json.dumps(dict(order=len(H),a=a.tolist(),h=holes.tolist(),cost=cost)),flush=True)
            code=lift(a,holes)
            if code is not None:
                print("CODE3",json.dumps(code,separators=(",",":")),flush=True)
                print("ORBIT3",json.dumps(dict(outcome="CANDIDATE",group=len(G),families=len(families),
                   done=done,limits=limits,uncertified=noncert,hits=hits,size=len(code))),flush=True)
                return
            status="NO_LIFT_YET"
        elif ans.status==1:
            limits+=1
            status="LIMIT"
        else:
            noncert+=1
        if done<=8 or not done%10:
            print("FAMILY",done,len(H),n,status,round(time.monotonic()-start,1),flush=True)
    if not done:
        raise ValueError("no quotient")
    print("ORBIT3",json.dumps(dict(outcome="NO_HIT_BOUNDED",group=len(G),families=len(families),
             done=done,limits=limits,uncertified=noncert,hits=hits)),flush=True)


main()
