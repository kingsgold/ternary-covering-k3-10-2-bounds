# Verification Archive: Ternary Covering Code `K_3(10, 2) >= 324` and Structural Obstructions (`<= 554`)

Author: Zining Li (Independent Researcher)
License: MIT (`LICENSE` for code) / CC-BY-4.0 (documentation and certificates)

## Scope

This archive packages two separate results on the ternary covering number `K_3(10, 2)` over `Z_3^10` (`59,049` points, radius-2 ball size `201`):

1. **Global lower bound (`lean_r04/`, `r04_dual/`)**: a complete end-to-end pure-`Init` Lean 4.36.0 proof (`lean_r04/Standard.lean:ternary_covering_10_2`) showing `K_3(10, 2) >= 324` for every list of length-10 ternary words (repetitions allowed, no structural assumptions, no SAT or external finite oracle).
2. **Upper-bound witness and conditional structural barriers (`baseline/`, `lean_r03/`, `r03_structure/`)**: the known 555-word witness verified over all `59,049` points in Python and C++20, plus hybrid structural necessary conditions for any hypothetical cover of size `<= 554` (`>= 10` words outside `P x Z`, `>= 17` words outside `R x Z`, and order-288 prefix-symmetry screening over `3,104` invariant prefix sets and `270` integer weight certificates).

The interval `324 <= K_3(10, 2) <= 555` remains open. The known upper bound stays `555`. We do not assert literature priority beyond the cited public tables and references.

## Re-run the Verifier

Requirements: Python 3 (stdlib only), `g++` (C++17 and C++20), and Lean 4.36.0 (`leanprover/lean4:v4.36.0`, commit `611c117bfaf7`) with `lean` and `leanchecker` on `PATH`.

```sh
env -i PATH="<lean-4.36.0-bin>:/usr/bin:/bin" \
  OMP_NUM_THREADS=1 MIMALLOC_ARENA_RESERVE=16384 PYTHONDONTWRITEBYTECODE=1 \
  sh reproduce_all.sh
```

`verify_all.py` writes all compiled `.olean` files and C++ binaries inside a temporary directory and deletes them on exit. It executes four stages:

1. **Baseline 555-word witness**: runs `baseline/verify_cover.py --self-test` (5 controls) and checks `baseline/covering-code-3-10-2-upper-555.txt` in Python and freshly compiled C++20 (`0` holes, plus 2 C++ controls).
2. **Global lower bound `K_3(10, 2) >= 324`**: compiles all 9 pure-`Init` Lean 4.36.0 modules (`Cube` through `Standard`) with `-DwarningAsError=true`, replays each via `leanchecker -v`, checks all 11 `#print axioms` declarations (`Cover.dual_ok` axiom-free; remaining 10 inside `{propext, Classical.choice, Quot.sound}`), verifies the exact public theorem type and 2 live Lean negative controls, and runs dual Python (`verify_dual.py`, 6 controls) and C++17 (`direct.cpp`, 6 controls) checks.
3. **Conditional `<= 554` barriers**: compiles `Panel.lean` and `Defect.lean` (`import Init`), replays both via `leanchecker -v`, checks all 16 `#print axioms` declarations, runs 1 live Lean negative control on `Panel.opposite`, and executes `family.py`, `panel.py`, `suffix.py`, and `cold.py` (`26` orbits, `3,104` sets, `270` certificates, 3 price controls).
4. **Generic bundle hygiene**: checks for email addresses, absolute user or container paths, private IP addresses, disallowed handover filenames, binaries, symlinks, cache directories, Python syntax errors, and files over 2 MiB (`25/25` destructive negative controls total across stages 1-3).

## Contents

- `verify_all.py`, `reproduce_all.sh`, `LICENSE`: verifier, POSIX entrypoint, and MIT License.
- `lean_r04/`: 9 pure-`Init` Lean 4.36.0 modules (`Cube`, `Shell`, `Moment`, `Counts`, `Flip`, `Fan`, `Loss`, `Lower`, `Standard`), `lakefile.toml`, and `lean-toolchain`.
- `lean_r03/`: 2 pure-`Init` Lean 4.36.0 arithmetic modules (`Panel`, `Defect`), `lakefile.toml`, and `lean-toolchain`.
- `r04_dual/`: `verify_dual.py` and `direct.cpp`.
- `baseline/`: `covering-code-3-10-2-upper-555.txt`, `verify_cover.py`, and `verify_cpp.cpp`.
- `r03_structure/`: `family.py`, `panel.py`, `suffix.py`, `cold.py`, and `certificates.json`.
