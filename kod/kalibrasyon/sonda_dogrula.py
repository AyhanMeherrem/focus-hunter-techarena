"""Koşullu sayaç sondasını tabanına karşı yerelde doğrular ve yerel referans tablosunu basar.

  python kod/kalibrasyon/sonda_dogrula.py TABAN.py SONDA.py MOD [--seeds 9501,9502] [--cnt 20] [--ref 2378.4]

Kontroller (her vaka): sıfır kümesi aynı, yeni sıfır yok, sondanın yolu = taban yolu + parkta ek okumalar,
puan düşüşü = min(k, 199 - Q) birebir, D/R/O/d değişmiyor.
Tablo: kütüphane başına başarılı oranı p, başarılı vakada ortalama k (m), m'den dönüştürülen fiziksel büyüklük,
gerçek değeri ve "public bu kütüphane gibi olsaydı" sonda skoru = REF - p_pub * m (p_pub = 0.975).
"""
import sys, os, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "kod"))
os.environ.setdefault("FH_CASE15", os.path.join(ROOT, "datasets", "starter_kit_data", "usecase", "case15.txt"))
import fhx
from multiprocessing import Pool

K = {
    "sayac": lambda path, R: 20,
    "konum": lambda path, R: path[-1] // 50,
    "asim": lambda path, R: min(30, (max([0] + path) - path[-1]) // 5),
    "donus": lambda path, R: 20 if R >= 2 else 0,
}
CONV = {  # m -> (ad, tahmin, gerçek fonksiyonu)
    "sayac": ("-", lambda m: m, lambda ok: 20.0),
    "konum": ("t̄", lambda m: 50 * m + 24.5, lambda ok: sum(p[-1] for _, p in ok) / len(ok)),
    "asim": ("Ō(≤150)", lambda m: 5 * m + 2, lambda ok: sum(min(150, max(p) - p[-1]) for _, p in ok) / len(ok)),
    "donus": ("R≥2 %", lambda m: 100 * m / 20, lambda ok: 100 * sum(1 for s, _ in ok if s[3] >= 2) / len(ok)),
}
M = []
def init(paths):
    for p in paths: M.append(fhx.load(p))
def job(t):
    ln, f, s, cnt = t
    return [(ln, f, [fhx.run(m, a) for m in M]) for a in fhx.LIBS[ln].make(f, s, cnt)]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("base"); ap.add_argument("probe"); ap.add_argument("mode", choices=list(K))
    ap.add_argument("--seeds", default="9501,9502"); ap.add_argument("--cnt", type=int, default=20)
    ap.add_argument("--libs", default="orxtpsgh"); ap.add_argument("--ref", type=float, default=2378.4)
    a = ap.parse_args()
    tasks = [(ln, f, int(s), a.cnt) for ln in a.libs for f in fhx.LIBS[ln].FAMILIES for s in a.seeds.split(",")]
    with Pool(min(4, os.cpu_count() or 1), initializer=init, initargs=([a.base, a.probe],)) as p:
        rows = [r for o in p.map(job, tasks) for r in o]
    kf = K[a.mode]; bad = {"sıfır kümesi": 0, "yeni sıfır": 0, "yol": 0, "düşüş": 0}
    for ln, f, ((sb, pb), (sp, pp)) in rows:
        if (sb[0] == 0) != (sp[0] == 0): bad["sıfır kümesi"] += 1
        if sb[0] > 0 and sp[0] == 0: bad["yeni sıfır"] += 1
        n = len(pb)
        if pp[:n] != pb or any(q != pb[-1] for q in pp[n:]): bad["yol"] += 1
        if sb[0] > 0 and (sb[0] - sp[0] != min(kf(pb, sb[3]), 199 - sb[1]) or tuple(sp[2:]) != tuple(sb[2:])): bad["düşüş"] += 1
    print(f"{os.path.basename(a.probe)} [{a.mode}] vs {os.path.basename(a.base)}: {len(rows)} vaka; hatalar {bad}")
    name, est, true = CONV[a.mode]
    print(f"{'grup':8s} {'p':>6s} {'m':>6s} {name+' tahmin':>12s} {name+' gerçek':>12s} {'sonda skoru':>12s}")
    for g, libs in [("r", "r"), ("t", "t"), ("p", "p"), ("s", "s"), ("g", "g"), ("h", "h"), ("o+x", "ox"), ("r+t+p+s", "rtps")]:
        rs = [r for r in rows if r[0] in libs]
        if not rs: continue
        ok = [(r[2][0][0], r[2][0][1]) for r in rs if r[2][0][0][0] > 0]
        pr = len(ok) / len(rs)
        delta = sum(r[2][0][0][0] - r[2][1][0][0] for r in rs) / len(rs)
        m = delta / pr
        print(f"{g:8s} {pr:6.3f} {m:6.2f} {est(m):12.1f} {true(ok):12.1f} {a.ref - 0.975 * m:12.1f}")
