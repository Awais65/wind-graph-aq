"""Does the learned graph (G4) rediscover the physical wind graph? Test set, every saved seed.

    python -m scripts.learned_graph

For every forecast origin we take the graph the decoder uses (the last input hour) and compare it
with the physical graphs at the same hour:
    corr G3     Pearson correlation of the off-diagonal weights with G3 (hourly advection)
    corr G1     same with G1 (distance)
    self        mean self-loop weight
    upwind      share of the off-diagonal weight on edges whose source is upwind of the target
                (positive wind projection v_j cos(psi_j - theta_ji)); compare with the share
                that G1 puts on the same edges (G1 ignores wind, so it is the no-wind reference)
The mean learned graph over the test set is also compared with G2 (prevailing wind).

Writes reports/learned_graph.md and reports/fig_learned_graph.png
"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from torch.utils.data import DataLoader

from src.dataset import AQData
from src.evaluate import ROOT
from src.graphs import build_graph
from src.stations import STATIONS
from src.train import Runner

REPORTS = ROOT / "reports"
LABELS = {"G4": "G4 learned (wind)", "G4-nowind": "G4 learned (no wind)"}


def model_args(graph):
    return argparse.Namespace(model="dcrnn", graph=graph, wind="realistic", dec_wind=False,
                              no_wind_feat=False, hidden=64, layers=2, K=2)


def offdiag_corr(a, b, off):
    """Mean over samples of the Pearson correlation between off-diagonal weights."""
    a, b = a[:, off], b[:, off]
    a = a - a.mean(1, keepdims=True); b = b - b.mean(1, keepdims=True)
    den = np.sqrt((a ** 2).sum(1) * (b ** 2).sum(1))
    ok = den > 1e-12
    return float(((a * b).sum(1)[ok] / den[ok]).mean())


@torch.no_grad()
def main():
    data = AQData()
    test = data.split("test")
    N, L = data.N, data.L
    off = ~np.eye(N, dtype=bool)
    g1, g2, g3 = build_graph("G1", data), build_graph("G2", data), build_graph("G3", data)
    lines = ["# Learned graph (G4) vs physical graphs (test set, decoder graph = last input hour)\n",
             "| model | seed | corr G3 | corr G1 | self weight | upwind share | G1 upwind share | corr(mean, G2) |",
             "|---|---|---|---|---|---|---|---|"]
    means = {}
    for graph, label in LABELS.items():
        for seed in range(3):
            ckpt = ROOT / "checkpoints" / f"DCRNN-{graph}-realistic_seed{seed}.pt"
            if not ckpt.exists():
                continue
            run = Runner(model_args(graph), data, "cpu")
            run.model.load_state_dict(torch.load(ckpt, map_location="cpu"))
            run.model.eval()
            A4, A3, A1, up = [], [], [], []
            for b in DataLoader(test, batch_size=256):
                x, wind = b["x"], b["wind"]
                A4.append(run.graph(x, wind[:, :L])[:, -1].numpy())
                w = wind[:, L - 1:L]
                A3.append(g3(w)[:, 0].numpy()); A1.append(g1(w)[:, 0].numpy())
                v, psi = w[:, 0, :, 0], torch.deg2rad(w[:, 0, :, 1] + 180.0)
                proj = v[:, None, :] * torch.cos(psi[:, None, :] - g3.theta)     # [i, j] for j -> i
                up.append((torch.nan_to_num(proj) > 0).numpy())
            A4, A3, A1, up = map(np.concatenate, (A4, A3, A1, up))
            up &= off
            share = (A4 * up).sum((1, 2)) / A4[:, off].sum(1)
            share1 = (A1 * up).sum((1, 2)) / A1[:, off].sum(1)
            mean = A4.mean(0)
            means.setdefault(graph, []).append(mean)
            G2 = g2.A.numpy()
            c2 = np.corrcoef(mean[off], G2[off])[0, 1]
            lines.append(f"| {label} | {seed} | {offdiag_corr(A4, A3, off):.2f} | {offdiag_corr(A4, A1, off):.2f} | "
                         f"{np.diagonal(A4, 0, 1, 2).mean():.2f} | {share.mean():.2f} | {share1.mean():.2f} | {c2:.2f} |")
            print(lines[-1])
    (REPORTS / "learned_graph.md").write_text("\n".join(lines) + "\n")

    if means:
        short = [s[:5] for s in STATIONS]
        panels = [("G1 distance", g1.A.numpy()), ("G2 prevailing", g2.A.numpy())] + \
                 [(LABELS[g] + " (mean, test)", np.mean(m, 0)) for g, m in means.items()]
        fig, axes = plt.subplots(1, len(panels), figsize=(3.6 * len(panels), 3.6))
        for ax, (title, A) in zip(axes, panels):
            Ao = A.copy(); np.fill_diagonal(Ao, np.nan)
            im = ax.imshow(Ao, cmap="viridis", vmin=0)
            ax.set_title(title, fontsize=9)
            ax.set_xticks(range(N), short, rotation=90, fontsize=6); ax.set_yticks(range(N), short, fontsize=6)
            ax.set_xlabel("source j", fontsize=7); ax.set_ylabel("target i", fontsize=7)
            fig.colorbar(im, ax=ax, fraction=0.046)
        fig.suptitle("Off-diagonal edge weights j -> i (self-loops hidden)", fontsize=10)
        fig.tight_layout(); fig.savefig(REPORTS / "fig_learned_graph.png", dpi=200)
    print("wrote reports/learned_graph.md")


if __name__ == "__main__":
    main()
