"""Train and evaluate one configuration.

Examples:
    python -m src.train --model dcrnn --graph G1 --seed 0
    python -m src.train --model dcrnn --graph G3 --wind oracle --seed 1
    python -m src.train --model mvgru --seed 0
    python -m src.train --model dcrnn --graph G1 --no-wind-feat --seed 0   # wind-free control
    python -m src.train --model dcrnn --graph G3 --node-drop 4 --seed 0     # station-dropout training
    python -m src.train --model dcrnn --graph G4 --seed 0                   # learned attention graph
    python -m src.train --model dcrnn --graph G4-nowind --seed 0            # same, attention without wind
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

from src.data import POLLUTANTS
from src.dataset import PM, AQData
from src.evaluate import ROOT, collect, metrics, record
from src.graphs import build_graph
from src.models.attention_graph import AttentionGraph
from src.models.dcrnn import DCRNN, MultivariateGRU

LEARNED_GRAPHS = {"G4": True, "G4-nowind": False}     # name -> attention sees wind


def parse():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="dcrnn", choices=["dcrnn", "mvgru"])
    p.add_argument("--graph", default="G1")
    p.add_argument("--wind", default="realistic", choices=["realistic", "oracle"])
    p.add_argument("--dec-wind", action="store_true",
                   help="feed true future wind as decoder node features (oracle only; control run)")
    p.add_argument("--no-wind-feat", action="store_true",
                   help="zero the wind node features (WSPM, wd_sin, wd_cos); graphs still see wind")
    p.add_argument("--node-drop", type=int, default=0,
                   help="training only: per sample, hide the air-quality inputs of 0..K random stations")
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


WIND_FEATURES = ["WSPM", "wd_sin", "wd_cos"]


def aq_channels(data):
    """Input channels an air-quality sensor outage removes: pollutant values and their obs flags.
    Meteorology comes from separate weather stations and stays available."""
    f = data.input_features
    return [f.index(p) for p in POLLUTANTS] + [f.index(f"obs_{p}") for p in POLLUTANTS]


def hide_stations(x, drop, idx):
    """x (B, L, N, F); drop (B, N) bool -> x with the channels idx of dropped stations set to 0
    (0 = training mean after scaling, obs flag 0 = missing), exactly like a long outage."""
    x = x.clone()
    x[..., idx] = torch.where(drop[:, None, :, None], torch.zeros((), device=x.device), x[..., idx])
    return x


def random_drop(B, N, max_k, device):
    """(B, N) bool: each sample hides k ~ U{0..max_k} distinct random stations."""
    k = torch.randint(0, max_k + 1, (B, 1), device=device)
    rank = torch.rand(B, N, device=device).argsort(1).argsort(1)
    return rank < k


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
            self.model = DCRNN(data.n_features, PM, args.hidden, args.layers, args.K, data.H,
                               dec_extra=2 if args.dec_wind else 0)
            if args.graph in LEARNED_GRAPHS:
                # learned graph: a submodule of the model, so it is trained, saved and counted with it
                self.model.graph_learner = AttentionGraph(data.input_features, LEARNED_GRAPHS[args.graph])
                self.graph = self.model.graph_learner
            else:
                self.graph = build_graph(args.graph, data)
        else:
            self.graph = None
            self.model = MultivariateGRU(data.n_features, data.N, PM, H=data.H)
        self.model.to(device)
        self.L = L
        f = data.input_features
        self.wind_idx = [f.index(w) for w in WIND_FEATURES] if args.no_wind_feat else []
        self.aq_idx = aq_channels(data)

    def forward(self, b, drop=None):
        """drop (B, N) bool: stations whose air-quality inputs are hidden (sensor outage)."""
        x = b["x"].to(self.device)
        if self.wind_idx:
            x = x.clone(); x[..., self.wind_idx] = 0.0
        if drop is not None:
            x = hide_stations(x, drop.to(self.device), self.aq_idx)
        if self.graph is None:
            return self.model(x)
        wind = b["wind"].to(self.device)                       # (B, L+H, N, 2)
        if self.args.graph in LEARNED_GRAPHS:                  # from the inputs the model sees (after
            A = self.graph(x, wind[:, :self.L])                # masking): (B, L, N, N), no future hours
        else:
            A = self.graph(wind)                               # (B, L+H, N, N)
        A_enc = A[:, :self.L]
        if self.args.wind == "oracle":
            A_dec = A[:, self.L:]
        else:                                                  # realistic: freeze at last observed hour
            A_dec = A[:, self.L - 1:self.L].expand(-1, wind.shape[1] - self.L, -1, -1)
        extra = wind_features(wind[:, self.L:]) if self.args.dec_wind else None
        return self.model(x, A_enc, A_dec, extra)

    def predict_ugm3(self, b, drop=None):
        return self.forward(b, drop) * self.data.y_sd + self.data.y_mu


def masked_mae(pred_n, b, data, device):
    y = (b["y"].to(device) - data.y_mu) / data.y_sd
    m = b["y_mask"].to(device).float()
    return ((pred_n - y).abs() * m).sum() / m.sum().clamp(min=1)


def main():
    args = parse()
    if args.dec_wind and args.wind != "oracle":
        raise SystemExit("--dec-wind uses true future wind, so it is only allowed with --wind oracle")
    if args.graph in LEARNED_GRAPHS and args.wind == "oracle":
        raise SystemExit("G4 is built from inputs up to the forecast origin; only --wind realistic is defined")
    name = args.name or (f"MVGRU" if args.model == "mvgru" else
                         f"DCRNN-{args.graph}-{args.wind}" + ("-decwind" if args.dec_wind else ""))
    if not args.name:
        name += ("-nowindfeat" if args.no_wind_feat else "") + ("-nodedrop" if args.node_drop else "")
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
            drop = random_drop(len(b["t"]), data.N, args.node_drop, device) if args.node_drop else None
            loss = masked_mae(run.forward(b, drop), b, data, device)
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
