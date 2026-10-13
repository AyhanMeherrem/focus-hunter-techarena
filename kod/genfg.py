"""v45: fill gate (F-gate) on top of v44.
The climb-fill rule adds the in-between positions when the climb seems to slow down; texture bumps
trigger it far before the true top.  The gate asks a model whether this fill batch is worth its
queries; with the gate off the policy is byte-for-byte v44 behaviour."""
import re
BASE = "base44.py"
FFEAT = '''
    def ffeat(self, index, value, target):
        """Fill-time features: climb shape, quadratic vertex distance, noise, budget, pfit."""
        import math
        fw = self.forward
        fl = self.floor_level(); h = max(self.best_value - fl, 1.0)
        sig = _sigma(fw) or 1.0
        a, b, c = fw[-3:]
        s1 = (b[1] - a[1]) / max(b[0] - a[0], 1); s2 = (c[1] - b[1]) / max(c[0] - b[0], 1)
        vd = 99.0
        spread = max(a[1], b[1], c[1]) - min(a[1], b[1], c[1])
        if spread and b[0] > a[0] and c[0] > b[0]:
            left = ((b[1] - a[1]) / spread) / (b[0] - a[0]); right = ((c[1] - b[1]) / spread) / (c[0] - b[0])
            if left > 0 and right < left:
                aq = (right - left) / (c[0] - a[0]); bq = left - aq * (a[0] + b[0])
                vd = max(-50.0, min(99.0, -bq / (2 * aq) - c[0]))
        rise = [v for x, v in fw if x >= index - 6 * self.max_step]
        return [1.0, s1 * self.base_step / h, s2 * self.base_step / h, max(-2.0, min(2.0, s2 / s1)) if s1 > 0 else 0.0,
                (c[1] - b[1]) / h, math.log1p(max(self.best_value - fl, 0) / max(fl, 1)), min(sig / h, 2.0),
                index / self.length, (target - index) / self.max_step, float(getattr(self, "climb_fills", 0)),
                len(self.fills) / 40.0, len(fw) / 50.0, vd / 50.0, (max(rise) - min(rise)) / h if rise else 0.0,
                (value - fl) / max(fl, 1.0)] + self.pfit(index)

    def fgate(self, index, value, target):
        return self.fill_here(index, value, target)
'''
FNAMES = ["bias", "s1n", "s2n", "s2/s1", "gain", "logdom", "sig_h", "pos", "stepn", "climbfills", "fills40", "nfw50", "vtx50",
          "rise_h", "val_fl"] + [f"pfit{i}" for i in range(10)]
def source(gate_model=None, T=0.9):
    s = open(BASE).read()
    old = "            if target - index > 1 and self.fill_here(index, value, target):"
    assert s.count(old) == 1
    s = s.replace(old, "            if target - index > 1 and self.fgate(index, value, target):")
    s = s.replace("    def fill_here(self, index, value, target):", FFEAT + "\n    def fill_here(self, index, value, target):", 1)
    if gate_model:
        code = open(gate_model).read().replace("def gbm_score(", "def gbm_fill(")
        s = s.replace("class _Search:", "# ---- F-gate model (fill worth its queries?) ----\n" + code + "\n\n\nclass _Search:", 1)
        s = s.replace('''    def fgate(self, index, value, target):
        return self.fill_here(index, value, target)''', f'''    def fgate(self, index, value, target):
        """F-gate: skip a climb fill when the model is confident the true top is not here yet."""
        if not self.fill_here(index, value, target):
            return False
        import math
        z = gbm_fill(self.ffeat(index, value, target))
        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) <= {T}''')
    return s
