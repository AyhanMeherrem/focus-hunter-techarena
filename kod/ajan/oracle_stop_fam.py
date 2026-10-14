"""Kahin durma: tarama x >= t+K olunca (ilk kez) tarama durur; ince ayar normal. python oracle_stop.py sol.py K"""
import sys, ev, fhx, numpy as np
from multiprocessing import Pool
P, KK = sys.argv[1], int(sys.argv[2])
G = {}
def job(a):
    fam, seed = a
    m = ev.load(P); S = m._Search
    if not hasattr(S, "_om"):
        S._om = S.measure
        def meas(self, index, *z, **kw):
            v = S._om(self, index, *z, **kw)
            if G.get("on") and not z and not kw and index >= G["t"] + KK and not getattr(self, "_ostop", False):
                self._ostop = True
                raise StopIteration
            return v
        S.measure = meas
        osc = S.scan
        def scan(self):
            try:
                osc(self)
            except StopIteration:
                pass
        S.scan = scan
    out = []
    for arr in fhx.LIBS["r"].make(fam, seed, 30):
        t = fhx.target_of(arr); G["t"] = t
        G["on"] = False; a0 = fhx.run(m, arr)[0]
        G["on"] = True; a1 = fhx.run(m, arr)[0]
        if t >= 15: out.append(list(a0) + list(a1) + [fam])
    return out
if __name__ == "__main__":
    jobs = [(f, s) for f in fhx.LIBS["r"].FAMILIES for s in (894, 895, 896)]
    with Pool(14) as pool:
        L = sum(pool.map(job, jobs), []); FA = np.array([x[-1] for x in L]); R = np.array([x[:-1] for x in L], float)
    a, b = R[:, 0], R[:, 6]; both = (a > 0) & (b > 0)
    for f in sorted(set(FA)):
        mm = (FA == f) & both
        print(f.ljust(18), f"E {np.mean((b-a)[mm]):+6.1f}  O0 {np.mean(R[mm,4]):5.1f} -> {np.mean(R[mm,10]):5.1f}  k{((a>0)&(b==0)&(FA==f)).sum()}")
    print(f"K{KK}: ort {np.mean(b-a):+.2f}  E {np.mean((b-a)[both]):+.2f}  k{((a>0)&(b==0)).sum()} r{((a==0)&(b>0)).sum()}  dQ {np.mean((R[:,7]-R[:,1])[both]):+.1f} dO {np.mean((R[:,10]-R[:,4])[both]):+.1f} dR {np.mean((R[:,9]-R[:,3])[both]):+.2f} | O0 {np.mean(R[both,4]):.1f}")
