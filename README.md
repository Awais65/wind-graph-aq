# Letting the Wind Decide the Graph

Wind-aware spatiotemporal GNNs for multi-station PM2.5 forecasting (AI651 project, Track C1).
This is a controlled study: the forecasting backbone stays fixed and only the station graph changes.

## Setup
Create the virtual environment **outside** any OneDrive or Dropbox folder (it is about 5 GB
with PyTorch, and syncing it breaks it). For example:
```bash
python -m venv C:/Users/<you>/venvs/wind-graph-aq
source C:/Users/<you>/venvs/wind-graph-aq/Scripts/activate    # Git Bash
# PowerShell: C:\Users\<you>\venvs\wind-graph-aq\Scripts\Activate.ps1
pip install -r requirements.txt
pip install torch --index-url https://download.pytorch.org/whl/cu124   # GPU build
bash scripts/download_data.sh
python -m src.data                # -> data/processed/beijing.npz
python -m scripts.eda_check       # -> reports/eda_summary.md
```

## Reproduce the results
```bash
python -m scripts.run_baselines                                  # persistence, seasonal naive
python -m src.train --model mvgru --seed 0                       # graph-free baseline
python -m src.train --graph G1 --seed 0                          # G0, G1, G2, G3, G3-city, G4, G4-nowind
python -m src.train --graph G3 --wind oracle --seed 0            # graph from true future wind
python -m src.train --graph G1 --wind oracle --dec-wind --seed 0 # future wind as decoder input
python -m src.train --graph G1 --no-wind-feat --seed 0           # no wind in the station inputs
python -m src.train --graph G3 --node-drop 4 --seed 0            # station-dropout training
```
Every configuration uses seeds 0, 1 and 2. The queues we ran are `scripts/run_queue.sh`,
`run_queue_step5.sh` and `run_queue_g4.sh` (each takes the Python path as its argument).
Forecasts go to `runs/` and weights to `checkpoints/` (neither is in Git). Then:
```bash
python -m scripts.final_analysis    # reports/regimes.md, dm_tests.md, fig_regimes.png
python -m scripts.station_dropout   # reports/station_dropout.md, .csv, fig_dropout.png
python -m scripts.learned_graph     # reports/learned_graph.md, fig_learned_graph.png
python -m scripts.lr_check          # reports/lr_check.md (needs G0-G4 runs trained with --lr 1e-4)
python -m scripts.report_figures    # reports/fig_gain.png, fig_outage.png, station_groups.md
```
The main table is `reports/results.md`. Settings are the defaults in `src/train.py`.

## Layout
```
src/stations.py                 station list, coordinates, distance/bearing
src/data.py, src/dataset.py     loading, splits, past-only filling, scaling, 24 h windows
src/graphs.py                   G0-G3 and G3-city adjacency builders
src/models/dcrnn.py             DCRNN-style backbone, multivariate GRU
src/models/attention_graph.py   G4 learned graph and its no-wind control
src/train.py                    single entry point for training
src/evaluate.py, src/regimes.py metrics, DM test, Holm correction, regime definitions
scripts/                        data download, EDA, run queues, analysis, figures
reports/                        result tables and figures
```

## Data contract (shared by everyone's code)
- `X[T, N, F]`: raw features, NaN = missing. Node order = `src.stations.STATIONS`.
- `mask[T, N, F]`: True where observed. Loss and metrics only use observed targets.
- `wind[T, N, 2]`: [speed m/s, FROM-direction deg].
- `coords[N, 2]`: lat, lon.
- `A[B, T, N, N]`: adjacency, row i = incoming weights to station i (sources j).

See `WORKPLAN.md` for the task list.
