# Yeni kütüphane ve taşınabilir eğitim mekanizması (öneri)

**Tarih:** 2026-10-20. **Dal:** `uygar`. **Durum:** tasarım; kod henüz yazılmadı.

**Amaç:** sentetik kütüphanelerin public/private'ı temsil etmemesinden doğan iki sorunu çözmek: **aşırı temkinli modeller** ve **taşınmayan kazançlar**. Public'e kalibre etmeden, gerçek veriye daha iyi genellenen bir değerlendirme ve eğitim düzeni kurmak.

İlgili belgeler: `docs/README_kalan_sifir.md` (kalan sıfır), `docs/platform_skorlari.md` (bütün skorlar), ana `README.md` bölüm 2–3 (kalibrasyon dersleri, mevcut mimari).

---

## 0. Özet

- **Sorun:** Yerel kütüphaneler public'ten çok daha zor ve farklı dağılımlı. v82'nin sıfır oranı yerelde %6–41, public'te %1.2. Modeller düşmanca ailelere göre eğitildiği için temiz vakalarda gereksiz okuma ve aşım yapıyor.
- **Puanların yeri:** v82, hedefe gitmek için zorunlu yolun dışında vaka başına ≈ 205 puan kaybediyor; 2560 alan bir takım ≈ 75. Kalan fark sıfırlardan değil, **verimden** geliyor.
- **Öneri 1, yeni kütüphane (`lib9`):** problem metnindeki sahne türlerine ve fiziksel odak eğrisi modellerine dayanan, geniş rastgeleleştirilmiş, **uzun kayıtlardan kesitlenen** bir üretici.
- **Öneri 2, taşınabilir eğitim:**
  - fiziksel ve ölçeksiz feature'lar;
  - karşı-olgusal etiketler (mevcut yöntem korunur);
  - monotonluk kısıtları;
  - grup dengeli ağırlıklar;
  - **en kötü grup** ölçütüyle ve "bir üreticiyi / kütüphaneyi dışarıda bırak" doğrulamasıyla kabul.
- **Kalibrasyon ilkesi:** üretici ve model public vakalarına uydurulmaz. Public'ten bilinen toplu bilgiler yalnız **geçer/kalır testi** olarak kullanılır (bölüm 4).

---

## 1. Neden: veri temsiliyeti sorunu (ölçüldü)

### 1.1 Hedef konumu dağılımı
Public tarafı dilim sondalarından [KESİN] (`docs/platform_skorlari.md`, gönderim 46073–46081); yerel tarafı 8 880 vakadan (r, t, p, s, h, g; tohum 9501, 9502, 9601–9604).

| Hedef | 0–166 | 167–333 | 334–500 | 501–667 | 668–834 | 835–999 | v82 sıfır oranı |
|---|---|---|---|---|---|---|---|
| **Public (82)** | **34%** | 6% | 18% | **40%** | 1% | 0% | **1.2%** |
| Yerel, hepsi | 30% | 24% | 22% | 14% | 8% | 2% | 12.9% |
| r | 35% | 21% | 21% | 13% | 8% | 2% | 9.5% |
| t | 25% | 25% | 23% | 16% | 9% | 2% | 13.7% |
| p | 47% | 18% | 18% | 9% | 5% | 3% | 5.8% |
| s | 22% | 27% | 28% | 15% | 7% | 1% | 1.5% |
| h | 11% | 33% | 29% | 18% | 8% | 2% | 40.7% |
| g | 24% | 33% | 23% | 14% | 6% | 0% | 22.2% |

### 1.2 Konuma göre ağırlıklandırmak yetmiyor
- Yerel skoru public'in konum histogramına göre ağırlıklandırınca tahmin 2178'den **2149'a düşüyor**; gerçek public skoru 2400.5.
- Yani fark hedefin **nerede** olduğundan değil, vakanın **ne kadar zor** olduğundan geliyor.
- Yerelde hedefi 501–667'de olan vakaların ortalaması 1859; public'te bu dilim vakaların %40'ı ve ortalama yine 2400 civarında.

### 1.3 Verim payı

| | Değer |
|---|---|
| Hedefe doğrudan gidip park eden kâhin (public hedef dağılımında) | ≈ **2635** |
| v82 başarılılarının public ortalaması | ≈ 2430 → zorunlu yol dışı kayıp ≈ **205** |
| 2560 alan takım | zorunlu yol dışı kayıp ≈ **75** |
| v82 yerel kayıp dağılımı (başarılılar) | Q 62 + fazla yol 57 + 30R 37 + aşım 26 |

