# Test MAE by wind-sharing group

Six stations share one wind series in the test period; the other six do not share with them. Mean ± std over seeds, µg/m³.

| model | shared, avg 1-24 | shared, 24 h | other six, avg 1-24 | other six, 24 h |
|---|---|---|---|---|
| Persistence | 54.0 | 75.8 | 47.7 | 68.0 |
| MV-GRU | 50.8 ± 1.8 | 68.8 ± 2.2 | 44.3 ± 1.1 | 61.6 ± 1.5 |
| G0 none | 48.8 ± 0.8 | 66.0 ± 0.8 | 43.4 ± 0.8 | 58.4 ± 0.6 |
| G1 distance | 48.8 ± 0.8 | 66.5 ± 0.5 | 43.2 ± 0.9 | 58.3 ± 0.3 |
| G2 prevailing | 47.7 ± 0.1 | 64.7 ± 0.2 | 41.8 ± 0.6 | 57.0 ± 1.0 |
| G3 advection | 49.0 ± 0.2 | 66.7 ± 0.7 | 42.6 ± 0.7 | 58.1 ± 1.0 |
| G3-city | 48.8 ± 0.3 | 66.6 ± 0.8 | 42.7 ± 0.8 | 58.8 ± 1.2 |
| G1 no wind feat | 50.4 ± 1.3 | 68.4 ± 2.3 | 43.7 ± 0.7 | 59.3 ± 1.1 |
| G3 no wind feat | 49.4 ± 0.4 | 67.4 ± 0.5 | 42.5 ± 0.3 | 58.3 ± 0.7 |
| G4 learned | 46.8 ± 1.0 | 64.3 ± 1.0 | 40.4 ± 0.3 | 55.9 ± 0.8 |
| G4 learned no wind | 47.1 ± 0.1 | 64.7 ± 0.8 | 41.0 ± 0.3 | 56.8 ± 1.1 |
| G3 oracle | 42.6 ± 0.3 | 56.5 ± 0.8 | 36.3 ± 0.2 | 47.8 ± 1.4 |
| G1 + future wind | 36.9 ± 0.5 | 43.6 ± 1.8 | 32.8 ± 0.3 | 40.2 ± 2.0 |
