"""Z profili (2026-10-16): v80'in durma nedeni + durma anı hücresi + z1 kurtarması, yerel vakalarda.

  python kod/sifir/z_profil.py TABAN_v80.py SEED CIKTI.json     (kütüphaneler rtpshg, aile başına 20, ~30 s/tohum)

Her vaka için: v80 skoru ve yolu (199 okuma, v80 ile birebir), durma nedeni (scan'deki 9 çıkış + hook uzmanı),
durma anı 47 özellik ve hücre (198 okumalı taban, ölçüm sondalarıyla aynı), v80 sıfırsa z1 kurtarması ve rb.
Özet: kod/sifir/z_analiz.py "CIKTI_DIZINI/zp9*.json"."""
import sys, os, json, time
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, R + "/kod"); sys.path.insert(0, R + "/kod/sifir")
os.environ["FH_CASE15"] = R + "/datasets/starter_kit_data/usecase/case15.txt"
import fhx
from sk_blok import SK_FEAT, SK_STOP, sk_hucre_kodu
from multiprocessing import Pool

def build():
    src = open(TABAN).read()
    a = src.index("    def scan(self):"); b = src.index("    def dgate(self")
    labels = ["butce", "Z2_sontarih", "hook", "ufuk_dusus", "baskin_cikis", "tekil_60s", "erken_tepe", "kontrast0", "zarf184"]
    out = []; k = 0
    for ln in src[a:b].split("\n"):
        if ln.strip() == "return":
            out.append(ln[:len(ln) - len(ln.lstrip())] + "self._why = %r" % labels[k]); k += 1
        out.append(ln)
    assert k == 9, k
    src = src[:a] + "\n".join(out) + src[b:]
    for s0, s1, labs in [("    def hook(self", "    def pkgate(self", ["SX", "LSX", "SX2", "PK"]),
                         ("    def _hook0(self", "    def pfeat(self", ["L2_erken", "A_stop", "ES"])]:
        a = src.index(s0); b = src.index(s1, a)
        out = []; k = 0
        for ln in src[a:b].split("\n"):
            if ln.strip() == 'return "stop"':
                out.append(ln[:len(ln) - len(ln.lstrip())] + "self._hw = %r" % labs[k]); k += 1
            out.append(ln)
        assert k == len(labs), (s0, k)
        src = src[:a] + "\n".join(out) + src[b:]
    OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""
    NEW = """    search = _Search(array_length)
    search.QUERY_LIMIT = _ZP_QL
    search.scan()
    global _ZP_LAST
    try:
        x = _sk_feats(search); st = _sk_stop(search); cell = _sk_hucre(x) if x is not None else None
    except Exception:
        x = st = cell = None
    _ZP_LAST = {"why": getattr(search, "_why", None), "hw": getattr(search, "_hw", None), "x": x, "st": st, "cell": cell,
                "best": search.best_index, "bv": search.best_value, "idx": search.forward[-1][0], "q": search.queries,
                "z1n": getattr(search, "_z1n", 0), "maxpos": max(search.samples), "fl": search.floor_level(),
                "mn": search.minimum, "nf": len(search.forward), "nfill": len(search.fills)}
    search.refine()
    return 0
"""
    assert src.count(OLD) == 1
    anchor = "\ndef find_peak(array_length):"
    blk = SK_FEAT + SK_STOP + sk_hucre_kodu(R + "/kod/sifir/sk_hucre.json") + "\n_ZP_LAST = None\n_ZP_QL = 199\n"
    src = src.replace(anchor, blk + anchor).replace(OLD, NEW)
    return src

M = Z = None
TABAN = None
def init(taban):
    global M, Z, TABAN
    TABAN = taban
    M = fhx.load("v80zp", build())
    orig = M._Search.z1gate
    def w(self, i, v):
        r = orig(self, i, v)
        if r:
            self._z1n = getattr(self, "_z1n", 0) + 1
        return r
    M._Search.z1gate = w
    Z = fhx.load(R + "/cozumler/solution_v80z1_sag_SONDA.py")

def runq(a, ql):
    M._ZP_QL = ql; M._ZP_LAST = None
    sc, path = fhx.run(M, a)
    return sc, path, M._ZP_LAST

def job(t):
    ln, f, s = t; out = []
    for i, a in enumerate(fhx.LIBS[ln].make(f, s, 20)):
        n = len(a); tg = fhx.target_of(a)
        sc, path, rec = runq(a, 199)
        r = {"lib": ln, "fam": f, "seed": s, "i": i, "n": n, "t": tg, "v0": a[0], "at": a[tg],
             "sc": list(sc), "P": path[-1] if path else None, "M": max(path) if path else None, "rec199": rec}
        if sc[0] == 0:
            M_ = max(path) if path else 0
            r["tip"] = "H3" if sc[4] >= 200 else ("Q" if sc[1] >= 200 else ("R" if sc[3] >= 7 else ("H1" if M_ < tg - 3 else "H2")))
        sc8, _, rec8 = runq(a, 198)
        r["rec198"] = rec8; r["sc198"] = list(sc8)
        if sc[0] == 0:
            zs, zp = fhx.run(Z, a)
            r["z1"] = list(zs)
            if zs[0] > 0 and rec8 and rec8["st"]:
                left, bvs, marj = rec8["st"]
                b = max(set(zp), key=lambda p: (a[p], -p))
                q = b - left
                rb = 4 if (a[b] - bvs < marj or q > 190) else (0 if q <= 100 else 1 if q <= 130 else 2 if q <= 160 else 3)
                r["z1b"] = b; r["rb"] = rb; r["z1path"] = zp
        if r.get("tip") or (rec8 and rec8["cell"] == (1, 2, 4)):
            r["path"] = path
        else:
            for k in ("rec199", "rec198"):
                if r[k]: r[k]["x"] = None
        out.append(r)
    return out

if __name__ == "__main__":
    taban, s, cikti = sys.argv[1], int(sys.argv[2]), sys.argv[3]; t0 = time.time()
    tasks = [(ln, f, s) for ln in "rtpshg" for f in fhx.LIBS[ln].FAMILIES]
    with Pool(4, initializer=init, initargs=(taban,)) as p:
        rows = [r for o in p.map(job, tasks, chunksize=1) for r in o]
    json.dump(rows, open(cikti, "w"))
    print(s, len(rows), "sıfır", sum(1 for r in rows if r.get("tip")), "hücre124", sum(1 for r in rows if r["rec198"] and r["rec198"]["cell"] == (1, 2, 4)), f"{time.time()-t0:.0f}s", flush=True)
