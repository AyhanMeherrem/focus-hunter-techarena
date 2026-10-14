# Focus Hunter: v61 → v62 → v67 (public 2365 → 2370.7 → 2373.4)

Taban: takımın `solution_v58a_tepesonrasi60.py` dosyası (public 2321.3). Üç dosya birbirinin üstüne kurulu. Her biri bir öncekinin bütün değişikliklerini içeriyor.

| Dosya | Public | Bir öncekine göre |
|---|---|---|
| takım v58a | 2321.3 | — |
| `solution_v61_lsx09.py` | **2365.0** | +43.7 |
| `solution_v62_lsxc_dl06.py` | **2370.7** | +5.7 |
| `solution_v67_dusukdolgu.py` | **2373.4** | +2.7 (en iyi) |

---

## Temel içgörü
Başarılı bir vakada puan ≈ `3000 − t − Q − 3·O − 30·R`:
- **t:** tepe konumu, kaçınılmaz yol.
- **Q:** okuma sayısı.
- **O:** aşım. Tepeyi geçtikten sonra gidilen her fazla konum **3 kez** ödenir: aşım + ileri yol + geri yol.
- **R:** dönüş sayısı. En az 1, her fazlası 30 puan + yol.

Büyük kazançların hepsi parametre ayarından değil, **sistemin hiç bakmadığı bir durumu bulmaktan** geldi:
1. **Zayıf tepeler (v61, +44):** Bütün öğrenilmiş durma uzmanları belirgin tepe istiyordu (log-baskınlık ≥ 0.4). Zayıf tepelerde yalnızca kaba kurallar kalıyor, aşım ~90–100 konum oluyordu.
2. **Düşük kontrast dolgusu (v67):** Bir kural, kontrast düşükken tırmanış dolgusunu tamamen kapatıyordu. Tepenin solu boş kalınca fazladan bir dönüş gerekiyordu.

**Platform hakkında:** public set, case15'ten modellenen lib2 ("r", gerçekçi, kontrastı değişken eğriler) kütüphanesine en çok benziyor. Kazancın neredeyse tamamı r'de görünüyordu; gerçek doku kütüphanelerinde (t, p, s, g, h) ≈ 0'dı. Kabul ölçütünde r mutlaka olmalı.

---

## v61_lsx09 (2365): LSX, zayıf tepeler için tepe-sonrası durma uzmanı

**Kod.** Taramadaki tepe-sonrası kontrolüne yeni bir kapı eklendi:
```python
if index - self.best_index >= 2 and len(self.forward) >= 9 and self.lgate(index, value):
    return "stop"                       # durma isteği yine z1gate'ten (kurtarma penceresi) geçer

def lgate(self, index, value):
    f = self.pfeat(index, value)
    if not (-99.0 <= f[5] < 0.4):       # yalnızca diğer uzmanların bakmadığı zayıf tepeler
        return False
    x = self.sfeat(index, value)        # 46 özellik (sgate ile aynı)
    return sigmoid(gbm_lsx(x)) > 0.9
```

**Model (`gbm_lsx`):** 300 ağaç, saf Python if-else, dosyaya gömülü.

**Eğitim (karşı-olgusal):**
- Politika normal koşulur, uygun her adım kaydedilir.
- Vaka başına rastgele 4 adımda zorla durdurulup tekrar oynatılır. Etiket A = puan(dur) − puan(devam), kesin ve gürültüsüz.
- 10 tohum × 8 kütüphane, ~90 bin olay.
- Ağırlıklar: verim ×1, vakayı sıfıra düşürmek ×5, kurtarma ×0.3.

**Ek olarak (rafine ayarları):** P-kapısı eşiği 0.0007 → 0.0008 (4 yer), dolgu sonrası baskınlık marjı 0.01·h → 0.005·h.

**Yerel:** r'de vaka başı +32 (5 kayıp / 34 kurtarma), aşım 32 → 26; gerçek dokuda ≈ 0.

---

## v62_lsxc_dl06 (2370.7): LSX daha cesur + Z2 gevşetildi

```python
if not (0.05 <= f[5] < 0.4):            # yeni koruma: baskınlık sıfırken (henüz tepe yokken) durma
    return False
return sigmoid(gbm_lsx(x)) > (0.7 if index - self.best_index < 100 else 0.5)    # eski: > 0.9

# dgate (Z2 son tarih kapısı):
return sigmoid(gbm_dl(f)) > 0.6         # eski: 0.8
```

