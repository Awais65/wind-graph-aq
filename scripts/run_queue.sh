#!/usr/bin/env bash
# Sequential experiment queue. Waits until no other src.train run is active (so two runs never
# compete for memory), skips configs whose log already has test results, logs to logs/.
# Usage: bash scripts/run_queue.sh /path/to/python
PY=${1:-python}
cd "$(dirname "$0")/.." && mkdir -p logs
busy() { powershell.exe -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -like '*src.train*' }).Count" | tr -d '\r'; }
run() {
  log="logs/$(echo "$*" | tr ' ' '_').log"
  if grep -q "^test " "$log" 2>/dev/null; then echo "skip (done): $*"; return; fi
  while [ "$(busy)" != "0" ]; do sleep 60; done
  echo "=== $(date +%H:%M) $*"
  $PY -m src.train "$@" > "$log" 2>&1 && grep -E "^test " "$log" || echo "FAILED: $*"
}
# 1. the control that tells us whether the oracle gain comes from the graph or from knowing future wind
run --graph G1 --wind oracle --dec-wind --seed 0
# 2. seeds 1-2 for the wind graphs
for s in 1 2; do
  run --graph G3 --seed $s
  run --graph G3 --wind oracle --seed $s
  run --graph G2 --seed $s
done
for s in 1 2; do run --graph G1 --wind oracle --dec-wind --seed $s; done
echo "=== queue done $(date +%H:%M)"
