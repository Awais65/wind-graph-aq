"""Week-1 sanity checks. Answers the questions that decide the graph design:

1. Missingness per variable / station.
2. Wind diversity: do stations share meteorology?  (decides per-station vs city-mean wind)
3. Calm hours and how calm is encoded.
4. Station geometry: distances and implied transport times.
5. PM2.5 per split and number of episode hours.

Run:  python -m scripts.eda_check   (writes reports/eda_summary.md + figures)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data import FEATURES, SPLITS, load_processed, split_index
from src.stations import STATIONS, distance_bearing

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports"
REP.mkdir(exist_ok=True)

d = load_processed()
times, X, wind = d["times"], d["X"], d["wind"]
N = len(STATIONS)
out = []
p = out.append

# 1. Missingness --------------------------------------------------------------
miss = pd.DataFrame(np.isnan(X).mean(axis=0) * 100, index=STATIONS, columns=FEATURES)
p("## 1. Missing values (% of hours)\n")
p(miss[["PM2.5", "PM10", "NO2", "CO", "O3", "TEMP", "WSPM", "wd_sin"]].round(2).to_markdown())
pm = np.isnan(X[:, :, FEATURES.index("PM2.5")])
runs = []
for n in range(N):
    r = 0
    for v in pm[:, n]:
        if v:
            r += 1
        elif r:
            runs.append(r); r = 0
runs = np.array(runs) if runs else np.array([0])
p(f"\nPM2.5 gaps: {len(runs)} gaps, median {np.median(runs):.0f} h, "
  f"95th pct {np.percentile(runs, 95):.0f} h, max {runs.max()} h\n")

# 2. Wind diversity -------------------------------------------------------------
spd, wd = wind[..., 0], wind[..., 1]
temp = X[:, :, FEATURES.index("TEMP")]


def pair_matrix(fn):
    M = np.full((N, N), np.nan)
    for i in range(N):
        for j in range(N):
            M[i, j] = fn(i, j)
    return M


def same(a, b):
    ok = ~np.isnan(a) & ~np.isnan(b)
    return np.mean(np.isclose(a[ok], b[ok])) * 100


temp_same = pair_matrix(lambda i, j: same(temp[:, i], temp[:, j]))
wd_same = pair_matrix(lambda i, j: same(wd[:, i], wd[:, j]))
spd_corr = pair_matrix(lambda i, j: pd.Series(spd[:, i]).corr(pd.Series(spd[:, j])))

p("\n## 2. Wind diversity\n")
p("Identical TEMP readings (% hours) - near 100% means the same weather station:\n")
p(pd.DataFrame(temp_same, index=STATIONS, columns=[s[:5] for s in STATIONS]).round(0).to_markdown())
p("\nIdentical wind DIRECTION (% hours):\n")
p(pd.DataFrame(wd_same, index=STATIONS, columns=[s[:5] for s in STATIONS]).round(0).to_markdown())
p("\nWind SPEED correlation:\n")
p(pd.DataFrame(spd_corr, index=STATIONS, columns=[s[:5] for s in STATIONS]).round(2).to_markdown())

# group stations whose meteorology is (almost) identical
groups, seen = [], set()
for i in range(N):
    if i in seen:
        continue
    g = [j for j in range(N) if temp_same[i, j] > 95]
    seen.update(g)
    groups.append([STATIONS[j] for j in g])
p(f"\nWeather-station groups (TEMP identical >95% of hours): {len(groups)}")
for g in groups:
    p(f"  - {', '.join(g)}")

# The matched weather station changed in Feb 2015 (Zhang et al. 2017, Table S1), so the
# full-period groups above mix two layouts. Group again within each split, using exact
# wind (speed AND direction) agreement, and measure how much wind is station-specific.
p("\nWind groups per split (speed and direction identical >95% of hours):\n")
rows = []
for s in SPLITS:
    sel = split_index(times, s)
    ws, wds = spd[sel], wd[sel]
    wind_same = pair_matrix(lambda i, j: np.mean(
        np.isclose(ws[:, i], ws[:, j]) & np.isclose(wds[:, i], wds[:, j])
        & ~np.isnan(wds[:, i]) & ~np.isnan(wds[:, j])) * 100)
    sg, seen = [], set()
    for i in range(N):
        if i not in seen:
            g = [j for j in range(N) if wind_same[i, j] > 95]
            seen.update(g)
            sg.append(g)
    to = np.radians(wds + 180.0)
    uv = np.stack([ws * np.sin(to), ws * np.cos(to)], -1)
    resid = uv - np.nanmean(uv, axis=1, keepdims=True)
    rows.append({"split": s, "wind series": len(sg),
                 "largest shared group": ", ".join(STATIONS[j] for j in max(sg, key=len)),
                 "station-specific wind variance %": np.nanvar(resid) / np.nanvar(uv) * 100})
p(pd.DataFrame(rows).set_index("split").round(1).to_markdown())
p("\nTrain mixes both layouts; val and test have the post-Feb-2015 layout only.")

# circular spread of wind direction across stations per hour
rad = np.radians(wd)
R = np.sqrt(np.nanmean(np.sin(rad), 1) ** 2 + np.nanmean(np.cos(rad), 1) ** 2)
p(f"\nPer-hour agreement of wind direction across stations (mean resultant length R, "
  f"1 = all identical): median {np.nanmedian(R):.2f}, 10th pct {np.nanpercentile(R, 10):.2f}")
all_same_dir = np.mean([np.nanmax(wd[t]) == np.nanmin(wd[t]) for t in range(len(wd))]) * 100
p(f"Hours where ALL stations report the same direction sector: {all_same_dir:.1f}%\n")

# 3. Calm --------------------------------------------------------------------
p("## 3. Calm hours\n")
p(f"Wind speed < 0.5 m/s: {np.nanmean(spd < 0.5) * 100:.1f}% of station-hours; "
  f"speed == 0: {np.nanmean(spd == 0) * 100:.2f}%")
p(f"Direction missing: {np.isnan(wd).mean() * 100:.2f}%; of those, speed known and <0.5: "
  f"{np.nanmean(spd[np.isnan(wd)] < 0.5) * 100 if np.isnan(wd).any() else 0:.1f}%")
p(f"Speed distribution (m/s): median {np.nanmedian(spd):.1f}, mean {np.nanmean(spd):.2f}, "
  f"90th pct {np.nanpercentile(spd, 90):.1f}\n")

# 4. Geometry -------------------------------------------------------------------
D, B = distance_bearing()
iu = np.triu_indices(N, 1)
p("## 4. Station geometry\n")
p(f"Pairwise distances (km): min {D[iu].min():.1f}, median {np.median(D[iu]):.1f}, "
  f"max {D[iu].max():.1f}")
med_v = np.nanmedian(spd)
tt = D[iu] / (med_v * 3.6)
p(f"Transport time at median speed {med_v:.1f} m/s: median {np.median(tt):.1f} h; "
  f"pairs under 1 h: {np.mean(tt < 1) * 100:.0f}%, 1-3 h: {np.mean((tt >= 1) & (tt < 3)) * 100:.0f}%, "
  f">3 h: {np.mean(tt >= 3) * 100:.0f}%\n")
p(pd.DataFrame(D, index=STATIONS, columns=[s[:5] for s in STATIONS]).round(0).to_markdown())

# 5. Splits & episodes -----------------------------------------------------------
p("\n## 5. PM2.5 by split\n")
pm25 = X[:, :, FEATURES.index("PM2.5")]
rows = []
for s in SPLITS:
    m = split_index(times, s)
    v = pm25[m]
    rows.append({"split": s, "hours": int(m.sum()), "mean": np.nanmean(v), "median": np.nanmedian(v),
                 "% station-hours >150": np.nanmean(v > 150) * 100,
                 "% station-hours >250": np.nanmean(v > 250) * 100})
p(pd.DataFrame(rows).round(1).to_markdown(index=False))

(REP / "eda_summary.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))

# Figures ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6, 6))
c = d["coords"]
ax.scatter(c[:, 1], c[:, 0])
for n, s in enumerate(STATIONS):
    ax.annotate(s, (c[n, 1], c[n, 0]), fontsize=8)
ax.set_xlabel("lon"); ax.set_ylabel("lat"); ax.set_title("Stations")
fig.savefig(REP / "stations.png", dpi=120, bbox_inches="tight")

fig, ax = plt.subplots(subplot_kw={"projection": "polar"}, figsize=(5, 5))
h = np.histogram(wd[~np.isnan(wd)], bins=np.arange(-11.25, 360, 22.5))[0]
ax.bar(np.radians(np.arange(0, 360, 22.5)), h, width=np.radians(20))
ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
ax.set_title("Wind rose (direction FROM, all stations)")
fig.savefig(REP / "wind_rose.png", dpi=120, bbox_inches="tight")
print(f"\nwrote {REP / 'eda_summary.md'} and figures")
