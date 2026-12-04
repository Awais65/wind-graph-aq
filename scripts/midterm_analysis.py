"""Mid-project analysis from saved forecasts (runs/*.npz): horizon curves, DM tests, regime MAE.

Run:  python -m scripts.midterm_analysis
Writes reports/fig_horizon.png and reports/midterm_tables.md
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.data import FEATURES, load_processed
from src.evaluate import ROOT, Forecasts, dm_test, metrics

RUNS = ROOT / "runs"
MODELS = {
    "Persistence": "persistence_test",
    "MV-GRU": "MVGRU_seed0_test",
    "G0 none": "DCRNN-G0-realistic_seed0_test",
    "G1 distance": "DCRNN-G1-realistic_seed0_test",
    "G2 prevailing": "DCRNN-G2-realistic_seed0_test",
    "G3 advection": "DCRNN-G3-realistic_seed0_test",
    "G3-city": "DCRNN-G3-city-realistic_seed0_test",
    "G3 oracle": "DCRNN-G3-oracle_seed0_test",
    "G1 + future wind": "DCRNN-G1-oracle-decwind_seed0_test",
}
fc = {k: Forecasts.load(RUNS / f"{v}.npz") for k, v in MODELS.items() if (RUNS / f"{v}.npz").exists()}
out = []

# regimes, defined on the target hour (t + k) at each station, from observed data
d = load_processed()
pm = d["X"][:, :, FEATURES.index("PM2.5")]
spd, frm = d["wind"][..., 0], d["wind"][..., 1]
T = len(pm)
pm6 = np.full_like(pm, np.nan); pm6[6:] = pm[:-6]
onset = (pm - pm6) > 75                                             # rise > 75 within 6 h
# wind shift: 3 h mean wind direction turns > 90 deg vs the previous 3 h, both windows non-calm
to = np.radians(frm + 180)
u, v = np.nan_to_num(spd * np.sin(to)), np.nan_to_num(spd * np.cos(to))
def roll3(a):
    c = np.cumsum(np.vstack([np.zeros((1, a.shape[1])), a]), 0); r = np.full_like(a, np.nan)
    r[2:] = (c[3:] - c[:-3]) / 3; return r
U, V = roll3(u), roll3(v)
Up, Vp = np.full_like(U, np.nan), np.full_like(V, np.nan); Up[3:], Vp[3:] = U[:-3], V[:-3]
ang = np.degrees(np.abs(np.angle((U + 1j * V) * np.conj(Up + 1j * Vp))))
shift_evt = (ang > 90) & (np.hypot(U, V) > 1) & (np.hypot(Up, Vp) > 1)
after_shift = np.zeros_like(shift_evt)
for lag in range(12):                                               # the 12 h after a shift
    after_shift[lag:] |= shift_evt[:T - lag]


def regime_mask(f, R):
    idx = f.t[:, None] + np.arange(f.y.shape[1])[None, :]           # (S, H) target hour
    return R[idx]                                                    # (S, H, N)


ref = next(iter(fc.values()))
regimes = {"All": None, "Episode (>150)": regime_mask(ref, pm > 150),
           "Onset (+75 in 6 h)": regime_mask(ref, onset), "12 h after wind shift": regime_mask(ref, after_shift)}
share = {k: (100 * (ref.mask & m).sum() / ref.mask.sum() if m is not None else 100) for k, m in regimes.items()}

out.append("## Test MAE (µg/m³) by regime, all horizons pooled, seed 0\n")
out.append("| model | " + " | ".join(f"{k} ({share[k]:.0f}%)" for k in regimes) + " |")
out.append("|---|" + "---|" * len(regimes))
for name, f in fc.items():
    out.append(f"| {name} | " + " | ".join(f"{metrics(f, m)['MAE_avg']:.1f}" for m in regimes.values()) + " |")

out.append("\n## Test MAE at 24 h by regime\n")
out.append("| model | " + " | ".join(regimes) + " |")
out.append("|---|" + "---|" * len(regimes))
for name, f in fc.items():
    out.append(f"| {name} | " + " | ".join(f"{metrics(f, m)['MAE@24']:.1f}" for m in regimes.values()) + " |")

out.append("\n## Diebold-Mariano tests (test set; negative = first model better)\n")
out.append("| comparison | h | DM | p | mean diff |")
out.append("|---|---|---|---|---|")
pairs = [("G1 distance", "G0 none"), ("G2 prevailing", "G1 distance"), ("G3 advection", "G1 distance"),
         ("G3-city", "G3 advection"), ("G3 oracle", "G1 distance"), ("G3 oracle", "G1 + future wind")]
for a, b in pairs:
    if a in fc and b in fc:
        for h in (6, 12, 24):
            s, p, md = dm_test(fc[a], fc[b], h)
            out.append(f"| {a} vs {b} | {h} | {s:+.2f} | {p:.3g} | {md:+.2f} |")

(ROOT / "reports" / "midterm_tables.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))

# horizon figure
style = {"Persistence": ("#8a96a3", "--"), "MV-GRU": ("#00b894", "-"), "G0 none": ("#f47230", "-"),
         "G1 distance": ("#257de0", "-"), "G2 prevailing": ("#6a4ce2", "-"), "G3 advection": ("#ec4647", "-"),
         "G3 oracle": ("#ec4647", ":"), "G1 + future wind": ("#257de0", ":")}
fig, ax = plt.subplots(figsize=(6.4, 3.4))
H = np.arange(1, 25)
for name, (c, ls) in style.items():
    if name in fc:
        m = fc[name].mask; e = np.where(m, np.abs(fc[name].pred - fc[name].y), 0).sum((0, 2)) / m.sum((0, 2))
        ax.plot(H, e, color=c, ls=ls, lw=1.8, label=name)
ax.set_xlabel("Forecast horizon (h)"); ax.set_ylabel("Test MAE (µg/m³)"); ax.set_xlim(1, 24); ax.set_ylim(0, 80)
ax.set_xticks([1, 6, 12, 18, 24]); ax.grid(alpha=0.3); ax.legend(fontsize=7, ncol=2, frameon=False)
fig.tight_layout(); fig.savefig(ROOT / "reports" / "fig_horizon.png", dpi=200)
print("wrote reports/fig_horizon.png")
