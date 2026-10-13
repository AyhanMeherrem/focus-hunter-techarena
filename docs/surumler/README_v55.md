# v55: Z1 bandının genişletilmesi + arkadaşın F-P korumalarının ablasyonu

Temel: **v54s2_z1_modelbandi = 2313.1** (yeni en iyi).

## 1. Sondaların platform sonucu (v53a = 2301.5'e göre)

| Sonda | Platform | Fark | Yerel E (hepsi) | Yerel net kurtarma / 4760 |
|---|---|---|---|---|
| S2 (Z1 modeli 0.5–0.9, sınırlı pencere) | **2313.1** | **+11.6** | −10 | +49.5 |
| S1 (SNR < 3, sınırlı pencere) | 2301.3 | −0.2 | −33 | +7.5 |

**Okuma:**
- Public'te Z1 vakası var ve model bandı onları yakalıyor.
- Durma sonrası pencerenin verim maliyeti platforma neredeyse hiç taşınmıyor.

İki sondadan çözülen geçiş modeli (N ≈ 100, bir kurtarma ≈ 25):

```
Δplatform ≈ a·E + c·25·(net kurtarma oranı × 100)      a ≈ 0.06, c ≈ 0.47
```

Yani:
- Pencere maliyeti yerelin ~%6'sı kadar yansıyor; eski kanıtla tutarlı (durma sonrası değişiklikler 0.17).
- Yerel kurtarmaların yaklaşık yarısı kadarı public'te karşılık buluyor.

Arkadaşın kalibratörü (`kal2 = 1.26·Es − 6.07·Ls − 1.65·Lm + 0.60·Ws`) bu tür değişiklikleri cezalandırıyor. S1'de yalnızca verim terimi ≈ −41 diyor; gerçek sonuç −0.2. kal2 yakın tepe verimi için iyi bir model; durma sonrası pencere maliyetini ise abartıyor.

## 2. Arkadaşın F-P korumaları (v54s2 üzerinde, tohum 3201/3202)

| Varyant | Hepsi fark | t | h | Kayıp / kurtarma | kal2 |
|---|---|---|---|---|---|
| G1a: veto dolguyu atladıysa baskınlık marjı 0.05·h | +0.1 / +0.0 | +2.7 / −0.6 | −0.9 / −0.7 | 0/1, 0/1 | −0.2 |
| G1b: eski tırmanış kuralı isteyip biz doldurmadıysak marj 0.05·h | −0.2 / −1.6 | — / −2.7 | — / −1.1 | 0/3, 0/1 | −2.3 |
| G2: σ/h ≥ 0.08 ise P-kapısı kapalı | −0.7 / −0.5 | 0.0 / −1.2 | −11.9 / −3.5 | 1/0, 0/0 | −0.8 |
| G1a+G2 | −0.7 / −0.5 | | | 1/1, 0/1 | −1.0 |
| G1b+G2 | −1.0 / −2.1 | | | 1/3, 0/1 | −3.1 |

**Neden bizde işe yaramıyor:** Korumalar rafine aşamasının sıfırlarını hedefliyor (yakın ıska, d = 4–10). v54s2'de 648 sıfırın yalnızca **3'ü** bu türde. Geri kalanların 413'ü uzak ıska (tarama aşaması, Z1), 232'si aşım (Z2).

Bizim yığın bu açıkları zaten kapatıyor:
- fill46 daha çok dolduruyor, bu yüzden kaba bölge az kalıyor.
- P-kapısı σ/h'yi özellik olarak görüyor.
- Ardışık P ve R1 kapıları da var.

Arkadaşın 2244 → 2276.7 kazancının bileşenleri (F, P, Z1, Z2 eşiği 0.8) bizde v45 → v51a arasında zaten var. Korumalar ek bir şey getirmiyor, bu yüzden v55'e eklenmedi.

## 3. Z1 bant genişletme (v54s2'ye göre, tohum 3203/3204)

| Bant | Hepsi fark | E | Kurtarma / kayıp | t fark (E) | h fark |
|---|---|---|---|---|---|
| **≥ 0.4 (v55a)** | +10.0 / +2.1 | −15.6 / −15.9 | 48/1, 33/1 | +5.8 / −4.7 (E −27 / −30) | +63.6 / +9.3 |
| **≥ 0.3 (v55b)** | +8.4 / +4.6 | −45.2 / −43.7 | 98/2, 88/3 | −21 / −7 (E −83) | +94.6 / +65.9 |
| ≥ 0.45 | +5.2 / +0.9 | −5.9 / −7.5 | 21/0, 16/1 | +10.8 / −8.2 | +30.0 / −2.1 |

Banda göre yerel tablo (pencere 100, t+h, net/vaka): 0.3–0.4 → +21; 0.4–0.5 → +57; 0.5–0.6 → +498.

**Platform tahmini (geçiş modeliyle):**
- v55a: E −16 × 0.06 ≈ −1; net kurtarma 0.83/100 → ≈ +10. Toplam **≈ +7…+10**. a 0.5'e çıksa bile ≥ +2; sağlam.
- v55b: E −44 × 0.06 ≈ −3; net kurtarma 1.9/100 → ≈ +22. Toplam **≈ +15…+20**. Ama a 0.5 ise ≈ 0; düşük a'ya oynanan bir bahis.

**Gönderim önerisi:** önce v55a, sonra v55b. İkili aynı zamanda a'yı ölçüyor:
- v55b > v55a ise maliyet taşınmıyor demektir; Z1 kolu daha da açılabilir.
- v55b < v55a ise final için 0.4 bandı.

## techcheck
- v55a: ihlal 0, en yavaş 1.49 s, bellek 292 KB, case15 sabit min 1819.
- v55b: ihlal 0, en yavaş 1.58 s, bellek 292 KB.

## Dosyalar
- `solution_v55a_z1bant04.py` (sha f967be2f7589aee0)
- `solution_v55b_z1bant03.py` (sha 6359ea2f101fbbc2)
- `gen55.py`: korumaların yamaları (G1a, G1b, G2).
- `eval42.py`: artık kal2'yi de yazıyor ve ham vaka puanlarını `_ham.npz` olarak kaydediyor.
