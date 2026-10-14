"""Z1C: durma anında 'devam (150 konum pencere)' kurtarma uzmanı, v62_dl06 politikası altında.
U = TR*(s1-s0) [ikisi de başarılı] + 2400*kurtarma - K*2400*kayıp. Sentetik (o,x) ağırlığı düşük.
python z1ctrain.py TRAIN,.. TEST,.. [K OUT]"""
import sys
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from lsxtrain import export
import fhx  # noqa (path)


def load(fns):
    X = []; s0 = []; s1 = []; ids = []
    for fn in fns:
        d = np.load(fn); X.append(d["X"]); s0.append(d["s0"]); s1.append(d["s1"]); ids += list(d["id"])
    return np.vstack(X), np.concatenate(s0), np.concatenate(s1), np.array(ids)


def prep(X, s0, s1, ids, K, TR=0.35):
    lib = np.array([k[0] for k in ids]); fam = np.array([":".join(k.split(":")[:2]) for k in ids])
    both = (s0 > 0) & (s1 > 0); res = (s0 == 0) & (s1 > 0); los = (s0 > 0) & (s1 == 0)
    U = np.where(both, TR * (s1 - s0), 0) + 2400 * res - K * 2400 * los
    _, inv, cnt = np.unique(fam, return_inverse=True, return_counts=True)
    w = (1.0 / cnt[inv]) * np.where(np.isin(lib, list("ox")), 0.3, 1.0)
    return U, w, res, los, both, lib


if __name__ == "__main__":
    tr = sys.argv[1].split(","); te = sys.argv[2].split(",")
    Xa, a0, a1, ia = load(tr); Xb, b0, b1, ib = load(te)
    for K in (3.0, 6.0):
        U, w, *_ = prep(Xa, a0, a1, ia, K)
        sw = w * np.abs(U); m = sw > 0
        g = GradientBoostingClassifier(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, random_state=0, min_samples_leaf=40)
        g.fit(Xa[m], (U[m] > 0).astype(int), sample_weight=sw[m] / sw[m].mean())
        p = g.predict_proba(Xb)[:, 1]
        Ub, wb, res, los, both, lib = prep(Xb, b0, b1, ib, 1.0)
        real = np.isin(lib, list("rtpsgh"))
        for T in (0.5, 0.6, 0.7, 0.8, 0.9, 0.95):
            s = p > T
            print(f"K{K} T{T}: açılan {s.sum():5d} | r+gerçek: kurt {(res & s & real).sum():3d} kayıp {(los & s & real).sum():3d} "
                  f"(tek tepe kayıp {(los & s & real & ~np.array([fhx.is_multi(k.split(':')[1]) for k in ib])).sum():3d}) "
                  f"verim {(0.35 * (b1 - b0))[both & s & real].sum() / max(1, real.sum()):+.2f}/vaka | sentetik kurt {(res & s & ~real).sum()} kayıp {(los & s & ~real).sum()}", flush=True)
    if len(sys.argv) > 3:
        K, out = float(sys.argv[3]), sys.argv[4]
        X = np.vstack([Xa, Xb]); S0 = np.r_[a0, b0]; S1 = np.r_[a1, b1]; I = np.r_[ia, ib]
        U, w, *_ = prep(X, S0, S1, I, K); sw = w * np.abs(U); m = sw > 0
        g = GradientBoostingClassifier(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, random_state=0, min_samples_leaf=40)
        g.fit(X[m], (U[m] > 0).astype(int), sample_weight=sw[m] / sw[m].mean())
        open(out, "w", encoding="utf-8").write(export(g, "gbm_z1c")); print("yazildi", out)
