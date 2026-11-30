"""Non-learned baselines. Each is a predict_fn(batch) -> (B, H, N) in µg/m³.

Both use only the input window x (hours t-L .. t-1), so they cannot leak.
"""
from src.dataset import PM


def persistence(data):
    """Repeat the last (forward-filled) PM2.5 value for every forecast hour."""
    def predict(b):
        last = b["x"][:, -1, :, PM] * data.y_sd + data.y_mu              # (B, N)
        return last[:, None, :].expand(-1, data.H, -1)
    return predict


def seasonal_naive(data):
    """Forecast hour t+h-1 = value 24 h earlier (t+h-1-24), i.e. yesterday's same hour.
    With L = H = 24 that is exactly the input window, in order."""
    assert data.L >= 24 and data.H <= 24, "seasonal naive needs L >= 24 and H <= 24"
    def predict(b):
        x = b["x"][:, -24:, :, PM] * data.y_sd + data.y_mu              # hours t-24 .. t-1
        return x[:, :data.H]
    return predict
