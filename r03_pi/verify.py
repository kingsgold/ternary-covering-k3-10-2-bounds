"""Strict word lists; independent, unstructured Hamming dilations. No third-party packages."""
from pathlib import Path
import json
import sys


def read_words(data, q, n, size):
    if len(data) != (n+1)*size or not (0 < size <= q**n):
        raise ValueError("size")
    words = set()
    for i in range(0, len(data), n+1):
        w = data[i:i+n]
        if data[i+n] != 10 or not all(48 <= s < 48+q for s in w):
            raise ValueError("alphabet")
        words.add(int(w, q))
    if len(words) != size:
        raise ValueError("duplicate")
    return words


def flood(data, q, n, radius, size):
    # A row is a fixed head paired with all tails, one bit per tail.
    words = read_words(data, q, n, size)
    width = q**(n//2+1)
    height = q**n // width
    rows = [0]*height
    for c in words:
        rows[c//width] |= 1 << (c % width)
    masks = []
    stride = 1
    while stride < width:
        low = ((1 << width)-1)//((1 << (q*stride))-1)*((1 << stride)-1)
        masks.append((stride, low))
        stride *= q
    counts = [size]
    for _ in range(radius):
        nxt = rows.copy()
        for i, block in enumerate(rows):
            if not block:
                continue
            for step, mask in masks:
                merged = 0
                for j in range(q):
                    merged |= block >> (step*j)
                merged &= mask
                for j in range(q):
                    nxt[i] |= merged << (step*j)
        stride = 1
        while stride < height:
            for a in range(0, height, q*stride):
                for b in range(a, a+stride):
                    merged = 0
                    for j in range(b, b+q*stride, stride):
                        merged |= rows[j]
                    for j in range(b, b+q*stride, stride):
                        nxt[j] |= merged
            stride *= q
        rows = nxt
        counts.append(sum(map(int.bit_count, rows)))
    return {"volume": q**n, "through_radius": counts, "holes": q**n-counts[-1]}


def self_test(root):
    c5 = (root/"r02/k5/q5_n11_R4_M2750.txt").read_bytes()
    bare = (root/"r02/k5/seeds/base0.txt").read_bytes()
    c3 = (root/"r00_phase0/evidence/covering-code-3-10-2-upper-555.txt").read_bytes()
    rep = {}
    for name, data, q, n, r, size, holes in [
        ("old3", c3, 3, 10, 2, 555, 0),
        ("old5", c5, 5, 11, 4, 2750, 0),
        ("no_patch", bare, 5, 11, 4, 2500, 3125),
        ("radius_cut", c5, 5, 11, 3, 2750, None),
        ("single_center", b"42043123401\n", 5, 11, 4, 1, 5**11 - 95965)
    ]:
        rec = flood(data, q, n, r, size)
        if not (rec["holes"] > 0 if holes is None else rec["holes"] == holes):
            raise AssertionError(name)
        rep[name] = rec
    for name, mutation in [
        ("duplicate", c5[:12]+c5[:12]+c5[24:]),
        ("invalid_digit", b"5"+c5[1:]),
        ("truncated", c5[:-1]),
        ("padding", c5+b"\n")
    ]:
        try:
            flood(mutation, 5, 11, 4, 2750)
        except ValueError as err:
            rep[name] = str(err)
        else:
            raise AssertionError(name)
    return rep


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        print(json.dumps(self_test(Path(".")), indent=2))
    else:
        result = flood(Path(sys.argv[1]).read_bytes(), *map(int, sys.argv[2:]))
        print(json.dumps(result))
        sys.exit(int(result["holes"] > 0))
