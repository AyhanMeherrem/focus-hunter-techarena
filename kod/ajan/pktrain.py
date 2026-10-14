"""PK eğitimi: y = |best - t| <= 3 (gerçek etiket). Vaka bazlı vekil: ilk ateşleme yanlış tepe mi (kayıp riski),
doğruysa aşım kazancı ~ 3*(politika son olayı - ateşleme) (t'ye göre).
python pktrain.py TRAIN,.. TEST,.. [OUT]   ortam: NT DP MIND
"""
import sys, os
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lsxtrain import export

MIND = int(os.environ.get("MIND", "3"))


def load(fns):
    X = []; Y = []; F = []
    for fn in fns:
        d = np.load(fn); X.append(d["X"]); Y.append(d["Y"]); F += list(d["fam"])
    X = np.vstack(X).astype(float); Y = np.vstack(Y); fam = np.array(F)
    case = np.array([f"{f}:{int(y[7])}:{int(y[6])}" for f, y in zip(fam, Y)])
    lib = np.array([f.split(":")[0] for f in fam])
    last = {}
    for c, v in zip(case, Y[:, 1]):
        last[c] = max(last.get(c, -1e9), float(v))
    return dict(X=X, ab=Y[:, 0], dt=Y[:, 1], dist=Y[:, 2], sc=Y[:, 3], case=case, lib=lib, fam=fam, last=last)


def weights(D):
    _, inv, cnt = np.unique(D["case"], return_inverse=True, return_counts=True)
    w = 1.0 / cnt[inv]
    w = w * np.where(np.isin(D["lib"], ["r", "t"]), 2.0, 1.0) * np.where(np.isin(D["lib"], ["o", "x"]), 0.3, 1.0)
    return w


def fit(D):
    m = D["dist"] >= MIND
    y = (D["ab"] <= 3).astype(int)
    g = GradientBoostingClassifier(n_estimators=int(os.environ.get("NT", "300")), max_depth=int(os.environ.get("DP", "3")),
                                   learning_rate=0.05, subsample=0.8, random_state=0, min_samples_leaf=40)
    w = weights(D)
    g.fit(D["X"][m], y[m], sample_weight=w[m] / w[m].mean())
    return g


def proxy(p, D, T, M, libs=None):
    """Vaka bazında: ilk (p>T, dist>=M) olayı. döner: ateşlenen vaka, yanlış ateşleme, toplam kazanç (yalnız policy sc>0)."""
    fire = (p > T) & (D["dist"] >= M)
    if libs is not None:
        fire &= np.isin(D["lib"], list(libs))
    cases = {}
    for k in np.nonzero(fire)[0]:
        c = D["case"][k]
        if c not in cases:
            cases[c] = k
    # politika son olayı (t'ye göre)
    last = D["last"]
    bad = 0; gain = 0.0; n = 0
    for c, k in cases.items():
        if D["sc"][k] <= 0:
            continue
        n += 1
        if D["ab"][k] > 3:
            bad += 1
        else:
            gain += 3.0 * max(0.0, last[c] - D["dt"][k])
    return n, bad, gain


if __name__ == "__main__":
    tr = load(sys.argv[1].split(",")); te = load(sys.argv[2].split(","))
    print("eğitim olay", len(tr["X"]), "pozitif oranı", float(np.mean(tr["ab"][tr["dist"] >= MIND] <= 3)), flush=True)
    g = fit(tr); p = g.predict_proba(te["X"])[:, 1]
    if len(sys.argv) > 3:
        open(sys.argv[3], "w", encoding="utf-8").write(export(g, "gbm_pk")); print("ön-yazildi", sys.argv[3], flush=True)
    ncase = len(set(te["case"][te["sc"] > 0]))
    for libs in (None, "r", "t"):
        lc = len(set(te["case"][(te["sc"] > 0) & (np.isin(te["lib"], list(libs)) if libs else True)]))
        for M in (4, 6, 8):
            print(f"[{libs or 'tümü'} {lc} vaka] M{M}: " + " | ".join(
                f"T{T}: n{n} yanlış{b} kazanç/vaka {gn / lc:+.2f}" for T in (0.8, 0.85, 0.9, 0.93, 0.95)
                for n, b, gn in [proxy(p, te, T, M, libs)]), flush=True)
    if len(sys.argv) > 3:
        D = te; code = export(g, "gbm_pk")
        ns = {}; exec(code, ns)
        X = D["X"][:300]
        pr = np.array([1 / (1 + np.exp(-ns["gbm_pk"](list(x)))) for x in X])
        print("export kontrol max fark", float(np.max(np.abs(pr - g.predict_proba(X)[:, 1]))))
        open(sys.argv[3], "w", encoding="utf-8").write(code); print("yazildi", sys.argv[3])
