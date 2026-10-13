"""Stacked-fill counterfactual collector (v54).
Policy = cand54_B (learned fill46 proposes, our skip gate vetoes).  Every climb-fill opportunity whose
fill46 logit is within MARGIN of its threshold (or which the policy actually filled) is a candidate.
Up to K candidates per case are replayed with the opposite decision; everything else follows the policy.
Row = ffeat46(34) + ffeat(25) + [z46 - need, z_skip, used/40, d0] + [F = score(fill) - score(nofill), s_fill, s_nofill, n]."""
import sys, os, random, math, numpy as np
from multiprocessing import Pool
import fhx
SRC = os.environ.get("STSRC", "cand54_B.py")
MARGIN = float(os.environ.get("MARGIN", "2.0"))
K = int(os.environ.get("K", "8"))
_M = {}


def mod():
    if "m" not in _M:
        m = fhx.load("st", open(SRC).read())
        orig = m._Search.fgate
        g46, gsk = m.gbm_fill46, m.gbm_fill

        def fgate(self, index, value, target):
            if len(self.forward) < 4 or len(self.fills) + (target - index - 1) > 40:
                return False
            if self.queries + (target - index - 1) > self.QUERY_LIMIT - 14:
                return False
            d0 = bool(orig(self, index, value, target))
            used = len(self.fills)
            need = -2.4423470353692043 if used < 16 else (-1.7346010553881064 if used < 28 else -0.8472978603872036)
            f46 = self.ffeat46(index, value, target)
            z46 = g46(f46) - need
            if not d0 and z46 < -MARGIN:
                return False
            self._fc += 1
            if self._force == self._fc:
                return not d0
            if self._force is None:
                fs = self.ffeat(index, value, target)
                self._ev.append((self._fc, d0, f46 + fs + [z46, gsk(fs), used / 40.0, float(d0)]))
            return d0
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
    for ci, arr in enumerate(fhx.LIBS[ln].make(f, seed, cnt)):
        s0, ev = play(arr)
        rng = random.Random(hash((ln, f, seed, ci)) & 0xffffffff)
        pos = [e for e in ev if e[1]]; neg = [e for e in ev if not e[1]]
        pick = (rng.sample(pos, min(len(pos), K // 2)) if pos else [])
        pick += rng.sample(neg, min(len(neg), K - len(pick)))
        for k, d0, feat in pick:
            s1, _ = play(arr, k)
            sf, sn = (s0, s1) if d0 else (s1, s0)
            rows.append(list(feat) + [sf - sn, sf, sn, len(arr)])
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
    F = R[:, -4]; d0 = R[:, -5]
    print("olay", len(R), "dolgu-kararı", int(d0.sum()), "F>0 oranı", round(float((F > 0).mean()), 3),
          "| doldurulmuşta flip kazancı", round(float(-F[d0 == 1].clip(max=0).mean() if (d0 == 1).any() else 0), 2),
          "| doldurulmamışta", round(float(F[d0 == 0].clip(min=0).mean() if (d0 == 0).any() else 0), 2))
