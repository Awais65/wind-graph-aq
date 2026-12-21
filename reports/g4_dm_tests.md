> Superseded by `dm_tests.md` and `regimes.md`, which analyse all models together (Holm over 132 tests).
> Kept as the record of the first G4 run.

# Diebold-Mariano tests (test set)

Note: G4 analysis only. Models: G1, G2 (retrained locally with seeds 0-2; test MAE matches the
rows in results.md), G4 and G4-nowind. Holm correction is over the tests in this file only, so it is
a separate family from reports/dm_tests.md.

Absolute loss averaged over each configuration's seeds before differencing; Newey-West
variance with h-1 lags and the HLN correction. Negative DM / mean diff = first model better.
Holm correction over all 48 tests in this file. * = Holm p < 0.05.

## G2 prevailing vs G1 distance: static wind graph vs distance

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | +0.24 | +7.43 | 1.35e-13 | 6.2e-12 * |
| All | 6 | -1.08 | -5.06 | 4.37e-07 | 1.79e-05 * |
| All | 12 | -1.44 | -4.17 | 3.17e-05 | 0.00108 * |
| All | 24 | -1.48 | -3.16 | 0.00156 | 0.0406 * |
| Episode (>150) | 1 | -0.23 | -1.57 | 0.117 | 1 |
| Episode (>150) | 6 | -2.17 | -3.92 | 9.2e-05 | 0.00294 * |
| Episode (>150) | 12 | -4.95 | -5.01 | 6.02e-07 | 2.41e-05 * |
| Episode (>150) | 24 | -5.12 | -4.60 | 4.58e-06 | 0.000174 * |
| 12 h after wind shift | 1 | +0.43 | +6.33 | 2.78e-10 | 1.2e-08 * |
| 12 h after wind shift | 6 | -1.00 | -2.73 | 0.00633 | 0.146 |
| 12 h after wind shift | 12 | -1.37 | -2.09 | 0.0365 | 0.693 |
| 12 h after wind shift | 24 | -1.19 | -1.22 | 0.224 | 1 |

## G4 learned vs G1 distance: learned wind-aware graph vs distance

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | +0.42 | +7.14 | 1.05e-12 | 4.74e-11 * |
| All | 6 | -2.70 | -6.56 | 5.84e-11 | 2.57e-09 * |
| All | 12 | -2.77 | -4.44 | 9.26e-06 | 0.000333 * |
| All | 24 | -2.23 | -3.25 | 0.00117 | 0.0328 * |
| Episode (>150) | 1 | +1.25 | +5.18 | 2.53e-07 | 1.06e-05 * |
| Episode (>150) | 6 | -0.51 | -0.46 | 0.644 | 1 |
| Episode (>150) | 12 | -3.38 | -1.83 | 0.0668 | 1 |
| Episode (>150) | 24 | -1.79 | -0.93 | 0.35 | 1 |
| 12 h after wind shift | 1 | +0.29 | +3.20 | 0.00141 | 0.038 * |
| 12 h after wind shift | 6 | -2.30 | -4.58 | 4.8e-06 | 0.000178 * |
| 12 h after wind shift | 12 | -2.84 | -3.53 | 0.000414 | 0.012 * |
| 12 h after wind shift | 24 | -2.83 | -2.41 | 0.0159 | 0.333 |

## G4 learned vs G2 prevailing: learned graph vs best fixed graph

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | +0.18 | +3.69 | 0.000227 | 0.00705 * |
| All | 6 | -1.62 | -4.89 | 1.06e-06 | 4.13e-05 * |
| All | 12 | -1.33 | -2.56 | 0.0106 | 0.233 |
| All | 24 | -0.75 | -1.14 | 0.252 | 1 |
| Episode (>150) | 1 | +1.49 | +7.95 | 3.84e-15 | 1.8e-13 * |
| Episode (>150) | 6 | +1.66 | +1.80 | 0.0713 | 1 |
| Episode (>150) | 12 | +1.57 | +1.03 | 0.302 | 1 |
| Episode (>150) | 24 | +3.33 | +1.74 | 0.0828 | 1 |
| 12 h after wind shift | 1 | -0.14 | -2.08 | 0.038 | 0.693 |
| 12 h after wind shift | 6 | -1.30 | -3.59 | 0.00034 | 0.0102 * |
| 12 h after wind shift | 12 | -1.47 | -2.81 | 0.00492 | 0.118 |
| 12 h after wind shift | 24 | -1.64 | -2.22 | 0.0268 | 0.535 |

## G4 learned vs G4 learned no wind: value of wind inside the learned graph

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | +0.38 | +10.94 | 1.73e-27 | 8.28e-26 * |
| All | 6 | -0.16 | -0.59 | 0.552 | 1 |
| All | 12 | -0.68 | -1.14 | 0.254 | 1 |
| All | 24 | -0.63 | -0.71 | 0.477 | 1 |
| Episode (>150) | 1 | -0.13 | -1.25 | 0.211 | 1 |
| Episode (>150) | 6 | -3.58 | -4.38 | 1.3e-05 | 0.000454 * |
| Episode (>150) | 12 | -5.17 | -2.96 | 0.00309 | 0.0771 |
| Episode (>150) | 24 | +0.41 | +0.17 | 0.863 | 1 |
| 12 h after wind shift | 1 | +0.21 | +4.10 | 4.22e-05 | 0.00139 * |
| 12 h after wind shift | 6 | +0.08 | +0.30 | 0.767 | 1 |
| 12 h after wind shift | 12 | -0.48 | -1.01 | 0.313 | 1 |
| 12 h after wind shift | 24 | -0.40 | -0.54 | 0.588 | 1 |
