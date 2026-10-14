# Focus Hunter: v43a sonrası eklemeler, teori ve ablasyon

Tarih: 12 Ekim 2026
Baseline: **v43a** (`solution_v43a_rafinekapisi.py`, platform **2244.0**)
Şu anki en iyi: **v47_yeniguard_dl08** (platform **2276.7**, baseline'a göre **+32.7**)

Bu belge, v43a'nın üstüne eklenen her bileşeni açıklıyor: ne yaptığını, neden eklendiğini (teori), yerel testte ve platformda ne getirdiğini (ablasyon). Ham deney kayıtları için `ajan/GUNLUK.md`, kısa karar özeti için `ajan/OZET.md`.

---

## 1. Kısa özet

| Sürüm | İçerik | Platform | v43a'ya göre |
|---|---|---|---|
| v43a | baseline | 2244.0 | — |
| v44 | + erken durma topluluğu | gönderilmedi | — |
| v45 | v44 + F-kapısı + P-kapısı | gönderilmedi | — |
| v46_43aFPguard | v43a + F + P + 2 koruma | 2256.0 | +12.0 |
| v46_45guard_pg05 | v45 + 2 koruma (P koruması 0.05) | 2256.2 | +12.2 |
| v47_yeniguard | v45 + Z1 + Z2 + 2 koruma | 2273.7 | +29.7 |
| **v47_yeniguard_dl08** | v47_yeniguard, Z2 eşiği 0.6 → 0.8 | **2276.7** | **+32.7** |
| v48_z1b09_SONDA | dl08 + Z1b kapısı (0.9) | gönderilmedi | beklenti ≈ +1 |

Kazancın iki kaynağı var:
1. **Daha az okuma** (F ve P kapıları): başarılı vakada yaklaşık 8 okuma daha az, ≈ +12.
2. **Kurtarılan vakalar** (Z1 ve Z2): eskiden sıfır alan vakaların bir kısmı artık puan alıyor, ≈ +18–21.

---

## 2. Baseline (v43a) bir paragrafta

Motor 0'dan sağa ilerliyor. Her okumada gürültüyü (σ), tabanı ve eğimi ölçüp adım boyunu seçiyor: düz zeminde 16–24, tırmanışta 4–8, tepe yakınında 1. Tepeyi geçince kurallar durma kararı veriyor: ufuk 90–112, %30 düşüş, tekil tepe, erken tepe, 184 zarfı. Birkaç kritik anda eğitilmiş GBM modelleri bu kararı onaylıyor ya da veto ediyor (veto, avantaj, erken durma). Durunca tek yön değişimiyle geri dönülüyor, yoldaki şüpheli noktalar okunuyor ve okunanların en büyüğüne park ediliyor. Rafine kapısı, gereksizse tepenin solunu atlıyor.

Puan: `3000 − 200·ıska − (okuma + yol) − 30·dönüş − aşım`. Iska > 3, aşım ≥ 200, okuma ≥ 200 ya da 7+ dönüş durumunda vaka 0 alıyor.

---

## 3. Eklenen bileşenler

### 3.1 Erken durma topluluğu (v44)
- **Ne:** Tepe geçildikten sonra, ufku beklemeden "şimdi dönmek, devam etmekten daha değerli mi?" sorusu. Üç GBM modeli var; her biri bir kütüphane dışarıda bırakılarak eğitildi. Erken dönüş için üçünün de olasılığı > 0.9 olmalı.
- **Teori:** Aşım iki kez ödeniyor (ileri yol + geri yol + aşım cezası); gereksiz her ileri adım ≈ 3 puan. Modellerin uzlaşması, tek modelin aşırı güvenini kısıyor.
- **Sonuç:** Yerelde kurtarmalar var (+76) ama verim kazancı küçük (Es +1.6). Platform etkisi **≈ 0**: v46 çifti 2256.0 ve 2256.2, fark sadece topluluk.
- **Durum:** v47 ailesinde açık, zararsız.

### 3.2 F-kapısı: dolgu atlama (v45)
- **Ne:** v43a, tırmanırken büyük adım attığında aradaki noktaları da okuyor (dolgu); amaç geri dönüşte okumak zorunda kalmamak. F-kapısı, bir GBM ile "gerçek tepe henüz burada değil" olasılığını hesaplıyor; > 0.65 ise dolguyu atlıyor.
- **Özellikler (25):** son iki eğim ve oranları, son üç noktanın parabol tepesinin uzaklığı, σ/h, konum, kalan bütçe, şimdiye kadarki dolgu sayısı, log-Gauss tepe fiti (10 özellik).
- **Teori:** Dolgular okuma başına 1 puan ve çoğu zaman park noktasını içermiyor. Gereksiz dolguyu atlamak saf tasarruf.
- **Risk:** Atlanan bölge kaba örnekleniyor. Hedef orada bir doku tümseğindeyse geri dönüşte okunmayabilir (bkz. Koruma 1).

### 3.3 P-kapısı: rafine noktası budama (v45)
- **Ne:** Geri dönüşte okunması planlanan her nokta için bir GBM, "bu nokta gerçek argmax mı?" olasılığını hesaplıyor; < 0.0007 ise okunmuyor. Hem plan yapılırken hem okuma sırasında, yeni değerlerle tekrar kontrol ediliyor.
- **Özellikler (12):** en iyiye uzaklık, komşu okunmuş noktaların en iyiden ne kadar düşük olduğu, boşluk genişlikleri, yerel ve genel σ/h, tepe yamacının dikliği.
- **Teori:** Komşularının ikisi de tepenin çok altındaysa ve gürültü küçükse, aradaki noktanın max olması fiziksel olarak imkânsıza yakın.
- **Bulgu (ajan, D2):** Model olasılıkları bu bölgede 0.0005–0.0007'de toplanıyor; eşik bilgi taşımıyor (0.0003'e inince kapı hiçbir şey yapmıyor). Kayıplar gürültü baskın vakalarda.

