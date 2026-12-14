#!/usr/bin/env bash
# Sequential experiment queue. Waits until no other src.train run is active (so two runs never
# compete for memory), skips configs whose log already has test results, logs to logs/.
# Usage: bash scripts/run_queue_step5.sh /path/to/python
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
# Step 5 (TA feedback, Dec 15). 1. station-dropout training for the outage test
for s in 0 1 2; do
  run --graph G1 --node-drop 4 --seed $s
  run --graph G3 --node-drop 4 --seed $s
done
# 2. missing seeds for the shared-wind control
for s in 1 2; do run --graph G3-city --seed $s; done
# 3. wind-free controls: G1 without wind features (does wind help at all?),
#    G3 without wind features (wind enters ONLY through the edges)
for s in 0 1 2; do
  run --graph G1 --no-wind-feat --seed $s
  run --graph G3 --no-wind-feat --seed $s
done
# 4. graph-free baseline seeds
for s in 1 2; do run --model mvgru --seed $s; done
echo "=== queue done $(date +%H:%M)"
