# Station-outage test (test set)

Air-quality inputs of k stations hidden for the whole 24 h input window; meteorology kept.
MAE in µg/m³, mean ± std over 3 seeds. 'no outage' = same model and same points, nothing hidden.
Dropout training: each training window hides 0-4 random stations (uniform).

## Error on the hidden stations, averaged over horizons 1-24

| model | random k=1 | random k=2 | random k=4 | upwind k=1 | upwind k=2 | upwind k=4 |
|---|---|---|---|---|---|---|
| G0 none | 65.9 ± 1.5 (+20.0) | 66.2 ± 1.5 (+19.9) | 65.9 ± 1.5 (+19.8) | 62.8 ± 1.7 (+21.0) | 63.6 ± 1.7 (+20.5) | 65.0 ± 1.7 (+20.7) |
| G1 distance | 57.3 ± 0.5 (+11.5) | 58.0 ± 0.3 (+11.9) | 58.7 ± 0.3 (+12.7) | 57.1 ± 0.9 (+15.4) | 59.2 ± 1.0 (+16.1) | 61.0 ± 1.1 (+16.9) |
| G3 advection | 57.2 ± 0.4 (+11.7) | 57.9 ± 0.5 (+11.9) | 58.8 ± 0.6 (+13.1) | 58.2 ± 1.8 (+16.5) | 60.5 ± 1.6 (+17.2) | 62.2 ± 1.3 (+18.3) |
| G1 distance + dropout training | 49.0 ± 1.5 (+2.5) | 49.3 ± 1.5 (+2.4) | 49.4 ± 1.3 (+2.6) | 46.3 ± 1.1 (+4.0) | 48.2 ± 1.3 (+4.3) | 49.7 ± 1.2 (+4.7) |
| G3 advection + dropout training | 49.0 ± 1.3 (+3.3) | 48.9 ± 1.2 (+2.8) | 48.7 ± 1.1 (+2.8) | 46.6 ± 1.6 (+4.5) | 48.3 ± 1.1 (+4.7) | 49.1 ± 0.5 (+4.9) |

(in brackets: change vs no outage on the same points)

## Error on the visible stations, averaged over horizons 1-24

| model | random k=1 | random k=2 | random k=4 | upwind k=1 | upwind k=2 | upwind k=4 |
|---|---|---|---|---|---|---|
| G0 none | 46.2 ± 0.8 (+0.0) | 46.1 ± 0.8 (+0.0) | 46.2 ± 0.8 (+0.0) | 46.5 ± 0.8 (+0.0) | 46.7 ± 0.8 (+0.0) | 47.1 ± 0.8 (+0.0) |
| G1 distance | 45.8 ± 0.9 (-0.2) | 45.6 ± 0.8 (-0.4) | 45.6 ± 0.6 (-0.5) | 46.2 ± 0.8 (-0.2) | 46.3 ± 0.8 (-0.3) | 46.6 ± 0.8 (-0.4) |
| G3 advection | 45.8 ± 0.4 (-0.1) | 45.7 ± 0.6 (-0.1) | 45.9 ± 1.0 (+0.0) | 46.5 ± 0.8 (+0.3) | 46.9 ± 1.2 (+0.6) | 47.7 ± 1.3 (+0.9) |
| G1 distance + dropout training | 46.7 ± 1.2 (-0.2) | 46.4 ± 1.2 (-0.4) | 46.1 ± 1.0 (-0.7) | 47.1 ± 1.2 (-0.1) | 47.2 ± 1.2 (-0.2) | 47.4 ± 1.1 (-0.4) |
| G3 advection + dropout training | 45.8 ± 0.8 (-0.2) | 45.5 ± 0.7 (-0.5) | 45.3 ± 0.6 (-0.7) | 46.1 ± 0.7 (-0.3) | 46.0 ± 0.6 (-0.5) | 46.2 ± 0.2 (-0.7) |

(in brackets: change vs no outage on the same points)

## Hidden stations by horizon: random, k=1

