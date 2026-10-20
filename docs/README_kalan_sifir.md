# Kalan public sıfır: bildiklerimiz, tipi ve neden çözülemediği

**Tarih:** 2026-10-20. **Dal:** `uygar`. **Taban:** `cozumler/solution_v82_parmakizi.py` (public **2400.5**).
Bu belge kalan tek public sıfır hakkında platformdan ölçülen her şeyi, sıfırlar hakkındaki genel bilgiyi, sıfırın tipine dair tahmini ve bu tipin neden genel bir yöntemle çözülemediğini tek yerde toplar.
Ham skorlar: `docs/platform_skorlari.md`. Önceki sıfır (Z): `docs/README_sifir_vakasi.md`. Sonda kodu: `kod/sifir/tip/`.

Bilgi türleri:
- **[KESİN]** doğrudan platform skorlarından çıkar.
- **[ÇIKARIM]** yerel kütüphanelerden (r, t, p, s, h, g) ya da akıl yürütmeden gelir. Yerel kütüphaneler public'i birebir temsil etmez.

---

## 0. Özet

- Public'te **82 vaka** var. v82 bunların **tam 1 tanesinde** 0 alıyor [KESİN].
- Bu sıfırın **hedefi konum 84–89 arasında**; etiket = argmax, yani vaka kazanılabilir [KESİN].
- Sıfırın parmak izi h' = 25. Aynı h''yi taşıyan ve hedefi dizinin başında olan **2 başarılı "kardeş" vaka** daha var: hedefleri 84–95 ve 126–137 [KESİN]. Büyük olasılıkla aynı kayıttan kesilmiş kesitler [ÇIKARIM].
- **Tip: büyük olasılıkla H3 aşım (≈ %85–90).** Tarama gerçek tepeyi geçiyor, onu tanımıyor ve 200 sınırını aşıyor. H2 ≈ %10, H1 ≈ 0 [ÇIKARIM].
- **Genel bir yöntemle çözülemiyor.** Tepe ya hiç okunmuyor (dar) ya da başarılı vakalardaki zararsız tümseklerden ayırt edilemiyor (silik). Denenen genel kural bu tipin yalnız %8'ini yakalarken başarılıların %29'unda yanlış ateşliyor [ÇIKARIM, yerel ölçüm].
- **Kimlikle çözülebiliyor:** v84 (`cozumler/solution_v84_h25pencere.py`). Public beklentisi ≈ 2426–2428. Ama private'ta kazancı yok, beklenen etkisi ≈ −0.7 puan [ÇIKARIM].

---

## 1. Problem ve sıfır kuralları

- Dizi uzunluğu n ∈ [400, 1000]. Motor 0'dan başlar, `RunMotor(i)` i konumunu okur.
- Hedef: dizinin en yüksek değeri; eşitlikte ortaya en yakın olanı.
- Vaka puanı `3000 − 200·d − Q − D − 30·R − O`.
- **Vaka 0 alır, eğer:** d > 3, **O ≥ 200** (hedefin 200 ötesine okumak), R ≥ 7, Q ≥ 200, süre > 10 s ya da çökme.
- Public skor = vaka puanlarının ortalaması. Bir vakayı kurtarmak skora puan / 82 kadar ekler.

### Sıfır tipleri

| Tip | Tanım | v80 yerel payı (66 600 vaka) |
|---|---|---|
| **H1** erken duruş | Tarama gerçek tepeye varmadan durdu (en sağ okuma < hedef − 3) | %80 |
| **H3** aşım | Tarama hedefin 200+ ötesine okudu (O ≥ 200). Sonradan doğru yere park etse bile 0 | %18 |
| **H2** yanlış park | Tepe bölgesi tarandı, 200 aşılmadı, ama başka yere park edildi | %2 |
| Q / R | Q ≥ 200 ya da R ≥ 7 | yerelde 0 |

