#!/usr/bin/env python3
"""Self-contained verifier for K_3(10, 2) >= 324 and r03 structural barriers.

Checks:
  A. Baseline 555-word upper-bound witness via Python and C++20 (7 negative controls:
     5 Python + 2 C++20).
  B. Unconditional global lower bound K_3(10, 2) >= 324:
     - 9 pure-Init Lean 4.36.0 modules compiled with -DwarningAsError=true,
       replayed individually via leanchecker -v, 11/11 #print axioms verified
       (Cover.dual_ok axiom-free), public theorem type check, 2 live Lean controls.
     - Independent Python Krawtchouk/fan verifier (6 perturbation controls) and
       C++17 integer coordinate-splitting verifier (6 controls).
  C. Conditional structural barriers for size <= 554:
     - 2 pure-Init Lean 4.36.0 modules (Panel, Defect), leanchecker -v replayed,
       16/16 #print axioms verified, 1 live Lean negative control on Panel.opposite.
     - Pure-stdlib finite checks: family.py, panel.py (geometry + four_slices),
       suffix.py, and cold.py (3,104 invariant sets, 270 weight certificates,
       3 price controls).
  D. Generic hygiene scan across all 29 packaged files (emails, local/container
     absolute paths, private IPv4 addresses, disallowed handover filenames,
     binaries, symlinks, cache dirs, file size <= 2 MiB, Python AST).
"""

from __future__ import annotations

import ast
import importlib.util
import json
import os
import re
import resource
import subprocess
import sys
import tempfile
from math import comb
from pathlib import Path

R04_MODULES = ["Cube", "Shell", "Moment", "Counts", "Flip", "Fan", "Loss", "Lower", "Standard"]
R03_MODULES = ["Panel", "Defect"]
EXPECTED_LEAN_VERSION = "4.36.0"
EXPECTED_LEAN_COMMIT = "611c117bfaf7"
PERMITTED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
R04_TRUST_RE = re.compile(
    r"\b(axiom|sorry|sorryAx|unsafe|admit|Mathlib|native_decide|extern|partial|implemented_by|run_tac|run_cmd)\b"
)
R03_TRUST_RE = re.compile(
    r"\b(axiom|sorry|sorryAx|unsafe|admit|Mathlib|native_decide|extern|partial|implemented_by)\b"
)
IMPORT_RE = re.compile(r"^import\s+(\S+)\s*$", re.M)
PRINT_AX_RE = re.compile(r"^#print axioms\s+(\S+)\s*$", re.M)
AX_DEP_RE = re.compile(r"^'([\w.]+)' depends on axioms: \[([^\]]*)\]$", re.M)
AX_NONE_RE = re.compile(r"^'([\w.]+)' does not depend on any axioms$", re.M)

ALLOWED_EXTENSIONS = {".lean", ".toml", ".py", ".cpp", ".md", ".txt", ".json", ".sh", ""}
ALLOWED_BARE_NAMES = {"LICENSE", "lean-toolchain"}
MAX_FILE_BYTES = 2 * 1024 * 1024
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ABS_PATH_RE = re.compile(
    r"(?:/h[o]me/|/U[s]ers/|/t[m]p/|/private/t[m]p/|/con[t]ent/|[f]ile:///|[A-Za-z]:\\U[s]ers\\)"
)
PRIVATE_IP_RE = re.compile(
    r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|127\.\d{1,3}\.\d{1,3}\.\d{1,3}"
    r"|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}"
    r"|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3})\b"
)

