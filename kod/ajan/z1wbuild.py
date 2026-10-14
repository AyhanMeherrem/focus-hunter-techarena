import numpy as np, sys, math, train42
from sklearn.ensemble import GradientBoostingClassifier
d = np.load('../sonuclar/z1w_train.npz'); X, s0, s1, ids = d['X'], d['s0'], d['s1'], d['id']
lib = np.array([k[0] for k in ids]); real = np.isin(lib, list("tpsgh"))
both = (s0 > 0) & (s1 > 0); res = (s0 == 0) & (s1 > 0); los = (s0 > 0) & (s1 == 0)
U = np.where(both, 0.35 * (s1 - s0), 0) + 2400 * res - 2400 * los
w = train42.balance([":".join(k.split(":")[:2]) for k in ids]) * np.where(real, 1.0, 0.5)
y = (U > 0).astype(int); sw = w * np.abs(U); sw = sw / sw.mean()
g = GradientBoostingClassifier(n_estimators=400, max_depth=4, learning_rate=0.05, subsample=0.8, random_state=0, min_samples_leaf=50)
g.fit(X, y, sample_weight=sw)
code = train42.export(g, "gbm_z1w")
ns = {}; exec(code, ns)
p1 = g.predict_proba(X[:300])[:, 1]; p2 = np.array([1 / (1 + math.exp(-ns['gbm_z1w'](list(x)))) for x in X[:300]])
print("export fark", np.abs(p1 - p2).max())
open('../sonuclar/gbm_z1w.py', 'w', encoding='utf-8').write(code)
src = open('../yeni/solution_v53a.py', encoding='utf-8').read()
OLD = """        if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_z1(f))))) > 0.9:
            self._gu = (index + 150, self.best_index)
            return True
        return False"""
assert src.count(OLD) == 1
for T in sys.argv[1:]:
    NEW = """        z1 = gbm_z1(f)
        if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z1)))) > 0.9:
            self._gu = (index + 150, self.best_index)
            return True
        # Z1W (ajan): sınırlı kurtarma penceresi uzman kapısı. Karşı-olgusal (dur / sınırlı pencere) etiketlerle
        # eğitildi; pencere en fazla 100 konum, asla best+185'i geçmez, her best için bir kez açılır.
        end = min(index + 100, self.best_index + 185)
        if end > index and getattr(self, "_bw_best", None) != self.best_index:
            fl = self.floor_level(); h = max(self.best_value - fl, 1.0); sig = _sigma(self.forward) or 1.0
            f2 = f + [z1, (index - self.best_index) / 100.0, self.queries / 100.0, len(self.forward) / 50.0,
                      float(self.length) / 1000.0, min(h / sig, 200.0) / 50.0,
                      (self.best_value - self.minimum) / max(fl, 1.0), (end - index) / 100.0]
            if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_z1w(f2))))) > %s:
                self._bw_best = self.best_index
                self._gu = (end, self.best_index)
                return True
        return False""" % T
    s = src.replace(OLD, NEW).replace("\nclass _Search:", "\n# ---- Z1W sınırlı pencere uzman kapısı (ajan; tohum 51-70 karşı-olgusal) ----\n" + code + "\n\n\nclass _Search:", 1)
    out = f"../varyantlar/z1w_{T}.py"; open(out, "w", encoding="utf-8", newline="\n").write(s); print(out)
