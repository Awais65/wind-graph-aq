"""Final analysis from saved test forecasts (runs/*_test.npz), all available seeds.

    python -m scripts.final_analysis

Writes
    reports/regimes.md          MAE by regime x horizon, mean ± std over seeds
    reports/dm_tests.md         seed-averaged Diebold-Mariano tests, Holm-corrected
    reports/fig_regimes.png     MAE vs horizon per regime (band = ± 1 std over seeds)
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.evaluate import ROOT, Forecasts, dm_test_seeds, holm, metrics
from src.regimes import NAMES, regime_arrays, select

RUNS = ROOT / "runs"
REPORTS = ROOT / "reports"
HS = (1, 6, 12, 24)

# label -> run-name prefix ("" seeds = single deterministic baseline)
MODELS = {
    "Persistence": "persistence",
    "MV-GRU": "MVGRU",
    "G0 none": "DCRNN-G0-realistic",
    "G1 distance": "DCRNN-G1-realistic",
    "G2 prevailing": "DCRNN-G2-realistic",
    "G3 advection": "DCRNN-G3-realistic",
    "G3-city": "DCRNN-G3-city-realistic",
    "G1 no wind feat": "DCRNN-G1-realistic-nowindfeat",
    "G3 no wind feat": "DCRNN-G3-realistic-nowindfeat",
    "G4 learned": "DCRNN-G4-realistic",
    "G4 learned no wind": "DCRNN-G4-nowind-realistic",
    "G3 oracle": "DCRNN-G3-oracle",
    "G1 + future wind": "DCRNN-G1-oracle-decwind",
}


def load(prefix):
    single = RUNS / f"{prefix}_test.npz"
    if single.exists():
        return [Forecasts.load(single)]
    return [Forecasts.load(RUNS / f"{prefix}_seed{s}_test.npz") for s in range(3)
            if (RUNS / f"{prefix}_seed{s}_test.npz").exists()]


def fmt(vals):
    vals = np.asarray(vals)
    return f"{vals.mean():.1f}" + (f" ± {vals.std(ddof=1):.1f}" if len(vals) > 1 else "")


def main():
    fc = {k: v for k, v in ((k, load(p)) for k, p in MODELS.items()) if v}
    R = regime_arrays()
    ref = next(iter(fc.values()))[0]
    sels = {r: select(ref, R[r]) for r in NAMES}
    share = {r: 100 * (ref.mask if s is None else ref.mask & s).sum() / ref.mask.sum() for r, s in sels.items()}

    # ---------- regime x horizon tables ----------
    out = ["# Test MAE by regime and horizon", "",
           "µg/m³, observed targets only; mean ± std over seeds (n = seeds). Regimes are defined on the",
           "target hour: episode PM2.5 > 150; onset = rise > 75 in 6 h; 12 h after a > 90° wind shift",
           "(non-calm, 3 h mean wind). Seed counts: " +
           ", ".join(f"{k} {len(v)}" for k, v in fc.items()), ""]
    curves = {}
    for r in NAMES:
        out += [f"## {r} ({share[r]:.0f}% of scored points)", "",
                "| model | n | " + " | ".join(f"h={h}" for h in HS) + " | avg 1-24 |",
                "|---|---|" + "---|" * (len(HS) + 1)]
        for name, fs in fc.items():
            ms = [metrics(f, sels[r]) for f in fs]
            cells = [fmt([m[f"MAE@{h}"] for m in ms]) for h in HS] + [fmt([m["MAE_avg"] for m in ms])]
            out.append(f"| {name} | {len(fs)} | " + " | ".join(cells) + " |")
            curves[(r, name)] = np.array([horizon_curve(f, sels[r]) for f in fs])
        out.append("")
    (REPORTS / "regimes.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))

    # ---------- DM tests ----------
    pairs = [
        ("G1 distance", "G0 none", "does a distance graph help at all"),
        ("G2 prevailing", "G1 distance", "static wind graph vs distance"),
        ("G3 advection", "G1 distance", "dynamic wind edges vs distance (wind also in features)"),
        ("G3-city", "G3 advection", "shared city wind vs per-station wind"),
        ("G1 distance", "G1 no wind feat", "value of wind as node features"),
        ("G3 no wind feat", "G1 no wind feat", "value of wind edges when the edges are the only wind input"),
        ("G4 learned", "G1 distance", "learned wind-aware graph vs distance"),
        ("G4 learned", "G2 prevailing", "learned graph vs best fixed graph"),
        ("G4 learned", "G4 learned no wind", "value of wind inside the learned graph"),
        ("G3 oracle", "G1 distance", "future wind in the edges"),
        ("G1 + future wind", "G3 oracle", "future wind as features vs through edges"),
    ]
    rows = []
    for a, b, why in pairs:
        if a not in fc or b not in fc:
            continue
        for r in ["All", "Episode (>150)", "12 h after wind shift"]:
            for h in HS:
                s, p, md = dm_test_seeds(fc[a], fc[b], h, sels[r])
                rows.append([a, b, why, r, h, s, p, md])
    padj = holm([row[6] for row in rows]) if rows else []
    out = ["# Diebold-Mariano tests (test set)", "",
           "Absolute loss averaged over each configuration's seeds before differencing; Newey-West",
           "variance with h-1 lags and the HLN correction. Negative DM / mean diff = first model better.",
           f"Holm correction over all {len(rows)} tests in this file. * = Holm p < 0.05.", ""]
    for a, b, why in pairs:
        sub = [(row, pa) for row, pa in zip(rows, padj) if row[0] == a and row[1] == b]
        if not sub:
            continue
        out += [f"## {a} vs {b}: {why}", "", "| regime | h | mean diff | DM | p | Holm p |", "|---|---|---|---|---|---|"]
        for row, pa in sub:
            out.append(f"| {row[3]} | {row[4]} | {row[7]:+.2f} | {row[5]:+.2f} | {row[6]:.3g} | "
                       f"{pa:.3g}{' *' if pa < 0.05 else ''} |")
        out.append("")
    (REPORTS / "dm_tests.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))

    # ---------- figure ----------
    style = {"Persistence": ("#8a96a3", "--"), "G0 none": ("#f47230", "-"), "G1 distance": ("#257de0", "-"),
             "G2 prevailing": ("#6a4ce2", "-"), "G3 advection": ("#ec4647", "-"),
             "G4 learned": ("#1baa7a", "-"),
             "G3 oracle": ("#ec4647", ":"), "G1 + future wind": ("#257de0", ":")}
    fig, axes = plt.subplots(2, 2, figsize=(9, 6), sharex=True)
    H = np.arange(1, 25)
    for ax, r in zip(axes.flat, NAMES):
        for name, (c, ls) in style.items():
            if (r, name) not in curves:
                continue
            cv = curves[(r, name)]
            mu = cv.mean(0)
            ax.plot(H, mu, color=c, ls=ls, lw=1.6, label=name)
            if len(cv) > 1:
                sd = cv.std(0, ddof=1)
                ax.fill_between(H, mu - sd, mu + sd, color=c, alpha=0.15, lw=0)
        ax.set_title(f"{r} ({share[r]:.0f}%)", fontsize=10)
        ax.grid(alpha=0.3); ax.set_xlim(1, 24); ax.set_xticks([1, 6, 12, 18, 24])
    for ax in axes[1]:
        ax.set_xlabel("Forecast horizon (h)")
    for ax in axes[:, 0]:
        ax.set_ylabel("Test MAE (µg/m³)")
    axes[0, 0].legend(fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(REPORTS / "fig_regimes.png", dpi=200)
    print("wrote reports/regimes.md, reports/dm_tests.md, reports/fig_regimes.png")


def horizon_curve(f, sel):
    m = f.mask if sel is None else (f.mask & sel)
    return np.where(m, np.abs(f.pred - f.y), 0).sum((0, 2)) / np.maximum(m.sum((0, 2)), 1)


if __name__ == "__main__":
    main()