EXPECTED_R04_AXIOMS_KEYS = {
    "Cover.pair_count",
    "Cover.positive",
    "Cover.dual_ok",
    "Cover.moment_bound",
    "Cover.fan",
    "Cover.residual",
    "Cover.allowance",
    "Cover.peak",
    "Cover.local_bound",
    "Cover.ternary_radius_two",
    "ternary_covering_10_2",
}


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    require(spec is not None and spec.loader is not None, f"cannot load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _raise_stack() -> None:
    soft, hard = resource.getrlimit(resource.RLIMIT_STACK)
    if soft != resource.RLIM_INFINITY:
        target = max(soft, 64 * 1024 * 1024)
        new_soft = target if hard == resource.RLIM_INFINITY else min(target, hard)
        resource.setrlimit(resource.RLIMIT_STACK, (new_soft, hard))


def _lean_env(olean_dir: Path, stdlib_dir: str) -> dict[str, str]:
    env = dict(os.environ)
    env.pop("LEAN_NUM_THREADS", None)
    env["LEAN_PATH"] = f"{olean_dir}:{stdlib_dir}"
    env["MIMALLOC_ARENA_RESERVE"] = "16384"
    return env


def check_baseline(root: Path, tmp: Path) -> tuple[str, int]:
    bdir = root / "baseline"
    witness_path = bdir / "covering-code-3-10-2-upper-555.txt"
    py_ver = bdir / "verify_cover.py"
    cpp_src = bdir / "verify_cpp.cpp"
    require(witness_path.is_file() and py_ver.is_file() and cpp_src.is_file(), "missing baseline files")

    st = subprocess.run([sys.executable, "-B", str(py_ver), "--self-test"], capture_output=True, text=True)
    require(st.returncode == 0 and st.stdout.strip() == "self-test OK",
            f"verify_cover.py --self-test failed: {st.stdout}{st.stderr}")

    ok = subprocess.run([sys.executable, "-B", str(py_ver), str(witness_path), "555"], capture_output=True, text=True)
    require(ok.returncode == 0, f"verify_cover.py 555 failed: {ok.stdout}{ok.stderr}")
    got_py = json.loads(ok.stdout)
    require(got_py == {"status": "OK", "size": 555, "holes": 0, "first": None, "improves_555": False},
            f"unexpected Python baseline result: {got_py}")

    cpp_bin = tmp / "verify_cpp"
    bld = subprocess.run(
        ["g++", "-Wall", "-Wextra", "-Werror", "-std=c++20", "-O2", str(cpp_src), "-o", str(cpp_bin)],
        capture_output=True, text=True,
    )
    require(bld.returncode == 0, f"baseline C++20 compile failed: {bld.stderr}")

    ok_c = subprocess.run([str(cpp_bin), str(witness_path), "555"], capture_output=True, text=True)
    require(ok_c.returncode == 0, f"baseline C++20 555 failed: {ok_c.stdout}{ok_c.stderr}")
    got_c = json.loads(ok_c.stdout)
    require(got_c == {"status": "OK", "size": 555, "holes": 0, "first": None, "improves_555": False},
            f"unexpected C++20 baseline result: {got_c}")

    raw = witness_path.read_text(encoding="utf-8")
    # Control 1 (C++): delete 1 word (0000022111) -> UNCOVERED with 6 holes
    miss_p = tmp / "miss554.txt"
    miss_p.write_text(raw.replace("0000022111\n", "", 1), encoding="utf-8")
    c_miss = subprocess.run([str(cpp_bin), str(miss_p), "554"], capture_output=True, text=True)
    require(c_miss.returncode == 1, f"C++ miss554 rc={c_miss.returncode}")
    jm = json.loads(c_miss.stdout)
    require(jm.get("status") == "UNCOVERED" and jm.get("holes") == 6, f"C++ miss554 bad JSON: {jm}")

    # Control 2 (C++): duplicate word -> DUPLICATE
    dup_p = tmp / "dup555.txt"
    dup_p.write_text(raw.replace("0000022111", "0000022000", 1), encoding="utf-8")
    c_dup = subprocess.run([str(cpp_bin), str(dup_p), "555"], capture_output=True, text=True)
    require(c_dup.returncode == 1, f"C++ dup555 rc={c_dup.returncode}")
    jd = json.loads(c_dup.stdout)
    require(jd.get("status") == "DUPLICATE", f"C++ dup555 bad JSON: {jd}")

    # 5 Python self-test controls + 2 C++20 controls
    return raw, 7


def _parse_axioms(text: str) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for m in AX_NONE_RE.finditer(text):
        out[m.group(1)] = []
    for m in AX_DEP_RE.finditer(text):
        used = [x.strip() for x in m.group(2).split(",") if x.strip()]
        out[m.group(1)] = used
    return out


def check_r04_lean(root: Path, tmp: Path, stdlib_dir: str) -> tuple[int, int]:
    ldir = root / "lean_r04"
    tc = (ldir / "lean-toolchain").read_text(encoding="utf-8").strip()
    require(tc == f"leanprover/lean4:v{EXPECTED_LEAN_VERSION}", f"r04 toolchain mismatch: {tc}")

    prev = "Init"
    expected_prints: set[str] = set()
    for mod in R04_MODULES:
        p = ldir / f"{mod}.lean"
        require(p.is_file(), f"missing r04 Lean module: {mod}.lean")
        src = p.read_text(encoding="utf-8")
        require(IMPORT_RE.findall(src) == [prev], f"r04 {mod}: expected import [{prev}]")
        require(not R04_TRUST_RE.search(src), f"r04 {mod}: forbidden token")
        expected_prints.update(PRINT_AX_RE.findall(src))
        prev = mod
    require(expected_prints == EXPECTED_R04_AXIOMS_KEYS, f"r04 #print axioms mismatch: {sorted(expected_prints)}")

    olean_dir = tmp / "oleans_r04"
    olean_dir.mkdir(parents=True, exist_ok=True)
    env = _lean_env(olean_dir, stdlib_dir)

    logs: list[str] = []
    for mod in R04_MODULES:
        cmd = [
            "lean", "-s65536", "-j1", "-M1000", "-DwarningAsError=true",
            "-o", str(olean_dir / f"{mod}.olean"),
            str(ldir / f"{mod}.lean"),
        ]
        res = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=300)
        comb_out = res.stdout + res.stderr
        require(res.returncode == 0, f"r04 lean compile failed on {mod}: {comb_out}")
        require("warning:" not in comb_out and "error:" not in comb_out and "sorryAx" not in comb_out,
                f"r04 diagnostic on {mod}: {comb_out}")
        logs.append(comb_out)

    for mod in R04_MODULES:
        res = subprocess.run(
            ["leanchecker", "-v", mod], env=env, capture_output=True, text=True,
            timeout=300, preexec_fn=_raise_stack,
        )
        comb_out = res.stdout + res.stderr
        require(res.returncode == 0, f"r04 leanchecker failed on {mod}: rc={res.returncode} {comb_out}")
        require(comb_out.splitlines() == [f"replaying {mod}"], f"r04 leanchecker unexpected output on {mod}: {comb_out}")

    axioms = _parse_axioms("\n".join(logs))
    require(set(axioms.keys()) == expected_prints and len(axioms) == 11, f"r04 parsed axioms mismatch: {axioms}")
    require(axioms["Cover.dual_ok"] == [], f"Cover.dual_ok must be axiom-free, got {axioms['Cover.dual_ok']}")
    for name, used in axioms.items():
        require(set(used) <= PERMITTED_AXIOMS, f"r04 forbidden axiom in {name}: {used}")

    # Public statement exact check + 2 live Lean negative controls
    core = (
        "import Standard\n"
        "example (C : List (Fin 10 → Fin 3))\n"
        "  (h : ∀ x : Fin 10 → Fin 3, ∃ c ∈ C,\n"
        "    (List.ofFn fun i => if c i = x i then 0 else 1).sum ≤ (2 : Nat)) :\n"
        "  324 ≤ C.length := ternary_covering_10_2 C h\n"
    )
    pos = subprocess.run(
        ["lean", "-s65536", "-j1", "-M1000", "--stdin"],
        input=core, env=env, capture_output=True, text=True, timeout=180,
    )
    require(pos.returncode == 0 and (pos.stdout + pos.stderr).strip() == "",
            f"r04 public statement check failed: {pos.stdout}{pos.stderr}")

    bad1 = subprocess.run(
        ["lean", "-s65536", "-j1", "-M1000", "--stdin"],
        input=core.replace("324 ≤", "325 ≤"), env=env, capture_output=True, text=True, timeout=180,
    )
    b1_out = bad1.stdout + bad1.stderr
    require(bad1.returncode == 1 and "Type mismatch" in b1_out and "324 ≤" in b1_out and "325 ≤" in b1_out,
            f"r04 inflated negative control failed: rc={bad1.returncode} {b1_out[:300]}")

    bad2 = subprocess.run(
        ["lean", "-s65536", "-j1", "-M1000", "--stdin"],
        input=core.replace("(2 : Nat)", "(3 : Nat)"), env=env, capture_output=True, text=True, timeout=180,
    )
    b2_out = bad2.stdout + bad2.stderr
    require(bad2.returncode == 1 and "mismatch" in b2_out.lower() and "≤ 2" in b2_out and "≤ 3" in b2_out,
            f"r04 weaker-premise negative control failed: rc={bad2.returncode} {b2_out[:300]}")

    return len(axioms), 2


