"""Near-peak structure families (what lib3 lacks: lib3 texture comes from far background).
Real focus curves can have shoulders, double tops and side lobes next to the main maximum."""
import random, math
import numpy as np
import lib3

def _base(rng, contrast=(1.0, 5.0), pos=(0.05, 0.95), width=(10, 25)):
    n = rng.randint(400, 1000); F = rng.uniform(4000, 9000); scale = F / lib3.F0
    A = F * rng.uniform(*contrast); w = rng.uniform(*width); p = rng.uniform(*pos) * (n - 1)
    P = A * rng.uniform(0.15, 0.35); wp = w * rng.uniform(2.5, 4.5)
    x = np.arange(n)
    y = F + P * np.exp(-0.5 * ((x - p) / wp) ** 2) + A * np.exp(-0.5 * ((x - p) / w) ** 2)
    y = y + lib3._texture(rng, n, True) * scale * rng.uniform(0.7, 1.4)
    return x, y, p, w, A

def shoulder(rng, side):
    x, y, p, w, A = _base(rng)
    off = rng.uniform(0.8, 2.2) * w * side; a = A * rng.uniform(0.15, 0.45); ws = w * rng.uniform(0.3, 0.6)
    return y + a * np.exp(-0.5 * ((x - (p + off)) / ws) ** 2)

def doubletop(rng):
    x, y, p, w, A = _base(rng)
    off = rng.uniform(0.6, 1.4) * w * rng.choice([-1, 1]); a = A * rng.uniform(0.6, 1.05)
    y = y - A * np.exp(-0.5 * ((x - p) / w) ** 2)
    w1 = w * rng.uniform(0.4, 0.7)
    return y + A * np.exp(-0.5 * ((x - p) / w1) ** 2) + a * np.exp(-0.5 * ((x - p - off) / w1) ** 2)

def ring(rng):
    x, y, p, w, A = _base(rng)
    u = (x - p) / (w * 0.8)
    lobes = np.where(np.abs(u) < 1e-9, 0.0, np.sin(np.pi * u) / (np.pi * u + 1e-12)) ** 2
    lobes = lobes * (np.abs(u) > 1.0)
    return y + A * rng.uniform(1.0, 3.0) * lobes

def ripple(rng):
    """small structured ripples on the peak itself (period ~ few samples)"""
    x, y, p, w, A = _base(rng)
    env = np.exp(-0.5 * ((x - p) / (2 * w)) ** 2)
    return y + A * rng.uniform(0.03, 0.10) * env * np.sin(2 * np.pi * x / rng.uniform(4, 12) + rng.uniform(0, 6.28))

FAMILIES = {k: (lambda g: (lambda r: [max(0, int(round(v))) for v in g(r)]))(g) for k, g in [
    ("S_shoulder_L", lambda r: shoulder(r, -1)), ("S_shoulder_R", lambda r: shoulder(r, 1)),
    ("S_doubletop", doubletop), ("S_ring", ring), ("S_ripple", ripple)]}

def make(family, seed, count):
    rng = random.Random(f"{family}:{seed}")
    return [FAMILIES[family](rng) for _ in range(count)]
