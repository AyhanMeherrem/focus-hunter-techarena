#!/usr/bin/env python3
"""Tip avı çözücüleri: platform skorlarından N, dilim sayıları, sıfırın dilimi, h', T* ve tip.

Yuvarlama türü bilinmiyor: skor x için gerçek ortalama [x - 0.05, x + 0.1) aralığında kabul edilir
(0.1'e yuvarlama da kesme de bunun içinde).

  python3 tip_coz.py faz1 D0 D1 D2 D3 D4 D5
  python3 tip_coz.py faz2 N C_agirlik t0 t1 t2 t3 t4 t5            [--v82 2400.5]
  python3 tip_coz.py faz3 N J t_J DA CA DB CB                        [--v82 2400.5]
  python3 tip_coz.py faz4 N J skor k T_izole
  python3 tip_coz.py faz5 N skor
  python3 tip_coz.py faz4k N CkonumA CkonumB S say                 [--v82 2400.5]
     (izole çakışması: S = izole kod toplamı, say = çakışan başarılı sayısı; sıfırın kodu ve T* aralığı)
"""
import sys

T_DILIM = [2197, 2021, 1854, 1687, 1520, 1373]
DILIM = [(0, 166), (167, 333), (334, 500), (501, 667), (668, 834), (835, 999)]
ALT, UST = -0.05, 0.1          # gerçek ortalama - platform skoru
SINIF = {0: "H1 erken duruş", 1: "H3 aşım", 2: "H2 bölgesi (refine/park)", 3: "çökme", 4: "H3 (sınırda)"}


def _uyar(x, gercek):
    return ALT - 1e-9 <= gercek - x < UST + 1e-9


def faz1(D, T=T_DILIM, Naralik=range(50, 101)):
    """Dönüş: [(N, t_list, kazanilabilir_mi)]; tek eleman beklenir."""
    sonuc = []
    for N in Naralik:
        t = [round(D[j] * N / T[j]) for j in range(6)]
        if all(_uyar(D[j], t[j] * T[j] / N) for j in range(6)) and sum(t) in (N, N - 1):
            sonuc.append((N, t, sum(t) == N))
    return sonuc


def faz2(N, C, t, v82=2400.5):
    """Σ j s_j ve sıfırın dilimi j*. Dönüş (jstar, sjs_float)."""
    x = N * (v82 - C) / 40.0
    sjs = round(x)
    jstar = sum(j * t[j] for j in range(6)) - sjs
    return jstar, x


def faz3(N, J, tJ, DA, CA, DB, CB, v82=2400.5):
    """Dönüş: (H', dA, dB, kontrol_tamam, ham)."""
    T = T_DILIM[J]
    ham = []
    d = []
    for Dx, Cx in ((DA, CA), (DB, CB)):
        hepsi = (tJ * T - N * Dx) / 40.0
        basari = N * (v82 - Cx) / 25.0
        ham.append((hepsi, basari))
        d.append(round(hepsi) - round(basari) - 1)
    ok = all(0 <= x <= 7 for x in d)
    return (8 * d[0] + d[1] if ok else None), d[0], d[1], ok, ham


def _pencere(N, skor):
    """Gerçek toplam puan aralığı (yuvarlama türü bilinmeden)."""
    return N * (skor + ALT) - 1e-6, N * (skor + UST) + 1e-6


def faz4(N, J, skor, k, T, g=32):
    """Dönüş: (t0, kod, durum). T* in [t0, t0 + k - 1]. durum: 'tek' | 'çarpışma' | 'yok'.
    T = izole sondasının T'si (16 mod 32). İki vaka toplamı 16 kayık düşer, pencereye (<= 13.8) giremez."""
    lo, hi = _pencere(N, skor)
    kodlar = [c for c in range((DILIM[J][1] - DILIM[J][0]) // k + 1) if lo <= T - g * c < hi]
    if len(kodlar) == 1:
        return DILIM[J][0] + k * kodlar[0], kodlar[0], "tek"
    return None, None, ("yok" if skor == 0 else "çarpışma")


def faz4k(N, CA, CB, S, say, v82=2400.5, k=6):
    """konumA/B ceza sondaları: başarılıların park kodları toplamı -> sıfırın kodu. Dönüş (c_z, t0, ham, tutarlı)."""
    a = N * (v82 - CA) / 25.0                  # Σ(c//7 + 1)
    b = N * (v82 - CB) / 25.0                  # Σ(c%7 + 1)
    A, B = round(a), round(b)
    cs = 7 * (A - say) + (B - say)
    cz = S - cs
    ok = say <= A <= 4 * say and say <= B <= 7 * say and 0 <= cz <= 27
    return cz, k * cz, (a, b), ok


def faz5(N, skor, C=60, g=16):
    lo, hi = _pencere(N, skor)
    F = [f for f in range(int(lo // g) * g, int(hi) + g, g) if lo <= f < hi and f > 0]
    if len(F) != 1:
        return {"tutarli": False, "F": F}
    y = F[0] // g
    kod = y % C
    return {"sinif": kod // 12, "sinif_adi": SINIF.get(kod // 12, "?"), "alt": kod % 12, "q": y // C,
            "tutarli": True}


if __name__ == "__main__":
    a = sys.argv[1:]
    v82 = 2400.5
    if "--v82" in a:
        i = a.index("--v82")
        v82 = float(a[i + 1])
        del a[i:i + 2]
    f = [float(x) for x in a[1:]]
    if a[0] == "faz1":
        for N, t, kaz in faz1(f):
            print(f"N = {N}  t = {t}  Σt = {sum(t)}  " + ("kazanılabilir" if kaz else "Σt = N-1: ETİKET ≠ ARGMAX, kazanılamaz"))
    elif a[0] == "faz2":
        print(faz2(int(f[0]), f[1], [int(x) for x in f[2:8]], v82))
    elif a[0] == "faz3":
        print(faz3(int(f[0]), int(f[1]), int(f[2]), *f[3:7], v82=v82))
    elif a[0] == "faz4":
        print(faz4(int(f[0]), int(f[1]), f[2], int(f[3]), int(f[4])))
    elif a[0] == "faz4k":
        cz, t0, ham, ok = faz4k(int(f[0]), f[1], f[2], int(f[3]), int(f[4]), v82)
        print(f"sıfırın kodu {cz}  T* in [{t0}, {t0 + 5}]  ham {ham}  " + ("tutarlı" if ok else "TUTARSIZ"))
    elif a[0] == "faz5":
        print(faz5(int(f[0]), f[1]))
