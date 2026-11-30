# Results

PM2.5 error in µg/m³ (masked: observed targets only). mean ± std over seeds where several seeds exist.

## val

| model | seeds | MAE@1 | MAE@6 | MAE@12 | MAE@24 | MAE_avg | RMSE@24 |
|---|---|---|---|---|---|---|---|
| persistence | 1 | 10.7 | 34.1 | 46.8 | 61.6 | 44.0 | 106.0 |
| seasonal_naive | 1 | 61.5 | 61.6 | 61.6 | 61.6 | 61.6 | 106.0 |

## test

| model | seeds | MAE@1 | MAE@6 | MAE@12 | MAE@24 | MAE_avg | RMSE@24 |
|---|---|---|---|---|---|---|---|
| persistence | 1 | 11.6 | 38.6 | 54.1 | 71.9 | 50.9 | 105.9 |
| seasonal_naive | 1 | 71.7 | 71.7 | 71.8 | 71.9 | 71.8 | 105.9 |