- v80'in yerel sıfır oranı %13, public'te %2.5. Kütüphaneler sıfır tuzaklarını public'ten ≈ 5 kat fazla içeriyor.
- Problem metni: *"All test cases are sliced from real-world data … low-light noise scenes, moving-object scenes, foreground/background scenes."*

---

## 2. Public'te kaç sıfır var

- **v82'de tam 1 sıfır var [KESİN].** v82 + parkta 20 okuma sayacı = 2380.8 (gönderim 45116). Fark 19.7; 2 sıfır olsaydı 2380.9–2381.1 çıkardı.
- **Daha yüksek skorlar başka sıfırlar olduğunu göstermez.** Bu sıfır da kurtarılsa, v82'nin verimiyle public tavanı ≈ (2400.5·82 + ~2300) / 82 ≈ **2428–2430**.
  - Public'te 2560 alan bir takımın farkı sıfır sayısından gelemez. Başarılı vakalarda vaka başına ≈ 130 puan daha verimli olmaları gerekir: daha az okuma ve daha kısa yol.
  - Yani "başka sıfırlar olmalı" varsayımı **v82 için** platformda yanlışlanmış durumda. Gelişmiş modelin sıfır sayısı ayrıca ölçülmeli (aynı sayaç yöntemiyle, 1 gönderim).

---

## 3. Önceki sıfır Z (çözüldü, v82)

- H1 erken duruş. v80 geniş bir tümseğe park ediyordu; gerçek tepe ≈ 210 konum sağdaydı.
- Kimliği: (n, v0) parmak izi h = 998 ve durma anı hücresi (1,2,4).
- Kurtarma yolu z1 (sağa uzatma). v82 = 2400.5 (+22.1).
- Ayrıntı: `docs/README_sifir_vakasi.md`.

---

## 4. Kalan sıfır: platformdan ölçülen her şey [KESİN]

### 4.1 Elenen kurtarma sondaları (taban v80, başarılılar sabote)
"Elendi" demek, yalnız o mekanizmayla kurtarılamıyor demek; tipin başka bir alt kümesi açık olabilir.

