# v57: tepe-sonrası durma uzmanı (aşım kaldıracı)

Temel: **v56b = 2317.8** (en iyi). Kalibrasyon: platform farkı ≈ 0.45 × E (8 kütüphane) + 25 × (public'te net vaka çevirme).

## 1. Okuma ayrışımı (v56b, başarılı vakalar)
- Q = 76.6.
- Yaklaşma: 44.7 okuma (tırmanış 11.2, düz zemin 8.7, dolgu 7.0, başlangıç 6.6, anlamsız bölge 4.4, max adım 4.0).
- Tepe çevresi: rafine 14.2, dolgu 7.6.

## 2. Adım politikası sondaları (yeniden eğitimsiz, tohum 4201)

| Değişiklik | E | Kayıp / kurtarma |
|---|---|---|
| Başlangıç adımı → base_step | −0.4 | 78 / 89 |
| Anlamsız bölge → max adım | −0.5 | 29 / 44 |
| Çok düz zeminde 3×max adım | −1.9 | 62 / 53 |

Verim kazancı yok, yalnızca vaka karışması: kapılar dağılım dışına çıkıyor. **Bu kaldıraç, kapı yığınının yeni adım politikasıyla yeniden eğitilmesini gerektiriyor;** pahalı, arka plan projesi olarak ayrıldı.

## 3. Tepe-sonrası durma uzmanı
- **Karar noktası:** en iyinin ardından her tarama adımı (d ≥ 2, log-baskınlık ≥ 0.4, kurtarma penceresi kapalı).
- **Soru:** "Şimdi durmak, v56b politikasına devam etmekten iyi mi?"
- **Veri:** 10 tohum, ~166 bin olay. Vaka başına rastgele 4 adım, zorla durdurularak yeniden oynatıldı.
- **Ağırlıklar:** verim ×1, kayıp ×5, kurtarma ×0.3, t/h ×2.
- **Özellikler:** pfeat + pfit + 5 model logiti + algı zinciri + konum = 46.
- **Tutulan tohumlarda:** kayıp-AUC 0.79.
- Durma isteği yine Z1 bant kapısından geçiyor.

## 4. Sonuçlar (v56b'ye göre, tohum 4401 / 4402)

| Eşik | Hepsi fark | E | Kayıp / kurtarma | t fark | h fark (E) | O |
|---|---|---|---|---|---|---|
| 0.95 | +0.6 / +0.4 | +0.6 / +0.4 | 0/0, 0/0 | 0.0 | +0.6 | −0.2 |
| 0.9 | +2.2 / +1.3 | +1.3 / +1.1 | 0/2, 0/1 | +0.1 | +1.4 | −0.3 |
| **0.8 (v57a)** | +4.0 / +3.7 | +2.7 / +2.5 | 1/4, 1/5 | +3.4 | +4.5 (E +7.7) | −0.8 |
| **0.7 (v57b)** | +6.5 / +6.7 | +4.1 / +3.7 | 3/9, 3/11 | +5.4 / +4.0 | +18.6 / −7.1 (E +10…+12) | −1.0 |
| 0.6 | +8.3 / +7.7 | +6.1 / +5.7 | 4/10, 6/13 | +6.3 / +5.0 | +19.4 / −5.6 | −1.7 |

- Kazanç en çok h'de (platform imzası kütüphane): E +8…+13.
- Kalan kayıplar çok tepeli ailelerde (fgbg_deep_near_2nd, R_2nd_lower_near) ve bir H_far160 vakasında.
- Kurtarmalar çoğunlukla tek tepeli aşım vakaları.

## 5. Beklenti (kalibrasyonla)
- **v57a:** ≈ +1…+2, artı public'te bir kurtarma olursa +25.
- **v57b:** ≈ +2…+3, ama vaka kaybı riski biraz daha yüksek.
- **Yorum:** aşım büyük ölçüde bilgi sınırında. Tepeyi doğrulamak için tepe genişliği kadar ilerlemek gerekiyor; uzman bu sınırın yalnızca küçük bir kısmını geri alıyor.

## techcheck
- v57a / v57b: ihlal 0, en fazla 199 okuma, bellek 297 KB.
- En yavaş vaka 3.26 s (tracemalloc altında). Uzman her tepe-sonrası adımda çalıştığı için v56b'den (1.6 s) yavaş, ama 10 s sınırının çok altında.

## Dosyalar
- `solution_v57a_tepesonrasi80.py` (sha e2cde9beacf9dc7e)
- `solution_v57b_tepesonrasi70.py` (sha 6eeb863602ef0b98)
- Araçlar:
  - `gen57.py`: kaynak üretici.
  - `sxcollect.py`: karşı-olgusal toplayıcı.
  - `sxtrain.py`, `sxfit.py`: eğitim.
- Model: `gbm_sx_L5.py`.
