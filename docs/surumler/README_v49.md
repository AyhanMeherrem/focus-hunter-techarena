# v49: yeniden yapılanma 1. aşama — inanç modeli + planlayıcı, rafine evresinde

## Soru
Rafinede kahin tavanı yüksek: v46b üzerinde +16…+58. Gerçek argmax'ı olasılıksal olarak izleyen bir inanç modeli ve maliyet farkındalıklı bir planlayıcı bu tavanın ne kadarını alabilir? Önceden konan devam koşulu: v47a'ya göre ≥ +15 ve kayıpsız.

## Denenenler (hepsi v47a'ya göre, taze tohumlar, 8 kütüphane, 4760 vaka/tohum)

| Yaklaşım | Sonuç |
|---|---|
| Statik kalibre artık modeli (komşu interpolasyonu + boşluk bazlı ampirik ağır kuyruk) | Güvenli eşikte vaka başına 0.1–0.3 nokta budanabiliyor; zayıf |
| Lipschitz / Piyavskii sertifikası | Güvenli eşikte ≤ 0.4 nokta/vaka; zayıf |
| **Ardışık güncelleme (v49a):** her okumadan önce noktanın olasılığı tüm okunanlarla yeniden hesaplanıyor (mevcut model, τ 0.0007) | **+1.2 / +1.2 (tohum 906 / 913), 9520 vakada 0 kayıp**, her kütüphanede pozitif |
| Ardışık + ardışık veriyle yeniden eğitilmiş model (412 bin satır, kesin etiket) | τ 0.0007: +2.1 (1 kayıp, lib8); τ 0.001: E +7.4 ama 10 kayıp; τ 0.0015: 23 kayıp |
| Açık Bayes karar kuralı (miss maliyeti: d ≤ 3 için 200·d, değilse 2500) | s 1: +0.4; s 2: E +9 ama 17 kayıp |

## Bulgu: tavanı bilgi sınırlıyor, algoritma değil
- Yeniden eğitilmiş model iyi kalibre: tahmin 0.0145, gerçek 0.0143; bant bant tutuyor.
- Kalibre olasılıklarla "bilgi-sınırlı Bayes tavanı" vaka başına +6…+12 (okuma ve miss maliyeti varsayımına göre). Kahinin +38'i ise gürültünün değerini bilmekten geliyor; okumadan hiçbir model bilemez.
- Pratikte verimin bir kısmı (E +7…+12) alınabiliyor. Ama kuyruktaki birkaç ıska her biri bir vakayı sıfırlıyor ve net kazancı +1…+2'ye indiriyor.
- Hedef, gürültülü dizinin kesin argmax'ı. Doku ağır kuyruklu olduğu için hedef iki düşük okumanın arasında da çıkabiliyor. Bu bir model eksikliği değil, problemin yapısı.

## Karar
- Rafinede yeniden yapılanmanın devam koşulu (≥ +15) sağlanmadı. Rafine için tam planlayıcıya geçilmiyor.
- **v49a_ardisikrafine:** v47a + ardışık P-gate. Güvenli küçük adım (≈ +1.2), techcheck temiz (en yavaş 1.65 s).

## Yeniden üretim
    python3 genseq.py                                   # cand49_seq{7,15,30}
    python3 seqdump.py 911 40 sq911.npz                 # ardışık karar verisi (kesin etiket)
    LIBS=orxtpsgh python3 eval42.py 913 40 solution_v47a_rafinebudama_s07.py cand49_seq7.py
