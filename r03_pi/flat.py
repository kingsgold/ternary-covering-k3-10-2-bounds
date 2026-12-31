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


if __name__ == "__main__":
    origin, gen, centers, shapes = setup()
    print("sizes", np.bincount(list(map(len, shapes))))
    for s in range(5):
        print("center",centers[s], "params", shapes[s].tolist())
    print("weight",np.bincount(np.count_nonzero(vectors(5)@gen%5, axis=1)))
    proj = np.concatenate(list(projections(2)))
    print("projections", proj.shape)
    for s in range(5):
        y = (shapes[s] @ proj.transpose(0,2,1))%5 @ [1,5]
        print("distinct",s,np.bincount((np.diff(np.sort(y,axis=1),axis=1)!=0).sum(axis=1)+1))
