# ---------------- TİP SONDA BLOĞU (kod/sifir/tip/tip_blok.py) ----------------
# Sondalara metin olarak gömülür. Yalnız stdlib; RunMotor dosyanın kendi tanımıdır.
# Puan: 3000 - 200 d - Q - D - 30 R - O ; d > 3, O >= 200, R >= 7, Q >= 200 -> 0.

_TIP_DILIM = [(0, 166), (167, 333), (334, 500), (501, 667), (668, 834), (835, 999)]


def _tip_dilim_no(x):
    for j, (a, b) in enumerate(_TIP_DILIM):
        if a <= x <= b:
            return j
    return len(_TIP_DILIM) - 1


def _tip_h(n, v0):
    """h' = karıştır(n, v0) mod 64. _fp_hash'ten bağımsız sabitler; saf tamsayı."""
    M = 0xFFFFFFFF
    x = (int(v0) * 2246822519 + int(n) * 374761393 + 668265263) & M
    x ^= x >> 15
    x = (x * 2654435761) & M
    x ^= x >> 13
    x = (x * 3266489917) & M
    x ^= x >> 16
    return (x >> 5) % 64


def _tip_h2(n, v0):
    """İkinci, bağımsız parmak izi (mod 64): yalnız çarpışma çözümünde."""
    M = 0xFFFFFFFF
    x = (int(v0) * 3266489917 + int(n) * 2654435761 + 1013904223) & M
    x ^= x >> 16
    x = (x * 2246822519) & M
    x ^= x >> 13
    x = (x * 668265263) & M
    x ^= x >> 15
    return (x >> 9) % 64


def _tip_pref(n, i):
    return (abs(2 * i - (n - 1)), i)


class _TipMotor:
    """Fiziksel motor izci (resmi interactor ile aynı sayım)."""

    def __init__(self, n):
        self.n = n
        self.pos = 0
        self.dir = 0
        self.R = 0
        self.Q = 0
        self.D = 0
        self.rm = 0
        self.vals = {}

    def read(self, x):
        if not 0 <= x < self.n:
            raise ValueError("Invalid motor index.")
        step = (x > self.pos) - (x < self.pos)
        if step and self.dir and step != self.dir:
            self.R += 1
        if step:
            self.dir = step
        self.D += abs(x - self.pos)
        self.pos = x
        self.Q += 1
        if x > self.rm:
            self.rm = x
        v = RunMotor(x)
        self.vals[x] = v
        return v

    def puan(self, t):
        """Hedef t ise şu anki yolun kesin puanı."""
        O = max(0, self.rm - t)
        d = abs(self.pos - t)
        if d > 3 or O >= 200 or self.R >= 7 or self.Q >= 200:
            return 0
        return max(0, 3000 - 200 * d - self.Q - self.D - 30 * self.R - O)


