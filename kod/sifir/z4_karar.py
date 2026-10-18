"""z4 sonuçlarını çöz (2026-10-16).

  python kod/sifir/z4_karar.py S4 [S_A2 S_B2]

S4: düz z4 (solution_v80z4_birlesik_SONDA.py) skoru. ~0 → kalan sıfır z4'ün yakaladığı tiplerde değil.
S4 > 0 → kalan sıfır kurtarıldı; puanı ≈ S4 × N (N ≈ 80).
S_A2/S_B2: parmak izi sondaları. φ = 1 − S/S4, kod = round((φ − 0.03) / 0.01), h = 33·kod_A2 + kod_B2.
Skorlar 0.1'e yuvarlandığı için her kod için beklenen skor aralığı da basılır (komşu kodlarla karışma kontrolü).
"""
import sys
S4 = float(sys.argv[1])
if S4 < 0.05:
    print("z4 ≈ 0: kalan sıfır z4'ün yakaladığı tiplerde (sağda ikiz/eşit tepe, son şans aşım kesmesi) değil.")
    sys.exit()
print(f"z4 = {S4}: kalan sıfır KURTARILDI. Puanı ≈ {S4:.1f} × N ≈ {S4 * 80:.0f} (N = 80).")
if len(sys.argv) < 4:
    print("Parmak izi için A2/B2 skorları gerekli."); sys.exit()
kods = []
for ad, S in (("A2", float(sys.argv[2])), ("B2", float(sys.argv[3]))):
    phi = 1 - S / S4
    if phi < 0.015:
        print(f"{ad}: φ = {phi:.4f} ≈ 0 → kodlanamadı (park pencere kenarında). Başka yol gerekir."); sys.exit()
    k = round((phi - 0.03) / 0.01)
    # yuvarlama aralığı: S4 ±0.05 ve S ±0.05
    lo = 1 - (S + 0.05) / (S4 - 0.05); hi = 1 - (S - 0.05) / (S4 + 0.05)
    ks = sorted({round((p - 0.03) / 0.01) for p in (lo, hi, phi)})
    uyar = "" if len(ks) == 1 else f"  ⚠ yuvarlama aralığı {lo:.4f}–{hi:.4f} birden çok kod kapsıyor: {ks}"
    sapma = abs(phi - (0.03 + 0.01 * k))
    if sapma > 0.004 + (hi - lo) / 2:
        uyar += f"  ⚠ φ kod ızgarasından uzak (sapma {sapma:.4f})"
    print(f"{ad}: φ = {phi:.4f} → kod {k}{uyar}")
    kods.append(k)
h = 33 * kods[0] + kods[1]
print(f"\nKalan sıfırın parmak izi h = 33·{kods[0]} + {kods[1]} = {h}")
print(f"Sıradaki: sayaç (h = {h}) → 2400.5 dönmeli; sonra üretim (v82 + h = {h} için z4 yolu).")
