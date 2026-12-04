"""Station metadata for the UCI Beijing Multi-Site dataset.

Coordinates verified (Dec 4) against published tables for this dataset; all 12 match exactly:
  * Tsokov et al., Sustainability 14:5104 (2022), Table 1 (all 12 stations)
  * Mirzaei & Torghabeh, Sci. Rep. 16:30388 (2026), Table 1 (Aotizhongxin, Changping,
    Dingling, Dongsi, Guanyuan)
Precision is 0.001 deg (~100 m), far below the 3.9 km minimum station spacing.
"""
import numpy as np

# Order is fixed and used everywhere (node index = position in this list).
STATIONS = [
    "Aotizhongxin", "Changping", "Dingling", "Dongsi", "Guanyuan", "Gucheng",
    "Huairou", "Nongzhanguan", "Shunyi", "Tiantan", "Wanliu", "Wanshouxigong",
]

# (lat, lon) in degrees
COORDS = {
    "Aotizhongxin": (39.982, 116.397),
    "Changping": (40.217, 116.230),
    "Dingling": (40.292, 116.220),
    "Dongsi": (39.929, 116.417),
    "Guanyuan": (39.929, 116.339),
    "Gucheng": (39.914, 116.184),
    "Huairou": (40.328, 116.628),
    "Nongzhanguan": (39.937, 116.461),
    "Shunyi": (40.127, 116.655),
    "Tiantan": (39.886, 116.407),
    "Wanliu": (39.987, 116.287),
    "Wanshouxigong": (39.878, 116.352),
}

# Meteorological wind direction = direction the wind blows FROM, degrees clockwise from north.
WD_DEG = {d: i * 22.5 for i, d in enumerate(
    ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
     "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"])}


def coords_array():
    """(N, 2) array of (lat, lon) in STATIONS order."""
    return np.array([COORDS[s] for s in STATIONS], dtype=float)


def distance_bearing():
    """Pairwise great-circle distance (km) and bearing (deg, clockwise from north).

    D[i, j]       = distance between i and j
    B[j, i]       = bearing of the vector j -> i  (theta_{j->i} in the proposal)
    """
    ll = np.radians(coords_array())
    lat, lon = ll[:, 0], ll[:, 1]
    la1, la2 = lat[:, None], lat[None, :]
    dlon = lon[None, :] - lon[:, None]
    # haversine
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin(dlon / 2) ** 2
    D = 2 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
    # initial bearing from row-station to column-station
    y = np.sin(dlon) * np.cos(la2)
    x = np.cos(la1) * np.sin(la2) - np.sin(la1) * np.cos(la2) * np.cos(dlon)
    B = (np.degrees(np.arctan2(y, x)) + 360) % 360
    return D, B