- **LSX 0.9 → 0.7:** zayıf tepeyi geçince daha erken durur.
- **Tepeden 100+ uzakta 0.5:** çok düşük kontrastta tepe doğru bulunduğu halde 200+ aşımla sıfır alınan vakaları kurtarır.
- **`f[5] >= 0.05`:** bu olmadan temiz bir Gauss uç durumu sıfıra düşüyordu.
- **Z2 0.8 → 0.6:** tarama en iyi noktadan 185+ konum uzaklaşınca "dönmezsem aşım 200'ü geçer" kararını daha kolay verir.

**Uyarı:** Z2'yi 0.4'e indirmek (v64) platformda **−80** getirdi. Asıl tepe dizinin sonuna yakın olan (geç tepe) vakalarda tarama tepeyi görmeden dönüyor. **Z2'nin doğru ayarı 0.6.**

---

## v67_dusukdolgu (2373.4): sıfır kurtarma kapısı + erken durma + düşük kontrast dolgusu

### 1. Z1C: sıfır kurtarma uzmanı (eşik 0.9)
Tarama ilk kez durmak istediğinde, güncel politikayla eğitilmiş bir model "asıl tepe ileride" derse 150 konum daha devam edilir:
```python
def z1gate(self, index, value):
    if self._z1gate0(index, value):          # eski Z1 / S2 mantığı aynen
        return True
    if self._z1c_done or self._gu is not None or len(self.forward) < 9 or index <= self.best_index:
        return False
    self._z1c_done = True                    # yalnızca ilk durma anında
    x = pfeat + pfit + konum + [gbm_z1(f), uzaklık, okuma sayısı, uzunluk, h/σ, kontrast, kalan dizi]
    if sigmoid(gbm_z1c(x)) > 0.9:
        self._gu = (index + 150, self.best_index)
        return True
    return False
```
- **Eğitim:** durma anında "150 konum devam" zorlandı, sonuç durmakla karşılaştırıldı.
- **Ağırlıklar:** tek tepe kaybı ×6, sentetik kütüphaneler ×0.3.
- **Yerel:** gerçek dokuda 0 kayıp / 8 kurtarma.

### 2. Erken durma uzmanı (esgate) 0.7 → 0.6

### 3. Düşük kontrastta tırmanış dolgusu
```python
# fill46 içinde (eski: 0.3)
if self.best_value - self.minimum < 0.05 * max(self.minimum, 1):
    return False
```
- **Sorun:** Eski kural kontrast düşükken (tepe < 0.3 × taban) tepeye yaklaşırken aradaki konumların okunmasını tamamen kapatıyordu. Tepenin solu boş kalıyor, rafine sırasında oraya gidip tekrar tepeye dönülüyordu: ikinci dönüş (30) + yol.
- **Etki:** r'de dönüş sayısı 1.23 → 1.14, vaka başı +8.6, 0 kayıp.

**v67 kontrolleri:** case15 2819, 135 uç durumda yeni sıfır yok, geçersiz indeks 0, en fazla 199 okuma, en yavaş vaka < 0.4 s.

---

## Sıfır vakalar neden oluşuyor?

Bir vaka dört durumda sıfır alır:
- park yeri hedeften 3'ten fazla uzakta (d > 3),
- aşım ≥ 200,
- okuma ≥ 200,
- dönüş ≥ 7.

Bizde pratikte yalnızca ilk ikisi oluyor; okuma ve dönüş sınırları kodda zaten korunuyor. v67'nin kalan sıfırları üç türe ayrılıyor (yerel, r + gerçek doku, 13 bin vaka):

### 1. Erken duruş: asıl tepeye hiç varmadan durmak (sıfırların ~%85'i)
- **Ne oluyor:** Asıl tepeden önce daha alçak bir tümsek var. Tarama tümseği geçip düştüğünü görünce "tepe bu" diye duruyor. Asıl tepe 50–400 konum ileride, hiç okunmuyor ve park yanlış yere yapılıyor (d > 3).
- **Nerede:** "ikinci tepe" aileleri (R_2nd_*, T_2nd_*, G_s100) ile h kütüphanesi (geniş tümsek, asıl tepe 120–220 sonra). Bu ailelerde vakaların %35–50'si sıfır.
- **Neden zor:** Durma anında asıl tepe hiç görülmemiş. Tek tepeli bir vakayla ayrıştıracak bilgi çok az.
  - Taramayı uzatırsak (Z1 / Z1C kurtarma pencereleri) tek tepeli vakalarda gereksiz aşım (3 × konum) ve bazen yeni sıfırlar oluşuyor.
  - Geçmişte bu pencereyi genişletmek platformda −12 ve −40 getirdi.
  - Z1C bu yüzden yalnızca çok eminken (0.9) devreye giriyor: birkaç vaka kurtarıyor, kayıp yok.

