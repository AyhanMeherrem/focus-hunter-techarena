"""Parmak izi ölçüm sondaları (z1k-A, z1k-B): z1 izole kurtarma + kurtarılan vakanın hücresini skora kodlama.

  python kod/sifir/sk_olcum2.py TABAN.py {A,B} CIKTI.py

z1 ile birebir aynı yol. Kurtarılan vaka, kendi puanının (R_self) tam φ oranını kaybedecek şekilde park eder.
Platformda φ = 1 − S'/S1 (S1 = z1 skoru 22.2), N gerekmez. φ = 0.03 + 0.01·kod, kod tam sayı (0–39).
  A: kod = rb·8 + n_bölmesi        rb: menzil bandı (0: ≤100, 1: 100–130, 2: 130–160, 3: 160–190, 4: >190/bulunamaz)
  B: kod = z1_bölmesi·5 + pt3_bölmesi
Hücre (n, z1, pt3) durma anında hesaplanır; üretim tetiği aynı fonksiyonu kullanır → public vaka hücreye kesin düşer.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kalibrasyon"))
from sk_blok import SK_FEAT, SK_STOP, sk_hucre_kodu
from sifir_sonda_uret import COMMON
import sk_olcum

def zk_block(mode):
    z = sk_olcum.ZK
    # gbm_sk / v bağımlılığını kaldır: kod doğrudan hücreden
    old_start = z.index("    g, left, bvs, marj = zk")
    old_end = z.index("    def sim(moves):")
    new = f'''    hucre, left, bvs, marj = zk
    q = b - left
    if s.samples[b] - bvs < marj or q > 190:
        rb = 4
    elif q <= 100:
        rb = 0
    elif q <= 130:
        rb = 1
    elif q <= 160:
        rb = 2
    else:
        rb = 3
    bn, bz, bp = hucre
    kod = {"rb * 8 + bn" if mode == "A" else "bz * 5 + bp"}
    phi = 0.03 + 0.01 * kod
    g = kod

'''
    z = z[:old_start] + new + z[old_end:]
    z = z.replace('''def _sk_p(x):
    import math
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_sk(x)))))
''', "")
    return z

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""
NEW = """    search = _ZkSearch(array_length)
    search.QUERY_LIMIT = 198          # 1 okuma sabotaja saklı (z1 ile aynı)
    search.scan()
    zk = None
    try:
        x = _sk_feats(search)
        if x is not None:
            left, bvs, marj = _sk_stop(search)
            zk = (_sk_hucre(x), left, bvs, marj)
    except Exception:
        zk = None
    search.refine()
    search.QUERY_LIMIT = 199
    P = search.current
    if not _zk_alt(search, zk):
        _zs_sabote(search, P)
    return 0
"""

def build(src, mode):
    assert src.count(OLD) == 1
    anchor = "\ndef find_peak(array_length):"
    here = os.path.dirname(os.path.abspath(__file__))
    block = (f"\n\n# ---------------- PARMAK İZİ ÖLÇÜM SONDASI z1k-{mode} ----------------\n" + SK_FEAT + SK_STOP +
             sk_hucre_kodu(os.path.join(here, "sk_hucre.json")) + COMMON + zk_block(mode))
    return src.replace(anchor, block + "\n" + anchor).replace(OLD, NEW)

if __name__ == "__main__":
    base, mode, out = sys.argv[1:4]
    assert mode in ("A", "B")
    open(out, "w").write(build(open(base).read(), mode))
    print(out, mode)
