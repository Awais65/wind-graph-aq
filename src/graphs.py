"""Graph builders: the ONLY thing that changes between experimental conditions.

Interface (every builder must follow it so the backbone never changes):
    g = build_graph("G1", data)
    A = g(wind)          # wind (B, T, N, 2) = [speed m/s, FROM-direction deg]  ->  A (B, T, N, N)

Conventions:
    * row i holds the INCOMING weights of station i: (A @ Z)[i] = sum_j A[i, j] Z[j]
      so A[i, j] = weight of the edge j -> i
    * every row has a self-loop and sums to 1 (row-normalised); no all-zero rows
    * static graphs return an expanded view (no extra memory)

Implemented here:
    G0       identity (no neighbours)
    G1       Gaussian distance kernel, symmetric, static
    G3       dynamic advection from each station's own wind, directed, hourly
    G3-city  G3 built from the city-mean wind (control: stations share wind, see EDA section 2)
    G2       mean of G3 over training hours, directed, static
G4 (learned attention graph) lives in src/models/attention_graph.py, since it has parameters.
The PM2.5-GNN edge rule (Wang et al. 2020, Eq. 5: ReLU(|v| cos(alpha) / d)) is the G3 weight, so it
is not a separate condition. TODO (Extended): G3-lag.

Advection weight of the edge j -> i (proposal, Sec. 4):
    a_ij(t) = ReLU(v_j(t) cos(psi_j(t) - theta_{j->i})) * d0 / d_ij
    psi = FROM-direction + 180 deg (the direction the wind blows TO), theta from distance_bearing(),
    d0 = median pairwise distance (a constant, so a_ij is in m/s and comparable to the self-loop).
Self-loop weight V_SELF = 1 m/s (about the median wind speed, 1.4 m/s): in a light wind a station
mostly keeps its own state, in a strong wind its upwind neighbours dominate after row normalisation.
A calm source (v < 0.5 m/s) or one with unknown direction sends G1-shaped weights instead, scaled so that\nwhen all sources are calm each station receives CALM_EPS * V_SELF in total (self-weight ~0.9).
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


def gaussian_kernel(sigma=None, kappa=0.1):
    """Unnormalised G1 weights (N, N), diagonal = 1."""
    D, _ = distance_bearing()
    if sigma is None:
        sigma = D[np.triu_indices(len(D), 1)].std()
    W = np.exp(-(D / sigma) ** 2)
    W[W < kappa] = 0.0
    return W


def distance_graph(sigma=None, kappa=0.1):
    """G1: Gaussian kernel on distance, thresholded at kappa (as in DCRNN), symmetric, static.
    sigma defaults to the std of the pairwise distances."""
    W = gaussian_kernel(sigma, kappa)                        # diagonal = 1 -> self-loop kept
    return StaticGraph(row_normalise(torch.as_tensor(W, dtype=torch.float32)).numpy())


V_SELF = 1.0          # self-loop weight, m/s
CALM = 0.5            # m/s; below this the wind direction is not trusted
CALM_EPS = 0.1        # calm sources send this fraction of V_SELF, spread like G1


class AdvectionGraph:
    """G3: A[..., i, j] = weight of j -> i, recomputed for every hour from the wind at source j."""

    directed = True

    def __init__(self, city_mean=False):
        D, Bm = distance_bearing()
        N = len(D)
        off = ~np.eye(N, dtype=bool)
        d0 = np.median(D[off])
        inv_d = np.zeros_like(D)
        inv_d[off] = d0 / D[off]
        self.city_mean = city_mean
        self.theta = torch.as_tensor(np.radians(Bm.T), dtype=torch.float32)   # [i, j] = theta_{j->i}
        self.inv_d = torch.as_tensor(inv_d, dtype=torch.float32)              # [i, j] = d0 / d_ij, 0 on diag
        calm = gaussian_kernel()
        np.fill_diagonal(calm, 0.0)
        calm = CALM_EPS * V_SELF * calm / calm.sum(1, keepdims=True).clip(min=1e-8)
        self.calm = torch.as_tensor(calm, dtype=torch.float32)                # [i, j]
        self.eye = torch.eye(N)

    def _city(self, wind):
        """Replace every station's wind by the city-mean wind vector (same speed/direction everywhere)."""
        v, to = wind[..., 0], torch.deg2rad(wind[..., 1] + 180.0)
        u, w = (v * torch.sin(to)).nanmean(-1), (v * torch.cos(to)).nanmean(-1)
        speed = torch.sqrt(u ** 2 + w ** 2)
        frm = (torch.rad2deg(torch.atan2(u, w)) + 180.0) % 360.0
        return torch.stack([speed, frm], -1)[..., None, :].expand_as(wind)

    def __call__(self, wind):
        if self.city_mean:
            wind = self._city(wind)
        dev = wind.device
        v = wind[..., 0]                                       # (B, T, N) source speed
        psi = torch.deg2rad(wind[..., 1] + 180.0)              # (B, T, N) blow-to direction
        proj = v[..., None, :] * torch.cos(psi[..., None, :] - self.theta.to(dev))   # (B, T, N_i, N_j)
        A = torch.relu(proj) * self.inv_d.to(dev)
        calm = (v < CALM) | torch.isnan(wind[..., 1]) | torch.isnan(v)               # (B, T, N_j)
        A = torch.where(calm[..., None, :], self.calm.to(dev), torch.nan_to_num(A))
        A = A + V_SELF * self.eye.to(dev)
        return row_normalise(A)


