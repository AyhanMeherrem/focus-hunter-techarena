"""z1k ölçüm sondasının platform skorunu çözer ve üretim adımını önerir.

  python kod/sifir/sk_karar.py SKOR [--s1 22.2]

φ = 1 − S'/S1 → rb (menzil bandı) ve v (tetik skoru sırası) → u = 10^(−3v) (yerel başarılıların bu skordan
yüksek olan oranı) → tetik skoru g. Üretim eşiği, ölçüm hatasına karşı vakanın biraz altına (u × 1.6) konur.
"""
import sys, os, json, math, argparse
here = os.path.dirname(os.path.abspath(__file__))
U = json.load(open(os.path.join(here, "sk_u_tablo.json")))
ERISIM = {0: 110, 1: 140, 2: 170, 3: 190}
BAND = {0: "≤ 100", 1: "100–130", 2: "130–160", 3: "160–190", 4: "> 190 ya da yükselti < marj"}

def g_at(v):
    k = max(0.0, min(60.0, 60.0 * v))
    i = int(k); f = k - i
    if i >= 60:
        return U[60]
    return U[i] + f * (U[i + 1] - U[i])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("skor", type=float); ap.add_argument("--s1", type=float, default=22.2)
    a = ap.parse_args()
    S, S1 = a.skor, a.s1
    if S <= 0.05:
        print("Skor 0: z1'in kurtardığı public vaka tepeye tam park etmemiş (d ≠ 0, yerelde %2), kodlama vakayı sıfırladı.")
        print("Bilgi: vaka 'kurtarılabilir ama tepe pencerenin kenarında'. Sonraki adım: d kanalı olmadan yalnız X kanalıyla yeniden ölçüm.")
        sys.exit()
    phi = 1 - S / S1
    err = 0.1 / S1
    print(f"φ = {phi:.4f} (±{err:.4f})")
    if phi < 0.02:
        print("Kodlama yapılamadı (φ≈0): vaka z1 ile aynı puanı aldı. Bütçe/dönüş yetmemiş; bilgi yok.")
        sys.exit()
    rb = max(0, min(4, int(math.floor((phi - 0.03 + 0.005) / 0.04))))
    lo, hi = 0.03 + 0.04 * rb, 0.06 + 0.04 * rb
    if not (lo - 0.006 <= phi <= hi + 0.006):
        print(f"UYARI: φ geçerli bantların dışında (bant {rb}: {lo:.3f}–{hi:.3f}). Olası nedenler: z1 vakası d ≠ 0 "
              "(R_self kayması) ya da platform yuvarlaması. Sonucu temkinli okuyun; gerekirse X kanallı yeniden ölçüm.")
        if phi > 0.23:
            sys.exit()
    v = (phi - 0.03 - 0.04 * rb) / 0.03
    v = max(0.0, min(1.0, v))
    u = 10 ** (-3 * v)
    g = g_at(v)
    print(f"menzil bandı rb = {rb} (gerçek tepe − tepe bölgesi sol ucu: {BAND[rb]})")
    print(f"tetik skoru g ≈ {g:.4f}; yerel başarılıların {100*u:.2f}%'i bu skorun üstünde (×2 belirsizlik)")
    v_th = max(0.0, v - 0.07)            # u × ~1.6: ölçüm hatasına pay
    th = g_at(v_th); u_th = 10 ** (-3 * v_th)
    fa = 78 * u_th
    print(f"önerilen eşik θ = {th:.4f} (yerel YA oranı ≈ {100*u_th:.2f}% → public'te beklenen ≈ {fa:.1f} yanlış alarm)")
    if rb <= 3:
        er = ERISIM[rb]
        net = 22.2 - fa * 3.0
        print(f"SINIRLI ÜRETİM: erişim {er}. Beklenen public net ≈ +22.2 − {fa:.1f}×3 ≈ {net:+.1f}")
        if u_th <= 0.025:
            print("KARAR: üretim dosyasını kur ve gönder:")
        elif u_th <= 0.07:
            print("KARAR: önce tetik sayacıyla public yanlış alarm sayısını ölç (1 gönderim), sonra üret:")
            print(f"  python kod/sifir/sk_uret.py TABAN.py kod/sifir/gbm_sk.py {th:.4f} cozumler/solution_v80sk_SAYAC_SONDA.py --sayac")
        else:
            print("KARAR: bu tetikle üretim kârsız (çok yanlış alarm). Yeni parmak izi gerekir.")
        print(f"  python kod/sifir/sk_uret.py TABAN.py kod/sifir/gbm_sk.py {th:.4f} cozumler/solution_v81_sagkurtarma.py --erisim {er}")
    else:
        fa_b = 78 * u_th
        print(f"Sınırlı uzatma bu vakayı bulamaz. BAHİS modu: tetiklenen her başarılı vaka kaybedilir (≈ −30).")
        if u_th <= 0.012:
            print(f"KARAR: önce tetik sayacı (public YA tam sayısı). YA = 0 ise bahis üretimi ≈ +22:")
            print(f"  python kod/sifir/sk_uret.py TABAN.py kod/sifir/gbm_sk.py {th:.4f} cozumler/solution_v80sk_SAYAC_SONDA.py --sayac")
            print(f"  python kod/sifir/sk_uret.py TABAN.py kod/sifir/gbm_sk.py {th:.4f} cozumler/solution_v81_sagkurtarma_bahis.py --erisim 10000")
        else:
            print(f"KARAR: beklenen ≈ {fa_b:.1f} kayıp × 30 > +22: bu tetikle kârsız. Yeni parmak izi gerekir.")
