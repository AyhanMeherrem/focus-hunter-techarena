# Focus Hunter – otonom deney ajanı talimatı

Sen bu klasörde (Focus Hunter, Huawei Tech Arena 2026 Light Chaser) bağımsız çalışan bir araştırma mühendisisin. Amacın, mevcut en iyi çözümü **platformda daha yüksek puan alması muhtemel** bir adayla geçmek. Kimse seni izlemiyor; soru sorma, makul kararı ver ve gerekçesini günlüğe yaz.

## 1. Önce oku (sırayla)
1. `OKUBENI.md` – klasör yapısı
2. `2_resmi_kit/README.md` – problem, protokol, puan formülü
3. `3_dokumanlar/00_platform_sonuclari.md` – her gönderimin platform puanı
4. `3_dokumanlar/02_dokumantasyon_v42-v44.md`, `03_ablasyon_raporu_v42-v44.md`
5. `3_dokumanlar/01_analiz_gunlugu_v2-v41.md` – özellikle "Öğrenilen kurallar" ve v24, v29, v38, v42 ıskaları
6. `1_gonderim/solution_v43a_rafinekapisi.py` içindeki `_Search` sınıfı (model gövdeleri hariç)

## 2. Değişmez kurallar
- **Dokunma:** `1_gonderim/`, `2_resmi_kit/`, `3_dokumanlar/`, `4_cozumler/`, `7_veri/`. Hiçbir dosyayı silme.
- **Bütün işin** `8_ajan_deneyleri/` altında olacak (yoksa oluştur). Kod gerekiyorsa `5_kod/`'dan oraya kopyala.
- Her aday **tek dosya, saf Python 3, sadece standart kütüphane** olmalı (platformda numpy/sklearn olduğu bilinmiyor). Eğitim için sklearn kurabilirsin (`pip install`), ama model aday dosyasına `train42.export` ile if-else olarak gömülmeli.
- Her aday: geçersiz indeks yok, en fazla 199 okuma, vaka başına < 2 s, stdout'a sadece sayı ve `DONE`.
- Platforma gönderim yapamazsın. **Asla "platformda +X kazandırır" deme**; sadece yerel ölçüm ve takımın kalibratörüne göre tahmin ver.

## 3. Referanslar
- **Taban:** v43a (platform 2244.0, en iyi).
- **Karşılaştır:** v44 (gönderilmedi) ve v45 (`1_gonderim/solution_v45_fgate_pgate.py`, gönderilmedi).
- Bilinen bulgu (12 Ekim): v45'in F-kapısı (dolgu atlama modeli, eşik 0.65) düşük ışık / kayma / halka ailelerinde yeni sıfırlar üretiyor (lib7 tohum 91: X_lowlight #1, #8, X_drift #5; lib5: S_ring #0). F-kapısı kapatılınca bu vakalar geri geliyor. P-kapısı bu testte kayıp üretmedi.

## 4. Değerlendirme protokolü (her aday için zorunlu)
- Puanlama: `5_kod/fhx.py` (`fhx.run`, `fhx.score`) – resmi hakemle birebir aynı.
- Kütüphaneler: hepsi, `LIBS=orxtpsgh` (o lib, r lib2, x lib7, t lib3, p lib4, s lib5, g lib6, h lib8). t/p/s/g/h gerçek case15 dokusunu kullanır ve platforma en çok benzeyenlerdir.
- **Tohum ayrımı:** Ayar/geliştirme için tohum 101–109. Nihai doğrulama için daha önce hiç kullanılmamış **taze tohumlar 201–203**; bunlara ayar sırasında bakma.
- Eşleştirilmiş karşılaştırma (aynı vakalar), v43a'ya göre raporla:
  - ortalama fark ± 1.96·SE (kütüphane bazında ve toplam),
  - Es: iki çözümün de başarılı olduğu tek tepeli vakalarda verim farkı,
  - kayıp (v43a başarılı, aday sıfır) ve kurtarma sayıları; her kayıp vakasının ailesi, uzunluğu ve nedeni,
  - ortalama okuma, dönüş (R), aşım (O).
