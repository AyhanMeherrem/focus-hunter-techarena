"""Broad library of autofocus-like curve families for platform calibration.

Every generator returns a list of non-negative ints with 400 <= n <= 1000.
Families are deliberately diverse; the calibration decides their weights.
"""
import math
import random


def _g(x, p, w):
    return math.exp(-0.5 * ((x - p) / w) ** 2)


def _finish(f, rng, sigma, base, scale=1.0, hetero=0.0, impulses=0.0):
    out = []
    for x, v in enumerate(f):
        s = sigma + hetero * v
        y = base + scale * v + (rng.gauss(0, s) if s > 0 else 0.0)
        if impulses and rng.random() < impulses:
            y += rng.choice([-1, 1]) * rng.uniform(0.2, 0.6) * scale
        out.append(max(0, int(round(y))))
    return out


def _n(rng):
    return rng.randint(400, 1000)


A = 1000.0


def single(rng, snr):
    n = _n(rng); p = rng.uniform(0.08, 0.92) * n; w = rng.uniform(12, 80)
    f = [A * _g(x, p, w) for x in range(n)]
    return _finish(f, rng, A / snr if snr else 0, rng.uniform(50, 400))


def two_peaks(rng, sep_lo, sep_hi, second_higher, dip, snr=60):
    """dip: 'deep' valley or 'shallow' shoulder between the peaks."""
    n = _n(rng)
    w1 = rng.uniform(12, 50); w2 = rng.uniform(12, 50)
    sep = rng.uniform(sep_lo, sep_hi)
    p1 = rng.uniform(0.05, 0.9) * n
    p2 = p1 + sep
    if p2 > n - 5:
        p1 = max(5, n - 5 - sep); p2 = p1 + sep
    h1, h2 = (rng.uniform(0.55, 0.92), 1.0) if second_higher else (1.0, rng.uniform(0.55, 0.92))
    if dip == "shallow":
        w1 = w2 = sep * rng.uniform(0.45, 0.7)
    f = [A * (h1 * _g(x, p1, w1) + h2 * _g(x, p2, w2)) for x in range(n)]
    return _finish(f, rng, A / snr, rng.uniform(50, 300))


def plateau(rng, snr):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(20, 70)
    f = [A * math.exp(-0.5 * (abs(x - p) / w) ** 6) for x in range(n)]
    return _finish(f, rng, A / snr if snr else 0, 200)


def low_light(rng):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(20, 80)
    amp = rng.uniform(3, 12)
    return [max(0, int(round(rng.uniform(1, 4) + amp * _g(x, p, w) + rng.gauss(0, 0.8)))) for x in range(n)]


def clipped_floor(rng):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(20, 70)
    return [max(0, int(round(A * _g(x, p, w) - 80 + rng.gauss(0, 6)))) for x in range(n)]


def late_peak(rng, snr):
    n = _n(rng); p = rng.uniform(0.85, 0.99) * n; w = rng.uniform(15, 60)
    f = [A * _g(x, p, w) for x in range(n)]
    return _finish(f, rng, A / snr, 200)


def early_peak(rng, snr):
    n = _n(rng); p = rng.uniform(0.0, 0.08) * n; w = rng.uniform(15, 60)
    f = [A * _g(x, p, w) for x in range(n)]
    return _finish(f, rng, A / snr, 200)


def asym(rng, snr):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n
    wl = rng.uniform(10, 90); wr = rng.uniform(10, 90)
    f = [A * _g(x, p, wl if x < p else wr) for x in range(n)]
    return _finish(f, rng, A / snr, 200)


def narrow(rng):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(2, 7)
    f = [A * _g(x, p, w) for x in range(n)]
    return _finish(f, rng, A / 100, 200)


def spike_on_base(rng, snr):
    """Brenner-like: narrow sharp core on a broad base."""
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n
    wb = rng.uniform(50, 140); wn = rng.uniform(3, 9)
    f = [A * (0.5 * _g(x, p, wb) + 0.5 * _g(x, p + rng.uniform(-1, 1), wn)) for x in range(n)]
    return _finish(f, rng, A / snr, 200)


def ringing(rng):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(8, 35)
    f = []
    for x in range(n):
        u = (x - p) / w
        f.append(A * (0.5 + 0.5 * (math.sin(u) / u if u else 1.0)))
    return _finish(f, rng, A / 80, 0)


def hetero(rng):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(15, 70)
    f = [A * _g(x, p, w) for x in range(n)]
    return _finish(f, rng, A / 200, 200, hetero=0.06)


def impulsive(rng):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(15, 70)
    f = [A * _g(x, p, w) for x in range(n)]
    return _finish(f, rng, A / 100, 200, impulses=0.01)