### 1.4 Geçmişten dersler (ana README)
- o/r kütüphanelerinde görülen kazançlar platforma taşınmadı (v53b meta-kapısı −2).
- LSX'in +44'lük public kazancı yerelde yalnız r'de görünüyordu.
- Kapı gevşetmeleri platformda net negatif çıktı: v64 −80.7, v68 −27.9, v81 −21.2.
- h kütüphanesi (`kod/regime.py` → `lib8`) **tek bir gizli vakayı** taklit ediyor; bu yüzden sıfır oranı %40.7. Dağılımı değil, bir vakayı temsil ediyor.

---

## 2. Yeni kütüphane `lib9`: tasarım

### 2.1 İlkeler
1. **Fizikten ve problem metninden üret, public vakalarından değil.**
   Problem metni: *"sliced from real-world data … low-light noise scenes, moving-object scenes, foreground/background scenes"*.
2. **Çoğunluğu temsil et.** Temiz vakalar baskın olsun; zor vakalar gerçekçi oranda kalsın.
3. **Geniş rastgeleleştir** (domain randomization). Bilmediğimiz her parametre geniş bir önselden çekilir, dar bir değere sabitlenmez.
4. **Kesitle.** Önce uzun bir "kayıt" üret, sonra n uzunluğunda kesitler al. Hedef konumu dağılımı ve kardeş vakalar bu süreçten kendiliğinden çıkar; histogram elle kodlanmaz.

### 2.2 Üretim hattı

```
kayıt üret (uzunluk L ∈ [1500, 4000])
  └─ sahne seç (ağırlıklı karışım, 2.3)
  └─ odak eğrisi bileşenleri (tepe biçimleri, 2.4)
  └─ taban + doku (2.5)
  └─ gürültü (2.6)
kesitle: n ∈ [400, 1000] düzgün, ofset ∈ [0, L - n] düzgün; bir kayıttan k ∈ {1, 2, 3} kesit
dönüştür: kazanç, ofset, tamsayıya yuvarla, negatifleri 0'a kırp
etiket: hedef = argmax (eşitlikte ortaya en yakın); problem tanımıyla aynı
```

### 2.3 Sahne türleri (karışım)

| Sahne | Yapı | Rastgeleleştirilen | Başlangıç ağırlığı |
|---|---|---|---|
| **Temiz tek tepe** | tek odak tepesi | genişlik, yükseklik, asimetri, SNR | 0.45 |
| **Ön plan / arka plan** | farklı odak konumlarında iki tepe | yükseklik oranı U(0.3, 1.0), aralarındaki mesafe U(50, 600), genişlik oranı | 0.20 |
| **Hareketli nesne** | tarama sırasında kısa süreli tümsek ya da seviye kayması | konum, süre U(3, 80), genlik U(0.1, 0.8)·tepe, işaret | 0.15 |
| **Düşük ışık** | düşük sayımlı Poisson baskın gürültü | sayım ölçeği (log-düzgün), okuma gürültüsü | 0.15 |
| **Karanlık / doygun bölge** | sıfıra yakın bölgeler ya da tavana dayanan plato | konum, uzunluk | 0.05 |

Ağırlıklar **fiziksel gerekçeyle** seçilir, public'e uydurularak değil. Değiştirilirse gerekçesiyle kaydedilir.

### 2.4 Tepe biçimleri
- Lorentz: `A / (1 + ((x - c) / w)^2)`.
- Gauss: `A · exp(-(x - c)^2 / (2 w^2))`.
- Pseudo-Voigt: `η · Lorentz + (1 - η) · Gauss`, η ∈ U(0, 1).
- Asimetri: sol ve sağ genişlik ayrı, oran ∈ U(0.6, 1.6).
- Genişlik w: log-düzgün [2, 150]. Dar tepeler (w < adım) bilinçli olarak dahil, ama düşük oranda.
- Ek seçenekler: plato (tepe çevresinde doyma) ve yan loblar (sinc² benzeri, küçük genlikle).

