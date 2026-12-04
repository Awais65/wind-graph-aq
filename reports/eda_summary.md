## 1. Missing values (% of hours)

|               |   PM2.5 |   PM10 |   NO2 |   CO |   O3 |   TEMP |   WSPM |   wd_sin |
|:--------------|--------:|-------:|------:|-----:|-----:|-------:|-------:|---------:|
| Aotizhongxin  |    2.64 |   2.05 |  2.92 | 5.07 | 4.9  |   0.06 |   0.04 |     0.23 |
| Changping     |    2.21 |   1.66 |  1.9  | 4.34 | 1.72 |   0.15 |   0.12 |     0.4  |
| Dingling      |    2.22 |   1.87 |  3.52 | 5.74 | 3.46 |   0.15 |   0.12 |     0.4  |
| Dongsi        |    2.14 |   1.58 |  4.57 | 9.12 | 1.89 |   0.06 |   0.04 |     0.22 |
| Guanyuan      |    1.76 |   1.22 |  1.88 | 5    | 3.35 |   0.06 |   0.04 |     0.23 |
| Gucheng       |    1.84 |   1.09 |  1.91 | 4    | 2.08 |   0.15 |   0.12 |     0.45 |
| Huairou       |    2.72 |   2.22 |  4.67 | 4.06 | 3.28 |   0.15 |   0.14 |     0.86 |
| Nongzhanguan  |    1.79 |   1.25 |  1.97 | 3.44 | 1.44 |   0.06 |   0.04 |     0.22 |
| Shunyi        |    2.6  |   1.56 |  3.89 | 6.21 | 4.25 |   0.15 |   0.13 |     1.38 |
| Tiantan       |    1.93 |   1.7  |  2.12 | 3.21 | 2.4  |   0.06 |   0.04 |     0.22 |
| Wanliu        |    1.09 |   0.81 |  3.05 | 5.17 | 6.01 |   0.06 |   0.04 |     0.35 |
| Wanshouxigong |    1.98 |   1.38 |  2.15 | 3.7  | 3.07 |   0.05 |   0.04 |     0.23 |

PM2.5 gaps: 2837 gaps, median 1 h, 95th pct 9 h, max 343 h


## 2. Wind diversity

Identical TEMP readings (% hours) - near 100% means the same weather station:

|               |   Aotiz |   Chang |   Dingl |   Dongs |   Guany |   Guche |   Huair |   Nongz |   Shuny |   Tiant |   Wanli |   Wansh |
|:--------------|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|
| Aotizhongxin  |     100 |       5 |       5 |      54 |     100 |       6 |       3 |      54 |       6 |      54 |      53 |      54 |
| Changping     |       5 |     100 |     100 |       5 |       5 |       5 |       3 |       5 |       5 |       5 |       5 |       4 |
| Dingling      |       5 |     100 |     100 |       5 |       5 |       5 |       3 |       5 |       5 |       5 |       5 |       4 |
| Dongsi        |      54 |       5 |       5 |     100 |      54 |       4 |       3 |     100 |       6 |     100 |       7 |      53 |
| Guanyuan      |     100 |       5 |       5 |      54 |     100 |       6 |       3 |      54 |       6 |      54 |      53 |      54 |
| Gucheng       |       6 |       5 |       5 |       4 |       6 |     100 |       2 |       4 |       5 |       4 |       7 |       6 |
| Huairou       |       3 |       3 |       3 |       3 |       3 |       2 |     100 |       3 |       4 |       3 |       3 |       3 |
| Nongzhanguan  |      54 |       5 |       5 |     100 |      54 |       4 |       3 |     100 |       6 |     100 |       7 |      53 |
| Shunyi        |       6 |       5 |       5 |       6 |       6 |       5 |       4 |       6 |     100 |       6 |       5 |       5 |
| Tiantan       |      54 |       5 |       5 |     100 |      54 |       4 |       3 |     100 |       6 |     100 |       7 |      53 |
| Wanliu        |      53 |       5 |       5 |       7 |      53 |       7 |       3 |       7 |       5 |       7 |     100 |       8 |
| Wanshouxigong |      54 |       4 |       4 |      53 |      54 |       6 |       3 |      53 |       5 |      53 |       8 |     100 |

Identical wind DIRECTION (% hours):

