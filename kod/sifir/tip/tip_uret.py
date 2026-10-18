#!/usr/bin/env python3
"""Tip avı sonda üreticisi (kod/sifir/tip).

Kullanım (repo kökünden):
  python3 kod/sifir/tip/tip_uret.py dilim   --j 0 --mod sayim                  -o cozumler/solution_tipD0_SONDA.py
  python3 kod/sifir/tip/tip_uret.py dilim   --j 3 --mod basamakA               -o ...
  python3 kod/sifir/tip/tip_uret.py dilim   --j 3 --mod izole --h 17 --k 2 --g 12 -o ...
  python3 kod/sifir/tip/tip_uret.py ceza    --mod agirlik       [--v82 cozumler/solution_v82_parmakizi.py] -o ...
  python3 kod/sifir/tip/tip_uret.py ceza    --mod basamakA --j 3 -o ...
  python3 kod/sifir/tip/tip_uret.py ceza    --mod konumA --h 25 -o ...     # h' çakışması: başarılıların park kodu
  python3 kod/sifir/tip/tip_uret.py tani    --h 17 --j 3 --t0 512 --k 2 -o ...

dilim: v82 çalışmaz. Dilimdeki her hedef sabit (moda göre kodlanmış) puan alır, diğer her vaka 0.
ceza: v82 parka kadar birebir; sonra kesin ceza (okuma/sapma, O ve d değişmez).
tani: yalnız h' = H vakasında v82 taraması (kesmeli) + tanı kodu.
"""
import argparse
import hashlib
import os
import sys

BURA = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.abspath(os.path.join(BURA, "..", "..", ".."))
V82 = os.path.join(KOK, "cozumler", "solution_v82_parmakizi.py")
V82_SHA = "f44c84bc45091518504b999071d0ead023c4289c4c802a199ce64bf4450e2d51"

BLOK = open(os.path.join(BURA, "tip_blok.py")).read()

BASLIK = '''#!/usr/bin/env python3
"""Focus Hunter TİP SONDASI ({ad}). Final DEĞİL; yalnız ölçüm.
{aciklama}
Only integer queries and DONE go to stdout.
"""
import sys


def RunMotor(idx):
    # Use the harness-injected run_motor (starter-kit main.py) when present;
    # otherwise speak the stdin/stdout protocol directly.
    injected = globals().get("run_motor")
    if callable(injected):
        return int(injected(idx))
    print(idx, flush=True)
    response = sys.stdin.readline()
    if not response:
        raise EOFError("The judge closed input before answering a query.")
    value = int(response.strip())
    if value < 0:
        raise ValueError("Sharpness must be non-negative.")
    return value

'''

KUYRUK = '''

def FindPeak(length):
    """Compatibility with the function name used in the problem PDF."""
    return find_peak(length)


def main():
    try:
        line = sys.stdin.readline()
        if not line:
            raise EOFError("The judge did not send the array length.")
        status = find_peak(int(line.strip()))
        if status:
            return status
        print("DONE", flush=True)
        return 0
    except (EOFError, ValueError, OSError, RuntimeError) as exc:
        print("Protocol error: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
'''

