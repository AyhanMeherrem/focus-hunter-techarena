import numpy as np, sys, ev, fhx
from sklearn.ensemble import GradientBoostingClassifier
import train42
d = np.load('../sonuclar/z1b_train.npz'); X, s0, s1, ids = d['X'], d['s0'], d['s1'], d['id']
seed = np.array([int(k.split(':')[2]) for k in ids]); multi = np.array([fhx.is_multi(k.split(':')[1]) for k in ids])
both = (s0 > 0) & (s1 > 0); res = (s0 == 0) & (s1 > 0); los = (s0 > 0) & (s1 == 0)
def util(s0, s1, multi):
    both = (s0 > 0) & (s1 > 0); res = (s0 == 0) & (s1 > 0); los = (s0 > 0) & (s1 == 0)
    return np.where(both, 1.26 * (s1 - s0), 0) + np.where(res & ~multi, 0.6 * 2400, 0) \
        - np.where(los & ~multi, 6.1 * 2400, 0) - np.where(los & multi, 1.65 * 2400, 0)
U = util(s0, s1, multi)
w = train42.balance([":".join(k.split(":")[:2]) for k in ids])
tr = seed <= 65; va = ~tr
y = (U > 0).astype(int); sw = w * np.abs(U); sw = sw / sw[tr].mean()
best = None
for nt, dp in [(150, 3), (300, 3), (200, 4)]:
    g = GradientBoostingClassifier(n_estimators=nt, max_depth=dp, learning_rate=0.05, subsample=0.8, random_state=0, min_samples_leaf=50)
    g.fit(X[tr], y[tr], sample_weight=sw[tr])
    p = g.predict_proba(X[va])[:, 1]
    for T in [0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.97, 0.99]:
        m = p > T
        uv = U[va][m].sum() / va.sum()
        print(f"nt{nt} d{dp} T{T}: devam {m.sum():5d}  kurt(tek) {(res[va]&m&~multi[va]).sum():4d} kurt(çok) {(res[va]&m&multi[va]).sum():4d} kayıp(tek) {(los[va]&m&~multi[va]).sum():3d} kayıp(çok) {(los[va]&m&multi[va]).sum():3d}  fayda/vaka {uv:+.3f}")
        if best is None or uv > best[0]:
            best = (uv, nt, dp, T)
print("en iyi", best)
