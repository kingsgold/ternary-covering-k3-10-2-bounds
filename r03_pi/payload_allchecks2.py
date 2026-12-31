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



CPP = '// Colab kernel. A fixed high-yield 3-flat; four independent 2-flats;\n// the final 2-flat is optional and may be thinned. No UNSAT verdict.\n#include <algorithm>\n#include <array>\n#include <cstdint>\n#include <chrono>\n#include <vector>\n#include <unordered_map>\n#include <iostream>\nusing namespace std;\nusing mask = uint64_t;\ninline int pc(mask m) {return __builtin_popcountll(m);}\nstruct Col {\n    mask m;\n    int id, cnt;\n};\nusing Clock = chrono::steady_clock;\nextern "C" int findpatch(int n, const int* starts, const int* where, const int* val,\n                         int m, int limit, int* out, long long* report) {\n    const auto begin = Clock::now();\n    const mask all = (1ULL << (5*m))-1;\n    vector<Col> full;\n    unordered_map<mask,int> partial;\n    int best2=0, control=0;\n    for (int i=0;i<n;i++) {\n        int start=starts[i],end=starts[i+1];\n        if (end-start<2) continue;\n        mask ctrl=0;\n        for (int j=start;j<end;++j) ctrl|=1ULL<<where[j];\n        if(pc(ctrl)==m) ++control;\n        for(int z=0;z<5;++z){\n            mask hit=0, dbl=0;\n            for(int j=start;j<end;++j) {\n                mask bit=1ULL<<(5*where[j]+(val[j]+z)%5);\n                dbl|=hit&bit;\n                hit|=bit;\n            }\n            dbl=hit; for(mask s=dbl;s;s=(s-1)&dbl) partial.emplace(s,5*i+z);\n            best2=max(best2,pc(dbl));\n            int count=pc(hit);\n            if(count>=6) full.push_back({hit,5*i+z,count});\n        }\n    }\n    sort(full.begin(),full.end(),[](Col a,Col b){\n        if(a.cnt!=b.cnt)return a.cnt>b.cnt;\n        if(a.m!=b.m)return a.m<b.m;\n        return a.id<b.id;\n    });\n    // Keep one copy per mask but preserve a zero-layer translate for each orbit.\n    full.erase(unique(full.begin(),full.end(), [](Col a,Col b){return a.m==b.m;}),full.end());\n    int nc=int(full.size());\n    report[0]=nc;report[1]=best2;report[2]=control;report[3]=0;\n    long long visits=0;\n    if (!nc || full.front().cnt*4+best2 < 5*m) return 0;\n    int low=5*m-best2;\n    auto save=[&](int a,int b,int c,int d,int p) {\n        out[0]=full[a].id;out[1]=full[b].id;out[2]=full[c].id;out[3]=full[d].id;out[4]=p;\n        report[4]=visits;\n    };\n    // Restrict the first z to 0 and order the four columns by yield.\n    // Ties may be chosen in any order at the first level.\n    for(int goal=5*m;goal>=low;--goal) {\n        for(int a=0; a<nc && 4*full[a].cnt>=goal;++a){\n            if(full[a].id%5)continue;\n            const auto A=full[a];\n            for(int b=0; b<nc && A.cnt+3*full[b].cnt>=goal;++b){\n                if(full[b].cnt>A.cnt)continue;\n                mask ab=A.m|full[b].m;\n                int c2=pc(ab);\n                if(c2+2*full[b].cnt<goal)continue;\n                for(int c=b+1; c<nc && c2+2*full[c].cnt>=goal;++c){\n                    mask abc=ab|full[c].m;\n                    int c3=pc(abc);\n                    if(c3+full[c].cnt<goal)continue;\n                    if(((++visits)&16383)==0 &&\n                        chrono::duration_cast<chrono::milliseconds>(Clock::now()-begin).count()>limit){\n                        report[4]=visits;\n                        return -1;\n                    }\n                    for(int d=c+1; d<nc && c3+full[d].cnt>=goal;++d) {\n                        mask remain=all & ~(abc|full[d].m);\n                        int hits=5*m-pc(remain);\n                        if(hits<goal) continue;\n                        report[3]=max(report[3],(long long)hits);\n                        if(!remain) {save(a,b,c,d,-1); return 1;}\n                        auto last=partial.find(remain);\n                        if(last!=partial.end()) {save(a,b,c,d,last->second);return 1;}\n                    }\n                }\n            }\n        }\n    }\n    report[4]=visits;\n    return 0;\n}\n'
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
    Path("recovery.cc").write_text(CPP)
    subprocess.run(["g++","-std=c++17","-O3","-march=native","-shared","-fPIC","recovery.cc","-o","recovery.so"],check=True,timeout=60)
    lib = ct.CDLL("./recovery.so")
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
    # The control kernel keeps the last block full and uses its single-hit mask.
    def run(a,b):
        ends=np.array([0,len(a)],dtype=np.int32)
        out=np.full(5,-1,dtype=np.int32)
        stats=np.zeros(5,dtype=np.int64)
        rc=lib.findpatch(1,ends,a,b,9,300,out,stats)
        if rc!=1 or sorted(out.tolist())!=[0,1,2,3,4]:
            raise ValueError("positive reference layers")
    run(classes,labels)
    print("Recovered all five full layers of the old second block",flush=True)