| model | condition | h=1 | h=6 | h=12 | h=24 | MAE_avg |
|---|---|---|---|---|---|---|
| G0 none | outage | 70.2 ± 1.0 | 64.6 ± 1.7 | 64.9 ± 2.5 | 68.2 ± 1.1 | 65.9 ± 1.5 |
| G0 none | no outage | 11.3 ± 0.1 | 35.3 ± 0.8 | 49.5 ± 0.8 | 62.2 ± 0.5 | 45.9 ± 0.7 |
| G1 distance | outage | 64.6 ± 1.4 | 48.1 ± 0.9 | 54.8 ± 0.7 | 66.3 ± 0.8 | 57.3 ± 0.5 |
| G1 distance | no outage | 11.3 ± 0.2 | 34.9 ± 0.7 | 49.4 ± 1.3 | 62.4 ± 0.3 | 45.8 ± 0.8 |
| G3 advection | outage | 66.0 ± 2.1 | 48.4 ± 0.6 | 54.3 ± 1.3 | 65.9 ± 0.8 | 57.2 ± 0.4 |
| G3 advection | no outage | 11.5 ± 0.1 | 33.9 ± 0.2 | 49.1 ± 0.3 | 62.5 ± 0.9 | 45.5 ± 0.2 |
| G1 distance + dropout training | outage | 27.3 ± 1.3 | 37.9 ± 1.3 | 51.4 ± 2.1 | 63.8 ± 0.9 | 49.0 ± 1.5 |
| G1 distance + dropout training | no outage | 12.3 ± 1.0 | 35.2 ± 1.1 | 51.0 ± 1.7 | 62.4 ± 0.6 | 46.6 ± 1.2 |
| G3 advection + dropout training | outage | 27.7 ± 0.8 | 36.5 ± 1.1 | 51.1 ± 2.2 | 64.9 ± 1.5 | 49.0 ± 1.3 |
| G3 advection + dropout training | no outage | 13.1 ± 0.6 | 33.3 ± 1.1 | 49.5 ± 1.5 | 62.8 ± 0.8 | 45.7 ± 0.8 |

## Hidden stations by horizon: random, k=2

| model | condition | h=1 | h=6 | h=12 | h=24 | MAE_avg |
|---|---|---|---|---|---|---|
| G0 none | outage | 70.7 ± 1.0 | 65.2 ± 1.6 | 64.9 ± 2.5 | 68.1 ± 1.1 | 66.2 ± 1.5 |
| G0 none | no outage | 11.6 ± 0.0 | 36.5 ± 0.9 | 50.1 ± 0.9 | 62.4 ± 0.7 | 46.4 ± 0.8 |
| G1 distance | outage | 65.6 ± 1.4 | 49.9 ± 1.1 | 55.2 ± 0.6 | 66.6 ± 0.9 | 58.0 ± 0.3 |
| G1 distance | no outage | 11.6 ± 0.2 | 35.8 ± 0.7 | 49.7 ± 1.1 | 62.6 ± 0.4 | 46.2 ± 0.8 |
| G3 advection | outage | 66.9 ± 2.2 | 50.1 ± 0.5 | 54.9 ± 1.4 | 65.4 ± 0.9 | 57.9 ± 0.5 |
| G3 advection | no outage | 11.7 ± 0.1 | 34.9 ± 0.2 | 49.7 ± 0.4 | 62.5 ± 0.8 | 46.0 ± 0.3 |
| G1 distance + dropout training | outage | 27.8 ± 1.5 | 38.5 ± 1.4 | 51.5 ± 2.3 | 64.1 ± 0.9 | 49.3 ± 1.5 |
| G1 distance + dropout training | no outage | 12.6 ± 0.9 | 36.2 ± 1.2 | 51.1 ± 1.7 | 62.7 ± 0.8 | 46.9 ± 1.2 |
| G3 advection + dropout training | outage | 28.6 ± 0.7 | 37.1 ± 0.8 | 51.0 ± 1.9 | 64.2 ± 1.5 | 48.9 ± 1.2 |
| G3 advection + dropout training | no outage | 13.3 ± 0.6 | 34.3 ± 0.9 | 50.0 ± 1.4 | 62.9 ± 0.8 | 46.1 ± 0.8 |

## Hidden stations by horizon: random, k=4

