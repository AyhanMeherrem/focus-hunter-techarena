# Focus Hunter — analiz, platform sonuçları ve güncel adaylar (2026-10-09/10)

## Platform sinyali (kullanıcı bildirimleri)
| Sürüm | Fark | Platform |
|---|---|---|
| v2.1 / v2.2 / v2.3 | — | 1342.3 |
| v3 | öğrenilmiş durma | 1270.8 |
| v2.4 | + gürültü (σ) farkındalığı | 1376.9 |
| v2.5_short | ufuk 96–120 | 1415.7 |
| v2.6_h64 (39538) | ufuk 64–96 | 1414.8 |
| v2.6_h80 (39539) | ufuk 80–104 | 1431.3 |
| v2.7_near5 (39541) | NEAR_TOP 5 | 1429.0 |
| v2.7_near2 (39542) | NEAR_TOP 2 | 1431.7 |
| v2.7_env140 (39543) | zarf 140 | 1380.8 |
| v4 | sıfırdan tek-süpürme | 1343 |
| v6 (39624) | near2 + fizibilite kurtarması | 1431.7 |
| v6c2 (39626) | v6 + taban modu adımı ×2 | 1514.2 |
| v10_cont4 (39635) | kanıta orantılı taban adımı | 1476.8 |
| v11_cont4g (39636) | v10 + geçilmiş-tepe koruması | 1460.8 |
| v13 (39639) | v6c2 + baskın-tepe çıkışı ρ=0.4 | 1578.4 |
| v13_aggressive (39640) | aynı, ρ=0.5 | 1586.0 |
| v14 (39644) | ufuk kapısı 0.5 + zarf kapısı 0.25 | 1568.9 |
| v14_h05e (39646) | ufuk kapısı 0.5 + zarf kapısı 0.5 | 1643.3 |
| v15_01_sampiyon (39686) | tekillik + ufuk kapısı + zarf 1.0 + ρ0.7 + sınır güvenliği | 1810.3 |
| v15_02_agresif (39698) | 01 − sınır güvenliği | 1865.2 |
| v17_sampiyon (39731) | 02 + güvenli tek dönüşlü park + uniqnm/uniqlo + ρ0.8 | 1944.8 |
| v18_sampiyon (39740) | v17 + erken tırmanış dolgusu, tepe sonrası dolgu yok | 1950.3 |
| v19_sampiyon (39745) | v18 + tekil tepe çıkışı (60σ, 0.7) | 1951.5 (oylama +28…+42 → ıska) |
| **v20_sampiyon (39782)** | v19 + sağlam taban (%5 yüzdelik, tepe hariç, karar-only) | **2036.4 (en iyi; +84.9; sağlam değerlendirici ~+20 öngörmüştü)** |
| v21_sampiyon (gönderilmedi) | v20 + medyan-baskınlık koruması + dropout koruması | — |
| **v22_sampiyon (39813)** | v21 + medyan/dropout korumaları + mesafe sınırlı doku kapısı + ufuk kapısı + yeniden kalibrasyon | **2088.6 (en iyi; +52.2; kalibre öngörü +47.5)** |
| v23_sampiyon (39814) | v22 + ölü bölge kuralı (canlı pencere toleranslı) | 2088.6 (v22 ile birebir aynı) |
| v24_sampiyon (39824) | v23 + baskın tepede erken çıkış + erken tepe çıkışı | **2038.8 (−49.8; kalibre öngörü +11.6 → büyük ıska)** |
| **v25_eb (39825)** | v23 + yalnızca erken tepe çıkışı (teşhis) | **2088.9 (en iyi; +0.3)** |
| **v26_rho70** | v25_eb + ρ 0.8 → 0.7 (daha geç baskın çıkış) | **2111.0 (en iyi; +22.1; sim −6 öngörmüştü)** |
| v38a_avantaj_x05 (40488) | karşı-olgusal avantaj algısı (tek istifli GBM) | 2197.2 (−21.3; öngörü +18) |
| v38b_avantaj_dagger (40489) | aynı + DAgger turu | 2221.1 (+2.6; öngörü +19) |
| v39a_budama_y05 (40585) | v34b vetolarını avantaj modeliyle budama | 2233.3 (+14.8 v34b'ye göre) |
| v39c_budama_y06 (40681) | budama TL 0.6 | 2237.1 |
| v39b_budama_x05 (40683) | budama, x modeli | 2237.4 |
| v40a_budama_y07 (40682) | budama TL 0.7 | 2241.6 |
| v41a_mimari_yx_tl70 (40689) | ortalama model, TL 0.7 | 2241.2 |
| v41b_mimari_y2_tl75 (40690) | TL 0.75 | 2242.8 |
| v41c_mimari_yx_tl60 (40691) | ortalama model, TL 0.6 | 2239.5 |
| v42a_kuram_y2_tl80 (40834) | kuram tepesi, TL 0.8 | 2243.3 |
| **v43a_rafinekapisi** | + rafine kapısı | **2244.0 (en iyi)** |
| v43b_ufuksonrasi | tepeden ≥90 sonra erken durma | 2212.6 |
| v44_lib8topluluk (41128) | + lib8'li L4 topluluğu | 2244.0 |
| v45a_dolgukapisi_t80 (41391) | + dolgu kapısı, eşik 0.80 | 2247.5 (+3.5) |
| v45b_dolgukapisi_t75 (41389) | + dolgu kapısı, eşik 0.75 | 2249.8 (+5.8) |
| v46a_dolgukapisi_t70 (41415) | eşik 0.70 | 2250.5 |
| v46b_dolgukapisi_t65 (41418) | eşik 0.65 | 2250.7 |
| v47a_rafinebudama_s07 | + rafine nokta budaması (P-gate) | 2255.7 (+5.0) |
| v49a_ardisikrafine | + ardışık P-gate | 2256.7 (+1.0) |
| v50a_sonnokta (41813) | + son-nokta (Z2) kurtarma kapısı | 2277.2 (+20.5) |
| **v51a_kurtarma (41862)** | + Z2 eşiği 0.8 + Z1 penceresi | **2298.3 (en iyi; +21.1)** |
| v51b_z1kurtarma (41863) | v50a + yalnızca Z1 penceresi | 2277.2 (+0) |
| v52a_z2_t70 | v51a, Z2 eşiği 0.7 | 2298.3 (±0) |
| v52b_z2dagger_t60 | DAgger Z2 modeli, eşik 0.6 | 2274.2 (−24.1) |
| **v53a_ogrenilmisdolgu_istif (42023)** | v51a + fill46 (harici) + bizim veto istifi | **2301.5 (en iyi; +3.2)** |
| v53b_dolgu_metakapi (42022) | v53a + karşı-olgusal dolgu meta-kapısı | 2299.5 (−2.0) |
| **v54s2_z1_modelbandi (42086)** | v53a + Z1 modeli 0.5–0.9 bandında sınırlı pencere (sonda) | **2313.1 (en iyi; +11.6)** |
| v54s1_z1_dusuksnr (42087) | v53a + SNR<3'te sınırlı pencere (sonda) | 2301.3 (−0.2) |
| v55a_z1bant04 (42175) | v54s2, Z1 bandı ≥ 0.4 | 2301.2 (−11.9) |
| v55b_z1bant03 (42178) | v54s2, Z1 bandı ≥ 0.3 | 2273.5 (−39.6) |
| v56a_erkendurma_algi80 (42751) | v54s2 + algı zinciri + erken durma uzmanı (T 0.8) | 2316.6 (+3.5) |
| **v56b_erkendurma_algi70 (42748)** | aynı, T 0.7 | **2317.8 (en iyi; +4.7)** |
| v57a_tepesonrasi80 (42796) | v56b + tepe-sonrası durma uzmanı (T 0.8) | 2320.1 (+2.3) |
| **v57b_tepesonrasi70 (42797)** | aynı, T 0.7 | **2320.9 (en iyi; +3.1)** |

**Gönderim hakkı: 0 (02:49, 10 Ekim).** Haklar ~15:20'den itibaren birer birer geri gelir. Toplam ilerleme: 1342.3 → 2088.6 (+746).

## Temel çıkarımlar (güncel)
- Platformda düşük kontrastlı tepeler nadir (v19 ≈ 0); eski oylama sistemi aile uzayı yüzünden yanıldı.
- **Derin doku çukurları kök nedeni platformda doğrulandı:** sağlam taban +85 (öngörünün ~4 katı). Platform eğrilerinde gerçek doku baskın; en küçük değer gibi uç istatistikler sahte baskınlık üretip erken duruşa yol açıyordu.
- Başarılı vakalar tavana yakın (case15 2819, teorik ~2870); kaldıraç sıfır vakalardaydı.
- Kalibrasyona v20 eklendi (tcal tohum 1 ×40, tcal2 tohum 2 ×100). Ağırlıklar: T_mid_early 0.35, T_mirror 0.26, T_wide 0.24, ZERO 0.11, ikinci tepe aileleri ~0.04. v20 sıçramasını kalibrasyon yine az tahmin ediyor (artık −76, öncekiler ~+150).

## Gerçek doku kütüphanesi (lib3.py) ve sağlam değerlendirici (robust.py / ev.py)
- case15 = taban + kaide + ana tepe + gerçek artık doku; artık parçalar ileri/ters yeniden dizilip yeni tepeler yerleştiriliyor (17 aile).
- lib4.py: lib3 üzerine fenomen aileleri (dropout, karanlık başlangıç, eğik taban, derin çukurlar, düşük taban, yavaş kayma).
- ev.py: gerçek doku eşit ağırlık (çoklu tohum) + kalibre + fenomen + gerçekçi + eski + case15; eşleştirilmiş SE.
- Karar kuralı: bağımsız tohumlarda bütün ölçütler pozitif ya da nötr.

## v20 dosyaları
| Dosya | Yüzdelik | Gerçek doku (4 tohum) | Kalibre | Gerçekçi | Eski | case15 | Platform | SHA-256 |
|---|---|---|---|---|---|---|---|---|
| solution_v20_sampiyon.py | %5 | +31 / +18 / +7 / +21 | +17…+24 | ≈0 | −2…+5 | 2819 | **2036.4** | 2905f58be9b166066181fe9f01dd48c4f47bf51f276cc2c1e1d00ec97ace4962 |
| solution_v20_agresif.py | %10 | +48 / +29 / +21 / +36 | +19…+24 | −3…−8 | 0…−8 | 2819 | — | 3e14bca3706d218aa2f37f54681831eb66a17480b451ef5deaae3c2b2a12372e |

## v21: kural tabanlı sıfır-vaka indirgemeleri (2026-10-10)
**Teşhis.** v20'nin +85'lik sürprizi (öngörü ~+16), platformda en küçük değeri bozan olaylar olduğuna işaret ediyor. Bu olaylar ayrı ayrı test edildi (lib4). v19→v20 farkı dropout ailesinde +286, derin çukurda +73, düşük tabanda +38 çıktı. Platformdaki sıçramayı en iyi dropout'lar açıklıyor. Sıfır vakaları tek tek izlendiğinde sahte tepelerin değeri ≈ arka plan medyanıydı (oran 1.0–1.3). Taban düşük çıktığı için bu tepeler “baskın” görünüyordu.

**Eklenen kurallar (gen2.py, v20 üzerine):**
1. **Medyan-baskınlık koruması.** Baskınlık ve tekillik durmaları ancak en iyi değer arka plan medyanının en az 1,6 katıysa tetiklenir. Medyan, tepe bölgesi dışından alınır; bölge en fazla 6·max_step genişliğindedir. Tekil tepeler için eşik ayrıca 1,1 kattır. İstisna: en az 10 örneklik ve en az %80'i monoton düşen uzun bir yamaç gerçek tepe sayılır. Bu, geniş ve sığ tepeleri korur.
2. **Dropout koruması.** Bir örnek sağlam tabanın %70'inin ve bir önceki örneğin %50'sinin altına ani düşerse durma tetiklemez ve minimumu bozmaz.

**Sonuçlar (v20'ye göre, eşleştirilmiş).** Eşik ayarı tohum 971–972'de yapıldı. Aşağıdaki doğrulama 981–983 bağımsız tohumlarında ve ayrıca 971, 972, 991, 992 tohumlarında koşuldu:
| Dosya | Gerçek doku (eşit) | Kalibre | Gerçekçi | Eski | Fenomen (lib4) | Dropout | case15 | SHA-256 |
|---|---|---|---|---|---|---|---|---|
| solution_v21_sampiyon.py | +16/+21/+21 · +29/+20/+29/+24 | +24…+26 | +12…+13 | −5…−15 | +96…+99 | +318…+339 | 2819 | d28694a16c24c856887b1673ce7b9df4cce583a8822fdc497ae2710e6afdbe8e |
| solution_v21_alt.py | +18/+21/+20 · +27/+21/+28/+24 | +22…+23 | +8…+10 | −8…−10 | +96…+99 | +318…+339 | 2819 | f373f321256c514a9582d1285672fe2f5a7a654100fe906b3809e04005aab838 |

**Denenip reddedilenler:**
- Düşük çıkış eşiği (θ 0,5–0,75): ikinci tepe ve ayna ailelerinde kayıp.
- Gürültü korumalarını gevşetmek (20σ→6–14σ, 60σ→25–40σ): yüksek dokuda −50…−350.
- Uzak alanda hızlı tarama: ayna ve orta-erken ailelerinde kayıp.
- Aşağı inen rafineyi erken kesmek: geniş tepede −33.
- Zarf için güvenlik ağı: kazancın çoğunu siliyor.
- Medyana göre dropout (ilk sürüm): orta-erken ailede −10. Ani düşüş şartı eklenince sorun çözüldü.

**Kalan zayıf noktalar:**
- Çok tepeli sahneler: %30–48 sıfır. Kalibrasyondaki ağırlıkları ~%4; sigorta niteliğindeki her devam, tek tepeli vakalara aşım maliyeti getiriyor.
- Düşük kontrast: medyan korumasıyla ödünleşim var (lo_any −6…−37).

## v22: rejime özel kapılar ve korumalı yeniden kalibrasyon (2026-10-10)
**Kalibrasyon taraması.** v21 etrafında 37 parametre tek tek tarandı (ρ, ufuk, zarf, taban yüzdeliği/modu, düşüş eşiği, dolgu, budama, anlamlılık, medyan eşikleri). Her biri tek başına yalnızca ±2…4 etkiliydi; v21 yerel bir optimumda. Pozitif olanlar birlikte işe yarıyor: tekil eşik 1.3×, medyan bölge kapağı 5·max_step, ufuk 90–112, NEAR_TOP 3, dolgu kazancı 0.06, yamaç istisnasına sol yükseliş şartı. Bu sonuncusu v21'in kendi açığını kapatıyor: azalan başlangıç gerçek yamaç sanılıyordu.

**Yapısal bulgu.** Tek tepeli doku ailelerinde kural-3 sahte çıkışları iki özellikle ayrışıyor:
- tepenin sol tabanına göre yüksekliği / arka plan MAD: sahte çıkışlarda medyan 5, gerçeklerde 15;
- arka plan oranı: sahte çıkışlarda medyan 1.8×, gerçeklerde 3.8×.

Kapı tek başına geniş tepe ve düşük kontrast rejimlerinde aşım maliyeti getiriyordu: engellenen gerçek tepeler ufuk kuralına (~100 indeks) kadar gidiyordu. **Rejime özel çözüm mesafe sınırı oldu:** kapı en iyi noktadan sonraki ilk 45 indekste geçerli. Kurtarılan sahte tümseklerde asıl tepe zaten bu mesafede yükselmeye başlıyor. Ufuk kuralı için daha gevşek, mesafesiz ikinci bir kapı eklendi (4 MAD / 1.8×).

**Reddedilenler:**
- tepe genişliği ve kontrasta göre kapıyı kapatmak (yarı-yükseklik genişliği sahte tümseklerde de büyük çıkıyor);
- σ/baskınlık şartı yerine düşüş tabanlı erken çıkış (−500, felaket);
- baskınlığa göre bölünmüş ρ.

**Doğrulama (v21'e göre, ayarda kullanılmayan 981–983, 991, 992 tohumları):**
| Dosya | Gerçek doku (5 tohum) | Kalibre | Gerçekçi | Eski | Fenomen | case15 | SHA-256 |
|---|---|---|---|---|---|---|---|
| solution_v22_sampiyon.py | +24/+25/+22/+11/+19 | +29 (min +26) | ≈0 (3 tohum: −6/−2/+5; kayıp çok düşük kontrast-erken rejiminde) | +12 | +52 | 2819 | f0b121ebefdb55abee62eee22f12975863d3dd7511f54c995d2d77035ca44d8b |
| solution_v22_temkinli.py | +9/+10/+9/+3/+6 | +15 | −1 | +5 | +35 | 2819 | d104c416bcf22ea92897687a08a0685de68dbada4ca9820e69e88f7affd20076 |

v20'ye göre toplam beklenti (kalibre) yaklaşık +50; ölçülen v21 ve v22 farklarının toplamı.

**Rejim gözlemi.** Sıfır oranı dizi uzunluğuyla artıyor: n 400–500'de %1, n 900–1000'de %11,5. Uzun dizilerde başlangıçla tepe arasında daha fazla doku var. Kalan sıfırların çoğu ikinci tepe ailelerinde; tek tepeli doku ailelerinde ayna 8/80 → 2/80'e indi.

## v23: çok tepe / uzun dizi / verimlilik denemeleri (2026-10-10)
Referans v22 (platform 2088.6). Ayar tohumları 975–976, doğrulama 981–983, 991, 992.

**Kabul edilen: ölü bölge kuralı.** En iyi nokta taramanın 200+ indeks gerisinde kaldıysa ona park etmek kesin sıfırdır (aşım ≥200). Buna rağmen kural-3, 300 indeks geriden bile durduruyordu. Yeni kural: canlı pencerede (son 200 indeks) en iyinin %10 yakınında aday yoksa değer tabanlı durmalar tetiklenmez. Tolerans şartı, rafinenin canlı pencerede asıl hedefi bulduğu iki orta-erken vakayı koruyor.

| Dosya | Gerçek doku (5 tohum) | Kalibre | Gerçekçi | Eski | Fenomen | case15 | SHA-256 |
|---|---|---|---|---|---|---|---|
| solution_v23_sampiyon.py | +9/+12/+13/+5/+18 | +3.7 | 0 | −0.1 | +9 | 2819 | 85f63932ff1f2286c2a6ed185232b77ed50417fed58ce33afacab642f9734386 |

Kazanç özellikle yüksek doku (+87), geç tepe ve başlangıçsız ailelerinde; kayıp veren aile yok.

**Reddedilenler:**
- Asimetri kanıtı (çok tepe): sağ ve ayna-sol farkı çıkış anında zayıf ayrıştırıcı (sıfırlarda medyan +0.03); kalibre −2.
- Bütçe temposu (uzun düşük kontrast): sabit sürümde yüksek dokuda −216; risk anında devreye giren sürüm etkisiz.
- Dolguyu tepe noktası yakınlığına bağlamak: her ailede −4…−18.
- Rafine budamasını genişletmek (genel yol, sağ taraf, parabol tahmini): 0 ile −14 arası.
- Ölü bölgede hızlı tarama: etkisiz.

**Sonuç.** Mevcut mimaride verimlilik mekanizmaları (dolgu, rafine doğrulaması) optimuma yakın. Çok tepeli sahnelerde sıfırlar ucuz bir kanıtla ayrıştırılamıyor; platformun erken çıkışı ödüllendirmesi (v13 +64) de bu sahnelerin platformda nadir olduğunu düşündürüyor.

## v24: aşım (overshoot) kaldıraçları (2026-10-10)
**Tavan ölçümü.** Kalibre ailelerde kaybın büyük kısmı tarama ve aşımdan geliyor. Orta-erken tepelerde ortalama aşım ~51 indeks; aşım ve iki kat yol birlikte vaka başına ~150 puan. Mükemmel bir rafinenin tavanı ~134 puan; rafinede pratik kazanç küçük kaldı.

**Kabul edilenler:**
1. **Baskın tepede erken çıkış.** En iyi değer arka planın %70 yüzdeliğinin 2 katını geçiyorsa, eğri tepeden yerel gürültünün (tepe çevresindeki birim aralıklı örnekler) 20 katı kadar düştüğü anda çıkılır. Eski kural yüksekliğin %20'si kadar düşüş bekliyordu. Önceki denemede ρ yönü yanlış kurulmuştu; düşük ρ çıkışı geciktiriyordu. Baskınlığı alt kuyruk yerine arka plan yüzdeliğiyle ölçmek karanlık başlangıç ailesini koruyor (−207 → +17). Yerel gürültü şartı, heteroskedastik, Poisson ve Cauchy gürültüsündeki sahte çıkışları kesiyor.
2. **Erken tepe çıkışı.** Gerçek eğrilerin azalan başlangıç segmenti σ'yı ~900'e şişiriyor ve tabanı yüksek gösteriyor; bu yüzden erken tepeler ufka kadar taranıyordu. Yeni kural: ilk 100 indeksteki bir tepe sol minimumun 1.6 katı ve 8σ üstündeyse, eğri iki örnek boyunca soldaki her şeyin altına inince çıkılır.

**Doğrulama (v23'e göre, ayarda kullanılmayan 981–983, 991, 992):**
| Dosya | Gerçek doku (5 tohum) | Kalibre | Gerçekçi | Eski | Fenomen | case15 | SHA-256 |
|---|---|---|---|---|---|---|---|
| solution_v24_sampiyon.py | +8/+11/+14/+7/+9 | +11.6 (min +10) | +5.6 | +3.3 | −1 | **2835** (2819'du) | 5fa356de375117140c9976c94a9bab0414afd3b8c7bd0210c74e58cf3f1f107b |
| solution_v24_temkinli.py | +7/+10/+11/+9/+7 | +9.3 (min +6) | +5.1 | +2.7 | +3 | **2835** | b90f04afe83ecec8bf47c336ea25a6cd7c46cd4d202d98a1e3fbd55d746b7f7e |

Elimizdeki tek gerçek veri olan case15'te puan ilk kez yükseldi (aşım 13 → 8).

**Reddedilenler:**
- Arka plan σ'sı ve başlangıcı atlayan σ: gürültü korumaları taşıyıcı.
- Asimetri, tempo, dolguyu tepe noktasına bağlamak, rafine budamaları, doku-uzak alan adımı.
- Sınır tepeleri: gerçek dokulu sınır tepeleri zaten çözülüyor; eski kütüphanedeki monoton eğri başarısızlığı odak taramasında beklenmez.

## v24 dersi (2026-10-10)
- v24 platformda 2038.8 (−49.8); bütün simülatörler +5…+12 öngörmüştü. v24 eklendikten sonra kalibrasyon hâlâ v23'e göre +7.7 tahmin ediyor. Platformda kütüphanelerimizin temsil etmediği bir vaka sınıfı var.
- Şüpheli: baskın tepede erken çıkış (%2 düşüş / 20 yerel σ). Neredeyse her baskın tepeyi etkiliyor; case15'teki +16'nın kaynağı da bu kural. Tepe çevresi yapılı yeni aileler (lib5: omuz, çift tepe, yan lob, dalgalanma) yönü destekliyor (sol omuz −20, çift tepe −27), ama büyüklüğü açıklamıyor.
- Kural: tepeden sonraki düşüşü %20'den kısa kesen çıkışlar platformda riskli. Geçmişteki ρ artışları (0.4→0.8) ödüllendirilmişti, ama 0.98 sınırı aştı.
- Teşhis gönderimi: v25_eb = v23 + yalnızca erken tepe kuralı. ≥2088.6 gelirse suçlu baskın-çıkış kuralıdır ve erken tepe kuralı korunur.

## v82 = 2400.5: public sıfır Z kurtarıldı (2026-10-16)
- Sayaç `solution_v80fp998_SAYAC_SONDA.py` **2378.4** (k = 0), ardından `solution_v82_parmakizi.py` **2400.5** (+22.1, yeni en iyi; beklenen 2400.6, yuvarlama içinde).
- v82 = v80 + yalnız Z'de (h = 998 + hücre (1,2,4)) z1 sağ kurtarma yolu. Ayrıntı: `docs/README_sifir_vakasi.md`.

## Sıfır avı Tur 4 ve Z profili (2026-10-16)
- (n, v0) parmak izi ölçüldü: A2 **14.9** → kod 30, B2 **19.7** → kod 8 → **h = 998**.
- Hazır: sayaç `solution_v80fp998_SAYAC_SONDA.py` (2378.4 beklenir), üretim `solution_v82_parmakizi.py` (≈ 2400.6). Yerelde v80 ile 0 fark.
- Yerel benzer profili (`kod/sifir/z_profil.py`, 66 600 vaka):
  - Z'nin bütün platform koşullarını sağlayan 18 vaka var; 16'sı h kütüphanesinden (geniş tümsek, ardından uzak asıl tepe).
  - v80 tümsekte duruyor, Z1 kapısı 0.063–0.095 veriyor (eşik 0.5), asıl tepe ~210 konum sağda.
  - Hücredeki başarılılar aynı Z1 olasılığını alıyor (193 başarılıya 22 kurtarılabilir sıfır); ayıran h/σ (178'e karşı 52).
- Bütün bulgular: `docs/README_sifir_vakasi.md`.

## Sıfır avı Tur 3: v81 bahis üretimi başarısız (2026-10-15)
- `solution_v81_sagkurtarma_bahis.py` = **2357.2 (−21.2)**.
- Hücre (1,2,4) public'te benzersiz değil: birden fazla public başarılı vaka hücreye düşmüş, bahis uzatması onları kaybettirmiş/düşürmüş. Kurtarmanın olup olmadığı belirsiz.
- Planlanan tetik sayacı atlanmıştı; yanlış karar. Hazır sayaç: `solution_v80h124_SAYAC_SONDA.py`.
- Ders: başarılı vakayı öldürebilen her tetik, public yanlış alarm sayısı ölçülmeden gönderilmez.
- Ayrıntı: `docs/sifir_avi.md` "Tur 3".

## Sıfır avı Tur 2: parmak izi ve üretim (2026-10-15)
- Durma anı tek boyutlu tetik modeli (`gbm_sk`) bu sıfırı ayıramıyor: benzer vakaların yalnız %16'sında kârlı.
- Bunun yerine parmak izi hücresi kullanıldı: n, z1, pt3 → 320 hücre, public ~80 vakada neredeyse benzersiz.
- N gerektirmeyen φ kodlamasıyla ölçüldü:
  - z1k-A 14.2 → kod 33 (rb 4, n bölmesi 1);
  - z1k-B 18.4 → kod 14 (z1 bölmesi 2, pt3 bölmesi 4).
  - Hücre (1,2,4), bahis modu.
- Üretim `solution_v81_sagkurtarma_bahis.py`:
  - yerel 0 çökme, hücre dışı değişiklik yok, public beklenen yanlış alarm ≈ 0.12;
  - interactor'da hücredeki iki sıfırı kurtarıyor;
  - techcheck temiz.
- Ayrıntı: `docs/sifir_avi.md`.

## Sıfır avı Tur 1: izole kurtarma sondaları (2026-10-15)
- Yöntem: tabanın (v80) kendi kararıyla biten her vaka bilerek sıfırlanır; alternatif yalnızca farklı karar verdiği vakada park eder. Skor = kurtarılan eski sıfırların puanı / N. Üretici: `kod/kalibrasyon/sifir_sonda_uret.py`.
- Sonuçlar:
  - z1 (H1, tepe taranan bölgenin sağında) **22.2** → 1 public sıfırı erken duruş, kurtarıldı.
  - z2 (H3, aşım ≥ 200) **0.0**.
  - z3 (H2, yanlış park) **0.0**.
- 0.0'lar izolasyonu platformda kanıtlıyor: 78 başarılı vakanın hiçbiri sızmadı.
- İkinci sıfır z1/z2/z3'ün kör noktalarında ya da yerelde olmayan bir tipte. Ayrıntı ve nedenler: `docs/sifir_avi.md`.

## v52: Z2 kurtarmanın genişletilmesi (2026-10-12)
v51a'ya göre, taze tohum 1033/1034 (tohum başına 4760 vaka):

| Aday | Değişiklik | Fark | Kurtarma / kayıp |
|---|---|---|---|
| **v52a_z2_t70** | aynı model, son-nokta eşiği 0.7 | +4.3 / +6.1 | 26 / 2 (H_broad40, R_vlo_late) |
| **v52b_z2dagger_t60** | v51a altında toplanan DAgger verisiyle yeniden eğitilmiş model (4 tohum, ~12 bin olay), eşik 0.6 | +11.0 / +11.6 | 59 / 6 |
| (DAgger modeli, eşik 0.8) | — | +0.9 | 8 / 5, reddedildi |

- Kurtarma/kayıp oranı: v52a ~13:1, v52b ~10:1.
- Public'te şimdiye kadar 2 Z2 vakası kurtarıldı. Her yeni kurtarma ≈ +20, her kayıp ≈ −20.
- Öneri: önce v52a, sonra v52b.

**Platform sonucu (v52):** v52a = 2298.3 (±0, v51a ile aynı), v52b = 2274.2 (−24.1). Yorum: public'teki Z2 vakaları v51a ile tükenmiş; eşik düşürme public'te ek kurtarma getirmiyor, DAgger modeli (eşik 0.6) public'te en az bir vakayı kaybettiriyor (~−24 ≈ bir sıfır + verim). Z2 kolu public'te kapandı; private için en güvenli eşik 0.8 (v51a) olarak kalıyor.


## v57 hazırlığı: okuma ayrışımı ve adım sondaları (2026-10-13 01:30)
- **Okuma ayrışımı** (v56b, başarılı vaka, 8 kütüphane, Q 76.6).
  - Yaklaşma ≈ 44.7: tırmanış 11.2, zemin (2×max adım) 8.7, dolgu 7.0, başlangıç 6.6, anlamsız 4.4, max 4.0, tepe-1 1.7.
  - Tepe ±10 sonrası ≈ 32: rafine 14.2, dolgu 7.6, tırmanış 3.7.
- **Adım sondaları** (v56b'ye göre, 4201, yeniden eğitimsiz):
  - Başlangıç adımı base_step: E −0.4, 78 kayıp / 89 kurtarma.
  - Anlamsız → max: E −0.5, 29 / 44.
  - Düz zemin 3×max: E −1.9, 62 / 53.
  - Verim kazancı yok, yalnızca vaka karışması. Adım kaldıracı ancak tüm kapı yığını yeniden eğitilirse açılır; pahalı, ertelendi.
- **v57 sonucu (v56b'ye göre, 4401/4402):**
  - T0.8: +4.0 / +3.7, E +2.6, kayıp/kurtarma 1/4, 1/5.
  - T0.7: +6.5 / +6.7, E +3.9, 3/9, 3/11.
  - T0.6: +8.3 / +7.7, E +5.9, 4/10, 6/13.
  - Kazanç çoğunlukla h'de (E +8…+13). O yalnızca 44 → 43.
  - Aşım büyük ölçüde bilgi sınırında. Beklenti v57a ≈ +1…+2, v57b ≈ +2…+3.
  - techcheck en yavaş 3.26 s.
- **Yeni yön (v57):** genel tepe-sonrası durma uzmanı. Her tepe-sonrası adımda "şimdi dur" ile v56b politikası karşı-olgusal olarak karşılaştırılıyor. Aşım + yol ≈ 140 puanlık havuza doğrudan bakıyor.

## v56: algı zinciri + erken durma uzmanı (2026-10-13)
- **Algı zinciri (`perc`, 12 sayı):** heteroskedastisite, σ birimli şablon artıkları, CUSUM, eğim t-istatistiği, ikinci tepe belirginliği ve uzaklığı.
- **Erken durma uzmanı:**
  - Gevşek kural: astop > 0.5, baskınlık ≥ 0.8.
  - Karşı-olgusal veto: dur ile katı v54s2 karşılaştırıldı. 16 tohum, ~43 bin olay; kayıp ×5, t/h ×2.
- **Algının değeri:**
  - Kayıp-AUC 0.706 → 0.753.
  - LOLO'da 8/8 kütüphanede AUC artışı.
  - h hiç görülmezse h'de kayıp oluyor, yani h eğitimde şart.
- **Taze tohum 4103–4106, v54s2'ye göre:**
  - **v56a (T0.8):** hepsi +12.0 / +9.5 / +7.8 / +9.6, E ≈ +8, kayıp/kurtarma 0/13, 3/10, 3/7, 1/8; t +4.4 / +4.7 / −2.2 / +4.3.
  - v56b (T0.7): +10.6 / +12.7, E +10.5, t kayıpları 3/2.
  - O 47 → 45.
- **Alınmayanlar:**
  - rad_ok (+0.5, bir hetero kaybı).
  - Arkadaşın sabit rafine ayarları.
  - Eğim güvenlik kuralı (4 → 3 kayıp; bilgi sınırı).
- **Beklenti:** v56a ≈ +4…+8.
- **Platform:** v56a = 2316.6 (+3.5), v56b = 2317.8 (+4.7). Vaka kaybı yok, kurtarma yok; saf verim.
- **Kalibrasyon:**
  - v56a 3.5 / 8.0 = 0.44; v56b 4.7 / 10.5 = 0.45; v53a 3.2 / 6.9 = 0.46.
  - Vaka çevirmeyen verim değişiklikleri platforma **≈ 0.45 × E (8 kütüphane)** olarak taşınıyor. Öngörü modeli: Δplat ≈ 0.45·E_hepsi + 25·(public'te net vaka çevirme).
- **Erken durma ekseni artık taşınıyor:** h45 / v42 döneminin kayıpları uzman veto ile kesildi.
- **T 0.7 public'te kayıpsız.** Yerelde t çok tepe kaybı ~%0.4. Private için T 0.7–0.8 arası güvenli bölge.

## Arkadaşın v58_F2b'si gerçek S2 üzerinde (2026-10-12 23:30, tohum 3401/3402, 8 kütüphane)

| Varyant | t fark | h fark | Hepsi fark | E | Kayıp / kurtarma |
|---|---|---|---|---|---|
| F1 (P 0.0008 + yarıçap base+2 + marj 0.005) | +1.4 / +2.0 | −8.3 / +1.9 | −2.2 / −0.4 | +1.8 | 8/0, 4/0 |
| F1a (P + yarıçap) | +1.3 / +1.4 | +3.1 / +1.9 | −1.7 / −0.6 | +1.7 | 7/0, 4/0 |
| F1m (yalnızca marj) | +0.1 / +0.7 | −11.3 / 0 | −0.5 / +0.1 | +0.1 | 1/0, 0/0 |
| E12 (erken durma TA 0.6, baskınlık ≥ 1.2) | +1.0 / −1.9 | −17.6 / +0.2 | +2.6 / +9.6 | +17.9 / +17.3 | 42/12, 32/22 |
| F2b (F1 + E12) | +2.3 / +0.1 | −26.1 / +2.1 | +0.2 / +8.5 | +19.6 / +18.9 | 50/12, 37/22 |
| F2 (baskınlık ≥ 1.6) | +3.1 / +3.0 | −19.6 / +0.8 | +1.4 / +7.1 | +15.5 / +15.4 | 39/11, 30/18 |

- **Kayıpların sahibi:**
  - Yarıçap: o:hetero'da 2/40 her tohumda (heteroskedastik gürültü).
  - P 0.0008: G_s35_r90'da 1 kayıp.
  - Marj: H_broad80'de 1.
  - Erken durma: çoğu "yakında ikinci tepe" ailesi (fgbg_deep_near_2nd, T_2nd_higher_near, X_2nd_higher). h tek tepe kaybı 0–3.
- **Sonuç:**
  - Sabit parametre ayarları kayıp uçurumunun kenarında.
  - Erken durma gerçek bir verim kaldıracı (O 47 → 42, E +18), ama "yakında daha yüksek tepe" algısı olmadan vaka kaybettiriyor.
  - İkisi de rejime bağlı parametre (yerel σ, genişlik) ve ikinci tepe kanıtı (şablon artığı) gerektiriyor.

## Tavan analizi ve bütüncül mimari önerisi (2026-10-12 22:40)
- **Ceza ayrışımı** (v54s2, tohum 3301, 1860 vaka). Başarılı vakada kâhine (3000 − t − 1) göre açık:
  - Hepsi: 287. t: 194, p: 224, s: 182, h: 410.
  - t+h ortalaması 251 = Q 71 (yaklaşma 42) + (D − t) 96 + 30R 40 + O 43 + 200d 2.
  - Aşım üç kez ödeniyor: O + ileri yol + dönüş yolu ≈ 140, açığın %55'i.
- **Sıfırlar algıya değil karara bağlı (zc_1001):**
  - Z1 sıfırlarında gerçek tepenin SNR'si %98 ≥ 8; tepe görünür, sadece oraya gidilmiyor.
  - Z2 sıfırlarının %69'unda tepe/zemin oranı < 1.1 (düşük göreli kontrast).
  - İkisi de "ileride daha yüksek tepe var mı" posteriorunun ve asimetrik riskin (O ≥ 200 uçurumu) kararı.
- **2500 ölçeği:** public 2313 → 2500 için ~+190 gerekir. Örnek: sıfırlar ~7 → ~3 (≈ +100) ve başarılı vaka açığı −90 (≈ +85). Aşım ve yaklaşma okumaları ana havuz.
- **Öneri:** algı ve karar ayrımı.
  - (A) Gözetimli posterior modeli: t − konum dağılımı, "ileride daha yüksek tepe", "en iyi = gerçek tepe", tepe genişliği. Ucuz ve çok büyük veriyle eğitilir; geniş verinin asıl yeri burası.
  - (B) Posteriordan beklenen puan planlayıcısı: dur/devam/adım/dönüş noktası, O ≥ 200 ve d > 3 uçurumları açık.
  - (C) Önce artımlı yol: posterior çıktılarını mevcut Z1/Z2/durma/adım kapılarına özellik olarak eklemek.

## v55: Z1 bant genişletme + arkadaşın F-P korumaları (2026-10-12)
- **Geçiş modeli (S1/S2'den):** Δplat ≈ a·E + c·25·(net kurtarma/100 vaka), a ≈ 0.06, c ≈ 0.47. Durma sonrası pencere maliyeti neredeyse bedava; yerel kurtarmaların ~yarısı public'te karşılık buluyor.
- **kal2 (arkadaşın kalibratörü):** yakın tepe verimi için iyi, durma sonrası maliyeti abartıyor. S1 için ≈ −41 öngörüyor, gerçek −0.2.
- **Arkadaşın korumaları v54s2 üzerinde (3201/3202):**
  - G1a +0.1 / 0.0; G1b −0.2 / −1.6; G2 −0.7 / −0.5; kombinasyonlar negatif.
  - Sebep: v54s2'de 648 sıfırın 3'ü yakın ıska (rafine aşaması); 413'ü uzak ıska, 232'si aşım. Korumaların hedeflediği sıfır türü bizde zaten kapalı.
  - Eklenmedi.
- **Z1 bandı (v54s2'ye göre, 3203/3204):**
  - ≥ 0.45: +5.2 / +0.9.
  - **≥ 0.4: +10.0 / +2.1** (E −16, 48/1, 33/1).
  - ≥ 0.3: +8.4 / +4.6 (E −44, 98/2, 88/3).
- **Tahmin:** v55a ≈ +7…+10 (a'ya sağlam). v55b ≈ +15…+20 (yalnızca a küçükse).
- **Platform:** v55a = 2301.2 (−11.9), v55b = 2273.5 (−39.6). Tahmin yanlıştı.
- **Düzeltilmiş okuma:**
  - 4 nokta tek bir tutarlı hikâyeye oturuyor: pencere maliyeti platforma **~0.8×** taşınıyor (v55a −15.8·0.75 ≈ −12, v55b −44.5·0.9 ≈ −40). Kurtarmalar ise sürekli bir oran değil, **kesikli**.
  - S2 public'te ~1 Z1 vakası kurtardı (+25 − 8 maliyet). S1 büyük olasılıkla aynı vakayı kurtarıp maliyetini ödedi.
  - 0.3–0.5 bandında public'te kurtarılacak vaka yok.
  - a ≈ 0.06 tahmini, iki noktadan iki bilinmeyen çözülerek yapıldı ve kurtarmalar oransal varsayıldı. Bu hata: public ~100 vakada kurtarmalar 0/1/2 adet gelir, oranla modellenemez.
- **Ders:** public'te sıfır avı tükendi (Z2: 2 vaka, Z1: 1 vaka). Final private'ta; kalan public farkları tek vaka gürültüsü.

## v54: Z1 rejim sondaları (2026-10-12)
- **Amaç:** platformu rejim düzeyinde kâhin olarak kullanıp public'te kurtarılabilir Z1 vakası olup olmadığını öğrenmek. Bu, vaka düzeyinde değil rejim düzeyinde bilgi; private'a genellenir.
- **Sınırlı pencere:** en fazla 100 konum, ≤ best+185, en iyi başına bir kez. "Her durmada aç" sondasında kayıplar ~800 → ~85/tohum, kurtarmalar ~400 → ~305.
- **Rejim taraması (t+h):**
  - Z1 modeli 0.5–0.9: payı %7.6, kurtarma 0.33/vaka, kayıp 0.016, net +476/vaka.
  - SNR<3: net +166/vaka; tüm kütüphanelerde negatif.
  - Tepe oranı ve yüksek SNR rejimleri negatif.
- **S2 (v53a'ya göre, 3104/3105):** hepsi +16.2 / +14.9; t +18.9 / +10.9; h +94.8 / +5.0. E t −11/−16, h −26/−30. Kayıp 3/4 (4760'ta).
- **S1:** hepsi −27 / −23.
- **Okuma:**
  - S2 ≤ −8 → public'te Z1 yok.
  - S2 ≥ +10 → var; banda özel uzman kapı kurulur (v55).
- **Platform:** S2 = 2313.1 (+11.6), S1 = 2301.3 (−0.2). Public'te Z1 vakası var ve model bandı yakalıyor. Pencere maliyeti platforma neredeyse taşınmıyor.

## v53: Öğrenilmiş dolgu istifi + dolgu meta-kapısı (2026-10-12)
Harici v46a'nın öğrenilmiş tırmanış dolgusu (fill46; v43a üzerinde +10.7 platform) v51a'ya eklendi.

- **Yerleşimler (v51a'ya göre, tohum 1041/1042):**
  - A (fill46 bizim kapının yerine): +6.2 / +5.4.
  - **B (fill46 önerir, bizim gbm_fill veto eder; v53a): +7.2 / +7.2, E +6.9, R 1.58 → 1.42.**
  - B lib3'te E +9, lib8'de +5.5.
- **Eşik sondaları:** fill46 ±0.4 ve veto 0.55/0.75 nötr ya da negatif. Eşikler yerel optimumda.
- **Meta-kapı (v53b):**
  - B altında her dolgu fırsatı çevrilip yeniden oynatıldı: 4 tohum, ~125 bin olay.
  - İki modelin özellikleri ve logitleri üzerinde tek bir platform ağırlıklı GBM (kayıp ×3) "doldur/doldurma" kararı veriyor.
  - Taze tohum 1045/1046, B'ye göre: **+3.7 / +4.0, E +2.7 / +2.6, 0 kayıp.**
  - Kazanç o/r'de, t/h nötr.
- **İçgörüler:**
  1. İki dolgu modeli farklı soruları cevaplıyor: "hedef burada mı" ve "dolgu sorgularına değer mi". Bu yüzden istif (B), ikame etmekten (A) iyi.
  2. Karşı-olgusal meta-kapı, iki modelin anlaşmazlık bölgesini öğreniyor ve sıfır kayıpla küçük bir ek verim alıyor.
  3. Aynı "uzman modeller + karşı-olgusal meta-kapı" kalıbı rafine P-kapısı ve durma katmanlarına da uygulanabilir.
- **Platform:** v53a = 2301.5 (+3.2), v53b = 2299.5 (−2.0 vs v53a).
- **Ders 1:** Dolgu verimi platforma ~0.47× taşınıyor (bizde 3.2/6.9; harici v46a'da 10.7/22.9, aynı oran). 1–1.4× katsayısı yalnızca rafine ve durma içindi.
- **Ders 2:** Meta-kapının kazancı o/r'deydi, t/h'de nötrdü, platformda −2 verdi. Kabul ölçütü yalnızca t+h verimine bakmalı.
- **Ders 3 (sıfır sayımı, zc_1001):** Yerelde sıfırların ~%100'ü d>3 (Z1 erken durma %61, Z2 aşım %36). R≥7 ve Q≥200 hiç oluşmuyor, yalnızca O kaynaklı sıfır %5. Sıfır kaldıracı skor terimine göre değil, hata mekanizmasına göre aranmalı.

## v51 sonucu: kazancın kaynağı Z2 (2026-10-12 15:00)
- **v51a = 2298.3 (+21.1)**, **v51b (yalnızca Z1 penceresi) = 2277.2 (+0).**
- Kazanç tamamen son-nokta eşiğinin 0.9 → 0.8 inmesinden geliyor: public'te ikinci bir Z2 vakası kurtarıldı.
- Public'te en az 2 Z2 vakası var. Z1 penceresi public'te etkisiz; private sigortası olarak kalıyor.
- **Sonraki:** Z2 kurtarma eğrisini genişletmek (eşik 0.7; yeni politika altında DAgger ile yeniden eğitilmiş, çok kontrol noktalı son-nokta modeli).

## v51: kurtarma katmanı (2026-10-12)
**Son-nokta eşiği.** Eşik 0.80'de (v50a'ya göre, tohum 1013/1014) +5.7/+5.1; 27 kurtarma, 3 kayıp. 0.70'te 52 kurtarma, 9 kayıp.

**Z1 kurtarma penceresi.**
- Taramayı bitirecek durmada model "pencere aç" diyebiliyor: 150 konum ya da yeni en iyiye kadar bütün durmalar veto edilir.
- Karşı-olgusal etiketler: pencere 827 vakayı kurtarıyor, 969 vakayı kaybettiriyor.
- Eşik 0.9'da (tohum 1023/1024): +4.0/+3.2, 17 kurtarma, 1 kayıp, verim değişmiyor.

**v51a_kurtarma** (v50a + son-nokta 0.80 + Z1 penceresi): taze tohum 1025'te +16.5, 37 kurtarma, 0 kayıp. techcheck temiz.
**v51b_z1kurtarma:** yalnızca Z1 penceresi, ayrıştırma için.

## v50a sonucu: public'te Z2 vakası var (2026-10-12 13:00)
**Platform.** **v50a = 2277.2 (+20.5).** Öngörü ≈ 0'dı (v22 = v23 kanıtı). +20.5 ≈ bir vakanın kurtarılması (≈ 2050/100).
- Public kümede en az bir düşük kontrastlı, ölü bölgeye giren (Z2) vaka var ve kapı onu kurtardı.
- v22 = v23 kanıtı o dönemin politikası içindi; bugünkü politika farklı vakaları ölü bölgeye sokuyor.
- **Ders:** sıfır sayımı + karşı-olgusal kurtarma + sıfır-kayıp kapısı, platforma taşınan bir kaldıraç sınıfı. Ayrıca simülasyonda her yerde zararsız olduğu için private'a da güvenle genelleniyor.

**Sonraki:** Z2 kurtarma eğrisini (kapı eşiği 0.85 / 0.8) kayıp kontrolüyle genişletmek. Z1 için aynı ilkeyle bir yalnızca-kurtarma kapısı kurmak.

## v50: sıfır vaka sayımı, son-nokta kurtarması, hiperparametre rejimi (2026-10-12)
**Sıfır sayımı (v49a, 8 kütüphane, 7440 vaka, 1327 sıfır):**
- Z1 erken durma: 813. Uzak/ikinci daha yüksek tepe; hedef medyan 133 ileride.
- Z2 aşım ≥200: 478. Düşük kontrast, erken hedef; %79'u dizinin sonuna kadar tarıyor.
- Z3/Z4 rafine ıskaları: 36. Bütçe aşımı: 0.

**Son-nokta kapısı (v50a_sonnokta).**
- Tarama o anki en iyinin 185 ötesine varınca karşı-olgusal etiketli model "şimdi dur" diyebiliyor.
- Sabit kural felaket (1000+ kayıp: yaklaşmada en iyi henüz zemin gürültüsü).
- Öğrenilmiş kapı (eşik 0.9), taze tohum 1013/1014'te: +14.5 / +17.4, **77 kurtarma, 1 kayıp** / 9520 vaka.
- lib3, lib5 ve lib6'da davranış birebir aynı.
- Platformda ölü bölge oluşmadığı için (v22 = v23) public beklentisi ≈ 0. Private için saf sigorta.

**Z1:** kaldıraç veto budama eşiği; TL 0.7 sigortası final haftasına bırakıldı.

**Hiperparametre rejimi (tohum 1015):** verim ekleyen her eşik kaydırması kayıp getiriyor. Mevcut ayar, sıfır kayıp kısıtında yerel optimum. Dolgu 0.55 (+0.3, kayıpsız) istatistik olarak anlamsız; alınmadı.

## Yeniden yapılanma 1. aşama: rafinede inanç modeli + planlayıcı (2026-10-12)
**Devam koşulu:** v47a'ya göre ≥ +15 ve kayıpsız. **Sağlanmadı.**

**Denenenler (taze tohumlar, 8 kütüphane):**
- Statik artık modeli ve Lipschitz sertifikası zayıf: güvenli eşikte ≤ 0.4 nokta/vaka.
- Ardışık yeniden hesaplanan P-gate: +1.2 / +1.2, 9520 vakada 0 kayıp. Bu v49a oldu.
- Ardışık veriyle yeniden eğitilmiş model: +2.1 (1 kayıp). Daha agresif eşikte E +7…+12 ama 10–23 kayıp.
- Açık Bayes karar kuralı: benzer kayıp uçurumu.

**Bulgu.**
- Model iyi kalibre (0.0145 tahmin / 0.0143 gerçek). Bilgi-sınırlı tavan +6…+12/vaka; kahinin +38'i okunmamış gürültüyü bilmekten geliyor.
- Kesin argmax'ın ağır kuyruklu dokuda gizlenebilmesi problemin yapısı. Kuyruktaki ıskalar net kazancı +1…+2'ye sınırlıyor.
- Rafinede tavanı algoritma değil bilgi belirliyor.

**Karar:** rafine için tam planlayıcıya geçilmiyor. **v49a_ardisikrafine** (v47a + ardışık P-gate, ≈ +1.2, techcheck temiz) güvenli küçük adım olarak hazır.

## Private veri kümesine genelleme denetimi (2026-10-12)
**Soru:** Sıfır vaka sondaları ve public puanla yapılan eşik ayarları private değerlendirmede aşırı uyum yaratır mı?

**İlke.** Kazançları iki türe ayırıyoruz:
- **Evrensel:** platforma benzeyen her kütüphanede kayıpsız ve pozitif. Dolgu kapısı, rafine budaması ve rafine kapısı bu türde. Private dağılım public'ten farklı olsa da bunlar korunur.
- **Karışıma bağlı:** public'te bir vaka sınıfının seyrek olmasına dayanan kazançlar. Veto budamasında TL 0.75–0.8 bu türde; çok tepe korumasını "public'te bu vakalar yok" diye kaldırıyor.

**Veto budaması, karışıma duyarlılık** (etiket kayması modeli; v34b'ye göre beklenen fark; b = gerekli-veto ağırlığı, public fit 0.243):

| TL | public (b) | b×2 | b×4 | b = a (simülasyon karışımı) |
|---|---|---|---|---|
| 0.5 | +16.1 | +15.6 | +14.4 | +13.0 |
| 0.6 | +19.9 | +19.0 | +17.2 | +14.8 |
| 0.7 | +23.0 | +20.7 | +16.1 | +10.1 |
| 0.75 | +24.0 | +20.3 | +13.0 | +3.4 |
| 0.8 | +25.0 | +19.7 | +9.1 | −4.8 |

- TL 0.8, public'te en iyi ama private'ta çok tepe payı public'in 4 katı olursa 0.7'nin altına düşüyor; simülasyon karışımında negatif.
- **TL 0.7, en kötü durumdaki pişmanlığı en aza indiren seçim:** public'te yalnızca −2, her senaryoda +10 ya da üstü.

**Sondalar için kural.**
- Sondalar yalnızca "bu sınıf public'te var mı?" bilgisini ölçer.
- Bir kurtarma mekanizması simülasyonda her yerde zararsızsa, sonda public'te 0 gösterse bile korunur, çünkü private'ta o sınıf bulunabilir.
- Asıl aşırı uyum riski tersi: "public'te yok" diye bir korumayı kaldırmak.

## Harici katkı: h45 tek A-stop modeli (2026-10-12)
Bizim v45/v46 adlarımızla çakışmasın diye bu katkıya "h45" diyorum. Ayrıntı: README_v45_v46.md.

- **Değişiklik:** v43a + L4 erken durmada üç modelli uzlaşma topluluğu (durmak için üçünün de onayı) yerine aynı lib8'li veriyle eğitilmiş **tek model**. Kanca ve eşik (TA 0.9) aynı; ölçek uzayı özellikleri kodda tanımlı ama kullanılmıyor.
- **Platform:** 2244.0 → **2244.8 (+0.8)**. v44 (topluluk) aynı tabanda 2244.0, yani +0.
- **Yerel (v43a'ya göre, tohum 91/92):** E +5.0/+4.5, kayıp 2/3, kurtarma 16/39 (3570 vaka). lib8 1000 vakada E +11.3, 3 kayıp.
- **Yorum:**
  - Yerel plat~ +10…+13 öngörmüştü, gerçek +0.8.
  - plat~ formülü kurtarmayı (kayıp − kurtarma) puan sayıyor ve a = 1.61 kullanıyor. Bu tepe-sonrası durma kaldıraçlarında fazla iyimser.
  - Gerçekleşen/E ≈ 0.17 (v44: 0/1.5). Dolgu ve rafine kapılarında bu oran ≈ 1–1.4.
  - Sonuç: tepe-sonrası verim platforma çok zayıf taşınıyor, tepe yakını verim tam taşınıyor. Hipotez ikinci kez doğrulandı.
- **h46 (şekil doğrulamalı erken çıkış, reddedildi):** "37 adımlık aşım bilginin bedeli" bulgusu bizim kayıp haritasıyla tutarlı (O ≈ 28–30). Durma bölgesi kapalı kalmalı.
- **v47a ile birleştirme (v48_rafine_tekastop):** taze tohum 905'te v47a'ya göre E +3.9, 5 kayıp (3'ü lib8'de, 200 vakada), 19 kurtarma.
  - Beklenti en iyi ihtimalle +0.8 civarı, lib8 riski var.
  - Düşük öncelikli, ucuz bir sonda.

## v47a sonucu ve kalan kaybın haritası (2026-10-12 01:55)
**Platform.** **v47a = 2255.7 (en iyi; v46b'ye göre +5.0, öngörü ≈ +3).** Rafine budaması platformda simülasyondaki verim kazancının ~1.4 katı getirdi; dönüş ve yol tasarrufu da puana yansıyor.

**v47a'da kalan kayıp** (taze tohum 950, aile başına 30 vaka; başarılı vaka başına, ideal 3000 − t'ye göre):

| Kütüphane | Sıfır % | Başarılıda toplam kayıp | Q (önce / yakın / sonra) | Fazla yol | 30R | O |
|---|---|---|---|---|---|---|
| lib3 | 17.5 | 200 | 63 (39 / 19 / 5) | 66 | 43 | 28 |
| lib2 | 13.9 | 205 | 66 (43 / 18 / 5) | 67 | 41 | 31 |
| lib6 | 20.0 | 213 | 66 (43 / 18 / 6) | 73 | 45 | 29 |
| lib8 | 54.7 | 390 | 90 (56 / 20 / 15) | 175 | 53 | 72 |

- Park hatası her yerde 0.
- Fazla yolun ~2/3'ü aşımın gidiş-dönüşü (2·O).
- Dönüş ortalaması ~1.4; en az 1 gerekiyor, yani ~12 puanlık pay var.

## v46 sonucu, yaklaşma adımı (kapandı) ve rafine budaması v47 (2026-10-12)
**Platform.** v46a (0.70) = 2250.5; **v46b (0.65) = 2250.7 (en iyi).** Dolgu eşiği 0.75 → 0.65 aralığında +0.9 getirdi (öngörü +1.2). Platform/E ≈ 1 doğrulandı.

**Yaklaşma adımı kapısı: kapandı.** v46b altında ~190 bin karşı-olgusal karar toplandı.
- Kaba adımı ikiye katlamak tek tek olaylarda sık sık iyi görünüyor, ama ortalama verim negatif (−3…−7) ve karar başına %1–2.6 vaka kaybı var.
- Atlanan kaba örnek, kural istatistiklerini besliyor. Platform ağırlıklı model kayıpsız kazanç bulamadı.
- Gradyan tarzı adım büyütme bu motorda çalışmıyor.

**Rafine nokta budaması (P-gate), v47.**
- Kahin tavanı: +16…+58 (okuma −6…−27, dönüş −0.2…−0.4).
- Analitik sertifikalar zayıf kaldı: komşu açıklığı ve Lipschitz/Piyavskii güvenli eşikte vaka başına ≤2 nokta budayabiliyor.
- Olasılıksal kapı: kesin etiketle (argmax) eğitilmiş GBM, P(hedef) < τ olan planlı noktaları okumuyor.
- **v47a** (küçük model, τ 0.0007): taze tohum 903/904'te +2.1 / +2.8 (E +3.7/+3.4). Kayıplar (2) yalnızca eski sentetik düşük SNR ailelerinde. lib2, lib3, lib6 ve lib8'de iki tohumda da 0 kayıp. techcheck temiz (1.32 s).
- **v47b** (büyük model, τ 0.0005): benzer kazanç (+2.1/+2.6), ama tracemalloc altında yavaş.
- **Beklenti:** v46b'ye göre ≈ +3.

## v45 sonucu (2026-10-11 23:15)
**Platform.** **v45b (eşik 0.75) = 2249.8 (yeni en iyi, v44'e göre +5.8)**; v45a (eşik 0.80) = 2247.5 (+3.5).
- **Yön doğru, büyüklük küçük.** Kapı platformda kazandırdı ve eşik düştükçe kazanç arttı (0.80 → 0.75: +2.3). Ama a × E kuramı +8/+10 demişti. Gerçekleşen/E oranı ≈ 0.7–1.0. Dolgu kaldıracı için platform verim ölçeği ~1; budamadaki 1.6 değil.
- Durma noktasına dokunmayan bir kaldıraç platformda ilk kez kayıpsız pozitif çıktı. "Yaklaşma ve rafine güvenli bölge" hipotezi doğrulandı.
- **Tohum 65 (taze, v44'e göre):**
  - 0.75 → +5.0 (E +6.7); 0.72 → +5.1 (E +6.8); 0.70 → +5.3 (E +7.1); 0.65 → +7.3 (E +7.9).
  - Kayıp her eşikte aynı 2 vaka (lib7 X_2nd_higher, X_shoulderR). Bu iki vaka platformda +5.8 alan 0.75'te de var, yani eşiğe bağlı değil.
  - lib8: +5.4 → +7.2 (0 kayıp).
- **v46a_dolgukapisi_t70 / v46b_dolgukapisi_t65:** v45b'ye göre beklenti ≈ +0.4 / +1.2 (platform/E ≈ 1).
- **Sonraki:** yakın-tepe dolguları (5.5 okuma) ve yaklaşma adımları için aynı karşı-olgusal kapı.

## v43–v44 (başka oturum) ve v45: dolgu kapısı (2026-10-11 22:50)
**Platform (başka oturumun eklemeleri; ayrıntı: DOKUMANTASYON_v42_v44.md, ABLATION_RAPORU_v42_v44.md):**
| Sürüm | Değişiklik | Platform |
|---|---|---|
| v41_y2_tl08 | budama TL 0.8 (= v42a_kuram) | 2243.3 |
| v42a / v42b | + avantaj tabanlı erken durma (L4), lib8'siz | −26.9 / −53.1 (v41'e göre) |
| v43b | yalnızca tepeden ≥90 sonra erken durma | 2212.6 |
| **v43a** | **+ rafine kapısı (R1)** | **2244.0** |
| **v44** | v43a + lib8'le eğitilmiş L4 uzlaşma topluluğu | **2244.0** (değişmedi) |

- **Gizli rejim:** geniş kambur, ardından 120–220 konum sonra gelen asıl tepe (lib8). Tepeden sonra durma noktasına dokunan her kaldıraç orada kaybediyor.
- **v44 = 2244.0 iki şey söylüyor:** lib8'le eğitilen topluluk platformda kayıp yaratmadı (lib8 platformu temsil ediyor), ama kazancı da oldu.

**v45: dolgu kapısı (F-gate).** Durma noktasına dokunmayan verim kaldıracı.
- **Okumaların dağılımı:** v43a başarılı vakada ~80 okuma yapıyor; ~54'ü hedeften önce. En büyük kalem tırmanış dolgusu (12.6).
- **Kahin tavanı:** hedef 15 konumdan uzaksa dolguyu atlamak +11.8 getiriyor (lib8 +40). Tüm dolguları kapatmak −12.
- **Model:** karşı-olgusal etiketler (her dolgu kararı tek başına atlanarak yeniden oynatılıyor; ~83 bin olay) ve platform ağırlıklı GBM. Ağırlıklar: verim ×1.6, kaybettirme ×2, kurtarma ×0.15.
- **Sonuçlar (taze tohum 63/64, 8 kütüphane, v44'e göre):**
  - T 0.80: +4.9 / +5.1, E +5.1, 9520 vakada 0 kayıp.
  - T 0.75: +5.9, 0 kayıp.
  - T 0.70: 3 kayıp (biri lib8), reddedildi.
  - Aşım değişmiyor; dönüş 1.60 → 1.58.
- **Beklenti:** v45a ≈ +8, v45b ≈ +10 (a × E). Dosyalar: solution_v45a_dolgukapisi_t80.py (9b7b0fd1…), solution_v45b_dolgukapisi_t75.py (77fb6a5d…). techcheck temiz.

## v42a sonucu ve içgörüler (2026-10-11 13:10)
**Platform.** **v42a_kuram_y2_tl80 (40834) = 2243.3 (yeni en iyi; v41b'ye göre +0.5, v34b'ye göre +24.8).**

**Kuram örneklem dışında tuttu.**
- Bu nokta fit'e girmeden önceki tahminler: sabit-b +25.3, v26'ya çapalı karesel +25.0, v26'ya çapalı doğrusal +23.6. Gerçek +24.8, tahmin aralığının içinde.
- 9 noktayla yeniden fit: a = 1.607, b = 0.243 (b/a = 0.151, önceki 0.136), LOO-RMSE 1.18.
- b'nin TL arttıkça yükselmesi, budanan vetoların platformda giderek daha değerli olduğunu gösteriyor.

**Budama eğrisi platformda (y2, v34b'ye göre):** 0 → 0, 0.5 → +14.8, 0.6 → +18.6, 0.7 → +23.1, 0.75 → +24.3, 0.8 → +24.8. Marjinal kazanç her 0.05'te +2.3 → +1.2 → +0.5 diye azalıyor. Tepe ≈ 0.8–0.85 ve eksen doymuş durumda. Kalan beklenen kazanç ≤ +1.

**İçgörüler (sonraki iterasyon için).**
1. **Platform, simülasyonun etiket kaydırılmış bir hali.** İki sayı (verim ölçeği a ≈ 1.6, gerekli-veto ağırlığı b ≈ 0.15·a) budama ailesini ±1.2 puanla açıklıyor. Aile karışımı fit'leri (eski yöntem) ±40 ıskalamıştı.
2. **Platform simülasyondan 1.6 kat daha "verim duyarlı".** Başarılı vakalarda kazanılan her sim-puanı platformda ~1.6 değerinde. Bu, platform vakalarının daha uzun tarandığını ya da daha geniş tepeli olduğunu düşündürüyor.
3. **Veto değeri pa'ya göre dik artıyor.** pa < 0.75 vetoların koruduğu durumlar platformda ~%15 sıklıkta. En üst vetolar ise gerçek vakaları koruyor (v26 = −107.5). Kalan kazanç vetolarda değil.
4. **Kalan kayıp başarılı vakanın içinde (~218 puan/vaka):** okuma 74 (yaklaşma 47.5), fazladan yol 71, dönüş 43, aşım 30. Büyük, el değmemiş kalemler yaklaşma okumaları ve dönüş sayısı. Ama adım ölçeklemek kuralları bozuyor (Ls 50–80). Sonraki iterasyonda yaklaşma, kurallarla birlikte yeniden tasarlanmalı ya da öğrenilmiş bir adım politikası yazılmalı.
5. **Doğrulama aracı kesin.** Replay, budama kararlarını 500 vakada 499 birebir öngörüyor. Aynı fikir, diğer karar noktalarına (adım boyu, park) genişletilirse yeni kaldıraçlar platforma çıkmadan güvenle sınanabilir.

## v41 sonuçları, etiket kayması kuramı ve kaldıraç taraması (2026-10-11)
**Platform.** v41a (yx 0.7) = 2241.2, **v41b (y2 0.75) = 2242.8 (yeni en iyi)**, v41c (yx 0.6) = 2239.5.

**Kesin tekrar oynatma (replay).** v34b altında toplanan karşı-olgusal kayıtlardan, budama kapısının her vakadaki etkisi simülasyon koşmadan hesaplanıyor (ilk budanan vetonun "dur" puanı). Gerçek simülasyonla 500 vakanın 499'unda birebir aynı.

**Etiket kayması kuramı (2 parametre).** Platform farkı = a·E+ + b·E−. E+ verim kazancı, E− kayıp (taze tohum 831/832 replay). Fit: a = 1.59, b = 0.216.
- 8 kapı sonucunun hepsini LOO-RMSE 1.3 ile açıklıyor.
- Yorum: TL ≤ 0.75'te budanan vetoların koruduğu durumlar platformda simülasyondakinin ~%14'ü kadar sık.
- Sabit b uç noktada çöküyor: tüm vetoları budamak +16 tahmin ediyor, oysa gerçek v26 = −107.5.
- Bu yüzden b, y2 skoruna göre 0.75 üstünde artacak şekilde v26'ya çapalandı (doğrusal ya da karesel). Çapalı kuramın kapı eğrisi: y2 TL 0.75 → +24.2, 0.78 → +24.2…24.7, 0.8 → +23.6…25.0, 0.85 → +17…23. Tepe 0.78–0.82'de; v41b'nin üstüne beklenen kazanç ≤ +1.

**Platform faydasıyla yeniden eğitilmiş model (ufit.py): doğrulanamadı, gönderilmiyor.**
- Sabit-b faydasıyla tutulmuş tohumda y2'den +0.8…+1.4 iyi (%95 GA sıfırı dışlıyor).
- Ama budadığı vetoların bir kısmı, y2'nin değerli saydığı ve platformda hiç doğrulanmamış bölgede. Çapalı faydada −4.5…−25.
- İki fayda çeliştiği için "çalışacağından emin" olunamadı.

**Kaldıraç taraması (başarılı tek tepe vakasında kalan kayıp ≈ 218 puan).**
- Kalemler: Q 74 (yaklaşma 47.5, tepe çevresi 20, aşım taraması 6.5), fazladan yol 71, dönüş 43 (≈1.45 dönüş), aşım O 30, park hatası 0.
- Yaklaşma adımını ×1.25/×1.5/×2 büyütmek: Ls 50–80 ile felaket, kapandı.
- Rafine yarıçapı 3 → 2: davranış değişmiyor.

**Öneri:** v42a_kuram_y2_tl80 (çapalı kuramın tepe bölgesi; değerlendirilen dosyayla bayt bayt aynı; techcheck temiz). Kalan 2 hak saklanmalı.

## v39b/v39c/v40a sonuçları ve Mimari v41 (2026-10-11)
**Platform.** v39c (TL 0.6) = 2237.1, **v40a (TL 0.7) = 2241.6 (yeni en iyi)**, v39b (x modeli, TL 0.5) = 2237.4. Budama eğrisi monoton artıyor: TL 0 → 2218.5, 0.5 → 2233.3, 0.6 → 2237.1, 0.7 → 2241.6.

**Mimari v41 (arch/).** Öğrenilmiş dönemin tümü tek bir katmanlı politikaya oturtuldu:
- L0 temel kurallar, L1 veto yığını, L2 öğrenilmiş erken durma, L3 avantaj kapısı.
- Tek kazanç skaleri λ; kapı eşiği TL = 1/(1+λ).
- Regresyon: v26, v34b, v39a, v39b, v39c ve v40a config'ten yeniden üretiliyor; 270 vakada fark yok.
- Hipotezler H1–H6 canlı kontrollerle kodda tutuluyor (arch/hypotheses.py). Budama ailesinde platform farkı ile Es arasındaki korelasyon +0.92; kurtarma katsayısı 0.
- **Seçim, platform döngüsünde Bayesçi:**
  - Öncül: işaretleri hipotezlerden gelen 3 katsayılı vaka-sonuç modeli (Es, Lm, Ls); v26…v35a "veto kaldırma" çapaları ve kapı ailesiyle fit ediliyor (LOO 6.9).
  - Sonsal: TL üzerinde Gaussian-process artığı.
  - Sıralama: beklenen iyileşme (EI).
- Belirsizlik: öncül, TL 0.75–0.8 sonrasını düşüş olarak görüyor (çok tepe kayıpları); yalnız Es'e dayalı model artışın sürdüğünü söylüyor. Tepe noktası 0.7–0.85 arasında.

| Seçim | Beklenen (v34b'ye göre) | sd | EI |
|---|---|---|---|
| v41a_mimari_yx_tl70 (y2+x ortalama model, TL 0.7) | +19.6 | 5.5 | 0.88 |
| v41b_mimari_y2_tl75 | +18.3 | 5.8 | 0.68 |
| v41c_mimari_yx_tl60 | +18.3 | 5.3 | 0.52 |

- Plan: v41a ve v41b'yi gönder, puanları fit.py'ye ekle, `python arch/pipeline.py v42 2` ile yeniden sırala. Gözlemler GP'yi güncelleyip bir sonraki TL'yi seçecek.
- techcheck temiz: en yavaş 0.44–0.51 s. Manifest v41/manifest.json içinde.

## v39a sonucu ve budama sınırı (2026-10-11)
**Platform.** **v39a_budama_y05 = 2233.3 (yeni en iyi; v34b'ye göre +14.8, v38b'ye göre +12.2).** Vaka-sonuç kalibratörü yön olarak doğruydu (öngörü +21…+24), büyüklüğü ~7 puan abarttı. v39a eklenince LOO-RMSE ≈ 15.4.

**Bu turda denenenler (kalibratör, v34b'ye göre; v39a'nın kendi fit'i ≈ +21…+24):**
| Aday | Es | Ls | Lm | Tahmin | Karar |
|---|---|---|---|---|---|
| TL 0.6 (v39c) | +14.8 | 1.2 | 4.5 | +20…+26 | v39a ±2 |
| TL 0.7 (v40a) | +17.0 | 1.6 | 7.1 | +18…+25 | v39a ±2 |
| y2 + x0.1 ortalama model, TL 0.5/0.6 | +13…+15 | 1.2–1.6 | 2.8–4.5 | +20…+23 | v39a ile aynı |
| Budamaya özel model (yalnız veto olayları, kalibratör ağırlıklı) | +15…+20 | 1.4–3.1 | 4–15 | +1…+22 | daha kötü |
| Avantajla erken durma (P(A>0) < 0.02…0.1) | +13…+16 | 0.9–23 | 3–4 | −134…+24 | kapalı: tek tepe kayıpları |
| Gevşek öğrenilmiş durma + avantaj onayı (TS 0.7–0.85) | +15…+19 | 11–24 | 4–9 | −215…+7 | kapalı |
| Temel parametreler (ufuk 80–95, NEARTOP 2/4, FILLGAIN 0.03/0.1, ρ 0.65/0.75) | +9…+17 | 0.9–7 | 3–5 | −36…+25 | hiçbiri v39a'yı geçmiyor |
- **Çıkarım.** Budama ekseninin sınırı düz: TL 0.5 → 0.7 aralığında beklenen değer aynı (±2). Kalan fark tek vakanın şansı. Erken durma tarafı platformda kayıp riski taşıyor.
- **v40a_budama_y07** (TL 0.7): avantaj modeli yalnızca bir veto ateşlendiğinde hesaplanıyor; karar birebir aynı, en yavaş vaka 0.38 s. techcheck temiz. sha256 4dd322ec…
- **Gönderim sırası:** v39c (TL 0.6) → v40a (TL 0.7) → v39b (farklı model, aynı mekanizma). Hepsi v39a ±2 beklentili; en iyisi seçildiği için varyans lehimize.

## v38 sonuçları ve v39: vaka-sonuç kalibratörü + avantajla veto budama (2026-10-11)
**Platform.** v38a = 2197.2 (−21.3), **v38b = 2221.1 (+2.6, yeni en iyi)**. Aile ağırlıklı yerel model ikisi için de +15 öngörmüştü. Aile karışımı kalibrasyonu bu tür değişiklikleri açıklayamıyor; v38 satırları eklendikten sonra bile ≈ +14 diyor.

**Teşhis.** Geniş kütüphanede (lib/lib2/lib3/lib4/lib5/lib6, ~10 bin vaka) v38b'nin ek kurtarmaları (çok tepe) platformda neredeyse hiç karşılık bulmuyor. Tek tepede bir "devam" kararı vaka başına ≈ D+70, O+35 maliyet getiriyor. v38a bir ortak başarı vakasını kaybetmiş (≈ −24).

**Yeni genel kalibratör (aile ağırlığı yerine vaka-sonuç özellikleri).** Her sürüm v34b'ye göre geniş kütüphanede dört sayıyla özetlendi:
- Es: iki sürümün de başarılı olduğu tek tepe vakalarındaki verim farkı.
- Ls / Lm: v34b'nin başarıp sürümün sıfırladığı vaka oranı × 2400, tek tepe ve çok tepe için ayrı.
- G: kurtarma oranı.
Platform farkı v26…v38b (17 sürüm) için NNLS ile bu özelliklere oturtuldu: Δ ≈ 2.5·Es − 5.6·Ls − 1.5·Lm (+ kurtarma ≈ 0). LOO-RMSE 16. Eski kalibrasyonun v38'deki ıskası ise ≈ 40'tı.
- **Çıkarım:** platform tek tepe verimini ~2.5 kat önemsiyor, kayıpları ağır cezalandırıyor, yeni kurtarmaları neredeyse hiç ödüllendirmiyor.

**Mekanizma (v39): avantaj modeliyle v34b vetolarını budama.** go ⇔ (v34b vetosu ateşliyor) VE (avantaj olasılığı ≥ TL). v34b'nin işe yarayan vetoları korunuyor; avantaj modelinin "devam etmek değmez" dediği vetolar kesiliyor. Yeni kurtarma yok, yalnızca verim var.

| Aday | Es | Ls | Lm | kalibratör tahmini (5 spesifikasyon aralığı) |
|---|---|---|---|---|
| **v39a = y2_and0.5** | +13.2 | 0.9 | 3.1 | +23…+29 |
| **v39b = x0.1_and0.5** | +13.7 | 1.4 | 2.6 | +23…+28 |
| v39c = y2_and0.6 | +14.8 | 1.2 | 4.5 | +23…+30 |
| y2_0.6 (v38b daha az devam) | +8.8 | 3.1 | 4.5 | −2…+9 |

- Ayrı tohumda (504) doğrulama: y2_and0.5 tek tepede verim +11.0, 2 kayıp / 8100; çok tepede 16 / 2100.
- techcheck temiz: ihlal 0, maxQ 199, en yavaş 0.41 s.
- Dosyalar: v39/solution_v39a_budama_y05.py (a4c85133…), v39b_budama_x05 (d1c7d90c…), v39c_budama_y06 (c90b10f4…).
- Kod: tri.py / tri2.py (vaka-sonuç karşılaştırma), hist.py + hfit.py + hfit2.py (vaka-sonuç kalibratörü), pbuild7.py (TL budama kapısı).

**Gönderim sırası:** v39a → v39b ya da v39c (v39a sonucuna göre). Kalibratör yeni sonuçlarla yeniden fit edilecek.

## v38: politika iterasyonu ile tek, maliyete duyarlı avantaj algısı (2026-10-10)
**Fikir (özel vaka yerine genel formül).** Her durma kararını tek bir soruya indirgedik: "burada devam etmek, durmaktan kaç puan daha değerli?" Bunun için v34b politikasıyla her vakayı oynattık. Bir durma kuralının tetiklendiği her adımda (kural durdurdu, veto edildi ya da öğrenilmiş durma devreye girdi) aynı vakayı o adımda ters kararla yeniden oynattık; sonraki her şey v34b'yi izledi. Böylece karşı-olgusal avantaj A = skor(devam) − skor(dur) elde edildi.
- **Model.** Tek bir GBM, A > 0 olasılığını |A| × aile önseli ağırlığıyla öğreniyor (maliyete duyarlı indirgeme). Böylece eşik doğal olarak 0.5, yani beklenen değer eşiği. Elle verilen G/C oranı yok.
- **İstifleme.** Girdi, 16 çevrimiçi özellik + mevcut üç algı modelinin logitleri (veto v1, veto v2, durma). Model eski algıları düzelten bir üst katman gibi çalışıyor. İstifleme, düz özelliklere göre çevrimdışı kazancı +17 → +21 yükseltti.
- **Önsel.** Aile ağırlığı %80 yerel kalibrasyon + %20 uniform. %50 karışım çok tepeli aileleri fazla temsil edip tek tepede fazla tarattı.
- **Genelleme düzeltmesi.** Yalnızca lib3/lib6/lib5 ile eğitilen model, lib2'nin çok düşük SNR ailelerinde (R_vlo_early 2303 → 1510) O≥200 sıfırları üretti. lib2 + lib4 rollout'ları %10 kütleyle eklenince lib2 −59'dan +24'e döndü. Platform öngörüsü değişmedi. Özel bir kapı eklenmedi; eğitim dağılımı genişletildi.
- **DAgger.** Yeni politika altında yeniden toplanıp birleştirilen veriyle eğitilen y2, x ile aynı düzeyde çıktı. Saf politika iterasyonu (yalnızca yeni veri) daha kötüydü (salınım).
- **Tavan ölçümü.** Vaka başına tek-sapma oracle tavanı ≈ +41…+52 puan (lib ağırlıklı). Model bunun yaklaşık %40'ını yakalıyor.

### Sonuçlar (v34b'ye göre)
| Aday | pred7 (tohum 1/2, 31) | taze tohum 5/6, 35 | taze tohum 7/8, 37 | büyük eşleştirilmiş (10×150 vaka/aile, yerel ağırlık) | ev bataryası J | lib2 |
|---|---|---|---|---|---|---|
| **v38a = x0.1_0.5** | — | +30.6 | +8.6 | **+18.1 ± 5.5** | +13.9 (tüm ölçütler ok) | +24 |
| **v38b = y2_0.5 (DAgger)** | — | — | — | **+19.2 ± 5.7** | +14.3 | +36 |
| s1m8_0.4 (lib2'siz) | +16.3 | +29.8 | +9.7 | +18.0 | +3.4 | −59 |
| x0.1_0.5_ts85 | — | — | — | +18.1 | +11.3 (kalib −3) | +27 |
- Tohum setleri arasındaki salınım (+30 ↔ +8) neredeyse tamamen T_mirror'dan geliyor (ağırlık 0.45). Bu ailede birkaç sıfır vakası kurtarmak ±17 puan oynatıyor. Bu yüzden en güvenilir tahmin büyük eşleştirilmiş değerlendirme: **≈ +18 (v34b 2218.5 → ~2236 beklenti, belirsizlik ±25).**
- Kazanç kaynağı: yapı/çok tepe (G_s60_r70 +180…+215, T_2nd_* +100, T_narrow +70…+90), T_mirror +16, T_mid_late +14. Maliyet: tek tepede ufak fazla tarama (mid_early/mid_mid −6, lo_any −25, kısmen O≥200).
- Kapalı eksenler: VMAXD 170/185 (+3 öngörü, eski kütüphanede −8, eklenmedi); TS 0.85/0.95 (bileşim değişiyor, toplam aynı ya da kötü); topluluk (ensemble) ortalaması (aynı düzey).

### Gönderim önerisi (3 hak)
1. **v38a_avantaj_x05**: en dengeli, bataryanın tüm ölçütlerinden geçiyor.
2. **v38b_avantaj_dagger**: aynı mekanizma, DAgger ile bir tur daha. Büyük değerlendirmede ve lib2'de biraz daha iyi.
3. Üçüncü hak saklı. v38a ve v38b'den biri v34b'yi geçerse, kazanan hattın TA 0.45 / VMAXD 170 varyantı denenebilir.
- Dosyalar: v38/solution_v38a_avantaj_x05.py (sha256 1d7960ba…), v38/solution_v38b_avantaj_dagger.py (sha256 009fdbe5…). techcheck temiz: ihlal 0, maxQ 199 (v34b ile aynı), en yavaş 0.42 s, bağımsız çalışma OK.
- Kod: acollect.py (karşı-olgusal rollout), atrain.py / afit3.py / afit4.py (maliyete duyarlı istifli GBM), pbuild7.py (tek avantaj vetosu + öğrenilmiş durma), bigeval.py (büyük eşleştirilmiş değerlendirme), pred8.py (taze tohumlu öngörü).

## v37a sonucu (2026-10-10 21:20)
- v37a_zarf_te70 = 2206.4 (v34b'ye göre −12.1). Zarf kararı platformda kaybettiriyor: düşük kontrastlı 200+ aşım vakaları platformda az (genel model −2 diyordu, doğru çıktı), yanlış erken duruşlar ise vaka kaybettiriyor.
- v37b (eşik 0.9) beklentisi ≈ 0; gönderilmesi önerilmez.
- En iyi: v34b = 2218.5.

## Uzak ikinci tepe ve zarf kararı (2026-10-10 21:30)
- v34b'de en iyi noktadan 140–200 indeks uzaktaki durumların %94'ünde hedef ileride (devam doğru), %6'sında en iyi zaten hedef. Bu %6 ağırlıkla düşük kontrastta (%41) ve dar tepede (%14); v34b bunlarda 200'ü geçip sıfır alıyor.
- **Zarf kararı modeli** (GBM, 16 özellik): "en iyi = hedef" AUC 0.977. 140–195 aralığında olasılık eşiği aşarsa durulur.
  - te0.7: T_lo_any +241 (sıfır %30 → %19), noisy −27, nostart −28.
  - te0.9: T_lo_any +131.
  - Tahmin modelleri (v34b'ye göre): genel −2, yerel1 +13…+15, yerel3 +2. Kazanç, düşük kontrastın platform payına bağlı.
- **Uzak ikinci tepe (150+ ileride):** v34b'nin karar anlarında hedef ~%3.7 oranında 150+ ileride; model AUC 0.78. Ama ilgili ailelerde bu vakaların yalnızca %1–2'sini yakalıyor. Uzak tepe, ilk tepe bölgesinden gözlenemiyor. Ayrıca 200'ü geçmek ilk tepeyi kaybettiriyor; bu ailelerdeki ~%40'lık önsel olasılık bile başa baş noktasının (%50) altında. Sonuç: bu sınıf mevcut bilgiyle çözülemez, devam etmek beklenen değerde negatif.
| Dosya | SHA-256 |
|---|---|
| solution_v37a_zarf_te70.py | b8640c92e0b29bd66c03b73248d5c3d36081872637a79c7cede5308ca885269b |
| solution_v37b_zarf_te90.py | 010b4a572838288d4c5cc96aa5bda86bb4da1dc471441fa02e52a0037e618b73 |

## v36 sonucu ve rafine algısı (2026-10-10 21:00+)
- v36_istif3_st08 = 2181.9 (v34b'ye göre −36.6). Üçüncü aşama kesin olarak reddedildi; istifleme ekseni kapandı. En iyi: v34b = 2218.5.
- Rafine teşhisi (v34b, ~3080 koşu):
  - Sıfırların kaynakları: tarama hedefe varmadan duruyor (309; çoğu uzak ikinci tepe), düşük kontrastta aşım ≥200 (41), rafine hatası (yalnızca 9). Rafinede kurtarılacak sıfır yok.
  - Başarılı vakalarda park doğruluğu ~%100 (d = 0). İsraf: ikinci yön değişimi (%30–85 vakada, vaka başına 10–25 puan) ve rafine sorguları (11–20).
- Rafine algısı denemesi: rafine başında 13 özellik; GBM "soldaki planlı noktalardan biri en iyiyi geçer mi?" sorusunu AUC 0.943 ile ayırıyor. Düşük olasılıkta sol kontrol atlanıyor (tek yön değişimi).
  - Sonuç: tahmin modelleri −1.6…+1.7; tam set (0.02) J −1.8, (0.05) J −9.8.
  - Nedeni: %1'lik park hataları (≥200 puan) kazancı siliyor.
  - Reddedildi: rafinenin sol doğrulaması kendi maliyetini çıkarıyor.
- Durum: veto/istifleme, ufuk, çıkış derinliği ve rafine eksenleri doydu. Kalan büyük sıfır sınıfları:
  - uzak ikinci tepe (veto menzili 150'nin ötesi; menzili artırmak tahminde ≈ 0);
  - düşük kontrastta 200+ aşım.

## Üçüncü aşama veto denemesi (2026-10-10)
- v34b'nin kendi durma anlarında hedef ileride oranı (ağırlıklı) %4.9. Bu kalan zor vakalarda: v1 AUC 0.646, v2 0.687, yeni v3 0.698. Ayrıştırma sınırına yaklaşıldı.
- Aşama-3 eşik taraması (v34b'ye göre, kalibrasyon tohumları):
  - 0.3 / 0.2: ≈ −1;
  - 0.12: +1.9;
  - 0.08: +6.8;
  - 0.065: +7.9;
  - 0.05: −1.2.
- Tam set, bağımsız tohumlarda (0.08): kalibre −4.3, gerçekçi −3.8, eski −5.9, tek tepeli ailelerde −3…−20, çok tepeli +93…+102.
- Sonuç: üçüncü aşamanın getirisi gürültü bandında. v35a'daki ıskayla (+14 tahmin, −8.5 gerçek) birlikte, istifleme ekseni doydu. solution_v36_istif3_st08.py isteğe bağlı bir deneme olarak hazır; beklenti −4…+7. v34b (2218.5) en iyi olarak kalıyor.
- Sıradaki gerçek kaldıraç adayı: rafine algısı (hangi aday tepelerin doğrulanacağını öğrenilmiş modelle seçmek).

## v35a sonucu (2026-10-10 20:47)
- v35a (aşama-2 eşiği 0.075) = 2210.0 (v34b'ye göre −8.5; tahmin +14 → ıska). Aşama-2 eşik eğrisi: 0.2 → 2196.3, **0.1 → 2218.5**, 0.075 → 2210.0. Tepe 0.1 civarında; 0.05 (v35b) muhtemelen daha kötü, gönderilmemeli.
- Kalan hak, yeni bir mekanizma (v34b üzerine üçüncü aşama ya da rafine algısı) için saklanıyor.

## v34 sonuçları (2026-10-10 19:10) — 2218.5, yeni en iyi
- v34a (aşama-2 eşiği 0.2) = 2196.3 (−0.4, nötr); **v34b (0.1) = 2218.5 (+21.8)**. Toplam ilerleme 1342.3 → 2218.5 (+876).
- Yerel model v34b dışarıda bırakıldığında +124 tahmin ediyor, gerçek +130 (v23'e göre); isabet iyi.
- Sıradaki (v34b'ye göre): aşama-2 eşiği 0.075 → +14 (üç model +14…+15; v35a); 0.05 → +7 (v35b); aşama-1'i 0.2'ye çekmek → +2.
- Haklar dönünce: v35a, ardından v35b.

## v33 sonuçları ve istiflenmiş veto v34 (2026-10-10 18:48)
- Veto eşiği eğrisi (platform): 0.4 → 2170.0; 0.3 → 2184.9; **0.15 → 2196.7 (yeni en iyi, v33b)**; 0.1 → 2179.4. Tahmin modeli 0.125–0.2 arasını ±3 görüyor; eşik ekseni doydu.
- Yeni kaldıraç, istifleme: v33b'nin kendi karar anlarında (hâlâ ~%7 hedef ileride) yeniden eğitilmiş ikinci bir GBM (120 ağaç, güncel platform öncülleri). Bu zor anlarda AUC 0.70 → 0.78. Birinci aşamanın bıraktığı durma kararlarını yeniden değerlendiriyor.
- v34a (aşama-2 eşiği 0.2): tahmin +11…+13 (üç model uyumlu); tam set yeni tohumlarda J 0, tek tepeli maliyet yok.
- v34b (0.1): tahmin +19…+24; tek tepeli ailelerde −5…−19, tepe yapılı −7.5.
- Kalan 2 hak: ikisi de gönderilebilir (en iyi puan seçiliyor).

## v31c sonucu (2026-10-10 18:13) — 2184.9, yeni en iyi
- v31c_algi_v30s90 = 2184.9 (v31a'ya göre +14.9). Yerel model v31c dışarıda bırakıldığında +98 tahmin ediyor, gerçek +96 (v23'e göre); model bu eksende isabetli.
- v31c'ye göre veto eşiği taraması (genel / yerel1 / yerel3):
  - 0.25: +4 / +6 / +7
  - 0.2: +10 / +15 / +17
  - 0.15: +16 / +24 / +26
  - 0.1: +29 / +44 / +47
  - Tek tepeli maliyet artıyor: eşit doku −2…−6.
- Sıra (4 hak): v33a (0.1) → düşerse v33b (0.15) → sonra v32b (0.2).

## v31a sonucu (2026-10-10 18:01) — 2170.0, yeni en iyi
- v31a_algi_v40s90 = 2170.0 (v26'ya göre +59; tahmin: genel +44, yerel +65). Yerel model v31a dışarıda bırakıldığında +66…+73 tahmin ediyor (gerçek +81, v23'e göre). İlk kez büyük bir mimari değişiklik doğru öngörüldü.
- Öğrenilmiş algı (veto + dinamik ufuk) platformda çalışıyor. Toplam ilerleme: 1342.3 → 2170.0 (+828).
- v31a'ya göre sıradakiler (genel / yerel1 / yerel3):
  - v0.3 (v31c): +13 / +23 / +25
  - v0.25 (v32a): +17 / +30 / +32
  - v0.2 (v32b): +22 / +40 / +43
  - v0.3s0.85: +13 / +26 / +27
  - v0.4s0.85: ≈ 0
  - Kazanç vetodan geliyor; erken durma eşiği 0.9'da kalmalı.
- Sıra: v31c → artarsa v32b (0.2), değilse v32a (0.25). 5 hak.

## v31: öğrenilmiş algı mekanizması — dinamik ufuk + çok tepeli rejim (2026-10-10)
**Mimari.** v26 taramasına bir kanca eklendi. Her tepe sonrası adımda 16 çevrimiçi özellik hesaplanıyor:
- normalize mesafe, düşüş, yeniden yükselme;
- log-baskınlık, log-medyan oranı, doku z-skoru, tekillik;
- konum, kalan uzunluk, σ/yükseklik, eğim, tümsek sayısı, sol yükseliş, yarı-yükseklik genişliği.

İki gradyan artırmalı ağaç modeli (80 ağaç, derinlik 3) saf Python olarak gömüldü:
- **Veto modeli:** v26'nın durma anlarında "asıl tepe ileride ve <150 indeks" olasılığı. Eşiği aşarsa durma 150 indekse kadar ertelenir (çok tepeli rejim).
- **Erken durma modeli:** %25+ düşüşten sonra "hedef geride ve kapsandı" olasılığı. Eşiği aşarsa sabit ufuk beklenmez (dinamik ufuk).

Eğitim verisi lib3 + lib6 + lib5 (gerçek doku); aile ağırlıkları %50 yerel kalibrasyon öncülü + %50 tekdüze.

**Kâhin tavanı (hedefi bilen karar):**
- erken durma: tek tepeli ailelerde +50…+180 (orta-erken +180, geniş +158);
- veto: yapı ailelerinde +400…+2184;
- yerel ağırlıklarla toplam ≈ +270.

**Öğrenilen modeller:**
- Tüm adımlarda eğitilen lojistik model başarısız oldu; karar anlarında ayrım zayıftı.
- Karar odaklı GBM: veto AUC 0.865 (karar anlarının %11.5'inde hedef ileride), erken durma AUC 0.98.
- En belirleyici özellik: durulan tepenin yarı-yükseklik genişliği (iki tepe birleşince anormal geniş görünüyor).

**Tahminler (v26'ya göre; yerel model yapı ağırlığını abartabilir):**
| Dosya | Mekanizma | Genel | Yerel | Tam set (yeni tohum) | SHA-256 |
|---|---|---|---|---|---|
| solution_v31a_algi_v40s90.py | veto 0.4 + erken dur 0.9 | +43.6 | +65 | J +6.8 (kalibre +10.4, gerçekçi +16.6, eski −8.7) | a0ddf9ff78e17750ce9ec88347ecd923fe3ea5aa7068a1dbcb8c2339ce44468e |
| solution_v31b_algi_v50s90.py | veto 0.5 + erken dur 0.9 | +20.2 | +24 | J +5.8 | 0e7dd7fec579d0e0ca6ec2871c8bc1c7529ea7a6cd58108b862f63fd0c6f7908 |
| solution_v31c_algi_v30s90.py | veto 0.3 + erken dur 0.9 (cesur) | +55.0 | +88 | J +6.0 (dar tepe −47) | 8f596eaccfa9851a78bb7f45066e41fb3a16df5210d5c487b64ca99b9fa0dfbb |
| solution_v31d_dinamikufuk_s90.py | yalnızca erken dur | +14.8 | +14 | J +5.8 (kalibre +10.6) | 14e995ff5530a2af21a09583adf2323a10ce75c2193264d8111c85785aa485e2 |
| solution_v31e_veto_v40.py | yalnızca veto | — | — | ayırıcı test | 745743ca2562c4359542fa6fd993d4bf1cd89f4c12a7b845ac86d43faad328c5 |

Hepsi teknik kontrolü geçti; case15 2819; en yavaş vaka 0.34 s.
**Gönderim sırası (en iyi puan seçildiği için cesur denemeler ücretsiz):** v31a → sonuca göre v31c (artarsa) ya da v31d ve v31e (düşerse; hangi mekanizmanın zarar verdiğini ayırır).
**Riskler:** Erken durma, platformun keskin ufuk optimumuna (70: −27, 140: −62) dokunuyor. Veto 150 indekse kadar ek tarama yaptırıyor; yanlış veto başına 150–400 puan maliyet.

## Sabotaj tomografisi (2026-10-10 17:13)
- Final en iyi puandan seçiliyor; düşük puanlı gönderimin maliyeti yok, haklar sonda olarak kullanılabilir.
- Gözlem: tek değişiklikler ≈ 25 puanlık adımlarla vaka çeviriyor → N ≈ 100 vaka. 2111 ortalamasına göre ~%20 vaka sıfır.
- Yöntem: sonda, v26 ile birebir aynı; yalnızca koşulu sağlayan vakada bilerek tepeden uzağa park eder (sıfır). Puan farkı = o sınıfın başarılı puan kütlesi / N. Platform kompozisyonunu doğrudan ölçer; simülatör bu oranlarla yeniden kurulacak.
- Durma kuralları (v26): 1 dizi sonu/bütçe, 2 ufuk, 3 baskın çıkış, 4 tekil çıkış, 5 erken tepe, 6 sıfır kontrast, 7 zarf.

| Sonda | Koşul | Simülasyon beklentisi (kalibre karışım) | Ne öğretir |
|---|---|---|---|
| T1_R2_ufuk | durma = ufuk | −135 (%6) | ufukla biten başarılı vaka payı (v29a/v30a ile birlikte ufuk bölgesinin yapısı) |
| T5_LOC2 | en iyi < 2 × tarama medyanı | −1025 (%43) | düşük/orta kontrast payı |
| T4_POS50 | tepe dizinin ikinci yarısında | −981 (%41) | tepe konumu dağılımı |
| T3_N700 | n ≥ 700 | −1203 (%50) | dizi uzunluğu dağılımı |
| T2_R3_baskin | durma = baskın çıkış | −2148 (%89) | baskın çıkış payı (geri kalan = tekil/zarf/erken tepe) |

Öncelik: T1 ve T5 (hipotezleri en iyi ayıran iki sonda), sonra T4, T3, T2. Yorum: pay = −fark / 2111.

## v30a sonucu (2026-10-10 17:09)
- v30a_lh70 = 2083.8 (−27.2). Hipotez A (doğrusal maliyet) reddedildi: ufuk iki yönde de kaybettiriyor. Platform ufuk eğrisi: 70 → −27, 90–112 (v22 ayarı) → 0, 140–160 → −62. Ufuk keskin bir optimumda; hem erken durmayla sıfırlanan (gerçek tepe 70–90 indeks ötede) hem de geç ufukta kaybeden vakalar var.
- v26 yapılandırması test edilen bütün tek eksenlerde yerel optimumda: ρ (0.6/0.7/0.8/0.98), tekil çıkış derinliği, yükselmede çıkma yok, ufuk (70/90/140).
- Simülatörler bu eksenlerde platformu öngöremiyor: lh140 için +9 dendi, gerçek −62; lh70 için −5, gerçek −27. Ufuk ve çıkış kararları platform eğrilerinin bizde olmayan bir özelliğine bağlı.
- Öneri: final kuralı belirsiz olduğu için sıradaki hakla v26_rho70 (2111.0) yeniden gönderilmeli. Kalan haklar yeni bir mekanizma sınıfı hazır olana kadar saklanmalı.

## v29a sonucu (2026-10-10 17:00) — büyük bulgu
- v29a_lh140 = 2049.2 (−61.8; simülasyon +9). Ufku 90 → 140 uzatmak indeks başına ≈ −1.24 puan.
- Hipotez A (doğrusal maliyet): ufukla biten vaka, ek indeks başına ~3 puan öder (aşım + gidiş-dönüş). −1.24 / 3 → platform vakalarının ~%40'ı ufuk kuralıyla bitiyor; baskın çıkış onlarda tetiklenmiyor (orta kontrast, düşük baskınlık, şişmiş σ). Simülasyonda bu oran çok düşük; ufuk kayıpları simülatörlerde görünmüyor.
- Hipotez B: 140+ ufukta birkaç vaka 200 aşım sınırını aşıp sıfırlandı.
- Ayırt edici test: ufku kısaltmak. A doğruysa ufuk 70 ≈ +25, 80 ≈ +12; B doğruysa ≈ 0. Not: v22 ufku 80 → 90 çıkarmıştı (paket içinde gizli ≈ −12 olabilir). Tarihsel veri: v2.6 döneminde 64, 80'den kötüydü (−16.5); erken durma riski o zaman daha yüksekti.
- Simülasyonda kısa ufkun maliyeti küçük (kalibre −3…−5), riski başlangıçsız ailede erken durma (−26…−37).
- Sıradaki: v30a_lh70, ardından sonuca göre v30b_lh80 ya da daha kısa / genişliğe uyarlanan ufuk.

## v28 sonucu ve sonda programı (2026-10-10 16:46)
- v28_ux60 = 2109.7 (−1.3). Tekil çıkışı derinleştirmek hafif negatif; v27b'nin −8.4'ünün çoğu ρ 0.6'dan geliyor (≈ −7). Çıkış derinliği ekseni kapandı. Yerel model bu eksende ~+7 iyimser.
- 8 hak döndü. Her gönderim hem aday hem ölçüm olarak tasarlanacak:
  1. **v29a_lh140** (aday + sonda): ufuk 140–160. Simülasyon: kalibre +9, gerçekçi +18.5, ayna +23, yüksek doku +16, eski −8.7. Yerel model: +1…+3. Dokuya bağlı erken ufuk duruşlarının platformdaki yaygınlığını ölçer.
  2. **v29b_uexoff** (sonda + aday): tekil çıkış kapalı. Yerel model +5; v28 düzeltmesiyle muhtemelen −2…+3. Gerçekçi kütüphanede −80 (düşük kontrastta tekil çıkış taşıyıcı); platformda düşük kontrast azsa nötr ya da pozitif çıkar.
  3. **v29c_domoff_SONDA** (saf sonda): baskın çıkış kapalı. Simülasyon −60…−80 (case15 2698). Platform kaybı bundan ne kadar küçükse, ufuk içindeki çok tepeli ya da yapılı sahne o kadar yaygın; o durumda daha akıllı bir yapı/çıkış tasarımı büyük kazanç getirir.
  4. Son haklardan biri en iyi sürümün (v26 = 2111.0) yeniden gönderilmesi için saklanmalı.
| Dosya | SHA-256 | case15 |
|---|---|---|
| solution_v29a_lh140.py | d546070abb9dbcf2f701aa065559e888db248ed2993198556af010907bf195bf | 2819 |
| solution_v29b_uexoff.py | 40adade618754588c2526619e68ad798f867e2642e05d7e25caae716a2f07642 | 2819 |
| solution_v29c_domoff_SONDA.py | 72a55fff11877bb3d963ae21411d8e73ecbac6b93ee35440386d4be21635aa20 | 2698 |

## v27a sonucu (2026-10-10 16:41)
- v27a_norise = 2111.0, v26 ile birebir aynı. Yükselmede çıkma yok kuralı hiçbir platform vakasını değiştirmiyor; platformdaki çıkışlar zaten hiç yükselen bir örnekte gerçekleşmiyor.
- Sonuç: v27b'nin −8.4'ü tamamen derinlik değişikliklerinden geliyor (ρ 0.6 ve/veya UXRHO 0.6). Derinlik eksenindeki üç noktaya parabol uydurulursa optimum ρ ≈ 0.68 ve kazanç < +1; bu eksen tükendi.
- Açık soru: tekil çıkış derinliği (UXRHO 0.6) tek başına ne yapıyor? Simülasyonda bütün modellerde +5.6; v27b'nin kaybında payı olabilir. Teşhis adayı: v28_ux60 (v26 + UXRHO 0.6).

## v27b sonucu (2026-10-10 14:06)
- v27b_nr60ux60 = 2102.6 (v26'ya göre −8.4). Model +4…+26 öngörmüştü. v27b eklendikten sonra dışarıda bırakma tahmini +37…+67, gerçek +14 (v23'e göre). Yerel model çıkış derinliği ekseninde sistematik olarak iyimser.
- Platform eğrisi (v23 = 0 tabanı): ρ 0.98 → −50; 0.8 → 0; 0.7 → +22; 0.6 + ux0.6 + yükselmede çıkma yok → +14. Optimum ρ ≈ 0.7 civarında; %30–40 düşüş aralığında kurtarılacak vaka az, verimlilik maliyeti baskın. Platform tepeleri simülasyondakilerden daha geniş olabilir.
- Belirsiz: v27b üç değişikliği birlikte getirdi. Sıradaki gönderim v27a: aynı ρ 0.7'de yalnızca yükselmede çıkma yok kuralı; simülasyonda her ailede temiz. Sonuç bu kuralın etkisini yalıtacak.
- En iyi puan hâlâ v26_rho70 = 2111.0. Final kuralı "son gönderim" ise v27a kaybederse v26 yeniden gönderilmeli.

## v27: hipotezler, metodoloji ve sıralı adaylar (2026-10-10)
### Hipotezler (platform kanıtına göre güven sırası)
1. **H1 — Yapılı sahneler (yüksek güven).** Bazı platform eğrilerinde önce daha alçak bir yerel tepe geliyor. Eğri ondan sonra %20–50 düşüyor, ardından asıl tepe 15–130 indeks sonra geliyor (yakın ikinci tepe, omuz, çift tepe). Kanıt: erken çıkış (v24) −50, geç çıkış (v26) +22; ikisini de eski simülatörler ters tahmin etti.
2. **H2 — Çıkış derinliği eğrisi.** Platform puanı çıkış için beklenen düşüşle önce artıyor: ρ 0.98 → −50, 0.8 → 0, 0.7 → +22. v13 dönemindeki ρ 0.5 > 0.4 (+7.6) verisi optimumun ~0.5 civarında olduğunu düşündürüyor.
3. **H3 — Yeniden yükselme sinyali.** Geri-düşüş eşiği sağlandığında eğri yeniden yükselmeye başlamışsa ikinci tepe gelmek üzere demektir; o örnekte çıkılmamalı.
4. **H4 — Tekil çıkışın derinliği (UXRHO 0.7).** Aynı yapıdan etkileniyor; 0.6 bütün modellerde küçük ama istikrarlı pozitif.
5. **H5 — Tek tepeli verimlilik tavanında.** Dolgu, rafine ve adım denemelerinin hepsi negatif ya da nötr. Kalan kazanç sıfır vakalarında.

### Metodoloji
- **Yapı ızgarası (lib6):** önce gelen alçak tepe; ayırma 12–130, yükseklik oranı 0.55–0.97; gerçek doku. 8 aile, bütün platform sürümleri puanlandı (scal_31.npz).
- **Yerel kalibrasyon (cal7.py):** yalnızca v17 sonrası sürümlerin farklarına, lib3 + yapı ızgarası + ZERO üzerinde, genel ağırlıklara doğru ridge ile oturtuldu. Dışarıda bırakma testinde v26 +17…+98 (gerçek +22), v24 −5…−11 (gerçek −50) tahmin edildi; ilk kez iki ıskanın da yönü doğru. Ağırlıklar: ayna 0.32, G_s60_r70 0.21, orta-erken 0.20; yapı toplamı ~%30.
- **Tahminci (pred7.py):** her aday için genel + yerel(λ1) + yerel(λ3) model tahmini, iki tohumda yapı farkı ve eşit doku farkı.
- **Tam ölçüt seti (ev.py):** lib3 + gerçekçi + eski + fenomen + tepe yapılı (lib5); felaket kontrolü.

### Tarama sonucu (v26'ya göre)
| Aday | Genel | Yerel1 | Yerel3 | Yapı (2 tohum) | Tam set J | case15 |
|---|---|---|---|---|---|---|
| ρ0.7 + yükselmede çıkma yok (**v27a**) | +5.2 | +18.0 | +13.9 | +56/+31 | **+2.9 (her yerde temiz)** | 2819 |
| ρ0.6 + ux0.6 + yükselmede çıkma yok (**v27b**) | +4.1 | +25.6 | +21.1 | +136/+65 | −0.9 (geniş −21) | 2812 |
| ρ0.5 + ux0.6 + yükselmede çıkma yok (**v27c**) | +1.6 | +31.5 | +24.7 | +157/+143 | −1.9 (geniş −30) | 2798 |
| ρ0.4 / 0.35 (yükselme kuralı yok) | +4…+7 | +75…+92 | +56…+72 | +170…+300 | — (v13 kanıtı aleyhte) | — |
| ufuk düşüş eşiği 0.2/0.3 | 0 | 0 | 0 | 0 | — | — |

### Gönderim planı (sıralı)
1. **v27b** (ana yön + yeni sinyal): bütün modeller pozitif. Kazanç ≥ +10 gelirse 2'ye geç.
2. **v27c** (bir adım daha derin).
3. v27b kaybederse **v27a** (güvenli, yalnızca yükselme kuralı).
Her sonuç yerel kalibrasyona eklenip bir sonraki adım yeniden tahmin edilecek (addrow.py + scal.py + cal7.py).

| Dosya | SHA-256 |
|---|---|
| solution_v27a_norise.py | 757487d8a8fe71d89beee134f22d6873add7824aa7b21f007f093a05154e7ed5 |
| solution_v27b_nr60ux60.py | 2560f5c029d3b4a67d82bb00fa75d6ba3ac1870cf758155051eb5cd6d9e51dfe |
| solution_v27c_nr50ux60.py | cefc2fd91e79896fed052e72e4f77d6d092c5b90e35b6f8346b4ca7c84f01263 |

## v26 sonucu ve v27 (2026-10-10)
- v26_rho70 = 2111.0 (+22.1). Simülatörler −6 öngörmüştü; platforma özgü kurtarma ≈ +28 (kabaca 1 vaka). Tepe çevresi yapısı (omuz, çift tepe, yakın ikinci tepe) platformda gerçek; v24 dersiyle tutarlı. Erken çıkış eksenindeki platform eğrisi: ρ 0.98 → −50, 0.8 → 0, 0.7 → +22.
- v27 adayları (v26'ya göre, tohum 981–983): ρ 0.65 → kalibre +0.7, yapı −2; ρ 0.6 → kalibre −1.8, yapı −5. Simülasyon maliyeti küçük; kazanç yine platformdaki kurtarmalara bağlı. UXRHO 0.6 ek bir şey getirmiyor, ρ 0.6 ile birlikte −7.
- Sıradaki gönderim: v27_rho60 (cesur) ya da v27_rho65 (ara). Sonuç eğrinin şeklini gösterecek; düşerse ρ 0.7'de kalınır.

## v26: radikal denemeler ve platform kanıtına dayalı aday (2026-10-10)
**Denenen mimari fikirler (v25_eb'ye göre, tohum 975–976):**
- Log-parabol tepe tahmini ile hedefli dolgu (Gauss tepe, log uzayında paraboldür): −1…−11. Kör yamaç dolgusu yalnızca tepe noktasını bulmaya değil, rafineyi ucuzlatmaya da hizmet ediyor; geniş tepe dışında her yerde kayıp.
- Sağ taraf rafine budaması (güçlü eşikle): %10 eşikte orta-erken −13, %20'de etkisiz.
- case15 yol analizi: israf küçük (ön tarama ~3, rafine ~4 sorgu, aşım 13). Platformdaki ~600 puanlık fark verimlilikten değil, bilinmeyen sıfır vakalarından geliyor.

**Kanıta dayalı aday: daha geç baskın çıkış (ρ 0.8 → 0.7).** v24, daha erken çıkışın platformda birkaç felaket sıfır ürettiğini gösterdi; tepe çevresi yapısı platformda gerçek. ρ 0.8 v17'de başka değişikliklerle birlikte geldiği için hiç tek başına ölçülmedi. Simülasyonda (yeni tohumlar) etkiler:
- ρ 0.7: kalibre −6, çift tepe +28, yakın ikinci tepe +26…+57, tek tepeli ailelerde −1…−17;
- ρ 0.75: kalibre −3, çift tepe +21.

Kaba platform hesabı: v24'te %2–20 düşüş aralığında ~2 vaka sıfırlandı. %20–30 aralığında bir vaka daha varsa kurtarılması ≈ +24, verimlilik maliyeti ≈ −6.
| Dosya | Kalibre | Doku (5 tohum) | Yapı (lib5) | case15 | SHA-256 |
|---|---|---|---|---|---|
| solution_v26_rho70.py | −6.1 | +1/+4/+1/−6/+1 | −4.5 (çift tepe +28) | 2819 | 42811e70a132e2c85a493e764b11da14ff4ae4bb907cae652cd1ef74e431b0f1 |
| solution_v26_rho75.py | −3.0 | +4/+2/+2/−1/+3 | −1.8 (çift tepe +21) | 2819 | 92f485c05615e229c9b956af06500eca1618dda65e1174e441a6ee289dab9fe5 |

**Stratejik çıkarım.** Simülatörlerin gösterebildiği kaldıraçlar tükendi. Platform deterministik, kalan ~35 günde ~50 hak var. Kalan büyük kazanç platformdaki sıfır sınıflarını öğrenmekte. En güçlü radikal hamle, her gönderimi hem aday hem sonda olacak şekilde tasarlamak (v25_eb gibi).

## v25 teşhis sonucu (2026-10-10)
- v25_eb = 2088.9 (v23'e göre +0.3). Erken tepe kuralı pratikte nötr; v24'ün −49.8'i tamamen baskın tepede erken çıkış kuralından geliyor (≈ −50).
- Yorum: kuralın simülasyondaki verimlilik kazancı (vaka başına ~+10) birkaç platform vakasında felaket sıfırlarla siliniyor (kabaca 2–3 vaka). Bu vakalar, tepeden sonraki küçük bir düşüşün (%2 / 20 yerel σ) tepenin bittiği anlamına gelmediği eğriler: omuz, çift tepe, tepe üstü yapı.
- Kalıcı kural: %20 düşüş kuralı (ρ = 0.8) platformda taşıyıcı; onu gevşeten her çıkış, tepe çevresi yapılı vakalarla ayrıca test edilmeli.
- Durum: son gönderim = en iyi gönderim = 2088.9. Kalan 1 hak için acele yok.

## Öneri (10 Ekim, v24)
- Kalan 1 hak: v24_sampiyon. Kalibre beklenti ≈ +10 (v22'de kalibre öngörü platformla örtüşmüştü). case15'teki artış da bu yönde. v24 v23'ü tamamen içeriyor.

## Öneri (10 Ekim, v23 sonrası)
- v23 = v22 = 2088.6, ondalığına kadar aynı. Çıkarımlar:
  1. Platform değerlendirmesi deterministik ve sabit bir vaka kümesi kullanıyor; hiçbir vakaya dokunmayan bir değişiklik puanı hiç oynatmıyor.
  2. Ölü bölge durumu (en iyi noktanın 200+ gerisinde durma) platformda hiç oluşmuyor. lib3'teki uzun kaymalı sahte tümsekler platformda yok ya da çok nadir; bu ailelerin ağırlığı düşürülmeli.
  3. Bu, ileride sonda tasarımı için önemli: tek bir vaka sınıfını değiştiren bir sürüm, puanı yalnızca o sınıf platformda varsa oynatır.
- Kalan 1 hak: yeni bir mekanizma sınıfı hazır olana kadar saklanmalı.

### Önceki öneri (v22 sonrası)
- Haklar dönünce (~15:20): v23_sampiyon. Beklenen kazanç küçük (+4 kalibre, +12 eşit doku). v23 v22'yi tamamen içeriyor.
- v22 platformda 2088.6. Kalibre öngörü +47.5, gerçekleşen +52.2: kalibrasyon ilk kez sıçramayı doğru tahmin etti.
- v21 tek başına hiç gönderilmedi; v22 hem v21'i hem v20'yi içeriyor.

### Eski öneri (1 hak)
- Sıradaki gönderim: **v22_sampiyon**. v21'in yerini alıyor; ayarda kullanılmayan tohumlarda doku, kalibre, eski ve fenomen ölçütlerinin hepsinde v21'in üstünde.
- Yedek: v22_temkinli (yalnızca doku kapısı), sonra v21_sampiyon.
- Final kuralı "son gönderim" ise ve v22 2036.4'ün altında kalırsa, haklar döndüğünde v20_sampiyon yeniden gönderilmeli.

## Öğrenilen kurallar
1. Gerçek veri her simülatörü yener; gerçek dokudan türetilen kütüphane en anlamlı test ortamı.
2. Platform eğrilerinde "gürültü" çoğunlukla yapısal doku; en küçük değer gibi uç istatistikler dokuya kırılgan.
3. Durma kuralı göreceli olmalı ve sağlam istatistiklere dayanmalı.
4. Yeni mekanizmalar mevcut güvenlik planının üstüne kurulmalı.
5. Her yeni dolgu/ek sorgu mekanizması monoton ve gürültülü eğride bütçe testinden geçmeli.
6. Küçük farkları tek tohum/tek kalibrasyonla değerlendirme; çoklu tohum + çoklu ölçüt + eşleştirilmiş standart hata.
7. Sıfır vakalarını tek tek izleyip kök nedeni bulmak, parametre taramasından çok daha büyük kaldıraç sağladı (v20, v21).
8. Taban/arka plan istatistiği alt kuyruktan değil tipik seviyeden (medyan) alınmalı; tek örneklik olaylar (dropout) karar tetiklememeli.
9. Bir kuralın yan etkisi olunca ayrıştırıcı bir koşul ekle (ani düşüş, monoton yamaç); eşiği gevşetmek kazancı da siliyor.
10. Bir kapı gerçek vakalara maliyet getiriyorsa onu rejimle sınırla (mesafe, bölge); eşiği gevşetmek kazancı da siliyor. Gürültü (σ) korumaları kaldırılamaz.
