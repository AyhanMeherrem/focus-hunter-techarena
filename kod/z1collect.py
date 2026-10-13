"""Z1 rescue data under a policy: every stop that actually ends the scan (rule stop or model stop) is
replayed with a forced 'go' at that hook call.  A = score(go) - score(stop)."""
import sys, re, numpy as np, fhx
from multiprocessing import Pool
SRC = sys.argv[4] if len(sys.argv) > 4 else "solution_v50a_sonnokta.py"
def instrument(s):
    s = re.sub(r'( +)if act != "go":\n( +)return', lambda m: f'{m.group(1)}if act != "go":\n{m.group(2)}self._ev_stop(index)\n{m.group(2)}return', s)
    a = '            if act == "stop":\n                return\n'
    assert s.count(a) == 1
    return s.replace(a, '            if act == "stop":\n                self._ev_stop(index)\n                return\n')
_M = {}
def mod():
    if "m" not in _M:
        m = fhx.load("z1", instrument(open(SRC).read()))
        oh = m._Search.hook
        def hook(self, index, value):
            self._calls += 1
            act = oh(self, index, value)
            if self._force is not None and self._calls == self._force:
                self._gu = (index + 150, self.best_index)
            if self._gu is not None:
                if index < self._gu[0] and self.best_index == self._gu[1]: act = "go"
                else: self._gu = None
            self._cur = (self._calls, index, value)
            return act
        def ev_stop(self, index):
            c = self._cur
            if c is None or c[1] != index or self._force is not None: return
            self._evs.append((c[0], self.pfeat(index, c[2]) + self.pfit(index) + [index / self.length, (self.length - 1 - index) / self.length]))
        m._Search.hook = hook; m._Search._ev_stop = ev_stop
        oi = m._Search.__init__
        def init(self, n):
            oi(self, n); self._gu = None; self._calls = 0; self._cur = None; self._evs = []; self._force = _M.get("force"); _M["S"] = self
        m._Search.__init__ = init; _M["m"] = m
    return _M["m"]
def play(arr, force=None):
    _M["force"] = force; m = mod(); r, _ = fhx.run(m, arr); return r[0], _M["S"]._evs
def job(a):
    ln, f, seed, cnt = a; rows = []
    for arr in fhx.LIBS[ln].make(f, seed, cnt):
        s0, ev = play(arr)
        for k, feat in ev[-1:]:          # the stop that ended the scan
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
    print("olay", len(X), "kurtarma(go)", int(((s0 == 0) & (s1 > 0)).sum()), "kayip(go)", int(((s0 > 0) & (s1 == 0)).sum()), "verim ort(go)", round(float(A[(s0 > 0) & (s1 > 0)].mean()), 1))
