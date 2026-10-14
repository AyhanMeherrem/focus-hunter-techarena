"""Vaka bazında kapı özelliklerini kaydeder (v45 türevleri için).
python featrun.py sol.py SEEDS CNT out.npz
Her vaka: id, skor, P anı özellikleri (ls/h, sig/h, düşürülen nokta sayısı, min p, max p),
F anları (atlama sayısı, atlanan kararların en büyük sig_h, en küçük lc, en büyük p, en küçük p).
"""
import sys, os, math
import numpy as np
KOD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOD)
import ev, fhx  # noqa

_M = {}


def instrument(m):
    S = m._Search
    if getattr(S, "_inst", False):
        return
    S._inst = True
    of, op, ofh = S.fgate, S.ppgate, S.fill_here

    def fh(self, index, value, target):
        r = ofh(self, index, value, target)
        self._fh = r
        return r

    def fg(self, index, value, target):
        self._fh = False
        r = of(self, index, value, target)
        if self._fh:
            f = self.ffeat(index, value, target)
            p = 1 / (1 + math.exp(-max(-30, min(30, m.gbm_fill(f)))))
            self._F.append((r, p, f[6], f[5]))
        return r

    def pp(self, selected):
        keep = op(self, selected)
        sc = self.pscore_all(list(selected)) if selected else {}
        smp = self.samples
        b = max(smp, key=lambda x: smp[x]); h = max(smp[b] - self.minimum, 1.0)
        ps = list(sc.values()) or [0]
        self._P = (len(selected), len(selected) - len(keep), min(ps), max(ps), m._sigma(self.forward) / h)
        return keep
    S.fgate, S.ppgate, S.fill_here = fg, pp, fh
    oi = S.__init__

    def init(self, length):
        oi(self, length)
        self._F = []; self._P = (0, 0, 0, 0, 0)
    S.__init__ = init


def job(a):
    path, ln, fam, seed, cnt = a
    if path not in _M:
        _M[path] = ev.load(path); instrument(_M[path])
    m = _M[path]
    out = []
    for i, arr in enumerate(fhx.LIBS[ln].make(fam, seed, cnt)):
        holder = {}
        S = m._Search
        oi = S.__init__

        def init(self, length, _oi=oi):
            _oi(self, length); holder["s"] = self
        S.__init__ = init
        (sc, Q, D, R, O, d), p = fhx.run(m, arr)
        S.__init__ = oi
        s = holder.get("s")
        F = s._F if s else []; P = s._P if s else (0, 0, 0, 0, 0)
        sk = [x for x in F if not x[0]]
        out.append(dict(id=f"{ln}:{fam}:{seed}:{i}", sc=sc, Q=Q, nF=len(F), nskip=len(sk),
                        sk_sigh=max([x[2] for x in sk] or [0]), sk_lc=min([x[3] for x in sk] or [9]),
                        sk_pmin=min([x[1] for x in sk] or [1]),
                        Pn=P[0], Pdrop=P[1], Pmin=P[2], Pmax=P[3], Psigh=P[4]))
    return out


if __name__ == "__main__":
    path, seeds, cnt, outp = sys.argv[1], ev.parse_seeds(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    libs = os.environ.get("LIBS", "orxtpsgh")
    jobs = [(path, ln, f, s, cnt) for ln in libs for f in fhx.LIBS[ln].FAMILIES for s in seeds]
    from multiprocessing import Pool
    rows = []
    with Pool(14) as pool:
        for r in pool.imap_unordered(job, jobs, chunksize=1):
            rows += r
    keys = list(rows[0])
    np.savez(outp, **{k: np.array([r[k] for r in rows]) for k in keys})
    print(len(rows))
