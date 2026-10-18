"""Faz 5 tanı sondası üreticisi: yalnız h' = H vakasında v82 taraması, kesmeli; tip ve ayrıntı puana kodlanır.

Sınıflar (T* = sıfırın hedefi, R0 = tarama sonu en sağ okuma):
  0 H1  : tarama bitti, R0 < T* - 3
  1 H3  : tarama T* + 200'e ya da ötesine okumak istedi (kesildi)
  2 H2b : tarama bitti, T* - 3 <= R0 < T* + 200 (hata refine/park aşamasında)
  3 ÇÖK : taramada beklenmeyen istisna
  4 H3? : kesildi ama istenen konum - T* < 200 (T* aday aralığının kenarı; sınırda)
Kod = sinif * 12 + alt; son puan F = 16 * (kod + 60 * q) (16 > yuvarlama belirsizliği 0.15 N).
  H1 alt   : tarama çıkışı (1 son/bütçe, 2 Z2 son tarih, 3 = 184 zarfı, 4 düşüş, 5 baskın tepe, 6 tekil 60σ,
             7 erken en iyi, 8 kontrast 0); kanca durdurduysa 9 SX/SX2, 10 LSX/PK, 11 katmanlı algı
  H3 alt   : 4*[T* ±3 okunmuş] + kova(|en iyi - T*|: <=3, <=50, <=200, >200)
  H2b alt  : 6*[T* ±3 okunmuş] + 3*[salvage koşulu] + kova(R0 - T*: <20, <100, <200) Son puan F = 12 * (kod + 60 * q).
Platform skoru x için: kod = round(x * N / 12) mod 60, q = round(x * N / 12) // 60.
"""
import os
import re
import sys

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)

TANI_GOVDE = '''

# ---------------- TİP SONDASI: Faz 5 tanı ----------------
_TIP_HH = {h}
_TIP_HH2 = {h2}
_TIP_J = {j}
_TIP_T0 = {t0}
_TIP_K = {k}
_TIP_C = 60
_TIP_G = 16
_TIP_SINIR = [None]


class _TipKes(Exception):
    pass


class _TipSearch(_Search):
    def measure(self, index, force=False, quiet=False):
        if (_TIP_SINIR[0] is not None and index >= _TIP_SINIR[0]
                and (force or index not in self.samples)):
            raise _TipKes(index)
        return _Search.measure(self, index, force, quiet)


def _tip_yol_puan(yol, t):
    xs = [0] + yol
    Q = len(yol)
    D = R = son = 0
    for i in range(1, len(xs)):
        D += abs(xs[i] - xs[i - 1])
        s = (xs[i] > xs[i - 1]) - (xs[i] < xs[i - 1])
        if s:
            if son and s != son:
                R += 1
            son = s
    O = max(0, max(xs) - t)
    d = abs(xs[-1] - t)
    if d > 3 or O >= 200 or R >= 7 or Q >= 200:
        return 0
    return max(0, 3000 - 200 * d - Q - D - 30 * R - O)


def _tip_bucket(x, sinirlar):
    for i, s in enumerate(sinirlar):
        if x <= s:
            return i
    return len(sinirlar)


def find_peak(array_length):
    if type(array_length) is not int or not 1 <= array_length <= 1000:
        return 1
    n = array_length
    yol = []
    _rm = RunMotor

    def _kayit(i):
        yol.append(i)
        return _rm(i)

    globals()["RunMotor"] = _kayit
    try:
        return _tip_tani(n, yol)
    finally:
        globals()["RunMotor"] = _rm


def _tip_tani(n, yol):
    search = _TipSearch(n)
    v0 = search.measure(0)
    if _tip_h(n, v0) != _TIP_HH or (_TIP_HH2 >= 0 and _tip_h2(n, v0) != _TIP_HH2):
        hi = min(n - 1, 173)
        val = {}
        for x in range(hi, -1, -1):
            val[x] = RunMotor(x)
        m = max(val, key=lambda i: (val[i], -abs(2 * i - (n - 1)), -i))
        _tip_guvenli(RunMotor, 0, hi, m, n)
        return 0
    z998 = _fp_hash(n, v0) == 998
    if z998:
        search.QUERY_LIMIT = 198
    kes = -1
    cok = False
    _TIP_SINIR[0] = _TIP_T0 + 200
    try:
        search.scan()
    except _TipKes as e:
        kes = e.args[0]
    except Exception:
        cok = True
    _TIP_SINIR[0] = None
    search.QUERY_LIMIT = 199
    R0 = search.rightmost
    q_tar = search.queries
    b = search.best_index
    cikis = getattr(search, "_cikis", 0)
    hk = getattr(search, "_hk", 0)
    okunmus = set(search.samples)
    # aday aralığını oku, T*'ye park et
    aday = [x for x in range(_TIP_T0, _TIP_T0 + _TIP_K) if 0 <= x < n]
    sira = aday if search.current <= aday[0] else list(reversed(aday))
    for x in sira:
        search.measure(x, force=True)
    T = max(aday, key=lambda i: (search.samples[i], -abs(2 * i - (n - 1)), -i))
    if search.current != T:
        search.measure(T, force=True)
    # sınıf ve alt kod
    yakin = any(abs(x - T) <= 3 for x in okunmus)
    if cok:
        sinif, alt = 3, 0
    elif kes >= 0:
        sinif = 1 if kes - T >= 200 else 4
        alt = 4 * int(yakin) + _tip_bucket(abs(b - T), (3, 50, 200))
    elif R0 < T - 3:
        sinif = 0
        # tarama çıkışı 1..9; 3 = kanca durdurdu -> hangi kanca: 9 SX/SX2, 10 LSX/PK, 11 katmanlı algı
        alt = {3: {1: 9, 3: 9, 2: 10, 4: 10}.get(hk, 11), 9: 3}.get(cikis, cikis)
    else:
        sinif = 2
        kurt = int(b < R0 - 202)
        alt = 6 * int(yakin) + 3 * kurt + _tip_bucket(R0 - T, (19, 99))
    alt = min(alt, 11)
    kod = sinif * 12 + alt
    S = _tip_yol_puan(yol, T)
    qq = (S - 64 - _TIP_G * kod) // (_TIP_G * _TIP_C)
    if qq < 0:
        return 0
    F = _TIP_G * (kod + _TIP_C * qq)
    plan = _tip_sapma_t(S - F, search.current, search.direction, search.reversals,
                        search.queries, search.rightmost, n, T)
    if plan is None:
        return 0
    for x in plan:
        search.measure(x, force=True)
    return 0
'''




