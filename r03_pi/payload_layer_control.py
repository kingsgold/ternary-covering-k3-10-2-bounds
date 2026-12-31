"""F5 affine residual and center profiles, seed 0 only. No external data."""
from itertools import combinations, product
import numpy as np


def vectors(k):
    return np.array(list(product(range(5), repeat=k)), dtype=np.int16)


def digits(*rows):
    return np.array([[int(d) for d in w] for w in rows], dtype=np.int16)


def setup():
    origin = digits("01442020000")[0]
    gen = digits("14222420000", "01233121000", "33044440100", "10421420010", "13433240001")
    errs = np.zeros((95965, 11), dtype=np.int16)
    start = 1
    for w in range(1, 5):
        changes = np.array(list(product(range(1, 5), repeat=w)))
        for where in combinations(range(11), w):
            errs[start:start+4**w, where] = changes
            start += 4**w
    if start != len(errs):
        raise ValueError("ball size")
    # Remove the last four pivots, then the first. Store error = rep + tG.
    t = errs[:, [0,7,8,9,10]].copy()
    t[:, 0] = (t[:, 0] - t[:, 1:] @ gen[1:, 0]) % 5
    reps = (errs - t @ gen) % 5
    keys = reps[:, 1:7] @ (5**np.arange(5,-1,-1))
    ix = np.argsort(keys, kind="stable")
    freq = np.bincount(keys, minlength=15625)
    offsets = freq.cumsum()-freq
    order = np.argsort(-freq, kind="stable")
    centers = (origin-reps[ix[offsets[order[freq[order]>0]]]]) % 5
    shapes = [t[ix[offsets[i]:offsets[i]+freq[i]]] for i in order if freq[i]]
    if len(shapes[0]) != 19 or sum(len(s)>=12 for s in shapes) != 485:
        raise ValueError("profile regression")
    return origin, gen, centers, shapes


def projections(r):
    # Unique reduced row echelon representatives for rank r, ordered by pivot set.
    for piv in combinations(range(5), r):
        free = [(i,j) for i,c in enumerate(piv) for j in range(c+1,5) if j not in piv]
        a = np.zeros((5**len(free), r, 5), dtype=np.int16)
        a[:,range(r),piv] = 1
        if free:
            ii,jj = zip(*free)
            a[:,ii,jj] = vectors(len(free))
        yield a



