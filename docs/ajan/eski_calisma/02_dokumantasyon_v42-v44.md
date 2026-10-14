# Focus Hunter: v42–v44 çalışma dokümantasyonu (11 Ekim 2026)

Bu belge v41'den sonra eklenen, yapılan ve denenen her şeyi kaydediyor. Bileşenlerin tek tek katkısı ayrı raporda: `ABLATION_RAPORU_v42_v44.md`.

## 1. Başlangıç noktası

**v41_y2_tl08 (katmanlı algı).** v34b veto yığını (L1), avantaj kapısı (L3, TL 0.8) ve öğrenilmiş erken durma (L2).
- Platform: v34b'ye göre +24.8, yani ≈ 2243.3.
- Eşik ekseni doydu: her 0.05 adım +2.3 → +1.2 → +0.5.

**Kalan kayıp, başarılı tek tepe vakası başına ≈ 218 puan:**
- okuma 74 (bunun 47.5'i tepeye yaklaşırken),
- fazladan motor yolu 71,
- yön değişimi 43,
- aşım 30.

Fazladan yolun çoğu aşımın sonucu: tepeyi geçip geri dönmek yola ≈ 2·O ekliyor.

## 2. Platform sonuçları (bu çalışmanın gönderimleri)

| Gönderim | İçerik | Platform | v41'e göre |
|---|---|---|---|
| 41048 v42a_temkinli | v41 + erken durma (3 modelli uzlaşma topluluğu, TA 0.9, baskınlık koruması) + rafine kapısı | 2216.4 | −26.9 |
| 41049 v42b_dengeli | aynı, tek model (daha agresif) | 2190.2 | −53.1 |
| 41070 v43a_rafinekapisi | v41 + yalnızca rafine kapısı | **2244.0** | **+0.7 (yeni en iyi)** |
| 41071 v43b_ufuksonrasi | v42a'nın erken durması yalnızca tepeden ≥90 sonra | 2212.6 | −30.7 |
| v44_lib8topluluk | v43a + lib8 ile yeniden eğitilmiş erken durma | gönderilmedi | — |

**Okuma:**
1. Tepeye yakın, yerel kararları (rafine) simülasyon tam doğru öngörüyor: +0.7 yerel, +0.7 platform.
2. Tepeden sonra erken durmak platformda her biçimde ≈1 vaka (≈24–31 puan) kaybettiriyor. ufuk 70 (v30a) de aynı büyüklükte kaybetmişti (−27).
3. v42a − v43b = +3.8. 90'dan önceki durmalar tek başına hafif pozitif; kaybın kaynağı ≥90 bölgesi ya da ortak bir gizli vaka.

## 3. Eklenenler

### 3.1 Sayısal tepe fiti (`gen42.py → pfit`)
Tepe bölgesindeki örneklere log(y − taban) üzerinden ağırlıklı ikinci derece fit oturtuluyor; Gauss tepe log uzayında tam paraboldür.

Bölge: en iyi noktanın etrafında, değeri taban + 0.35·yükseklik üstünde kalan ardışık örnekler, en fazla 6·max_step uzaklıkta.

10 özellik:
- fit geçerli mi;
- fit edilen tepenin kaç genişlik gerisindeyiz;
- tepe kayması;
- genişlik;
- ağırlıklı artık;
- sağ kuyruğun Gauss kuyruğundan en büyük ve son fazlası (omuz ya da ikinci tepe işareti);
- yarı yükseklikte asimetri;
- nokta sayısı;
- d / 5w.

`rfeat` ise rafine anı için 11 özellik daha ekliyor: komşu boşlukları (yerel σ cinsinden), solda bilinen nokta sayısı, σ/h, en iyinin dolgudan gelip gelmediği.

### 3.2 Öğretmen etiketleri: çatallanan karşı-olgusal oynatma (`collect42.py`)
- Politika bir kez oynatılıyor.
- Tepe sonrası örneklenen adımlarda arama nesnesi kopyalanıp (deepcopy) o anda rafine ediliyor; bu, kancanın "stop" döndürmesiyle birebir aynı. Sonuç `s_stop`.
- Rafine anında da durum `right_only=True` ile çatallanıyor. Sonuç `s_right`.
- Tam yeniden oynatma gerekmiyor. Vaka başına ≈25 ms; 22 bin vaka ≈ 8 dk.

### 3.3 Avantaj tabanlı erken durma, L4 (`train42.py`, `build42.py`)
- **Girdi:** 16 tarama özelliği, 10 fit özelliği ve 4 logit (veto1, veto2, stop, avantaj).
- **Etiket:** A = s_stop − s_main. İki taraf da başarılıysa tam ağırlık; biri sıfırsa b_rel ile ölçekli (a/b kuramı: b/a ≈ 0.15; kullanılan 0.5).
- **Ağırlıklandırma:** maliyete duyarlı GBM (150 ağaç, derinlik 3, yaprak 50). Kütüphaneler eşit, aileler kendi kütüphaneleri içinde eşit ağırlıkta.
- **Uygulama:** yalnızca veto yokken ve d ≥ 2 iken çalışıyor; P > TA ise "stop".
- **Rejim koruması:** logbaskınlık ≥ 0.4, yani en iyi değer tabanın ≥ 1.5 katı.
- **Uzlaşma topluluğu:** üç model, her biri bir kütüphane dışarıda bırakılarak eğitiliyor (o, r, x). Duruş için üçünün de onayı gerekiyor (logit minimumu).

### 3.4 Rafine kapısı ve dönüş indirgeme, R1 (`gen42.py`, `rgate.py`)
- **Yerel sağ-yalnız rafine:** tepenin solundaki planlı noktaların hepsi yerel doğrulamaysa (b − 2·base_step − 3 içinde) yalnızca sağ taraf okunuyor ve tarama tek dönüşle bitiyor. Solda uzak bir aday varsa plan değişmiyor.
- **Kapı modeli:** 21 rfeat özelliği üzerinde GBM, eşik 0.9. Etiket s_right − s_full; b_rel = 1, yani rafine kaynaklı sıfırlar indirimsiz sayılıyor.

### 3.5 Yeni sentetik kütüphane: lib7 (`lib7.py`)
Alan-rastgeleleştirmeli 12 aile:
- Gauss, Lorentz, düz tepe;
- asimetrik tepe, sağ ve sol omuz;
- ikincisi yüksek ve birincisi yüksek çift tepe;
- hareketli nesne tümsekleri, dropout, kayma, düşük ışık (Poisson).

Doku: AR(1) süreci ve rastgele yürüyüş. Gürültü: üç model.

### 3.6 Starter kit ve taşınabilir lib3 (`lib3.py`)
- Starter kit `focus_hunter_toplu/TechArena_France_2026_Optical_Starter_Kit/` altına kondu.
- lib3, case15.txt dosyasını sırayla şu yerlerde arıyor: `FH_CASE15` ortam değişkeni, `../TechArena_.../usecase/case15.txt`, eski `/home/claude` yolu.
- lib3–lib6 (gerçek dokulu) artık yerelde çalışıyor.

### 3.7 Rejim taraması ve lib8 (`regime.py`, `lib8.py`)
- **Tarama:** case15 dokusu üzerinde "kambur + uzak ana tepe" parametre uzayından 4000 eğri üretildi. "v41 kazanır, v43b sıfırlar" (platform imzası) taşıyan eğriler arandı.
- **Sonuç:** 17 imzalı eğri (%0.4). Ortak özellikleri: geniş kambur (w1 40–80) ve ana tepenin 120–220 konum sonra gelmesi.
  - Bu eğrilerin hepsini v42a da sıfırlıyor.
  - v24 ve ufuk 140 sıfırlamıyor.
- **lib8:** bu bölgeden 5 aile (H_far120/160/220, H_broad40/80).
- **Platformla uyum:** lib8'de ufuk 70 −24 (platform −27), ufuk 140 −19 (−62), v42a −12.5 (−27), v43a ≈0 (+0.7) çıkıyor.
  - v43b'de uyum kısmi: +0.8, ama 7 kayıp ve 7 kurtarma var.
  - Yerel ortam ilk kez platform kayıplarının yönünü görüyor.

### 3.8 Sertifikalı budama ağacı (SPIBB tarzı) (`spibb.py`)
Sığ bir karar ağacı tepe sonrası durumları bölüyor. Bir yaprak temel politikadan (v43a) ancak şu koşullar sağlanırsa sapabiliyor:
- en az 5 kütüphaneden destek, 3'ü gerçek dokulu;
- iki bağımsız tohumda ve her kütüphanede pozitif avantaj;
- vaka kaybı oranı ≤ eşik;
- d ≤ 69 bandı.

Etiketler 8 kütüphane ve 2 tohumdan geliyor (≈ 230 bin olay). Diğer her yerde temel politika aynen çalışıyor.

### 3.9 Rafine nokta budaması (`gen44.py`, `collect44.py`, `prune_tree.py`)
- Rafinenin planladığı her nokta için kesin etiket: "bu nokta sonunda park edilen yer mi?"
- Park olmayan bir noktayı atlamak parkı değiştirmez (park, okunanların argmax'ı).
- Ağaç park oranının sıfır olduğu yaprakları sertifikalıyor; koşul: iki tohum, en az 5 kütüphane, 3'ü gerçek dokulu.
- Veri: 580 bin planlı nokta, nokta başına park oranı %2.

### 3.10 Değerlendirme altyapısı
- **`fhx.py`:** kesin skor fonksiyonu, starter kit interactor'ı ile aynı. 8 kütüphane: o lib, r lib2, x lib7, t lib3, p lib4, s lib5, g lib6, h lib8.
- **`eval42.py`:** eşleştirilmiş karşılaştırma. Her kütüphane için: fark ± 1.96·SE, ortak başarı verimi E, kayıp ve kurtarma sayısı, R ve O değişimi, en kötü iki aile, platform-tarzı tahmin.
- **`build42.py`:** v41 tabanlı aday üretimi. TA, GDOM, GMAXD, AMIN, topluluk ve rafine kapısı parametreleri.
- **Eşdeğerlik kontrolleri:**
  - Yamalar kapalıyken v42 = v41 (80/80 yol aynı).
  - v44 tabanı = v43a (78/78).
  - pbuild8 TL 0.5 ile v39a'yı birebir üretiyor (9300 vaka).

## 4. Denenen ve bırakılanlar

| Deneme | Sonuç | Karar |
|---|---|---|
| Koşulsuz sağ-yalnız rafine | R 1.70 → 1.29 ama park hataları: ortalama −60 | bırakıldı; yerine kapılı sürüm |
| Yalnızca ilk iki kütüphaneyle eğitilmiş erken durma, lib2'de test | −40 ile −90, 104–168 kayıp (düşük kontrastlı geç tepeler) | rejim koruması eklendi; korumayla +16 ile +20 |
| Erken durma, tek model, TA 0.8–0.95 (lib/lib2/lib7) | +41 ile +111 sim; platformda (v42b) −53 | platform kayıpları nedeniyle bırakıldı |
| Uzlaşma topluluğu, TA 0.9 (v42a) | sim +22; platform −27 | bırakıldı |
| Yalnızca ≥90 bölgesinde durma (v43b) | gerçek dokuda 0 değişiklik; platform −31 | gizli rejimin kanıtı oldu |
| v42a, yalnızca d < 90 (v44a_erken89) | 17 imzalı eğrinin 5'ini sıfırlıyor | gönderilmedi |
| SPIBB erken durma ağacı (d ≤ 69) | hiçbir yaprak sertifika almadı. En büyük aday (≈6.5 bin olay, 6 kütüphanede pozitif) lib6'da negatif, kayıp %0.5–0.8 | erken durma eldeki veriyle güvenle budanamıyor |
| Rafine nokta budaması (sertifikalı) | noktaların ≈%3'ü budanıyor; E +0.8…+1.0 ama 2 kayıp (S_doubletop, G_s35_r90); net ≈0 | gönderilmedi |
| Erken durma, lib8 ile yeniden eğitim (v44) | 8 kütüphane, 3570 vaka: +2.7 ± 1.9, 0 kayıp; lib8 +14.3 | aday (sonda) |

## 5. Dosya haritası

Hepsi `focus_hunter_kod/` altında. Adaylar ayrıca `focus_hunter_cozumler/v42`, `v43` ve `v44` klasörlerinde.

| Dosya | İşlev |
|---|---|
| gen42.py | v41'e pfit, rfeat ve sağ-yalnız rafine yamaları |
| build42.py | v42/v43/v44 aday kurucusu |
| collect42.py | çatallanan öğretmen etiketleri (duruş ve rafine) |
| train42.py, fit42.py, fit44.py | platform ağırlıklı eğitim; v42 ve v44 topluluk modelleri |
| astop_b0.5*.py, astop44_no*.py, rgate.py | dışa aktarılmış modeller (saf Python) |
| lib7.py, lib8.py, regime.py | yeni kütüphaneler ve rejim taraması |
| spibb.py | sertifikalı budama ağacı (erken durma) |
| gen44.py, collect44.py, prune_tree.py | rafine nokta budaması |
| fhx.py, eval42.py | skor ve eşleştirilmiş değerlendirme |
| README_v42.md, README_v44.md | kısa kullanım notları |
| solution_v42a/b, v43a/b, v44_lib8topluluk | gönderilen ve gönderilmeye hazır adaylar |

Eğitim verileri (d11/d12, c51/c52, p61/p62 .npz, toplam ≈ 400 MB) klasöre konmadı. `collect42.py` ve `collect44.py` ile yeniden üretilebilir; README'lerde komutlar var.

## 6. Açık sorular ve öneri
- **v44 gönderimi bir ölçüm:** 2244.0'ın altına düşmezse lib8 platformdaki gizli vakayı temsil ediyor demektir. O zaman lib8 bundan sonraki her kaldıraç için zorunlu doğrulama kapısı olur.
- **Erken durma ekseni pratikte kapandı:** gizli rejim yerelde temsil edildiğinde güvenli kazanç ≈ +1…+3'e iniyor.
- **Kalan büyük kalemler** yaklaşma okumaları ve ikinci yön değişimi. Adım politikası yeniden tasarlanacaksa önce σ'nın örnek aralığından bağımsız hale getirilmesi ve sayı tabanlı pencerelerin konum tabanlı yapılması gerekiyor. Doğrulama lib3–lib8 ile yapılmalı.
- **Platform tablosu:** yeni sonuçlar `fit.py` PLATFORM sözlüğüne eklenmeli; kalibratör için veri noktası olurlar.
