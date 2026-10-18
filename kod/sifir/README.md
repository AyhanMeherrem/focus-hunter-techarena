# kod/sifir — sıfır avı ve sağ kurtarma (SK)

**Özet belge: `docs/README_sifir_vakasi.md`** (bulunan sıfır Z, v80'in neden kaybettiği, bütün ölçümler, durum).
Plan, sonuçlar ve okuma tabloları: `docs/sifir_avi.md`.

Taban dosya v80_tepekimlik şimdilik yalnız `origin/ayhanMeherrem` dalında:
`git show origin/ayhanMeherrem:cozumler/solution_v80_tepekimlik.py > TABAN_v80.py`

| Dosya | Görev |
|---|---|
| `sk_blok.py` | Çözümlere gömülen ortak kod: durma anı özellikleri (`_sk_feats`, 47), tepe bölgesi sol ucu ve marj (`_sk_stop`), parmak izi hücresi (`_sk_hucre`) |
| `sk_hucre.json` | Hücre bölme sınırları: n (8), z1 (8), pt3 (5); eğitim tohumlarındaki başarılı vakaların yüzdelikleri |
| `sk_topla.py` | Eğitim/doğrulama verisi: durma anı özellikleri + etiket (z1 kurtarıyor mu) |
| `sk_egit.py`, `gbm_sk.py`, `sk_u_tablo.json` | Tek boyutlu tetik modeli (zayıf; yalnız eşikli testlerde kullanıldı) |
| `sk_olcum2.py` | Parmak izi ölçüm sondaları z1k-A / z1k-B üretici |
| `sk_karar2.py` | z1k-A/B platform skorlarını çözer, hücreyi ve üretim komutunu basar |
| `sk_uret.py` | Üretim: v80 + sağ kurtarma (sınırlı / bahis / tetik sayacı; `--hucre n,z1,pt3`) |
| `sk_olcum.py`, `sk_karar.py`, `eski/` | Eski tek boyutlu ölçüm (kullanmayın; sondası `eski/solution_v80z1k_olcum_SONDA.py`, gönderilmeyecek) |
| `sk_parmakizi.py` | **Tur 4:** (n, v0) parmak izi: ölçüm sondaları A2/B2, sayaç ve üretim (Z'de z1 yolunun birebir aynısı) |
| `sk_karar3.py` | A2/B2 skorlarından h'yi çözer, sayaç ve üretim komutlarını verir |
| `z_profil.py`, `z_analiz.py` | Yerel benzer profili: v80 durma nedeni + hücre + z1 kurtarması (66 600 vaka); çıktı `docs/sifir_z_profil_cikti.txt` |
