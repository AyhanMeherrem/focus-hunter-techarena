"""Step-gate model: platform weights effic x1, loss x LOSS, rescue x0.15; held-out proxy."""
import sys, numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from gbmexport import export
def load(fn, LOSS):
    d = np.load(fn); X = d["X"]; A, s0, s1, n = d["Y"].T; fam = d["fam"]
    _, inv, cnt = np.unique(fam, return_inverse=True, return_counts=True); w = 1.0 / cnt[inv]
    k = np.where((s0 > 0) & (s1 > 0), 1.0, np.where((s0 > 0) & (s1 == 0), LOSS, np.where((s0 == 0) & (s1 > 0), 0.15, 0.0)))
    return X, A, s0, s1, w * np.abs(np.clip(A, -3000, 3000)) * k, w
def fit(X, A, sw, nt, dp):
    g = GradientBoostingClassifier(n_estimators=nt, max_depth=dp, learning_rate=0.05, subsample=0.8, random_state=0, min_samples_leaf=40)
    m = sw > 0; g.fit(X[m], (A[m] > 0).astype(int), sample_weight=sw[m] / sw[m].mean()); return g
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "fit":
        LOSS, nt, dp, out = float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        D = [load(f, LOSS) for f in ("s71.npz", "s72.npz")]
        g = fit(np.vstack([d[0] for d in D]), np.concatenate([d[1] for d in D]), np.concatenate([d[4] for d in D]), nt, dp)
        open(out, "w").write(export(g)); print("yazildi", out); sys.exit()
    Xb, Ab, s0b, s1b, _, wb = load("s72.npz", 1)
    for LOSS in (3.0, 6.0):
        Xa, Aa, _, _, swa, _ = load("s71.npz", LOSS)
        for nt, dp in ((200, 3), (300, 4)):
            p = fit(Xa, Aa, swa, nt, dp).predict_proba(Xb)[:, 1]
            out = []
            for T in (0.6, 0.7, 0.8, 0.9, 0.95):
                sk = p > T; both = sk & (s0b > 0) & (s1b > 0)
                out.append(f"T{T}: verim {np.sum((wb*Ab)[both]):+6.1f} kayip {int(np.sum(sk & (s0b > 0) & (s1b == 0)))} sec {sk.mean():.2f}")
            print(f"LOSS {LOSS} {nt}d{dp}: " + " | ".join(out))
    print("kahin:", round(np.sum((wb * Ab)[(Ab > 0) & (s0b > 0) & (s1b > 0)]), 1))