def check_r04_dual(root: Path, tmp: Path, raw_555: str) -> int:
    ddir = root / "r04_dual"
    words = raw_555.splitlines()
    vmod = load_module(ddir / "verify_dual.py", "verify_dual")
    ref = vmod.validate(words)
    require(ref["kernel"] == [201, 57, 41, 12, 6, 0, 0, 0, 0, 0, 0], "r04 kernel mismatch")
    require(ref["fan"] == 16 and ref["pairs"] == 20301 and ref["slack"] == 1200, "r04 fan/slack mismatch")
    require(ref["floor"] == 1350 and ref["margin_scaled"] == 8869968, "r04 floor/margin mismatch")
    require(ref["control_moment"] == 82280 and ref["control_volume"] == 59049 and ref["control_peak"] == 9,
            "r04 555 control stats mismatch")
    require(len(ref["rejected"]) == 6, "r04 python negative control count mismatch")

    cpp_bin = tmp / "direct_r04"
    bld = subprocess.run(
        ["g++", "-Wall", "-Wextra", "-Werror", "-std=c++17", "-O2", str(ddir / "direct.cpp"), "-o", str(cpp_bin)],
        capture_output=True, text=True,
    )
    require(bld.returncode == 0, f"direct.cpp compile failed: {bld.stderr}")

    def invoke(data: str, premium: int = 40320, shell: int = 36, want_rc: int = 0) -> list[int]:
        p = subprocess.run(
            [str(cpp_bin), str(premium), str(shell)],
            input=data, text=True, capture_output=True, timeout=60,
        )
        require(p.returncode == want_rc, f"direct.cpp rc={p.returncode}, expected {want_rc}: {p.stderr}")
        return [int(x) for x in p.stdout.split()]

    got = invoke(raw_555)
    null_branches = sum(comb(10, k) for k, row in enumerate(ref["spectrum"]) if row[-1] == 0)
    expected = (
        ref["kernel"]
        + [ref["fan"], ref["pairs"], ref["control_moment"], ref["control_peak"], ref["margin_scaled"], 1024, null_branches]
    )
    require(got == expected and null_branches == 298, f"direct.cpp numbers mismatch: {got}")

    # 6 C++17 negative controls
    invoke(raw_555, premium=40321, want_rc=5)
    invoke(raw_555, shell=37, want_rc=3)
    invoke(raw_555[:11] + raw_555[:-11], want_rc=2)
    invoke(raw_555[11:], want_rc=2)
    invoke("3" + raw_555[1:], want_rc=2)
    all_words = set(words)
    first = words[0]
    far_word = None
    for i in range(3**10):
        digits = []
        y = i
        for _ in range(10):
            digits.append(str(y % 3))
            y //= 3
        cand = "".join(reversed(digits))
        if cand not in all_words and sum(u != v for u, v in zip(cand, first)) >= 5:
            far_word = cand
            break
    require(far_word is not None, "could not find distant replacement word")
    invoke(far_word + "\n" + raw_555[11:], want_rc=7)

    # 6 Python + 6 C++17 controls
    return 12


