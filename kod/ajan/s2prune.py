"""S2 bandındaki pencereleri yalnızca Z1W > T ise aç (umutsuz pencereleri kırp). 0.9 üstü aynen."""
import sys
code = open('../sonuclar/gbm_z1w.py', encoding='utf-8').read()
src = open('../adaylar/solution_S2_kopya.py', encoding='utf-8').read()
OLD = """        if p > 0.5 and getattr(self, "_bw_best", None) != self.best_index and min(index + 100, self.best_index + 185) > index:"""
assert src.count(OLD) == 1
for T in sys.argv[1:]:
    NEW = """        if p > 0.5 and getattr(self, "_bw_best", None) != self.best_index and min(index + 100, self.best_index + 185) > index and self._z1w(f, p, index) > %s:""" % T
    helper = '''
    def _z1w(self, f, p, index):
        """Z1W uzman kapısı olasılığı (ajan): S2 penceresinin kurtarma şansı."""
        import math
        end = min(index + 100, self.best_index + 185)
        fl = self.floor_level(); h = max(self.best_value - fl, 1.0); sig = _sigma(self.forward) or 1.0
        z1 = math.log(max(p, 1e-12) / max(1.0 - p, 1e-12))
        f2 = f + [z1, (index - self.best_index) / 100.0, self.queries / 100.0, len(self.forward) / 50.0,
                  float(self.length) / 1000.0, min(h / sig, 200.0) / 50.0,
                  (self.best_value - self.minimum) / max(fl, 1.0), (end - index) / 100.0]
        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_z1w(f2)))))

    def z1gate(self, index, value):'''
    s = src.replace(OLD, NEW).replace("\n    def z1gate(self, index, value):", helper, 1)
    s = s.replace("\nclass _Search:", "\n# ---- Z1W uzman kapısı (ajan) ----\n" + code + "\n\n\nclass _Search:", 1)
    out = f"../varyantlar/s2k_{T}.py"; open(out, "w", encoding="utf-8", newline="\n").write(s); print(out)
