"""Ek kontroller: case15 (resmi interactor.py, alt süreç) + uç durumlar (fhx.run) + teknik kontrol.

python kontrol.py ref.py cand1.py [cand2.py ...]
Uç durumlarda: her aday için toplam puan, sıfırlar ve 'ref başarılı / aday sıfır' (yeni sıfır) listesi.
"""
import sys, os, json, math, random, subprocess, time

KOD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(KOD))
sys.path.insert(0, os.path.join(ROOT, "5_kod"))
import fhx  # noqa: E402

KIT = os.path.join(ROOT, "2_resmi_kit")


def case15(path):
    r = subprocess.run([sys.executable, os.path.join(KIT, "interactor.py"), os.path.join(KIT, "usecase"), "--",
                        sys.executable, os.path.abspath(path)], capture_output=True, text=True, timeout=120)
    lines = [l for l in r.stdout.splitlines() if l.strip().startswith("{")]
    return json.loads(lines[0]) if lines else {"error": r.stdout + r.stderr}


def gauss(n, p, w, A, F, noise, rng, hi=False):
    out = []
    for i in range(n):
        v = F + A * math.exp(-0.5 * ((i - p) / w) ** 2) + (rng.gauss(0, noise) if noise else 0)
        out.append(max(0, int(round(v))))
    return out


def edge_cases():
    cs = []
    for n in (400, 700, 1000):
        for k in range(3):
            rng = random.Random(f"edge:{n}:{k}")
            nz = [0, 20, 150][k]
            cs.append((f"zero_n{n}_{k}", [0] * n))
            cs.append((f"flat_n{n}_{k}", [5000 + (rng.randint(-nz, nz) if nz else 0) for _ in range(n)]))
            cs.append((f"peak0_n{n}_{k}", gauss(n, 0, rng.choice([5, 20, 60]), 20000, 4000, nz, rng)))
            cs.append((f"peakLast_n{n}_{k}", gauss(n, n - 1, rng.choice([5, 20, 60]), 20000, 4000, nz, rng)))
            cs.append((f"monoUp_n{n}_{k}", [int(4000 + 20000 * i / (n - 1) + (rng.gauss(0, nz) if nz else 0)) for i in range(n)]))
            cs.append((f"monoDown_n{n}_{k}", [int(24000 - 20000 * i / (n - 1) + (rng.gauss(0, nz) if nz else 0)) for i in range(n)]))
            for j in range(3):
                cs.append((f"narrow2_n{n}_{k}_{j}", gauss(n, rng.uniform(0.05, 0.95) * (n - 1), 2, 20000, 4000, nz, rng)))
                cs.append((f"wide150_n{n}_{k}_{j}", gauss(n, rng.uniform(0.05, 0.95) * (n - 1), 150, 20000, 4000, nz, rng)))
                F = rng.uniform(1e8, 5e8)
                cs.append((f"big1e8_n{n}_{k}_{j}", gauss(n, rng.uniform(0.05, 0.95) * (n - 1), rng.choice([8, 25, 60]),
                                                          rng.uniform(1e8, 4e8), F, nz * 1e4, rng)))
    return cs


def run_edges(path, cs):
    m = fhx.load(path, open(path, encoding="utf-8").read())
    out = {}
    for name, arr in cs:
        t0 = time.perf_counter()
        (sc, Q, D, R, O, d), p = fhx.run(m, arr)
        dt = time.perf_counter() - t0
        bad = any((not isinstance(i, int)) or i < 0 or i >= len(arr) for i in p)
        out[name] = dict(sc=sc, Q=Q, R=R, O=O, d=d, dt=dt, bad=bad)
    return out


if __name__ == "__main__":
    ps = sys.argv[1:]
    cs = edge_cases()
    E = {p: run_edges(p, cs) for p in ps}
    ref = ps[0]
    for p in ps:
        c = case15(p)
        e = E[p]
        tot = sum(v["sc"] for v in e.values()); zeros = sum(v["sc"] == 0 for v in e.values())
        new0 = [k for k in e if E[ref][k]["sc"] > 0 and e[k]["sc"] == 0]
        diff = sum(e[k]["sc"] - E[ref][k]["sc"] for k in e)
        bad = sum(v["bad"] for v in e.values()); maxq = max(v["Q"] for v in e.values()); tmax = max(v["dt"] for v in e.values())
        print(f"{os.path.basename(p)}: case15 {c.get('score', c)} (Q{c.get('query_count')} R{c.get('reversal_count')} O{c.get('redundant_steps')})"
              f" | uç {len(cs)} vaka: toplam {tot} (ref'e göre {diff:+d}), sıfır {zeros}, YENİ SIFIR {len(new0)} {new0[:8]}"
              f" | geçersiz {bad}, maxQ {maxq}, tmax {tmax:.2f}s")
