"""Load the UCI Beijing Multi-Site data into dense arrays and save them.

Output (data/processed/beijing.npz):
    times    (T,)        datetime64[h]
    X        (T, N, F)   raw values, NaN where missing (NOT imputed)
    features (F,)        feature names
    stations (N,)
    wind     (T, N, 2)   [speed m/s, from-direction deg], NaN where missing
    coords   (N, 2)      lat, lon

Imputation and normalisation happen later (they depend on the split), via
`ffill_past` and `fit_scaler`.

Run:  python -m src.data
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.stations import STATIONS, WD_DEG, coords_array

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "PRSA_Data_20130301-20170228"
OUT = ROOT / "data" / "processed" / "beijing.npz"

POLLUTANTS = ["PM2.5", "PM10", "SO2", "NO2", "CO", "O3"]
METEO = ["TEMP", "PRES", "DEWP", "RAIN", "WSPM"]
FEATURES = POLLUTANTS + METEO + ["wd_sin", "wd_cos"]
TARGET = "PM2.5"

# Chronological split from the proposal (inclusive date ranges).
SPLITS = {
    "train": [("2013-03-01", "2015-08-31"), ("2016-03-01", "2016-08-31")],
    "val": [("2015-09-01", "2016-02-29")],
    "test": [("2016-09-01", "2017-02-28")],
}


def load_long() -> pd.DataFrame:
    frames = []
    for s in STATIONS:
        f = next(RAW.glob(f"PRSA_Data_{s}_*.csv"))
        df = pd.read_csv(f)
        df["time"] = pd.to_datetime(df[["year", "month", "day", "hour"]])
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def build_arrays(df: pd.DataFrame):
    times = pd.date_range(df["time"].min(), df["time"].max(), freq="h")
    T, N = len(times), len(STATIONS)
    X = np.full((T, N, len(FEATURES)), np.nan, dtype=np.float32)
    wind = np.full((T, N, 2), np.nan, dtype=np.float32)
    for n, s in enumerate(STATIONS):
        d = df[df["station"] == s].set_index("time").reindex(times)
        wd = d["wd"].map(WD_DEG).to_numpy(dtype=float)
        rad = np.radians(wd)
        cols = [d[c].to_numpy(dtype=float) for c in POLLUTANTS + METEO]
        X[:, n, :] = np.stack(cols + [np.sin(rad), np.cos(rad)], axis=-1)
        wind[:, n, 0] = d["WSPM"].to_numpy(dtype=float)
        wind[:, n, 1] = wd
    return times.to_numpy().astype("datetime64[h]"), X, wind


def split_index(times, name):
    """Boolean mask over time steps belonging to a split."""
    t = pd.DatetimeIndex(times)
    m = np.zeros(len(t), dtype=bool)
    for a, b in SPLITS[name]:
        m |= (t >= pd.Timestamp(a)) & (t < pd.Timestamp(b) + pd.Timedelta(days=1))
    return m


def ffill_past(X):
    """Past-only imputation: forward fill along time, then fill any leading gap with 0
    (after normalisation 0 = training mean). Returns (filled, observed_mask)."""
    obs = ~np.isnan(X)
    T, N, F = X.shape
    flat = pd.DataFrame(X.reshape(T, N * F)).ffill().to_numpy()
    filled = flat.reshape(T, N, F)
    filled = np.where(np.isnan(filled), 0.0, filled).astype(np.float32)
    return filled, obs


def fit_scaler(X, train_mask):
    """Per-feature mean/std from training time steps only (pooled over stations)."""
    Xt = X[train_mask]
    mu = np.nanmean(Xt, axis=(0, 1))
    sd = np.nanstd(Xt, axis=(0, 1))
    sd[sd < 1e-6] = 1.0
    return mu.astype(np.float32), sd.astype(np.float32)


def load_processed():
    z = np.load(OUT, allow_pickle=True)
    return {k: z[k] for k in z.files}


if __name__ == "__main__":
    df = load_long()
    times, X, wind = build_arrays(df)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT, times=times, X=X, wind=wind, features=np.array(FEATURES),
                        stations=np.array(STATIONS), coords=coords_array())
    print(f"saved {OUT}  X={X.shape}  times {times[0]} .. {times[-1]}")
    for s in SPLITS:
        print(f"  {s:5s}: {split_index(times, s).sum()} hours")
