"""Counterfactual labels for every climb-fill decision of a policy: replay the case with that one fill
batch skipped (everything else unchanged).  Row = ffeat + [A = score(skip) - score(fill), s0, s1, n]."""
import sys, os, numpy as np
from multiprocessing import Pool
import fhx, genfg
_M = {}
def mod():
    if "m" not in _M:
        m = fhx.load("fg", genfg.source())
        orig = m._Search.fgate
        def fgate(self, index, value, target):
            ok = orig(self, index, value, target)
            if not ok: return False
            self._fc += 1
            if self._force == self._fc: return False
            if self._force is None: self._ev.append((self._fc, self.ffeat(index, value, target)))
            return True
        m._Search.fgate = fgate
        oi = m._Search.__init__
        def init(self, n):
            oi(self, n); self._fc = 0; self._force = _M.get("force"); self._ev = []; _M["S"] = self
        m._Search.__init__ = init
        _M["m"] = m
    return _M["m"]
def play(arr, force=None):
    _M["force"] = force; m = mod(); r, _ = fhx.run(m, arr); return r[0], _M["S"]._ev
def job(a):
    ln, f, seed, cnt = a; rows = []
    for arr in fhx.LIBS[ln].make(f, seed, cnt):
        s0, ev = play(arr)
        for k, feat in ev:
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
    print("olay", len(X), "atla-iyi oran", (X[:, -4] > 0).mean().round(3), "ort A", X[:, -4].mean().round(2),
          "kayip(atla sifirlar)", int(((X[:, -2] == 0) & (X[:, -3] > 0)).sum()))