def prevailing_graph(data, chunk=2048):
    """G2: mean of the G3 adjacency over all training hours (static, directed)."""
    g3 = AdvectionGraph()
    wind = data.wind[torch.from_numpy(data.train_mask)]       # (T_train, N, 2)
    total = torch.zeros(data.N, data.N)
    for i in range(0, len(wind), chunk):
        total += g3(wind[None, i:i + chunk])[0].sum(0)
    g = StaticGraph(row_normalise(total / len(wind)).numpy())
    g.directed = True
    return g


def build_graph(name, data):
    N = data.N
    if name == "G0":
        return identity_graph(N)
    if name == "G1":
        return distance_graph()
    if name == "G2":
        return prevailing_graph(data)
    if name == "G3":
        return AdvectionGraph()
    if name == "G3-city":
        return AdvectionGraph(city_mean=True)
    raise NotImplementedError(f"graph {name!r} not implemented yet (see the docstring of src/graphs.py)")


if __name__ == "__main__":
    # Self-test: wind blows TO the south -> the northern station feeds the southern one, not back.
    from src.stations import STATIONS, coords_array
    N = len(STATIONS)
    lat = coords_array()[:, 0]
    i, j = STATIONS.index("Tiantan"), STATIONS.index("Aotizhongxin")   # Aotizhongxin ~11 km north
    assert lat[j] > lat[i]
    north = torch.zeros(1, 1, N, 2); north[..., 0] = 4.0; north[..., 1] = 0.0   # 4 m/s FROM north
    A = AdvectionGraph()(north)[0, 0]
    assert A[i, j] > 0 and A[j, i] == 0, "advection edge points the wrong way"
    assert torch.allclose(A.sum(-1), torch.ones(N), atol=1e-5)
    calm = north.clone(); calm[..., 0] = 0.2
    Ac = AdvectionGraph()(calm)[0, 0]
    assert Ac.diagonal().min() > 0.8, "calm hours should be dominated by the self-loop"
    city = AdvectionGraph(city_mean=True)(north)[0, 0]
    assert torch.allclose(city, A, atol=1e-5), "uniform wind: G3-city must equal G3"
    print(f"G3 self-test passed | north wind 4 m/s: self-weight median {A.diagonal().median():.2f}, "
          f"Aotizhongxin -> Tiantan {A[i, j]:.3f}; calm self-weight min {Ac.diagonal().min():.2f}")
