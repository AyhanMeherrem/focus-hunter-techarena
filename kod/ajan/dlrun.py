"""dgate tetiklenme anı özellikleri: python dlrun.py sol.py SEEDS CNT out.npz"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ev, fhx
_M = {}
def job(a):
    path, ln, fam, seed, cnt = a
    if path not in _M:
        m = ev.load(path); S = m._Search; od = S.dgate
        def dg(self, index, value, distance):
            r = od(self, index, value, distance)
            fl = self.floor_level(); h = self.best_value - fl
            f = self.pfeat(index, value)
            rec = (r, distance, (self.best_value - self.minimum) / max(fl, 1.0), m._sigma(self.forward) / max(h, 1),
                   f[5], f[6], f[7], f[8], index / self.length, self.length, self.queries)
            self._dg.append(rec)
            return r
        S.dgate = dg
        oi = S.__init__
        def init(self, length):
            oi(self, length); self._dg = []; _M["last"] = self
        S.__init__ = init
        _M[path] = m
    m = _M[path]; out = []
    for i, arr in enumerate(fhx.LIBS[ln].make(fam, seed, cnt)):
        fhx.run(m, arr); s = _M["last"]
        fired = [x for x in s._dg if x[0]]
        out.append([f"{ln}:{fam}:{seed}:{i}"] + (list(fired[0][1:]) if fired else [None] * 10))
    return out
if __name__ == "__main__":
    path, seeds, cnt, outp = sys.argv[1], ev.parse_seeds(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    jobs = [(path, ln, f, s, cnt) for ln in "orxtpsgh" for f in fhx.LIBS[ln].FAMILIES for s in seeds]
    from multiprocessing import Pool
    rows = []
    with Pool(14) as pool:
        for r in pool.imap_unordered(job, jobs, chunksize=1):
            rows += r
    import pickle; pickle.dump(rows, open(outp, "wb")); print(len(rows))
