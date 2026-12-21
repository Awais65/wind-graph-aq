"""Column-width figures for the final report, plus errors by wind-sharing station group.

    python -m scripts.final_analysis && python -m scripts.station_dropout   # first
    python -m scripts.report_figures

Writes reports/fig_gain.png (MAE relative to G1 by horizon), reports/fig_outage.png and
reports/station_groups.md (six stations that share one wind series in test vs the other six).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.final_analysis import MODELS, REPORTS, fmt, horizon_curve, load
from src.evaluate import metrics
from src.regimes import regime_arrays, select
from src.stations import STATIONS

SHARED = ["Aotizhongxin", "Dongsi", "Guanyuan", "Nongzhanguan", "Tiantan", "Wanshouxigong"]
COL = {"G0 none": "#f47230", "G1 distance": "#257de0", "G2 prevailing": "#6a4ce2", "G3 advection": "#ec4647",
       "G4 learned": "#1baa7a", "G4 learned no wind": "#1baa7a", "G3 oracle": "#ec4647", "G1 + future wind": "#257de0"}
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})


def main():
    fc = {k: v for k, v in ((k, load(p)) for k, p in MODELS.items()) if v}
    R = regime_arrays()
    H = np.arange(1, 25)
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.5))
    for ax, r, title in zip(axes, ["All", "Episode (>150)"], ["All test hours", "Episodes (PM2.5 > 150)"]):
        sel = select(fc["G1 distance"][0], R[r])
        base = np.mean([horizon_curve(f, sel) for f in fc["G1 distance"]], 0)
        ax.axhline(0, color="#257de0", lw=1.4, label="G1 distance (reference)")
        for m, ls in [("G0 none", "-"), ("G2 prevailing", "-"), ("G3 advection", "-"), ("G4 learned", "-"),
                      ("G4 learned no wind", "--"), ("G3 oracle", ":"), ("G1 + future wind", ":")]:
            if m in fc:
                ax.plot(H, np.mean([horizon_curve(f, sel) for f in fc[m]], 0) - base, color=COL[m], ls=ls, lw=1.4, label=m)
        ax.set_title(title, fontsize=8); ax.set_xlabel("Forecast horizon (h)"); ax.set_xticks([1, 6, 12, 18, 24]); ax.grid(alpha=.25)
    axes[0].set_ylabel("MAE minus G1 (µg/m³)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, .15, 1, 1)); fig.savefig(REPORTS / "fig_gain.png", dpi=300)

    df = pd.read_csv(REPORTS / "station_dropout.csv")
    df = df[(df.scored == "hidden") & (df.condition == "outage")]
    fig, axes = plt.subplots(1, 2, figsize=(3.5, 2.5), sharey=True)
    for ax, s in zip(axes, ["random", "upwind"]):
        for m in df.model.unique():
            g = df[(df.model == m) & (df.selection == s)].groupby("k").MAE_avg
            drop = "dropout" in m
            ax.errorbar(g.mean().index, g.mean(), yerr=g.std(), color=COL[m.split(" + ")[0]], ls="--" if drop else "-",
                        marker="s" if drop else "o", ms=3, lw=1.2, capsize=2,
                        label=m.replace(" + dropout training", " (dropout-tr.)"))
        ax.set_title(f"{s} stations hidden", fontsize=7.5); ax.set_xticks([1, 2, 4]); ax.set_xlabel("stations hidden"); ax.grid(alpha=.25)
    axes[0].set_ylabel("MAE, hidden stations")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, fontsize=6, frameon=False)
    fig.tight_layout(rect=(0, .24, 1, 1)); fig.savefig(REPORTS / "fig_outage.png", dpi=300)

    shared = np.array([s in SHARED for s in STATIONS])
    out = ["# Test MAE by wind-sharing group", "", "Six stations share one wind series in the test period; the other six do not "
           "share with them. Mean ± std over seeds, µg/m³.", "",
           "| model | shared, avg 1-24 | shared, 24 h | other six, avg 1-24 | other six, 24 h |", "|---|---|---|---|---|"]
    for m, fs in fc.items():
        c = []
        for g in (shared, ~shared):
            ms = [metrics(f, np.broadcast_to(g, f.mask.shape)) for f in fs]
            c += [fmt([x["MAE_avg"] for x in ms]), fmt([x["MAE@24"] for x in ms])]
        out.append(f"| {m} | " + " | ".join(c) + " |")
    (REPORTS / "station_groups.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
