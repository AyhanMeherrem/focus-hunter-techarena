"""v59: far-rescue gate on top of v58a. When the scan is about to end (Z1 band gate says no), a model trained on
unbounded-continuation replays may keep scanning to the end of the array (closed by a new best).
usage: python3 gen59.py MODEL.py T OUT.py"""
import sys
BASE = "solution_v58a_tepesonrasi60.py"
OLD = '''        if pz >= 0.5:
            self._z1b = self.best_index
            self._gu = (lim, self.best_index)
            return True
        return False
'''
NEW = '''        if pz >= 0.5:
            self._z1b = self.best_index
            self._gu = (lim, self.best_index)
            return True
        return self.fargate(index, value, pz)

    def fargate(self, index, value, pz):
        """Far rescue (v59): the best looks like a background artefact (drift / dark / far peak); keep
        scanning to the end of the array unless a new best closes the window."""
        import math
        if getattr(self, "_farb", None) == self.best_index:
            return False
        fw = self.forward; b = self.best_index; bv = self.best_value
        xs = [x for x, _ in fw]; ys = [v for _, v in fw]; n = len(fw)
        mx = sum(xs) / n; my = sum(ys) / n
        sxx = sum((x - mx) ** 2 for x in xs) or 1.0
        sl = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
        res = [y - (my + sl * (x - mx)) for x, y in zip(xs, ys)]
        ss = sum(r * r for r in res); st = sum((y - my) ** 2 for y in ys) or 1.0
        gs = max(_sigma(fw) or 1.0, 1e-6)
        h = max(bv - self.floor_level(), 1.0)
        above = (bv - (my + sl * (b - mx))) / gs
        x = (self.pfeat(index, value) + self.pfit(index) + self.perc(index)
             + [index / self.length, (self.length - 1 - index) / self.length, b / self.length]
             + [sl * self.length / h, 1.0 - ss / st, min(50.0, above), min(5.0, (index - b) / 200.0), pz])
        if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_far(x))))) > %(T)r:
            self._farb = self.best_index
            self._gu = (self.length + 1, self.best_index)
            return True
        return False
'''

if __name__ == "__main__":
    model, T, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    s = open(BASE).read()
    assert s.count(OLD) == 1
    s = s.replace(OLD, NEW % {"T": T})
    code = open(model).read().replace("def gbm_es(", "def gbm_far(")
    s = s.replace("class _Search:", "# ---- v59 far rescue ----\n" + code + "\n\n\nclass _Search:", 1)
    open(out, "w").write(s); print("yazildi", out)
