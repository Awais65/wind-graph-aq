## Test MAE (µg/m³) by regime, all horizons pooled, seed 0

| model | All (100%) | Episode (>150) (22%) | Onset (+75 in 6 h) (6%) | 12 h after wind shift (26%) |
|---|---|---|---|---|
| Persistence | 50.9 | 83.4 | 125.3 | 49.0 |
| MV-GRU | 49.2 | 102.3 | 136.8 | 42.5 |
| G0 none | 45.3 | 84.3 | 124.0 | 42.1 |
| G1 distance | 45.1 | 80.0 | 119.3 | 42.1 |
| G2 prevailing | 44.8 | 79.6 | 120.2 | 41.6 |
| G3 advection | 46.0 | 87.9 | 128.8 | 42.6 |
| G3-city | 45.6 | 87.0 | 126.6 | 41.6 |
| G3 oracle | 39.5 | 93.5 | 122.2 | 35.6 |
| G1 + future wind | 34.6 | 82.4 | 112.6 | 32.0 |

## Test MAE at 24 h by regime

| model | All | Episode (>150) | Onset (+75 in 6 h) | 12 h after wind shift |
|---|---|---|---|---|
| Persistence | 71.9 | 111.0 | 143.3 | 65.5 |
| MV-GRU | 67.4 | 129.4 | 158.7 | 55.7 |
| G0 none | 61.6 | 115.9 | 150.5 | 54.4 |
| G1 distance | 62.0 | 110.6 | 147.6 | 54.1 |
| G2 prevailing | 61.4 | 109.4 | 149.5 | 54.1 |
| G3 advection | 63.3 | 125.0 | 161.6 | 55.0 |
| G3-city | 62.8 | 121.5 | 154.3 | 53.6 |
| G3 oracle | 51.1 | 124.8 | 163.2 | 45.1 |
| G1 + future wind | 43.8 | 111.0 | 143.6 | 39.0 |

## Diebold-Mariano tests (test set; negative = first model better)

| comparison | h | DM | p | mean diff |
|---|---|---|---|---|
| G1 distance vs G0 none | 6 | -4.18 | 2.96e-05 | -0.78 |
| G1 distance vs G0 none | 12 | -1.11 | 0.268 | -0.38 |
| G1 distance vs G0 none | 24 | +0.78 | 0.436 | +0.39 |
| G2 prevailing vs G1 distance | 6 | -0.53 | 0.595 | -0.13 |
| G2 prevailing vs G1 distance | 12 | -0.43 | 0.669 | -0.15 |
| G2 prevailing vs G1 distance | 24 | -1.00 | 0.315 | -0.51 |
| G3 advection vs G1 distance | 6 | +0.31 | 0.755 | +0.12 |
| G3 advection vs G1 distance | 12 | +1.74 | 0.0823 | +1.12 |
| G3 advection vs G1 distance | 24 | +1.44 | 0.15 | +1.32 |
| G3-city vs G3 advection | 6 | -0.90 | 0.367 | -0.28 |
| G3-city vs G3 advection | 12 | -0.56 | 0.576 | -0.37 |
| G3-city vs G3 advection | 24 | -0.70 | 0.483 | -0.53 |
| G3 oracle vs G1 distance | 6 | -2.11 | 0.0351 | -2.15 |
| G3 oracle vs G1 distance | 12 | -3.34 | 0.00085 | -5.75 |
| G3 oracle vs G1 distance | 24 | -3.88 | 0.000108 | -10.71 |
| G3 oracle vs G1 + future wind | 6 | +3.41 | 0.000665 | +2.63 |
| G3 oracle vs G1 + future wind | 12 | +4.34 | 1.46e-05 | +5.14 |
| G3 oracle vs G1 + future wind | 24 | +4.35 | 1.39e-05 | +7.37 |