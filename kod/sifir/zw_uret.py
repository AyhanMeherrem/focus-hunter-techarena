"""zw: pencere taraması sondası (2026-10-16). Kalan TEK public sıfır için; algılamaya dayanmaz, kör noktası yok.

  python kod/sifir/zw_uret.py TABAN_v80.py CIKTI.py --yon {sag,sol} --j J [--w 100] [--kod A2|B2]

Taban v80 (198 okuma) biter → park P, en sağ okuma R0. Ardından bir pencere TEK TEK (adım 1) okunur ve
pencerenin en yükseğine (eşitlikte ortaya yakın) park edilir:
  sag:  [R0 + 1 + w·j, R0 + w·(j+1)]      (gerçek tepe taranan bölgenin sağında: H1)
  sol:  [P − 7 − w·(j+1) + 1, P − 7 − w·j] (tepe taranan bölgede, parkın solunda: H2)
Pencere her zaman P±6 dışında tutulur → taban-başarılı vakada park hedeften >= 4 uzak olur → sızıntı yok
(pencereye ulaşılamazsa park P'den 10+ uzağa taşınır). Z (h = 998) sabote.
Hedef penceredeyse (ve aşım < 200, dönüş < 7, bütçe yetiyorsa) mutlaka bulunur: tepe dar/sivri/gürültülü olsa da.
Bütçe: taban okuması + w + 2 <= 199; yetmezse pencerenin yakın ucundan okunabildiği kadarı okunur.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kalibrasyon"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sifir_sonda_uret import COMMON
from sk_parmakizi import FP
import z4_uret

ZW = r'''

def _zw(search, P, yon, j, w):
    n = search.length; R0 = search.rightmost
    if yon == "sag":
        lo = R0 + 1 + w * j; hi = R0 + w * (j + 1)
        lo = max(lo, P + 7)
    else:
        hi = P - 7 - w * j; lo = P - 7 - w * (j + 1) + 1
    lo = max(0, lo); hi = min(n - 1, hi)
    if lo > hi:
        return False
    # yakın uçtan başlayarak tek yönde oku (adım _ZW_ADIM; sonra en yükseğin ±(adım−1) komşuları)
    sira = range(lo, hi + 1, _ZW_ADIM) if yon == "sag" else range(hi, lo - 1, -_ZW_ADIM)
    okunan = []
    for x in sira:
        if search.queries >= 197:
            break
        step = (x > search.current) - (x < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev + 1 >= 7:
            break
        if x not in search.samples:
            search.measure(x)
        okunan.append(x)
    if not okunan:
        return False
    if _ZW_ADIM > 1:
        bx = min(okunan, key=lambda x: (-search.samples[x], _z4_tercih(n, x)))
        komsu = [x for x in range(bx - _ZW_ADIM + 1, bx + _ZW_ADIM) if lo <= x <= hi and x not in search.samples]
        komsu.sort(key=lambda x: (abs(x - search.current)))
        for x in sorted(komsu, reverse=(search.current > bx)):
            if search.queries >= 197:
                break
            step = (x > search.current) - (x < search.current)
            rev = bool(step and search.direction and step != search.direction)
            if search.reversals + rev + 1 >= 7:
                break
            search.measure(x); okunan.append(x)
    px = min(okunan, key=lambda x: (-search.samples[x], _z4_tercih(n, x)))
    if _Z4_PHI is not None:
        # parmak izi sondası (A2/B2): aynı px'e, puanın φ oranını kaybettirerek park (dmax 0 → park pencerede kalır, sızıntısızlık korunur)
        _z4_park(search, px, lo - 1, hi + 1, 0)   # dmax 0: park tam px'te; kenardaki px de kodlanır
        return True
    if search.current != px:
        step = (px > search.current) - (px < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev < 7 and search.queries < 199:
            search.QUERY_LIMIT = 199
            search.measure(px, force=True)
    return True
'''

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""


def build(src, yon, j, w=100, kod=None, zharic=998, adim=1, hkume=None):
    assert src.count(OLD) == 1 and yon in ("sag", "sol")
    hk_kosul = "" if not hkume else f"_h not in {set(hkume)!r} or "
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
    if _h == {zharic} or {hk_kosul}not _zw(search, P, {yon!r}, {j}, {w}):
        _z4_sabote(search, P)
    return 0
"""
    return src.replace(anchor, COMMON + FP + blok + ZW.replace("_ZW_ADIM", str(adim)) + "\n" + anchor).replace(OLD, new)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("base"); ap.add_argument("out")
    ap.add_argument("--yon", required=True); ap.add_argument("--j", type=int, required=True); ap.add_argument("--w", type=int, default=100)
    ap.add_argument("--kod", choices=["A2", "B2"], default=None); ap.add_argument("--adim", type=int, default=1)
    ap.add_argument("--hkume", default=None, help="virgüllü h listesi: yalnız bu parmak izlerinde kurtar (h doğrulama / ikiye bölme sondası)")
    a = ap.parse_args()
    open(a.out, "w").write(build(open(a.base).read(), a.yon, a.j, a.w, a.kod, adim=a.adim, hkume=[int(x) for x in a.hkume.split(',')] if a.hkume else None)); print(a.out)
