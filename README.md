# Necessary Structural Bounds for K_3(10, 2) <= 554

**Author:** Zining Li (`Independent Researcher`, GitHub: `@kingsgold`)  
**Target Repository:** <https://github.com/kingsgold/ternary-covering-k3-10-2-bounds>  
**Release:** `v1.0.0` (`2026-12-31`)  
**License:** MIT (code) / CC-BY-4.0 (documentation and certificates)  

## Summary of Verified Results

Audited conditional structural necessary conditions for `K_3(10, 2)` (`r03_pi`): any ternary length-10 radius-2 covering code of size `<= 554` must contain **at least 10 words outside `P x Z`** and **at least 17 words outside `R x Z`**, where `P` (183 triple prefixes), `R` (180 prefixes), and `Z` (3-digit zero-sum suffixes) are explicitly defined.

## Honest Scope & Open Boundaries

No 554-word covering code was found; the known upper bound remains 555. These are structural necessary conditions, not an unconditional global lower bound.

## Hygiene & Cold-Audit Record

- Packaged clean source/certificate files: `179` (1,636,612 bytes uncompressed; `2` `.lean` files scanned).
- Privacy/internal-path hits: `0` | Compiled binary hits: `0` | Forbidden Lean token hits (`sorry`/`admit`/`native_decide`/`axiom`): `0`.
- Local standalone check on staged bundle: `SYNTAX_AND_JSON_PASS` (`py_checked=48 err=0, json_checked=114 err=0; upstream cold audit receipts all_passed=True.`).
- Lean 4.36.0 / 4.37.1 proofs were previously cold-checked with `lean --trust=0` / `leanchecker -v` in isolated single-core verification runs.

## Reproduction

Inspect the per-round subdirectories included here and run their included verification scripts (Python 3 / C++17 / Lean 4.36.0+ as applicable). No proprietary datasets, internal paths, pre-built binaries, or external API keys are required.
