"""Paired evaluation of candidates vs a reference on lib (o), lib2 (r) and lib7 (x).

Reports per library: mean difference, efficiency on both-successful single-peak cases (Es),
lost / won cases, mean R and O on successful cases, worst family; plus a platform-style
estimate a*Es_all - b*lost_rate*2400 with the user's a=1.61, b=0.24 (both libraries pooled).
usage: python3 eval42.py SEED CNT ref.py cand1.py [cand2.py ...]
"""
import sys, json
import numpy as np
from multiprocessing import Pool
import fhx

_M = {}


def job(a):
    ln, fam, seed, cnt, ps = a
    for p in ps:
        if p not in _M:
            _M[p] = fhx.load(p)
    rows = []
    for arr in fhx.LIBS[ln].make(fam, seed, cnt):
        rows.append([fhx.run(_M[p], arr)[0] for p in ps])
    return f"{ln}:{fam}", np.array(rows, float)


def report(R, ps, out=None):
    keys = list(R); fam = np.concatenate([[k] * len(R[k]) for k in keys])
    V = np.concatenate([R[k] for k in keys])          # case x version x (sc,Q,D,R,O,d)
    lib = np.array([k.split(":")[0] for k in fam]); multi = np.array([fhx.is_multi(k) for k in fam])
    res = {}
    for j, p in enumerate(ps[1:], 1):
        line = {}
        for L in [l for l in ["o", "r", "x", "t", "p", "s", "g", "h"] if (lib == l).any()] + ["all"]:
            m = np.ones(len(fam), bool) if L == "all" else lib == L
            a, b = V[m, 0, 0], V[m, j, 0]
            both = (a > 0) & (b > 0); sm = ~multi[m]
            fams = sorted(set(fam[m]))
            fd = {f: float(np.mean(V[fam == f, j, 0] - V[fam == f, 0, 0])) for f in fams}
            worst = sorted(fd.items(), key=lambda t: t[1])[:2]
            line[L] = dict(diff=float(np.mean(b - a)), se=float(1.96 * np.std(b - a) / np.sqrt(len(a))),
                           Es=float(np.mean((b - a)[both & sm])) if (both & sm).any() else 0.0,
                           E=float(np.mean((b - a)[both])), lost=int(np.sum((a > 0) & (b == 0))), won=int(np.sum((a == 0) & (b > 0))),
                           n=int(len(a)), R0=float(V[m, 0, 3][a > 0].mean()), R1=float(V[m, j, 3][b > 0].mean()),
                           O0=float(V[m, 0, 4][a > 0].mean()), O1=float(V[m, j, 4][b > 0].mean()), worst=worst)
            line[L]["plat"] = 1.61 * line[L]["E"] - 0.24 * (line[L]["lost"] - line[L]["won"]) / len(a) * 2400
            mm = multi[m]; n_ = len(a)
            Ls = np.sum((a > 0) & (b == 0) & ~mm) / n_ * 2400; Lm = np.sum((a > 0) & (b == 0) & mm) / n_ * 2400
            Ws = np.sum((a == 0) & (b > 0) & ~mm) / n_ * 2400
            line[L]["kal2"] = 1.26 * line[L]["Es"] - 6.07 * Ls - 1.65 * Lm + 0.60 * Ws
        res[p] = line
        print(f"== {p}")
        for L, d in line.items():
            print(f"  {L:3s} fark {d['diff']:+6.1f}±{d['se']:4.1f}  E {d['E']:+6.1f} Es {d['Es']:+6.1f}  kayıp {d['lost']:3d} kazanç {d['won']:3d}/{d['n']}"
                  f"  R {d['R0']:.2f}->{d['R1']:.2f}  O {d['O0']:5.1f}->{d['O1']:5.1f}  plat~ {d['plat']:+6.1f} kal2 {d['kal2']:+6.1f}  en kötü {[(f.split(':')[1], round(x, 1)) for f, x in d['worst']]}")
    if out:
        json.dump(res, open(out, "w"))
        np.savez(out.replace(".json", "_ham.npz"), V=V, fam=fam, ps=np.array(ps))
    return res


if __name__ == "__main__":
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); ps = sys.argv[3:]
    import os
    libs = os.environ.get("LIBS", "orx")
    jobs = [(ln, f, seed, cnt, ps) for ln in libs for f in fhx.LIBS[ln].FAMILIES]
    R = {}
    with Pool(2) as pool:
        for k, v in pool.imap_unordered(job, jobs, chunksize=1):
            R[k] = v
    report(R, ps, out=f"ev42_{seed}_{len(ps)}.json")
