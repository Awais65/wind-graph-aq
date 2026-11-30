# Results

PM2.5 error in µg/m³ (masked: observed targets only). mean ± std over seeds where several seeds exist.

## val

| model | seeds | MAE@1 | MAE@6 | MAE@12 | MAE@24 | MAE_avg | RMSE@24 |
|---|---|---|---|---|---|---|---|
| persistence | 1 | 10.7 | 34.1 | 46.8 | 61.6 | 44.0 | 106.0 |
| seasonal_naive | 1 | 61.5 | 61.6 | 61.6 | 61.6 | 61.6 | 106.0 |
| DCRNN-G0-realistic | 1 | 10.7 | 31.5 | 43.1 | 56.9 | 40.7 | 91.2 |
| DCRNN-G1-realistic | 1 | 10.5 | 30.7 | 42.8 | 56.3 | 40.2 | 91.3 |
| MVGRU | 1 | 10.4 | 35.1 | 47.8 | 61.2 | 44.6 | 97.6 |

## test

| model | seeds | MAE@1 | MAE@6 | MAE@12 | MAE@24 | MAE_avg | RMSE@24 |
|---|---|---|---|---|---|---|---|
| persistence | 1 | 11.6 | 38.6 | 54.1 | 71.9 | 50.9 | 105.9 |
| seasonal_naive | 1 | 71.7 | 71.7 | 71.8 | 71.9 | 71.8 | 105.9 |
| DCRNN-G0-realistic | 1 | 11.5 | 35.6 | 48.7 | 61.6 | 45.3 | 91.3 |
| DCRNN-G1-realistic | 1 | 11.3 | 34.8 | 48.3 | 62.0 | 45.1 | 92.6 |
| MVGRU | 1 | 11.2 | 38.5 | 52.9 | 67.4 | 49.2 | 100.5 |
