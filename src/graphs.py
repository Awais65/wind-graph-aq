"""Graph builders: the ONLY thing that changes between experimental conditions.

Interface (every builder must follow it so the backbone never changes):
    g = build_graph("G1", data)
    A = g(wind)          # wind (B, T, N, 2) = [speed m/s, FROM-direction deg]  ->  A (B, T, N, N)

Conventions:
    * row i holds the INCOMING weights of station i: (A @ Z)[i] = sum_j A[i, j] Z[j]
      so A[i, j] = weight of the edge j -> i
    * every row has a self-loop and sums to 1 (row-normalised); no all-zero rows
    * static graphs return an expanded view (no extra memory)

Implemented here: G0 (identity), G1 (distance).
TODO(Ahmad): G2 (prevailing wind), G3 (dynamic advection), G3-lag, PM2.5-GNN rule,
             following WORKPLAN.md Step 3. G4 (learned GAT) lives inside the model instead.
"""
import numpy as np
import torch

from src.stations import distance_bearing


def row_normalise(A, eps=1e-8):
    return A / (A.sum(-1, keepdim=True) + eps)


class StaticGraph:
    directed = False

    def __init__(self, A):
        self.A = torch.as_tensor(A, dtype=torch.float32)       # (N, N)

    def __call__(self, wind):
        B, T, N, _ = wind.shape
        return self.A.to(wind.device).expand(B, T, N, N)


def identity_graph(N):
    """G0: no neighbours; each station only sees itself (= per-station model, shared weights)."""
    return StaticGraph(np.eye(N))


def distance_graph(sigma=None, kappa=0.1):
    """G1: Gaussian kernel on distance, thresholded at kappa (as in DCRNN), symmetric, static.
    sigma defaults to the std of the pairwise distances."""
    D, _ = distance_bearing()
    N = len(D)
    if sigma is None:
        sigma = D[np.triu_indices(N, 1)].std()
    W = np.exp(-(D / sigma) ** 2)
    W[W < kappa] = 0.0                                       # diagonal = 1 -> self-loop kept
    return StaticGraph(row_normalise(torch.as_tensor(W, dtype=torch.float32)).numpy())


def build_graph(name, data):
    N = data.N
    if name == "G0":
        return identity_graph(N)
    if name == "G1":
        return distance_graph()
    raise NotImplementedError(f"graph {name!r} not implemented yet (see TODO at top of src/graphs.py)")