def check_r03_lean(root: Path, tmp: Path, stdlib_dir: str) -> tuple[int, int]:
    ldir = root / "lean_r03"
    tc = (ldir / "lean-toolchain").read_text(encoding="utf-8").strip()
    require(tc == f"leanprover/lean4:v{EXPECTED_LEAN_VERSION}", f"r03 toolchain mismatch: {tc}")

    expected_prints: set[str] = set()
    for mod in R03_MODULES:
        p = ldir / f"{mod}.lean"
        require(p.is_file(), f"missing r03 Lean module: {mod}.lean")
        src = p.read_text(encoding="utf-8")
        require(IMPORT_RE.findall(src) == ["Init"], f"r03 {mod}: expected import [Init]")
        require(not R03_TRUST_RE.search(src), f"r03 {mod}: forbidden token")
        expected_prints.update(PRINT_AX_RE.findall(src))
    require(len(expected_prints) == 16, f"r03 expected 16 #print axioms, got {len(expected_prints)}")

    olean_dir = tmp / "oleans_r03"
    olean_dir.mkdir(parents=True, exist_ok=True)
    env = _lean_env(olean_dir, stdlib_dir)

    logs: list[str] = []
    for mod in R03_MODULES:
        cmd = [
            "lean", "-s65536", "-j1", "-M1000", "-DwarningAsError=true",
            "-o", str(olean_dir / f"{mod}.olean"),
            str(ldir / f"{mod}.lean"),
        ]
        res = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=180)
        comb_out = res.stdout + res.stderr
        require(res.returncode == 0, f"r03 lean compile failed on {mod}: {comb_out}")
        require("warning:" not in comb_out and "error:" not in comb_out and "sorryAx" not in comb_out,
                f"r03 diagnostic on {mod}: {comb_out}")
        logs.append(comb_out)

    for mod in R03_MODULES:
        res = subprocess.run(
            ["leanchecker", "-v", mod], env=env, capture_output=True, text=True,
            timeout=180, preexec_fn=_raise_stack,
        )
        comb_out = res.stdout + res.stderr
        require(res.returncode == 0 and comb_out.splitlines() == [f"replaying {mod}"],
                f"r03 leanchecker failed on {mod}: rc={res.returncode} {comb_out}")

    axioms = _parse_axioms("\n".join(logs))
    require(set(axioms.keys()) == expected_prints and len(axioms) == 16, f"r03 axioms mismatch: {axioms}")
    for name, used in axioms.items():
        require(set(used) <= PERMITTED_AXIOMS, f"r03 forbidden axiom in {name}: {used}")

    # 1 live Lean negative control: unqualified strengthening of Panel.opposite
    wrong = (
        "import Panel\n"
        "example (u m : Nat) (h : m ≤ 6) (p : u ≤ m) (z : 18 ≤ u + 13*(m-u)) : "
        "u+2 ≤ m := (Panel.opposite m u 0 h p z).1\n"
    )
    neg = subprocess.run(
        ["lean", "-s65536", "-j1", "-M1000", "--stdin"],
        input=wrong, env=env, capture_output=True, text=True, timeout=180,
    )
    nout = neg.stdout + neg.stderr
    require(neg.returncode == 1 and "Type mismatch" in nout and "u + 1" in nout and "u + 2" in nout,
            f"r03 Panel negative control failed: rc={neg.returncode} {nout[:300]}")

    return len(axioms), 1


