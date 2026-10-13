"""Z1 regime probe data: base policy vs 'always open the Z1 window at a stop'.
Per case: stop-time regime metrics at the first stop where the window would open, base score, probe score.
Any regime R (a box on the metrics) can then be scored offline: opening only inside R changes the case
by (probe - base) if its first-stop metrics fall in R, else 0 (first-order; checked later by a real build)."""
import sys, os, math, json
from multiprocessing import Pool
import fhx
SRC = os.environ.get("ZSRC", "solution_v53a_ogrenilmisdolgu_istif.py")
_M = {}
WIN = int(os.environ.get("WIN", "150")); CAP = int(os.environ.get("CAP", "185"))


def metrics(self, index, value):
    fw = self.forward; b = self.best_index; bv = self.best_value
    fl = self.floor_level()
    bg = sorted(v for x, v in fw if abs(x - b) > 3 * self.max_step) or sorted(v for _, v in fw)
    med = bg[len(bg) // 2]
    mad = 1.4826 * sorted(abs(v - med) for v in bg)[len(bg) // 2] or 1.0
    f = self.pfeat(index, value) + self.pfit(index) + [index / self.length, (self.length - 1 - index) / self.length]
    pz = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, self._gz1(f)))))
    return dict(snr=(bv - med) / mad, ratio=bv / max(med, 1.0), hfl=(bv - fl) / max(fl, 1.0),
                ctr=(bv - self.minimum) / max(self.minimum, 1.0), pos=index / self.length,
                rem=(self.length - 1 - index), dist=index - b, bpos=b / self.length, nfw=len(fw), pz=pz)


def mods():
    if "b" not in _M:
        src = open(SRC).read()
        _M["b"] = fhx.load("b", src)
        p = fhx.load("p", src)
        p._Search._gz1 = staticmethod(p.gbm_z1)

        def z1gate(self, index, value):
            if getattr(self, "_gu", None) is not None or len(self.forward) < 9 or index <= self.best_index:
                return False
            if getattr(self, "_z1b", None) == self.best_index:
                return False
            lim = min(index + WIN, self.best_index + CAP)
            if lim <= index:
                return False
            if self._m0 is None:
                self._m0 = metrics(self, index, value)
            self._z1b = self.best_index
            self._gu = (lim, self.best_index)
            return True
        p._Search.z1gate = z1gate
        oi = p._Search.__init__

        def init(self, n):
            oi(self, n); self._m0 = None; _M["S"] = self
        p._Search.__init__ = init
        _M["p"] = p
    return _M["b"], _M["p"]


def job(a):
    ln, f, seed, cnt = a; out = []
    b, p = mods()
    for i, arr in enumerate(fhx.LIBS[ln].make(f, seed, cnt)):
        rb, _ = fhx.run(b, arr); rp, _ = fhx.run(p, arr)
        out.append(dict(lib=ln, fam=f, i=i, n=len(arr), sb=rb[0], sp=rp[0], Rb=rb[3], Rp=rp[3], Ob=rb[4], Op=rp[4],
                        db=rb[5], dp=rp[5], m=_M["S"]._m0))
    return out


if __name__ == "__main__":
    seed, cnt, outf = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    libs = sys.argv[4] if len(sys.argv) > 4 else "orxtpsgh"
    jobs = [(l, f, seed, cnt if l != "h" else 2 * cnt) for l in libs for f in fhx.LIBS[l].FAMILIES]
    rows = []
    with Pool(2) as pool:
        for r in pool.imap_unordered(job, jobs, chunksize=1):
            rows += r
    json.dump(rows, open(outf, "w"))
    op = [r for r in rows if r["m"]]
    print("vaka", len(rows), "pencere açılan", len(op),
          "kurtarma", sum(1 for r in op if r["sb"] == 0 and r["sp"] > 0),
          "kayıp", sum(1 for r in op if r["sb"] > 0 and r["sp"] == 0),
          "ort fark", round(sum(r["sp"] - r["sb"] for r in rows) / len(rows), 1))