def test_layers():
    begin = time.monotonic()
    Path("recovery.cc").write_text(CPP)
    subprocess.run(["g++","-std=c++17","-O3","-march=native","-shared","-fPIC","recovery.cc","-o","recovery.so"],check=True,timeout=60)
    lib = ct.CDLL("./recovery.so")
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


import ast,base64,zlib
INPUT,SOURCE=ast.literal_eval(zlib.decompress(base64.b64decode('eNpMvcGy9TqPXPkq/+x6UAMSgCf1LJ64wh0djuiuHtSwX95HuRakfctVJj/pUNokRTKBTOC//f///H//z//qf/79X//xz8l/9+9//8d/Wv777y1XleWq756qvefe79+f8u+/79/e+mv/fuW//33Lf//P8j3fPc/t5y3vPc8/77Oe8j4rt/usvxd4/s9b/vvrt/x3H+W//957/v5776HylHkS75Oy75Oy7/M0WO89f+X3nno6Ze+pfedLt33/7js/b3l9n5R9n5T3fSqPrbe8z6oMzLVc57unzndP7TvT+7xPyr5POWCWa8crZdtJ+W2nzvYzjz31ln3nSledr7zPunS15eeW85a/e+rsPZWu+Mr7PvyY5/6bWcs9lLmH8ntPbR9Sfu+p7cPLNH/v2T6kvPdcvo23zDtT5p0vve89dOJ9y9895bhTpg8p04fXB9+37D10ofcwze9b3nvSI989+9tT9nel7O9K5btnv8G7f7zl+p5163vW/XmfOt89db576vzc43dB2f5J2f5hZfGeDIv3VL39nBVnn5XP63z/7rPqW98o205969vNDLad4jP//n3buVlcvvK2k0/Edp7Cd8+uh5T3nrrv70p57/HDsPyOe8r7PjT6/C2vxj37mvWWv3v2+yoX3/uWeVbt4viW33bePmQB33buO58pbzv37LpBmflTu1CmnLepr7zPYjnJ/Zd/vm/Ze67bgeWdq5R91qVT+Nv7zh/KvjPTk3fOwO2z7rsXUN5npUvOV9526u64Z/F/2/nGq+7PeLlU11v2nXkb3pkZxrNS9ll137nBJvLd875P3e990uA+q949l/I+q2rXZ3fE+/37187bzyl/7bz9XPkl9ZX97eXEtbxrQvly9ZZ/7rk/99yfexj3+3NWuT9nlftzVqFcP/fUzz313XPPd8893z33/NzDeFnOb7ec3359VH3lvLPl7539XZZ/7nl/V1Y1n5XVq75/32e96+FuU/f7933ndNv9yttO1kPa+c429+dsc3/ONvfnTHJ/ziT350ySwtvPLO33vmXfx4X7K++z7u6n1xOG7dSeSSxvO7X7xX0X37fsPfWuY5Z953rXMQ8Vvk/Kvk/5aaT87qeWt513P720vu28e6Xlbedd6yxvO+9al3Ltb0/Z3+Un+Nzv2Sb3eLbJPZ5tvMdp+ZZ5H88kh/vvfqd3O7TeMu9zd3d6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')).decode())
"""Independent fresh-VM replay. Sources and non-confidential witnesses supplied by packer."""
from pathlib import Path
from itertools import combinations,product
import subprocess
import json
import os
import sys


