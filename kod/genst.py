"""Build a v54 stacked-fill solution: cand54_B + meta-gate model gbm_stk over both fill models."""
import sys
BASE = "cand54_B.py"
NEW = '''    def fgate(self, index, value, target):
        """Stacked fill gate: the learned climb fill (fill46) and our skip model (gbm_fill) both score
        the fill batch; a meta-model trained on exact counterfactual replays makes the final call."""
        if len(self.forward) < 4 or len(self.fills) + (target - index - 1) > 40:
            return False
        if self.queries + (target - index - 1) > self.QUERY_LIMIT - 14:
            return False
        import math
        used = len(self.fills)
        need = -2.4423470353692043 if used < 16 else (-1.7346010553881064 if used < 28 else -0.8472978603872036)
        f46 = self.ffeat46(index, value, target)
        z46 = gbm_fill46(f46) - need
        if z46 < -%(M)r:
            return False
        fs = self.ffeat(index, value, target)
        zs = gbm_fill(fs)
        d0 = 1.0 if (z46 > 0 and self.best_value - self.minimum >= 0.3 * max(self.minimum, 1)
                     and 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, zs)))) <= 0.65) else 0.0
        z = gbm_stk(f46 + fs + [z46, zs, used / 40.0, d0])
        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) > %(T)r
'''


def source(model, T, M=2.0):
    s = open(BASE).read()
    i = s.index("    def fgate(self, index, value, target):"); j = s.index("    def fill_here(", i)
    s = s[:i] + NEW % {"T": T, "M": M} + "\n" + s[j:]
    code = open(model).read()
    s = s.replace("class _Search:", "# ---- stacked fill meta-gate (v54) ----\n" + code + "\n\n\nclass _Search:", 1)
    return s


if __name__ == "__main__":
    model, T, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    open(out, "w").write(source(model, T)); print("yazildi", out)
