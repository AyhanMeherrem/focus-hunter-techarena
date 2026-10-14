# kod/ajan: Ayhan hattının (ajan) araçları

Bu scriptler `focus_hunter_toplu/8_ajan_deneyleri/` çalışma alanında yazıldı ve oradaki klasör yapısını varsayıyor:
- `../adaylar/`, `../varyantlar/`, `../sonuclar/`, `../onbellek/`
- değerlendirme için `5_kod/fhx.py` ve `lib*.py`

Repoya **arşiv/referans** olarak kondular. Çalıştırmadan önce dosya yollarını repo yapısına göre düzeltmek gerekiyor; repodaki `kod/fhx.py` ve `kod/lib*.py` aynı arayüzü sağlıyor.

## Önemli olanlar

| Dosya | Ne işe yarıyor |
|---|---|
| `ev.py` | Önbellekli eşleştirilmiş değerlendirme (8 kütüphane, kayıp/kurtarma, kal2 kalibratörü) |
| `evx.py` | Gerçek doku kütüphaneleri için beklenen değer ölçütü |
| `kontrol.py` | case15 (resmi interactor) + 135 uç durum kontrolü |
| `kalib.py`, `kfit.py` | Platform kalibratörü (kal2) |
| `mk.py`, `patches.py`, `v60.py`, `v60x.py` | İsimli yamalarla varyant üretimi |
| `lsx_*.py`, `lsx.py`, `lsxtrain.py` | **LSX** (zayıf tepe durma uzmanı) veri toplama ve eğitim → v61 |
| `z1c_*.py`, `z1ccollect.py`, `z1ctrain.py` | **Z1C** (sıfır kurtarma kapısı) → v67 |
| `z1collect.py`, `z1train.py`, `z1build.py` | Z1b (v48 sondası) |
| `sx2_*.py` | SX2 (v74/v77 denemeleri) |
| `tomo.py` | Platform tomografisi |
| `diag*.py`, `why.py`, `churn.py` | Teşhis scriptleri |

Bir alt klasörden gelen dosyalara klasör adı önek olarak eklendi (`lsx/x.py` → `lsx_x.py`). Eğitim verileri (`*.npz`) repoda yok; toplayıcılarla yeniden üretilir.