| model | condition | h=1 | h=6 | h=12 | h=24 | MAE_avg |
|---|---|---|---|---|---|---|
| G0 none | outage | 69.7 ± 1.0 | 64.7 ± 1.5 | 65.0 ± 2.5 | 67.9 ± 1.1 | 65.9 ± 1.5 |
| G0 none | no outage | 11.4 ± 0.1 | 36.0 ± 0.8 | 49.9 ± 1.1 | 62.4 ± 0.7 | 46.1 ± 0.8 |
| G1 distance | outage | 65.7 ± 1.3 | 51.8 ± 1.3 | 56.1 ± 0.5 | 66.0 ± 0.5 | 58.7 ± 0.3 |
| G1 distance | no outage | 11.4 ± 0.2 | 35.5 ± 0.8 | 49.8 ± 1.3 | 62.3 ± 0.5 | 45.9 ± 0.9 |
| G3 advection | outage | 66.7 ± 2.2 | 52.2 ± 0.3 | 56.2 ± 1.5 | 65.7 ± 1.1 | 58.8 ± 0.6 |
| G3 advection | no outage | 11.5 ± 0.1 | 34.5 ± 0.2 | 49.7 ± 0.3 | 62.4 ± 0.7 | 45.7 ± 0.2 |
| G1 distance + dropout training | outage | 29.3 ± 1.8 | 39.4 ± 1.3 | 51.3 ± 2.0 | 63.6 ± 0.8 | 49.4 ± 1.3 |
| G1 distance + dropout training | no outage | 12.4 ± 0.9 | 35.9 ± 1.2 | 51.3 ± 1.8 | 62.5 ± 0.8 | 46.8 ± 1.3 |
| G3 advection + dropout training | outage | 29.8 ± 0.8 | 37.5 ± 0.7 | 50.2 ± 1.6 | 63.8 ± 1.4 | 48.7 ± 1.1 |
| G3 advection + dropout training | no outage | 13.1 ± 0.6 | 34.0 ± 1.0 | 50.0 ± 1.5 | 62.7 ± 0.8 | 45.9 ± 0.9 |

## Hidden stations by horizon: upwind, k=1

| model | condition | h=1 | h=6 | h=12 | h=24 | MAE_avg |
|---|---|---|---|---|---|---|
| G0 none | outage | 65.7 ± 0.6 | 62.4 ± 1.7 | 62.0 ± 2.8 | 64.1 ± 1.4 | 62.8 ± 1.7 |
| G0 none | no outage | 10.2 ± 0.1 | 31.5 ± 1.5 | 45.6 ± 1.4 | 56.1 ± 0.8 | 41.8 ± 1.1 |
| G1 distance | outage | 62.4 ± 0.9 | 51.4 ± 1.6 | 54.8 ± 1.3 | 63.5 ± 0.6 | 57.1 ± 0.9 |
| G1 distance | no outage | 10.4 ± 0.2 | 31.0 ± 1.1 | 45.6 ± 1.5 | 56.4 ± 0.4 | 41.8 ± 1.0 |
| G3 advection | outage | 64.0 ± 1.5 | 53.2 ± 1.0 | 55.7 ± 2.6 | 63.8 ± 2.1 | 58.2 ± 1.8 |
| G3 advection | no outage | 10.8 ± 0.2 | 30.8 ± 0.6 | 45.4 ± 0.9 | 56.5 ± 1.0 | 41.7 ± 0.8 |
| G1 distance + dropout training | outage | 28.6 ± 1.2 | 36.6 ± 0.7 | 48.0 ± 1.7 | 59.2 ± 1.4 | 46.3 ± 1.1 |
| G1 distance + dropout training | no outage | 11.4 ± 0.5 | 31.3 ± 1.3 | 46.9 ± 2.0 | 56.4 ± 0.9 | 42.4 ± 1.4 |
| G3 advection + dropout training | outage | 29.3 ± 0.5 | 36.7 ± 0.8 | 47.8 ± 2.2 | 60.3 ± 2.5 | 46.6 ± 1.6 |
| G3 advection + dropout training | no outage | 12.4 ± 0.6 | 30.7 ± 0.9 | 45.7 ± 1.6 | 57.2 ± 1.1 | 42.1 ± 1.0 |

## Hidden stations by horizon: upwind, k=2

