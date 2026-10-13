"""Early-stop expert training (v56). y = stopping now beats the strict policy (A > 0).
Weight = family-uniform x |A| x kind: efficiency x1, stop loses the case x LOSS, stop rescues x RESC.
Proxy on held-out seeds for a threshold T: stops where p > T -> efficiency sum, lost cases, rescued cases.
Feature sets: base = pfeat+pfit+logits (30), perc = base + perception chain (42), all = perc + position (44)."""
import sys, numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from gbmexport import export
SETS = {"base": list(range(30)) + [42, 43], "perc": list(range(44))}


def load(fns, LOSS=5.0, RESC=0.3):
    X = []; Y = []; F = []
    for fn in fns:
        d = np.load(fn); X.append(d["X"]); Y.append(d["Y"]); F += [f"{fn}:{f}" for f in d["fam"]]
    X = np.vstack(X); Y = np.vstack(Y); fam = np.array(F)
    A, s0, s1, n = Y.T
    _, inv, cnt = np.unique(fam, return_inverse=True, return_counts=True)
    w = 1.0 / cnt[inv]
    k = np.where((s0 > 0) & (s1 > 0), 1.0, np.where((s0 == 0) & (s1 > 0), LOSS, np.where((s0 > 0) & (s1 == 0), RESC, 0.0)))
    lib = np.array([f.split(":")[1] for f in fam])
    return dict(X=X, A=A, s0=s0, s1=s1, w=w, sw=w * np.abs(np.clip(A, -3000, 3000)) * k, lib=lib, fam=fam)


def fit(D, cols, nt=250, dp=3, seed=0):
    g = GradientBoostingClassifier(n_estimators=nt, max_depth=dp, learning_rate=0.05, subsample=0.8, random_state=seed, min_samples_leaf=40)
    m = D["sw"] > 0
    g.fit(D["X"][m][:, cols], (D["A"][m] > 0).astype(int), sample_weight=D["sw"][m] / D["sw"][m].mean())
    return g


def proxy(p, D, T, libs=None):
    m = p > T
    if libs is not None:
        m = m & np.isin(D["lib"], list(libs))
    both = (D["s0"] > 0) & (D["s1"] > 0)
    eff = float(np.sum(D["A"][m & both]))
    lost = int(np.sum(m & (D["s0"] == 0) & (D["s1"] > 0))); resc = int(np.sum(m & (D["s0"] > 0) & (D["s1"] == 0)))
    return eff, lost, resc, int(m.sum())


if __name__ == "__main__":
    tr = sys.argv[1].split(","); te = sys.argv[2].split(",")
    for LOSS in (5.0, 10.0):
        Dtr = load(tr, LOSS); Dte = load(te, LOSS)
        lossy = ((Dte["s0"] == 0) & (Dte["s1"] > 0))
        for name in ("base", "perc"):
            cols = SETS[name]
            g = fit(Dtr, cols); p = g.predict_proba(Dte["X"][:, cols])[:, 1]
            auc = roc_auc_score(lossy.astype(int), -p)  # how well low p flags the case-losing stops
            print(f"LOSS {LOSS:4.1f} {name:5s} kayıp-AUC {auc:.3f} | " + " | ".join(
                f"T{T}: verim {e:+8.0f} k{l} r{r} n{n}" for T in (0.5, 0.7, 0.8, 0.9, 0.95) for e, l, r, n in [proxy(p, Dte, T)]), flush=True)
            print("      t+h: " + " | ".join(f"T{T}: {e:+7.0f} k{l} r{r}" for T in (0.7, 0.8, 0.9, 0.95) for e, l, r, n in [proxy(p, Dte, T, "th")]), flush=True)
    if len(sys.argv) > 3:
        LOSS, name, out = float(sys.argv[3]), sys.argv[4], sys.argv[5]
        D = load(tr + te, LOSS); g = fit(D, SETS[name])
        # export with remapped feature indices: model consumes the column subset in order
        open(out, "w").write(export(g, "gbm_es")); print("yazildi", out)
