# solution_v46_43aFPguard (öneri #1)

**Ne:** v43a + v45'in F-kapısı (dolgu atlama, eşik 0.65) + P-kapısı (rafine nokta budama) + iki koruma. v44 erken durma topluluğu **kapalı** (kodu dosyada duruyor ama `if 0` ile devre dışı).

v45'e göre 6 satırlık fark:
1. Topluluk kapalı (`hook`: `if 0 and d >= 2 ...`).
2. F-kapısı bir dolguyu atlarsa `self.fskipped = True` işaretleniyor.
3. **Baskınlık marjı koruması:** `fskipped` doğruysa rafinedeki baskın nokta budamasının marjı max(4σ_yerel, **0.05**·h) oluyor (v43a'da 0.01·h). Dolgu atlanınca bölge kaba örnekleniyor; oradaki doku tümseğinde duran hedefler artık budanmıyor.
4. **P-kapısı rejim koruması:** rafine anında σ_tarama / h ≥ **0.08** ise P-kapısı kapanıyor (hem plan budaması hem okuma sırasındaki dinamik kontrol). Gürültü baskın vakalarda P modelinin çıktısı taban bandında kalıyor, bilgi taşımıyor.

## Ölçümler (v43a'ya göre)
| | Tohum | n | fark ± SE | Es | kayıp (tek/çok) / kurt. | real (t,p,s,g,h) kayıp/kurt. | Q | R | kalibratör |
|---|---|---|---|---|---|---|---|---|---|
| geliştirme | 101–109 | 32 130 | +9.38 ± 0.72 | +9.75 | 7 (5/2) / 18 | 1 / 11 | 84.8→76.4 | 1.607→1.603 | +20.6 |
| **taze** | **201–203** | 10 710 | **+9.98 ± 1.53** | **+9.69 ± 0.54** | **3 (3/0) / 10** | **0 / 6** | 84.3→76.0 | 1.601→1.599 | **+19.5** |

Taze tohumda kütüphane bazında (fark; kayıp/kurt.): o +5.1 (3/2), r +7.7 (0/0), x +7.6 (0/2), t +15.3 (0/2), p +8.8 (0/0), s +18.7 (0/1), g +24.8 (0/2), h +13.1 (0/1).

Taze tohum kayıpları: `o:single_snr4:201:10`, `o:low_light:202:12`, `o:ringing:201:26`. Üçü de lib kütüphanesinde, gürültü baskın ya da sentetik halka vakaları; v45 de bu üçünü kaybediyor.

## Kabul ölçütleri
1. Taze tohumda gerçek dokulu kütüphanelerin hiçbirinde net kayıp yok: **geçti** (t 0/2, p 0/0, s 0/1, g 0/2, h 0/1).
2. Toplam kayıp kurtarmayı aşmıyor (3 ≤ 10) ve Es > 0 (+9.69): **geçti**.
3. case15 (resmi interactor ile): **2819** (Q33 R1 O13, v43a ile aynı): **geçti**.
4. Uç durumlar (135 vaka): yeni sıfır yok, toplam +1060: **geçti**.
5. Kalibratör tahmini: taze tohumda **+19.5**, geliştirmede +20.6: **geçti** (≥ +10).

Teknik kontrol: techcheck'in 800 düşmanca vakasında ihlal 0, en fazla 199 okuma, en yavaş vaka 0.47 s. Ayrı süreçte protokol temiz, geçersiz indeks yok.

## Riskler
- Kalibratör kurtarmaları ödüllendirmiyor, kayıpları 5.6 kat cezalandırıyor. +19.5 bir tahmin (LOO-RMSE ≈ 16), kanıt değil.
- Kazancın tamamı tepe çevresi verimliliğinden (vaka başına 8 okuma daha az; R değişmiyor). Bu eksende yerel tahmin platformda daha önce tuttu (rafine kapısı, v43a). Erken durma ve ufuk kurallarına dokunulmadı.
- F/P modellerinin eğitim kodu ve hangi tohumlarla eğitildikleri klasörde yok. Taze tohum sonucu bu belirsizliği kısmen kapatıyor.
- Koruma eşikleri (0.05 ve 0.08) geliştirme tohumlarında seçildi; taze tohumda tutarlı kaldılar.
- Dosya 36 938 satır, v45 ile aynı boyutta (modeller saf Python if-else).