|               |   Aotiz |   Chang |   Dingl |   Dongs |   Guany |   Guche |   Huair |   Nongz |   Shuny |   Tiant |   Wanli |   Wansh |
|:--------------|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|
| Aotizhongxin  |     100 |       9 |       9 |      60 |     100 |      15 |      10 |      60 |      15 |      60 |      56 |      59 |
| Changping     |       9 |     100 |     100 |      11 |       9 |      11 |      10 |      11 |      13 |      11 |       7 |      10 |
| Dingling      |       9 |     100 |     100 |      11 |       9 |      11 |      10 |      11 |      13 |      11 |       7 |      10 |
| Dongsi        |      60 |      11 |      11 |     100 |      60 |      15 |      10 |     100 |      16 |     100 |      19 |      58 |
| Guanyuan      |     100 |       9 |       9 |      60 |     100 |      15 |      10 |      60 |      15 |      60 |      56 |      59 |
| Gucheng       |      15 |      11 |      11 |      15 |      15 |     100 |      12 |      15 |      13 |      15 |      16 |      16 |
| Huairou       |      10 |      10 |      10 |      10 |      10 |      12 |     100 |      10 |      11 |      10 |       9 |      11 |
| Nongzhanguan  |      60 |      11 |      11 |     100 |      60 |      15 |      10 |     100 |      16 |     100 |      19 |      58 |
| Shunyi        |      15 |      13 |      13 |      16 |      15 |      13 |      11 |      16 |     100 |      16 |      13 |      14 |
| Tiantan       |      60 |      11 |      11 |     100 |      60 |      15 |      10 |     100 |      16 |     100 |      19 |      58 |
| Wanliu        |      56 |       7 |       7 |      19 |      56 |      16 |       9 |      19 |      13 |      19 |     100 |      18 |
| Wanshouxigong |      59 |      10 |      10 |      58 |      59 |      16 |      11 |      58 |      14 |      58 |      18 |     100 |

Wind SPEED correlation:

|               |   Aotiz |   Chang |   Dingl |   Dongs |   Guany |   Guche |   Huair |   Nongz |   Shuny |   Tiant |   Wanli |   Wansh |
|:--------------|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|
| Aotizhongxin  |    1    |    0.61 |    0.61 |    0.84 |    1    |    0.66 |    0.56 |    0.84 |    0.67 |    0.84 |    0.87 |    0.85 |
| Changping     |    0.61 |    1    |    1    |    0.62 |    0.61 |    0.58 |    0.54 |    0.62 |    0.62 |    0.62 |    0.6  |    0.61 |
| Dingling      |    0.61 |    1    |    1    |    0.62 |    0.61 |    0.58 |    0.54 |    0.62 |    0.62 |    0.62 |    0.6  |    0.61 |
| Dongsi        |    0.84 |    0.62 |    0.62 |    1    |    0.84 |    0.61 |    0.56 |    1    |    0.69 |    1    |    0.73 |    0.83 |
| Guanyuan      |    1    |    0.61 |    0.61 |    0.84 |    1    |    0.66 |    0.56 |    0.84 |    0.67 |    0.84 |    0.87 |    0.85 |
| Gucheng       |    0.66 |    0.58 |    0.58 |    0.61 |    0.66 |    1    |    0.53 |    0.61 |    0.59 |    0.61 |    0.67 |    0.65 |
| Huairou       |    0.56 |    0.54 |    0.54 |    0.56 |    0.56 |    0.53 |    1    |    0.56 |    0.59 |    0.56 |    0.54 |    0.56 |
| Nongzhanguan  |    0.84 |    0.62 |    0.62 |    1    |    0.84 |    0.61 |    0.56 |    1    |    0.69 |    1    |    0.73 |    0.83 |
| Shunyi        |    0.67 |    0.62 |    0.62 |    0.69 |    0.67 |    0.59 |    0.59 |    0.69 |    1    |    0.69 |    0.65 |    0.68 |
| Tiantan       |    0.84 |    0.62 |    0.62 |    1    |    0.84 |    0.61 |    0.56 |    1    |    0.69 |    1    |    0.73 |    0.83 |
| Wanliu        |    0.87 |    0.6  |    0.6  |    0.73 |    0.87 |    0.67 |    0.54 |    0.73 |    0.65 |    0.73 |    1    |    0.72 |
| Wanshouxigong |    0.85 |    0.61 |    0.61 |    0.83 |    0.85 |    0.65 |    0.56 |    0.83 |    0.68 |    0.83 |    0.72 |    1    |

