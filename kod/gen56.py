"""v56 generator: perception chain (perc) + early-stop expert (esgate) on top of v54s2.

perc(index): a reduction chain from raw samples to a few scale-free numbers
  1. normalise: robust floor fl, background scale (MAD) and local noise from second differences
  2. heteroscedasticity: local noise near the best vs background noise
  3. single-peak template: log-Gauss fit (pfit) -> residuals of the right flank in local-noise units
  4. sequential evidence: CUSUM of positive residuals, t-statistic of the latest slope
  5. second-peak structure: prominence of the highest right-flank bump above the valley that
     separates it from the best (in h units and noise units), its distance in peak widths

esgate: loosened early stop (astop > TA_LO with dominance >= DOM_LO) asks a veto model trained on
counterfactual replays (stop now vs fall back to the strict v54s2 policy)."""
import sys, re
BASE = "solution_v54s2_z1_modelbandi.py"

PERC = '''
    def perc(self, index):
        """Perception chain (v56): scale-free noise / template-residual / second-peak evidence."""
        import math
        fw = self.forward; smp = self.samples
        b = self.best_index; bv = self.best_value
        fl = self.floor_level(); h = max(bv - fl, 1.0)
        bg = sorted(v for x, v in fw if abs(x - b) > 3 * self.max_step) or sorted(v for _, v in fw)
        med = bg[len(bg) // 2]
        mad = 1.4826 * sorted(abs(v - med) for v in bg)[len(bg) // 2] or 1.0
        xs = sorted(smp)
        near = [smp[x + 1] - 2 * smp[x] + smp[x - 1] for x in xs
                if x - 1 in smp and x + 1 in smp and abs(x - b) <= 3 * self.max_step]
        if len(near) >= 4:
            c = _median(near); ls = 1.4826 * _median([abs(t - c) for t in near]) / 6 ** 0.5
        else:
            ls = _sigma(fw) or mad
        ls = max(ls, 1e-6)
        gs = max(_sigma(fw) or mad, 1e-6)
        hetero = math.log(max(ls, 1e-6) / gs)
        # single-peak template (Gaussian in value space, centre/width from pfit when available)
        pf = self.pfit(index)
        wv = max(pf[3] * 50.0, self.base_step) if pf[3] > 0 else max(self.base_step, 1.0)
        xv = b + pf[2] * wv if pf[3] > 0 else b
        right = [(x, v) for x, v in fw if x > b]
        res = [((v - fl) - h * math.exp(-0.5 * ((x - xv) / wv) ** 2)) / gs for x, v in right]
        cus = mx = 0.0
        for r in res:
            cus = max(0.0, cus + r - 1.0); mx = max(mx, cus)
        rmax = max(res) if res else 0.0
        rlast = res[-1] if res else 0.0
        # latest slope t-statistic over the last 5 forward samples
        tail = fw[-5:]
        if len(tail) >= 3:
            mx_ = sum(x for x, _ in tail) / len(tail); my_ = sum(v for _, v in tail) / len(tail)
            sxx = sum((x - mx_) ** 2 for x, _ in tail) or 1.0
            sl = sum((x - mx_) * (v - my_) for x, v in tail) / sxx
            tstat = sl * math.sqrt(sxx) / gs
        else:
            tstat = 0.0
        # second-peak structure on the right flank: highest bump after the valley
        prom = promz = dist2 = 0.0
        if right:
            valley = bv; best2 = None
            for x, v in right:
                if best2 is None:
                    valley = min(valley, v)
                    if v > valley + 3 * gs and v > fl + 0.2 * h:
                        best2 = (x, v)
                else:
                    if v > best2[1]:
                        best2 = (x, v)
            if best2 is not None:
                prom = (best2[1] - valley) / h; promz = (best2[1] - valley) / gs
                dist2 = (best2[0] - b) / wv
        return [max(-3.0, min(3.0, hetero)), min(5.0, ls / h), min(5.0, gs / h), max(-20.0, min(50.0, rmax)),
                max(-20.0, min(50.0, rlast)), min(100.0, mx), max(-20.0, min(20.0, tstat)), min(3.0, prom),
                min(100.0, promz), min(20.0, dist2), math.log(max(bv - med, 1.0) / gs), min(20.0, (index - b) / wv)]
'''

OLD_ES = '''        if 1 and d >= 2 and d <= 999 and f[5] >= 0.4:
            if sg(gbm_astop(f + self.pfit(index) + [s1, s2, st, gbm_adv(f + [s1, s2, st])])) > 0.9:
                return "stop"
'''
NEW_ES = '''        if 1 and d >= 2 and d <= 999 and f[5] >= 0.4:
            pa = sg(gbm_astop(f + self.pfit(index) + [s1, s2, st, gbm_adv(f + [s1, s2, st])]))
            if pa > 0.9:
                return "stop"
            if pa > %(TA)r and f[5] >= %(DOM)r and self.esgate(index, value, f, [s1, s2, st, pa]):
                return "stop"
'''
ES_COLLECT = '''
    def esgate(self, index, value, f, extra):
        return True
'''
ES_MODEL = '''
    def esgate(self, index, value, f, extra):
        """Early-stop expert (v56): the loosened early stop fires; a veto model trained on
        counterfactual replays (stop now vs the strict policy) decides whether it is safe."""
        import math
        x = list(f) + self.pfit(index) + list(extra)%(PX)s + [index / self.length, (self.length - 1 - index) / self.length]
        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_es(x))))) > %(T)r
'''


def source(mode="collect", TA=0.5, DOM=0.8, model=None, T=0.8, use_perc=True, base=BASE):
    s = open(base).read()
    assert s.count(OLD_ES) == 1
    s = s.replace(OLD_ES, NEW_ES % {"TA": TA, "DOM": DOM})
    anchor = "    def pfit(self, index):"
    assert s.count(anchor) == 1
    if mode == "collect":
        s = s.replace(anchor, PERC + ES_COLLECT + "\n" + anchor)
    else:
        es = ES_MODEL % {"PX": " + self.perc(index)" if use_perc else "", "T": T}
        s = s.replace(anchor, (PERC if use_perc else "") + es + "\n" + anchor)
        code = open(model).read().replace("def gbm_score(", "def gbm_es(").replace("def gbm_stk(", "def gbm_es(")
        s = s.replace("class _Search:", "# ---- v56 early-stop expert ----\n" + code + "\n\n\nclass _Search:", 1)
    return s


if __name__ == "__main__":
    if sys.argv[1] == "collect":
        open("es_collect_src.py", "w").write(source("collect")); print("yazildi es_collect_src.py")
    else:
        model, T, out = sys.argv[2], float(sys.argv[3]), sys.argv[4]
        up = (sys.argv[5] != "noperc") if len(sys.argv) > 5 else True
        TA = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5
        DOM = float(sys.argv[7]) if len(sys.argv) > 7 else 0.8
        open(out, "w").write(source("model", TA, DOM, model, T, up)); print("yazildi", out)
