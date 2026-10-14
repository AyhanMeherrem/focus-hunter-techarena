"""Platform tomografisi: bilinen platform puanlarını (58 sürüm) en iyi açıklayan vaka ağırlıkları.

Havuz: kütüphane vakaları (LIBS, SEEDS, CNT). Her sürüm her vakada koşulur (ev.py önbelleği).
Model: platform(v) ≈ Σ_i w_i · puan_v(i),  w ≥ 0, Σw = 1.
Çözüm: entropi düzenlemeli ayna inişi (önsel = düzgün) ya da NNLS. Sürüm-dışarıda-bırak (LOO) ile λ seçimi.

python tomo.py collect            # bütün sürümleri havuzda koştur (önbellek)
python tomo.py fit [lam ...]      # ağırlıkları uydur, LOO raporu, aile ağırlıkları
"""
import sys, os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kod"))
os.chdir(os.path.join(HERE, ".."))
import ev  # noqa

LIBS = os.environ.get("LIBS", "orxtpsgh")
SEEDS = ev.parse_seeds(os.environ.get("SEEDS", "101-103"))
CNT = int(os.environ.get("CNT", "30"))
VERS = json.load(open(os.path.join(HERE, "versions.json")))


def matrix(paths=None):
    paths = paths or list(VERS)
    S = []
    F = None
    for p in paths:
        F, X = ev.table(p, LIBS, SEEDS, CNT)
        S.append(X[:, 0])
    return F, np.array(S)


def fit_md(S, y, lam, iters=4000, w0=None):
    """min ||S w - y||^2 / V + lam * KL(w || u) over the simplex (exponentiated gradient)."""
    V, N = S.shape
    w = np.full(N, 1.0 / N) if w0 is None else w0.copy()
    lu = np.log(1.0 / N)
    lr = 2e-6
    for it in range(iters):
        r = S @ w - y
        g = 2 * S.T @ r / V + lam * (np.log(np.maximum(w, 1e-300)) - lu + 1)
        w = w * np.exp(-lr * g)
        w /= w.sum()
    return w


def loo(S, y, lam, idx):
    errs = []
    for k in idx:
        m = np.ones(len(y), bool); m[k] = False
        w = fit_md(S[m], y[m], lam)
        errs.append(float(S[k] @ w - y[k]))
    return np.array(errs)


if __name__ == "__main__":
    cmd = sys.argv[1]
    paths = list(VERS)
    if cmd == "collect":
        ev.ensure(paths, LIBS, SEEDS, CNT, int(os.environ.get("JOBS", "14")))
        print("tamam", len(paths))
    elif cmd == "fit":
        F, S = matrix(paths)
        y = np.array([VERS[p] for p in paths])
        names = [os.path.basename(p) for p in paths]
        fam = np.array([":".join(k.split(":")[:2]) for k in F])
        print("havuz", S.shape, "düzgün ağırlık tahmini (son 6):", [(names[i][:28], round(float(S[i].mean()), 1), y[i]) for i in range(len(y))][-6:])
        recent = [i for i, p in enumerate(paths) if VERS[p] >= 2240]
        for lam in [float(a) for a in sys.argv[2:]] or [1.0]:
            w = fit_md(S, y, lam)
            res = S @ w - y
            e = loo(S, y, lam, recent)
            print(f"λ={lam:g}  uyum RMSE {np.sqrt((res ** 2).mean()):.2f} (yeni {np.sqrt((res[recent] ** 2).mean()):.2f})  LOO yeni RMSE {np.sqrt((e ** 2).mean()):.2f}  etkin N {1 / np.sum(w ** 2):.0f}")
            for i, k in enumerate(recent):
                print(f"    {names[k][:40]:40s} plat {y[k]:7.1f}  uyum {S[k] @ w:7.1f}  LOO {y[k] + e[i]:7.1f}")
            agg = {}
            for f_, wi in zip(fam, w):
                agg[f_] = agg.get(f_, 0) + wi
            top = sorted(agg.items(), key=lambda t: -t[1])
            print("    aile ağırlıkları (ilk 25):", [(f, round(100 * v, 1)) for f, v in top[:25]])
            np.save(os.path.join(HERE, f"w_{lam:g}.npy"), w)


def predict(cands, ref="takim/solution_v58a_tepesonrasi60.py", lam=0.0):
    F, S = matrix(list(VERS))
    y = np.array([VERS[p] for p in VERS])
    w = fit_md(S, y, lam)
    ev.ensure(cands, LIBS, SEEDS, CNT, int(os.environ.get("JOBS", "14")))
    _, R = ev.table(ref, LIBS, SEEDS, CNT)
    pr = R[:, 0] @ w
    out = {}
    for c in cands:
        _, X = ev.table(c, LIBS, SEEDS, CNT)
        d = X[:, 0] - R[:, 0]
        # vaka başı katkılar: en büyük pozitif/negatif ağırlıklı farklar
        out[c] = (float(X[:, 0] @ w), float(d @ w))
        print(f"  {os.path.basename(c):40s} tahmin {X[:, 0] @ w:7.1f}  ref'e göre {d @ w:+6.2f}  (ref tahmini {pr:.1f}, gerçek {VERS.get(ref, float('nan'))})")
    return out


if __name__ == "__main__" and sys.argv[1] == "pred":
    predict(sys.argv[2:])
