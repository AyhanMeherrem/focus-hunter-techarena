# Focus Hunter — TechArena France 2026 (Optical)

Ekibin ortak çalışma deposu. Buradaki her şey, projeye katılan birinin sıfırdan bağlam toplamadan kaldığı yerden devam edebilmesi için yazıldı. Ayrıntılı deney günlüğü `docs/analiz_gunlugu.md`, sürüm notları `docs/surumler/`, bütün platform skorları `docs/platform_skorlari.md`.

**Şu anki en iyi:** `cozumler/solution_v77_sx2birlesik_06.py`, public **2377.2** (Ayhan hattı, v67 üzerine kurulu).

> ⏳ **Submission bekliyor:** `cozumler/solution_v80_tepekimlik.py` (PK: tepe-kimliği uzmanı) henüz gönderilmedi; hak açılınca atılacak. Yerel beklenti ≈ 2380–2382. Ayrıntı: `docs/surumler/README_v74_v77_v80.md`. Takım hattının en iyisi `cozumler/solution_v58a_tepesonrasi60.py`, public 2321.3.

İki çözüm hattı var:
- **Takım hattı (Murat):** v51a → v58a. Aşağıdaki bölümlerin çoğu bu hattı anlatıyor.
- **Ayhan hattı (ajan):** v58a üzerine v61 → v62 → v67 → v74a → v77 → v80. Ayrıntılar: `docs/surumler/README_v61_v62_v67.md` ve `docs/surumler/README_v74_v77_v80.md`. LSX ve Z1C'nin eğitim scriptleri `kod/ajan/` altında.

**Dikkat, numara çakışması:** Ayhan hattının v54–v58 dosyaları (ör. `solution_v54_final_birlesik.py`, `solution_v58_F2b_agresif.py`) takım hattının aynı numaralı dosyalarından farklı. Sürümü her zaman tam dosya adıyla anın.

---

## 1. Problem

- Motor 0'dan başlıyor. `RunMotor(i)` konum `i`'deki odak değerini okuyor. Dizi uzunluğu ≤ 1000, okuma sınırı 199, vaka başına 10 s, yalnızca Python stdlib.
- **Puan:** `3000 − 200·d − Q − D − 30·R − O`
  - d: son konumun hedefe uzaklığı
  - Q: okuma sayısı
  - D: toplam yol
  - R: yön değişimi sayısı
  - O: hedefi aşma miktarı
- **Vaka sıfır alır:** d > 3, O ≥ 200, R ≥ 7 ya da Q ≥ 200.
- Final değerlendirmesi gizli (private) veri kümesinde. Public yaklaşık 100 vakadan oluşuyor: bir vakanın sıfırdan kurtulması ya da sıfıra düşmesi ≈ ±20–25 puan.

## 2. Platformdan öğrenilen kalibrasyon (en önemli bölüm)