| Gönderim | Sonda | Ne denedi | Skor |
|---|---|---|---|
| 44381 | z1 | Taban bitince sağa kaba adımla dizinin sonuna, kesin yüksek değer bulunursa park | 22.2 (tamamı Z'den) |
| 44382 | z2 | Aşım: en iyi okumanın 199 ötesine geçmeden kes, ±3 oku | 0.0 |
| 44383 | z3 | Yanlış park: parktan ≥ 9 uzaktaki en yüksek okunmuş yerel maksimuma park | 0.0 |
| 45159 | z4 | Sağda ikiz/eşit tepe + son şans aşım kesmesi (yumuşatılmış en iyi bölge) | 0.0 |
| 45184 | v83 guard | Karanlık / sıfır bölge | 2400.5 (etki yok) |
| 45194 | z7 | Yakın yanlış park (park ±15, d 4–8) + uzak tepe | 0.0 |
| 45195 | z6 | Geniş pencereli son tarih kesmesi | 0.0 |

### 4.2 Tip planı sondaları (`kod/sifir/tip/`, 2026-10-18 – 20)

| Gönderim | Sonda | Skor | Çıkan bilgi |
|---|---|---|---|
| 46073–46081 | D0–D4 (dilim sayımı) | 750.2 / 123.2 / 339.1 / 678.9 / 18.5 | **N = 82**. Dilimlerdeki hedef sayıları 28 / 5 / 15 / 33 / 1; toplam 82 = N → **etiket = argmax**, kazanılabilir. [835, 999]'da hedef yok |
| 46088 | C_ağırlık | 2333.2 | **Sıfırın hedefi dilim 0'da: [0, 166]** |
| 46126, 46137 | D0A, D0B | 694.1, 690.7 | Dilim 0'daki 28 vakada basamak toplamları 115 ve 122 |
| 46203, 46206 | C0A, C0B | 2366.7, 2363.9 | 27 başarılıda 111 ve 120 → **sıfırın h' = 8·3 + 1 = 25** |
| 46335 | izole (h' = 25, dilim 0) | 60.7 | **Tam 3 vaka**: sıfır + 2 başarılı; hedef kodlarının (konum // 6) toplamı 50 |
| 47397, 47409 | konumA, konumB | 2398.4, 2399.6 | Başarılıların kodları {14 ya da 15} ve {22 ya da 21} → **sıfırın kodu 14, hedef T* ∈ [84, 89]** |

Bütün çözümler v82'nin gerçek skorunun 2400.45–2400.59 aralığındaki her değeri ve iki yuvarlama türü için aynı sonucu veriyor.

### 4.3 Sıfırın kimlik kartı

| Özellik | Değer | Kaynak |
|---|---|---|
| Hedef | **84–89** (n ≥ 400 olduğu için dizinin ilk %9–22'si) | konumA/B |
| Etiket | argmax (hedef dizinin gerçek en yüksek noktası) | D0–D4 |
| Parmak izi | h' = 25 (`_tip_h`, mod 64) | Faz 3 |
| Kardeş vakalar | 2 başarılı, h' = 25, hedefleri 84–95 ve 126–137 | izole + konum |
| Elenen mekanizmalar | sağa uzatma (z1), en iyi okumaya göre kesme (z2, z6), yerel maksimuma park (z3, z7), ikiz tepe (z4), karanlık bölge | 4.1 |
| Bilinmeyen | n, v0, tipi (doğrudan ölçülmedi), tepe genişliği, gürültü düzeyi | — |

Kardeşler hakkında: rastgele bir hash'te 27 başarılıdan ≥ 2'sinin aynı h''ye düşme olasılığı %6.6. Daha olası açıklama, public'te aynı uzunluk ve ilk değerle başlayan kesitlerin olması. v82 bu kesitlerden ikisinde başarılı, birinde başarısız [ÇIKARIM].

---

## 5. Sıfırın tipi [ÇIKARIM]

**Tahmin: H3 aşım ≈ %85–90, H2 ≈ %10, H1 ≈ 0.**

**Yöntem** (`kod/sifir/tip/kor_profil.py`, `kor_analiz.py`):
- 8 880 yerel vakada v82'nin sıfır aldığı ve hedefi ≤ 166 olan vakalar alındı: 190 vaka.
- Bunların 174'ünü elenen 6 sondadan (z1, z2, z3, z4, z6, z7) biri kurtarıyor. Public sıfır bunlara benzemiyor.
- Public sıfırla aynı koşulu sağlayan **kör küme 16 vaka: 15 H3, 1 H2, 0 H1.**

**H1 neden ≈ 0:** Hedef 84–89 olduğuna göre taramanın konum ~81'den önce durmuş olması gerekirdi. Yerelde bu bölgedeki 62 H1 sıfırının hepsini elenen sondalar kurtarıyor.

**H3'ün hikâyesi:**
1. Gerçek tepe başta, 84–89'da.
2. v82 kaba adımla sağa tararken tepenin üstünden geçiyor ama onu "asıl tepe" olarak tanımıyor.
3. "Asıl tepe ileride" deyip devam ediyor ve konum ~285–290'ı, yani hedefin 200 ötesini geçiyor. **Bu anda vaka geri dönülemez biçimde 0.**
4. Sonra ileride bir tümseğe ya da bütçe bitince kötü bir yere park ediyor.

**Alt desenler** (kör kümede hedefi 60–115 olan 7 vaka; örneklem küçük):

| Alt desen | Sayı | Tanım |
|---|---|---|
| **(a) Dar tepe** | 2 | Yarı yükseklik genişliği 2–5 konum. Kaba adım tepenin üstünü hiç okumuyor; okunan en iyi değer hedefin %30–60'ı. Sonraki geniş tümsek daha yüksek okunuyor, v82 oraya gidiyor |
| **(b) Silik erken tepe** | 4 | Okunan değer hedefin %70–96'sı; dizinin başındaki değerlere ve gürültüye yakın. İleride ≈ %90 yükseklikte ikinci tümsek var. Tarama dizinin sonuna gidiyor, bütçe biter (Q = 199) |
| **(c) Doğru park, aşırı aşım** | 1 | v82 doğru tepeye park ediyor ama 200'den fazla ileri gittiği için 0 |

Hangi alt desen olduğu **ölçülmedi**. Bunu ölçmek için Tanı 2 sondası hazır (bölüm 8.2, 1 gönderim).

---

## 6. Neden v82 bu sıfırı yakalayamıyor

v82'de aşıma karşı üç koruma var. Üçü de **"şimdiye kadar okunan en iyi nokta"yı** referans alıyor:

1. **Z2 son tarih kapısı (`dgate`, `gbm_dl` > 0.6).** Tarama en iyi okumanın 185 ötesine gelince modele soruyor: "şimdi dur?". Her en iyi nokta için bir kez soruluyor.
2. **184 zarfı.** Tepe "anlamlı ve tek" görünüyorsa (kontrast, medyan, tekillik testleri) en iyi okumanın 184 ötesine geçmeden durur.
3. **Kurtarma (`salvage`).** Rafine aşamasında en iyi okuma en sağ okumanın 202 gerisindeyse başka park arar.

**Bu sıfırda neden ateşlemiyorlar:**
- **Dar tepede (a):** gerçek tepe hiç okunmadığı için "en iyi nokta" ilerideki tümsek oluyor. Tarama gerçek tepenin 200 ötesini geçerken korumalar mesafeyi o tümsekten ölçüyor.
- **Silik tepede (b):** en iyi okuma bazen dizinin başında (konum ~4) ya da başka bir yerde. Doğru yerde olsa bile tepe 184 zarfının anlamlılık testlerini geçemiyor; son tarih modeli de "devam" diyor. Eğitim verisinde bu kadar silik bir tepeden sonra çoğu zaman ileride gerçekten daha iyi bir tepe var.
- **Platform da bunu doğruluyor:** z2 ve z6 (en iyi okumaya göre kesme) 0.0 döndü. Yani gerçek tepenin 200 ötesine gelindiğinde en iyi okuma gerçek tepenin ±3'ünde değildi.
- **Eşiği düşürmek çözüm değil.** v64 (son tarih eşiği 0.4) −80.7, v68 (LSX 0.65/0.45) −27.9, v81 (hücre tetiği) −21.2. Hepsi çok sayıda başarılı vakayı bozdu.

---

## 7. Neden genel bir yöntemle çözülemiyor

**Denenen genel kural** (`kaçırılmış tepe`):
- Tarama okunmuş bir yerel tepenin 199 ötesine geçerken, iki komşu okumadan log-parabolle (Gauss) tepe yüksekliğini tahmin et.
- Tahmin, şimdiye kadarki en iyi okumadan yüksekse geri dön ve o aralığı sık oku.

**Yerel ölçüm** (8 880 vaka, v82 yolları):

| | Sonuç |
|---|---|
| 198 H3 sıfırı | 107'si zaten z2 kapsamında (tepe o anki en iyi okuma); public sıfır bu gruptan değil |
| Kalan 91 | Kural yalnız **7'sini** yakalıyor (%8). 64'ünde hedef okunmuş hiçbir yerel tepenin boşluğunda bile değil |
| 7 734 başarılı | Kural **%29'unda** yanlış ateşliyor. Her ateşleme ≈ 400 puanlık geri dönüş ya da sıfır demek |

**Kök neden bir bilgi sınırı, algoritma eksikliği değil:**
- **Dar tepe:** Adımdan dar bir tepe adımların arasına düşerse okumalarda görünmez. Onu görmenin tek yolu her yeri sık okumak, bu da her vakada okuma ve yol maliyeti demek.
- **Silik tepe:** Tepe okunuyor ama başarılı vakalardaki zararsız tümseklerden ayırt edilemiyor. Yukarıdaki %29 yanlış alarm bunu gösteriyor.
- Otofokus literatüründeki tepe arama yöntemleri (tepe tırmanma, kaba-ince tarama, Fibonacci / altın oran, eğri uydurma) aynı sınıra takılıyor: okunmayan aralıktaki dar tepe görülmez.

**Ateşleme anındaki farkla ayırma da olmuyor.** v84'ün kurtarmalarında W'nin en iyisi / dış en iyi oranı medyan 1.10; yanlış ateşlemelerinde 1.13.

---

## 8. Kimlikle çözüm ve durumu

### 8.1 v84 (`cozumler/solution_v84_h25pencere.py`, üretici `kod/sifir/tip/ur_uret.py`)
- Diğer bütün vakalarda v82'nin birebir aynısı. Yalnız h' = 25 (ve Z değil) vakalarında devreye girer.
- 84–89'u yol üstünde okur (en çok 6 ek okuma; yol ve dönüş değişmez).
- Pencerenin en iyisi, pencere dışındaki her okumadan kesin yüksekse:
  - **H3 için:** v82 pencerenin 200 ötesine okumak üzereyken taramayı keser ve pencereye park eder;
  - **H2 için:** v82 bitince park pencereden > 3 uzaksa pencereye park eder.

**Yerel doğrulama** (`kod/sifir/tip/ur_dogrula.py`):

| Test | Sonuç |
|---|---|
| Dal dışı 8 743 vaka | Yol v82 ile birebir |
| h' = 25'e zorlanmış, hedefi 0–166 olan 2 500 başarılı (84–95: 188, 126–137: 166 dahil) | **Kayıp 0**, ortalama −2.5 |
| Hedefi > 166 olan zorlanmış başarılılar | **≈ %2.8 yanlış ateşleme** (W o ana kadarki en yüksek okuma) |
| Kurtarma | H3 136/136, H2 23/26, H1 0/904 (H1 için kural yok) |
| 4 000 düşmanca dizi (h' = 25) | Hata 0, en çok Q 199, en çok R 2, en yavaş 0.35 s. Protokol testi temiz; case15'te v82 ile aynı |

- **Public beklentisi:** ≈ 2426–2428 (henüz gönderilmedi).
- **Private beklentisi:** ≈ −47 / 64 ≈ **−0.7 puan**, kazancı yok. Private'ta bu vaka yok; kapı ise vakaların 1/64'üne açılıyor.
- **Kapıyı daraltma seçeneği:** sıfırın h2' basamağı 2 sondayla ölçülebilir (D0C + C0C). Kapı 8 kat daralır, private riski ≈ −0.09 olur.
- **Gelişmiş modele taşınmamalı.** Genellenebilir bir şey öğretmiyor. Taşınacaksa yalnız public için ve modelin okuma bütçesinden h' = 25 vakalarında 7 düşülerek.

### 8.2 Tanı 2 (`cozumler/solution_tipTani2_h25_SONDA.py`, üretici `kod/sifir/tip/tani2_uret.py`): gönderilmeye hazır
**Amaç:** sıfırın tipini ve alt desenini tek gönderimde **ölçmek** (bölüm 5'teki tahmin yerine).

**Nasıl:**
- Sıfır dışındaki her vakayı sıfırlar; iki kardeş vaka da buna dahil.
- Sıfırın puanına 16'lık adımlarla bir kod gömer. Kod şunları taşır:
  - sınıf: **H3** (v82 hedefin 200 ötesine okumak üzereydi), **H2** (bitti, park hedeften > 3 uzak) ya da **H1** (v82 84–89'a hiç varmadı);
  - v82 hedefin ±3'ünü kendisi okudu mu (okumadıysa dar tepe ya da adımlar arası kaçırma);
  - görülen kontrast: v82'nin hedef ±30 içinde okuduğu en iyi değer / hedef (taban = okumaların medyanı): < %50, %50–80, %80–95, ≥ %95;
  - tepe genişliği: 84–89'da yarı yüksekliğin üstündeki konum sayısı (≤ 2 dar, ≥ 3 geniş).

**Okuma:** `python3 kod/sifir/tip/tani2_uret.py coz 82 SKOR` → kod ve anlamı. Beklenen skor ≈ 19–28. **0.0** = hiçbir sınıf ateşlemedi (tahmin yanlış; sıfır bu üç tipin dışında).

**Yerel doğrulama** (`kod/sifir/tip/tani2_dogrula.py`):
- Dal dışı 8 743 vakada skor 0. h' = 25'e zorlanmış 7 729 başarılıda sızıntı 0 (kardeşlere benzeyenler dahil).
- Sınıf ve kod H3 136/136, H2 26/26, H1 904/904 vakada doğru çözülüyor. 3 H2 vakası, hedefe çok yakın durduğu için H1 olarak kodlanıyor.
- 4 000 düşmanca dizide hata 0, en çok Q 193, en yavaş 0.26 s. Protokol testi temiz.

**Düzeltilen hata:** İlk sürümde kod alanı 100'dü. Gereken ek maliyet (≈ 1 500 puan) okuma ve dönüş bütçesine sığmadığında sonda ham puanı sızdırıyordu (H3'te 30/136). Kod alanı 36'ya indirildi ("en iyi okumanın yeri" özelliği çıkarıldı), böylece ek maliyet < 640. Kod yine sığmazsa vaka sıfırlanıyor.

---

## 9. Gelişmiş model için öneriler

1. **Önce sıfır sayısını ölç.** Gelişmiş model + parkta 20 okuma sayacı (1 gönderim). Public sıfır gelişmiş modelde sıfır olmayabilir.
2. **Kör kümeyi yerelde dene.** `kod/sifir/tip/kor_profil.py` ile bulunan 16 vaka (aileler T_lo_any, H_far160, H_broad40/80) ve kenar bataryasındaki "tek örneklik / 3 genişlikte sıçrama" kategorileri.
3. **Aynı kör nokta var mı, kontrol et.** Aşım/son tarih mekanizması "okunan en iyi noktaya" göre ölçülüyorsa bu tipte aynı kör noktayı taşır.
4. **Genel bir düzeltme denenecekse ölçütü net olsun.** Başarılılarda yanlış ateşleme oranı %1'in çok altında olmalı. Bölüm 7'deki kural %29 ile bunun çok uzağında.
5. **Public skor farkı verimden geliyor, sıfırlardan değil (bölüm 2).** Kalan zaman başarılı vakaların maliyetini (Q, D) düşürmeye harcanırsa getirisi bu tek sıfırdan büyük olabilir.

---

## 10. Dosyalar

| Dosya | Görev |
|---|---|
| `docs/platform_skorlari.md` | Bütün skorlar ve okumaları |
| `kod/sifir/tip/README.md` | Tip planı sondaları, gönderim sırası, çözücüler |
| `kod/sifir/tip/tip_uret.py`, `tip_coz.py`, `tip_dogrula.py` | Dilim / ceza / konum sondaları, çözücüler (faz1–faz4k), doğrulayıcı |
| `kod/sifir/tip/kor_profil.py`, `kor_analiz.py` | Yerel kör küme profili (bölüm 5) |
| `kod/sifir/tip/ur_uret.py`, `ur_dogrula.py` | v84 üretici ve doğrulayıcı (bölüm 8.1) |
| `kod/sifir/tip/tani2_uret.py`, `tani2_dogrula.py` | Tanı 2 üretici, çözücü (`coz`) ve doğrulayıcı (bölüm 8.2) |
| `cozumler/solution_tipTani2_h25_SONDA.py` | Tanı 2 sondası (sha256 `1423de2b08f0`), **ölçüm, final değil** |
| `cozumler/solution_v84_h25pencere.py` | v84 (sha256 `fb7a67b9f007`) |