# ---------------------------------------------------------------- dilim sondası
DILIM_GOVDE = '''
_TIP_J = {j}
_TIP_T = {T}
_TIP_MOD = "{mod}"
_TIP_HH = {h}
_TIP_HH2 = {h2}
_TIP_K = {k}
_TIP_G = {g}


def _tip_hedef_puan(n, v0, m, a):
    if _TIP_MOD == "sayim":
        return _TIP_T
    h = _tip_h(n, v0) if _TIP_MOD in ("basamakA", "basamakB") else _tip_h2(n, v0)
    if _TIP_MOD in ("basamakA", "basamakC"):
        return _TIP_T - 40 * (h // 8 + 1)
    if _TIP_MOD in ("basamakB", "basamakD"):
        return _TIP_T - 40 * (h % 8 + 1)
    return _TIP_T - _TIP_G * ((m - a) // _TIP_K)          # izole


def _tip_kapi(n, v0):
    if _TIP_MOD != "izole":
        return True
    return _tip_h(n, v0) == _TIP_HH and (_TIP_HH2 < 0 or _tip_h2(n, v0) == _TIP_HH2)


def find_peak(array_length):
    if type(array_length) is not int or not 1 <= array_length <= 1000:
        return 1
    n = array_length
    mo = _TipMotor(n)
    v0 = mo.read(0)
    a, b = _TIP_DILIM[_TIP_J]
    if n - 1 >= a:
        lo, hi = max(0, a - 3), min(n - 1, b + 3)
    else:                                   # dilim dizide yok: yalnız güvenli sıfır için bir pencere
        lo, hi = max(0, n - 174), n - 1
    for x in range(hi, lo - 1, -1):
        mo.read(x)
    m = max(range(lo, hi + 1), key=lambda i: (mo.vals[i], -abs(2 * i - (n - 1)), -i))
    if n - 1 < a or not a <= m <= b or not _tip_kapi(n, v0):
        _tip_guvenli(mo.read, lo, hi, m, n)
        return 0
    mo.read(m)
    E = mo.puan(m) - _tip_hedef_puan(n, v0, m, a)
    if _TIP_MOD == "izole":                 # hedef m kesin biliniyor: O uzatması ve 3 sapmaya izin
        plan = _tip_sapma_t(E, mo.pos, mo.dir, mo.R, mo.Q, mo.rm, n, m)
    else:
        plan = _tip_sapma(E, mo.pos, mo.dir, mo.R, mo.Q, mo.rm)
    if plan is None:
        _tip_guvenli(mo.read, lo, hi, m, n)
        return 0
    for x in plan:
        mo.read(x)
    return 0
'''


def _blok_ns():
    ns = {"RunMotor": None}
    exec(compile(BLOK, "tip_blok", "exec"), ns)
    return ns


def dilim_durumlari(j, nler=range(400, 1001)):
    """Her (n_etkin, m) için parktan hemen sonraki motor durumu ve puan. Değerler: m'de tek tepe."""
    ns = _blok_ns()
    a, b = ns["_TIP_DILIM"][j]
    gor = {}
    for n in nler:
        if n - 1 < a:
            continue
        hi = min(n - 1, b + 3)
        anahtar = hi if hi < b + 3 else "tam"
        for m in range(a, min(b, n - 1) + 1):
            if (anahtar, m) in gor:
                continue
            mo = ns["_TipMotor"](n)
            ns["RunMotor"] = lambda i: 0
            mo.read(0)
            lo = max(0, a - 3)
            for x in range(hi, lo - 1, -1):
                mo.read(x)
            mo.read(m)
            gor[(anahtar, m)] = (n, m, mo.puan(m), mo.pos, mo.dir, mo.R, mo.Q, mo.rm)
    return list(gor.values()), ns


_DURUM = {}


