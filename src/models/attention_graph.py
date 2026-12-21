"""G4: learned, wind-conditioned graph (GATv2-style attention), and its no-wind control.

The backbone stays the DCRNN of src/models/dcrnn.py. This module only replaces the fixed
adjacency with one computed for every input hour from what is known at that hour:

    score_ij(t) = a . LeakyReLU(W_dst z_i(t) + W_src z_j(t) + W_edge e_ij(t))     (edge j -> i)
    A[i, :](t)  = softmax_j score_ij(t)            (all 12 x 12 pairs, self-loop included)

z_i(t)   node inputs of station i at hour t (the same scaled features + masks the DCRNN gets)
e_ij(t)  edge features of j -> i:
           d0/d_ij, sin/cos of the bearing theta_{j->i}, self-loop flag    (static geometry)
           PM2.5_j(t) - PM2.5_i(t)                                         (pollutant gap)
           v_j(t) cos(psi_j(t) - theta_{j->i}) / 3                         (wind projection, G4 only)

G4-nowind removes every wind input from the attention (wind projection edge feature and the
WSPM / wd_sin / wd_cos node features), so G4 vs G4-nowind isolates what wind adds to a learned
graph. The DCRNN node inputs are identical in both.

Rows sum to 1 and keep a self-loop, as for every other graph. Realistic setting only: the
decoder reuses the graph of the last observed hour (future pollutant gaps are unknown).
"""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from src.stations import distance_bearing

WIND_NODE_FEATURES = ["WSPM", "wd_sin", "wd_cos"]


class AttentionGraph(nn.Module):
    def __init__(self, input_features, use_wind=True, dim=16):
        super().__init__()
        self.use_wind = use_wind
        self.pm = input_features.index("PM2.5")
        wind_idx = {input_features.index(f) for f in WIND_NODE_FEATURES}
        self.node_idx = [k for k in range(len(input_features)) if use_wind or k not in wind_idx]

        D, Bm = distance_bearing()
        N = len(D)
        off = ~np.eye(N, dtype=bool)
        inv_d = np.zeros_like(D)
        inv_d[off] = np.median(D[off]) / D[off]
        theta = np.radians(Bm.T)                                       # [i, j] = theta_{j->i}
        static = np.stack([inv_d, np.sin(theta) * off, np.cos(theta) * off, np.eye(N)], -1)
        self.register_buffer("static", torch.as_tensor(static, dtype=torch.float32))  # (N, N, 4)
        self.register_buffer("theta", torch.as_tensor(theta, dtype=torch.float32))   # (N, N)

        n_edge = 4 + 1 + (1 if use_wind else 0)
        self.w_dst = nn.Linear(len(self.node_idx), dim, bias=False)
        self.w_src = nn.Linear(len(self.node_idx), dim, bias=False)
        self.w_edge = nn.Linear(n_edge, dim)
        self.a = nn.Linear(dim, 1, bias=False)

    def edge_features(self, x, wind):
        """x (B, T, N, F) scaled inputs, wind (B, T, N, 2) -> (B, T, N_i, N_j, n_edge)."""
        B, T, N, _ = x.shape
        pm = x[..., self.pm]
        gap = pm[..., None, :] - pm[..., :, None]                      # [i, j] = pm_j - pm_i
        feats = [self.static.expand(B, T, N, N, -1), gap[..., None]]
        if self.use_wind:
            v = torch.nan_to_num(wind[..., 0])
            psi = torch.deg2rad(torch.nan_to_num(wind[..., 1]) + 180.0)
            proj = v[..., None, :] * torch.cos(psi[..., None, :] - self.theta) / 3.0
            feats.append(proj[..., None])
        return torch.cat(feats, -1)

    def forward(self, x, wind, return_scores=False):
        """x (B, T, N, F), wind (B, T, N, 2) for the same hours -> A (B, T, N, N), rows sum to 1."""
        z = x[..., self.node_idx]
        h = (self.w_dst(z)[..., :, None, :] + self.w_src(z)[..., None, :, :]
             + self.w_edge(self.edge_features(x, wind)))
        score = self.a(F.leaky_relu(h, 0.2)).squeeze(-1)               # (B, T, N_i, N_j)
        return score if return_scores else torch.softmax(score, -1)


if __name__ == "__main__":
    # Self-test on random inputs: shapes, row sums, and that the no-wind graph ignores wind.
    torch.manual_seed(0)
    feats = ["PM2.5", "PM10", "SO2", "NO2", "CO", "O3", "TEMP", "PRES", "DEWP", "RAIN", "WSPM",
             "wd_sin", "wd_cos"] + [f"obs_{p}" for p in ["PM2.5", "PM10", "SO2", "NO2", "CO", "O3"]]
    x = torch.randn(2, 5, 12, len(feats))
    wind = torch.stack([torch.rand(2, 5, 12) * 5, torch.rand(2, 5, 12) * 360], -1)
    for use_wind in (True, False):
        g = AttentionGraph(feats, use_wind)
        A = g(x, wind)
        assert A.shape == (2, 5, 12, 12) and torch.allclose(A.sum(-1), torch.ones(2, 5, 12), atol=1e-5)
        x2, wind2 = x.clone(), wind.clone()
        for f in WIND_NODE_FEATURES:
            x2[..., feats.index(f)] = torch.randn_like(x2[..., 0])
        wind2[..., 1] = (wind2[..., 1] + 90) % 360
        changed = not torch.allclose(g(x2, wind2), A)
        assert changed == use_wind, "G4 must react to wind, G4-nowind must not"
        print(f"{'G4' if use_wind else 'G4-nowind'}: {sum(p.numel() for p in g.parameters())} params, "
              f"reacts to wind: {changed}")
