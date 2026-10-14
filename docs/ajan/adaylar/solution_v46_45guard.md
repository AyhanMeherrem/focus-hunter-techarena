# solution_v46_45guard (öneri #2)

**Ne:** v45 (v44 topluluğu açık) + #1'deki iki koruma: F dolgu atladıysa baskınlık marjı 0.05, P için rejim koruması σ/h < 0.08. v45'ten tek farkı bu iki koruma.

## Ölçümler (v43a'ya göre)
| | Tohum | fark ± SE | Es | kayıp (tek/çok) / kurt. | real kayıp/kurt. | kalibratör |
|---|---|---|---|---|---|---|
| geliştirme | 101–109 | +14.58 ± 1.29 | +11.34 | 12 (6/6) / 88 | 3 / 25 | +21.9 |
| taze | 201–203 | +16.11 ± 2.52 | +11.50 | 5 (5/0) / 38 | 2 / 11 | +20.9 |

Kabul ölçütleri: hepsini geçiyor. h'de 2 kayıp / 5 kurtarma, yani net kayıp yok; case15 2819; uç durumlarda yeni sıfır yok; techcheck temiz, en yavaş vaka 0.73 s.

## Neden #2
- Taze tohumda lib8'deki (h) iki tek tepe kaybı (`H_far220:203:1`, `H_broad80:203:29`) v44'ün kendisinin de kaybettiği vakalar, yani topluluktan geliyor. lib8, platformdaki gizli "geniş kambur + uzak tepe" rejimini temsil eden kütüphane. Erken durma platformda üç kez kaybettirdi (v42a, v42b, v43b). Bu adayın h'deki kalibratör tahmini −9.3.
- #1'e göre fazladan kazancı (≈ +6) çoğunlukla lib ve lib2'nin düşük SNR vakalarındaki kurtarmalardan geliyor. Kalibratör kurtarmaları saymadığı için toplam tahmin #1'e yakın (+20.9 / +19.5).
- #1 platformda tutarsa bu dosya temiz bir sonda olur: #2 − #1 farkı doğrudan v44 topluluğunun platform katkısını ölçer.