def check_r03_structure(root: Path, raw_555: str) -> tuple[dict[str, int], int]:
    sdir = root / "r03_structure"
    words = raw_555.splitlines()

    fam_mod = load_module(sdir / "family.py", "r03_family")
    fam = fam_mod.check(words)
    require(fam["regular"] == 180, f"family regular mismatch: {fam}")
    require(fam["counts"] == [[6, 2, 12], [6, 4, 12], [8, 8, 120], [10, 10, 36]], f"family counts mismatch: {fam}")
    require(fam["pair_conflicts"] == [] and fam["single_conflicts"] == [], f"family conflicts: {fam}")

    pan_mod = load_module(sdir / "panel.py", "r03_panel")
    pan = pan_mod.panel_geometry(words)
    require(pan["types"] == {"T6": 108, "F4": 36, "T2": 36}, f"panel types mismatch: {pan}")
    require(pan["free_min"] == 6 and pan["max_shared"] == 2 and pan["alternatives"] == 18,
            f"panel stats mismatch: {pan}")
    fs = pan_mod.four_slices()
    require(fs == [1080, 33], f"four_slices mismatch: {fs}")

    suf_mod = load_module(sdir / "suffix.py", "r03_suffix")
    suf = suf_mod.tables()
    require(suf["radii"] == [[0, 6, 12], [1, 4, 13]], f"suffix radii mismatch: {suf}")
    require(suf["host"] == [[0, 4, 8, 12, 15], [6, 10, 14, 16, 18], [12, 14, 16, 18, 18]],
            f"suffix host mismatch: {suf}")
    require(suf["mixed"] == 17, f"suffix mixed mismatch: {suf}")

    cold_mod = load_module(sdir / "cold.py", "r03_cold")
    cert_raw = (sdir / "certificates.json").read_text(encoding="utf-8")
    sym = cold_mod.audit(cert_raw)
    require(len(sym["groups"]) == 26 and len(sym["rows"]) == 21, "symmetry group/tier count mismatch")
    require(sum(r[1] for r in sym["rows"]) == 3104, "symmetry total sets != 3104")
    require(sym["certificates"] == 270 and sym["controls"] == 3, "symmetry certificates/controls mismatch")
    require(sym["other180"] == 719 and sym["other180_min_charge"] == 53 and sym["other180_min_holes"] == 225,
            "symmetry other180 mismatch")
    require(sym["smaller"] == 2384 and sym["smaller_min_charge"] == 64, "symmetry smaller mismatch")

    by_size = {r[0]: (r[5], r[6]) for r in sym["rows"]}
    expected_tiers = {135: (555, 0), 144: (496, 3), 153: (527, 1), 162: (561, 0), 171: (581, 0), 180: (555, 0)}
    for sz, val in expected_tiers.items():
        require(by_size.get(sz) == val, f"symmetry tier {sz} mismatch: {by_size.get(sz)} vs {val}")

    return {"sets": 3104, "certs": sym["certificates"], "orbits": len(sym["groups"])}, sym["controls"]


