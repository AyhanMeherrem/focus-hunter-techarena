# Ajan deney günlüğü

Kurallar: `AJAN_PROMPT.md`. Bütün kod `8_ajan_deneyleri/kod/`, varyantlar `varyantlar/`, adaylar `adaylar/`, ham çıktılar `sonuclar/`, vaka önbelleği `onbellek/`.

## Altyapı (2026-10-12)
- `kod/ev.py`: `fhx.run`/`fhx.score` ile eşleştirilmiş değerlendirme; her (dosya SHA, kütüphane, aile, tohum, sayı) için vaka satırları (sc, Q, D, R, O, d, n, hedef, süre) diske önbelleklenir. 14 işçi. Raporlar: fark ± 1.96·SE, Es (ikisi de başarılı tek tepe), kayıp (tek/çok), kurtarma, Q/R/O (başarılı vakalarda), kalibratör `2.5·Es − 5.6·Ls − 1.5·Lm` (Ls/Lm = tek/çok tepe kayıp oranı × 2400, kendi alt kümesinin vaka sayısına bölünerek), en yavaş vaka.
  - "real" satırı = t+p+s+g+h (gerçek dokulu). g (lib6) ailelerinin hepsi çok tepeli sayıldığı için g'de Es tanımsız (0).
- `kod/mk.py`: v45 kaynağına adlandırılmış yamalar (foff, poff, astoff, fth=, pth=) uygulayıp `varyantlar/` altına yazar.
- `kod/kontrol.py`: case15 resmi `interactor.py` ile (alt süreç, stdout protokolü dahil) + 135 uç durum vakası (sıfır/düz dizi, tepe 0'da, tepe sonda, monoton artan/azalan, σ=2, σ=150, değerler 1e8–5e8; L = 400/700/1000; 3 gürültü düzeyi).
- Ortam: Windows, Python 3.13, 16 çekirdek. Bir vaka ≈ 30 ms; 9 tohum × 3570 vaka bir çözüm için ≈ 60 s.

## D0 — Referanslar, geliştirme tohumları 101–109 (aile başına 30, 32 130 vaka)
v43a'ya göre:

| | fark ± SE | Es | kayıp (tek/çok) | kurtarma | Q | R | O | kalibratör |
|---|---|---|---|---|---|---|---|---|
| v44 | +5.45 ± 1.11 | +1.58 | 6 (2/4) | 76 | 84.8→84.8 | 1.607→1.607 | 42.3→42.1 | +0.7 |
| v45 | +14.95 ± 1.34 | +12.73 | 24 (16/8) | 85 | 84.8→76.1 | 1.607→1.581 | 42.3→42.1 | +19.0 |

Gerçek dokulu (t,p,s,g,h): v44 Es +0.85, 3 kayıp / 16 kurtarma, kal −2.0; v45 Es +15.7, 9 kayıp / 21 kurtarma, kal +26.8.
v45 kütüphane bazında net kayıp (kayıp − kurtarma): g 2/0 → **kabul ölçütü 1'i geliştirme tohumunda bozuyor**; diğerleri ≤ 0.
case15: üçü de 2819. Uç durumlar (135): üçünde de 32 sıfır, yeni sıfır yok; v45 toplamda +1060.

Okuma: v45'in kazancı v44'ten değil, F/P kapılarından (Q −8.7). Kayıpların çoğu o (lib, 8 tek tepe: snr/hetero/poisson) ve x (6).

## D1 — Bileşen ablasyonu (2026-10-12, dev 101–109, 32 130 vaka, v43a'ya göre)
Hipotez: v45'in kazancı ve kayıpları F-kapısı, P-kapısı ve v44 topluluğu arasında ayrılabilir. Varyantlar `mk.py` ile v45'ten tek tek bileşen kapatılarak üretildi. Eşdeğerlik kontrolü: üçü birden kapalı (`z_equiv43a`) = v43a, 32 130 vakada fark 0.

| Varyant | fark ± SE | Es | kayıp (tek/çok) | kurt. | Q | R | kal. | real: Es, kayıp/kurt. |
|---|---|---|---|---|---|---|---|---|
| v43a + P | +3.59 ± 0.41 | +4.09 | 7 (7/0) | 2 | 84.8→82.2 | 1.607→1.606 | +6.6 | +5.69, 1/1 |
| v43a + F | +6.19 ± 0.71 | +7.10 | 12 (8/4) | 13 | →78.7 | →1.581 | +11.3 | +9.29, 7/6 |
| v43a + F + P | +9.79 ± 0.80 | +11.14 | 18 (14/4) | 15 | →76.1 | →1.581 | +18.3 | +14.86, 7/7 |
| v44 (= v43a + topluluk) | +5.45 ± 1.11 | +1.58 | 6 (2/4) | 76 | →84.8 | →1.607 | +0.7 | +0.85, 3/16 |
| v44 + P | +9.00 ± 1.19 | +5.66 | 14 (10/4) | 78 | →82.2 | →1.606 | +6.7 | +6.54, 4/17 |
| v44 + F | +11.38 ± 1.28 | +8.70 | 17 (9/8) | 83 | →78.7 | →1.582 | +12.6 | +10.13, 9/20 |
| v45 (F 0.65) | +14.95 ± 1.34 | +12.73 | 24 (16/8) | 85 | →76.1 | →1.581 | +19.0 | +15.70, 9/21 |
| v45, F 0.75 | +14.10 ± 1.28 | +11.35 | 18 (10/8) | 83 | →77.6 | →1.581 | +18.7 | +14.28, 7/20 |
| v45, F 0.85 | +12.17 ± 1.24 | +9.30 | 17 (10/7) | 79 | →79.3 | →1.586 | +14.1 | +11.74, 6/19 |
| v45, F 0.95 | +9.46 ± 1.20 | +6.05 | 14 (10/4) | 79 | →81.9 | →1.604 | +7.7 | +7.21, 4/18 |

Okuma:
- **v44 − v43a**: kurtarmalar (76, o/r kütüphanelerinin düşük SNR / geç tepe aileleri), Es ≈ +1.6. Kalibratör kurtarmayı ödüllendirmediği için ≈ +0.7.
- **v45 − v44**: Es +11 (Q −8.7), kayıp +18. Bu farkın tamamı F ve P kapılarından.
- **P-kapısı da kayıp üretiyor** (bilinen bulguya ek): v43a+P 7 tek tepe kaybı (o: snr10, snr4, hetero, snr2; x: lowlight ×2; h: far220), yalnızca 2 kurtarma → tek başına kabul ölçütü 2'yi bozar.
- F eşiği yükseldikçe kayıp azalıyor ama Es de aynı hızda düşüyor; tek eşik ekseni kayıpları ayırmıyor.

## D2 — P-kapısı eşiği (dev)
Hipotez: P kayıpları eşiğe yakın olasılıklı noktalardan; eşiği düşürmek kayıpları siler, Es'in bir kısmı kalır.
Sonuç: **pth ≤ 0.0003'te P-kapısı hiçbir kararı değiştirmiyor** (0.0003 / 0.0001 / 0.00003 hepsi v43a ile birebir aynı; v45'te de P kapalı ile aynı). Teşhis (`diagp.py`): modelin çıktı tabanı ≈ 0.0005–0.0006; düşürülen noktaların hepsi 0.0005–0.0007 bandında. Kayıp vakalarında hedefin kendisi 0.0006–0.0007 alıyor (gürültü baskın tepe: hedef tek bir gürültü sivri ucu). Yani P-kapısı "modelin taban bandını kes" kuralı; olasılık ölçeği bu bölgede bilgi taşımıyor.
Karar: P-kapısını eşikle düzeltmek mümkün değil (ya her şey ya hiç). Rejim koruması denenecek.

