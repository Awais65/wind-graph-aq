# Letting the Wind Decide the Graph

Wind-aware spatiotemporal GNNs for multi-station PM2.5 forecasting (AI651 project, Track C1).
This is a controlled study: the forecasting backbone stays fixed and only the station graph changes.

## Setup
```bash
python -m venv .venv
.venv/Scripts/activate            # Windows (Git Bash: source .venv/Scripts/activate)
pip install -r requirements.txt
pip install torch --index-url https://download.pytorch.org/whl/cu124   # GPU build
bash scripts/download_data.sh
python -m src.data                # -> data/processed/beijing.npz
python -m scripts.eda_check       # -> reports/eda_summary.md
```

## Layout
```
src/stations.py    station list, coordinates, distance/bearing
src/data.py        loading, splits, past-only imputation, scaling
src/graphs.py      G0-G4 adjacency builders            (TODO)
src/models/        baselines, DCRNN-style backbone    (TODO)
src/train.py       single entry point                  (TODO)
src/evaluate.py    metrics, regimes, DM test           (TODO)
scripts/           data download, EDA, experiment runners
configs/           one YAML file per experiment
reports/           EDA output, result tables, figures
```

## Data contract (shared by everyone's code)
- `X[T, N, F]`: raw features, NaN = missing. Node order = `src.stations.STATIONS`.
- `mask[T, N, F]`: True where observed. Loss and metrics only use observed targets.
- `wind[T, N, 2]`: [speed m/s, FROM-direction deg].
- `coords[N, 2]`: lat, lon.
- `A[B, T, N, N]`: adjacency, row i = incoming weights to station i (sources j).

See `WORKPLAN.md` for the task list.
