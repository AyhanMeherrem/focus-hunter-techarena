"""Koşullu sayaç sondası üretici (2026-10-15).

  python kod/kalibrasyon/sonda_uret.py TABAN.py MOD CIKTI.py

Taban çözümün find_peak'ine, rafineden SONRA parkta yerinde ek okuma ekler.
Ek okumalar yol ve dönüş eklemez (aynı indeks, yön 0): başarılı her vaka tam k puan kaybeder,
sıfır vakalar etkilenmez, QUERY_LIMIT (199) korunduğu için yeni sıfır oluşmaz.

MOD (k = vaka başına ek okuma):
  sayac  k = 20                                  -> başarılı vaka oranı (v78/v79 sondası)
  konum  k = park // 50          (0..19)        -> public ortalama hedef konumu t̄
  asim   k = min(30, (rightmost - park) // 5)   -> public ortalama aşım (150'de kırpılmış)
  donus  k = 20 eğer dönüş sayısı >= 2          -> public'te ikinci dönüşlü (sol rafine) vaka payı

Okuma: Δ = skor(taban) - skor(sonda) = Σ_başarılı k / N.
Başarılı vakalarda ortalama k = Δ / p, p = başarılı oranı (v80 için 0.975, v78/v79 sondalarından).
"""
import sys

MODES = {
    "sayac": "20",
    "konum": "search.current // 50",
    "asim": "min(30, (search.rightmost - search.current) // 5)",
    "donus": "20 if search.reversals >= 2 else 0",
}

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""


def build(src, mode):
    if mode not in MODES:
        raise SystemExit(f"bilinmeyen mod {mode}; seçenekler: {', '.join(MODES)}")
    if src.count(OLD) != 1:
        raise SystemExit("taban find_peak beklenen biçimde değil (zaten sonda olabilir)")
    new = OLD.replace("    return 0\n", f"""    _sonda(search)
    return 0


def _sonda(search):
    \"\"\"SONDA ({mode}): parkta yerinde k ek okuma; yol, dönüş ve park konumu değişmez.\"\"\"
    k = {MODES[mode]}
    for _ in range(min(k, search.QUERY_LIMIT - search.queries)):
        search.measure(search.current, force=True)
""")
    return src.replace(OLD, new)


if __name__ == "__main__":
    base, mode, out = sys.argv[1:4]
    open(out, "w").write(build(open(base).read(), mode))
    print(f"{out}: {mode} -> k = {MODES[mode]}")
