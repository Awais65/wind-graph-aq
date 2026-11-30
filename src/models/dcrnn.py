"""DCRNN-style graph-recurrent encoder-decoder (the fixed backbone).

Graph convolution = forward diffusion only, K hops:
    GC(Z, A) = Linear([Z, AZ, A^2 Z, ..., A^K Z])
The same operator and parameter count is used for every graph (G0 = identity just makes
all hops equal), so differences between conditions come from A alone.

A is given per time step:
    A_enc (B, L, N, N)  graph for each input hour
    A_dec (B, H, N, N)  graph for each forecast hour (realistic: frozen at the last input hour;
                        oracle: built from the true future wind)

Decoder: autoregressive, fed its own previous prediction (no teacher forcing, so no
train/test mismatch). Output is a residual on the last observed (filled) PM2.5 value.
"""
import torch
import torch.nn as nn


class DiffusionConv(nn.Module):
    def __init__(self, c_in, c_out, K):
        super().__init__()
        self.K = K
        self.lin = nn.Linear(c_in * (K + 1), c_out)

    def forward(self, z, A):                     # z (B, N, C), A (B, N, N)
        out, cur = [z], z
        for _ in range(self.K):
            cur = A @ cur
            out.append(cur)
        return self.lin(torch.cat(out, -1))


class DCGRUCell(nn.Module):
    def __init__(self, c_in, hidden, K):
        super().__init__()
        self.hidden = hidden
        self.gates = DiffusionConv(c_in + hidden, 2 * hidden, K)
        self.cand = DiffusionConv(c_in + hidden, hidden, K)

    def forward(self, x, h, A):
        r, u = torch.sigmoid(self.gates(torch.cat([x, h], -1), A)).chunk(2, -1)
        c = torch.tanh(self.cand(torch.cat([x, r * h], -1), A))
        return u * h + (1 - u) * c


class DCRNN(nn.Module):
    def __init__(self, n_in, target_idx, hidden=64, layers=2, K=2, H=24, dec_extra=0):
        super().__init__()
        self.target_idx, self.H, self.hidden = target_idx, H, hidden
        self.enc = nn.ModuleList([DCGRUCell(n_in if l == 0 else hidden, hidden, K) for l in range(layers)])
        self.dec = nn.ModuleList([DCGRUCell(1 + dec_extra if l == 0 else hidden, hidden, K)
                                  for l in range(layers)])
        self.out = nn.Linear(hidden, 1)

    def forward(self, x, A_enc, A_dec, dec_extra=None):
        """x (B, L, N, F) normalised inputs -> (B, H, N) normalised PM2.5 forecasts."""
        B, L, N, _ = x.shape
        h = [x.new_zeros(B, N, self.hidden) for _ in self.enc]
        for t in range(L):
            inp = x[:, t]
            for l, cell in enumerate(self.enc):
                h[l] = cell(inp, h[l], A_enc[:, t])
                inp = h[l]
        last = x[:, -1, :, self.target_idx:self.target_idx + 1]     # (B, N, 1)
        y_prev, outs = last, []
        for k in range(self.H):
            inp = y_prev if dec_extra is None else torch.cat([y_prev, dec_extra[:, k]], -1)
            for l, cell in enumerate(self.dec):
                h[l] = cell(inp, h[l], A_dec[:, k])
                inp = h[l]
            y_prev = last + self.out(inp)                           # residual on last value
            outs.append(y_prev)
        return torch.cat(outs, -1).permute(0, 2, 1)                 # (B, H, N)


class MultivariateGRU(nn.Module):
    """Graph-free baseline: one GRU over all stations' features concatenated, direct 24 h output."""

    def __init__(self, n_in, n_nodes, target_idx, hidden=128, layers=2, H=24):
        super().__init__()
        self.target_idx, self.H, self.N = target_idx, H, n_nodes
        self.gru = nn.GRU(n_in * n_nodes, hidden, layers, batch_first=True)
        self.head = nn.Linear(hidden, H * n_nodes)

    def forward(self, x, *_, **__):
        B, L, N, F = x.shape
        o, _ = self.gru(x.reshape(B, L, N * F))
        last = x[:, -1, :, self.target_idx]                         # (B, N)
        return last[:, None, :] + self.head(o[:, -1]).view(B, self.H, N)
