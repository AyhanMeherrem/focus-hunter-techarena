# Ablation raporu: v42–v44 bileşenleri (11 Ekim 2026)

## Soru
v41'in üzerine eklenen bileşenlerden hangisi ne kadar katkı veriyor, hangisi risk getiriyor? Bileşenler:
- rafine kapısı (R1);
- avantaj tabanlı erken durma (L4) ve onun parçaları: sayısal tepe fiti özellikleri, model logitleri, rejim koruması, uzlaşma topluluğu, lib8 ile eğitim.

## Yöntem
**Ana deney.** Tek bir taze tohum (81), daha önce hiçbir seçimde kullanılmadı.
- 8 kütüphane, aile başına 30 vaka, toplam 3570 vaka.
- Bütün varyantlar aynı vakalarda koşuldu (eşleştirilmiş).
- Kütüphaneler: lib (o), lib2 (r), lib7 (x), lib3 (t), lib4 (p), lib5 (s), lib6 (g), lib8 (h).

**Referans** v41. **Ölçütler:**
- ortalama fark ± 1.96·SE;
- E: ikisinin de başarılı olduğu vakalarda verim farkı. Platform bunu ≈ 1.6 kat ödüllendiriyor.
- kayıp: v41'in kazanıp varyantın sıfırladığı vaka;
- kurtarma: tersi. Platform kurtarmayı az ödüllendiriyor.
- lib8 sonucu: platformdaki gizli rejimi temsil eden kütüphane.

**Eğitim.** Bütün L4 modelleri aynı veriden: v43a politikası altında toplanmış öğretmen etiketleri.
- Tohum 51: lib, lib2 ve lib7'de aile başına 150; lib3–lib6'da 200; lib8'de 400 vaka.
- Yalnızca veto olmayan olaylar; b_rel 0.5; GBM 150 ağaç, derinlik 3.

**Varyantlar** (her satır tek bir bileşeni değiştiriyor):

