"""Sınırlı pencere (S2 tipi) öğretmen etiketleri; z1collect'in kopyası, zorlanan devam = sınırlı pencere (W=100, <= best+185).
Z1b öğretmen etiketleri: tarama Z1'in 'dur' dediği ilk anda durur (taban). Karşı-olgu:
aynı vakada o anda 'devam' zorlanır (Z1'in kendi penceresi: 150 konum veto) ve politika aynen sürer.
Kayıt: özellikler (z1 girdisi 28 + z1 logit + uzaklık/ufuk bilgileri), s_stop, s_go.
python z1collect.py sol.py SEEDS CNT out.npz
"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ev, fhx

_M = {}


def setup(path):
    m = ev.load(path); S = m._Search; oz = S.z1gate

    def z1(self, index, value):
        ctl = _M["ctl"]
        r = oz(self, index, value)
        evaluated = getattr(self, "_gu", None) is not None or not (len(self.forward) < 9 or index <= self.best_index)
        if r or not evaluated or ctl["done"]:
            return r
        # Z1 'dur' dedi: karar anı
        ctl["done"] = True
        f = self.pfeat(index, value) + self.pfit(index) + [index / self.length, (self.length - 1 - index) / self.length]
        fl = self.floor_level(); h = max(self.best_value - fl, 1.0); sig = m._sigma(self.forward) or 1.0
        ctl["feat"] = f + [m.gbm_z1(f), (index - self.best_index) / 100.0, self.queries / 100.0,
                           len(self.forward) / 50.0, float(self.length) / 1000.0,
                           min(h / sig, 200.0) / 50.0, (self.best_value - self.minimum) / max(fl, 1.0),
                           (min(index + 100, self.best_index + 185) - index) / 100.0]
        if ctl["force"]:
            end = min(index + 100, self.best_index + 185)
            if end <= index:
                ctl["feat"] = None
                return False
            self._gu = (end, self.best_index)
            return True
        return False
    S.z1gate = z1
    _M[path] = m
    return m


def job(a):
    path, ln, fam, seed, cnt = a
    m = _M.get(path) or setup(path)
    out = []
    for i, arr in enumerate(fhx.LIBS[ln].make(fam, seed, cnt)):
        _M["ctl"] = dict(done=False, force=False, feat=None)
        (s0, *_), _ = fhx.run(m, arr)
        feat = _M["ctl"]["feat"]
        if feat is None:
            continue
        _M["ctl"] = dict(done=False, force=True, feat=None)
        (s1, *_), _ = fhx.run(m, arr)
        out.append((f"{ln}:{fam}:{seed}:{i}", feat, s0, s1))
    return out


if __name__ == "__main__":
    path, seeds, cnt, outp = sys.argv[1], ev.parse_seeds(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    jobs = [(path, ln, f, s, cnt) for ln in os.environ.get("LIBS", "orxtpsgh") for f in fhx.LIBS[ln].FAMILIES for s in seeds]
    from multiprocessing import Pool
    rows = []
    with Pool(14) as pool:
        for r in pool.imap_unordered(job, jobs, chunksize=1):
            rows += r
    np.savez(outp, id=np.array([r[0] for r in rows]), X=np.array([r[1] for r in rows], float),
             s0=np.array([r[2] for r in rows], float), s1=np.array([r[3] for r in rows], float))
    print(len(rows))
