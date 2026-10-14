# v58_F2b: erken durma (Z1/S2 sigortası altında) + rafine ince ayarı

Dosya: `solution_v58_F2b_agresif.py` (sha 669bcdefa427a342, 55 884 satır).
Taban: v54 S2 (`v54s2_z1_modelbandi`, platform 2313). Temel alınan dosya S2'nin README'sine göre yazılmış bir kopya (`solution_v57_S2.py`): V53a + Z1 modeli 0.5–0.9 bandında sınırlı pencere (≤100 konum, ≤ best+185, her best için bir kez). Yerelde S2 README'sindeki sayıları tutturuyor ama gerçek dosyayla birebir aynı değil. Aşağıdaki değişiklikler gerçek S2 dosyasına birebir uygulanabilir.

## Fikir
Başarılı vakalarda en büyük kayıp kalemi aşım. Tepe geçildikten sonra fazladan gidilen her konum skordan üç kez düşüyor (aşım + gidiş + dönüş); S2'de gerçek dokulu kütüphanelerde vaka başına ≈ 3·36 ≈ 100 puan.

v44'ün erken durma topluluğu (gbm_astop, üç modelin uzlaşması) şimdiye kadar çok temkinli çalıştırıldı (TA 0.9). Erken durma platformda üç kez ≈ 1 vaka kaybettirmişti (v42a, v42b, v43b). Ama o sürümlerde Z1/S2 kurtarma pencereleri yoktu. Şimdi erken durma isteği de Z1 kapısından geçiyor; uzak tepe ihtimali varsa sınırlı pencere açılıyor.

F2b, erken durmayı yalnızca baskın ve net tepelerde gevşetiyor. Bu tepelerde log-baskınlık ≥ 1.2 olmalı, yani best tabanın ≈ 2.3 katından yüksek.

## Değişiklikler (S2'ye göre, 8 satır)
1. **Erken durma** (`_hook0`):
   - TA 0.9 → **0.6**;
   - baskınlık koruması `f[5] >= 0.4` → **`f[5] >= 1.2`**.
2. **P-kapısı eşiği** 0.0007 → **0.0008**: plan budaması ve okuma sırasındaki iki dinamik kontrol (4 satır).
3. **Rafine yarıçapı** (best adayı): `2*base_step` → **`base_step + 2`**.
4. **Baskınlık budaması marjı** `0.01·h` → **`0.005·h`**.

2–4 tek başına `solution_v58_F1_rafine.py` dosyasıdır. Taze tohumda 0 kayıp, gerçek dokulu verim +2.0.

## Yerel sonuçlar (S2'ye göre)

**Okuma kılavuzu:**
- **Es:** iki sürümün de başarılı olduğu tek tepe vakalarında puan farkı (verim).
- **kayıp:** S2'nin başarılı, F2b'nin sıfır olduğu vaka. Parantez içi: tek tepe / çok tepe.
- Gerçek dokulu kütüphaneler: t, p, s, g, h.

| Kütüphane | dev 101–109: Es / kayıp / kurtarma | taze 801–803: Es / kayıp / kurtarma |
|---|---|---|
| t | +16.2 / 10 (1/9) / 0 | +14.6 / 5 (0/5) / 0 |
| p | +13.0 / 3 (3/0) / 0 | +12.4 / 0 / 0 |
| s | +21.2 / 1 (1/0) / 0 | +23.3 / 3 (1/2) / 0 |
| g (hepsi çok tepe) | — / 9 (0/9) / 1 | — / 5 (0/5) / 0 |
| h (lib8, platform imzası) | +4.2 / 8 (8/0) / 1 | +4.8 / 0 / 0 |
| **gerçek dokulu toplam** | **+14.65 / 31 (13/18) / 2** | **+14.07 / 13 (1/12) / 0** |

Diğer göstergeler (gerçek dokulu toplam, dev):
- aşım O: 36.1 → 32.2
- okuma Q: 64.6 → 62.3
- dönüş R: değişmiyor
- tüm 8 kütüphane: dev Es +19.4, taze +19.6

Kontroller:
- case15 2819 (S2 ile aynı);
- 135 uç durumda yeni sıfır yok, toplam +2186;
- geçersiz indeks 0, en fazla 199 okuma;
- en yavaş vaka 0.24 s (`ev.py`).

## Riskler
- **Kayıpların çoğu çok tepeli ailelerde** (t'nin ikinci tepe aileleri, g): asıl tepenin yakınında daha yüksek ikinci tepe varken erken durma birinci tepede kalıyor.
- **lib8 (h):** dev'de 8 tek tepe kaybı, taze tohumda 0. Bu, platformda erken durmayı cezalandıran rejim; sonuç tohuma duyarlı.
- **Taşınma oranı:** durma sonrası verim değişikliklerinin platforma taşınma oranı geçmişte 0.2–1.4 arasında değişti.

## Platform okuma tablosu (S2 = 2313'e göre, N ≈ 100, bir vaka ≈ ±25)

| Sonuç | Yorum | Sonraki adım |
|---|---|---|
| ≥ +8 | Erken durma public'te vaka kaybettirmeden verim veriyor. | Daha agresif: TA 0.5, baskınlık 0.8. |
| −5 … +8 | Verim kısmen taşınıyor ya da çok tepeli bir vaka gitti. | `solution_v58_F2_erkendurma.py` (baskınlık 1.6, daha az kayıp) ve `solution_v58_F1_rafine.py` ayrıştırmak için. |
| ≤ −15 | Public'te erken durma bir vaka kaybettiriyor (eski imza). | Erken durma ekseni kapanır; yalnızca F1 kalır. |

## Kardeş dosyalar
- `solution_v58_F1_rafine.py`: yalnızca 2–4 (güvenli). Taze: Es +2.0, 0 kayıp.
- `solution_v58_F2_erkendurma.py`: F1 + TA 0.6, baskınlık ≥ 1.6 (daha temkinli). Taze: Es +9.8, 8 kayıp (hepsi çok tepe).

## Araçlar
`8_ajan_deneyleri/kod/`:
- `ev.py`: önbellekli, eşleştirilmiş değerlendirme;
- `evx.py`: gerçek dokulu EV;
- `var.py`: metin yaması ile varyant üretimi;
- `kontrol.py`: case15 + uç durumlar.

Günlük: `8_ajan_deneyleri/GUNLUK.md` D23–D24.
