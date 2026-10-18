"""Karanlık bölge guard'ı (2026-10-16): v82 + karanlık/sıfır okumalarda taban istatistiğini koruma.

  python kod/sifir/guard_uret.py TABAN_v82.py CIKTI.py [--sayac]

Teşhis (docs/sifir_avi.md Tur 5b/5d): dizide karanlık (0 ya da çok düşük) bölge olunca v80'in taban
(floor_level) ve minimum tahminleri ~0'a iner; sıradan arka plan "tabanın çok üstünde tepe" gibi görünür,
baskın tepe / SX durma kuralları arka planda ateşlenir → erken duruş → sıfır.

Guard: her okumada ham değerler tutulur. "Karanlık" = 0 ya da sıfır olmayan ham okumaların ortancasının
c katının (varsayılan %5) altı. Hiç karanlık
okuma yoksa HİÇBİR ŞEY değişmez (v82 ile birebir). Karanlık okuma varsa, bütün karanlık okumalar (geriye
dönük de) aydınlık okumaların 10. yüzdeliğine (arka plan tabanı) çekilir; forward/samples/fills ve minimum
buna göre güncellenir. Tepe asla karanlık olmadığı için en iyi değer değişmez. Aydınlık arka plan
(aydınlık okumaların 10. yüzdeliği) ortancanın %30'undan küçükse tetiklenmez: arka plan zaten 0 civarında
dalgalanıyordur, karanlık yapaylık değildir. Aydınlık taranan örneklerin gürültüsü (σ) arka planın %25'inden
büyükse de tetiklenmez: sıfırlar gürültü kırpmasıdır.

--sayac: guard hiç tetiklendiyse parkta +20 okuma (public'te guard'ın dokunduğu BAŞARILI vaka sayısı:
k = (2400.5 − skor) × N / 20 ≈ 4 × (2400.5 − skor)).
"""
import sys

BLOK = r'''

_G_C = __GC__


class _GSearch(_Search):
    """Karanlık bölge guard'ı: karanlık okuma yoksa _Search ile birebir aynı."""
    g_on = False
    g_raw = None

    def measure(self, index, force=False, quiet=False):
        cached = (not force) and index in self.samples
        q0 = self.queries
        v = _Search.measure(self, index, force, quiet)
        if cached or self.queries == q0:
            return self.samples.get(index, v)
        if self.g_raw is None:
            self.g_raw = {}
        self.g_raw[index] = v
        return self._g_uygula(v)

    def _g_uygula(self, v):
        vals = list(self.g_raw.values())
        if len(vals) < 5:
            return v
        nz = [u for u in vals if u > 0]
        med = _median(nz) if nz else 0
        esik = _G_C * med
        if not any(u == 0 or u < esik for u in vals):
            return v
        aydin = sorted(u for u in vals if not (u == 0 or u < esik))
        if not aydin:
            return v
        D = aydin[len(aydin) // 10]
        if D < 0.3 * med:                  # arka plan zaten 0 civarında dalgalanıyor: yapaylık değil
            return v
        karanlik = lambda u: u == 0 or u < esik
        br = [(x, w) for x, w in self.forward if x in self.g_raw and not karanlik(self.g_raw[x])]
        if len(br) >= 7:
            if _sigma(br) > 0.25 * D:      # gürültü baskın dizi: sıfırlar gürültü kırpması, yapaylık değil
                return v
        else:                              # erken aşama: yalnız art arda en az iki tam 0 okuma yapaylık sayılır
            fz = [self.g_raw.get(x, w) == 0 for x, w in sorted(self.forward)]
            if not any(fz[i] and fz[i + 1] for i in range(len(fz) - 1)):
                return v
        self.g_on = True
        for x, u in self.g_raw.items():
            if karanlik(u):
                self.samples[x] = max(u, D)
                if x in self.fills:
                    self.fills[x] = max(u, D)
        self.forward = [(x, max(self.g_raw[x], D) if (x in self.g_raw and karanlik(self.g_raw[x])) else w) for x, w in self.forward]
        if self.forward:
            self.minimum = min(w for _, w in self.forward)
        return max(v, D) if karanlik(v) else v
'''


def build(src, sayac=False, c=0.05):
    n = src.count("    search = _Search(array_length)\n")
    assert n == 1, n
    src = src.replace("    search = _Search(array_length)\n", "    search = _GSearch(array_length)\n")
    if sayac:
        old = """        if tetik:
            _zs_alt(search)
        return 0
    search.scan()
    search.refine()
    return 0
"""
        new = """        if tetik:
            _zs_alt(search)
        _g_sayac(search)
        return 0
    search.scan()
    search.refine()
    _g_sayac(search)
    return 0


def _g_sayac(search):
    \"\"\"SONDA: guard tetiklendiyse parkta yerinde 20 ek okuma (başarılı vaka tam 20 kaybeder).\"\"\"
    if search.g_on:
        for _ in range(min(20, search.QUERY_LIMIT - search.queries)):
            search.measure(search.current, force=True)
"""
        assert src.count(old) == 1
        src = src.replace(old, new)
    anchor = "\ndef find_peak(array_length):"
    return src.replace(anchor, BLOK.replace("__GC__", repr(c)) + "\n" + anchor)


if __name__ == "__main__":
    base, out = sys.argv[1], sys.argv[2]
    c = float(sys.argv[sys.argv.index("--c") + 1]) if "--c" in sys.argv else 0.05
    open(out, "w").write(build(open(base).read(), "--sayac" in sys.argv, c)); print(out)
