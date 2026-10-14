import numpy as np, sys, os, ev, fhx, train42
from sklearn.ensemble import GradientBoostingClassifier
exec(open('z1train.py', encoding='utf-8').read().split("tr = seed")[0])   # X, U, w
y = (U > 0).astype(int); sw = w * np.abs(U); sw = sw / sw.mean()
g = GradientBoostingClassifier(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, random_state=0, min_samples_leaf=50)
g.fit(X, y, sample_weight=sw)
code = train42.export(g, "gbm_z1b")
# doğrulama: export = sklearn
ns = {}; exec(code, ns)
import math
p1 = g.predict_proba(X[:500])[:, 1]; p2 = np.array([1 / (1 + math.exp(-ns['gbm_z1b'](list(x)))) for x in X[:500]])
print("export max fark", np.abs(p1 - p2).max())
src = open('../adaylar/solution_v47_yeniguard_dl08.py', encoding='utf-8').read()
old = "            self._gu = (index + 150, self.best_index)\n            return True\n        return False\n"
assert src.count(old) == 1
for T in sys.argv[1:]:
    new = old[:-len("        return False\n")] + (
        "        # Z1b (ajan): Z1 'dur' dediğinde ikinci, platform-ağırlıklı kurtarma modeli\n"
        "        f2 = f + [gbm_z1(f), (index - self.best_index) / 100.0, self.queries / 100.0, len(self.forward) / 50.0, float(self.length) / 1000.0]\n"
        f"        if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_z1b(f2))))) > {T}:\n"
        "            self._gu = (index + 150, self.best_index)\n"
        "            return True\n"
        "        return False\n")
    s = src.replace(old, new).replace("\nclass _Search:", "\n# ---- Z1b kurtarma modeli (ajan, tohum 51-70 karşı-olgusal) ----\n" + code + "\n\n\nclass _Search:", 1)
    out = f"../varyantlar/z_z1b_{T}.py"
    open(out, "w", encoding="utf-8", newline="\n").write(s); print(out)
