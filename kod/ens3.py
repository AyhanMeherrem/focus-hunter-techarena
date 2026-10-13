"""Calibration on the realistic library (optionally + ZERO_MASS), difference fit, LOO."""
import sys
import numpy as np
from fit import fit, PLATFORM, BASE


def prep(npz, zero=True):
    d = np.load(npz)
    M = d["M"].mean(axis=2); paths = list(d["paths"]); fams = list(d["fams"])
    if zero:
        M = np.hstack([M, np.zeros((M.shape[0], 1))]); fams = fams + ["ZERO_MASS"]
    return M, paths, fams


def weights(npz, zero=True, lams=(0.0, 1e-3, 1e-2, 3e-2)):
    M, paths, fams = prep(npz, zero)
    use = [p for p in paths if p in PLATFORM]
    S = np.array([M[paths.index(p)] for p in use]); P = np.array([PLATFORM[p] for p in use])
    bi = use.index(BASE); alt = use.index("solution_v2_6_h80.py")
    W, loo = [], []
    for lam in lams:
        W.append(fit(S, P, lam, bi))
        for i in range(len(use)):
            keep = [j for j in range(len(use)) if j != i]
            kb = keep.index(bi) if bi in keep else keep.index(alt)
            wi = fit(S[keep], P[keep], lam, kb); W.append(wi)
            loo.append((use[i], lam, (S[i] - S[bi]) @ wi - (P[i] - P[bi])))
    return np.array(W), fams, use, S, P, loo


if __name__ == "__main__":
    zero = "--nozero" not in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    W, fams, use, S, P, loo = weights(args[0], zero)
    bi = use.index(BASE); w0 = W[0]
    print("uyum (fark, lam=0):")
    for i, p in enumerate(use):
        print(f"  {p:28s} tahmin Δ {(S[i]-S[bi])@w0:+7.1f}  platform Δ {P[i]-P[bi]:+7.1f}")
    for lam in (0.0, 1e-3, 1e-2):
        errs = [(p, e) for p, l, e in loo if l == lam]
        print(f"LOO lam={lam:g}: RMSE {np.sqrt(np.mean([e*e for _, e in errs])):.1f} | " +
              " ".join(f"{p.replace('solution_','').replace('.py','')}:{e:+.0f}" for p, e in errs))
    print("ortalama agirlik > %2:")
    for j in np.argsort(-W.mean(axis=0)):
        if W[:, j].mean() > 0.02:
            print(f"  {fams[j]:20s} ort {W[:, j].mean():.3f}  min {W[:, j].min():.3f}  max {W[:, j].max():.3f}")
    if len(args) > 1:
        M, paths, _ = prep(args[1], zero); ref = args[2] if len(args) > 2 else "solution_v6c2.py"
        b = M[paths.index(ref)]; rows = []
        for p in paths:
            dl = W @ (M[paths.index(p)] - b); lvl = W @ M[paths.index(p)]
            rows.append((p, lvl.mean(), dl.mean(), np.percentile(dl, 10), np.percentile(dl, 90), (dl > 0).mean()))
        rows.sort(key=lambda r: -r[2])
        print(f"\n{'surum':32s}{'seviye':>8s}{'Δ ort':>8s}{'p10':>8s}{'p90':>8s}{'Δ>0%':>7s}   (ref {ref})")
        for p, lv, m, a, z, pos in rows:
            print(f"{p:32s}{lv:8.1f}{m:+8.1f}{a:+8.1f}{z:+8.1f}{100*pos:7.0f}")
