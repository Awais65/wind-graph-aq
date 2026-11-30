"""Evaluate the non-learned baselines on val and test.

Run:  python -m scripts.run_baselines
Writes runs/<model>_<split>.npz, reports/results.csv and reports/results.md.
"""
from src.dataset import AQData
from src.evaluate import ROOT, collect, dm_test, metrics, record
from src.models.baselines import persistence, seasonal_naive

data = AQData()
fcs = {}
for split in ["val", "test"]:
    ds = data.split(split)
    for name, fn in [("persistence", persistence(data)), ("seasonal_naive", seasonal_naive(data))]:
        fc = collect(fn, ds)
        fc.save(ROOT / "runs" / f"{name}_{split}.npz")
        m = metrics(fc)
        record(name, split, m)
        fcs[(name, split)] = fc
        print(f"{split:4s} {name:15s} " + "  ".join(f"{k}={m[k]:.1f}" for k in
                                                   ["MAE@1", "MAE@6", "MAE@12", "MAE@24", "MAE_avg"]))

print("\nDM test, persistence vs seasonal naive (test):")
for h in (1, 6, 12, 24):
    s, p, d = dm_test(fcs[("persistence", "test")], fcs[("seasonal_naive", "test")], h)
    print(f"  h={h:2d}: DM={s:+6.2f}  p={p:.3g}  mean |e| diff={d:+.1f}")
print(f"\nwrote {ROOT / 'reports' / 'results.md'}")
