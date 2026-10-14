"""Ajan değerlendiricisi: önbellekli, paralel, eşleştirilmiş karşılaştırma.

Her (çözüm dosyası içeriği, kütüphane, aile, tohum, sayı) için vaka satırları
(sc, Q, D, R, O, d, n, t) diske yazılır; aynı dosya yeniden koşulmaz.

kullanım:
  python ev.py SEEDS CNT ref.py cand1.py [cand2.py ...]      (SEEDS: 101-109 ya da 201,202)
  ortam: LIBS=orxtpsgh  JOBS=14  OUT=sonuc.json
"""
import sys, os, json, hashlib, time
import numpy as np

KOD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(KOD))
sys.path.insert(0, os.path.join(ROOT, "5_kod"))
CACHE = os.path.join(os.path.dirname(KOD), "onbellek")
os.makedirs(CACHE, exist_ok=True)

import fhx  # noqa: E402

_M = {}


def sha(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()[:16]


def load(path):
    if path not in _M:
        _M[path] = fhx.load(path, open(path, encoding="utf-8").read())
    return _M[path]


def cfile(h, ln, fam, seed, cnt):
    return os.path.join(CACHE, f"{h}_{ln}_{fam}_{seed}_{cnt}.npy")


def job(a):
    path, h, ln, fam, seed, cnt = a
    fn = cfile(h, ln, fam, seed, cnt)
    if os.path.exists(fn):
        return a, None
    m = load(path)
    rows = []
    for arr in fhx.LIBS[ln].make(fam, seed, cnt):
        t0 = time.perf_counter()
        r = fhx.run(m, arr)[0]
        dt = time.perf_counter() - t0
        rows.append(list(r) + [len(arr), fhx.target_of(arr), dt])
    np.save(fn, np.array(rows, float))
    return a, None


def parse_seeds(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-"); out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def ensure(paths, libs, seeds, cnt, jobs=14):
    hs = {p: sha(p) for p in paths}
    todo = [(p, hs[p], ln, f, s, cnt) for p in paths for ln in libs for f in fhx.LIBS[ln].FAMILIES for s in seeds
            if not os.path.exists(cfile(hs[p], ln, f, s, cnt))]
    if todo:
        from multiprocessing import Pool
        # big first: heavy families/solutions spread over workers
        with Pool(jobs) as pool:
            for _ in pool.imap_unordered(job, todo, chunksize=1):
                pass
    return hs


def table(path, libs, seeds, cnt, h=None):
    """returns fam array, V (cases x 9)"""
    h = h or sha(path)
    fams, rows = [], []
    for ln in libs:
        for f in fhx.LIBS[ln].FAMILIES:
            for s in seeds:
                V = np.load(cfile(h, ln, f, s, cnt))
                rows.append(V); fams += [f"{ln}:{f}:{s}:{i}" for i in range(len(V))]
    return np.array(fams), np.concatenate(rows)


def compare(ref, cand, libs, seeds, cnt, quiet=False, label=None):
    F, A = table(ref, libs, seeds, cnt)
    _, B = table(cand, libs, seeds, cnt)
    lib = np.array([k.split(":")[0] for k in F]); fam = np.array([":".join(k.split(":")[:2]) for k in F])
    multi = np.array([fhx.is_multi(k.split(":")[1]) for k in F])
    res = {}
    for L in [l for l in "orxtpsgh" if (lib == l).any()] + ["all", "real"]:
        m = np.ones(len(F), bool) if L == "all" else (np.isin(lib, list("tpsgh")) if L == "real" else lib == L)
        a, b = A[m, 0], B[m, 0]
        dd = b - a
        both = (a > 0) & (b > 0); sm = ~multi[m]
        lost = (a > 0) & (b == 0); won = (a == 0) & (b > 0)
        ns = max(1, sm.sum()); nm = max(1, (~sm).sum())
        Ls = (lost & sm).sum() / ns * 2400; Lm = (lost & ~sm).sum() / nm * 2400
        Es = float(dd[both & sm].mean()) if (both & sm).any() else 0.0
        fams = sorted(set(fam[m]))
        fd = sorted(((f, float(dd[fam[m] == f].mean())) for f in fams), key=lambda t: t[1])
        res[L] = dict(n=int(m.sum()), diff=float(dd.mean()), se=float(1.96 * dd.std() / np.sqrt(len(dd))),
                      Es=Es, Es_se=float(1.96 * dd[both & sm].std() / np.sqrt(max(1, (both & sm).sum()))),
                      lost=int(lost.sum()), won=int(won.sum()), lost_s=int((lost & sm).sum()), lost_m=int((lost & ~sm).sum()),
                      Q0=float(A[m, 1][a > 0].mean()), Q1=float(B[m, 1][b > 0].mean()),
                      R0=float(A[m, 3][a > 0].mean()), R1=float(B[m, 3][b > 0].mean()),
                      O0=float(A[m, 4][a > 0].mean()), O1=float(B[m, 4][b > 0].mean()),
                      cal=2.5 * Es - 5.6 * Ls - 1.5 * Lm,
                      cal2=1.26 * Es - 6.07 * float((lost & sm).sum()) / len(a) * 2400 - 1.65 * float((lost & ~sm).sum()) / len(a) * 2400
                           + 0.60 * float((won & sm).sum()) / len(a) * 2400,
                      won_s=int((won & sm).sum()), worst=fd[:2], best=fd[-1:],
                      lost_cases=[str(F[m][i]) for i in np.where(lost)[0]][:40],
                      won_cases=[str(F[m][i]) for i in np.where(won)[0]][:40],
                      tmax=float(B[m, 8].max()))
    if not quiet:
        print(f"== {label or os.path.basename(cand)}  vs {os.path.basename(ref)}  seeds={seeds[0]}..{seeds[-1]} cnt={cnt}")
        for L, d in res.items():
            print(f"  {L:4s} n{d['n']:5d} fark {d['diff']:+6.2f}±{d['se']:4.2f}  Es {d['Es']:+5.2f}±{d['Es_se']:4.2f}  "
                  f"kayıp {d['lost']:3d}({d['lost_s']}s/{d['lost_m']}m) kurt {d['won']:3d}({d['won_s']}s)  Q {d['Q0']:5.1f}->{d['Q1']:5.1f} "
                  f"R {d['R0']:.3f}->{d['R1']:.3f}  O {d['O0']:5.1f}->{d['O1']:5.1f}  kal {d['cal']:+6.1f} kal2 {d['cal2']:+6.1f}  tmax {d['tmax']:.2f}")
        if res["all"]["lost_cases"]:
            print("  kayıplar:", res["all"]["lost_cases"])
        if res["all"]["won_cases"]:
            print("  kurtarmalar:", res["all"]["won_cases"])
    return res


if __name__ == "__main__":
    seeds = parse_seeds(sys.argv[1]); cnt = int(sys.argv[2]); ps = sys.argv[3:]
    libs = os.environ.get("LIBS", "orxtpsgh")
    t0 = time.time()
    ensure(ps, libs, seeds, cnt, int(os.environ.get("JOBS", "14")))
    print(f"[süre {time.time() - t0:.0f}s]")
    out = {}
    for p in ps[1:]:
        out[os.path.basename(p)] = compare(ps[0], p, libs, seeds, cnt)
    if os.environ.get("OUT"):
        json.dump(out, open(os.environ["OUT"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
