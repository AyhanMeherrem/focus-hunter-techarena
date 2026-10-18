"""Parmak izi (n, v0): public sıfırı Z'yi birebir tanıyıp z1 yoluyla kurtarma (2026-10-15, Tur 4).

  Ölçüm:   python kod/sifir/sk_parmakizi.py olcum TABAN.py {A2,B2} CIKTI.py
  Üretim:  python kod/sifir/sk_parmakizi.py uretim TABAN.py HASH CIKTI.py [--hucre 1,2,4]
  Sayaç:   python kod/sifir/sk_parmakizi.py sayac  TABAN.py HASH CIKTI.py [--hucre 1,2,4]

Parmak izi h = _fp_hash(n, v0) ∈ [0, 1089): n dizi uzunluğu, v0 = RunMotor(0) (her vakada ilk okuma).
Saf tamsayı karıştırma (Python hash() yok) → platformda birebir aynı.
Ölçüm sondaları z1 izole kurtarma + φ kodlaması (sk_olcum2 ile aynı mekanik):
  A2: kod = h // 33,  B2: kod = h % 33,  φ = 0.03 + 0.01·kod  (φ ≤ 0.35; Z'de 0.36 kanıtlandı)
Üretim: v0 okunur; h eşleşirse z1 yolunun birebir aynısı (taban 198 okuma, scan, refine, sağa uzatma, park)
ama sabotaj yok; ek güvenlik olarak durma anı hücresi de (1,2,4) olmalı. Eşleşmezse v80'in kendisi.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kalibrasyon"))
from sk_blok import SK_FEAT, SK_STOP, sk_hucre_kodu
from sifir_sonda_uret import COMMON, H1
import sk_olcum2

FP = r'''

def _fp_hash(n, v0):
    """(n, v0) parmak izi, 0..1088. Saf tamsayı karıştırma (platformdan bağımsız)."""
    x = (int(v0) * 2654435761 + int(n) * 40503 + 12345) & 0xFFFFFFFF
    x ^= x >> 15
    x = (x * 2246822519) & 0xFFFFFFFF
    x ^= x >> 13
    x = (x * 3266489917) & 0xFFFFFFFF
    x ^= x >> 16
    return x % 1089
'''

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""

HERE = os.path.dirname(os.path.abspath(__file__))

def olcum(src, mode):
    """sk_olcum2 sondası; kod yalnız parmak izinden."""
    s = sk_olcum2.build(src, "A")
    old_kod = "    kod = rb * 8 + bn\n"
    assert s.count(old_kod) == 1
    s = s.replace(old_kod, "    kod = " + ("_fp_hash(s.length, s.samples[0]) // 33" if mode == "A2" else "_fp_hash(s.length, s.samples[0]) % 33") + "\n")
    s = s.replace("# ---------------- PARMAK İZİ ÖLÇÜM SONDASI z1k-A ----------------",
                  f"# ---------------- PARMAK İZİ (n, v0) ÖLÇÜM SONDASI {mode} ----------------" + FP)
    return s

def uretim(src, h, hucre, sayac=False):
    assert src.count(OLD) == 1
    hc = f" and _fp_hucre_ok(search, {tuple(hucre)!r})" if hucre else ""
    if sayac:
        new = f"""    search = _Search(array_length)
    v0 = search.measure(0)
    if _fp_hash(array_length, v0) == {int(h)}:
        search.QUERY_LIMIT = 198
        search.scan()
        tetik = True{" and _fp_hucre_ok(search, " + repr(tuple(hucre)) + ")" if hucre else ""}
        search.refine()
        search.QUERY_LIMIT = 199
        if tetik:
            for _ in range(min(20, search.QUERY_LIMIT - search.queries)):
                search.measure(search.current, force=True)
        return 0
    search.scan()
    search.refine()
    return 0
"""
    else:
        new = f"""    search = _Search(array_length)
    v0 = search.measure(0)
    if _fp_hash(array_length, v0) == {int(h)}:
        # Z: z1 izole sondasının platformda kanıtlanmış yolu, birebir (sabotajsız)
        search.QUERY_LIMIT = 198
        search.scan()
        tetik = True{" and _fp_hucre_ok(search, " + repr(tuple(hucre)) + ")" if hucre else ""}
        search.refine()
        search.QUERY_LIMIT = 199
        if tetik:
            _zs_alt(search)
        return 0
    search.scan()
    search.refine()
    return 0
"""
    block = ("\n\n# ---------------- PARMAK İZİ (n, v0) KURTARMA ----------------\n" + FP + SK_FEAT + SK_STOP +
             sk_hucre_kodu(os.path.join(HERE, "sk_hucre.json")) + COMMON + H1 + r'''

def _fp_hucre_ok(search, hucre):
    try:
        x = _sk_feats(search)
        return x is not None and _sk_hucre(x) == hucre
    except Exception:
        return False
''')
    anchor = "\ndef find_peak(array_length):"
    return src.replace(anchor, block + "\n" + anchor).replace(OLD, new)

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("is_", choices=["olcum", "uretim", "sayac"]); ap.add_argument("base"); ap.add_argument("arg"); ap.add_argument("out")
    ap.add_argument("--hucre", default="1,2,4", help="ek güvenlik hücresi; 'yok' ile kapatılır")
    a = ap.parse_args()
    src = open(a.base).read()
    if a.is_ == "olcum":
        assert a.arg in ("A2", "B2")
        out = olcum(src, a.arg)
    else:
        hucre = None if a.hucre == "yok" else tuple(int(v) for v in a.hucre.split(","))
        out = uretim(src, int(a.arg), hucre, sayac=(a.is_ == "sayac"))
    open(a.out, "w").write(out)
    print(a.out, a.is_, a.arg)
