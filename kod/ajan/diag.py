"""Tek vaka teşhisi: python diag.py sol1.py [sol2.py ...] -- lib:fam:seed:i [...]  (CNT ortamdan, varsayılan 30)
Her çözüm için yol, skor, F-kapısı kararları (varsa) ve refine özetini basar."""
import sys, os, math

KOD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(KOD))
sys.path.insert(0, os.path.join(ROOT, "5_kod"))
import fhx  # noqa: E402


def get_case(cid, cnt):
    ln, fam, seed, i = cid.split(":")
    return fhx.LIBS[ln].make(fam, int(seed), cnt)[int(i)]


def trace(path, arr, verbose=True):
    m = fhx.load(path, open(path, encoding="utf-8").read())
    log = []
    S = m._Search
    if hasattr(S, "fgate"):
        orig = S.fgate

        def fg(self, index, value, target):
            fh = self.fill_here(index, value, target)
            r = orig(self, index, value, target)
            if fh:
                f = self.ffeat(index, value, target)
                z = m.gbm_fill(f)
                log.append(("F", index, target, round(1 / (1 + math.exp(-z)), 3), "fill" if r else "SKIP",
                            dict(sig_h=round(f[6], 3), lc=round(f[5], 2), vd=round(f[12] * 50, 1))))
            return r
        S.fgate = fg
    (sc, Q, D, R, O, d), p = fhx.run(m, arr)
    return dict(sc=sc, Q=Q, D=D, R=R, O=O, d=d, path=p, log=log)


if __name__ == "__main__":
    k = sys.argv.index("--")
    sols, cids = sys.argv[1:k], sys.argv[k + 1:]
    cnt = int(os.environ.get("CNT", "30"))
    for cid in cids:
        arr = get_case(cid, cnt)
        t = fhx.target_of(arr)
        print(f"### {cid}  n={len(arr)} hedef={t} tepe={arr[t]} min={min(arr)} med={sorted(arr)[len(arr)//2]}")
        for s in sols:
            r = trace(s, arr)
            print(f"  {os.path.basename(s)}: sc {r['sc']} Q{r['Q']} D{r['D']} R{r['R']} O{r['O']} d{r['d']} park {r['path'][-1] if r['path'] else None}")
            for e in r["log"]:
                print("     ", e)
            if os.environ.get("PATH_SHOW"):
                print("     yol:", r["path"])
