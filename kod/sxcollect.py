"""Post-peak stop expert data (v57). Policy = v56b. Eligible steps (d >= 2, log-dominance >= 0.4, no window)
are logged on the base run; K random ones are replayed with a forced stop there.
Row = sfeat (46) + [A = s_stop - s_policy, s_stop, s_policy, n]."""
import sys, os, random, numpy as np
from multiprocessing import Pool
import fhx
SRC = os.environ.get("SXSRC", "sx_collect_src.py")
K = int(os.environ.get("K", "4"))
_M = {}


def mod():
    if "m" not in _M:
        m = fhx.load("sx", open(SRC).read())

        def sgate(self, index, value):
            f = self.pfeat(index, value)
            if f[5] < 0.4:
                return False
            self._sc += 1
            if self._force is not None:
                return self._sc == self._force
            self._ev.append((self._sc, self.sfeat(index, value)))
            return False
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
    ln, f, seed, cnt = a; rows = []
    for ci, arr in enumerate(fhx.LIBS[ln].make(f, seed, cnt)):
        s0, ev = play(arr)
        rng = random.Random(hash((ln, f, seed, ci)) & 0xffffffff)
        for k, x in rng.sample(ev, min(K, len(ev))):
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
    both = (s0 > 0) & (s1 > 0)
    print("olay", len(R), "dur>politika", round(float((A > 0).mean()), 3), "verim-ort", round(float(A[both].mean()), 1),
          "dur kaybettirir", int(((s1 == 0) & (s0 > 0)).sum()), "dur kurtarır", int(((s1 > 0) & (s0 == 0)).sum()))
