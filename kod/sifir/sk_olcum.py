"""Ölçüm sondası (z1k): z1 izole kurtarma sondası + kurtarılan vakanın parmak izini skoruna kodlama.

  python kod/sifir/sk_olcum.py TABAN.py gbm_sk.py sk_u_tablo.json CIKTI.py

z1 ile birebir aynı yol (taban başarılıları sabote, sağa uzatmayla kurtarma). Tek fark: kurtarılan vaka
b'ye düz park etmek yerine, kendi puanının (R_self) tam olarak φ oranını kaybedecek şekilde park eder:
pencere taramasının sonunda X konum sola sapma (yol 2X+1) ve gerekirse b+d'ye park (200d+d).
Platformda:  φ = 1 − S'/S1   (S1 = z1 skoru = 22.2).  N bilinmeden çözülür, hassasiyet ≈ ±0.003.

φ = 0.03 + 0.04·rb + 0.03·v
  rb (0–4): üretim uzatmasının gereken menzili  q = b − (durma anı tepe bölgesi sol ucu)
            0: q ≤ 100   1: 100–130   2: 130–160   3: 160–190   4: > 190 ya da yükselti < marj (sınırlı uzatma bulamaz)
  v (0–1):  durma anındaki SK tetik skorunun yerel yanlış-alarm sırası, log ölçek: u = 10^(−3v)
            (u = yerel başarılı vakaların bu skordan yüksek olan oranı; v=0 → u=1, v=1 → u=0.001)
φ ≈ 0 → kodlama yapılamadı (düz z1 parkı).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kalibrasyon"))
from sk_blok import SK_FEAT, SK_STOP
from sifir_sonda_uret import COMMON

ZK = r'''

def _sk_p(x):
    import math
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_sk(x)))))


class _ZkSearch(_Search):
    """Yol uzunluğunu (D) da sayan arama: davranış tabanla birebir aynı."""
    zk_D = 0

    def measure(self, index, force=False, quiet=False):
        if (force or index not in self.samples) and 0 <= index < self.length and self.queries < self.QUERY_LIMIT:
            self.zk_D += abs(index - self.current)
        return _Search.measure(self, index, force, quiet)


_ZK_LAST = None


def _zk_v(g):
    t = _ZK_U
    if g < t[0]:
        return 0.0
    for k in range(len(t) - 1):
        if t[k] <= g < t[k + 1]:
            return (k + (g - t[k]) / (t[k + 1] - t[k])) / 60.0
    return 1.0


def _zk_kodla(s, zk, b):
    """Kurtarılan vakada: parkı, puanın φ oranı kadar düşecek şekilde yap. Başarırsa True."""
    if zk is None:
        return False
    g, left, bvs, marj = zk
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
    phi = 0.03 + 0.04 * rb + 0.03 * min(1.0, max(0.0, _zk_v(g)))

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
        if Q > s.QUERY_LIMIT or R >= 7:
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
    for d in range(4):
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
    for m in best[1]:
        s.measure(m, force=True)
    global _ZK_LAST
    _ZK_LAST = (phi, rb, g, r_self, best[0])
    return True


def _zk_alt(search, zk):
    """z1 (H1) ile birebir aynı uzatma ve pencere taraması; yalnızca kurtarma parkı kodlanır."""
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
    horizon = 190 - 2 * s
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
    # _zs_sweep_park ile aynı okuma döngüsü
    lo, hi = max(0, bc - s + 1), min(n - 1, bc + s - 1)
    if lo > hi:
        return False
    for p in range(hi, lo - 1, -1):
        if p in search.samples:
            continue
        if search.queries >= search.QUERY_LIMIT - 2:
            break
        step = (p > search.current) - (p < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev >= 6:
            return False
        search.measure(p)
    xs = [p for p in range(lo, hi + 1) if p in search.samples]
    if not xs:
        return False
    b = max(xs, key=lambda p: search.samples[p])
    if search.current != b:
        step = (b > search.current) - (b < search.current)
        rev = bool(step and search.direction and step != search.direction)
        if search.reversals + rev >= 7 or search.queries >= search.QUERY_LIMIT - 1:
            return False
    if search.samples[b] <= bv:
        if search.current != b:
            search.measure(b, force=True)
        return False
    if not _zk_kodla(search, zk, b):
        if search.current != b:
            search.measure(b, force=True)
    return True
'''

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
            zk = (_sk_p(x), left, bvs, marj)
    except Exception:
        zk = None
    search.refine()
    search.QUERY_LIMIT = 199
    P = search.current
    if not _zk_alt(search, zk):
        _zs_sabote(search, P)
    return 0
"""

def build(src, gbm_src, utab):
    assert src.count(OLD) == 1
    anchor = "\ndef find_peak(array_length):"
    block = ("\n\n# ---------------- ÖLÇÜM SONDASI z1k ----------------\n" + gbm_src + SK_FEAT + SK_STOP + COMMON +
             f"\n_ZK_U = {json.dumps(utab)}\n" + ZK)
    return src.replace(anchor, block + "\n" + anchor).replace(OLD, NEW)

if __name__ == "__main__":
    base, gbm, tab, out = sys.argv[1:5]
    open(out, "w").write(build(open(base).read(), open(gbm).read(), json.load(open(tab))))
    print(out)
