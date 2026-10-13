"""Evaluate candidates vs v18 with the voting system on both libraries + case15 + R1 rate."""
import json, sys, types
import numpy as np
import gen, vote, sweep2, sweep10, lib, lib2
from fit import PLATFORM
from sim import judge
from multiprocessing import Pool
A18 = dict(sweep10.REF17, FILLCONC=0.95, PRUNESIG=4, PRUNEFRAC=0.01, EXRHO=0.8, FILLCAP=40, FILLMINLEN=3, POSTFILL=0)
_M = {}
def _load(p):
    if p not in _M:
        m = types.ModuleType(p); exec(compile(open(p).read(), p, "exec"), m.__dict__); _M[p] = m
    return _M[p]
def _job(a):
    path, libname, fam, seed, cnt = a
    L = lib2 if libname == "r" else lib
    m = _load(path)
    return path, libname, fam, float(np.mean([judge(x, m)["score"] for x in L.make(fam, seed, cnt)]))
def family_scores(paths, seed, cnt_r=50, cnt_o=25):
    jobs = [(p, "r", f, seed, cnt_r) for p in paths for f in lib2.FAMILIES] + [(p, "o", f, seed, cnt_o) for p in paths for f in lib.FAMILIES]
    res = {}
    with Pool(2) as pool:
        for p, ln, f, v in pool.imap_unordered(_job, jobs, chunksize=2):
            res[(p, ln, f)] = v
    out = {}
    for p in paths:
        R = np.array([res[(p, "r", f)] for f in lib2.FAMILIES]); O = np.array([res[(p, "o", f)] for f in lib.FAMILIES])
        out[p] = dict(r=R, o=O)
    return out
def evaluate(variants, seed, label):
    order = list(PLATFORM); P = np.array([PLATFORM[p] for p in order])
    libs = vote.libraries(order); vs = vote.voters(order, P, libs)
    ref = gen.write(A18, "cand/solution_ref18.py")
    params = [dict(A18, **v) for v in variants]
    paths = [ref] + [gen.write(p) for p in params]
    fs = family_scores(paths, seed)
    print(f"== {label} (tohum {seed}) ref case15={sweep2.case15(ref)}")
    rows = []
    for v, p, path in zip(variants, params, paths[1:]):
        dr = fs[path]["r"] - fs[ref]["r"]; do = fs[path]["o"] - fs[ref]["o"]
        deltas = {"gercekci": np.append(dr, 0), "eski": np.append(do, 0), "birlesik": np.concatenate([dr, do, [0]])}
        m, lo, hi = vote.predict(vs, libs, deltas)
        worst_r = sorted(zip(lib2.FAMILIES, dr), key=lambda t: t[1])[:2]
        worst_o = sorted(zip(lib.FAMILIES, do), key=lambda t: t[1])[:1]
        rows.append(dict(change=v, file=path, vote=m, lo=lo, hi=hi, old_mean=float(do.mean()), case15=sweep2.case15(path),
                         worst=[(f, round(float(x))) for f, x in worst_r + worst_o]))
    rows.sort(key=lambda r: -r["vote"])
    for r in rows:
        print(f"  {json.dumps(r['change']):46s} oy {r['vote']:+6.1f} [{r['lo']:+.0f},{r['hi']:+.0f}] eski {r['old_mean']:+6.1f} c15 {r['case15']} | {r['worst']}")
    json.dump(rows, open(f"lever_{label.split()[0]}_{seed}.json", "w"), default=list)
    return rows
if __name__ == "__main__":
    U = ("uniq", "uniqh", "uniqnm", "uniqlo", "crestfill", "cfsafe", "cfprune", "uexit")
    grid = [{"ARCH": U}, {"ARCH": U, "UEXRHO": 0.7}, {"ARCH": U, "UEXRHO": 0.3}, {"ARCH": U, "UEXSIG": 10}, {"ARCH": U, "UEXSIG": 40}]
    evaluate(grid, int(sys.argv[1]), "tekil_cikis")
