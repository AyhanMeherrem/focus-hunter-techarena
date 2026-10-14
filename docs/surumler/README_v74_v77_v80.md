# Ayhan hattı: v74a → v77 → v80 (durma kararında yeni tavan)

Taban: `solution_v67_dusukdolgu.py` (public 2373.4). Her sürüm bir öncekinin üzerine **ekleme** yapıyor; eski kapıların eşiklerine dokunulmadı.

| Sürüm | Dosya | Ne eklendi | Public |
|---|---|---|---|
| v74a | `solution_v74a_sx2_08.py` | SX2: güçlü tepeler için ikinci tepe-sonrası durma uzmanı (eşik 0.8) | ≈ 2376 |
| v77 | `solution_v77_sx2birlesik_06.py` | SX2 + SX2b birleşimi (biri "dur" derse dur) | **2377.2** |
| v80 | `solution_v80_tepekimlik.py` | PK: tepe-kimliği uzmanı (gerçek etiketle eğitildi) | **2378.4** |

> **Platform sonucu:** v80 **2378.4** (+1.2). Yerel r verimi v77'ye göre +6.4 arttığı halde platforma yalnız +1.2 taşındı (≈ %20). v77'de taşınma ≈ %20–40'tı (yerel +6.3 → platform v67'ye göre +3.8). Ayrıntı: bölüm 6.

---

## 1. v74a: SX2 (eklemeli güçlü tepe durma uzmanı)

v67'nin `hook` zincirine, LSX'ten (`lgate`) hemen sonra yeni bir uzman eklendi. Yalnızca log-baskınlığı ≥ 0.4 olan (güçlü) tepelerde çalışıyor; bunlar LSX'in bakmadığı tepeler.

```python
if index - self.best_index >= 2 and len(self.forward) >= 9 and self.sgate2(index, value):
    return "stop"

def sgate2(self, index, value):
    f = self.pfeat(index, value)
    if f[5] < 0.4:
        return False
    x = self.sfeat(index, value)          # 46 özellik
    return sigmoid(gbm_sx2(x)) > 0.8
```

- **Eğitim:** v67 politikası altında karşı-olgusal veri (16 tohum).
  - Her olayda "şimdi dur" ile politikanın sonucu karşılaştırıldı; etiket A = puan(dur) − puan(politika).
  - Kayıp ağırlığı 10; r/t ×2, o/x ×0.3.
  - Araçlar: `kod/ajan/lsxtrain.py`; model `kod/ajan/sx2_gbm_sx2.py`.