def _tip_sapma(E, pos, yon, R, Q, rm, qmax=199, rmax=6):
    """Parkta tam E maliyet ekleyen okuma planı. Park konumu, en sağ okuma (O) ve d değişmez.
    Dönüş: okunacak konumlar listesi (son eleman pos) ya da None."""
    if E < 0:
        return None
    if E == 0:
        return []
    emax = qmax - Q
    if E <= emax:
        return [pos] * E
    odalar = {1: rm - pos, -1: pos}
    secenek = []
    # tek sapma: s yönüne L git, geri dön, e kadar yerinde okuma
    for s in (1, -1):
        r = (1 if (yon and s != yon) else 0) + 1
        secenek.append(((s, r),))
    # çift sapma: önce s1, sonra s2
    for s1 in (1, -1):
        for s2 in (1, -1):
            r1 = (1 if (yon and s1 != yon) else 0) + 1
            r2 = (1 if s2 == s1 else 0) + 1   # birinci sapmadan dönüş -s1 yönünde biter
            secenek.append(((s1, r1), (s2, r2)))
    for sec in secenek:
        rtop = sum(r for _, r in sec)
        k = len(sec)
        if R + rtop > rmax or Q + 2 * k > qmax:
            continue
        kalan = E - 2 * k - 30 * rtop          # = 2 * ΣL + e
        if kalan < 2 * k:
            continue
        ebound = qmax - Q - 2 * k
        caps = [odalar[s] for s, _ in sec]
        if min(caps) < 1:
            continue
        Ltop = min(sum(caps), kalan // 2)
        e = kalan - 2 * Ltop
        if e > ebound:
            continue
        # Ltop'u sapmalara dağıt (her biri >= 1)
        Ls = [1] * k
        fazla = Ltop - k
        if fazla < 0:
            continue
        for i in range(k):
            ek = min(fazla, caps[i] - 1)
            Ls[i] += ek
            fazla -= ek
        if fazla:
            continue
        plan = []
        for (s, _), L in zip(sec, Ls):
            plan += [pos + s * L, pos]
        plan += [pos] * e
        return plan
    return None


def _tip_sabote(oku, pos, n):
    """Garantili sıfır: 7 dönüş (R >= 7 kuralı hedef nerede olursa olsun 0 verir)."""
    if n < 2:
        return
    x1 = pos + 1 if pos + 1 < n else pos - 1
    for k in range(8):
        oku(x1 if k % 2 == 0 else pos)


def _tip_guvenli(oku, lo, hi, m, n):
    """Çift güvenceli sıfır. [lo, hi] baştan sona okunmuş ve m onun en yüksek değeri olmalı.
    Park pencerenin içine, m'den en az 10 ve kenarlardan en az 4 uzağa yapılır: hedef pencerenin
    içindeyse hedef = m'dir (d >= 10), dışındaysa d >= 4. Üstüne 9 okumalı salınım R >= 7 verir."""
    if n < 2:
        return
    aday = [x for x in range(lo + 4, hi - 4) if abs(x - m) >= 10 and abs(x + 1 - m) >= 10]
    if not aday:
        x = m + 10 if m + 11 < n else max(0, m - 11)
        aday = [x]
    base = aday[len(aday) // 2]
    b2 = base + 1 if base + 1 < n else base - 1
    for k in range(9):
        oku(base if k % 2 == 0 else b2)

def _tip_sapma_t(E, pos, yon, R, Q, rm, n, t, qmax=199, rmax=6):
    """Hedef t biliniyorken parkta tam E maliyet: en çok 3 sapma, sağda O uzatması dahil (O < 200)."""
    if E < 0:
        return None
    if E == 0:
        return []
    if E <= qmax - Q:
        return [pos] * E
    xsag = min(n - 1, t + 199)
    oda = {1: xsag - pos, -1: pos}

    def maliyet(seq):
        p, y, r, rr, c = pos, yon, 0, rm, 0
        for s, L in seq:
            for x in (pos + s * L, pos):
                st = (x > p) - (x < p)
                if st and y and st != y:
                    r += 1
                if st:
                    y = st
                c += abs(x - p) + 1
                p = x
                if x > rr:
                    c += x - rr
                    rr = x
        return c + 30 * r, r

    import itertools
    for k in (1, 2, 3):
        for yonler in itertools.product((1, -1), repeat=k):
            if min(oda[s] for s in yonler) < 1 or Q + 2 * k > qmax:
                continue
            for f in range(k):
                for diger in ("max", "bir"):
                    Ls = [oda[s] if diger == "max" else 1 for s in yonler]
                    Ls[f] = 1
                    c1, r = maliyet(list(zip(yonler, Ls)))
                    if R + r > rmax or c1 > E:
                        continue
                    # maliyet L ile kesin artar: maliyet <= E olan en büyük L (ikili arama)
                    lo_, hi_ = 1, oda[yonler[f]]
                    while lo_ < hi_:
                        md = (lo_ + hi_ + 1) // 2
                        Ls[f] = md
                        if maliyet(list(zip(yonler, Ls)))[0] <= E:
                            lo_ = md
                        else:
                            hi_ = md - 1
                    Ls[f] = lo_
                    seq = list(zip(yonler, Ls))
                    c, r = maliyet(seq)
                    e = E - c
                    if 0 <= e <= qmax - Q - 2 * k:
                        plan = []
                        for s, LL in seq:
                            plan += [pos + s * LL, pos]
                        return plan + [pos] * e
    return None