### 2. 200+ aşım: tepe doğru bulundu ama çok ileri gidildi
- **Ne oluyor:** Park yeri doğru, ama tarama asıl tepeden sonra 200 konumdan fazla ilerlemiş, ve skor bu yüzden sıfır.
- **Nerede:** çok düşük kontrastlı eğriler (R_vlo, D_lo_late, T_lo_any) ve h. Tepe zayıf olduğu için kurallar "tepe bitti" kanıtını geç topluyor.
- **Ne yapıldı:**
  - LSX'in uzak mesafe eşiği (0.5),
  - Z2 son tarih kapısı (en iyi noktadan 185+ uzaklaşınca dönme kararı, 0.6).
- Z2 bu türü kurtarırken 1. türün tersini yapma riski taşıyor: asıl tepe dizinin sonuna yakınsa tarama onu görmeden dönüyor. **Z2 0.4 platformda −80 getirdi.**

### 3. Kütüphane yapaylığı (platformda beklenmez)
- r'nin çok düşük kontrastlı ailelerinde başlangıçtaki sönümlenen arka plan, tepeden daha yüksek olabiliyor. Bu durumda "hedef" 0. konum oluyor.
- Bunlar sıfırların bir kısmını oluşturuyor ama gerçek bir odak eğrisinde olmaz. Bu vakalar kovalanmadı.

**İki ana tür birbirine zıt karar istiyor:**
- 1. tür: "durma, devam et".
- 2. tür: "devam etme, dön".

Bu yüzden bir eşiği gevşetmek bir türü kurtarırken öbürünü öldürüyor. Kazanç ancak iki türü ayırt edebilen yeni bilgiyle (LSX, Z1C gibi öğrenilmiş uzmanlarla) mümkün.

## Gönderimlerde vaka kayıpları neden oldu?

| Gönderim | Public | Ne oldu |
|---|---|---|
| v64 (Z2 0.4 + sx 0.5 + es 0.6) | −80 | Z2 0.4, geç tepeli vakalarda taramayı asıl tepeyi görmeden döndürdü (2. türü kurtarmaya çalışırken 1. türü öldürdü). Yerel testte kayıpların hepsi bu tür "erken dönüş"tü. Sentetik kütüphanelerdeki 86 kurtarma platformda karşılık bulmadı. |
| v68 (LSX 0.65/0.45 + dolgu bütçesi 55) | −28 ≈ 1 vaka | Daha düşük LSX eşiği, r'de birkaç zayıf tepeli tek tepe vakasında asıl tepenin hemen öncesindeki bir tümsekte durdurdu. Yerelde 4 r kaybı / 5 kurtarma "dengeli" görünüyordu; platformda bir kayıp yaşandı. |

**Ders:**
- Platform kayıpları kurtarmalardan çok daha ağır cezalandırıyor. Sentetik kurtarmalar platformda yok sayılmalı.
- Yerel testte tek bir yeni tek tepe kaybı bile gönderilmemesi için yeterli sebep.

## Denenip kapanan eksenler (tekrar denemeyin)

| Eksen | Sonuç |
|---|---|
| Z2 son tarih eşiği 0.4 | Platform −80, geç tepe vakaları ölüyor |
| LSX eşiklerini 0.65/0.45'e indirmek | Platform −28, r'de tek tepe kaybı |
| Yaklaşma adımını büyütmek ("anlamsız" bölge, düz zemin modu, öğrenilmiş büyük adım) | Okuma azalıyor ama yüzlerce vaka rastgele çevriliyor, net negatif |
| Dolgu bütçesini kısmak | Dönüş artıyor, negatif |
| Ufuk kısaltma, P eşiği > 0.0008 | Negatif |
| LSX'i yeni politikayla yeniden eğitip eskisinin yerine koymak (DAgger) | Negatif |

## Kabul kuralı
**r veya gerçek doku kütüphanelerinde tek bir yeni tek tepe kaybı bile varsa gönderme.** Platform kayıpları kurtarmalardan çok daha ağır cezalandırıyor: v64 −80, v68 −28.

## Araçlar (`8_ajan_deneyleri/`)
- `kod/lsx.py`, `kod/lsxtrain.py`: LSX veri toplama ve eğitim.
- `kod/z1ccollect.py`, `kod/z1ctrain.py`: Z1C.
- `kod/v60.py` + `kod/v60x.py`: isimli yamalarla varyant üretimi.
- `kod/ev.py`: önbellekli eşleştirilmiş değerlendirme.
- `kod/kontrol.py`: case15 + uç durumlar.
- `tomo/tomo.py`: platform tomografisi.
