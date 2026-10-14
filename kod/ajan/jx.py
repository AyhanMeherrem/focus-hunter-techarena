"""JX: öğrenilmiş büyük adım (yaklaşma okumalarını azaltmak).

Tarama her adımda next_step ile adım seçer. JX: "bu adımı 2 katına çıkarsam politika toplamda daha mı iyi?"
Karşı-olgusal: olaylar kaydedilir, K tanesi zorla 2x adımla yeniden oynatılır. Etiket bütün sonraki etkileri
(kapıların tepkisi, kaçan tepe, okuma tasarrufu) içerir; böylece adım değişikliği yeniden eğitimsiz güvenle öğrenilir.

python jx.py src BASE OUT
python jx.py collect SEED CNT OUT        (JXSRC = toplama kaynağı)
python jx.py build BASE MODEL T OUT
"""
import sys, os, random
import numpy as np
K_ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(K_, "..", "..", "5_kod"))

ANCHOR = "            step = self.next_step(slope, variation, meaningful)\n"
HOOK = ANCHOR + ("            if len(self.forward) >= 9 and step >= 2 and self.jgate(index, value, step, slope, variation, relative_variation, meaningful):\n"
                 "                step = 2 * step\n")
FEAT = '''    def jfeat(self, index, value, step, slope, variation, relative_variation, meaningful):
        return self.pfeat(index, value) + [step / self.max_step, step / self.base_step, slope, variation,
                                           min(relative_variation, 5.0), 1.0 if meaningful else 0.0,
                                           len(self.forward) / 50.0, self.queries / 100.0,
                                           min((index - self.best_index) / 100.0, 5.0), float(getattr(self, "_jn", 0))]

'''
COLLECT_DEF = FEAT + "    def jgate(self, index, value, step, slope, variation, relative_variation, meaningful):\n        return False\n\n    def pfeat(self, index, value):"
MODEL_DEF = FEAT + '''    def jgate(self, index, value, step, slope, variation, relative_variation, meaningful):
        """JX learned long step: counterfactual 'doubling this scan step beats the policy'."""
        import math
        x = self.jfeat(index, value, step, slope, variation, relative_variation, meaningful)
        if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_jx(x))))) > %(T)r:
            self._jn = getattr(self, "_jn", 0) + 1
            return True
        return False

    def pfeat(self, index, value):'''


def src(base, mode="collect", model=None, T=0.8):
    s = open(base, encoding="utf-8").read().replace("\r\n", "\n")
    assert s.count(ANCHOR) == 1 and s.count("    def pfeat(self, index, value):") == 1
    s = s.replace(ANCHOR, HOOK)
    if mode == "collect":
        s = s.replace("    def pfeat(self, index, value):", COLLECT_DEF)
    else:
        s = s.replace("    def pfeat(self, index, value):", MODEL_DEF % {"T": T})
        code = open(model, encoding="utf-8").read().replace("def gbm_es(", "def gbm_jx(")
        s = s.replace("class _Search:", "# ---- JX: learned long scan step ----\n" + code + "\n\n\nclass _Search:", 1)
    return s


_M = {}
SRC = os.environ.get("JXSRC", os.path.join(K_, "..", "varyantlar", "jx_collect.py"))
KK = int(os.environ.get("K", "4"))


def mod():
    import fhx
    if "m" not in _M:
        m = fhx.load("jx", open(SRC, encoding="utf-8").read())

        def jgate(self, index, value, step, slope, variation, relative_variation, meaningful):
            self._sc += 1
            if self._force is not None:
                if self._sc == self._force:
                    self._jn = getattr(self, "_jn", 0) + 1
                    return True
                return False
            self._ev.append((self._sc, self.jfeat(index, value, step, slope, variation, relative_variation, meaningful)))
            return False
        m._Search.jgate = jgate
        oi = m._Search.__init__

        def init(self, n):
            oi(self, n); self._sc = 0; self._force = _M.get("force"); self._ev = []; _M["S"] = self
        m._Search.__init__ = init
        _M["m"] = m
    return _M["m"]


def play(arr, force=None):
    import fhx
    _M["force"] = force; m = mod(); r, _ = fhx.run(m, arr); return r[0], _M["S"]._ev


def job(a):
    import fhx
    ln, f, seed, cnt = a; rows = []
    for ci, arr in enumerate(fhx.LIBS[ln].make(f, seed, cnt)):
        s0, ev = play(arr)
        rng = random.Random(hash((ln, f, seed, ci, "jx")) & 0xffffffff)
        for k, x in rng.sample(ev, min(KK, len(ev))):
            s1, _ = play(arr, k)
            rows.append(list(x) + [s1 - s0, s1, s0, len(arr)])
    return a, np.array(rows, float)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "src":
        open(sys.argv[3], "w", encoding="utf-8", newline="\n").write(src(sys.argv[2])); print("yazıldı")
    elif cmd == "collect":
        import fhx
        from multiprocessing import Pool
        seed, cnt, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        libs = os.environ.get("LIBS", "orxtpsgh")
        jobs = [(l, f, seed, cnt if l != "h" else 2 * cnt) for l in libs for f in fhx.LIBS[l].FAMILIES]
        X = []; FAM = []
        with Pool(int(os.environ.get("JOBS", "15"))) as p:
            for a, r in p.imap_unordered(job, jobs, chunksize=1):
                if len(r):
                    X.append(r); FAM += [f"{a[0]}:{a[1]}"] * len(r)
        R = np.vstack(X)
        np.savez(out, X=R[:, :-4], Y=R[:, -4:], fam=np.array(FAM))
        A, s1, s0 = R[:, -4], R[:, -3], R[:, -2]
        both = (s0 > 0) & (s1 > 0)
        print("olay", len(R), "2x>politika", round(float((A > 0).mean()), 3), "verim-ort", round(float(A[both].mean()), 2),
              "kaybettirir", int(((s1 == 0) & (s0 > 0)).sum()), "kurtarır", int(((s1 > 0) & (s0 == 0)).sum()))
    elif cmd == "build":
        base, model, T, out = sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]
        open(out, "w", encoding="utf-8", newline="\n").write(src(base, "model", model, T)); print("yazıldı", out)
