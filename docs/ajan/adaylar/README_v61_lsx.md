# v61_lsx09: düşük kontrast için tepe-sonrası durma uzmanı (LSX), public 2365

**Dosya:** `solution_v61_lsx09.py`
- **Taban:** takımın `solution_v58a_tepesonrasi60.py` dosyası (public 2321.3).
- **Public:** **2365** (v58a'ya göre **+43.7**, F2b'ye göre +43).

## 1. Ne değişti (üç parça)

### 1a. Rafine ayarları (v60a)
- P-kapısı eşiği 0.0007 → **0.0008**. Dört yerde değişti: plan budaması (`ppgate`) ve okuma sırasındaki dinamik kontrol (`pscore_all`).
- Dolgu sonrası baskınlık budaması marjı `0.01·h` → **`0.005·h`**.
- Tek başına etkisi küçük: tomografi tahmini +1.4, yerelde gerçek dokulu kütüphanelerde +1…+1.8.

### 1b. LSX kapısı (asıl değişiklik)
Taramada, tepe-sonrası uzmanının (sgate) hemen ardına bir durma kontrolü eklendi:
```python
if index - self.best_index >= 2 and len(self.forward) >= 9 and self.lgate(index, value):
    return "stop"          # durma isteği yine z1gate'ten (Z1/S2 kurtarma) geçer
```
Kapının kendisi:
```python
def lgate(self, index, value):
    f = self.pfeat(index, value)
    if not (-99.0 <= f[5] < 0.4):      # yalnızca log-baskınlığı düşük (zayıf) tepeler
        return False
    x = self.sfeat(index, value)       # 46 özellik (sgate ile aynı)
    return sigmoid(gbm_lsx(x)) > 0.9
```

### 1c. `gbm_lsx` modeli
- 300 ağaç, derinlik 3. Saf Python if-else olarak dosyaya gömülü.

## 2. Teorik içgörü: neden işe yaradı?

### 2.1 Puanın yapısı
Başarılı bir vakada puan ≈ `3000 − t − Q − 3·O − 30·R`:
- **t:** tepe konumu; gidiş yolu olarak kaçınılmaz.
- **Q:** okuma sayısı.
- **O:** aşım. Tepeyi geçtikten sonra fazladan gidilen her konum **3 kez** sayılır: aşım + ileri yol + geri dönüş yolu.
- **R:** dönüş sayısı. Pratikte en az 1.

O halde verimin en büyük kalemi aşım. Platform tomografisinin (bkz. §4) ayrışımında, başarılı vakadaki 239 puanlık kaybın kalemleri:

| Kalem | Puan |
|---|---|
| 3·O | 116 |
| Q | 76 |
| 30·R | 42 |
| Fazla yol | 14 |

### 2.2 Kör nokta
Yığındaki bütün öğrenilmiş durma kararları yalnızca log-baskınlığı ≥ 0.4 olan, yani belirgin tepelerde çalışıyordu:
- A-stop (`f[5] >= 0.4`),
- erken durma uzmanı (`f[5] >= 0.8`),
- tepe-sonrası uzmanı sgate (`f[5] >= 0.4`).

Zayıf ya da düşük kontrastlı tepelerde (f[5] < 0.4) yalnızca kural durmaları kalıyordu:
- ufuk kuralı (en az 90–112 konum),
- düşüş eşiği,
- 184 zarfı.

Bu yüzden zayıf tepelerde aşım ~90–100 konum, yani vaka başına ~300 puan. Platformdaki vakaların önemli bir kısmının böyle olduğu ortaya çıktı.

### 2.3 Çözüm: aynı karşı-olgusal yöntemle boşluğu doldurmak
- **Karar noktası:** f[5] < 0.4 iken tepe-sonrası her tarama adımı (d ≥ 2).
- **Soru:** "Şimdi durmak, mevcut politikaya (v60a) devam etmekten iyi mi?"
- **Veri:**
  - Politika normal koşulur, uygun bütün adımlar kaydedilir.
  - Vaka başına rastgele 4 adımda zorla durdurulup tekrar oynatılır.
  - Etiket: A = puan(dur) − puan(politika). Kesin, gürültüsüz bir avantaj.
  - 10 tohum × 8 kütüphane → ~90 bin olay.
  - Olayların %8'inde durmak daha iyi; iki taraf da başarılıysa ortalama +12…+16 puan.
- **Ağırlıklar** (takımın sx şeması):
  - verim ×1,
  - durmanın vakayı sıfıra düşürmesi ×5,
  - kurtarma ×0.3,
  - t/h kütüphaneleri ×2,
  - aile başına normalize.
- **Güvenlik:**
  - LSX'in durma isteği yine z1gate'ten geçiyor. "Asıl tepe ileride" ihtimali yüksekse sınırlı pencere açılıyor.
  - Bu sigorta, F2b'de olduğu gibi agresif durmayı mümkün kılan şey.

