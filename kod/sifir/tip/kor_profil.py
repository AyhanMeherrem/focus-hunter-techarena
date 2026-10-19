# Yerel kör küme profili: v82 sıfırı + hedef <= 166 + elenen 6 sondanın (z1 z2 z3 z4 z6 z7) hiçbiri kurtarmıyor.
# python3 kod/sifir/tip/kor_profil.py /tmp/kor.pkl && python3 kod/sifir/tip/kor_analiz.py /tmp/kor.pkl
import sys, statistics, pickle
sys.path.insert(0, "kod/sifir/tip"); sys.path.insert(0, "kod")
import tip_dogrula as td
from multiprocessing import Pool
fhx = td.fhx
SONDA = ["z1_sag", "z2_asim200", "z3_yanlispark", "z4_birlesik", "z6_genis", "z7_yakinpark"]
def is_(args):
    lb, seed = args
    mv = td._yukle("cozumler/solution_v82_parmakizi.py")
    ms = {k: td._yukle(f"cozumler/solution_v80{k}_SONDA.py") for k in SONDA}
    out = []
    for fam, i, arr in fhx.cases(lb, seed, 20):
        t = fhx.target_of(arr)
        (sc, Q, D, R, O, d), path = fhx.run(mv, arr)
        if sc > 0 or t > 166:
            out.append((fam, t, sc > 0)); continue
        kurt = [k for k, m in ms.items() if fhx.run(m, arr)[0][0] > 0]
        out.append((fam, t, False, dict(n=len(arr), Q=Q, O=O, d=d, R0=max(path), P=path[-1], yol=path, arr=list(arr), kurt=kurt)))
    return out
if __name__ == "__main__":
    jobs = [(L, s) for L in "rtpshg" for s in (9501, 9502, 9601, 9602, 9603, 9604)]
    with Pool(4) as p:
        res = sum(p.map(is_, jobs), [])
    pickle.dump(res, open(sys.argv[1], "wb"))
    print("vaka", len(res), "hedef<=166", sum(r[1] <= 166 for r in res), "v82 sıfır & hedef<=166", sum(len(r) > 3 for r in res))