CPP = '// Colab kernel. A fixed high-yield 3-flat; four independent 2-flats;\n// the final 2-flat is optional and may be thinned. No UNSAT verdict.\n#include <algorithm>\n#include <array>\n#include <cstdint>\n#include <chrono>\n#include <vector>\n#include <unordered_map>\n#include <iostream>\nusing namespace std;\nusing mask = uint64_t;\ninline int pc(mask m) {return __builtin_popcountll(m);}\nstruct Col {\n    mask m;\n    int id, cnt;\n};\nusing Clock = chrono::steady_clock;\nextern "C" int findpatch(int n, const int* starts, const int* where, const int* val,\n                         int m, int limit, int* out, long long* report) {\n    const auto begin = Clock::now();\n    const mask all = (1ULL << (5*m))-1;\n    vector<Col> full;\n    unordered_map<mask,int> partial;\n    int best2=0, control=0;\n    for (int i=0;i<n;i++) {\n        int start=starts[i],end=starts[i+1];\n        if (end-start<2) continue;\n        mask ctrl=0;\n        for (int j=start;j<end;++j) ctrl|=1ULL<<where[j];\n        if(pc(ctrl)==m) ++control;\n        for(int z=0;z<5;++z){\n            mask hit=0, dbl=0;\n            for(int j=start;j<end;++j) {\n                mask bit=1ULL<<(5*where[j]+(val[j]+z)%5);\n                dbl|=hit&bit;\n                hit|=bit;\n            }\n            for(mask s=dbl;s;s=(s-1)&dbl) partial.emplace(s,5*i+z);\n            best2=max(best2,pc(dbl));\n            int count=pc(hit);\n            if(count>=6) full.push_back({hit,5*i+z,count});\n        }\n    }\n    sort(full.begin(),full.end(),[](Col a,Col b){\n        if(a.cnt!=b.cnt)return a.cnt>b.cnt;\n        if(a.m!=b.m)return a.m<b.m;\n        return a.id<b.id;\n    });\n    // Keep one copy per mask but preserve a zero-layer translate for each orbit.\n    full.erase(unique(full.begin(),full.end(), [](Col a,Col b){return a.m==b.m;}),full.end());\n    int nc=int(full.size());\n    report[0]=nc;report[1]=best2;report[2]=control;report[3]=0;\n    long long visits=0;\n    if (!nc || full.front().cnt*4+best2 < 5*m) return 0;\n    int low=5*m-best2;\n    auto save=[&](int a,int b,int c,int d,int p) {\n        out[0]=full[a].id;out[1]=full[b].id;out[2]=full[c].id;out[3]=full[d].id;out[4]=p;\n        report[4]=visits;\n    };\n    // Restrict the first z to 0 and order the four columns by yield.\n    // Ties may be chosen in any order at the first level.\n    for(int goal=5*m;goal>=low;--goal) {\n        for(int a=0; a<nc && 4*full[a].cnt>=goal;++a){\n            if(full[a].id%5)continue;\n            const auto A=full[a];\n            for(int b=0; b<nc && A.cnt+3*full[b].cnt>=goal;++b){\n                if(full[b].cnt>A.cnt)continue;\n                mask ab=A.m|full[b].m;\n                int c2=pc(ab);\n                if(c2+2*full[b].cnt<goal)continue;\n                for(int c=b+1; c<nc && c2+2*full[c].cnt>=goal;++c){\n                    mask abc=ab|full[c].m;\n                    int c3=pc(abc);\n                    if(c3+full[c].cnt<goal)continue;\n                    if(((++visits)&16383)==0 &&\n                        chrono::duration_cast<chrono::milliseconds>(Clock::now()-begin).count()>limit){\n                        report[4]=visits;\n                        return -1;\n                    }\n                    for(int d=c+1; d<nc && c3+full[d].cnt>=goal;++d) {\n                        mask remain=all & ~(abc|full[d].m);\n                        int hits=5*m-pc(remain);\n                        if(hits<goal) continue;\n                        report[3]=max(report[3],(long long)hits);\n                        if(!remain) {save(a,b,c,d,-1); return 1;}\n                        auto last=partial.find(remain);\n                        if(last!=partial.end()) {save(a,b,c,d,last->second);return 1;}\n                    }\n                }\n            }\n        }\n    }\n    report[4]=visits;\n    return 0;\n}\n'
# Remote driver. The packer supplies the public geometry and the in-memory C++ source.
import ctypes as ct
import json
from pathlib import Path
import subprocess
import time


def meet_inputs(P, X, idx):
    ids = ((X @ P.T)%5) @ np.array([5,1], dtype=np.int16)
    missing = sorted(set(range(25)) - set(ids[:19]))
    rows = np.full(25,-1,dtype=np.int32)
    rows[missing] = np.arange(len(missing))
    u = vectors(2)
    trans = rows[((u[:,None]+u[None,:])%5) @ [5,1]]
    shift, pos = np.nonzero(trans[:,ids]>=0)
    col = shift*15625+idx[pos]
    loc = trans[shift,ids[pos]]
    starts = np.r_[0,np.bincount(col,minlength=390625).cumsum()].astype(np.int32)
    return starts, loc, pos, missing


def extensions(P):
    piv = [int(np.flatnonzero(row)[0]) for row in P]
    rest = [i for i in range(5) if i not in piv]
    for proj in vectors(3)[1:]:
        if proj[np.flatnonzero(proj)[0]]!=1:
            continue
        row = np.zeros(5,dtype=np.int16)
        row[rest] = proj
        yield row