### 3.4 Koruma 1: baskınlık marjı (ajan, D4–D5)
- **Ne:** v43a'da rafine sırasında, iki yanındaki okunmuş noktalar en iyiden `max(4σ_yerel, 0.01·h)` kadar düşükse sol noktalar okunmuyordu ("baskın nokta budaması"). F-kapısı bir dolguyu atladıysa bu marj **0.05·h**'ye çıkıyor.
- **Teori (kök neden):** F dolguyu atlayınca hedef bölgesi 4–7'lik adımla örneklenmiş kalıyor. Hedef bir doku tümseğindeyse gerçek değeri komşu enterpolasyonunu h'nin %2–5'i kadar aşıyor; %1'lik marj yüzünden "baskın" sayılıp budanıyordu. Ayrıca σ_yerel sadece pürüzsüz dolgu üçlülerinden hesaplandığı için küçük kalıyordu.
- **Neden 0.05:** 0.02 / 0.03 / 0.05 / 0.08 tarandı. 0.05, F kayıplarının 7/12'sini siliyor; 0.08 ek bir şey getirmiyor.

### 3.5 Koruma 2: P-kapısı rejim koruması (ajan, D6)
- **Ne:** Rafine anında σ_tarama / h ≥ **0.08** ise P-kapısı tamamen kapanıyor.
- **Teori:** Gürültü baskınsa gerçek max tek bir gürültü sivri ucu olabilir; model bu bölgede ayırt edemiyor. O rejimde budama yapmamak en güvenlisi.
- **Neden 0.08:** 0.03 / 0.05 / 0.08 / 0.11 / 0.15 tarandı. Farklar ±0.2 puan; 0.08 kalibratörde en iyi. (`_pg05` dosyaları 0.05 kullanıyor.)

### 3.6 Z1: kurtarma kapısı (takımın vNEW sürümü)
- **Ne:** Herhangi bir durma kuralı ya da model "dur" dediğinde Z1 modeline soruluyor: "Asıl tepe hâlâ ileride mi?" Olasılık > 0.9 ise **150 konum boyunca** (ya da yeni bir en iyi bulunana kadar) bütün durmalar veto ediliyor.
- **Özellikler (28):** 16 tarama özelliği (mesafe, düşüş, baskınlık, doku z-skoru, tümsek sayısı, genişlik…) + 10 tepe fiti + konum + kalan uzunluk.
- **Teori:** Sıfırların %65'i "asıl tepeye hiç varmadan durdu" türünden: ikinci ya da uzak, daha yüksek tepe. Z1 bu durumlarda taramayı uzatıyor.
- **Ablasyon (dev):** ≈ 62 kurtarma, 3 kayıp.

