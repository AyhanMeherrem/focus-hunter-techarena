"""v47: probabilistic refine-point pruning (P-gate) on top of v46b.
Each planned refine point gets P(it is the true argmax) from a model trained on exact labels (the
array is known in simulation); points below TAU are not read.  With the gate off: v46b."""
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
BASE = "base46.py"
ANCHOR = "        # Certain-zero test: the final park is the best raw value over the\n"
PRUNE = '''        if {ON}:
            selected = self.ppgate(selected)
'''
METHOD = '''
    def ppgate(self, selected):
        """P-gate: drop planned refine points whose probability of being the true argmax < TAU."""
        import math, bisect
        smp = self.samples; xs = sorted(smp)
        b = max(smp, key=lambda x: smp[x]); bv = smp[b]
        d2 = [smp[x + 1] - 2 * smp[x] + smp[x - 1] for x in xs if x - 1 in smp and x + 1 in smp]
        if len(d2) >= 5:
            c = _median(d2); ls = 1.4826 * _median([abs(t - c) for t in d2]) / 6 ** 0.5
        else:
            ls = _sigma(self.forward)
        sig = _sigma(self.forward); h = max(bv - self.minimum, 1.0); bs = self.base_step
        nb = [x for x in xs if abs(x - b) <= 6 * self.max_step]
        SL = max([abs(smp[nb[i + 1]] - smp[nb[i]]) / (nb[i + 1] - nb[i]) for i in range(len(nb) - 1)] or [h / bs])
        keep = set()
        for x in selected:
            k = bisect.bisect_left(xs, x)
            dl = (bv - smp[xs[k - 1]]) / h if k > 0 else 1e9 / h
            dr = (bv - smp[xs[k]]) / h if k < len(xs) else 1e9 / h
            gl = x - xs[k - 1] if k > 0 else 999; gr = xs[k] - x if k < len(xs) else 999
            dl = max(-5.0, min(50.0, dl)); dr = max(-5.0, min(50.0, dr)); off = x - b
            f = [off / bs, abs(off) / bs, dl, dr, min(dl, dr), min(gl, 50) / bs, min(gr, 50) / bs, ls / h, sig / h, SL * bs / h,
                 1.0 if x > b else 0.0, min(dl, dr) / max(ls / h, 1e-6) / 100]
            z = gbm_ptgt(f)
            if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) >= {TAU}:
                keep.add(x)
        return keep
'''
def feats(fn):
    X = np.load(fn)["X"]; ci, off, tgt, win, ex, dl, dr, gl, gr, ls, sig, h, bs, ok, right, cur, S = X.T
    dl = np.clip(-dl / h, -5, 50); dr = np.clip(-dr / h, -5, 50)
    F = np.c_[off / bs, np.abs(off) / bs, dl, dr, np.minimum(dl, dr), np.minimum(gl, 50) / bs, np.minimum(gr, 50) / bs, ls / h, sig / h, S * bs / h, right,
              np.minimum(dl, dr) / np.maximum(ls / h, 1e-6) / 100]
    return F, tgt > 0
def train(files, out):
    from gbmexport import export
    D = [feats(f) for f in files]
    g = GradientBoostingClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, random_state=0)
    g.fit(np.vstack([d[0] for d in D]), np.concatenate([d[1] for d in D])); open(out, "w").write(export(g))
def source(model=None, TAU=0.001):
    s = open(BASE).read(); assert s.count(ANCHOR) == 1
    s = s.replace(ANCHOR, PRUNE.format(ON=bool(model)) + ANCHOR)
    s = s.replace("    def refine(self):", METHOD.replace("{TAU}", repr(TAU)) + "\n    def refine(self):", 1)
    if model:
        s = s.replace("class _Search:", "# ---- P-gate model (refine point is the argmax?) ----\n" + open(model).read().replace("def gbm_score(", "def gbm_ptgt(") + "\n\n\nclass _Search:", 1)
    return s
if __name__ == "__main__":
    train(["rd901.npz", "rd902.npz"], "gbm_ptgt.py")
    for t in (0.0005, 0.001, 0.002):
        open(f"cand47_p{int(t*10000)}.py", "w").write(source("gbm_ptgt.py", t))
    print("ok")
