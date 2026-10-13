"""Shared helpers for the v42 work: loading solutions, exact platform scoring, libraries."""
import types
import lib, lib2, lib7, lib3, lib4, lib5, lib6, lib8

LIBS = {"o": lib, "r": lib2, "x": lib7, "t": lib3, "p": lib4, "s": lib5, "g": lib6, "h": lib8}


def load(path, src=None):
    m = types.ModuleType(path)
    exec(compile(src if src is not None else open(path).read(), path, "exec"), m.__dict__)
    return m


def target_of(arr):
    n = len(arr); mx = max(arr)
    return min((i for i, v in enumerate(arr) if v == mx), key=lambda i: (abs(2 * i - (n - 1)), i))


def score(path, arr, t=None):
    """Exact Focus Hunter score of a read sequence. Returns (score, Q, D, R, O, d)."""
    t = target_of(arr) if t is None else t
    if not path:
        return 0, 0, 0, 0, 0, 999
    xs = [0] + list(path); Q = len(path)
    D = 0; R = 0; last = 0
    for k in range(1, len(xs)):
        D += abs(xs[k] - xs[k - 1])
        s = (xs[k] > xs[k - 1]) - (xs[k] < xs[k - 1])
        if s:
            if last and s != last:
                R += 1
            last = s
    O = max(xs) - t; d = abs(xs[-1] - t)
    zero = O >= 200 or d > 3 or Q >= 200 or R >= 7
    sc = 0 if zero else max(0, 3000 - 200 * d - Q - D - 30 * R - O)
    return sc, Q, D, R, O, d


def run(m, arr):
    path = []
    m.RunMotor = lambda i: (path.append(i), arr[i])[1]
    try:
        m.find_peak(len(arr))
    except Exception:
        return (0, len(path), 0, 0, 0, 999), path
    return score(path, arr), path


def is_multi(fam):
    return ("G_" in fam) or ("2nd" in fam) or fam.endswith(("multi", "S_doubletop", "X_1st_higher", "X_bumps"))


def cases(libs="orx", seed=1, cnt=50):
    for ln in libs:
        L = LIBS[ln]
        for f in L.FAMILIES:
            for i, a in enumerate(L.make(f, seed, cnt)):
                yield f"{ln}:{f}", i, a
