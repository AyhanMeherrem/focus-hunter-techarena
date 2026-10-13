"""Counterfactual labels for approach-step decisions under v46b: replay a case with one eligible
step doubled (gap not filled).  Up to K random eligible steps per case (fixed RNG)."""
import sys, numpy as np, random
from multiprocessing import Pool
import fhx, gensg
K = 8
_M = {}
def mod():
    if "m" not in _M:
        m = fhx.load("sg", gensg.source())
        def sgate(self, index, value, step, target):
            self._sc += 1
            if self._force == self._sc: return min(self.length - 1, index + 2 * step)
            if self._force is None: self._ev.append((self._sc, self.sfeat(index, value, step)))
            return target
        m._Search.sgate = sgate
        oi = m._Search.__init__
        def init(self, n):
            oi(self, n); self._sc = 0; self._force = _M.get("force"); self._ev = []; _M["S"] = self
        m._Search.__init__ = init
        _M["m"] = m
    return _M["m"]
def play(arr, force=None):
    _M["force"] = force; m = mod(); r, _ = fhx.run(m, arr); return r[0], _M["S"]._ev
def job(a):
    ln, f, seed, cnt = a; rows = []; rng = random.Random(hash((ln, f, seed)) & 0xffffffff)
    for arr in fhx.LIBS[ln].make(f, seed, cnt):
        s0, ev = play(arr)
        for k, feat in (rng.sample(ev, K) if len(ev) > K else ev):
            s1, _ = play(arr, k); rows.append(list(feat) + [s1 - s0, s0, s1, len(arr)])
    return a, np.array(rows, float)
if __name__ == "__main__":
    seed, cnt, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; libs = sys.argv[4] if len(sys.argv) > 4 else "orxtpsgh"
    jobs = [(l, f, seed, cnt if l != "h" else 2 * cnt) for l in libs for f in fhx.LIBS[l].FAMILIES]
    X = []; FAM = []
    with Pool(2) as p:
        for a, r in p.imap_unordered(job, jobs, chunksize=1):
            if len(r): X.append(r); FAM += [f"{a[0]}:{a[1]}"] * len(r)
    X = np.vstack(X); np.savez(out, X=X[:, :-4], Y=X[:, -4:], fam=np.array(FAM))
    print("olay", len(X), "cift-adim-iyi oran", (X[:, -4] > 0).mean().round(3), "ort A", X[:, -4].mean().round(2),
          "kayip", int(((X[:, -2] == 0) & (X[:, -3] > 0)).sum()))
