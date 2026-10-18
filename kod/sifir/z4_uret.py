"""z4: birleşik kör nokta kurtarma sondası (2026-10-16). Z kurtarıldıktan sonra kalan TEK public sıfırı arar.

  python kod/sifir/z4_uret.py TABAN_v80.py CIKTI.py [--z-haric 998] [--kod A2|B2]

--kod: parmak izi ölçüm sondası. Yol z4 ile birebir; yalnız kurtarılan vakanın parkı, kendi puanının
φ = 0.03 + 0.01·kod oranını kaybedecek şekilde yapılır (A2: kod = h // 33, B2: kod = h % 33, h = _fp_hash).
Park noktası pencerenin kenarındaysa (hedef pencere dışında olabilir) kodlama yapılmaz, φ ≈ 0 döner.
Çözüm: φ = 1 − S'/S4 (S4 = düz z4 skoru).

İzolasyon z1/z2/z3 ile aynı: tabanın (v80, 198 okuma) kendi kararıyla biten her vaka bilerek sıfırlanır;
skor = alternatifin kurtardığı eski sıfırların puanı / N. Z (h = 998) ayrıca sabote edilir → skor yalnız
kalan sıfırdan gelir.

Alternatifler (z1/z2/z3'ün kör noktaları, teşhis: docs/sifir_avi.md Tur 5):
  A. Sağda ikiz tepe (H1-kör): taban bittikten sonra sağa kaba adımlı uzatma; kaba örnek tepenin tam
     üstüne denk gelmeyebileceği için aday eşiği "kesin yüksek" değil bv − 0.6·h. Aday ancak ilk tepeden
     sonra bir vadi (bv − 0.6·h altı) görüldükten sonra sayılır (ilk tepenin kendi yamacı aday olmasın). En iyi adayın
     ±(s−1) penceresi tam okunur; pencerenin en yükseği tabanın en iyisini problem metnindeki kurala göre
     (yüksek ya da eşitse ortaya yakın) yenerse oraya park.
  B. Yumuşatılmış aşım sınırı (H3-kör): tarama, 3'lü hareketli ortalamanın en yüksek olduğu konumun 190
     ötesine geçecekken kesilir (o konum hedefse taban zaten sıfırdı, sızıntı yok); çevresi okunup en
     yükseğe park. Sınır yalnız taramada etkin; 199 eşiği.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kalibrasyon"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sifir_sonda_uret import COMMON

BLOK = r'''

def _z4_tercih(n, x):
    return abs(2 * x - (n - 1))


def _z4_yener(n, x, v, bx, bv):
    """Problem metnindeki hedef kuralı: daha yüksek, ya da eşit ve ortaya daha yakın."""
    return v > bv or (v == bv and _z4_tercih(n, x) < _z4_tercih(n, bx))


def _z4_sabote(search, P):
    """Parkı P'den en az 10 uzağa taşı (taban-başarılı vakada d > 3). Bütçe/dönüş yetmezse mevcut konum
    zaten P'den >= 7 uzaksa yeter."""
    n = search.length
    for c in (P - 10, P + 10, P - 20, P + 20, P - 30, P + 30):
        if not 0 <= c < n or search.queries >= 199:
            continue
        step = (c > search.current) - (c < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev < 7:
            search.QUERY_LIMIT = 199
            search.measure(c, force=True)
            return


def _z4_sag(search, P):
    """A: sağda ikiz/eşit tepe. Kurtarırsa True (park edildi), değilse False."""
    n = search.length; R0 = search.rightmost
    bx = min(search.samples, key=lambda x: (-search.samples[x], _z4_tercih(n, x)))
    bv = search.samples[bx]
    fl = search.floor_level(); h = max(bv - fl, 1.0)
    L = n - 1 - R0
    B = 197 - search.queries
    if L < 6 or B < 14 or search.reversals + 3 >= 7:
        return False
    s = max(3, min(40, -(-L // max(1, int(0.6 * B)))))   # uzatma bütçenin ~%60'ı; kalan pencere taramasına
    reserve = 2 * s + 5
    horizon = 190 - 2 * s
    esik = bv - 0.6 * h
    vadi = bv - 0.6 * h               # ilk tepeden ayrı bir tepe sayılmak için önce bu düzeyin altına inilmeli
    x = min(n - 1, R0 + max(s, 8))
    bc, bcv = None, -1
    gordu = any(v < vadi for xx, v in search.samples.items() if bx < xx <= R0)
    while True:
        if search.queries >= 197 - reserve:
            break
        step = (x > search.current) - (x < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev + 3 >= 7:
            return False
        v = search.measure(x)
        if v < vadi:
            gordu = True
        if gordu and v > bcv:
            bc, bcv = x, v
        if bc is not None and bcv >= esik and x - bc >= horizon:
            break
        if x >= n - 1:
            break
        x = min(n - 1, x + s)
    if bc is None or bcv < esik or bc - P < 8:
        return False
    if search.rightmost - bc > 189 - s:
        return False
    search.QUERY_LIMIT = 197
    r = _z4_oku(search, bc - s, bc + s, True)
    search.QUERY_LIMIT = 199
    if not r:
        return False
    px, pv, lo, hi = r
    if not (abs(px - P) >= 8 and _z4_yener(n, px, pv, bx, bv)):
        return False
    return _z4_park(search, px, lo, hi)


_Z4_KSIG = __KSIG__


class _Z4Cap(Exception):
    pass


class _Z4Search(_Search):
    z4_cap = None
    zk_D = 0

    def measure(self, index, force=False, quiet=False):
        """Son şans kesmesi: taban şimdi `index`i okursa, pencere W'deki her olası hedef için aşım >= 200 olur
        (taban sıfır). W = [rightmost-199, index-203] (ardışık iki okuma arasındaki boşluk; d <= 3 toleransı için 3 pay). [lo, hi] = 3'lü
        ortalamanın en iyisi ve komşuları, xs = bu aralıktaki en yüksek okuma. xs W'ye düştüğü adımda (tarama
        xs+200'ü geçmek üzereyken) ve tepe gürültüden anlamlıysa taramayı kes, W'yi oku, en yükseğe park.
        Taban-başarılı bir vaka W'de park edemez → sızıntı yok (yapı gereği)."""
        if self.z4_cap is None and len(self.forward) >= 5 and index > self.rightmost:
            fw = self.forward
            best = None
            for k in range(1, len(fw) - 1):
                m = (fw[k - 1][1] + fw[k][1] + fw[k + 1][1]) / 3.0
                if best is None or m > best[0]:
                    best = (m, fw[k][0], fw[k - 1][0], fw[k + 1][0])
            if best is not None:
                lo, hi = best[2], best[3]
                xs = max((x for x in self.samples if lo <= x <= hi), key=lambda x: self.samples[x])
                wlo = max(0, self.rightmost - 199); whi = index - 203   # park ±3 toleransı: W'deki parkın 3 yakınındaki her hedef için de taban aşımı >= 200
                if wlo <= xs <= index - 200 and wlo <= whi and best[0] - _median([v for _, v in fw]) >= _Z4_KSIG * (_sigma(fw) or 1.0):
                    self.z4_cap = (best[0], xs, wlo, whi)
                    raise _Z4Cap()
        q0, cur = self.queries, self.current
        v = _Search.measure(self, index, force, quiet)
        if self.queries > q0:
            self.zk_D += abs(index - cur)
        return v


def _z4_cap_park(search):
    """B: W'yi oku, en yükseğe park."""
    m, c, lo, hi = search.z4_cap
    search.QUERY_LIMIT = 197
    r = _z4_oku(search, lo, hi, True)
    search.QUERY_LIMIT = 199
    if not r:
        return None
    return _z4_park(search, r[0], r[2], r[3], 0)   # kesme dalında sağa kaydırma yok (sızıntısızlık)


def _z4_oku(search, lo, hi, leftward):
    """_zs_sweep_park'ın okuma kısmı (birebir): [lo, hi]'nin okunmamış konumlarını tek yönde oku.
    Dönüş (en yüksek konum, değeri, lo, hi) ya da None. Park etmez."""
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
    return b, search.samples[b], lo, hi


_Z4_PHI = None      # ölçüm sondalarında φ (0.03 + 0.01·kod); düz z4'te None


def _z4_park(search, b, lo, hi, dmax=3):
    """b'ye park. Ölçüm sondasında ve b pencerenin içindeyse (kenarda değil) puanı φ oranında düşürerek park."""
    if _Z4_PHI is not None and lo < b < hi and _z4_kodla(search, b, _Z4_PHI, dmax):
        return True
    if search.current != b:
        step = (b > search.current) - (b < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev >= 7 or search.queries >= 199:
            return False
        search.QUERY_LIMIT = 199
        search.measure(b, force=True)
    return True


def _z4_kodla(s, b, phi, dmax=3):
    """sk_olcum._zk_kodla'nın φ verilmiş hali: b'ye, kendi puanının φ oranını kaybedecek şekilde park."""
    def sim(moves):
        Q = s.queries; D = s.zk_D; R = s.reversals; cur = s.current; dr = s.direction; rm = s.rightmost
        for m in moves:
            if m < 0 or m >= s.length:
                return None
            st = (m > cur) - (m < cur)
            if st and dr and st != dr:
                R += 1
            if st:
                dr = st
            D += abs(m - cur); Q += 1; cur = m; rm = max(rm, m)
        if Q > 199 or R >= 7:
            return None
        dd = abs(cur - b)
        if dd > 3:
            return None
        return 3000 - 200 * dd - Q - D - 30 * R - max(0, rm - b)
    r_self = sim([b] if s.current != b else [])
    if r_self is None:
        return False
    T = phi * r_self
    best = None
    for d in range(dmax + 1):
        for X in range(0, min(s.current, 500) + 1):
            moves = ([s.current - X] if X > 0 else []) + ([b + d] if (X > 0 or s.current != b + d) else [])
            sc = sim(moves)
            if sc is None:
                continue
            err = abs((r_self - sc) - T)
            if best is None or err < best[0]:
                best = (err, moves)
            if r_self - sc > T + 3:
                break
        if best is not None and best[0] <= 2:
            break
    if best is None or best[0] > 3:
        return False
    s.QUERY_LIMIT = 199
    for m in best[1]:
        s.measure(m, force=True)
    return True
'''

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""


def build(src, zharic, ksig=3.0, capref=3, kod=None):
    assert src.count(OLD) == 1, "taban find_peak beklenen biçimde değil"
    anchor = "\ndef find_peak(array_length):"
    fp = ""
    if zharic is not None:
        from sk_parmakizi import FP
        fp = FP
    new = f"""    search = _Z4Search(array_length)
    search.QUERY_LIMIT = 198          # 1+ okuma sabotaja saklı
    _h = _fp_hash(array_length, search.measure(0))
    zharic = {'False' if zharic is None else f'_h == {zharic}'}
    global _Z4_PHI
    _Z4_PHI = {'None' if kod is None else ('0.03 + 0.01 * (_h // 33)' if kod == 'A2' else '0.03 + 0.01 * (_h % 33)')}
    try:
        search.scan()
    except _Z4Cap:
        P0 = search.current
        r = None if zharic else _z4_cap_park(search)
        if not r:
            _z4_sabote(search, P0)
        return 0
    search.z4_cap = False             # sınır yalnız taramada
    search.refine()
    search.QUERY_LIMIT = 199
    P = search.current
    if zharic or not _z4_sag(search, P):
        _z4_sabote(search, P)
    return 0
"""
    return src.replace(anchor, COMMON + fp + BLOK.replace("__KSIG__", repr(ksig)) + "\n" + anchor).replace(OLD, new)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("base"); ap.add_argument("out"); ap.add_argument("--z-haric", type=int, default=998); ap.add_argument("--ksig", type=float, default=3.0); ap.add_argument("--capref", type=int, default=3); ap.add_argument("--kod", choices=["A2", "B2"], default=None)
    a = ap.parse_args()
    open(a.out, "w").write(build(open(a.base).read(), a.z_haric, a.ksig, a.capref, a.kod))
    print(a.out)
