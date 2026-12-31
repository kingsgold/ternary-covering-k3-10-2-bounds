#!/bin/sh
set -eu
DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
cd "$DIR"
unset LEAN_NUM_THREADS || true
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MIMALLOC_ARENA_RESERVE=16384 python3 verify_all.py
