"""z6: düşük kontrastta aşım (H3) için geniş pencereli son tarih kesmesi (2026-10-16).

  python kod/sifir/z6_uret.py TABAN_v80.py CIKTI.py [--pay 12] [--ksig 3]

Kör nokta teşhisi (68 yerel H3 kör vakası): tarama hedefi 200 geçtiği anda hedefin ±10'u çoğunlukla okunmuş,
ama ham en iyi okuma hedeften 4–14 uzakta ya da gürültü yüzünden başka yerde. z2 ±3, z4 tek boşluk okuyordu.
z6: 3'lü ortalamanın en iyi bölgesindeki en yüksek okuma xs (gürültüden >= ksig·σ anlamlı) için, taban
xs−pay'ı 200 aşmak üzereyken tarama kesilir; [max(rightmost−199, xs−pay), xs+pay] okunup en yükseğe park.
Varsayılan: sızıntılı (public benzeri başarılılarda ~%0.5; kesme başarılıların ~%26'sında ateşlenir), kapsama
z1–z4 kör noktalarının ~%20'si. Sızıntı, sonuç > 0 ise parmak izi (A2/B2) + o h için v82 sayacıyla ayıklanır.
--kacis: yalnız ham en iyi (best_index) bölgenin sağına kaçmışsa kes (sızıntı ~0, kapsama ~%3).
Başarılılar ve Z sabote.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kalibrasyon"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sifir_sonda_uret import COMMON
from sk_parmakizi import FP
import z4_uret

Z6 = r'''

class _Z6Search(_Z4Search):
    def measure(self, index, force=False, quiet=False):
        if self.z4_cap is None and len(self.forward) >= 5 and index > self.rightmost:
            fw = self.forward
            best = None
            for k in range(1, len(fw) - 1):
                m = (fw[k - 1][1] + fw[k][1] + fw[k + 1][1]) / 3.0
                if best is None or m > best[0]:
                    best = (m, fw[k][0])
            if best is not None:
                c = best[1]
                bolge = [x for x in self.samples if abs(x - c) <= _Z6_PAY]
                xs = max(bolge, key=lambda x: self.samples[x])
                if (not _Z6_KACIS or self.best_index > xs + _Z6_PAY) and index - (xs - _Z6_PAY) > 199 and best[0] - _median([v for _, v in fw]) >= _Z4_KSIG * (_sigma(fw) or 1.0):
                    lo = max(self.rightmost - 199, xs - _Z6_PAY); hi = min(self.length - 1, xs + _Z6_PAY)
                    if lo <= hi:
                        self.z4_cap = (best[0], xs, lo, hi)
                        raise _Z4Cap()
        return _Z4Search.measure(self, index, force, quiet)
'''

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""


def build(src, pay=12, ksig=3.0, kod=None, kacis=False):
    assert src.count(OLD) == 1
    anchor = "\ndef find_peak(array_length):"
    blok = z4_uret.BLOK.replace("__KSIG__", repr(ksig))
    phi = 'None' if kod is None else ('0.03 + 0.01 * (_h // 33)' if kod == 'A2' else '0.03 + 0.01 * (_h % 33)')
    new = f"""    search = _Z6Search(array_length)
    search.QUERY_LIMIT = 198
    _h = _fp_hash(array_length, search.measure(0))
    global _Z4_PHI
    _Z4_PHI = {phi}
    try:
        search.scan()
    except _Z4Cap:
        P0 = search.current
        r = None if _h == 998 else _z4_cap_park(search)
        if not r:
            _z4_sabote(search, P0)
        return 0
    search.z4_cap = False
    search.refine()
    search.QUERY_LIMIT = 199
    _z4_sabote(search, search.current)
    return 0
"""
    return src.replace(anchor, COMMON + FP + blok + Z6.replace("_Z6_PAY", str(pay)).replace("_Z6_KACIS", str(bool(kacis))) + "\n" + anchor).replace(OLD, new)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("base"); ap.add_argument("out")
    ap.add_argument("--pay", type=int, default=12); ap.add_argument("--ksig", type=float, default=3.0); ap.add_argument("--kod", choices=["A2", "B2"], default=None)
    ap.add_argument("--kacis", action="store_true", help="yalnız ham en iyi bölgenin sağına kaçmışsa kes (sızıntı ~0, kapsama çok düşük)")
    a = ap.parse_args()
    open(a.out, "w").write(build(open(a.base).read(), a.pay, a.ksig, a.kod, a.kacis)); print(a.out)