### 3.7 Z2: son tarih kapısı ("deadline", takımın vNEW sürümü)
- **Ne:** Motor en iyi noktadan **185+** uzaklaştığında (her en iyi nokta için bir kez) Z2 modeline soruluyor: "Şimdi durmak, devam etmekten iyi mi?" Olasılık > eşik ise duruluyor.
- **Teori:** En iyi noktadan 200+ uzaklaşınca aşım sınırı yüzünden oraya park etmek **kesin sıfır**. Z2, bu sınıra girmeden önce "en iyi büyük ihtimalle gerçek tepe" diyerek dönüyor. Özellikle düşük kontrastlı ve monoton azalan dizilerde, eskiden 200 sınırını geçip sıfır alan vakaları kurtarıyor.
- **Ablasyon (dev):** ≈ 550 kurtarma, ≈ 28 kayıp. Kayıplar geç tepe tipi: R_lo_late, D_lo_late, T_mirror, P_drift, P_edge1, H_far220.
- **Eşik 0.6 → 0.8 (dl08):** Kayıpları ≈ %40 azaltıp kurtarmaların ≈ %80'ini koruyor. Platform: **+3.0** (2273.7 → 2276.7). 0.85 ve 0.9 monoton azalan uç durumlarda yeni sıfır üretiyor.

### 3.8 Z1b: ek kurtarma kapısı (ajan, sonda, D15)
- **Ne:** Z1 "dur" dediğinde ikinci bir model (Z1b, 33 özellik, 300 ağaç) > 0.9 derse devam.
- **Eğitim:** Tohum 51–70 üzerinde 63 951 karar anı. Her biri için "dur" ve "devam" ayrı ayrı oynatıldı; etiket = yeni kalibratöre göre puan farkı.
- **Sonuç:** dl08'e göre taze tohumda 1 kayıp / 20 kurtarma, kalibratör ≈ +0.9. Platformda gürültüden ayırt edilemeyecek kadar küçük. Sadece düşük riskli bir sonda olarak hazır.

---

## 4. Ablasyon tabloları

Tanımlar:
- **Es:** iki çözümün de başarılı olduğu tek tepeli vakalarda ortalama puan farkı (verim).
- **Kayıp:** baseline puan alıyor, aday 0.
- **Kurtarma:** tersi.
- **real:** gerçek case15 dokulu kütüphaneler (t, p, s, g, h).
- **dev:** geliştirme tohumları 101–109, 32 130 vaka.
- **taze:** ayar sırasında hiç bakılmamış tohumlar.

### 4.1 F, P ve topluluk ayrı ayrı (dev, v43a'ya göre)
| Varyant | Es | kayıp | kurtarma | okuma (Q) |
|---|---|---|---|---|
| v43a + P | +4.09 | 7 | 2 | 84.8 → 82.2 |
| v43a + F | +7.10 | 12 | 13 | → 78.7 |
| v43a + F + P | +11.14 | 18 | 15 | → 76.1 |
| v44 (topluluk) | +1.58 | 6 | 76 | → 84.8 |
| v45 (topluluk + F + P) | +12.73 | 24 | 85 | → 76.1 |
| **v43a + F + P + 2 koruma** | +9.75 | **7** | 18 | — |
| v45 + 2 koruma | +11.34 | 12 | 88 | — |

Korumalar F/P kayıplarının yaklaşık yarısını kaldırıyor; bedeli Es'te ≈ −1.4.

### 4.2 Koruma eşikleri (dev)
| Baskınlık marjı (F atlandığında) | Es | kayıp | real kayıp/kurt. |
|---|---|---|---|
| 0.01 (v43a) | +12.73 | 24 | 9/21 |
| 0.03 | +12.18 | 20 | 5/23 |
| **0.05** | +11.63 | 17 | 3/25 |
| 0.08 | +10.97 | 17 | 3/25 |

