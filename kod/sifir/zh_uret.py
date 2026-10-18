"""zh: aşım (H3) için aday-sıralı son şans sondası (2026-10-16).

  python kod/sifir/zh_uret.py TABAN_v80.py CIKTI.py --r R --taraf {L,R} [--kod A2|B2]

Taban taramasında yerel maksimum okumalar değere göre sıralanır; R'inci aday c için hedef aralığı
T = (önceki örnek, c] (taraf L) ya da [c, sonraki örnek) (taraf R). Taban `index`i okumak üzereyken
W = [rightmost − 199, index − 203] ∩ T ilk kez boş değilse tarama kesilir, W tek tek okunup en yükseğe park edilir.
Sızıntı yapı gereği yok: taban `index`i okuyacağı için başarılı bir vakanın hedefi index − 200'den büyüktür;
park W'de (<= index − 203) → hedefe uzaklık >= 4. z4/z6 yalnız en iyi (yumuşatılmış) adaya bakmıştı.
Z (h = 998) sabote. Kesme olmazsa (taban kendi bitirirse) sabote.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kalibrasyon"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sifir_sonda_uret import COMMON
from sk_parmakizi import FP
import z4_uret

ZH = r'''

class _ZhSearch(_Z4Search):
    def measure(self, index, force=False, quiet=False):
        if self.z4_cap is None and len(self.forward) >= 3 and index > self.rightmost:
            fw = sorted(self.forward)
            lm = [k for k in range(len(fw))
                  if (k == 0 or fw[k][1] >= fw[k - 1][1]) and (k == len(fw) - 1 or fw[k][1] >= fw[k + 1][1])]
            if _ZH_YUKSELIS:      # dizi başı / sol yükselişi olmayan adaylar (gürültülü başlangıç) dışarıda
                sg = _sigma(fw) or 1.0
                lm = [k for k in lm if k >= 2 and fw[k][1] - min(v for _, v in fw[:k]) >= 3.0 * sg]
            lm.sort(key=lambda k: -fw[k][1])
            if _ZH_MOD == "olay":
                # ilk 3 adayın sol/sağ boşluklarının "son şans" anları zaman sırasıyla sayılır; _ZH_R'inci anda kesilir
                olay = getattr(self, "zh_olay", None)
                if olay is None:
                    olay = self.zh_olay = set()
                for k in lm[:3]:
                    c = fw[k][0]
                    for taraf in ("L", "R"):
                        if taraf == "L":
                            lo_t = fw[k - 1][0] + 1 if k > 0 else c; hi_t = c
                        else:
                            lo_t = c; hi_t = fw[k + 1][0] - 1 if k + 1 < len(fw) else c
                        wlo = max(self.rightmost - 199, lo_t); whi = min(hi_t, index - 203)
                        anahtar = (lo_t, hi_t)
                        if wlo <= whi and anahtar not in olay:
                            olay.add(anahtar)
                            if len(olay) == _ZH_R:
                                self.z4_cap = (0, c, wlo, whi)
                                raise _Z4Cap()
                return _Z4Search.measure(self, index, force, quiet)
            secim = lm[_ZH_R - 1:_ZH_R] if _ZH_MOD == "sira" else lm[:_ZH_R]
            for k in secim:
                c = fw[k][0]
                if _ZH_TARAF == "L":
                    lo_t = fw[k - 1][0] + 1 if k > 0 else c; hi_t = c
                else:
                    lo_t = c; hi_t = fw[k + 1][0] - 1 if k + 1 < len(fw) else c
                wlo = max(self.rightmost - 199, lo_t); whi = min(hi_t, index - 203)
                if wlo <= whi:
                    self.z4_cap = (0, c, wlo, whi)
                    raise _Z4Cap()
        return _Z4Search.measure(self, index, force, quiet)
'''

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""


def build(src, r, taraf, kod=None, zharic=998, mod="sira", yukselis=False, hkume=None):
    assert src.count(OLD) == 1 and taraf in ("L", "R")
    hk_kosul = "" if not hkume else f" or _h not in {set(hkume)!r}"
    anchor = "\ndef find_peak(array_length):"
    blok = z4_uret.BLOK.replace("__KSIG__", "3.0")
    phi = 'None' if kod is None else ('0.03 + 0.01 * (_h // 33)' if kod == 'A2' else '0.03 + 0.01 * (_h % 33)')
    new = f"""    search = _ZhSearch(array_length)
    search.QUERY_LIMIT = 198
    _h = _fp_hash(array_length, search.measure(0))
    global _Z4_PHI
    _Z4_PHI = {phi}
    try:
        search.scan()
    except _Z4Cap:
        P0 = search.current
        r = None if (_h == {zharic}{hk_kosul}) else _z4_cap_park(search)
        if not r:
            _z4_sabote(search, P0)
        return 0
    search.z4_cap = False
    search.refine()
    search.QUERY_LIMIT = 199
    _z4_sabote(search, search.current)
    return 0
"""
    return src.replace(anchor, COMMON + FP + blok + ZH.replace("_ZH_R", str(r)).replace("_ZH_TARAF", repr(taraf)).replace("_ZH_MOD", repr(mod)).replace("_ZH_YUKSELIS", str(bool(yukselis))) + "\n" + anchor).replace(OLD, new)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("base"); ap.add_argument("out")
    ap.add_argument("--r", type=int, required=True); ap.add_argument("--taraf", required=True); ap.add_argument("--kod", choices=["A2", "B2"], default=None)
    ap.add_argument("--mod", choices=["sira", "ilk", "olay"], default="sira", help="sira: yalnız R'inci aday; ilk: ilk R adaydan hangisi önce ölüyorsa")
    ap.add_argument("--hkume", default=None, help="virgüllü h listesi: yalnız bu parmak izlerinde kurtar")
    ap.add_argument("--yukselis", action="store_true", help="yalnız solunda >= 3σ yükseliş olan adaylar (dizi başı gürültüsü dışarıda)")
    a = ap.parse_args()
    open(a.out, "w").write(build(open(a.base).read(), a.r, a.taraf, a.kod, mod=a.mod, yukselis=a.yukselis, hkume=[int(x) for x in a.hkume.split(',')] if a.hkume else None)); print(a.out)
