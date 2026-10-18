# v80 koşullu sayaç sondaları: s1 konum, s2 aşım, s3 dönüş (2026-10-15)

**Amaç:** Puan kazanmak değil, public'in yapısını doğrudan ölçmek. Böylece sıradaki büyük işi (PK + veto, sol rafine düzeltmesi ya da sıfır avı), o işin hedeflediği puanın public'te gerçekten olup olmadığını bilerek seçeriz. v80'in dersi: yerelde r'de +6 verim, platformda +1.2.

**Taban:** `solution_v80_tepekimlik.py`, public 2378.4, sha256 `a0e4857ea08811fa…`.
- Bu dosya şimdilik yalnız `origin/ayhanMeherrem` dalında. Almak için: `git show origin/ayhanMeherrem:cozumler/solution_v80_tepekimlik.py > /tmp/v80.py`. Daha temiz yol: dalı birleştirmek.
- **v80'de v77'nin geliştirmesi (SX2/SX2b) var.** v80 = v77 + PK, tamamen eklemeli. Diff yalnız üç ekleme: `gbm_pk`, `pkx`/`pkgate` ve hook satırı. `gbm_sx2`, `gbm_sx2b` ve `sgate2` metin olarak aynı. PK kapatılınca v80, 14 280 vakada v77 ile yol düzeyinde birebir aynı (0 farklı vaka).

## Dosyalar
| Dosya | k (parkta yerinde ek okuma) | Ölçtüğü |
|---|---|---|
| `cozumler/solution_v80s1_konum_SONDA.py` | `park // 50` (0–19) | public ortalama hedef konumu t̄ |
| `cozumler/solution_v80s2_asim_SONDA.py` | `min(30, (rightmost − park) // 5)` | public ortalama aşım (150'de kırpılmış) |
| `cozumler/solution_v80s3_donus_SONDA.py` | dönüş ≥ 2 ise 20 | ikinci dönüşlü (sol rafine) vaka payı |
| `kod/kalibrasyon/sonda_uret.py` | üretici: `TABAN.py {sayac,konum,asim,donus} CIKTI.py` | başka tabana yeniden üretmek için |
| `kod/kalibrasyon/sonda_dogrula.py` | doğrulayıcı + yerel referans tablosu | |

**Neden güvenli:** Ek okumalar rafineden sonra, park konumunda yapılıyor (yön 0). Yol, dönüş, aşım ve park konumu değişmiyor. Başarılı her vaka tam k puan kaybediyor, sıfır vakalar etkilenmiyor. `QUERY_LIMIT` 199 olduğu için Q ≥ 200 sıfırı oluşmuyor. Yöntem v78/v79 sayaç sondasının aynısı, yalnız k koşullu.

## Platform sonucunu okuma
```
Δ = 2378.4 − sonda skoru
m = Δ / 0.975            # başarılı vakada ortalama ek okuma (0.975 = başarılı oranı, v78/v79 sondalarından)
s1:  t̄  ≈ 50·m + 24.5    →  C_pub = 3000 − 2439.4 − t̄   (başarılı vakada kontrol edilebilir kayıp)
s2:  Ō  ≈ 5·m + 2        →  aşım maliyeti ≈ 3·Ō / vaka  (aşım + geri dönüş yolu)
s3:  pay = m / 20        →  sol rafine tavanı ≈ 53 × pay / vaka
```
- N'yi bilmek gerekmiyor; başarılı oran yeterli.
- Hassasiyet (skor 0.1 yuvarlaması): t̄ ±5, Ō ±0.5, pay ±0.5 puan.

## Yerel referans (v80, 14 280 vaka; "public bu kütüphane gibi olsaydı" sonda skoru)
Tahmin edilen değerler gerçek değerleri r/t/p/s/g'de ±3 içinde buluyor (o/x'te bütçe kırpması yüzünden biraz düşük).

