"""Kahin deneyi: hedefe uzakken (x < t-M) adımı S'ye zorla; tavanı ölç. python oracle_step.py sol.py S M"""
import sys, ev, fhx, numpy as np
from multiprocessing import Pool
P, SS, MM = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
G = {}
def job(a):
    fam, seed = a
    m = ev.load(P); S = m._Search
    if not hasattr(S, "_ons"):
        S._ons = S.next_step
        def ns(self, *z):
            r = S._ons(self, *z)
            if self.current + max(r, SS) < G["t"] - MM:
                return max(r, SS)
            return r
        S.next_step = ns
    out = []
    for arr in fhx.LIBS["r"].make(fam, seed, 30):
        t = fhx.target_of(arr); G["t"] = -10**9
        a0 = fhx.run(m, arr)[0]; G["t"] = t
        a1 = fhx.run(m, arr)[0]
        if t >= 15: out.append(list(a0) + list(a1))
    return out
if __name__ == "__main__":
    jobs = [(f, s) for f in fhx.LIBS["r"].FAMILIES for s in (894, 895, 896)]
    with Pool(14) as pool:
        R = np.array(sum(pool.map(job, jobs), []), float)
    a, b = R[:, 0], R[:, 6]; both = (a > 0) & (b > 0)
    print(f"S{SS} M{MM}: ort {np.mean(b-a):+.2f}  E {np.mean((b-a)[both]):+.2f}  k{((a>0)&(b==0)).sum()} r{((a==0)&(b>0)).sum()}  dQ {np.mean((R[:,7]-R[:,1])[both]):+.1f} dO {np.mean((R[:,10]-R[:,4])[both]):+.1f} dR {np.mean((R[:,9]-R[:,3])[both]):+.2f}")
