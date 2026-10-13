"""v47: approach-step gate (S-gate) on top of v46b.
In the approach regime (climbing edge or flat floor, before any post-peak decision) the gate may
replace one coarse step by a double step and skip that gap's fill; with the gate off behaviour is v46b."""
BASE = "base46.py"
SG = '''
    def sregime(self, index):
        if index != self.best_index and not (len(self.forward) >= 9 and self.best_value - self._floor() < self.FLOOR_MODE * _sigma(self.forward)):
            return 0
        return 1 if index == self.best_index else 2

    def sfeat(self, index, value, step):
        rg = self.sregime(index)
        base = self.ffeat(index, value, min(self.length - 1, index + step)) if len(self.forward) >= 3 else [0.0] * 25
        return base + [step / self.max_step, 1.0 if rg == 1 else 0.0, 1.0 if rg == 2 else 0.0, min(len(self.forward), 20) / 20.0,
                       (self.length - 1 - index) / self.length]

    def sgate(self, index, value, step, target):
        return target
'''
def source(model=None, T=0.9):
    s = open(BASE).read()
    old = "            target = min(self.length - 1, index + step)\n"
    assert s.count(old) == 1
    s = s.replace(old, old + "            if target < self.length - 1 and self.sregime(index):\n"
                              "                t2 = self.sgate(index, value, step, target)\n"
                              "                if t2 != target:\n"
                              "                    index = t2\n"
                              "                    continue\n")
    s = s.replace("    def ffeat(self, index, value, target):", SG + "\n    def ffeat(self, index, value, target):", 1)
    if model:
        code = open(model).read().replace("def gbm_score(", "def gbm_step(")
        s = s.replace("class _Search:", "# ---- S-gate model (double step worth it?) ----\n" + code + "\n\n\nclass _Search:", 1)
        s = s.replace('''    def sgate(self, index, value, step, target):
        return target''', f'''    def sgate(self, index, value, step, target):
        """S-gate: on the approach, take a double step (no fill) when the model is confident the
        skipped coarse sample cannot matter."""
        import math
        z = gbm_step(self.sfeat(index, value, step))
        if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) > {T}:
            return min(self.length - 1, index + 2 * step)
        return target''')
    return s
