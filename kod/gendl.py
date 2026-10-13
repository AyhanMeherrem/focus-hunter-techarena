"""v50 deadline decision (Z2 rescue): when the scan gets D0 positions past the current best (once per
best), ask dgate whether to stop now (refine and park) instead of running on into the certain-zero
zone. dgate=False everywhere reproduces v49a."""
BASE = "base49.py"
def source(D0=185, gate_code="        return False\n", model=None):
    s = open(BASE).read()
    old = "            contrast = self.best_value - self.minimum\n            act = self.hook(index, value)"
    assert s.count(old) == 1
    s = s.replace(old, f'''            if distance >= {D0} and getattr(self, "_dl_best", None) != self.best_index:
                self._dl_best = self.best_index
                if self.dgate(index, value, distance):
                    return
''' + old)
    meth = "\n    def dgate(self, index, value, distance):\n" + gate_code
    s = s.replace("    def ffeat(self, index, value, target):", meth + "\n    def ffeat(self, index, value, target):", 1)
    if model:
        s = s.replace("class _Search:", "# ---- deadline gate model ----\n" + open(model).read().replace("def gbm_score(", "def gbm_dl(") + "\n\n\nclass _Search:", 1)
    return s
if __name__ == "__main__":
    for d in (150, 185):
        open(f"cand50_fix{d}.py", "w").write(source(d, "        return True\n"))
    open("cand50_off.py", "w").write(source(185))