| P koruması (σ/h ≥ G'de P kapalı) | Es | kayıp | kalibratör |
|---|---|---|---|
| yok | +12.73 | 24 | +19.0 |
| 0.05 | +10.96 | 11 | +21.5 |
| **0.08** | +11.34 | 12 | +21.9 |

### 4.3 Z2 eşiği (dev, korumalı, v43a'ya göre)
| dgate eşiği | kayıp | kurtarma | real kayıp/kurt. |
|---|---|---|---|
| 0.6 (takımın) | 45 | 697 | 15/77 |
| 0.7 | 36 | 618 | 11/71 |
| **0.8** | 26 | 534 | 8/64 |
| 0.9 | 19 | 426 | 7/52 |
| Z2 kapalı | 17 | 150 | 6/40 |

### 4.4 Taze tohum doğrulaması (v43a'ya göre)
| Aday | Tohum | Es | kayıp | kurtarma | real kayıp/kurt. |
|---|---|---|---|---|---|
| v45 | 201–203 | +12.93 | 9 | 33 | 4/6 |
| v46_43aFPguard | 201–203 | +9.69 | 3 | 10 | 0/6 |
| v46_45guard | 201–203 | +11.50 | 5 | 38 | 2/11 |
| v47_yeniguard | 301–303 | +11.6 | 15 | 219 | 5/21 |
| **v47_yeniguard_dl08** | 301–303 | +11.6 | 11 | 173 | 4/19 |

Bütün adaylarda case15 = 2819 (v43a ile aynı), 135 uç durumda yeni sıfır yok, en fazla 199 okuma, en yavaş vaka < 1 s.

### 4.5 Platform ablasyonu (gerçek sonuçlar)
| Karşılaştırma | Ölçülen etki |
|---|---|
| v46_43aFPguard − v43a | **+12.0** (F + P + korumalar) |
| v46_45guard_pg05 − v46_43aFPguard | **+0.2** (topluluk ≈ 0) |
| v47_yeniguard − v46_43aFPguard | **+17.7** (Z1 + Z2) |
| v47_yeniguard_dl08 − v47_yeniguard | **+3.0** (Z2 eşiği 0.6 → 0.8) |

---

## 5. Yerel testten platform tahmini (kalibratör)

Yerel puan farkı platforma doğrudan yansımıyor. Platform puanı bilinen 19 sürüme (v31 sonrası) oturtulan doğrusal model (kal2):

```
Δplatform ≈ 1.26·Es − 6.07·Ls − 1.65·Lm + 0.60·Ws
```

- **Ls / Lm:** tek / çok tepeli vakalarda kayıp oranı × 2400
- **Ws:** tek tepeli kurtarma oranı × 2400
- **Doğruluk:** LOO-RMSE ≈ 16 puan. Son üç sürümü ±5 içinde izliyor (v46 +10.5 tahmin / +12.0 gerçek; dl08 +27.3 / +32.7).
- **Ders:** Platform tek tepe kurtarmalarını ödüllendiriyor, ama **bir tek tepe kaybı ≈ 10 kurtarmaya bedel.**

---

## 6. Denenip bırakılanlar

| Deneme | Sonuç |
|---|---|
| P eşiğini düşürmek | 0.0003'ün altında kapı hiçbir şey yapmıyor; eşikle düzeltilemez |
| Rafine kapısını (sağ-yalnız) gevşetmek: 0.9 → 0.8…0.5 | Yapılı tepelerde (çift tepe, dalgalanma) hedefi kaçırıyor |
| Rafine kapısına sol baskınlık koruması | Kazancı siliyor |
| Z1 eşiği < 0.9 | Kurtarma artıyor ama kayıplar daha pahalı; kalibratörde negatif |
| Z2 eşiği 0.85 / 0.9 | Monoton azalan dizilerde yeni sıfır |
| Tarama adımlarını değiştirmek (başlangıç adımı, zemin 6σ → 8σ, anlamsızken büyük adım) | **Felaket** (yüzlerce kayıp). Bütün modeller bu adım politikasıyla eğitildiği için onları dağılım dışına itiyor |
| F / marj / P eşiklerini dl08 üzerinde yeniden taramak | ±0.6 puan; yerel optimumdalar |

---

## 7. Riskler ve açık sorular

1. **Gizli test kümesine uyum:** Z2 eşiği gibi bazı ayarlar doğrudan platform sonucuna bakılarak seçildi. Final sıralama başka bir veri kümesiyle yapılırsa bu kazancın bir kısmı kaybolabilir.
2. **F/P/Z1/Z2 modellerinin eğitim kodu klasörde yok.** Nasıl eğitildikleri (veri, tohum, etiket) belgelenmemiş; yeniden eğitim ve doğrulama bu yüzden zor.
3. **Kalan sıfırlar** (dev, dl08): %65 "asıl tepeye varmadan durdu" (uzak, daha yüksek tepe), %31 "aşım ≥ 200" (düşük kontrast, monoton azalan). lib8 (geniş kambur + uzak tepe) rejiminde sıfır oranı %45.
4. **`yeni/solution_v51a.py`:** Klasörde, yeniden eğitilmiş bir Z2 modeli içeren bir sürüm daha var (eşik 0.8, **korumalar yok**). Ajan bunu değerlendirmedi; kaynağı ve platform puanı bilinmiyor.

## 8. Sıradaki büyük kaldıraçlar
1. F/P/Z1/Z2'yi yeni kalibratörün faydasıyla yeniden eğitmek (şablon: `ajan/kod/z1collect.py`, `z1train.py`).
2. Tarama adım politikasını yeniden tasarlamak ve bütün model yığınını yeniden eğitmek. Tepeden uzak bölgede vaka başına ≈ 26 okuma harcanıyor.
3. lib8 (uzak tepe) rejimi.

---

## 9. Bu zip'in içeriği

| Yol | İçerik |
|---|---|
| `README.md` | Bu belge |
| `adaylar/solution_v47_yeniguard_dl08.py` | **Şu anki en iyi (platform 2276.7)** |
| `adaylar/solution_v47_yeniguard.py` | Z2 eşiği 0.6 (platform 2273.7) |
| `adaylar/solution_v46_43aFPguard.py` + `.md` | v43a + F + P + korumalar (platform 2256.0) |
| `adaylar/solution_v46_45guard*.py` + `.md` | v45 + korumalar (`_pg05`: platform 2256.2) |
| `adaylar/solution_v46_43aFPguard_pg05.py` | Yedek (P koruması 0.05) |
| `adaylar/solution_v47_yeniguard_dl09.py`, `_z2off.py` | **Gönderilmemeli** (uç durumlarda yeni sıfır) |
| `adaylar/solution_v48_z1b09_SONDA.py` | dl08 + Z1b, düşük riskli sonda |
| `takim_surumleri/solution_v45_fgate_pgate.py` | Takımın v45'i (F + P, korumasız) |
| `takim_surumleri/solution_vNEW.py` | Takımın v45 + Z1 + Z2 sürümü (korumasız) |
| `takim_surumleri/solution_v51a.py` | Yeniden eğitilmiş Z2, korumasız, değerlendirilmedi |
| `ajan/OZET.md`, `ajan/GUNLUK.md` | Ajanın karar özeti ve tam deney günlüğü (D0–D16) |
| `ajan/AJAN_PROMPT.md` | Ajanın talimatı |
| `ajan/kod/` | Değerlendirme (`ev.py`), varyant üretimi (`mk.py`, `patches.py`), kontroller (`kontrol.py`), kalibratör (`kalib.py`, `kfit.py`), Z1b eğitimi (`z1collect.py`, `z1train.py`, `z1build.py`), teşhis scriptleri |
| `ajan/sonuclar/` | Ablasyon çıktıları (txt) ve kalibrasyon verisi (json) |

Çalıştırmak için ana repoya ihtiyaç var (`5_kod/fhx.py`, `lib*.py`, `2_resmi_kit/`). Aday dosyalar ise tek başına çalışır: `python interactor.py usecase -- python solution_v47_yeniguard_dl08.py`.