- **Yerel (v67'ye göre, 6 taze tohum):** r verimi E +3.7, toplam 13 kayıp.
- **Platform:** ≈ +2.6 (2373.4 → ≈ 2376).

## 2. v77: SX2 + SX2b birleşimi

SX2 iki kat veriyle (32 tohum) yeniden eğitildi; çıkan modele SX2b dedik. Tek başına daha temkinli çıktı: daha az kayıp, ama daha az verim (E +1.0…+1.8, v74a'nın gerisinde). İki model **VEYA** ile birleştirilince ise verim arttı:

```python
return (sigmoid(gbm_sx2(x)) > 0.8
        or sigmoid(gbm_sx2b(x)) > 0.6)
```

| Yerel, v67'ye göre | r verimi E | r kayıp | toplam kayıp |
|---|---|---|---|
| v74a (tohum 894–899 / 870–875) | +3.7 / +3.9 | 3 / 6 | 13 / 13 |
| **v77 _06** | **+6.3 / +6.2** | 5 / 7 | 16 / 23 |

- case15 2819; 135 uç vakada yeni sıfır yok.
- **Platform: 2377.2** (+1.2). Yerel verimin yaklaşık yarısı platforma taşındı.
- SX2b modeli: `kod/ajan/sx2_gbm_sx2b.py`.

---

## 3. Puan nereden kaybediliyor? (kahin deneyleri)

v77'nin r vakalarındaki maliyet dökümü (vaka başına, başarılı vakalar):

| Kalem | Maliyet | Not |
|---|---|---|
| Okuma Q | 62 | tepeye kadar tarama 43 + tepeden sonra 4 + tırmanış dolgusu 12 + rafine 4 |
| Aşım 3×O | 57 | O ort. 19: aşım + ileri yol + geri dönüş yolu |
| Dönüş 30×R | 34 | %86 R=1, %14 R=2 |
| Fazla yol | 2 | dönüş yolu zaten verimli |

`D ≈ t` kısmı (tepeye kadar gitmek) kaçınılmaz. Kontrol edilebilir maliyet yaklaşık 155 puan.

**Kahin deneyleri** hedefi bilen bir "hile" ile tavanı ölçüyor. Kodlar: `kod/ajan/oracle_step.py`, `kod/ajan/oracle_stop.py`, `kod/ajan/oracle_stop_fam.py`.

| Deney | Vaka başı ort. | Verim E | Not |
|---|---|---|---|
| Uzak bölgede adım 16 (hedeften 80+ uzakta) | +31 | **+2.9** | Okuma −13 ama aşım +3. "+31"in çoğu hileden (sahte tepeleri bilmek) |
| Uzak bölgede adım 24 | +32 | +4.2 | aynı |
| **Taramayı t+10'da durdur** | +27 | **+29.8** | yalnız 1 kayıp; O 19 → 10 |
| Taramayı t+6'da durdur | +25 | +37 | 10 kayıp |

**Sonuç:**
- Okuma azaltmak tavanda bile +3–4 ediyor.
- Asıl kaldıraç **durma noktası**: tarama tepeyi ortalama 19 konum geçiyor, 10'da durabilir.
- Temiz, tek tepeli ailelerde bile kazanç büyük: R_hi_mid +18, R_mid_mid +25, R_hi_thi +25, erken tepeler +35.
- Liderlerle aradaki ~70 puanın büyük kısmı muhtemelen burada.

Uzak adım değişiklikleri (`nmmid`, `flm10`, `val`) yeniden ölçüldü: r'de E +0.4…+1.3 ama çok büyük çalkantı (k ≈ r ≈ 30–40). Public'te sıfır vaka olmadığı için çalkantının bize getirisi yalnızca kayıp. Kapalı.

---

## 4. v80: PK (tepe-kimliği uzmanı)

**Fikir:** Eski durma uzmanları karşı-olgusal etiketle eğitildi. Her olay tek bir yeniden oynatmanın gürültülü sonucu, kayıp cezası da çok ağır olduğu için modeller aşırı temkinli. PK bunun yerine **gerçeğin kendisini** öğreniyor:

> y = 1 ⇔ "taramanın şu anki en iyi noktası gerçek hedef" (|best − t| ≤ 3)

Bu etiket her olayda bedava belli, yeniden oynatma gerekmiyor. Böylece 14 tohumdan **1.1 milyon** temiz örnek toplandı (8 kütüphane, v77 politikası üstünde).

**Özellikler (58):** `sfeat` (46) + yeni `pkx` (12):
- tepe çevresinde log-uzayda ikinci derece uyum (Gauss tepesinin log'u paraboldür): genişlik, tepe kayması, artık;
- sağdaki örnek sayısı ve en yüksek sağ değer;
- son düşüş, soldaki komşu en yüksek değer;
- (index − best) / genişlik, h/σ, baskınlık, okuma sayısı.

Uyum, numpy yerine saf Python 3×3 Cramer çözümüyle yapılıyor. Kod `kod/ajan/pkfeat.py` içinde; hem toplayıcı hem çözüm dosyası birebir aynı metni kullanıyor.

**Kapı** (`hook` zincirinin sonuna, `_hook0`'dan hemen önce):

```python
if index - self.best_index >= 4 and len(self.forward) >= 9 and self.pkgate(index, value):
    return "stop"

def pkgate(self, index, value):
    x = self.sfeat(index, value) + self.pkx(index, value)
    return sigmoid(gbm_pk(x)) > 0.9
```

"stop" kararı yine `z1gate` kurtarma kontrolünden geçiyor; asıl tepe ileride görünüyorsa taramayı sürdürebiliyor.

**Vaka bazlı vekil** (2 tutulmuş tohum; ilk ateşleme yanlış tepedeyse kayıp sayılır):

| r, M=4 | Ateşleme | Yanlış tepe | Tahmini kazanç/vaka |
|---|---|---|---|
| eşik 0.80 | 1276 | 43 | +22 |
| eşik 0.85 | 1066 | 20 | +16 |
| **eşik 0.90** | 665 | 3 | +7.7 |
| eşik 0.93 | 267 | 0 | +1.8 |

**Gerçek simülasyon (v67'ye göre, iki taze tohum seti):**

| | r verimi E | r kayıp | t verimi E | toplam (rtpsgh) |
|---|---|---|---|---|
| v77 _06 | +6.3 / +6.2 | 5 / 7 | +2.6 / +2.2 | E +4.3, k16 |
| **v80 (M4, 0.9)** | **+12.7 / +11.6** | 10 / 14 | +6.4 / +6.9 | E +9.5, k51 |
| M6, 0.88 | +12.9 | 13 | +7.8 | E +10.3, k75 |
| M4, 0.85 | +20.1 | 32 | +19.0 | E +19.2, k189 |

- case15 2819; 135 uç vakada yeni sıfır yok.
- **Kayıplar:** r'deki fazladan kayıpların hepsi yakında ikinci bir tepesi olan ailelerde (R_2nd_lower_near, R_2nd_close_near). Toplamdaki fazlanın çoğu g kütüphanesinden (lib6, hepsi çok tepeli).
- **Beklenti:** v77'deki taşınma oranıyla (≈ %50) kabaca **+3…+5** (≈ 2380–2382) bekleniyordu. **Gerçekleşen: 2378.4 (+1.2).**
- **Risk:** Public'te yakın ikinci tepeli vakalar varsa her yeni sıfır ≈ −25.

**Araçlar:**
- `pk.py`: on-policy olay toplayıcı.
- `pktrain.py`: eğitim ve vaka bazlı vekil.
- `pkbuild.py`: kapıyı bir çözüme ekleme.
- `pk_gbm_pk.py`: model.

```bash
python pk.py ../../cozumler/solution_v77_sx2birlesik_06.py 9501 p9501.npz      # tohum başına ~30 s
python pktrain.py p9501.npz,...,p9512.npz p9513.npz,p9514.npz gbm_pk.py         # ~1 saat
python pkbuild.py base.py gbm_pk.py 4 0.9 out.py
```

## 5. Devam eden iş: PK veto (ikinci aşama)

Eşik 0.85'te verim +20'ye çıkıyor ama kayıplar da artıyor. Bu kayıpları ayıklamak için ikinci bir model eğitildi:

1. PK eşik 0.8'deyken her ilk ateşlemede özellikleri ve gerçek sonucu topla: A = puan(PK ile) − puan(PK'siz).
2. 40 tohum, ~46 000 ateşleme topla (`pkv.py`).
3. Kayıpları ağırlıklı cezalandıran GBM eğit (`pkvtrain.py`; model `pk_gbm_pkv.py`).

Tutulmuş 8 tohumda, r için:

| | E toplamı | Kayıp |
|---|---|---|
| Vetosuz (PK 0.8) | +109 k | 76 |
| Veto T0.3 (LOSS 3) | +60 k | 11 |
| Veto T0.5 (LOSS 3) | +25 k | 5 |

**Durum:** Veto henüz çözüm dosyasına eklenip uçtan uca test edilmedi. Sıradaki aday: PK 0.8–0.85 + veto. Hedef: r verimi +20 seviyesi, kayıplar v80 düzeyinde.

## 6. v80 platform sonucu ve çıkarımlar

| | Yerel r verimi E (v67'ye göre) | Platform | Platform farkı (v67'ye göre) |
|---|---|---|---|
| v74a | +3.7 | ≈ 2376 | ≈ +2.6 |
| v77 | +6.3 | 2377.2 | +3.8 |
| v80 | +12.2 (iki setin ort.) | 2378.4 | +5.0 |

- **Taşınma oranı:** yerel r veriminin platforma taşınma oranı düşük ve azalıyor. Sırasıyla ≈ %70, %60, %40; son adımın kendi marjı ise ≈ %20 (+6.4 → +1.2).
- **Olası nedenler:**
  1. PK'nin kazancı yerelde en çok aşımı büyük olan ailelerde (geniş, gürültülü, çok düşük kontrastlı, erken tepeler). Public set bu tiplerden daha az içeriyor olabilir.
  2. Ya da public'te 1 yeni sıfır oluştu (≈ −25) ve verim kazancı onu telafi etti. Puanın düşmemesi, en azından net bir felaket olmadığını gösteriyor.
- **Sonuç:** Durma noktasında tavan yerelde büyük (+30), ama platformda bu kaldıraç beklenenden küçük görünüyor. Bir sonraki adım (PK + veto, daha düşük eşik) yalnızca kayıp sayısı v80 düzeyinde kalırsa denenmeli. Beklenti: platforma yerel kazancın ≈ %20–40'ı.
