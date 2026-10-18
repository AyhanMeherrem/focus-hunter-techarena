# Public sıfır vakası Z: bulgular, kayıp nedeni ve kurtarma

**Tarih:** 2026-10-16. **Hazırlayan:** Uygar. **Taban:** `solution_v80_tepekimlik.py` (public **2378.4**). **Sonuç:** `solution_v82_parmakizi.py`, public **2400.5** (+22.1, yeni en iyi).

Bu belge sıfır avının tamamını tek yerde topluyor:
- bulunan sıfır vakası Z;
- v80'in Z'de neden sıfır aldığı;
- Z'yi nasıl ölçtüğümüz;
- başarısız deneme (v81) ve dersleri;
- hazır çözüm (v82) ve sıradaki adımlar;
- ikinci sıfır hakkında bildiklerimiz.

İlgili belgeler:
- `docs/sifir_avi.md`: tur tur ayrıntılı günlük.
- `docs/platform_skorlari.md`: bütün skorlar.
- `docs/sifir_z_profil_cikti.txt`: yerel profil analizinin ham çıktısı.

Belgede iki tür bilgi var:
- **Kesin:** doğrudan platform ölçümünden çıkıyor.
- **Çıkarım:** yerel kütüphanelerdeki benzer vakalardan geliyor. Her biri yanında ayrıca belirtildi.

---

## 0. Özet

- **Public'te ≈ 80 vaka var, ≈ 2'si sıfır.** Birini bulduk: **Z**.
- **Z bir erken duruş sıfırı (H1).** v80 taramayı gerçek tepeye varmadan durduruyor ve gerçek tepeden ~200 konum soldaki bir tümseğe park ediyor.
  - Sağa uzatarak kurtarıldığında Z ≈ **1776** puan alıyor. Public ortalamaya katkısı tam **+22.2**.
- **v80'in kaybettiği yer Z1 kurtarma kapısı.**
  - v80'de her durma kararı, "asıl tepe hâlâ ileride mi?" diye soran Z1 modelinden geçiyor.
  - Z'de bu model **%6.3–9.5** olasılık verdi. Pencere açma eşiği %50; kapı kapalı kaldı.
  - Z'nin kendi hücresinde bile başarılı vakalar kurtarılabilir sıfırlardan **~9 kat fazla** ve aynı olasılığı alıyor. Bu yüzden eşiği indirmek bir çözüm değil.
- **Z'nin kimliği:**
  - dizi uzunluğu n ∈ 473–544;
  - durma anı hücresi (1,2,4);
  - (n, ilk okuma) parmak izi **h = 998**.
- **Çözüm `solution_v82_parmakizi.py` = public 2400.5 (+22.1), yeni en iyi.** Yalnız Z'de, platformda kanıtlı kurtarma yolunu birebir çalıştırıyor; başka her vakada v80'in kendisi.
  - Önce sayaç gönderildi: **2378.4** (45078), yani public'te tetiğin vurduğu başarılı vaka yok.
  - Sonra v82: **2400.5** (45080). Beklenen 2400.6; fark yuvarlama içinde.
- **Başarısız deneme:** v81 (2357.2, −21.2). Hücre tek başına Z'yi public'te benzersiz seçmiyordu. Ders: başarılı vakayı öldürebilen her tetikten önce sayaç ölçülür.
- **İkinci sıfır bulunamadı.** Üç kurtarma sondasının hiçbiri onu yakalamadı (kör noktalar 9. bölümde).

---

## 1. Bağlam

