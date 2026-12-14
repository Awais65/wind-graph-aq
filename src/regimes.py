"""Evaluation regimes, defined on the TARGET hour at each station from observed data.

    Episode        PM2.5 > 150 µg/m³
    Onset          PM2.5 rose by > 75 µg/m³ within the last 6 h
    After shift    within 12 h after a wind shift: the 3 h mean wind vector turns > 90 deg against the
                   previous 3 h, both windows non-calm (|mean wind| > 1 m/s)

    R = regime_arrays()                 # name -> (T, N) bool on the global time axis (None = all)
    sel = select(fc, R["Episode"])      # (S, H, N) bool, for metrics(fc, sel)
"""
import numpy as np

from src.data import FEATURES, load_processed

NAMES = ["All", "Episode (>150)", "Onset (+75 in 6 h)", "12 h after wind shift"]


def _roll3(a):
    c = np.cumsum(np.vstack([np.zeros((1, a.shape[1])), a]), 0)
    r = np.full_like(a, np.nan)
    r[2:] = (c[3:] - c[:-3]) / 3
    return r


def regime_arrays():
    d = load_processed()
    pm = d["X"][:, :, FEATURES.index("PM2.5")]
    spd, frm = d["wind"][..., 0], d["wind"][..., 1]
    T = len(pm)
    pm6 = np.full_like(pm, np.nan); pm6[6:] = pm[:-6]
    with np.errstate(invalid="ignore"):
        episode = pm > 150
        onset = (pm - pm6) > 75
    to = np.radians(frm + 180)
    u, v = np.nan_to_num(spd * np.sin(to)), np.nan_to_num(spd * np.cos(to))
    U, V = _roll3(u), _roll3(v)
    Up, Vp = np.full_like(U, np.nan), np.full_like(V, np.nan)
    Up[3:], Vp[3:] = U[:-3], V[:-3]
    with np.errstate(invalid="ignore"):
        ang = np.degrees(np.abs(np.angle((U + 1j * V) * np.conj(Up + 1j * Vp))))
        shift = (ang > 90) & (np.hypot(U, V) > 1) & (np.hypot(Up, Vp) > 1)
    after = np.zeros_like(shift)
    for lag in range(12):
        after[lag:] |= shift[:T - lag]
    return dict(zip(NAMES, [None, episode, onset, after]))


def select(fc, R):
    """Regime (T, N) -> (S, H, N) selection aligned with a Forecasts object (None stays None)."""
    if R is None:
        return None
    idx = fc.t[:, None] + np.arange(fc.y.shape[1])[None, :]
    return R[idx]