1. **Vaka çevirmeyen verim değişiklikleri:** platform farkı ≈ **0.45 × E**. E, 8 kütüphanede iki tarafın da başarılı olduğu vakalardaki ortalama puan farkı.
   - Dört bağımsız ölçüm: v53a 0.46, v56a 0.44, v56b 0.45, v57a/b tahmin aralığında.
   - Tahmin formülü: **Δplatform ≈ 0.45·E_hepsi + 25·(public'te net kurtarılan vaka)**.
2. **Durma sonrası pencere maliyeti** (taramayı uzatmak) platforma ~0.8× taşınıyor. v55a/v55b bunu −12 / −40 ile öğretti.
3. **Public'te kurtarma kesikli ve büyük ölçüde tükendi.**
   - Z2 (aşım): 2 vaka kurtarıldı (v50a, v51a).
   - Z1 (erken durma): 1 vaka (v54s2, model bandı 0.5).
   - Z1 bandını 0.3–0.5'e genişletmek public'te 0 kurtarma, yalnızca maliyet getirdi.
4. **Çok tepeli ailelerin kurtarılması public'te ≈ 0 değerinde.** Bu ailelerin kayıpları da public'te nadiren görünüyor.
5. **o/r kütüphanelerinde (sentetik) görülen kazanç platforma taşınmıyor** (v53b meta-kapısı −2). Kabul ölçütünde t + h (ve p, s, g) önemli. h (`lib8`) platform imzası kütüphanesi.
   - **Çelişen bulgu (Ayhan hattı, v61–v67):** LSX'in +44'lük public kazancı yerelde neredeyse tamamen **r**'de (`lib2`) görünüyordu; gerçek doku kütüphanelerinde ≈ 0'dı. Yani public set, en azından zayıf/düşük kontrastlı tepeler açısından, r'ye benziyor. Kabul ölçütüne r de eklenmeli.
7. **Kurtarma için kapıyı gevşetmek public'te net negatif.** Yerelde kayıp/kurtarma oranı 1:2 bile olsa platformda kayıplar gerçek, kurtarmalar çoğunlukla yok: v64 (Z2 0.4) −80.7, v68 (LSX 0.65/0.45) −27.9. **Kural:** r veya gerçek doku kütüphanelerinde tek bir yeni tek tepe kaybı varsa göndermeyin.
6. **Adım politikası değişiklikleri yeniden eğitimsiz felaket.** Bütün kapılar mevcut adım dağılımıyla eğitildi. Bkz. v57 sondaları ve `pipe58`.

## 3. Mimari (v58a)

Kural motoru + katmanlı öğrenilmiş kapılar. Kapıların hepsi platform ağırlıklı GBM ve saf Python ağaçlarına (`gbmexport.export`) dönüştürülüyor.

| Katman | Fonksiyon / model | Görev |
|---|---|---|
| Kural motoru | `scan`, `next_step`, `horizon` | Gürültü/taban/eğimle adım seçimi; durma kuralları (ufuk, düşüş, tekil tepe, 184 zarfı) |
| L1–L4 algı | `_hook0`: `gbm_score`, `gbm_score2`, `gbm_stop`, `gbm_adv`, `gbm_astop` | Veto yığını, erken durma, avantaj kapısı, A-stop |
| Öğrenilmiş dolgu | `fill46` (harici v46a) + `fgate` veto (`gbm_fill`, 0.65) | Tırmanışta ara noktaları okuma |
| Rafine | `ppgate` + ardışık P (`gbm_ptgt`, 0.0007), `gbm_rgate` (R1 sağ-yalnız) | Gereksiz rafine okumalarını budama |
| Z2 son tarih | `dgate` (`gbm_dl`, 0.8) | En iyiden 185+ uzaklaşınca "şimdi dön" |
| Z1 kurtarma | `z1gate` (`gbm_z1`): > 0.9 ise 150'lik pencere; 0.5–0.9 bandında sınırlı pencere (≤ 100, ≤ best+185, en iyi başına bir kez) | Durma anında "asıl tepe ileride mi?" |
| Algı zinciri | `perc` (12 sayı) | Heteroskedastisite, σ birimli şablon artığı, CUSUM, eğim t-istatistiği, ikinci tepe belirginliği |
| Erken durma uzmanı | `esgate` (`gbm_es`, 0.7) | Gevşetilmiş astop (> 0.5, baskınlık ≥ 0.8) + karşı-olgusal veto |
| Tepe-sonrası durma uzmanı | `sgate` (`gbm_sx`, 0.6) | Her tepe-sonrası adımda "şimdi dur, politikadan iyi mi?" |

**Ayhan hattının v58a'ya eklediği katmanlar (v67):**

| Katman | Fonksiyon / model | Görev | Ablasyonla katkı (r / gerçek, vaka başı) |
|---|---|---|---|
| LSX: zayıf tepe durma uzmanı | `lgate` (`gbm_lsx`, 300 ağaç): yalnızca 0.05 ≤ log-baskınlık < 0.4; eşik 0.7, tepeden 100+ uzakta 0.5 | Diğer uzmanların bakmadığı zayıf tepelerde "şimdi dur" | **−36.6** / −0.2 (tek büyük taşıyıcı) |
| Z1C: sıfır kurtarma | `z1gate` içinde `gbm_z1c` > 0.9, yalnızca ilk durma anında, 150'lik pencere | "Asıl tepe ileride" | −0.4 / −2.8 (0 kayıp, 18 kurtarma) |
| Z2 eşiği | `dgate` 0.8 → **0.6** | 200+ aşım sıfırlarını önleme | −4.1 / +0.1 |
| Düşük kontrast dolgusu | `fill46` kontrast eşiği 0.3 → **0.05** | Tepenin solu boş kalmasın, ikinci dönüş olmasın | −4.3 / −0.3 |
| Rafine ayarları | P 0.0007 → 0.0008, baskınlık marjı 0.01·h → 0.005·h | Daha az rafine okuması | −1.0 / −1.4 |
| Erken durma uzmanı | `esgate` 0.7 → 0.6 | | +1.2 / −0.0 (tartışmalı) |

Negatif sayı = bileşen çıkarılınca puan düşüyor, yani bileşen faydalı. Ölçüm: v67'den bileşen tek tek çıkarılarak, 6 yeni tohum, 21 420 vaka.

**Kapı eğitim yöntemi (bütün yeni kapılar):**
1. Mevcut politika altında karar anlarını kaydet.
2. Her olayı karşı karar ile yeniden oynat; böylece kesin etiket A = puan(alternatif) − puan(politika) elde edilir.
3. Platform ağırlıklı GBM eğit: verim ×1, vaka kaybı ×5…8, kurtarma ×0.3, t/h ×2.
4. Eşiği taze tohumlarda kayıp/kurtarma sayısına göre seç.
5. Kütüphane-dışı (LOLO) kontrol.

Şablon olarak `escollect.py` → `estrain.py` → `gen56.py` zinciri kullanılabilir.

## 4. Sürüm tarihi (önemli adımlar)

| Sürüm | İçerik | Public |
|---|---|---|
| v43a / v44 | Takım tabanı | 2244.0 |
| v45–v47a | F-kapısı (dolgu atlama), P-kapısı (rafine budama) | 2249.8 → 2255.7 |
| v49a | Ardışık P | 2256.7 |
| v50a | Z2 son-nokta kurtarma | 2277.2 |
| v51a | Z2 eşiği 0.8 + Z1 penceresi | 2298.3 |
| v53a | Harici öğrenilmiş dolgu (fill46) + bizim veto | 2301.5 |
| v54s2 | Z1 model bandı 0.5–0.9, sınırlı pencere | 2313.1 |
| v56b | Algı zinciri + erken durma uzmanı (0.7) | 2317.8 |
| v57b | Tepe-sonrası durma uzmanı (0.7) | 2320.9 |
| v58a | Aynı, eşik 0.6 | 2321.3 |
| v58_F2b_agresif (Ayhan) | S2 + erken durma TA 0.6, baskınlık ≥ 1.2 + rafine ayarı | 2322 |
| v61_lsx09 (Ayhan) | v58a + LSX + rafine ayarı | 2365.0 |
| v62_lsxc_dl06 (Ayhan) | LSX eşikleri 0.7/0.5 + Z2 0.6 | 2370.7 |
| v67_dusukdolgu (Ayhan) | + Z1C + es 0.6 + düşük kontrast dolgusu | 2373.4 |
| v74a_sx2_08 (Ayhan) | + SX2: güçlü tepe durma uzmanı (0.8) | ≈ 2376 |
| **v77_sx2birlesik_06 (Ayhan)** | SX2 0.8 VEYA SX2b 0.6 | **2377.2** |
| v80_tepekimlik (Ayhan) | + PK: tepe-kimliği uzmanı (gerçek etiket, tepeden 4+ sonra, 0.9) | ⏳ gönderilmedi |

## 5. Kapanan kaldıraçlar (tekrar denemeyin)

- Sabit eşik/parametre ayarları: rafine yarıçapı, P 0.0008, marj 0.005. Her biri farklı bir rejimde vaka kaybettiriyor (hetero, G, H_broad80).
- Arkadaşın F-P korumaları (baskınlık marjı, σ/h ≥ 0.08'de P kapalı): bizim yığında nötr ya da negatif. Hedefledikleri rafine sıfırları bizde 648'de 3.
- Z1 bandını 0.4 / 0.3'e indirmek (v55a −11.9, v55b −39.6).
- Z2 eşiğini 0.7'ye indirmek ya da DAgger Z2 modeli (v52a ±0, v52b −24).
- Dolgu meta-kapısı (v53b −2).
- Yeniden eğitimsiz adım değişiklikleri (başlangıç adımı, anlamsız bölgede max adım, düz zeminde 3×max).
- Tepe-sonrası durmada eşik < 0.6: kayıp riski artıyor, kazanç ≤ +0.5.
- Z2 eşiği 0.4 (v64: **−80.7**): geç tepeli vakalarda tarama asıl tepeyi görmeden dönüyor. Z2 için doğru değer 0.6.
- LSX eşiklerini 0.65/0.45'e indirmek (v68: **−27.9**): zayıf tepeli bir vakada asıl tepeden önceki tümsekte duruyor.
- Ayrı eğitilmiş Z1 penceresi, Z1W (v56_z1w_09: 2293): public'teki tek Z1 kurtarma vakasını kaçırdı.
- Yaklaşma adımını büyütmek, dolgu bütçesini kısmak, ufku kısaltmak, P > 0.0008, LSX'i DAgger ile yeniden eğitmek: hepsi yerelde negatif.

## 6. Açık kaldıraçlar ve devam eden işler

**Yeni ana bulgu (kahin deneyi, `kod/ajan/oracle_stop.py`):**
- Taramayı hedefin 10 ötesinde durdurmak r'de vaka başına **+30** verim ediyor (O 19 → 10, yalnız 1 kayıp).
- Uzak bölgede adımı büyütmek ise tavanda bile +3.
- Yani en büyük açık kaldıraç **durma noktası**. v80'in PK uzmanı bunun ilk adımı (r E +6.3 → +12.7).
- Sıradaki iş: PK + veto modeli (`kod/ajan/pkv.py`, `pkvtrain.py`). Ayrıntı: `docs/surumler/README_v74_v77_v80.md`.


| # | Kaldıraç | Durum | Beklenti (public) |
|---|---|---|---|
| 1 | Tepeye yaklaşma okumaları (vaka başına ~45: tırmanış 11, zemin 9, dolgu 7, başlangıç 7) | `kod/pipe58.py`: adım değişikliği + es/sx uzmanlarının yeniden eğitimi, arka planda | +5…+7 |
| 2 | Uzak tepe kurtarma (p'de P_drift / P_dark: hedef 160–460 ileride, tek tepe) | `kod/farcollect.py` → `gen59.py`: "en iyi bir arka plan izi mi?" kapısı, sınırsız pencere | Public'te vaka varsa +25 / vaka |
| 3 | Eski kapıları güncel politikayla yeniden eğitmek (P, R1, Z2, F veto, v45–v51 dönemi) | Toplayıcılar `kod/` içinde (`rdump`, `genrp`, `genseq`, `fcollect`, `dlcollect3`, `z1collect`) | +1.5…+3 |
| 4 | Geri dönüşler (R ≈ 1.4) | #3 ile birlikte (R1 kapısı) | +1…+3 |
| 5 | Durma uzmanlarının DAgger turu | `escollect` / `sxcollect` yeni politikayla | +0.5…+1 |

**Final için:** tepe-sonrası durmada eşik 0.6 (v58a) ile 0.7 (v57b) arasındaki fark public'te 0.4. Private'ta vaka kaybı riski 0.6'da biraz daha yüksek; son hafta birkaç taze tohumda kayıp sayısına bakarak seçin.

## 7. Çalıştırma

Bütün araçlar `kod/` içinde düz duruyor; o klasörden çalıştırın. Çözüm dosyaları tek başına çalışır (stdlib).

```bash
cd kod
# Eşleştirilmiş değerlendirme: 8 kütüphane, tohum 4401, aile başına 40 vaka
LIBS=orxtpsgh python3 eval42.py 4401 40 ../cozumler/solution_v57b_tepesonrasi70.py ../cozumler/solution_v58a_tepesonrasi60.py
# Teknik kontrol (ihlal, süre, bellek, uç durumlar)
python3 techcheck.py ../cozumler/solution_v58a_tepesonrasi60.py
# Örnek kapı hattı: erken durma uzmanı
python3 escollect.py 4001 40 es4001.npz      # karşı-olgusal veri
python3 estrain.py es4001.npz,... es4007.npz # vekil + eşik tablosu
```

**`eval42` çıktısı, kütüphane başına:**
- `fark`: ortalama puan farkı
- `E` / `Es`: verim, tüm ve tek tepe vakalarda
- `kayıp` / `kazanç`: sıfıra düşen ve sıfırdan kurtulan vaka sayısı
- `kal2`: arkadaşın kalibratörü

Kütüphaneler:

| Kısaltma | Dosya | İçerik |
|---|---|---|
| o | `lib` | Sentetik |
| r | `lib2` | Sentetik |
| x | `lib7` | Sentetik |
| t | `lib3` | Gerçek doku |
| p | `lib4` | Gerçek doku |
| s | `lib5` | Gerçek doku |
| g | `lib6` | Gerçek doku, çok tepe |
| h | `lib8` | Platform imzası: uzak / geniş tepe |

## 8. Klasörler

| Yol | İçerik |
|---|---|
| `cozumler/` | Takım hattı (v51a, v53a, v54s2, v56b, v57b, v58a), baseline'lar (v43a, v44, v45) ve Ayhan hattı (v46–v48, v53a_takim–v68, v73–v77, v80). Skorlar: `docs/platform_skorlari.md` |
| `kod/` | Değerlendirme, kütüphaneler, toplayıcılar, eğiticiler, kaynak üreticiler (`genNN.py`), arka plan hatları |
| `modeller/` | Son uzman modelleri (`gbm_es2_L5w2.py`, `gbm_sx_L5.py`) |
| `docs/analiz_gunlugu.md` | Bütün deneylerin tarihli günlüğü |
| `docs/surumler/` | Sürüm README'leri (v45–v57; Ayhan hattı: v58_F2b, v61, v62/v64, v61–v67 ablasyonlu) |
| `docs/ajan/` | Ayhan hattının (ajan) özeti, deney günlüğü, aday README'leri, sonuçları ve eski (v2–v44) belgeler |
| `kod/ajan/` | Ayhan hattının araçları: LSX, Z1C, Z1b, SX2, PK (tepe-kimliği + veto) eğitimi, kahin deneyleri, değerlendirme, kalibratör (arşiv; yollar düzeltilmeli, bkz. içindeki README) |
| `docs/platform_skorlari.md` | Gönderilen her dosyanın public skoru |

Eğitim verileri (`*.npz`) büyük olduğu için depoda yok; toplayıcılarla yeniden üretilir.

**Çalışma kuralları:**
- Yeni platform skorunu `docs/platform_skorlari.md`'ye ekleyin.
- Yeni deneyleri tarihli olarak `docs/analiz_gunlugu.md`'ye yazın.
- Kabul ölçütü: ≥ 2 taze tohumda tutarlı t+h kazancı ve tek tepe kaybı yok.
