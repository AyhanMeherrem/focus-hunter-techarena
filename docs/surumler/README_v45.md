# v45: dolgu kapısı (F-gate). Durma noktasına dokunmayan verim kaldıracı

## Neden bu kaldıraç
- Platform kanıtı açık: tepeden sonra nerede durulduğunu değiştiren her şey gizli rejimde kaybediyor (v42a, v42b, v43b).
- Kalan kayıp başarılı vakaların içinde. v43a/v44 başarılı bir vakada ~80 okuma yapıyor; ~54'ü hedefe varmadan önce. Bunun **12.6'sı tırmanış dolgusu**.
- Tırmanış dolgusu kuralı, eğim yavaşlayınca adımlar arasındaki konumları dolduruyor. Doku tümsekleri bunu hedeften çok önce de tetikliyor.

**Kahin tavanı.** Hedef 15 konumdan uzaksa dolguyu atlayan kahin varyantı, v43a'ya göre ortalama +11.8 getiriyor:
- lib3 +12.5, lib6 +15.1, lib8 +40.3;
- 3 bin vakada 2 kayıp.

Dolguları tamamen kapatmak ise −12. Yani seçici bir kapı gerekiyor.

## Mekanizma
- `genfg.py`: v44'e iki şey ekliyor.
  - `ffeat`: dolgu anı özellikleri. Eğimler, s2/s1, kazanç, ikinci dereceden tepe tahmini mesafesi, baskınlık, gürültü/yükseklik, konum, adım, dolgu bütçesi ve 10 pfit özelliği; toplam 25.
  - `fgate`: dolgu kararı. Kapı kapalıyken davranış v44 ile birebir aynı (60/60 vakada doğrulandı).
- `fcollect.py`: karşı-olgusal etiketler.
  - v44 altında her tırmanış dolgusu kararı, yalnızca o dolgu atlanarak yeniden oynatılıyor; geri kalan her şey aynı.
  - A = skor(atla) − skor(doldur).
  - 8 kütüphane, lib8 iki katı ağırlıkla, tohum 61 ve 62: ~83 bin olay.
- `ftrain.py` / `ffit.py`: platform ağırlıklı GBM (300 ağaç, derinlik 4).
  - Olay ağırlığı = aile-eşit kütle × |A| × tür çarpanı.
  - Tür çarpanı: verim ×1.6 (kuramdaki a), atlamanın kaybettirdiği vaka ×2, atlamanın kurtardığı vaka ×0.15 (platform kurtarmayı ödüllendirmiyor).
- **Kapı:** dolgu kuralı "doldur" dediğinde, model "atlamak daha iyi" olasılığı T'den büyükse dolgu yapılmıyor.

## Sonuçlar (gerçek simülasyon, v44'e göre, 8 kütüphane, 4760 vaka/tohum)
Tohum 63 ve 64 ikisi de taze; eğitimde ve eşik seçiminde kullanılmadılar.

| Aday | Tohum | Fark | E | Kayıp | lib3 | lib8 |
|---|---|---|---|---|---|---|
| T 0.70 | 63 / 64 | +6.1 / +5.6 | +7.0 / +6.9 | 1 / 2 (biri lib8) | +11.2 / +9.3 | +4.1 / +3.2 |
| **T 0.75 (v45b)** | 64 | +5.9 ± 1.3 | +6.0 | **0** | +8.3 | +14.5 |
| **T 0.80 (v45a)** | 63 / 64 | +4.9 / +5.1 | +5.1 / +5.1 | **0 / 0** | +9.1 / +7.1 | +3.4 / +15.2 |
| T 0.90 | 63 | +2.2 | +2.3 | 0 | +3.0 | −0.5 |

- Aşım O değişmiyor (41.7 → 41.8); kapı durma noktasına dokunmuyor. Dönüş R 1.60 → 1.58.
- Kuramsal platform beklentisi (a = 1.61 × E): v45a ≈ +8, v45b ≈ +10 (v44 = 2244.0'a göre).
- techcheck temiz: ihlal 0, maxQ 199, en yavaş 1.02 / 1.09 s (v44 ile aynı düzey).

## Gönderim önerisi
1. **v45a_dolgukapisi_t80**: 9520 vakada 0 kayıp.
2. Sonuç iyiyse **v45b_dolgukapisi_t75**.

## Yeniden üretim
    python3 fcollect.py 61 120 f61.npz && python3 fcollect.py 62 120 f62.npz   # ~12 dk
    python3 ftrain.py                                                           # tutulmuş tohumda vekil kontrol
    python3 ffit.py 2 300 4 gbm_fill_l2.py                                      # nihai model (61+62)
    python3 -c "import genfg; open('cand.py','w').write(genfg.source('gbm_fill_l2.py', 0.8))"
    LIBS=orxtpsgh python3 eval42.py 63 40 base44.py cand.py
