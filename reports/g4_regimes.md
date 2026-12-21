> Superseded by `dm_tests.md` and `regimes.md`, which analyse all models together (Holm over 132 tests).
> Kept as the record of the first G4 run.

# Test MAE by regime and horizon

Note: G4 analysis only. Models: G1, G2 (retrained locally with seeds 0-2; test MAE matches the
rows in results.md), G4 and G4-nowind. Holm correction is over the tests in this file only, so it is
a separate family from reports/dm_tests.md.

µg/m³, observed targets only; mean ± std over seeds (n = seeds). Regimes are defined on the
target hour: episode PM2.5 > 150; onset = rise > 75 in 6 h; 12 h after a > 90° wind shift
(non-calm, 3 h mean wind). Seed counts: G1 distance 3, G2 prevailing 3, G4 learned 3, G4 learned no wind 3

## All (100% of scored points)

| model | n | h=1 | h=6 | h=12 | h=24 | avg 1-24 |
|---|---|---|---|---|---|---|
| G1 distance | 3 | 11.5 ± 0.2 | 35.6 ± 0.7 | 49.8 ± 1.3 | 62.4 ± 0.4 | 46.0 ± 0.9 |
| G2 prevailing | 3 | 11.7 ± 0.7 | 34.5 ± 0.5 | 48.3 ± 0.4 | 60.9 ± 0.6 | 44.7 ± 0.4 |
| G4 learned | 3 | 11.9 ± 0.3 | 32.9 ± 0.6 | 47.0 ± 0.8 | 60.2 ± 0.8 | 43.6 ± 0.6 |
| G4 learned no wind | 3 | 11.5 ± 0.3 | 33.0 ± 0.6 | 47.7 ± 0.6 | 60.8 ± 1.0 | 44.1 ± 0.7 |

## Episode (>150) (22% of scored points)

| model | n | h=1 | h=6 | h=12 | h=24 | avg 1-24 |
|---|---|---|---|---|---|---|
| G1 distance | 3 | 20.8 ± 1.0 | 69.9 ± 6.5 | 99.5 ± 12.1 | 123.6 ± 11.8 | 91.0 ± 9.5 |
| G2 prevailing | 3 | 20.2 ± 0.5 | 67.4 ± 4.4 | 93.4 ± 7.3 | 117.5 ± 7.3 | 86.0 ± 5.6 |
| G4 learned | 3 | 21.5 ± 0.4 | 67.5 ± 6.6 | 93.6 ± 12.5 | 120.8 ± 13.4 | 87.1 ± 10.4 |
| G4 learned no wind | 3 | 21.7 ± 0.3 | 71.6 ± 2.6 | 99.4 ± 1.7 | 120.1 ± 8.3 | 90.1 ± 2.5 |

## Onset (+75 in 6 h) (6% of scored points)

| model | n | h=1 | h=6 | h=12 | h=24 | avg 1-24 |
|---|---|---|---|---|---|---|
| G1 distance | 3 | 28.0 ± 0.9 | 127.2 ± 9.7 | 148.7 ± 14.7 | 156.6 ± 8.8 | 131.7 ± 10.8 |
| G2 prevailing | 3 | 28.3 ± 0.2 | 123.8 ± 6.5 | 143.5 ± 10.8 | 152.9 ± 3.8 | 127.6 ± 6.4 |
| G4 learned | 3 | 32.0 ± 1.9 | 127.4 ± 9.8 | 145.4 ± 14.8 | 154.9 ± 9.2 | 129.7 ± 10.5 |
| G4 learned no wind | 3 | 31.1 ± 1.1 | 128.7 ± 4.2 | 144.7 ± 3.7 | 154.0 ± 9.2 | 128.9 ± 0.4 |

## 12 h after wind shift (26% of scored points)

| model | n | h=1 | h=6 | h=12 | h=24 | avg 1-24 |
|---|---|---|---|---|---|---|
| G1 distance | 3 | 11.4 ± 0.1 | 35.2 ± 0.5 | 47.4 ± 0.4 | 54.2 ± 0.3 | 42.4 ± 0.5 |
| G2 prevailing | 3 | 11.6 ± 0.7 | 33.9 ± 0.3 | 45.9 ± 0.6 | 53.0 ± 0.9 | 41.2 ± 0.4 |
| G4 learned | 3 | 11.6 ± 0.3 | 32.7 ± 0.3 | 45.4 ± 0.4 | 51.5 ± 0.8 | 40.3 ± 0.5 |
| G4 learned no wind | 3 | 11.4 ± 0.1 | 32.6 ± 0.5 | 45.5 ± 1.0 | 51.1 ± 1.4 | 40.3 ± 0.9 |
