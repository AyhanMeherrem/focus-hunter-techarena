# v42 — verim katmanı (aşım ve dönüş indirgeme)

v41'in üzerine üç bileşen ekleniyor. v41'in kural motoru, veto yığını (L1+L3) ve eski erken durması (L2) aynen korunuyor.

1. **Sayısal tepe fiti (`pfit`).** Tepe bölgesindeki örneklere log(y − taban) üzerinden ağırlıklı parabol oturtuluyor; Gauss bir tepe log uzayında tam paraboldür. Fitten 10 özellik çıkıyor: fit edilen tepenin kaç genişlik gerisinde olduğumuz, tepe kayması, genişlik, artık, sağ kuyruğun Gauss kuyruğundan fazlası (omuz ya da ikinci tepe işareti), asimetri ve nokta sayısı.
2. **Avantaj tabanlı erken durma (L4, A-stop).** Veto yokken her tepe sonrası adımda "şimdi durmak, taramaya devam etmekten değerli mi?" sorusu soruluyor. Girdi: 16 tarama özelliği, 10 fit özelliği ve 4 model logiti. Model maliyete duyarlı GBM.
   - **Etiketler:** tam bilgili öğretmenden gelen sözde etiketler. Arama durumu kopyalanıp o adımda rafine edildiğinde alınan gerçek skor, v41'in o vakada aldığı skorla karşılaştırılıyor.
   - **Platform ağırlığı:** ikisinin de başarılı olduğu farklar tam ağırlık alıyor; vaka kazanıp kaybettiren farklar b_rel ile ölçekleniyor.
   - **Rejim koruması:** en iyi değer tabanın en az 1.5 katı değilse (logbaskınlık < 0.4) L4 hiç devreye girmiyor.
3. **Rafine kapısı (R1, dönüş indirgeme).** Rafinede tepenin solundaki planlı noktaların hepsi yerel doğrulama ise (2·base_step+3 içinde), model "sol doğrulamaya gerek yok" dediğinde yalnızca sağ taraf okunuyor ve tarama tek dönüşle bitiyor. Sol tarafta uzak bir aday varsa plan değişmiyor.

## Adaylar

| Dosya | L4 modeli | Eşik |
|---|---|---|
| solution_v42a_temkinli.py | Uzlaşma topluluğu: her biri bir kütüphane dışarıda bırakılarak eğitilmiş 3 model; duruş için üçünün de onayı gerekiyor | TA 0.9, R 0.9 |
| solution_v42b_dengeli.py | Tüm kütüphanelerle eğitilmiş tek model, b_rel 0.5 | TA 0.9, R 0.9 |

## Sonuçlar

Değerlendirme v41'e göre, taze tohum 31 üzerinde; eşikler tohum 21'de seçildi. Kütüphaneler lib, lib2 ve lib7; vaka sayısı 4440.

| | Ham fark | E (ortak başarı verimi) | Kayıp / kurtarma | Aşım | R |
|---|---|---|---|---|---|
| v42a | +22.4 ± 5.6 | +10.6 | 3 / 33 | 48.3 → 46.1 | 1.69 → 1.67 |
| v42b | +52.2 ± 9.0 | +23.4 | 10 / 79 | 48.3 → 42.6 | 1.69 → 1.68 |

Yalnızca lib2 (gerçekçi SNR): v42a için E +5.7 ve 1 kayıp; v42b için E +9.6 ve 3 kayıp.

**Genelleme testi.** Model lib2'yi hiç görmeden eğitilip lib2'de koşturuldu:
- Rejim koruması olmadan sonuç −40 ile −90 arası, 104–168 vaka kaybı. Kayıpların hepsi düşük kontrastlı geç tepe ailelerinde.
- Koruma eklenince +16 ile +20.

Koruma bu yüzden kalıcı.

**Rafine kapısı tek başına (v41 + R 0.9):** +1.3 ± 0.3, kayıp yok, R 1.67 → 1.65. Etkisi küçük. Sol doğrulama vakaların çoğunda gerçekten gerekli: koşulsuz sağ-yalnız rafine park hatalarıyla −60 getiriyor.

**techcheck:** ikisi de temiz. İhlal yok, en fazla 199 okuma, en yavaş vaka 1.0 s (v42a) ve 0.6 s (v42b).

## Riskler
- Gerçek dokulu kütüphane (lib3–lib6) burada koşturulamadı, çünkü starter kit'teki case15.txt eksik.
- En kötü aileler yakın ikinci tepe aileleri: fgbg_deep_near_2nd, X_2nd_higher, R_2nd_close_near. Platformda v24 ve v37a tam bu sınıfta kaybetmişti.
- Önerilen sıra budamadaki gibi: önce v42a (temkinli sonda), sonucu iyiyse v42b.

## Yeniden üretim
Bu klasörden çalıştırılmalı. Eğitim için scikit-learn gerekiyor.

    python3 collect42.py 11 300 d11.npz orx          # öğretmen sözde etiketleri (v41 politikası)
    python3 fit42.py                                   # A-stop modelleri ve kütüphane-dışı kopyaları
    POLSRC=<L4'lü aday> PSTOP=0 python3 collect42.py 11 300 r11.npz orx   # rafine verisi (yeni politika altında)
    python3 build42.py ile aday üret; python3 eval42.py SEED CNT solution_v41_y2_tl08.py aday.py

Diğer dosyalar:
- gen42.py: v41'e pfit, rfeat ve sağ-yalnız rafine yamalarını ekler. Bu yamalar kapalıyken davranış v41 ile birebir aynı.
- train42.py: platform ağırlıklı etiketleme, kütüphane dengesi ve dışa aktarım.
- lib7.py: alan-rastgeleleştirmeli 12 sentetik aile.
