"""Read-only checkpoint for the existing tree (invoke from project root)."""
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path("r03_pi")
LOCK = HERE / "baseline.json"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(p):
    require(p.is_file() and not p.is_symlink(), str(p))
    return hashlib.blake2b(p.read_bytes(), digest_size=32).hexdigest()


def check(freeze=False):
    require(os.sched_getaffinity(0) == {0} and os.getpriority(os.PRIO_PROCESS, 0) >= 10, "cpu")
    for var in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
        require(os.environ.get(var) == "1", var)
    files = {}
    for p in sorted(Path(".").rglob("*")):
        if p.parts[0] in ("r03_pi", ".git"):
            continue
        if p.is_symlink():
            target = os.readlink(p)
            require(target in (f"../../lead_audit/audit_r0{n}.json" for n in (1, 2)), str(p))
            files[str(p)] = ["link", p.lstat().st_mtime_ns, target]
        elif p.is_file():
            files[str(p)] = [p.stat().st_mode, p.stat().st_mtime_ns, digest(p)]
    for n in (1, 2):
        a = Path(f"lead_audit/audit_r0{n}.json")
        require(json.loads(a.read_text())["all_passed"] is True, str(a))
    for lock in ("r01/baseline_manifest.json", "r01/lead_audit/frozen.json",
                 "r02/baseline.json", "r02/lead_audit/frozen.json", "r02/k5/lock.json"):
        for path, val in json.loads(Path(lock).read_text()).items():
            require(files[path][2] == val, "prior seal: " + path)
    if freeze:
        with LOCK.open("x") as f:
            json.dump(files, f, indent=1)
            f.write("\n")
        LOCK.chmod(0o444)
    require(not (LOCK.stat().st_mode & 0o222) and json.loads(LOCK.read_text()) == files, "freeze")
    return len(files)


if __name__ == "__main__":
    print("protected", check(sys.argv[1:] == ["--freeze"]))