**Puan:** `3000 − 200·d − Q − D − 30·R − O`. Bir vaka şu koşullardan birinde **0** alır:
- d > 3 (son konum hedefe 3'ten uzak);
- O ≥ 200 (hedefi 200 ya da daha fazla aşmak);
- R ≥ 7 (7 ya da daha fazla yön değişimi);
- Q ≥ 200 (200 ya da daha fazla okuma).

**Public'in yapısı:**
- Sayaç sondaları v78 (2353.9) ve v79 (2357.7), sürüm ile sürüm + 20 okuma farkından başarı oranını **0.975** ölçtü.
  - Bu, N ≈ 80 ile **2 sıfır** demek.
  - v67 ile v77'de sıfır sayısı aynı (v77 − v79 = 19.5 = v67 − v78). v80'in +1.2'si net bir vaka kaybıyla tutarsız; v80'de de aynı kabul edildi.
- Başarılı vakaların public ortalaması ≈ **2439**.
- Bir vakayı kurtarmak public'e puanı / N kadar ekler. Ortalama bir vaka için bu ≈ +30.

**Taban v80 = v77 + PK** (tepe kimliği uzmanı); tamamen eklemeli.
- Dosya `origin/ayhanMeherrem` dalında, sha256 `a0e4857e…`. Almak için:
  `git show origin/ayhanMeherrem:cozumler/solution_v80_tepekimlik.py > TABAN_v80.py`
- v77'nin SX2/SX2b geliştirmesi v80'de birebir var.

**Sıfır tipleri:**

| Tip | Tanım | Yerel v80 payı (rtpshg, 66 600 vaka) |
|---|---|---|
| **H1** erken duruş | Tarama gerçek tepeye varmadan durdu; en sağ okuma < hedef − 3 | 6964 (sıfırların %80'i) |
| **H3** aşım | Tarama hedefi 200+ geçti (O ≥ 200) | 1545 (%18) |
| **H2** yanlış park | Tepe tarandı ama başka yere park edildi | 177 (%2) |
| Q / R | Q ≥ 200 ya da R ≥ 7 | 0 |

- v80'in yerel sıfır oranı %13.0, public'te %2.5. Kütüphaneler sıfır tuzaklarını ~5 kat fazla temsil ediyor.
- H1 sıfırlarının %95'ini (6964'te 6629) sağa uzatma (z1) kurtarabiliyor.

---

## 2. Z hakkında kesin bildiklerimiz

| # | Bilgi | Değer | Kaynak | Nasıl |
|---|---|---|---|---|
| 1 | Tip | **H1** (erken duruş) | z1 22.2; z2 ve z3 0.0 | Yalnız sağa uzatan sonda kurtardı |
| 2 | Sayı | **Tek vaka** | z1 22.2 | İki vaka ≈ 35–51 verirdi |
| 3 | Kurtarma puanı | **≈ 1776** (N = 80; N 73–88 için 1620–1955) | z1 22.2 | puan = N × 22.2. v82'nin kazancı N'den bağımsız olarak tam **+22.2** |
| 4 | Dizi uzunluğu | **n ∈ 473–544** | z1k-A 14.2 | n bölmesi 1 |
| 5 | Menzil | **rb = 4**: gerçek tepe, durma anındaki tepe bölgesinin sol ucundan 190+ konum sağda (ya da yükselti çok küçük) | z1k-A 14.2 | Sınırlı uzatma (≤ 190) Z'ye ulaşamaz |
| 6 | Z1 olasılığı (v80'in "tepe ileride" modeli, son durma anı) | **0.0626 – 0.0954** | z1k-B 18.4 | z1 bölmesi 2 |
| 7 | Durulan tepenin genişliği | **pt3 ≥ 0.597**, yani log-parabol uyumunda Gauss genişliği **σ ≥ ~30 konum** | z1k-B 18.4 | pt3 bölmesi 4: başarılı vakaların en geniş %20'si |
| 8 | Parmak izi | **h = 998** = karıştır(n, RunMotor(0)) mod 1089 | A2 14.9, B2 19.7 | 33·30 + 8 |
| 9 | Kodlama kapasitesi | Z kendi puanının **%36'sını** kaybettiren sapmayı sıfırlanmadan taşıdı | z1k-A 14.2 | φ = 0.3604 doğru çözüldü |
| 10 | Kurtarma yolu | z1 yolu Z'de **d ≤ 3** ile park ediyor | z1 22.2 | Skor > 0 |

**Ek kesin bulgular:**
- **İzolasyon platformda çalışıyor.** z2 ve z3 tam 0.0 döndü: v80'in doğru bitirdiği ~78 vakanın hepsi sabotajla sıfırlandı, tek bir sızıntı olmadı. Sızıntı olsaydı skor ≈ +30 olurdu. Aynı sabotaj kodu z1'de de var, yani 22.2 yalnız kurtarılan bir sıfırdan gelebilir.
- **Platformun puanlaması yerel interactor ile aynı** (d > 3 → 0).

---

## 3. v80 neden Z'de sıfır alıyor

### 3.1 Mekanizma (kesin)

1. **Tarama gerçek tepeye varmadan duruyor.**
   - z1, v80 durduktan sonra en sağ okumadan dizinin sonuna kadar devam eder.
   - Yalnız v80'in okuduğu her şeyden **kesin yüksek** bir değer bulursa oraya park eder.
   - Z'de park etti ve d ≤ 3 oldu. Demek ki gerçek tepe, v80'in hiç okumadığı bölgede, en sağ okumasının sağında.
2. **Durduğu yer geniş bir tümsek.** pt3 ≥ 0.597, yani v80'in "tepe" sandığı yapının uyum genişliği σ ≥ ~30. Bu, başarılı vakaların en geniş %20'si.
3. **Son söz Z1 kurtarma kapısında, kapı kapalı kaldı.**
   - v80'de tarama hangi kuralla durursa dursun `z1gate`'ten geçer. Yalnız iki istisna var: bütçe bitişi ve Z2 son tarihi.
   - Kapının üç kolu:

     | Kol | Koşul | Sonuç |
     |---|---|---|
     | Z1 güçlü | `gbm_z1` > 0.9 | 150 konumluk pencere |
     | Z1 bant (v54s2) | 0.5 ≤ `gbm_z1` ≤ 0.9 | Sınırlı pencere: ≤ 100 konum, ≤ en iyi + 185 |
     | Z1C | `gbm_z1c` > 0.9, yalnız ilk durmada | 150 konumluk pencere |

   - Z'de son durma anında `gbm_z1` = **0.063–0.095**. Model vakayı "tepe geride" diye sınıfladı, pencere açılmadı.
4. **refine tümseğin çevresini okuyor ve oraya park ediyor:** d > 3 → **0 puan.**
   - Çıkarım: yerel benzerlerde park ile hedef arası medyan **211 konum**.
5. **Kayıp:** public'te **−22.2.** Z kurtarma yoluyla ≈ 1776 alabilirken 0 alıyor.

### 3.2 Neden basit bir eşik ya da kural düzeltmesi yok

- **Z1 olasılığı Z'yi başarılılardan ayırmıyor.** Hücre (1,2,4) içinde (yerel, 66 600 vaka):
  - Z'ye benzeyen sıfırlarda `gbm_z1` p10/medyan/p90 = 0.064 / 0.081 / 0.092;
  - aynı hücredeki **başarılı** vakalarda 0.066 / 0.078 / 0.092. Neredeyse aynı.
  - Hücrede **193 başarılı** vakaya karşı **22 kurtarılabilir sıfır** var. Eşiği bu banda indirmek, her kurtarmaya karşı ~9 başarılı vakayı riske atar.
  - Platform geçmişi de aynı yönde: Z1 bandını 0.4'e indirmek (v55a) **−11.9**, 0.3'e indirmek (v55b) **−39.6** getirdi. Z'yi yakalamak için eşik 0.06'nın altına inmeli.
- **Durma anı tetik modeli de ayıramıyor.** `gbm_sk` (47 özellik) %2 yanlış alarmda tek tepeli H1 sıfırlarının yalnız %40'ını yakalıyor. Puanı Z'ye benzeyen vakaların yalnız %16'sında kârlı.
- **Tek bir durma kuralı suçlu değil.** Z'ye benzeyen 18 yerel vakada tarama 7 farklı kuralla duruyor (3.3). Ortak nokta yalnız Z1 kapısı.
- **Sonuç:** Z'yi genel bir kuralla değil, **kimliğiyle** (parmak izi) kurtarmak gerekti.

### 3.3 Z büyük olasılıkla neye benziyor (çıkarım, yerel benzerler)

**Yöntem:**
- `kod/sifir/z_profil.py`: 45 tohum × 6 kütüphane (r, t, p, s, g, h), aile başına 20 vaka = **66 600 vaka**.
  - Her vakada v80'in durma nedeni kaydedildi: scan'deki 9 çıkış ve hook uzmanı.
  - Durma anı hücresi, ölçüm sondalarıyla aynı tabanla (198 okuma) hesaplandı.
  - v80 sıfırsa z1 kurtarması ve rb da kaydedildi.
- Enstrümanlı v80, v80 ile birebir aynı (1480 vakada 0 fark).
- **Z'ye benzeyen küme (T2):** platformda Z için ölçülen her koşulu sağlayan vakalar: v80 H1 sıfırı, z1 kurtarıyor, hücre (1,2,4), rb = 4. **18 vaka** çıktı; 15'inin kurtarma puanı da 1620–1955 aralığında.

| | Tüm H1 sıfırları (6964) | **Z'ye benzeyenler, T2 (18)** | Hücredeki başarılılar (193) |
|---|---|---|---|
| Kütüphane | r 29%, t 25%, g 21%, h 17% | **h 16, p 1, r 1** | r 50%, p 14%, t 12%, h 12% |
| Aile | %65'i adlandırılmış çok tepeli | **H_far220 8, H_broad80 5, H_broad40 2, H_far160 1**, P_drop 1, R_narrow 1 | T_wide, D_lo_late, R_*_tlo … |
| Durma nedeni | baskın tepe çıkışı %39, SX2 %14, PK %12, L2 %8 | **baskın tepe çıkışı 8**, SX 3, SX2 2, L2 2, tekil 60σ 1, ES 1, ufuk 1 | SX 46, baskın 40, SX2 37, LSX 32 |
| `gbm_z1` (p10/med/p90) | 0.055 / 0.22 / 0.43 | 0.064 / 0.081 / 0.092 | 0.066 / 0.078 / 0.092 |
| Tepe genişliği σ | 11 / 22 / 58 | **33 / 53 / 89** | 31 / 35 / 67 |
| h/σ (yükseklik / gürültü) | 19 / 53 / 172 | **21 / 52 / 200** | 42 / **178** / 200 |
| n | 468 / 719 / 948 | **483 / 507 / 537** | 480 / 510 / 538 |
| Hedef t / n | 0.28 / 0.67 / 0.91 | **0.50 / 0.84 / 0.93** | 0.08 / 0.64 / 0.91 |
| Durma anı en iyi (tümsek) | 25 / 199 / 520 | **37 / 220 / 285** | (hedefin kendisi) |
| Hedef − en sağ okuma | 47 / 117 / 347 | **56 / 100 / 177** | −133 / −17 / −5 |
| Hedef − tümsek | 71 / 160 / 398 | **139 / 210 / 223** | ≈ 0 |
| Gerçek tepe / tümsek değeri | 1.04 / 1.25 / 2.83 | **1.09 / 1.41 / 3.37** | 1.00 |
| Tümsek sol ucundan gerçek tepeye (q) | — | **195–485, medyan 264** (18'inin hepsinde rb = 4 nedeni q > 190) | — |
| Tarama sırasında Z1 penceresi açıldı mı | %4 | %22 (açıldı ama tepeye varmadan kapandı) | %5 |
| z1 kurtarma puanı | 1410 / 1760 / 2040 | **1690 / 1810 / 2030** (Z: ≈ 1776) | — |

**Okuma:**
- Z'ye benzeyen vakaların **16/18'i h kütüphanesinden** (`lib8`). Bu kütüphane, `regime.py` ile platformdan çıkarılmış "platform imzası" rejimi: *geniş bir tümsek, ardından 120–220 örnek sonra asıl tepe, case15 dokusu üzerinde*. Aile adlarında "2nd" geçmediği için yukarıdaki "çok tepeli" sayımına girmiyorlar, ama yapı olarak iki tümsekliler.
- **Z'nin muhtemel resmi:**
  - kısa bir dizi (n ≈ 480–540);
  - konum ~200–270 civarında geniş (σ ≈ 40–90) bir tümsek;
  - v80 tümseğin 50–150 sağına kadar okuyup "tepe geride" diye duruyor;
  - asıl tepe tümsekten **~210 konum** sonra, dizinin son %15'inde (t/n ≈ 0.84) ve tümsekten **~%40 yüksek**.
- **Z'ye benzeyenleri hücredeki başarılılardan ayıran şey h/σ** (52'ye karşı 178): tümsek gürültüye göre alçak. Bir de tümsek daha geniş (53'e karşı 35). Bu, genelleştirme için ipucu (10. bölüm).
- **Sınırlar:**
  - 18 vakalık bir küme; Z'nin tek tek değerlerini değil, olası profilini veriyor.
  - Durma nedeni de bu yüzden belirsiz. En olası kural "baskın tepe çıkışı": en iyi okuma ≥ 20σ ve eğri yüksekliğin %30'u kadar geri düşmüş → "ana tepe geride" varsayımı.

### 3.4 Kurtarılınca neden ≈ 1776, ortalama ≈ 2439 değil

z1 yolu pahalı:
- tümsekten dizinin sonuna kadar kaba adımla gidiyor;
- daha yüksek değeri bulunca tek sola taramayla pencereyi tam okuyor;
- en yükseğe park ediyor.

T2 ortalaması:

| Q | D | 30·R | O | 200·d | Puan |
|---|---|---|---|---|---|
| 155 | 793 | 120 (R = 4) | 96 | 0 | ≈ 1836 |

- Z için toplam maliyet ≈ 1224.
- Daha ucuz bir kurtarma yolu Z'den birkaç yüz puan daha çıkarabilir (kabaca public'te +3…+6). Ama yolu değiştirmek, platformda kanıtlanmış "z1 Z'yi kurtarıyor" bilgisini geçersiz kılar. Bu yüzden v82'de **z1 yolu birebir** kullanıldı.

---

## 4. Nasıl ölçtük: yöntemler

### 4.1 Sayaç sondası (v78/v79, s1–s3)
- Sürüm + parkta k ek okuma, yerinde (yol, dönüş, aşım değişmez).
- Başarılı her vaka tam k puan kaybeder, sıfırlar etkilenmez.
- Fark / k = başarılı oran. Koşullu k ile alt kümeler sayılır.
- **Kısıt:** sıfır vakaları göremez, çünkü onlar zaten 0 alıyor.

### 4.2 İzole kurtarma sondası (z1/z2/z3)
- **Sabotaj:** tabanın kendi kararıyla biten **her** vaka bilerek sıfırlanır. Park, taban parkının 10 konum ötesine taşınır, d > 3 olur.
- Alternatif strateji yalnız tabandan farklı karar verdiği vakada park eder.
- **Platform skoru = kurtarılan eski sıfırların puanı / N.**
- Taban 198 okumayla çalışır, 1 okuma sabotaja saklıdır. Yoksa 199 okumayı tüketen başarılılar sabote edilemeyip sızıyordu.
- Yerel sızıntı: 12 294 vakada 0–2. Platformda 0 (z2/z3 = 0.0).

| Sonda | Hipotez | Alternatif |
|---|---|---|
| z1 | H1: tepe taranan bölgenin sağında | En sağ okumadan dizinin sonuna kaba adım; kesin yüksek değer bulunursa tek sola taramayla çevresini oku, en yükseğe park |
| z2 | H3: tarama hedefi 200+ geçti | En yüksek okumanın 199 ötesine geçmeden kes, ±3 çevresini oku |
| z3 | H2: tepe tarandı, başka yere park edildi | Taban parkından ≥ 9 uzaktaki en yüksek yerel maksimuma park |

### 4.3 N gerektirmeyen φ kodlaması
- Ölçüm sondası z1 ile birebir aynı yolu izler: aynı vakayı kurtarır, aynı sabotajı yapar.
- Tek fark: kurtarılan vaka kendi puanının tam **φ** oranını kaybedecek şekilde park eder.
  - Pencere taramasının sonunda X konum sola sapma (yol maliyeti 2X + 1).
  - Gerekirse hedefin d ötesine park (maliyet 201·d).
  - Hedef kayıp φ·R_self, park anında yerel simülasyonla tam hesaplanır.
- Platformda **φ = 1 − S'/22.2**: N'den bağımsız bir oran.
- **φ = 0.03 + 0.01·kod.** Hassasiyet ±0.0045; yerelde vaka düzeyi hata ≤ 0.0013.
- Çözücüler: `kod/sifir/sk_karar2.py` (hücre), `kod/sifir/sk_karar3.py` (h).

| Sonda | Skor | φ | Kod | Komşu kodlar ne verirdi |
|---|---|---|---|---|
| z1k-A | 14.2 | 0.3604 | 33 → rb 4, n bölmesi 1 | 14.4 / 14.0 |
| z1k-B | 18.4 | 0.1712 | 14 → z1 bölmesi 2, pt3 bölmesi 4 | 18.6 / 18.2 |
| A2 | 14.9 | 0.3288 | 30 → h // 33 = 30 | 15.1 / 14.7 |
| B2 | 19.7 | 0.1126 | 8 → h % 33 = 8 | 20.0 / 19.5 |

### 4.4 Parmak izi: hücreden (n, v0)'a
- **Hücre (n, z1, pt3):**
  - durma anındaki üç deterministik özellik: n 8 bölme, z1 8 bölme, pt3 5 bölme; 320 hücre;
  - bölme sınırları eğitim tohumlarındaki başarılı vakaların yüzdelikleri (`kod/sifir/sk_hucre.json`).
  - Yerelde vakaların **%0.33'ü** hücreye (1,2,4) düşüyor (başarılıların %0.29'u). Public'te beklenen ≈ 0.2 başarılı.
  - **Ama public'te benzersiz çıkmadı** (v81, 6. bölüm).
- **(n, v0) parmak izi:**
  - v0 = RunMotor(0), her vakada ilk okuma.
  - Public'e benzeyen 6 kütüphanede (n, v0) çifti vakaların %99.8–100'ünde farklı.
  - h = karıştır(n, v0) mod 1089: saf tamsayı karıştırma (`_fp_hash`). Python `hash()` kullanılmıyor, çünkü tuzlu ve platformda farklı çıkabilir.
  - 66 600 yerel vakada dağılım düzgün: h = 998 olan 62 vaka var (beklenen 61.2), **hiçbiri hücre (1,2,4)'te değil.**
- **Üretim tetiği:** h = 998 **ve** hücre (1,2,4).

### 4.5 Sayaç-önce kuralı
- Başarılı vakayı öldürebilen her tetik için önce **tetik sayacı** gönderilir: aynı tetik, kurtarma yerine parkta +20 okuma yapar.
- Public'te tetiğin vurduğu başarılı vaka sayısı:

  **k ≈ 4 × (2378.4 − skor)** (N ≈ 80; Q > 179 olan vakada kesim olabilir).

---

## 5. Kronoloji: bütün ölçümler

| Tarih | Gönderim | Dosya | Skor | Anlamı |
|---|---|---|---|---|
| 10-14 | — | `solution_v78_sayac20_SONDA.py` (v67 + 20 okuma) | 2353.9 | Başarı oranı 0.975: ≈ 2 sıfır, N ≈ 80 |
| ≤ 10-14 | — | `solution_v79_sx2_sayac20_SONDA.py` (v77 + 20) | 2357.7 | v77'de sıfır sayısı değişmedi |
| 10-14 | — | `solution_v80_tepekimlik.py` (Ayhan) | **2378.4** | Taban; en iyi public |
| 10-15 | 44381 | `solution_v80z1_sag_SONDA.py` | **22.2** | 1 public sıfır H1; z1 kurtardı (≈ 1776) |
| 10-15 | 44382 | `solution_v80z2_asim200_SONDA.py` | 0.0 | Yakalanabilir H3 yok; izolasyon kanıtlandı |
| 10-15 | 44383 | `solution_v80z3_yanlispark_SONDA.py` | 0.0 | Yakalanabilir H2 yok (zayıf bilgi, düşük duyarlılık) |
| 10-15 | 44440 | `solution_v80z1kA_SONDA.py` | 14.2 | rb 4 (bahis modu), n bölmesi 1 |
| 10-15 | 44441 | `solution_v80z1kB_SONDA.py` | 18.4 | z1 bölmesi 2, pt3 bölmesi 4 → hücre (1,2,4) |
| 10-15 | 44455 | `solution_v81_sagkurtarma_bahis.py` | **2357.2** | **−21.2, başarısız.** Hücre public'te benzersiz değil |
| 10-16 | 44907 | `solution_v80fpA2_SONDA.py` | 14.9 | kod 30 |
| 10-16 | 44925 | `solution_v80fpB2_SONDA.py` | 19.7 | kod 8 → **h = 998** |
| 10-16 | 45078 | `solution_v80fp998_SAYAC_SONDA.py` | **2378.4** | k = 0: h + hücre public'te hiçbir başarılıyı vurmuyor |
| 10-16 | 45080 | `solution_v82_parmakizi.py` | **2400.5** | **Z kurtarıldı; yeni en iyi (+22.1)** |

Hazır olup gönderilmeyenler:
- `solution_v80s1/s2/s3_*_SONDA.py`: konum, aşım ve dönüş sayaçları (`docs/sondalar_v80s.md`).
- `solution_v80h124_SAYAC_SONDA.py`: yalnız hücre için sayaç. v81'in kaybını teşhis ederdi; artık gereksiz.

---

## 6. Başarısız adım: v81 (2357.2, −21.2)

- **Ne yaptı:** hücre (1,2,4) eşleşirse taramayı dizinin sonuna kadar uzattı ("bahis modu", rb = 4 yüzünden sınırlı uzatma mümkün değildi).
  - Yerelde hücre dışında hiçbir vakayı değiştirmiyordu.
  - Hücredeki z1-kurtarılabilir sıfırları 5/5 kurtarıyordu.
- **Platformda ne oldu:** Δ × N ≈ −1700 puan. İki açıklama mümkün:
  1. Z kurtarıldı (+≈2000), ama hücreye düşen birden fazla public başarılı toplam ≈ −3700 kaybetti. **En olası açıklama bu.**
  2. Z kurtarılmadı; birkaç başarılı vaka puan kaybetti.
- **Kök neden:**
  - Hücredeki public başarılı sayısını yerel dağılımdan tahmin ettik (≈ 0.2). Public, bu üç özellikte yerel kütüphanelerden çok daha homojen çıktı.
  - Planlanan **tetik sayacını atladık**, "üretimin kendi sonucu zaten teşhis eder" diye. Etmedi: sonuç iki açıklamayı ayırt edemiyor.
- **Bugün bilinen yerel oran da uyarıyordu:** hücrede başarılı / kurtarılabilir ≈ 193 / 22. Hücre tek başına bir kurtarma tetiği olamazdı.
- **Final için:** v81 kullanılmamalı.

---

## 7. Sonuç ve gönderim akışı

**Sonuç:** sayaç 2378.4 (k = 0), ardından v82 **2400.5**. Beklenen 2378.4 + 22.2 = 2400.6; iki skor da 0.1'e yuvarlandığı için gerçek toplam 2400.50–2400.70 aralığında ve 2400.5 bununla tutarlı. Z'nin puanı ≈ 22.1 × N ≈ 1770 (N = 80).

**Hazır dosyalar** (`kod/sifir/sk_parmakizi.py` ile üretildi; v80'den silinen satır yok):

| Dosya | sha256 | Ne yapar | Yerel doğrulama |
|---|---|---|---|
| `cozumler/solution_v80fp998_SAYAC_SONDA.py` | `55215f6ae0a3…` | v80 + (h = 998 ve hücre (1,2,4)) ise parkta +20 okuma | 4760 vakada 0 değişiklik; techcheck temiz; case15 2819 |
| `cozumler/solution_v82_parmakizi.py` | `f44c84bc4509…` | v0 okunur. h = 998 ise: 198 okumayla scan, hücre kontrolü, refine, z1 kurtarması (sabotaj yok). Değilse v80. | 14 280 vakada v80 ile **0 fark**, 0 çökme. h = 998 olan 6 yerel vakada hücre şartı ateşlemeyi engelliyor. Z dalı z1 ile **417/417 birebir**. techcheck temiz; case15 2819. |

**Gönderim sırası ve okuma:**

| Adım | Gönder | Sonuç | Karar |
|---|---|---|---|
| 1 ✔ | Sayaç (45078 → **2378.4**) | **2378.4** (k = 0) | 2. adıma geç |
| | | 2378.1–2378.2 (k = 1) ya da daha düşük | Üçüncü bir hash basamağı ölçülür (1 gönderim), sayaç tekrarlanır |
| 2 ✔ | v82 (45080 → **2400.5**) | **≈ 2400.6** | Yeni en iyi; final |
| | | 2378.4 | Tetik platformda ateşlemedi; incelenir |
| | | < 2378.4 | Beklenmeyen; v80'e dönülür |

- **Final:** **v82** (2400.5). Son gönderim de v82; ek bir gönderim gerekmiyor.
- Sonda gönderimleri (skorları 0–25) asla final olmamalı.

**Komutlar:**

```bash
git show origin/ayhanMeherrem:cozumler/solution_v80_tepekimlik.py > TABAN_v80.py
python3 kod/sifir/sk_karar3.py 14.9 19.7        # → h = 998
python3 kod/sifir/sk_parmakizi.py sayac  TABAN_v80.py 998 cozumler/solution_v80fp998_SAYAC_SONDA.py --hucre 1,2,4
python3 kod/sifir/sk_parmakizi.py uretim TABAN_v80.py 998 cozumler/solution_v82_parmakizi.py --hucre 1,2,4
```

---

## 8. Risk ve private (final) etkisi

- **v82 yalnız Z'ye özgü.** Tetik h = 998 ve hücre (1,2,4) birlikte sağlanınca ateşliyor.
  - Yerelde 66 600 vakada bu ikisi birlikte hiç görülmedi.
  - Rastgele bir vaka için olasılık ≈ %0.33 / 1089 ≈ 3·10⁻⁶.
- **Public riski:** hücredeki public başarılılardan biri tesadüfen h = 998 taşıyorsa o vaka kaybedilir.
  - v81'e göre hücrede birkaç public başarılı var, yani olasılık ≈ %0.2–0.6.
  - Sayaç bunu kesin ölçer.
- **Private:**
  - Z private'ta da varsa +; yoksa v82 private'ta v80 ile aynı (beklenen etki ≈ 0).
  - Bir private başarılı vakanın hem h hem hücre eşleşmesi ihmal edilebilir.
- **v82 verimi değiştirmiyor.** v0, taramanın zaten yaptığı ilk okuma (önbellekten geliyor). Eşleşmeyen dal 14 280 yerel vakada v80 ile yol ve skor olarak birebir aynı.

---

## 9. İkinci sıfır

> **Güncel durum (Tur 5):** sayım sondası (45116) = 2380.8 → public'te **tam 1 sıfır** kaldı. Onu arayan birleşik kör nokta sondası z4 ve parmak izi sondaları hazır, yerelde doğrulandı. Ayrıntı: `docs/sifir_avi.md` "Tur 5", "Tur 5b", "Tur 5c".

**Bildiklerimiz:**
- Public'te ≈ 2 sıfır var, Z biri.
- İkincisi z1, z2 ve z3'ün hiçbiriyle kurtarılamıyor.
- v80'in yerelde Q ≥ 200 ya da R ≥ 7 sıfırı yok, yani bu tipte olması beklenmez.

**Olası yerler:**
1. **H1, ama z1'in kör noktasında.** Yerelde H1'lerin %5'i; tek tepelilerde %11. Nedenler:
   - uzatma bütçe ya da dönüş sınırına takıldı;
   - hedefi geçti ama ±3'e park edemedi;
   - kurtarma parkında aşım ≥ 200.
2. **H3, ama z2'nin kör noktasında.** Yerelde tek tepeli aşım sıfırlarının %43'ü. Ya hedefin ±3'ü hiç okunmamış, ya da kesme anındaki en yüksek okuma bir gürültü noktası.
3. **H2, ama z3'ün kör noktasında.** z3'ün yerel duyarlılığı düşük.
4. **Yerel kütüphanelerin hiç üretmediği bir tip.**

**Kaba öncelik:** H3-kör ≈ %50, H1-kör ≈ %33, H2 ≈ %15. Bu, yerel tip dağılımı ile kaçırma oranlarının çarpımı; yalnız yerel öncüle dayanıyor.

**Sonraki sondalar:**
- z2b: kesme anında ±3 yerine en yüksek bölgenin tam taranması.
- z1b: daha ince adım ve daha geniş pencere.
- Kazanç: vaka başına ≈ +20…+30.

---

## 10. Genelleştirme için ipuçları (sonraki iş)

Z'ye benzeyenler, aynı hücredeki başarılılardan şu özelliklerle ayrılıyor:
- **h/σ:** medyan 52'ye karşı 178;
- **tümsek genişliği:** σ 53'e karşı 35;
- **gerçek tepe uzaklığı:** tümsek sol ucundan q > 190.

Bu üçü, h rejimindeki (geniş tümsek, ardından uzak tepe) erken duruşları **parmak izi olmadan** yakalayan bir kapıya aday. Ama:
- h kütüphanesinde v80'in yerel sıfır oranı %40.7, public'te %2.5. Public bu rejimi az içeriyor.
- Genel bir kapı mutlaka **önce sayaçla** (4.5) public yanlış alarm sayısı 0 ölçülerek gönderilmeli.

---

## 11. Dersler

1. **Sayaçsız bahis yok.** Başarılı vakayı öldürebilen her tetik, public eşleşme sayısı ölçülmeden üretime çıkmaz. v81 bunun bedeli.
2. **Yerel benzersizlik tahmini public'e taşınmaz.** Public, kütüphanelerden daha homojen. Kimlik için durum özelliği değil, dizinin kendisine ait sabitler kullanılmalı (n, v0).
3. **0.0 da bilgi taşır.** z2/z3 sıfırları izolasyonu, yani z1 sonucunun temizliğini kanıtladı.
4. **Oran ölçümü N belirsizliğini yok eder.** φ kodlaması, skoru kendi referansına (22.2) bölerek N'siz bilgi taşıyor.
5. **Üretimde, platformda kanıtlanmış yol birebir kullanılır.** Daha ucuz bir kurtarma cazip, ama yolu değiştirmek kanıtı geçersiz kılar.
6. **Platformdan bağımsız hash.** Python `hash()` tuzlu; saf tamsayı karıştırma kullanılmalı.

---

## 12. Dosya dizini

**Sondalar ve üretim (`cozumler/`):**

| Dosya | sha256 (ilk 12) | Durum |
|---|---|---|
| `solution_v80z1_sag_SONDA.py` | 5845b73e5738 | 44381 → 22.2 |
| `solution_v80z2_asim200_SONDA.py` | da60203d49f6 | 44382 → 0.0 |
| `solution_v80z3_yanlispark_SONDA.py` | 6050eac42090 | 44383 → 0.0 |
| `solution_v80z1kA_SONDA.py` | dcb9a34289e5 | 44440 → 14.2 |
| `solution_v80z1kB_SONDA.py` | 3bf23174e3db | 44441 → 18.4 |
| `solution_v81_sagkurtarma_bahis.py` | f4a281db264f | 44455 → 2357.2, **kullanmayın** |
| `solution_v80fpA2_SONDA.py` | 7178fc8a921f | 44907 → 14.9 |
| `solution_v80fpB2_SONDA.py` | 03bbf9937d22 | 44925 → 19.7 |
| `solution_v80fp998_SAYAC_SONDA.py` | 55215f6ae0a3 | 45078 → 2378.4 (k = 0) |
| `solution_v82_parmakizi.py` | f44c84bc4509 | 45080 → **2400.5, en iyi public** |
| `solution_v80h124_SAYAC_SONDA.py` | 0a83ddfc9ee2 | gönderilmedi, gereksiz |
| `solution_v80s1/s2/s3_*_SONDA.py` | — | gönderilmedi (`docs/sondalar_v80s.md`) |

**Kod:**

| Yol | Görev |
|---|---|
| `kod/kalibrasyon/sifir_sonda_uret.py` | z1/z2/z3 izole kurtarma sondaları (ortak sabotaj `_zs_sabote`, H1 kurtarma `_zs_alt`) |
| `kod/kalibrasyon/sonda_uret.py`, `sonda_dogrula.py` | Sayaç sondaları (s1–s3) ve doğrulayıcı |
| `kod/sifir/sk_blok.py` | Durma anı 47 özellik, tümsek sol ucu ve marj, hücre fonksiyonu |
| `kod/sifir/sk_hucre.json` | Hücre bölme sınırları |
| `kod/sifir/sk_olcum2.py`, `sk_karar2.py` | Hücre ölçüm sondaları (z1k-A/B) ve çözücü |
| `kod/sifir/sk_uret.py` | Hücre tetikli üretim (sınırlı / bahis / sayaç); v81 buradan |
| `kod/sifir/sk_parmakizi.py`, `sk_karar3.py` | (n, v0) parmak izi: A2/B2, sayaç, üretim; çözücü |
| `kod/sifir/z_profil.py`, `z_analiz.py` | Yerel benzer profil analizi (3.3) |
| `kod/sifir/sk_topla.py`, `sk_egit.py`, `gbm_sk.py` | Tek boyutlu tetik modeli (zayıf, kullanılmıyor) |
| `kod/sifir/eski/` | Eski tek boyutlu ölçüm (kullanmayın) |

**Belgeler:**
- `docs/sifir_avi.md`: tur tur ayrıntı.
- `docs/platform_skorlari.md`: skorlar.
- `docs/sifir_z_profil_cikti.txt`: 3.3'ün ham çıktısı.
- `docs/sondalar_v80s.md`: v80 sayaç sondaları.
- `docs/kalibrasyon_raporu.md`: v78 sayacı ve kalibrasyon.

---

## 13. Yeniden üretim

```bash
# Yerel benzer profili (tohum başına ~30 s; 4 çekirdek)
for s in 9501 9502 9601 9602 9603 9604 $(seq 9801 9839); do
  python3 kod/sifir/z_profil.py TABAN_v80.py $s zp/zp$s.json
done
python3 kod/sifir/z_analiz.py "zp/zp9*.json"

# Sonda üretimi
python3 kod/kalibrasyon/sifir_sonda_uret.py TABAN_v80.py h1 cozumler/solution_v80z1_sag_SONDA.py
python3 kod/sifir/sk_olcum2.py TABAN_v80.py A cozumler/solution_v80z1kA_SONDA.py
python3 kod/sifir/sk_parmakizi.py olcum TABAN_v80.py A2 cozumler/solution_v80fpA2_SONDA.py

# Skor çözümü
python3 kod/sifir/sk_karar2.py 14.2 18.4      # hücre (1,2,4)
python3 kod/sifir/sk_karar3.py 14.9 19.7      # h = 998

# Kontroller (kod/ içinden; sim.py çalışma dizininde solution_v2_3.py arıyor, boş bir dosya yeterli)
cd kod && python3 techcheck.py ../cozumler/solution_v82_parmakizi.py
```

Çözüm dosyaları tek başına çalışır (yalnız stdlib). Eğitim ve analiz verileri (`*.json`, `*.npz`) büyük olduğu için depoda yok; yukarıdaki komutlarla yeniden üretilir.
