# Yaklaşma adımı kâhin tavanı (2026-10-15, taban v77)

**Soru:** Tepeden uzaktaki okumalar (r'de başarılı vaka başına ~40) azaltılabilir mi?

**Yöntem:** Kâhin hedefi biliyor. Hedef 60 konumdan uzaktayken adım en az S yapılıyor ve dolgu kapatılıyor; tepe yakını politika aynen kalıyor. Modeller yeniden eğitilmedi.
- Kod: `kod/kalibrasyon/yaklasma_kahin.py`
- Tohum 9601–9602.

| S | r: ΔQ | r: ΔO | r: Es | r: kayıp tek/çok, kurtarma | gerçek doku: ΔQ | ΔO | Es | kayıp tek/çok, kurtarma |
|---|---|---|---|---|---|---|---|---|
| 16 | −15.3 | +5.0 | −2.5 | 10/4, 27 | −11.9 | +0.1 | +9.9 | 32/23, 81 |
| 24 | −19.6 | +7.7 | −6.2 | 18/4, 30 | −15.8 | +2.1 | +7.3 | 42/18, 105 |
| 32 | −22.2 | +7.9 | −5.3 | 29/3, 38 | −18.9 | +2.5 | +9.7 | 48/17, 126 |
| 64 | −18.0 | +8.9 | −14.1 | 355/31, 28 | −18.5 | +3.5 | +6.8 | 440/109, 114 |

## Okuma
- **Tavan:** yaklaşmada vaka başına 15–22 okuma tasarruf edilebilir. Kâhinle bile; gerçek politika bunun altında kalır.
- **Kazancı aşım yiyor.** Yaklaşma seyrekleşince tepe sonrası durma geç tetikleniyor: r'de aşım +5…+8, aşım ×3 ödendiği için Es negatife dönüyor.
  - Muhtemel neden: durma kurallarının istatistikleri yaklaşma örneklerine bağlı. `_sigma` ardışık örneklerin ikinci farklarından hesaplanıyor, `features()` varyasyon geçmişini kullanıyor, model özellikleri de `len(forward)`, tümsek sayısı ve σ/h içeriyor.
- **Vaka çevirmesi:** r'de %1–2.5 tek tepe kaybı ve vakaların ~%83'ünde davranış değişikliği. Platformda 1 vaka ≈ 30 puan.
- **2a için ön koşul:** önce durma istatistikleri adım politikasından ayrılmalı (σ ve varyasyon yalnız yoğun/tepe yakını örneklerden). Kâhin testi aşım artışını sıfırlarsa yeniden eğitime girmeye değer. Aksi halde bu havuz kapalı.

## Ayırma denemesi (2a-1): başarısız, 2a kapatıldı
Hepsi kâhinli, r'de, v77'ye göre.

| Varyant | Es | ΔQ | ΔO | Tek/çok kayıp, kurtarma |
|---|---|---|---|---|
| S24, D60 | −6.2 | −19.6 | +7.7 | 18/4, 30 |
| + σ yalnız yoğun örneklerden | −14.2 | −19.1 | +9.9 | 21/4, 30 |
| + varyasyon geçmişi sıfırlama | −6.3 | −19.6 | +7.7 | 19/4, 30 |
| S24, D100 | +1.0 | −16.9 | +4.6 | 21/6, 25 |
| S24, D150 | +3.5 | −14.2 | +3.3 | 20/4, 21 |
| S24, D200 | +6.4 | −11.7 | +1.6 | 16/1, 15 |

- **Teşhis:** seyrek yaklaşmada durma anındaki σ medyanda 1.8 kat büyüyor. Ama σ'yı düzeltmek aşımı azaltmıyor. Bağımlılık tüm tarama geçmişine yayılmış: taban, arka plan medyanı, model özellikleri.
- **Kayıplar:** hızlı yaklaşma tepeden 200+ önceyle sınırlansa bile r'de %1.4 tek tepe kaybı var. Kayıpların hepsi tepeye varmadan erken duruş (D_hi_late, R_lo, R_vlo); kurtarmalar da benzer ailelerde. Yani simetrik çalkalanma: farklı noktalar okununca farklı doku tümseği "tepe" sanılıyor.
- **Karar:** önceden konan ölçüt (kâhinli ΔO≈0, tek tepe kaybı≈0) sağlanmadı. Bu mimaride yaklaşma adımı havuzu kapalı.
  - Açmanın tek yolu, bütün kapı yığınını yeni politika altında yeniden eğitmek.
  - Çalkalanma simetrik olduğu için yeniden eğitimin bunu çözeceğinin bir garantisi yok.