def emit(P, row, out, centers, gen, holes):
    # Expand back to raw 11-digit words and thin only the final 25-flat.
    V = vectors(5)
    p = V @ P.T % 5 @ [5,1]
    t = V @ row % 5
    def block(c, params):
        return (c+params@gen)%5
    blocks = [block(centers[0],V[p==0])]
    spec = []
    for code in out:
        if code<0:
            continue
        key,z = divmod(int(code),5)
        shift,i = divmod(key,15625)
        spec.append([i,shift,z])
        blocks.append(block(centers[i],V[(p==shift)&(t==z)]))
    full = 5 if out[-1] != -1 else len(blocks)
    mat = np.vstack(blocks[:full])
    live = np.ones(len(holes),dtype=bool)
    for c in mat:
        live &= (holes!=c).sum(axis=1)>4
    before = int(live.sum())
    chosen = []
    if before:
        if len(blocks)==full:
            raise ValueError("false full")
        left = holes[live]
        hits = ((left[:,None,:]!=blocks[-1]).sum(axis=2)<=4)
        if hits.sum(axis=1).min()<2:
            raise ValueError("false double")
        rng = np.random.default_rng(903)
        chosen = list(range(25))
        for _ in range(144):
            keep = set(range(25))
            for i in rng.permutation(25).tolist():
                if np.all(hits[:,list(keep-{i})].any(axis=1)):
                    keep.remove(i)
            if len(keep)<len(chosen):
                chosen = sorted(keep)
        mat = np.vstack([mat,blocks[-1][chosen]])
    if len(mat)>=250 or len(np.unique(mat,axis=0))!=len(mat):
        raise ValueError("patch size")
    if not (((holes[:,None,:]!=mat).sum(axis=2)<=4).any(axis=1)).all():
        raise ValueError("lift")
    result = dict(P=P.tolist(),t=row.tolist(),blocks=spec,keep=chosen,
                  before=before,size=len(mat),words=sorted("".join(map(str,r)) for r in mat.tolist()))
    print("RESULT",json.dumps(result,separators=(",",":")),flush=True)


def search():
    begin = time.monotonic()
    Path("s05.cc").write_text(CPP)
    subprocess.run(["g++","-std=c++17","-O3","-march=native","-shared","-fPIC","s05.cc","-o","s05.so"],check=True,timeout=60)
    lib = ct.CDLL("./s05.so")
    ip = np.ctypeslib.ndpointer(dtype=np.int32,ndim=1,flags="C")
    lp = np.ctypeslib.ndpointer(dtype=np.int64,ndim=1,flags="C")
    lib.findpatch.argtypes=[ct.c_int, ip, ip, ip, ct.c_int, ct.c_int, ip, lp]
    lib.findpatch.restype=ct.c_int
    orig,gen,centers,shapes = setup()
    V = vectors(5)
    holes = (orig + V@gen)%5
    def covered(mat):
        return int((((holes[:,None,:]!=mat).sum(axis=2)<=4).any(axis=1)).sum())
    oldA = (4*V[:,1]+3*V[:,3])%5
    old = (centers[0]+V[(V[:,0]==0)&(oldA<=1)]@gen)%5
    if len(old)!=250 or covered(old)!=3125 or covered(old[1:])==3125:
        raise ValueError("old regression")
    print("CONTROL 250 valid; delete one rejected",flush=True)
    if sorted((shapes[0]*2%5).tolist()) != sorted(shapes[1].tolist()):
        raise ValueError("scalar orbit")
    X=np.vstack(shapes)
    idx = np.repeat(np.arange(len(shapes)),list(map(len,shapes)))
    planes = np.vstack(list(projections(2)))
    pts = shapes[0]@planes.transpose(0,2,1)%5@[5,1]
    weights = (np.diff(np.sort(pts,axis=1),axis=1)!=0).sum(axis=1)+1
    todo=[]
    for i in np.nonzero(weights==19)[0]:
        P = planes[i]
        data=meet_inputs(P,X,idx)
        counts=np.diff(data[0])
        todo.append((int(np.sum(counts>=8)),int(i),data))
    if len(todo)!=16:
        raise ValueError("canonical plane count")
    trials = cuts = positive = 0
    for count,i,(starts,loc,pos,missing) in sorted(todo,reverse=True):
        P=planes[i]
        ext=list(extensions(P))
        for j,row in enumerate(ext):
            if time.monotonic()-begin>205:
                print("LIMIT wall",trials,cuts,positive,flush=True)
                return
            out=np.full(5,-1,dtype=np.int32)
            report=np.zeros(5,dtype=np.int64)
            val=np.asarray((X@row%5)[pos],dtype=np.int32)
            rc=lib.findpatch(len(starts)-1,starts,loc,val,len(missing),300,out,report)
            trials+=1
            cuts+=int(rc<0)
            positive+=int(report[2]>0)
            if j==0 or j==30 or rc==1:
                print("WINDOW",i,j,count,rc,report.tolist(),round(time.monotonic()-begin,2),flush=True)
            if rc==1:
                emit(P,row,out,centers,gen,holes)
                print("SUCCESS",trials,cuts,positive,flush=True)
                return
    print("NO_HIT_BOUNDED",trials,cuts,positive,flush=True)

