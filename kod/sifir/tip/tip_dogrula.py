#!/usr/bin/env python3
"""Tip sondalarının yerel doğrulaması.

  python3 tip_dogrula.py dilim  SONDA.py J T            # eksiksiz (n, m) + yerel vakalar
  python3 tip_dogrula.py ceza   SONDA.py MOD J          # v82 ile yol birebir + ceza kesinliği (yerel vakalar)
Ortam: FH_CASE15 (lib3 için case15.txt yolu).
"""
import os
import random
import sys

BURA = os.path.dirname(os.path.abspath(__file__))
KOD = os.path.abspath(os.path.join(BURA, "..", ".."))
sys.path.insert(0, KOD)
sys.path.insert(0, BURA)
os.environ.setdefault("FH_CASE15", os.path.join(KOD, "..", "datasets", "starter_kit_data", "usecase", "case15.txt"))
import fhx  # noqa: E402

DILIM = [(0, 166), (167, 333), (334, 500), (501, 667), (668, 834), (835, 999)]
YEREL = [("rtpshg", s) for s in (9501, 9502, 9601, 9602, 9603, 9604)]


def calistir(m, arr):
    (sc, Q, D, R, O, d), path = fhx.run(m, arr)
    return sc, path


def rsiz(path, arr):
    """R >= 7 kuralı hiç uygulanmasaydı skor (sabotajın ikinci güvencesi: d > 3)."""
    t = fhx.target_of(arr)
    xs = [0] + list(path)
    D = sum(abs(xs[k] - xs[k - 1]) for k in range(1, len(xs)))
    O = max(xs) - t
    d = abs(xs[-1] - t)
    if O >= 200 or d > 3 or len(path) >= 200:
        return 0
    return 1


def dilim_eksiksiz(m, j, T, beklenen=None):
    """Her etkin n ve her hedef konumu (çekirdek, kenar şeridi, dışarısı) için skor."""
    a, b = DILIM[j]
    rng = random.Random(7 + j)
    hata = 0
    say = 0
    nler = sorted(set(list(range(max(400, a + 1), min(1000, b + 8) + 1)) + [400, 450, 500, 700, 1000]))
    for n in nler:
        if n - 1 < a:                       # dilim dizide yok: her hedef için 0 ve R'siz de 0
            for t in list(range(0, n, 7)) + [n - 1]:
                arr = [100] * n
                arr[t] = 900
                sc, path = calistir(m, arr)
                say += 1
                if sc != 0 or rsiz(path, arr):
                    hata += 1
                    if hata <= 5:
                        print("  HATA yok-dilim", n, t, sc)
            continue
        hedefler = list(range(a, min(b, n - 1) + 1))
        dis = [x for x in range(max(0, a - 3), min(n - 1, b + 3) + 1) if not a <= x <= b]
        dis += [x for x in (0, a - 50, b + 60, n - 1) if 0 <= x < n and not a - 3 <= x <= b + 3]
        for t in hedefler + dis:
            c = rng.randint(0, 50000)
            arr = [c] * n
            arr[t] = c + rng.randint(1, 9000)
            sc, path = calistir(m, arr)
            ok = sc == ((T if beklenen is None else beklenen(n, arr)) if a <= t <= b else 0)
            if not a <= t <= b and rsiz(path, arr):
                ok = False
            say += 1
            if not ok:
                hata += 1
                if hata <= 5:
                    print("  HATA", n, t, sc, len(path))
    return say, hata


def yerel_vakalar(libs=YEREL, cnt=20):
    for lb, seed in libs:
        for fam, i, arr in fhx.cases(lb, seed, cnt):
            yield fam, arr


def dilim_yerel(m, j, T, beklenen=None):
    a, b = DILIM[j]
    say = hata = icte = 0
    for fam, arr in yerel_vakalar():
        t = fhx.target_of(arr)
        sc, path = calistir(m, arr)
        bek = (T if beklenen is None else beklenen(len(arr), arr)) if a <= t <= b else 0
        icte += a <= t <= b
        say += 1
        if sc != bek or (bek == 0 and rsiz(path, arr)):
            hata += 1
            if hata <= 5:
                print("  HATA", fam, len(arr), t, sc, bek)
    return say, hata, icte


if __name__ == "__main__":
    tur = sys.argv[1]
    m = fhx.load(sys.argv[2])
    if tur == "dilim":
        j, T = int(sys.argv[3]), int(sys.argv[4])
        print("eksiksiz", dilim_eksiksiz(m, j, T))
        print("yerel   ", dilim_yerel(m, j, T))


# ---------------------------------------------------------------- v82 tabanlı ceza sondaları
_V = {}


def _yukle(yol):
    if yol not in _V:
        _V[yol] = fhx.load(yol)
    return _V[yol]


def _ceza_is(args):
    v82, sonda, mod, j, lb, seed, cnt = args[:7]
    H = args[7] if len(args) > 7 else -1
    mv, ms = _yukle(v82), _yukle(sonda)
    bl = {}
    exec(open(os.path.join(BURA, "tip_blok.py")).read(), bl)
    out = []
    for fam, i, arr in fhx.cases(lb, seed, cnt):
        s0, p0 = calistir(mv, arr)
        s1, p1 = calistir(ms, arr)
        n = len(arr)
        P = p0[-1]
        jp = bl["_tip_dilim_no"](P)
        h = bl["_tip_h"](n, arr[0]) if mod in ("basamakA", "basamakB") else bl["_tip_h2"](n, arr[0])
        if mod == "agirlik":
            c = 40 * jp
        elif mod.startswith("konum"):
            k = min(P, 166) // 6
            c = 0 if (bl["_tip_h"](n, arr[0]) != H or P > 169) else 25 * ((k // 7 if mod == "konumA" else k % 7) + 1)
        elif jp != j:
            c = 0
        elif mod in ("basamakA", "basamakC"):
            c = 25 * (h // 8 + 1)
        elif mod in ("basamakB", "basamakD"):
            c = 25 * (h % 8 + 1)
        else:
            c = 40
        yol_ok = p1[:len(p0)] == p0
        bek = s0 - c if s0 > 0 else 0
        out.append((fam, n, s0, s1, bek, yol_ok, c, len(p0)))
    return out


def ceza_dogrula(sonda, mod, j, v82=None, isci=2, libs=None, cnt=20, h=-1):
    from multiprocessing import Pool
    v82 = v82 or os.path.join(KOD, "..", "cozumler", "solution_v82_parmakizi.py")
    libs = libs or [(L, s) for L in "rtpshg" for s in (9501, 9502, 9601, 9602, 9603, 9604)]
    with Pool(isci) as p:
        res = sum(p.map(_ceza_is, [(v82, sonda, mod, j, L, s, cnt, h) for L, s in libs]), [])
    yol_bozuk = [r for r in res if not r[5]]
    yanlis = [r for r in res if r[3] != r[4]]
    basarili = sum(r[2] > 0 for r in res)
    print(f"vaka {len(res)}  basarili {basarili}  cezali {sum(r[6] > 0 and r[2] > 0 for r in res)}  yol farki {len(yol_bozuk)}  skor != beklenen {len(yanlis)}")
    for r in yanlis[:8]:
        print("   ", r)
    return res


if __name__ == "__main__" and sys.argv[1] == "ceza":
    ceza_dogrula(sys.argv[2], sys.argv[3], int(sys.argv[4]), h=int(sys.argv[5]) if len(sys.argv) > 5 else -1)
