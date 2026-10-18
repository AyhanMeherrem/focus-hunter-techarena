"""z7: yakın yanlış park + uzak tepe sondası (2026-10-16). Kalan TEK public sıfır için (z1–z4, guard yakalamadı).

  python kod/sifir/z7_uret.py TABAN_v80.py CIKTI.py [--kod A2|B2]

Taban v80 (198 okuma) biter; başarılılar ve Z (h = 998) sabote. Sızıntısız iki alternatif, sırayla:
  1. Yakın yanlış park: park P'nin ±15 çevresi ([R0−196, R0] içinde) tam okunur (P±3 okunamazsa vazgeçilir).
     Bütün okumaların en yükseği (eşitlikte ortaya yakın) P'den >= 4 uzaktaysa ve tabanın en iyisini yeniyorsa
     oraya park. Taban başarılıysa hedef P±3'tedir ve okunmuştur → en yüksek odur → park yok (sızıntı yok).
     (z3 yalnız >= 9 uzaktaki yerel maksimumlara bakıyordu; d = 4–8 ıskaları hiç denenmedi.)
  2. Uzak tepe (1'den sonra güncel en iyiye göre): sağa, bütçeye göre adımla dizinin SONUNA kadar uzatma (z1'in 190'lık ufku yok: z1 yakın bir
     tümsekte durup uzaktaki asıl tepeye hiç varmıyordu). En yüksek kaba okumanın ±s penceresi okunur;
     kurala göre yenerse, P'den >= 8 uzaksa ve aşım < 197 kalıyorsa park.
Sızıntı yok: taban-başarılı vakada tabanın en iyisini yenen değer ancak hedefin ±3'ünde olabilir; park P'den
>= 4 uzakta → o vakada taban zaten hedefin 3 dışındaydı (çelişki).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kalibrasyon"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sifir_sonda_uret import COMMON
from sk_parmakizi import FP
import z4_uret

Z7 = r'''

def _z7_oku_sirayla(search, xs):
    """xs sırasıyla okunmamışları oku (dönüş/bütçe sınırına kadar). Okunanların sayısını döndür."""
    k = 0
    for x in xs:
        if x in search.samples:
            continue
        if search.queries >= 194:
            break
        step = (x > search.current) - (x < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev + 2 >= 7:
            break
        search.measure(x); k += 1
    return k


def _z7(search, P):
    n = search.length; R0 = search.rightmost
    bx = min(search.samples, key=lambda x: (-search.samples[x], _z4_tercih(n, x)))
    bv = search.samples[bx]
    if search.reversals + 3 >= 7 or search.queries >= 190:
        return False
    # 1. yakın yanlış park: pencere TAM okunmalı (P±3 dahil); sonra bütün okumaların en yükseği P'den >= 4 uzaksa park
    lo = max(0, P - 15, R0 - 196); hi = min(R0, P + 15)
    _z7_oku_sirayla(search, list(range(hi, lo - 1, -1)))
    if all(x in search.samples for x in range(max(lo, P - 3), min(hi, P + 3) + 1)):
        gx = min(search.samples, key=lambda x: (-search.samples[x], _z4_tercih(n, x)))
        if abs(gx - P) >= 4 and lo <= gx <= hi and _z4_yener(n, gx, search.samples[gx], bx, bv):
            return _z4_park(search, gx, gx - 1, gx + 1, 0)
    else:
        return False
    bx = min(search.samples, key=lambda x: (-search.samples[x], _z4_tercih(n, x)))
    bv = search.samples[bx]
    # 2. uzak tepe: dizinin sonuna kadar
    L = n - 1 - R0
    B = 194 - search.queries
    if L < 6 or B < 14 or search.reversals + 3 >= 7:
        return False
    s = max(2, -(-L // max(1, int(0.7 * B))))
    x = min(n - 1, R0 + s)
    bc, bcv = None, -1
    while True:
        if search.queries >= 194 - (2 * s + 3):
            break
        step = (x > search.current) - (x < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev + 3 >= 7:
            return False
        v = search.measure(x)
        if v > bcv:
            bc, bcv = x, v
        if x >= n - 1:
            break
        x = min(n - 1, x + s)
    if bc is None or abs(bc - P) < 8:
        return False
    search.QUERY_LIMIT = 197
    r = _z4_oku(search, bc - s, bc + s, True)
    search.QUERY_LIMIT = 199
    if not r:
        return False
    px, pv, wlo, whi = r
    if not (abs(px - P) >= 8 and _z4_yener(n, px, pv, bx, bv)):
        return False
    if search.rightmost - px > 196:
        return False
    return _z4_park(search, px, wlo, whi)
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
    search.z4_cap = False
    search.QUERY_LIMIT = 198
    _h = _fp_hash(array_length, search.measure(0))
    global _Z4_PHI
    _Z4_PHI = {phi}
    search.scan()
    search.refine()
    search.QUERY_LIMIT = 199
    P = search.current
    if _h == {zharic} or not _z7(search, P):
        _z4_sabote(search, P)
    return 0
"""
    return src.replace(anchor, COMMON + FP + blok + Z7 + "\n" + anchor).replace(OLD, new)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("base"); ap.add_argument("out"); ap.add_argument("--kod", choices=["A2", "B2"], default=None)
    a = ap.parse_args()
    open(a.out, "w").write(build(open(a.base).read(), a.kod)); print(a.out)
