import sys, numpy as np
from ftrain import load, fit
from gbmexport import export
LOSS, nt, dp, out = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
A_ = [load(f, LOSS) for f in ("f61.npz", "f62.npz")]
X = np.vstack([a[0] for a in A_]); A = np.concatenate([a[1] for a in A_]); sw = np.concatenate([a[5] for a in A_])
g = fit(X, A, sw, nt, dp); open(out, "w").write(export(g)); print("yazildi", out)
