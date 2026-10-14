import numpy as np, sys, ev, fhx, train42, math
from sklearn.ensemble import GradientBoostingClassifier
d = np.load('../sonuclar/z1w_train.npz'); X, s0, s1, ids = d['X'], d['s0'], d['s1'], d['id']
seed = np.array([int(k.split(':')[2]) for k in ids]); lib = np.array([k[0] for k in ids])
real = np.isin(lib, list("tpsgh")); th = np.isin(lib, list("th"))
TR = float(sys.argv[1]) if len(sys.argv) > 1 else 0.35
both = (s0 > 0) & (s1 > 0); res = (s0 == 0) & (s1 > 0); los = (s0 > 0) & (s1 == 0)
U = np.where(both, TR * (s1 - s0), 0) + 2400 * res - 2400 * los
w = train42.balance([":".join(k.split(":")[:2]) for k in ids]) * np.where(real, 1.0, 0.5)
pz1 = 1 / (1 + np.exp(-X[:, 28]))
def report(name, m, va):
    for nm, sub in [("hepsi", va), ("t+h", va & th)]:
        mm = m & sub
        print(f"  {name:22s} {nm:5s} açılan {mm.sum():5d} kurt {(res&mm).sum():4d} kayıp {(los&mm).sum():3d} E {(TR*(s1-s0))[both&mm].sum()/max(1,sub.sum()):+6.2f}/vaka  U {U[mm].sum()/max(1,sub.sum()):+7.2f}/vaka")
va = seed >= 66; tr = ~va
print("doğrulama vaka:", va.sum())
report("S2 kuralı 0.5-0.9", (pz1 > 0.5) & (pz1 <= 0.9), va)
report("S2 kuralı 0.6-0.9", (pz1 > 0.6) & (pz1 <= 0.9), va)
y = (U > 0).astype(int); sw = w * np.abs(U); sw = sw / sw[tr].mean()
for nt, dp in [(300, 3), (400, 4)]:
    g = GradientBoostingClassifier(n_estimators=nt, max_depth=dp, learning_rate=0.05, subsample=0.8, random_state=0, min_samples_leaf=50)
    g.fit(X[tr], y[tr], sample_weight=sw[tr])
    p = g.predict_proba(X)[:, 1]
    for T in [0.5, 0.6, 0.7, 0.8, 0.9]:
        report(f"uzman nt{nt}d{dp} T{T}", (p > T) & (pz1 <= 0.9), va)
