"""İzole kurtarma sondası üretici: public'teki sıfır vakaların tipini bulmak için (2026-10-15).

  python kod/kalibrasyon/sifir_sonda_uret.py TABAN.py {h1,h2,h3} CIKTI.py

Fikir: sayaç sondaları sıfır vakaları göremez (zaten 0 alırlar). Burada mantık ters çevrilir:
  * Tabanın kendi kararıyla biten HER vaka bilerek sıfırlanır (park, taban parkının 10 ötesine taşınır: d > 3).
  * Alternatif strateji yalnızca TABANDAN FARKLI bir karar verdiği vakalarda park eder.
Böylece platform skoru = (alternatifin kurtardığı eski sıfır vakaların puanı) / N.
  skor 0      -> hipotez tipinde (bu alternatifin yakalayabildiği) public sıfırı yok
  skor ~20-30 -> bir public sıfır bu tipte;  ~40-60 -> iki.

Hipotezler (yerel v80 sıfırlarının sınıflandırması: H1 baskın):
  h1  Gerçek tepe taranan bölgenin SAĞINDA (erken duruş). Taban bittikten sonra rightmost'tan dizinin
      sonuna kaba adımla devam; okunan her şeyden kesin yüksek bir değer bulunursa onun çevresini tek
      sola taramayla okuyup en yükseğe park; bulunamazsa sabote.
  h2  Gerçek tepe taranan bölgenin İÇİNDE ama başka yere park edildi. Taban parkından >= 9 uzaktaki en
      yüksek okunmuş yerel maksimumun aralığını tam oku, en yükseğe park; aday yoksa sabote.
  h3  Tarama hedefin 200+ ötesine gitti (aşım sıfırı). Tarama sırasında yeni bir konum o anki en iyinin
      199 ötesine geçecekse taramayı kes, en iyi noktanın ±3 çevresini okuyup en yükseğe park; kesme
      olmadan biten vakalar sabote.
"""
import sys

COMMON = r'''

# ---------------- SIFIR SONDASI (izole kurtarma) ----------------
# Tabanın kendi kararıyla biten vakalar bilerek sıfırlanır; skor yalnız alternatifin kurtardığı vakalardan gelir.

def _zs_sabote(search, P):
    """Parkı taban parkı P'nin 10 (gerekirse 20) ötesine taşı: taban-başarılı vakada d > 3 olur."""
    n = search.length
    for c in (P - 10, P + 10, P - 20, P + 20):
        if not 0 <= c < n or search.queries >= search.QUERY_LIMIT:
            continue
        step = (c > search.current) - (c < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev < 7:
            search.measure(c, force=True)
            return


def _zs_sweep_park(search, lo, hi, leftward):
    """[lo, hi] aralığındaki okunmamış konumları tek yönde oku, aralığın en yükseğine park et.
    Dönüş: (park konumu, değeri) ya da None (bütçe/dönüş yetmezse)."""
    n = search.length
    lo = max(0, lo); hi = min(n - 1, hi)
    if lo > hi:
        return None
    order = range(hi, lo - 1, -1) if leftward else range(lo, hi + 1)
    for x in order:
        if x in search.samples:
            continue
        if search.queries >= search.QUERY_LIMIT - 2:
            break
        step = (x > search.current) - (x < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev >= 6:
            return None
        search.measure(x)
    xs = [x for x in range(lo, hi + 1) if x in search.samples]
    if not xs:
        return None
    b = max(xs, key=lambda x: search.samples[x])
    if search.current != b:
        step = (b > search.current) - (b < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev >= 7 or search.queries >= search.QUERY_LIMIT - 1:
            return None
        search.measure(b, force=True)
    return b, search.samples[b]
'''

