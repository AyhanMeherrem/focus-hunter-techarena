"""Far-rescue data (v59). Policy = v58a. Every stop that ends the scan (Z1 gate says no) is an event;
replay with an unbounded continuation (window to the end of the array, closed by a new best).
Row = features (pfeat 16 + pfit 10 + perc 12 + pos 3 + drift 4 + pz 1 = 46) + [A = s_go - s_stop, s_go, s_stop, n]."""
import sys, os, math, numpy as np
from multiprocessing import Pool
import fhx
SRC = os.environ.get("FARSRC", "solution_v58a_tepesonrasi60.py")
_M = {}


def ffeat(self, index, value):
    fw = self.forward; b = self.best_index; bv = self.best_value
    xs = [x for x, _ in fw]; ys = [v for _, v in fw]; n = len(fw)
    mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs) or 1.0
    sl = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    res = [y - (my + sl * (x - mx)) for x, y in zip(xs, ys)]
    ss = sum(r * r for r in res); st = sum((y - my) ** 2 for y in ys) or 1.0
    gs = max(m_sigma(fw) or 1.0, 1e-6)
    h = max(bv - self.floor_level(), 1.0)
    above = (bv - (my + sl * (b - mx))) / gs
    f = self.pfeat(index, value)
    pz_f = f + self.pfit(index) + [index / self.length, (self.length - 1 - index) / self.length]
    pz = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, M["gz1"](pz_f)))))
    return (f + self.pfit(index) + self.perc(index) + [index / self.length, (self.length - 1 - index) / self.length, b / self.length]
            + [sl * self.length / h, 1.0 - ss / st, min(50.0, above), min(5.0, (index - b) / 200.0), pz])


M = {}


def mod():
    if "m" not in _M:
        m = fhx.load("far", open(SRC).read())
        global m_sigma; m_sigma = m._sigma; M["gz1"] = m.gbm_z1
        orig = m._Search.z1gate

        def z1gate(self, index, value):
            if orig(self, index, value):
                return True
            if getattr(self, "_gu", None) is not None or len(self.forward) < 9 or index <= self.best_index:
                return False
            self._fc += 1
            if self._force == self._fc:
                self._gu = (self.length + 1, self.best_index)
                return True
            if self._force is None:
                self._ev.append((self._fc, ffeat(self, index, value)))
            return False
        m._Search.z1gate = z1gate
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
        for k, x in ev[-2:]:
            s1, _ = play(arr, k)
            rows.append(list(x) + [s1 - s0, s1, s0, len(arr)])
    return a, np.array(rows, float)


if __name__ == "__main__":
    seed, cnt, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    libs = sys.argv[4] if len(sys.argv) > 4 else "orxtpsgh"
    jobs = [(l, f, seed, cnt if l != "h" else 2 * cnt) for l in libs for f in fhx.LIBS[l].FAMILIES]
    X = []; FAM = []
    with Pool(2) as p:
        for a, r in p.imap_unordered(job, jobs, chunksize=1):
            if len(r): X.append(r); FAM += [f"{a[0]}:{a[1]}"] * len(r)
    R = np.vstack(X)
    np.savez(out, X=R[:, :-4], Y=R[:, -4:], fam=np.array(FAM))
    A, s1, s0 = R[:, -4], R[:, -3], R[:, -2]
    print("olay", len(R), "kurtarma", int(((s0 == 0) & (s1 > 0)).sum()), "kayıp", int(((s0 > 0) & (s1 == 0)).sum()),
          "verim-ort", round(float(A[(s0 > 0) & (s1 > 0)].mean()), 1))
