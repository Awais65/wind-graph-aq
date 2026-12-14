"""Evaluation: collect forecasts, masked metrics per horizon, Diebold-Mariano test, results table.

Every model is evaluated the same way:
    fc = collect(predict_fn, dataset)          # predict_fn(batch) -> (B, H, N) in µg/m³
    fc.save("runs/G1_seed0_test.npz")
    m = metrics(fc)                            # MAE/RMSE per horizon + averages
    record("G1", "test", m, seed=0)            # appends reports/results.csv, rewrites results.md

Only really observed targets are scored (y_mask). Errors are in µg/m³ (unscaled).
"""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy import stats
from torch.utils.data import DataLoader

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
HORIZONS = (1, 6, 12, 24)


@dataclass
class Forecasts:
    pred: np.ndarray     # (S, H, N) µg/m³
    y: np.ndarray        # (S, H, N) µg/m³ (0 where missing)
    mask: np.ndarray     # (S, H, N) bool, True = observed target
    t: np.ndarray        # (S,) forecast-origin index on the global time axis

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(path, pred=self.pred, y=self.y, mask=self.mask, t=self.t)

    @classmethod
    def load(cls, path):
        z = np.load(path)
        return cls(z["pred"], z["y"], z["mask"], z["t"])


@torch.no_grad()
def collect(predict_fn, dataset, batch_size=512, device="cpu"):
    """Run predict_fn over a dataset (in time order) and gather everything needed for scoring."""
    P, Y, M, T = [], [], [], []
    for b in DataLoader(dataset, batch_size=batch_size, shuffle=False):
        b = {k: (v.to(device) if torch.is_tensor(v) else v) for k, v in b.items()}
        p = predict_fn(b)
        assert p.shape == b["y"].shape, f"prediction {tuple(p.shape)} != target {tuple(b['y'].shape)}"
        P.append(p.float().cpu().numpy()); Y.append(b["y"].cpu().numpy())
        M.append(b["y_mask"].cpu().numpy()); T.append(b["t"].cpu().numpy())
    return Forecasts(np.concatenate(P), np.concatenate(Y), np.concatenate(M), np.concatenate(T))


def metrics(fc: Forecasts, select=None):
    """Masked MAE/RMSE per horizon. `select` (S, H, N) bool narrows the scored points
    (e.g. episode hours only for regime analysis)."""
    m = fc.mask if select is None else (fc.mask & select)
    err = fc.pred - fc.y
    n = m.sum(axis=(0, 2))                                       # per horizon
    mae_h = np.where(m, np.abs(err), 0).sum(axis=(0, 2)) / np.maximum(n, 1)
    rmse_h = np.sqrt(np.where(m, err ** 2, 0).sum(axis=(0, 2)) / np.maximum(n, 1))
    out = {f"MAE@{h}": mae_h[h - 1] for h in HORIZONS}
    out.update({f"RMSE@{h}": rmse_h[h - 1] for h in HORIZONS})
    out["MAE_avg"] = np.where(m, np.abs(err), 0).sum() / max(m.sum(), 1)
    out["RMSE_avg"] = np.sqrt(np.where(m, err ** 2, 0).sum() / max(m.sum(), 1))
    out["n_points"] = int(m.sum())
    return out


def dm_test(fc_a: Forecasts, fc_b: Forecasts, h, power=1):
    """Diebold-Mariano test of equal accuracy at horizon h (1-based), A vs B.

    Loss differential per forecast origin = mean over observed stations of |e_A|^p - |e_B|^p.
    Overlapping h-step forecasts are autocorrelated, so the variance uses a Newey-West (Bartlett)
    estimator with h-1 lags, plus the Harvey-Leybourne-Newbold small-sample correction.
    Returns (dm_stat, p_value, mean_diff). Negative stat => A is more accurate than B.
    """
    assert np.array_equal(fc_a.t, fc_b.t), "forecasts must cover the same origins"
    k = h - 1
    m = fc_a.mask[:, k] & fc_b.mask[:, k]                       # (S, N)
    la = np.abs(fc_a.pred[:, k] - fc_a.y[:, k]) ** power
    lb = np.abs(fc_b.pred[:, k] - fc_b.y[:, k]) ** power
    cnt = m.sum(1)
    keep = cnt > 0
    d = (np.where(m, la - lb, 0).sum(1)[keep] / cnt[keep])     # one value per origin
    T = len(d)
    dc = d - d.mean()
    var = dc @ dc / T
    for lag in range(1, h):                                     # Bartlett-weighted autocovariances
        var += 2 * (1 - lag / h) * (dc[lag:] @ dc[:-lag]) / T
    dm = d.mean() / np.sqrt(max(var, 1e-12) / T)
    hln = np.sqrt((T + 1 - 2 * h + h * (h - 1) / T) / T)
    dm *= hln
    p = 2 * stats.t.sf(abs(dm), df=T - 1)
    return float(dm), float(p), float(d.mean())


