"""SK eğitim/doğrulama verisi: v80 tabanı durma anı özellikleri + etiket.

  python kod/sifir/sk_topla.py TABAN.py Z1SONDA.py SEEDS CIKTI.npz [--libs orxtpsgh] [--cnt 20]

Etiket: y=1 taban sıfır ve z1 izole sondası kurtarıyor (tepe sağda, uzatma bulur);
        y=0 taban başarılı; y=-1 taban sıfır ama z1 kurtaramıyor (eğitimde dışlanır).
erisim: hedef - durma anındaki en iyi <= 196 (sınırlı uzatma menzili).
"""
import sys, os, time, argparse
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "kod")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("FH_CASE15", os.path.join(ROOT, "datasets", "starter_kit_data", "usecase", "case15.txt"))
import fhx
from sk_blok import SK_FEAT
from multiprocessing import Pool

OLD = """    search = _Search(array_length)
    search.scan()
    search.refine()
    return 0
"""
NEW = """    search = _Search(array_length)
    search.scan()
    global _SK_LAST
    _SK_LAST = (_sk_feats(search), search.best_index, search.current)
    search.refine()
    return 0
"""
B = Z = None
def init(base, z1):
    global B, Z
    src = open(base).read()
    assert src.count(OLD) == 1
    anchor = "\ndef find_peak(array_length):"
    src = src.replace(anchor, SK_FEAT + "\n_SK_LAST = None\n" + anchor).replace(OLD, NEW)
    B = fhx.load(base, src); Z = fhx.load(z1)
def job(t):
    ln, f, s, cnt = t; out = []
    for i, a in enumerate(fhx.LIBS[ln].make(f, s, cnt)):
        B._SK_LAST = None
        sc, path = fhx.run(B, a)
        feats, bstop, istop = B._SK_LAST if B._SK_LAST else (None, -1, -1)
        tgt = fhx.target_of(a)
        if sc[0] > 0:
            y = 0
        else:
            zs, _ = fhx.run(Z, a)
            y = 1 if zs[0] > 0 else -1
        out.append((ln, f, s, i, len(a), tgt, sc[0], y, bstop, istop, feats))
    return out
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("base"); ap.add_argument("z1"); ap.add_argument("seeds"); ap.add_argument("out")
    ap.add_argument("--libs", default="orxtpsgh"); ap.add_argument("--cnt", type=int, default=20)
    a = ap.parse_args()
    tasks = [(ln, f, int(s), a.cnt) for ln in a.libs for f in fhx.LIBS[ln].FAMILIES for s in a.seeds.split(",")]
    t0 = time.time()
    with Pool(4, initializer=init, initargs=(a.base, a.z1)) as p:
        rows = [r for o in p.map(job, tasks, chunksize=1) for r in o]
    ok = [r for r in rows if r[10] is not None]
    X = np.array([r[10] for r in ok], dtype=float)
    meta = np.array([(r[0], r[1]) for r in ok])
    num = np.array([(r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9]) for r in ok], dtype=float)
    np.savez_compressed(a.out, X=X, meta=meta, num=num)
    print(a.out, len(rows), "özelliksiz", len(rows) - len(ok), "y=1", int((num[:, 5] == 1).sum()), "y=0", int((num[:, 5] == 0).sum()), "y=-1", int((num[:, 5] == -1).sum()), f"{time.time()-t0:.0f}s")
