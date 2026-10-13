# v56: algı zinciri + erken durma uzmanı

Temel: **v54s2 = 2313.1** (en iyi). Amaç: aşım cezasını (başarılı vakada açığın ~%55'i) vaka kaybettirmeden kısmak.

## Mimari
1. **Algı zinciri (`perc`, 12 sayı):**
   - Normalleştirme: sağlam taban, arka plan ölçeği (MAD), tepe yakınında ikinci farklardan yerel gürültü.
   - Heteroskedastisite: yerel / genel gürültü oranı.
   - Tek tepe şablonu: log-Gauss fitinin merkezi ve genişliği; sağ kanattaki artıklar σ biriminde (en büyük ve son).
   - Sıralı kanıt: pozitif artıkların CUSUM'u ve son 5 örneğin eğim t-istatistiği.
   - İkinci tepe yapısı: vadiden sonraki en yüksek tümseğin belirginliği (h ve σ biriminde) ve tepe genişliği cinsinden uzaklığı.
2. **Erken durma uzmanı (`esgate`):**
   - Gevşetilmiş kural: astop > 0.5 ve log-baskınlık ≥ 0.8. v54s2'nin kuralı 0.9 / 0.4 idi.
   - Kural tetiklenince bir veto modeli karar veriyor.
   - **Eğitim verisi:** her olay için "şimdi dur" ile "buradan sonra katı v54s2 politikası" karşı-olgusal olarak oynatıldı. 16 tohum, ~43 bin olay.
   - **Ağırlıklar:** verim ×1, durma vakayı kaybettirirse ×5, kurtarırsa ×0.3. t ve h kütüphaneleri ×2.
   - **Model:** 300 ağaç, derinlik 3; 44 özellik (pfeat + pfit + logitler + algı + konum).
3. Erken durma isteği yine Z1 kapısından geçiyor; uzak tepe ihtimali varsa sınırlı pencere açılıyor.

## Hipotez testleri

| Hipotez | Sonuç |
|---|---|
| Arkadaşın F2b'si (sabit TA 0.6, baskınlık 1.2) | E +18, ama tohum başına 32–50 kayıp. Çoğu "yakında ikinci tepe" aileleri. |
| Algı zinciri vetoyu iyileştirir mi? | Evet. Kayıp-AUC 0.706 → 0.753 (LOSS 5) ve 0.685 → 0.733 (LOSS 10). Aynı eşikte daha çok verim ve daha az kayıp. Taze tohumda algılı T0.9: t +6.2 / h +5.6; algısız T0.9: t +3.3. |
| Kütüphane-dışı genelleme (LOLO) | Algı 8/8 kütüphanede AUC'yi artırıyor (+0.01…+0.11). Ancak h hiç görülmezse h'de vaka kaybı oluyor; h eğitimde kalmalı. |
| 2. tur: 16 tohum + t/h ×2 ağırlık | 1. tura göre kayıplar belirgin azaldı (tohum 4103: 4 → 0), verim biraz düştü. |
| Rejime bağlı rafine yarıçapı (`rad_ok`: yerel σ/h < 0.02 ve yerel/genel σ < 1.5) | +0.5…+0.6, ama 4104'te bir hetero kaybı. Kazanç küçük olduğu için **alınmadı**. |
| Arkadaşın sabit yarıçap / P 0.0008 / marj 0.005 ayarları | Her biri farklı bir rejimde vaka kaybettiriyor (hetero, G, H_broad80). **Alınmadı.** |
| "Eğim hâlâ yükseliyor" güvenlik kuralı | t çok tepe kayıplarını 4'ten 3'e indiriyor; bilgi sınırlı, **alınmadı**. |

## Sonuçlar (v54s2'ye göre, taze tohumlar; 4103/4104'te varyant rad_ok'lu)

| Aday | Tohum | Hepsi fark | E | Kayıp / kurtarma | t fark (kayıp) | h fark | kal2 |
|---|---|---|---|---|---|---|---|
| **v56a (T 0.8)** | 4103* | +12.0 | +7.9 | 0 / 13 | +4.4 (0) | +1.9 | +14.5 |
| | 4104* | +9.5 | +8.0 | 3 / 10 | +4.7 (0) | +2.0 | +7.1 |
| | 4105 | +7.8 | +7.5 | 3 / 7 | −2.2 (2) | +12.3 | +7.7 |
| | 4106 | +9.6 | +8.1 | 1 / 8 | +4.3 (0) | +11.1 | +10.1 |
| **v56b (T 0.7)** | 4105 | +10.6 | +10.4 | 5 / 10 | −4.0 (3) | +13.3 | +6.1 |
| | 4106 | +12.7 | +10.5 | 4 / 14 | +0.1 (2) | +12.2 | +10.6 |
| T 0.85 (yedek) | 4105 / 4106 | +6.9 / +8.0 | +6.3 / +6.7 | 2/6, 1/7 | 0.0 (1) / +3.6 (0) | +11.9 / +10.5 | +6.6 / +8.1 |

- Aşım O ≈ 47 → 45 (v56a), 47 → 44 (v56b).
- Erken durma Z2 türü sıfırları da kurtarıyor: kurtarmalar tek tepeli.
- Kalan kayıplar çoğunlukla T_2nd_higher_near (yakında daha yüksek ikinci tepe). Durma anında ikinci tepe henüz örneklenmemiş; bilgi sınırı.

## Platform beklentisi
- **v56a:** t'de E ≈ +4.5, h'de +3…+6. Tepe yakını verim ~1× taşınıyor. Beklenen ≈ **+4…+8**. Kayıp riski t vakalarının ~%0.07'si, yani 100 vakada ≈ 0.05 vaka.
- **v56b:** E daha yüksek (+10) ama t kayıpları ~%0.4. Public'te ≈ +2…+10, bir vaka kaybederse ≈ −15.

**Gönderim önerisi:**
1. Önce v56a.
2. v56a ≥ +3 ise v56b'yi dene: bu, erken durmanın platformdaki kayıp hassasiyetini ölçer.
3. v56a negatifse erken durma ekseni platformda taşınmıyor demektir; T 0.85 yedeği ya da v54s2'de kalınır.

## techcheck
- v56a: ihlal 0, en fazla 199 okuma, en yavaş 1.57 s, bellek 297 KB, case15 sabit min 1819.
- v56b: ihlal 0, en yavaş 1.63 s, bellek 297 KB.

## Dosyalar
- `solution_v56a_erkendurma_algi80.py` (sha 5aeec31ae0ae6e06)
- `solution_v56b_erkendurma_algi70.py` (sha a37d340afa680d4e)
- Araçlar:
  - `gen56.py`: algı zinciri, esgate, kaynak üretici.
  - `escollect.py`: karşı-olgusal toplayıcı.
  - `estrain.py`, `es2fit.py`, `es2val.py`: eğitim ve vekil.
  - `eslolo.py`: kütüphane-dışı doğrulama.
- Model: `gbm_es2_L5w2.py`.
