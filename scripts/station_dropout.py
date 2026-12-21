"""Sensor-outage test: hide the air-quality inputs of k stations for the whole 24 h input window
and score the forecasts, on the test set, for every saved checkpoint and seed.

    python -m scripts.station_dropout

Scenarios: k = 1, 2, 4 stations, chosen
    random   fixed random draw per forecast origin (same draw for every model)
    upwind   the k stations furthest upwind along the city-mean wind at the last input hour
             (origins with city-mean wind < 0.5 m/s fall back to the random draw)
Meteorology of a hidden station stays visible (weather stations are separate instruments).
Errors are reported on the hidden stations (can the network reconstruct them?) and on the
visible stations (does losing a neighbour hurt the rest?), next to the same model with no outage
on the same points.

Writes reports/station_dropout.md, reports/station_dropout.csv, reports/fig_dropout.png
"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch

from src.dataset import AQData
from src.evaluate import ROOT, collect, metrics
from src.train import Runner

REPORTS = ROOT / "reports"
HS = (1, 6, 12, 24)
KS = (1, 2, 4)
CONFIGS = {   # label -> (graph, node_drop trained)
    "G0 none": ("G0", False),
    "G1 distance": ("G1", False),
    "G3 advection": ("G3", False),
    "G4 learned": ("G4", False),
    "G1 distance + dropout training": ("G1", True),
    "G3 advection + dropout training": ("G3", True),
    "G4 learned + dropout training": ("G4", True),
}


def model_args(graph):
    return argparse.Namespace(model="dcrnn", graph=graph, wind="realistic", dec_wind=False,
                              no_wind_feat=False, hidden=64, layers=2, K=2)


def drop_tables(data, origins):
    """(selection, k) -> (T, N) bool on the global time axis, defined at each forecast origin."""
    T, N = data.T, data.N
    lat, lon = data.coords[:, 0], data.coords[:, 1]
    xy = np.stack([(lon - lon.mean()) * 111.32 * np.cos(np.radians(lat.mean())),
                   (lat - lat.mean()) * 110.57], -1)                       # km, east / north
    w = data.wind.numpy()
    out = {}
    for k in KS:
        rng = np.random.default_rng(1000 + k)
        rnd = np.zeros((T, N), bool)
        upw = np.zeros((T, N), bool)
        n_fallback = 0
        for t in origins:
            pick = rng.permutation(N)[:k]
            rnd[t, pick] = True
            spd, frm = w[t - 1, :, 0], w[t - 1, :, 1]                      # last input hour
            to = np.radians(frm + 180)
            u, v = (spd * np.sin(to)).mean(), (spd * np.cos(to)).mean()
            if np.hypot(u, v) < 0.5:
                upw[t, pick] = True; n_fallback += 1
            else:
                proj = xy @ np.array([u, v]) / np.hypot(u, v)               # downwind coordinate
                upw[t, np.argsort(proj)[:k]] = True                          # most upwind first
        out[("random", k)] = rnd
        out[("upwind", k)] = upw
        if k == KS[0]:
            print(f"upwind: {n_fallback / len(origins):.0%} of origins calm -> random fallback")
    return out


def main():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    data = AQData()
    ds = data.split("test")
    origins = ds.origins.numpy()
    tables = drop_tables(data, origins)
    rows = []
    for label, (graph, nd) in CONFIGS.items():
        for seed in range(3):
            name = f"DCRNN-{graph}-realistic" + ("-nodedrop" if nd else "")
            ckpt = ROOT / "checkpoints" / f"{name}_seed{seed}.pt"
            if not (ROOT / "runs" / f"{name}_seed{seed}_test.npz").exists():   # training not finished
                print(f"missing finished run {name} seed {seed}, skipped"); continue
            run = Runner(model_args(graph), data, device)
            run.model.load_state_dict(torch.load(ckpt, map_location=device))
            run.model.eval()
            clean = collect(run.predict_ugm3, ds, batch_size=256)
            for (sel, k), D in tables.items():
                Dt = torch.from_numpy(D)
                fc = collect(lambda b: run.predict_ugm3(b, Dt[b["t"].cpu()]), ds, batch_size=256)
                hid = np.broadcast_to(D[fc.t][:, None, :], fc.mask.shape)    # (S, H, N)
                for part, s in [("hidden", hid), ("visible", ~hid)]:
                    m_out, m_cl = metrics(fc, s), metrics(clean, s)
                    for cond, m in [("outage", m_out), ("no outage", m_cl)]:
                        rows.append({"model": label, "seed": seed, "selection": sel, "k": k,
                                     "scored": part, "condition": cond,
                                     **{f"MAE@{h}": m[f"MAE@{h}"] for h in HS}, "MAE_avg": m["MAE_avg"]})
            print(f"done {label} seed {seed}")
    df = pd.DataFrame(rows)
    df.to_csv(REPORTS / "station_dropout.csv", index=False)
    write_report(df)
    plot(df)


def fmt(x):
    return f"{x.mean():.1f}" + (f" ± {x.std(ddof=1):.1f}" if len(x) > 1 else "")


def write_report(df):
    cols = [f"MAE@{h}" for h in HS] + ["MAE_avg"]
    out = ["# Station-outage test (test set)", "",
           "Air-quality inputs of k stations hidden for the whole 24 h input window; meteorology kept.",
           "MAE in µg/m³, mean ± std over 3 seeds. 'no outage' = same model and same points, nothing hidden.",
           "Dropout training: each training window hides 0-4 random stations (uniform).", ""]
    for part in ["hidden", "visible"]:
        out += [f"## Error on the {part} stations, averaged over horizons 1-24", "",
                "| model | " + " | ".join(f"{s} k={k}" for s in ["random", "upwind"] for k in KS) + " |",
                "|---|" + "---|" * (2 * len(KS))]
        for model in df.model.unique():
            cells = []
            for s in ["random", "upwind"]:
                for k in KS:
                    q = df[(df.model == model) & (df.selection == s) & (df.k == k) & (df.scored == part)]
                    o, c = q[q.condition == "outage"].MAE_avg, q[q.condition == "no outage"].MAE_avg
                    cells.append(f"{fmt(o)} ({o.mean() - c.mean():+.1f})")
            out.append(f"| {model} | " + " | ".join(cells) + " |")
        out += ["", "(in brackets: change vs no outage on the same points)", ""]
    for s in ["random", "upwind"]:
        for k in KS:
            out += [f"## Hidden stations by horizon: {s}, k={k}", "",
                    "| model | condition | " + " | ".join(c.replace("MAE@", "h=") for c in cols) + " |",
                    "|---|---|" + "---|" * len(cols)]
            for model in df.model.unique():
                for cond in ["outage", "no outage"]:
                    q = df[(df.model == model) & (df.selection == s) & (df.k == k) &
                           (df.scored == "hidden") & (df.condition == cond)]
                    out.append(f"| {model} | {cond} | " + " | ".join(fmt(q[c]) for c in cols) + " |")
            out.append("")
    (REPORTS / "station_dropout.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out[:30]))


def plot(df):
    colors = {"G0 none": "#f47230", "G1 distance": "#257de0", "G3 advection": "#ec4647", "G4 learned": "#1baa7a",
              "G4 learned + dropout training": "#1baa7a",
              "G1 distance + dropout training": "#257de0", "G3 advection + dropout training": "#ec4647"}
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True)
    for ax, s in zip(axes, ["random", "upwind"]):
        for model, c in colors.items():
            q = df[(df.model == model) & (df.selection == s) & (df.scored == "hidden") & (df.condition == "outage")]
            if not len(q):
                continue
            g = q.groupby("k").MAE_avg
            mu, sd = g.mean(), g.std().fillna(0)
            ax.errorbar(mu.index, mu.values, yerr=sd.values, color=c, capsize=3, marker="o", ms=4,
                        ls="--" if "dropout" in model else "-", label=model)
        ax.set_title(f"{s} stations hidden", fontsize=10)
        ax.set_xlabel("stations hidden (k)"); ax.set_xticks(KS); ax.grid(alpha=0.3)
    axes[0].set_ylabel("MAE on hidden stations (µg/m³)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(REPORTS / "fig_dropout.png", dpi=200)
    print("wrote reports/station_dropout.md, .csv, fig_dropout.png")


if __name__ == "__main__":
    main()
