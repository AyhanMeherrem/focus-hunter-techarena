"""Aile koşullu adım tavanı (KNN/kümeleme fikrinin kâhin üst sınırı).
Yeniden eğitimsiz. v67'nin next_step çıktısı k ile ölçeklenir, ama yalnız hedefin uzağında
(current + yeni adım < t - M) uygulanır; hedefe yakın her şey v67 ile aynı.
python3 aile_adim.py BASE.py TOHUM ADET LIBS M k1,k2,...  -> ../sp/aile_adim_{seed}.npz
Satır başı: her k için (puan, Q, O, sıfır)."""
import sys, os, numpy as np
from multiprocessing import Pool
import fhx

G = {}


def mod(base, M):
    if "m" in G:
        return G["m"]
    m = fhx.load(base); S = m._Search; old = S.next_step

    def ns(self, *z):
        r = old(self, *z); k = G["k"]
        if k == 1.0 or r <= 1:
            return r
        r2 = max(2, int(round(r * k)))
        return r2 if self.current + r2 < G["t"] - M else r
    S.next_step = ns; G["m"] = m; return m


def job(a):
    base, ln, fam, seed, cnt, M, ks = a
    m = mod(base, M); rows = []
    for arr in fhx.LIBS[ln].make(fam, seed, cnt):
        G["t"] = fhx.target_of(arr); row = []
        for k in ks:
            G["k"] = k
            (sc, Q, D, R, O, d), _ = fhx.run(m, arr)
            row.append((sc, Q, O, 1 if sc == 0 else 0))
        rows.append(row)
    return ln, fam, np.array(rows, float)


if __name__ == "__main__":
    base, seed, cnt, libs, M = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
    ks = [1.0] + [float(x) for x in sys.argv[6].split(",")]
    jobs = [(base, l, f, seed, cnt if l != "h" else 2 * cnt, M, ks) for l in libs for f in fhx.LIBS[l].FAMILIES]
    V, LB, FM = [], [], []
    with Pool(2) as p:
        for ln, fam, v in p.imap_unordered(job, jobs, chunksize=1):
            V.append(v); LB += [ln] * len(v); FM += [f"{ln}:{fam}"] * len(v)
    os.makedirs("../sp", exist_ok=True)
    out = f"../sp/aile_adim_{seed}.npz"
    np.savez(out, V=np.concatenate(V), lib=np.array(LB), fam=np.array(FM), ks=np.array(ks))
    print("yazildi", out, len(LB))
