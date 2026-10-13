"""Multi-criterion paired evaluation vs v20: real texture (lib3, uniform + calibrated),
perturbation phenomena (lib4), realistic (lib2), old (lib), case15."""
import json, sys, types, time
import numpy as np
from multiprocessing import Pool
import lib3, lib2, lib, lib4, lib5, sweep2, gen2
from robust import cal_weights
from sim import judge
_M = {}
def _load(p):
    if p not in _M:
        m = types.ModuleType(p); exec(compile(open(p).read(), p, "exec"), m.__dict__); _M[p] = m
    return _M[p]
LIBS = {"t": lib3, "r": lib2, "o": lib, "p": lib4, "s": lib5}
def _job(a):
    path, ln, fam, seed, cnt = a
    m = _load(path)
    return path, ln, fam, seed, np.array([judge(x, m)["score"] for x in LIBS[ln].make(fam, seed, cnt)], float)

def evaluate(named, seeds=(971, 972), label="ev", ct=100, cp=80, cr=40, co=25, ref="v20", refpath="solution_v20_sampiyon.py", quiet=False):
    paths = {ref: refpath}
    for k, p in named.items():
        paths[k] = gen2.write(p, f"cand/p_{k}.py") if isinstance(p, dict) else p
    jobs = []
    for k, p in paths.items():
        for s in seeds: jobs += [(p, "t", f, s, ct) for f in lib3.FAMILIES]
        jobs += [(p, "p", f, seeds[0], cp) for f in lib4.FAMILIES]
        jobs += [(p, "s", f, s, cp) for f in lib5.FAMILIES for s in seeds[:2]]
        jobs += [(p, "r", f, seeds[0], cr) for f in lib2.FAMILIES] + [(p, "o", f, seeds[0], co) for f in lib.FAMILIES]
    res = {}; t0 = time.time()
    with Pool(2) as pool:
        for p, ln, f, s, v in pool.imap_unordered(_job, jobs, chunksize=2): res[(p, ln, f, s)] = v
    W = cal_weights(); ft = list(lib3.FAMILIES); fp = list(lib4.FAMILIES)
    rp = paths[ref]
    print(f"== {label} ({time.time()-t0:.0f}s) referans {ref}; doku {len(seeds)}x{ct}, faz {cp}")
    print(f"  {'aday':22s} {'doku':>16s} {'±':>5s} {'kalib':>6s} {'min':>5s} {'gerc':>6s} {'eski':>6s} {'faz':>6s} | " + " ".join(f[2:6] for f in fp) + " | c15  en kotu")
    out = []
    for k, p in paths.items():
        if k == ref: continue
        dts = [np.array([res[(p, "t", f, s)].mean() - res[(rp, "t", f, s)].mean() for f in ft]) for s in seeds]
        uni = [d.mean() for d in dts]; dt = np.mean(dts, axis=0)
        diffs = np.concatenate([res[(p, "t", f, s)] - res[(rp, "t", f, s)] for f in ft for s in seeds])
        se = diffs.std() / np.sqrt(len(diffs))
        cal = W @ np.append(dt, 0)
        dpf = [res[(p, "p", f, seeds[0])].mean() - res[(rp, "p", f, seeds[0])].mean() for f in fp]
        dr = np.mean([res[(p, "r", f, seeds[0])].mean() - res[(rp, "r", f, seeds[0])].mean() for f in lib2.FAMILIES])
        do = np.mean([res[(p, "o", f, seeds[0])].mean() - res[(rp, "o", f, seeds[0])].mean() for f in lib.FAMILIES])
        c15 = sweep2.case15(p); worst = sorted(zip(ft, dt), key=lambda t: t[1])[:2]
        r = dict(name=k, file=p, uni=uni, se=se, cal=float(cal.mean()), calmin=float(cal.min()), real=dr, old=do,
                 pert=float(np.mean(dpf)), pf=dict(zip(fp, dpf)), c15=c15, worst=[(f, round(x)) for f, x in worst], fam=dict(zip(ft, dt)))
        dsf = {f: float(np.mean([res[(p, "s", f, s)].mean() - res[(rp, "s", f, s)].mean() for s in seeds[:2]])) for f in lib5.FAMILIES}
        r["struct"] = float(np.mean(list(dsf.values()))); r["sf"] = dsf
        r["J"] = 0.3 * float(np.mean(uni)) + 0.3 * r["cal"] + 0.1 * dr + 0.1 * do + 0.1 * r["pert"] + 0.1 * r["struct"]
        r["ok"] = bool(min(uni) > -3 and dr > -8 and do > -8 and r["calmin"] > -5 and r["pert"] > -8 and min(dsf.values()) > -10)
        out.append(r)
        print(f"  J{r['J']:+6.1f}{'*' if r['ok'] else ' '} {k:22s} {' / '.join(f'{u:+5.1f}' for u in uni):>16s} {1.96*se:5.1f} {r['cal']:+6.1f} {r['calmin']:+5.0f} {dr:+6.1f} {do:+6.1f} {r['pert']:+6.1f} | "
              + " ".join(f"{x:+4.0f}" for x in dpf) + f" | yapi {r['struct']:+5.1f} [" + " ".join(f"{v:+.0f}" for v in dsf.values()) + f"] | {c15} {[(f[2:], round(x)) for f, x in worst]}")
    json.dump(out, open(f"ev_{label}.json", "w"), default=float)
    return out

if __name__ == "__main__":
    named = {}
    for m in (0.3, 0.5, 0.8): named[f"med{m}"] = dict(MEDK=m)
    for d in (0.5, 0.6, 0.7): named[f"drop{d}m"] = dict(DROPF=d, DROPMIN=1)
    named["drop0.6"] = dict(DROPF=0.6)
    named["med0.5+drop0.6m"] = dict(MEDK=0.5, DROPF=0.6, DROPMIN=1)
    evaluate(named, label="e1")
