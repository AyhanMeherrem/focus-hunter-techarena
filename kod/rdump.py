"""Dump refine plans of v46b: for every planned (unread) point, its bracketing reads and the truth."""
import sys, numpy as np, fhx
from multiprocessing import Pool
S0 = open("base46.py").read()
anchor = "        # Certain-zero test: the final park is the best raw value over the\n"
assert S0.count(anchor) == 1
S = "_DUMP = []\n" + S0.replace(anchor, "        _DUMP.append((dict(self.samples), set(selected), self.base_step, self.max_step, _sigma(self.forward), self.minimum, self.current))\n" + anchor, 1)
def job(a):
    ln, f, seed, cnt = a; m = fhx.load("d", S); rows = []
    for ci, arr in enumerate(fhx.LIBS[ln].make(f, seed, cnt)):
        m._DUMP.clear(); r, path = fhx.run(m, arr)
        if not m._DUMP: continue
        smp, sel, bs, ms, sig, mn, cur = m._DUMP[0]; t = fhx.target_of(arr)
        xs = sorted(smp); bv = max(smp.values()); b = max(smp, key=lambda x: smp[x])
        # local texture sigma from second differences of contiguous reads
        d2 = [smp[x+1] - 2*smp[x] + smp[x-1] for x in xs if x-1 in smp and x+1 in smp]
        if len(d2) >= 5:
            c = np.median(d2); ls = 1.4826 * np.median(np.abs(np.array(d2) - c)) / 6 ** 0.5
        else: ls = sig
        h = max(bv - mn, 1.0)
        nb = [x for x in xs if abs(x - b) <= 6 * ms]
        SL = max([abs(smp[nb[i+1]] - smp[nb[i]]) / (nb[i+1] - nb[i]) for i in range(len(nb) - 1)] or [h / bs])
        import bisect
        for x in sel:
            k = bisect.bisect_left(xs, x)
            vl = smp[xs[k-1]] if k > 0 else None; vr = smp[xs[k]] if k < len(xs) else None
            gl = x - xs[k-1] if k > 0 else 999; gr = xs[k] - x if k < len(xs) else 999
            rows.append([ci, x - b, x == t, arr[x] >= bv, arr[x] - bv, (vl if vl is not None else -1e9) - bv, (vr if vr is not None else -1e9) - bv,
                         gl, gr, ls, sig, h, bs, r[0] > 0, x > b, cur, SL])
    return a, np.array(rows, float)
if __name__ == "__main__":
    seed, cnt, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = [(l, f, seed, cnt) for l in "orxtpsgh" for f in fhx.LIBS[l].FAMILIES]
    X = []; F = []
    with Pool(2) as p:
        for a, r in p.imap_unordered(job, jobs, chunksize=1):
            if len(r): X.append(r); F += [f"{a[0]}:{a[1]}"] * len(r)
    X = np.vstack(X); np.savez(out, X=X, fam=np.array(F)); print("nokta", len(X), "kazanan orani", X[:, 3].mean().round(4), "hedef", int(X[:, 2].sum()))
