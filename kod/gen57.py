"""v57: general post-peak stop expert (overshoot lever) on top of v56b.
At every scan step after the best (d >= 2, dominant best, no rescue window open) the expert may stop
now. Collect: v56b policy, eligible steps are logged and K of them are replayed with a forced stop.
Deploy: stop when the expert is confident; the stop still passes the Z1 band gate."""
import sys
BASE = "solution_v56b_erkendurma_algi70.py"
OLD = '''            self._gu = None
        return self._hook0(index, value)
'''
NEW = '''            self._gu = None
        if index - self.best_index >= 2 and len(self.forward) >= 9 and self.sgate(index, value):
            return "stop"
        return self._hook0(index, value)

    def sfeat(self, index, value):
        """Stop-expert features: pfeat 16 + pfit 10 + model logits 5 + perception 12 + position 3 = 46."""
        import math
        sg = lambda z: 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))
        f = self.pfeat(index, value)
        s1, s2, st = gbm_score(f), gbm_score2(f), gbm_stop(f)
        adv = gbm_adv(f + [s1, s2, st])
        pf = self.pfit(index)
        pa = sg(gbm_astop(f + pf + [s1, s2, st, adv]))
        return f + pf + [s1, s2, st, adv, pa] + self.perc(index) + [index / self.length, (self.length - 1 - index) / self.length,
                                                                     min(5.0, (index - self.best_index) / 100.0)]
'''
COLLECT = '''
    def sgate(self, index, value):
        return False
'''
MODEL = '''
    def sgate(self, index, value):
        """Post-peak stop expert (v57): counterfactual-trained 'stop now beats the policy' model."""
        import math
        f = self.pfeat(index, value)
        if f[5] < %(DOM)r:
            return False
        x = self.sfeat(index, value)
        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_sx(x))))) > %(T)r
'''


def source(mode="collect", model=None, T=0.9, DOM=0.4, base=BASE):
    s = open(base).read()
    assert s.count(OLD) == 1
    s = s.replace(OLD, NEW)
    anchor = "    def pfit(self, index):"
    if mode == "collect":
        s = s.replace(anchor, COLLECT + "\n" + anchor)
    else:
        s = s.replace(anchor, MODEL % {"T": T, "DOM": DOM} + "\n" + anchor)
        code = open(model).read().replace("def gbm_es(", "def gbm_sx(")
        s = s.replace("class _Search:", "# ---- v57 post-peak stop expert ----\n" + code + "\n\n\nclass _Search:", 1)
    return s


if __name__ == "__main__":
    if sys.argv[1] == "collect":
        open("sx_collect_src.py", "w").write(source("collect")); print("yazildi")
    else:
        open(sys.argv[4], "w").write(source("model", sys.argv[2], float(sys.argv[3]))); print("yazildi", sys.argv[4])
