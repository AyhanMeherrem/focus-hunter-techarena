"""Structure grid: a LOWER local maximum is met first, the global maximum follows after a
valley. Parametrised by separation (indices) and height ratio of the first peak. Real texture.
This is the scene class the platform punished (v24) and rewarded (v26)."""
import random
import numpy as np
import lib3

def two(rng, sep, ratio, w1r=(0.4, 1.0)):
    n = rng.randint(400, 1000); F = rng.uniform(4000, 9000); scale = F / lib3.F0
    A = F * rng.uniform(1.0, 5.0); w = rng.uniform(8, 22)
    s = rng.uniform(*sep); p = rng.uniform(0.05, 0.9) * (n - 1)
    p1 = p - s
    if p1 < 3:
        p1 = 3; p = p1 + s
    if p >= n - 3:
        p = n - 4; p1 = p - s
    x = np.arange(n)
    P = A * rng.uniform(0.15, 0.35); wp = (w + s / 2) * rng.uniform(2.0, 3.5)
    w1 = w * rng.uniform(*w1r)
    y = F + P * np.exp(-0.5 * ((x - (p + p1) / 2) / wp) ** 2) + A * np.exp(-0.5 * ((x - p) / w) ** 2) \
        + A * rng.uniform(*ratio) * np.exp(-0.5 * ((x - p1) / w1) ** 2)
    y = y + lib3._texture(rng, n, True) * scale * rng.uniform(0.7, 1.4)
    return [max(0, int(round(v))) for v in y]

SEPS = {"s15": (12, 25), "s35": (25, 45), "s60": (45, 75), "s100": (75, 130)}
RATS = {"r70": (0.55, 0.8), "r90": (0.8, 0.97)}
FAMILIES = {f"G_{a}_{b}": (lambda sa, rb: (lambda r: two(r, sa, rb)))(sa, rb) for a, sa in SEPS.items() for b, rb in RATS.items()}

def make(family, seed, count):
    rng = random.Random(f"{family}:{seed}")
    return [FAMILIES[family](rng) for _ in range(count)]