"""Test the z gauge on the known pair. KEEP the fifth block full in this control."""
# Uses the same loaded Colab helpers as the search. The weaker predicate is
# only appropriate for this control; no thinning or exclusion is inferred.
def recover_known(lib, X, idx):
    P=np.array([[1,0,0,0,0],[0,4,0,3,0]],dtype=np.int16)
    starts,loc,pos,miss=meet_inputs(P,X,idx)
    lo,hi=starts[15625:15627]
    if len(miss)!=9:
        raise ValueError("old projection")
    classes=loc[lo:hi]
    w=np.array([0,0,1,0,0],dtype=np.int16)
    labels=(X[pos[lo:hi]]@w%5).astype(np.int32)
    # One coset for each of the five layers: test the exact full last mask
    # by repeating the incidences of the reference column.
    def run(a,b):
        ends=np.array([0,len(a)],dtype=np.int32)
        out=np.full(5,-1,dtype=np.int32)
        stats=np.zeros(5,dtype=np.int64)
        rc=lib.findpatch(1,ends,a,b,9,300,out,stats)
        if rc!=1 or sorted(out.tolist())!=[0,1,2,3,4]:
            raise ValueError("positive reference layers")
    run(np.tile(classes,2),np.tile(labels,2))
    print("Recovered all five full layers of the old second block",flush=True)

def test_layers():
    begin = time.monotonic()
    Path("s05.cc").write_text(CPP)
    subprocess.run(["g++","-std=c++17","-O3","-march=native","-shared","-fPIC","s05.cc","-o","s05.so"],check=True,timeout=60)
    lib = ct.CDLL("./s05.so")
    ip = np.ctypeslib.ndpointer(dtype=np.int32,ndim=1,flags="C")
    lp = np.ctypeslib.ndpointer(dtype=np.int64,ndim=1,flags="C")
    lib.findpatch.argtypes=[ct.c_int, ip, ip, ip, ct.c_int, ct.c_int, ip, lp]
    lib.findpatch.restype=ct.c_int
    orig,gen,centers,shapes = setup()
    V = vectors(5)
    holes = (orig + V@gen)%5
    def covered(mat):
        return int((((holes[:,None,:]!=mat).sum(axis=2)<=4).any(axis=1)).sum())
    oldA = (4*V[:,1]+3*V[:,3])%5
    old = (centers[0]+V[(V[:,0]==0)&(oldA<=1)]@gen)%5
    if len(old)!=250 or covered(old)!=3125 or covered(old[1:])==3125:
        raise ValueError("old regression")
    print("CONTROL 250 valid; delete one rejected",flush=True)
    if sorted((shapes[0]*2%5).tolist()) != sorted(shapes[1].tolist()):
        raise ValueError("scalar orbit")
    X=np.vstack(shapes)
    idx = np.repeat(np.arange(len(shapes)),list(map(len,shapes)))
    recover_known(lib,X,idx)

test_layers()
