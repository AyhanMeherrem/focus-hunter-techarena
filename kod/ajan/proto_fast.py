"""Hızlı tarayıcı prototipi (P1): büyük adım + düşüşte dur + parabol + dar pencere, tek dönüş.
Amaç: v67'nin verim tavanını ölçmek. Sıfır güvenliği yok; yalnızca analiz için.
"""
import math

S_STEP = 16      # tarama adımı
DROP = 0.35      # kontrastın bu oranı kadar düşünce dur
WIN = 4          # parabol tepesi çevresinde okunacak yarıçap


def RunMotor(i):
    raise RuntimeError


def find_peak(n):
    samples = {}
    state = {"cur": 0}

    def rd(i):
        v = RunMotor(i)
        samples[i] = v
        state["cur"] = i
        return v

    i = 0
    best_i, best_v = 0, rd(0)
    lo = best_v
    while True:
        nxt = min(n - 1, i + S_STEP)
        if nxt == i:
            break
        v = rd(nxt); i = nxt
        lo = min(lo, v)
        if v > best_v:
            best_i, best_v = i, v
        h = best_v - lo
        if h > 0 and i - best_i >= S_STEP and best_v - v >= DROP * h and best_i > 0:
            break
        if i - best_i >= 180:
            break
        if i == n - 1:
            break
    # parabol (best'in komşu tarama örnekleri)
    xs = sorted(x for x in samples if abs(x - best_i) <= S_STEP)
    a = max([x for x in xs if x < best_i], default=None)
    c = min([x for x in xs if x > best_i], default=None)
    v0 = best_i
    if a is not None and c is not None:
        ya, yb, yc = samples[a], samples[best_i], samples[c]
        den = (ya - 2 * yb + yc)
        if den < 0:
            v0 = best_i + 0.5 * S_STEP * (ya - yc) / den
            v0 = int(round(min(c, max(a, v0))))
    lo_w, hi_w = max(0, v0 - WIN), min(n - 1, v0 + WIN)
    for x in range(hi_w, lo_w - 1, -1):
        if x not in samples:
            rd(x)
    b = max(samples, key=lambda x: (samples[x], -abs(2 * x - (n - 1))))
    if state["cur"] != b:
        rd(b)
    return 0
