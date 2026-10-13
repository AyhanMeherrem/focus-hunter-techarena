"""v55: friend's F-P guards ported onto v54s2 (our stack: fill46 + veto, P-gate + sequential P, R1, Z2, Z1 band).
G1 (dominance margin): when a climb region was left coarse, the left-dominance pruning margin grows 0.01h -> C*h.
   G1a: flag = our veto skipped a fill fill46 proposed (exact port of 'F skipped').
   G1b: flag = the original climb rule (fill_here) wanted to fill but the final gate did not (fill46 no or veto).
G2 (P regime guard): sigma_scan / h >= G -> P-gate off (plan pruning and sequential pruning)."""
import sys
BASE = "solution_v54s2_z1_modelbandi.py"
NL = "\n"
FG_OLD = '''        z = gbm_fill(self.ffeat(index, value, target))
        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) <= 0.65
'''
FG_A = '''        z = gbm_fill(self.ffeat(index, value, target))
        keep = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) <= 0.65
        if not keep:
            self.fskipped = True
        return keep
'''
FG_HEAD = '''    def fgate(self, index, value, target):
        """F-gate: skip a climb fill when the model is confident the true top is not here yet."""
'''
FG_HEAD_B = '''    def fgate(self, index, value, target):
        """F-gate with a coarse-region flag: if the original climb rule wanted this fill but the
        learned gates declined it, the region near the top stays coarse (guard G1 widens the margin)."""
        cf = getattr(self, "climb_fills", 0)
        old = self.fill_here(index, value, target)
        self.climb_fills = cf
        ok = self._fgate0(index, value, target)
        if old and not ok:
            self.fskipped = True
        return ok

    def _fgate0(self, index, value, target):
'''
MARG = "margin = max(4 * local_sigma, 0.01 * (self.samples[b] - self.minimum))"
PG_SEL = "        if True:" + NL + "            selected = self.ppgate(selected)"
PG_POS = "if self.pscore_all([position]).get(position, 1.0) < 0.0007:"


def source(g1=None, C=0.05, G=None):
    s = open(BASE).read()
    if g1:
        if g1 == "a":
            assert s.count(FG_OLD) == 1; s = s.replace(FG_OLD, FG_A)
        else:
            assert s.count(FG_HEAD) == 1; s = s.replace(FG_HEAD, FG_HEAD_B)
        assert s.count(MARG) == 1
        s = s.replace(MARG, MARG.replace("0.01 *", f"({C} if getattr(self, 'fskipped', False) else 0.01) *"))
    if G is not None:
        assert s.count(PG_SEL) == 1 and s.count(PG_POS) == 2
        s = s.replace(PG_SEL, f"        self.pon = _sigma(self.forward) < {G} * max(self.best_value - self.minimum, 1)" + NL +
                      "        if self.pon:" + NL + "            selected = self.ppgate(selected)")
        s = s.replace(PG_POS, "if self.pon and self.pscore_all([position]).get(position, 1.0) < 0.0007:")
    return s


if __name__ == "__main__":
    V = {"G1a": dict(g1="a"), "G1b": dict(g1="b"), "G2": dict(G=0.08),
         "G1aG2": dict(g1="a", G=0.08), "G1bG2": dict(g1="b", G=0.08)}
    for k, kw in V.items():
        open(f"cand55_{k}.py", "w").write(source(**kw)); print("yazildi", k)
