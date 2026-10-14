"""S2 + Z1W: S2'nin bandı (0.5<p<=0.9) aynen; p<=0.5 olduğunda Z1W uzman kapısı ek sınırlı pencere açabilir."""
import sys
code = open('../sonuclar/gbm_z1w.py', encoding='utf-8').read()
src = open('../adaylar/solution_S2_kopya.py', encoding='utf-8').read()
OLD = """            self._gu = (min(index + 100, self.best_index + 185), self.best_index)
            return True
        return False"""
assert src.count(OLD) == 1
for T in sys.argv[1:]:
    NEW = OLD[:-len("        return False")] + """        # Z1W (ajan): S2 bandının altında (p <= 0.5) uzman kapı ek sınırlı pencere açabilir
        end = min(index + 100, self.best_index + 185)
        if p <= 0.5 and end > index and getattr(self, "_bw_best", None) != self.best_index:
            fl = self.floor_level(); h = max(self.best_value - fl, 1.0); sig = _sigma(self.forward) or 1.0
            z1 = math.log(max(p, 1e-12) / max(1.0 - p, 1e-12))
            f2 = f + [z1, (index - self.best_index) / 100.0, self.queries / 100.0, len(self.forward) / 50.0,
                      float(self.length) / 1000.0, min(h / sig, 200.0) / 50.0,
                      (self.best_value - self.minimum) / max(fl, 1.0), (end - index) / 100.0]
            if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_z1w(f2))))) > %s:
                self._bw_best = self.best_index
                self._gu = (end, self.best_index)
                return True
        return False""" % T
    s = src.replace(OLD, NEW).replace("\nclass _Search:", "\n# ---- Z1W uzman kapısı (ajan) ----\n" + code + "\n\n\nclass _Search:", 1)
    out = f"../varyantlar/s2p_{T}.py"; open(out, "w", encoding="utf-8", newline="\n").write(s); print(out)
