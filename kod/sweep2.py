"""Calibrated sweep: candidates vs v14_h05e, paired on identical curves."""
import json, subprocess, sys
import numpy as np
import gen, ens3

KIT = "/home/claude/kit_raw/TechArena_France_2026_Optical_Starter_Kit"


def case15(path):
    out = subprocess.run([sys.executable, "interactor.py", "usecase", "--", sys.executable, "/home/claude/fh/" + path],
                         cwd=KIT, capture_output=True, text=True).stdout.splitlines()
    return json.loads(out[0]).get("score", 0) if out else -1


def evaluate(params_list, seed=77, count=40, label=""):
    W, fams, *_ = ens3.weights("rcal4.npz")
    paths = [gen.write({}, "cand/solution_g_default.py")] + [gen.write(p) for p in params_list]
    M, f2 = gen.score_matrix(paths, seed, count)
    assert f2 + ["ZERO_MASS"] == fams, (f2, fams)
    M = np.hstack([M, np.zeros((len(paths), 1))])
    rows = []
    for k, p in enumerate(params_list, start=1):
        d = W @ (M[k] - M[0])
        rows.append(dict(params=p, file=paths[k], mean=float(d.mean()), p10=float(np.percentile(d, 10)),
                         pos=float((d > 0).mean()), case15=case15(paths[k]),
                         fam={f: float(M[k, j] - M[0, j]) for j, f in enumerate(fams[:-1])}))
    rows.sort(key=lambda r: -r["mean"])
    print(f"\n== {label} (seed {seed}, {count}/aile)  referans case15={case15(paths[0])}")
    for r in rows:
        worst = sorted(r["fam"].items(), key=lambda kv: kv[1])[:2]
        print(f"  {json.dumps(r['params'], default=list):58s} Δ {r['mean']:+7.1f} p10 {r['p10']:+7.1f} pos {100*r['pos']:3.0f}% "
              f"c15 {r['case15']:5d} | en kotu: " + ", ".join(f"{f} {v:+.0f}" for f, v in worst))
    return rows


if __name__ == "__main__":
    grid = []
    for v in (0.75, 1.0, 1.5): grid.append({"HDOM": v})
    for v in (0.75, 1.0, 1.5, 99): grid.append({"EDOM": v})
    for v in (0.75, 1.5, 2.0): grid.append({"EXTH": v})
    for v in (0.4, 0.6, 0.7): grid.append({"EXRHO": v})
    for v in (10, 40): grid.append({"EXSIG": v})
    for v in (170, 192, 196): grid.append({"ENV": v})
    grid += [{"LHMIN": 64, "LHMAX": 88}, {"LHMIN": 96, "LHMAX": 120}]
    for v in (1, 3): grid.append({"FLOORMULT": v})
    for v in (0.08, 0.2): grid.append({"DECL": v})
    rows = evaluate(grid, label="tek parametre taramasi")
    json.dump(rows, open("sweep_single.json", "w"), default=list)
