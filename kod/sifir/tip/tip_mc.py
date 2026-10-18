#!/usr/bin/env python3
"""Uçtan uca Monte Carlo: sahte public (N vaka, tam 1 v82 sıfırı) üzerinde bütün sonda zinciri + çözücüler.

  python3 tip_mc.py havuz  havuz.pkl                 # yerel vakalar + v82 sonuçları
  python3 tip_mc.py dene   havuz.pkl DENEME TOHUM    # zinciri DENEME kez koş
Her denemede gerçek sondalar (aynı kod, yalnız sabitler) her vakada çalıştırılır; platform skoru ortalamanın
0.1'e yuvarlanmışı ya da kesilmişidir (deneme başına rastgele).
"""
import os
import pickle
import random
import sys
from multiprocessing import Pool

BURA = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.abspath(os.path.join(BURA, "..", "..", ".."))
sys.path.insert(0, os.path.join(KOK, "kod"))
sys.path.insert(0, BURA)
os.environ.setdefault("FH_CASE15", os.path.join(KOK, "datasets", "starter_kit_data", "usecase", "case15.txt"))
import fhx  # noqa: E402
import tip_coz  # noqa: E402

V82 = os.path.join(KOK, "cozumler", "solution_v82_parmakizi.py")
SON = os.environ.get("TIP_SONDA_DIZIN", os.path.join(KOK, "cozumler"))   # D0 ve Cagirlik dosyaları
K_IZOLE = None   # tip_uret'ten (izole: T = 16 mod 32, k otomatik)
T_IZOLE = None


def _tip(arr, s0, path):
    t = fhx.target_of(arr)
    if s0 > 0:
        return "OK"
    if max(path) - t >= 200:
        return "H3"
    if max(path) < t - 3:
        return "H1"
    return "H2"


def _havuz_is(args):
    lb, seed = args
    m = fhx.load(V82)
    out = []
    for fam, i, arr in fhx.cases(lb, seed, 20):
        (s0, *_), path = fhx.run(m, arr)
        out.append((f"{lb}:{fam}:{seed}:{i}", arr, s0, path[-1] if path else 0, _tip(arr, s0, path), len(path)))
    return out


def havuz(cikti):
    isler = [(L, s) for L in "rtpshg" for s in (9501, 9502, 9601, 9602, 9603, 9604)]
    with Pool(2) as p:
        res = sum(p.map(_havuz_is, isler), [])
    pickle.dump(res, open(cikti, "wb"))
    from collections import Counter
    print(len(res), Counter(r[4] for r in res))


# ---------------------------------------------------------------- sondalar (sabitler ayarlanarak)
_M = {}


def _mod(ad):
    if ad not in _M:
        _M[ad] = fhx.load({"D": os.path.join(SON, "solution_tipD0_SONDA.py"),
                           "C": os.path.join(SON, "solution_tipCagirlik_SONDA.py"),
                           "TANI": _tani_sablon()}[ad])
    return _M[ad]


_CACHE = {}


def _tani_sablon():
    yol = os.path.join(BURA, "_tani_sablon.py")
    if not os.path.exists(yol):
        import tip_tani
        open(yol, "w").write(tip_tani.tani_metni(0, 0, 0, 2, V82))
    return yol


def skor(tur, par, vaka):
    key = (tur, par, vaka[0])
    if key in _CACHE:
        return _CACHE[key]
    arr = vaka[1]
    if tur == "D":
        j, mod, h, h2, k, g, T = par
        m = _mod("D")
        m._TIP_J, m._TIP_T, m._TIP_MOD, m._TIP_HH, m._TIP_HH2, m._TIP_K, m._TIP_G = j, T, mod, h, h2, k, g
    elif tur == "C":
        mod, j = par
        m = _mod("C")
        m._TIP_MOD, m._TIP_J = mod, j
    else:
        h, h2, j, t0, k = par
        m = _mod("TANI")
        m._TIP_HH, m._TIP_HH2, m._TIP_J, m._TIP_T0, m._TIP_K = h, h2, j, t0, k
    (s, *_), path = fhx.run(m, arr)
    _CACHE[key] = s
    return s


def platform(vakalar, tur, par, kip):
    x = sum(skor(tur, par, v) for v in vakalar) / len(vakalar)
    return (int(x * 10 + 0.5 + 1e-9) if kip == "yuvarla" else int(x * 10 + 1e-9)) / 10.0


_HV = []


def _baslat(yol):
    global K_IZOLE, T_IZOLE
    _HV[:] = pickle.load(open(yol, "rb"))
    tb = _izole_tablo()
    K_IZOLE, T_IZOLE = tb["k"], tb["T"]