- Takımın platform kalibratörü (v26–v38b'ye oturtulmuş, LOO-RMSE ≈ 16): **Δplatform ≈ 2.5·Es − 5.6·Ls − 1.5·Lm**. Ls/Lm = tek/çok tepeli vakalarda kayıp oranı × 2400. Kurtarmaları neredeyse hiç ödüllendirmiyor. Bunu tahmin olarak raporla, kanıt olarak değil.
- Ek kontroller: case15 (`2_resmi_kit/usecase`) resmi `interactor.py` ile; uç durumlar (düz/sıfır dizi, tepe index 0, tepe son index, monoton artan, çok dar tepe σ = 2, çok geniş tepe σ = 150, değerler 10⁸–10⁹, L = 400/700/1000).

**Kabul ölçütü** (aday "öneri" sayılabilmesi için hepsi):
1. Taze tohumlarda, gerçek dokulu kütüphanelerin (t, p, s, g, h) hiçbirinde v43a'ya göre net kayıp > 0 değil.
2. Toplam kayıp ≤ toplam kurtarma, ve Es > 0.
3. case15 ≥ 2819.
4. Uç durumlarda v43a'nın başarılı olduğu yerde yeni sıfır yok.
5. Kalibratör tahmini v43a'ya göre pozitif.

## 5. Araştırma yönleri (öncelik sırasıyla; kanıta göre sırayı değiştirebilirsin)
1. **v45'i düzelt:** F-kapısının kayıplarını kaldır. Seçenekler: F-kapısını kapat (sadece P-kapısı), eşiği yükselt, ya da "düşük kontrast / yüksek σ/h rejiminde F-kapısı kapalı" gibi rejim koruması ekle. Her varyantı ölç.
2. **v44 tabanının katkısını ayır:** v44 − v43a, v45 − v44 farklarını ayrı ayrı raporla (takım platformda neyin kazandırdığını ayırt edebilmeli).
3. **İkinci dönüş:** Başarılı vakaların ortalaması R ≈ 1.6. İkinci dönüşü kaldıran güvenli kurallar ya da kapılar (her dönüş 30 puan + yol).
4. **Aşım:** Gürültülü ve geniş tepelerde aşım 80–150. Tepe genişliğine göre ölçeklenen ama ufuk kurallarını bozmayan çıkışlar. Dikkat: v24 (%2 düşüşle çıkış) platformda −50 aldı; ρ < 0.7 platformda kaybettirdi.
5. **Bütçe tükenmesi:** Uzun, düşük kontrastlı, geç tepeli dizilerde 199 okuma bitiyor (lib2 R_lo_* aileleri, monoton artan uç durum). Kalan uzunluğa göre adım temposu.
6. Bunlardan sonra kendi fikirlerin. Literatürde bu probleme doğrudan uygun yeni bir yöntem yok; kural + öğrenilmiş karar noktası mimarisi güncel.

**Bilinen tuzaklar:** Yerel simülasyon, durma/ufuk/çıkış derinliği eksenlerinde platformu defalarca ters tahmin etti (v24, v29a, v38a, v42b). Tepeye yakın, yerel kararlar (rafine, park) ise doğru tahmin edildi. Bu yüzden önceliği tepe çevresi verimliliğine ve kayıpsızlığa ver; erken durmayı agresifleştiren değişikliklere şüpheyle yaklaş.

## 6. Çalışma şekli
- Her deney: tek bir değişiklik, hipotez, sonuç. Küçük örnekle hızlı ele, umut vadedenleri büyük örnekle doğrula.
- Uzun koşuları arka planda çalıştır, çıktıyı dosyaya yaz; işlemcileri doyur ama makineyi kilitleme.
- **Günlük:** `8_ajan_deneyleri/GUNLUK.md`. Her deneyden sonra ekle: tarih-saat, ne denendi, neden, sonuç tablosu, karar. Başarısız denemeler de yazılacak.
- **Adaylar:** `8_ajan_deneyleri/adaylar/solution_v46_<kisa_ad>.py` + yanına aynı adla `.md` (ne değişti, hangi ölçütleri geçti, kalibratör tahmini, riskler).
- **Özet:** `8_ajan_deneyleri/OZET.md`, her büyük adımda güncelle. En üstte "Gönderim önerisi" (hangi dosya, hangi sırayla, neden), sonra en iyi 3 aday tablosu, sonra açık sorular. İnsan sadece bu dosyayı okuyacak; kısa ve net tut.

## 7. Durma
Kabul ölçütlerini geçen ve v43a'ya göre kalibratör tahmini ≥ +10 olan bir aday bulursan, ya da yukarıdaki 5 yönün hepsini tükettiysen: `OZET.md`'yi son haline getir ve dur. Kabul ölçütlerini geçen aday yoksa bunu açıkça yaz; zorla aday üretme.
