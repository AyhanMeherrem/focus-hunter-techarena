"""Zero-case census of a policy: cause categories + array characteristics, all 8 libraries."""
import sys, numpy as np, fhx
from multiprocessing import Pool
P = sys.argv[1] if len(sys.argv) > 1 else "base49.py"
def charac(arr):
    a = np.array(arr, float); n = len(a); t = fhx.target_of(arr)
    med = np.median(a); d1 = np.diff(a); noise = 1.4826 * np.median(np.abs(d1 - np.median(d1))) / np.sqrt(2) + 1e-9
    h = a[t] - med
    # smoothed curve for structure
    k = 9; sm = np.convolve(a, np.ones(k) / k, mode="same")
    pk = [i for i in range(1, n - 1) if sm[i] >= sm[i - 1] and sm[i] > sm[i + 1] and sm[i] - med > 0.5 * (sm.max() - med)]
    far = [i for i in pk if abs(i - t) > 30]
    return dict(snr=h / noise, rel=h / max(med, 1), pos=t / n, t=t, n=n, npk=len(pk), far=len(far), edge=min(t, n - 1 - t))
def job(a):
    ln, f, seed, cnt = a; m = fhx.load("p", open(P).read()); rows = []
    for arr in fhx.LIBS[ln].make(f, seed, cnt):
        (sc, Q, D, R, O, d), path = fhx.run(m, arr); c = charac(arr); t = c["t"]
        rm = max(path) if path else 0; fin = path[-1] if path else 0
        if sc > 0: cat = "ok"
        elif Q >= 200 or R >= 7: cat = "Z5_butce"
        elif O >= 200: cat = "Z2_asim"
        elif rm < t - 3: cat = "Z1_erken_dur"
        elif d <= 10: cat = "Z4_yakin_iska"
        else: cat = "Z3_yanlis_tepe"
        rows.append(dict(lib=ln, fam=f, sc=sc, cat=cat, d=d, O=O, Q=Q, R=R, rm=rm, fin=fin, ideal=3000 - t, **c))
    return rows
if __name__ == "__main__":
    seed, cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 1001, int(sys.argv[3]) if len(sys.argv) > 3 else 60
    jobs = [(l, f, seed, cnt * (2 if l == "h" else 1)) for l in "orxtpsgh" for f in fhx.LIBS[l].FAMILIES]
    R = []
    with Pool(2) as p:
        for r in p.imap_unordered(job, jobs, chunksize=1): R += r
    import json; json.dump(R, open(f"zc_{seed}.json", "w"))
    import collections
    print("vaka", len(R), "sifir", sum(r["sc"] == 0 for r in R))
    for l in "orxtpsgh":
        rs = [r for r in R if r["lib"] == l]; c = collections.Counter(r["cat"] for r in rs)
        print(l, len(rs), {k: v for k, v in sorted(c.items())})
