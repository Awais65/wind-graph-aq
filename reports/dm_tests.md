# Diebold-Mariano tests (test set)

Absolute loss averaged over each configuration's seeds before differencing; Newey-West
variance with h-1 lags and the HLN correction. Negative DM / mean diff = first model better.
Holm correction over all 96 tests in this file. * = Holm p < 0.05.

## G1 distance vs G0 none: does a distance graph help at all

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | -0.07 | -1.87 | 0.0619 | 1 |
| All | 6 | -0.60 | -3.67 | 0.000242 | 0.0157 * |
| All | 12 | -0.10 | -0.34 | 0.737 | 1 |
| All | 24 | +0.21 | +0.47 | 0.641 | 1 |
| Episode (>150) | 1 | -0.14 | -1.14 | 0.254 | 1 |
| Episode (>150) | 6 | -2.46 | -5.00 | 6.6e-07 | 5.55e-05 * |
| Episode (>150) | 12 | -2.26 | -2.70 | 0.00694 | 0.34 |
| Episode (>150) | 24 | -3.69 | -3.54 | 0.000416 | 0.0266 * |
| 12 h after wind shift | 1 | +0.12 | +1.74 | 0.0815 | 1 |
| 12 h after wind shift | 6 | -0.25 | -0.78 | 0.435 | 1 |
| 12 h after wind shift | 12 | -0.42 | -0.97 | 0.334 | 1 |
| 12 h after wind shift | 24 | -0.69 | -1.07 | 0.283 | 1 |

## G2 prevailing vs G1 distance: static wind graph vs distance

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | +0.32 | +9.88 | 9.27e-23 | 8.8e-21 * |
| All | 6 | -1.11 | -5.13 | 3.07e-07 | 2.64e-05 * |
| All | 12 | -1.46 | -4.29 | 1.82e-05 | 0.00133 * |
| All | 24 | -1.51 | -3.43 | 0.000606 | 0.0375 * |
| Episode (>150) | 1 | -0.13 | -0.86 | 0.391 | 1 |
| Episode (>150) | 6 | -2.26 | -4.08 | 4.71e-05 | 0.00339 * |
| Episode (>150) | 12 | -4.57 | -4.78 | 1.94e-06 | 0.000157 * |
| Episode (>150) | 24 | -3.78 | -3.82 | 0.000141 | 0.00948 * |
| 12 h after wind shift | 1 | +0.49 | +7.03 | 2.53e-12 | 2.3e-10 * |
| 12 h after wind shift | 6 | -1.02 | -2.79 | 0.00534 | 0.267 |
| 12 h after wind shift | 12 | -1.45 | -2.25 | 0.0243 | 1 |
| 12 h after wind shift | 24 | -1.20 | -1.28 | 0.199 | 1 |

## G3 advection vs G1 distance: dynamic wind edges vs distance (wind also in features)

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | +0.15 | +3.29 | 0.00103 | 0.0594 |
| All | 6 | -0.92 | -3.10 | 0.00193 | 0.106 |
| All | 12 | -0.11 | -0.23 | 0.815 | 1 |
| All | 24 | +0.00 | +0.00 | 0.997 | 1 |
| Episode (>150) | 1 | +0.73 | +3.70 | 0.000223 | 0.0147 * |
| Episode (>150) | 6 | +0.02 | +0.03 | 0.978 | 1 |
| Episode (>150) | 12 | +3.62 | +3.20 | 0.0014 | 0.0786 |
| Episode (>150) | 24 | +9.11 | +7.19 | 1.05e-12 | 9.62e-11 * |
| 12 h after wind shift | 1 | +0.13 | +1.76 | 0.0777 | 1 |
| 12 h after wind shift | 6 | -1.32 | -3.34 | 0.000859 | 0.0515 |
| 12 h after wind shift | 12 | -0.97 | -1.47 | 0.141 | 1 |
| 12 h after wind shift | 24 | -0.23 | -0.27 | 0.784 | 1 |

## G3-city vs G3 advection: shared city wind vs per-station wind

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | +0.10 | +3.01 | 0.00267 | 0.14 |
| All | 6 | -0.28 | -1.25 | 0.213 | 1 |
| All | 12 | -0.12 | -0.29 | 0.772 | 1 |
| All | 24 | +0.23 | +0.43 | 0.668 | 1 |
| Episode (>150) | 1 | -0.11 | -0.95 | 0.344 | 1 |
| Episode (>150) | 6 | +0.22 | +0.38 | 0.702 | 1 |
| Episode (>150) | 12 | -2.90 | -2.65 | 0.00809 | 0.388 |
| Episode (>150) | 24 | -5.70 | -4.90 | 1.08e-06 | 8.93e-05 * |
| 12 h after wind shift | 1 | +0.01 | +0.14 | 0.887 | 1 |
| 12 h after wind shift | 6 | -0.06 | -0.22 | 0.825 | 1 |
| 12 h after wind shift | 12 | +0.12 | +0.26 | 0.795 | 1 |
| 12 h after wind shift | 24 | +0.59 | +1.07 | 0.285 | 1 |

