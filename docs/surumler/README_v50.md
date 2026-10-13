# v50: sıfır vaka sayımı, son-nokta (deadline) kurtarması ve hiperparametre rejimi

## 1. Sıfır vaka sayımı (v49a; tohum 1001; 8 kütüphane; 7440 vaka; 1327 sıfır)

| Kategori | Tanım | Adet | Karakter |
|---|---|---|---|
| Z1 erken durma | tarama hedefe varmadan durdu | 813 | ikinci/uzak daha yüksek tepe ailesi (T_2nd_*, R_2nd_*, lib6, lib8, X_bumps); hedef medyan 133 konum ileride; SNR yüksek |
| Z2 aşım | hedefin ≥200 ötesine gidildi | 478 | düşük kontrast (rel medyan 0.65), hedef erken (konum medyan 0.23), %79'u dizinin sonuna kadar tarıyor |
| Z3 yanlış tepe | geçildi, ama uzak bir tepeye park edildi | 30 | nadir |
| Z4 yakın ıska | d 4–10 | 6 | nadir |
| Z5 bütçe | Q ≥ 200 ya da R ≥ 7 | 0 | yok |

## 2. Hipotezler ve sonuçları

| # | Hipotez | Mekanizma | Sonuç |
|---|---|---|---|
| H1 | Z2'nin büyük kısmı, en iyi noktanın ~185 gerisine gelindiğinde durulsa kurtulur | son-nokta kararı | Sabit kural felaket (−550…−650; 1000+ kayıp). Yaklaşmada "en iyi" henüz zemin gürültüsü olduğu için mesafe yanıltıcı. **Öğrenilmiş kapı: başarılı (aşağıda).** |
| H2 | Z1, budanan vetolardan doğuyor | veto budama eşiği (TL) | Kaldıraç zaten biliniyor: TL 0.7 sigortası (private karışım tablosu). Final haftasına bırakıldı. |
| H3 | Z1 için ileri sonda (durduktan sonra uzağa birkaç okuma) | — | Her vakaya O + 2·O maliyeti getirir; yalnızca vetonun zaten yaptığı durumlarda anlamlı. Kurulmadı. |
| H4 | Z3/Z4 rafine ıskaları | — | Toplam 36 vaka; tavan küçük. |

## 3. Son-nokta kapısı (v50a)
- **Karar noktası:** tarama, o anki en iyinin 185 konum ötesine vardığında (her en iyi için bir kez). Seçenekler: şimdi dur (rafine + park) ya da devam et (v49a).
- **Etiket:** karşı-olgusal yeniden oynatma (tohum 1011/1012; 6249 olay). Durmak 757 vakayı kurtarıyor, 4583 vakayı kaybettiriyor. Ayrımı model yapmalı.
- **Model:** 150 ağaç, derinlik 3. Özellikler: pfeat + pfit + 5 bağlam özelliği. Kayıp ağırlığı ×5, eşik 0.9.
- **Taze tohum 1013/1014 (v49a'ya göre, 9520 vaka):** +14.5 / +17.4, **77 kurtarma, 1 kayıp** (lib4).
  - lib2 +34/+48, lib8 +28/+19, eski lib +14/+16.
  - lib3, lib5 ve lib6'da davranış birebir aynı (fark 0.0). Kapı yalnızca ölü bölgeye giren vakalara dokunuyor.
- **Platform beklentisi:** büyük ihtimalle ≈ 0. Ölü bölge platformda hiç oluşmamıştı (v22 = v23). Bu bir **private sigortası**: düşük kontrastlı vakalar private'ta varsa kurtarılıyor, yoksa hiçbir şeyi değiştirmiyor.
- techcheck temiz (en yavaş 1.51 s). sha256 ilk 16: aşağıda.

## 4. Hiperparametre rejimi (seçim tohumu 1015; v49a'ya göre)

| Değişken | Değer | Fark | E | Kayıp |
|---|---|---|---|---|
| dolgu eşiği | 0.60 / 0.55 | +0.5 / +0.6 | +0.1 / +0.3 | 0 / 0 |
| rafine P eşiği | 0.001 | −0.6 | +2.0 | 5 (2'si lib8) |
| ardışık eşik | 0.001 / 0.0005 | +1.2 / −1.2 | +3.6 / −1.2 | 4 / 1 |
| sağ-yalnız kapı | 0.85 / 0.80 | 0.0 / −0.6 | +0.5 / +1.1 | 1 / 3 |

- Sonuç: tepe yakını kapıların eşikleri kayıp uçurumunun hemen önünde. Verim ekleyen her kaydırma kayıp getiriyor.
- Kayıpsız tek kıpırdama (dolgu 0.55, +0.3) istatistik olarak anlamsız; public ayarına dönüşmesin diye alınmadı.
- Mevcut ayar, sıfır kayıp kısıtı altında yerel optimum.
