# v47: rafine nokta budaması (P-gate) ve yaklaşma adımı denemesi

## Platform (önceki tur)
v46a (dolgu eşiği 0.70) = 2250.5; **v46b (0.65) = 2250.7 (en iyi)**. Dolgu kapısında platform/E oranı ≈ 1; eşik eğrisi düzleşti.

## 1. Yaklaşma adımı kapısı (S-gate): kapandı
- **Ne denendi:** yaklaşma rejiminde (tırmanış kenarı, düz zemin, ilk 7 adım) bir kaba adımı ikiye katlamak; arada dolgu yok. `gensg.py` + `scollect.py` ile v46b altında karşı-olgusal etiketler toplandı: tohum 71/72, ~190 bin karar.
- **Sonuç:** olayların %50–72'sinde çift adım tek başına daha iyi, ama ortalama verim **negatif** ve vaka kaybı oranı karar başına %1–2.6:

| Rejim | Verim (ikisi de başarılı) | Kayıp oranı |
|---|---|---|
| tırmanış | −6.4…−7.2 | %1.0 |
| düz zemin | −3.0…−3.6 | %1.7 |
| ilk 7 adım | −3.9…−4.5 | %2.2–2.6 |

- **Neden:** atlanan kaba örnek, kural motorunun istatistiklerini (medyan, σ, doku kontrolleri) besliyor; sonrası zincirleme pahalılaşıyor.
- Platform ağırlıklı model tutulmuş tohumda kayıpsız kazanç bulamadı (seçilen olay %0–2, verim ≈ 0). Bu kural motoruyla yaklaşma adımı neredeyse optimum.

## 2. Rafine nokta budaması (P-gate): yeni kaldıraç
- **Kahin tavanı (v46b):** rafinede yalnızca gerçekten kazanabilecek noktalar okunursa lib3 +19.7, lib2 +16.3, lib8 +30.4, eski kütüphane +58. Okuma 6–27 azalıyor, dönüş 0.2–0.4 azalıyor, kayıp yok.
- **Sertifikalarla denendi:**
  - Komşu açıklığı (her iki komşu en iyinin M altında) ve Lipschitz/Piyavskii üst sınırı.
  - Güvenli eşikte yalnızca vaka başına 0.3–2 nokta budanabiliyor: doku sert, hedef iki düşük okumanın arasında olabiliyor.
- **Olasılıksal kapı:** planlanan her rafine noktası için "gerçek argmax bu mu?" olasılığı.
  - Etiket kesin, çünkü simülasyonda dizi biliniyor; `rdump.py` → tohum 901/902, ~244 bin nokta.
  - Özellikler: en iyiye uzaklık, iki komşunun açığı ve mesafesi, yerel doku σ, yerel eğim, gürültü/yükseklik.
  - P < τ olan noktalar okunmuyor (`genrp.py`, `ppgate`). Kapı kapalıyken davranış v46b ile birebir aynı.

**Sonuçlar (gerçek simülasyon, v46b'ye göre, taze tohum 903/904, 8 kütüphane, 4760 vaka/tohum):**

| Aday | Model | τ | Fark | E | Kayıp | Kayıpların yeri |
|---|---|---|---|---|---|---|
| **v47a** | küçük (120 ağaç, d3) | 0.0007 | +2.1 / +2.8 | +3.7 / +3.4 | 2 / 0 | yalnızca eski sentetik lib (hetero, single_snr4) |
| v47b | büyük (300 ağaç, d4) | 0.0005 | +2.1 / +2.6 | +3.2 / +3.1 | 1 / 0 | eski lib (hetero) |
| — | orta (150, d4) | 0.0005 | +2.3 / +2.1 | +3.3 / +3.2 | 1 / 1 | lib8, lib6, reddedildi |
| — | büyük | 0.001 | +2.5 | +7.9 | 9 | eski lib, lib7, lib8, reddedildi |

v47a, platforma benzeyen kütüphanelerde iki tohumda da kayıpsız: lib2 +3.7/+3.9, lib3 +2.8/+2.8, lib6 +6.0/+5.0, lib8 +9.1/+5.4.

- **Beklenti:** platform ≈ E × 1 → v46b'ye göre +3 civarı.
- **techcheck:** v47a temiz (en yavaş 1.32 s; v46b 1.17 s). v47b'nin büyük modeli tracemalloc altında ~8× yavaşlıyor (ölçümde en yavaş ~2.7 s), bu yüzden v47a önerilir.

## Yeniden üretim
    python3 scollect.py 71 100 s71.npz; python3 strain.py           # S-gate (negatif sonuç)
    python3 rdump.py 901 40 rd901.npz; python3 rdump.py 902 40 rd902.npz
    python3 genrp.py                                                  # büyük model + adaylar
    # küçük model: genrp.feats + GBM(120, d3, lr 0.1) -> gbm_ptgt_s.py; genrp.source('gbm_ptgt_s.py', 0.0007)
    LIBS=orxtpsgh python3 eval42.py 903 40 base46.py aday.py
