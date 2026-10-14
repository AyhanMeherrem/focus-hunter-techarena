"""Rafine planı kaydı (P-kuralı tasarımı için, çevrimdışı).
python pcollect.py sol.py SEEDS CNT out.pkl
sol: ppgate'i çağıran ama hiçbir şey düşürmeyen bir varyant (pth=0.0003).
Her vaka için: rafine anındaki örnekler (konum->değer), plan (selected), dizi (yalnız plan+örnek değerleri),
hedef, ls (yerel σ), sig (tarama σ), minimum, base_step, max_step, current, fills.
"""
import sys, os, pickle
KOD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOD)
import ev, fhx  # noqa

_M = {}


def job(a):
    path, ln, fam, seed, cnt = a
    if path not in _M:
        m = ev.load(path)
        S = m._Search
        op = S.ppgate

        def pp(self, selected):
            smp = self.samples; xs = sorted(smp)
            d2 = [smp[x + 1] - 2 * smp[x] + smp[x - 1] for x in xs if x - 1 in smp and x + 1 in smp]
            if len(d2) >= 5:
                c = m._median(d2); ls = 1.4826 * m._median([abs(t - c) for t in d2]) / 6 ** 0.5
            else:
                ls = m._sigma(self.forward)
            self._rec = dict(smp=dict(smp), sel=sorted(selected), ls=ls, sig=m._sigma(self.forward), mn=self.minimum,
                             bs=self.base_step, ms=self.max_step, cur=self.current, nf=len(self.fills),
                             q=self.queries, ro=bool(self.right_only), fwd=[x for x, _ in self.forward])
            return op(self, selected)
        S.ppgate = pp
        oi = S.__init__

        def init(self, length):
            oi(self, length); _M["last"] = self
        S.__init__ = init
        _M[path] = m
    m = _M[path]
    out = []
    for i, arr in enumerate(fhx.LIBS[ln].make(fam, seed, cnt)):
        _M["last"] = None
        (sc, Q, D, R, O, d), p = fhx.run(m, arr)
        s = _M["last"]
        rec = getattr(s, "_rec", None)
        if rec is None:
            continue
        rec["vals"] = {x: arr[x] for x in rec["sel"]}
        rec.update(id=f"{ln}:{fam}:{seed}:{i}", t=fhx.target_of(arr), n=len(arr), sc=sc, Q=Q, R=R, park=p[-1],
                   multi=fhx.is_multi(fam))
        out.append(rec)
    return out


if __name__ == "__main__":
    path, seeds, cnt, outp = sys.argv[1], ev.parse_seeds(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    libs = os.environ.get("LIBS", "orxtpsgh")
    jobs = [(path, ln, f, s, cnt) for ln in libs for f in fhx.LIBS[ln].FAMILIES for s in seeds]
    from multiprocessing import Pool
    rows = []
    with Pool(int(os.environ.get("JOBS", "14"))) as pool:
        for r in pool.imap_unordered(job, jobs, chunksize=1):
            rows += r
    pickle.dump(rows, open(outp, "wb"))
    print(len(rows))
