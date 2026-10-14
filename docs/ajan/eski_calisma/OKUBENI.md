# Focus Hunter (Huawei Tech Arena 2026, Light Chaser) – dizin rehberi

Son düzenleme: 11 Ekim 2026. Düzenleme öncesi klasörün tamamı `_YEDEK_2026-10-11_duzenleme_oncesi.tar.gz` içinde; bir şey kaybolduysa oradan çıkarın.

## Hızlı başlangıç

- **Platforma yüklenecek dosya:** `1_gonderim/solution_v43a_rafinekapisi.py` (platform 2244.0, şu anki en iyi).
- **Sıradaki aday:** `1_gonderim/solution_v44_lib8topluluk.py` (gönderilmedi).
- **En yeni aday (12 Ekim):** `1_gonderim/solution_v45_fgate_pgate.py` = v44 + F-kapısı (dolgu atlama modeli) + P-kapısı (rafine nokta budama modeli). Kökteki `Lc6tNctpREOHRavlmVQk.txt` ile aynı dosya, sadece .py olarak kaydedildi. Platform sonucu bilinmiyor.
- **Bütün platform sonuçları tek tabloda:** `3_dokumanlar/00_platform_sonuclari.md`
- **Yerelde puanlamak için** (kök klasörden):

      python3 2_resmi_kit/interactor.py 2_resmi_kit/usecase -- python3 1_gonderim/solution_v43a_rafinekapisi.py

  case15 için beklenen sonuç 2819.

## Klasörler

| Klasör | İçerik | Dokunma kuralı |
|---|---|---|
| `1_gonderim/` | En iyi çözüm (v43a) ve sıradaki aday (v44). Her biri tek başına çalışan, platforma yüklenebilir dosya. | Yeni en iyi çıkınca eskisini `4_cozumler/` altına taşıyın. |
| `2_resmi_kit/` | Huawei starter kit'i, değiştirilmedi: yerel hakem (`interactor.py`), 4 dilde şablon, tek gerçek örnek `usecase/case15.txt`. | Değiştirmeyin. |
| `3_dokumanlar/` | Proje belgeleri, okuma sırasına göre numaralı. | |
| `4_cozumler/` | Geçmiş bütün çözüm sürümleri, dönemlere göre. Her dosyadan tek kopya var. | Arşiv; düzenlemeyin. |
| `5_kod/` | Güncel (v42–v44) araştırma boru hattı. Çalışır durumda. | Yeni deneyler buraya. |
| `6_arsiv/` | v2–v41 döneminin deney scriptleri ve sonuç JSON'ları. | Sadece referans (aşağıya bakın). |
| `7_veri/` | Sentetik eğrilerden toplanmış eğitim kayıtları ve kalibrasyon matrisleri. Gerçek veri yok. | |

### 3_dokumanlar/

| Dosya | Ne anlatıyor |
|---|---|
| `00_platform_sonuclari.md` | v2'den v44'e her gönderimin platform puanı, tek tablo |
| `01_analiz_gunlugu_v2-v41.md` | Ana çalışma günlüğü (eski adı `focus_hunter_analiz.md`); en yeni bölüm en üstte |
| `02_dokumantasyon_v42-v44.md` | v42–v44'te eklenen her şey, denenip bırakılanlar |
| `03_ablasyon_raporu_v42-v44.md` | Hangi bileşen kaç puan getiriyor |
| `04_readme_v42.md`, `05_readme_v44.md` | O sürümlerin kısa kullanım notları |

Belgelerde geçen eski yollar: `focus_hunter_kod/` → `5_kod/` (güncel scriptler) ya da `6_arsiv/kod/` (eskiler); `focus_hunter_cozumler/` → `4_cozumler/` ve `1_gonderim/`; `focus_hunter_veri/` → `7_veri/`; `TechArena_France_2026_Optical_Starter_Kit/` → `2_resmi_kit/`.

### 4_cozumler/