| Kütüphane | s1 skoru | t̄ (gerçek) | s2 skoru | Ō (gerçek) | s3 skoru | R≥2 payı |
|---|---|---|---|---|---|---|
| r | 2372.8 | 311 | 2375.0 | 20.0 | 2375.6 | %14.4 |
| t | 2372.2 | 346 | 2373.8 | 25.9 | 2375.0 | %17.8 |
| p | 2373.9 | 251 | 2372.9 | 30.3 | 2370.9 | %38.6 |
| s | 2372.1 | 345 | 2374.3 | 23.1 | 2375.9 | %13.0 |
| g | 2372.7 | 318 | 2373.0 | 29.5 | 2374.3 | %21.0 |
| h | 2371.3 | 392 | 2366.0 | 68.5 | 2364.2 | %73.6 |
| r+t+p+s | 2372.8 | 313 | 2374.2 | 23.6 | 2374.6 | %19.3 |

## Karar tablosu
**s1 (konum):** public'te başarılı vakanın ortalaması 2439.4 = 3000 − t̄ − C_pub. Yerel r'de C = 157.

| Sonuç | C_pub | Anlamı |
|---|---|---|
| t̄ ≤ 360 (skor ≥ ~2371.9) | ≥ 200 | Algoritma public'te yerelden savurgan. Verim hattı öncelikli. |
| t̄ 360–430 | 130–200 | Verim ve sıfır hatları ikisi de açık; s2 ve s3'e göre seç. |
| t̄ ≥ 430 (skor ≤ ~2370.5) | ≤ 130 | Verim tavana yakın; dönüş (30) + okuma + aşım tabanı ≈ 60–80. Liderlerle fark (~70) verimden kapanamaz → sıfır hattı. |

**s2 (aşım):**
- Ō ≤ 12 (skor ≥ ~2376.5): aşım havuzu küçük (≤ ~36 / vaka). PK + veto ve daha düşük eşik hattının public değeri az → kapat.
- Ō ≈ 20 ya da üstü (skor ≤ ~2375.0, r düzeyi): havuz var. O zaman v80'in düşük taşınmasının nedeni havuzun yokluğu değil, PK'nin public'teki tiplerde ateşlememesi olabilir. Sonraki sonda: PK ateşleme sayacı.

**s3 (dönüş):**
- pay ≥ %10 (skor ≤ ~2376.4): sol rafine düzeltmesi değer. Tavan ≥ 5.3 / vaka, gerçekçi public kazancı +2…+3. Yalnız rafine son aşamasına dokunur, tarama politikası ve durma uzmanları değişmez.
- pay ≤ %5 (skor ≥ ~2377.4): kapat.

## Varsayımlar ve riskler
- v80'in başarılı oranı 0.975 kabul edildi (v67/v77 ile aynı 2 sıfır). v80 − v77 = +1.2 net bir vaka kaybıyla tutarsız: bir kayıp ≈ −30 eder. 3 sıfır olsaydı tahminler yalnız %1.3 kayardı.
- Sondalar yalnız başarılı vakaları görür. 2 sıfırın tipi hakkında bilgi vermez.
- Public ≈ 80 vaka. Payların private'a genellemesinde örnekleme hatası var (ör. %10 ± 3.4).
- Sonda gönderimleri gerçek sürüm değil. Finalde hangi gönderimin kullanıldığından emin olun.

## Yerel doğrulama (2026-10-15)
- 14 280 vaka (tohum 9501–9502 ve 9601–9604, 8 kütüphane), üç sondada da:
  - sıfır kümesi aynı, yeni sıfır yok;
  - yol = v80 yolu + parkta okumalar;
  - puan düşüşü `min(k, 199 − Q)` ile birebir (0 sapma);
  - D/R/O/d değişmiyor.
- s3'te `search.reversals` platformun dönüş sayısıyla birebir.
- Resmi `interactor.py` ile case15: v80 2819, s1 2818, s2 2817, s3 2819 (beklenen).
- `techcheck`: üçünde ihlal 0, maxQ 199, küçük n hatası 0, standalone çalışıyor, en yavaş 0.6 s (v80 tabanı da 0.6 s).
  - Not: `sim.py` açılışta `solution_v2_3.py`'yi okuyor; çalıştırma dizinine boş bir dosya koymak yetiyor.

## Gönderim sırası
1. s1 (konum): bütün yolu seçer.
2. s2 (aşım): PK + veto hattına karar.
3. s3 (dönüş): sol rafine düzeltmesine karar.

Her sonucu `docs/platform_skorlari.md`'ye ekleyin ve m ile dönüştürülen değeri bu belgeye yazın.
