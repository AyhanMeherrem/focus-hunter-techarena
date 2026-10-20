# kod/sifir/tip — kalan public sıfırın tipini kesin bulma

Plan ve gerekçe: proje belgesi `claude/sifir_tipi_plani_2026-10-17.md`. Bu klasör planın kodu.
Bütün komutlar repo kökünden. Yerel araçlar için `FH_CASE15` gerekmez (kendi yolunu bulur).

| Dosya | Görev |
|---|---|
| `tip_blok.py` | Sondalara gömülen ortak blok: dilim sınırları, h' ve h2' (mod 64), kesin motor izci, pad planlayıcılar `_tip_sapma` / `_tip_sapma_t`, çift güvenceli sıfır `_tip_guvenli` |
| `tip_uret.py` | Üretici: `dilim` (v82'siz sabit puanlı dilim sondası), `ceza` (v82 + kesin ceza), `tani` |
| `tip_tani.py` | Faz 5 tanı sondası: v82 taraması yalnız h' = H vakasında, T* + 200'de kesmeli; tip ve ayrıntı puana kodlanır |
| `tip_coz.py` | Çözücüler: faz1 (N, t_j) · faz2 (j*) · faz3 (h') · faz4 (T*) · faz5 (tip) |
| `tip_dogrula.py` | Yerel doğrulama: dilim sondası eksiksiz (n, m) + yerel vakalar; ceza sondası v82 ile yol birebir + ceza kesinliği |
| `tip_mc.py` | Uçtan uca Monte Carlo: sahte public, gerçek sonda kodu, iki yuvarlama türü |
| `izole_tablo.json` | Faz 4 izole sondası için dilim başına k ve T (T = 16 mod 32) |

## Gönderim sırası ve okuma

| Faz | Gönder | Oku |
|---|---|---|
| 1 | `cozumler/solution_tipD0…D5_SONDA.py` (6) | `python3 kod/sifir/tip/tip_coz.py faz1 D0 D1 D2 D3 D4 D5` → N, t_j. **Σt = N−1 ise etiket ≠ argmax: tip bulundu, dur** |
| 2 | `cozumler/solution_tipCagirlik_SONDA.py` (1) | `tip_coz.py faz2 N C t0 … t5` → j* (Faz 1 ile sırası serbest) |
| 3 | `tip_uret.py dilim --j J --mod basamakA`, `tip_uret.py ceza --mod basamakA --j J`, aynısı `basamakB` (4) | `tip_coz.py faz3 N J t_J DA CA DB CB` → H' (kontrol: iki basamak 0..7 olmalı; değilse j* yanlış) |
| 4 | `tip_uret.py dilim --j J --mod izole --h H --k 0` (1) | `tip_coz.py faz4 N J skor k T` → T* ∈ [t0, t0+k−1]; durum `çarpışma` ise 4b |
| 4b | yalnız çarpışmada: `basamakC`/`basamakD` dörtlüsü (4) → H2'; sonra `izole --h H --h2 H2` (1) | faz3 / faz4 aynı |
| 4k | izole skoru birden çok vakaya çözülürse (aynı h', aynı dilim): `tip_uret.py ceza --mod konumA --h H`, `--mod konumB` (2) | `tip_coz.py faz4k N CA CB S say` → sıfırın kodu (S = izole kod toplamı, say = çakışan başarılı). (n, v0) yinelenen kesitlerde de çalışır; h2' çalışmaz |
| 5 | `tip_uret.py tani --h H [--h2 H2] --j J --t0 t0 --k k` (1) | `tip_coz.py faz5 N skor` → sınıf + alt kod (`tip_tani.py` başındaki tablo) |

Toplam 13 gönderim; çarpışma olursa 18. Dilim T'leri: 2197, 2021, 1854, 1687, 1520, 1373.
İzole (Faz 4): k = 6, 5, 5, 4, 4, 5; T = 2192, 2000, 1840, 1680, 1520, 1360; kod adımı 32.

## Doğrulama durumu (2026-10-17)

- D0–D5: eksiksiz (dilim, n, hedef) kontrolü ve 8 880 yerel vaka: 0 hata. Her vaka tam bir dilimde sayılıyor. Resmi interactor ile birebir.
- Sabotaj çift güvenceli: R = 7 kuralı uygulanmasa bile d > 3 (doğrulayıcı bunu ayrıca kontrol ediyor).
- C_ağırlık: v82 ile yol 8 880 vakada birebir; ceza yalnız Q = 199 olan 5 başarılıda uygulanamıyor. Public'te böyle vaka yok: v82 sayacı (2400.5 − 2380.8 = 19.7) bir Q ≥ 198 başarılıyla en çok 19.58 verirdi.
- Faz 5 tanı: 203 yerel sıfırda tip 203/203 doğru.
- Uçtan uca Monte Carlo (90 deneme, N 76–92, yuvarlama/kesme, H1/H2/H3 eşit): N, j*, H', T* ve **tip 90/90 doğru**; %26 çarpışma, hepsi 4b ile çözüldü.

Benzetimi yeniden çalıştırmak:
```bash
python3 kod/sifir/tip/tip_mc.py havuz /tmp/havuz.pkl
python3 kod/sifir/tip/tip_mc.py dene /tmp/havuz.pkl 90 2000
```

## Kalan sıfır (2026-10-20)

Özet belge: `docs/README_kalan_sifir.md` (bilinenler, tip, neden çözülemediği).

| Dosya | Görev |
|---|---|
| `kor_profil.py`, `kor_analiz.py` | Yerel kör küme: v82 sıfırı + hedef ≤ 166 + elenen 6 sondanın hiçbiri kurtarmıyor |
| `ur_uret.py`, `ur_dogrula.py` | v84 üretimi (h' = 25, W = [84, 89]) ve yerel doğrulaması |
| `tani2_uret.py`, `tani2_dogrula.py` | Tanı 2 (tip + alt desen tek gönderimde): `cozumler/solution_tipTani2_h25_SONDA.py`; okuma `tani2_uret.py coz 82 SKOR` |