### 2.5 Taban ve doku
- Taban: sabit, doğrusal eğim ya da yavaş dalgalı (düşük frekanslı sinüs veya rastgele yürüyüş, yumuşatılmış).
- Gerçek doku: case15'in (`datasets/starter_kit_data/usecase/case15.txt`) eğilimden arındırılmış ince yapısı. Ölçeklenip kaydırılarak çarpımsal ya da toplamsal eklenir. `lib3` bunu zaten yapıyor; aynı makine yeniden kullanılır.

### 2.6 Gürültü
- **Poisson + okuma gürültüsü:** `y = Poisson(s · f(x)) / s + N(0, σ_r²)`. s, sayım ölçeği (düşük ışıkta küçük).
- Ek seçenekler: dürtüsel gürültü (seyrek tek örneklik sıçramalar), komşu örnekler arasında ilinti (AR(1)).
- SNR'nin (tepe yüksekliği / gürültü) geniş bir log-düzgün aralığı kapsaması gerekir.

### 2.7 Aileler ve tohumlar
- Her sahne türü bir aile: `L9_temiz`, `L9_onarka`, `L9_hareket`, `L9_dusukisik`, `L9_karanlik`.
- Diğer kütüphanelerle aynı arayüz: `make(family, seed, count)`, `FAMILIES`.
- `fhx.LIBS`'e `"n": lib9` olarak eklenir.
- Tohum düzeni mevcut kütüphanelerle aynı. Eğitim, eşik seçimi ve son test için ayrı tohum blokları kullanılır.

### 2.8 İkinci, bağımsız üretici (`lib9b`)
- Model üreticinin yan ürünlerini ezberleyebilir. Buna karşı farklı bir yaklaşımla ikinci bir üretici yazılır.
- Örneğin tepe ve taban, ayrı ayrı bileşenler yerine yumuşatılmış rastgele süreçlerden (Gauss süreci örnekleri) üretilir; gürültü modeli farklı parametrelenir.
- Doğrulamada "bir üreticiyi dışarıda bırak" kullanılır (bölüm 5.4).

---

## 3. Akıl sağlığı testleri (hedef değil, alarm)
Üretici bu aralıkların çok dışına düşüyorsa fazla düşmanca ya da fazla kolaydır; **fiziksel** bir nedeni bulunup düzeltilir.

| Ölçüt (v82 ile) | Kabul aralığı |
|---|---|
| Sıfır oranı | %0.5 – 4 |
| Başarılıların ortalaması | 2380 – 2480 |
| Zorunlu yol dışı kayıp | 150 – 260 |
| Kardeş vaka oranı (aynı kayıttan ≥ 2 kesit) | > 0 (kesitleme çalışıyor mu) |

Public hedef histogramı (34 / 6 / 18 / 40 / 1 / 0) **hedef olarak kullanılmaz**. Büyük olasılıkla public'teki birkaç kayda özgü; private'ta farklı olabilir.

---

## 4. Geçmiş platform skorlarıyla doğrulama

**Fikir:** iyi bir kütüphane, platformun sürümler arasında gördüğü farkları yeniden üretir. Elimizde `docs/platform_skorlari.md`'de ≈ 90 skor satırı var. Bunların bir kısmı sonda, bir kısmı politika sürümü.

### 4.1 Kurgu
- **Sürüm seti:** dosyası repoda bulunan politika sürümleri. `_SONDA` dosyaları hariç, v80 için `git show origin/ayhanMeherrem:...` kullanılır.
- **Ölçüm:** her sürümün her kütüphanedeki ortalama skoru, ≥ 5 000 vaka.
- **Metrikler:**
  - sürümler arası sıralama korelasyonu (Spearman ρ, platform ile kütüphane arasında);
  - fark tahmini: platformda |Δ| > 5 olan sürüm çiftlerinde işaret doğruluğu;
  - Δplatform ≈ a·Δkütüphane regresyonunun eğimi ve R².
- **Kıyas çizgisi:** aynı metrikler mevcut kütüphaneler (r, t, p, s, h, g ve bunların karışımları) için de hesaplanır.

