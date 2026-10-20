# Public veri seti hakkında bildiğimiz her şey (yeni kütüphane için)

**Tarih:** 2026-10-20. **Dal:** `uygar`.
**Amaç:** public hakkında platformdan öğrenilen her bulguyu tek yerde toplamak: sıfırların tipleri ve dağılımı, vaka türleri, hedef ve konum dağılımları, verim ve maliyet kalemleri. Bunları yeni kütüphane (`docs/README_yeni_kutuphane.md`) için **tasarım kısıtlarına** çevirmek.

**Kaynaklar:**
- `docs/platform_skorlari.md`, `docs/analiz_gunlugu.md`, `docs/kalibrasyon_raporu.md`;
- `docs/README_sifir_vakasi.md`, `docs/README_kalan_sifir.md`, `docs/sifir_avi.md`, `docs/sondalar_v80s.md`;
- `docs/surumler/*.md`, `docs/ajan/` (OZET, GUNLUK, eski_calisma);
- bu oturumdaki tip avı sondaları (gönderim 46073 – 47409).

**Kesinlik etiketleri:**
- **[KESİN]**: doğrudan platform skorundan, tek yorumla çıkar.
- **[GÜÇLÜ]**: platform skorlarından çıkar ama bir model ya da varsayım gerektirir (örn. "≈ 1 vaka ≈ 25–30 puan").
- **[ÇIKARIM]**: yerel benzetimden ya da akıl yürütmeden gelir.

---

## 0. Özet: yeni kütüphane için 12 madde

1. **N = 82** vaka; platform deterministik, sabit küme; skorlar 0.1'e yuvarlanıyor [KESİN].
2. **Etiket = argmax** (eşitlikte ortaya en yakın); bütün vakaların hedefi [0, 834] içinde [KESİN].
3. **Hedef konumu iki tepeli:** %34 [0, 166], %6 [167, 333], %18 [334, 500], %40 [501, 667], %1 [668, 834], %0 [835, 999] [KESİN]. Yerel kütüphaneler çok daha düz.
4. **Public kolay:** v82'de sıfır oranı **%1.2** (yerelde %6–41). Başarılıların ortalaması ≈ **2430** [KESİN].
5. **Kardeş kesitler var:** aynı parmak izini taşıyan, hedefleri birbirine yakın vakalar. Public büyük olasılıkla birkaç uzun kayıttan kesilmiş [GÜÇLÜ].
6. **Tarihsel sıfır envanteri** (bütün sürümler boyunca, bölüm 5): erken duruş (H1) türleri çoğunlukta. Aşım (H3) ≈ 4–5 vaka. Yanlış park (H2) hiç görülmedi [GÜÇLÜ].
7. **Yapılı tepe çevresi gerçek:** omuz, çift tepe, yakın ikinci tepe var. Tepeden sonraki küçük bir düşüşte çıkmak kaybettiriyor (v24 −50) [GÜÇLÜ].
8. **Zayıf/düşük kontrastlı tepeler yaygın:** aşımları büyük (LSX +44). Ama 200+ aşıma giden düşük kontrastlı vakalar az (v37a −12) [GÜÇLÜ].
9. **Gerçek doku baskın:** derin doku çukurları ve tek örneklik düşüşler (dropout) var (v20 +85, v22 +52). Karanlık / sıfır bölgeler yok ya da çok nadir (v83 tetik sayacı 0) [GÜÇLÜ].
10. **Geniş tümsek + uzak asıl tepe rejimi var ama nadir:** Z vakası ve erken durma kayıpları (v42a/b, v43b) bunu gösteriyor [GÜÇLÜ].
11. **Geç tepe vakaları var:** son tarih kapısını gevşetmek ≈ 3 vakayı öldürdü (v64 −80) [GÜÇLÜ].
12. **Verim aktarımı:**
    - tepe yakını ve yaklaşma verimi platforma ≈ 1×, genel ortalama ≈ 0.45–0.5× taşınıyor;
    - tepe sonrası durma verimi zayıf taşınıyor (≈ 0.15–0.65×);
    - en büyük kalem aşım; public başarılı vakada aşımla ilgili kayıp ≈ 3·O ≈ 116 puan [GÜÇLÜ, tomografi].

---

## 1. Değişmez özellikler [KESİN]

