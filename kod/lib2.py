"""Realistic autofocus curve families modelled on the starter-kit sample.

Fitted on usecase/case15.txt (n=598, target 79):
  far floor F ~ 6900, pedestal ~ 0.24*A wide (~3.5x main width) centred on the
  peak, main peak A ~ 21800 with sigma ~ 15.5, pixel noise ~ 0.2% of A,
  structured texture (bumps and dips) ~ 5-8% of A, a few single-sample spikes,
  a slowly decaying background on the left.
Families vary contrast (A/F), texture level, peak position and a second peak.
"""
import math
import random


def _g(x, p, w):
    return math.exp(-0.5 * ((x - p) / w) ** 2)


def realistic(rng, contrast=(2.0, 5.0), texture=(0.03, 0.08), pos=(0.05, 0.95),
              second=None, width=(8, 30), noise=(0.0015, 0.004), n=None, drift=(-0.1, 0.4)):
    n = n or rng.randint(400, 1000)
    F = rng.uniform(3000, 9000)
    A = F * rng.uniform(*contrast)
    w = rng.uniform(*width)
    p = rng.uniform(*pos) * (n - 1)
    P = A * rng.uniform(0.1, 0.35)
    wp = w * rng.uniform(2.5, 5.0)
    tex = A * rng.uniform(*texture)
    sig = A * rng.uniform(*noise)
    # slow background drift (decaying / sloped), up to ~40% of F
    drift_amp = F * rng.uniform(*drift)
    tau = rng.uniform(0.15, 0.6) * n
    # texture: many bumps and dips with widths 2-20
    bumps = []
    for _ in range(rng.randint(int(n / 40), int(n / 15))):
        bumps.append((rng.uniform(0, n), rng.uniform(1.5, 12),
                      tex * rng.uniform(-0.6, 1.0) * rng.uniform(0.3, 1.5)))
    spikes = {rng.randrange(n): A * rng.uniform(0.01, 0.04) * rng.choice([-1, 1, 1])
              for _ in range(rng.randint(1, 6))}
    sec = None
    if second:
        lo, hi, sep_lo, sep_hi = second
        sep = rng.uniform(sep_lo, sep_hi) * rng.choice([-1, 1])
        q = p + sep
        if not 0 <= q < n:
            q = p - sep
        if 0 <= q < n:
            sec = (q, A * rng.uniform(lo, hi), rng.uniform(*width))
    out = []
    for x in range(n):
        v = F + drift_amp * math.exp(-x / tau) + P * _g(x, p, wp) + A * _g(x, p, w)
        if sec:
            v += sec[1] * _g(x, sec[0], sec[2]) + 0.25 * sec[1] * _g(x, sec[0], sec[2] * 3.5)
        for c, bw, ba in bumps:
            if abs(x - c) < 5 * bw:
                v += ba * _g(x, c, bw)
        v += spikes.get(x, 0.0) + rng.gauss(0, sig)
        out.append(max(0, int(round(v))))
    return out


FAMILIES = {
    # contrast: A/F. high ~ the sample (3.2)
    "R_hi_tlo": lambda r: realistic(r, (2.0, 5.0), (0.02, 0.05)),
    "R_hi_thi": lambda r: realistic(r, (2.0, 5.0), (0.06, 0.12)),
    "R_mid_tlo": lambda r: realistic(r, (0.7, 2.0), (0.02, 0.05)),
    "R_mid_thi": lambda r: realistic(r, (0.7, 2.0), (0.06, 0.12)),
    "R_lo_tlo": lambda r: realistic(r, (0.25, 0.7), (0.02, 0.05)),
    "R_lo_thi": lambda r: realistic(r, (0.25, 0.7), (0.06, 0.15)),
    "R_vlo": lambda r: realistic(r, (0.08, 0.25), (0.05, 0.2)),
    "R_hi_early": lambda r: realistic(r, (2.0, 5.0), (0.03, 0.08), pos=(0.0, 0.12)),
    "R_hi_late": lambda r: realistic(r, (2.0, 5.0), (0.03, 0.08), pos=(0.85, 1.0)),
    "R_mid_early": lambda r: realistic(r, (0.7, 2.0), (0.03, 0.08), pos=(0.0, 0.12)),
    "R_mid_late": lambda r: realistic(r, (0.7, 2.0), (0.03, 0.08), pos=(0.85, 1.0)),
    "R_narrow": lambda r: realistic(r, (0.7, 5.0), (0.03, 0.08), width=(2, 7)),
    "R_wide": lambda r: realistic(r, (0.7, 5.0), (0.03, 0.08), width=(30, 80)),
    "R_noisy": lambda r: realistic(r, (0.7, 5.0), (0.03, 0.08), noise=(0.01, 0.04)),
    "R_2nd_lower_near": lambda r: realistic(r, (0.7, 5.0), (0.03, 0.08), second=(0.4, 0.85, 50, 150)),
    "R_2nd_lower_far": lambda r: realistic(r, (0.7, 5.0), (0.03, 0.08), second=(0.4, 0.85, 150, 400)),
    "R_2nd_close_far": lambda r: realistic(r, (0.7, 5.0), (0.03, 0.08), second=(0.85, 0.99, 150, 400)),
    "R_2nd_close_near": lambda r: realistic(r, (0.7, 5.0), (0.03, 0.08), second=(0.85, 0.99, 50, 150)),
}


def make(family, seed, count):
    rng = random.Random(f"{family}:{seed}")
    return [FAMILIES[family](rng) for _ in range(count)]


FAMILIES.update({
    # low / very-low contrast at various positions; drift start dominates early
    "R_lo_late": lambda r: realistic(r, (0.25, 0.7), (0.03, 0.08), pos=(0.6, 0.98)),
    "R_lo_early": lambda r: realistic(r, (0.25, 0.7), (0.03, 0.08), pos=(0.0, 0.2)),
    "R_vlo_late": lambda r: realistic(r, (0.08, 0.25), (0.03, 0.1), pos=(0.6, 0.98)),
    "R_vlo_early": lambda r: realistic(r, (0.08, 0.25), (0.03, 0.1), pos=(0.0, 0.2)),
    "R_mid_mid": lambda r: realistic(r, (0.7, 2.0), (0.03, 0.08), pos=(0.3, 0.6)),
    "R_hi_mid": lambda r: realistic(r, (2.0, 5.0), (0.03, 0.08), pos=(0.3, 0.6)),
    "R_vhi": lambda r: realistic(r, (5.0, 12.0), (0.02, 0.06)),
})


FAMILIES.update({
    # strong decaying start like the sample (start ~1.5-2.2x the floor)
    "D_hi_late": lambda r: realistic(r, (1.0, 5.0), (0.03, 0.08), pos=(0.35, 0.98), drift=(0.5, 1.2)),
    "D_lo_late": lambda r: realistic(r, (0.2, 1.0), (0.03, 0.08), pos=(0.35, 0.98), drift=(0.5, 1.2)),
    "D_hi_early": lambda r: realistic(r, (1.0, 5.0), (0.03, 0.08), pos=(0.02, 0.3), drift=(0.5, 1.2)),
    "D_lo_early": lambda r: realistic(r, (0.2, 1.0), (0.03, 0.08), pos=(0.02, 0.3), drift=(0.5, 1.2)),
})