### 4.2 Kalibrasyon ilkesiyle uyum
- **Katı mod (varsayılan):** üretici yalnız fizik ve problem metnine göre kurulur. Geçmiş skorlar **yalnız sonuçta, geçer/kalır** testi olarak bakılır. Testi geçmezse üretici fiziksel gerekçeyle değiştirilir, skorlara uydurularak değil.
- **Gevşek mod (gerekirse, açıkça kararla):** karışım ağırlıkları sürümlerin kronolojik ilk yarısına göre seçilir; ikinci yarıda test edilir. Bu simülatör kalibrasyonudur, model kalibrasyonu değil. Ama public'e dolaylı uyum riskini taşır; yalnız tutulan yarıdaki başarıya güvenilir.

### 4.3 Başarı ölçütü
`lib9`, tutulan sürümlerde mevcut en iyi kütüphane karışımından **daha iyi** sıralama korelasyonu ve fark işaret doğruluğu vermeli. Vermiyorsa ana değerlendirme kütüphanesi yapılmaz.

---

## 5. Taşınabilir eğitim mekanizması

### 5.1 Korunan kısım: karşı-olgusal etiketleme
Mevcut kapı eğitim yöntemi aynen kalır (ana README bölüm 3):
1. Mevcut politika altında karar anları kaydedilir.
2. Her olay karşı kararla yeniden oynatılır. Etiket A = puan(alternatif) − puan(politika); kesin, gürültüsüz.
3. Model eğitilir, eşik taze tohumlarda seçilir.

Şablon: `kod/escollect.py` → `kod/estrain.py` → `kod/gen56.py`.

Etiketler kesin olduğu için **etiket gürültüsüne dayanıklı yöntemlere** (unpoisoning, co-teaching) gerek yok. Sorun etiket değil, örneklerin temsiliyeti.