| Alt klasör | Dönem | Platform aralığı |
|---|---|---|
| `a_v02-v09_ilk_taramalar/` | El yapımı tarama, ufuk/σ ayarları | 1271–1514 |
| `b_v20-v30_kural_motoru/` | Sağlam taban, korumalar, çıkış ve ufuk sondaları | 2036–2111 |
| `c_v31-v37_ogrenilmis_algi/` | GBM veto + erken durma, istifleme, zarf | 2170–2218.5 |
| `d_v38-v41_avantaj_modeli/` | Karşı-olgusal avantaj modeli, DAgger, veto budama | 2197–2243 |
| `e_v42-v44_son_nesil/` | Avantajlı erken durma denemeleri (v43a ve v44 `1_gonderim/`'de) | 2190–2213 |
| `f_ablasyon_v44/` | A1–A7: v44'ten tek parça çıkarılmış deney varyantları; gönderim için değil | — |

v10–v19 dosyaları klasörde hiç yoktu; sonuçları sadece tabloda.

Dosya adı kalıbı: `solution_v<sürüm><harf>_<fikir>_<eşik>.py`. Örnek: `v31a_algi_v40s90` = öğrenilmiş algı, veto eşiği 0.40, durma eşiği 0.90.

### 5_kod/: güncel boru hattı

Bütün komutlar `5_kod/` içinden çalıştırılır. Model eğitimi için `numpy` ve `scikit-learn` gerekir; değerlendirme için sadece `numpy`.

| Grup | Dosyalar | Görev |
|---|---|---|
| Sentetik kütüphaneler | `lib.py` (o), `lib2.py` (r), `lib3.py` (t), `lib4.py` (p), `lib5.py` (s), `lib6.py` (g), `lib7.py` (x), `lib8.py` (h) | Gerçekçi sahte odak eğrileri üretir. Parantezdeki harf, `LIBS=` ortam değişkenindeki kısa adı. lib3–lib6 gerçek case15 dokusunu kullanır. |
| Rejim taraması | `regime.py` | lib8'i doğuran tarama (platform "imzası" taşıyan eğrileri arar) |
| Puanlama, değerlendirme | `fhx.py`, `eval42.py`, `techcheck.py`, `sim.py` | Kesin skor fonksiyonu, eşleştirilmiş karşılaştırma, teknik kontrol (`techcheck` eski `sim.py`'yi kullanıyor) |
| Kaynak üreteçleri | `gen42.py`, `gen44.py`, `build42.py` | v41/v43a kaynağına yama ekleyip yeni aday dosyası üretir |
| Öğretmen etiketleri | `collect42.py`, `collect44.py` | Algoritmayı sentetik eğrilerde oynatıp karar anlarını ve "dur/devam" karşı-olgusal puanlarını kaydeder |
| Eğitim | `train42.py`, `fit42.py`, `fit44.py`, `fit_abl.py`, `spibb.py`, `prune_tree.py` | GBM modellerini eğitir, saf Python'a çevirir, sertifikalı budama ağaçları |
| Eğitilmiş modeller | `modeller/` | `rgate.py` (v43a rafine kapısı), `astop44_no{o,r,x}.py` (v44 topluluğu), `astop_b0.5*.py` (v42 topluluğu), `abl_*.py` (ablasyon) |
| Yol yardımcısı | `yollar.py` | Çözüm dosyalarını ve case15'i yeni klasör yapısında bulur |

Örnek kullanım:

    cd 5_kod
    LIBS=orxtpsgh python3 eval42.py 81 30 ../4_cozumler/d_v38-v41_avantaj_modeli/solution_v41_y2_tl08.py ../1_gonderim/solution_v43a_rafinekapisi.py
    python3 build42.py ...   # ayrıntılar: 3_dokumanlar/04_readme_v42.md
    # build42'ye model yolu verirken: modeller/astop44_noo.py gibi

Bilinen eksik: `05_readme_v44.md`'deki `POLSRC=base43a.py` komutundaki `base43a.py` dosyası hiç yoktu. Yerine `../1_gonderim/solution_v43a_rafinekapisi.py` verin. Eğitim verileri (`d11.npz`, `c51_*.npz`, `p61/62.npz`, yaklaşık 400 MB) klasörde değil; `collect42.py` ve `collect44.py` ile yeniden üretilir.

### 6_arsiv/: eski deneyler (sadece referans)

Bu scriptler v2–v41 döneminde yazıldı. Çoğu, zaten klasörde olmayan dosyalara (`cand/` klasörü, v10–v19 çözümleri, çeşitli `.npz` dosyaları) bağlı; düzenlemeden önce de çalışmıyordu. Gruplara ayrıldıkları için birbirlerini import edemezler. Eski bir deneyi yeniden koşmak gerekirse yedekten düz haliyle çıkarın.

| Alt klasör | İçerik |
|---|---|
| `kod/1_degerlendirme_simulator/` | Eski simülatörler (`sim2`–`sim5`, `regress`), çok ölçütlü değerlendirme (`ev`, `robust*`, `bigeval`, `tri*`) |
| `kod/2_parametre_taramalari/` | `sweep*`, `lever*`, `final15*`; `calistiricilar/` altında tek seferlik `run_*.py` başlatıcıları (sonuçları `sonuclar_json/` altında aynı adla) |
| `kod/3_kalibrasyon_platform_modeli/` | Yerel puanları platform puanına bağlayan modeller (`fit`, `cal6/7`, `hfit*`, `scal*`, `matrix*`, `vote`, `ens*`, `pred7/8`, `oracle`) |
| `kod/4_ogrenilmis_algi_egitimi/` | v31–v41 politika ve model eğitimi (`policy`, `trainp`, `collect*`, `acollect`, `atrain`, `afit*`, `gbmexport`, `pbuild*`) |
| `kod/5_teshis/` | Sıfır vakalarını tek tek inceleyen scriptler (`diag*`, `stopdiag*`, `mono_dbg*`...) |
| `kod/6_kaynak_uretecleri/` | v14–v41 dönemi kaynak üreteçleri (`gen`, `gen2`) |
| `kod/7_eski_modeller_v31-v41/` | O dönemin dışa aktarılmış GBM modelleri (`gbm_*.py`) |
| `sonuclar_json/` | Deney çıktıları, önekine göre: `ev_`, `pred_`, `lever`, `sweep`, `robust`, `final15`, `big_`, `diger` |

### 7_veri/

| Alt klasör | İçerik |
|---|---|
| `egitim_kayitlari/` | `adat_*.npz`: karşı-olgusal karar kayıtları (X = 16 özellik, Y = sonuçlar, fam = aile). `astack_*.npy`: aynı kayıtlar + diğer modellerin çıktıları. `dec*.npz`: eski veto/durma verisi. Dosya adındaki sayı rastgelelik tohumu. |
| `kalibrasyon_matrisleri/` | `tcal`, `tcal2`, `scal_31`: sürüm × aile × vaka puan tabloları |
| `sonuclar/` | `ablation_ev42_81.json`: ablasyon raporunun ham sonuçları |

## Düzenlemede ne yapıldı

- Silinenler (hepsi yedekte duruyor):
  - birebir kopyalar: `focus_hunter_kod/` içindeki 29 çözüm kopyası, `focus_hunter_veri/` içindeki 29 model/JSON kopyası, analiz belgesinin ikinci kopyası, `v34b_istif_st10v2.py`;
  - Mac çöpleri: `__MACOSX/`, `.DS_Store`;
  - Python önbellekleri: `__pycache__`.
- Taşınanlar: her şey yukarıdaki yapıya. Dosya adları değiştirilmedi (belgelerdeki atıflar bozulmasın diye); sadece belgeler numaralandırıldı.
- Kodda yapılan tek değişiklik: `5_kod/` içinde `gen42.py`, `gen44.py`, `regime.py`, `sim.py` ve `lib3.py`'deki sabit dosya yolları, `yollar.py` üzerinden yeni yerleri bulacak şekilde güncellendi. Algoritma mantığına dokunulmadı.
- Doğrulama: `5_kod/` içindeki bütün modüller import ediliyor; `gen42`/`gen44` kaynak üretiyor; `eval42.py` uçtan uca çalışıyor; v43a resmi hakemle case15'te 2819 alıyor (düzenleme öncesiyle aynı).
