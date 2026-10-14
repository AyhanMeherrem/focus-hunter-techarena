"""Okuma kırılımı: tarama (tepeye kadar / tepeden sonra), dolgu, rafine; rafine yolu."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ev, fhx
_M = {}
def job(a):
    path, ln, fam, seed, cnt = a
    if path not in _M:
        m = ev.load(path); S = m._Search; orf = S.refine
        def ref(self):
            self._qscan = self.queries; self._nf = len(self.fills); self._cur0 = self.current
            return orf(self)
        S.refine = ref
        oi = S.__init__
        def init(self, length):
            oi(self, length); _M["last"] = self
        S.__init__ = init
        _M[path] = m
    m = _M[path]; out = []
    for i, arr in enumerate(fhx.LIBS[ln].make(fam, seed, cnt)):
        (sc, Q, D, R, O, d), p = fhx.run(m, arr); s = _M["last"]; t = fhx.target_of(arr)
        fw = [x for x, _ in s.forward]
        pre = sum(1 for x in fw if x <= t); post = sum(1 for x in fw if x > t)
        out.append([sc, Q, R, O, pre, post, getattr(s, "_nf", 0), Q - getattr(s, "_qscan", Q), t, len(arr), int(fhx.is_multi(fam)), "tpsgh".find(ln) >= 0])
    return out
if __name__ == "__main__":
    path = sys.argv[1]; seeds = ev.parse_seeds(sys.argv[2])
    jobs = [(path, ln, f, s, 30) for ln in "orxtpsgh" for f in fhx.LIBS[ln].FAMILIES for s in seeds]
    from multiprocessing import Pool
    rows = []
    with Pool(14) as pool:
        for r in pool.imap_unordered(job, jobs, chunksize=1): rows += r
    A = np.array(rows, float)
    for nm, m in [("tümü", np.ones(len(A), bool)), ("real", A[:, 11] > 0)]:
        s = m & (A[:, 0] > 0) & (A[:, 10] == 0)
        print(f"{nm}: Q {A[s,1].mean():.1f} = tarama tepeye kadar {A[s,4].mean():.1f} + tepeden sonra {A[s,5].mean():.1f} + dolgu {A[s,6].mean():.1f} + rafine {A[s,7].mean():.1f} | hedef konumu ort {A[s,8].mean():.0f} | R {A[s,2].mean():.2f} O {A[s,3].mean():.1f}")
        # tepeye kadar adım başına konum
        print(f"   tepeye kadar ortalama adım {np.mean(A[s,8]/np.maximum(A[s,4],1)):.1f} konum/okuma; tepeden sonra O/okuma {np.mean(A[s,3]/np.maximum(A[s,5],1)):.1f}")
