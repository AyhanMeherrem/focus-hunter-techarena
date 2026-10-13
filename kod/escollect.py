"""Early-stop expert data (v56). Policy = loosened early stop (esgate always stops).
Each loosened-stop event k is replayed with the strict v54s2 behaviour from k on (no loosened stops).
Row = features (pfeat 16 + pfit 10 + [s1,s2,st,pa] 4 + perc 12 + pos 2 = 44) + [A = s_stop - s_strict, s_stop, s_strict, n]."""
import sys, os, numpy as np
from multiprocessing import Pool
import fhx
SRC = os.environ.get("ESSRC", "es_collect_src.py")
MAXEV = int(os.environ.get("MAXEV", "4"))
_M = {}


def mod():
    if "m" not in _M:
        m = fhx.load("es", open(SRC).read())

        def esgate(self, index, value, f, extra):
            if self._strict:
                return False
            self._ec += 1
            if self._force == self._ec:
                self._strict = True
                return False
            if self._force is None and len(self._ev) < MAXEV:
                x = list(f) + self.pfit(index) + list(extra) + self.perc(index) + [index / self.length, (self.length - 1 - index) / self.length]
                self._ev.append((self._ec, x))
            return True
        m._Search.esgate = esgate
        oi = m._Search.__init__

        def init(self, n):
            oi(self, n); self._ec = 0; self._strict = False; self._force = _M.get("force"); self._ev = []; _M["S"] = self
        m._Search.__init__ = init
        _M["m"] = m
    return _M["m"]


def play(arr, force=None):
    _M["force"] = force; m = mod(); r, _ = fhx.run(m, arr); return r[0], _M["S"]._ev


def job(a):
    ln, f, seed, cnt = a; rows = []
    for arr in fhx.LIBS[ln].make(f, seed, cnt):
        s0, ev = play(arr)
        for k, x in ev:
            s1, _ = play(arr, k)
            rows.append(list(x) + [s0 - s1, s0, s1, len(arr)])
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
    A, s0, s1 = R[:, -4], R[:, -3], R[:, -2]
    both = (s0 > 0) & (s1 > 0)
    print("olay", len(R), "dur>sıkı", round(float((A > 0).mean()), 3), "verim-ort", round(float(A[both].mean()), 1),
          "dur kaybettirir", int(((s0 == 0) & (s1 > 0)).sum()), "dur kurtarır", int(((s0 > 0) & (s1 == 0)).sum()))