def dilim_T(j, cezalar=(0,), pay=64, hedefli=False, tam=False):
    """T_j = en küçük park puanı - pay; bütün (n, m, ceza) için pad uygulanabilir mi kontrol."""
    if j not in _DURUM:
        _DURUM[j] = dilim_durumlari(j)
    durum, ns = _DURUM[j]
    T = min(s for _, _, s, *_ in durum) - pay
    olmaz = [(None, None, c) for c in cezalar if T - c < 100]      # kodlanmış puan pozitif kalmalı
    if olmaz:
        return T, olmaz
    if hedefli and not tam:                 # hızlı: uçlar + örnek kodlar (tam kontrol: tam=True)
        import random as _r
        cs = sorted(set([cezalar[0], cezalar[-1], cezalar[len(cezalar) // 2]] + _r.Random(j).sample(cezalar, min(4, len(cezalar)))))
    else:
        cs = cezalar
    for n, m, S, pos, yon, R, Q, rm in durum:
        for c in cs:
            if hedefli:
                p = ns["_tip_sapma_t"](S - (T - c), pos, yon, R, Q, rm, n, m)
            else:
                p = ns["_tip_sapma"](S - (T - c), pos, yon, R, Q, rm)
            if p is None:
                olmaz.append((n, m, c))
                break
    return T, olmaz


def dilim_metni(j, mod, h=-1, k=1, g=0, T=None, h2=-1):
    if T is None:
        if mod == "sayim":
            ceza = (0,)
        elif mod.startswith("basamak"):
            ceza = tuple(40 * (d + 1) for d in range(8))
        else:
            a, b = _blok_ns()["_TIP_DILIM"][j]
            T0, _ = dilim_T(j)
            fark = (T0 - 16) % 32                 # T = 16 (mod 32): iki vakanın toplamı hiçbir geçerli koda düşmez
            for k in ([k] if k > 0 else range(1, 12)):          # k = 0: uygulanabilir en küçük bölücü
                ceza = tuple(fark + g * c for c in range((b - a) // k + 1))
                _, olmaz = dilim_T(j, ceza, hedefli=True)
                if not olmaz:
                    break
            T = T0 - fark
        if not mod == "izole":
            T, olmaz = dilim_T(j, ceza)
        if olmaz:
            raise SystemExit(f"pad uygulanamaz: {len(olmaz)} durum, ör. {olmaz[:3]}")
    a, b = _blok_ns()["_TIP_DILIM"][j]
    acik = {"sayim": f"Dilim {j} = [{a}, {b}]: hedefi dilimde olan her vaka tam T = {T} puan, diğerleri 0.",
            "basamakA": f"Dilim {j}: puan = T - 40*(h'//8 + 1), T = {T}.",
            "basamakB": f"Dilim {j}: puan = T - 40*(h'%8 + 1), T = {T}.",
            "basamakC": f"Dilim {j}: puan = T - 40*(h2'//8 + 1), T = {T}.",
            "basamakD": f"Dilim {j}: puan = T - 40*(h2'%8 + 1), T = {T}.",
            "izole": f"Dilim {j}, yalnız h' = {h}" + (f", h2' = {h2}" if h2 >= 0 else "") + f": puan = T - {g}*((m-a)//{k}), T = {T}."}[mod]
    ad = f"D{j}_{mod}" + (f"_h{h}_{h2}_k{k}" if mod == "izole" else "")
    metin = (BASLIK.format(ad=ad, aciklama=acik) + BLOK +
             DILIM_GOVDE.format(j=j, T=T, mod=mod, h=h, h2=h2, k=k, g=g) + KUYRUK)
    return metin, T, k


# ---------------------------------------------------------------- v82 tabanlı
CEZA_GOVDE = '''

# ---------------- TİP SONDASI: v82 + kesin ceza ----------------
_TIP_MOD = "{mod}"
_TIP_J = {j}
_TIP_SON = [None]


def _tip_ceza_miktar(s):
    P = s.current
    n = s.length
    if _TIP_MOD == "agirlik":
        return 40 * _tip_dilim_no(P){konum}
    if _tip_dilim_no(P) != _TIP_J:
        return 0
    v0 = s.samples.get(0, 0)
    h = _tip_h(n, v0) if _TIP_MOD in ("basamakA", "basamakB") else _tip_h2(n, v0)
    if _TIP_MOD in ("basamakA", "basamakC"):
        return 25 * (h // 8 + 1)
    if _TIP_MOD in ("basamakB", "basamakD"):
        return 25 * (h % 8 + 1)
    return 40                                   # sayac: dilimde parklı her başarılı -40


def find_peak(array_length):
    _TIP_SON[0] = None
    st = _v82_find_peak(array_length)
    s = _TIP_SON[0]
    if st != 0 or s is None:
        return st
    s.QUERY_LIMIT = 199
    c = _tip_ceza_miktar(s)
    plan = _tip_sapma(c, s.current, s.direction, s.reversals, s.queries, s.rightmost)
    if plan:
        for x in plan:
            s.measure(x, force=True)
    return 0
'''


def v82_kaynak(yol=V82):
    src = open(yol).read()
    sha = hashlib.sha256(src.encode()).hexdigest()
    if sha != V82_SHA:
        raise SystemExit(f"v82 sha256 uyuşmuyor: {sha}")
    return src


def v82_govde(yol=V82):
    """v82'nin find_peak'i _v82_find_peak olur; arama nesnesi _TIP_SON'a yazılır; FindPeak/main çıkarılır."""
    src = v82_kaynak(yol)
    bas = src.index("def find_peak(array_length):")
    son = src.index("def FindPeak(length):")
    fp = src[bas:son]
    assert fp.count("    search = _Search(array_length)\n") == 1
    fp = fp.replace("def find_peak(array_length):", "def _v82_find_peak(array_length):")
    fp = fp.replace("    search = _Search(array_length)\n",
                    "    search = _Search(array_length)\n    _TIP_SON[0] = search\n")
    return src[:bas], fp


KONUM_GOVDE = '''
    if _TIP_MOD in ("konumA", "konumB"):        # yalnız h' = {h} ve park <= 169: park kodu c = P // 6
        if _tip_h(n, s.samples.get(0, 0)) != {h} or P > 169:
            return 0
        c = min(P, 166) // 6
        return 25 * (c // 7 + 1) if _TIP_MOD == "konumA" else 25 * (c % 7 + 1)'''


def ceza_metni(mod, j=-1, yol=V82, h=-1):
    on, fp = v82_govde(yol)
    acik = {"agirlik": "v82 + parkta 40*j(P) kesin ceza (j = parkın dilimi).",
            "basamakA": f"v82 + park dilim {j}'de ise 25*(h'//8 + 1) kesin ceza.",
            "basamakB": f"v82 + park dilim {j}'de ise 25*(h'%8 + 1) kesin ceza.",
            "basamakC": f"v82 + park dilim {j}'de ise 25*(h2'//8 + 1) kesin ceza.",
            "basamakD": f"v82 + park dilim {j}'de ise 25*(h2'%8 + 1) kesin ceza.",
            "sayac": f"v82 + park dilim {j}'de ise 40 kesin ceza.",
            "konumA": f"v82 + h' = {h} ve park <= 169 ise 25*((P//6)//7 + 1) kesin ceza.",
            "konumB": f"v82 + h' = {h} ve park <= 169 ise 25*((P//6)%7 + 1) kesin ceza."}[mod]
    konum = KONUM_GOVDE.replace("{h}", str(h)) if mod.startswith("konum") else ""
    # v82 başlığını (docstring) koru, ardına blok + gövde
    metin = (on.rstrip() + "\n\n\n" + BLOK + CEZA_GOVDE.format(mod=mod, j=j, konum=konum) + "\n\n" + fp.rstrip() + "\n" + KUYRUK)
    metin = metin.replace('"""Focus Hunter candidate', f'"""TİP SONDASI ({mod} {j}): {acik} Final DEĞİL.\nFocus Hunter candidate', 1)
    return metin


def yaz(metin, cikti):
    with open(cikti, "w") as f:
        f.write(metin)
    print(cikti, hashlib.sha256(metin.encode()).hexdigest()[:12], f"{len(metin)} bayt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tur", choices=["dilim", "ceza", "tani"])
    ap.add_argument("--j", type=int, default=-1)
    ap.add_argument("--mod", default="sayim")
    ap.add_argument("--h", type=int, default=-1)
    ap.add_argument("--k", type=int, default=2)
    ap.add_argument("--g", type=int, default=32)
    ap.add_argument("--h2", type=int, default=-1)
    ap.add_argument("--t0", type=int, default=-1)
    ap.add_argument("--v82", default=V82)
    ap.add_argument("-o", required=True)
    a = ap.parse_args()
    if a.tur == "dilim":
        metin, T, k = dilim_metni(a.j, a.mod, a.h, a.k, a.g, h2=a.h2)
        print("T =", T, " k =", k)
    elif a.tur == "ceza":
        metin = ceza_metni(a.mod, a.j, a.v82, a.h)
    else:
        import tip_tani
        metin = tip_tani.tani_metni(a.h, a.j, a.t0, a.k, a.v82, a.h2)
    yaz(metin, a.o)


if __name__ == "__main__":
    main()
