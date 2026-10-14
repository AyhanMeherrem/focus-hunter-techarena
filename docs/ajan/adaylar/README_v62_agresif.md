# v62_lsxc_dl06 (public 2370.7, en iyi) ve v64_z204 dersi (public 2290)

## Platform sırası (bu tur)

| Dosya | Public | Fark |
|---|---|---|
| takım v58a | 2321.3 | taban |
| v61_lsx09 | 2365.0 | +43.7 |
| **v62_lsxc_dl06** | **2370.7** | **+5.7 (en iyi)** |
| v64_z204 | 2290.0 | −80.7 ✗ |

## v62_lsxc_dl06: değişiklikler (v61'e göre)

Dosya: `solution_v62_lsxc_dl06.py`.

1. **LSX daha cesur ve mesafeye bağlı:**
   ```python
   if not (0.05 <= f[5] < 0.4):          # v61: -99.0 <= f[5] < 0.4
       return False
   x = self.sfeat(index, value)
   return sigmoid(gbm_lsx(x)) > (0.7 if index - self.best_index < 100 else 0.5)   # v61: > 0.9
   ```
   - 0.9 → 0.7: zayıf tepeyi geçince daha erken durur.
   - Tepeden 100+ konum uzaktayken 0.5: düşük kontrastta tepe doğru bulunduğu halde 200+ aşımla sıfır alınan vakaları kurtarır.
   - `f[5] >= 0.05` koruması: baskınlık sıfırken, yani henüz gerçek bir tepe yokken durmaz. Bu olmadan temiz bir Gauss uç durumu sıfıra düşüyordu.
2. **Z2 son tarih kapısı (`dgate`) 0.8 → 0.6:**
   ```python
   return sigmoid(gbm_dl(f)) > 0.6
   ```
   Tarama en iyi noktadan 185+ konum uzaklaştığında "şimdi dönmezsem aşım 200'ü geçer" kararı. Eşik düşünce daha sık döner.

**Yerel sonuç (v61'e göre, taze tohum 804–806):**
- r: +15
- tümü: +7.3 (23 kayıp / 51 kurtarma)
- gerçek doku: ≈ 0
- 135 uç durumda yeni sıfır yok.

## v64_z204: neden −80?

v62_lsxc_dl06'ya göre üç eşik değişti:
- Z2 0.6 → **0.4**,
- tepe-sonrası uzmanı sgate 0.6 → **0.5**,
- erken durma uzmanı esgate 0.7 → **0.6**.

**Yerel tahmin ve gerçekleşen:**
- Yerelde +6.6 (51 kayıp / 86 kurtarma) ve h +23 görünüyordu.
- Platformda −80, yani ≈ 3 yeni sıfır + verim kaybı.

**Ders:**
1. Yerel kurtarmalar (o, h) platformda yok. Kayıplar ise platformda var. Kayıp/kurtarma oranı 51/86 "iyi" görünse de platformda kayıplar baskın çıkıyor.
2. Z2 eşiğinde tatlı nokta 0.6 çıktı:
   - 0.8 → 0.6: +5.7.
   - 0.6 → 0.4 (diğer ikisiyle birlikte): −80.
   - Geçmişte de DAgger Z2 0.6 (v52b): −24.
3. Kabul ölçütü bundan sonra: **gerçek dokulu + r kütüphanelerinde tek tepe kaybı ≈ 0.** Sentetik kurtarmalar sayılmaz.

## Bu turdaki teorik çerçeve
- Başarılı vakada puan ≈ 3000 − t − Q − 3·O − 30·R. Aşım her konumda 3 kez sayılır.
- Bütün öğrenilmiş durma uzmanları log-baskınlık ≥ 0.4 istiyordu. LSX bu kör noktayı (zayıf tepeler) doldurdu ve +44 getirdi.
- Platform, case15'ten türetilmiş lib2'deki ("r") gerçekçi, kontrastı değişken eğrilere benziyor. Kabul ölçütüne r mutlaka girmeli.
- Kalan sıfırların ana türleri:
  - **erken duruş:** asıl tepeden önce gelen alçak tümsekte durmak (ikinci tepe aileleri, h);
  - **200+ aşım:** tepe doğru bulunduğu halde çok ileri gitmek.
- Bu iki sıfır türü birbirine zıt kararlar ister. Bu yüzden bir eşiği gevşetmek bir türü kurtarırken öbürünü öldürüyor.

## Dosyalar
- `solution_v62_lsxc_dl06.py`: en iyi (2370.7).
- `solution_v62_lsxc.py`: aynısı, Z2 0.8 (gönderilmedi).
- `solution_v64_z204.py`: 2290, kullanma.
- Araçlar:
  - `kod/lsx.py`, `kod/lsxtrain.py`: LSX hattı.
  - `kod/v60.py` + `kod/v60x.py`: yamalar.
  - `tomo/tomo.py`: tomografi.
  - `kod/ev.py`, `kod/kontrol.py`.
