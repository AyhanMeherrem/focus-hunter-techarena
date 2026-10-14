# v44: veri çeşitliliği kaldıracı ve sertifikalı budama

## Platform sondalarının söylediği
- **v43a (yalnızca rafine kapısı):** platform 2244.0, yeni en iyi. Yerel tahmin +0.7, platform +0.7. Tepeye yakın, yerel kararları simülasyon doğru öngörüyor.
- **v43b (yalnızca tepeden ≥90 sonra erken durma):** platform 2212.6, yani v41'e göre −31 (≈1 vaka). Gerçek dokulu kütüphanelerde (lib3–lib6) 1600 vakanın hiçbirinde tek karar değiştirmiyor. Platformda yerelde olmayan bir rejim var.
- **v42a / v42b:** −27 / −53. v42a − v43b = +3.8; 90'dan önceki durmalar tek başına hafif pozitif.

## Yeni araçlar
- **lib3.py (taşınabilir):** case15.txt'yi FH_CASE15 ortam değişkeninden, `../TechArena_France_2026_Optical_Starter_Kit/` altından ya da eski /home/claude yolundan buluyor. Starter kit focus_hunter_toplu içine eklendi; lib3–lib6 artık yerelde çalışıyor.
- **regime.py (tomografi ile sentez):** case15 dokusu üzerinde kambur + uzak ana tepe uzayını tarıyor. "v41 kazanır, v43b sıfırlar" imzasını taşıyan eğrileri buluyor.
  - Bulunan rejim: geniş bir kambur (genişlik 40–80), ardından 120–220 konum sonra gelen ana tepe.
  - Bu eğrilerin hepsini v42a da sıfırlıyor; platformla tutarlı.
- **lib8.py:** bu rejimden 5 aile. Yerelde ilk kez platform kayıplarının yönünü görüyoruz (lib8, 500 vaka, v41'e göre):

| | lib8 | Platform |
|---|---|---|
| lh70 | −24 | −27 |
| lh140 | −19 | −62 |
| v42a | −12.5 (11 kayıp) | −27 |
| v43a | ≈0 | +0.7 |
| v43b | +0.8 (7 kayıp / 7 kurtarma) | −31 |

v43b'deki işaret uyuşmazlığı kısmi: kayıplar görünüyor ama kurtarmalar dengeliyor.

- **spibb.py (sertifikalı budama ağacı, SPIBB tarzı güvenli politika iyileştirme):** Bir yaprak ancak şu koşullarda temel politikadan sapabiliyor:
  - en az 5 kütüphaneden destek (3'ü gerçek dokulu);
  - iki bağımsız tohumda ve her kütüphanede avantaj pozitif;
  - vaka kaybı oranı ≤ eşik.

  Erken durma için sonuç: tepeden <70 bandında bile sertifikalanabilen yaprak yok. En büyük aday yaprak (≈6.5 bin olay, 6 kütüphanede pozitif) yakın ikinci tepe ızgarasında (lib6) negatif çıkıyor. Yani kural motorunun duruş noktası eldeki veriyle güvenle budanamıyor.
- **gen44.py / collect44.py / prune_tree.py (rafine nokta budaması):** Park noktası olmayan bir planlı nokta atlanınca park değişmiyor, bu yüzden etiket kesin. Sertifikalı ağaç noktaların yaklaşık %3'ünü budayabiliyor. Taze tohumda verim +0.8 ile +1.0, ama yapılı ailelerde 2 kayıp; net ≈ 0, gönderilmedi.

## Aday
**solution_v44_lib8topluluk.py:** v43a + lib8 ve gerçek dokuyla yeniden eğitilmiş uzlaşma topluluğu (TA 0.9, baskınlık ≥0.4).
- Taze tohum, 8 kütüphane, 3570 vaka, v43a'ya göre: +2.7 ± 1.9, verim +1.3, 0 kayıp. lib8'de +14.3 (0 kayıp).
- techcheck temiz; en yavaş vaka 1.3 s.
- Beklenen platform kazancı küçük (≈ +1…+3).
- Asıl değeri ölçüm: v44 2244.0'ın altına düşmezse lib8 platformdaki gizli vakayı temsil ediyor demektir. O zaman lib8 bundan sonraki her kaldıraç için doğrulama kapısı olur.

## Yeniden üretim
    python3 regime.py 100                                   # rejim taraması (regime.json)
    POLSRC=base43a.py python3 collect42.py 51 400 c51_h.npz h   # lib8 öğretmen etiketleri
    python3 fit44.py                                         # topluluk üyeleri (astop44_no*.py)
    LIBS=orxtpsgh python3 eval42.py SEED CNT solution_v43a_rafinekapisi.py aday.py
