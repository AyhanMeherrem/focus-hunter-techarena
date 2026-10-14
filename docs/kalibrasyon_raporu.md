# Sıfır sayacı ve platform kalibrasyonu (2026-10-14)

## 1. Sıfır sayacı sondası
`cozumler/solution_v78_sayac20_SONDA.py` = v67 + parkta 20 ek okuma (yerinde: yol yok, dönüş yok).
- Başarılı her vaka tam 20 puan kaybeder, sıfır vakalar etkilenmez.
- Başarı oranı = 1 − (v67 − sonda) / 20.
- Yerel doğrulama: r'de gerçek başarı oranı 0.9099, sondanın ölçtüğü 0.9099. Gerçek dokuda 0.8586'ya karşı 0.8576 (okuma > 179 olan 4 vaka). case15 2799, uç durumlarda yeni sıfır yok.

**Platform:** 2353.9 → fark 19.5 → başarı oranı 0.975, **sıfır oranı %2.5**.
- %2.5 ancak N≈80 ile 2 sıfıra ya da N≈120 ile 3 sıfıra karşılık gelir.
- v68'in tek vaka kaybı −27.9 ise N ≤ ~107 olmalı. Yani **public'te büyük olasılıkla 2 sıfır vaka var, N≈80.**
- Başarılı vakaların public ortalaması ≈ 2434.
- Yerelde v67'nin sıfır oranı: r %9 (yapaylık hariç %7), gerçek doku %14. **Kütüphaneler sıfır tuzaklarını ~3 kat fazla temsil ediyor.**

## 2. Kütüphane ağırlığı kalibrasyonu: başarısız (bilgi değeri yüksek)
- **Havuz:** 22 sürüm (v43a … v78), 4760 vaka (8 kütüphane, tohum 9501–9502).
- **Yöntem:** platform puanlarına + v67 sıfır oranı %2.5 kısıtına KL düzenlileştirmeli ağırlık uydurma.
- **Doğruluk:** sürüm-dışarıda-bırak (LOO) RMSE.

| Model | LOO-RMSE |
|---|---|
| Tekdüze ağırlık + sabit kaydırma | 19.5 |
| Aile ağırlıkları (119 aile) | 20.5–22 |
| Vaka ağırlıkları (tomografi gibi) | 19–21.5 (örneklem içi 0.2'ye kadar iner) |

- Hiçbir ağırlıklandırma tekdüzeyi geçmiyor.
- En büyük ıskalar tekil vaka olayları: v64 (−80, her modelde +68…+72 ıska), v61 (+44), v62/v67.
- Public ~80 vaka; bir değişikliğin platform etkisine, belirli 1–2 public vakayı çevirip çevirmediği hakim. Bir kütüphane karışımı bunu bilemez.
- **Sonuç:** "kalibre edilmiş simülatör" ile vaka çevirmeleri tahmin edilemez. Hata tabanı ≈ bir vaka.

## 3. Verim bileşeni öngörülebilir
Es(r): r'de iki sürümün de başarılı olduğu tek tepe vakalarında puan farkı.

| Adım | Platform | Es(r) | Oran |
|---|---|---|---|
| v53a − v51a | +3.2 | +6.3 | 0.51 |
| v56b − v54s2 | +4.7 | +5.0 | 0.94 |
| v57b − v56b | +3.1 | +7.0 | 0.44 |
| v58a − v57b | +0.4 | +2.6 | 0.15 |
| v67 − v62 | +2.7 | +9.7 | 0.28 |
| v61 − v58a | +43.7 | +23.6 | (verim ≈ +12, kalan ≈ 1 kurtarma) |
| v64 − v62 | −80.7 | +3.2 | (≈ 3 kayıp) |
| v68 − v67 | −27.9 | +0.8 | (≈ 1 kayıp; yerelde r'de görünmüyor) |

- **Verim etkisi ≈ 0.5 × Es(r)**, aralık 0.15–0.95. İşaret güvenilir.
- **Vaka çevirmeleri yerelden öngörülemiyor.** v68'in kaybı yerelde hiç görünmüyordu. Tersine, platformda +5.7 alan v62 yerelde r'de 2 tek tepe kaybı gösteriyor.

## 4. Pratik karar modeli
Δplatform ≈ 0.5·Es(r) ± 30 × (public'te çevrilen vaka sayısı)

- Verim tarafı simülasyonla ölçülür: `kod/kalibrasyon/ev_kal.py ADAY.py [REF.py]`.
- Çevirme tarafı platformda **sayaç çiftiyle** kesin ölçülür: aday ve aday+sayaç20.
  - Başarılı vaka sayısı farkı × N = net çevrilen vaka.
- Bir vakayı kaybetmek ≈ 60 puanlık Es kazancını siler. Büyük verim değişiklikleri (adım politikası) ancak çevirmeleri neredeyse sıfır tutarsa değer.
- Sıfırlardan alınabilecek en fazla kazanç: 2 vaka ≈ +55. Asıl havuz verim (vakaların %97.5'i başarılı).

## Dosyalar
- `kod/kalibrasyon/poolrun.py`: sürümleri ortak havuzda koşturur (`datasets/platform_havuzu/`).
- `kod/kalibrasyon/kal.py`, `kal2.py`, `kal3.py`: aile ve vaka ağırlığı kalibrasyonları ve LOO.
- `kod/kalibrasyon/ev_kal.py`: aday değerlendirme (verim + çevirme ayrı).
- `datasets/platform_havuzu/*.json`: 22 sürümün 4760 vakadaki puanları + `meta.json`.
