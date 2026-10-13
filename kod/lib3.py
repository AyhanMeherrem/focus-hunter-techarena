"""Real-texture library derived from the starter-kit sample (usecase/case15.txt).

case15 = F + pedestal + main peak + texture residual r(x). The residual (bumps,
dips, spikes, the decaying start and pixel noise) is the real part; new curves
re-assemble it in random forward/reversed segments, then place new peaks
(position, contrast, width, optional second peak, optional mirror).
"""
import math
import random
import numpy as np

import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_CANDS = [_os.environ.get("FH_CASE15", ""),
          _os.path.join(_HERE, "..", "TechArena_France_2026_Optical_Starter_Kit", "usecase", "case15.txt"),
          _os.path.join(_HERE, "TechArena_France_2026_Optical_Starter_Kit", "usecase", "case15.txt"),
          "/home/claude/kit_raw/TechArena_France_2026_Optical_Starter_Kit/usecase/case15.txt"]
_CASE = next(p for p in _CANDS if p and _os.path.exists(p))
_v = [int(t) for t in open(_CASE).read().split()]
Y = np.array(_v[2:], float)
X = np.arange(len(Y))
F0, P0, WP0, A0, PK0, W0 = 6906.2, 5276.1, 54.7, 21789.8, 77.1, 15.5
MODEL = F0 + P0 * np.exp(-0.5 * ((X - PK0) / WP0) ** 2) + A0 * np.exp(-0.5 * ((X - PK0) / W0) ** 2)
R = Y - MODEL                      # real texture residual (incl. decaying start)
START = R[:40].copy()              # decaying start segment
BODY = R[150:].copy()              # pure background texture


def _texture(rng, n, start=True):
    parts = [START * rng.uniform(0.3, 1.3)] if start else []
    total = sum(len(p) for p in parts)
    while total < n:
        L = rng.randint(40, 160)
        s = rng.randint(0, len(BODY) - L)
        seg = BODY[s:s + L].copy()
        if rng.random() < 0.5:
            seg = seg[::-1]
        seg = seg * rng.uniform(0.6, 1.4)
        if parts:
            seg = seg - seg[0] + parts[-1][-1] + rng.gauss(0, 40)   # continuous join
        parts.append(seg)
        total += L
    t = np.concatenate(parts)[:n]
    return t - np.median(t)


def make_curve(rng, contrast=(2.0, 5.0), pos=(0.03, 0.97), width=(10, 25), second=None,
               mirror=False, tex_scale=(0.7, 1.4), extra_noise=0.0, start=True):
    n = rng.randint(400, 1000)
    F = rng.uniform(4000, 9000)
    scale = F / F0
    A = F * rng.uniform(*contrast)
    w = rng.uniform(*width)
    p = rng.uniform(*pos) * (n - 1)
    P = A * rng.uniform(0.15, 0.35)
    wp = w * rng.uniform(2.5, 4.5)
    x = np.arange(n)
    y = F + P * np.exp(-0.5 * ((x - p) / wp) ** 2) + A * np.exp(-0.5 * ((x - p) / w) ** 2)
    if second:
        lo, hi, sep_lo, sep_hi = second
        sep = rng.uniform(sep_lo, sep_hi) * rng.choice([-1, 1])
        q = p + sep
        if not 0 <= q < n:
            q = p - sep
        if 0 <= q < n:
            A2 = A * rng.uniform(lo, hi); w2 = rng.uniform(*width)
            y = y + A2 * np.exp(-0.5 * ((x - q) / w2) ** 2) + 0.25 * A2 * np.exp(-0.5 * ((x - q) / (3.5 * w2)) ** 2)
    y = y + _texture(rng, n, start) * scale * rng.uniform(*tex_scale)
    if extra_noise:
        y = y + np.array([rng.gauss(0, extra_noise * A) for _ in range(n)])
    if mirror:
        y = y[::-1]
    return [max(0, int(round(v))) for v in y]


FAMILIES = {
    "T_hi_early": lambda r: make_curve(r, (2.0, 5.0), (0.02, 0.2)),
    "T_hi_mid": lambda r: make_curve(r, (2.0, 5.0), (0.2, 0.7)),
    "T_hi_late": lambda r: make_curve(r, (2.0, 5.0), (0.7, 0.98)),
    "T_mid_early": lambda r: make_curve(r, (0.8, 2.0), (0.02, 0.2)),
    "T_mid_mid": lambda r: make_curve(r, (0.8, 2.0), (0.2, 0.7)),
    "T_mid_late": lambda r: make_curve(r, (0.8, 2.0), (0.7, 0.98)),
    "T_lo_any": lambda r: make_curve(r, (0.3, 0.8), (0.02, 0.98)),
    "T_narrow": lambda r: make_curve(r, (1.0, 5.0), (0.05, 0.95), width=(4, 9)),
    "T_wide": lambda r: make_curve(r, (1.0, 5.0), (0.05, 0.95), width=(25, 60)),
    "T_mirror": lambda r: make_curve(r, (1.0, 5.0), (0.02, 0.6), mirror=True),
    "T_tex_hi": lambda r: make_curve(r, (1.0, 5.0), (0.05, 0.95), tex_scale=(1.5, 3.0)),
    "T_noisy": lambda r: make_curve(r, (1.0, 5.0), (0.05, 0.95), extra_noise=0.01),
    "T_nostart": lambda r: make_curve(r, (1.0, 5.0), (0.05, 0.95), start=False),
    "T_2nd_lower_near": lambda r: make_curve(r, (1.0, 5.0), (0.05, 0.95), second=(0.4, 0.85, 60, 150)),
    "T_2nd_lower_far": lambda r: make_curve(r, (1.0, 5.0), (0.05, 0.95), second=(0.4, 0.85, 150, 400)),
    "T_2nd_higher_near": lambda r: make_curve(r, (1.0, 5.0), (0.05, 0.95), second=(1.05, 1.6, 60, 150)),
    "T_2nd_higher_far": lambda r: make_curve(r, (1.0, 5.0), (0.05, 0.95), second=(1.05, 1.6, 150, 400)),
}


def make(family, seed, count):
    rng = random.Random(f"{family}:{seed}")
    return [FAMILIES[family](rng) for _ in range(count)]