## G1 distance vs G1 no wind feat: value of wind as node features

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | -0.18 | -4.68 | 2.9e-06 | 0.000226 * |
| All | 6 | -0.64 | -2.37 | 0.018 | 0.808 |
| All | 12 | -1.24 | -2.41 | 0.0159 | 0.749 |
| All | 24 | -1.46 | -2.11 | 0.0347 | 1 |
| Episode (>150) | 1 | -0.54 | -4.78 | 1.94e-06 | 0.000157 * |
| Episode (>150) | 6 | -1.08 | -1.43 | 0.153 | 1 |
| Episode (>150) | 12 | -1.44 | -1.10 | 0.273 | 1 |
| Episode (>150) | 24 | -6.78 | -4.37 | 1.35e-05 | 0.001 * |
| 12 h after wind shift | 1 | -0.22 | -3.47 | 0.00052 | 0.0328 * |
| 12 h after wind shift | 6 | -0.36 | -1.04 | 0.297 | 1 |
| 12 h after wind shift | 12 | -0.97 | -1.71 | 0.0882 | 1 |
| 12 h after wind shift | 24 | -0.05 | -0.07 | 0.948 | 1 |

## G3 no wind feat vs G1 no wind feat: value of wind edges when the edges are the only wind input

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | -0.54 | -11.96 | 1.93e-32 | 1.86e-30 * |
| All | 6 | -2.14 | -5.53 | 3.39e-08 | 2.95e-06 * |
| All | 12 | -0.95 | -1.87 | 0.0618 | 1 |
| All | 24 | -0.99 | -1.55 | 0.121 | 1 |
| Episode (>150) | 1 | +0.10 | +0.50 | 0.615 | 1 |
| Episode (>150) | 6 | -2.08 | -1.86 | 0.0637 | 1 |
| Episode (>150) | 12 | +3.23 | +2.41 | 0.016 | 0.749 |
| Episode (>150) | 24 | +1.97 | +1.45 | 0.146 | 1 |
| 12 h after wind shift | 1 | -0.61 | -7.62 | 3.51e-14 | 3.3e-12 * |
| 12 h after wind shift | 6 | -1.46 | -3.40 | 0.000677 | 0.0413 * |
| 12 h after wind shift | 12 | -0.78 | -1.27 | 0.205 | 1 |
| 12 h after wind shift | 24 | +0.40 | +0.62 | 0.534 | 1 |

## G3 oracle vs G1 distance: future wind in the edges

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | +0.45 | +7.48 | 8.92e-14 | 8.3e-12 * |
| All | 6 | -3.43 | -4.85 | 1.26e-06 | 0.000104 * |
| All | 12 | -7.11 | -5.00 | 5.92e-07 | 5.03e-05 * |
| All | 24 | -10.14 | -4.07 | 4.73e-05 | 0.00339 * |
| Episode (>150) | 1 | +1.87 | +6.65 | 4.12e-11 | 3.71e-09 * |
| Episode (>150) | 6 | +5.33 | +3.09 | 0.00202 | 0.109 |
| Episode (>150) | 12 | +4.18 | +1.24 | 0.214 | 1 |
| Episode (>150) | 24 | +2.42 | +0.49 | 0.623 | 1 |
| 12 h after wind shift | 1 | +0.37 | +3.97 | 7.36e-05 | 0.00508 * |
| 12 h after wind shift | 6 | -3.76 | -4.55 | 5.57e-06 | 0.000423 * |
| 12 h after wind shift | 12 | -7.99 | -5.72 | 1.18e-08 | 1.04e-06 * |
| 12 h after wind shift | 24 | -10.69 | -4.49 | 7.46e-06 | 0.00056 * |

## G1 + future wind vs G3 oracle: future wind as features vs through edges

| regime | h | mean diff | DM | p | Holm p |
|---|---|---|---|---|---|
| All | 1 | -0.26 | -3.84 | 0.000126 | 0.00857 * |
| All | 6 | -1.13 | -2.23 | 0.0257 | 1 |
| All | 12 | -4.29 | -4.69 | 2.83e-06 | 0.000223 * |
| All | 24 | -10.20 | -6.33 | 2.71e-10 | 2.41e-08 * |
| Episode (>150) | 1 | -0.80 | -2.86 | 0.00436 | 0.222 |
| Episode (>150) | 6 | -2.32 | -1.45 | 0.147 | 1 |
| Episode (>150) | 12 | -9.18 | -3.32 | 0.000939 | 0.0554 |
| Episode (>150) | 24 | -18.33 | -4.06 | 5.23e-05 | 0.00366 * |
| 12 h after wind shift | 1 | -0.30 | -3.29 | 0.00102 | 0.0594 |
| 12 h after wind shift | 6 | -0.65 | -1.01 | 0.311 | 1 |
| 12 h after wind shift | 12 | -3.18 | -3.01 | 0.00264 | 0.14 |
| 12 h after wind shift | 24 | -8.41 | -4.66 | 3.26e-06 | 0.000251 * |
