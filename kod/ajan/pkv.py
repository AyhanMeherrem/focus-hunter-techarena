"""PK veto verisi: PK'li çözümde ilk PK ateşlemesindeki özellikler + sonuç (s1) ve PK'siz temel sonuç (s0).
python pkv.py base.py pk.py SEEDS OUT.npz   (ortam LIBS CNT JOBS)
"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ev, fhx

_M = {}
G = {}


def job(a):
    base, pkp, ln, fam, seed, cnt = a
    if "b" not in _M:
        _M["b"] = ev.load(base)
        m = ev.load(pkp); S = m._Search; og = S.pkgate

        def pkgate(self, index, value):
            r = og(self, index, value)
            if r and G.get("x") is None:
                G["x"] = self.sfeat(index, value) + self.pkx(index, value)
                G["e"] = [index - self.best_index, index, self.best_index]
            return r
        S.pkgate = pkgate
        _M["p"] = m
    X = []; Y = []
    for i, arr in enumerate(fhx.LIBS[ln].make(fam, seed, cnt)):
        t = fhx.target_of(arr)
        if t < 15:
            continue
        G["x"] = None
        s1 = fhx.run(_M["p"], arr)[0]
        if G["x"] is None:
            continue
        s0 = fhx.run(_M["b"], arr)[0]
        X.append(G["x"]); Y.append([s0[0], s1[0], abs(G["e"][2] - t), G["e"][0], t, i, seed])
    return X, Y, [f"{ln}:{fam}"] * len(X)


if __name__ == "__main__":
    base, pkp = sys.argv[1], sys.argv[2]; seeds = ev.parse_seeds(sys.argv[3]); out = sys.argv[4]
    libs = os.environ.get("LIBS", "rtpsghox"); cnt = int(os.environ.get("CNT", "30"))
    jobs = [(base, pkp, ln, f, s, cnt) for ln in libs for f in fhx.LIBS[ln].FAMILIES for s in seeds]
    from multiprocessing import Pool
    X = []; Y = []; F = []
    with Pool(int(os.environ.get("JOBS", "14"))) as pool:
        for x, y, f in pool.imap_unordered(job, jobs, chunksize=1):
            X += x; Y += y; F += f
    np.savez_compressed(out, X=np.array(X, np.float32), Y=np.array(Y, np.float32), fam=np.array(F))
    Y = np.array(Y)
    print("ateşleme", len(X), "kayıp", int(((Y[:, 0] > 0) & (Y[:, 1] == 0)).sum()), "kurtarma", int(((Y[:, 0] == 0) & (Y[:, 1] > 0)).sum()), "->", out)
