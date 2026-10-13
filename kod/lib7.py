"""lib7: domain-randomised autofocus-like curves for generalisation tests.

Every family draws length, peak position, width, contrast, floor, noise model and
background texture at random; families differ in the structure around the target
(shoulders, near second peaks, asymmetric / heavy-tailed / flat-top peaks, moving-object
bumps, dropouts, drift, low light). Correlated texture is generated with an AR(1)
process plus random-walk drift so that the 'noise' is structural, as on the platform.
"""
import math
import random
import numpy as np


def _n(r):
    return r.randint(400, 1000)


def _texture(r, n, amp):
    rho = r.uniform(0.6, 0.97)
    e = np.array([r.gauss(0, 1) for _ in range(n)])
    t = np.zeros(n)
    for i in range(1, n):
        t[i] = rho * t[i - 1] + e[i]
    t = t / (np.std(t) + 1e-9)
    walk = np.cumsum([r.gauss(0, 1) for _ in range(n)])
    walk = (walk - walk.mean()) / (np.std(walk) + 1e-9)
    return amp * (t + r.uniform(0, 0.6) * walk)


def _peak(x, p, wl, wr=None, kind="gauss"):
    wr = wl if wr is None else wr
    w = np.where(x < p, wl, wr)
    z = (x - p) / w
    if kind == "lorentz":
        return 1.0 / (1.0 + z * z)
    if kind == "flat":
        return np.exp(-0.5 * np.abs(z) ** 5)
    return np.exp(-0.5 * z * z)


def _finish(r, x, shape, contrast_rel=None):
    """shape: peak-normalised structure (max ~1). Adds floor, start decay, texture, noise."""
    n = len(x)
    floor = r.uniform(50, 8000)
    contrast = floor * (r.uniform(0.5, 6.0) if contrast_rel is None else contrast_rel)
    y = floor + contrast * shape
    if r.random() < 0.5:   # decaying start (lens moving out of a blurred region)
        L = r.randint(15, 80)
        y = y + min(floor * r.uniform(0.2, 1.2), 0.5 * contrast) * np.exp(-x / L)
    y = y + _texture(r, n, contrast * r.uniform(0.005, 0.08))
    noise = r.random()
    if noise < 0.4:
        y = y + np.array([r.gauss(0, contrast * r.uniform(0.002, 0.05)) for _ in range(n)])
    elif noise < 0.7:      # shot noise (Poisson-like)
        k = r.uniform(0.05, 2.0)
        y = np.array([max(0.0, v + r.gauss(0, math.sqrt(max(v, 1.0) / k))) for v in y])
    else:                  # heteroscedastic
        y = y + np.array([r.gauss(0, 0.01 + 0.03 * s) * contrast for s in shape])
    return [max(0, int(round(v))) for v in y]


def _pos(r, n, lo=0.03, hi=0.97):
    return r.uniform(lo, hi) * n


def single(r, kind="gauss"):
    n = _n(r); x = np.arange(n, dtype=float); p = _pos(r, n)
    w = r.uniform(6, 90)
    return _finish(r, x, _peak(x, p, w, kind=kind))


def asym(r):
    n = _n(r); x = np.arange(n, dtype=float); p = _pos(r, n)
    w = r.uniform(8, 70); k = r.choice([r.uniform(0.35, 0.7), r.uniform(1.4, 2.8)])
    return _finish(r, x, _peak(x, p, w, w * k))


def shoulder(r, side):
    n = _n(r); x = np.arange(n, dtype=float); p = _pos(r, n, 0.1, 0.9)
    w = r.uniform(8, 60); sep = r.uniform(1.0, 3.0) * w * (1 if side == "R" else -1)
    s = _peak(x, p, w) + r.uniform(0.25, 0.75) * _peak(x, p + sep, w * r.uniform(0.6, 1.5))
    return _finish(r, x, s / s.max())


def two(r, first_higher):
    n = _n(r); x = np.arange(n, dtype=float)
    sep = r.uniform(15, 160); p1 = _pos(r, n, 0.03, 0.85); p2 = min(n - 3, p1 + sep)
    h = r.uniform(0.5, 0.97)
    a1, a2 = (1.0, h) if first_higher else (h, 1.0)
    s = a1 * _peak(x, p1, r.uniform(6, 45)) + a2 * _peak(x, p2, r.uniform(6, 45))
    return _finish(r, x, s / s.max())


def bumps(r):
    """moving-object false peaks: several narrow bumps of 10-60% height."""
    n = _n(r); x = np.arange(n, dtype=float); p = _pos(r, n)
    s = _peak(x, p, r.uniform(8, 70))
    for _ in range(r.randint(2, 6)):
        s = s + r.uniform(0.1, 0.6) * _peak(x, r.uniform(0, n), r.uniform(2, 12))
    return _finish(r, x, s / s.max())


def dropout(r):
    a = single(r)
    for _ in range(r.randint(1, 6)):
        i = r.randrange(len(a)); a[i] = int(a[i] * r.uniform(0.0, 0.4))
    return a


def drift(r):
    n = _n(r); x = np.arange(n, dtype=float); p = _pos(r, n)
    s = _peak(x, p, r.uniform(8, 80)) + r.uniform(-0.3, 0.3) * (x / n)
    s = s - s.min()
    return _finish(r, x, s / s.max())


def lowlight(r):
    n = _n(r); x = np.arange(n, dtype=float); p = _pos(r, n)
    lam = r.uniform(2, 15) + r.uniform(3, 40) * _peak(x, p, r.uniform(10, 80))
    return [int(np.random.default_rng(r.randrange(1 << 30)).poisson(l)) for l in lam]


FAMILIES = {
    "X_gauss": lambda r: single(r),
    "X_lorentz": lambda r: single(r, "lorentz"),
    "X_flat": lambda r: single(r, "flat"),
    "X_asym": asym,
    "X_shoulderR": lambda r: shoulder(r, "R"),
    "X_shoulderL": lambda r: shoulder(r, "L"),
    "X_2nd_higher": lambda r: two(r, False),
    "X_1st_higher": lambda r: two(r, True),
    "X_bumps": bumps,
    "X_dropout": dropout,
    "X_drift": drift,
    "X_lowlight": lowlight,
}


def make(family, seed, count):
    r = random.Random(f"lib7:{family}:{seed}")
    return [FAMILIES[family](r) for _ in range(count)]
