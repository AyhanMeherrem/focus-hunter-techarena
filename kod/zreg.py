import json, sys, numpy as np
R = sum([json.load(open(f"{sys.argv[1] if len(sys.argv)>1 else 'zp'}{s}.json")) for s in (3101, 3102, 3103)], [])
def tab(rows, key, edges, title):
    print(f"--- {title}: {key}")
    for lo, hi in zip(edges[:-1], edges[1:]):
        g = [r for r in rows if r["m"] and lo <= r["m"][key] < hi]
        if not g: continue
        res = sum(1 for r in g if r["sb"] == 0 and r["sp"] > 0); los = sum(1 for r in g if r["sb"] > 0 and r["sp"] == 0)
        eff = [r["sp"] - r["sb"] for r in g if r["sb"] > 0 and r["sp"] > 0]
        print(f"[{lo:>7.2f},{hi:>7.2f}) n{len(g):5d} ({len(g)/len(rows)*100:4.1f}%) kurt {res:4d} kayıp {los:4d} verim-ort {np.mean(eff) if eff else 0:7.1f} net/vaka {sum(r['sp']-r['sb'] for r in g)/len(g):8.1f}")
for nm, libs in (("t+h", "th"), ("hepsi", "orxtpsgh")):
    rows = [r for r in R if r["lib"] in libs]
    tab(rows, "snr", [0, 3, 5, 8, 12, 20, 40, 1e9], nm)
    tab(rows, "ratio", [0, 1.2, 1.5, 2, 3, 5, 1e9], nm)
    tab(rows, "pz", [0, .1, .3, .5, .7, .9, 1.01], nm)
    tab(rows, "pos", [0, .3, .5, .7, .85, 1.01], nm)
