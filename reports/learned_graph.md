# Learned graph (G4) vs physical graphs (test set, decoder graph = last input hour)

| model | seed | corr G3 | corr G1 | self weight | upwind share | G1 upwind share | corr(mean, G2) |
|---|---|---|---|---|---|---|---|
| G4 learned (wind) | 0 | 0.26 | -0.01 | 0.08 | 0.56 | 0.51 | 0.14 |
| G4 learned (wind) | 1 | 0.26 | -0.20 | 0.10 | 0.58 | 0.51 | -0.06 |
| G4 learned (wind) | 2 | 0.30 | -0.21 | 0.08 | 0.58 | 0.51 | -0.11 |
| G4 learned (no wind) | 0 | 0.05 | -0.30 | 0.12 | 0.56 | 0.51 | -0.17 |
| G4 learned (no wind) | 1 | -0.07 | -0.53 | 0.14 | 0.56 | 0.51 | -0.44 |
| G4 learned (no wind) | 2 | 0.04 | -0.20 | 0.09 | 0.54 | 0.51 | -0.12 |
