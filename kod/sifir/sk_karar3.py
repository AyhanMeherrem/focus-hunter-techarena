"""Parmak izi (n, v0) sondalarının (A2, B2) skorlarını çözer; sayaç ve üretim komutlarını verir.

  python kod/sifir/sk_karar3.py SKOR_A2 SKOR_B2 [--s1 22.2]

φ = 1 − S'/S1, kod = round((φ − 0.03)/0.01) ∈ [0, 32];  h = 33·kod_A2 + kod_B2 ∈ [0, 1088].
"""
import sys, argparse

def coz(S, S1, ad):
    if S <= 0.05:
        sys.exit(f"{ad}: skor 0 → kodlama vakayı sıfırladı (beklenmez; Z'de φ ≤ 0.36 kanıtlı). Durun, inceleyin.")
    phi = 1 - S / S1
    kod = round((phi - 0.03) / 0.01)
    sap = abs(phi - (0.03 + 0.01 * kod))
    if phi < 0.02 or not 0 <= kod <= 32:
        sys.exit(f"{ad}: φ = {phi:.4f} geçerli aralık dışında (kodlama yapılamadı ya da beklenmeyen). Durun, inceleyin.")
    print(f"{ad}: φ = {phi:.4f} → kod {kod}" + (f"  (UYARI: merkezden {sap:.4f} uzak)" if sap > 0.0035 else ""))
    return kod

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("A2", type=float); ap.add_argument("B2", type=float)
    ap.add_argument("--s1", type=float, default=22.2); a = ap.parse_args()
    h = 33 * coz(a.A2, a.s1, "A2") + coz(a.B2, a.s1, "B2")
    print(f"\nParmak izi h = {h}   (hücre (1,2,4) ile birlikte)")
    print("\n1) Sayaç (public'te bu parmak izi + hücreye düşen BAŞARILI vaka sayısı; 2378.4 → 0):")
    print(f"   python kod/sifir/sk_parmakizi.py sayac TABAN_v80.py {h} cozumler/solution_v80fp{h}_SAYAC_SONDA.py --hucre 1,2,4")
    print("   k ≈ 4 × (2378.4 − skor).  k = 0 ise:")
    print("2) Üretim (Z'de z1 yolunun birebir aynısı, kalan her vakada v80): beklenen ≈ 2378.4 + 22.2 = 2400.6")
    print(f"   python kod/sifir/sk_parmakizi.py uretim TABAN_v80.py {h} cozumler/solution_v82_parmakizi.py --hucre 1,2,4")
    print("   k ≥ 1 ise: üçüncü bir hash basamağı ölçülür (1 gönderim) ve sayaç tekrarlanır.")
