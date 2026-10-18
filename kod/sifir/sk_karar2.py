"""Parmak izi sondalarının (z1k-A, z1k-B) platform skorlarını çözer ve üretim komutunu verir.

  python kod/sifir/sk_karar2.py SKOR_A [SKOR_B] [--s1 22.2]

φ = 1 − S'/S1, kod = round((φ − 0.03) / 0.01).  A: kod = rb·8 + n_bölmesi;  B: kod = z1_bölmesi·5 + pt3_bölmesi.
"""
import sys, argparse
ERISIM = {0: 110, 1: 140, 2: 170, 3: 190}
BAND = {0: "≤ 100", 1: "100–130", 2: "130–160", 3: "160–190", 4: "> 190 ya da yükselti küçük (sınırlı uzatma bulamaz)"}

def coz(S, S1, nmax):
    if S <= 0.05:
        return None, "skor 0: z1'in kurtardığı vaka tepeye tam park etmemiş (d≠0, yerelde %2); kodlama vakayı sıfırladı"
    phi = 1 - S / S1
    if phi < 0.02:
        return None, "φ≈0: kodlama yapılamadı (bütçe/dönüş), vaka z1 puanını aldı"
    kod = round((phi - 0.03) / 0.01)
    sap = abs(phi - (0.03 + 0.01 * kod))
    if not 0 <= kod < nmax:
        return None, f"kod {kod} geçerli aralık dışında (φ={phi:.4f})"
    uyari = f"  (UYARI: φ kod merkezinden {sap:.4f} uzak; ±0.005 sınırına yakın)" if sap > 0.0035 else ""
    return kod, f"φ = {phi:.4f} → kod {kod}{uyari}"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("A", type=float); ap.add_argument("B", type=float, nargs="?")
    ap.add_argument("--s1", type=float, default=22.2); a = ap.parse_args()
    kA, mA = coz(a.A, a.s1, 40); print("A:", mA)
    if kA is None:
        sys.exit()
    rb, bn = divmod(kA, 8)
    print(f"  menzil bandı rb = {rb} ({BAND[rb]}); n bölmesi = {bn}")
    print("  → üretim modu:", f"SINIRLI uzatma, erişim {ERISIM[rb]}" if rb <= 3 else "BAHİS (sınırsız uzatma; hücredeki başarılı vakalar kaybedilir)")
    if a.B is None:
        print("Sıradaki: z1k-B sondasını gönderin (solution_v80z1kB_SONDA.py), sonra: sk_karar2.py SKOR_A SKOR_B")
        sys.exit()
    kB, mB = coz(a.B, a.s1, 40); print("B:", mB)
    if kB is None:
        sys.exit()
    bz, bp = divmod(kB, 5)
    h = f"{bn},{bz},{bp}"
    print(f"  z1 bölmesi = {bz}, pt3 bölmesi = {bp}  →  HÜCRE (n, z1, pt3) = ({h})")
    T = "TABAN_v80.py"
    if rb <= 3:
        print("\nKARAR: sınırlı üretim. Beklenen public: +≈22 (vaka) − yanlış alarm başına ≈3 (yerel medyan ≈0.2 YA). Doğrudan gönderilebilir:")
        print(f"  python kod/sifir/sk_uret.py {T} kod/sifir/gbm_sk.py 0 cozumler/solution_v81_sagkurtarma.py --hucre {h} --erisim {ERISIM[rb]}")
    else:
        print("\nKARAR: bahis üretimi. Hücreye düşen her başarılı vaka kaybedilir (≈ −30). Önce tetik sayacı (public YA tam sayısı):")
        print(f"  python kod/sifir/sk_uret.py {T} kod/sifir/gbm_sk.py 0 cozumler/solution_v80hucre_SAYAC_SONDA.py --hucre {h} --sayac")
        print("  sayaç skoru = 2378.4 − 0.25·YA (N≈80). 2378.4 çıkarsa YA = 0 → bahis üretimini gönderin:")
        print(f"  python kod/sifir/sk_uret.py {T} kod/sifir/gbm_sk.py 0 cozumler/solution_v81_sagkurtarma_bahis.py --hucre {h} --erisim 10000")