def cauchy(rng, snr):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(5, 40)
    f = [A / (1 + ((x - p) / w) ** 2) for x in range(n)]
    return _finish(f, rng, A / snr, 100)


def monotone_up(rng):
    n = _n(rng); k = rng.uniform(0.5, 3)
    f = [A * (x / n) ** k for x in range(n)]
    return _finish(f, rng, A / 100, 100)


def monotone_down(rng):
    n = _n(rng); k = rng.uniform(0.5, 3)
    f = [A * (1 - x / n) ** k for x in range(n)]
    return _finish(f, rng, A / 100, 100)


def constant(rng):
    n = _n(rng)
    return [rng.randint(0, 3000)] * n


def trend_peak(rng):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(15, 60)
    s = rng.uniform(-0.6, 0.6)
    f = [A * _g(x, p, w) + s * x for x in range(n)]
    return _finish(f, rng, A / 60, 400)


def pure_noise(rng):
    n = _n(rng)
    return [max(0, int(rng.gauss(500, 30))) for _ in range(n)]


def multi(rng):
    n = _n(rng); k = rng.randint(3, 5)
    peaks = [(rng.uniform(0.05, 0.95) * n, rng.uniform(8, 40), rng.uniform(0.4, 1.0)) for _ in range(k)]
    f = [A * sum(h * _g(x, p, w) for p, w, h in peaks) for x in range(n)]
    return _finish(f, rng, A / 60, 150)


def wide_noisy(rng):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(80, 200)
    f = [A * _g(x, p, w) for x in range(n)]
    return _finish(f, rng, A / 25, 200)


FAMILIES = {
    "single_clean": lambda r: single(r, 0),
    "single_snr30": lambda r: single(r, 30),
    "single_snr10": lambda r: single(r, 10),
    "single_snr4": lambda r: single(r, 4),
    "fgbg_deep_near_2nd": lambda r: two_peaks(r, 60, 140, True, "deep"),
    "fgbg_deep_far_2nd": lambda r: two_peaks(r, 140, 260, True, "deep"),
    "fgbg_first_higher": lambda r: two_peaks(r, 60, 260, False, "deep"),
    "fgbg_shallow_2nd": lambda r: two_peaks(r, 100, 220, True, "shallow"),
    "fgbg_shallow_1st": lambda r: two_peaks(r, 100, 220, False, "shallow"),
    "plateau_noisy": lambda r: plateau(r, 40),
    "low_light": low_light,
    "clipped_floor": clipped_floor,
    "late_peak": lambda r: late_peak(r, 40),
    "early_peak": lambda r: early_peak(r, 40),
    "asym": lambda r: asym(r, 40),
    "narrow": narrow,
    "spike_on_base": lambda r: spike_on_base(r, 40),
    "ringing": ringing,
    "hetero": hetero,
    "impulsive": impulsive,
    "cauchy": lambda r: cauchy(r, 40),
    "monotone_up": monotone_up,
    "monotone_down": monotone_down,
    "constant": constant,
    "trend_peak": trend_peak,
    "pure_noise": pure_noise,
    "multi": multi,
    "wide_noisy": wide_noisy,
}


def make(family, seed, count):
    rng = random.Random(f"{family}:{seed}")
    return [FAMILIES[family](rng) for _ in range(count)]


def poisson_like(rng, k):
    n = _n(rng); p = rng.uniform(0.08, 0.92) * n; w = rng.uniform(12, 80)
    base = rng.uniform(50, 400)
    out = []
    for x in range(n):
        v = base + A * _g(x, p, w)
        out.append(max(0, int(round(v + rng.gauss(0, k * math.sqrt(v))))))
    return out


def late_weak(rng, snr):
    n = _n(rng); p = rng.uniform(0.55, 0.95) * n; w = rng.uniform(15, 70)
    f = [A * _g(x, p, w) for x in range(n)]
    return _finish(f, rng, A / snr, rng.uniform(50, 400))


def drift_floor(rng):
    n = _n(rng); p = rng.uniform(0.1, 0.9) * n; w = rng.uniform(15, 70)
    ph = rng.uniform(0, 6.28); per = rng.uniform(150, 600); amp = rng.uniform(50, 200)
    f = [A * _g(x, p, w) + amp * math.sin(ph + 6.28 * x / per) for x in range(n)]
    return _finish(f, rng, A / 30, 400)


FAMILIES.update({
    "single_snr2": lambda r: single(r, 2),
    "poisson_k1": lambda r: poisson_like(r, 1.0),
    "poisson_k3": lambda r: poisson_like(r, 3.0),
    "late_weak_snr6": lambda r: late_weak(r, 6),
    "drift_floor": drift_floor,
})
