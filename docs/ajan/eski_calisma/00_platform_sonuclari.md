# Platform sonuçları (tek tablo)

01–05 numaralı belgelerden derlendi. Kaynağı belirtilmeyen hiçbir sayı eklenmedi. Dosyası `4_cozumler/` ya da `1_gonderim/` altında olan sürümlerin klasörü son sütunda.

| Sürüm | Değişiklik (kısaca) | Platform | Dosya |
|---|---|---|---|
| v2.1 / v2.2 / v2.3 | ilk tarama | 1342.3 | a (yalnızca v2_3) |
| v3 | öğrenilmiş durma | 1270.8 | yok |
| v2.4 | gürültü (σ) farkındalığı | 1376.9 | a |
| v2.5_short | ufuk 96–120 | 1415.7 | a |
| v2.6_h64 | ufuk 64–96 | 1414.8 | a |
| v2.6_h80 | ufuk 80–104 | 1431.3 | a |
| v2.7_near5 | NEAR_TOP 5 | 1429.0 | a |
| v2.7_near2 | NEAR_TOP 2 | 1431.7 | a |
| v2.7_env140 | zarf 140 | 1380.8 | a |
| v4 | sıfırdan tek süpürme | 1343 | a |
| v6 | near2 + fizibilite kurtarması | 1431.7 | a |
| v6c2 | taban modu adımı ×2 | 1514.2 | a |
| v10_cont4 | kanıta orantılı taban adımı | 1476.8 | yok |
| v11_cont4g | + geçilmiş-tepe koruması | 1460.8 | yok |
| v13 | baskın-tepe çıkışı ρ 0.4 | 1578.4 | yok |
| v13_aggressive | ρ 0.5 | 1586.0 | yok |
| v14 | ufuk kapısı 0.5 + zarf kapısı 0.25 | 1568.9 | yok |
| v14_h05e | zarf kapısı 0.5 | 1643.3 | yok |
| v15_01_sampiyon | tekillik + ufuk kapısı + sınır güvenliği | 1810.3 | yok |
| v15_02_agresif | − sınır güvenliği | 1865.2 | yok |
| v17_sampiyon | güvenli tek dönüşlü park | 1944.8 | yok |
| v18_sampiyon | erken tırmanış dolgusu | 1950.3 | yok |
| v19_sampiyon | tekil tepe çıkışı | 1951.5 | yok |
| v20_sampiyon | sağlam taban (%5 yüzdelik) | 2036.4 | b |
| v22_sampiyon | medyan/dropout korumaları, doku kapısı | 2088.6 | b |
| v23_sampiyon | ölü bölge kuralı | 2088.6 | b |
| v24_sampiyon | baskın tepede erken çıkış | 2038.8 | b |
| v25_eb | yalnızca erken tepe çıkışı (teşhis) | 2088.9 | b |
| v26_rho70 | ρ 0.8 → 0.7 | 2111.0 | b |
| v27b_nr60ux60 | ρ 0.6 + ux 0.6 + yükselmede çıkma yok | 2102.6 | b |
| v27a_norise | yalnızca yükselmede çıkma yok | 2111.0 | b |
| v28_ux60 | tekil çıkış derinliği 0.6 | 2109.7 | b |
| v29a_lh140 | ufuk 140–160 | 2049.2 | b |
| v30a_lh70 | ufuk 70 | 2083.8 | b |
| v31a_algi_v40s90 | öğrenilmiş algı: veto 0.4 + erken durma 0.9 | 2170.0 | c |
| v31c_algi_v30s90 | veto 0.3 | 2184.9 | c |
| v33a_algi_v10s90 | veto 0.1 | 2179.4 | c |
| v33b_algi_v15s90 | veto 0.15 | 2196.7 | c |
| v34a_istif_st20 | istifleme, 2. aşama eşiği 0.2 | 2196.3 | c |
| v34b_istif_st10 | 2. aşama eşiği 0.1 | 2218.5 | c |
| v35a_istif_st075 | 2. aşama eşiği 0.075 | 2210.0 | c |
| v36_istif3_st08 | 3. aşama | 2181.9 | c |
| v37a_zarf_te70 | zarf kararı | 2206.4 | c |
| v38a_avantaj_x05 | karşı-olgusal avantaj modeli | 2197.2 | d |
| v38b_avantaj_dagger | + DAgger turu | 2221.1 | d |
| v41_y2_tl08 | katmanlı algı (veto + avantaj kapısı + erken durma) | ≈ 2243.3 | d |
| v42a_temkinli | + avantajlı erken durma (topluluk) + rafine kapısı | 2216.4 | e |
| v42b_dengeli | aynı, tek model | 2190.2 | e |
| **v43a_rafinekapisi** | **v41 + yalnızca rafine kapısı (şu anki en iyi)** | **2244.0** | **1_gonderim** |
| v43b_ufuksonrasi | erken durma yalnızca tepeden ≥90 sonra | 2212.6 | e |
| v44_lib8topluluk | lib8 ile yeniden eğitilmiş topluluk | gönderilmedi | 1_gonderim |

Notlar:
- Belgelerde v43a için 2244.0 yazıyor; takımda 2244.3 olarak da geçiyor. Platformdan kontrol edip buraya doğru değeri yazın.
- v39a/b/c, v29b/c, v32a/b, v35b, v37b ve diğer harfli adayların platform sonucu belgelerde yok (gönderilmemiş ya da kaydedilmemiş).
- Klasör kısaltmaları: a = `4_cozumler/a_v02-v09_ilk_taramalar`, b = `b_v20-v30_kural_motoru`, c = `c_v31-v37_ogrenilmis_algi`, d = `d_v38-v41_avantaj_modeli`, e = `e_v42-v44_son_nesil`. "yok": dosya klasörde hiç yoktu.