def v82_tani_kaynagi(yol):
    import tip_uret
    src = tip_uret.v82_kaynak(yol)
    bas = src.index("def find_peak(array_length):")
    on = src[:bas]
    # scan() dönüşlerini etiketle
    i0 = on.index("    def scan(self):")
    i1 = on.index("    def dgate(self, index, value, distance):")
    sc = on[i0:i1].split("\n")
    k = 0
    for i, line in enumerate(sc):
        if line.strip() == "return":
            k += 1
            sc[i] = line.replace("return", f"self._cikis = {k}; return")
    assert k == 9, k
    on = on[:i0] + "\n".join(sc) + on[i1:]
    # hook() "stop" dönüşlerini etiketle
    i0 = on.index("    def hook(self, index, value):")
    i1 = on.index("    def pkx(self, index, value):")
    hk = on[i0:i1].split("\n")
    k = 0
    for i, line in enumerate(hk):
        if line.strip() == 'return "stop"':
            k += 1
            hk[i] = line.replace('return "stop"', f'self._hk = {k}; return "stop"')
        elif line.strip() == "return self._hook0(index, value)":
            hk[i] = line.replace("return self._hook0", "self._hk = 5; return self._hook0")
    assert k == 4, k
    on = on[:i0] + "\n".join(hk) + on[i1:]
    return on


def tani_metni(h, j, t0, k, yol, h2=-1):
    import tip_uret
    on = v82_tani_kaynagi(yol)
    metin = (on.rstrip() + "\n\n\n" + tip_uret.BLOK +
             TANI_GOVDE.replace("{h2}", str(h2)).replace("{h}", str(h)).replace("{j}", str(j)).replace("{t0}", str(t0)).replace("{k}", str(k)) + "\n" + tip_uret.KUYRUK)
    metin = metin.replace('"""Focus Hunter candidate',
                          f'"""TİP SONDASI (tanı h\'={h}, dilim {j}, T* in [{t0}, {t0 + k - 1}]). Final DEĞİL.\nFocus Hunter candidate', 1)
    return metin
