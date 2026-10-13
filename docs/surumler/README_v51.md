# v51: kurtarma katmanı (Z2 eşiği + Z1 kurtarma penceresi)

## Platform
**v50a = 2277.2 (+20.5)**: son-nokta kapısı public'te bir Z2 vakasını kurtardı. Öngörü ≈ 0'dı. Public'te düşük kontrastlı, ölü bölgeye giren vaka var.

## 1. Son-nokta kapısı eşiği (v50a'ya göre, tohum 1013/1014)

| Eşik | Fark | Kurtarma | Kayıp |
|---|---|---|---|
| 0.85 | +2.0 / +0.9 | 7 / 3 | 2 / 1 |
| **0.80** | +5.7 / +5.1 | 15 / 12 | 2 / 1 (P_drop, H_far220, X_shoulderR) |
| 0.70 | +8.8 / +10.5 | 25 / 27 | 5 / 4 |

## 2. Z1 kurtarma penceresi (yeni)
- **Karar noktası:** taramayı bitirecek durma anı (kural ya da model).
- **Seçenek:** "kurtarma penceresi" aç. 150 konum boyunca, ya da yeni bir en iyi bulunana kadar, bütün durma kuralları veto edilir.
- **Etiket:** karşı-olgusal (tohum 1021/1022, ~8.900 olay). Pencere 827 vakayı kurtarıyor, 969 vakayı kaybettiriyor; başarılı vakalarda ortalama −400.
- **Model:** 300 ağaç, derinlik 4. Özellikler: pfeat + pfit + konum. Kayıp ×5, eşik 0.9.
- **Taze tohum 1023/1024 (v50a'ya göre):** +4.0 / +3.2, **17 kurtarma, 1 kayıp** (lib8). Verimde değişiklik yok (E 0.0).
  - Kurtarmalar lib3 (3), lib7, lib4, lib2, lib8 ve eski lib'e yayılıyor.
  - lib5 ve lib6'da davranış birebir aynı.

## 3. Birleşik aday
**v51a_kurtarma** = v50a + son-nokta eşiği 0.80 + Z1 kurtarma penceresi.
- Taze tohum 1025, v50a'ya göre: **+16.5, 37 kurtarma, 0 kayıp.**
- Verim değişmiyor, yalnızca sıfır vakalara dokunuyor.
- techcheck temiz (en yavaş 1.28 s).

**v51b_z1kurtarma** = v50a + yalnızca Z1 penceresi; ayrıştırma sondası. techcheck temiz.

## Beklenti
- Kurtarmalar yalnızca platformda o sınıftan vaka varsa puana dönüşüyor (v50a'da +20.5 = 1 vaka).
- Sıfır kayıp kısıtı, private'ta da zararsızlığı korumaya yönelik.

## Yeniden üretim
    python3 z1collect.py 1021 40 z1_1021.npz      # Z1 karşı-olgusal pencere etiketleri
    LIBS=orxtpsgh python3 eval42.py 1025 40 solution_v50a_sonnokta.py solution_v51a_kurtarma.py