H1 = r'''

def _zs_alt(search):
    """H1: gerçek tepe taranan bölgenin sağında mı? Kesin yüksek bir değer bulunursa oraya park, True."""
    n = search.length; R0 = search.rightmost
    bv = max(search.samples.values())
    L = n - 1 - R0
    B = search.QUERY_LIMIT - search.queries - 2
    if L < 2 or B < 8 or search.reversals + 3 >= 7:
        return False
    s = 3
    while s < 40 and L / s + 2 * s > B:
        s += 1
    reserve = 2 * s + 1
    horizon = 190 - 2 * s          # kesin yüksek bulunduktan sonra en fazla bu kadar ilerle (aşım < 200)
    x = min(n - 1, R0 + s)
    bc, bcv = None, -1
    while True:
        if search.queries >= search.QUERY_LIMIT - reserve - 2:
            break
        step = (x > search.current) - (x < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev + 2 >= 7:
            return False
        v = search.measure(x)
        if v > bcv:
            bc, bcv = x, v
        if bcv > bv and x - bc >= horizon:
            break
        if x >= n - 1:
            break
        x = min(n - 1, x + s)
    if bc is None or search.rightmost - bc > 190 - s:
        return False
    r = _zs_sweep_park(search, bc - s + 1, bc + s - 1, True)
    return bool(r) and r[1] > bv
'''

H2 = r'''

def _zs_alt(search):
    """H2: taban parkından >= 9 uzaktaki en yüksek okunmuş yerel maksimumun aralığını tam oku, oraya park."""
    P = search.current
    xs = sorted(search.samples)
    if len(xs) < 3 or search.reversals + 3 >= 7:
        return False
    best = None
    for i in range(1, len(xs) - 1):
        x = xs[i]; v = search.samples[x]
        if abs(x - P) < 9:
            continue
        if v >= search.samples[xs[i - 1]] and v >= search.samples[xs[i + 1]]:
            if best is None or v > search.samples[best[0]]:
                best = (x, xs[i - 1], xs[i + 1])
    if best is None:
        return False
    x, left, right = best
    lo = max(left + 1, x - 12); hi = min(right - 1, x + 12)
    lo = min(lo, x); hi = max(hi, x)
    # taban parkından en az 7 uzak kal: yanlışlıkla tabanın doğru cevabına dönmesin
    if x < P:
        hi = min(hi, P - 7)
    else:
        lo = max(lo, P + 7)
    if lo > hi:
        return False
    r = _zs_sweep_park(search, lo, hi, x < P)
    return bool(r)
'''

H3 = r'''

class _ZsCap(Exception):
    pass


class _ZsSearch(_Search):
    zs_capped = False

    def measure(self, index, force=False, quiet=False):
        if not self.zs_capped and self.samples and index > self.rightmost:
            b = max(self.samples, key=lambda x: self.samples[x])
            if index - b > 199:
                self.zs_capped = True
                raise _ZsCap()
        return _Search.measure(self, index, force, quiet)


def _zs_cap_park(search):
    """H3: tarama en iyinin 199 ötesine geçmek üzereyken kesildi; en iyinin ±3 çevresini oku, en yükseğe park."""
    b = max(search.samples, key=lambda x: search.samples[x])
    r = _zs_sweep_park(search, b - 3, b + 3, b < search.current)
    return bool(r)
'''

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""

NEW_ALT = """    search = _Search(array_length)
    search.QUERY_LIMIT = 198          # 1 okuma sabotaja saklı
    search.scan()
    search.refine()
    search.QUERY_LIMIT = 199
    P = search.current
    if not _zs_alt(search):
        _zs_sabote(search, P)
    return 0
"""

NEW_H3 = """    search = _ZsSearch(array_length)
    search.QUERY_LIMIT = 198          # 1 okuma sabotaja saklı
    try:
        search.scan()
        search.refine()
    except _ZsCap:
        search.QUERY_LIMIT = 199
        P0 = search.current
        if not _zs_cap_park(search):
            _zs_sabote(search, P0)
        return 0
    search.QUERY_LIMIT = 199
    _zs_sabote(search, search.current)
    return 0
"""


def build(src, mode):
    if src.count(OLD) != 1:
        raise SystemExit("taban find_peak beklenen biçimde değil")
    anchor = "\ndef find_peak(array_length):"
    if src.count(anchor) != 1:
        raise SystemExit("find_peak tanımı bulunamadı")
    block = COMMON + {"h1": H1, "h2": H2, "h3": H3}[mode]
    src = src.replace(anchor, block + "\n" + anchor)
    return src.replace(OLD, NEW_H3 if mode == "h3" else NEW_ALT)


if __name__ == "__main__":
    base, mode, out = sys.argv[1:4]
    if mode not in ("h1", "h2", "h3"):
        raise SystemExit("mod: h1 | h2 | h3")
    open(out, "w").write(build(open(base).read(), mode))
    print(out, mode)
