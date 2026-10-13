"""Perturbation families on top of lib3 base curves: plausible platform phenomena
that a single-case sample cannot show (dropouts, dark start, tilted baseline,
deep dips, near-zero floor)."""
import random, numpy as np
import lib3
BASES = ["T_mid_early", "T_mirror", "T_wide", "T_hi_mid", "T_hi_early", "T_mid_mid"]

def _base(rng):
    f = rng.choice(BASES)
    return np.array(lib3.FAMILIES[f](rng), float)

def _floor(y):
    return float(np.percentile(y, 30))

def p_drop(rng):
    y = _base(rng); n = len(y); F = _floor(y)
    for i in rng.sample(range(n), max(1, int(n * rng.uniform(0.01, 0.04)))):
        y[i] *= rng.uniform(0.0, 0.5)
    return y

def p_dark(rng):
    y = _base(rng); n = len(y); F = _floor(y)
    L = int(n * rng.uniform(0.05, 0.25)); lo = rng.uniform(0.05, 0.5)
    ramp = lo + (1 - lo) * np.clip(np.arange(n) / max(L, 1), 0, 1)
    return y * ramp

def p_tilt(rng):
    y = _base(rng); n = len(y); F = _floor(y)
    a, b = rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6)
    return y + F * (a + (b - a) * np.arange(n) / (n - 1))

def p_dips(rng):
    y = _base(rng); n = len(y); F = _floor(y)
    for _ in range(rng.randint(1, 4)):
        c = rng.randint(0, n - 1); w = rng.uniform(2, 10); d = rng.uniform(0.3, 0.8)
        y = y - d * F * np.exp(-0.5 * ((np.arange(n) - c) / w) ** 2)
    return y

def p_lowF(rng):
    y = _base(rng); F = _floor(y); k = rng.uniform(0.3, 0.8)
    return y - k * F

def p_drift(rng):
    y = _base(rng); n = len(y); F = _floor(y)
    t = np.arange(n); amp = rng.uniform(0.2, 0.6) * F; per = rng.uniform(150, 600); ph = rng.uniform(0, 6.28)
    return y + amp * np.sin(2 * np.pi * t / per + ph)

def p_none(rng):
    return _base(rng)

FAMILIES = {k: (lambda g: (lambda r: [max(0, int(round(v))) for v in g(r)]))(g)
            for k, g in [("P_none", p_none), ("P_drop", p_drop), ("P_dark", p_dark), ("P_tilt", p_tilt),
                         ("P_dips", p_dips), ("P_lowF", p_lowF), ("P_drift", p_drift)]}

def p_edge0(rng):
    """Peak at the very start (lens in focus at one extreme): partial peak, real texture."""
    return np.array(lib3.make_curve(rng, (1.0, 5.0), (0.0, 0.012)), float)

def p_edge1(rng):
    """Peak at the very end."""
    return np.array(lib3.make_curve(rng, (1.0, 5.0), (0.988, 1.0)), float)

def p_edge0lo(rng):
    return np.array(lib3.make_curve(rng, (0.6, 1.5), (0.0, 0.012)), float)

FAMILIES.update({k: (lambda g: (lambda r: [max(0, int(round(v))) for v in g(r)]))(g)
                 for k, g in [("P_edge0", p_edge0), ("P_edge1", p_edge1), ("P_edge0lo", p_edge0lo)]})


def make(family, seed, count):
    rng = random.Random(f"{family}:{seed}")
    return [FAMILIES[family](rng) for _ in range(count)]