def deneme(tohum):
    hv = _HV
    rng = random.Random(tohum)
    sifirlar = [v for v in hv if v[4] != "OK"]
    basarili = [v for v in hv if v[4] == "OK" and v[5] <= 197]   # public: v82 sayacı (19.7) Q >= 198 başarılıyı dışlıyor
    N = rng.randint(76, 92)
    kip = rng.choice(["yuvarla", "kes"])
    tipler = sorted(set(v[4] for v in sifirlar))
    istenen = tipler[tohum % len(tipler)]
    z = rng.choice([v for v in sifirlar if v[4] == istenen])
    vk = rng.sample(basarili, N - 1) + [z]
    rng.shuffle(vk)
    blk = {}
    exec(open(os.path.join(BURA, "tip_blok.py")).read(), blk)
    tz = fhx.target_of(z[1])
    gercek = {"j": blk["_tip_dilim_no"](tz), "h": blk["_tip_h"](len(z[1]), z[1][0]),
              "h2": blk["_tip_h2"](len(z[1]), z[1][0]), "t": tz, "tip": z[4]}
    r = {"N": N, "kip": kip, "gercek": gercek, "gonderim": 0}
    # v82 referansı (2400.5'in karşılığı)
    x = sum(v[2] for v in vk) / N
    v82 = (int(x * 10 + 0.5 + 1e-9) if kip == "yuvarla" else int(x * 10 + 1e-9)) / 10.0
    # Faz 1
    TD = tip_coz.T_DILIM
    D = [platform(vk, "D", (j, "sayim", -1, -1, 1, 0, TD[j]), kip) for j in range(6)]
    r["gonderim"] += 6
    aday = tip_coz.faz1(D)
    # Faz 2
    C = platform(vk, "C", ("agirlik", -1), kip)
    r["gonderim"] += 1
    if len(aday) > 1:   # N belirsizse Faz 2 tam sayılığıyla seç
        aday.sort(key=lambda a: abs(tip_coz.faz2(a[0], C, a[1], v82)[1] % 1 - 0.5), reverse=True)
    if not aday:
        r["hata"] = "faz1 aday yok"
        return r
    Nh, t, kaz = aday[0]
    r["N_dogru"] = Nh == N
    r["N_belirsiz"] = len(aday)
    js, _ = tip_coz.faz2(Nh, C, t, v82)
    r["j_dogru"] = js == gercek["j"]
    if not 0 <= js <= 5 or t[js] < 1:
        r["hata"] = f"j* geçersiz {js}"
        return r

    def basamak(m1, m2):
        DA = platform(vk, "D", (js, m1, -1, -1, 1, 0, TD[js]), kip)
        CA = platform(vk, "C", (m1, js), kip)
        DB = platform(vk, "D", (js, m2, -1, -1, 1, 0, TD[js]), kip)
        CB = platform(vk, "C", (m2, js), kip)
        r["gonderim"] += 4
        return tip_coz.faz3(Nh, js, t[js], DA, CA, DB, CB, v82)

    # Faz 3
    H, dA, dB, ok, ham = basamak("basamakA", "basamakB")
    r["h_dogru"] = H == gercek["h"]
    if not ok:
        r["hata"] = f"faz3 kontrol {dA},{dB}"
        return r
    # Faz 4 (+ çarpışmada ikinci parmak izi)
    k, Ti = K_IZOLE[js], T_IZOLE[js]
    H2 = -1
    S4 = platform(vk, "D", (js, "izole", H, H2, k, 32, Ti), kip)
    r["gonderim"] += 1
    t0, kod, durum = tip_coz.faz4(Nh, js, S4, k, Ti)
    r["faz4"] = durum
    if durum == "çarpışma":
        H2, _, _, ok2, _ = basamak("basamakC", "basamakD")
        r["h2_dogru"] = H2 == gercek["h2"]
        if not ok2:
            r["hata"] = "faz3b kontrol"
            return r
        S4 = platform(vk, "D", (js, "izole", H, H2, k, 32, Ti), kip)
        r["gonderim"] += 1
        t0, kod, durum = tip_coz.faz4(Nh, js, S4, k, Ti)
        r["faz4b"] = durum
    if durum != "tek":
        r["hata"] = f"faz4 {durum}"
        return r
    r["t_dogru"] = t0 <= tz < t0 + k
    # Faz 5
    S5 = platform(vk, "TANI", (H, H2, js, t0, k), kip)
    r["gonderim"] += 1
    f5 = tip_coz.faz5(Nh, S5)
    r["faz5"] = f5
    tip_bul = {0: "H1", 1: "H3", 4: "H3", 2: "H2"}.get(f5.get("sinif"), "?") if f5["tutarli"] else "tutarsız"
    r["tip_bulunan"] = tip_bul
    r["tip_dogru"] = tip_bul == z[4]
    return r


def _izole_tablo():
    import json
    return json.load(open(os.path.join(BURA, "izole_tablo.json")))


def calistir(havuz_yolu, adet, tohum):
    with Pool(2, initializer=_baslat, initargs=(havuz_yolu,)) as p:
        sonuc = p.map(deneme, [tohum + i for i in range(adet)], chunksize=1)
    from collections import Counter
    print("deneme", len(sonuc))
    for anahtar in ("N_dogru", "j_dogru", "h_dogru", "faz4", "faz4b", "t_dogru", "tip_dogru"):
        print(f"  {anahtar:10s}", Counter(r.get(anahtar) for r in sonuc))
    print("  hatalar", Counter(r.get("hata") for r in sonuc))
    print("  gönderim", Counter(r["gonderim"] for r in sonuc))
    print("  tip x bulunan", Counter((r["gercek"]["tip"], r.get("tip_bulunan")) for r in sonuc))
    pickle.dump(sonuc, open(havuz_yolu + f".mc{tohum}.pkl", "wb"))
    for r in sonuc:
        if r.get("hata") or not r.get("tip_dogru"):
            print("   ", {k: r.get(k) for k in ("N", "kip", "gercek", "hata", "faz5", "N_belirsiz", "j_dogru", "h_dogru", "t_dogru")})


if __name__ == "__main__":
    if sys.argv[1] == "havuz":
        havuz(sys.argv[2])
    else:
        calistir(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
