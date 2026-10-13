"""Fit family weights on the simplex so that simulated version scores match
platform scores; leave-one-version-out validation."""
import sys
import numpy as np
from scipy.optimize import minimize

PLATFORM = {
    "solution_v2_3.py": 1342.3,
    "solution_v2_4.py": 1376.9,
    "solution_v2_5_short.py": 1415.7,
    "solution_v2_6_h64.py": 1414.8,
    "solution_v2_6_h80.py": 1431.3,
    "solution_v2_7_near5.py": 1429.0,
    "solution_v2_7_near2.py": 1431.7,
    "solution_v2_7_env140.py": 1380.8,
    "solution_v4.py": 1343.0,
    "solution_v6.py": 1431.7,
    "solution_v6c2.py": 1514.2,
    "solution_v10_cont4.py": 1476.8,
    "solution_v11_cont4g.py": 1460.8,
    "solution_v13.py": 1578.4,
    "solution_v13_aggressive.py": 1586.0,
    "solution_v14.py": 1568.9,
    "solution_v14_h05e.py": 1643.3,
    "solution_v15_01_sampiyon.py": 1810.3,
    "solution_v15_02_agresif.py": 1865.2,
    "solution_v17_sampiyon.py": 1944.8,
    "solution_v18_sampiyon.py": 1950.3,
    "solution_v19_sampiyon.py": 1951.5,
    "solution_v20_sampiyon.py": 2036.4,
    "solution_v22_sampiyon.py": 2088.6,
    "solution_v23_sampiyon.py": 2088.6,
    "solution_v24_sampiyon.py": 2038.8,
    "solution_v25_eb.py": 2088.9,
    "solution_v26_rho70.py": 2111.0,
    "solution_v27b_nr60ux60.py": 2102.6,
    "solution_v27a_norise.py": 2111.0,
    "solution_v28_ux60.py": 2109.7,
    "solution_v29a_lh140.py": 2049.2,
    "solution_v30a_lh70.py": 2083.8,
    "solution_v31a_algi_v40s90.py": 2170.0,
    "solution_v31c_algi_v30s90.py": 2184.9,
    "solution_v33a_algi_v10s90.py": 2179.4,
    "solution_v33b_algi_v15s90.py": 2196.7,
    "solution_v34a_istif_st20.py": 2196.3,
    "solution_v34b_istif_st10.py": 2218.5,
    "solution_v35a_istif_st075.py": 2210.0,
    "solution_v36_istif3_st08.py": 2181.9,
    "solution_v37a_zarf_te70.py": 2206.4,
    "solution_v38a_avantaj_x05.py": 2197.2,
    "solution_v38b_avantaj_dagger.py": 2221.1,
}


BASE = "solution_v2_7_near2.py"


def fit(S, P, lam, base_row=None, level_weight=0.2):
    """Simplex-constrained NNLS fitted mainly on score differences.

    Rows: (S_i - S_base) -> (P_i - P_base) for every version, plus one
    down-weighted level row for the base, a heavy sum-to-one row and ridge
    rows towards the uniform mixture. Differences between close versions are
    the informative part of the platform signal."""
    from scipy.optimize import nnls
    k = S.shape[1]
    u = np.full(k, 1.0 / k)
    big = 1e4
    b = base_row if base_row is not None else int(np.argmin(np.abs(P - P.max())))
    D = S - S[b]
    d = P - P[b]
    rows = [D, level_weight * S[b:b+1], big * np.ones((1, k)), np.sqrt(lam) * np.eye(k) * 1000]
    rhs = [d, level_weight * P[b:b+1], [big], np.sqrt(lam) * u * 1000]
    w, _ = nnls(np.vstack(rows), np.concatenate(rhs), maxiter=10000)
    return w / w.sum()


def load(npz):
    d = np.load(npz)
    return d["M"].mean(axis=2), list(d["paths"]), list(d["fams"])


if __name__ == "__main__":
    means, paths, fams = load(sys.argv[1])
    use = [p for p in paths if p in PLATFORM]
    S = np.array([means[paths.index(p)] for p in use])
    P = np.array([PLATFORM[p] for p in use])
    bi = use.index(BASE)
    for lam in (0.0, 1e-4, 1e-3, 1e-2):
        w = fit(S, P, lam, bi)
        res = S @ w - P
        loo = []
        for i in range(len(use)):
            keep = [j for j in range(len(use)) if j != i]
            kb = keep.index(bi) if bi in keep else keep.index(use.index("solution_v2_6_h80.py"))
            wi = fit(S[keep], P[keep], lam, kb)
            loo.append(S[i] @ wi - P[i])
        loo = np.array(loo)
        print(f"lam={lam:g}: fit RMSE {np.sqrt((res**2).mean()):6.1f} | LOO RMSE {np.sqrt((loo**2).mean()):6.1f} | LOO hatalar "
              + " ".join(f"{u.replace('solution_','').replace('.py','')}:{e:+.0f}" for u, e in zip(use, loo)))
    lam = float(sys.argv[2]) if len(sys.argv) > 2 else 1e-3
    w = fit(S, P, lam, bi)
    np.save("weights.npy", w)
    order = np.argsort(-w)
    print(f"\nagirliklar (lam={lam:g}):")
    for j in order:
        if w[j] > 0.005:
            print(f"  {fams[j]:22s} {w[j]:.3f}")
    print("tahmin vs platform:")
    for p in paths:
        pred = means[paths.index(p)] @ w
        print(f"  {p:28s} tahmin {pred:7.1f}  platform {PLATFORM.get(p, float('nan')):7.1f}")
