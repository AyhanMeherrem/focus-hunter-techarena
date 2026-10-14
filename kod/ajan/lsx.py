"""Düşük baskınlıklı tepe-sonrası durma uzmanı (LSX).

Mevcut bütün durma uzmanları log-baskınlık f[5] >= 0.4 ister; düşük kontrastlı vakalarda yalnızca kural
durmaları kalıyor ve aşım ~90-100. LSX: f[5] < 0.4 iken her tepe-sonrası adımda (d >= 2) "şimdi dur"
politikadan iyi mi? Karşı-olgusal: olaylar kaydedilir, K tanesi zorla durdurularak yeniden oynatılır.

python lsx.py src  BASE OUT            # kaynak (toplama kipi: lgate False)
python lsx.py collect SEED CNT OUT     # veri
python lsx.py train TRAIN,.. TEST,..   # değerlendirme
python lsx.py build BASE MODEL T OUT [FLO FHI]   # dağıtım kaynağı
"""
import sys, os, random
import numpy as np
K_ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(K_, "..", "..", "5_kod"))

ANCHOR = "        if index - self.best_index >= 2 and len(self.forward) >= 9 and self.sgate(index, value):\n            return \"stop\"\n"
HOOK = ANCHOR + "        if index - self.best_index >= 2 and len(self.forward) >= 9 and self.lgate(index, value):\n            return \"stop\"\n"
COLLECT_DEF = "    def lgate(self, index, value):\n        return False\n\n    def sfeat(self, index, value):"
MODEL_DEF = '''    def lgate(self, index, value):
        """Low-dominance post-peak stop expert (LSX): counterfactual 'stop now beats the policy' for
        weak peaks (log-dominance below the other stop experts' 0.4 floor)."""
        import math
        f = self.pfeat(index, value)
        if not (%(FLO)r <= f[5] < %(FHI)r):
            return False
        x = self.sfeat(index, value)
        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_lsx(x))))) > %(T)r

    def sfeat(self, index, value):'''
FLO, FHI = -99.0, 0.4


def src(base, mode="collect", model=None, T=0.8, flo=FLO, fhi=FHI):
    s = open(base, encoding="utf-8").read().replace("\r\n", "\n")
    assert s.count(ANCHOR) == 1
    s = s.replace(ANCHOR, HOOK)
    assert s.count("    def sfeat(self, index, value):") == 1
    if mode == "collect":
        s = s.replace("    def sfeat(self, index, value):", COLLECT_DEF)
    else:
        s = s.replace("    def sfeat(self, index, value):", MODEL_DEF % {"T": T, "FLO": flo, "FHI": fhi})
        code = open(model, encoding="utf-8").read().replace("def gbm_es(", "def gbm_lsx(")
        s = s.replace("class _Search:", "# ---- LSX: low-dominance post-peak stop expert ----\n" + code + "\n\n\nclass _Search:", 1)
    return s


_M = {}
SRC = os.environ.get("LSXSRC", os.path.join(K_, "..", "varyantlar", "lsx_collect.py"))
KK = int(os.environ.get("K", "4"))


def mod():
    import fhx
    if "m" not in _M:
        m = fhx.load("lsx", open(SRC, encoding="utf-8").read())

        orig = m._Search.lgate
        dag = os.environ.get("LSXDAGGER") == "1"
        elo, ehi = float(os.environ.get("ELO", FLO)), float(os.environ.get("EHI", FHI))

        def lgate(self, index, value):
            f = self.pfeat(index, value)
            if not (elo <= f[5] < ehi):
                return orig(self, index, value) if dag else False
            self._sc += 1
            if self._force is not None:
                if self._sc == self._force:
                    return True
                return orig(self, index, value) if dag else False
            self._ev.append((self._sc, self.sfeat(index, value)))
            return orig(self, index, value) if dag else False
        m._Search.lgate = lgate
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
        rng = random.Random(hash((ln, f, seed, ci)) & 0xffffffff)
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
        print("olay", len(R), "dur>politika", round(float((A > 0).mean()), 3), "verim-ort", round(float(A[both].mean()), 1),
              "dur kaybettirir", int(((s1 == 0) & (s0 > 0)).sum()), "dur kurtarır", int(((s1 > 0) & (s0 == 0)).sum()))
    elif cmd == "train":
        sys.path.append("C:/Dev/focus-hunter-techarena/kod")
        from sxtrain import load, fit, proxy
        from sklearn.metrics import roc_auc_score
        tr = sys.argv[2].split(","); te = sys.argv[3].split(",")
        for LOSS in (5.0, 10.0):
            Dtr = load(tr, LOSS); Dte = load(te, LOSS)
            g = fit(Dtr); p = g.predict_proba(Dte["X"])[:, 1]
            lossy = (Dte["s1"] == 0) & (Dte["s0"] > 0)
            print(f"LOSS {LOSS}: kayıp-AUC {roc_auc_score(lossy.astype(int), -p):.3f} | " + " | ".join(
                f"T{T}: {e:+8.0f} k{l} r{r} n{n}" for T in (0.6, 0.7, 0.8, 0.9, 0.95) for e, l, r, n in [proxy(p, Dte, T)]), flush=True)
        if len(sys.argv) > 4:
            from gbmexport import export
            LOSS, out = float(sys.argv[4]), sys.argv[5]
            D = load(tr + te, LOSS); g = fit(D)
            open(out, "w").write(export(g, "gbm_es")); print("yazildi", out)
    elif cmd == "build":
        base, model, T, out = sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]
        flo = float(sys.argv[6]) if len(sys.argv) > 6 else FLO
        fhi = float(sys.argv[7]) if len(sys.argv) > 7 else FHI
        open(out, "w", encoding="utf-8", newline="\n").write(src(base, "model", model, T, flo, fhi)); print("yazıldı", out)