def verify_hygiene(root: Path) -> int:
    count = 0
    for dp_s, dirnames, filenames in os.walk(root, followlinks=False):
        dp = Path(dp_s)
        for bad_dir in ("__pycache__", ".lake", ".venv"):
            require(bad_dir not in dirnames, f"cache dir found under {dp}: {bad_dir}")
        for dn in dirnames:
            require(not (dp / dn).is_symlink(), f"symlink dir found: {dp / dn}")
        for fn in filenames:
            p = dp / fn
            rel = str(p.relative_to(root))
            require(not p.is_symlink(), f"symlink file found: {rel}")
            require(fn != "STATUS.md" and not fn.startswith("README_" + "for_"),
                    f"disallowed handover file: {rel}")
            require(not fn.endswith((".pyc", ".olean", ".o")), f"compiled artifact forbidden: {rel}")
            ext = p.suffix.lower()
            require(ext in ALLOWED_EXTENSIONS, f"disallowed extension: {rel}")
            if ext == "":
                require(fn in ALLOWED_BARE_NAMES, f"unexpected extensionless file: {rel}")
            size = p.stat().st_size
            require(size <= MAX_FILE_BYTES, f"file exceeds 2 MiB: {rel} ({size})")
            raw = p.read_bytes()
            require(b"\x00" not in raw, f"NUL byte in {rel}")
            text = raw.decode("utf-8")
            emails = EMAIL_RE.findall(text)
            require(not emails, f"email hit {emails} in {rel}")
            abs_hits = ABS_PATH_RE.findall(text)
            require(not abs_hits, f"absolute path hit {abs_hits} in {rel}")
            ip_hits = PRIVATE_IP_RE.findall(text)
            require(not ip_hits, f"private IP hit {ip_hits} in {rel}")
            if ext == ".py":
                ast.parse(text, filename=rel)
            count += 1
    return count


def main() -> int:
    root = Path(__file__).resolve().parent
    ver = subprocess.run(["lean", "--version"], capture_output=True, text=True)
    require(ver.returncode == 0, f"lean --version failed: {ver.stderr}")
    ver_line = ver.stdout.strip()
    require(ver_line.startswith(f"Lean (version {EXPECTED_LEAN_VERSION},") and EXPECTED_LEAN_COMMIT in ver_line,
            f"unexpected Lean version: {ver_line}")
    libdir_proc = subprocess.run(["lean", "--print-libdir"], capture_output=True, text=True)
    require(libdir_proc.returncode == 0, f"lean --print-libdir failed: {libdir_proc.stderr}")
    stdlib_dir = libdir_proc.stdout.strip()

    with tempfile.TemporaryDirectory(prefix="k3_10_2_verify_") as td:
        tmp = Path(td)
        raw_555, neg_base = check_baseline(root, tmp)
        ax_r04, neg_r04_lean = check_r04_lean(root, tmp, stdlib_dir)
        neg_r04_dual = check_r04_dual(root, tmp, raw_555)
        ax_r03, neg_r03_lean = check_r03_lean(root, tmp, stdlib_dir)
        sym_stats, neg_r03_sym = check_r03_structure(root, raw_555)

    nfiles = verify_hygiene(root)
    total_neg = neg_base + neg_r04_lean + neg_r04_dual + neg_r03_lean + neg_r03_sym
    print("S05 K3(10,2) VERIFICATION PASSED")
    print("Baseline: 555-word witness OK (Python + C++20, 0 holes, moment=82280, peak=9)")
    print(f"R04 global lower bound >= 324: {len(R04_MODULES)}/9 Lean 4.36.0 + leanchecker, {ax_r04}/11 axioms (dual_ok empty), Python + C++17 margin=8869968")
    print(f"R03 structural barriers: {len(R03_MODULES)}/2 Lean 4.36.0 + leanchecker, {ax_r03}/16 axioms, {sym_stats['orbits']} orbits, {sym_stats['sets']} sets, {sym_stats['certs']} certs")
    print(f"Negative controls: {total_neg}/25 rejected ({neg_base} baseline + {neg_r04_lean + neg_r04_dual} r04 + {neg_r03_lean + neg_r03_sym} r03)")
    print(f"Hygiene: {nfiles} files checked, 0 violations")
    return 0


if __name__ == "__main__":
    sys.exit(main())
