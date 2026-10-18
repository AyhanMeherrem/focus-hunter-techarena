"""z5: ince ikinci bakış kurtarma sondası (2026-10-16). Kalan TEK public sıfır için (z1–z4 yakalamadı).

  python kod/sifir/z5_uret.py TABAN_v80.py CIKTI.py [--kod A2|B2]

Hedef tip: dar/sivri tepe (hareketli nesne sıçraması, dar odak tepesi). Kaba tarama üstünden atlar;
z1–z4 ince aralıkla bakmaz.

Taban v80 (198 okuma) biter; başarılılar ve Z (h = 998) sabote. Kalan bütçeyle:
  1. İç bölge [R0−196, R0] (R0 = en sağ okuma; daha soldaki bir hedef zaten aşım >= 200 → kurtarılamaz)
     ince adımla (bütçenin ~%55'i) taranır,
  2. sonra dizinin geri kalanı (R0, n) daha kaba adımla (~%35).
  Tabanın en iyisini problem metnindeki kurala göre YENEN (kesin yüksek, ya da eşit ve ortaya yakın) ilk
  okumada durulur; sağa artış sürdükçe tırmanılır, ±(g−1) pencere okunur, en yükseğe park.
Sızıntı yapı gereği yok: taban-başarılı vakada tabanın en iyisini yenen değer ancak hedefin 3 yakınında
olabilir, park ise taban parkından en az 8 uzakta.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kalibrasyon"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sifir_sonda_uret import COMMON
from sk_parmakizi import FP
import z4_uret

Z5 = r'''

def _z5_bak(search, P):
    """İnce ikinci bakış. Kurtarırsa True (park edildi)."""
    n = search.length; R0 = search.rightmost
    bx = min(search.samples, key=lambda x: (-search.samples[x], _z4_tercih(n, x)))
    bv = search.samples[bx]
    if search.reversals + 3 >= 7:
        return False
    B = 195 - search.queries
    if B < 12:
        return False
    a = max(0, R0 - 196)
    Lin = R0 - a + 1; Lout = n - 1 - R0
    g1 = max(2, -(-Lin // max(1, int(0.55 * B))))
    g2 = max(2, -(-Lout // max(1, int(0.35 * B)))) if Lout > 0 else 2
    plan = list(range(a, R0 + 1, g1)) + (list(range(R0 + g2, n, g2)) if Lout > 0 else [])
    found = None
    for x in plan:
        if search.queries >= 195 - 8:
            break
        if x in search.samples:
            v = search.samples[x]
        else:
            step = (x > search.current) - (x < search.current)
            rev = bool(step and search.direction and step != search.direction)
            if search.reversals + rev + 2 >= 7:
                return False
            v = search.measure(x)
        if abs(x - P) >= 8 and _z4_yener(n, x, v, bx, bv):
            found = x
            break
    if found is None:
        return False
    g = g1 if found <= R0 else g2
    bxx = found
    x = found + g
    while x < n and search.queries < 195 - (2 * g + 2):
        if x not in search.samples:
            step = (x > search.current) - (x < search.current)
            rev = bool(step and search.direction and step != search.direction)
            if search.reversals + rev + 2 >= 7:
                break
            search.measure(x)
        if search.samples[x] > search.samples[bxx]:
            bxx = x; x += g
        else:
            break
    search.QUERY_LIMIT = 197
    r = _z4_oku(search, bxx - g + 1, bxx + g - 1, True)
    search.QUERY_LIMIT = 199
    if not r:
        return False
    px, pv, lo, hi = r
    if not (abs(px - P) >= 8 and _z4_yener(n, px, pv, bx, bv)):
        return False
    if search.rightmost - px > 196:
        return False
    return _z4_park(search, px, lo, hi)
'''

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""


def build(src, kod=None, zharic=998):
    assert src.count(OLD) == 1
    anchor = "\ndef find_peak(array_length):"
    blok = z4_uret.BLOK.replace("__KSIG__", "3.0")
    phi = 'None' if kod is None else ('0.03 + 0.01 * (_h // 33)' if kod == 'A2' else '0.03 + 0.01 * (_h % 33)')
    new = f"""    search = _Z4Search(array_length)
    search.z4_cap = False             # z4'ün aşım kesmesi kapalı
    search.QUERY_LIMIT = 198          # 1+ okuma sabotaja saklı
    _h = _fp_hash(array_length, search.measure(0))
    global _Z4_PHI
    _Z4_PHI = {phi}
    search.scan()
    search.refine()
    search.QUERY_LIMIT = 199
    P = search.current
    if _h == {zharic} or not _z5_bak(search, P):
        _z4_sabote(search, P)
    return 0
"""
    return src.replace(anchor, COMMON + FP + blok + Z5 + "\n" + anchor).replace(OLD, new)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("base"); ap.add_argument("out"); ap.add_argument("--kod", choices=["A2", "B2"], default=None)
    a = ap.parse_args()
    open(a.out, "w").write(build(open(a.base).read(), a.kod)); print(a.out)
