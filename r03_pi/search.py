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
