"""Platform-weighted fill-gate model. Event weight = family-uniform mass x |A| x kind multiplier:
efficiency (both succeed) x1.6, skip loses the case x LOSS, skip rescues a case x 0.15 (platform pays
~nothing for rescues).  Label: skipping is better (A > 0)."""
import sys, numpy as np
from sklearn.ensemble import GradientBoostingClassifier
def load(fn, LOSS=2.0):
    d = np.load(fn); X = d["X"]; A, s0, s1, n = d["Y"].T; fam = d["fam"]
    fams, inv, cnt = np.unique(fam, return_inverse=True, return_counts=True)
    w = 1.0 / cnt[inv]
    k = np.where((s0 > 0) & (s1 > 0), 1.6, np.where((s0 > 0) & (s1 == 0), LOSS, np.where((s0 == 0) & (s1 > 0), 0.15, 0.0)))
    return X, A, s0, s1, fam, w * np.abs(np.clip(A, -3000, 3000)) * k, w
def fit(X, A, sw, nt=200, dp=3, seed=0):
    g = GradientBoostingClassifier(n_estimators=nt, max_depth=dp, learning_rate=0.05, subsample=0.8, random_state=seed, min_samples_leaf=40)
    m = sw > 0; g.fit(X[m], (A[m] > 0).astype(int), sample_weight=sw[m] / sw[m].mean()); return g
def proxy(p, A, s0, s1, w, T):
    """one-step proxy on held-out events: platform-weighted gain of skipping where p > T, and losses."""
    sk = p > T
    eff = np.sum((w * A)[sk & (s0 > 0) & (s1 > 0)]) * 1.6
    lost = int(np.sum(sk & (s0 > 0) & (s1 == 0))); lostw = np.sum((w * A)[sk & (s0 > 0) & (s1 == 0)])
    return eff, lost, lostw
if __name__ == "__main__":
    Xa, Aa, s0a, s1a, fa, swa, wa = load("f61.npz"); Xb, Ab, s0b, s1b, fb, swb, wb = load("f62.npz")
    for LOSS in (2.0, 5.0):
        _, _, _, _, _, swa, _ = load("f61.npz", LOSS)
        for nt, dp in ((150, 3), (300, 4)):
            g = fit(Xa, Aa, swa, nt, dp); p = g.predict_proba(Xb)[:, 1]
            print(f"LOSS {LOSS} agac {nt} d{dp}: " + " | ".join(f"T{T}: verim {e:+.1f} kayip {l}" for T in (0.6, 0.7, 0.8, 0.9) for e, l, _ in [proxy(p, Ab, s0b, s1b, wb, T)]))
    # oracle on held-out (skip exactly the events with A > 0 and no case change) for scale
    print("kahin (tek-adim, kayipsiz):", round(np.sum((wb * Ab)[(Ab > 0) & (s0b > 0) & (s1b > 0)]) * 1.6, 1), "| aile sayisi", len(np.unique(fb)))
