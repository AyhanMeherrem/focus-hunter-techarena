"""SK üretim çözümü: v80 + sağ kurtarma (sınırlı uzatma).

  python kod/sifir/sk_uret.py TABAN.py gbm_sk.py ESIK CIKTI.py [--erisim 190]

Modlar: sınırlı uzatma (varsayılan, --erisim 100–190), bahis (--erisim 10000: sınırsız, tetiklenen
başarılı vaka kaybedilir), tetik sayacı (--sayac: public'te tetiğin kaç başarılı vakada ateşlediğini ölçer).

Tarama durduğu anda (refine öncesi) tetik modeli gbm_sk > ESIK ise taramayı sağa, durma anındaki
en iyinin ERISIM ötesine kadar kaba adımla sürdürür (taban doğruysa aşım < 200 kalır: başarılı vaka
sıfırlanamaz). Okunan her şeyden kesin yüksek bir değer bulunursa taban yanılmıştır: z1 sondasıyla aynı
mekanikle (ufuk + pencere taraması) yeni tepeye park eder. Bulunamazsa tabanın refine'ı aynen çalışır.
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sk_blok import SK_FEAT, SK_STOP, sk_hucre_kodu

SK_EXT = r'''

def _sk_p(x):
    import math
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_sk(x)))))


def _sk_uzat(s, erisim):
    """Durma anında sağa sınırlı uzatma. Kesin yüksek bulunursa yeni tepeye park edip True döner."""
    n = s.length; R0 = s.current
    left, bv, marj = _sk_stop(s)
    bahis = erisim >= 1000
    if bahis:
        marj = 0                      # bahis: z1 ölçütü (okunan her şeyden kesin yüksek)
    xmax = min(n - 1, left + erisim)
    L = xmax - R0
    if L < 6 or R0 != s.rightmost:
        return False
    # z1 gibi bütçeden türeyen ince adım: kaba okumalar + pencere taraması + refine payı (45) sığmalı
    B = s.QUERY_LIMIT - s.queries - 45
    st = 3
    while st < 40 and L / st + 2 * st > B:
        st += 1
    if L / st + 2 * st > B:
        return False
    kayit = (s.best_index, s.best_value, s.minimum, set(s.samples), dict(s.fills), s.rightmost)
    x = R0 + st
    hit = False
    bc, bcv = None, -1
    while x <= n - 1:
        if not hit and x > xmax:
            break
        if s.queries >= s.QUERY_LIMIT - 2 * st - 3:
            break
        v = s.measure(x)
        if v > bcv:
            bc, bcv = x, v
        if v > bv + marj:
            hit = True
        if hit and x - bc >= 190 - 2 * st:
            break
        if x >= n - 1:
            break
        x = min(n - 1, x + st)
    if not hit:
        # taban haklı: uzatma okumalarını tabanın refine'ına görünmez yap (durum aynen geri)
        s.best_index, s.best_value, s.minimum = kayit[0], kayit[1], kayit[2]
        for p in list(s.samples):
            if p not in kayit[3]:
                del s.samples[p]
        s.fills = kayit[4]
        s.rightmost = kayit[5]        # refine tabandaki gibi karar versin (bahis modunda salvage çökmesini de önler)
        return False
    # taban yanıldı: yeni tepenin çevresini tek sola taramayla tam oku, en yükseğe park
    lo, hi = max(0, bc - st + 1), min(n - 1, bc + st - 1)
    for p in range(hi, lo - 1, -1):
        if p in s.samples:
            continue
        if s.queries >= s.QUERY_LIMIT - 1:
            break
        step = (p > s.current) - (p < s.current)
        if s.reversals + bool(step and s.direction and step != s.direction) >= 7:
            break
        s.measure(p)
    best = max((p for p in s.samples if lo <= p <= hi), key=lambda p: s.samples[p])
    if s.current != best and s.queries < s.QUERY_LIMIT:
        step = (best > s.current) - (best < s.current)
        if s.reversals + bool(step and s.direction and step != s.direction) < 7:
            s.measure(best, force=True)
    return True
'''

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""

def build(src, gbm_src, th, erisim, sayac=False, hucre=None):
    assert src.count(OLD) == 1
    tetik_ifade = (f"_sk_hucre(x) == {tuple(hucre)!r}" if hucre is not None else f"_sk_p(x) > {th!r}")
    if sayac:
        # tetik sayacı: uzatma yok; tetik ateşlerse parkta yerinde 20 ek okuma (başarılı vaka tam 20 kaybeder)
        new = f"""    search = _Search(array_length)
    search.scan()
    x = _sk_feats(search)
    tetik = x is not None and {tetik_ifade}
    search.refine()
    if tetik:
        for _ in range(min(20, search.QUERY_LIMIT - search.queries)):
            search.measure(search.current, force=True)
    return 0
"""
    else:
        new = f"""    search = _Search(array_length)
    search.scan()
    x = _sk_feats(search)
    if x is not None and {tetik_ifade}:
        if _sk_uzat(search, {erisim}):
            return 0
    search.refine()
    return 0
"""
    anchor = "\ndef find_peak(array_length):"
    here = os.path.dirname(os.path.abspath(__file__))
    if hucre is not None:
        block = ("\n\n# ---------------- SK: parmak izi hücresi tetiği ----------------\n" + SK_FEAT + SK_STOP +
                 sk_hucre_kodu(os.path.join(here, "sk_hucre.json")) + SK_EXT)
    else:
        block = "\n\n# ---------------- SK tetik modeli ----------------\n" + gbm_src + SK_FEAT + SK_STOP + SK_EXT
    return src.replace(anchor, block + "\n" + anchor).replace(OLD, new)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("base"); ap.add_argument("gbm"); ap.add_argument("th", type=float); ap.add_argument("out")
    ap.add_argument("--erisim", type=int, default=190, help="sınırlı uzatma menzili; 10000 = bahis (sınırsız) modu")
    ap.add_argument("--sayac", action="store_true", help="tetik sayacı sondası (uzatma yok, tetikte +20 okuma)")
    ap.add_argument("--hucre", default=None, help="parmak izi hücresi 'n,z1,pt3' (ör. 4,7,2); verilirse eşik yok sayılır")
    a = ap.parse_args()
    hucre = tuple(int(v) for v in a.hucre.split(",")) if a.hucre else None
    open(a.out, "w").write(build(open(a.base).read(), open(a.gbm).read(), a.th, a.erisim, a.sayac, hucre))
    if hucre: print("hücre tetiği", hucre)
    print(a.out, "eşik", a.th, "erişim", a.erisim, "sayaç" if a.sayac else "")
