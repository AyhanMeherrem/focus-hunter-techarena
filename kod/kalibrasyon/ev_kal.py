"""Aday vs referans: platforma taşınan iki bileşeni ayrı raporlar.

  python kod/kalibrasyon/ev_kal.py ADAY.py [REF.py] [--seeds 9601,9602] [--cnt 20]

1) Verim: iki çözümün de başarılı olduğu tek tepe vakalarında puan farkı (Es), kütüphane bazında.
   Saf verim adımlarında (v53a, v56b, v57b, v58a, v67) platform ≈ 0.5 x Es(r) çıktı (aralık 0.15-0.95).
2) Vaka çevirme: kayıp / kurtarma sayıları. Bunlar yerelden öngörülemiyor (kalibrasyon raporu);
   r veya gerçek dokuda tek bir yeni tek tepe kaybı = gönderme. Public'te çevirme etkisini ölçmek için
   sayaç sondası çifti kullanın (aday ve aday+sayaç20).
"""
import sys, os, time, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "kod"))
os.environ.setdefault("FH_CASE15", os.path.join(ROOT, "datasets", "starter_kit_data", "usecase", "case15.txt"))
import fhx
from multiprocessing import Pool

M = []
def init(paths):
    for p in paths: M.append(fhx.load(p))
def job(t):
    ln, f, s, cnt = t
    return [(ln, f, [fhx.run(m, a)[0] for m in M]) for a in fhx.LIBS[ln].make(f, s, cnt)]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cand"); ap.add_argument("ref", nargs="?", default=os.path.join(ROOT, "cozumler", "solution_v67_dusukdolgu.py"))
    ap.add_argument("--seeds", default="9601,9602"); ap.add_argument("--cnt", type=int, default=20); ap.add_argument("--libs", default="orxtpsgh")
    a = ap.parse_args()
    tasks = [(ln, f, int(s), a.cnt) for ln in a.libs for f in fhx.LIBS[ln].FAMILIES for s in a.seeds.split(",")]
    t0 = time.time()
    with Pool(min(4, os.cpu_count() or 1), initializer=init, initargs=([a.ref, a.cand],)) as p:
        rows = [r for o in p.map(job, tasks) for r in o]
    groups = {"r": "r", "gerçek": "tpsgh", "o": "o", "x": "x", "h": "h"}
    print(f"aday {os.path.basename(a.cand)}  vs  ref {os.path.basename(a.ref)}  ({len(rows)} vaka, {time.time()-t0:.0f}s)")
    esr = None
    for g, libs in groups.items():
        rs = [r for r in rows if r[0] in libs]
        if not rs: continue
        both = [r for r in rs if r[2][0][0] > 0 and r[2][1][0] > 0 and not fhx.is_multi(r[1])]
        es = sum(r[2][1][0] - r[2][0][0] for r in both) / max(1, len(both))
        if g == "r": esr = es
        ls = [r[1] for r in rs if r[2][0][0] > 0 and r[2][1][0] == 0 and not fhx.is_multi(r[1])]
        lm = sum(1 for r in rs if r[2][0][0] > 0 and r[2][1][0] == 0 and fhx.is_multi(r[1]))
        w = sum(1 for r in rs if r[2][0][0] == 0 and r[2][1][0] > 0)
        ch = sum(1 for r in rs if r[2][0][:6] != r[2][1][:6])
        flag = "  <-- TEK TEPE KAYBI" if ls and g in ("r", "gerçek") else ""
        print(f"  {g:7s} n {len(rs):5d}  Es {es:+6.2f}  kayıp tek/çok {len(ls)}/{lm}  kurtarma {w}  değişen {ch}{flag} {ls[:4] if ls else ''}")
    if esr is not None:
        print(f"verim bileşeni tahmini (platform): {0.5*esr:+.1f}  (aralık {0.15*esr:+.1f} .. {0.95*esr:+.1f}); vaka çevirmeleri hariç")
