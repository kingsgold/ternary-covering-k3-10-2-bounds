import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flat import projections,setup,vectors,np

_,_,_,shapes=setup()
p=np.vstack(list(projections(2)))
a=(shapes[0]@p.transpose(0,2,1))%5@[1,5]
good=p[(np.diff(np.sort(a,axis=1),axis=1)!=0).sum(axis=1)==18]
X=np.vstack(shapes)
starts=np.cumsum([0]+list(map(len,shapes)))[:-1]
for P in good:
    loc=(X@P.T)%5@[1,5]
    missing=sorted(set(range(25))-set(loc[:19]))
    trans=(vectors(2)[:,None,:]+vectors(2)[None,:,:])%5@[5,1]
    tests=np.isin(trans,missing)
    out=np.add.reduceat(tests[:,loc], starts,axis=1, dtype=np.int16)
    counts=np.bincount(out.ravel())
    print(''.join(map(str,P.ravel())),missing,counts[7:].tolist(),int(out[:,:4].max()))
