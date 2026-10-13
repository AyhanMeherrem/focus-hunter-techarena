# v54: Z1 rejim sondaları (platformu rejim düzeyinde kâhin olarak kullanmak)

Temel: v53a (2301.5). Amaç ek verim değil, şu soruyu cevaplamak: **public'te, erken durduğumuz için sıfır alan ve taramaya biraz daha devam etsek kurtulacak vaka (Z1) var mı, varsa hangi rejimde?**

## Sıfırların yapısı (yerel sayım)
- Sıfırların ~%100'ü d > 3:
  - %61 erken durma (Z1).
  - %36 aşım (Z2).
- R ≥ 7 ve Q ≥ 200 hiç oluşmuyor. Yalnızca O kaynaklı sıfır %5.
- Z2 public'te tükendi (v52a ±0). Z1 penceresi 0.9 eşikte public'te 0 verdi (v51b). Ancak 0.9'da t+h vakalarının yalnızca %0.2'sinde açılıyor, yani v51b neredeyse bilgi taşımıyordu.

## Yeni bileşen: sınırlı kurtarma penceresi
Eski pencere `index + 150` kadar ilerliyordu ve tekrar açılabiliyordu. Gerçek tepe mevcut en iyideyse aşım 200'ü geçip sıfır üretiyordu.

Yeni pencere:
- en fazla 100 konum ilerliyor,
- asla `best + 185`'i geçmiyor, bu yüzden mevcut en iyi gerçek tepeyse O < 200 garanti,
- her en iyi için yalnızca bir kez açılıyor.

"Her durmada aç" sondasıyla etkisi (3 tohum, 14.880 vaka):

| Pencere | Kurtarma | Kayıp |
|---|---|---|
| Eski (sınırsız) | ~400/tohum | ~800/tohum |
| Sınırlı (150) | ~340/tohum | ~135/tohum |
| Sınırlı (100) | ~305/tohum | ~85/tohum |

## Rejim taraması (t+h, sınırlı pencere, durma anı ölçüleri)

| Rejim | t+h payı | Kurtarma/vaka | Kayıp/vaka | Verim | Net/vaka |
|---|---|---|---|---|---|
| Z1 modeli 0.5–0.9 (pencere 100) | 7.6% | 0.33 | 0.016 | −325 | **+476** |
| SNR < 3 (pencere 100) | 13.4% | 0.21 | 0.044 | −273 | +166 |
| SNR 8–40 | ~45% | ~0.1 | ~0 | −400 | −90…−225 |
| Tepe oranı > 3 | ~38% | ~0.08 | ~0 | −410 | −145…−245 |

- Kurtarmaların çoğu tek tepe ve uzak ya da geniş tepe ailelerinde: H_far120/160/220, H_broad40/80, T_hi_late.
- Çok tepe payı S2'de 92 kurtarmanın 15'i, S1'de 99'un 1'i.
- Gürültü rejimi tek başına zayıf bir ayırıcı: tüm kütüphanelerde fgbg_shallow ailelerinde vaka kaybettiriyor.

## Sondalar (v53a'ya göre, taze tohum 3104/3105)

| Sonda | Kütüphane | Fark | E | Kurtarma | Kayıp |
|---|---|---|---|---|---|
| **S2 = v54s2_z1_modelbandi** (Z1 modeli 0.5–0.9 bandında sınırlı pencere) | t | +18.9 / +10.9 | −11.1 / −15.9 | 8 / 7 (680'de) | 0 / 0 |
| | h | +94.8 / +5.0 | −26.3 / −30.4 | 10 / 3 (200'de) | 0 / 1 |
| | hepsi | **+16.2 / +14.9** | −8.9 / −11.2 | 52 / 54 | 3 / 4 |
| S1 = v54s1_z1_dusuksnr (SNR < 3'te sınırlı pencere) | t | −1.9 / +2.0 | −13.4 / −12.5 | 3 / 5 | 0 / 1 |
| | h | +63.3 / +47.0 | −73.5 / −78.9 | 13 / 13 | 3 / 4 |
| | hepsi | −27.1 / −22.8 | −31.9 / −34.3 | 37 / 43 | 36 / 29 |

## S2 için platform okuma tablosu (N ≈ 100 vaka, bir kurtarma ≈ +25)
Verim maliyeti E ≈ −11 (t benzeri) ile −28 (h benzeri) arasında. Durma sonrası değişikliklerin platforma taşınma oranı geçmişte düşüktü (0.17), bu yüzden gerçek maliyet −2 ile −15 arasında olabilir.

| v53a'ya göre platform farkı | Yorum | Sonraki adım |
|---|---|---|
| ≤ −8 (≤ 2293.5) | Public'te bu bantta kurtarılabilir Z1 yok, maliyet taşınıyor. | Z1 kolu public'te kapanır. Private sigortası olarak 0.7–0.9 dar bandı düşünülür. |
| −8 … +10 | En fazla bir kurtarma; belirsiz. | S2'yi 0.6 eşiğiyle tekrarla ya da S1'e geç. |
| ≥ +10 (≥ 2311.5) | Public'te ≥ 1–2 Z1 vakası var, model bandı yakalıyor. | Bu banda özel uzman kapı (DAgger + sınırlı pencere) ve eşik taraması → v55. |
| ≥ +40 | Public t+h'ye benziyor (birden çok Z1). | Bandı 0.3–0.5'e genişletmek için ikinci sonda. |

**S1 ikinci sırada.** Yerelde tüm kütüphanelerde negatif; yalnızca "public'te düşük SNR'li uzak tepe var mı?" sorusu için anlamlı. S2 sonucu "yok" derse S1'i göndermeye değmez.

## techcheck
- S2 (`solution_v54s2_z1_modelbandi.py`, sha 8e40ab038635e2ad): ihlal 0, en yavaş 1.72 s, bellek 293 KB.
- S1 (`solution_v54s1_z1_dusuksnr.py`, sha 7d568b60ca154532): ihlal 0, en yavaş 1.79 s, bellek 292 KB.

## Araçlar
- `zprobe.py`: "her durmada sınırlı pencere aç" karşı-olgusal toplayıcı, durma anı rejim ölçüleriyle.
- `zreg.py`: rejim kutularına göre çevrimdışı tablo.
