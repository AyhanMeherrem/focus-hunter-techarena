#!/usr/bin/env python3
"""v84 üretim doğrulaması (yerel).

  A  h' != H ya da Z (fp 998): v82 ile yol birebir.
  B  h' = H'ye zorlanmış vakalar, W sabit [W0, W0+K-1]: v82 başarılılarında kayıp / puan farkı;
     özellikle hedefi [84, 95] ve [126, 137] olanlar (public'teki 2 başarılıya benzeyenler).
  C  kurtarma gücü: her v82 sıfırında W hedefi içerecek şekilde kurulur (W0 = t - r);
     ayrıca rastgele W ile v82 başarılılarında yanlış ateşleme (private riski).
  python3 kod/sifir/tip/ur_dogrula.py cozumler/solution_v84_h25pencere.py
"""
import os
import random
import statistics as st
import sys
from multiprocessing import Pool

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
sys.path.insert(0, os.path.join(BURA, "..", ".."))
import tip_dogrula as td  # noqa: E402

fhx = td.fhx
V82 = os.path.join(BURA, "..", "..", "..", "cozumler", "solution_v82_parmakizi.py")
JOBS = [(L, s) for L in "rtpshg" for s in (9501, 9502, 9601, 9602, 9603, 9604)]


def _zorla(arr, n, t, H, hfn):
    """arr[0]'ı h' = H olacak en yakın değere çek (hedef değişmesin). Olmazsa None."""
    mx = arr[t]
    c = sorted((v for v in range(max(0, arr[0] - 600), arr[0] + 600) if hfn(n, v) == H and (v < mx or t == 0)),
               key=lambda v: abs(v - arr[0]))
    for v in c[:3]:
        b = list(arr)
        b[0] = v
        if fhx.target_of(b) == t:
            return b
    return None


def _is(args):
    sonda, lb, seed = args
    mv, mp = td._yukle(V82), td._yukle(sonda)
    H, W0, K = mp._UR_H, mp._UR_W0, mp._UR_K
    hfn = mp._ur_h
    rng = random.Random(seed * 7 + ord(lb))
    A, B, C = [], [], []
    for fam, i, arr in fhx.cases(lb, seed, 20):
        n, t = len(arr), fhx.target_of(arr)
        s0, p0 = td.calistir(mv, arr)
        mp._UR_W0 = W0
        s1, p1 = td.calistir(mp, arr)
        dal = hfn(n, arr[0]) == H and mp._fp_hash(n, arr[0]) != 998
        A.append((dal, p0 == p1, s0, s1))
        b = _zorla(arr, n, t, H, hfn)
        if b is None:
            continue
        s0b, p0b = td.calistir(mv, b)
        mp._UR_W0 = W0
        s1b, _ = td.calistir(mp, b)
        B.append((fam, t, s0b, s1b, max(p0b) - t >= 200))
        # C: kurtarma (W hedefi içerir) ve rastgele W'de yanlış ateşleme
        if s0b == 0 and K <= t <= n - K:
            mp._UR_W0 = t - rng.randrange(K)
            s2, _ = td.calistir(mp, b)
            O = max(p0b) - t
            tip = "H3" if O >= 200 else ("H1" if max(p0b) < t - 3 else "H2")
            C.append(("kurt", fam, t, tip, s2))
        elif s0b > 0:
            w0 = rng.randrange(0, n - K + 1)
            if not w0 <= t < w0 + K:
                mp._UR_W0 = w0
                s2, _ = td.calistir(mp, b)
                C.append(("yanlis", fam, t, s0b, s2))
    mp._UR_W0 = W0
    return A, B, C


def main():
    sonda = os.path.abspath(sys.argv[1])
    with Pool(4) as p:
        out = p.map(_is, [(sonda,) + j for j in JOBS])
    A = sum((o[0] for o in out), [])
    B = sum((o[1] for o in out), [])
    C = sum((o[2] for o in out), [])
    disi = [a for a in A if not a[0]]
    print(f"A  dal dışı {len(disi)} vaka: yol farkı {sum(not a[1] for a in disi)}  |  doğal h'=H {len(A) - len(disi)} vaka: "
          f"skor farkı toplamı {sum(a[3] - a[2] for a in A if a[0])}, kayıp {sum(a[2] > 0 and a[3] == 0 for a in A if a[0])}")
    bas = [b for b in B if b[2] > 0]
    kay = [b for b in bas if b[3] == 0]
    d = [b[3] - b[2] for b in bas]
    print(f"B  zorlanmış h'=H, W sabit: v82 başarılı {len(bas)}  kayıp {len(kay)}  ortalama fark {st.mean(d):+.2f}  "
          f"en kötü {min(d)}  artı {sum(x > 0 for x in d)}  eksi {sum(x < 0 for x in d)}")
    for ad, lo, hi in (("hedef 84-89", 84, 89), ("hedef 90-95", 90, 95), ("hedef 126-137", 126, 137), ("hedef 0-166", 0, 166)):
        g = [b for b in bas if lo <= b[1] <= hi]
        if g:
            dd = [b[3] - b[2] for b in g]
            print(f"     {ad:14s}: {len(g):4d} başarılı, kayıp {sum(b[3] == 0 for b in g)}, ortalama fark {st.mean(dd):+.1f}, en kötü {min(dd)}")
    for b in kay[:8]:
        print("     KAYIP", b)
    sif = [b for b in B if b[2] == 0 and 84 <= b[1] <= 89]
    print(f"   W içinde hedefli v82 sıfırı {len(sif)}: kurtarılan {sum(b[3] > 0 for b in sif)}" +
          (f", ortalama {st.mean(b[3] for b in sif if b[3] > 0):.0f}" if any(b[3] > 0 for b in sif) else ""))
    kur = [c for c in C if c[0] == "kurt"]
    for tip in ("H1", "H2", "H3"):
        g = [c for c in kur if c[3] == tip]
        if g:
            ok = [c[4] for c in g if c[4] > 0]
            print(f"C  kurtarma {tip}: {len(g)} sıfır, kurtarılan {len(ok)}" + (f", ortalama puan {st.mean(ok):.0f}" if ok else ""))
    g = [c for c in kur if c[2] <= 166 and c[3] == "H3"]
    if g:
        print(f"   hedef<=166 H3: {len(g)}, kurtarılan {sum(c[4] > 0 for c in g)}")
    yan = [c for c in C if c[0] == "yanlis"]
    print(f"C  rastgele W, v82 başarılı {len(yan)}: kayıp {sum(c[4] == 0 for c in yan)}, "
          f"ortalama fark {st.mean(c[4] - c[3] for c in yan):+.2f}")


if __name__ == "__main__":
    main()
