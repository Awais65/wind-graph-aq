"""Learning-rate sensitivity: G0-G4 (realistic) trained at 1e-4 instead of 1e-3, 3 seeds each.

    python -m scripts.lr_check          # needs the lr1e-4 runs in runs/ -> reports/lr_check.md

The Holm correction here covers only the tests in this file; the main tests are unchanged.
"""
from scripts.final_analysis import HS, REPORTS, RUNS, fmt, load
from src.evaluate import Forecasts, dm_test_seeds, holm, metrics
from src.regimes import regime_arrays, select

GRAPHS = ["G0", "G1", "G2", "G3", "G4"]
SUFFIX = {"1e-3 (main)": "", "1e-4": "-lr1e-4"}


def main():
    fc = {(lr, g): load(f"DCRNN-{g}-realistic{s}") for lr, s in SUFFIX.items() for g in GRAPHS}
    epi = select(fc[("1e-4", "G0")][0], regime_arrays()["Episode (>150)"])
    out = ["# Learning-rate check", "", "Test MAE in µg/m³, mean ± std over seeds.", "",
           "| lr | graph | n | " + " | ".join(f"h={h}" for h in HS) + " | avg 1-24 | episodes avg | val avg |",
           "|---|---|---|" + "---|" * (len(HS) + 3)]
    for (lr, g), fs in fc.items():
        ms, me = [metrics(f) for f in fs], [metrics(f, epi)["MAE_avg"] for f in fs]
        val = [metrics(Forecasts.load(RUNS / f"DCRNN-{g}-realistic{SUFFIX[lr]}_seed{s}_val.npz"))["MAE_avg"] for s in range(3)]
        out.append(f"| {lr} | {g} | {len(fs)} | " + " | ".join(fmt([m[f"MAE@{h}"] for m in ms]) for h in HS)
                   + f" | {fmt([m['MAE_avg'] for m in ms])} | {fmt(me)} | {fmt(val)} |")
    rows = [(g, b, h, *dm_test_seeds(fc[("1e-4", g)], fc[("1e-4", b)], h))
            for g, b in [("G1", "G0"), ("G2", "G1"), ("G3", "G1"), ("G4", "G1"), ("G4", "G2")] for h in HS]
    adj = holm([r[4] for r in rows])
    out += ["", f"## Diebold-Mariano tests at 1e-4 (Holm over these {len(rows)} tests)", "",
            "| comparison | h | mean diff | p | Holm p |", "|---|---|---|---|---|"]
    out += [f"| {a} vs {b} | {h} | {d:+.2f} | {p:.3g} | {q:.3g}{' *' if q < .05 else ''} |"
            for (a, b, h, _, p, d), q in zip(rows, adj)]
    (REPORTS / "lr_check.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
