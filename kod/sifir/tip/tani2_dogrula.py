#!/usr/bin/env python3
"""Tanı 2 yerel doğrulaması.
  A  dal dışı vakalar: skor 0 (R kuralı olmasa da 0)
  B  h' = H'ye zorlanmış v82 başarılıları (W sabit [84, 89]): skor 0 (sızıntı yok)
  C  h' = H'ye zorlanmış v82 sıfırları, W hedefi içerecek şekilde: skor = F, çözülen kod = gömülen kod, sınıf = gerçek tip
  python3 kod/sifir/tip/tani2_dogrula.py cozumler/solution_tipTani2_h25_SONDA.py
"""
import collections as C
import os
import random
import sys
from multiprocessing import Pool

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
sys.path.insert(0, os.path.join(BURA, "..", ".."))
import tip_dogrula as td  # noqa: E402
import ur_dogrula as ud  # noqa: E402
import tani2_uret  # noqa: E402

fhx = td.fhx


def _is(args):
    sonda, lb, seed = args
    mv, mp = td._yukle(ud.V82), td._yukle(sonda)
    W0 = mp._UR_W0
    rng = random.Random(seed * 13 + ord(lb))
    A = B = 0
    hataA, hataB, Cs = [], [], []
    for fam, i, arr in fhx.cases(lb, seed, 20):
        n, t = len(arr), fhx.target_of(arr)
        mp._UR_W0 = W0
        s1, p1 = td.calistir(mp, arr)
        if mp._ur_h(n, arr[0]) != mp._UR_H:
            A += 1
            if s1 != 0 or td.rsiz(p1, arr):
                hataA.append((fam, n, t, s1))
        b = ud._zorla(arr, n, t, mp._UR_H, mp._ur_h)
        if b is None:
            continue
        s0, p0 = td.calistir(mv, b)
        if s0 > 0:
            B += 1
            mp._UR_W0 = W0 if rng.random() < 0.7 else rng.randrange(0, n - 5)
            if mp._UR_W0 <= t < mp._UR_W0 + 6:
                mp._UR_W0 = W0 if not W0 <= t < W0 + 6 else W0 + 40
            s2, p2 = td.calistir(mp, b)
            if s2 != 0 or td.rsiz(p2, b):
                hataB.append((fam, n, t, s0, s2, mp._UR_W0))
        elif 6 <= t <= n - 6:
            mp._UR_W0 = t - rng.randrange(6)
            mp._T2_SON[0] = None
            s2, p2 = td.calistir(mp, b)
            O = max(p0) - t
            tip = "H3" if O >= 200 else ("H1" if max(p0) < t - 3 else "H2")
            Cs.append((fam, n, t, tip, s2, mp._T2_SON[0]))
    return A, B, hataA, hataB, Cs


def main():
    sonda = os.path.abspath(sys.argv[1])
    with Pool(4) as p:
        out = p.map(_is, [(sonda,) + j for j in ud.JOBS])
    A = sum(o[0] for o in out); B = sum(o[1] for o in out)
    hA = sum((o[2] for o in out), []); hB = sum((o[3] for o in out), []); Cs = sum((o[4] for o in out), [])
    print(f"A  dal dışı {A} vaka: sıfır olmayan {len(hA)}", hA[:3])
    print(f"B  zorlanmış h' başarılı {B} vaka: sızıntı {len(hB)}", hB[:5])
    say = C.Counter(); dogru = C.Counter()
    for fam, n, t, tip, s2, son in Cs:
        say[tip] += 1
        if son is None:
            say[tip + (" ateşlemedi" if s2 == 0 else " ATEŞLEMEDİ, SIZINTI")] += 1
            continue
        sinif, kod, S = son[0], son[1], son[2]
        if len(son) < 4:
            say[tip + (" kod sığmadı (sıfırlandı)" if s2 == 0 else " KOD SIĞMADI, SIZINTI")] += 1
            continue
        if s2 != son[3]:
            say[tip + " SKOR != F"] += 1
            continue
        coz = [k for k, _ in tani2_uret.coz(82, round(s2 / 82, 1))]
        if kod in coz and len(coz) == 1:
            dogru[tip] += 1
        else:
            say[tip + " çözüm hatası"] += 1
        say[f"{tip} -> sınıf {sinif}"] += 1
    for k in sorted(say):
        print(f"C  {k}: {say[k]}")
    print("C  kod doğru çözüldü:", dict(dogru))


if __name__ == "__main__":
    main()