| Kod | Tanım |
|---|---|
| R1 | v43a: v41 + rafine kapısı |
| A1 | v44 tam: R1 + L4 uzlaşma topluluğu (lib8'li) + rejim koruması, TA 0.9 |
| A2 | A1 − rejim koruması |
| A3 | A1 − rafine kapısı |
| A4 | A1'de topluluk yerine tek model (lib8'li) |
| A5 | A4 − fit özellikleri (pfit sıfırlandı, yeniden eğitildi) |
| A6 | A4 − model logitleri (yeniden eğitildi) |
| A7 | A1 − lib8 eğitimi (v42a'nın topluluğu) |

## Sonuçlar (tohum 81, v41'e göre)

| Varyant | Fark (tümü) | E | Kayıp / kurtarma | Ort. R | Ort. O | lib8 fark (kayıp) |
|---|---|---|---|---|---|---|
| R1 (v43a) | +0.7 ± 1.1 | +1.5 | 1 / 0 | 1.63 → 1.61 | 42.6 → 42.5 | +0.2 (0) |
| A1 v44 tam | +6.6 ± 3.6 | +2.4 | 1 / 9 | 1.63 → 1.61 | 42.6 → 42.5 | +13.1 (0) |
| A2 korumasız | +8.5 ± 3.9 | +2.8 | 1 / 12 | 1.63 → 1.61 | 42.6 → 42.4 | +13.1 (0) |
| A3 kapısız | +5.9 ± 3.4 | +0.9 | 0 / 9 | 1.63 → 1.63 | 42.6 → 42.5 | +12.9 (0) |
| A4 tek model | +21.6 ± 6.3 | +6.9 | 2 / 29 | 1.63 → 1.61 | 42.6 → 41.4 | +31.1 (0) |
| A5 tek model, fitsiz | +17.2 ± 6.0 | +6.3 | 4 / 25 | 1.63 → 1.61 | 42.6 → 41.6 | −8.3 (2) |
| A6 tek model, logitsiz | +18.3 ± 6.1 | +5.7 | 3 / 26 | 1.63 → 1.61 | 42.6 → 41.8 | +30.3 (0) |
| A7 lib8'siz topluluk | +17.3 ± 6.1 | +7.8 | 4 / 22 | 1.63 → 1.61 | 42.6 → 41.0 | −41.2 (3) |

Kütüphane bazında (fark / kayıp):

| Varyant | o | r | x | t | p | s | g |
|---|---|---|---|---|---|---|---|
| R1 | −1.4/1 | +2.0/0 | +1.5/0 | +1.5/0 | +0.6/0 | +1.2/0 | +1.9/0 |
| A1 | +3.2/1 | +10.4/0 | +8.0/0 | +11.0/0 | +0.6/0 | +2.0/0 | +1.9/0 |
| A4 | +30.7/2 | +25.9/0 | +27.7/0 | +16.3/0 | +1.3/0 | +3.3/0 | +2.2/0 |
| A5 | +27.0/2 | +17.8/0 | +31.7/0 | +15.8/0 | +1.0/0 | +2.2/0 | +1.8/0 |
| A7 | +39.5/1 | +23.8/0 | +13.3/0 | +2.8/0 | +4.2/0 | +2.0/0 | +1.9/0 |

## Bileşen bazında bulgular

**1. Rafine kapısı (R1; A1 ile A3).**
- Katkısı küçük ama tutarlı: E +1.5 (A1 − A3 = +1.5). Ortalama dönüş 1.63 → 1.61.
- Gerçek dokulu kütüphanelerin hepsinde pozitif.
- Tek kayıp lib'deki `late_weak_snr6` ailesinde.
- Platformda +0.7 ile doğrulandı. Yerel tahminin platformla tam örtüştüğü tek bileşen bu.

**2. Sayısal tepe fiti (A4 ile A5).**
- Ortalama katkı küçük: E +6.9 yerine +6.3.
- Ama gizli rejimde belirleyici. Fit olmadan lib8 sonucu +31.1'den −8.3'e düşüyor ve 2 vaka sıfırlanıyor. Toplam kayıp 2'den 4'e çıkıyor.
- Fit, kamburun sağ kuyruğunun Gauss kuyruğuna uymadığını görerek "tepe bitmedi" sinyali veriyor.
- Modelin bölme kararlarının ≈ %26'sı fit özelliklerinden.

**3. Model logitleri, istifleme (A4 ile A6).**
- E +6.9 yerine +5.7; kayıp 2 yerine 3.
- lib8'e etkisi yok. Orta düzey ve tutarlı bir katkı.

**4. lib8 ile eğitim (A1 ile A7).**
- En büyük güvenlik etkisi bu.
- lib8'siz topluluk lib8'de −41.2 (3 kayıp); lib8'li topluluk +13.1 (0 kayıp).
- Bedeli: ortalama E 7.8'den 2.4'e iniyor, model temkinli hale geliyor.
- Platform tarafında bu tablo tutarlı: lib8'siz topluluk (v42a) platformda −27 aldı.

**5. Uzlaşma topluluğu (A1 ile A4).**
- Topluluk tek modele göre çok daha temkinli: E +2.4 yerine +6.9, kayıp 1 yerine 2.
- Platform kanıtı lib8'siz dönemden: tek model (v42b) −53, topluluk (v42a) −27.
- Topluluk kaybı yarıya indirdi ama sıfırlamadı.

**6. Rejim koruması (A1 ile A2).**
- lib8'li eğitimde koruma neredeyse hiçbir şeyi değiştirmiyor: E +2.8 yerine +2.4; ikisinde de lib8'de 0 kayıp.
- lib8'siz eğitimde ise belirleyiciydi. lib2'yi hiç görmemiş model (kütüphane dışarıda bırakma testi) korumasız −40 ile −90 arası, 104–168 kayıp; korumalı +16 ile +20.
- Sonuç: veri çeşitliliği arttıkça elle konmuş koruma gereksizleşiyor. Ama gizli rejimler için sigorta olarak tutulmalı.

## Platformda yapılan ablasyonlar
Her biri v41'e göre:

| Gönderim | Bileşenler | Platform |
|---|---|---|
| v43a | + R1 | **+0.7** |
| v43b | + L4 (lib8'siz topluluk), yalnızca d ≥ 90, R1 yok | −30.7 |
| v42a | + R1 + L4 (lib8'siz topluluk), bütün d | −26.9 |
| v42b | + R1 + L4 (lib8'siz tek model), bütün d | −53.1 |
| v44 | + R1 + L4 (lib8'li topluluk) | gönderilmedi |

**Çıkarımlar:**
- v42a − v43b ≈ +3.8. Rafine kapısı (+0.7) ve d < 90 bölgesindeki durmalar birlikte hafif pozitif.
- Kaybın kaynağı tek bir gizli vaka sınıfı: tepeden 90+ ötede gelen asıl tepe.
- v43b gerçek dokulu lib3–lib6'da hiçbir kararı değiştirmedi; yalnızca lib8 bu kayıpları yerelde görünür kıldı.

## Daha önceki tohumlardan ek ablasyonlar
(lib, lib2, lib7; lib8'siz modeller)

| Değişken | Değerler | Gözlem |
|---|---|---|
| Durma eşiği TA (tek model, koruma yok) | 0.8 / 0.85 / 0.9 / 0.95 | fark +111 / +101 / +80 / +41; kayıp 47 / 23 / 8 / 2 (4440 vaka). Kayıp eşiğe çok duyarlı. |
| b_rel (vaka kaybı indirimi) | 0.5 (v42b) / 1.0 (v42c) | E +23.4 / +16.8; kayıp 10 / 8. 1.0 daha temkinli ama v42b'ye üstün değil. |
| Sağ-yalnız rafine | koşulsuz / yerel + kapı 0.9 | −60 (park hataları) / +1.3, kayıpsız |
| Rafine nokta budaması (sertifikalı ağaç) | açık / kapalı | E +0.8…+1.0 ama yapılı ailelerde 2 kayıp; net ≈ 0 |
| SPIBB erken durma ağacı (d ≤ 69) | sertifika eşikleri | hiçbir yaprak sertifika almadı. En büyük aday yaprak lib6'da (yakın ikinci tepe) negatif. |

## Genel sonuç
1. Platformda doğrulanmış tek pozitif bileşen rafine kapısı (+0.7).
2. Erken durmanın simülasyonda gösterdiği büyük kazancı platformdaki gizli rejim siliyor. Bu rejim yerelde temsil edildiğinde (lib8) güvenli kazanç E ≈ +2'ye iniyor.
3. Bu temkinli rejimde kaybı en çok azaltanlar sırayla: lib8 ile eğitim, uzlaşma topluluğu, fit özellikleri. Fit, ortalama verimden çok gizli rejimde güvenlik sağlıyor.
4. **Öneri:** v44 (A1) bir ölçüm olarak gönderilmeli. 2244.0'ın altına düşmezse lib8'in platformu temsil ettiği doğrulanır; o noktada A4 (tek model, lib8'li, E +6.9) bir sonraki aday olur.

## Yeniden üretim
    python3 fit_abl.py                                  # abl_full / abl_nofit / abl_nologit modelleri
    LIBS=orxtpsgh python3 eval42.py 81 30 solution_v41_y2_tl08.py solution_v43a_rafinekapisi.py A1_v44_tam.py ...

Varyantlar `build42.py` ile üretiliyor (parametreler yukarıdaki tabloda). Sonuçların ham hali `focus_hunter_veri/ablation_ev42_81.json` dosyasında.