def need(value, msg):
    if not value:
        raise ValueError(msg)


def module(filename):
    ctx = {"__name__":"independent"}
    exec(compile(SOURCE[filename],filename,"exec"),ctx)
    return ctx


def audit():
    public = INPUT["old3"].decode("ascii").splitlines()
    family = module("family.py")["check"](public)
    panel = module("panel.py")
    profiles = panel["panel_geometry"](public)
    detail = panel["four_slices"]()
    tails = module("lead_audit/suffix.py")["tables"]()
    print("BRIDGE",json.dumps([family,profiles,detail,tails]),flush=True)
    checker = module("lead_audit/family_check.py")
    geom = checker["bridge"]
    need(checker["slices"]()==detail,"column cross-check")
    second = geom(public)
    print("MATRIX",json.dumps(second),flush=True)
    need(family["counts"]==second["counts"] and family["regular"]==180,"private counts")
    need(family["pair_conflicts"]==second["double_compatible"]==[],"pairs")
    need(family["single_conflicts"]==second["single_compatible"]==[],"singles")
    for key in ["types","free_min","max_shared","alternatives"]:
        need(second[key]==profiles[key],key)
    need(second["free_min"]>=3 and detail[0]>0 and detail[1]<36,"panel margin")
    need(tails["radii"]==[[0,6,12],[1,4,13]] and tails["host"][1][:4]==[6,10,14,16]
         and tails["host"][2][:3]==[12,14,16],"tails")
    one = module("verify.py")["flood"]
    two = module("lead_audit/minimum.py")["minimum"]
    Path("balls.cpp").write_text(SOURCE["lead_audit/balls.cpp"])
    subprocess.run(["g++","-std=c++17","-O3","-Wall","-Wextra","-Werror","balls.cpp","-o","balls"],
                   check=True, timeout=60)
    def three(data,q,m):
        Path("words").write_bytes(data)
        proc = subprocess.run(["./balls",str(q),"words",str(m)],capture_output=True,timeout=90)
        if proc.returncode==2:
            raise ValueError("format rejected")
        hits = json.loads(proc.stdout)
        need(proc.returncode==int(hits[0]!=0),"bad direct verdict")
        need(sum(hits)==(59049 if q==3 else 48828125),"cube")
        need(sum(i*k for i,k in enumerate(hits))==m*(201 if q==3 else 95965),"ball volume")
        return hits
    controls = {}
    for name, bad in [
        ("drop_prefix",public[3:]),("foreign_prefix",[("9999999"+public[0][7:])]+public[1:])
    ]:
        try:
            geom(bad)
        except ValueError:
            controls[name]=True
        else:
            raise ValueError(name)
    data=INPUT["old3"]
    for name,bad in [("repeated",data[:11]+data[:11]+data[22:]),("alphabet",b"3"+data[1:]),
                     ("truncated",data[:-1]),("bad_separator",data[:10]+b" "+data[11:])]:
        errors=0
        for fn in (lambda:one(bad,3,10,2,555),lambda:two(bad,3,10,555),lambda:three(bad,3,555)):
            try:
                fn()
            except ValueError:
                errors+=1
        need(errors==3,name)
        controls[name]=errors
    cases=[("old3",3,555,0),("old5",5,2750,0),("base",5,2500,3125),
           ("missing3",3,554,None),("missing5",5,2749,None)]
    if "new5" in INPUT:
        m=len(INPUT["new5"])//12
        need(2500<m<2750,"not improved")
        cases.extend([("new5",5,m,0),("damaged5",5,2500,3125)])
    observations={}
    for key,q,m,expect in cases:
        n,r=(10,2) if q==3 else (11,4)
        data=INPUT[key]
        a=one(data,q,n,r,m)
        b=two(data,q,n,m)
        c=three(data,q,m)
        need(a["holes"]==sum(b[r+1:])==c[0],key+" disagreement")
        need(a["through_radius"]==[sum(b[:i+1]) for i in range(r+1)],"radii disagreement")
        need(c[0]>0 if expect is None else c[0]==expect,key+" verdict")
        if c[0]:
            controls[key]=c[0]
        observations[key]={"m":m,"holes":c[0],"min_distance_hist":b,"multiplicity":c}
        print("REPLAY",key,q,m,c[0],flush=True)
    print("COLD",json.dumps(dict(controls=controls,observations=observations,
          family=family,profiles=profiles,suffix=tails,four=detail,dual=second),separators=(",",":")),flush=True)


