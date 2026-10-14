import json, numpy as np, sys
from scipy.optimize import nnls
import kalib
rows = json.load(open('../sonuclar/kalib_101_109.json'))
keys = list(rows); y = np.array([kalib.PLAT[k] - kalib.REF_P for k in keys])
def fit(cols, signs, X=None, yy=None, kk=None):
    X = np.array([[rows[k][c] for c in cols] for k in keys]) if X is None else X
    Xs = np.hstack([X * np.array(signs), np.ones((len(X), 1)), -np.ones((len(X), 1))])
    w, _ = nnls(Xs, y); return w
def loo(cols, signs):
    X = np.array([[rows[k][c] for c in cols] for k in keys]); err = []
    for i in range(len(keys)):
        m = np.arange(len(keys)) != i
        Xs = np.hstack([X * np.array(signs), np.ones((len(X), 1)), -np.ones((len(X), 1))])
        w, _ = nnls(Xs[m], y[m]); err.append(Xs[i] @ w - y[i])
    return np.sqrt(np.mean(np.square(err))), np.array(err)
SPECS = {
 "eski: Es,Ls,Lm": (["Es","Ls","Lm"], [1,-1,-1]),
 "+Ws,Wm": (["Es","Ls","Lm","Ws","Wm"], [1,-1,-1,1,1]),
 "Es,Lreal,Lsyn,Wreal,Wsyn": (["Es","Lreal","Lsyn","Wreal","Wsyn"], [1,-1,-1,1,1]),
 "Es,Ls,Lm,Wreal,Wsyn": (["Es","Ls","Lm","Wreal","Wsyn"], [1,-1,-1,1,1]),
 "Es,Ls,Lm,Lh,Wreal,Wsyn": (["Es","Ls","Lm","Lh","Wreal","Wsyn"], [1,-1,-1,-1,1,1]),
 "Es,Lreal,Lsyn,Wsyn": (["Es","Lreal","Lsyn","Wsyn"], [1,-1,-1,1]),
}
for name, (cols, sg) in SPECS.items():
    r, e = loo(cols, sg); w = fit(cols, sg)
    print(f"{name:28s} LOO-RMSE {r:5.1f}  w=" + ", ".join(f"{c} {wi*s:+.3f}" for c, wi, s in zip(cols, w, sg)) + f"  sabit {w[-2]-w[-1]:+.1f}")
cols, sg = SPECS[sys.argv[1] if len(sys.argv) > 1 else "Es,Ls,Lm,Wreal,Wsyn"]
r, e = loo(cols, sg)
for k, ei in zip(keys, e):
    print(f"   {k.split('/')[-1]:38s} platform {y[keys.index(k)]:+6.1f}  LOO hata {ei:+6.1f}   " + " ".join(f"{c} {rows[k][c]:+.1f}" for c in cols))
