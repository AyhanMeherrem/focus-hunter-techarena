"""Sequential refine data: at every read decision of the sequential loop (never skipping), log the
P-gate features computed with all reads so far, plus the exact label (is this the true argmax)."""
import sys, numpy as np, fhx, genseq
S = genseq.source(0.0)  # threshold 0 -> never skips, behaviour = v47a
S = "_TGT = [None]\n_LOG = []\n" + S
S = S.replace("            z = gbm_ptgt(f)\n            out[x] =", "            _LOG.append(f + [1.0 if x == _TGT[0] else 0.0])\n            z = gbm_ptgt(f)\n            out[x] =", 1)
from multiprocessing import Pool
def job(a):
    ln, f, seed, cnt = a; m = fhx.load("q", S); rows = []
    for arr in fhx.LIBS[ln].make(f, seed, cnt):
        m._TGT[0] = fhx.target_of(arr); m._LOG.clear(); fhx.run(m, arr); rows += m._LOG
    return a, np.array(rows, float)
if __name__ == "__main__":
    seed, cnt, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = [(l, f, seed, cnt) for l in "orxtpsgh" for f in fhx.LIBS[l].FAMILIES]
    X = []; F = []
    with Pool(2) as p:
        for a, r in p.imap_unordered(job, jobs, chunksize=1):
            if len(r): X.append(r); F += [f"{a[0]}:{a[1]}"] * len(r)
    X = np.vstack(X); np.savez(out, X=X, fam=np.array(F)); print("satir", len(X), "hedef", int(X[:, -1].sum()))