audit()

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


search()

try:
    exec(compile('LEAN = {\'lean-toolchain\': \'leanprover/lean4:v4.36.0\\n\', \'lakefile.toml\': \'name = "support"\\nversion = "0.1.0"\\ndefaultTargets = ["Defect", "Panel"]\\n\\n[[lean_lib]]\\nname = "Panel"\\n\\n[[lean_lib]]\\nname = "Defect"\\n\', \'Defect.lean\': "import Init\\n\\n/- Arithmetic cut for the exceptional columns. A \'shift\' counted here has\\n   nonzero-sum suffix and prefix distance one from a fixed exception. -/\\nnamespace Defect\\n\\nstructure Budget where\\n  a : Nat\\n  b : Nat\\n  c : Nat\\n  f : Nat\\n  sa : Nat\\n  sb : Nat\\n  sc : Nat\\n\\ndef Near (n s : Nat) : Prop := 2 ≤ n ∧ s ≤ n ∧ (n ≤ 4 → s < n)\\ndef Good (b : Budget) : Prop :=\\n  b.a + b.b + b.c + b.f ≤ 9 ∧ Near b.a b.sa ∧ Near b.b b.sb ∧ Near b.c b.sc\\n\\ntheorem atLeastTwo (n remote : Nat)\\n    (other : n + remote + 2*2 ≤ 9) (enough : 18 ≤ 13*n + remote) : 2 ≤ n := by\\n  omega\\n\\ntheorem shift (n s f : Nat) (n2 : 2 ≤ n) (hs : s ≤ n)\\n    (budget : n + f + 4 ≤ 9) (load : 18 ≤ 13*(n-s) + 4*s + f) :\\n    Near n s := by\\n  unfold Near\\n  omega\\n\\n-- The first two entries are any two groups at distance 3 from a chosen target.\\ntheorem narrow (b : Budget) (good : Good b) :\\n    b.f ≤ 3 ∧ (0 < b.f → b.f + b.sa + b.sb ≤ 5) ∧\\n    (b.f = 3 → b.sa ≤ 1) ∧ (b.f = 2 → b.sa ≤ 2) := by\\n  unfold Good Near at good\\n  omega\\n\\n-- A double defect leaves at most one internal suffix at the prefix.\\n-- All h hosts have nonzero-sum suffix. Remaining far words are weak at x.\\ndef host1 (h : Nat) := min (6 + 4*h) 16\\ndef host2 (h : Nat) := min (12 + 2*h) 18\\n\\ntheorem double_loss (b : Budget) (good : Good b) (h : Nat) (hh : h ≤ b.f)\\n    (tight : h = 3 → b.sb = 0) :\\n    host1 h + (b.f - h) + b.sa + b.sb < 18 := by\\n  have := narrow b good\\n  unfold Good Near at good\\n  unfold host1\\n  omega\\n\\ntheorem unhosted (b : Budget) (good : Good b) (single : b.f = 0 → b.sb = 0) :\\n    host2 0 + b.f + b.sa + b.sb < 18 := by\\n  have := narrow b good\\n  unfold Good Near at good\\n  unfold host2\\n  omega\\n\\ntheorem two_hosts (b : Budget) (good : Good b) (h k : Nat)\\n    (one : 1 ≤ h) (two : 1 ≤ k) (sum : h + k ≤ b.f)\\n    (least : h ≤ k) : h = 1 ∧ host2 h + (b.f - h) + b.sa < 18 := by\\n  have := narrow b good\\n  unfold host2\\n  omega\\n\\ntheorem forced_three (u f pinned : Nat) (six : 6 ≤ u) (hit : u ≤ 2 * (f - pinned))\\n    (few : f ≤ 3) (ok : pinned ≤ f) : f = 3 ∧ pinned = 0 ∧ u = 6 := by omega\\n\\ntheorem deficit (r t n : Nat) (small : r + t ≤ 554)\\n    (external : 16 ≤ t) (account : 540 ≤ r + n) : 2 ≤ n := by omega\\nend Defect\\n\\n#print axioms Defect.atLeastTwo\\n#print axioms Defect.shift\\n#print axioms Defect.narrow\\n#print axioms Defect.double_loss\\n#print axioms Defect.unhosted\\n#print axioms Defect.two_hosts\\n#print axioms Defect.forced_three\\n#print axioms Defect.deficit\\n", \'Panel.lean\': \'import Init\\n\\n/- Necessary marginal capacities for the three diagonal demands.\\n   The finite suffix mask test discharges the last 16/18/18 case. -/\\nnamespace Panel\\n\\ntheorem shifts (d b s w : Nat) (size : d+b+s+w=6)\\n    (vol : 54 ≤ 15*d+12*b+6*s+2*w)\\n    (col : d=2 → s=4 → ∃ i j : Nat, 18 = 2 + 12*i + 6*j) :\\n    w ≤ 2 ∧ s+w ≤ 3 := by\\n  by_cases bad : d=2 ∧ s=4\\n  · obtain ⟨i,j,h⟩ := col bad.1 bad.2\\n    omega\\n  · omega\\n\\ntheorem four (k0 k1 k2 l0 l1 l2 : Nat)\\n    (units : k0+k1+k2 ≤ 8)\\n    (capacities : l0 ≤ 4+6*k0 ∧ l1 ≤ 4+6*k1 ∧ l2 ≤ 4+6*k2)\\n    (order : l0 ≤ l1 ∧ l1 ≤ l2 ∧ l2 ≤ 18)\\n    (many : 52 ≤ l0+l1+l2) :\\n    k0=2 ∧ k1=3 ∧ k2=3 ∧ l0=16 ∧ l1=18 ∧ l2=18 := by omega\\n\\ntheorem rigid (di b s w : Nat)\\n    (four : di+b+s+w=4)\\n    (two : 2*di+b+s=2)\\n    (sat : 16 ≤ 13*di+6*b+6*s+w) :\\n    di=1 ∧ b=0 ∧ s=0 ∧ w=3 := by omega\\n\\ntheorem last_three (b j k : Nat)\\n    (z : b+j+k=3) (mid : 2*j+b=3) (high : 2*k+b=3)\\n    (cap : 18 ≤ 1+13*j+k+4*b) : b=1 ∧ j=1 ∧ k=1 := by omega\\n\\n-- If the opposite diagonal is four steps away, every word helping the\\n-- private slice contributes at most one to that diagonal by the triangle inequality.\\ntheorem opposite (m u : Nat) (budget : m ≤ 6) (part : u ≤ m)\\n    (load : 18 ≤ u + 13*(m-u)) : u+2 ≤ m := by omega\\n\\ntheorem hosted (m h z : Nat) (size : m ≤ 6) (foreign : h ≤ 2)\\n    (internal : z ≤ 2) (slots : h+2 ≤ m)\\n    (cap : 18 ≤ min (6*z+4*h) (12+2*h) + (m-2-h)) :\\n    h=2 ∧ z=2 := by omega\\n\\ntheorem typeT (main peers localN : Nat) (tight : main ≤ 3) (pair : peers ≤ 1)\\n    (host : localN ≤ 1) (takesSlot : localN ≤ main) :\\n    12 + 2*localN + (main-localN) + peers < 18 := by omega\\n\\ntheorem account (outside z loss : Nat) (removed : 540 ≤ z+loss)\\n    (budget : outside+z ≤ 554) (few : loss ≤ 1) : outside ≤ 15 := by omega\\nend Panel\\n#print axioms Panel.shifts\\n#print axioms Panel.four\\n#print axioms Panel.rigid\\n#print axioms Panel.last_three\\n#print axioms Panel.opposite\\n#print axioms Panel.hosted\\n#print axioms Panel.typeT\\n#print axioms Panel.account\\n\'}\n"""Recheck both small proof modules in a new project, on one logical core."""\nimport json\nimport os\nfrom pathlib import Path\nimport re\nimport subprocess\n\n\ndef kernel(sources,folder):\n    folder.mkdir()\n    for name,s in sources.items():\n        if name.endswith(".lean"):\n            if re.findall("^import (.*)$",s,re.M)!=["Init"] or re.search(r"\\b(axiom|sorry|unsafe|admit|Mathlib|native_decide|extern)\\b",s):\n                raise ValueError("trust")\n        (folder/name).write_text(s)\n    cpu = min(os.sched_getaffinity(0))\n    env=dict(os.environ,LEAN_NUM_THREADS="1",OMP_NUM_THREADS="1")\n    def run(label, args, want=0, data=None):\n        p = subprocess.run(["taskset","-c",str(cpu),*args],cwd=folder,env=env,text=True,input=data,\n                           stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90)\n        (folder/(label+".log")).write_text(p.stdout)\n        print(label,p.stdout[-2600:],flush=True)\n        if p.returncode!=want:\n            raise RuntimeError(label+" exit "+str(p.returncode))\n        return p.stdout\n    version=run("version",["lean","--version"])\n    if "Lean (version 4.36.0," not in version:\n        raise ValueError("Lean version")\n    build = run("build",["lake","build"])\n    if "warning:" in build or "Built Defect (" not in build or "Built Panel (" not in build:\n        raise ValueError("cold build")\n    proofs=dict(re.findall(r"\'([\\w.]+)\' depends on axioms: \\[([^]]*)\\]",build))\n    expected = set(re.findall(r"#print axioms (\\S+)","\\n".join(sources.values())))\n    if set(proofs)!=expected or len(proofs)!=16 or any(set(q.split(", ")) - {"propext","Classical.choice","Quot.sound"} for q in proofs.values()):\n        raise ValueError("axioms")\n    replay=run("kernel",["lake","env","leanchecker","-v","Defect","Panel"])\n    if set(replay.splitlines())!={"replaying Defect","replaying Panel"}:\n        raise ValueError("replay")\n    wrong = "import Panel\\nexample (u m : Nat) (h : m ≤ 6) (p : u ≤ m) (z : 18 ≤ u + 13*(m-u)) : u+3 ≤ m := Panel.opposite m u h p z\\n"\n    failed=run("negative",["lake","env","lean","-j","1","--stdin"],1,wrong)\n    if not all(t in failed for t in ["Type mismatch","u + 2","u + 3"]):\n        raise ValueError("negative")\n    return {"lean":"4.36.0","cores":1,"kernel":replay.splitlines(),"axioms":proofs,"wrong_strengthening_rejected":True}\n\n\n"""Colab entry: use the official release tarball, not a mutable default Lean version."""\nfrom pathlib import Path\nimport os\nimport subprocess\n\nversion="lean-4.36.0-linux"\nurl="https://github.com/leanprover/lean4/releases/download/v4.36.0/"+version+".tar.zst"\nprint("LEAN release request",flush=True)\nsubprocess.run(["curl","--fail","--silent","--show-error","--location","--max-time","140",url,"-o","lean.tar.zst"],check=True,timeout=150)\nprint("LEAN archive received",flush=True)\nif not __import__("shutil").which("zstd"):\n    import zstandard as zstd\n    with open("lean.tar.zst","rb") as r,open("lean.tar","wb") as w:\n        zstd.ZstdDecompressor().copy_stream(r,w)\n    subprocess.run(["tar","xf","lean.tar"],check=True,timeout=120)\nelse:\n    subprocess.run(["tar","--zstd","-xf","lean.tar.zst"],check=True,timeout=120)\nos.environ["PATH"] = str(Path(version).resolve()/"bin")+":"+os.environ["PATH"]\nproof=kernel(LEAN,Path("clean"))\nprint("LEANPASS",json.dumps(proof),flush=True)\n', "lean_check", "exec"), {})
except Exception as exc:
    print("LEAN_FAILED", type(exc).__name__,str(exc)[:100],flush=True)
