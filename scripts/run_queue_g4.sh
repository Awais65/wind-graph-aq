#!/usr/bin/env bash
# G4 (learned attention graph) and its no-wind control, 3 seeds each, run one after another.
# Skips configs whose log already has test results.  Usage: bash scripts/run_queue_g4.sh /path/to/python
PY=${1:-python}
cd "$(dirname "$0")/.." && mkdir -p logs
run() {
  log="logs/$(echo "$*" | tr ' ' '_').log"
  if grep -q "^test " "$log" 2>/dev/null; then echo "skip (done): $*"; return; fi
  echo "=== $(date +%H:%M) $*"
  $PY -u -m src.train "$@" > "$log" 2>&1 && grep -E "^test " "$log" || echo "FAILED: $*"
}
for s in 0 1 2; do
  run --graph G4 --seed $s
  run --graph G4-nowind --seed $s
done
echo "=== queue done $(date +%H:%M)"