## D3 — Kayıp mekanizması (teşhis, `diag.py`, `featrun.py`)
- Vaka bazında kapı özellikleri (`featrun.py`, v45, dev): F atlamasının olduğu ortak başarılı vakalarda ortalama kazanç +20.6, olmayanlarda +5.2. Kayıplarla kazançları tek bir özellik eşiğiyle (atlanan kararın sig/h'si, log kontrastı) ayırmak başa baş: ör. sig/h > 0.3'te F kapalı → 3 kayıp gider ama ≈ 17.8 bin puanlık Es gider (kalibratörde ≈ 0).
- **Kök neden (F kayıpları):** `T_wide:103:8` ve `G_s35_r90:108:12` izlendi. F-kapısı tırmanış dolgusunu atlıyor; rafinede **sağ-yalnız kapısı (rgate, v43a)** hâlâ "tepenin solu dolguyla okundu" varsayımıyla çalışıp solu hiç okumuyor → hedef (park'ın 4–33 solunda) okunmuyor. rgate v43a politikası altında (dolgular varken) eğitilmişti; F ile dağılım dışına çıkıyor.

## D4 — Sağ-yalnız (rgate) düzeltmeleri (dev) — BAŞARISIZ
Hipotez (D3'ten): F kayıpları rgate'in dağılım dışı kararından.
- R1 `rleft3`: sağ-yalnız ancak b−3..b−1 okunmuşsa. R2 `rnoskip`: F bir dolguyu atladıysa sağ-yalnız kapalı.
- Sonuç: kayıp listesi **hiç değişmedi** (v43a+F: 12 kayıp her üç sürümde; v45: 24). R2 Es'i çok az düşürdü (v45: +12.73 → +12.42). v43a üstünde R1 −0.8 (rgate'in kendi kazancını siliyor).
- Teşhis düzeltmesi (`diagd.py`, 8 F kaybı): kayıpların çoğu R=1 yolunda; rafine yalnızca best'in sağını okuyor. Bunu yapan rgate değil, v43a'daki **"baskın nokta budaması"** (dolgu varsa, iki yanındaki bilinen örnekler best − max(4σ_yerel, %1·h) altında kalan sol noktalar okunmaz). F erken tırmanış dolgusunu atlayınca hedef bölgesi kaba adımla (4–7) örneklenmiş kalıyor; hedefin gerçek değeri komşu enterpolasyonunu h'nin %1.7–5'i kadar aşıyor (doku tümseği) ve "baskın" sayılıp budanıyor. σ_yerel yalnızca dolgu üçlülerinden (pürüzsüz) geldiği için marj küçük.
Karar: rgate yamaları bırakıldı; baskınlık marjı denenecek (D5).

## D5 — Baskınlık marjı (dev)
Hipotez (D4): F dolgu atladığında baskınlık marjı büyütülürse doku tümseğindeki hedefler budanmaz.
`dm c`: marj = max(4σ_yerel, c·h) her zaman; `dmf c`: yalnızca F en az bir dolguyu atladıysa c, yoksa 0.01 (v43a davranışı korunur).

| Varyant (v43a'ya göre) | Es | kayıp (tek/çok) | kurt. | R | kal. | real kayıp/kurt. |
|---|---|---|---|---|---|---|
| v43a+F | +7.10 | 12 (8/4) | 13 | 1.581 | +11.3 | 7/6 |
| v43a+F dm0.02 / 0.03 / 0.05 | +6.61 / +6.11 / +4.92 | 10 / 8 / 5 | 15 / 18 / 21 | 1.591 / 1.600 / 1.620 | +11.2 / +11.0 / +9.6 | 5/8, 3/10, 1/12 |
| v43a+F dmf0.02 / 0.03 / 0.05 | +6.81 / +6.51 / +5.91 | 10 / 8 / 5 | 14 / 15 / 17 | 1.587 / 1.593 / 1.604 | +11.7 / +12.0 / +12.1 | 5/7, 3/8, 1/10 |
| v45 | +12.73 | 24 (16/8) | 85 | 1.581 | +19.0 | 9/21 |
| v45 dmf0.02 / 0.03 / 0.05 / 0.08 | +12.46 / +12.18 / +11.63 / +10.97 | 22 / 20 / 17 / 17 | 86–89 | 1.587–1.615 | +19.4 / +19.8 / +20.0 / +18.3 | 7/22, 5/23, 3/25, 3/25 |

Okuma: dmf (yalnızca F-atlama rejiminde) her eşikte dm'den iyi. 0.05 F kayıplarının 7/12'sini siliyor (T_wide, P_drift, S_doubletop, S_ripple, G_s35_r90, H_broad40, poisson_k1). Bedel: R biraz artıyor (ek okuma + ikinci dönüş), Es −1.1. Karar: **dmf0.05**.

## D6 — P-kapısı rejim koruması (dev)
Hipotez (D2): P kayıpları gürültü baskın rejimde (σ_tarama/h büyük). `pg G`: rafinede σ/h ≥ G ise P-kapısı (plan budaması + okuma sırasındaki dinamik kontrol) kapalı.

| Varyant (v43a'ya göre) | Es | kayıp (tek/çok) | kurt. | kal. | real kayıp/kurt. |
|---|---|---|---|---|---|
| v43a+P | +4.09 | 7 (7/0) | 2 | +6.6 | 1/1 |
| v43a+P pg0.03 / 0.05 / 0.08 | +2.81 / +3.43 / +3.79 | 1 / 1 / 4 | 0 / 1 / 1 | +6.5 / +8.0 / +7.4 | 0/0, 0/1, 1/1 |
| v45+dmf0.05+pg0.03 | +10.32 | 11 (5/6) | 87 | +19.8 | 3/24 |
| v45+dmf0.05+pg0.05 | +10.96 | 11 (5/6) | 88 | +21.5 | 3/25 |
| **v45+dmf0.05+pg0.08** | +11.34 | 12 (6/6) | 88 | **+21.9** | 3/25 |
| v43a+F+P+dmf0.05+pg0.05 | +9.38 | 6 (4/2) | 18 | +20.2 | 1/11 |
| **v43a+F+P+dmf0.05+pg0.08** | +9.75 | 7 (5/2) | 18 | **+20.6** | 1/11 |

Kalan kayıplar: F (poisson_k3, X_asym, X_bumps ×2, H_far160), P (hetero — σ/h 0.013, korunamaz; snr10 0.08'de), v44 topluluğu (R_2nd_close_near, X_2nd_higher ×2, G_s60_r70, H_broad80 — hepsi ikinci tepe / geniş kambur).
v45 tabanlı aday − v44: Es +9.73, 14 kayıp / 20 kurtarma, kal +16.9 (F+P+düzeltmelerin v44 üstündeki katkısı).
Karar: iki aday ailesi taze tohuma gidiyor: `solution_v46_43aFPguard` (v43a tabanı, topluluksuz) ve `solution_v46_45guard` (v45 tabanı). pg0.05 eşleri de yedek olarak ölçülecek.

## D7 — Taze tohum doğrulaması 201–203 (10 710 vaka)
Bu tohumlara ayar sırasında bakılmadı; tek koşu yapıldı.

| v43a'ya göre | fark ± SE | Es | kayıp (tek/çok) | kurt. | real kayıp/kurt. | kal. |
|---|---|---|---|---|---|---|
| v44 | +6.19 ± 2.03 | +1.83 | 2 (2/0) | 28 | 2/5 | +1.4 (h −41) |
| v45 | +15.67 ± 2.44 | +12.93 | 9 (9/0) | 33 | 4/6 | +18.2 |
| **v46_43aFPguard** | +9.98 ± 1.53 | +9.69 | **3 (3/0)** | 10 | **0/6** | **+19.5** |
| v46_45guard | +16.11 ± 2.52 | +11.50 | 5 (5/0) | 38 | 2/11 | +20.9 (h −9.3) |
| v46_43aFPguard_pg05 | +9.65 ± 1.53 | +9.37 | 3 | 10 | 0/6 | +18.7 |
| v46_45guard_pg05 | +15.77 ± 2.52 | +11.19 | 5 | 38 | 2/11 | +20.1 |

- v45'in taze tohumdaki gerçek dokulu kayıpları (T_lo_any, T_wide, H_far220, H_broad80) korumalı v43a tabanında sıfıra iniyor.
- h'deki iki kayıp (H_far220:203:1, H_broad80:203:29) v44'ün kendisinde de var, yani topluluktan geliyor.
- Ek kontroller: dört adayda da case15 = 2819; uç durumlarda yeni sıfır yok (+1060); techcheck ihlal 0, en fazla 199 okuma, en yavaş vaka 0.47 s (#1) ve 0.73 s (#2).

Karar: **v46_43aFPguard bütün kabul ölçütlerini geçiyor ve kalibratör tahmini +19.5 ≥ +10, durma koşulu sağlandı.** Araştırma yönleri 3–5 bu yüzden denenmedi.

## D8 — Platform sonucu + takımın yeni sürümü (vNEW)
Platform: **v46_43aFPguard = 2256.0** (v43a'ya göre +12.0; kalibratör tahmini +19.5, LOO-RMSE ≈ 16 içinde). **v46_45guard_pg05 = 2256.2**: v44 topluluğunun platform etkisi ≈ 0.
Kullanıcı takımın yeni sürümünü verdi: `yeni/solution_vNEW.py` (indirilen `P3tU1k1JSlG47oAOAQF5 (1).txt`). v45'e göre farkı:
- **Z1** (`z1gate`, gbm_z1, eşik 0.9): herhangi bir durma kuralı tetiklendiğinde model "asıl tepe ileride" derse 150 konum boyunca bütün durmaları veto ediyor.
- **Z2** (`dgate`, gbm_dl, eşik 0.6): best'ten 185+ uzaklaşınca (yeni best yoksa her best için bir kez) model eminse taramayı durduruyor; amaç kesin-sıfır bölgesine (aşım ≥ 200) girmemek.
- F/P kapıları, rgate, topluluk ve diğer modeller v45 ile birebir aynı. Benim korumalarımın yama noktalarının hepsi yeni dosyada da var.

Ablasyon (dev 101–109, v43a'ya göre): vNEW fark +52, Es +12.75, **57 kayıp / 693 kurtarma**, kal +1.7.
- Z1 kapalı: 54 / 631 (Z1 ≈ 62 kurtarma, 3 kayıp).
- Z2 kapalı: 29 / 147. **Z2 ≈ 550 kurtarma (çoğu sentetik o/r düşük kontrast) ve ≈ 28 kayıp** (geç tepe: R_lo_late, D_lo_late, T_mirror, P_drift, P_edge1, H_far220). Bu kayıplar tam olarak platformun geçmişte cezalandırdığı erken durma tipi.
- Korumalarım (dmf0.05 + pg0.08) vNEW'e eklenince (`n_g`): 45 / 697, kal +4.6. vNEW'e göre doğrudan: 1 kayıp / 17 kurtarma, Es −1.4.
- Z2 kayıplarını tetiklenme anındaki özelliklerle (uzaklık, kontrast, σ/h, konum, Q) ayırmak mümkün olmadı; kayıp ve kurtarma dağılımları örtüşüyor. Tek kaldıraç dgate eşiği:

| dev, korumalı, v43a'ya göre | kayıp | kurt. | real k/k | p k/k | kal. |
|---|---|---|---|---|---|
| dgate 0.6 (takımın) | 45 | 697 | 15/77 | 5/6 | +4.6 |
| 0.7 | 36 | 618 | 11/71 | 3/5 | +9.3 |
| 0.8 | 26 | 534 | 8/64 | 1/5 | +14.6 |
| 0.9 | 19 | 426 | 7/52 | 0/4 | +18.3 |
| Z2 kapalı | 17 | 150 | 6/40 | 0/4 | +19.2 |

## D9 — Taze tohum 301–303 (yeni, hiç kullanılmamış; 10 710 vaka, v43a'ya göre)
| | fark | Es | kayıp | kurt. | real k/k | kal. |
|---|---|---|---|---|---|---|
| v46_43aFPguard (platform 2256.0) | +9.3 | +10.0 | 4 | 7 | 1/4 | +18.8 |
| vNEW | +50.1 | +13.2 | 15 | 218 | 5/21 | +9.2 |
| vNEW + korumalar (v47_yeniguard) | +48.9 | +11.6 | 15 | 219 | 5/21 | +5.4 |
| + dgate 0.8 (v47_yeniguard_dl08) | +40.5 | +11.6 | 11 | 173 | 4/19 | +11.6 |
| + dgate 0.9 (v47_yeniguard_dl09) | +32.5 | +11.6 | 9 | 130 | 3/18 | +14.7 |
| + Z2 kapalı (v47_yeniguard_z2off) | +18.3 | +11.5 | 5 | 49 | 1/13 | +20.9 |

Karar: hangi Z2 seviyesinin doğru olduğunu yerel kalibratör söyleyemez; kalibratör kurtarmaları saymıyor, Z2'nin bütün değeri ise kurtarmalarda. Belirleyici bilgi vNEW'in platform puanı (kullanıcıdan istenecek). Dört seviye aday olarak hazırlandı.

## D10 — Platform: v47 = 2273.7, v47_dl08 = 2276.7 (yeni en iyi)
- v46_43aFPguard 2256.0 → v47 2273.7: +17.7. Fark Z1+Z2 (+ topluluk ≈ 0, v46 çiftinden). Es neredeyse aynı (taze: +11.6 vs +10.0), yani **platform Z1/Z2'nin kurtarmalarını ödüllendiriyor**; eski kalibratör (kurtarma ≈ 0) burada yanıldı (v47 için +5.4 demişti).
- dl08 − v47 = +3.0: Z2'nin geç tepe kayıpları marjinal kurtarmalarından pahalı.
- Yeni taban: `adaylar/solution_v47_yeniguard_dl08.py`.

## D11 — Puan kırılımı (dl08, dev)
Gerçek dokulu, başarılı tek tepe vakası başına kayıp ≈ 541 = okuma 65 + fazladan yol 78 (≈ 2·O + 21) + 30·R 46 (%53 R=2) + aşım 34 + kaçınılmaz yol ~318. Sıfır oranı %15 (h: %45).
Sıfırlar (dev, 4887): %65 "hedefe hiç varmadan durdu" (ikinci/uzak daha yüksek tepe: 2nd_higher, multi, G_s100, H_far), %31 "aşım ≥ 200" (düşük kontrast, monoton azalan, gürültü).

## D12 — Denenenler (dl08 tabanı, dev)
| Deney | Es | kayıp / kurt. | R | sonuç |
|---|---|---|---|---|
| rgate 0.9→0.8 / 0.7 / 0.6 / 0.5 | +1.5 / +2.4 / +3.0 / +3.6 | 6/0, 20/0, 39/0, 56/0 | 1.605→1.576…1.521 | sağ-yalnız yapılı tepelerde (S_doubletop, S_ripple) hedefi kaçırıyor; bırakıldı |
| rgate + sol baskınlık koruması (%2/%5) | −1.0…−1.8 | 3–6 / 5 | artıyor | koruma sağ-yalnızı fazla engelliyor; bırakıldı |
| Z2 0.8→0.85 | 0 | 48 / 5 | — | monoton azalan kurtarmaları kayboluyor; 0.8 sınır |
| Z1 eşiği 0.9→0.8 / 0.7 / 0.6 / 0.5 | −0.2 / −0.8 / −3.3 / −10.6 | 8/71, 21/139, 33/250, 65/420 | — | kurtarma ↔ kayıp + Es takası; platform değeri bilinmiyor → yeni kalibratör (D13) |
| Z1 pencere 150→100 / 200 | 0 | 0 / 0–1 | — | etkisiz |

## D13 — Yeni kalibratör (kal2)
Platform puanı bilinen 30 sürüm (v20…v47_dl08) dev 101–109'da koşuldu (`kalib.py`, `kfit.py`, `sonuclar/kalib_101_109.json`).
- Bütün sürümlerle fit zayıf (LOO 19–28; v20–v30 kural motoru dönemi fiti bozuyor).
- v31 sonrası 19 sürüm, sabitsiz NNLS: **Δ ≈ 1.26·Es − 6.07·Ls − 1.65·Lm + 0.60·Ws** (Wm ≈ 0), LOO-RMSE 16.3. Ws: tek tepe kurtarma oranı × 2400.
- Kontrol (dev, v43a'ya göre): v46 kal2 +10.5 (platform +12.0), v47 +26.3 (+29.7), dl08 +27.3 (+32.7). Eski kalibratör: +20.6 / +4.6 / +14.6. kal2 bu dönemi çok daha iyi izliyor; `ev.py` artık kal2'yi de basıyor.
- Ders: platform tek tepe kurtarmalarını ödüllendiriyor, ama bir tek tepe kaybı ≈ 10 kurtarma.

## D14 — Başarısız eksenler (dl08 tabanı, dev)
| Deney | sonuç |
|---|---|
| Okuma kırılımı | real başarılı tek tepe: Q 64.9 = tepeye kadar tarama 36.2 + tepe sonrası 6.2 + dolgu 10.3 + rafine 12.3. Tepeden uzak bölgede 26 okuma, çoğu adım 4–8. |
| Başlangıç adımı 4 → base_step | 769 kayıp / 748 kurtarma (real 187 tek tepe kaybı) — felaket |
| Anlamsızken base_step → max_step | 285 / 268 — felaket |
| Taban modu 6σ → 8σ | 360 / 332 — felaket |
| Okuma: tarama/adım politikasına dokunmak bütün öğrenilmiş modelleri (veto, durma, F, P, Z1, Z2) dağılım dışına itiyor. Bu mimaride adım ekseni kapalı; ancak bütün yığının yeniden eğitimiyle açılır. |

## D15 — Z1b: ajanın eğittiği ek kurtarma kapısı
- Veri (`z1collect.py`): tohum 51–70, 63 951 karar anı. Her vakada Z1'in ilk "dur" dediği an; karşı-olgu = o anda "devam" zorla (Z1'in 150 konumluk penceresi), politika aynen sürer. Kesin etiket: s_stop, s_go.
  - Devam etmek ortalamada pahalı: iki taraf başarılıyken −397; 5200 kurtarma / 5528 kayıp. h'de 634 tek tepe kurtarması / 331 kaybı.
- Model (`z1train.py`, `z1build.py`): 33 özellik (Z1'in 28 girdisi + Z1 logiti + uzaklık, okuma, ileri örnek sayısı, uzunluk). GBM 300 ağaç, derinlik 3. Etiket/ağırlık = kal2 faydası. Tohum 51–65 eğitim / 66–70 doğrulama: eşik 0.8'de 49 tek tepe kurtarması, 0 tek tepe kaybı, fayda +4.3/vaka (çevrimdışı). Son model 51–70 ile; export = sklearn (fark 0).
- Z1 "dur" dediğinde Z1b > T ise devam.

| dl08'e göre | dev 101–109 | taze 401–403 | uç durum |
|---|---|---|---|
| Z1b 0.7 | 8 kayıp / 134 kurt., kal2 +1.3 | — | — |
| Z1b 0.8 | 3 / 95, kal2 +2.5 | **5 / 31, kal2 −3.2 (h: 2 kayıp)** | 1 yeni sıfır (peak0) ✗ |
| Z1b 0.9 | 1 / 52, kal2 +1.5 | 1 / 20, kal2 +0.9 | yeni sıfır yok |

Karar: Z1b 0.8 elendi (taze tohumda negatif, uç durum sıfırı). Z1b 0.9 tutarlı pozitif ama ≈ +1, platform çözünürlüğünün altında; yalnızca düşük riskli sonda olarak `adaylar/solution_v48_z1b09_SONDA.py`.

## D16 — Guard/F eşikleri dl08 üzerinde yeniden tarandı (dev 101–109, dl08'e göre, kal2)
| Değişiklik | Es | kayıp / kurt. | kal2 (all / real) |
|---|---|---|---|
| F eşiği 0.65 → 0.55 / 0.6 / 0.7 / 0.75 | +0.55 / +0.35 / −0.46 / −1.10 | 13/4, 10/5, 3/6, 5/8 | −5.1 / −3.9 / −1.7 / −3.3 |
| Baskınlık marjı 0.05 → 0.03 / 0.04 / 0.07 | +0.55 / +0.27 / −0.46 | 5/0, 1/0, 0/0 | −0.9 / −0.1 (real +0.6) / −0.6 |
| P koruması 0.08 → 0.06 / 0.11 / 0.15 | −0.19 / +0.08 / +0.15 | 0/1, 0/1, 0/1 | −0.2 / +0.1 / +0.2 |
Karar: dl08'deki ayarlar (F 0.65, marj 0.05, P 0.08) zaten yerel optimumda; bütün değişiklikler ±0.6 içinde, platform çözünürlüğünün altında. Eşik ekseni kapandı; F/P'de kazanç ancak yeni mekanizma (kalan kayıplara özel guard) ya da modellerin yeniden eğitimiyle gelir.

## D17 — V51a ve V53a birleştirmesi (2026-10-12)
- V51a = vNEW + Z2 eşiği 0.8 + **yeniden eğitilmiş gbm_dl**. Guard'larla (w_51g) dl08'e göre dev kal2 −31: yeni Z2 modeli eskisinin ~70 kurtarmasını kaybediyor (o/r düşük kontrast, monoton azalan, h).
- **Z2 VEYA birleşimi** (yeni gbm_dl > 0.8 VEYA eski gbm_dl > 0.8): dl08'e göre 3 kayıp / 36 kurtarma, kal2 +0.2. VE ve ortalama daha kötü.
- Birleşik tabanda F/P ayrımı: P (guard'lı) kal2 +4.1, F −6.3 (36 kayıp / 31 kurtarma, Es +5.8).
- V53a = V51a + **fill46** (öğrenilmiş tırmanış dolgusu adayı, fill_here'in yerine; F-kapısı üstünde). dl08'e göre dev: Es +8.1, R 1.605→1.419, ama 121 kayıp (113 tek), kal2 −38.6.

| dl08'e göre, dev 101–109 | kayıp / kurt. | Es | R | kal2 |
|---|---|---|---|---|
| V53a | 121 / 82 | +8.1 | 1.419 | −38.6 |
| + guard'lar | 116 / 81 | +7.5 | 1.426 | −37.1 |
| + fill46 reddinde de marj bayrağı | 105 / 81 | +5.6 | 1.462 | −35.9 |
| + Z2 VEYA | 33 / 79 | +5.6 | 1.462 | −4.3 |
| **+ dolgu birleşimi (fill46 VEYA fill_here) = v53u** | **16 / 63** | **+5.1** | **1.443** | **+2.2** |
| dolgu kesişimi | 19 / 49 | +0.2 | 1.634 | −6.4 |
| v53u + F kapalı | 37 / 93 | −3.2 | 1.497 | −16.6 |
| v53u + F 0.85 | 31 / 79 | +0.8 | 1.461 | −9.3 |

Taze tohum 501–503 (dl08'e göre): V53a 34/31, kal2 −29.7; **v53u 5/27, Es +5.1, R 1.437, kal2 +2.9 (real +5.4, h +12)**; dl08+Z2 VEYA 1/14, +0.4. Uç durumlarda üçünde de yeni sıfır yok; case15 2819; techcheck ihlal 0, en yavaş 1.23 s (v53u).
Finaller: `adaylar/solution_v54_final_birlesik.py` (= v53u), yedek `adaylar/solution_v54_yedek_dl08Z2or.py`.

## D18 — Platform: v54_final 2300.6, v54_yedek 2297.8, takımın V53a 2301.0 (en iyi)
- Yedek (dl08 + Z2 VEYA) +21.1 / dl08: kazanç tamamen V51'in yeniden eğitilmiş Z2 modelinden. Yerelde bu değişiklik ≈ 0 görünüyordu: yeni Z2'nin kurtardığı vaka tipi yerel kütüphanelerde neredeyse yok.
- v54_final ≈ V53a (−0.4): V53a üstüne eklediklerim (guard'lar + Z2 VEYA + dolgu birleşimi) platformda net sıfır. Yerelde de V53a'ya göre Es −3.0 (dolgu birleşimi fazladan dolgu ve dönüş getiriyor) ↔ +109 kurtarma.
- Kalibratör yeni üç noktayı 22–28 eksik tahmin ediyor (LOO 17.6–22.7); Z2 tipi kurtarmaları göremiyor.
- V53a tabanında parça parça (dev, V53a'ya göre): dmf guard Es −0.42; P guard Es −0.22 (fill46 ile ikisi de artık maliyet); eski Z2 VEYA 3/72; **yeni Z2 eşiği 0.8→0.7: 4/94, Es 0**; 0.6: 26/162; 0.5: 47/224.
- Taze 601–603 (V53a'ya göre): **Z2 0.7: 2 kayıp / 33 kurtarma, real 0/4, h 0/3, Es 0, kal2 +1.6**; 0.7+VEYA 6/42 (r'de 4 kayıp); 0.6: 8/60 (p'de 1); 0.6+VEYA 10/63. Uç durumlarda hepsinde yeni sıfır yok; case15 2819.
Karar: `adaylar/solution_v55_z2_07.py` = V53a + tek satır (yeni Z2 eşiği 0.7). Sonda: `solution_v55_z2_06_SONDA.py` (eşik 0.6).

## D19 — Takımın v54 S2'si 2313; Z1W uzman kapısı (2026-10-12)
- Takım README_v54: S2 = V53a + Z1 modeli 0.5–0.9 bandında **sınırlı kurtarma penceresi** (≤100 konum, ≤ best+185, her best için bir kez) → platform 2313 (+11.5). Takım analizinden: public Z2 vakaları tükenmiş (v52a Z2 0.7 = ±0) → benim v55_z2_07 büyük olasılıkla ±0, gönderilmemeli.
- S2'yi V53a üzerine kendim uyguladım (`patches.py` z1bounded). Dev'de takımın sayılarıyla tutarlı (t: 40 kurtarma / 1 kayıp, Es −12; h: 48 / 7, Es −19). Alt eşik/pencere saf takas; 0.9 üstünü sınırlamak kayıp artırıyor.
- **Z1W:** her durma anında "dur" ile "sınırlı pencere"nin karşı-olgusu (`z1wcollect.py`, V53a, tohum 51–70, 63 987 karar). Fayda = kurtarma +2400, kayıp −2400, iki taraf başarılıysa 0.35·fark (takımın durma sonrası platforma taşınma oranı). Sentetik kütüphaneler ×0.5 ağırlık. GBM 400 ağaç, derinlik 4, 36 özellik (Z1 girdileri + Z1 logiti + uzaklık, okuma, uzunluk, h/σ, kontrast, pencere boyu). 0.9 üstü Z1'in eski penceresi aynen.
- Çevrimdışı doğrulama (66–70, t+h): S2 48 kurt / 7 kayıp, E −4.2, U +27.9; Z1W 0.9 41 / 4, E −2.6, U +26.4; Z1W 0.8 102 / 11, E −10.9, U +60.3.

| V53a'ya göre, real (t,p,s,g,h) | dev 101–109: kurt / kayıp / Es / fark | taze 701–703: kurt (tek) / kayıp / Es / fark |
|---|---|---|
| S2 kuralı (0.5–0.9, 100) | 142 / 10 / −12.8 / +14.4 | 66 (36) / 1 / −17.0 / +24.0 |
| **Z1W 0.9** | 166 / 5 / −5.2 / +27.2 | **65 (36) / 1 / −5.6 / +32.7** |
| Z1W 0.85 | 300 / 14 / −15.3 / +44.2 | 105 (48) / 1 / −15.3 / +49.0 |
| Z1W 0.8 | 423 / 18 / −28.4 / +57.1 | — |

Z1W 0.9, S2 ile aynı tek tepe vakalarını üçte bir verim maliyetiyle kurtarıyor. Uç durumlarda değişiklik yok, case15 2819, ev tmax 0.17 s.
Adaylar: `adaylar/solution_v56_z1w_09.py` (ana), `adaylar/solution_v56_z1w_085.py` (daha agresif).

## D20 — Platform: v56_z1w_09 = 2293 (V53a 2301.5'e göre −8.5; S2 2313'e göre −20)
- Okuma: Z1W, S2'nin public'te kurtardığı vakayı **kurtarmadı** ve verim maliyetini ödedi (≈ −8.5; yerel real Es −5.6, taşınma ≈ 1.5×). Yerelde "S2 ile aynı tek tepe vakaları" sonucu, public'teki o vakanın yerel kütüphanelerde temsil edilmediğini gösteriyor; uzman kapı yerel dağılıma göre seçici olduğu için onu dışarıda bıraktı.
- Ders: public'te tek bir vakaya bağlı kaldıraçlarda, platformun doğruladığı kuralı (S2 bandı) daraltan her öğrenilmiş seçicilik o vakayı kaçırma riski taşıyor. Yerel ölçüm bu riski göremiyor.
- v56_z1w_085 gönderilmemeli: aynı model, sadece eşik farklı; public vakayı yakalayacağına dair kanıt yok.

## D21 — S2 tabanı (kullanıcı: "arkadaşın 2313'ünü baz al")
- S2 dosyası elde yok (yalnız README). Taban: README tarifine göre yazılan kopya `adaylar/solution_S2_kopya.py` (yerelde takımın sayılarını tutturuyor).
- S2'nin V53a'ya göre maliyet haritası (dev+701–703, t+h): davranışı değişen 286 ortak başarılı vakada −319/vaka; Q +12.5, D +204.5, O +102.6. Maliyet pencerenin ileri gidip geri dönmesi; pencere içi okuma payı küçük.
- S2 kayıpları 44 (23 aşım ≥ 200, 21 d > 3). Hipotez "sınırlı pencereden sonra 0.9 üstü sınırsız pencerenin zincirlenmesi aşım sızıntısı yaratıyor":
  - aynı best için 0.9 üstünü de sınırla: dev 11 kayıp / 1 kurtarma, taze 1/0;
  - 0.9 üstünü her zaman sınırla: dev 43/4, taze 20/1.
  Hipotez yanlış: 0.9 üstü uzun pencere best+185 ötesindeki gerçek tepeleri kurtarıyor; aşım kayıpları bilinçli bir takas.
- Daha önce kapanan eksenler (S2 için de geçerli): pencere boyu ve bant alt eşiği saf takas (D19); guard'lar, F/P eşikleri, rgate, tarama adımı, Z2 eşiği (D12–D18); öğrenilmiş seçicilik public vakayı kaçırıyor (D20).
Karar: S2 üzerinde yerelde güvenle ölçülebilen ve public vakayı riske atmayan bir iyileştirme bulunamadı.

## D22 — S2 tabanında son iki fikir
- **S2 + Z1W (bandın altında, p ≤ 0.5, ek sınırlı pencere):** S2'ye göre dev real 108 kurtarma / 3 kayıp, Es −3.2; taze 36 / 0, Es −2.3 (0.8 ve 0.7 çok daha pahalı). Ama v56 (2293) bu pencerelerin aynısını içeriyordu ve public'te hiçbir şey kurtarmadı → platformda beklenti S2'nin altı. Önerilmedi.
- **S2 pencerelerini Z1W ile kırpma (yalnızca Z1W > T ise aç):** T 0.05–0.3'te S2 ile birebir aynı; 0.5'te Es +0.7…+1.2 ama dev'de 11 kayıp. Z1W, S2'nin bant içi pencerelerinin hemen hepsini değerli buluyor → kırpılacak maliyet yok.
Sonuç: S2 bu mimaride ölçebildiğim her eksende yerel optimumda. Platformda 2313'ü geçmesi beklenen bir aday üretemedim.

## D23 — S2 tabanında sürekli iyileştirme turu 1 (kullanıcı: sınırsız dosya/süre)
Ölçüt (`kod/evx.py`): gerçek dokulu kütüphanelerde EV = 1.2·E − 2500·kayıp/n + 0.15·2500·kurtarma/n (100 vakalık public ölçeği; kurtarma değeri düşük tutuldu çünkü yeni tip kurtarmalar public'te genelde yok).
**Tepe-yakını ayarlar (dev 101–109, S2'ye göre):**

| Ayar | EV | E | kayıp/kurt. |
|---|---|---|---|
| P eşiği 0.0007→0.0008 | +1.61 | +1.52 | 1/0 |
| P 0.0010 | +1.74 | +3.51 | 12/0 |
| rafine yarıçapı (best: 2·bs → bs+2) | +0.64 | +0.70 | 1/0 |
| baskınlık marjı 0.01→0.005 | +0.37 | +0.30 | 0/0 |
| NEAR_TOP 2 / 4 | −0.33 / −1.28 | | 8/0, 1/2 |
| rgate 0.85 / 0.8 | −0.13 / −0.25 | | 2/0, 4/0 |
| aday eşikleri, uzak aday sınırı | ≈0 | | |

**Erken durma (v44 topluluğu, TA 0.9) Z1 sigortası altında:**

| Varyant | EV | E (real) | kayıp/kurt. |
|---|---|---|---|
| TA 0.8 / 0.7 / 0.6 / 0.5 | +4.3 / +7.2 / +6.6 / −2.2 | +4.8 / +11.8 / +20.7 / +29.3 | 10/20, 40/42, 99/68, 195/92 |
| TA 0.6 + baskınlık 0.8 / 1.2 / 1.6 | +9.6 / +9.1 / +7.5 | +15.1 / +12.4 / +8.9 | 42/5, 28/2, 16/2 |
| + genişlik koruması | daha kötü | | |
TA 0.6 + baskınlık 1.6: t Es +10 (4 çok tepe kaybı), p +8.9 (0), s +13.9 (1), g 6 çok tepe kaybı, **h 5 tek tepe kaybı, Es −4.9** (erken durma sonrası Z1 penceresi). Platform tarihi bu eksende kötü (v42a/b, v43b ≈ 1 vaka kayıp); lib8 kayıpları aynı imza.
Sıradaki: erken durmadan sonra Z1 sigortasını güçlendirmek (bant alt eşiği yalnızca erken durmada 0.3/0.2/0.1).
- Erken durmadan sonra güçlü sigorta (bant alt eşiği 0.3/0.2/0.1): EV +2.7 ile −76 arası; pencereler verimi yiyor, kayıplar azalmıyor. Bırakıldı.

## D24 — v58 adayları (S2 kopyası tabanı)
- **F1** = S2 + P eşiği 0.0008 + rafine yarıçapı (bs+2) + baskınlık marjı 0.005. Dev EV +2.0 (E +2.2, 3 kayıp); taze 801–803 EV +2.6 (E +2.1, **0 kayıp**, her real kütüphanede +1.5…+2.5).
- **F2** = F1 + erken durma topluluğu TA 0.9→0.6, baskınlık ≥ 1.6. Dev EV +9.4 (E +11.0, 19 kayıp); taze EV +7.5 (E +10.4, 8 kayıp, **hepsi çok tepe**, h 0).
- **F2b** = F1 + TA 0.6, baskınlık ≥ 1.2. Dev EV +11.0 (31 kayıp); taze +8.9 (13 kayıp).
- case15 2819; uç durumlarda yeni sıfır yok (toplam +432 / +1850 / +2186).
- Risk: erken durma platformda üç kez ≈ 1 vaka kaybettirdi (v42a/b, v43b). F2 o dönemden farklı olarak Z1/S2 sigortası ve lib8'li topluluk içeriyor; yine de platform sondası.

## D25 — Platform: v58_F2b = 2322 (S2 2313'e göre +9, yeni en iyi)
- Erken durma ekseni Z1/S2 sigortası altında platformda ilk kez pozitif. Yerel real E +14 → platform +9 (taşınma ≈ 0.65, yerel kayıplara rağmen).
- F2b'ye göre daha agresif seviyeler (E / kayıp, dev · taze 801–803 · taze 901–903):
  - TA 0.5, baskınlık 0.8: +9.9 / 70 · +11.3 / 19 · +10.9 / 23
  - TA 0.45, baskınlık 1.2: +8.1 / 52 · +9.1 / 19 · +7.7 / 18
  - TA 0.55, baskınlık 1.0: +4.5 / 25 · +5.3 / 9 · +4.8 / 5
  - TA 0.6, baskınlık 0.8: +2.7 / 15 · +2.8 / 5 · +3.2 / 2
  - TA 0.4, baskınlık 1.6: +1.8 / 43 (kötü)
- Adaylar:
  - `solution_v59_a05_g08.py`: F2b'nin S2 üzerine attığı adımla aynı oranda (E +10…+11);
  - `solution_v59_a055_g10.py`: daha temkinli.
