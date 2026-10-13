# v53: öğrenilmiş tırmanış dolgusu + istiflenmiş dolgu meta-kapısı

Temel: v51a_kurtarma (platform 2298.3). Harici v46a'nın öğrenilmiş dolgusu (v43a üzerinde 2244 → 2254.7) bizim katmanlara eklendi.

## Fikir
Tırmanış dolgusu kararında artık iki model var:
1. **fill46** (harici): "hedef bu boşlukta mı ya da bir sonrakinde mi?" sorusuna cevap veriyor. 34 özellik, bütçe kullanımına göre artan eşik.
2. **gbm_fill** (bizim F-kapısı): "bu dolgu, sorgularına değer mi, yoksa tepe henüz burada değil mi?" sorusuna cevap veriyor. Atlama modeli, eşik 0.65.

İki yerleşim denendi:
- **A:** fill46 bizim kapının yerine geçiyor.
- **B:** fill46 önerir, bizim kapı veto eder.

B her iki tohumda da A'dan iyi çıktı.

**Meta-kapı (v53b):** B'nin her dolgu fırsatı (fill46 logiti eşiğin 2.0 altına kadar ya da B'nin gerçekten doldurduğu durumlar) karşı-olgusal olarak yeniden oynatıldı (karar çevrildi, gerisi politikaya göre). Toplam 4 tohum, ~124.8 bin olay.
- **Özellikler:** ffeat46 (34) + ffeat (25) + [fill46 logit − eşik, atlama logiti, bütçe, B kararı].
- **Model:** platform ağırlıklı GBM. Verim ×1.6, kayıp ×3, kurtarma ×0.15. 200 ağaç, derinlik 3.
- **Karar:** p > 0.5 ise doldur.
- **Tek adım vekil (tutulan tohumlar, T 0.6):** +160, kâhin +1218, 8 kayıp olayı.

## Sonuçlar (8 kütüphane, 4760 vaka/tohum)

| Aday | Referans | Tohum | Fark | E | Kayıp / Kazanç | R |
|---|---|---|---|---|---|---|
| A (fill46 yerine) | v51a | 1041 / 1042 | +6.2 / +5.4 | +5.5 / +5.2 | 8/11, 5/7 | 1.58 → 1.42 |
| **B = v53a** (fill46 + bizim veto) | v51a | 1041 / 1042 | **+7.2 / +7.2** | **+6.9 / +6.9** | 7/10, 2/5 | 1.58 → 1.42 |
| **S0.5 = v53b** (meta-kapı) | B | 1045 / 1046 | **+3.7 / +4.0** | **+2.7 / +2.6** | **0/3, 0/4** | 1.42 → 1.36 |
| S0.45 | B | 1046 | +4.6 | +2.9 | 0/5 | |
| S0.6 | B | 1045 / 1046 | +3.3 / +3.0 | +3.2 / +3.1 | 1/2, 2/3 | |
| S0.7 | B | 1045 | +2.7 | +3.6 | 6/4 | |

- **Platform benzeri kütüphaneler:**
  - B: lib3 (t) E +8.6/+9.2, lib8 (h) +5.3/+5.8.
  - Meta-kapının kazancı daha çok o/r'de (E +3.7/+5.2). t/h'de ±1 civarında.
- **B eşik sondaları (1043, B'ye göre):**
  - fill46 eşiği ±0.4: −0.6 / −0.1.
  - Veto eşiği 0.55 / 0.75: +0.4 (t/h negatif) / 0.0.
  - Sonuç: eşikler yerel optimumda.

## Beklenti
- **v53a:** v51a'ya göre yerel E +6.9. Yakın-tepe verimi platforma ~1–1.4× taşınıyor, yani tahmini +5…+10.
- **v53b:** yerelde +2.7 daha. Ancak t/h'de nötr olduğu için platform payı belirsiz (0…+4).

**Öneri:** önce v53b (yerelde en iyi, sıfır kayıp), sonra v53a (ayrıştırma).

## techcheck
- v53a: ihlal 0, en yavaş 2.03 s, bellek 293 KB.
- v53b: ihlal 0, en yavaş 2.19 s, bellek 288 KB.

## Dosyalar
- **Çözümler:**
  - `solution_v53a_ogrenilmisdolgu_istif.py` (sha dcfb8a6e6e52eaa3)
  - `solution_v53b_dolgu_metakapi.py` (sha 595034874c77bc9b)
- **Araçlar:**
  - `stcollect.py`: istiflenmiş dolgu karşı-olgusal toplayıcı.
  - `sttrain.py`, `stfit.py`: meta-kapı eğitimi ve vekil.
  - `genst.py`: kaynak üretici.
  - `gbm_stk_L3.py`: model.