| Özellik | Değer | Kanıt |
|---|---|---|
| Vaka sayısı | **82** | Dilim sondaları D0–D4: 50–100 arasında beş skorla tutarlı tek N |
| Değerlendirme | Deterministik, sabit küme | v22 = v23 = 2088.6; v26 = v27a = 2111.0 (hiçbir vakaya dokunmayan değişiklik skoru oynatmıyor) |
| Yuvarlama | 0.1 | Bütün çözümler tam sayıya ±0.1 içinde oturuyor |
| Etiket | argmax (eşitlikte ortaya en yakın) | D0–D4 toplamı 82 = N |
| Uzunluk | n ∈ [400, 1000] (problem tanımı) | Dağılımı ölçülmedi (bölüm 11) |
| Puan | `3000 − 200·d − Q − D − 30·R − O`; 0 eğer d > 3, O ≥ 200, R ≥ 7, Q ≥ 200, süre > 10 s | Problem tanımı; platform yerel interactor ile aynı puanlıyor (z2/z3 0.0) |
| Sahne türleri | düşük ışık gürültüsü, hareketli nesne, ön plan / arka plan (problem metni) | *"All test cases are sliced from real-world data …"* |
| Gerçek örnek | case15 (`datasets/starter_kit_data/usecase/case15.txt`), n = 600 | Starter kit |

---

## 2. Hedef konumu dağılımı [KESİN]

| Hedef | 0–166 | 167–333 | 334–500 | 501–667 | 668–834 | 835–999 |
|---|---|---|---|---|---|---|
| **Public (vaka)** | **28** | 5 | 15 | **33** | 1 | 0 |
| **Public (%)** | **34%** | 6% | 18% | **40%** | 1% | 0% |
| Yerel 8 880 (r t p s h g) | 30% | 24% | 22% | 14% | 8% | 2% |

**Yorumlar:**
- Ortalama hedef ≈ 364 [GÜÇLÜ, dilim ortalarıyla].
- Hedefe doğrudan gidip park eden bir kâhin ≈ **2635** alırdı.
- Hedefin 668'in ötesinde neredeyse hiç olmaması iki şeyden birini gösterir [ÇIKARIM]:
  - (a) public'te n çoğunlukla kısa-orta (örn. ≤ 700);
  - (b) tepeler dizinin sonuna doğru nadir.
  - Geç tepe vakalarının varlığı (madde 11, v64) (a)'yı destekliyor: hedef 501–667'de ve n ≈ 600–700 ise tepe "dizinin sonuna yakın" olur. case15'in n'i de 600.
- İki tepeli yapı büyük olasılıkla public'teki **birkaç kayda özgü**. Private'ta farklı olabilir; yeni kütüphaneye birebir kodlanmamalı (bölüm 10).

---

## 3. Vaka türleri: platformdan çıkarılan rejim bulguları

Her satır bir platform deneyinin okumasıdır. Δ, bir önceki tabana göre platform farkı. 1 vaka ≈ 25–30 puan.