def dm_test_seeds(fcs_a, fcs_b, h, select=None):
    """DM test (absolute loss) between two configurations trained with several seeds.

    The loss of a configuration at each forecast origin is averaged over its seeds first, so the
    test asks whether config A beats config B in expectation over training randomness. `select`
    (S, H, N) bool restricts the scored points (e.g. a regime). Same Newey-West (h-1 lags) and HLN
    correction as dm_test. Returns (dm_stat, p_value, mean_diff); negative => A more accurate.
    """
    k = h - 1
    ref = fcs_a[0]
    for f in list(fcs_a) + list(fcs_b):
        assert np.array_equal(f.t, ref.t), "forecasts must cover the same origins"
    m = ref.mask[:, k] if select is None else (ref.mask[:, k] & select[:, k])     # (S, N)
    la = np.mean([np.abs(f.pred[:, k] - f.y[:, k]) for f in fcs_a], 0)
    lb = np.mean([np.abs(f.pred[:, k] - f.y[:, k]) for f in fcs_b], 0)
    cnt = m.sum(1)
    keep = cnt > 0
    d = np.where(m, la - lb, 0).sum(1)[keep] / cnt[keep]
    T = len(d)
    dc = d - d.mean()
    var = dc @ dc / T
    for lag in range(1, h):
        var += 2 * (1 - lag / h) * (dc[lag:] @ dc[:-lag]) / T
    dm = d.mean() / np.sqrt(max(var, 1e-12) / T)
    dm *= np.sqrt((T + 1 - 2 * h + h * (h - 1) / T) / T)
    p = 2 * stats.t.sf(abs(dm), df=T - 1)
    return float(dm), float(p), float(d.mean())


def holm(pvals):
    """Holm-Bonferroni adjusted p-values (same order as input)."""
    p = np.asarray(pvals, dtype=float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(running, 1.0)
    return adj


def record(model, split, m, seed=None, note=""):
    """Append one result row to reports/results.csv (re-running the same model/split/seed replaces it)
    and regenerate reports/results.md (mean ± std over seeds)."""
    import os, time
    REPORTS.mkdir(exist_ok=True)
    csv = REPORTS / "results.csv"
    lock = REPORTS / ".results.lock"                  # parallel runs must not overwrite each other
    for _ in range(600):
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL); break
        except FileExistsError:
            time.sleep(0.5)
    else:
        fd = None                                       # stale lock (> 5 min): proceed anyway
    try:
        row = {"model": model, "split": split, "seed": -1 if seed is None else seed, "note": note, **m}
        df = pd.read_csv(csv) if csv.exists() else pd.DataFrame()
        if len(df):
            df = df[~((df.model == model) & (df.split == split) & (df.seed == row["seed"]))]
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
        df.to_csv(csv, index=False)
        write_markdown(df)
    finally:
        if fd is not None:
            os.close(fd)
        lock.unlink(missing_ok=True)


def write_markdown(df):
    cols = [f"MAE@{h}" for h in HORIZONS] + ["MAE_avg", "RMSE@24"]
    lines = ["# Results", "", "PM2.5 error in µg/m³ (masked: observed targets only). "
             "mean ± std over seeds where several seeds exist.", ""]
    for split in ["val", "test"]:
        sub = df[df.split == split]
        if not len(sub):
            continue
        g = sub.groupby("model", sort=False)[cols]
        mean, std, n = g.mean(), g.std().fillna(0), g.size()
        lines += [f"## {split}", "", "| model | seeds | " + " | ".join(cols) + " |",
                  "|---|---|" + "---|" * len(cols)]
        for name in mean.index:
            cells = [f"{mean.loc[name, c]:.1f}" + (f" ± {std.loc[name, c]:.1f}" if n[name] > 1 else "")
                     for c in cols]
            lines.append(f"| {name} | {n[name]} | " + " | ".join(cells) + " |")
        lines.append("")
    (REPORTS / "results.md").write_text("\n".join(lines), encoding="utf-8")
