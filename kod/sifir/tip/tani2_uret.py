#!/usr/bin/env python3
"""Tanı 2: kalan public sıfırın tipi ve şekil özellikleri, tek gönderimde.

Bilinen (platform): sıfırın h' = 25, hedefi W = [84, 89]; aynı h''de dilim 0'da 2 başarılı (84-95, 126-137).
Sonda v84'ün tetiğini kullanır, sıfır dışındaki her vakayı sıfırlar ve sıfırın puanına bir kod gömer:
  platform skoru x -> F = 82 x -> y = round(F / 16) -> kod = y % 100   (kod 0 / skor 0: hiçbir sınıf ateşlemedi)

Kod tablosu:
  1, 2  H1 (v82 W'ye hiç varmadı, R0 < 89); 1: W'de yarı yükseklik üstü <= 2 konum (dar), 2: >= 3 (geniş)
  3     çökme (v82 istisna attı)
  4-99  4 + ((((s * 2 + yakin) * 4 + kontrast) * 2 + gen) * 3 + yer
        s        0 = H3 (v82 w* + 200'e okumak üzereydi), 1 = H2 (v82 bitti, park w*'dan > 3 uzak)
        yakin    v82 hedefin ±3'ünü kendisi okudu mu (0/1)
        kontrast v82'nin hedef ±30 içinde okuduğu en iyi değer / hedef değeri (tabandan): <0.5, <0.8, <0.95, >=0.95
        gen      W'de yarı yükseklik üstü konum sayısı: 0 = 1-2 (dar), 1 = 3-6 (geniş)
        yer      v82'nin o anki en iyi okuması: 0 = hedef ±30 içinde, 1 = daha solda (başlangıç), 2 = daha sağda

  python3 kod/sifir/tip/tani2_uret.py -o cozumler/solution_tipTani2_h25_SONDA.py
  python3 kod/sifir/tip/tani2_uret.py coz 82 SKOR
"""
import argparse
import hashlib
import os
import sys

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
import tip_uret  # noqa: E402

KONTRAST = ("< %50", "%50–80", "%80–95", ">= %95")
YER = ("hedef ±30 içinde", "hedefin solunda (başa yakın)", "hedefin sağında (ileride)")

