"""Draw G1, G2, G3 and G3-city on the station map for a northerly and a southerly test hour.

Sanity check from WORKPLAN Step 3: G3 arrows must point downwind (north wind -> arrows point south).
Each arrow j -> i is drawn with width proportional to A[i, j]; self-loops and weights < 0.05 are hidden.

Run:  python -m scripts.plot_graphs   (writes reports/graphs_north_south.png)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch

from src.data import split_index
from src.dataset import AQData
from src.graphs import build_graph

ROOT = Path(__file__).resolve().parents[1]
GRAPHS = ["G1", "G2", "G3", "G3-city"]
MIN_W = 0.05


def city_wind(wind):
    """(T, N, 2) -> city-mean speed (T,) and from-direction (T,) in degrees."""
    v, to = wind[..., 0], np.radians(wind[..., 1] + 180.0)
    u, w = (v * np.sin(to)).mean(1), (v * np.cos(to)).mean(1)
    return np.hypot(u, w), (np.degrees(np.arctan2(u, w)) + 180.0) % 360.0


def pick_hour(times, speed, frm, target, test):
    """Strongest test hour whose city-mean wind blows from within 22.5 deg of `target`."""
    diff = np.abs((frm - target + 180.0) % 360.0 - 180.0)
    ok = test & (diff <= 22.5)
    return int(np.flatnonzero(ok)[np.argmax(speed[ok])])


def draw(ax, A, lon, lat, names, title):
    for i in range(len(names)):
        for j in range(len(names)):
            if i != j and A[i, j] >= MIN_W:
                ax.annotate("", xy=(lon[i], lat[i]), xytext=(lon[j], lat[j]),
                            arrowprops=dict(arrowstyle="-|>", color="tab:blue", alpha=0.75,
                                            lw=0.5 + 5 * A[i, j], shrinkA=5, shrinkB=5))
    ax.scatter(lon, lat, s=25, c="k", zorder=3)
    for x, y, n in zip(lon, lat, names):
        ax.text(x + 0.008, y + 0.008, n[:5], fontsize=6.5)
    ax.set_title(title, fontsize=9)
    ax.set_aspect(1 / np.cos(np.radians(lat.mean())))
    ax.tick_params(labelsize=6)


def main():
    data = AQData()
    wind = data.wind.numpy()
    lat, lon = data.coords[:, 0], data.coords[:, 1]
    speed, frm = city_wind(wind)
    test = split_index(data.times, "test")
    hours = {"northerly": pick_hour(data.times, speed, frm, 0.0, test),
             "southerly": pick_hour(data.times, speed, frm, 180.0, test)}
    graphs = {g: build_graph(g, data) for g in GRAPHS}

    fig, axes = plt.subplots(2, len(GRAPHS), figsize=(4 * len(GRAPHS), 8.4), constrained_layout=True)
    for r, (label, t) in enumerate(hours.items()):
        w = torch.from_numpy(wind[t])[None, None]                 # (1, 1, N, 2)
        when = pd.Timestamp(data.times[t]).strftime("%Y-%m-%d %H:00")
        for c, g in enumerate(GRAPHS):
            A = graphs[g](w)[0, 0].numpy()
            draw(axes[r, c], A, lon, lat, data.stations,
                 f"{g}  |  {label} {when}\ncity wind from {frm[t]:.0f}°, {speed[t]:.1f} m/s")
    fig.suptitle(f"Edges j → i with weight ≥ {MIN_W} (width ∝ weight). G1/G2 are static; "
                 "G3/G3-city follow the hour's wind.", fontsize=10)
    out = ROOT / "reports" / "graphs_north_south.png"
    fig.savefig(out, dpi=150)

    # Numeric downwind check: share of G3 edge weight that points downwind (positive projection).
    for label, t in hours.items():
        A = graphs["G3"](torch.from_numpy(wind[t])[None, None])[0, 0].numpy()
        to = np.radians(frm[t] + 180.0)
        dx = (lon[:, None] - lon[None, :]) * np.cos(np.radians(lat.mean()))   # [i, j]: j -> i
        dy = lat[:, None] - lat[None, :]
        down = (dx * np.sin(to) + dy * np.cos(to)) > 0
        off = ~np.eye(len(lat), dtype=bool)
        print(f"{label:9s} {pd.Timestamp(data.times[t])}: city wind from {frm[t]:5.1f}° at "
              f"{speed[t]:.1f} m/s | G3 off-diagonal weight pointing downwind: "
              f"{A[off & down].sum() / A[off].sum():.0%}")
    print(f"saved {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
