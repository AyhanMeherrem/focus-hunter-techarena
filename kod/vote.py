"""Pseudo reverse-engineering by weighted voting.

Voters are platform mixtures fitted (difference-NNLS, fit.fit) on
  - a library choice: realistic (lib2), old (lib) or both concatenated,
  - a ridge level,
  - a training subset of the platform versions (all, leave-one-out, leave-two-out).
Each voter's weight is exp(-(err/TAU)^2) where err is its RMSE on the versions it
did not see (or its in-sample RMSE x 1.5 when it saw them all).
"""
import itertools, sys
import numpy as np
from fit import fit, PLATFORM, BASE

TAU = 40.0


def load_lib(npz, paths_order):
    d = np.load(npz)
    M = d["M"].mean(axis=2); P = list(d["paths"]); F = list(d["fams"])
    return np.array([M[P.index(p)] for p in paths_order]), F


def libraries(order):
    R, FR = load_lib("rcal9.npz", order)
    O, FO = load_lib("ocal9.npz", order)
    Z = np.zeros((len(order), 1))
    return {"gercekci": (np.hstack([R, Z]), FR + ["ZERO"]),
            "eski": (np.hstack([O, Z]), FO + ["ZERO"]),
            "birlesik": (np.hstack([R, O, Z]), FR + FO + ["ZERO"])}


def voters(order, P, libs, exclude=()):
    idx_all = [i for i in range(len(order)) if order[i] not in exclude]
    bi = order.index(BASE)
    out = []
    rng = np.random.default_rng(0)
    pairs = list(itertools.combinations([i for i in idx_all if i != bi], 2))
    rng.shuffle(pairs)
    subsets = [(tuple(idx_all), ())] + [(tuple(j for j in idx_all if j != i), (i,)) for i in idx_all if i != bi] \
        + [(tuple(j for j in idx_all if j not in pr), pr) for pr in pairs[:25]]
    for name, (S, F) in libs.items():
        for lam in (0.0, 1e-3, 1e-2):
            for train, held in subsets:
                tr = list(train)
                w = fit(S[tr], P[tr], lam, tr.index(bi))
                if held:
                    e = [(S[h] - S[bi]) @ w - (P[h] - P[bi]) for h in held]
                    err = float(np.sqrt(np.mean(np.square(e))))
                else:
                    r = (S[tr] - S[bi]) @ w - (P[tr] - P[bi])
                    err = 1.5 * float(np.sqrt(np.mean(r ** 2)))
                out.append(dict(lib=name, lam=lam, held=held, w=w, err=err, vote=np.exp(-(err / TAU) ** 2)))
    return out


def predict(vs, libs, delta_by_lib):
    """delta_by_lib[lib] = candidate - reference family-score vector for that library."""
    vals = np.array([v["w"] @ delta_by_lib[v["lib"]] for v in vs])
    wts = np.array([v["vote"] for v in vs]); wts = wts / wts.sum()
    mean = float(vals @ wts)
    order = np.argsort(vals); cw = np.cumsum(wts[order])
    p10 = float(vals[order][np.searchsorted(cw, 0.10)])
    p90 = float(vals[order][min(len(vals) - 1, np.searchsorted(cw, 0.90))])
    return mean, p10, p90


if __name__ == "__main__":
    order = list(PLATFORM)
    P = np.array([PLATFORM[p] for p in order])
    libs = libraries(order)
    bi = order.index(BASE)
    # honest nested test: hold version out completely, vote with the rest
    print("ic ice dogrulama (surum tamamen disarida, oylama ile tahmin):")
    errs = []
    for i, p in enumerate(order):
        if i == bi:
            continue
        vs = voters(order, P, libs, exclude=(p,))
        deltas = {k: S[i] - S[bi] for k, (S, F) in libs.items()}
        m, lo, hi = predict(vs, libs, deltas)
        errs.append(m - (P[i] - P[bi]))
        print(f"  {p:30s} tahmin {m:+7.1f} [{lo:+.0f},{hi:+.0f}]  gercek {P[i]-P[bi]:+7.1f}  hata {m-(P[i]-P[bi]):+6.1f}")
    print(f"oylama ic ice RMSE: {np.sqrt(np.mean(np.square(errs))):.1f}")
    vs = voters(order, P, libs)
    tot = {}
    for v in vs:
        tot[v["lib"]] = tot.get(v["lib"], 0) + v["vote"]
    s = sum(tot.values())
    print("kutuphane oy paylari:", {k: round(x / s, 3) for k, x in tot.items()})
