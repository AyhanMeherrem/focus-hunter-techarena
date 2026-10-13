"""DAgger data for the deadline gate under the current policy (v51a): at every deadline check where
the gate says 'continue', replay with a forced stop.  Same features as the gate."""
import sys, numpy as np, fhx
from multiprocessing import Pool
SRC = "solution_v51a_kurtarma.py"
_M = {}
def mod():
    if "m" not in _M:
        m = fhx.load("dl3", open(SRC).read()); og = m._Search.dgate
        def dgate(self, index, value, distance):
            self._dc += 1
            if self._force == self._dc: return True
            r = og(self, index, value, distance)
            if self._force is None and not r:
                f = self.pfeat(index, value) + self.pfit(index)
                f += [distance / 200.0, index / self.length, (self.length - 1 - index) / self.length,
                      (self.best_value - self.minimum) / max(self.floor_level(), 1.0), len(self.forward) / 100.0]
                self._ev.append((self._dc, f))
            return r
        m._Search.dgate = dgate
        oi = m._Search.__init__
        def init(self, n):
            oi(self, n); self._dc = 0; self._force = _M.get("force"); self._ev = []; _M["S"] = self
        m._Search.__init__ = init; _M["m"] = m
    return _M["m"]
def play(arr, force=None):
    _M["force"] = force; m = mod(); r, _ = fhx.run(m, arr); return r[0], _M["S"]._ev
def job(a):
    ln, f, seed, cnt = a; rows = []
    for arr in fhx.LIBS[ln].make(f, seed, cnt):
        s0, ev = play(arr)
        for k, feat in ev[:6]:
            s1, _ = play(arr, k); rows.append(list(feat) + [s1 - s0, s0, s1, len(arr)])
    return a, np.array(rows, float)
if __name__ == "__main__":
    seed, cnt, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = [(l, f, seed, cnt * (2 if l == "h" else 1)) for l in "orxtpsgh" for f in fhx.LIBS[l].FAMILIES]
    X = []; F = []
    with Pool(2) as p:
        for a, r in p.imap_unordered(job, jobs, chunksize=1):
            if len(r): X.append(r); F += [f"{a[0]}:{a[1]}"] * len(r)
    X = np.vstack(X); np.savez(out, X=X[:, :-4], Y=X[:, -4:], fam=np.array(F))
    A, s0, s1 = X[:, -4], X[:, -3], X[:, -2]
    print("olay", len(X), "kurtarma(stop)", int(((s0 == 0) & (s1 > 0)).sum()), "kayip(stop)", int(((s0 > 0) & (s1 == 0)).sum()))
