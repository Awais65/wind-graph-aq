# Work plan (Nov 30 to Dec 22)

A = Ahmad, B = Awais. Experiments freeze **Dec 14**. Report and code release **Dec 22**.
Rule: finish each step end to end before adding the next. A small working comparison beats a large unfinished one.

## Step 1: Data and sanity checks (Nov 30 to Dec 1), DONE / in progress
- [x] Repo, environment, data download (`scripts/download_data.sh`)
- [x] `src/data.py`: arrays `X[T,N,F]`, wind, splits, past-only ffill, train-only scaler
- [x] `scripts/eda_check.py`: missingness, wind diversity, calm hours, geometry, episode rates
- [x] **A**: verify station coordinates in `src/stations.py` (all 12 match Tsokov et al. 2022, Table 1)
- [ ] **Both**: read `reports/eda_summary.md` and agree on the graph design (see "Decisions" below)
- [x] Create the private GitHub repo, push, add Ahmad as collaborator

## Step 2: Windows and evaluation harness (Dec 1 to 2), owner B, DONE Nov 30
- [x] `src/dataset.py`: PyTorch Dataset of 24 h input -> 24 h output windows
  - inputs: scaled + forward-filled features plus mask channel(s); outputs: raw PM2.5 targets plus target mask
  - never build a window that crosses a split boundary (train has a gap Aug 2015 -> Mar 2016)
  - the test-period lookback may use the last 24 h of validation data
- [x] `src/evaluate.py`: masked MAE/RMSE at h = 1, 6, 12, 24 and averaged over 1..24, in µg/m³ (unscaled)
- [x] Baselines: persistence, 24 h seasonal naive -> **first numbers in `reports/results.md`**
- [x] Unit check: persistence MAE at h=1 should be small (~10-15 µg/m³) and grow with h

## Step 3: Graph builders (Dec 1 to 3), owner A
`src/graphs.py`, each builder returns `A[T, N, N]` (static graphs are repeated over T):
- [x] G0: identity (no neighbours)
- [x] G1: Gaussian distance kernel, thresholded, symmetric
  (G0/G1 implemented in `src/graphs.py` by B to fix the interface; A adds the rest there)
- [x] G3: advection `ReLU(v_j cos(psi_j - theta_{j->i})) / d_ij`, where psi = from-direction + 180°
  - **always add a self-loop** (avoids all-zero rows; also keeps wind speed meaningful after normalisation)
  - calm (v < 0.5) or missing direction -> small multiple of G1
- [x] G2: mean of G3 over training hours (static, directed)
- [x] G3-city: G3 from city-mean wind (control for shared station wind)
- [x] Plot G1 and G3 for one northerly and one southerly hour on the station map (check that arrows point downwind)
  (`scripts/plot_graphs.py` -> `reports/graphs_north_south.png`; 89% / 100% of G3 neighbour weight points downwind)

## Step 4: Backbone (Dec 2 to 5), owner B
- [x] `src/models/dcrnn.py`: GRU encoder-decoder; graph conv = `sum_k (A^k X) W_k`, K=2, with A per time step `[B,T,N,N]`
  - one operator for every condition; forward diffusion only (no A^T) for directed graphs
  - decoder: autoregressive or direct 24-step head (pick one and keep it fixed)
- [x] `src/train.py --graph G1 --seed 0 --wind realistic`: Adam, masked MAE loss, early stopping on val
- [x] Per-station GRU and multivariate GRU baselines (G0 is effectively the per-station GRU)
- [x] **MILESTONE (Dec 5): table of G0 / G1 / G3 at 1/6/12/24 h, 1 seed** (done with 3 seeds)

## Step 5: Core experiments (Dec 5 to 11), both
TA feedback on the midterm (Aleem, Dec 15): (1) control with wind data but no wind-directed edges;
(2) finish high-pollution, wind-shift and sensor-outage tests, by horizon, over several seeds.
- [x] (1) G1/G0 already get wind as node features = "wind but no wind edges". Added `--no-wind-feat`
  controls (G1 and G3 without wind features) to separate wind-as-features from wind-as-edges.
- [x] G3-city seeds 1-2, MVGRU seeds 1-2 (queued: `scripts/run_queue_step5.sh`)
- [x] A: G4 (GAT with edge features: wind projection, distance, pollutant gap) **plus a no-wind GAT control**
  (`src/models/attention_graph.py`, `--graph G4` / `--graph G4-nowind`, +736 params; queue `scripts/run_queue_g4.sh`;
  learned-vs-physical analysis `scripts/learned_graph.py` -> `reports/learned_graph.md`, `fig_learned_graph.png`)
- [x] A: PM2.5-GNN edge rule: **dropped**, it is identical to G3. Wang et al. (2020) Eq. 5 is
  S = ReLU(|v| cos(alpha) / d) with alpha the angle between source wind and edge direction = our G3 weight;
  the rest of PM2.5-GNN (edge MLP on node states + edge attributes) is a learned graph, covered by G4.
- [x] A: decoder wind: realistic (frozen at t) vs oracle (true future); **control: G1 + future wind as node features**
  (done by B: `DCRNN-G3-oracle`, `DCRNN-G1-oracle-decwind`, 3 seeds)
- [x] B: regime evaluation: episodes (>150), onsets (+75 in 6 h), 12 h after a >90° wind shift (non-calm hours only)
  (`scripts/final_analysis.py` -> `reports/regimes.md`, `fig_regimes.png`, per horizon, all seeds)
- [x] B: station dropout: train with random node masking; test with 1/2/4 stations masked (random vs upwind)
  (`--node-drop 4`, `scripts/station_dropout.py` -> `reports/station_dropout.md`, `fig_dropout.png`)
- [x] B: 3 seeds for every config; DM test (Newey-West, lag h-1) vs G1; Holm correction
  (seed-averaged loss, `reports/dm_tests.md`)

## Step 6: Extended, only if Step 5 is done by Dec 11
- [ ] G3-lag (transport delay per edge), edge ablations (direction / speed / pollutant gap)
- [ ] STGCN on G1/G2; DLinear and/or Informer as graph-free references

## Step 7: Freeze and write (Dec 14 to 22)
- [ ] Dec 14: experiments frozen; all results regenerated from configs
- [ ] Figures: station map with wind rose and learned edges, gain vs horizon, dropout curves, regime table
- [ ] Report, code cleanup, make repo public, Dec 22

## Decisions from the EDA (Nov 30)
- 8 distinct weather sources across 12 stations (Aotizhongxin=Guanyuan, Changping=Dingling,
  Dongsi=Nongzhanguan=Tiantan share meteorology). **Use per-station wind**; no fallback to city-mean needed.
  Per split (Dec 4): the weather station switched in Feb 2015, so val and test have only **6** wind series and
  6 urban stations (Aotizhongxin, Dongsi, Guanyuan, Nongzhanguan, Tiantan, Wanshouxigong) share one. ~35% of
  wind variance is still station-specific. Add **G3-city** (G3 from city-mean wind) as a control.
- Median wind speed is 1.4 m/s, so transport between stations is slow: median ~5.7 h, 65% of pairs > 3 h.
  The transport-delay (G3-lag) and gain-vs-horizon analyses are therefore meaningful.
- Calm (< 0.5 m/s) is 7% of station-hours; missing direction (0.4%) is mostly calm.
- The test winter is dirtier than train (21% of station-hours > 150 vs 13%), so expect larger errors on test.
