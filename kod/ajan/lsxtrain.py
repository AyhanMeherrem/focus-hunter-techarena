"""LSX eğitimi (takımın sxtrain ağırlık şemasıyla): verim x1, kayıp x LOSS, kurtarma x RESC, t/h x LW.
y = şimdi durmak politikadan iyi. Proxy: eşiği geçen olaylarda toplam A, kayıp/kurtarma sayısı.
python lsxtrain.py TRAIN,.. TEST,..  [LOSS OUT]
"""
import sys, os
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score


def load(fns, LOSS=5.0, RESC=0.3, LW=2.0):
    X = []; Y = []; F = []
    for fn in fns:
        d = np.load(fn); X.append(d["X"]); Y.append(d["Y"]); F += [f"{fn}:{f}" for f in d["fam"]]
    X = np.vstack(X); Y = np.vstack(Y); fam = np.array(F)
    A, s1, s0, n = Y.T
    _, inv, cnt = np.unique(fam, return_inverse=True, return_counts=True)
    w = 1.0 / cnt[inv]
    k = np.where((s0 > 0) & (s1 > 0), 1.0, np.where((s1 == 0) & (s0 > 0), LOSS, np.where((s1 > 0) & (s0 == 0), RESC, 0.0)))
    lib = np.array([f.split(":")[1] for f in fam])
    sw = w * np.abs(np.clip(A, -3000, 3000)) * k * np.where(np.isin(lib, list(os.environ.get("LWLIBS", "th"))), LW, 1.0) * np.where(np.isin(lib, list(os.environ.get("LOWLIBS", ""))), 0.3, 1.0)
    return dict(X=X, A=A, s0=s0, s1=s1, w=w, sw=sw, lib=lib, fam=fam)


def fit(D, nt=int(os.environ.get('NT', '300')), dp=int(os.environ.get('DP', '3')), seed=0):
    g = GradientBoostingClassifier(n_estimators=nt, max_depth=dp, learning_rate=0.05, subsample=0.8, random_state=seed, min_samples_leaf=40)
    m = D["sw"] > 0
    g.fit(D["X"][m], (D["A"][m] > 0).astype(int), sample_weight=D["sw"][m] / D["sw"][m].mean())
    return g


def proxy(p, D, T, libs=None):
    m = p > T
    if libs is not None:
        m = m & np.isin(D["lib"], list(libs))
    both = (D["s0"] > 0) & (D["s1"] > 0)
    return (float(np.sum(D["A"][m & both])), int(np.sum(m & (D["s1"] == 0) & (D["s0"] > 0))),
            int(np.sum(m & (D["s1"] > 0) & (D["s0"] == 0))), int(m.sum()))


def export(g, name="gbm_es"):
    s0 = float(g._raw_predict_init(np.zeros((1, g.n_features_in_)))[0, 0])
    lines = [f"def {name}(x):", f"    s = {s0!r}"]
    for est in g.estimators_[:, 0]:
        t = est.tree_

        def rec(node, depth):
            ind = "    " * (depth + 1)
            if t.children_left[node] == -1:
                return [f"{ind}s += {float(g.learning_rate * t.value[node][0][0])!r}"]
            out = [f"{ind}if x[{int(t.feature[node])}] <= {float(t.threshold[node])!r}:"]
            out += rec(t.children_left[node], depth + 1)
            out += [f"{ind}else:"]
            out += rec(t.children_right[node], depth + 1)
            return out
        lines += rec(0, 0)
    lines.append("    return s")
    return "\n".join(lines)


if __name__ == "__main__":
    tr = sys.argv[1].split(","); te = sys.argv[2].split(",")
    for LOSS in (5.0, 10.0, 20.0):
        Dtr = load(tr, LOSS); Dte = load(te, LOSS)
        g = fit(Dtr); p = g.predict_proba(Dte["X"])[:, 1]
        lossy = (Dte["s1"] == 0) & (Dte["s0"] > 0)
        print(f"LOSS {LOSS}: kayıp-AUC {roc_auc_score(lossy.astype(int), -p):.3f} | " + " | ".join(
            f"T{T}: {e:+8.0f} k{l} r{r} n{n}" for T in (0.6, 0.7, 0.8, 0.9, 0.95) for e, l, r, n in [proxy(p, Dte, T)]), flush=True)
    if len(sys.argv) > 3:
        LOSS, out = float(sys.argv[3]), sys.argv[4]
        D = load(tr + te, LOSS); g = fit(D)
        code = export(g, "gbm_es")
        ns = {}; exec(code, ns)
        X = D["X"][:300]
        pr = np.array([1 / (1 + np.exp(-ns["gbm_es"](list(x)))) for x in X])
        print("export kontrol max fark", float(np.max(np.abs(pr - g.predict_proba(X)[:, 1]))))
        open(out, "w", encoding="utf-8").write(code); print("yazildi", out)
