"""Logistic perception models with family-prior weights; AUC on held-out seed."""
import numpy as np, json
import lib3, lib5, lib6
from policy import FEAT_NAMES
LOCAL = {"T_mirror": .364, "T_mid_early": .212, "G_s60_r70": .105, "G_s15_r70": .101, "T_mid_late": .101, "T_mid_mid": .084, "T_2nd_higher_far": .022}
FAMS = list(lib3.FAMILIES) + list(lib6.FAMILIES) + list(lib5.FAMILIES)
def famw(mix=0.5):
    u = 1.0 / len(FAMS)
    return {f: mix * LOCAL.get(f, 0.0) + (1 - mix) * u for f in FAMS}
INTER = [("fall", "logdom"), ("d_w", "fall"), ("rebound", "d100"), ("fall", "logzl"), ("d_w", "logmed"), ("bumps", "rebound")]
def expand(X):
    idx = {n: i for i, n in enumerate(FEAT_NAMES)}
    cols = [X] + [(X[:, idx[a]] * X[:, idx[b]])[:, None] for a, b in INTER]
    return np.hstack(cols)
def fit_logit(X, y, w, lam=1.0, iters=30):
    mu = X[:, 1:].mean(0); sd = X[:, 1:].std(0) + 1e-9
    Z = np.hstack([X[:, :1], (X[:, 1:] - mu) / sd])
    beta = np.zeros(Z.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(Z @ beta, -30, 30)))
        g = Z.T @ (w * (p - y)) + lam * np.r_[0, beta[1:]]
        H = (Z * (w * p * (1 - p))[:, None]).T @ Z + lam * np.diag(np.r_[0, np.ones(len(beta) - 1)])
        beta -= np.linalg.solve(H, g)
    # fold standardisation into raw-space weights
    braw = beta.copy(); braw[1:] = beta[1:] / sd; braw[0] = beta[0] - np.sum(beta[1:] * mu / sd)
    return braw
def auc(p, y, w):
    o = np.argsort(p); y = y[o]; w = w[o]
    pos = w * y; neg = w * (1 - y)
    cneg = np.cumsum(neg)
    return float(np.sum(pos * cneg) / (pos.sum() * neg.sum()))
def load(fn, mix=0.5):
    d = np.load(fn); fw = famw(mix)
    w = np.array([fw[f] for f in d["fam"]])
    # per-family normalisation so each family contributes its prior mass
    for f in set(d["fam"]):
        m = d["fam"] == f; w[m] = w[m] / m.sum()
    return expand(d["X"]), d["Y"], w, d["fam"]
if __name__ == "__main__":
    Xtr, Ytr, wtr, _ = load("pdata_701.npz"); Xte, Yte, wte, fte = load("pdata_702.npz")
    res = {}
    for k, name in ((0, "ileride"), (1, "bitti")):
        for lam in (0.1, 1.0, 10.0):
            b = fit_logit(Xtr, Ytr[:, k], wtr * len(wtr), lam)
            p = 1 / (1 + np.exp(-np.clip(Xte @ b, -30, 30)))
            print(f"{name:8s} lam {lam:5.1f}  AUC(test) {auc(p, Yte[:, k], wte):.3f}  taban oran {np.sum(wte*Yte[:,k])/wte.sum():.3f}")
        res[name] = list(fit_logit(np.vstack([Xtr, Xte]), np.r_[Ytr[:, k], Yte[:, k]], np.r_[wtr, wte] * (len(wtr) + len(wte)), 1.0))
    json.dump(res, open("pmodel.json", "w"))
    names = FEAT_NAMES + [f"{a}*{b}" for a, b in INTER]
    for nm in res:
        print(nm, " ".join(f"{n}:{v:+.2f}" for n, v in zip(names, res[nm])))
