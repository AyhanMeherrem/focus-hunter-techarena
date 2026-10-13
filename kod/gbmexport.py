"""Train compact GBM veto model on decision points and export it as pure-Python code."""
import numpy as np, json, sys
from sklearn.ensemble import GradientBoostingClassifier
from trainp import famw, auc
from policy import FEAT_NAMES
def load(fn, mix):
    d = np.load(fn); fw = famw(mix)
    w = np.array([fw[f] for f in d["fam"]])
    for f in set(d["fam"]):
        m = d["fam"] == f; w[m] = w[m] / m.sum()
    y = ((d["Y"][:, 0] == 1) & (d["Y"][:, 1] < 150)).astype(float)
    return d["X"], y, w
def export(g, name="gbm_score"):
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
if __name__ == "__main__":
    mix = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
    ntree = int(sys.argv[2]) if len(sys.argv) > 2 else 80
    Xtr, ytr, wtr = load("dec_711.npz", mix); Xte, yte, wte = load("dec_712.npz", mix)
    g = GradientBoostingClassifier(n_estimators=ntree, max_depth=3, learning_rate=0.08, subsample=0.8, random_state=0)
    g.fit(Xtr, ytr, sample_weight=wtr * len(wtr))
    p = g.predict_proba(Xte)[:, 1]
    print(f"mix {mix} agac {ntree}: AUC {auc(p, yte, wte):.3f}")
    # final model on both seeds
    g.fit(np.vstack([Xtr, Xte]), np.r_[ytr, yte], sample_weight=np.r_[wtr, wte] * (len(wtr) + len(wte)))
    code = export(g)
    ns = {}; exec(code, ns)
    pr = np.array([1 / (1 + np.exp(-ns["gbm_score"](list(x)))) for x in Xte[:200]])
    print("export kontrol max fark", float(np.max(np.abs(pr - g.predict_proba(Xte[:200])[:, 1]))))
    open(f"gbm_veto_m{mix}.py", "w").write(code)
    print("satir", code.count("\n"))
