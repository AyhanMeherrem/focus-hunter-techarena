# Ajan özeti (2026-10-12, son durum)

## En iyi: takımın v54s2_z1_modelbandi = 2313
- Ajanın bu turdaki adayları: v55_z2_07 (gönderilmedi; public Z2 tükenmiş), v56_z1w_09 = **2293** (public Z1 vakasını kaçırdı).
- S2 tabanında (README'ye göre yazılmış kopya) denenen her yön ya zararlı ya etkisiz ya da platform kanıtına göre negatif (GUNLUK D19–D22). **Gönderilecek yeni ajan dosyası yok.**
- Platform puanı öğrenilen ajan sürümleri: v46 2256.0 / 2256.2, v47 2273.7, v47_dl08 2276.7, v54_final 2300.6, v54_yedek 2297.8, v56_z1w_09 2293.

---

# Ajan özeti (2026-10-12, 4. tur: V51 + V53 birleştirmesi)

## Gönderim önerisi
1. **`adaylar/solution_v54_final_birlesik.py`** (`11df8452…`) = takımın V53a'sı + ajanın birleştirmeleri:
   - guard'lar (F/fill46 dolgu atlayınca baskınlık marjı %5; P gürültü koruması σ/h < 0.08);
   - Z2: yeni (V51) ve eski (v47) dgate modellerinin VEYA birleşimi, eşik 0.8;
   - dolgu: fill46 VEYA eski fill_here (eski güvenli dolgular + fill46'nın dönüşü azaltan ek dolguları).
   - dl08'e göre (platform 2276.7): dev kal2 +2.2, taze kal2 +2.9; taze tohumda 5 kayıp / 27 kurtarma, Es +5.1, dönüş 1.60→1.44.
   - Takımın V53a'sı aynı ölçüde −29.7 (34 kayıp; yeni Z2 modeli ve fill46 kaynaklı).
2. Yedek: **`adaylar/solution_v54_yedek_dl08Z2or.py`** = dl08 + Z2 VEYA birleşimi. Çok temkinli, ≈ +0.4.

---

# Ajan özeti (2026-10-12, 3. tur)

## Durum
- **Şu anki en iyi (platform): `adaylar/solution_v47_yeniguard_dl08.py` = 2276.7** (v43a'ya göre +32.7). v47_yeniguard 2273.7, v46 çifti 2256.0 / 2256.2.
- 3. turda dl08'i yerelde güvenle geçen bir aday bulunamadı. Denenen her eksen ya zarar veriyor ya platform çözünürlüğünün altında kalıyor (ayrıntı: GUNLUK D11–D15).
- İsteğe bağlı düşük riskli sonda: `adaylar/solution_v48_z1b09_SONDA.py` = dl08 + ajanın eğittiği ek kurtarma kapısı (Z1b, eşik 0.9). Taze tohum 401–403'te dl08'e göre 1 kayıp / 20 kurtarma, kal2 ≈ +0.9, uç durumlarda yeni sıfır yok. Beklenen etki ≈ +1; platformda gürültüden ayırt edilemeyebilir.

## Yeni kalibratör (kal2)
Δplatform ≈ 1.26·Es − 6.07·Ls − 1.65·Lm + 0.60·Ws (v31 sonrası 19 sürüm, LOO-RMSE 16). Platformu bilinen son üç sürümü ±5 içinde izliyor (eski kalibratör 25'e kadar ıskalıyordu). Ders: tek tepe kurtarmaları değerli, ama bir tek tepe kaybı ≈ 10 kurtarma.

## Kapanan eksenler (3. tur)
- **Sağ-yalnız rafine (ikinci dönüş):** eşik düşünce yapılı tepelerde sıfır; koruma eklenince kazanç siliniyor.
- **Z2 eşiği > 0.8:** monoton azalan dizileri kaybediyor. **Z1 eşiği < 0.9:** kal2'ye göre net negatif.
- **Tarama adımı:** öğrenilmiş modellerin hepsi bu adım politikasıyla eğitildiği için her değişiklik yüzlerce vakayı çalkalıyor. Ancak bütün yığının yeniden eğitimiyle açılır.

## Sıradaki büyük kaldıraçlar (iş yükü yüksek)
1. F/P/Z1/Z2 modellerini kal2 faydasıyla yeniden eğitmek. Elimizde eğitim kodu yok; `z1collect.py` / `z1train.py` şablonu hazır.
2. Tarama adım politikasını yeniden tasarlayıp bütün algı yığınını yeniden eğitmek (okuma payı: tepeden uzak bölgede vaka başına ~26 okuma).
3. lib8 (h) rejimi: sıfır oranı %45; platform imzası bu rejimde.

---

# (2. tur özeti)

## Platform geri bildirimi (1. tur)
- `solution_v46_43aFPguard` = **2256.0** (v43a'ya göre +12.0; kalibratör +19.5 demişti, hata payının içinde).
- `solution_v46_45guard_pg05` = **2256.2**. v44 topluluğunun platform etkisi ≈ 0.

## Takımın yeni sürümü (vNEW) ne ekliyor
`yeni/solution_vNEW.py` = v45 + iki yeni kapı:
- **Z1**: bir durma kuralı tetiklenince model "asıl tepe ileride" derse taramayı 150 konum daha sürdürüyor.
- **Z2 (dgate)**: best'ten 185+ uzaklaşınca model eminse duruyor. Amaç 200'lük aşım sınırına girip kesin sıfır almamak.

F/P kapıları v45 ile birebir aynı; benim iki korumam bu yüzden aynen uygulanabildi.

## Gönderim önerisi (yeni taban üstüne)
1. **`adaylar/solution_v47_yeniguard.py`** (`eb1aea39…`): vNEW + benim iki korumam. Başka değişiklik yok.
   - vNEW'e göre doğrudan (dev, 32 130 vaka): 1 kayıp / 17 kurtarma, Es −1.4.
   - Taze tohum 301–303: vNEW ile aynı kayıp sayısı.
   - case15 2819; uç durumlarda vNEW'e göre yeni sıfır yok; techcheck temiz.
   - Not: korumaların platformdaki etkisi tek başına ölçülmedi. 2256.0 sonucu F+P+korumalar birlikteydi.
2. **`adaylar/solution_v47_yeniguard_dl08.py`** (`3cdf6d02…`): #1 + dgate eşiği 0.6 → 0.8.
   - Z2'nin geç tepe kayıplarını ≈ %40 azaltıyor, kurtarmalarının ≈ %80'ini koruyor.
   - Taze tohum: 11 kayıp / 173 kurtarma (#1: 15 / 219). Kalibratör +11.6 (#1: +5.4).
   - Uç durumlarda yeni sıfır yok.
3. Gönderilmemesi gerekenler: `…_dl09` (monoton azalan bir uç durumda yeni sıfır) ve `…_z2off` (8 yeni uç durum sıfırı; Z2'nin asıl işi tam olarak bu vakalar).

**#1 ile #2'yi birlikte gönderin.** vNEW'in platform puanı S ise:
- #1 − S = korumaların yeni tabandaki etkisi
- #2 − #1 = Z2 eşiğinin etkisi

## Taze tohum 301–303 (10 710 vaka, v43a'ya göre)
| Dosya | fark | Es | kayıp / kurt. | real kayıp/kurt. | kalibratör | uç durum |
|---|---|---|---|---|---|---|
| v46_43aFPguard (platform 2256.0) | +9.3 | +10.0 | 4 / 7 | 1/4 | +18.8 | — |
| vNEW (takımın) | +50.1 | +13.2 | 15 / 218 | 5/21 | +9.2 | referans |
| **v47_yeniguard** | +48.9 | +11.6 | 15 / 219 | 5/21 | +5.4 | 0 yeni sıfır |
| **v47_yeniguard_dl08** | +40.5 | +11.6 | 11 / 173 | 4/19 | +11.6 | 0 yeni sıfır |
| v47_yeniguard_dl09 | +32.5 | +11.6 | 9 / 130 | 3/18 | +14.7 | 1 yeni sıfır ✗ |
| v47_yeniguard_z2off | +18.3 | +11.5 | 5 / 49 | 1/13 | +20.9 | 8 yeni sıfır ✗ |

Kalibratör Z2 için güvenilir değil. Kurtarmaları saymıyor, oysa Z2'nin bütün değeri kurtarmalarda. Hangi Z2 seviyesinin doğru olduğunu ancak platform söyler.

## Açık sorular
- **vNEW'in platform puanı nedir?** Bilinirse yukarıdaki iki gönderimle korumaların ve Z2 eşiğinin etkisi ayrı ayrı okunabilir.
- Z2'nin geç tepe kayıplarını (R_lo_late, D_lo_late, T_mirror, P_drift, P_edge1, H_far220) tetiklenme anındaki basit özelliklerle ayıramadım. Bunun yolu gbm_dl'i lib8 ve geç tepe aileleriyle yeniden eğitmek olurdu.
- Araştırma yönleri 3–5 (ikinci dönüş, aşım, bütçe temposu) hâlâ denenmedi.

Ayrıntılar: `GUNLUK.md` D1–D9.
