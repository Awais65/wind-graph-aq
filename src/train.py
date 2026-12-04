"""Train and evaluate one configuration.

Examples:
    python -m src.train --model dcrnn --graph G1 --seed 0
    python -m src.train --model dcrnn --graph G3 --wind oracle --seed 1
    python -m src.train --model mvgru --seed 0
    python -m src.train --model dcrnn --graph G0 --epochs 1 --max-batches 20   # smoke test

Trains on train, early-stops on val MAE (µg/m³, all horizons), then evaluates the best
checkpoint on val and test. Forecasts -> runs/<name>_<split>.npz; metrics -> reports/results.*
"""
import argparse
import random
import time

import numpy as np
import torch
from torch.utils.data import DataLoader

from src.dataset import PM, AQData
from src.evaluate import ROOT, collect, metrics, record
from src.graphs import build_graph
from src.models.dcrnn import DCRNN, MultivariateGRU


def parse():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="dcrnn", choices=["dcrnn", "mvgru"])
    p.add_argument("--graph", default="G1")
    p.add_argument("--wind", default="realistic", choices=["realistic", "oracle"])
    p.add_argument("--dec-wind", action="store_true",
                   help="feed true future wind as decoder node features (oracle only; control run)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--epochs", type=int, default=40)
    p.add_argument("--patience", type=int, default=6)
    p.add_argument("--batch", type=int, default=64)
    p.add_argument("--lr", type=float, default=1e-3)
    p.add_argument("--hidden", type=int, default=64)
    p.add_argument("--layers", type=int, default=2)
    p.add_argument("--K", type=int, default=2)
    p.add_argument("--max-batches", type=int, default=0, help="limit batches per epoch (smoke tests)")
    p.add_argument("--name", default="", help="override the run name")
    return p.parse_args()


def set_seed(s):
    random.seed(s); np.random.seed(s); torch.manual_seed(s); torch.cuda.manual_seed_all(s)


def wind_features(wind):
    """(B, T, N, 2) [speed, from-deg] -> (B, T, N, 2) blow-to vector components, roughly unit scale."""
    to = torch.deg2rad(wind[..., 1] + 180.0)
    v = wind[..., 0] / 3.0
    return torch.stack([v * torch.sin(to), v * torch.cos(to)], -1)


class Runner:
    """Holds the model + graph and turns a batch into normalised forecasts."""

    def __init__(self, args, data, device):
        self.args, self.data, self.device = args, data, device
        L = data.L
        if args.model == "dcrnn":
            self.graph = build_graph(args.graph, data)
            self.model = DCRNN(data.n_features, PM, args.hidden, args.layers, args.K, data.H,
                               dec_extra=2 if args.dec_wind else 0)
        else:
            self.graph = None
            self.model = MultivariateGRU(data.n_features, data.N, PM, H=data.H)
        self.model.to(device)
        self.L = L

    def forward(self, b):
        x = b["x"].to(self.device)
        if self.graph is None:
            return self.model(x)
        wind = b["wind"].to(self.device)                       # (B, L+H, N, 2)
        A = self.graph(wind)                                   # (B, L+H, N, N)
        A_enc = A[:, :self.L]
        if self.args.wind == "oracle":
            A_dec = A[:, self.L:]
        else:                                                  # realistic: freeze at last observed hour
            A_dec = A[:, self.L - 1:self.L].expand(-1, A.shape[1] - self.L, -1, -1)
        extra = wind_features(wind[:, self.L:]) if self.args.dec_wind else None
        return self.model(x, A_enc, A_dec, extra)

    def predict_ugm3(self, b):
        return self.forward(b) * self.data.y_sd + self.data.y_mu


def masked_mae(pred_n, b, data, device):
    y = (b["y"].to(device) - data.y_mu) / data.y_sd
    m = b["y_mask"].to(device).float()
    return ((pred_n - y).abs() * m).sum() / m.sum().clamp(min=1)


def main():
    args = parse()
    if args.dec_wind and args.wind != "oracle":
        raise SystemExit("--dec-wind uses true future wind, so it is only allowed with --wind oracle")
    name = args.name or (f"MVGRU" if args.model == "mvgru" else
                         f"DCRNN-{args.graph}-{args.wind}" + ("-decwind" if args.dec_wind else ""))
    set_seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    data = AQData()
    run = Runner(args, data, device)
    n_params = sum(p.numel() for p in run.model.parameters())
    print(f"{name} seed={args.seed} | {n_params:,} params | device={device}")

    train_dl = DataLoader(data.split("train"), batch_size=args.batch, shuffle=True, drop_last=True)
    val_ds, test_ds = data.split("val"), data.split("test")
    opt = torch.optim.Adam(run.model.parameters(), lr=args.lr)
    sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, factor=0.5, patience=2)
    ckpt = ROOT / "checkpoints" / f"{name}_seed{args.seed}.pt"
    ckpt.parent.mkdir(exist_ok=True)

    best, bad = float("inf"), 0
    for ep in range(1, args.epochs + 1):
        run.model.train()
        t0, tot, nb = time.time(), 0.0, 0
        for i, b in enumerate(train_dl):
            if args.max_batches and i >= args.max_batches:
                break
            loss = masked_mae(run.forward(b), b, data, device)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(run.model.parameters(), 5.0)
            opt.step()
            tot += loss.item(); nb += 1
        run.model.eval()
        val = metrics(collect(run.predict_ugm3, val_ds, batch_size=256))["MAE_avg"]
        sched.step(val)
        print(f"  ep {ep:2d} | train {tot / nb * data.y_sd:6.2f} | val MAE {val:6.2f} | "
              f"lr {opt.param_groups[0]['lr']:.1e} | {time.time() - t0:4.0f}s")
        if val < best - 1e-3:
            best, bad = val, 0
            torch.save(run.model.state_dict(), ckpt)
        else:
            bad += 1
            if bad >= args.patience:
                print("  early stop")
                break

    run.model.load_state_dict(torch.load(ckpt, map_location=device))
    run.model.eval()
    for split, ds in [("val", val_ds), ("test", test_ds)]:
        fc = collect(run.predict_ugm3, ds, batch_size=256)
        m = metrics(fc)
        if not args.max_batches:                               # smoke tests save and record nothing
            fc.save(ROOT / "runs" / f"{name}_seed{args.seed}_{split}.npz")
            record(name, split, m, seed=args.seed, note=f"params={n_params}")
        print(f"{split:4s} " + "  ".join(f"{k}={m[k]:.1f}" for k in
                                         ["MAE@1", "MAE@6", "MAE@12", "MAE@24", "MAE_avg"]))


if __name__ == "__main__":
    main()
