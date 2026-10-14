"""Puan kırılımı: bir çözümün nerede puan kaybettiği (önbellekten).
python kirilim.py SEEDS CNT sol1.py [sol2.py ...]
Her kütüphane için: ortalama puan, sıfır oranı (neden: d>3 / O>=200 / Q,R), başarılı vakada
Q, fazla yol (D - t), O, R ve 'ideal' (3000 - t) ile fark.
"""
import sys, os, numpy as np
import ev

if __name__ == "__main__":
    seeds = ev.parse_seeds(sys.argv[1]); cnt = int(sys.argv[2]); ps = sys.argv[3:]
    libs = os.environ.get("LIBS", "orxtpsgh")
    ev.ensure(ps, libs, seeds, cnt, int(os.environ.get("JOBS", "14")))
    for p in ps:
        F, V = ev.table(p, libs, seeds, cnt)
        lib = np.array([k[0] for k in F])
        print("==", os.path.basename(p))
        print("  lib     n   puan  ideal  kayıp | sıfır%  (d>3  O200  QR) | ok: Q    yolfazla  O     R    d   kayıp/ok")
        for L in list(libs) + ["real"]:
            m = np.isin(lib, list("tpsgh")) if L == "real" else lib == L
            sc, Q, D, R, O, d, n, t = (V[m, i] for i in range(8))
            ok = sc > 0
            ideal = 3000 - t
            z = ~ok
            zd = z & (d > 3); zo = z & (O >= 200) & ~(d > 3); zq = z & ~(d > 3) & ~(O >= 200)
            extra = D - t
            print(f"  {L:4s} {m.sum():5d} {sc.mean():6.1f} {ideal.mean():6.1f} {ideal.mean() - sc.mean():6.1f} | {100 * z.mean():5.1f}  ({100 * zd.mean():4.1f} {100 * zo.mean():4.1f} {100 * zq.mean():4.1f})"
                  f" | {Q[ok].mean():5.1f} {extra[ok].mean():7.1f} {O[ok].mean():5.1f} {R[ok].mean():4.2f} {d[ok].mean():4.2f} {(ideal - sc)[ok].mean():6.1f}"
                  f"  sıfır kaybı/vaka {(ideal * z).mean():6.1f}")
