"""Leave-one-library-out check for the early-stop expert: does the perception chain generalise to a
library the model never saw? Per held-out library: loss-detection AUC and proxy at T=0.8/0.9, base vs perc."""
import sys, numpy as np
from sklearn.metrics import roc_auc_score
from estrain import load, fit, SETS, proxy

fns = [f"es{s}.npz" for s in range(4001, 4009)]
D = load(fns, 5.0)
for L in "thpsgorx":
    tr = D["lib"] != L; te = ~tr
    sub = lambda m: {k: v[m] for k, v in D.items()}
    Dtr, Dte = sub(tr), sub(te)
    lossy = (Dte["s0"] == 0) & (Dte["s1"] > 0)
    out = []
    for name in ("base", "perc"):
        g = fit(Dtr, SETS[name], nt=200); p = g.predict_proba(Dte["X"][:, SETS[name]])[:, 1]
        auc = roc_auc_score(lossy.astype(int), -p) if 0 < lossy.sum() < len(lossy) else float("nan")
        r = [proxy(p, Dte, T) for T in (0.8, 0.9)]
        out.append(f"{name}: AUC {auc:.3f} T0.8 {r[0][0]:+7.0f} k{r[0][1]} r{r[0][2]} | T0.9 {r[1][0]:+7.0f} k{r[1][1]} r{r[1][2]}")
    print(f"dışarıda {L}: olay {te.sum():5d} kayıp-olay {lossy.sum():3d} || " + " || ".join(out), flush=True)
