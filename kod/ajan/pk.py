"""PK (peak identity): politika üstünde (on-policy) tarama olaylarını topla, etiket = gerçek.
Her hook olayında: sfeat (46) + ek şekil özellikleri; y = |best_index - t| <= 4; dt = index - t.
python pk.py sol.py SEEDS OUT.npz   (ortam LIBS=rtpsghox JOBS=14 CNT=30)
"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ev, fhx

_M = {}
G = {}


def extra(self, index, value):
    """Şekil özellikleri: log-uzayda tepe çevresi parabol uyumu, sağ taraftaki düşüş, örnek sayıları."""
    fw = self.forward; b = self.best_index; bv = self.best_value
    fl = self.floor_level(); h = max(bv - fl, 1.0)
    sig = max(_sig(self, fw), 1e-9)
    near = [(x, v) for x, v in fw if abs(x - b) <= 40]
    pts = [(x, math.log(max(v - fl, 1.0))) for x, v in near if v - fl > 0.15 * h]
    curv = 0.0; vx = 0.0; res = 0.0; npts = len(pts)
    if npts >= 3:
        xs = np.array([p[0] - b for p in pts], float); ys = np.array([p[1] for p in pts], float)
        try:
            c = np.polyfit(xs, ys, 2)
            curv = float(c[0]); vx = float(-c[1] / (2 * c[0])) if c[0] < 0 else 99.0
            res = float(np.sqrt(np.mean((np.polyval(c, xs) - ys) ** 2)))
        except Exception:
            pass
    wfit = math.sqrt(-1.0 / (2 * curv)) if curv < 0 else 99.0
    right = [v for x, v in fw if x > b]
    after = len(right)
    rmax = (max(right) - fl) / h if right else 1.0
    drop_last = (bv - value) / h
    left_close = [v for x, v in fw if b - 30 <= x < b]
    lmax = (max(left_close) - fl) / h if left_close else 0.0
    d = index - b
    return [min(wfit, 99.0) / 50.0, max(min(vx, 99.0), -99.0) / 20.0, min(res, 5.0), float(npts),
            float(after), rmax, drop_last, lmax, d / max(min(wfit, 99.0), 1.0), min(h / sig, 500.0) / 100.0,
            (bv - fl) / max(fl, 1.0), self.queries / 100.0]


def _sig(self, fw):
    m = _M["mod"]
    return m._sigma(fw) or 1.0


def job(a):
    path, ln, fam, seed, cnt = a
    if path not in _M:
        m = ev.load(path); S = m._Search; _M["mod"] = m
        import pkfeat
        if not hasattr(S, 'pkx'):
            exec('class _PKT:' + chr(10) + pkfeat.PKX_SRC, m.__dict__); S.pkx = m.__dict__['_PKT'].pkx
        oh = S.hook

        def hook(self, index, value):
            if index - self.best_index >= 2:
                try:
                    x = self.sfeat(index, value) + self.pkx(index, value)
                    G["rows"].append((x, self.best_index, index))
                except Exception:
                    pass
            return oh(self, index, value)
        S.hook = hook
        _M[path] = m
    m = _M[path]; X = []; Y = []
    for i, arr in enumerate(fhx.LIBS[ln].make(fam, seed, cnt)):
        t = fhx.target_of(arr); G["rows"] = []
        (sc, Q, D, R, O, dd), p = fhx.run(m, arr)
        for x, b, idx in G["rows"]:
            X.append(x); Y.append([abs(b - t), idx - t, idx - b, sc, t, len(arr), i, seed])
    return X, Y, [f"{ln}:{fam}"] * len(X)


if __name__ == "__main__":
    path = sys.argv[1]; seeds = ev.parse_seeds(sys.argv[2]); out = sys.argv[3]
    libs = os.environ.get("LIBS", "rtpsghox"); cnt = int(os.environ.get("CNT", "30"))
    jobs = [(path, ln, f, s, cnt) for ln in libs for f in fhx.LIBS[ln].FAMILIES for s in seeds]
    from multiprocessing import Pool
    X = []; Y = []; F = []
    with Pool(int(os.environ.get("JOBS", "14"))) as pool:
        for x, y, f in pool.imap_unordered(job, jobs, chunksize=1):
            X += x; Y += y; F += f
    np.savez_compressed(out, X=np.array(X, np.float32), Y=np.array(Y, np.float32), fam=np.array(F))
    print("olay", len(X), "->", out)
