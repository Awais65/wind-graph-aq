"""Sliding-window dataset: past L hours at all stations -> next H hours of PM2.5.

Each sample k starts at a forecast origin t (the first forecast hour):
    x       (L, N, F_in)  hours t-L .. t-1, normalised + forward-filled features, plus mask channels
    y       (H, N)        hours t .. t+H-1, RAW PM2.5 in µg/m³ (0 where missing)
    y_mask  (H, N)        True where the PM2.5 target was really observed (score only these)
    wind    (L+H, N, 2)   hours t-L .. t+H-1, [speed m/s, from-direction deg], forward-filled
                          (graph builders use the first L for the encoder and the last H for
                          the oracle decoder; the "realistic" setting must only use wind[:L])
    t       ()            index of the forecast origin in the global time axis (for regime analysis)

Leakage rules:
  * the scaler is fitted on training hours only
  * imputation is past-only (forward fill), so no input value uses a future measurement
  * train windows lie entirely inside the train split (no val hours as input context)
  * val/test windows need all TARGET hours inside the split; inputs may come from earlier
    hours (the test lookback uses the end of the preceding period, as a live forecaster would)
  * targets are never imputed: missing targets are masked out of loss and metrics

Usage:
    from src.dataset import AQData
    data = AQData()                          # loads + preprocesses once
    train_ds = data.split("train")
    loader = torch.utils.data.DataLoader(train_ds, batch_size=64, shuffle=True)
"""
import numpy as np
import torch
from torch.utils.data import Dataset

from src.data import FEATURES, POLLUTANTS, fit_scaler, ffill_past, load_processed, split_index

L_IN, H_OUT = 24, 24
PM = FEATURES.index("PM2.5")
MASK_FEATURES = POLLUTANTS                  # mask channels are added for these (meteorology is ~never missing)


class AQData:
    """Loads and preprocesses the full series once; hands out per-split datasets."""

    def __init__(self, L=L_IN, H=H_OUT):
        self.L, self.H = L, H
        d = load_processed()
        X, wind, self.times = d["X"], d["wind"], d["times"]
        self.stations = list(d["stations"])
        self.coords = d["coords"]
        self.T, self.N, _ = X.shape

        self.train_mask = split_index(self.times, "train")
        self.mu, self.sd = fit_scaler(X, self.train_mask)

        # normalise first (NaN stays NaN), then past-only fill; leading gaps -> 0 = train mean
        Xn, obs = ffill_past((X - self.mu) / self.sd)
        mask_idx = [FEATURES.index(f) for f in MASK_FEATURES]
        inputs = np.concatenate([Xn, obs[..., mask_idx].astype(np.float32)], axis=-1)
        self.input_features = FEATURES + [f"obs_{f}" for f in MASK_FEATURES]

        wind_f, _ = ffill_past(wind)        # leading NaN -> 0 (speed 0 = calm)

        self.x = torch.from_numpy(inputs)                                   # (T, N, F_in)
        self.y = torch.from_numpy(np.nan_to_num(X[..., PM], nan=0.0))       # (T, N) raw µg/m³
        self.y_mask = torch.from_numpy(obs[..., PM])                        # (T, N) bool
        self.wind = torch.from_numpy(wind_f)                                # (T, N, 2)

        # scaler for the target, for models that predict in normalised units
        self.y_mu, self.y_sd = float(self.mu[PM]), float(self.sd[PM])

    @property
    def n_features(self):
        return self.x.shape[-1]

    def origins(self, split):
        """Valid forecast origins t for a split (see leakage rules in the module docstring)."""
        in_split = split_index(self.times, split)
        t = np.arange(self.L, self.T - self.H + 1)
        # all target hours t .. t+H-1 inside the split
        cs = np.concatenate([[0], np.cumsum(in_split)])
        targets_ok = (cs[t + self.H] - cs[t]) == self.H
        if split == "train":
            inputs_ok = (cs[t] - cs[t - self.L]) == self.L    # inputs also inside train
        else:
            inputs_ok = np.ones_like(targets_ok)              # any earlier hours allowed
        return t[targets_ok & inputs_ok]

    def split(self, split, stride=1):
        return AQWindows(self, self.origins(split)[::stride])


class AQWindows(Dataset):
    def __init__(self, data: AQData, origins):
        self.d = data
        self.origins = torch.as_tensor(origins, dtype=torch.long)

    def __len__(self):
        return len(self.origins)

    def __getitem__(self, k):
        t = int(self.origins[k])
        d, L, H = self.d, self.d.L, self.d.H
        return {
            "x": d.x[t - L:t],
            "y": d.y[t:t + H],
            "y_mask": d.y_mask[t:t + H],
            "wind": d.wind[t - L:t + H],
            "t": t,
        }


if __name__ == "__main__":
    data = AQData()
    print(f"input features ({data.n_features}): {data.input_features}")
    for s in ["train", "val", "test"]:
        ds = data.split(s)
        o = ds.origins.numpy()
        b = ds[0]
        print(f"{s:5s}: {len(ds):6d} windows | first origin {data.times[o[0]]} "
              f"last {data.times[o[-1]]} | x{tuple(b['x'].shape)} y{tuple(b['y'].shape)} "
              f"wind{tuple(b['wind'].shape)} | observed targets {ds.d.y_mask[o].float().mean():.1%}")
