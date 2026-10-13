"""Stacked fill meta-gate (v54): one model decides fill / no-fill from both fill models' outputs plus
their features.  Labels = exact counterfactual F = score(fill) - score(nofill) under cand54_B.
Weight = family-uniform x |A| x kind (relative to the current decision d0): efficiency x1.6,
flip loses the case x LOSS, flip rescues x RESC.  Proxy = one-step platform-weighted gain vs d0."""
import sys, numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from gbmexport import export


def load(fn, LOSS=3.0, RESC=0.15):
    d = np.load(fn); X = d["X"]; F, sf, sn, n = d["Y"].T; fam = d["fam"]
    d0 = X[:, -1] > 0.5
    s0 = np.where(d0, sf, sn); s1 = np.where(d0, sn, sf); A = s1 - s0           # gain of flipping
    _, inv, cnt = np.unique(fam, return_inverse=True, return_counts=True)
    w = 1.0 / cnt[inv]
    k = np.where((s0 > 0) & (s1 > 0), 1.6, np.where((s0 > 0) & (s1 == 0), LOSS, np.where((s0 == 0) & (s1 > 0), RESC, 0.0)))
    return dict(X=X, F=F, A=A, s0=s0, s1=s1, d0=d0, w=w, sw=w * np.abs(np.clip(F, -3000, 3000)) * k, fam=fam)


def fit(D, nt=200, dp=3, seed=0, leaf=40):
    g = GradientBoostingClassifier(n_estimators=nt, max_depth=dp, learning_rate=0.05, subsample=0.8,
                                   random_state=seed, min_samples_leaf=leaf)
    m = D["sw"] > 0
    g.fit(D["X"][m], (D["F"][m] > 0).astype(int), sample_weight=D["sw"][m] / D["sw"][m].mean()); return g


def proxy(p, D, T):
    dec = p > T; flip = dec != D["d0"]
    both = (D["s0"] > 0) & (D["s1"] > 0)
    eff = float(np.sum((D["w"] * D["A"])[flip & both]) * 1.6)
    lost = int(np.sum(flip & (D["s0"] > 0) & (D["s1"] == 0))); resc = int(np.sum(flip & (D["s0"] == 0) & (D["s1"] > 0)))
    return eff, lost, resc, int(flip.sum())


def cat(Ds):
    return {k: np.concatenate([D[k] for D in Ds]) for k in Ds[0]}


if __name__ == "__main__":
    tr = sys.argv[1].split(","); te = sys.argv[2].split(",")
    for LOSS in (3.0, 6.0):
        Dtr = cat([load(f, LOSS) for f in tr]); Dte = cat([load(f, LOSS) for f in te])
        orc = float(np.sum((Dte["w"] * Dte["A"])[(Dte["A"] > 0) & (Dte["s0"] > 0) & (Dte["s1"] > 0)]) * 1.6)
        for nt, dp in ((200, 3),):
            g = fit(Dtr, nt, dp); p = g.predict_proba(Dte["X"])[:, 1]
            print(f"LOSS {LOSS} {nt}xd{dp}: " + " | ".join(
                f"T{T}: {e:+.2f} k{l} r{r} f{nf}" for T in (0.4, 0.5, 0.6, 0.7) for e, l, r, nf in [proxy(p, Dte, T)]),
                f"| kahin {orc:.2f}", flush=True)
    if len(sys.argv) > 3:
        LOSS, nt, dp, out = float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
        D = cat([load(f, LOSS) for f in tr + te]); g = fit(D, nt, dp)
        open(out, "w").write(export(g, "gbm_stk")); print("yazildi", out)