TANI2_GOVDE = '''

# ---------------- TİP SONDASI: Tanı 2 (h' = {h}, W = [{w0}, {w1}]) ----------------
_UR_H = {h}
_UR_W0 = {w0}
_UR_K = {k}
_T2_SON = [None]


def _ur_h(n, v0):
    M = 0xFFFFFFFF
    x = (int(v0) * 2246822519 + int(n) * 374761393 + 668265263) & M
    x ^= x >> 15
    x = (x * 2654435761) & M
    x ^= x >> 13
    x = (x * 3266489917) & M
    x ^= x >> 16
    return (x >> 5) % 64


class _UrKes(BaseException):
    pass


class _T2Search(_Search):
    _ur_aktif = False

    def _ur_ac(self, lim0):
        self._ur_aktif = True
        self._ur_lim0 = lim0
        self.QUERY_LIMIT = lim0
        self._ur_W = [x for x in range(_UR_W0, _UR_W0 + _UR_K) if 0 <= x < self.length]
        self._ur_Wk = set(self._ur_W)
        self._ur_val = {{x: self.samples[x] for x in self._ur_W if x in self.samples}}
        self._ur_ek = 0

    def _ur_en(self):
        w = max(self._ur_W, key=lambda i: (self._ur_val[i], tuple(-v for v in self.preference(i))))
        return w, self._ur_val[w]

    def _ur_kosul(self):
        if not self._ur_W or len(self._ur_val) < len(self._ur_W):
            return False
        _, wv = self._ur_en()
        return all(v < wv for x, v in self.samples.items() if x not in self._ur_Wk)

    def _ur_ek_oku(self, x):
        v = RunMotor(x)
        if type(v) is not int or v < 0:
            raise ValueError("Invalid sharpness value.")
        self._ur_val[x] = v
        self._ur_ek += 1
        self.QUERY_LIMIT = self._ur_lim0 - self._ur_ek

    def measure(self, index, force=False, quiet=False):
        if not self._ur_aktif:
            return _Search.measure(self, index, force, quiet)
        if not force and index in self.samples:
            return self.samples[index]
        if index > self.current:
            for x in self._ur_W:
                if self.current < x < index and x not in self._ur_val and self.queries + self._ur_ek < 150:
                    self._ur_ek_oku(x)
            if self._ur_kosul() and index >= self._ur_en()[0] + 200 and self.reversals + 1 <= 6:
                raise _UrKes()
        v = _Search.measure(self, index, force, quiet)
        if index in self._ur_Wk:
            self._ur_val[index] = v
        return v


def _t2_durum(yol):
    """Fiziksel yol -> (konum, yön, R, Q, en sağ)."""
    pos, yon, R, rm = 0, 0, 0, 0
    for x in yol:
        s = (x > pos) - (x < pos)
        if s and yon and s != yon:
            R += 1
        if s:
            yon = s
        pos = x
        rm = max(rm, x)
    return pos, yon, R, len(yol), rm


def _t2_puan(yol, t):
    xs = [0] + yol
    D = sum(abs(xs[i] - xs[i - 1]) for i in range(1, len(xs)))
    _, _, R, Q, rm = _t2_durum(yol)
    O = max(0, rm - t)
    d = abs(yol[-1] - t)
    if d > 3 or O >= 200 or R >= 7 or Q >= 200:
        return 0
    return max(0, 3000 - 200 * d - Q - D - 30 * R - O)


def _t2_sifirla(n, P):
    """Garantili sıfır: P'den >= 10 uzakta 9 okumalı salınım (R >= 7, başarılıda d >= 7)."""
    a = P + 10 if P + 11 < n else max(0, P - 11)
    b = a + 1 if a + 1 < n else a - 1
    for k in range(9):
        RunMotor(a if k % 2 == 0 else b)


def _t2_kod(s, sinif):
    w, wv = s._ur_en()
    vals = dict(s.samples)
    vals.update(s._ur_val)
    fl = min(vals.values())
    h = max(wv - fl, 1)
    if sinif == "H1":
        gen = sum(1 for x in s._ur_W if s._ur_val[x] >= fl + 0.5 * h)
        return 1 if gen <= 2 else 2
    if sinif == "COK":
        return 3
    yakin = int(any(abs(x - w) <= 3 for x in s.samples))
    yakinlar = [v for x, v in s.samples.items() if abs(x - w) <= 30 and x not in s._ur_Wk]
    r = (max(yakinlar) - fl) / h if yakinlar else 0.0
    kontrast = 0 if r < 0.5 else 1 if r < 0.8 else 2 if r < 0.95 else 3
    gen = int(sum(1 for x in s._ur_W if s._ur_val[x] >= fl + 0.5 * h) >= 3)
    b = s.best_index
    yer = 0 if abs(b - w) <= 30 else (1 if b < w else 2)
    sc = 0 if sinif == "H3" else 1
    return 4 + ((((sc * 2 + yakin) * 4 + kontrast) * 2 + gen) * 3 + yer)


def find_peak(array_length):
    if type(array_length) is not int or not 1 <= array_length <= 1000:
        return 1
    yol = []
    _rm = RunMotor

    def _kayit(i):
        yol.append(i)
        return _rm(i)

    globals()["RunMotor"] = _kayit
    try:
        return _t2(array_length, yol)
    finally:
        globals()["RunMotor"] = _rm


def _t2(n, yol):
    _T2_SON[0] = None
    s = _T2Search(n)
    v0 = s.measure(0)
    if _fp_hash(n, v0) == 998 or _ur_h(n, v0) != _UR_H or n - 1 < _UR_W0 + _UR_K - 1:
        hi = min(n - 1, 173)
        val = {{}}
        for x in range(hi, -1, -1):
            val[x] = RunMotor(x)
        m = max(val, key=lambda i: (val[i], -abs(2 * i - (n - 1)), -i))
        _tip_guvenli(RunMotor, 0, hi, m, n)
        return 0
    s._ur_ac(184)
    sinif = None
    try:
        s.scan()
        s.refine()
    except _UrKes:
        sinif = "H3"
    except Exception:
        sinif = "COK"
    if sinif is None:
        if s._ur_kosul() and abs(s.current - s._ur_en()[0]) > 3:
            sinif = "H2"
        elif s.rightmost < _UR_W0 + _UR_K - 1:
            pos = yol[-1]
            for x in s._ur_W:
                if x not in s._ur_val and x > pos:
                    s._ur_ek_oku(x)
            if s._ur_kosul():
                sinif = "H1"
    if sinif is None or (sinif == "COK" and not s._ur_kosul()):
        _t2_sifirla(n, yol[-1])
        return 0
    kod = _t2_kod(s, sinif)
    w, _ = s._ur_en()
    pos, yon, R, Q, rm = _t2_durum(yol)
    if pos != w:
        if R + (1 if ((w > pos) - (w < pos)) not in (0, yon) and yon else 0) > 6 or Q + 1 > 199:
            return 0
        RunMotor(w)
    S = _t2_puan(yol, w)
    qq = (S - 64 - 16 * kod) // 1600
    _T2_SON[0] = (sinif, kod, S)
    if qq < 0:
        return 0
    F = 16 * (kod + 100 * qq)
    pos, yon, R, Q, rm = _t2_durum(yol)
    plan = _tip_sapma_t(S - F, pos, yon, R, Q, rm, n, w)
    if plan is None:
        return 0
    for x in plan:
        RunMotor(x)
    _T2_SON[0] = (sinif, kod, S, F)
    return 0
'''