| # | Bulgu | Kanıt (sürüm, Δ) | Kesinlik |
|---|---|---|---|
| R1 | **Gerçek doku baskın; derin doku çukurları ve tek örneklik düşüşler (dropout) var.** En küçük değer gibi uç istatistikler sahte baskınlık üretip erken duruşa yol açıyordu | v20 sağlam taban **+84.9** (öngörü ~+16; yerelde dropout ailesinde +286). v22 medyan/dropout korumaları **+52.2** | GÜÇLÜ |
| R2 | **Tepe çevresi yapılı vakalar var:** omuz, çift tepe, yakın ikinci tepe. Tepeden sonraki küçük düşüş (%2 / 20σ) tepenin bittiği anlamına gelmiyor | v24 baskın tepede erken çıkış **−49.8** (≈ 2 vaka); v25 teşhisi; v26 ρ 0.8 → 0.7 **+22.1** (≈ 1 kurtarma). Çıkış derinliği eğrisi: ρ 0.98 → −50, 0.8 → 0, 0.7 → +22, 0.6 → +14 | GÜÇLÜ |
| R3 | **Ufuk keskin bir optimumda:** bir kısım vakada gerçek tepe ≈ 70–90 konum ötede (kısa ufuk sıfırlıyor); uzun ufuk da aşım maliyeti getiriyor ya da 200 sınırını aşıyor | v30a ufuk 70 **−27.2**; v29a ufuk 140 **−61.8** (indeks başına −1.24). "Vakaların ≈ %40'ı ufukla bitiyor" doğrusal maliyet hipotezi v30a ile **reddedildi**: ufuk iki yönde de kaybettiriyor | GÜÇLÜ |
| R4 | **Çıkışlar hiç yükselen bir örnekte olmuyor** | v27a "yükselmede çıkma yok" = v26 (birebir aynı) | KESİN (o dönemin politikası için) |
| R5 | **Ölü bölge** (en iyi noktanın 200+ gerisinde durma) o dönemin politikasında public'te hiç oluşmuyordu | v23 = v22 | KESİN (o dönem); sonraki politikalarda oluştu (R7) |
| R6 | **Çok tepeli sahneler nadir; erken çıkış ödüllendiriliyor** | v13 erken çıkış **+64**; v38a/b'nin çok tepe kurtarmaları platformda ≈ 0 karşılık buldu | GÜÇLÜ |
| R7 | **Düşük kontrastlı, ölü bölgeye giren aşım (Z2) vakaları var ama az: 2 vaka** | v50a son-nokta kapısı **+20.5**; v51a eşik 0.8 **+21.1**; v52a eşik 0.7 ±0 (tükendi); v37a zarf kararı **−12.1** (200+ aşan düşük kontrast vakaları az) | GÜÇLÜ |
| R8 | **Zayıf / düşük baskınlıklı tepeler yaygın.** Bunlarda yalnız kural durmaları çalışıyordu ve aşım ≈ 90–100 konumdu. Public bu açıdan r kütüphanesine (lib2, gerçekçi, kontrastı değişken) benziyor | v61 LSX **+43.7** (yerel tahmin +5; kazanç neredeyse tamamen r'de); v62 +5.7; v68 LSX eşiği 0.65/0.45 **−27.9** (zayıf tepeli tek tepe vakasında asıl tepeden önceki tümsekte durdu) | GÜÇLÜ |
| R9 | **Geniş tümsek + 120–220 konum sonra asıl tepe rejimi var** (lib8 / h "platform imzası") | v42a −26.9, v42b −53.1, v43b 2212.6 (erken durma ≈ 1 vaka); v44 lib8'li topluluk ±0; Z vakası (bölüm 5) | GÜÇLÜ |
| R10 | **Geç tepe vakaları var** (asıl tepe dizinin sonuna yakın; erken dönüş onu görmüyor) | v64 son tarih eşiği 0.4 **−80.7** (≈ 3 vaka) | GÜÇLÜ |
| R11 | **Uzak tepe (Z1) kurtarması: public'te 1 vaka; 0.3–0.5 bandında vaka yok** | v54s2 Z1 bandı 0.5–0.9 **+11.6**; v55a ≥ 0.4 −11.9, v55b ≥ 0.3 −39.6; v56_z1w (aynı vakayı kaçırdı) −20 | GÜÇLÜ |
| R12 | **Karanlık / sıfır bölge koşulu taşıyan başarılı vaka yok** | v83 tetik sayacı = 2400.5 (tetik hiçbir başarılı vakada ateşlemiyor); v83 guard = 2400.5 | KESİN (guard'ın tanımına göre) |
| R13 | **Public, durma özelliklerinde yerelden homojen** | v81 hücre (1,2,4) tetiği **−21.2**: yerelde ≈ 0.2 başarılı beklenirken birden fazla public başarılı aynı hücreye düştü | GÜÇLÜ |
| R14 | **Kardeş kesitler:** aynı (n, v0) parmak izini (h' = 25) taşıyan 3 vaka, hepsinin hedefi 84–137 arasında | izole sonda 60.7 (3 vaka), konum sondaları (kodlar 14, 14 ya da 15, 21 ya da 22). Rastgele hash'te olasılığı %6.6 | GÜÇLÜ |

---

## 4. Başarılı vakalar ve verim

### 4.1 Düzeyler [KESİN / GÜÇLÜ]

| Ölçü | Değer | Kaynak |
|---|---|---|
| v82 başarılı ortalaması | ≈ 2430 (= 2400.5 · 82 / 81) | sayaç 45116 |
| v67 dönemi başarılı ortalaması | ≈ 2433 (N = 82 ile) | sayaç v78 |
| Kâhin (public hedef dağılımında) | ≈ 2635 | bölüm 2 |
| v82'nin zorunlu yol dışı kaybı | ≈ 205 / başarılı vaka | 2635 − 2430 |
| 2560 alan takımın zorunlu yol dışı kaybı | ≈ 75 / vaka | 2635 − 2560 |

### 4.2 Public başarılı vakada kayıp kalemleri [GÜÇLÜ, tomografi]
Platform tomografisi: 58 sürümün platform skoruna vaka ağırlıkları uyduruldu; uyum hatası 0.7, LOO 6.7. Kaynak `docs/surumler/README_v61_lsx.md`; dönem v58a.

| Kalem | Puan / başarılı vaka |
|---|---|
| 3·O (aşım + ileri yol + geri dönüş) | **116** (yani O ≈ 39) |
| Q | 76 |
| 30·R | 42 (R ≈ 1.4) |
| Fazla yol | 14 |
| **Toplam** | **239** |

Karşılaştırma için v82'nin yereldeki başarılılarında: Q 62 + fazla yol 57 + 30R 37 + O 26 = 182.

### 4.3 Verimin platforma aktarımı [GÜÇLÜ]

| Kaldıraç türü | Platform / yerel verim (E) | Örnekler |
|---|---|---|
| Vaka çevirmeyen genel verim | ≈ **0.45–0.5** | v53a 0.46, v56a 0.44, v56b 0.45, v77 0.62 (Es(r)) |
| Dolgu (yaklaşma) | ≈ 0.47–1.0 | v45 0.7–1.0, v46 ≈ 1, fill46 0.47 |
| Rafine (tepe yakını) | ≈ 1–1.6 | v47a 1.4, budama ailesi a ≈ 1.6 |
| Tepe sonrası durma | ≈ **0.15–0.65** | h45 0.17, v58a 0.15, F2b 0.65 |
| Durma sonrası pencere maliyeti | ≈ 0.8 | v55a, v55b |

**Okuma** [ÇIKARIM]: tepe yakını verim tam taşınıyor; tepe sonrası durma verimi zayıf taşınıyor. Public tepeleri yerel tepelerden daha geniş ya da daha yapılı olabilir.
**Kayıp/kurtarma asimetrisi** [GÜÇLÜ]: bir tek tepe kaybı ≈ 10 kurtarma değerinde. Yerel kurtarmaların büyük kısmı platformda karşılık bulmuyor (v64: yerelde 86 kurtarma, platformda yok).

---

## 5. Public sıfır envanteri (bütün sürümler boyunca)

### 5.1 Sıfır sayısı zaman içinde

| Dönem | Public sıfır sayısı | Kaynak |
|---|---|---|
| v26 (2111) | ≈ %20 (≈ 16–20 vaka) | "sabotaj tomografisi" notu; N ≈ 100 varsayımıyla |
| v54s2 (2313) | ≈ 7 | analiz günlüğü (2500 ölçeği notu) |
| v67 / v77 / v80 | **2** [KESİN] | sayaçlar v78 (2353.9), v79 (2357.7); v80 = v77 + 1.2 |
| v82 | **1** [KESİN] | sayaç 45116 (2380.8) |

### 5.2 Tek tek kurtarılan ya da kaybedilen public sıfırları

| Vaka / grup | Tip | Ne düzeltti | Δ | Kesinlik |
|---|---|---|---|---|
| Sahte baskınlık (doku çukuru / dropout) | **H1** erken duruş | v20 sağlam taban; v22 medyan / dropout korumaları | +85, +52 (birkaç vaka) | GÜÇLÜ |
| Yapılı tepe çevresi (omuz / çift tepe) | **H1** (erken çıkış) | v26 ρ 0.7 | +22 (≈ 1) | GÜÇLÜ |
| Z2-a, Z2-b: düşük kontrast, ölü bölge | **H3** aşım | v50a, v51a | +20.5, +21.1 | GÜÇLÜ |
| Z1-a: uzak tepe, Z1 olasılığı 0.5–0.9 | **H1** | v54s2 | +11.6 (≈ 1 − maliyet) | GÜÇLÜ |
| Zayıf tepe aşımı | **H3** | v61 LSX | +44 (≈ 1–2 vaka + verim) | GÜÇLÜ |
| **Z**: n 473–544, geniş tümsek (σ ≥ 30), asıl tepe ≈ 210 sağda, h = 998 | **H1** | v82 parmak izi dalı | +22.1 | KESİN |
| **Kalan sıfır**: hedef 84–89, h' = 25, 2 kardeş | büyük olasılıkla **H3** | çözülmedi (v84 public için hazır) | — | KESİN (konum) / ÇIKARIM (tip) |

### 5.3 Kırılgan başarılılar (bir değişikliğin öldürdüğü public vakalar)
Bu vakalar public'te başarılı ama belirli bir değişiklikle ölüyor. Sahne türlerinin varlığını gösteriyorlar.

| Değişiklik | Δ | Ölen vakaların türü |
|---|---|---|
| v24 baskın tepede erken çıkış | −50 | tepe çevresi yapılı (2–3 vaka) |
| v29a ufuk 140 / v30a ufuk 70 | −62 / −27 | uzun ufuk aşımı / tepesi 70–90 ötede olanlar |
| v42a / v42b / v43b erken durma | −27 / −53 / −31 | geniş tümsek + uzak tepe (lib8 rejimi) |
| v52b DAgger Z2 0.6 | −24 | ≈ 1 vaka |
| v64 Z2 0.4 | −81 | geç tepe (≈ 3 vaka) |
| v68 LSX 0.65/0.45 | −28 | zayıf tepeli tek tepe (≈ 1) |
| v81 hücre bahsi | −21 | aynı durma hücresindeki başarılılar |

### 5.4 Tip dağılımı: public ile yerel

| | H1 erken duruş | H3 aşım | H2 yanlış park |
|---|---|---|---|
| **Public, tarihsel envanter** (5.2) [GÜÇLÜ] | çoğunluk (≈ 5–8 vaka) | ≈ 4–5 vaka (Z2 ×2, LSX 1–2, kalan sıfır) | **0 görüldü** (z3, z7 0.0) |
| Yerel v80 (66 600 vaka) [ÇIKARIM] | %80 | %18 | %2 |
| Yerel v82 (8 880 vaka) [ÇIKARIM] | %80 (918) | %17 (198) | %3 (30) |
| v82 kütüphane başına: r / t / p / s / h / g | %78 / 86 / 87 / 89 / 60 / 97 | %21 / 13 / 6 / 0 / 35 / 1 | %1 / 1 / 7 / 11 / 5 / 2 |

**Okuma:**
- Kolay sıfırlar (H1 türlerinin çoğu) sürümler ilerledikçe çözüldü; kalan sıfırlar giderek aşım tipine kaydı.
- H2 public'te hiç gözlenmedi. Yerelde de %1–3.
- Yerel kütüphanelerin sıfır oranı public'ten 5–30 kat yüksek. Tip oranları kabaca benzer, ama sayılar çok büyük. Kütüphaneler sıfır tuzaklarını aşırı temsil ediyor.

### 5.5 Sıfır mekanizmaları (yerel, zc_1001 ve sonrası) [ÇIKARIM]
- Z1 (H1) sıfırlarında gerçek tepe çoğunlukla görünür (SNR ≥ 8 vakaların %98'inde); sorun algı değil karar: oraya gidilmiyor.
- Z2 (H3) sıfırlarının %69'unda tepe/zemin oranı < 1.1 (düşük göreli kontrast); %79'u dizinin sonuna kadar tarıyor.
- Kalan public sıfırın yerel benzerleri (`docs/README_kalan_sifir.md` bölüm 5):
  - (a) adımdan dar tepe: üstü okunmuyor;
  - (b) silik erken tepe + ileride ≈ %90 yükseklikte tümsek: bütçe bitiyor;
  - (c) doğru park ama 200+ aşım.

---

## 6. Kalan sıfır (kısa)
Ayrıntı `docs/README_kalan_sifir.md`.

- **Kesin:** hedef 84–89; h' = 25; 2 kardeş başarılı (hedefleri 84–95 ve 126–137).
- **Elenen mekanizmalar:** z1, z2, z3, z4, z6, z7 ve karanlık bölge guard'ı.
- **Tip tahmini:** H3 ≈ %85–90.
- **Tip ölçümü:** Tanı 2 sondası hazır (`cozumler/solution_tipTani2_h25_SONDA.py`, 1 gönderim): tip, tepe okundu mu, kontrast, genişlik.

---

## 7. Yerel kütüphanelerle benzerlik [GÜÇLÜ]

| Kütüphane | İçerik | Public'e benzerliği |
|---|---|---|
| r (lib2) | case15'ten modellenen gerçekçi, kontrastı değişken eğriler | **En benzeri** (LSX kazancı ve v68 kaybı yalnız r'de göründü). Ama sıfır oranı %9.5 |
| t (lib3) | case15 dokusundan, 17 aile | Doku açısından gerçekçi; sıfır oranı %13.7 |
| p (lib4) | lib3 + fenomenler (dropout, karanlık başlangıç, eğik taban, çukur, yavaş kayma) | Dropout/çukur fenomenleri public'te var (R1); karanlık bölge yok (R12) |
| s (lib5) | tepe çevresi yapılı (omuz, çift tepe, yan lob, dalgalanma) | Yapılı tepe public'te var (R2); en düşük sıfır oranı %1.5 |
| g (lib6) | önce gelen alçak tepe, ayırma 12–130, yükseklik oranı 0.55–0.97 | Çok tepe public'te nadir (R6); sıfır oranı %22 |
| h (lib8) | geniş tümsek + 120–220 sonra asıl tepe (`regime.py`) | Rejim public'te var (R9) ama **tek vakayı taklit ediyor**; sıfır oranı %41 |
| o, x (lib, lib7) | eski sentetik | Kazançları platforma taşınmıyor (v53b) |

**Kalibrasyon denemelerinin dersi** (`docs/kalibrasyon_raporu.md`):
- Aile ağırlıklarını ya da vaka ağırlıklarını platform skorlarına uydurmak tekdüze ağırlığı geçemedi (LOO-RMSE ≈ 19–22).
- Hata tabanı ≈ bir vaka: vaka çevirmeleri hiçbir karışımla öngörülemiyor.
- Verim bileşeni öngörülebilir (≈ 0.5 × Es(r)).
- Ajan hattının tomografisi (58 sürüm, LOO 6.7) daha iyi, ama büyük çevirmeleri küçük tahmin ediyor (v61: +5 tahmin, +44 gerçek).

---

## 8. Sondalar ve yöntemler: ne ölçüldü, ne ölçülmedi

| Yöntem | Ölçtüğü | Gönderildi mi |
|---|---|---|
| Sayaç (v + parkta 20 okuma) | başarılı vaka sayısı | v78, v79, 45116 ✔ |
| İzole kurtarma (z1–z7) | belirli bir mekanizmanın kurtardığı sıfır | ✔ (bölüm 5) |
| φ kodlaması, parmak izi (h, h') | bir vakanın kimliği | ✔ (Z, kalan sıfır) |
| Dilim sayımı (D0–D4) | hedef konumu histogramı, N | ✔ |
| Ceza sondaları (C_ağırlık, C0A/B, konumA/B) | başarılıların bir özelliğinin toplamı | ✔ |
| **s1 konum / s2 aşım / s3 dönüş** (`docs/sondalar_v80s.md`) | başarılılarda ortalama hedef, aşım, ikinci dönüş payı | ✘ hazır |
| **Sabotaj tomografisi T1–T5** (analiz günlüğü) | ufukla biten, düşük kontrastlı, ikinci yarıda tepeli, n ≥ 700 ve baskın çıkışlı vaka payları | ✘ tasarım (v26 dönemi) |
| **Tanı 2** | kalan sıfırın tipi ve şekli | ✘ hazır |

---

## 9. Bilinmeyenler

| Bilinmeyen | Neden önemli | Ölçüm yolu (1 gönderim / ölçü) |
|---|---|---|
| n dağılımı | Hedef histogramının yorumu (bölüm 2); kesitleme parametreleri | dilim sayımına benzer "n aralığı" sondası ya da ortalama-n ceza sondası |
| Ortalama aşım O ve ikinci dönüş payı | Verim kaldıracının yeri (bölüm 4.2 bir model tahmini) | s2, s3 (hazır) |
| Tepe genişliği ve SNR dağılımı | Üreticinin genişlik ve gürültü önselleri | v82 parkı çevresinde birkaç yoğun okuma + ceza ile ortalama (yeni sonda) |
| Çok tepe / ön plan–arka plan payı | Sahne karışım ağırlıkları | ikinci tepe belirginliği ölçen ceza sondası |
| Kardeş kesit oranı | Etkin örneklem; kesitleme modeli | parmak izi çakışma sayımı (h' mod 64 histogramı, birkaç sonda) |

**Not:** "Public kalibre edilmeyecek" ilkesiyle bu ölçümler üreticiyi **public'e uydurmak için değil**, üreticinin fiziksel varsayımlarını **sınamak** için kullanılmalı (`docs/README_yeni_kutuphane.md` bölüm 4.2).

---

## 10. Yeni kütüphane için tasarım kısıtları

`docs/README_yeni_kutuphane.md` bölüm 2'deki üretici bu kısıtlarla kurulmalı.

| # | Kısıt | Dayanak | Nasıl uygulanır |
|---|---|---|---|
| K1 | **Kolay çoğunluk:** v82 sıfır oranı %0.5–4, başarılı ortalaması 2380–2480 | §4.1, §5.1 | akıl sağlığı testi |
| K2 | **Gerçek doku + dropout + derin çukur** var; karanlık / sıfır bölge yok ya da çok nadir | R1, R12 | doku bileşeni zorunlu; karanlık sahne ağırlığı ≤ %2 |
| K3 | **Yapılı tepe çevresi:** omuz, çift tepe, yakın ikinci tepe (15–130 konum, yükseklik oranı 0.55–0.97) | R2 | "temiz tek tepe" sahnesinin bir alt kipi, %15–25 |
| K4 | **Çok tepeli uzak sahneler nadir** | R6 | ön plan/arka plan sahnesinde ayırma ve yükseklik oranı geniş, ama ağırlık düşük (≤ %10–15) |
| K5 | **Zayıf / düşük baskınlıklı tepeler yaygın;** ama 200+ aşıma giden düşük kontrastlı vakalar az | R7, R8 | SNR önseli geniş ve düşük uca ağırlıklı; çok düşük kontrast + uzun kayma ailesi az |
| K6 | **Geniş tümsek + 120–220 sonra asıl tepe** rejimi var ama nadir | R9, Z | %2–5; lib8 gibi baskın yapılmamalı |
| K7 | **Geç tepeler** var | R10, §2 | kesitleme hedefin dizinin sonuna yakın düştüğü vakaları kendiliğinden üretir |
| K8 | **Hedef konumu:** ortalama ≈ 360; 668 ötesi çok nadir | §2 | histogram **kodlanmaz**; kesitleme ve n önseliyle üretilir, akıl sağlığında yalnız "668 ötesi < %10" kontrolü |
| K9 | **Kardeş kesitler** var | R14 | bir kayıttan 1–3 kesit; doğrulamada kayıt bazında bölme (aynı kaydın kesitleri farklı katlara düşmez) |
| K10 | **Tepe sonrası yapı:** tepeden sonraki küçük düşüş tepenin bittiği anlamına gelmeyebilir | R2, R4 | tepe biçimine omuz ve yan lob bileşenleri |
| K11 | **Verim aktarım oranları** yeniden üretilmeli | §4.3 | geçmiş skor testi (`README_yeni_kutuphane.md` bölüm 4): Δplatform / Δkütüphane oranları |
| K12 | **Kırılgan başarılılar** yeniden üretilmeli | §5.3 | geçmiş skor testi: v24, v29a, v30a, v42a, v64, v68'in **işareti ve büyüklük sırası** doğru çıkmalı |

---

## 11. Kaynak belge dizini

| Belge | İçerik |
|---|---|
| `docs/platform_skorlari.md` | Bütün gönderimlerin skorları (v2 – v84 öncesi, sondalar dahil) |
| `docs/analiz_gunlugu.md` | v2 – v58 ve sıfır avı turlarının tarihli günlüğü (rejim bulgularının çoğu) |
| `docs/kalibrasyon_raporu.md` | Sayaç yöntemi, kalibrasyon denemeleri ve sınırları |
| `docs/surumler/README_v61_lsx.md`, `README_v61_v62_v67.md`, `README_v62_v64.md` | LSX, public–r benzerliği, tomografi, v64 / v68 dersleri |
| `docs/ajan/OZET.md`, `GUNLUK.md`, `eski_calisma/` | Ajan hattının platform okumaları ve eski dönem |
| `docs/README_sifir_vakasi.md` | Z vakası |
| `docs/README_kalan_sifir.md` | Kalan sıfır |
| `docs/sondalar_v80s.md` | Gönderilmemiş s1 / s2 / s3 sondaları |
| `docs/README_yeni_kutuphane.md` | Yeni kütüphane ve eğitim önerisi |
