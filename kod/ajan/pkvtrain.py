"""PK veto eğitimi: y = (s1 - s0 > 0) ağırlık |A| x (kayıp LOSS). python pkvtrain.py TRAIN,.. TEST,.. [LOSS OUT]"""
import sys, os
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lsxtrain import export


def load(fns, LOSS):
    X = []; Y = []; F = []
    for fn in fns:
        d = np.load(fn); X.append(d["X"]); Y.append(d["Y"]); F += list(d["fam"])
    X = np.vstack(X).astype(float); Y = np.vstack(Y); fam = np.array(F)
    s0, s1 = Y[:, 0], Y[:, 1]; A = s1 - s0
    lib = np.array([f.split(":")[0] for f in fam])
    k = np.where((s0 > 0) & (s1 > 0), 1.0, np.where((s1 == 0) & (s0 > 0), LOSS, np.where((s1 > 0) & (s0 == 0), 0.3, 0.0)))
    sw = np.abs(np.clip(A, -3000, 3000)) * k * np.where(np.isin(lib, ["r", "t"]), 2.0, 1.0) * np.where(np.isin(lib, ["o", "x"]), 0.3, 1.0)
    return dict(X=X, A=A, s0=s0, s1=s1, sw=sw, lib=lib, fam=fam)


def fit(D):
    g = GradientBoostingClassifier(n_estimators=int(os.environ.get("NT", "200")), max_depth=3, learning_rate=0.05,
                                   subsample=0.8, random_state=0, min_samples_leaf=30)
    m = D["sw"] > 0
    g.fit(D["X"][m], (D["A"][m] > 0).astype(int), sample_weight=D["sw"][m] / D["sw"][m].mean())
    return g


def proxy(p, D, T, libs=None):
    m = p > T
    if libs:
        m &= np.isin(D["lib"], list(libs))
    both = (D["s0"] > 0) & (D["s1"] > 0)
    return float(np.sum(D["A"][m & both])), int(np.sum(m & (D["s1"] == 0) & (D["s0"] > 0))), int(m.sum())


if __name__ == "__main__":
    tr = sys.argv[1].split(","); te = sys.argv[2].split(",")
    for LOSS in (3.0, 10.0):
        Dtr = load(tr, LOSS); Dte = load(te, LOSS)
        g = fit(Dtr); p = g.predict_proba(Dte["X"])[:, 1]
        for libs in (None, "r"):
            allk = int(np.sum((Dte["s1"] == 0) & (Dte["s0"] > 0) & (np.isin(Dte["lib"], list(libs)) if libs else True)))
            allE = float(np.sum(Dte["A"][(Dte["s0"] > 0) & (Dte["s1"] > 0) & (np.isin(Dte["lib"], list(libs)) if libs else True)]))
            print(f"LOSS {LOSS} [{libs or 'tümü'}] vetosuz: E {allE:+.0f} k{allk} | " + " | ".join(
                f"T{T}: E {e:+.0f} k{k} n{n}" for T in (0.3, 0.5, 0.7, 0.8, 0.9) for e, k, n in [proxy(p, Dte, T, libs)]), flush=True)
    if len(sys.argv) > 3:
        D = load(tr + te, float(sys.argv[3])); g = fit(D)
        open(sys.argv[4], "w", encoding="utf-8").write(export(g, "gbm_pkv")); print("yazildi", sys.argv[4])