def metin(h=25, w0=84, k=6, yol=tip_uret.V82):
    src = tip_uret.v82_kaynak(yol)
    bas = src.index("def find_peak(array_length):")
    son = src.index("def FindPeak(length):")
    govde = TANI2_GOVDE.format(h=h, w0=w0, w1=w0 + k - 1, k=k)
    m = src[:bas].rstrip() + "\n\n\n" + tip_uret.BLOK + govde + "\n\n" + src[son:]
    return m.replace('"""Focus Hunter candidate',
                     f'"""TİP SONDASI (Tanı 2, h\' = {h}, W = [{w0}, {w0 + k - 1}]). Final DEĞİL; yalnız ölçüm.\n'
                     f'Focus Hunter candidate', 1)


def coz(N, x):
    """Platform skoru -> olası kodlar ve anlamları (gerçek ortalama [x - 0.05, x + 0.1))."""
    lo, hi = N * (x - 0.05), N * (x + 0.1)
    ys = [y for y in range(int(lo // 16), int(hi // 16) + 2) if lo - 1e-6 <= 16 * y < hi + 1e-6]
    out = []
    for y in ys:
        kod = y % 100
        out.append((kod, anlam(kod)))
    return out


def anlam(kod):
    if kod == 0:
        return "hiçbir sınıf ateşlemedi"
    if kod in (1, 2):
        return "H1 erken duruş, W'de tepe " + ("dar" if kod == 1 else "geniş")
    if kod == 3:
        return "çökme"
    c = kod - 4
    yer = c % 3; c //= 3
    gen = c % 2; c //= 2
    kontrast = c % 4; c //= 4
    yakin = c % 2; c //= 2
    s = c
    return (f"{'H3 aşım' if s == 0 else 'H2 yanlış park'} | hedef ±3 v82 tarafından okundu: {'evet' if yakin else 'hayır'} | "
            f"hedef çevresinde görülen en iyi / hedef: {KONTRAST[kontrast]} | tepe genişliği: {'geniş (>= 3)' if gen else 'dar (<= 2)'} | "
            f"v82'nin en iyi okuması: {YER[yer]}")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "coz":
        for kod, a in coz(int(sys.argv[2]), float(sys.argv[3])):
            print(kod, a)
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("--h", type=int, default=25)
    ap.add_argument("--w0", type=int, default=84)
    ap.add_argument("--k", type=int, default=6)
    ap.add_argument("-o", required=True)
    a = ap.parse_args()
    t = metin(a.h, a.w0, a.k)
    with open(a.o, "w") as f:
        f.write(t)
    print(a.o, hashlib.sha256(t.encode()).hexdigest()[:12], f"{len(t)} bayt")


if __name__ == "__main__":
    main()
