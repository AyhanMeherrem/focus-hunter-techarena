"""Hedef = üretim merkezi (round(p)) varsayımı altında değerlendirme (lib2, ikinci tepe/yapay hariç)."""
import sys, os, random, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "5_kod"))
import fhx
src = open(os.path.join(os.path.dirname(fhx.__file__), "lib2.py"), encoding="utf-8").read()
ns = {}; exec(compile(src.replace("    return out\n", "    return out, p\n", 1), "lib2p", "exec"), ns)
paths = sys.argv[2:]; seeds = [int(x) for x in sys.argv[1].split(",")]
mods = [fhx.load(p, open(p, encoding="utf-8").read()) for p in paths]
res = {p: {"arg": [], "mer": []} for p in paths}
for f in ns["FAMILIES"]:
    if "2nd" in f:
        continue
    for sd in seeds:
        r = random.Random(f"{f}:{sd}")
        for _ in range(30):
            arr, p = ns["FAMILIES"][f](r)
            tm = int(round(p)); ta = fhx.target_of(arr)
            if ta < 15 and abs(ta - tm) > 3:
                continue   # yapay (başlangıç eğimi en yüksek)
            for pth, m in zip(paths, mods):
                _, path = fhx.run(m, arr)
                res[pth]["arg"].append(fhx.score(path, arr, ta)[0]); res[pth]["mer"].append(fhx.score(path, arr, tm)[0])
for pth in paths:
    a = np.array(res[pth]["arg"]); b = np.array(res[pth]["mer"])
    print(f"{os.path.basename(pth)[:36]:36s} hedef=argmax: {a.mean():7.1f} (sıfır {100*(a==0).mean():4.1f}%)   hedef=merkez: {b.mean():7.1f} (sıfır {100*(b==0).mean():4.1f}%)")
