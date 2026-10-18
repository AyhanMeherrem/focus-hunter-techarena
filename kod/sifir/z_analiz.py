"""Z profili özeti: python kod/sifir/z_analiz.py "DIZIN/zp9*.json"  (z_profil.py çıktıları)"""
import json, glob, collections, statistics as st, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
os.environ.setdefault("FH_CASE15", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "datasets", "starter_kit_data", "usecase", "case15.txt"))
from fhx import is_multi
DESEN = sys.argv[1] if len(sys.argv) > 1 else "zp9*.json"
rows = [r for f in sorted(glob.glob(DESEN)) for r in json.load(open(f))]
print("vaka", len(rows), "tohum", len(glob.glob(DESEN)))
def q(v, ps=(10, 50, 90)):
    v = sorted(v)
    return "/".join(f"{v[min(len(v)-1, int(p/100*len(v)))]:.3g}" for p in ps) if v else "-"
def stop(r):
    rc = r["rec199"]
    return (rc["why"] + ":" + rc["hw"]) if rc and rc["why"] == "hook" else (rc["why"] if rc else None)
def prof(name, S):
    print(f"\n== {name}: {len(S)} vaka")
    if not S: return
    c = collections.Counter(r["lib"] for r in S); print(" kütüphane", dict(c.most_common()))
    print(" çok tepeli aile %", round(100 * sum(is_multi(r["fam"]) for r in S) / len(S)))
    print(" aileler", collections.Counter(r["fam"] for r in S).most_common(8))
    print(" durma nedeni", collections.Counter(stop(r) for r in S).most_common(10))
    xs = [r["rec199"]["x"] for r in S if r["rec199"] and r["rec199"]["x"]]
    print(" pz (Z1 olasılığı) p10/50/90", q([x[28] for x in xs]), " pz<0.1 %", round(100 * sum(x[28] < 0.1 for x in xs) / max(1, len(xs))))
    print(" Z1 penceresi tarama sırasında açıldı mı (z1n>0) %", round(100 * sum(r["rec199"]["z1n"] > 0 for r in S) / len(S)))
    print(" wv (tepe genişliği σ) p10/50/90", q([x[19] * 50 for x in xs]))
    print(" h/σ p10/50/90", q([x[40] * 50 for x in xs]))
    print(" n", q([r["n"] for r in S]), " hedef t", q([r["t"] for r in S]), " t/n", q([r["t"] / r["n"] for r in S]))
    print(" durma anı en iyi (b)", q([r["rec199"]["best"] for r in S]), " en sağ okuma", q([r["rec199"]["maxpos"] for r in S]))
    print(" hedef − en sağ okuma", q([r["t"] - r["rec199"]["maxpos"] for r in S]), " hedef − b", q([r["t"] - r["rec199"]["best"] for r in S]))
    print(" v80 parkı", q([r["P"] for r in S]), " |park − hedef|", q([abs(r["P"] - r["t"]) for r in S]))
    print(" a[t]/bv (gerçek tepe / durma anı en iyi)", q([r["at"] / max(r["rec199"]["bv"], 1e-9) for r in S]))
    print(" (a[t]−bv)/(bv−taban)", q([(r["at"] - r["rec199"]["bv"]) / max(r["rec199"]["bv"] - r["rec199"]["fl"], 1e-9) for r in S]))
    z = [r["z1"] for r in S if r.get("z1") and r["z1"][0] > 0]
    if z:
        print(" z1 kurtarma: puan", q([v[0] for v in z]), " Q", q([v[1] for v in z]), " D", q([v[2] for v in z]), " R", q([v[3] for v in z]), " O", q([v[4] for v in z]), " d", q([v[5] for v in z]))
        print("   ort. maliyet: Q %.0f  D %.0f  30R %.0f  O %.0f  200d %.0f" % tuple(st.mean(v[i] * w for v in z) for i, w in ((1, 1), (2, 1), (3, 30), (4, 1), (5, 200))))
    rbs = collections.Counter(r.get("rb") for r in S); print(" rb", dict(rbs))
pub = [r for r in rows]
Z = [r for r in pub if r.get("tip")]
print("sıfır tipleri", collections.Counter(r["tip"] for r in Z), " oran %", round(100 * len(Z) / len(pub), 1))
H1 = [r for r in Z if r["tip"] == "H1"]
H1k = [r for r in H1 if r.get("z1", [0])[0] > 0]
prof("Tüm H1 sıfırları", H1)
prof("H1, z1 kurtarıyor", H1k)
T1 = [r for r in H1k if 1620 <= r["z1"][0] <= 1955]
prof("T1: H1, z1 kurtarıyor, puan 1620–1955", T1)
cell = lambda r: r["rec198"] and r["rec198"]["cell"] == [1, 2, 4]
C = [r for r in pub if cell(r)]
print("\nHücre (1,2,4):", len(C), "vaka; başarılı", sum(r["sc"][0] > 0 for r in C), "sıfır", sum(bool(r.get("tip")) for r in C),
      "z1-kurtarılabilir", sum(r.get("z1", [0])[0] > 0 for r in C), " → hücre payı %", round(100 * len(C) / len(pub), 2))
T2 = [r for r in C if r.get("z1", [0])[0] > 0 and r.get("rb") == 4]
prof("T2: hücre (1,2,4), z1 kurtarıyor, rb 4", T2)
T3 = [r for r in T2 if 1620 <= r["z1"][0] <= 1955]
prof("T3: T2 + puan 1620–1955", T3)
print("\nT2 vakaları:")
for r in T2:
    rc = r["rec199"]; x = rc["x"]
    print(f"  {r['lib']} {r['fam']:<22} n{r['n']} t{r['t']} b{rc['best']} sağ{rc['maxpos']} park{r['P']} dur={stop(r)} pz{x[28]:.3f} wv{x[19]*50:.0f} a[t]/bv {r['at']/rc['bv']:.2f} z1 {r['z1']}")
prof("Hücredeki başarılılar", [r for r in C if r["sc"][0] > 0])