### 2.4 Neden yerel tahmin bu kadar küçüktü (+5), platform +44?
- Kazanç neredeyse tamamen lib2 (`r`, "gerçekçi" düşük kontrast aileleri: R_vlo, R_lo_*, R_mid_late…) üzerindeydi.
- Taze tohumlarda: r'de vaka başı +32, 5 kayıp / 34 kurtarma, aşım 32 → 26.
- Gerçek doku kütüphanelerinde (t, p, s, g, h) etki ≈ 0.
- Tomografi r'yi zaten 1.26× ağırlıklandırıyordu. Ama public'te bu tür vakaların payı tahminden de büyükmüş, ve LSX orada vaka da kurtarıyor (aşım ≥ 200 sıfırları).
- +44 ≈ 1–2 vaka kurtarması + düşük kontrastlı vakalarda geniş bir aşım kazancı.

**Çıkarım:** public set gerçek dokulu kütüphanelerimizden (lib3 türevleri) çok, lib2'deki düşük kontrastlı / gürültülü gerçekçi eğrilere benziyor. Şimdiye kadar kabul ölçütü "t + h" idi. Bu ölçüt **yanıltıcıydı**, r kütüphanesi en az onlar kadar önemli.

## 3. Yerel sonuçlar

v60a'ya göre, taze tohum 801–806, 21 420 vaka:

| Eşik | Hepsi | r | Kayıp / kurtarma | Tomografi (v58a'ya göre) | Uç durum |
|---|---|---|---|---|---|
| **0.9 (gönderilen)** | +8.0 | +32.1 | 5 / 34 | +4.9 | 0 yeni sıfır, +2380 |
| 0.8 | +9.4 | +38.7 | 14 / 48 | +2.9 | 1 yeni sıfır (big1e8_n400) |
| 0.7 | +11.4 | +46.8 | 21 / 67 | +2.4 | — |

**Kontroller:**
- case15 2819 (aynı),
- 135 uç durumda yeni sıfır yok,
- geçersiz indeks 0, en fazla 199 okuma,
- en yavaş vaka 0.39 s.

## 4. Araçlar ve yöntem (8_ajan_deneyleri/)

### `tomo/tomo.py`: platform tomografisi
- **Model:** platform(v) ≈ Σ wᵢ · puan_v(i). Havuz 10 710 kütüphane vakası (8 kütüphane, tohum 101–103).
- **Uyum:** w ≥ 0, Σw = 1; ayna inişiyle 58 sürümün platform puanına uyduruluyor.
- **Doğruluk:** uyum hatası 0.7; sürüm-dışarıda-bırak hatası 6.7 (eski kalibratör ±16).
- **Kullanım:**
  ```bash
  python tomo.py pred aday.py
  ```
- **Sınır:** büyük vaka çevirmelerini (kurtarma) küçük tahmin ediyor; v61'i +5 tahmin etti, gerçek +44. Bu sonuç eklenince yeniden uydurulmalı.

### Diğer araçlar
- `kod/lsx.py`, `kod/lsxtrain.py`: LSX hattı.
  ```bash
  python lsx.py src BASE OUT                       # toplama kaynağı
  python lsx.py collect SEED CNT OUT               # karşı-olgusal veri
  python lsxtrain.py TRAIN TEST [LOSS OUT]         # eğitim + saf Python dışa aktarım
  python lsx.py build BASE MODEL T OUT [FLO FHI]   # dağıtım kaynağı
  ```
- `kod/kirilim.py`: puan kaybı ayrışımı (sıfır / okuma / aşım / dönüş).
- `kod/why.py`: taramayı hangi kuralın bitirdiği.
- `kod/v60.py`, `kod/v60x.py`: v58a üstüne isimli yamalar.
- `kod/ev.py`: önbellekli, eşleştirilmiş değerlendirme.
- `kod/kontrol.py`: case15 + 135 uç durum.

## 5. Bu turda kapanan eksenler (tomografiye göre)

| Eksen | Sonuç |
|---|---|
| Ufuk kısaltma (90–112 → 80–100 … 50–70) | −14 … −25. Vaka kaybı; aşım neredeyse değişmiyor, çünkü durmayı kapılar belirliyor. |
| P-kapısı eşiği > 0.0008 (0.001 … 0.0025) | −5 … −20. 0.0008 tepe noktası. |
| Tepe-sonrası dolguyu kısmak (fgate'e d ≥ k sınırı) | ≈ 0 |
| Maliyet duyarlı sol rafine kırpma (ikinci dönüşü önlemek) | −1 … −3. Sol noktaların argmax olasılığı gerçekten yüksek. |
| Rafine yarıçapı `base_step + 2` | −0.7 (sentetiklerde vaka kaybı) |
| v59_a05_g08 (F2b'den daha agresif erken durma) | −7.7. Gönderilmedi, doğru karar. |

## 6. Sıradaki adımlar
1. **LSX DAgger turu:** v61 politikası altında yeniden toplayıp eğitmek.
2. **LSX eşik ve bölge:**
   - 0.8 / 0.85 dene; 0.8'deki uç durum sıfırı bir korumayla giderilebilir.
   - f[5] aralığını 0.4–0.8'e genişletmek (sgate ile örtüşen bölge).
3. **Aynı boşluk analizi diğer kapılara:**
   - Erken durma uzmanı (es) f[5] ≥ 0.8 ister.
   - A-stop f[5] ≥ 0.4 ister.
   - Z1/Z2 kapıları r kütüphanesinde ne yapıyor?
4. **Tomografiyi yeniden uydurmak:** 2365 eklenince r ağırlığı artacak. Kabul ölçütünde r mutlaka olmalı.
