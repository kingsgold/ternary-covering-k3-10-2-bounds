#!/usr/bin/env python3
"""K_3(10,2): enumerate each Hamming ball by its coordinate changes."""
import json
import re
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "covering-code-3-10-2-upper-555.txt"
N = 3**10


def word(index):
    return "".join(str(index // (3**i) % 3) for i in reversed(range(10)))


def verify(data, count):
    if not 1 <= count <= 555:
        return {"status": "BUDGET"}
    if not re.fullmatch(rb"(?:[012]{10}\n)+", data):
        return {"status": "FORMAT"}
    words = data.splitlines()
    if len(words) != count:
        return {"status": "COUNT"}
    if len(set(words)) != count:
        return {"status": "DUPLICATE"}

    hits = [0] * N
    for w in words:
        center = int(w, 3)
        hits[center] += 1
        previous = []
        for i, c in enumerate(w):
            place = 3**(9 - i)
            changes = [(v - c) * place for v in b"012" if v != c]
            for delta in changes:
                hits[center + delta] += 1
                for other in previous:
                    hits[center + delta + other] += 1
            previous.extend(changes)
    if sum(hits) != 201 * count:
        raise ArithmeticError("radius-two volume")
    missing = hits.count(0)
    return {"status": "UNCOVERED" if missing else "OK", "size": count,
            "holes": missing, "first": word(hits.index(0)) if missing else None,
            "improves_555": not missing and count < 555}


def self_test():
    raw = SOURCE.read_bytes()
    if verify(raw, 555) != dict(status="OK", size=555, holes=0, first=None, improves_555=False):
        raise ValueError("baseline")
    for data, n, expected in [
        (raw.replace(b"0000022111\n", b""), 554, "UNCOVERED"),
        (raw.replace(b"0000022111", b"0000022000"), 555, "DUPLICATE"),
        (raw.replace(b"0000022111", b"0000022113"), 555, "FORMAT"),
        (raw, 554, "COUNT"), (raw, 556, "BUDGET")]:
        if verify(data, n)["status"] != expected:
            raise ValueError(expected)
    print("self-test OK")


def main(args):
    if args == ["--self-test"]:
        self_test()
        return 0
    if len(args) != 2 or not re.fullmatch("[1-9][0-9]{0,2}", args[1]):
        raise SystemExit("usage: verify.py FILE COUNT | --self-test")
    answer = verify(Path(args[0]).read_bytes(), int(args[1]))
    print(json.dumps(answer, sort_keys=True))
    return 0 if answer["status"] == "OK" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