Weather-station groups (TEMP identical >95% of hours): 8
  - Aotizhongxin, Guanyuan
  - Changping, Dingling
  - Dongsi, Nongzhanguan, Tiantan
  - Gucheng
  - Huairou
  - Shunyi
  - Wanliu
  - Wanshouxigong

Wind groups per split (speed and direction identical >95% of hours):

| split   |   wind series | largest shared group                                                 |   station-specific wind variance % |
|:--------|--------------:|:---------------------------------------------------------------------|-----------------------------------:|
| train   |             8 | Dongsi, Nongzhanguan, Tiantan                                        |                               38.1 |
| val     |             6 | Aotizhongxin, Dongsi, Guanyuan, Nongzhanguan, Tiantan, Wanshouxigong |                               32.7 |
| test    |             6 | Aotizhongxin, Dongsi, Guanyuan, Nongzhanguan, Tiantan, Wanshouxigong |                               34.7 |

Train mixes both layouts; val and test have the post-Feb-2015 layout only.

Per-hour agreement of wind direction across stations (mean resultant length R, 1 = all identical): median 0.71, 10th pct 0.40
Hours where ALL stations report the same direction sector: 0.2%

## 3. Calm hours

Wind speed < 0.5 m/s: 7.2% of station-hours; speed == 0: 2.64%
Direction missing: 0.43%; of those, speed known and <0.5: 74.9%
Speed distribution (m/s): median 1.4, mean 1.73, 90th pct 3.4

## 4. Station geometry

Pairwise distances (km): min 3.9, median 28.5, max 59.5
Transport time at median speed 1.4 m/s: median 5.7 h; pairs under 1 h: 5%, 1-3 h: 30%, >3 h: 65%

|               |   Aotiz |   Chang |   Dingl |   Dongs |   Guany |   Guche |   Huair |   Nongz |   Shuny |   Tiant |   Wanli |   Wansh |
|:--------------|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|--------:|
| Aotizhongxin  |       0 |      30 |      38 |       6 |       8 |      20 |      43 |       7 |      27 |      11 |       9 |      12 |
| Changping     |      30 |       0 |       8 |      36 |      33 |      34 |      36 |      37 |      37 |      40 |      26 |      39 |
| Dingling      |      38 |       8 |       0 |      44 |      42 |      42 |      35 |      44 |      41 |      48 |      34 |      47 |
| Dongsi        |       6 |      36 |      44 |       0 |       7 |      20 |      48 |       4 |      30 |       5 |      13 |       8 |
| Guanyuan      |       8 |      33 |      42 |       7 |       0 |      13 |      51 |      10 |      35 |       8 |       8 |       6 |
| Gucheng       |      20 |      34 |      42 |      20 |      13 |       0 |      60 |      24 |      47 |      19 |      12 |      15 |
| Huairou       |      43 |      36 |      35 |      48 |      51 |      60 |       0 |      46 |      22 |      53 |      48 |      55 |
| Nongzhanguan  |       7 |      37 |      44 |       4 |      10 |      24 |      46 |       0 |      27 |       7 |      16 |      11 |
| Shunyi        |      27 |      37 |      41 |      30 |      35 |      47 |      22 |      27 |       0 |      34 |      35 |      38 |
| Tiantan       |      11 |      40 |      48 |       5 |       8 |      19 |      53 |       7 |      34 |       0 |      15 |       5 |
| Wanliu        |       9 |      26 |      34 |      13 |       8 |      12 |      48 |      16 |      35 |      15 |       0 |      13 |
| Wanshouxigong |      12 |      39 |      47 |       8 |       6 |      15 |      55 |      11 |      38 |       5 |      13 |       0 |

## 5. PM2.5 by split

| split   |   hours |   mean |   median |   % station-hours >150 |   % station-hours >250 |
|:--------|--------:|-------:|---------:|-----------------------:|-----------------------:|
| train   |   26352 |   77.2 |       56 |                   13.4 |                    3.5 |
| val     |    4368 |   83.1 |       42 |                   17.8 |                    7.3 |
| test    |    4344 |   92.2 |       58 |                   21.3 |                    7.1 |