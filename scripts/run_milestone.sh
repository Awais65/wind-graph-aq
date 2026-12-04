#!/usr/bin/env bash
# Dec 5 milestone: G2/G3/G3-city (+ G3 oracle) seed 0, and seeds 1-2 for G0/G1.
# Usage: bash scripts/run_milestone.sh /path/to/python
PY=${1:-python}
mkdir -p logs
run() { echo "=== $(date +%H:%M) $*"; $PY -m src.train "$@" > "logs/$(echo "$*" | tr ' ' '_').log" 2>&1 \
        && grep -E "^(val|test) " "logs/$(echo "$*" | tr ' ' '_').log" || echo "FAILED: $*"; }
run --graph G3 --seed 0
run --graph G3 --wind oracle --seed 0
run --graph G2 --seed 0
run --graph G3-city --seed 0
for s in 1 2; do run --graph G0 --seed $s; run --graph G1 --seed $s; done
echo "=== done $(date +%H:%M)"
