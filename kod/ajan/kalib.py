"""Yeni platform kalibratörü: platform puanı bilinen sürümler aynı vakalarda koşulur,
platform farkı (v43a'ya göre) vaka-sonuç özelliklerine oturtulur (NNLS + LOO).
python kalib.py SEEDS CNT
"""
import os, sys, json
import numpy as np
KOD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOD)
import ev, fhx  # noqa

R = os.path.join(os.path.dirname(os.path.dirname(KOD)))
C = os.path.join(R, "4_cozumler")
A = os.path.join(os.path.dirname(KOD), "adaylar")
PLAT = {
    "b_v20-v30_kural_motoru/solution_v20_sampiyon.py": 2036.4,
    "b_v20-v30_kural_motoru/solution_v22_sampiyon.py": 2088.6,
    "b_v20-v30_kural_motoru/solution_v23_sampiyon.py": 2088.6,
    "b_v20-v30_kural_motoru/solution_v24_sampiyon.py": 2038.8,
    "b_v20-v30_kural_motoru/solution_v25_eb.py": 2088.9,
    "b_v20-v30_kural_motoru/solution_v26_rho70.py": 2111.0,
    "b_v20-v30_kural_motoru/solution_v27b_nr60ux60.py": 2102.6,
    "b_v20-v30_kural_motoru/solution_v27a_norise.py": 2111.0,
    "b_v20-v30_kural_motoru/solution_v28_ux60.py": 2109.7,
    "b_v20-v30_kural_motoru/solution_v29a_lh140.py": 2049.2,
    "b_v20-v30_kural_motoru/solution_v30a_lh70.py": 2083.8,
    "c_v31-v37_ogrenilmis_algi/solution_v31a_algi_v40s90.py": 2170.0,
    "c_v31-v37_ogrenilmis_algi/solution_v31c_algi_v30s90.py": 2184.9,
    "c_v31-v37_ogrenilmis_algi/solution_v33a_algi_v10s90.py": 2179.4,
    "c_v31-v37_ogrenilmis_algi/solution_v33b_algi_v15s90.py": 2196.7,
    "c_v31-v37_ogrenilmis_algi/solution_v34a_istif_st20.py": 2196.3,
    "c_v31-v37_ogrenilmis_algi/solution_v34b_istif_st10.py": 2218.5,
    "c_v31-v37_ogrenilmis_algi/solution_v35a_istif_st075.py": 2210.0,
    "c_v31-v37_ogrenilmis_algi/solution_v36_istif3_st08.py": 2181.9,
    "c_v31-v37_ogrenilmis_algi/solution_v37a_zarf_te70.py": 2206.4,
    "d_v38-v41_avantaj_modeli/solution_v38a_avantaj_x05.py": 2197.2,
    "d_v38-v41_avantaj_modeli/solution_v38b_avantaj_dagger.py": 2221.1,
    "d_v38-v41_avantaj_modeli/solution_v41_y2_tl08.py": 2243.3,
    "e_v42-v44_son_nesil/solution_v42a_temkinli.py": 2216.4,
    "e_v42-v44_son_nesil/solution_v42b_dengeli.py": 2190.2,
    "e_v42-v44_son_nesil/solution_v43b_ufuksonrasi.py": 2212.6,
    "@solution_v46_43aFPguard.py": 2256.0,
    "@solution_v46_45guard_pg05.py": 2256.2,
    "@solution_v47_yeniguard.py": 2273.7,
    "@solution_v47_yeniguard_dl08.py": 2276.7,
    "@solution_v53a_takim.py": 2301.0,
    "@solution_v54_final_birlesik.py": 2300.6,
    "@solution_v54_yedek_dl08Z2or.py": 2297.8,
}
REF = os.path.join(R, "1_gonderim", "solution_v43a_rafinekapisi.py")
REF_P = 2244.0


def path(k):
    return os.path.join(A, k[1:]) if k.startswith("@") else os.path.join(C, k)


def feats(ref, cand, libs, seeds, cnt):
    F, X = ev.table(ref, libs, seeds, cnt)
    _, Y = ev.table(cand, libs, seeds, cnt)
    lib = np.array([k[0] for k in F]); multi = np.array([fhx.is_multi(k.split(":")[1]) for k in F])
    real = np.isin(lib, list("tpsgh"))
    a, b = X[:, 0], Y[:, 0]
    both = (a > 0) & (b > 0)
    lost = (a > 0) & (b == 0); won = (a == 0) & (b > 0)
    out = dict(
        Es=float((b - a)[both & ~multi].mean()),
        Ls=float((lost & ~multi).mean() * 2400), Lm=float((lost & multi).mean() * 2400),
        Ws=float((won & ~multi).mean() * 2400), Wm=float((won & multi).mean() * 2400),
        Lreal=float((lost & real).sum() / real.sum() * 2400), Wreal=float((won & real).sum() / real.sum() * 2400),
        Lsyn=float((lost & ~real).sum() / (~real).sum() * 2400), Wsyn=float((won & ~real).sum() / (~real).sum() * 2400),
        Lh=float((lost & (lib == "h")).sum() / (lib == "h").sum() * 2400), Wh=float((won & (lib == "h")).sum() / (lib == "h").sum() * 2400),
        diff=float((b - a).mean()))
    return out


def nnls_fit(X, y, signs):
    from scipy.optimize import nnls
    Xs = X * np.array(signs)
    w, _ = nnls(Xs, y)
    return w * np.array(signs)


if __name__ == "__main__":
    seeds = ev.parse_seeds(sys.argv[1]); cnt = int(sys.argv[2]); libs = "orxtpsgh"
    ps = [REF] + [path(k) for k in PLAT]
    ev.ensure(ps, libs, seeds, cnt, 14)
    rows = {k: feats(REF, path(k), libs, seeds, cnt) for k in PLAT}
    json.dump(rows, open(os.path.join(os.path.dirname(KOD), "sonuclar", f"kalib_{seeds[0]}_{seeds[-1]}.json"), "w"), indent=1)
    print("hazır", len(rows))
