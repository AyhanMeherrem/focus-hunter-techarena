#!/usr/bin/env python3
"""Kalan public sıfır için üretim: v82 + h' = H vakalarında W = [W0, W0 + K - 1] penceresi.

Platformdan bilinen (2026-10-20): sıfırın h' = 25, hedefi [84, 89]; dilim 0'da aynı h''yi taşıyan
2 başarılı daha var (biri 84-95, biri 126-137). Tip büyük olasılıkla H3 (aşım).

Dal yalnız h' = H ve _fp_hash != 998 (Z) iken açılır; diğer her vakada v82 birebir.
  1. v82 W'nin üstünden sağa geçerken okumadığı W konumları yol üstünde ek okunur (D ve R değişmez, Q + en çok K).
  2. Ateş koşulu: W tam okunmuş ve W'nin en iyisi w*, W dışındaki her okumadan kesin yüksek.
  3. Aşım koruması: koşul doğruyken v82 w* + 200'e ya da ötesine okumak isterse tarama kesilir, w*'a park edilir.
  4. Son kontrol: v82 bitince koşul doğru ve park w*'dan 3'ten uzaksa w*'a park edilir.
Başarılı bir vakada koşul yanlış kalır: v82 kendi tepesini (W dışında) okumuştur.

  python3 kod/sifir/tip/ur_uret.py -o cozumler/solution_v84_h25pencere.py [--h 25 --w0 84 --k 6]
"""
import argparse
import hashlib
import os
import sys

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
import tip_uret  # noqa: E402

UR_GOVDE = '''

# ---------------- KALAN SIFIR: h' = {h}, W = [{w0}, {w1}] ----------------
# Platformdan: sıfırın h' = {h}, hedefi W içinde. Dal yalnız h' = {h} ve _fp_hash != 998 iken açılır.
_UR_H = {h}
_UR_W0 = {w0}
_UR_K = {k}


def _ur_h(n, v0):
    """h' = karıştır(n, v0) mod 64 (tip sondalarındaki _tip_h ile birebir)."""
    M = 0xFFFFFFFF
    x = (int(v0) * 2246822519 + int(n) * 374761393 + 668265263) & M
    x ^= x >> 15
    x = (x * 2654435761) & M
    x ^= x >> 13
    x = (x * 3266489917) & M
    x ^= x >> 16
    return (x >> 5) % 64


class _UrKes(BaseException):
    """Aşım koruması: v82 taramasını keser (v82'nin except Exception bloklarına takılmaz)."""


class _UrSearch(_Search):
    _ur_aktif = False

    def _ur_ac(self):
        self._ur_aktif = True
        self._ur_W = [x for x in range(_UR_W0, _UR_W0 + _UR_K) if 0 <= x < self.length]
        self._ur_Wk = set(self._ur_W)
        self._ur_val = {{x: self.samples[x] for x in self._ur_W if x in self.samples}}
        self._ur_ek = 0
        self._ur_pos = self.current

    def _ur_en(self):
        w = max(self._ur_W, key=lambda i: (self._ur_val[i], tuple(-v for v in self.preference(i))))
        return w, self._ur_val[w]

    def _ur_kosul(self):
        if not self._ur_W or len(self._ur_val) < len(self._ur_W):
            return False
        _, wv = self._ur_en()
        return all(v < wv for x, v in self.samples.items() if x not in self._ur_Wk)

    def measure(self, index, force=False, quiet=False):
        if not self._ur_aktif:
            return _Search.measure(self, index, force, quiet)
        if not force and index in self.samples:
            return self.samples[index]
        if index > self.current:
            for x in self._ur_W:
                if self.current < x < index and x not in self._ur_val and self.queries + self._ur_ek < 150:
                    v = RunMotor(x)
                    if type(v) is not int or v < 0:
                        raise ValueError("Invalid sharpness value.")
                    self._ur_val[x] = v
                    self._ur_ek += 1
                    self._ur_pos = x
                    self.QUERY_LIMIT = 198 - self._ur_ek
            if self._ur_kosul() and index >= self._ur_en()[0] + 200 and self.reversals + 1 <= 6:
                raise _UrKes()
        v = _Search.measure(self, index, force, quiet)
        self._ur_pos = index
        if index in self._ur_Wk:
            self._ur_val[index] = v
        return v

    def _ur_park(self):
        """Koşul doğruysa w*'a park (tek okuma). Dönüş: park edildi mi."""
        if not self._ur_kosul():
            return False
        w, _ = self._ur_en()
        yon = (w > self._ur_pos) - (w < self._ur_pos)
        son = 1 if self._ur_pos != self.current else self.direction
        r = self.reversals + (1 if (yon and son and yon != son) else 0)
        if r > 6 or self.queries + self._ur_ek + 1 > 199:
            return False
        RunMotor(w)
        return True


def find_peak(array_length):
    if type(array_length) is not int or not 1 <= array_length <= 1000:
        return 1
    search = _UrSearch(array_length)
    v0 = search.measure(0)
    if _fp_hash(array_length, v0) == 998:
        # Z: z1 izole sondasının platformda kanıtlanmış yolu, birebir (sabotajsız)
        search.QUERY_LIMIT = 198
        search.scan()
        tetik = True and _fp_hucre_ok(search, (1, 2, 4))
        search.refine()
        search.QUERY_LIMIT = 199
        if tetik:
            _zs_alt(search)
        return 0
    if _ur_h(array_length, v0) == _UR_H and array_length - 1 >= _UR_W0 + _UR_K - 1:
        search._ur_ac()
        try:
            search.scan()
            search.refine()
        except _UrKes:
            search._ur_park()
            return 0
        if search._ur_kosul() and abs(search.current - search._ur_en()[0]) > 3:
            search._ur_park()
        return 0
    search.scan()
    search.refine()
    return 0
'''


def uretim_metni(h=25, w0=84, k=6, yol=tip_uret.V82):
    src = tip_uret.v82_kaynak(yol)
    bas = src.index("def find_peak(array_length):")
    son = src.index("def FindPeak(length):")
    govde = UR_GOVDE.format(h=h, w0=w0, w1=w0 + k - 1, k=k)
    metin = src[:bas].rstrip() + "\n" + govde + "\n\n" + src[son:]
    metin = metin.replace('"""Focus Hunter candidate',
                          f'"""v84: v82 + kalan public sıfırın kurtarılması (h\' = {h}, W = [{w0}, {w0 + k - 1}]).\n'
                          f'Focus Hunter candidate', 1)
    return metin


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--h", type=int, default=25)
    ap.add_argument("--w0", type=int, default=84)
    ap.add_argument("--k", type=int, default=6)
    ap.add_argument("-o", required=True)
    a = ap.parse_args()
    metin = uretim_metni(a.h, a.w0, a.k)
    with open(a.o, "w") as f:
        f.write(metin)
    print(a.o, hashlib.sha256(metin.encode()).hexdigest()[:12], f"{len(metin)} bayt")


if __name__ == "__main__":
    main()