| model | condition | h=1 | h=6 | h=12 | h=24 | MAE_avg |
|---|---|---|---|---|---|---|
| G0 none | outage | 66.7 ± 0.7 | 62.9 ± 1.7 | 62.5 ± 2.7 | 64.6 ± 1.3 | 63.6 ± 1.7 |
| G0 none | no outage | 10.4 ± 0.1 | 32.9 ± 1.2 | 47.5 ± 1.2 | 57.1 ± 0.8 | 43.2 ± 1.0 |
| G1 distance | outage | 64.0 ± 0.9 | 54.5 ± 1.7 | 57.1 ± 1.4 | 64.3 ± 0.5 | 59.2 ± 1.0 |
| G1 distance | no outage | 10.6 ± 0.1 | 32.4 ± 1.0 | 47.4 ± 1.5 | 57.2 ± 0.5 | 43.1 ± 1.0 |
| G3 advection | outage | 65.4 ± 1.7 | 56.2 ± 0.9 | 58.4 ± 2.3 | 65.0 ± 2.0 | 60.5 ± 1.6 |
| G3 advection | no outage | 11.0 ± 0.2 | 32.5 ± 0.3 | 47.6 ± 0.6 | 57.6 ± 0.8 | 43.3 ± 0.6 |
| G1 distance + dropout training | outage | 31.9 ± 1.1 | 38.9 ± 0.9 | 49.6 ± 1.9 | 60.0 ± 1.5 | 48.2 ± 1.3 |
| G1 distance + dropout training | no outage | 11.6 ± 0.6 | 32.8 ± 1.3 | 48.8 ± 2.1 | 57.6 ± 1.0 | 43.9 ± 1.5 |
| G3 advection + dropout training | outage | 31.9 ± 0.8 | 38.8 ± 0.7 | 49.3 ± 1.5 | 61.1 ± 2.3 | 48.3 ± 1.1 |
| G3 advection + dropout training | no outage | 12.6 ± 0.6 | 32.2 ± 0.9 | 47.9 ± 1.5 | 58.2 ± 1.1 | 43.6 ± 0.9 |

## Hidden stations by horizon: upwind, k=4

| model | condition | h=1 | h=6 | h=12 | h=24 | MAE_avg |
|---|---|---|---|---|---|---|
| G0 none | outage | 67.5 ± 0.7 | 63.9 ± 1.8 | 64.6 ± 2.7 | 66.3 ± 1.3 | 65.0 ± 1.7 |
| G0 none | no outage | 10.9 ± 0.0 | 34.3 ± 1.1 | 48.7 ± 1.2 | 58.6 ± 0.7 | 44.3 ± 0.9 |
| G1 distance | outage | 65.2 ± 1.0 | 56.7 ± 2.0 | 59.8 ± 1.6 | 65.6 ± 0.4 | 61.0 ± 1.1 |
| G1 distance | no outage | 11.0 ± 0.1 | 33.9 ± 1.0 | 48.6 ± 1.5 | 58.4 ± 0.4 | 44.1 ± 1.0 |
| G3 advection | outage | 66.6 ± 1.8 | 59.1 ± 0.8 | 61.1 ± 2.0 | 65.8 ± 1.8 | 62.2 ± 1.3 |
| G3 advection | no outage | 11.2 ± 0.1 | 33.3 ± 0.2 | 48.2 ± 0.4 | 58.7 ± 0.8 | 44.0 ± 0.4 |
| G1 distance + dropout training | outage | 35.0 ± 1.1 | 41.4 ± 1.3 | 51.2 ± 1.6 | 61.0 ± 1.3 | 49.7 ± 1.2 |
| G1 distance + dropout training | no outage | 12.0 ± 0.6 | 34.2 ± 1.2 | 50.0 ± 2.1 | 58.9 ± 0.7 | 45.0 ± 1.4 |
| G3 advection + dropout training | outage | 34.7 ± 1.5 | 40.7 ± 0.9 | 49.7 ± 0.5 | 61.4 ± 2.0 | 49.1 ± 0.5 |
| G3 advection + dropout training | no outage | 12.9 ± 0.6 | 33.0 ± 0.9 | 48.5 ± 1.5 | 59.1 ± 1.0 | 44.2 ± 0.9 |