### 5.2 Feature'lar: taşınabilirlik ilkeleri
1. **Parlaklığa değişmezlik:** sağlam taban ve ölçek, (değer − medyan) / MAD; yükseklikler oran ya da log oran olarak.
2. **Gürültüyü dengeleyen dönüşüm:** Anscombe (√) ya da log uzayında hesap. Poisson baskın gürültüde her parlaklıkta aynı ölçek.
3. **Konuma değişmezlik:** mutlak konum ve n yerine adım, tahmini tepe genişliği ve kalan aşım bütçesi birimleri.
4. **Değer yerine sıra:** Kendall / Spearman eğilimleri, okunanlar içinde sıra. Monoton bozulmalara değişmez.
5. **Belirsizlik:** her tahminin yanında standart sapması (Gauss-Newton Jacobian'ından Laplace yaklaşımı).
6. **Maliyet birimi:** puan kuralı public ve private'ta aynı; maliyet cinsinden feature'lar anlamını korur.

**Kaçınılacaklar:** mutlak n, mutlak konum, ham değer, adım boyunun yan ürünleri.

### 5.3 Feature aileleri (`kod/ozellik/`, saf stdlib)

| Aile | Feature'lar |
|---|---|
| **Fiziksel uydurma** (Lorentz / Gauss / log-parabol, Huber kaybı, 3–6 Gauss-Newton adımı) | tahmini tepe yeri − şu anki konum (genişlik biriminde) ve belirsizliği; tahmini tepe / en iyi okuma; genişlik ve belirsizliği; Lorentz − Gauss uyum farkı; artıklar / σ |
| **Model karşılaştırma** | 1 tepe ile 2 tepe uydurmasının BIC farkı; "tepe geride" ile "tepe ileride" log olabilirlik oranı |
| **Karar maliyeti** | en iyi okumaya ve tahmini tepeye göre kalan aşım bütçesi (200 − mesafe); geri dönüşün D + 30R maliyeti; kalan Q ve R bütçesi |
| **Sıra / eğilim** | son k okumada Kendall τ (k = 4, 8, 16); en iyinin son değiştiği yerden bu yana geçen adım; yarı yükseklik üstündeki okumaların oranı |
| **Çok ölçekli şekil** | farklı pencerelerde eğim ve eğrilik (adım biriminde); σ biriminde belirginlik |
| **Boşluk riski** | yüksek bölgedeki en büyük okuma boşluğu / tahmini genişlik; genişlik önseli altında "bir boşlukta en iyiden yüksek değer" olasılığı |
| **Erken tümsek** | geride kalan tümseğin σ birimindeki belirginliği; ileriki tümsekle log yükseklik oranı; tümseğe göre kalan aşım bütçesi |

Çalışma süresi hedefi: karar başına < 2 ms, vaka başına < 0.5 s (sınır 10 s).

### 5.4 Taşınabilirlik tanısı (feature seçimi)
Her feature için:
1. **Kütüphaneler arası adversarial validation:** feature'lardan "örnek hangi kütüphane/üreticiden?" sorusunu tahmin eden sınıflandırıcı. Kütüphaneyi çok iyi ele veren ama karar için az bilgi taşıyan feature şüphelidir; normalize edilir ya da atılır.
2. **Bozulma testi:** rastgele kazanç ve ofset, Poisson gürültü, eğik taban, asimetri. Feature değerindeki oynama ölçülür; az oynayan tercih edilir.
3. **Dışarıda bırakma katkısı:** feature eklenince/çıkarılınca LOLO ve "bir üreticiyi dışarıda bırak" sonuçları.
4. **Kararlılık seçimi:** katlar arasında tutarlı biçimde önemli çıkanlar tutulur.

Çıktı: `kod/ozellik/tani_tablosu.csv`, her feature için tut / normalize et / at kararı.

### 5.5 Model ve eğitim
- **Model:** LightGBM (ya da mevcut GBM), eğitim sonrası `kod/gbmexport.py` ile saf Python ağaçlarına aktarılır.
- **Monotonluk kısıtları:** yönü fizikten belli feature'larda (`monotone_constraints`). Örnek: geride kalan tepenin belirginliği arttıkça "dur" değeri azalmamalı; kalan aşım bütçesi azaldıkça "devam" değeri artmamalı.
- **Hedef:** sınıflandırma değil, karşı-olgusal değer A üzerinde regresyon ya da ağırlıklı sınıflandırma. Vaka kaybına yüksek ağırlık mevcut düzende olduğu gibi kalır (×5–8).
- **Grup dengeli ağırlıklar:** her (kütüphane, aile) grubu toplam ağırlıkta eşit pay alır. Düşmanca ailelerin eğitimi domine etmesi engellenir.
- **AdaBoost tarzı yeniden ağırlıklandırma kullanılmaz.** Yanlış sınıflananlara ağırlık vermek bizde sentetik düşmanca ailelere ağırlık vermek demek; aşırı temkini büyütür.
- **Uzman ağı (bölge başına ayrı model):** varsayılan olarak yok. Bölge bilgisi feature olarak verilir. Uzman modeller yalnız tek modele karşı en kötü grup ölçütünde açıkça kazanırsa eklenir.

### 5.6 Doğrulama ve kabul

| Adım | Ölçüt |
|---|---|
| Kütüphane / aile / üretici dışarıda bırakma | Ortalama değil **en kötü grup** iyileşmeli ya da kötüleşmemeli (Group DRO fikri, Sagawa ve ark. 2020) |
| Koruma kütüphaneleri (r, t, p, s, h, g) | Gerçek doku kütüphanelerinde (t, p, h) **tek bir yeni başarılı-kaybı varsa red** (ana README kural 7) |
| `lib9` + `lib9b` | Verim (ortalama skor) artmalı; sıfır oranı artmamalı |
| Geçmiş skor testi (bölüm 4) | Değişikliğin yönü, geçmişte benzer değişikliklerin platformdaki yönüyle çelişmemeli |
| Eşik seçimi | Eğitimde kullanılmamış taze tohum bloğunda |
| Teknik | `kod/techcheck.py` temiz; vaka başına süre < 1 s |

### 5.7 Platforma çıkış
- Gönderim ancak bütün yerel ölçütler geçtikten sonra yapılır.
- Başarılı vakayı öldürebilecek her yeni tetik için önce **sayaç sondası** (sayaç-önce kuralı, `docs/README_sifir_vakasi.md`).
- Platform skoru yalnız sonuç olarak kaydedilir; modele ya da üreticiye geri beslenmez (katı mod).

---

## 6. Aşamalı plan

| Aşama | İş | Çıktı | Bağımlılık |
|---|---|---|---|
| 0 | **Kıyas düzeneği:** mevcut kütüphanelerin geçmiş platform farklarını ne kadar iyi tahmin ettiği | `kod/kutuphane/gecmis_test.py`, kıyas tablosu | — |
| 1 | `lib9` üretici v1: sahneler, tepe biçimleri, gürültü, kesitleme | `kod/lib9.py`, `kod/kutuphane/uretici.py` | — |
| 2 | Akıl sağlığı (bölüm 3) + geçmiş skor testi (bölüm 4); gerekirse fiziksel düzeltme | rapor | 0, 1 |
| 3 | Bağımsız ikinci üretici `lib9b` | `kod/lib9b.py` | 1 |
| 4 | Feature modülü + taşınabilirlik tanısı | `kod/ozellik/`, `tani_tablosu.csv` | 1 |
| 5 | Karar anı veri setleri: mevcut toplayıcılar + yeni feature'lar, `lib9`/`lib9b` + koruma kütüphaneleri | `*.npz` (depoya konmaz, komutla üretilir) | 4 |
| 6 | Gelişmiş modelin kapılarını yeniden eğitmek: monotonluk, grup dengesi, en kötü grup kabulü | yeni sürüm | 5 + gelişmiş modelin kodu |
| 7 | Sayaç → platform | skor kaydı | 6 |

Aşama 0–5 v82 üzerinde yürütülebilir. Aşama 6 için gelişmiş modelin kodu repoya eklenmeli.

---

## 7. Riskler ve sınırlar

1. **Üretici ezberi.** Model `lib9`'un yan ürünlerini öğrenebilir. Önlemler: `lib9b`, "bir üreticiyi dışarıda bırak", bozulma testleri.
2. **Tanımlanamazlık.** Public hakkında bilinen birkaç marjinal (hedef histogramı, sıfır oranı, ortalama) birçok kütüphaneyle uyumlu. `lib9` yine bizim fiziksel varsayımlarımızı taşır. Geçmiş skor testi bu varsayımları sınamanın tek nesnel yolu.
3. **Etkin örneklem küçük.** Public'te kardeş vakalar var. Etkin örneklem 82'den küçük, private farklı kayıtlar içerebilir. Bu yüzden public'e özgü histogramlar üreticiye konmaz.
4. **Gizli kalibrasyon.** Gevşek mod (4.2) açıkça seçilmedikçe skorlara göre ayar yapılmaz.
5. **Bilgi sınırı.** Adımdan dar tepeler okunmadan görülemez (`docs/README_kalan_sifir.md` bölüm 7). Hiçbir feature ya da kütüphane bunu tek başına çözmez; yalnız sık okuma maliyetinin nerede değdiğini daha iyi seçmemizi sağlar.

---

## 8. Dosya düzeni (önerilen)

| Yol | İçerik |
|---|---|
| `kod/lib9.py`, `kod/lib9b.py` | Yeni kütüphaneler (`FAMILIES`, `make(family, seed, count)`) |
| `kod/kutuphane/uretici.py` | Kayıt üretimi, sahneler, tepe biçimleri, gürültü, kesitleme |
| `kod/kutuphane/akil_sagligi.py` | Bölüm 3 testleri |
| `kod/kutuphane/gecmis_test.py` | Bölüm 4: sürüm × kütüphane skor matrisi, ρ, işaret doğruluğu, regresyon |
| `kod/ozellik/uydurma.py` | Lorentz / Gauss / log-parabol uydurma (Huber, Gauss-Newton, belirsizlik) |
| `kod/ozellik/ozellikler.py` | Bölüm 5.3 feature aileleri |
| `kod/ozellik/tani.py` | Bölüm 5.4 taşınabilirlik tanısı |
| `kod/egitim/` | Toplayıcı → eğitim → dışa aktarım (mevcut şablonun yeni feature'lı sürümü) |

---

## 9. Kaynaklar

- **Domain randomization:** Tobin ve ark., "Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World", IROS 2017.
- **Kovaryat kayması ve importance weighting:** Shimodaira, "Improving predictive inference under covariate shift by weighting the log-likelihood function", 2000. Sugiyama ve ark., KLIEP, 2007.
- **En kötü grup ölçütü:** Sagawa ve ark., "Distributionally Robust Neural Networks for Group Shifts" (Group DRO), ICLR 2020.
- **Durum uzaylı Gauss süreci** (saf Python'da O(n) belirsizlik için): Hartikainen ve Särkkä, "Kalman filtering and smoothing solutions to temporal Gaussian process regression models", 2010.
- **Hareket maliyetli Bayesçi optimizasyon:** Folch ve ark., "SnAKe: Bayesian Optimization with Pathwise Exploration", NeurIPS 2022.
- **Anscombe dönüşümü** (Poisson gürültüde varyans dengeleme): Anscombe, 1948.
