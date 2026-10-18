# v77_sx2birlesik_06: güçlü tepe aşım uzmanı (SX2), public 2377.2

**Taban:** `solution_v67_dusukdolgu.py` (2373.4). **Sonuç:** +3.8 (yeni en iyi). Saf verim, vaka çevirmesi yok (v79 sayacıyla doğrulandı).

## Ne yapıyor
Belirgin tepeyi (log-baskınlık ≥ 0.4) geçtikten sonra, "şimdi dur" kararının mevcut politikaya devam etmekten iyi olduğuna iki ek model karar verirse taramayı durduruyor. Böylece aşım ve onun gidiş-dönüş yolu azalıyor (r'de aşım 22.9 → 21.0). Durma isteği her zamanki gibi `z1gate`'ten geçiyor; uzak tepe ihtimali varsa kurtarma penceresi yine açılıyor.

## Kod (v67'ye göre iki ekleme)
1. `hook()` içinde, `lgate` satırından hemen sonra:
```python
if index - self.best_index >= 2 and len(self.forward) >= 9 and self.sgate2(index, value):
    return "stop"
```
2. Yeni metot:
```python
def sgate2(self, index, value):
    import math
    f = self.pfeat(index, value)
    if f[5] < 0.4:
        return False
    x = self.sfeat(index, value)     # 46 özellik, sgate ile aynı
    sg = lambda z: 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))
    return sg(gbm_sx2(x)) > 0.8 or sg(gbm_sx2b(x)) > 0.6
```
3. Dosyaya iki model gömülü: `gbm_sx2`, `gbm_sx2b`.
   - Kaynakları `kod/ajan/sx2_gbm_sx2.py` ve `sx2_gbm_sx2b.py`.
   - Bu dosyalarda fonksiyonun adı `gbm_es`; gömerken yeniden adlandırın.

## Modeller nasıl eğitildi
SX (v57) ile aynı karşı-olgusal yöntem, ama **v67 politikası altında** ve r/t ağırlıklı:
- Tepe sonrası rastgele adımlarda "şimdi dur" ile "politikaya devam" yeniden oynatılır; etiket kesin puan farkıdır.
- Ağırlıklar: kayıp ×5 (SX2b'de LOSS 5/10/20 denendi).
- Hat: `kod/sxcollect.py` → `kod/sxtrain.py`, taban dosya v67.
- Eğitim logu: `docs/ajan/sonuclar/sx2_tr_b.txt`.

## Ölçümler
**Yerel** (v67'ye göre, taze tohum 9301–9304):
- r: Es +6.1; kayıp tek/çok 1/3; kurtarma 2.
- Gerçek doku: Es +4.1; kayıp 2/1.
- Uç durumlarda yeni sıfır yok; case15 2819.

**Platform:** beklenti 0.5 × Es(r) ≈ +3, gerçekleşen +3.8.

## Risk ve sonraki adım
- Yerel tek tepe kayıplarının (R_hi_thi, P_dark ×2) hepsi taramanın başındaki sahte tümsekte erken durmadan geliyor. Durulan en iyi nokta indeks 32–50 arası.
- Önerilen koruma: `sgate2`'yi yalnızca `self.best_index >= 100` iken çalıştırmak. 460 tetiklenmede tek tepe kayıplarının hepsini kaldırıyor, kazancın yaklaşık yarısını götürüyor.
  - Taze tohumda doğrulanmadı.
- Sayaçlı eşi `solution_v79_sx2_sayac20_SONDA.py` = 2357.7 → v77 − v79 = 19.5 (v67 − v78 ile aynı): **public'te vaka çevirmesi yok, +3.8 saf verim** (yerel Es(r)'nin 0.62'si).
