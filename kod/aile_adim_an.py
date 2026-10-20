"""aile_adim.py çıktısını özetler. python3 aile_adim_an.py AYAR_TOHUM DOGRULAMA_TOHUM"""
import sys, numpy as np

GR = {"r": "r", "gercek": "tpsg", "h": "h", "hepsi": "orxtpsgh"}


def load(s):
    d = np.load(f"../sp/aile_adim_{s}.npz")
    o = np.argsort(d["fam"], kind="stable")  # aile içi sıra korunur, iki tohum aynı hizada
    return d["V"][o], d["lib"][o], d["fam"][o], list(d["ks"])


def ozet(ad, sc, base, lib):
    print(f"\n{ad}")
    for g, ls in GR.items():
        m = np.isin(lib, list(ls))
        dv = sc[m] - base[m]
        kay = int(((base[m] > 0) & (sc[m] == 0)).sum()); kur = int(((base[m] == 0) & (sc[m] > 0)).sum())
        ok = (base[m] > 0) & (sc[m] > 0)
        print(f"  {g:7s} n={m.sum():5d}  E {dv.mean():+7.2f}  verim(ikisi başarılı) {dv[ok].mean():+7.2f}  "
              f"yeni sıfır {kay:3d}  kurtarma {kur:3d}")


A, la, fa, ks = load(sys.argv[1]); B, lb, fb, _ = load(sys.argv[2])
print("k listesi:", ks)
base = B[:, 0, 0]
for j, k in enumerate(ks[1:], 1):
    ozet(f"Tek global k={k} (doğrulama tohumu)", B[:, j, 0], base, lb)

# aile başına k: ayar tohumunda ortalama puanı en yüksek k
sec = {}
for f in np.unique(fa):
    m = fa == f
    sec[f] = int(np.argmax(A[m, :, 0].mean(0)))
pol = np.array([B[i, sec[fb[i]], 0] for i in range(len(fb))])
ozet("AİLE BAŞINA k (ayar tohumunda seçilmiş, doğrulamada ölçülmüş) = mükemmel aile sınıflandırıcısının tavanı", pol, base, lb)

# aynı tohumda aile kâhini (iyimser, örneklem içi)
sec2 = {f: int(np.argmax(B[fb == f, :, 0].mean(0))) for f in np.unique(fb)}
pol2 = np.array([B[i, sec2[fb[i]], 0] for i in range(len(fb))])
ozet("Aile kâhini, örneklem içi (iyimser)", pol2, base, lb)

# vaka başına kâhin
ozet("Vaka başına kâhin (her vakada en iyi k) = mutlak üst sınır", B[:, :, 0].max(1), base, lb)

from collections import Counter
print("\nSeçilen k dağılımı (aile sayısı):", Counter(ks[v] for v in sec.values()))
print("Aileler arası seçim tutarlılığı (ayar vs doğrulama aynı k):",
      np.mean([sec[f] == sec2.get(f, -1) for f in sec]).round(3))
