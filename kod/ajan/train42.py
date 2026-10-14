"""Cost-sensitive training for the v42 models (A-stop and refine gate) + pure-Python export.

Platform weighting (a/b theory): an outcome difference between two successful runs is an
efficiency difference and counts fully; a difference where one side scores zero is a
won/lost case and is scaled by b_rel = b/a (platform b=0.24, a=1.61 -> 0.15). b_rel=1
reproduces plain simulator expected value. Every library gets the same total weight and
every family inside a library the same share (generalisation first: no family dominates).
"""
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier


def export(g, name):
    s0 = float(g._raw_predict_init(np.zeros((1, g.n_features_in_)))[0, 0])
    lines = [f"def {name}(x):", f"    s = {s0!r}"]
    for est in g.estimators_[:, 0]:
        t = est.tree_
        def rec(node, depth):
            ind = "    " * (depth + 1)
            if t.children_left[node] == -1:
                return [f"{ind}s += {float(g.learning_rate * t.value[node][0][0])!r}"]
            out = [f"{ind}if x[{int(t.feature[node])}] <= {float(t.threshold[node])!r}:"]
            out += rec(t.children_left[node], depth + 1)
            out += [f"{ind}else:"]
            out += rec(t.children_right[node], depth + 1)
            return out
        lines += rec(0, 0)
    lines.append("    return s")
    return "\n".join(lines)


def balance(fams, libs=None):
    """weight per row so that each library sums to 1 and each family in it equally."""
    fams = np.asarray(fams); lib = np.array([f.split(":")[0] for f in fams])
    w = np.zeros(len(fams))
    L = sorted(set(lib)) if libs is None else libs
    for l in L:
        ml = lib == l
        fl = sorted(set(fams[ml]))
        for f in fl:
            mf = fams == f
            w[mf] = 1.0 / len(L) / len(fl) / mf.sum()
    return w


def labels(s_alt, s_ref, b_rel):
    """advantage of the alternative action over the reference, platform-weighted."""
    A = s_alt - s_ref
    both = (s_alt > 0) & (s_ref > 0)
    Ap = np.where(both, A, b_rel * A)
    return Ap


def fit(X, Ap, w, nt=150, dp=3, lr=0.05, leaf=50, seed=0):
    y = (Ap > 0).astype(int)
    sw = w * np.abs(Ap)
    keep = sw > 0
    sw = sw / sw[keep].mean()
    g = GradientBoostingClassifier(n_estimators=nt, max_depth=dp, learning_rate=lr, subsample=0.8,
                                   random_state=seed, min_samples_leaf=leaf)
    g.fit(X[keep], y[keep], sample_weight=sw[keep])
    return g


def offline_gain(p, Ap, w, T):
    """sum of platform-weighted advantage taken where p > T (ignores sequential interaction)."""
    return float(np.sum(w * Ap * (p > T)))
