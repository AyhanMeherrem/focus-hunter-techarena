"""SK tetik modeli: 'durma anında, gerçek (daha yüksek) tepe sağda ve uzatma onu bulur' olasılığı.

  python kod/sifir/sk_egit.py EGITIM.npz,... DOGRULAMA.npz,... CIKTI_gbm_sk.py [--trees 200]

Pozitif: y=1 (taban sıfır, z1 kurtarıyor). Negatif: y=0 (taban başarılı). y=-1 dışlanır.
Ağırlık: r,t,p,s,h,g = 1; o,x = 0.3. Doğrulamada başarılı vakalarda yanlış alarm (YA) oranına göre eşik tablosu basar.
"""
import sys, argparse
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier

def load(paths):
    X, M, N = [], [], []
    for p in paths.split(","):
        d = np.load(p); X.append(d["X"]); M.append(d["meta"]); N.append(d["num"])
    return np.vstack(X), np.vstack(M), np.vstack(N)

def export(g, name="gbm_sk"):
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
    return "\n".join(lines) + "\n"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("train"); ap.add_argument("val"); ap.add_argument("out")
    ap.add_argument("--trees", type=int, default=200); ap.add_argument("--depth", type=int, default=3)
    a = ap.parse_args()
    X, M, N = load(a.train)
    keep = N[:, 5] >= 0
    X, M, N = X[keep], M[keep], N[keep]
    y = (N[:, 5] == 1).astype(int)
    w = np.where(np.isin(M[:, 0], ["o", "x"]), 0.3, 1.0)
    g = GradientBoostingClassifier(n_estimators=a.trees, max_depth=a.depth, learning_rate=0.05, subsample=0.8, random_state=0)
    g.fit(X, y, sample_weight=w)
    Xv, Mv, Nv = load(a.val)
    kv = Nv[:, 5] >= 0
    pv = g.predict_proba(Xv)[:, 1]
    yv = Nv[:, 5]
    pub = np.isin(Mv[:, 0], list("rtpshg"))
    neg = (yv == 0) & pub
    print(f"doğrulama: başarılı (rtpshg) {neg.sum()}, kurtarılabilir sıfır {int((yv == 1).sum())}")
    print(f"{'YA oranı':>9s} {'eşik':>7s} {'YA rtpshg':>10s} {'YA r':>6s} {'YA tps':>7s} | {'kurtarma tümü':>14s} {'rtpsh tek':>10s}")
    multi = np.array([("G_" in f) or ("2nd" in f) or f.endswith(("multi", "S_doubletop", "X_1st_higher", "X_bumps")) for f in Mv[:, 1]])
    for fa in [0.002, 0.005, 0.01, 0.02, 0.05, 0.1]:
        th = np.quantile(pv[neg], 1 - fa)
        far = (pv[neg] > th).mean()
        far_r = (pv[(yv == 0) & (Mv[:, 0] == "r")] > th).mean()
        far_t = (pv[(yv == 0) & np.isin(Mv[:, 0], list("tps"))] > th).mean()
        rec = (pv[yv == 1] > th).mean()
        rs = (yv == 1) & np.isin(Mv[:, 0], list("rtpsh")) & ~multi
        print(f"{fa:9.3f} {th:7.4f} {100*far:9.2f}% {100*far_r:5.2f}% {100*far_t:6.2f}% | {100*rec:13.1f}% {100*(pv[rs] > th).mean():9.1f}%")
    code = export(g)
    ns = {}; exec(code, ns)
    chk = np.array([1 / (1 + np.exp(-ns["gbm_sk"](list(x)))) for x in Xv[:300]])
    print("export kontrol max fark", float(np.max(np.abs(chk - pv[:300]))))
    open(a.out, "w").write(code)
    np.save(a.out.replace(".py", "_pval.npy"), pv)
    print(a.out, "satır", code.count("\n"))
